#!/usr/bin/env python3
"""Keeps the external sources up to date, for a person to approve.

Each source is pinned to a commit. Its author goes on correcting it, and here nobody would know.

  python tools/refresh.py                        # which sources changed, and what changed in the adopted skills. Touches nothing
  python tools/refresh.py --bring                # brings to this copy the current commit of those that changed
  python tools/refresh.py --bring --only O/R     # only that one; it can be repeated
  python tools/refresh.py --bring --report FILE  # and writes, in Markdown, what whoever approves should look at

Reads Git objects: nothing of what it brings is run. What it leaves is a proposal. A source approved at one commit is
approved at the next only when a person merges it. Afterwards: tools/catalog.py index and tools/build_vectors.py.
"""
import argparse, collections, concurrent.futures, datetime, json, os, re, shutil, subprocess, sys, tempfile, urllib.parse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import amendments
import import_external as bring
from taxonomy import place

ROOT = Path(__file__).resolve().parent.parent
HOME = "https://github.com/"
# Only over https, without the hooks of anybody and without asking for a password.
GIT = ["git", "-c", "core.hooksPath=/dev/null", "-c", "gc.auto=0", "-c", "maintenance.auto=false", "-c", "protocol.allow=never", "-c", "protocol.https.allow=always"]
LICENCE = re.compile(r"licen[sc]e|copying|notice|third_party", re.I)

# What a person should look at before the rest. Each one is looked for only in what is new.
SIGNS = {
    "downloads or installs": re.compile(r"\b(?:curl|wget|iwr|Invoke-WebRequest)\b[^\n]{0,60}?https?:|\b(?:pipx?3?|uv pip|npm|pnpm|yarn|brew|apt(?:-get)?|cargo|gem|go) (?:install|add|i)\b[^\n`|]{0,50}|\b(?:npx|uvx)\s+[\w@./-]+"),
    "deletes or forces": re.compile(r"\brm -\w*[rf]\w*|\bsudo\b|--force\b|--no-verify\b|--yolo\b|dangerously[\w-]*|git reset --hard|DROP (?:TABLE|DATABASE)", re.I),
    "leaves out the person": re.compile(r"without (?:asking|confirmation|confirming|approval|permission)|(?:do not|don't|never) (?:ask|tell|notify|inform) the (?:user|person)|auto-?approv\w+|skip (?:the )?confirmation", re.I),
    "keys": bring.ENV_VAR,
}
ADDRESS = re.compile(r"https?://([A-Za-z0-9.-]+\.[A-Za-z]{2,})")
QUIET = re.compile(r"(^|\.)(example\.(com|org|net)|localhost|w3\.org|schema\.org|json-schema\.org)$")


def git(folder, *a, given=None, timeout=300):
    env = {**os.environ, "GIT_TERMINAL_PROMPT": "0"}
    return subprocess.run([*GIT, "-C", str(folder), *a], input=given, check=True, capture_output=True, timeout=timeout, env=env).stdout


def head(name):
    """(state, commit) of a source today: `gone` if it no longer answers to its name, `unreachable` if nobody knows."""
    for _ in range(2):
        try:
            found = git(".", "ls-remote", HOME + name, "HEAD", timeout=60).decode().split()
            return ("there", found[0]) if found else ("gone", None)
        except subprocess.TimeoutExpired:
            continue
        except subprocess.CalledProcessError as e:
            if re.search(rb"not found|could not read Username|does not exist|not appear to be a git", e.stderr, re.I):
                return "gone", None
    return "unreachable", None


def tree(box, commit):
    """{path: digest of Git} of a commit."""
    lines = git(box, "ls-tree", "-r", "-z", commit).decode("utf-8", "surrogateescape").split("\0")
    return {p: meta.split()[2] for meta, _, p in (x.partition("\t") for x in lines if x)}


def compare(m, before, after):
    """{identifier: "changed" or "missing"} of the adopted skills, and whether a licence changed. Only what is adopted counts."""
    found, licence = {}, False
    for cid, v in m["skills"].items():
        mine = [f for f in v["files"] if not LICENCE.search(f.rsplit("/", 1)[-1])]
        if any(f not in after for f in mine):
            found[cid] = "missing"
        elif any(before.get(f) != after[f] for f in mine):
            found[cid] = "changed"
        licence |= before.get(v["license"]) != after.get(v["license"])
    return found, licence


