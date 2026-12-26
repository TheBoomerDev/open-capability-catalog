#!/usr/bin/env python3
"""Distils the small encoder of `search/` from multilingual-e5-small. Only needed to change it.

  python tools/train_encoder.py --model FOLDER --texts texts.json --cache teacher.npy

`texts.json` is a list of short texts, requests and single words in the languages to cover; `search/README.md` says which
were used. The student is one vector per piece, one attention layer, one small network and a weighted mean. It learns to
give each text the vector the full model gives it. Starts from the best linear solution, which has no attention.
Needs numpy, scipy, jax, onnxruntime and tokenizers<1. Afterwards run `tools/build_vectors.py --all`.
"""
import argparse, collections, json, sys, time
from pathlib import Path

import jax
import jax.numpy as jnp
import numpy as np
import scipy.sparse as sparse

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_vectors, semantic

WIDTHS = (4, 8, 12, 16, 24, 32, 48)


def solve(X, T, ridge, steps=60):
    """Ridge regression by preconditioned conjugate gradient, all the dimensions at once."""
    apply = lambda W: X.T @ (X @ W) + ridge * W
    W, R = np.zeros((X.shape[1], T.shape[1]), np.float32), X.T @ T
    scale = 1 / (np.asarray(X.multiply(X).sum(0)).ravel() + ridge)[:, None]
    Z = scale * R
    P, rz = Z.copy(), (R * Z).sum(0)
    for _ in range(steps):
        Q = apply(P)
        a = rz / ((P * Q).sum(0) + 1e-12)
        W, R = W + a * P, R - a * Q
        Z = scale * R
        new = (R * Z).sum(0)
        P, rz = Z + new / (rz + 1e-12) * P, new
    return W


def level(x):
    return x / jnp.sqrt((x * x).mean(-1, keepdims=True) + 1e-6)


def forward(p, x, mask, heads):
    """Same arithmetic as `semantic.Encoder.encode`."""
    h = p["pieces"][x]
    batch, length, d = h.shape
    split = lambda a: (level(h) @ p[a]).reshape(batch, length, heads, -1).transpose(0, 2, 1, 3)
    near = jnp.clip(jnp.arange(length)[None] - jnp.arange(length)[:, None], -4, 4) + 4
    a = split("query") @ split("key").transpose(0, 1, 3, 2) / np.sqrt(d / heads) + p["near"][near].transpose(2, 0, 1)[None]
    a = jax.nn.softmax(jnp.where(mask[:, None, None, :] > 0, a, -1e9), -1)
    h = h + (a @ split("value")).transpose(0, 2, 1, 3).reshape(batch, length, d) @ p["join"]
    h = h + jax.nn.relu(level(h) @ p["widen"]) @ p["narrow"]
    w = jnp.exp(jnp.clip((level(h) @ p["weight"])[..., 0], -5, 5)) * mask
    y = (h * w[..., None]).sum(1) / w.sum(1, keepdims=True) @ p["output"]
    return y / jnp.sqrt((y * y).sum(-1, keepdims=True) + 1e-8)


