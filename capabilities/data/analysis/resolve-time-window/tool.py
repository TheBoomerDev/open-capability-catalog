#!/usr/bin/env python3
"""Turns "last quarter", "la semana pasada" or "Q3 2026" into exact dates, first and last day included."""
import argparse
import datetime as dt
import re
import sys
from zoneinfo import ZoneInfo

UNITS = {"day": "day", "days": "day", "dia": "day", "dias": "day", "week": "week", "weeks": "week", "semana": "week", "semanas": "week", "month": "month", "months": "month",
         "mes": "month", "meses": "month", "quarter": "quarter", "quarters": "quarter", "trimestre": "quarter", "trimestres": "quarter", "year": "year", "years": "year", "ano": "year", "anos": "year"}
UNIT = "|".join(sorted(UNITS, key=len, reverse=True))
MONTHS = ("january february march april may june july august september october november december".split(), "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split())
NUMBER = {w: i + 1 for i, w in enumerate("one two three four five six seven eight nine ten eleven twelve".split())} | {w: i + 1 for i, w in enumerate("uno dos tres cuatro cinco seis siete ocho nueve diez once doce".split())} | {"un": 1, "una": 1, "a": 1}
DAY = dt.timedelta(1)


def plain(t):
    t = " ".join(re.sub(r"[.,¿?¡!]", " ", t.lower()).split())
    for a, b in zip("áéíóúüñ", "aeiouun"):
        t = t.replace(a, b)
    return re.sub(r"^(during|in|for|en|durante|de|from|since)\s+", "", t)


def month(y, m):
    """First and last day of a month; `m` may go below 1 or over 12."""
    y, m = y + (m - 1) // 12, (m - 1) % 12 + 1
    a = dt.date(y, m, 1)
    return a, (dt.date(y + m // 12, m % 12 + 1, 1) - DAY)


def period(unit, day, shift, first, fiscal):
    """The whole calendar period that holds `day`, moved `shift` periods."""
    if unit == "day":
        return (day + shift * DAY,) * 2
    if unit == "week":
        a = day - dt.timedelta((day.weekday() - first) % 7) + shift * 7 * DAY
        return a, a + 6 * DAY
    if unit == "month":
        return month(day.year, day.month + shift)
    size = 3 if unit == "quarter" else 12
    start = day.month - (day.month - fiscal) % size + shift * size
    return month(day.year, start)[0], month(day.year, start + size - 1)[1]


def resolve(text, today, first=0, fiscal=1):
    """(first day, last day, how it was read)"""
    t = plain(text)
    per = lambda u, n=0: period(UNITS[u], today, n, first, fiscal)
    if t in ("today", "hoy"):
        return (*per("day"), "today")
    if t in ("yesterday", "ayer"):
        return (*per("day", -1), "the day before")
    if m := re.fullmatch(r"(?:the )?(?:day before yesterday)|anteayer|antes de ayer", t):
        return (*per("day", -2), "two days before")
    if m := re.fullmatch(rf"(?:this|current|(?:est[ea]|el|la) (?=\w+$))\s*({UNIT})(?: (?:so far|actual|en curso))?|(?:el|la|lo que va de|lo que llevamos de) ({UNIT})(?: actual| en curso)?|({UNIT}) to date", t):
        u = m[1] or m[2] or m[3]
        return per(u)[0], today, f"this {UNITS[u]} so far, up to today"
    if m := re.fullmatch(rf"(?:the )?(?:last|previous) ({UNIT})|(?:el |la )?({UNIT}) (?:pasad[oa]|anterior)|(?:el|la) (?:ultim[oa]) ({UNIT})(?: complet[oa])?", t):
        u = m[1] or m[2] or m[3]
        return (*per(u, -1), f"the whole {UNITS[u]} before this one")
    if m := re.fullmatch(rf"(?:the )?next ({UNIT})|(?:el |la )?({UNIT}) que viene|(?:el |la )?proxim[oa] ({UNIT})", t):
        u = m[1] or m[2] or m[3]
        return (*per(u, 1), f"the whole {UNITS[u]} after this one")
    if m := re.fullmatch(rf"(?:the |los |las )?(?:last|past|previous|ultim[oa]s?) (\w+) ({UNIT})|(?:los |las )?(\w+) ultim[oa]s ({UNIT})", t):
        n, u = m[1] or m[3], m[2] or m[4]
        n = int(n) if n.isdigit() else NUMBER.get(n, 0)
        if 0 < n < 1000:
            if UNITS[u] in ("day", "week"):
                days = n * (7 if UNITS[u] == "week" else 1)
                return today - (days - 1) * DAY, today, f"{days} days ending today, today included"
            return per(u, -n)[0], per(u, -1)[1], f"the {n} whole {UNITS[u]}s before this one"
    if m := re.fullmatch(r"(?:q([1-4])|t([1-4])|([1-4])[ot]?)(?: ?(?:trimestre|quarter))?(?: de(?:l)?| of)? ?(\d{4})?", t):
        if (m[1] or m[2]) or "trimestre" in t or "quarter" in t:
            q = int(m[1] or m[2] or m[3])
            year = int(m[4]) if m[4] else period("year", today, 0, first, fiscal)[0].year
            a = month(year, fiscal + (q - 1) * 3)[0]
            return a, month(a.year, a.month + 2)[1], f"quarter {q}" + (" of the year that begins in month " + str(fiscal) if fiscal != 1 else "") + ("" if m[4] else ", of the current year because none was given")
    if m := re.fullmatch(r"([a-z]+)(?: (?:de|of|del))?(?: (\d{4}))?", t):
        for names in MONTHS:
            if m[1] in names:
                n = names.index(m[1]) + 1
                year = int(m[2]) if m[2] else today.year - (n > today.month)
                return (*month(year, n), "that month" + ("" if m[2] else ", the latest one because no year was given"))
    if m := re.fullmatch(r"(?:year |ano )?(\d{4})", t):
        return dt.date(int(m[1]), 1, 1), dt.date(int(m[1]), 12, 31), "that calendar year"
    if m := re.fullmatch(r"(\d{4})-(\d\d)", t):
        return (*month(int(m[1]), int(m[2])), "that month")
    raise ValueError(f"“{text}” is not a window it can read without guessing. Ask for the dates, or say it as: last quarter, last 30 days, this month, Q3 2026, March 2026")


def main():
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("window", help="in English or Spanish, in quotes")
    a.add_argument("--today", metavar="YYYY-MM-DD", help="count from this day (default, today)")
    a.add_argument("--zone", default="UTC", help="time zone that decides which day it is and the instants (UTC)")
    a.add_argument("--week-starts", choices=("monday", "sunday"), default="monday")
    a.add_argument("--fiscal", type=int, default=1, choices=range(1, 13), metavar="MONTH", help="month the business year begins (1)")
    a = a.parse_args()
    try:
        # UTC needs no time zone database, which Python on Windows does not bring.
        zone = dt.timezone.utc if a.zone == "UTC" else ZoneInfo(a.zone)
        today = dt.date.fromisoformat(a.today) if a.today else dt.datetime.now(zone).date()
        start, end, how = resolve(a.window, today, 6 if a.week_starts == "sunday" else 0, a.fiscal)
    except (ValueError, OSError, KeyError, OverflowError) as e:
        sys.exit(f"error: {e}")
    instant = lambda d: dt.datetime(d.year, d.month, d.day, tzinfo=zone)
    days = (end - start).days + 1
    print(f"{start} to {end}: {days} day{'s' if days > 1 else ''}, both included")
    print(f"read as {how}. Counted from {today}, {a.zone}.")
    print(f"for a query: >= {instant(start).isoformat()} and < {instant(end + DAY).isoformat()}")


if __name__ == "__main__":
    main()
