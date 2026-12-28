#!/usr/bin/env python3
"""Compares two versions of a data contract (ODCS or Data Contract Specification) and says what breaks, for whom, and what does not."""
import argparse
import csv
import io
import json
import re
import sys
from pathlib import Path

WIDER = {("integer", "number"), ("int", "bigint"), ("int", "number"), ("float", "double"), ("date", "timestamp")}


def scalar(v):
    v = v.strip()
    if v[:1] in "\"'" and v[:1]:
        if len(v) < 2 or v[-1] != v[0]:
            raise ValueError(f"a quote is not closed: {v}")
        return json.loads(v) if v[0] == '"' else v[1:-1].replace("''", "'")
    if v.startswith("[") and v.endswith("]"):
        return [scalar(x) for x in v[1:-1].split(",") if x.strip()]
    if v == "{}":
        return {}
    if v[:1] and v[:1] in "&*!{[%@`|>":
        raise ValueError(f"this reader does not understand “{v}”: convert the contract to JSON and try again")
    if v in ("true", "True"):
        return True
    if v in ("false", "False"):
        return False
    if v in ("", "null", "~"):
        return None
    return int(v) if re.fullmatch(r"-?\d+", v) else v


def yaml(body):
    """Plain block YAML, the one contracts are written in. What it does not understand is an error, never a guess."""
    lines = []
    for n, raw in enumerate(body.splitlines(), 1):
        if "\t" in raw[:len(raw) - len(raw.lstrip())]:
            raise ValueError(f"line {n}: a tab in the indentation")
        # A # starts a comment after a space, except inside a value in quotes.
        bare = re.match(r"((?:[^\"'#]|(?<=\w)['\"]|(?<!\s)#|\"(?:[^\"\\]|\\.)*\"|'[^']*')*?)(?:(?:(?<=\s)|^)#.*)?$", raw)
        bare = bare[1] if bare else raw
        if bare.strip() and bare.strip() not in ("---", "..."):
            lines.append([len(bare) - len(bare.lstrip()), bare.strip(), n])
    pos, KEY = 0, re.compile(r"(\"[^\"]*\"|'[^']*'|[^\s:#][^:#]*?)\s*:(?:\s+(.*))?$")

    def folded(indent, mark):
        nonlocal pos
        out = []
        while pos < len(lines) and lines[pos][0] > indent:
            out.append(lines[pos][1])
            pos += 1
        return ("\n" if mark == "|" else " ").join(out)

    def block(indent):
        nonlocal pos
        if lines[pos][1].startswith("- ") or lines[pos][1] == "-":
            out = []
            while pos < len(lines) and lines[pos][0] == indent and (lines[pos][1].startswith("- ") or lines[pos][1] == "-"):
                rest = lines[pos][1][1:].strip()
                if not rest:
                    pos += 1
                    out.append(block(lines[pos][0]) if pos < len(lines) and lines[pos][0] > indent else None)
                elif KEY.match(rest) and rest[0] not in "[{":
                    inner = indent + lines[pos][1].index(rest)
                    lines[pos][0], lines[pos][1] = inner, rest
                    out.append(block(inner))
                else:
                    out.append(scalar(rest))
                    pos += 1
            return out
        out = {}
        while pos < len(lines) and lines[pos][0] == indent:
            m = KEY.match(lines[pos][1])
            if not m:
                raise ValueError(f"line {lines[pos][2]}: this reader does not understand it; convert the contract to JSON and try again")
            k, v = str(scalar(m[1])), (m[2] or "").strip()
            if k in out:
                raise ValueError(f"line {lines[pos][2]}: {k} is repeated")
            pos += 1
            if v and v[0] in "|>" and re.fullmatch(r"[|>][+-]?", v):
                out[k] = folded(indent, v[0])
            elif v:
                out[k] = scalar(v)
            elif pos < len(lines) and (lines[pos][0] > indent or (lines[pos][0] == indent and lines[pos][1].startswith("-"))):
                out[k] = block(lines[pos][0])
            else:
                out[k] = None
        return out

    result = block(lines[0][0]) if lines else {}
    if pos < len(lines):
        raise ValueError(f"line {lines[pos][2]}: the indentation does not fit")
    return result


