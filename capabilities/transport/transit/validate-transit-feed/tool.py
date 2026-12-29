#!/usr/bin/env python3
"""Checks a GTFS timetable (a folder or a zip) before it is published, and explains what runs on a given day."""
import argparse
import csv
import datetime as dt
import io
import re
import sys
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

csv.field_size_limit(1 << 24)
NEEDS = {"agency": ("agency_name", "agency_url", "agency_timezone"), "stops": ("stop_id",), "routes": ("route_id", "route_type"),
         "trips": ("route_id", "service_id", "trip_id"), "stop_times": ("trip_id", "stop_sequence")}
DAYS = ("monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday")


def read(feed):
    """{table: [(line, row)]}. In a zip the files have to be at the root, as the standard asks."""
    feed, tables, nested = Path(feed), {}, []
    if feed.is_dir():
        files = {p.name: p.read_bytes() for p in sorted(feed.glob("*.txt"))}
    else:
        with zipfile.ZipFile(feed) as z:
            nested = [n for n in z.namelist() if n.endswith("stops.txt") and "/" in n]
            files = {n: z.read(n) for n in z.namelist() if n.endswith(".txt") and "/" not in n}
    if nested and "stops.txt" not in files:
        raise ValueError(f"the files are inside a folder of the zip ({nested[0]}): they have to be at its root")
    problems = []
    for name, raw in files.items():
        try:
            body = raw.decode("utf-8-sig")
        except UnicodeDecodeError:
            problems.append(f"{name}: it is not UTF-8")
            body = raw.decode("cp1252", "replace")
        rows = csv.reader(io.StringIO(body, newline=""))
        head = [h.strip() for h in next(rows, [])]
        table = []
        for r in rows:
            if any(v.strip() for v in r):
                if len(r) > len(head):
                    problems.append(f"{name} line {rows.line_num}: {len(r)} fields for {len(head)} columns")
                table.append((rows.line_num, {h: v.strip() for h, v in zip(head, r + [""] * len(head))}))
        tables[name[:-4]] = (head, table)
    return tables, problems


def seconds(v):
    m = re.fullmatch(r"(\d{1,3}):([0-5]\d):([0-5]\d)", v)
    return int(m[1]) * 3600 + int(m[2]) * 60 + int(m[3]) if m else None


def day(v):
    try:
        return dt.datetime.strptime(v, "%Y%m%d").date() if re.fullmatch(r"\d{8}", v) else None
    except ValueError:
        return None


def services(tables, errors):
    """{service: set of days it runs}."""
    runs = defaultdict(set)
    for n, r in tables.get("calendar", ([], []))[1]:
        a, b = day(r.get("start_date", "")), day(r.get("end_date", ""))
        runs[r.get("service_id", "")]
        if not a or not b or b < a:
            errors.append(f"calendar.txt line {n}: impossible dates {r.get('start_date')}–{r.get('end_date')}")
            continue
        if (b - a).days > 3660:
            errors.append(f"calendar.txt line {n}: more than ten years of service")
            continue
        for i in range((b - a).days + 1):
            d = a + dt.timedelta(i)
            if r.get(DAYS[d.weekday()]) == "1":
                runs[r["service_id"]].add(d)
    for n, r in tables.get("calendar_dates", ([], []))[1]:
        d, kind = day(r.get("date", "")), r.get("exception_type")
        if not d or kind not in ("1", "2"):
            errors.append(f"calendar_dates.txt line {n}: date or exception_type not valid")
            continue
        (runs[r.get("service_id", "")].add if kind == "1" else runs[r.get("service_id", "")].discard)(d)
    return runs