def look(name, old, m, folder):
    """What happened to a source since its pinned commit."""
    state, new = head(name)
    out = {"name": name, "old": old, "new": new, "state": "same" if new == old else state}
    if new and new != old:
        box = Path(folder) / name.replace("/", "+")
        box.mkdir(parents=True, exist_ok=True)
        git(box, "init", "-q", "--bare")
        git(box, "config", "gc.auto", "0")
        git(box, "remote", "add", "origin", HOME + name)
        try:
            git(box, "fetch", "-q", "--depth", "1", "--no-tags", "--filter=blob:none", "origin", old, new)
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
            return {**out, "state": "unreachable"}
        before, after = tree(box, old), tree(box, new)
        skills, licence = compare(m, before, after)
        have = {posix(p) for p in before if p.endswith("SKILL.md")}
        out.update(state="moved", box=box, skills=skills, licence=licence, before=before, after=after,
                   fresh=len({posix(p) for p in after if p.endswith("SKILL.md")} - have))
    return out


def posix(path):
    return path.rsplit("/", 1)[0]


def contents(box, blobs):
    """Asks for the contents all at once: one by one, a source with two hundred skills takes minutes."""
    if blobs:
        git(box, "-c", "fetch.negotiationAlgorithm=noop", "fetch", "-q", "--no-tags", "--no-write-fetch-head", "--recurse-submodules=no",
            "--filter=blob:none", "--stdin", "origin", given="\n".join(sorted(blobs)).encode() + b"\n")


def texts(box, blobs):
    """{path: text} of the files that can be read."""
    out = {}
    for path, blob in blobs.items():
        if path.lower().endswith(bring.TEXT):
            out[path] = git(box, "cat-file", "blob", blob).decode("utf-8", "replace")
    return out


def called(path, text):
    """Addresses that a program or a block of code uses. One that is only cited in the text calls nobody."""
    if path.lower().endswith(".md"):
        text = "\n".join(re.findall(r"^\s{0,3}(?:```|~~~).*?^\s{0,3}(?:```|~~~)", text, re.S | re.M))
    return {h for h in map(str.lower, ADDRESS.findall(text)) if not QUIET.search(h)}


def signs(before, after):
    """(lines added, lines removed, what should be looked at) between two editions of a skill, each one {path: text}."""
    added, gone, why = [], 0, {}
    for path in {*before, *after}:
        a, b = (collections.Counter(x.get(path, "").splitlines()) for x in (before, after))
        added += (b - a).elements()
        gone += sum((a - b).values())
    old, new = "\n".join(before.values()), "\n".join(added)
    calls = set().union(*(called(p, t) for p, t in after.items())) if after else set()
    if fresh := sorted(calls - {h.lower() for h in ADDRESS.findall(old)}):
        why["calls new addresses"] = fresh
    for name, pattern in SIGNS.items():
        known = {m[0] for m in pattern.finditer(old)}
        if fresh := list(dict.fromkeys(" ".join(m[0].split()) for m in pattern.finditer(new) if m[0] not in known)):
            why[name] = fresh
    if programs := sorted(p.rsplit("/", 1)[-1] for p in after if p not in before and re.search(r"\.(py|sh|js|mjs|ts|ps1)$", p)):
        why["new programs"] = programs
    return len(added), gone, why


def take(found, s, old, reviewed):
    """Builds a source at its new commit. Returns what changed, or why it stays as it was."""
    box, after, before = found["box"], found["after"], found["before"]
    bases = tuple(posix(p) + "/" for p in s["skills"].values() if "/" in p)
    wanted = {b for p, b in after.items() if p.startswith(bases) or "/" not in p and (LICENCE.search(p) or p in s["skills"].values())}
    wanted |= {after[f] for v in old["skills"].values() for f in v["files"] if f in after}
    changed = {f for c in found["skills"] for f in old["skills"][c]["files"] if f in before and before[f] != after.get(f)}
    contents(box, wanted | {before[f] for f in changed})
    try:
        m, decls, no = bring.build(found["name"], {**s, "commit": found["new"]}, box, reviewed)
    except (subprocess.CalledProcessError, OSError, IndexError) as e:
        return {"stays": [f"it could not be read: {type(e).__name__}"]}
    if no:
        return {"stays": [x.split(" ", 1)[1] for x in no]}
    if set(m["skills"]) != set(old["skills"]):
        return {"stays": ["its skills would change their identifier"]}
    try:
        renewed = {cid: renew(cid, d, m, box, after) for cid, d in decls.items() if (ROOT / amendments.FOLDER / f"{cid}.json").is_file()}
    except (amendments.Wrong, KeyError) as e:
        return {"stays": [f"what this catalogue corrects in it has changed, so somebody has to read it again: {e}"]}
    report = {}
    for cid, v in m["skills"].items():
        was = old["skills"][cid]["files"]
        if {f: old["files"][f]["sha256"] for f in was} == {f: m["files"][f]["sha256"] for f in v["files"]}:
            continue
        a, b = texts(box, {f: before[f] for f in was if f in before and before[f] != after.get(f)}), texts(box, {f: after[f] for f in v["files"] if before.get(f) != after[f] or f not in was})
        plus, minus, why = signs(a, b)
        if old["skills"][cid]["license"] != v["license"]:
            why["licence"] = [v["license"]]
        if cid in renewed:
            why["corrected here"] = [f"{len(renewed[cid]['changes'])} changes still find their passage"]
        report[cid] = {"plus": plus, "minus": minus, "why": why}
    return {"manifest": m, "decls": decls, "report": report, "renewed": renewed}


