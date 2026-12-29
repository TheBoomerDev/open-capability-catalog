#!/usr/bin/env python3
"""Checks that each quote is literally in its source, says where, and shows what was changed.

QUOTES is a report (.md, .txt: what is between quotation marks and the lines that start with >) or data (.json, .jsonl,
.csv, .tsv: the field named by --field, wherever it is). SOURCES are text files or folders. For a PDF: pdftotext -layout.
"""
import argparse
import csv
import difflib
import html
import json
import re
import sys
import unicodedata
from pathlib import Path

DATA = (".json", ".jsonl", ".ndjson", ".csv", ".tsv")
TEXT = (".txt", ".md", ".markdown", ".html", ".htm", ".xml", ".rst", ".srt", ".vtt", ".json", ".csv", ".tsv", ".log")
SAME = {**dict.fromkeys("“”„‟«»″", '"'), **dict.fromkeys("‘’‚‛`´′", "'"), **dict.fromkeys("‐‑‒–—―−", "-")}
CUT = re.compile(r"[-\u2010\u00ad][ \t]*\r?\n[ \t]*(?=[^\W\d_])")  # a word divided at the end of a line
GAP = re.compile(r"\s*(?:\[\s*(?:…|\.{3,})\s*\]|\(\s*(?:…|\.{3,})\s*\)|…|\.{3,}|\[[^\]\n]{0,80}\])\s*")
WORD = re.compile(r"\w+(?:[.,:/'-]\w+)*%?")
QUOTED = re.compile(r"“([^“”]+)”|«([^«»]+)»|„([^“”„]+)[“”]|\"([^\"]+)\"")
NOT = set("not no never nor neither without unless except cannot can't don't won't shan't isn't nunca jamás jamas ni sin salvo excepto tampoco ningún ninguna ningun ne pas sans não nao nem sem".split())
FILLER = "\u00ad"  # skipped when reading, so what is before a place does not move


def fail(text):
    sys.exit(f"error: {text}")


def read(path):
    if path.stat().st_size > 30 * 2**20:
        fail(f"{path} is over 30 MB")
    raw = path.read_bytes()
    if b"\0" in raw[:4096] or raw[:4] in (b"%PDF", b"PK\3\4"):
        fail(f"{path} is not text: convert it first (for a PDF, pdftotext -layout)")
    return raw.decode("utf-8-sig", "replace")


def visible(text):
    """The text of a web page, with each character still in its place."""
    blank = lambda m: re.sub(r"[^\n]", " ", m[0])
    text = re.sub(r"(?is)<(script|style)\b.*?</\1\s*>|<!--.*?-->|<[^>]+>", blank, text)
    return re.sub(r"&#?\w+;", lambda m: (html.unescape(m[0]) + FILLER * len(m[0]))[: len(m[0])], text)


def plain(text, keep=False):
    """(the text with one kind of space, quote and dash; where each character was). `keep`: the hyphen of a divided word."""
    out, at, i = [], [], 0
    while i < len(text):
        c = text[i]
        if c in "-\u2010\u00ad" and out and out[-1].isalpha() and (m := CUT.match(text, i)):
            if keep:
                out.append("-")
                at.append(i)
            i = m.end()
            continue
        if c.isspace():
            if out and out[-1] != " ":
                out.append(" ")
                at.append(i)
        elif c not in "\u00ad\u200b\ufeff":
            for x in SAME.get(c) or (c if c < "\x80" else unicodedata.normalize("NFKC", c)):
                out.append(x)
                at.append(i)
        i += 1
    return "".join(out), at