def contract(path):
    """(version, {table: {column: {type, required, unique}}})"""
    body = Path(path).read_text("utf-8-sig")
    try:
        d = json.loads(body) if body.lstrip().startswith("{") else yaml(body)
    except ValueError as e:
        raise ValueError(f"{path}: {e}")
    out = {}

    def named(x):
        if not isinstance(x, dict) or not x.get("name"):
            raise ValueError(f"{path}: a table or a column has no name")
        return str(x["name"])

    def add(table, name, c, before=""):
        c = c if isinstance(c, dict) else {}
        kind = c.get("logicalType") or c.get("type") or c.get("physicalType")
        out[table][before + name] = {"type": str(kind).lower() if kind else None, "key": bool(c.get("primaryKey") or c.get("primary")),
                                     "required": bool(c.get("required") or c.get("primaryKey") or c.get("primary")), "unique": bool(c.get("unique") or c.get("primaryKey") or c.get("primary"))}
        inner = c.get("properties") or c.get("fields") or []
        for n, x in (inner.items() if isinstance(inner, dict) else ((named(x), x) for x in inner)):
            add(table, str(n), x, before + name + ".")

    if isinstance(d.get("schema"), list):
        for t in d["schema"]:
            out[named(t)] = {}
            for c in t.get("properties") or []:
                add(named(t), named(c), c)
    elif isinstance(d.get("models"), dict):
        for t, m in d["models"].items():
            out[str(t)] = {}
            for n, c in ((m or {}).get("fields") or {}).items():
                add(str(t), str(n), c)
    else:
        raise ValueError(f"{path}: it has neither `schema` (ODCS) nor `models` (Data Contract Specification)")
    return str(d.get("version") or (d.get("info") or {}).get("version") or "?"), out


def compare(old, new):
    """[(breaks: reader | writer | nobody, table, column, what)]"""
    out = []
    for t in old:
        if t not in new:
            out.append(("reader", t, "", "the table is gone"))
            continue
        a, b = old[t], new[t]
        for c in a:
            if c not in b:
                if "." not in c or c.rsplit(".", 1)[0] in b:
                    out.append(("reader", t, c, "the column is gone"))
                continue
            x, y = a[c], b[c]
            if x["type"] != y["type"]:
                wide = (x["type"], y["type"]) in WIDER
                out.append(("reader", t, c, f"changes from {x['type']} to {y['type']}" + (": it fits, but whoever reads with a fixed type has to change" if wide else "")))
            if x["required"] and not y["required"]:
                out.append(("reader", t, c, "may now be empty"))
            if y["required"] and not x["required"]:
                out.append(("writer", t, c, "is now required"))
            if x["unique"] and not y["unique"]:
                out.append(("reader", t, c, "may now be repeated"))
            if y["unique"] and not x["unique"]:
                out.append(("writer", t, c, "can no longer be repeated"))
        for c in b:
            if c not in a:
                out.append(("writer" if b[c]["required"] else "nobody", t, c, "is new" + (" and required" if b[c]["required"] else "")))
    out += [("nobody", t, "", "is a new table") for t in new if t not in old]
    return out


