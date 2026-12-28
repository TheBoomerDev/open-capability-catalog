"""Meaning-based comparison with the standard library alone.

A small encoder, distilled from multilingual-e5-small, turns a query into a vector. The texts of the catalogue were encoded with the full model, and are found by the digest of their content. A
text without a stored vector is encoded with the small one, so adding a Capability never requires the model.
Built by `tools/train_encoder.py` and `tools/build_vectors.py`. See `search/README.md`.
"""
import array
import hashlib
import json
import math
import operator
import re
from pathlib import Path

FOLDER = Path(__file__).resolve().parent.parent / "search"
WORD = re.compile(r"[^\W_]+|[^\w\s]", re.U)
KEY = 8  # bytes of the digest that identify a text
LONGEST = 48  # pieces of a text that count
LAYERS = ("query", "key", "value", "join", "widen", "narrow", "output")


def key(text):
    return hashlib.sha256(text.encode("utf-8")).digest()[:KEY]


def segment(word, scores, longest):
    """Most likely split of a word into known pieces."""
    t = "\u2581" + word
    n = len(t)
    best, back = [0.0] + [-1e9] * n, [0] * (n + 1)
    for end in range(1, n + 1):
        for start in range(max(0, end - longest), end):
            v = scores.get(t[start:end], -25.0 if end - start == 1 else None)
            if v is not None and best[start] + v > best[end]:
                best[end], back[end] = best[start] + v, start
    out, end = [], n
    while end:
        out.append(t[back[end]:end])
        end = back[end]
    return [p for p in reversed(out) if p in scores]


def unit(v):
    n = math.sqrt(sum(x * x for x in v)) or 1.0
    return [x / n for x in v]


def level(v):
    n = math.sqrt(sum(x * x for x in v) / len(v) + 1e-6)
    return [x / n for x in v]


def _dot(a, b):
    return sum(map(operator.mul, a, b))


dot = getattr(math, "sumprod", _dot)  # Python 3.12 has it, twice as fast


class Encoder:
    """One vector per piece, one attention layer, one small network and a weighted mean."""

    def __init__(self, folder=FOLDER):
        m = self.meta = json.loads((folder / "encoder.json").read_text("utf-8"))
        self.scores, self.row = {}, {}
        for n, line in enumerate((folder / "pieces.tsv").read_text("utf-8").split("\n")[:-1]):
            piece, score = line.split("\t")
            self.scores[piece], self.row[piece] = float(score), n
        self.longest = max(map(len, self.scores))
        self.table = (folder / "encoder.bin").read_bytes()
        d = self.dim = m["dimensions"]
        self.stride = 4 + d // 2  # scale as float32, then two values per byte
        # The layers, transposed: each row holds the weights of one output.
        at, shapes = self.stride * m["pieces"], {"widen": (2 * d, d), "narrow": (d, 2 * d), "output": (m["output"], d)}
        self.layers, body = {}, memoryview(self.table).cast("b")
        for k in LAYERS:
            rows, width = shapes.get(k, (d, d))
            self.layers[k] = [(_float(self.table[a:a + 4]), body[a + 4:a + 4 + width].tolist()) for a in range(at, at + rows * (4 + width), 4 + width)]
            at += rows * (4 + width)

    def pieces(self, text):
        return [p for w in WORD.findall(text.lower()) for p in segment(w[:60], self.scores, self.longest)]

    def piece(self, p):
        a = self.row[p] * self.stride
        s = _float(self.table[a:a + 4])
        return [s * x for b in self.table[a + 4:a + self.stride] for x in _NIBBLES[b]]

    def apply(self, layer, v):
        return [s * dot(w, v) for s, w in self.layers[layer]]

    def encode(self, text):
        """Unit vector, or None if nothing in the text is known."""
        h = [self.piece(p) for p in self.pieces(text[:2000])[:LONGEST]]
        if not h:
            return None
        heads, d = self.meta["heads"], self.dim
        size, near, flat = d // heads, self.meta["near"], [level(v) for v in h]
        q, k, v = ([self.apply(x, f) for f in flat] for x in ("query", "key", "value"))
        for i in range(len(h)):
            mixed = []
            for n in range(heads):
                a, b = n * size, (n + 1) * size
                w = [dot(q[i][a:b], k[j][a:b]) / math.sqrt(size) + near[max(-4, min(4, j - i)) + 4][n] for j in range(len(h))]
                top = max(w)
                w = [math.exp(x - top) for x in w]
                total = sum(w)
                w = [x / total for x in w]
                mixed += [dot(w, column) for column in zip(*(y[a:b] for y in v))]
            h[i] = [a + b for a, b in zip(h[i], self.apply("join", mixed))]
        weights = []
        for i, x in enumerate(h):
            wide = [max(0.0, y) for y in self.apply("widen", level(x))]
            h[i] = [a + b for a, b in zip(x, self.apply("narrow", wide))]
            weights.append(math.exp(max(-5, min(5, dot(level(h[i]), self.meta["weight"])))))
        total = sum(weights)
        return unit(self.apply("output", [dot(weights, column) / total for column in zip(*h)]))


def _float(b):
    a = array.array("f")
    a.frombytes(bytes(b))
    if _BIG:
        a.byteswap()
    return a[0]


_BIG = array.array("H", [1]).tobytes() == b"\x00\x01"
_NIBBLES = [((b & 15) - 8, (b >> 4) - 8) for b in range(256)]


class Vectors:
    """Vectors of the catalogue, by digest of the text: one signed byte per dimension, after how easily each one
    resembles anything at all, which is discounted so that no text comes up for every query."""

    def __init__(self, encoder, folder=FOLDER):
        self.encoder, dim = encoder, encoder.meta["output"]
        data = (folder / "vectors.bin").read_bytes()
        stride = KEY + 2 + dim
        body = memoryview(data).cast("b")
        self.known = {data[a:a + KEY]: (body[a + KEY + 2:a + stride], int.from_bytes(data[a + KEY:a + KEY + 2], "little", signed=True) / 10000)
                      for a in range(0, len(data), stride)}

    def of(self, text):
        """(vector, factor that makes it a unit vector, discount)"""
        v, discount = self.known.get(key(text), (None, 0))
        if v is None:
            w = self.encoder.encode(text) or [0.0] * self.encoder.meta["output"]
            top = max(map(abs, w)) or 1.0
            v = [round(127 * x / top) for x in w]
        return v, 1 / (math.sqrt(dot(v, v)) or 1.0), discount


def similarity(query, vector):
    v, factor, discount = vector
    return dot(query, v) * factor - discount


def purpose_text(cap):
    return f"{cap['name']}: {cap['purpose']}"[:600]


def local_texts(cap):
    return [x["purpose"][:600] for x in cap.get("locales", {}).values()]
