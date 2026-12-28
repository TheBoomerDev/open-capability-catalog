#!/usr/bin/env python3
"""Can I make it? Earliest arrival between two stops of a GTFS timetable, with the slack at each change and what misses it."""
import argparse
import csv
import datetime as dt
import io
import re
import sys
import zipfile
from collections import defaultdict
from pathlib import Path

csv.field_size_limit(1 << 24)
DAYS = ("monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday")


def read(feed, name):
    feed, name = Path(feed), name + ".txt"
    try:
        if feed.is_dir():
            raw = (feed / name).read_bytes()
        else:
            with zipfile.ZipFile(feed) as z:
                raw = z.read(name)
    except (FileNotFoundError, KeyError):
        return []
    rows = csv.DictReader(io.StringIO(raw.decode("utf-8-sig", "replace"), newline=""), skipinitialspace=True)
    return [{(k or "").strip(): (v or "").strip() for k, v in r.items() if isinstance(v, (str, type(None)))} for r in rows]


def seconds(v):
    m = re.fullmatch(r"(\d{1,3}):([0-5]\d):([0-5]\d)", v or "")
    return int(m[1]) * 3600 + int(m[2]) * 60 + int(m[3]) if m else None


def running(feed, day):
    s, on = day.strftime("%Y%m%d"), set()
    for r in read(feed, "calendar"):
        if r["start_date"] <= s <= r["end_date"] and r[DAYS[day.weekday()]] == "1":
            on.add(r["service_id"])
    for r in read(feed, "calendar_dates"):
        if r["date"] == s:
            (on.add if r["exception_type"] == "1" else on.discard)(r["service_id"])
    return on


def find(stops, text):
    """The stop and its siblings of the same station."""
    hit = [s for s in stops if s == text] or [s for s, r in stops.items() if r.get("stop_name", "").casefold() == text.casefold()]
    if not hit:
        near = sorted({r.get("stop_name", "") for r in stops.values() if text.casefold() in r.get("stop_name", "").casefold()})
        raise ValueError(f"no stop is called “{text}”" + (f"; did you mean {', '.join(near[:4])}?" if near else ""))
    top = {stops[s].get("parent_station") or s for s in hit}
    return set(hit) | {s for s, r in stops.items() if (r.get("parent_station") or s) in top}


def links(feed, day, stops):
    """Every hop between two consecutive timed stops, in seconds of `day`. The day before counts: 25:10 is 01:10 of today."""
    calls = defaultdict(list)
    for r in read(feed, "stop_times"):
        if r.get("stop_id") in stops and r.get("stop_sequence", "").isdigit():
            a, b = seconds(r.get("arrival_time")), seconds(r.get("departure_time"))
            if a is not None or b is not None:
                calls[r["trip_id"]].append((int(r["stop_sequence"]), a if a is not None else b, b if b is not None else a, r["stop_id"],
                                            r.get("pickup_type") == "1", r.get("drop_off_type") == "1"))
    names = {r["route_id"]: r.get("route_short_name") or r.get("route_long_name") or r["route_id"] for r in read(feed, "routes")}
    hops, any_day = [], False
    for back in (1, 0):
        on = running(feed, day - dt.timedelta(back))
        any_day |= bool(on) and not back
        for r in read(feed, "trips"):
            if r["service_id"] in on:
                c = sorted(calls.get(r["trip_id"], []))
                for x, y in zip(c, c[1:]):
                    if x[2] - back * 86400 >= 0:
                        hops.append((x[2] - back * 86400, y[1] - back * 86400, x[3], y[3], f"{r['trip_id']}/{back}", names.get(r["route_id"], "?"), x[4], y[5]))
    return sorted(hops), any_day


def travel(hops, origins, goals, start, wait, same):
    """Connection scan. {stop: (time, how it was reached)} and the route back."""
    best = {s: (start, None) for s in origins}
    boarded = {}
    for h in hops:
        dep, arr, a, b, trip, line, no_board, no_alight = h
        if min((best[g][0] for g in goals if g in best), default=1 << 30) <= dep:
            break
        if trip not in boarded and not no_board:
            for s in same(a):
                if s in best and best[s][0] + (wait(s, a) if best[s][1] else 0) <= dep:
                    boarded[trip] = (h, s)
                    break
        if trip in boarded and not no_alight and arr < best.get(b, (1 << 30,))[0]:
            best[b] = (arr, (boarded[trip], h))
    end = min((g for g in goals if g in best), key=lambda g: best[g][0], default=None)
    legs, at = [], end
    while at is not None and best[at][1]:
        (first, came), last = best[at][1]
        legs.append((first, last))
        at = came
    return (best[end][0], legs[::-1]) if end is not None else (None, [])


