#!/usr/bin/env python3
"""Pairs of records that are probably the same person or thing, in one file or between two, without a shared identifier.

Each field is worth what it proves: agreeing on a rare surname weighs more than agreeing on a common one, and a typo less
than a different name. The weights are learned from the file itself (Fellegi and Sunter, 1969), so no examples are needed.
It prints row numbers or your identifiers, never the data, unless you ask for it with --show."""
import argparse
import csv
import functools
import io
import itertools
import math
import random
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

csv.field_size_limit(1 << 24)
KINDS = ("text", "date", "digits", "exact")
SAME, CLOSE, OTHER = 0, 1, 2
SIGN = {SAME: "=", CLOSE: "~", OTHER: "x", None: "?"}
START, TRUST = (.90, .07, .03), 5.0  # what is expected of two records of the same one, and how many pairs that is worth
KIN = .03  # how often relatives coincide in what they do not share: twins in the birth, father and son in the name
SAMPLE, LIMIT = 200_000, 1_500_000  # pairs at random that say what coinciding by chance is, and the most that are compared


# --- Reading and cleaning -----------------------------------------------------------------------

def load(path):
    raw = Path(path).read_bytes()
    try:
        body = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        body = raw.decode("cp1252", "replace")
    first = body.split("\n", 1)[0]
    rows = [r for r in csv.reader(io.StringIO(body), delimiter="\t" if Path(path).suffix.lower() == ".tsv" else max(",;\t|", key=first.count)) if r]
    if len(rows) < 2:
        raise ValueError(f"{path}: it has no records")
    names = [n.strip() for n in rows[0]]
    for k, r in enumerate(rows):
        if len(r) > len(names):
            raise ValueError(f"{path}: row {k + 1} has {len(r)} values and the header {len(names)}")
    return names, [dict(zip(names, (v.strip() for v in r + [""] * (len(names) - len(r))))) for r in rows[1:]]


def plain(v):
    v = "".join(c for c in unicodedata.normalize("NFKD", v.casefold()) if not unicodedata.combining(c))
    return " ".join(re.sub(r"[\W_]+", " ", v).split())


def day(v):
    """yyyymmdd, or nothing. 03/04/1990 is the third of April: the day goes first, as in most of the world, unless the year does."""
    n = re.findall(r"\d+", v)
    if len(n) == 1 and len(n[0]) == 8:
        n = [n[0][:4], n[0][4:6], n[0][6:]]
    if len(n) < 3:
        return ""
    y, m, d = n[:3] if len(n[0]) == 4 else (n[2], n[1], n[0])
    return f"{int(y):04d}{int(m):02d}{int(d):02d}" if len(y) == 4 and 0 < min(int(m), int(d)) < 13 and max(int(m), int(d)) < 32 else ""


# Of a telephone or an identity number, the figures, without the country code or the zeros a spreadsheet eats.
CLEAN = {"text": plain, "date": day, "digits": lambda v: re.sub(r"\D", "", v)[-9:].lstrip("0"), "exact": lambda v: v.casefold()}


# --- Comparing ----------------------------------------------------------------------------------

