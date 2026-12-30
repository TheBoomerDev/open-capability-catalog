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


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("sql", help="SQLite syntax. The table is the file name without its ending")
    p.add_argument("files", nargs="+")
    p.add_argument("--decimal", choices=(".", ","), help="decimal mark of the numbers written as text; with a comma, 1.234,50 is 1234.5. Needed if 1.250 could be 1250")
    p.add_argument("--limit", type=int, default=50, help="rows to print")
    a = p.parse_args()
    db = sqlite3.connect(":memory:")
    quote = lambda s: '"' + s.replace('"', '""') + '"'
    tables, written = {}, {}
    try:
        for f in a.files:
            names, rows, kept = load(f, a.decimal)
            written.update({n: v for n, v in kept.items() if re.search(rf"(?<!\w){re.escape(n)}(?!\w)", a.sql, re.I) or re.search(r"\*(?!\s*\))", a.sql)})
            table = re.sub(r"\W+", "_", Path(f).stem) or "t"
            while table in tables:
                table += "_2"
            tables[table] = names
            db.execute(f"CREATE TABLE {quote(table)} ({', '.join(map(quote, names))})")
            db.executemany(f"INSERT INTO {quote(table)} VALUES ({', '.join('?' * len(names))})", rows)
        for n, v in written.items():  # SQLite would add 10 for the text “10,50”, and say that “1.250” is more than 2000
            it = rf"(?<![\w.])(?:\w+\.)?[\"`\[]?{re.escape(n)}[\"`\]]?(?!\w)"
            if re.search(rf"\b(sum|avg|total|min|max|round|abs|cast)\s*\(\s*(distinct\s+)?{it}|{it}\s*([<>=!+/%*-]|between\b|in\b)|[<>=+/%*-]\s*{it}|\border\s+by\b[^)]*{it}", a.sql, re.I):
                raise ValueError(f"`{n}` is kept as text, {how(v)}. Adding, comparing or sorting it like that gives a wrong answer: repeat it with the mark of the file")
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
        for n, v in written.items():
            print(f"note: `{n}` is kept as text, {how(v)}")
    except (sqlite3.Error, OSError, ValueError, OverflowError, RecursionError, csv.Error) as e:
        shown = "; ".join(f"{t}({', '.join(c[:30])})" for t, c in tables.items())
        sys.exit(f"error: {e}" + (f"\ntables: {shown}" if shown else ""))


main()