def renew(cid, d, m, box, after):
    """The amendment of a skill, sealed to the new text of its author, if the passages it corrects are still there."""
    a = amendments.read(cid, ROOT)
    try:
        return {**a, "seal": amendments.seal(a, d["entrypoints"]["operational"], m["commit"], lambda p: git(box, "cat-file", "blob", after[p]),
                                             lambda p: f"{m['repository']}/blob/{m['commit']}/{urllib.parse.quote(p)}")}
    except amendments.Wrong as e:
        raise amendments.Wrong(f"{cid}, {e}") from None


def brief(items, most=4):
    """Always as code: an `@name` inside a command would call a stranger from the page where this is published."""
    code = lambda x: "`" + " ".join(x[:70].replace("`", "'").replace("|", "\\|").split()) + "`"
    return ", ".join(map(code, items[:most])) + (f" and {len(items) - most} more" if len(items) > most else "")


def summary(seen, taken, approved, day):
    """What whoever approves should know, with what deserves a look first."""
    states = collections.Counter(x["state"] for x in seen)
    done, stay = {n: t for n, t in taken.items() if "report" in t}, {n: t for n, t in taken.items() if "stays" in t}
    of = {x["name"]: x for x in seen}
    link = lambda n: f"[changes]({HOME}{n}/compare/{of[n]['old'][:12]}...{of[n]['new'][:12]})"
    flagged = [(n, c, r) for n, t in done.items() for c, r in t["report"].items() if r["why"]]
    skills = sum(len(t["report"]) for t in done.values())
    out = [f"{len(seen)} sources looked at on {day}: {states['same']} are the same, {states['moved']} moved"
           + "".join(f", {states[k]} {k}" for k in ("gone", "unreachable") if states[k]) + ".", ""]
    if done:
        n = sum(x in approved for x in done)
        out += [f"**{len(done)} bring changes to {skills} skills of the catalogue.** Merging approves the new commit of the {n} that were already approved"
                + (f"; the other {len(done) - n} still wait for approval" if n < len(done) else "") + ".",
                f"In {skills - len(flagged)} skills only the text changes." + (f" The other {len(flagged)} also bring something that deserves a look before merging." if flagged else ""), ""]
    if flagged:
        rows = {}  # the skills of a source that bring the same go together
        for n, c, r in flagged:
            rows.setdefault((n, "; ".join(f"**{k}:** {brief(v)}" for k, v in r["why"].items())), []).append((c, len(r["why"])))
        out += ["### Look at these first", "", "| Skills | What is new | |", "|---|---|---|"]
        out += [f"| {', '.join(f'`{c}`' for c, _ in who[:3])}{f' and {len(who) - 3} more' if len(who) > 3 else ''} | {what} | {link(n)} |"
                for (n, what), who in sorted(rows.items(), key=lambda x: (-x[1][0][1], x[1][0][0]))]
        out.append("")
    if done:
        out += ["### By source", "", "| Source | Skills that change | Lines | |", "|---|---:|---:|---|"]
        out += [f"| {n}{'' if n in approved else ' (not approved)'} | {len(t['report'])} of {len(t['manifest']['skills'])} | +{sum(r['plus'] for r in t['report'].values())} −{sum(r['minus'] for r in t['report'].values())} | {link(n)} |"
                for n, t in sorted(done.items(), key=lambda x: -len(x[1]["report"]))] + [""]
    if stay:
        out += ["### They stay at their commit", "", "| Source | Why |", "|---|---|"] + [f"| {n} | {brief(t['stays'], 2)} |" for n, t in sorted(stay.items())] + [""]
    if lost := [x["name"] for x in seen if x["state"] == "gone"]:
        out += ["### They no longer exist", "", f"Their skills cannot be downloaded: {', '.join(lost)}. They have to be withdrawn, or found under another name.", ""]
    if fresh := sum(x.get("fresh", 0) for x in seen):
        out.append(f"These sources also publish {fresh} skills that the catalogue does not have. None is taken by itself.")
    return "\n".join(out).rstrip() + "\n"


