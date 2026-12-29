#!/usr/bin/env python3
"""The five delivery metrics of DORA from a list of deployments, for each service and never for each person."""
import argparse
import collections
import csv
import datetime as dt
import io
import math
import sys
from pathlib import Path

YES, NO = {"1", "y", "yes", "true", "si", "sí", "s"}, {"", "0", "n", "no", "false"}
FEW = 10


def when(text, line):
    try:
        d = dt.datetime.fromisoformat(text.strip().replace("Z", "+00:00"))
    except ValueError:
        raise ValueError(f"line {line}: “{text}” is not a date with its hour, like 2026-03-14T21:30")
    return d.replace(tzinfo=d.tzinfo or dt.timezone.utc)


def truth(text, line):
    t = (text or "").strip().lower()
    if t not in YES | NO:
        raise ValueError(f"line {line}: “{text}” is not yes or no")
    return t in YES


def long(seconds):
    return f"{seconds / 60:.0f} min" if seconds < 5400 else f"{seconds / 3600:.1f} h" if seconds < 172800 else f"{seconds / 86400:.1f} days"


def at(values, q):
    """The value that q of them do not exceed."""
    return sorted(values)[max(0, math.ceil(q * len(values)) - 1)]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("deployments", help="CSV, one row per deployment to production: committed, deployed, failed, restored, unplanned, and the service if there are several")
    p.add_argument("--service", default="service", help="column that separates the services (service)")
    a = p.parse_args()
    try:
        body = Path(a.deployments).read_text("utf-8-sig")
        rows = csv.DictReader(io.StringIO(body, newline=""), delimiter=max(";\t,", key=body.split("\n", 1)[0].count))
        missing = {"committed", "deployed", "failed", "restored", "unplanned"} - set(rows.fieldnames or [])
        if missing:
            raise ValueError(f"these columns are missing: {', '.join(sorted(missing))}")
        services = collections.OrderedDict()
        for r in rows:
            n = rows.line_num
            committed, deployed, failed = when(r["committed"], n), when(r["deployed"], n), truth(r["failed"], n)
            restored = when(r["restored"], n) if (r["restored"] or "").strip() else None
            if deployed < committed or restored and restored < deployed or restored and not failed:
                raise ValueError(f"line {n}: deployed before committed, or restored before or without failing")
            services.setdefault(r.get(a.service) or "all", []).append((committed, deployed, failed, restored, truth(r["unplanned"], n)))
        if not services:
            raise ValueError("there are no deployments")
    except (OSError, ValueError, csv.Error) as e:
        sys.exit(f"error: {e}")
    for name, rows in services.items():
        n, days = len(rows), sorted(r[1] for r in rows)
        weeks = max((days[-1] - days[0]).total_seconds() / 604800, 1 / 7)
        lead = [(d - c).total_seconds() for c, d, *_ in rows]
        failed = [r for r in rows if r[2]]
        back = [(r[3] - r[1]).total_seconds() for r in failed if r[3]]
        print(f"{name}: {n} deployments from {days[0]:%Y-%m-%d} to {days[-1]:%Y-%m-%d}")
        print(f"  deployment frequency   {n / weeks:.1f} a week")
        print(f"  change lead time       half in {long(at(lead, .5))} or less, nine in ten in {long(at(lead, .9))}")
        print(f"  change fail rate       {len(failed)} of {n}" + (f" ({len(failed) / n:.0%})" if n >= FEW else ""))
        open_ = f", {len(failed) - len(back)} with no date of recovery" if len(failed) > len(back) else ""
        print("  recovery from failure  " + (f"half in {long(at(back, .5))} or less, the longest {long(max(back))}" if back else "none dated") + open_)
        extra = sum(r[4] for r in rows)
        print(f"  deployment rework rate {extra} of {n}" + (f" ({extra / n:.0%})" if n >= FEW else ""))
        if n < FEW:
            print(f"  Under {FEW} deployments: look at the cases, not at the rates.")
    print("Compare each service with itself over time. Do not add services up, nor use it to judge people.")


if __name__ == "__main__":
    main()
