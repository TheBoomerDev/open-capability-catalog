#!/usr/bin/env python3
"""Water, food, fuel and other supplies for a group in the field: totals with reserve, weight and vehicle loads."""
import argparse
import csv
import io
import math
import re
import sys
from pathlib import Path

BY = ("person-day", "person", "vehicle-km", "day", "once")


def number(v, where):
    if not re.fullmatch(r"\d+(?:[.,]\d+)?", v.strip()):
        raise ValueError(f"{where}: “{v}” is not a number (write 1250.5 or 1250,5, without thousands separators)")
    return float(v.strip().replace(",", "."))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("rates", help=f"CSV: item, rate, unit, by ({', '.join(BY)}), and if known kg (weight of one unit)")
    p.add_argument("--people", type=int, required=True)
    p.add_argument("--days", type=int, required=True)
    p.add_argument("--reserve", default="0", help="extra days of everything counted by day")
    p.add_argument("--vehicle-km", default="0", help="kilometres of all the vehicles together")
    p.add_argument("--load", help="kilos one vehicle carries")
    p.add_argument("--resupply", type=int, help="days between deliveries, to size each one")
    a = p.parse_args()
    try:
        reserve, km, load = number(a.reserve, "--reserve"), number(a.vehicle_km, "--vehicle-km"), number(a.load, "--load") if a.load else None
        if a.people < 1 or a.days < 1 or load == 0 or a.resupply is not None and a.resupply < 1:
            raise ValueError("people, days, load and resupply are more than zero")
        body = Path(a.rates).read_text("utf-8-sig")
        rows = csv.DictReader(io.StringIO(body, newline=""), delimiter=max(";\t,", key=body.split("\n", 1)[0].count))
        if [n for n in ("item", "rate", "unit", "by") if n not in (rows.fieldnames or [])]:
            raise ValueError("the columns are item, rate, unit and by")
        lines = []
        # Rounded up, so that half a kit is one kit and not none; round() first, so that 3.0000000000000004 is 3.
        up = lambda q: math.ceil(round(q, 6))
        for r in rows:
            where, by = f"line {rows.line_num}", (r["by"] or "").strip().lower()
            if by not in BY:
                raise ValueError(f"{where}: “{r['by']}” is not one of {', '.join(BY)}")
            if by == "vehicle-km" and not km:
                raise ValueError(f"{where}: {r['item']} goes by vehicle-km; give --vehicle-km")
            times = lambda days: {"person-day": a.people * days, "person": a.people, "vehicle-km": km, "day": days, "once": 1}[by]
            rate = number(r["rate"] or "", where)
            weight = number(r["kg"], where) if (r.get("kg") or "").strip() else None
            lines.append((r["item"], up(rate * times(a.days + reserve)), r["unit"], weight, up(rate * times(a.resupply)) if a.resupply and "day" in by else None))
        if not lines:
            raise ValueError("there are no items")
    except (OSError, ValueError, csv.Error) as e:
        sys.exit(f"error: {e}")
    print(f"{a.people} people, {a.days} days" + (f" and {reserve:g} of reserve" if reserve else ""))
    for item, q, unit, kg, each in lines:
        print(f"  {item}: {q:,.0f} {unit}" + (f", {q * kg:,.0f} kg" if kg is not None else ", weight unknown") + (f" · {each:,.0f} {unit} every {a.resupply} days" if each else ""))
    known = sum(q * kg for _, q, _, kg, _ in lines if kg is not None)
    print(f"weight: {known:,.0f} kg" + (f" · {math.ceil(known / load)} loads of {load:,.0f} kg" if load else ""))
    if any(x[3] is None for x in lines):
        print("The weight is short: there are items without it.")
    print("The rates are yours: heat, effort, altitude and illness raise the water. Containers and packaging also weigh.")


if __name__ == "__main__":
    main()