def main():
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("feed", help="folder or zip with the GTFS files")
    a.add_argument("--from", dest="origin", required=True, metavar="STOP", help="stop id or name")
    a.add_argument("--to", required=True, metavar="STOP")
    a.add_argument("--at", required=True, metavar="'YYYY-MM-DD HH:MM'", help="when you set off, on the clock of the timetable")
    a.add_argument("--walk", type=int, default=0, metavar="MIN", help="minutes on foot to the first stop (0)")
    a.add_argument("--change", type=int, default=5, metavar="MIN", help="minutes you need at each change (5)")
    a = a.parse_args()
    try:
        when = dt.datetime.strptime(a.at, "%Y-%m-%d %H:%M")
        if a.walk < 0 or a.change < 0:
            raise ValueError("minutes cannot be negative")
        stops = {r["stop_id"]: r for r in read(a.feed, "stops")}
        if not stops:
            raise ValueError("there is no stops.txt there")
        origins, goals = find(stops, a.origin), find(stops, a.to)
        if origins & goals:
            raise ValueError("origin and destination are the same place")
        hops, any_day = links(a.feed, when.date(), stops)
        asked = {(r["from_stop_id"], r["to_stop_id"]): int(r["min_transfer_time"]) for r in read(a.feed, "transfers") if r.get("min_transfer_time", "").isdigit()}
    except (OSError, ValueError, KeyError, zipfile.BadZipFile, csv.Error) as e:
        sys.exit(f"error: {e}")
    group = defaultdict(set)
    for s, r in stops.items():
        group[r.get("parent_station") or s].add(s)
    linked = defaultdict(set)
    for x, y in asked:
        linked[y].add(x)
    same = lambda s: sorted(group[stops[s].get("parent_station") or s] | linked[s])
    need = lambda x, y: max(a.change * 60, asked.get((x, y), 0))
    start = (when.hour * 60 + when.minute + a.walk) * 60
    clock = lambda s: f"{s // 3600 % 24:02d}:{s // 60 % 60:02d}" + (" (+1 day)" if s >= 86400 else "")
    name = lambda s: stops[s].get("stop_name") or s
    arrive, legs = travel(hops, origins, goals, start, need, same)
    if arrive is None:
        print(f"no: nothing gets there leaving at {clock(start)} with {a.change} min per change")
        if not any_day:
            print("this timetable has no service that day: check its dates before concluding that there is no transport")
    else:
        print(f"yes: arrives at {clock(arrive)}" + (f", {len(legs) - 1} change{'s' if len(legs) > 2 else ''}" if len(legs) > 1 else ", direct"))
        if a.walk:
            print(f"  {when:%H:%M} walk {a.walk} min, at the stop {clock(start)}")
        for i, (x, y) in enumerate(legs):
            if i:
                slack, wanted = (x[0] - legs[i - 1][1][1]) // 60, need(legs[i - 1][1][3], x[2]) // 60
                print(f"  change at {name(x[2])}: {slack} min, {wanted} needed")
            print(f"  {clock(x[0])} {name(x[2])} → {clock(y[1])} {name(y[3])}, line {x[5]}")
    sooner, tight = travel(hops, origins, goals, start, lambda x, y: 0, same)
    if sooner is not None and (arrive is None or sooner < arrive):
        for (_, y), (x, _) in zip(tight, tight[1:]):
            slack, wanted = (x[0] - y[1]) // 60, need(y[3], x[2]) // 60
            if slack < wanted:
                print(f"ruled out: the {clock(x[0])} line {x[5]} at {name(x[2])}, arriving at {clock(sooner)}: {slack} min to change and {wanted} are needed")
    print("Scheduled times only: it knows of no delays, cancellations or strikes.")
    sys.exit(0 if arrive is not None else 1)


if __name__ == "__main__":
    main()
