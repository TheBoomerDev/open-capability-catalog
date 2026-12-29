#!/usr/bin/env python3
"""SQL over CSV, TSV, JSON or JSON lines files. Each file is a table with its name; the files are not changed."""
import argparse
import csv
import io
import json
import re
import sqlite3
import sys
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


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("sql", help="SQLite syntax. The table is the file name without its ending")
    p.add_argument("files", nargs="+")
    p.add_argument("--decimal", choices=(".", ","), default=".", help="decimal mark of the numbers in CSV files; with a comma, 1.234,50 is 1234.5")
    p.add_argument("--limit", type=int, default=50, help="rows to print")
    a = p.parse_args()
    db = sqlite3.connect(":memory:")
    quote = lambda s: '"' + s.replace('"', '""') + '"'
    tables, written = {}, []
    try:
        for f in a.files:
            names, rows = load(f, a.decimal)
            written += [n for n in commas(names, rows) if re.search(rf"(?<!\w){re.escape(n)}(?!\w)", a.sql, re.I) or "*" in a.sql]
            table = re.sub(r"\W+", "_", Path(f).stem) or "t"
            while table in tables:
                table += "_2"
            tables[table] = names
            db.execute(f"CREATE TABLE {quote(table)} ({', '.join(map(quote, names))})")
            db.executemany(f"INSERT INTO {quote(table)} VALUES ({', '.join('?' * len(names))})", rows)
        for n in written:  # SQLite would add 10 for the text “10,50” and call it a day
            if re.search(rf"\b(sum|avg|total)\s*\(\s*(distinct\s+)?(\w+\.)?[\"`\[]?{re.escape(n)}[\"`\]]?\s*\)", a.sql, re.I):
                raise ValueError(f"`{n}` has numbers with a decimal comma, kept as text, and adding them would give a wrong figure: repeat with --decimal ,")
        # From here on, only reading: a query cannot open other files or change anything.
        allowed = {sqlite3.SQLITE_SELECT, sqlite3.SQLITE_READ, sqlite3.SQLITE_FUNCTION, 33}  # 33: recursive queries
        db.set_authorizer(lambda op, *x: sqlite3.SQLITE_OK if op in allowed else sqlite3.SQLITE_DENY)
        found = db.execute(a.sql)
        if found.description is None:
            raise ValueError("write a SELECT")
        print("\t".join(d[0] for d in found.description))
        n = 0
        for row in found:
            n += 1
            if n <= a.limit:
                print("\t".join("" if v is None else re.sub(r"[\t\r\n]+", " ", str(v)) for v in row))
        print(f"({n} rows" + (f", {a.limit} shown)" if n > a.limit else ")"))
        if written:
            print(f"note: {', '.join(dict.fromkeys(written))} kept as text, with a decimal comma. --decimal , reads them as numbers")
    except (sqlite3.Error, OSError, ValueError, OverflowError, RecursionError, csv.Error) as e:
        shown = "; ".join(f"{t}({', '.join(c[:30])})" for t, c in tables.items())
        sys.exit(f"error: {e}" + (f"\ntables: {shown}" if shown else ""))


main()
