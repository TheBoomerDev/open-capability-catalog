#!/usr/bin/env python3
"""Attack rates, relative risk with its interval and exact test for each exposure of a line list."""
import argparse
import csv
import io
import math
import sys
from pathlib import Path

YES, NO = {"1", "y", "yes", "true", "si", "sí", "s"}, {"0", "n", "no", "false"}


def exact(a, b, c, d):
    """Two-sided Fisher test: the tables with the same margins that are as unlikely as this one, or more."""
    ill, exposed, n = a + c, a + b, a + b + c + d
    way = lambda k: math.comb(exposed, k) * math.comb(n - exposed, ill - k)
    here = way(a)
    ways = [way(k) for k in range(max(0, ill - (n - exposed)), min(ill, exposed) + 1)]
    return sum(w for w in ways if w <= here) / math.comb(n, ill)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("list", help="CSV, one row per person: a column that says who fell ill and one per exposure, with yes/no or 1/0; empty is unknown")
    p.add_argument("--ill", default="ill", help="name of the column that says who fell ill")
    p.add_argument("--skip", default="", help="columns that are not exposures, separated by commas")
    a = p.parse_args()
    try:
        body = Path(a.list).read_text("utf-8-sig")
        rows = csv.DictReader(io.StringIO(body, newline=""), delimiter=max(";\t,", key=body.split("\n", 1)[0].count))
        names = rows.fieldnames or []
        if a.ill not in names:
            raise ValueError(f"no column “{a.ill}”; there are: {', '.join(names)}")
        skip = {x.strip() for x in a.skip.split(",") if x.strip()}
        if skip - set(names):
            raise ValueError(f"no column “{sorted(skip - set(names))[0]}”")
        exposures = [n for n in names if n != a.ill and n not in skip]
        people = []
        for r in rows:
            if None in r or None in r.values():
                raise ValueError(f"line {rows.line_num}: its fields do not match the header")
            seen = {}
            for n in [a.ill, *exposures]:
                v = r[n].strip().lower()
                if v and v not in YES | NO:
                    raise ValueError(f"line {rows.line_num}, column {n}: “{r[n]}” is not yes or no; leave out with --skip what is not an exposure")
                seen[n] = None if not v else v in YES
            if seen[a.ill] is None:
                raise ValueError(f"line {rows.line_num}: it does not say whether this person fell ill")
            people.append(seen)
        if not people or not exposures:
            raise ValueError("there are no people or no exposures")
    except (OSError, ValueError, csv.Error) as e:
        sys.exit(f"error: {e}")
    sick = sum(x[a.ill] for x in people)
    print(f"{sick} ill of {len(people)}: overall attack rate {sick / len(people):.1%}")
    out = []
    for n in exposures:
        t = {(e, i): sum(x[n] is e and x[a.ill] is i for x in people) for e in (True, False) for i in (True, False)}
        A, B, C, D = t[True, True], t[True, False], t[False, True], t[False, False]
        lost = len(people) - A - B - C - D
        tail = f" · {lost} unknown" if lost else ""
        if not A + B or not C + D:
            out.append((-1, f"{n}: everybody or nobody was exposed, it cannot be compared{tail}"))
            continue
        r1, r0 = A / (A + B), C / (C + D)
        text = f"{n}: exposed {A}/{A + B} ({r1:.0%}), not exposed {C}/{C + D} ({r0:.0%})"
        if A and C:
            rr, se = r1 / r0, math.sqrt(1 / A - 1 / (A + B) + 1 / C - 1 / (C + D))
            text += f", RR {rr:.2f} (95 % CI {rr * math.exp(-1.96 * se):.2f} to {rr * math.exp(1.96 * se):.2f})"
        else:
            rr = math.inf if A else 0
            text += ", RR without a finite value: " + ("nobody fell ill without it" if A else "nobody exposed fell ill")
        q = exact(A, B, C, D)
        text += (", p <0.0001" if q < .0001 else f", p {q:.4f}") + (f", explains {A} of {A + C} cases" if A + C else "")
        out.append((rr, text + tail))
    for _, text in sorted(out, key=lambda x: -x[0]):
        print("  " + text)
    print("An association is not the source: look for a high rate in the exposed, a low one in the rest and most cases explained; then the laboratory and the traceback.")
    if len(exposures) > 1:
        print(f"{len(exposures)} exposures were compared: some small p comes up by chance.")


if __name__ == "__main__":
    main()
