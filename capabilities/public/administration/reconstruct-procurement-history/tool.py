#!/usr/bin/env python3
"""Rebuilds each public contract from its open data releases (OCDS): what was announced, awarded and changed, and when."""
import argparse
import json
import re
import sys
from collections import defaultdict
from decimal import Decimal
from pathlib import Path


def releases(paths):
    """Every release in packages, lists, records or JSON lines."""
    out = []
    for p in paths:
        body = Path(p).read_text("utf-8-sig")
        try:
            docs = [json.loads(body, parse_float=Decimal)]
        except ValueError:
            try:
                docs = [json.loads(l, parse_float=Decimal) for l in body.splitlines() if l.strip()]
            except ValueError as e:
                raise ValueError(f"{p}: it is not JSON: {e}")
        for d in docs:
            for x in d if isinstance(d, list) else [d]:
                if not isinstance(x, dict):
                    raise ValueError(f"{p}: it holds something that is not a release")
                found = x.get("releases") if isinstance(x.get("releases"), list) else None
                if found is None and isinstance(x.get("records"), list):
                    linked = [r for rec in x["records"] for r in rec.get("releases", []) if set(r) <= {"url", "date", "tag"}]
                    if linked:
                        raise ValueError(f"{p}: its records link to {len(linked)} releases instead of including them; download them first")
                    found = [r for rec in x["records"] for r in rec.get("releases", [])]
                out += [(p, r) for r in (found if found is not None else [x])]
    return out


def money(v):
    if not isinstance(v, dict) or v.get("amount") is None:
        return None
    return f"{Decimal(str(v['amount'])):,.2f}".rstrip("0").rstrip(".") + f" {v.get('currency', '(no currency)')}"


def flat(r):
    """{field: value} of what matters in a release. Each award and contract by its id, so that a change is not another contract."""
    out, t = {}, r.get("tender") or {}
    put = lambda k, v: out.__setitem__(k, v) if v not in (None, "", []) else None
    put("tender: title", t.get("title"))
    put("tender: status", t.get("status"))
    put("tender: value", money(t.get("value")))
    put("tender: method", t.get("procurementMethod"))
    put("tender: closes", (t.get("tenderPeriod") or {}).get("endDate"))
    put("tender: bidders", t.get("numberOfTenderers"))
    for kind in ("awards", "contracts"):
        for x in r.get(kind) or []:
            at = f"{kind[:-1]} {x.get('id', '(no id)')}: "
            put(at + "status", x.get("status"))
            put(at + "value", money(x.get("value")))
            put(at + "suppliers", ", ".join(sorted(str(s.get("name") or s.get("id")) for s in x.get("suppliers") or [])))
            put(at + "award", x.get("awardID"))
            put(at + "signed", x.get("dateSigned"))
            put(at + "ends", ((x.get("period") or x.get("contractPeriod")) or {}).get("endDate"))
            for i, m in enumerate(x.get("amendments") or []):
                put(at + f"amendment {m.get('id', i + 1)}", " ".join(str(v) for v in (m.get("date", ""), m.get("rationale") or m.get("description") or "without a reason given") if v))
            for p in (x.get("implementation") or {}).get("transactions") or []:
                put(at + f"payment {p.get('id')}", money(p.get("value")))
    return out


def main():
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("files", nargs="+", help="JSON with releases, release packages or records that include them")
    a.add_argument("--process", metavar="OCID", help="only this one")
    a.add_argument("--limit", type=int, default=5, help="processes shown (5)")
    a = a.parse_args()
    try:
        found = releases(a.files)
        by, seen, doubts = defaultdict(list), {}, []
        for p, r in found:
            if not r.get("ocid"):
                doubts.append(f"{p}: a release without ocid belongs to no process and is left out")
                continue
            key, same = (r["ocid"], str(r.get("id"))), json.dumps(r, sort_keys=True, default=str)
            if r.get("id") and key in seen:
                doubts.append(f"{r['ocid']}: release {r['id']} came twice" + (", the same: counted once" if seen[key] == same else " with different content; the first is kept and somebody has to look"))
                continue
            seen[key] = same
            if not re.match(r"\d{4}-\d\d-\d\d", str(r.get("date") or "")):
                doubts.append(f"{r['ocid']}: release {r.get('id')} has no valid date and cannot be put in order; it is left out")
                continue
            by[r["ocid"]].append(r)
        if a.process:
            if a.process not in by:
                raise ValueError(f"the process {a.process} is not there")
            by = {a.process: by[a.process]}
        if not by:
            raise ValueError("there are no releases that can be put in order")
    except (OSError, ValueError, AttributeError, TypeError) as e:
        sys.exit(f"error: {e}")
    print(f"{len(by)} processes from {len(found)} releases")
    for ocid in sorted(by)[:a.limit]:
        rs = sorted(by[ocid], key=lambda r: str(r["date"]))
        state, first, awarded = {}, {}, {}
        print(f"\n{ocid}: {len(rs)} releases, buyer {(rs[-1].get('buyer') or {}).get('name') or 'not stated'}")
        for r in rs:
            now, lines = flat(r), []
            if len({x["date"] for x in rs}) < len(rs) and sum(x["date"] == r["date"] for x in rs) > 1:
                doubts.append(f"{ocid}: several releases carry the date {r['date']}; their order is not certain")
            for k, v in now.items():
                if k not in state:
                    lines.append(f"{k} {v}")
                    first[k] = v
                elif state[k] != v:
                    lines.append(f"CHANGES {k} from {state[k]} to {v}")
            state.update(now)
            print(f"  {str(r['date'])[:10]} {'/'.join(r.get('tag') or ['no tag'])}")
            for l in lines or ["nothing new"]:
                print(f"    {l[:200]}")
        n = {kind: len({k.split(":")[0] for k in state if k.startswith(kind + " ")}) for kind in ("award", "contract")}
        moved = [k for k in first if k.endswith(": value") and state[k] != first[k]]
        print(f"  in all: {n['award']} awards, {n['contract']} contracts" + "".join(f"; {k[:-7]} {first[k]} → {state[k]}" for k in moved))
        lack = [w for w, ok in (("the award", n["award"]), ("the signed contract", n["contract"]), ("payments", any(": payment" in k for k in state))) if not ok]
        if lack:
            print(f"  not published in these files: {', '.join(lack)}")
    if len(by) > a.limit:
        print(f"\n… {len(by) - a.limit} more processes; ask for one with --process")
    for d in list(dict.fromkeys(doubts))[:10]:
        print(f"note: {d}")
    print("A change is not an irregularity: it asks for its reason in the file, not for a verdict.")
    sys.exit(0)


if __name__ == "__main__":
    main()
