#!/usr/bin/env python3
"""Working days between two dates, both included, or the date N working days after (or before, if negative) the first."""
import argparse
import re
import sys
from datetime import date, timedelta


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("start", help="YYYY-MM-DD")
    p.add_argument("end", help="YYYY-MM-DD, or a number of working days")
    p.add_argument("--off", nargs="+", default=[], help="holidays, YYYY-MM-DD")
    p.add_argument("--off-file", help="text file with holidays, YYYY-MM-DD; other text is ignored, but dates only in another order are an error")
    # A negative number of days is a value, not an option.
    p._negative_number_matcher = re.compile(r"-\d+$")
    a = p.parse_args()
    try:
        listed = list(a.off)
        if a.off_file:
            with open(a.off_file, encoding="utf-8") as f:
                text = f.read()
            found = re.findall(r"\b\d{4}-\d\d-\d\d\b", text)
            # A file written in another order would give no holiday without a word, and the count would look right.
            if not found and (other := re.search(r"\b\d{1,2}[/.-]\d{1,2}[/.-]\d{4}\b", text)):
                raise ValueError(f"{a.off_file}: “{other[0]}” is not YYYY-MM-DD; write the holidays as YYYY-MM-DD")
            listed += found
        off, start = {date.fromisoformat(d) for d in listed}, date.fromisoformat(a.start)
        works = lambda d: d.weekday() < 5 and d not in off
        if re.fullmatch(r"-?\d+", a.end):
            left, step, day = abs(int(a.end)), timedelta(days=-1 if a.end.startswith("-") else 1), start
            if left > 100_000:
                raise ValueError("up to 100000 working days")
            while left:
                day += step
                left -= works(day)
            print(f"{day.isoformat()} ({day:%A}), {a.end} working days from {start.isoformat()}")
            return
        end = date.fromisoformat(a.end)
        if end < start:
            raise ValueError("the second date is before the first")
        span = [start + timedelta(days=i) for i in range((end - start).days + 1)]
        week = sum(d.weekday() < 5 for d in span)
        working = sum(map(works, span))
        print(f"{working} working days in {len(span)} days: {len(span) - week} at weekends, {week - working} holidays")
    except (OSError, ValueError, OverflowError) as e:
        sys.exit(f"error: {e}")


main()