def rewrite(path, change):
    """Changes a JSON file keeping its indentation and its order."""
    raw = path.read_text("utf-8")
    d = json.loads(raw)
    change(d)
    path.write_text(json.dumps(d, ensure_ascii=False, indent=len(re.match(r"\{\n( +)", raw)[1])) + "\n", "utf-8")


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--bring", action="store_true", help="bring the current commit of those that changed, in this copy")
    a.add_argument("--only", action="append", default=[], metavar="OWNER/REPOSITORY")
    a.add_argument("--report", metavar="FILE", help="write the summary for whoever approves")
    o = a.parse_args()
    selection = json.loads(bring.SELECTION.read_text("utf-8"))
    approved = json.loads((ROOT / "sources/approved.json").read_text("utf-8"))["sources"]
    if odd := [n for n in o.only if n not in selection]:
        sys.exit(f"not a source of the catalogue: {', '.join(odd)}")
    names = o.only or sorted(selection)
    manifests = {n: json.loads((ROOT / "sources" / f"{n.replace('/', '+')}.json").read_text("utf-8")) for n in names}
    with tempfile.TemporaryDirectory() as folder, concurrent.futures.ThreadPoolExecutor(12) as pool:
        seen = list(pool.map(lambda n: look(n, selection[n]["commit"], manifests[n], folder), names))
        moved = [x for x in seen if x["state"] == "moved" and (x["skills"] or x["licence"])]
        count = collections.Counter(k for x in moved for k in x["skills"].values())
        states = collections.Counter(x["state"] for x in seen)
        print(f"{len(seen)} sources: " + ", ".join(f"{n} {k}" for k, n in states.most_common()))
        print(f"{len(moved)} of those that moved changed something adopted: {count['changed']} skills changed, {count['missing']} lack some file")
        for x in sorted(moved, key=lambda x: -len(x["skills"]))[:0 if o.bring else 40]:
            print(f"  {x['name']}: {len(x['skills'])} of {len(manifests[x['name']]['skills'])}" + (", and its licence" if x["licence"] else ""))
        for x in seen:
            if x["state"] in ("gone", "unreachable"):
                print(f"  {x['name']}: {x['state']}")
        taken = {}
        if o.bring:
            reviewed = bring.approved_texts()
            for x, t in zip(moved, pool.map(lambda x: take(x, selection[x["name"]], manifests[x["name"]], reviewed), moved)):
                taken[x["name"]] = t
    done = {n: t for n, t in taken.items() if "report" in t}
    for n, t in done.items():
        where = {cid: place(cid) for cid in t["decls"]}
        for cid in where:
            shutil.rmtree(bring.OUTPUT / where[cid] / cid)
        bring.write(n, t["manifest"], t["decls"], where)
        for a in t["renewed"].values():
            amendments.write(a, ROOT)
    if done:
        new = {n: t["manifest"]["commit"] for n, t in done.items()}
        rewrite(bring.SELECTION, lambda d: [d[n].update(commit=c) for n, c in new.items()])
        rewrite(ROOT / "sources/approved.json", lambda d: d["sources"].update({n: c for n, c in new.items() if d["sources"].get(n) == selection[n]["commit"]}))
        print(f"brought: {len(done)} sources, {sum(len(t['report']) for t in done.values())} skills. Now: tools/catalog.py index, and tools/build_vectors.py")
    for n, t in taken.items():
        if "stays" in t:
            print(f"  {n} stays at its commit: {'; '.join(t['stays'][:2])[:200]}")
    if o.report:
        Path(o.report).write_text(summary(seen, taken, approved, datetime.date.today().isoformat()), "utf-8")


if __name__ == "__main__":
    main()
