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


def cell(v, decimal="."):
    v = v.strip()
    if decimal == ",":
        if COMMA.fullmatch(v) or re.fullmatch(r"-?\d{1,3}(?:\.\d{3})+", v):
            v = v.replace(".", "").replace(",", ".")
        elif "." in v:
            return v
    if re.fullmatch(r"-?(?:0|[1-9]\d*)", v) and len(v) < 16:
        return int(v)
    if re.fullmatch(r"-?(?:0|[1-9]\d*)\.\d+", v) and len(v) < 18:
        return float(v)
    return v if v else None


def load(path, decimal="."):
    """(columns, rows) of a CSV, TSV, JSON list or JSON lines file. Codes with leading zeros stay as text."""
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
        return names, [[flat(d.get(k)) for k in names] for d in data]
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
    return names, [[cell(v, decimal) for v in (r + [""] * width)[:width]] for r in rows[1:]]


def commas(names, rows):
    """Columns whose every value is a number written with a decimal comma. They were kept as text."""
    found = []
    for i, name in enumerate(names):
        values = [r[i] for r in rows if r[i] is not None]
        text = [v for v in values if isinstance(v, str)]
        if text and all(COMMA.fullmatch(v) if isinstance(v, str) else isinstance(v, (int, float)) for v in values):
            found.append(name)
    return found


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
    p.add_argument("--decimal", choices=(".", ","), default=".", help="decimal mark of the numbers in CSV files; with a comma, 1.234,50 is 1234.5")
    a = p.parse_args()
    try:
        names, rows = load(a.file, a.decimal)
    except (OSError, ValueError, RecursionError, csv.Error) as e:
        sys.exit(f"error: {e}")
    repeated = len(rows) - len({json.dumps(r) for r in rows})
    print(f"{len(rows)} rows, {len(names)} columns, {repeated} repeated rows")
    written = commas(names, rows)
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
        if name in written:
            parts.append("numbers with a decimal comma: repeat with --decimal ,")
        print(f"- {short(name)}: " + "; ".join(parts))


main()