def typo(a, b):
    """Whether one slip separates them: a character more, less or changed, or two swapped."""
    if abs(len(a) - len(b)) > 1:
        return False
    i = next((k for k, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
    a, b = a[i:], b[i:]
    return a[1:] == b[1:] or a[1:] == b or a == b[1:] or a[:2] == b[1::-1] and a[2:] == b[2:]


def alike(a, b, least=.88):
    """Whether two names are nearly the same: Jaro-Winkler, how much of them coincides, and more if they begin alike."""
    start = next((k for k, (x, y) in enumerate(zip(a[:4], b[:4])) if x != y), min(4, len(a), len(b)))
    score = lambda hits, moved: (lambda jaro: jaro + start * .1 * (1 - jaro))((hits / len(a) + hits / len(b) + (hits - moved) / hits) / 3)
    common = sum(min(a.count(c), b.count(c)) for c in set(a))
    if not common or score(common, 0) < least:  # most pairs end here, without looking at the order
        return False
    reach = max(max(len(a), len(b)) // 2 - 1, 0)
    used, hits = [False] * len(b), []
    for i, x in enumerate(a):
        for j in range(max(0, i - reach), min(len(b), i + reach + 1)):
            if not used[j] and b[j] == x:
                used[j] = True
                hits.append(x)
                break
    return bool(hits) and score(len(hits), sum(x != y for x, y in zip(hits, (y for y, u in zip(b, used) if u))) / 2) >= least


@functools.lru_cache(maxsize=1 << 20)
def level(kind, a, b):
    """The same, close, or another one. None if somebody left it empty: that proves nothing."""
    if not a or not b:
        return None
    if a == b:
        return SAME
    if kind == "exact":
        return OTHER
    if kind == "digits":
        return CLOSE if min(len(a), len(b)) > 4 and typo(a, b) else OTHER
    if kind == "date":  # a slip, or the day and the month the other way round
        return CLOSE if typo(a, b) or a == b[:4] + b[6:] + b[4:6] else OTHER
    x, y = sorted(a.split()), sorted(b.split())
    if x == y:  # “García, Ana” is “Ana García”
        return SAME
    few, many = sorted((x, y), key=len)
    begins = lambda t: any(t == o or len(t) == 1 and o.startswith(t) or len(o) == 1 and t.startswith(o) for o in many)
    if len(few) > 1 and all(map(begins, few)):  # a second surname missing, or a name cut to its initial
        return CLOSE
    return CLOSE if alike(a, b) or (len(x) > 1 or len(y) > 1) and alike(" ".join(x), " ".join(y)) else OTHER


def draw(n, m, one):
    """Pairs at random, or all of them if they are few."""
    if n * m <= SAMPLE:
        return [(i, j) for i in range(n) for j in range(i + 1 if one else 0, m)]
    rng = random.Random(1969)
    return [(i, j) for i, j in ((int(rng.random() * n), int(rng.random() * m)) for _ in range(SAMPLE)) if not one or i != j]


def candidates(blocks, left, right, one):
    """Pairs worth comparing, and how many of the keys they share."""
    if not blocks:
        return {(i, j): 1 for i in range(len(left)) for j in range(i + 1 if one else 0, len(right))}
    found = Counter()
    for block in blocks:
        places = defaultdict(list)
        key = lambda r: tuple(r[f][:size] if size else r[f] for f, size in block)
        for j, r in enumerate(right):
            if all(key(r)):
                places[key(r)].append(j)
        if len(found) + sum(len(places.get(key(r), ())) for r in left) // (2 if one else 1) > LIMIT:
            raise ValueError(f"more than {LIMIT:,} pairs to compare: use narrower keys, as in birth or surname:4+postcode, or a program for large files such as Splink")
        found.update((i, j) for i, r in enumerate(left) for j in places.get(key(r), ()) if not one or i < j)
    return found


def learn(seen, by_chance, shared, whole):
    """What each field proves and how many pairs are the same, adjusting one to the other until nothing moves (EM)."""
    m = [list(START) for _ in by_chance]
    share = min(.4, max(1.0, len(seen) ** .5) / whole)
    house = share if shared else 0.0

    def weigh(levels, values):
        """How probable it is that they are the same, and that they are two who share a house or a firm."""
        same, kin = share, house
        for k, x in enumerate(levels):
            if x is not None:
                u = values[k] if x == SAME and values[k] else by_chance[k][x]
                same *= m[k][x] / u
                kin *= m[k][x] / u if k in shared else max(KIN / u, 1) if x != OTHER else 1
        whole = same + kin + 1 - share - house
        return same / whole, kin / whole
    for _ in range(300):
        sums, total, kins = [[TRUST * s for s in START] for _ in m], 0.0, 0.0
        for levels, values, times in seen:
            p, q = weigh(levels, values)
            total, kins = total + p * times, kins + q * times
            for k, x in enumerate(levels):
                if x is not None:
                    sums[k][x] += p * times
        new = [[s / sum(row) for s in row] for row in sums]
        moved = max(abs(a - b) for x, y in zip(new, m) for a, b in zip(x, y))
        m, share, house = new, min(.4, max(total, .5) / whole), min(.4, max(kins, .5) / whole) if shared else 0.0
        if moved < 1e-5:
            break
    return m, lambda *pair: weigh(*pair)[0]


def join(pairs, one):
    """Who is with whom, following the pairs: a record of the second file is (1, number)."""
    group = {}
    def head(n):
        while group.setdefault(n, n) != n:
            group[n] = group[group[n]]
            n = group[n]
        return n
    for i, j in pairs:
        group[head((0, i))] = head((0 if one else 1, j))
    return {n: head(n) for n in list(group)}


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("files", nargs="+", metavar="FILE", help="one CSV, to find repeated records, or two, to join them")
    p.add_argument("--compare", required=True, metavar="FIELD[:KIND],…", help=f"what tells one from another. Kinds: {', '.join(KINDS)}. If the name changes in the second file: birth=born:date")
    p.add_argument("--shared", metavar="FIELD,…|none", help="of those, the ones that relatives or colleagues have in common, such as surname, address and telephone, so that two brothers do not pass for one person; or none")
    p.add_argument("--block", default="", metavar="KEY,…", help="compare only pairs that share one of these keys: birth, or surname:4+postcode. Without it, all of them")
    p.add_argument("--id", help="column with your identifier; without it, the row number, where the header is 1")
    p.add_argument("--sure", type=float, default=.95, help="from this chance on, they are taken for the same")
    p.add_argument("--maybe", type=float, default=.50, help="from this chance on, somebody has to look")
    p.add_argument("--limit", type=int, default=12, help="lines to print; 0 prints them all")
    p.add_argument("--groups", action="store_true", help="print who is with whom, a line for each one, and not the pairs")
    p.add_argument("--show", action="store_true", help="print also what both records say. They are the data of the people in them")
    a = p.parse_args()
    try:
        if len(a.files) > 2:
            raise ValueError("one file, or two")
        one = len(a.files) == 1
        tables = [load(f) for f in a.files] * (2 if one else 1)
        fields, names = [], []
        for word in filter(None, (w.strip() for w in a.compare.split(","))):
            name, _, kind = word.partition(":")
            first, _, second = name.partition("=")
            for (known, _), n, f in zip(tables, (first, second or first), a.files * 2):
                if known.count(n) != 1:
                    raise ValueError(f"{f} has {known.count(n) or 'no'} column{'s' * (n in known)} “{n}”. It has: {', '.join(known)}")
            if (kind or "text") not in KINDS:
                raise ValueError(f"“{kind}” is not a kind: {', '.join(KINDS)}")
            fields.append((first, kind or "text"))
            names.append((first, second or first))
        if len(fields) < 2:
            raise ValueError("compare two fields or more: with one, there is nothing to tell a namesake by")
        if a.id and any(a.id not in known for known, _ in tables):
            raise ValueError(f"no column “{a.id}” in every file")
        order = [f for f, _ in fields]
        if a.shared is None:
            raise ValueError(f"say with --shared which of {', '.join(order)} relatives or colleagues have in common (surname, address, telephone), or none. Without that, two brothers pass for one person")
        blocks = [[re.fullmatch(r"([^:]+):?(\d*)", part.strip()) for part in key.split("+")] for key in a.block.split(",") if key.strip()]
        if not all(map(all, blocks)):
            raise ValueError("a key is a field, or its first letters, or several together: birth,surname:4+postcode")
        blocks = [[(part[1], int(part[2] or 0)) for part in key] for key in blocks]
        common = [f.strip() for f in a.shared.split(",") if f.strip() and a.shared.strip() != "none"]
        for f in [f for b in blocks for f, _ in b] + common:
            if f not in order:
                raise ValueError(f"“{f}” is not one of the fields to compare: {', '.join(order)}")
        shared = {order.index(f) for f in common}
        if len(shared) == len(fields):
            raise ValueError("if they share every field, nothing tells one from another")
        left, right = ([{f: CLEAN[kind](r[pair[side]]) for (f, kind), pair in zip(fields, names)} for r in tables[side][1]] for side in (0, 1))
        unread = Counter(pair[side] for side in ((0,) if one else (0, 1)) for (f, kind), pair in zip(fields, names)
                         for r, c in zip(tables[side][1], (left, right)[side]) if r[pair[side]] and not c[f] and kind in ("date", "digits"))
        whole = len(left) * (len(left) - 1) // 2 if one else len(left) * len(right)
        if not whole:
            raise ValueError("one record: there is nothing to compare it with")
        if not blocks and whole > LIMIT:
            raise ValueError(f"{whole:,} pairs are too many to compare all: give two or three keys that both records would share, as in --block {order[-1]},{order[0]}:4")
        texts = list(itertools.combinations([k for k, (_, kind) in enumerate(fields) if kind == "text"], 2))

        def look(i, j):
            x, y = left[i], right[j]
            levels = [level(kind, x[f], y[f]) for f, kind in fields]
            for k, n in texts:  # the name in the column of the surname, and the other way round
                if levels[k] == levels[n] == OTHER:
                    f, g = order[k], order[n]
                    if (x[f] == y[g] or x[g] == y[f]) and OTHER not in (level("text", x[f], y[g]), level("text", x[g], y[f])):
                        levels[k] = levels[n] = CLOSE
            return tuple(levels)
        seen = {pair: (look(*pair), keys) for pair, keys in sorted(candidates(blocks, left, right, one).items())}
        drawn = [(i, j, look(i, j)) for i, j in draw(len(left), len(right), one)]

        # What coinciding by chance is has to be measured among strangers, so whoever is already known to be the same counts once.
        known, chances = {}, {}
        for _ in range(4):
            who = lambda side, n: known.get((0 if one else side, n), (side if not one else 0, n))
            tally = [Counter() for _ in fields]
            for i, j, levels in drawn:
                if who(0, i) != who(1, j):
                    for k, x in enumerate(levels):
                        tally[k][x] += 1
            by_chance = [[(t[x] + .5) / (t[SAME] + t[CLOSE] + t[OTHER] + 1.5) for x in (SAME, CLOSE, OTHER)] for t in tally]
            have = [Counter(v for v, _ in {(r[f], who(1, j)) for j, r in enumerate(right) if r[f]}) for f in order]
            filled = [max(len({who(1, j) for j, r in enumerate(right) if r[f]}) - one, 1) for f in order]
            # Coinciding in a value proves more the fewer have it.
            rare = lambda i, levels: tuple(max(have[k][left[i][f]] - one, .5) / filled[k] if levels[k] == SAME else 0 for k, f in enumerate(order))
            rows = [(i, j, levels, rare(i, levels)) for (i, j), (levels, _) in seen.items()]
            m, weigh = learn([(*k, n) for k, n in Counter(r[2:] for r in rows).items()], by_chance, shared, whole)
            before, chances = known, {(i, j): weigh(levels, values) for i, j, levels, values in rows}
            known = join([pair for pair, q in chances.items() if q >= a.sure], one)
            if known == before:
                break
    except (OSError, ValueError, csv.Error) as e:
        sys.exit(f"error: {e}")

    ranked = sorted(chances, key=lambda pair: (-chances[pair], pair))
    same = [pair for pair in ranked if chances[pair] >= a.sure]
    doubt = [pair for pair in ranked if a.maybe <= chances[pair] < a.sure]
    call = lambda side, n: tables[side][1][n].get(a.id, "") if a.id else str(n + 2)
    groups = defaultdict(list)
    for n in sorted(known):
        groups[known[n]].append(n)
    linked = set(same)
    odd = [g for g in groups.values() if len(g) > 2 and (not one or any((x[1], y[1]) not in linked for k, x in enumerate(g) for y in g[k + 1:]))]
    write = lambda g: " ".join(("" if one else "ab"[side]) + call(side, n) for side, n in g)

    print(f"{' and '.join(str(len(t[1])) for t in (tables[:1] if one else tables))} records; {len(seen):,} pairs compared of {whole:,}")
    print(f"same: {len(same)} pairs in {len(groups)} groups; to look at: {len(doubt)}; it reckons that {sum(1 - chances[r] for r in same):.1f} of the same are wrong and that {sum(q for q in chances.values() if q < a.sure):.1f} true ones are outside them")
    print("what each field proves, in bits, if it is the same, close or another:")
    for f, x, y in zip(order, m, by_chance):
        print(f"  {f}: " + " / ".join(f"{math.log2(p / q):+.1f}" for p, q in zip(x, y)))
    for name, n in unread.items():
        print(f"note: of {name}, {n} could not be read and count as empty")
    apart = Counter(order[k] for pair in same for k, x in enumerate(seen[pair][0]) if x == OTHER and k not in shared)
    if apart:
        print("of the same, some have another " + ", ".join(f"{f} ({n})" for f, n in apart.most_common()) + ("" if shared else ": if they can be relatives or colleagues, name in --shared what those have in common"))
    alone = sum(seen[pair][1] == 1 for pair in same)
    if len(blocks) > 1 and alone * 5 > len(same):
        print(f"{alone} of the same share only one key: others may share none and were not compared; add a key")
    if a.groups:
        lines = [write(g) for g in groups.values()]
    else:
        if same or doubt:
            print("\t".join(["a", "b", "chance", "", *order]))
        # The doubtful ones first, if they do not all fit: they are the ones that need somebody.
        shown = same + doubt if not a.limit or len(same) + len(doubt) <= a.limit else (doubt[:a.limit] + same[::-1])
        cell = lambda i, j, k, x: SIGN[x] + (f" {tables[0][1][i][names[k][0]]} | {tables[1][1][j][names[k][1]]}" if a.show else "")
        lines = ["\t".join([call(0, i), call(1, j), f"{chances[i, j]:.3f}", "same" if chances[i, j] >= a.sure else "look", *(cell(i, j, k, x) for k, x in enumerate(seen[i, j][0]))]) for i, j in shown]
    for line in lines[:a.limit or None]:
        print(line)
    if a.limit and len(lines) > a.limit:
        print(f"({len(lines) - a.limit} more: --limit 0 prints them all)")
    if odd and not a.groups:
        print(f"look at {len(odd)} groups " + ("where some pair does not look the same: " if one else "with more than one record of a file: ") + "; ".join(map(write, odd[:4])) + ("…" if len(odd) > 4 else ""))


main()