class Source:
    def __init__(self, path):
        self.path, text = path, read(path)
        self.text = visible(text) if path.suffix.lower() in (".html", ".htm", ".xml") else text
        self.forms = [plain(self.text), plain(self.text, True)] if CUT.search(self.text) else [plain(self.text)]
        self.low = [f[0].casefold() if len(f[0].casefold()) == len(f[0]) else f[0].lower() for f in self.forms]
        self.words, self.index = None, {}

    def place(self, at):
        before = self.text[:at]
        line = before[before.rfind("\f") + 1:].count("\n") + 1
        page = f" page {before.count(chr(12)) + 1}, line " if "\f" in self.text else ":"
        return f"{self.path.as_posix()}{page}{line}"

    def literal(self, parts, low=False):
        """(where, distance between its pieces) with the pieces in order and as close as they can be."""
        best = None
        for (body, at), small in zip(self.forms, self.low):
            body, first = (small if low else body), -1
            for _ in range(200):
                first = body.find(parts[0], first + 1)
                if first < 0:
                    break
                end, away = first + len(parts[0]), 0
                for p in parts[1:]:
                    k = body.find(p, end)
                    if k < 0:
                        break
                    end, away = k + len(p), max(away, k - end)
                else:
                    if best is None or away < best[1]:
                        best = at[first], away
                    if len(parts) == 1:
                        break
        return best

    def closest(self, words):
        """(share of the words found, where, words of the source, passage) of what resembles it most."""
        if self.words is None:
            body, at = self.forms[0]
            self.words = [(m[0], at[m.start()], at[m.end() - 1] + 1) for m in WORD.finditer(body)]
            for n, (w, *_) in enumerate(self.words):
                self.index.setdefault(w.casefold(), []).append(n)
        votes = {}
        for i, w in enumerate(words):
            places = self.index.get(w.casefold(), ())
            for n in places if len(places) < 3000 else ():
                votes[n - i] = votes.get(n - i, 0) + 1 / (1 + len(places))
        best = (0, None, [], "")
        low = [w.casefold() for w in words]
        for start in sorted(votes, key=lambda s: (-votes[s], s))[:12]:
            a = max(0, start - 4)
            window = self.words[a:start + len(words) + 6 + len(words) // 4]
            blocks = [b for b in difflib.SequenceMatcher(None, low, [w.casefold() for w, *_ in window], autojunk=False).get_matching_blocks() if b.size]
            share = sum(b.size for b in blocks) / len(words)
            if blocks and share > best[0]:
                span = window[max(0, blocks[0].b - blocks[0].a):blocks[-1].b + blocks[-1].size + len(words) - blocks[-1].a - blocks[-1].size]
                best = share, span[0][1], [w for w, *_ in span], " ".join(self.text[span[0][1]:span[-1][2]].replace(FILLER, "").split())
        return best


def changes(mine, theirs):
    out, said = [], set()
    low = lambda ws: [w.casefold() for w in ws]
    for op, a, b, c, d in difflib.SequenceMatcher(None, low(mine), low(theirs), autojunk=False).get_opcodes():
        if op != "equal":
            one, two = " ".join(mine[a:b]), " ".join(theirs[c:d])
            out.append(f"“{two}” became “{one}”" if one and two else f"adds “{one}”" if one else f"leaves out “{two}”")
            touched = low(mine[a:b]) + low(theirs[c:d])
            said |= {"a number"} if any(ch.isdigit() for w in touched for ch in w) else set()
            said |= {"a negation"} if NOT & set(touched) else set()
    return out, sorted(said)


def judge(quote, sources, apart):
    parts = [p for p in (plain(x)[0].strip(" \"'") for x in GAP.split(quote)) if WORD.search(p)]
    if not parts:
        return {"status": "absent", "note": "it has no words"}
    for low in (False, True):
        found = [(s.literal([p.casefold() if len(p.casefold()) == len(p) else p.lower() for p in parts] if low else parts, low), s) for s in sources]
        found = sorted(((x[1], n, x[0], s) for n, (x, s) in enumerate(found) if x), key=lambda x: x[:3])
        if found:
            away, _, at, s = found[0]
            out = {"status": "near" if low else "literal", "where": s.place(at), "at": at}
            if low:
                out["note"] = "only the capitals differ"
            if away > apart:
                out.update(status="stitched", note=f"its pieces are {away} characters apart in the source")
            return out
    words = WORD.findall(" ".join(parts))
    share, _, at, theirs, passage, s = max(((x[0], -n, *x[1:], s) for n, s in enumerate(sources) for x in [s.closest(words)]), key=lambda x: x[:2])
    if at is None or share < .6:
        return {"status": "absent", **({"note": f"the closest passage has {share:.0%} of its words, at {s.place(at)}"} if at is not None and share >= .3 else {})}
    what, matters = changes(words, theirs)
    if not what:
        return {"status": "near", "where": s.place(at), "at": at, "note": "only the punctuation differs"}
    return {"status": "altered", "where": s.place(at), "at": at, "changes": what, "source": passage, **({"matters": matters} if matters else {})}


def walk(value, field, inside, path="$"):
    if isinstance(value, dict):
        if isinstance(value.get(field), str):
            yield path, value[field], str(value.get(inside) or "") if inside else ""
        for k, v in value.items():
            yield from walk(v, field, inside, f"{path}.{k}")
    elif isinstance(value, list):
        for n, v in enumerate(value):
            yield from walk(v, field, inside, f"{path}[{n}]")


def quotes(path, field, inside):
    text, kind = read(path), path.suffix.lower()
    name = path.as_posix()
    try:
        if kind == ".json":
            return [(f"{name} {p}", q, s) for p, q, s in walk(json.loads(text), field, inside)]
        if kind in (".jsonl", ".ndjson"):
            return [(f"{name}:{n}", q, s) for n, row in enumerate(text.splitlines(), 1) if row.strip() for _, q, s in walk(json.loads(row), field, inside)]
        if kind in (".csv", ".tsv"):
            rows = csv.DictReader(text.splitlines(True), delimiter="\t" if kind == ".tsv" else max(",;", key=text.split("\n", 1)[0].count))
            return [(f"{name} row {n}", r[field], r.get(inside) or "" if inside else "") for n, r in enumerate(rows, 1) if r.get(field)]
    except ValueError as e:
        fail(f"{path} cannot be read: {e}")
    text = re.sub(r"(?ms)^(```|~~~).*?^\1", lambda m: re.sub(r"[^\n]", " ", m[0]), text)
    out = [(m.start(), " ".join(re.sub(r"^[ \t]*>[ \t]?", "", row) for row in m[0].splitlines())) for m in re.finditer(r"(?m)(?:^[ \t]*>.*\n?)+", text)]
    rest = re.sub(r"(?m)^[ \t]*>.*$", lambda m: " " * len(m[0]), text)
    for block in re.finditer(r"(?:[^\n]*\S[^\n]*\n?)+", rest):
        out += [(block.start() + m.start(), next(g for g in m.groups() if g)) for m in QUOTED.finditer(block[0])]
    clean = lambda q: re.sub(r"\*\*|__|(?<!\w)[*_](?=\w)|(?<=\w)[*_](?!\w)", "", q)
    return [(f"{name}:{text.count(chr(10), 0, at) + 1}", clean(q), "") for at, q in sorted(out)]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("quotes", type=Path)
    p.add_argument("sources", type=Path, nargs="+")
    p.add_argument("--field", default="quote", help="in data, the field that holds the quote (default: quote)")
    p.add_argument("--in", dest="inside", help="in data, the field that names its source file: it is looked for only there")
    p.add_argument("--min-words", type=int, default=4, help="shorter ones, in a report, are taken for a term and not checked")
    p.add_argument("--apart", type=int, default=1000, help="how far the two sides of an ellipsis may be, in characters")
    p.add_argument("--all", action="store_true", help="also where each literal quote is")
    p.add_argument("--json", action="store_true")
    p.add_argument("--strict", action="store_true", help="exit code 1 if any is altered, stitched or absent")
    a = p.parse_args()
    files = []
    for x in [a.quotes, *a.sources]:
        if not x.exists():
            fail(f"{x} does not exist")
    for x in a.sources:
        files += sorted(f for f in x.rglob("*") if f.is_file() and f.suffix.lower() in TEXT) if x.is_dir() else [x]
    sources = [Source(f) for f in files if f.resolve() != a.quotes.resolve()]
    if not sources:
        fail("there is no source to look in")
    found = quotes(a.quotes, a.field, a.inside)
    report = a.quotes.suffix.lower() not in DATA
    checked = [x for x in found if not report or len(WORD.findall(x[1])) >= a.min_words]
    rows = []
    for where, quote, only in checked:
        mine = [s for s in sources if not only or s.path.as_posix() == only or s.path.name == only or s.path.stem == only]
        rows.append({"quote": " ".join(quote.split()), "from": where, **(judge(quote, mine, a.apart) if mine else {"status": "absent", "note": f"its source, {only}, was not given"})})
    if a.json:
        print(json.dumps(rows, ensure_ascii=False, indent=1))
    else:
        count = {k: sum(r["status"] == k for r in rows) for k in ("literal", "near", "altered", "stitched", "absent")}
        print(f"{len(rows)} quotes, {len(sources)} sources: " + ", ".join(f"{n} {k}" for k, n in count.items() if n or k == "literal"))
        if len(found) > len(checked):
            print(f"{len(found) - len(checked)} of fewer than {a.min_words} words, not checked")
        for r in sorted(rows, key=lambda r: ("absent", "altered", "stitched", "near", "literal").index(r["status"])):
            if r["status"] == "literal" and not a.all:
                continue
            short = r["quote"] if len(r["quote"]) <= 160 else r["quote"][:159] + "…"
            print(f"\n{r['status']}  {r['from']}  “{short}”")
            if r.get("where"):
                print(f"  in {r['where']}" + (f": “{r['source']}”" if r.get("source") else ""))
            for line in [*r.get("changes", [])[:8], *([r["note"]] if r.get("note") else []), *([f"it changes {' and '.join(r['matters'])}"] if r.get("matters") else [])]:
                print(f"  {line}")
    sys.exit(1 if a.strict and any(r["status"] in ("altered", "stitched", "absent") for r in rows) else 0)


main()
