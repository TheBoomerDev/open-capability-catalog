#!/usr/bin/env python3
"""Says which claims of a draft skill are proven, which are guesses and whether it can be proposed, from the record of how each was learned."""
import argparse
import csv
import re
import sys

SOURCES = {"related": "another Capability", "read": "documents", "simulated": "own simulation", "tried": "the real thing", "told": "a person"}
WORTH = ("tried", "told", "read")  # those that can prove something, the one to repeat first
NEEDS = {"fact": "try it, or find a second independent document", "change": "try it on the real thing, in a copy or test mode", "choice": "ask the person"}
# Needed columns, and those that may be left out.
CLAIMS = ("claim", "kind", "source", "ref", "result"), ("id", "replaces", "where")
PREDICTIONS = ("case", "predicted", "observed"), ("claim", "expected", "where")
CASES = ("case", "held", "without", "with"), ("where",)


def rows(path, columns):
    needed, optional = columns
    try:
        with open(path, encoding="utf-8-sig", newline="") as f:
            r = csv.DictReader(f)
            names = r.fieldnames or []
            out = [{**dict.fromkeys(optional, ""), **{k: (v or "").strip() for k, v in x.items() if isinstance(k, str)}} for x in r]
    except (OSError, ValueError, csv.Error) as e:
        sys.exit(f"{path}: {e}")
    if missing := [n for n in needed if n not in names]:
        sys.exit(f"{path}: missing column {', '.join(missing)}")
    if odd := [n for n in names if n not in needed + optional]:
        print(f"{path}: not read: {', '.join(odd)}", file=sys.stderr)
    if not out:
        sys.exit(f"{path}: no rows")
    return out


def origin(ref):
    """Two pages of one site are one origin."""
    m = re.match(r"(?:https?://)?(?:www\.)?([^/\s]+)", ref.lower())
    return m[1] if m else ref


def conditions(text, at):
    """{name: value} of what mattered; {} if it was looked at and nothing does (“any”); None if nobody wrote it down."""
    if not text:
        return None
    if text.lower() == "any":
        return {}
    pairs = [x.partition("=") for x in text.split(";") if x.strip()]
    if any(not k.strip() or not v.strip() for k, _, v in pairs):
        sys.exit(f"{at}: conditions are written NAME=value; NAME=value, or any")
    return {k.strip(): v.strip() for k, _, v in pairs}


def why_not(proof, here):
    """Why a proof made under some conditions says nothing here. Empty if it does count."""
    if here is None:
        return ""
    if proof is None:
        return "nobody wrote down its conditions"
    for k, v in proof.items():
        if k not in here:
            return f"it depends on {k}: say its value here"
        if here[k] != v:
            return f"seen with {k}={v}, here {k}={here[k]}"
    return ""


def read_claims(path, predictions, predicted):
    """{text: {kind, rows}} with what was observed about each claim as one more proof, for or against it, and those replaced."""
    claims, ids, old = {}, {}, []
    for n, x in enumerate(rows(path, CLAIMS), 2):
        at = f"{path}, row {n}"
        if x["kind"] not in NEEDS or x["source"] not in SOURCES or x["result"] not in ("for", "against"):
            sys.exit(f"{at}: kind is fact, change or choice; source, one of {', '.join(SOURCES)}; result, for or against")
        if not x["claim"] or not x["ref"]:
            sys.exit(f"{at}: a proof needs its claim and where it can be seen (address, command, date of the answer)")
        c = claims.setdefault(x["claim"], {"kind": x["kind"], "rows": []})
        if c["kind"] != x["kind"]:
            sys.exit(f"{at}: “{x['claim']}” is both {c['kind']} and {x['kind']}")
        # What a person prefers does not change with the machine unless they say so.
        c["rows"].append({**x, "at": conditions(x["where"] or ("any" if x["kind"] == "choice" else ""), at)})
        if x["id"] and ids.setdefault(x["id"], x["claim"]) != x["claim"]:
            sys.exit(f"{at}: {x['id']} names two claims. One that is corrected takes a new id and says which it replaces")
        if x["replaces"]:
            old.append((x["replaces"], x["claim"], at))
    for n, x in enumerate(predictions, 2):
        at = f"{predicted}, row {n}"
        if bool(x["claim"]) != bool(x["expected"]):
            sys.exit(f"{at}: a claim and what it demands (expected) go together")
        if x["claim"] and x["observed"]:
            text = ids.get(x["claim"], x["claim"])
            if text not in claims:
                sys.exit(f"{at}: “{x['claim']}” is not in {path}")
            good = x["observed"].lower() == x["expected"].lower()
            claims[text]["rows"].append({"source": "tried", "ref": x["case"], "result": "for" if good else "against", "at": conditions(x["where"], at),
                                         "seen": f"{x['case']}: it demands “{x['expected']}” and “{x['observed']}” was seen"})
    for i, new, at in old:
        if ids.get(i, new) == new:
            sys.exit(f"{at}: it replaces {i}, which is " + ("itself" if i in ids else "nowhere"))
    return claims, {ids[i] for i, *_ in old}


