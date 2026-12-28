#!/usr/bin/env python3
"""Free rooms per night and type, from the bookings of every channel: duplicates counted once, each night on its own."""
import argparse
import csv
import datetime as dt
import io
import re
import sys
from collections import defaultdict
from pathlib import Path

GONE = {"cancelled", "canceled", "cancelada", "cancelado", "cancel", "no-show", "no_show", "noshow", "declined", "rechazada", "expired"}
HERE = {"", "confirmed", "confirmada", "confirmado", "ok", "booked", "new", "modified", "modificada", "in-house", "checked-in", "checked_in", "checked-out", "checked_out"}


def table(path, needs):
    body = Path(path).read_text("utf-8-sig")
    first = body.split("\n", 1)[0]
    rows = csv.DictReader(io.StringIO(body, newline=""), delimiter=max(",;\t", key=first.count))
    head = [(h or "").strip().lower() for h in rows.fieldnames or []]
    lack = [n for n in needs if n not in head]
    if lack:
        raise ValueError(f"{path}: no column {', '.join(lack)} (it has {', '.join(head)})")
    rows.fieldnames = head
    out = []
    for r in rows:
        if None in r or None in r.values():
            raise ValueError(f"{path} line {rows.line_num}: its fields do not match the header")
        out.append((rows.line_num, {k: v.strip() for k, v in r.items()}))
    return out


def day(v, where):
    try:
        return dt.date.fromisoformat(v)
    except ValueError:
        raise ValueError(f"{where}: “{v}” is not a date YYYY-MM-DD")


def whole(v, where):
    if not re.fullmatch(r"\d+", v or "1"):
        raise ValueError(f"{where}: “{v}” is not a number of rooms")
    return int(v or 1)


def main():
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("rooms", help="CSV: type, rooms")
    a.add_argument("bookings", help="CSV: booking, type, checkin, checkout, and if you have them channel, status, rooms, updated")
    a.add_argument("--blocked", metavar="CSV", help="rooms out of service: type, from, to (the day it returns), and rooms")
    a.add_argument("--from", dest="start", metavar="YYYY-MM-DD", help="first night (default, the first booked)")
    a.add_argument("--nights", type=int, default=14, help="nights shown (14)")
    a = a.parse_args()
    notes, last = [], {}
    try:
        stock = {}
        for n, r in table(a.rooms, ("type", "rooms")):
            if r["type"] in stock:
                raise ValueError(f"{a.rooms} line {n}: the type {r['type']} is repeated")
            stock[r["type"]] = whole(r["rooms"], f"{a.rooms} line {n}")
        for n, r in table(a.bookings, ("booking", "type", "checkin", "checkout")):
            where, status = f"{a.bookings} line {n}", r.get("status", "").lower()
            if not r["booking"]:
                raise ValueError(f"{where}: a booking without a reference cannot be told from another")
            if r["type"] not in stock:
                raise ValueError(f"{where}: the type {r['type']} is not in {a.rooms}")
            if status not in GONE | HERE:
                raise ValueError(f"{where}: the status “{status}” is not known; is the room taken or free?")
            b = {"in": day(r["checkin"], where), "out": day(r["checkout"], where), "type": r["type"], "rooms": whole(r.get("rooms"), where), "gone": status in GONE, "updated": r.get("updated", "")}
            if b["out"] <= b["in"]:
                raise ValueError(f"{where}: it leaves on {b['out']} and arrives on {b['in']}")
            key = (r.get("channel", "").lower(), r["booking"])
            if key in last:
                old = last[key]
                if all(old[k] == b[k] for k in ("in", "out", "type", "rooms", "gone")):
                    notes.append(f"{r['booking']} came twice {'cancelled' if b['gone'] else 'the same'}: counted once")
                    continue
                if b["updated"] < old["updated"]:
                    notes.append(f"{r['booking']}: the line of {b['updated']} is older than the one already read and is ignored")
                    continue
                notes.append(f"{r['booking']} has several lines: {'the latest by `updated`' if b['updated'] else 'the last of the file'} counts, {'cancelled' if b['gone'] else 'in force'}")
            last[key] = b
        out = defaultdict(int)
        for n, r in table(a.blocked, ("type", "from", "to")) if a.blocked else []:
            where = f"{a.blocked} line {n}"
            if r["type"] not in stock:
                raise ValueError(f"{where}: the type {r['type']} is not in {a.rooms}")
            d, end = day(r["from"], where), day(r["to"], where)
            while d < end:
                out[d, r["type"]] += whole(r.get("rooms"), where)
                d += dt.timedelta(1)
        live = [b for b in last.values() if not b["gone"]]
        start = day(a.start, "--from") if a.start else min((b["in"] for b in live), default=None)
    except (OSError, ValueError, csv.Error) as e:
        sys.exit(f"error: {e}")
    if start is None:
        sys.exit("error: there is no booking in force; say with --from from which night")
    sold = defaultdict(int)
    for b in live:
        d = b["in"]
        while d < b["out"]:
            sold[d, b["type"]] += b["rooms"]
            d += dt.timedelta(1)
    end = start + dt.timedelta(max(1, a.nights))
    print("night\ttype\trooms\tsold\tblocked\tfree")
    over = 0
    for i in range((end - start).days):
        d = start + dt.timedelta(i)
        for t, total in stock.items():
            free = total - sold[d, t] - out[d, t]
            over += free < 0
            print(f"{d}\t{t}\t{total}\t{sold[d, t]}\t{out[d, t]}\t{free}" + ("\tOVERBOOKED" if free < 0 else ""))
    after = max((d for d, _ in sold if d >= end), default=None)
    if after:
        print(f"note: there are nights booked up to {after}, not shown")
    for n in notes[:10]:
        print(f"note: {n}")
    print(f"{len(live)} bookings in force, {len(last) - len(live)} cancelled, {over} nights overbooked")
    sys.exit(1 if over else 0)


if __name__ == "__main__":
    main()
