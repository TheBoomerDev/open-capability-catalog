#!/usr/bin/env python3
"""Lines of a log grouped by pattern, with how many times, where they start and end, and one example."""
import argparse
import re
import sys

RULES = [(re.compile(p, re.I), r) for p, r in (
    (r"\x1b\[[0-9;]*m", ""),
    (r"\b\d{4}-\d\d-\d\d[T ]\d\d:\d\d(?::\d\d)?(?:[.,]\d+)?(?:Z|[+-]\d\d:?\d\d)?", "<time>"),
    (r"\b[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}\b", "<id>"),
    (r"\b(?:\d{1,3}\.){3}\d{1,3}(?::\d+)?\b", "<ip>"),
    (r"\b(?:0x[0-9a-f]+|(?=[0-9a-f]*\d)(?=[0-9a-f]*[a-f])[0-9a-f]{8,})\b", "<hex>"),
    (r'"[^"]{0,300}"', '"<text>"'),
    (r"\d+(?:[.,:]\d+)*", "<n>"),
)]
BAD = re.compile(r"\b(?:error|err|fatal|critical|crit|panic|exception|fail(?:ed|ure)?|traceback|unhandled)\b|(?:Error|Exception)\b", re.I)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("file")
    p.add_argument("--only", choices=["errors"], help="lines that name an error")
    p.add_argument("--rare", action="store_true", help="least frequent first")
    p.add_argument("--limit", type=int, default=15, help="patterns to print")
    a = p.parse_args()
    groups, total, bad = {}, 0, 0
    try:
        with open(a.file, encoding="utf-8", errors="replace") as f:
            for n, row in enumerate(f, 1):
                row = row.strip()[:2000]
                if not row:
                    continue
                total += 1
                wrong = bool(BAD.search(row))
                bad += wrong
                if a.only and not wrong:
                    continue
                shape = row
                for rule, mark in RULES:
                    shape = rule.sub(mark, shape)
                g = groups.setdefault(shape, [0, n, n, row])
                g[0] += 1
                g[2] = n
    except OSError as e:
        sys.exit(f"error: {e.strerror}")
    print(f"{total} lines, {bad} name an error, {len(groups)} patterns")
    order = sorted(groups.values(), key=lambda g: (g[0] if a.rare else -g[0], g[1]))
    for count, first, last, example in order[: a.limit]:
        where = f"line {first}" if count == 1 else f"lines {first} to {last}"
        print(f"{count:>7} × {where}: {example[:220]}")
    if len(order) > a.limit:
        print(f"{len(order) - a.limit} more patterns: use --only errors, --rare or --limit")


main()