def judge(claim, here):
    """State of a claim here, and how many of its proofs are for other conditions."""
    apart = [(why_not(r["at"], here), r) for r in claim["rows"]]
    mine = [r for why, r in apart if not why]
    if not mine:
        if worth := sorted((x for x in apart if x[1]["source"] in WORTH), key=lambda x: WORTH.index(x[1]["source"])):
            return f"PENDING HERE: {worth[0][0]}. Repeat: {worth[0][1]['ref']}", 0
        mine = claim["rows"]
    good, bad = ([r for r in mine if r["result"] == x] for x in ("for", "against"))
    by = {r["source"] for r in good}
    if bad:
        seen = next((f" ({r['seen']})" for r in bad if "seen" in r), "")
        same = any(g["at"] is not None and g["at"] == b["at"] and "tried" == g["source"] == b["source"] for g in good for b in bad)
        state = f"CONTRADICTED{seen}: " + ("same conditions and two results, so there is one that nobody wrote down" if same else "rewrite it as what was seen, or find out why they differ")
    elif "told" in by if claim["kind"] == "choice" else "tried" in by or claim["kind"] == "fact" and len({origin(r["ref"]) for r in good if r["source"] == "read"}) > 1:
        state = "proven"
    else:
        state = f"GUESS, only from {' and '.join(SOURCES[s] for s in SOURCES if s in by)}: {NEEDS[claim['kind']]}"
    return state, len(apart) - len(mine)


def compare(path, here, sound):
    """What the held-out cases say against proposing it. Empty if nothing."""
    tried = rows(path, CASES)
    if bad := [x["case"] for x in tried if {x["without"], x["with"]} - {"pass", "fail"} or x["held"] not in ("yes", "no")]:
        sys.exit(f"{path}: held is yes or no; without and with, pass or fail: {', '.join(bad)}")
    last = {(x["case"], x["where"]): x for x in tried}
    if len(last) < len(tried):
        print(f"repeated later: {len(tried) - len(last)} results. Only the last of each case counts")
    held = [x for x in last.values() if x["held"] == "yes"]
    if here is not None:
        near = [x for x in held if not why_not(conditions(x["where"], path), here)]
        if held and not near:
            print(("compared under other conditions, not here" if any(x["where"] for x in held) else "nobody wrote where it was compared")
                  + (": it stands, because every claim holds here" if sound else ""))
        held = near or held
    won, lost = ([x["case"] for x in held if x["with"] == w and x["without"] != w] for w in ("pass", "fail"))
    print(f"held-out cases: {len(held)}; without {sum(x['without'] == 'pass' for x in held)}, with {sum(x['with'] == 'pass' for x in held)}"
          + (f"; made worse: {', '.join(lost)}" if lost else ""))
    return "fewer than 3 held-out cases" if len(held) < 3 else "it makes some case worse" if lost else "" if won else "it changes nothing: do not add it"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("claims", help="CSV: claim, kind (fact, change, choice), source (related, read, simulated, tried, told), ref, result (for, against). One row per proof; repeat the claim. "
                                  "Optional: id; replaces, the id of the one it corrects; where, the conditions that mattered (todoman=4.7.0; LC_ALL=C.UTF-8), or any")
    p.add_argument("--predictions", help="CSV: case, predicted, observed. What the simulation said before looking, and what the real thing did. "
                                         "Optional: claim (its id or text) and expected, what the claim demands, so that the observation counts for or against it; where")
    p.add_argument("--cases", help="CSV: case, held (yes if not used to write the skill), without, with (pass or fail). Optional: where")
    p.add_argument("--where", help="conditions in which it will be used, written as in the files. Only what was proven under them counts")
    p.add_argument("--gate", action="store_true", help="exit with 1 if it cannot be proposed")
    a = p.parse_args()
    here = conditions(a.where, "--where")
    predictions = rows(a.predictions, PREDICTIONS) if a.predictions else []
    claims, replaced = read_claims(a.claims, predictions, a.predictions)
    blocked, silent = [], {}
    for text, c in claims.items():
        if text in replaced:
            print(f"- {text} [{c['kind']}]: replaced, kept as history")
            continue
        state, away = judge(c, here)
        if state != "proven":
            blocked.append(text)
        print(f"- {text} [{c['kind']}]: {state}" + (f"; {away} proof{'s' * (away > 1)} kept for other conditions" if away else ""))
        for k in here or ():
            if not any(r["at"] is not None and (not r["at"] or k in r["at"]) for r in c["rows"]):
                silent.setdefault(k, []).append(text)
    print(f"claims proven: {len(claims) - len(replaced) - len(blocked)} of {len(claims) - len(replaced)}")
    for k, who in silent.items():
        print(f"nobody wrote whether {k} matters in {len(who)} of them, which is not the same as not mattering")
    if predictions:
        open_ = [x["case"] for x in predictions if not x["observed"]]
        wrong = [x for x in predictions if x["observed"] and x["observed"].lower() != x["predicted"].lower()]
        print(f"simulation: right in {len(predictions) - len(open_) - len(wrong)} of {len(predictions) - len(open_)} compared with the real thing"
              + (f"; never compared: {', '.join(open_)}" if open_ else ""))
        for x in wrong:
            print(f"  wrong in {x['case']}: said “{x['predicted']}”, was “{x['observed']}”")
    reason = compare(a.cases, here, not blocked) if a.cases else "it has not been compared with and without the skill"
    if here is None:
        print("conditions: not checked. Say with --where in which ones it will be used")
    reasons = ([f"{len(blocked)} claims not proven"] if blocked else []) + ([reason] if reason else [])
    print("verdict: " + ("DRAFT, " + "; ".join(reasons) if reasons else "can be proposed to the person") + (f" · for {a.where}" if here else ""))
    if a.gate and reasons:
        sys.exit(1)


if __name__ == "__main__":
    main()
