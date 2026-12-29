#!/usr/bin/env python3
"""Shares out events of unknown hour over the interval in which they may have happened, by day of the week and hour."""
import argparse
import collections
import csv
import datetime as dt
import io
import sys
from pathlib import Path

DAYS, BLOCK = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"), 3
FORMS = ("%Y-%m-%d %H:%M", "%Y-%m-%dT%H:%M", "%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S", "%d/%m/%Y %H:%M")
FEW = 30


def when(text, line):
    for form in FORMS:
        try:
            return dt.datetime.strptime(text.strip(), form)
        except ValueError:
            pass
    raise ValueError(f"line {line}: “{text}” is not a date with its hour (2026-03-14 21:30 or 14/03/2026 21:30)")


def share(start, end):
    """{(day, block): part}: the same weight for each minute between the last time it was seen well and its discovery."""
    out, total = collections.Counter(), (end - start).total_seconds()
    if not total:
        return {(start.weekday(), start.hour // BLOCK): 1.0}
    at = start
    while at < end:
        limit = min(end, at.replace(minute=0, second=0, microsecond=0) + dt.timedelta(hours=1))
        out[at.weekday(), at.hour // BLOCK] += (limit - at).total_seconds() / total
        at = limit
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("events", help="CSV with the last moment at which all was well and the moment of discovery; the same twice if the hour is known")
    p.add_argument("--start", default="start", help="column of the first moment (start)")
    p.add_argument("--end", default="end", help="column of the second (end)")
    p.add_argument("--place", help="column of the place: says whether a few hold most of them")
    a = p.parse_args()
    try:
        body = Path(a.events).read_text("utf-8-sig")
        rows = csv.DictReader(io.StringIO(body, newline=""), delimiter=max(";\t,", key=body.split("\n", 1)[0].count))
        missing = [c for c in (a.start, a.end, a.place) if c and c not in (rows.fieldnames or [])]
        if missing:
            raise ValueError(f"no column “{missing[0]}”; there are: {', '.join(rows.fieldnames or [])}")
        events = []
        for r in rows:
            start, end = (when(r[c] or "", rows.line_num) for c in (a.start, a.end))
            if end < start or end - start > dt.timedelta(days=60):
                raise ValueError(f"line {rows.line_num}: it ends before it starts, or lasts over 60 days")
            events.append((start, end, (r[a.place] or "").strip() if a.place else ""))
        if not events:
            raise ValueError("there are no events")
    except (OSError, ValueError, csv.Error) as e:
        sys.exit(f"error: {e}")
    grid, found = collections.Counter(), collections.Counter()
    for start, end, _ in events:
        found[end.weekday(), end.hour // BLOCK] += 1
        for k, v in share(start, end).items():
            grid[k] += v
    known = sum(s == e for s, e, _ in events)
    print(f"{len(events)} events: {known} with their hour, {len(events) - known} shared out over their interval")
    print("      " + " ".join(f"{h:02}-{h + BLOCK:02}" for h in range(0, 24, BLOCK)) + "   all")
    for d, name in enumerate(DAYS):
        line = [grid[d, b] for b in range(24 // BLOCK)]
        print(f"{name}   " + " ".join(f"{x:5.1f}" if x >= .05 else "    ·" for x in line) + f" {sum(line):5.1f}")
    hours = [sum(grid[d, b] for d in range(7)) for b in range(24 // BLOCK)]
    print("all   " + " ".join(f"{x:5.1f}" for x in hours) + f" {sum(hours):5.1f}")
    name = lambda k: f"{DAYS[k[0]]} {k[1] * BLOCK:02}-{(k[1] + 1) * BLOCK:02}"
    top = sorted(grid, key=lambda k: (-round(grid[k], 6), k))[:3]
    print("Most likely: " + ", ".join(f"{name(k)} ({grid[k]:.1f})" for k in top))
    late = max(found, key=lambda k: (found[k], [-x for x in k]))
    print(f"By the hour of discovery it would have seemed {name(late)} ({found[late]})")
    if a.place:
        places = collections.Counter(p or "(no place)" for *_, p in events).most_common()
        print(f"Places: " + ", ".join(f"{p} {n}" for p, n in places[:3]) + f": {sum(n for _, n in places[:3]) / len(events):.0%} in {min(3, len(places))} of {len(places)}")
    if len(events) < FEW:
        print(f"With fewer than {FEW} events, a peak may be chance.")


if __name__ == "__main__":
    main()