def pack(M, bits):
    """One scale per row. Eight bits, or four with two values per byte."""
    top = np.abs(M).max(1, keepdims=True) + 1e-9
    if bits == 8:
        body = np.round(M / top * 127).astype(np.int8)
    else:
        q = (np.round(M / top * 7).astype(np.int8) + 8).astype(np.uint8)
        body = q[:, 0::2] | (q[:, 1::2] << 4)
    scale = (top / (127 if bits == 8 else 7)).astype("<f4")
    return b"".join(scale[n].tobytes() + body[n].tobytes() for n in range(len(M)))


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--model", required=True)
    p.add_argument("--texts", required=True)
    p.add_argument("--cache", required=True, help="output of the full model for the texts; computed if it does not exist")
    p.add_argument("--asks", help="JSON list with 1 for each text that is a request: they are seen twice as often")
    p.add_argument("--dimensions", type=int, default=192)
    p.add_argument("--heads", type=int, default=6)
    p.add_argument("--least", type=int, default=3, help="times a piece must appear")
    p.add_argument("--rounds", type=int, default=10)
    o = p.parse_args()
    d, rng = o.dimensions, np.random.default_rng(0)
    texts, teacher = json.loads(Path(o.texts).read_text("utf-8")), build_vectors.Teacher(o.model)
    if not Path(o.cache).exists():
        np.save(o.cache, np.concatenate([teacher(texts[a:a + 4096], "query: ", limit=128).astype(np.float16) for a in range(0, len(texts), 4096)]))
    Y = np.load(o.cache).astype(np.float32)
    assert len(Y) == len(texts)
    mean = Y.mean(0)
    Y = (Y - mean) / np.linalg.norm(Y - mean, axis=1, keepdims=True)

    # Lower-case pieces of the full model that the texts use, split exactly as the client will.
    full = {q: v for q, v in json.loads((Path(o.model) / "tokenizer.json").read_text("utf-8"))["model"]["vocab"]
            if q == q.lower() and not q.startswith("<") and not set("\t\n\r\x0b\x0c\x1c\x1d\x1e\x85\u2028\u2029") & set(q)}

    def splitter(scores):
        longest, memo = max(map(len, scores)), {}

        def split(text):
            out = []
            for w in semantic.WORD.findall(text.lower()):
                if w not in memo:
                    memo[w] = semantic.segment(w[:60], scores, longest)
                out += memo[w]
            return out
        return split
    split = splitter(full)
    count = collections.Counter(q for t in texts for q in split(t))
    scores = {q: full[q] for q, n in count.items() if n >= o.least}
    scores.update({q: full[q] for q in full if len(q) == 1 and (q.isalnum() or q == "\u2581")})
    pieces = sorted(scores)
    row, split = {q: n for n, q in enumerate(pieces)}, splitter(scores)
    ids = [[row[q] for q in split(t)][:semantic.LONGEST] for t in texts]
    print(f"{len(texts)} texts, {len(pieces)} pieces", flush=True)

    # Start: linear solution on the main directions of the target space.
    r = [n for n, z in enumerate(ids) for _ in z]
    X = sparse.csr_matrix(([1 / len(z) for z in ids for _ in z], (r, [i for z in ids for i in z])), (len(ids), len(pieces)), dtype=np.float32)
    basis = np.linalg.eigh(Y.T @ Y / len(Y))[1][:, ::-1][:, :d].astype(np.float32)
    W = solve(X, Y @ basis, .1)
    draw = lambda a, b, s=1.: (rng.normal(0, s / np.sqrt(a), (a, b))).astype(np.float32)
    P = {"pieces": W / W.std() * .5, "query": draw(d, d), "key": draw(d, d), "value": draw(d, d), "join": draw(d, d, .1),
         "near": np.zeros((9, o.heads), np.float32), "widen": draw(d, 2 * d), "narrow": draw(2 * d, d, .1),
         "weight": np.zeros((d, 1), np.float32), "output": basis.T}

    def loss(p, x, mask, y):
        z = forward(p, x, mask, o.heads)
        target, guess = y @ y.T * 20, z @ y.T * 20  # also the order in which it finds the others
        order = (jax.nn.softmax(target) * (jax.nn.log_softmax(target) - jax.nn.log_softmax(guess))).sum(-1).mean()
        return (1 - (z * y).sum(-1)).mean() + .1 * order

    @jax.jit
    def step(p, m, v, x, mask, y, t, rate):
        g = jax.grad(loss)(p, x, mask, y)
        m = jax.tree.map(lambda a, b: .9 * a + .1 * b, m, g)
        v = jax.tree.map(lambda a, b: .99 * a + .01 * b * b, v, g)
        return jax.tree.map(lambda w, a, b: w - rate * (a / (1 - .9 ** t)) / (jnp.sqrt(b / (1 - .99 ** t)) + 1e-8), p, m, v), m, v

    check = jax.jit(lambda p, x, mask, y: (forward(p, x, mask, o.heads) * y).sum(-1))

    def batch(rows):
        width = next(w for w in WIDTHS if w >= max(len(ids[i]) for i in rows))
        x, mask = np.zeros((len(rows), width), np.int32), np.zeros((len(rows), width), np.float32)
        for n, i in enumerate(rows):
            x[n, :len(ids[i])], mask[n, :len(ids[i])] = ids[i], 1
        return x, mask, Y[rows]
    useful = np.array([i for i, z in enumerate(ids) if z])
    held, train = useful[useful % 100 == 0], useful[useful % 100 != 0]
    asks = json.loads(Path(o.asks).read_text()) if o.asks else [0] * len(texts)
    odds = np.array([2. if asks[i] else .5 if " " not in texts[i] else 1. for i in train])
    odds /= odds.sum()
    size, t, start = 512, 0, time.time()
    total = len(train) // size * o.rounds
    m, v = (jax.tree.map(jnp.zeros_like, P) for _ in range(2))
    for n in range(o.rounds):
        drawn, batches = rng.choice(train, len(train), p=odds), []
        for a in range(0, len(drawn), size * 40):  # similar lengths together
            some = drawn[a:a + size * 40]
            some = some[np.argsort([len(ids[i]) for i in some])]
            batches += [some[b:b + size] for b in range(0, len(some) - size + 1, size)]
        for b in rng.permutation(len(batches)):
            t += 1
            rate = 2e-3 * min(1, t / 200) * max(.03, (1 + np.cos(np.pi * min(1, t / total))) / 2)
            P, m, v = step(P, m, v, *batch(batches[b]), t, rate)
        cosine = float(np.concatenate([np.asarray(check(P, *batch(held[a:a + 500]))) for a in range(0, len(held), 500)]).mean())
        print(f"round {n + 1}: cosine {cosine:.3f}, {time.time() - start:.0f} s", flush=True)

    P = {k: np.asarray(x) for k, x in P.items()}
    passages = teacher(build_vectors.wanted()[0], "passage: ")
    folder = semantic.FOLDER
    (folder / "encoder.bin").write_bytes(pack(P["pieces"], 4) + b"".join(pack(P[k].T, 8) for k in semantic.LAYERS))
    (folder / "pieces.tsv").write_bytes("".join(f"{x}\t{scores[x]:.4f}\n" for x in pieces).encode("utf-8"))
    (folder / "encoder.json").write_text(json.dumps({"dimensions": d, "heads": o.heads, "output": Y.shape[1], "pieces": len(pieces),
        "near": [[round(float(x), 5) for x in r] for r in P["near"]], "weight": [round(float(x), 5) for x in P["weight"][:, 0]],
        "mean": [round(float(x), 6) for x in mean], "passage_mean": [round(float(x), 6) for x in passages.mean(0)], "texts": len(texts), "cosine_with_teacher": round(cosine, 3),
        "teacher": "intfloat/multilingual-e5-small, int8 ONNX", "teacher_sha256": build_vectors.DIGESTS["model_quantized.onnx"]}) + "\n", "utf-8")


if __name__ == "__main__":
    main()
