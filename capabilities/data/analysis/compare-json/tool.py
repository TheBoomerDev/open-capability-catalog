#!/usr/bin/env python3
"""Differences between two JSON files, with their path. The order of the keys does not matter."""
import argparse
import json
import re
import sys
from decimal import Decimal


def join(path, k):
    return f"{path}.{k}" if re.fullmatch(r"\w+", str(k)) else f"{path}[{json.dumps(k, ensure_ascii=False)}]"


def written(v):
    """JSON text, with the decimals exactly as they came: a float would round 0.1234567890123456789."""
    if isinstance(v, Decimal):
        return str(v)
    if isinstance(v, dict):
        return "{" + ", ".join(f"{json.dumps(k, ensure_ascii=False)}: {written(x)}" for k, x in v.items()) + "}"
    if isinstance(v, list):
        return "[" + ", ".join(map(written, v)) + "]"
    return json.dumps(v, ensure_ascii=False)


def short(v):
    s = written(v)
    return s if len(s) <= 100 else s[:99] + "…"


def same(a, b):
    return type(a) is type(b) and a == b if isinstance(a, bool) or isinstance(b, bool) else a == b


def walk(a, b, path, key):
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted({*a, *b}):
            where = join(path, k)
            if k not in b:
                yield f"- {where}: {short(a[k])}"
            elif k not in a:
                yield f"+ {where}: {short(b[k])}"
            else:
                yield from walk(a[k], b[k], where, key)
    elif isinstance(a, list) and isinstance(b, list):
        named = [{written(x[key]): x for x in side if isinstance(x, dict) and key in x} for side in (a, b)] if key else [{}, {}]
        if key and a + b and (len(named[0]), len(named[1])) == (len(a), len(b)):
            one, two = named
            for k in [*one, *(k for k in two if k not in one)]:
                where = f"{path}[{key}={k}]"
                if k not in two:
                    yield f"- {where}: {short(one[k])}"
                elif k not in one:
                    yield f"+ {where}: {short(two[k])}"
                else:
                    yield from walk(one[k], two[k], where, key)
            return
        for i in range(max(len(a), len(b))):
            where = f"{path}[{i}]"
            if i >= len(b):
                yield f"- {where}: {short(a[i])}"
            elif i >= len(a):
                yield f"+ {where}: {short(b[i])}"
            else:
                yield from walk(a[i], b[i], where, key)
    elif not same(a, b):
        yield f"~ {path}: {short(a)} -> {short(b)}"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("before")
    p.add_argument("after")
    p.add_argument("--key", help="field that identifies the items of a list")
    p.add_argument("--limit", type=int, default=100, help="differences to print")
    a = p.parse_args()
    try:
        sides = []
        for f in (a.before, a.after):
            with open(f, encoding="utf-8-sig") as x:
                sides.append(json.load(x, parse_float=Decimal))
        found = list(walk(*sides, "$", a.key))
    except (OSError, ValueError, RecursionError) as e:
        sys.exit(f"error: {e}")
    print(f"{len(found)} differences")
    print(*found[: a.limit], sep="\n", end="\n" if found else "")
    if len(found) > a.limit:
        print(f"{len(found) - a.limit} more: use --limit")


main()
