#!/usr/bin/env python3
"""Columns of a data file: type, empty cells, distinct values, range, mean and most frequent values."""
import argparse
import csv
import io
import json
import re
import statistics
import sys
from collections import Counter
from pathlib import Path

csv.field_size_limit(1 << 24)


COMMA = re.compile(r"-?(?:\d{1,3}(?:\.\d{3})+|\d+),\d+")  # 10,50 or 1.234,50
GROUPED = re.compile(r"-?[1-9]\d{0,2}(?:\.\d{3})+")  # 1.250, which is 1250 in half the world and 1.25 in the other half


def cell(v, decimal="."):
    v = v.strip()
    if decimal == ",":
        if COMMA.fullmatch(v) or GROUPED.fullmatch(v):
            v = v.replace(".", "").replace(",", ".")
        elif "." in v:
            return v
    if re.fullmatch(r"-?(?:0|[1-9]\d*)", v) and len(v) < 16:
        return int(v)
    if re.fullmatch(r"-?(?:0|[1-9]\d*)\.\d+", v) and len(v) < 18:
        return float(v)
    return v if v else None


def settle(names, rows, decimal, typed=False):
    """(columns, rows, {column: a value of it} for the ones kept as text because they can be misread).

    A column whose numbers have a decimal comma, or whose points could also separate thousands, is not a number until
    somebody who knows the file says it with `decimal`. One with 10.5 or 0.125 has already said it: there, a point marks
    decimals. What came `typed`, as in JSON, is only read again if it is one of the first."""
    odd, point = {}, set()
    for i, name in enumerate(names):
        text = [r[i] for r in rows if r[i] and isinstance(r[i], str)]
        comma, grouped = (max(filter(x.fullmatch, text), key=lambda v: v.count("."), default=None) for x in (COMMA, GROUPED))
        if any(re.fullmatch(r"-?\d+\.\d+", v) and not GROUPED.fullmatch(v) for v in text):
            point.add(name)
        elif (comma or grouped) and all(re.fullmatch(r"-?\d+", v) or COMMA.fullmatch(v) or GROUPED.fullmatch(v) for v in text):
            odd[name] = comma or grouped
    kept = {n: v for n, v in odd.items() if decimal is None or decimal == "." and ("," in v or v.count(".") > 1)}
    read = lambda n, v: v if not isinstance(v, str) or n in kept or typed and n not in odd else cell(v, "." if n in point else decimal or ".")
    return names, [[read(n, v) for n, v in zip(names, r)] for r in rows], kept


def how(value):
    """What to say of a column kept as text."""
    if "," in value or value.count(".") > 1:
        return f"with {'a decimal comma' if ',' in value else 'points between the thousands'}: --decimal , reads them as numbers"
    return f"because {value} can be {value.replace('.', '')} (--decimal ,) or {float(value)} (--decimal .)"


def load(path, decimal=None):
    """What `settle` gives for a CSV, TSV, JSON list or JSON lines file. Codes with leading zeros stay as text."""
    raw = Path(path).read_bytes()
    try:
        body = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        body = raw.decode("cp1252", "replace")
    ending = Path(path).suffix.lower()
    if ending in (".json", ".jsonl", ".ndjson"):
        data = json.loads(body) if ending == ".json" else [json.loads(r) for r in body.splitlines() if r.strip()]
        if isinstance(data, dict):
            data = next((v for v in data.values() if isinstance(v, list)), [data])
        data = data if isinstance(data, list) else [data]
        data = [d if isinstance(d, dict) else {"value": d} for d in data]
        names = list(dict.fromkeys(k for d in data for k in d))
        flat = lambda v: json.dumps(v, ensure_ascii=False) if isinstance(v, (dict, list)) else v
        return settle(names, [[flat(d.get(k)) for k in names] for d in data], decimal, typed=True)
    first = body.split("\n", 1)[0]
    mark = "\t" if ending == ".tsv" else max(",;\t|", key=first.count)
    rows = [r for r in csv.reader(io.StringIO(body), delimiter=mark) if r]
    if not rows:
        raise ValueError("the file is empty")
    names, seen = [], {}
    for i, n in enumerate(rows[0]):
        n = n.strip() or f"column{i + 1}"
        seen[n.lower()] = seen.get(n.lower(), 0) + 1
        names.append(n if seen[n.lower()] == 1 else f"{n}_{seen[n.lower()]}")
    width = len(names)
    for n, r in enumerate(rows[1:], 2):
        if any(v.strip() for v in r[width:]):
            raise ValueError(f"row {n} has {len(r)} fields and the header {width}: fix the file, or the extra ones would be lost ({'; '.join(r)[:80]})")
    return settle(names, [[v.strip() or None for v in (r + [""] * width)[:width]] for r in rows[1:]], decimal)


def kind(values):
    if not values:
        return "empty"
    if all(isinstance(v, bool) for v in values):
        return "boolean"
    if all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in values):
        return "integer" if all(isinstance(v, int) for v in values) else "number"
    if all(isinstance(v, str) and re.match(r"\d{4}-\d\d-\d\d(?:[T ]|$)", v) for v in values):
        return "date"
    return "text" if all(isinstance(v, str) for v in values) else "mixed"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("file")
    p.add_argument("--decimal", choices=(".", ","), help="decimal mark of the numbers written as text; with a comma, 1.234,50 is 1234.5. Needed if 1.250 could be 1250")
    a = p.parse_args()
    try:
        names, rows, kept = load(a.file, a.decimal)
    except (OSError, ValueError, RecursionError, csv.Error) as e:
        sys.exit(f"error: {e}")
    repeated = len(rows) - len({json.dumps(r) for r in rows})
    print(f"{len(rows)} rows, {len(names)} columns, {repeated} repeated rows")
    short = lambda v: re.sub(r"\s+", " ", str(v))[:40]
    for i, name in enumerate(names):
        values = [r[i] for r in rows if r[i] is not None]
        # The number 1 and the text "1" are two values, even if they print the same.
        t = kind(values)
        tally = Counter(json.dumps(v, ensure_ascii=False) if t == "mixed" else str(v) for v in values)
        parts = [t, f"{len(rows) - len(values)} empty", f"{len(tally)} distinct"]
        if t in ("integer", "number"):
            parts.append(f"{min(values):.6g} to {max(values):.6g}, mean {statistics.fmean(values):.6g}, median {statistics.median(values):.6g}")
        elif t == "date":
            parts.append(f"{min(values)[:10]} to {max(values)[:10]}")
        if values and tally.most_common(1)[0][1] > 1 and len(tally) <= max(20, len(values) // 2):
            top = sorted(tally.items(), key=lambda x: (-x[1], x[0]))[:5]
            parts.append("top " + ", ".join(f"{short(v)} ({n})" for v, n in top))
        elif values and len(tally) == len(rows) > 1:
            parts.append("unique")
        if name in kept:
            parts.append(f"numbers kept as text, {how(kept[name])}")
        print(f"- {short(name)}: " + "; ".join(parts))


main()
