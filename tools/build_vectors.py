#!/usr/bin/env python3
"""Encodes with the full model the texts of the catalogue that have no vector yet, and drops the ones no longer used.

  python tools/build_vectors.py --model FOLDER     # model_quantized.onnx and tokenizer.json of multilingual-e5-small
  python tools/build_vectors.py --missing          # how many texts rely on the small encoder; needs nothing installed

Needs numpy, onnxruntime and tokenizers<1. The model is only read as data and its digest is checked. It is not needed to
use the catalogue or to add a Capability: until someone runs this, new texts use the small encoder, which is less precise.
"""
import argparse, hashlib, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import professions, semantic, taxonomy

DIGESTS = {"model_quantized.onnx": "f80102d3f2a1229f387d3c81909990d8945513e347b0eab049f7de3c6f98c193",
           "tokenizer.json": "0b44a9d7b51c3c62626640cda0e2c2f70fdacdc25bbbd68038369d14ebdf4c39"}


class Teacher:
    def __init__(self, folder):
        import numpy, onnxruntime
        from tokenizers import Tokenizer
        folder = Path(folder)
        for name, digest in DIGESTS.items():
            if hashlib.sha256((folder / name).read_bytes()).hexdigest() != digest:
                sys.exit(f"{name} is not the expected file")
        self.np, self.tokens = numpy, Tokenizer.from_file(str(folder / "tokenizer.json"))
        self.session = onnxruntime.InferenceSession(str(folder / "model_quantized.onnx"))
        self.inputs = [i.name for i in self.session.get_inputs()]

    def __call__(self, texts, prefix, batch=64, limit=160):
        np = self.np
        out = np.zeros((len(texts), 384), np.float32)
        order = sorted(range(len(texts)), key=lambda i: len(texts[i]))
        for a in range(0, len(order), batch):
            rows = order[a:a + batch]
            ids = [e.ids[:limit] for e in self.tokens.encode_batch([prefix + texts[i] for i in rows])]
            width = max(map(len, ids))
            x = np.array([i + [1] * (width - len(i)) for i in ids])
            mask = np.array([[1] * len(i) + [0] * (width - len(i)) for i in ids])
            feed = {"input_ids": x, "attention_mask": mask, "token_type_ids": np.zeros_like(x)}
            h = self.session.run(None, {k: feed[k] for k in self.inputs})[0]
            v = (h * mask[..., None]).sum(1) / mask.sum(1, keepdims=True)
            out[rows] = v / np.linalg.norm(v, axis=1, keepdims=True)
        return out


def wanted():
    """Texts that search compares, by group: purposes, purposes in other languages, and the needs: of routes, of professions and of their jobs, as people ask for them."""
    caps = json.loads((ROOT / "index.json").read_text("utf-8"))["capabilities"]
    needs = taxonomy.routes((ROOT / "map/routes.scm").read_text("utf-8"))
    return [[semantic.purpose_text(c) for c in caps], [x for c in caps for x in semantic.local_texts(c)],
            list(dict.fromkeys([*(s for ss in needs.values() for s in ss), *professions.job_texts(), *(t for texts, _ in professions.asked() for t in texts)]))]


def missing():
    known = semantic.Vectors(semantic.Encoder()).known
    return [t for texts in wanted() for t in texts if semantic.key(t) not in known]


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--model")
    p.add_argument("--missing", action="store_true")
    p.add_argument("--all", action="store_true", help="encode everything again, after training the encoder")
    o = p.parse_args()
    if o.missing or not o.model:
        print(f"{len(missing())} texts without a vector of the full model")
        return
    import numpy as np
    teacher, encoder = Teacher(o.model), semantic.Encoder()
    file, mean = semantic.FOLDER / "vectors.bin", np.array(encoder.meta["mean"], np.float32)
    size = encoder.meta["output"]
    old = {} if o.all else {k: np.array(v, np.int8) for k, (v, _) in semantic.Vectors(encoder).known.items()}
    unit = lambda v: v / np.linalg.norm(v, axis=1, keepdims=True)
    # A text that resembles a thousand unrelated sentences more than its peers do is discounted by half of the excess.
    background = unit(teacher(json.loads((semantic.FOLDER / "background.json").read_text("utf-8")), "query: ") - mean)
    rows, made = {}, 0
    for texts, prefix in zip(wanted(), ("passage: ", "passage: ", "query: ")):
        texts = list(dict.fromkeys(texts))
        new = [t for t in texts if semantic.key(t) not in old]
        made += len(new)
        if new:
            v = unit(teacher(new, prefix) - (mean if prefix == "query: " else np.array(encoder.meta["passage_mean"], np.float32)))
            old.update(zip(map(semantic.key, new), np.round(v / np.abs(v).max(1, keepdims=True) * 127).astype(np.int8)))
        group = np.stack([old[semantic.key(t)] for t in texts])
        likeness = np.sort(background @ unit(group.astype(np.float32)).T, 0)[-10:].mean(0)
        discount = np.round((likeness - likeness.mean()) / 2 * 10000).astype("<i2")
        for t, v, x in zip(texts, group, discount):
            rows.setdefault(semantic.key(t), x.tobytes() + v.tobytes())
    assert all(len(r) == size + 2 for r in rows.values())
    file.write_bytes(b"".join(k + rows[k] for k in sorted(rows)))
    print(f"{made} encoded, {len(rows)} in total")


if __name__ == "__main__":
    main()
