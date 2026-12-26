#!/usr/bin/env python3
"""Totals, failures and slowest tests from JUnit XML or .NET TRX files. Exits with 1 if something failed."""
import argparse
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


def tag(x):
    return x.tag.rsplit("}", 1)[-1]


def seconds(value):
    try:
        if ":" in (value or ""):
            h, m, s = value.split(":")
            return int(h) * 3600 + int(m) * 60 + float(s)
        return float((value or "0").replace(",", ""))
    except ValueError:
        return 0.0


def tests(root):
    """(name, passed | failed | skipped, message, seconds)"""
    for x in root.iter():
        if tag(x) == "testcase":
            inside = {tag(c): c for c in x}
            bad = next((inside[k] for k in ("failure", "error") if k in inside), None)
            state = "failed" if bad is not None else "skipped" if "skipped" in inside else "passed"
            said = "" if bad is None else (bad.get("message") or bad.text or "")
            where = x.get("classname") or ""
            yield (f"{where}." if where else "") + (x.get("name") or "?"), state, said, seconds(x.get("time"))
        elif tag(x) == "UnitTestResult":
            result = x.get("outcome") or "Passed"
            state = {"Passed": "passed", "NotExecuted": "skipped", "Inconclusive": "skipped"}.get(result, "failed")
            said = next((m.text or "" for m in x.iter() if tag(m) == "Message"), "")
            yield x.get("testName") or "?", state, said, seconds(x.get("duration"))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("path")
    p.add_argument("--limit", type=int, default=20, help="failures to print")
    a = p.parse_args()
    top = Path(a.path)
    found = sorted(f for f in top.rglob("*") if f.suffix.lower() in (".xml", ".trx") and f.is_file()) if top.is_dir() else [top]
    rows, used, unread = [], 0, 0
    for f in found:
        try:
            data = f.read_bytes()
            if b"<!ENTITY" in data:
                raise ValueError("it declares entities")
            mine = list(tests(ET.fromstring(data)))
        except (OSError, ET.ParseError, ValueError) as e:
            print(f"not read: {f.as_posix()} ({e})")
            unread += 1
            continue
        used += bool(mine)
        rows += mine
    if not rows:
        sys.exit("error: no test results there")
    count = {s: sum(r[1] == s for r in rows) for s in ("passed", "failed", "skipped")}
    print(f"{len(rows)} tests in {used} files: {count['passed']} passed, {count['failed']} failed, {count['skipped']} skipped, {sum(r[3] for r in rows):.1f} s")
    bad = [r for r in rows if r[1] == "failed"]
    for name, _, said, _ in bad[: a.limit]:
        print(f"FAILED {name}: " + re.sub(r"\s+", " ", said).strip()[:300])
    if len(bad) > a.limit:
        print(f"{len(bad) - a.limit} more failures: use --limit")
    slow = [r for r in sorted(rows, key=lambda r: (-r[3], r[0])) if r[3] >= 1][:5]
    if slow:
        print("slowest: " + ", ".join(f"{r[0]} {r[3]:.1f} s" for r in slow))
    sys.exit(1 if bad or unread else 0)


main()
