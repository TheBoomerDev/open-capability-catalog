#!/usr/bin/env python3
"""How many bars to buy and how to cut them, counting what the saw takes. Says whether fewer bars are impossible or it just found none."""
import argparse
import re
import sys
from collections import Counter

NODES = 300000


def first_fit(pieces, room, kerf):
    """Longest piece first, each one in the bar where it leaves least."""
    bars, free = [], []
    for p in pieces:
        fits = [i for i, f in enumerate(free) if f >= p]
        if fits:
            i = min(fits, key=lambda i: free[i])
        else:
            bars.append([])
            free.append(room)
            i = len(bars) - 1
        bars[i].append(p)
        free[i] -= p
    return bars


def bound(pieces, room):
    """No plan uses fewer bars: by total length, and by pieces too long to share (Martello and Toth)."""
    best = -(-sum(pieces) // room)
    for k in sorted({p for p in pieces if 2 * p <= room} | {0}):
        big = [p for p in pieces if p > room - k]
        half = [p for p in pieces if room - k >= p and 2 * p > room]
        small = [p for p in pieces if 2 * p <= room and p >= k]
        left = len(half) * room - sum(half)
        best = max(best, len(big) + len(half) + max(0, -(-(sum(small) - left) // room)))
    return best


def fit(pieces, room, bars):
    """A plan in exactly `bars` bars, None if it cannot be, or 'unknown' if the search is cut short. Fills one bar at a time."""
    sizes = sorted(Counter(pieces).items(), reverse=True)
    lengths, left, seen, nodes = [s for s, _ in sizes], [n for _, n in sizes], set(), [0]
    smallest = lengths[-1]

    def fillings(i, free, taken):
        """Ways to fill a bar that starts with the longest piece left; only those where nothing else fits."""
        if i == len(lengths):
            if not any(left[j] > taken[j] and lengths[j] <= free for j in range(len(lengths))):
                yield tuple(taken), free
            return
        for n in range(min(left[i], taken[i] + free // lengths[i]), taken[i] - 1, -1):
            more = n - taken[i]
            taken[i] += more
            yield from fillings(i + 1, free - more * lengths[i], taken)
            taken[i] -= more

    def go(k):
        if not any(left):
            return []
        nodes[0] += 1
        if nodes[0] > NODES:
            raise TimeoutError
        state = tuple(left)
        need = sum(a * b for a, b in zip(lengths, left))
        if k == 0 or need > k * room or (k, state) in seen:
            return None
        first = next(i for i, n in enumerate(left) if n)
        start = [0] * len(lengths)
        start[first] = 1
        for take, free in fillings(first, room - lengths[first], start):
            nodes[0] += 1
            if nodes[0] > NODES:
                raise TimeoutError
            if need - (room - free) > (k - 1) * room:
                continue
            for i, n in enumerate(take):
                left[i] -= n
            rest = go(k - 1)
            for i, n in enumerate(take):
                left[i] += n
            if rest is not None:
                return [[lengths[i] for i, n in enumerate(take) for _ in range(n)], *rest]
        seen.add((k, state))
        return None

    try:
        return go(bars)
    except TimeoutError:
        return "unknown"


def main():
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("pieces", nargs="+", metavar="LENGTHxQUANTITY", help="1200x4 700x2 …, all in the same unit")
    a.add_argument("--bar", type=int, required=True, metavar="LENGTH", help="length of the bar you buy")
    a.add_argument("--kerf", type=int, default=0, metavar="WIDTH", help="what each cut of the saw takes (0)")
    a.add_argument("--trim", type=int, default=0, metavar="LENGTH", help="what is discarded from each bar before starting (0)")
    a = a.parse_args()
    pieces = []
    for p in a.pieces:
        m = re.fullmatch(r"(\d+)(?:[xX×](\d+))?", p)
        if not m or int(m[1]) == 0:
            sys.exit(f"error: “{p}” is not LENGTHxQUANTITY, in whole numbers (use millimetres)")
        pieces += [int(m[1])] * int(m[2] or 1)
    usable = a.bar - a.trim
    if a.kerf < 0 or a.trim < 0 or not pieces or len(pieces) > 2000:
        sys.exit("error: lengths cannot be negative, and it takes from 1 to 2000 pieces")
    if max(pieces) > usable:
        sys.exit(f"error: a piece of {max(pieces)} does not come out of a bar with {usable} usable")
    # n pieces need n-1 cuts between them: adding one kerf to each piece and one to the bar says the same.
    grown, room = sorted((p + a.kerf for p in pieces), reverse=True), usable + a.kerf
    plan, least = first_fit(grown, room, a.kerf), bound(grown, room)
    proven = True
    while len(plan) > least:
        better = fit(grown, room, len(plan) - 1)
        if better is None:
            break
        if better == "unknown":
            proven = False
            break
        plan = better
    waste = len(plan) * a.bar - sum(pieces)
    print(f"{len(plan)} bars of {a.bar} for {len(pieces)} pieces: " + ("fewer is impossible" if proven else f"the best found; no fewer than {least} are possible, and it is not known whether {len(plan) - 1} would do"))
    for (cut, n) in Counter(tuple(sorted((g - a.kerf for g in b), reverse=True)) for b in plan).items():
        rest = usable - sum(cut) - a.kerf * (len(cut) - 1)
        print(f"  {n} × " + " + ".join(map(str, cut)) + f"   left over {max(0, rest - a.kerf) if rest else 0}")
    print(f"not used as pieces: {waste} of {len(plan) * a.bar} ({waste / (len(plan) * a.bar):.0%}), saw and trim included. Counts {a.kerf} per cut and {a.trim} of trim per bar.")


if __name__ == "__main__":
    main()