def batch(path, columns):
    """Whether a CSV delivery keeps the contract: columns, required, unique and types that can be told from text."""
    rows = csv.reader(io.StringIO(Path(path).read_text("utf-8-sig"), newline=""))
    head = [h.strip() for h in next(rows, [])]
    faults = [f"the column {c} does not come" for c, x in columns.items() if x["required"] and c not in head and "." not in c]
    test = {"integer": r"[+-]?\d+", "int": r"[+-]?\d+", "bigint": r"[+-]?\d+", "number": r"[+-]?\d+(\.\d+)?([eE][+-]?\d+)?", "date": r"\d{4}-\d\d-\d\d", "boolean": r"true|false|0|1"}
    seen = {c: {} for c, x in columns.items() if x["unique"] and not x["key"]}
    keys, order = [head.index(c) for c, x in columns.items() if x["key"] and c in head], {}
    for r in rows:
        n = rows.line_num
        if not r:
            continue
        if len(r) != len(head):
            faults.append(f"line {n}: {len(r)} fields for {len(head)} columns")
            continue
        for c, v in zip(head, (v.strip() for v in r)):
            if c not in columns:
                continue
            x = columns[c]
            if not v:
                if x["required"]:
                    faults.append(f"line {n}: {c} is empty")
                continue
            if x["type"] in test and not re.fullmatch(test[x["type"]], v, re.I):
                faults.append(f"line {n}: {c} is “{v[:30]}”, not {x['type']}")
            if c in seen and seen[c].setdefault(v, n) != n:
                faults.append(f"line {n}: {c} {v[:30]} is already on line {seen[c][v]}")
        key = tuple(r[i].strip() for i in keys)
        if keys and order.setdefault(key, n) != n:
            faults.append(f"line {n}: the key {', '.join(key)} is already on line {order[key]}")
    return faults


def main():
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("old", help="contract in force, YAML or JSON")
    a.add_argument("new", help="contract proposed")
    a.add_argument("--consumers", metavar="CSV", help="who reads what: columns consumer, table, column (empty column: the whole table)")
    a.add_argument("--data", metavar="CSV", help="also checks a delivery against the new contract")
    a.add_argument("--table", help="table the delivery belongs to, if there are several")
    a = a.parse_args()
    try:
        (was, old), (now, new) = contract(a.old), contract(a.new)
        readers = list(csv.DictReader(io.StringIO(Path(a.consumers).read_text("utf-8-sig")))) if a.consumers else []
        if readers and not {"consumer", "table", "column"} <= set(readers[0]):
            raise ValueError(f"{a.consumers}: it needs the columns consumer, table and column")
        table = a.table or (next(iter(new)) if len(new) == 1 else None)
        if a.data and table not in new:
            raise ValueError(f"say with --table which table the delivery belongs to: {', '.join(new)}")
        faults = batch(a.data, new[table]) if a.data else []
    except (OSError, ValueError, KeyError, TypeError, AttributeError, csv.Error) as e:
        sys.exit(f"error: {e}")
    found = compare(old, new)
    broken = [x for x in found if x[0] == "reader"]
    demands = [x for x in found if x[0] == "writer"]
    print(f"{was} → {now}: " + ("BREAKS whoever reads" if broken else "asks more of whoever writes" if demands else "compatible") + f" ({len(broken)} breaking, {len(demands)} new demands, {len(found) - len(broken) - len(demands)} harmless)")
    for kind, title in (("reader", "breaks"), ("writer", "demands"), ("nobody", "harmless")):
        for _, t, c, what in (x for x in found if x[0] == kind):
            who = sorted({r["consumer"] for r in readers if r["table"] == t and (not c or not r["column"] or c == r["column"] or c.startswith(r["column"] + "."))}) if kind == "reader" else []
            print(f"  {title}: {t}{'.' + c if c else ''} {what}" + (f" → {', '.join(who)}" if who else " → nobody documented reads it" if readers and kind == "reader" else ""))
    if broken and was.split(".")[0] == now.split(".")[0]:
        print(f"  the version has to say so: {was} → {now} does not announce a breaking change")
    if a.data:
        print(f"delivery {Path(a.data).name}: " + (f"{len(faults)} faults" if faults else "keeps the new contract"))
        for f in faults[:15]:
            print(f"  {f}")
        if len(faults) > 15:
            print(f"  … {len(faults) - 15} more")
    sys.exit(1 if broken or faults else 0)


if __name__ == "__main__":
    main()
