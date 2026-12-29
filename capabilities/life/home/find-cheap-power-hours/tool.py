#!/usr/bin/env python3
"""Finds the cheapest hours in a row in a list of electricity prices, and what it saves to move a consumption there."""
import argparse
import csv
import datetime as dt
import io
import json
import re
import sys

HOUR = dt.timedelta(hours=1)
NAMES = {"1001": "PVPC", "600": "Spot price, without tolls or taxes"}


def redata(text):
    """{identifier: {start of the hour: €/kWh}} of an answer of REData. What comes by quarters is averaged by hour."""
    out = {}
    for x in json.loads(text).get("included", []):
        quarters = {}
        for v in x["attributes"]["values"]:
            quarters.setdefault(dt.datetime.fromisoformat(v["datetime"]).replace(minute=0), []).append(v["value"] / 1000)
        out[x["id"]] = {h: sum(p) / len(p) for h, p in quarters.items()}
    return out


def table(text, per_mwh):
    """{start of the hour: €/kWh} of a CSV whose first two columns are the time and the price."""
    first = text.split("\n", 1)[0]
    out = {}
    for row in csv.reader(io.StringIO(text), delimiter=";" if ";" in first else "\t" if "\t" in first else ","):
        if len(row) > 1 and re.match(r"\s*\d{4}-\d\d-\d\d", row[0]):
            out[dt.datetime.fromisoformat(row[0].strip().replace(" ", "T"))] = float(row[1].strip().replace(",", ".")) / (1000 if per_mwh else 1)
    if out and not per_mwh and sorted(out.values())[len(out) // 2] > 3:
        sys.exit("error: over 3 per kWh. If the prices are per MWh, add --per-mwh")
    return out


def clock(text):
    a, b = (int(x) for x in text.split("-"))
    if not (0 <= a <= 23 and 0 <= b <= 24 and a != b):
        raise ValueError
    return a, b


def runs(prices, hours, allowed):
    """[(average, start, end)] of every stretch of `hours` in a row whose hours are all allowed, cheapest first."""
    out, own = [], {h: h for h in prices}  # the same hour with the clock of its own day: it changes in March and October
    for h in prices:
        stretch = [own.get(h + n * HOUR) for n in range(hours)]
        if all(x and allowed(x) for x in stretch):
            out.append((sum(prices[x] for x in stretch) / hours, h, own.get(h + hours * HOUR, stretch[-1] + HOUR)))
    return sorted(out)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("file", help="answer of REData in JSON, or a CSV with time and price; - reads what arrives")
    p.add_argument("--hours", type=int, default=2, help="hours in a row that are needed (2)")
    p.add_argument("--between", type=clock, metavar="HH-HH", help="only from one hour to another, for example 8-23 or 22-8")
    p.add_argument("--after", type=dt.datetime.fromisoformat, metavar="YYYY-MM-DDTHH:MM", help="leave out what starts before")
    p.add_argument("--kwh", type=float, help="what the appliance uses in that time")
    p.add_argument("--per-mwh", action="store_true", help="the prices of the CSV are per MWh")
    a = p.parse_args()
    try:
        text = sys.stdin.read() if a.file == "-" else open(a.file, encoding="utf-8-sig").read()
        if text.lstrip().startswith("{"):
            series = redata(text)
            which = next((x for x in NAMES if series.get(x)), None)
            prices, name = series.get(which, {}), NAMES.get(which, "")
        else:
            prices, name = table(text, a.per_mwh), "Prices"
    except (OSError, ValueError, KeyError, TypeError) as e:
        sys.exit(f"error: the prices cannot be read: {e}")
    if not prices or a.hours < 1:
        sys.exit("error: there are no prices in that file" if not prices else "error: at least one hour")
    zone = min(prices).tzinfo
    if a.after:
        prices = {h: x for h, x in prices.items() if h >= (a.after if a.after.tzinfo or not zone else a.after.replace(tzinfo=zone))}
    first, last = a.between or (0, 24)
    fits = runs(prices, a.hours, lambda h: first <= h.hour < last if first < last else h.hour >= first or h.hour < last)
    if not fits:
        sys.exit(f"error: {a.hours} hours in a row do not fit there")
    says = lambda x: f"{x[1]:%a %d %b, %H:%M} to {x[2]:%H:%M}, {x[0]:.4f} €/kWh"
    best, worst = fits[0], fits[-1]
    print(f"{name}: {len(prices)} hours, from {min(prices.values()):.4f} to {max(prices.values()):.4f} €/kWh")
    if name == NAMES["600"]:
        print("The PVPC is not in the file. The one of tomorrow is usually published by 20:45, Madrid time")
    print(f"Cheapest {a.hours} h in a row: {says(best)}")
    other = next((x for x in fits if abs(x[1] - best[1]) >= a.hours * HOUR), None)
    if other:
        print(f"Next, apart from those: {says(other)}")
    print(f"Dearest: {says(worst)}")
    if a.kwh:
        print(f"Using {a.kwh:g} kWh: {best[0] * a.kwh:.2f} € in the cheapest, {worst[0] * a.kwh:.2f} € in the dearest")
    print("It only holds for a contract that charges by these prices, such as the PVPC. With a fixed price, the hours are those of the contract.")


if __name__ == "__main__":
    main()
