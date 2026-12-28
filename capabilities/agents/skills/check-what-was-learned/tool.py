#!/usr/bin/env python3
"""Says which claims of a draft skill are proven, which are guesses and whether it can be proposed, from the record of how each was learned."""
import argparse
import csv
import re
import sys

SOURCES = {"related": "another Capability", "read": "documents", "simulated": "own simulation", "tried": "the real thing", "told": "a person"}
NEEDS = {"fact": "try it, or find a second independent document", "change": "try it on the real thing, in a copy or test mode", "choice": "ask the person"}


def rows(path, needed):
    with open(path, encoding="utf-8-sig", newline="") as f:
        r = csv.DictReader(f)
        if missing := [n for n in needed if n not in (r.fieldnames or [])]:
            sys.exit(f"{path}: missing column {', '.join(missing)}")
        out = [{k: (v or "").strip() for k, v in x.items() if isinstance(k, str)} for x in r]
    if not out:
        sys.exit(f"{path}: no rows")
    return out


def origin(ref):
    """Two pages of one site are one origin."""
    m = re.match(r"(?:https?://)?(?:www\.)?([^/\s]+)", ref.lower())
    return m[1] if m else ref


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("claims", help="CSV: claim, kind (fact, change, choice), source (related, read, simulated, tried, told), ref, result (for, against). One row per proof; repeat the claim")
    p.add_argument("--predictions", help="CSV: case, predicted, observed. What the simulation said before looking, and what the real thing did")
    p.add_argument("--cases", help="CSV: case, held (yes if not used to write the skill), without, with (pass or fail)")
    p.add_argument("--gate", action="store_true", help="exit with 1 if it cannot be proposed")
    a = p.parse_args()
    claims, blocked = {}, []
    for n, x in enumerate(rows(a.claims, ("claim", "kind", "source", "ref", "result")), 2):
        if x["kind"] not in NEEDS or x["source"] not in SOURCES or x["result"] not in ("for", "against"):
            sys.exit(f"{a.claims}, row {n}: kind is fact, change or choice; source, one of {', '.join(SOURCES)}; result, for or against")
        if not x["claim"] or not x["ref"]:
            sys.exit(f"{a.claims}, row {n}: a proof needs its claim and where it can be seen (address, command, date of the answer)")
        c = claims.setdefault(x["claim"], {"kind": x["kind"], "rows": []})
        if c["kind"] != x["kind"]:
            sys.exit(f"{a.claims}, row {n}: “{x['claim']}” is both {c['kind']} and {x['kind']}")
        c["rows"].append(x)
    for text, c in claims.items():
        good = [r for r in c["rows"] if r["result"] == "for"]
        by = {r["source"] for r in good}
        if len(good) < len(c["rows"]):
            state = "CONTRADICTED: rewrite it as what was seen, or find out why they differ"
        elif "told" in by if c["kind"] == "choice" else "tried" in by or c["kind"] == "fact" and len({origin(r["ref"]) for r in good if r["source"] == "read"}) > 1:
            state = "proven"
        else:
            state = f"GUESS, only from {' and '.join(SOURCES[s] for s in SOURCES if s in by)}: {NEEDS[c['kind']]}"
        if state != "proven":
            blocked.append(text)
        print(f"- {text} [{c['kind']}]: {state}")
    print(f"claims proven: {len(claims) - len(blocked)} of {len(claims)}")
    if a.predictions:
        seen = rows(a.predictions, ("case", "predicted", "observed"))
        open_ = [x["case"] for x in seen if not x["observed"]]
        wrong = [x for x in seen if x["observed"] and x["observed"].lower() != x["predicted"].lower()]
        print(f"simulation: right in {len(seen) - len(open_) - len(wrong)} of {len(seen) - len(open_)} compared with the real thing"
              + (f"; never compared: {', '.join(open_)}" if open_ else ""))
        for x in wrong:
            print(f"  wrong in {x['case']}: said “{x['predicted']}”, was “{x['observed']}”")
    if a.cases:
        tried = rows(a.cases, ("case", "held", "without", "with"))
        if bad := [x["case"] for x in tried if {x["without"], x["with"]} - {"pass", "fail"} or x["held"] not in ("yes", "no")]:
            sys.exit(f"{a.cases}: held is yes or no; without and with, pass or fail: {', '.join(bad)}")
        held = [x for x in tried if x["held"] == "yes"]
        won, lost = ([x["case"] for x in held if x["with"] == w and x["without"] != w] for w in ("pass", "fail"))
        print(f"held-out cases: {len(held)}; without {sum(x['without'] == 'pass' for x in held)}, with {sum(x['with'] == 'pass' for x in held)}"
              + (f"; made worse: {', '.join(lost)}" if lost else ""))
        reason = "fewer than 3 held-out cases" if len(held) < 3 else "it makes some case worse" if lost else "" if won else "it changes nothing: do not add it"
    else:
        reason = "it has not been compared with and without the skill"
    reasons = ([f"{len(blocked)} claims not proven"] if blocked else []) + ([reason] if reason else [])
    print("verdict: " + ("DRAFT, " + "; ".join(reasons) if reasons else "can be proposed to the person"))
    if a.gate and reasons:
        sys.exit(1)


if __name__ == "__main__":
    main()
