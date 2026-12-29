#!/usr/bin/env python3
"""What a vehicle that works costs per kilometre and per occupied kilometre, and what an hour has to bring in."""
import argparse
import csv
import io
import re
import sys
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

PER = {"year": None, "month": 12, "week": 52, "km": None, "100km": None}


def number(v, where):
    if not re.fullmatch(r"\d+(?:[.,]\d+)?", v.strip()):
        raise ValueError(f"{where}: “{v}” is not a number (write 1250.5 or 1250,5, without thousands separators)")
    return Decimal(v.strip().replace(",", "."))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("costs", help="CSV: concept, amount, per (year, month, week, km or 100km)")
    p.add_argument("--km", required=True, help="kilometres driven in a year, empty ones included")
    p.add_argument("--occupied", help="share of those kilometres with a fare or a load, in %%")
    p.add_argument("--hours", help="hours worked in a year")
    p.add_argument("--want", default="0", help="what the driver wants to earn in a year, before their own taxes")
    a = p.parse_args()
    try:
        km, want = number(a.km, "--km"), number(a.want, "--want")
        share = number(a.occupied, "--occupied") if a.occupied else None
        hours = number(a.hours, "--hours") if a.hours else None
        if not km or share is not None and not 0 < share <= 100 or hours is not None and not hours:
            raise ValueError("kilometres and hours are more than zero, and the occupied share goes from 1 to 100")
        body = Path(a.costs).read_text("utf-8-sig")
        rows = csv.DictReader(io.StringIO(body, newline=""), delimiter=max(";\t,", key=body.split("\n", 1)[0].count))
        if [n for n in ("concept", "amount", "per") if n not in (rows.fieldnames or [])]:
            raise ValueError("the columns are concept, amount and per")
        lines = []
        for r in rows:
            where, per = f"line {rows.line_num}", (r["per"] or "").strip().lower()
            if per not in PER:
                raise ValueError(f"{where}: “{r['per']}” is not one of {', '.join(PER)}")
            v = number(r["amount"] or "", where)
            lines.append((r["concept"], v * km if per == "km" else v * km / 100 if per == "100km" else v * (PER[per] or 1), "km" in per))
        if not lines:
            raise ValueError("there are no costs")
    except (OSError, ValueError, csv.Error) as e:
        sys.exit(f"error: {e}")
    c = lambda v, to="0.01": v.quantize(Decimal(to), ROUND_HALF_UP)
    total, moving = sum(x[1] for x in lines), sum(x[1] for x in lines if x[2])
    print(f"{c(total)} a year · {c(total / km, '0.001')} per km driven: {c(moving / km, '0.001')} for moving, {c((total - moving) / km, '0.001')} for having it")
    for name, v, _ in sorted(lines, key=lambda x: -x[1]):
        print(f"  {name}: {c(v)} ({c(v * 100 / total, '1') if total else 0} %)")
    need = total + want
    if share:
        print(f"each occupied km has to bring in {c(need / (km * share / 100), '0.001')}" + (f" to earn {c(want)}" if want else " to cover costs"))
    if hours:
        print(f"each hour has to bring in {c(need / hours)}" + (f" to earn {c(want)}" if want else " to cover costs"))
    print("Without the VAT that is recovered. Depreciation is a cost even if nobody sends a bill for it.")


if __name__ == "__main__":
    main()