def check(tables, errors, warnings):
    for t, cols in NEEDS.items():
        if t not in tables:
            errors.append(f"{t}.txt is missing")
        else:
            errors += [f"{t}.txt: no column {c}" for c in cols if c not in tables[t][0]]
    if "calendar" not in tables and "calendar_dates" not in tables:
        errors.append("calendar.txt and calendar_dates.txt are both missing: nobody knows which days it runs")
    rows = lambda t: tables.get(t, ([], []))[1]
    ids = {}
    for t, c in (("stops", "stop_id"), ("routes", "route_id"), ("trips", "trip_id")):
        ids[t] = set()
        for n, r in rows(t):
            v = r.get(c, "")
            if not v:
                errors.append(f"{t}.txt line {n}: empty {c}")
            elif v in ids[t]:
                errors.append(f"{t}.txt line {n}: {c} {v} is repeated")
            ids[t].add(v)
    runs = services(tables, errors)
    for n, r in rows("stops"):
        if r.get("location_type", "") in ("", "0", "1", "2"):
            try:
                lat, lon = float(r.get("stop_lat", "")), float(r.get("stop_lon", ""))
                if not (-90 <= lat <= 90 and -180 <= lon <= 180) or (abs(lat) < 1 and abs(lon) < 1):
                    errors.append(f"stops.txt line {n}: {r.get('stop_id')} is at {lat}, {lon}")
            except ValueError:
                errors.append(f"stops.txt line {n}: {r.get('stop_id')} has no coordinates")
            if not r.get("stop_name"):
                errors.append(f"stops.txt line {n}: {r.get('stop_id')} has no name")
        if r.get("parent_station") and r["parent_station"] not in ids["stops"]:
            errors.append(f"stops.txt line {n}: parent_station {r['parent_station']} does not exist")
    for n, r in rows("trips"):
        if r.get("route_id") not in ids["routes"]:
            errors.append(f"trips.txt line {n}: route {r.get('route_id')} does not exist")
        if r.get("service_id") not in runs:
            errors.append(f"trips.txt line {n}: service {r.get('service_id')} is in no calendar")
    trips = defaultdict(list)
    for n, r in rows("stop_times"):
        if r.get("trip_id") not in ids["trips"]:
            errors.append(f"stop_times.txt line {n}: trip {r.get('trip_id')} does not exist")
        if r.get("stop_id") and r["stop_id"] not in ids["stops"]:
            errors.append(f"stop_times.txt line {n}: stop {r['stop_id']} does not exist")
        if not r.get("stop_sequence", "").isdigit():
            errors.append(f"stop_times.txt line {n}: stop_sequence is not a number")
            continue
        a, b = (seconds(r[c]) if r.get(c) else None for c in ("arrival_time", "departure_time"))
        for c, v in (("arrival_time", a), ("departure_time", b)):
            if r.get(c) and v is None:
                errors.append(f"stop_times.txt line {n}: {c} {r[c]} is not H:MM:SS")
        trips[r.get("trip_id")].append((int(r["stop_sequence"]), n, a, b, r))
    for t, calls in trips.items():
        calls.sort(key=lambda x: x[:2])
        if len({c[0] for c in calls}) < len(calls):
            errors.append(f"stop_times.txt: trip {t} repeats a stop_sequence")
        flexible = any(c[4].get("start_pickup_drop_off_window") for c in calls)
        if not flexible and any(c[2] is None and c[3] is None for c in (calls[0], calls[-1])):
            errors.append(f"stop_times.txt line {calls[0][1]}: trip {t} has no time at its first or last stop")
        last = -1
        for _, n, a, b, _ in calls:
            for v in (a, b):
                if v is not None:
                    if v < last:
                        errors.append(f"stop_times.txt line {n}: trip {t} goes back in time")
                    last = max(last, v)
    alone = [t for t in ids["trips"] if len(trips.get(t, ())) < 2]
    if alone:
        warnings.append(f"{len(alone)} trips with fewer than two stops: {', '.join(sorted(alone)[:3])}")
    never = sorted({r.get("service_id") for _, r in rows("trips")} & {s for s, d in runs.items() if not d})
    if never:
        warnings.append(f"services that never run: {', '.join(never[:5])}")
    idle = {r["stop_id"] for _, r in rows("stops") if r.get("location_type", "") in ("", "0") and r.get("stop_id")} - {r.get("stop_id") for _, r in rows("stop_times")}
    if idle:
        warnings.append(f"{len(idle)} stops no trip calls at: {', '.join(sorted(idle)[:3])}")
    return runs, trips


def explain(tables, runs, trips, when):
    of = {r["trip_id"]: r for _, r in tables["trips"][1]}
    out = []
    active = sorted(s for s, d in runs.items() if when in d)
    mine = sorted(t for t, r in of.items() if r["service_id"] in active)
    out.append(f"service day {when} ({DAYS[when.weekday()]}): {len(mine)} trips, services {', '.join(active) or 'none'}")
    extra = [f"{'added' if r['exception_type'] == '1' else 'removed'} {r['service_id']}" for _, r in tables.get("calendar_dates", ([], []))[1] if day(r.get("date", "")) == when]
    if extra:
        out.append("  exceptions that day: " + ", ".join(extra))
    late = [(c[3] if c[3] is not None else c[2], t, c[4].get("stop_id")) for t in mine for c in trips.get(t, []) if (c[3] if c[3] is not None else c[2] or 0) >= 86400]
    for s, t, stop in sorted(late)[:5]:
        out.append(f"  {s // 3600}:{s // 60 % 60:02d} at {stop} (trip {t}) is {s // 3600 % 24:02d}:{s // 60 % 60:02d} on {when + dt.timedelta(s // 86400)}, still the service of the day before")
    return out


def main():
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("feed", help="folder or zip with the GTFS files")
    a.add_argument("--day", metavar="YYYY-MM-DD", help="also says what runs that service day")
    a.add_argument("--limit", type=int, default=20, help="problems shown (20)")
    a = a.parse_args()
    try:
        when = dt.date.fromisoformat(a.day) if a.day else None
        tables, errors = read(a.feed)
        if not tables:
            raise ValueError("there are no GTFS files there")
        warnings = []
        runs, trips = check(tables, errors, warnings)
    except (OSError, ValueError, csv.Error, zipfile.BadZipFile) as e:
        sys.exit(f"error: {e}")
    days = sorted(set().union(*runs.values())) if runs else []
    count = lambda t: len(tables.get(t, ([], []))[1])
    print(f"{'NOT VALID' if errors else 'no errors found'}: {count('routes')} routes, {count('trips')} trips, {count('stops')} stops" + (f"; it runs from {days[0]} to {days[-1]}" if days else "; it runs no day"))
    kinds = Counter(re.sub(r"line \d+", "", e).split(":")[0].strip() for e in errors)
    for e in errors[:a.limit]:
        print(f"error: {e}")
    if len(errors) > a.limit:
        print(f"… {len(errors) - a.limit} more errors ({', '.join(f'{k} {v}' for k, v in kinds.most_common(4))})")
    for w in warnings:
        print(f"warning: {w}")
    if when and "trips" in tables:
        print("\n".join(explain(tables, runs, trips, when)))
        if days and not days[0] <= when <= days[-1]:
            print("  that day is outside the timetable: no trips does not mean there is no transport")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
