#!/usr/bin/env python3
"""Goes through the best-known public repositories of GitHub, one by one, and proposes what could add to the catalogue.

  python tools/scan_github.py list --top 100000     # who they are, by stars, through the search interface
  python tools/scan_github.py look --limit 5000     # opens the ones that could hold skills and reads those skills
  python tools/scan_github.py propose --model FOLDER  # compares them with the catalogue and writes the count in sources/scan.json

Every repository ends with a decision and its reason. It can be cut at any time: each command goes on where it stopped.
What it finds is data: it runs nothing, approves nothing and changes no selection. A person reads the proposal.
The working state is large and lives outside the repository (--state). Only the maintainer runs it.
"""
import argparse, collections, concurrent.futures, hashlib, json, os, re, subprocess, sys, tempfile, threading, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import licences
from import_external import frontmatter
from signals import SIGNALS

OUT = ROOT / "sources/scan.json"
STATE = Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache") / "open-capability-catalog/scan"
AGENT = "open-capability-catalog (+https://github.com/gonzalezpazmonica/open-capability-catalog)"
BORN = "2025-10-16"  # the day the SKILL.md format was published: what has not moved since cannot hold one
NOT_A_SKILL = re.compile(r"(^|/)(tests?|testdata|__tests__|fixtures?|evals?|node_modules|vendor|third_party|examples?/.*fixtures?)/", re.I)
COPIES = re.compile(r"awesome|collection of .*skills|curated|directory of|marketplace of|hub of", re.I)
MOST = 400  # skills read in one repository


def get(url, limit=8 * 2**20):
    head = {"User-Agent": AGENT, "Accept": "application/vnd.github+json"}
    if os.environ.get("GITHUB_TOKEN") and url.startswith("https://api.github.com/"):
        head["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    with urllib.request.urlopen(urllib.request.Request(url, headers=head), timeout=45) as r:  # noqa: S310 - addresses are built here, over https
        return r.read(limit)


def rows(file):
    """Whole lines only: another command may be writing the last one, or it was cut there."""
    text = file.read_text("utf-8") if file.exists() else ""
    return [json.loads(x) for x in text[:text.rfind("\n") + 1].split("\n") if x.strip()]


def add(file, items):
    with file.open("a", encoding="utf-8") as f:
        f.writelines(json.dumps(x, ensure_ascii=False) + "\n" for x in items)


def asking(fetch, wait):
    """A page of a search, retried. At most thirty searches a minute start, whoever asks."""
    gate, last = threading.Lock(), [0.0]

    def ask(roof, page):
        q = "stars:" + (f"1..{roof}" if roof else ">1")
        url = "https://api.github.com/search/repositories?" + urllib.parse.urlencode({"q": q, "sort": "stars", "order": "desc", "per_page": 100, "page": page})
        for attempt in range(8):
            with gate:
                wait(max(0.0, 2.1 - time.time() + last[0]))
                last[0] = time.time()
            try:
                return json.loads(fetch(url))["items"]
            except (urllib.error.URLError, OSError, ValueError, KeyError) as e:
                if attempt == 7:
                    raise SystemExit(f"GitHub does not answer: {e}. Run it again later: it goes on from here")
                wait(min(70, 8 * 2**attempt))
    return ask


def mend(file):
    """Drops a last line that was cut in the middle, before writing after it."""
    body = file.read_bytes() if file.exists() else b""
    if body and not body.endswith(b"\n"):
        file.write_bytes(body[:body.rfind(b"\n") + 1])


def listing(state, top, fetch=get, wait=time.sleep):
    """From the most starred down. Each search gives a thousand at most, so the next one starts at the stars of the last."""
    file = state / "repositories.jsonl"
    mend(file)
    seen = {r["name"]: r for r in rows(file)}
    roof = min((r["stars"] for r in seen.values()), default=None)
    ask = asking(fetch, wait)
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        while len(seen) < top:
            found, new = [x for page in pool.map(lambda n: ask(roof, n), range(1, 11)) for x in page], []
            for x in found:
                if x["full_name"] not in seen and len(seen) < top:
                    r = {"name": x["full_name"], "stars": x["stargazers_count"], "pushed": (x.get("pushed_at") or "")[:10], "license": (x.get("license") or {}).get("spdx_id"),
                         "language": x.get("language"), "about": (x.get("description") or "")[:300], "topics": x.get("topics", [])[:12], "archived": x.get("archived", False), "kb": x.get("size", 0)}
                    seen[r["name"]] = r
                    new.append(r)
            if not new:
                break  # the end, or a thousand repositories with the same stars
            add(file, new)
            roof = min(x["stargazers_count"] for x in found)
            print(f"{len(seen)} listed, down to {roof} stars", flush=True)
    return seen


def known():
    """(sources, repositories already judged, digests of every file the catalogue pins)"""
    sources = {k.lower() for k in json.loads((ROOT / "sources/selection.json").read_text("utf-8"))}
    text = (ROOT / "docs/selection.md").read_text("utf-8")
    judged = {m.rstrip(".").lower() for m in re.findall(r"github\.com/([\w.-]+/[\w.-]+)", text)}
    pins = {f["sha256"] for m in (ROOT / "sources").glob("*+*.json") for f in json.loads(m.read_text("utf-8"))["files"].values()}
    return sources, judged - sources, pins


def triage(r, sources, judged):
    """(look inside?, reason)"""
    name = r["name"].lower()
    if name in sources:
        return False, "already a source"
    if name in judged:
        return False, "examined before"
    if r["pushed"] and r["pushed"] < BORN:
        return False, "no changes since the format exists"
    return True, "may hold skills"


def git(folder, *a, timeout=60):
    env = {**os.environ, "GIT_TERMINAL_PROMPT": "0", "GIT_LFS_SKIP_SMUDGE": "1"}
    return subprocess.run(["git", "-C", str(folder), "-c", "core.hooksPath=/dev/null", "-c", "protocol.file.allow=never", *a], check=True, capture_output=True, timeout=timeout, env=env).stdout


def look(r):
    """Opens a repository without its files: only the list of names, and then the text of its skills."""
    found = {"name": r["name"], "stars": r["stars"], "skills": []}
    with tempfile.TemporaryDirectory() as box:
        try:
            git(box, "init", "-q")
            git(box, "fetch", "-q", "--depth", "1", "--filter=blob:none", "--no-tags", f"https://github.com/{r['name']}", "HEAD")
            found["commit"] = git(box, "rev-parse", "FETCH_HEAD").decode().strip()
            names = git(box, "ls-tree", "-r", "--name-only", "-z", "FETCH_HEAD").decode("utf-8", "replace").split("\0")
        except subprocess.TimeoutExpired:
            return {**found, "error": "too slow"}
        except subprocess.CalledProcessError as e:
            return {**found, "error": (e.stderr or b"").decode("utf-8", "replace").strip().split("\n")[-1][:120]}
    skills = [n for n in names if n.endswith("SKILL.md") and not NOT_A_SKILL.search(n)]
    found["count"] = len(skills)
    if not skills:
        return found
    raw = lambda p: get(f"https://raw.githubusercontent.com/{r['name']}/{found['commit']}/{urllib.parse.quote(p)}", 400_000)
    terms = next((n for n in sorted(names) if "/" not in n and re.match(r"(licen[sc]e|copying)", n, re.I)), None)
    try:
        found["licence"] = licences.identify(raw(terms).decode("utf-8", "replace")) if terms else None
    except (urllib.error.URLError, OSError):
        found["licence"] = None
    for p in skills[:MOST]:
        try:
            body = raw(p)
        except (urllib.error.URLError, OSError):
            continue
        text = body.decode("utf-8", "replace")
        head = frontmatter(text)
        found["skills"].append({"path": p, "sha256": hashlib.sha256(body).hexdigest(), "words": len(text.split()), "name": str(head.get("name") or "")[:80],
                                "about": " ".join(str(head.get("description") or "").split())[:600], "licence": str(head.get("license") or "")[:80],
                                "signals": [k for k, x in SIGNALS.items() if x.search(text)]})
    return found


def looking(state, limit, workers):
    sources, judged, _ = known()
    mend(state / "looked.jsonl")
    done = {r["name"] for r in rows(state / "looked.jsonl")}
    todo = [r for r in rows(state / "repositories.jsonl") if r["name"] not in done and triage(r, sources, judged)[0]][:limit]
    start, n, hits = time.time(), 0, 0
    with concurrent.futures.ThreadPoolExecutor(workers) as pool:
        for f in concurrent.futures.as_completed([pool.submit(look, r) for r in todo]):
            try:
                r = f.result()
            except Exception as e:  # one strange repository does not stop the rest
                print(f"skipped: {type(e).__name__}: {e}"[:200], file=sys.stderr)
                continue
            add(state / "looked.jsonl", [r])
            n, hits = n + 1, hits + bool(r["skills"])
            if n % 250 == 0:
                print(f"{n} of {len(todo)} opened, {hits} with skills, {n / (time.time() - start):.1f} a second", flush=True)
    print(f"{n} opened, {hits} with skills")


def sift(looked, pins, stars):
    """[(repository, skill, verdict)]. A text that several repositories carry belongs to the best known one that is not a collection."""
    owner = {}
    for r in sorted(looked, key=lambda r: (bool(COPIES.search(r["name"] + " " + stars.get(r["name"], {}).get("about", ""))), -r["stars"])):
        for s in r["skills"]:
            owner.setdefault(s["sha256"], r["name"])
    for r in looked:
        for s in r["skills"]:
            said = licences.expression(s["licence"]) or r.get("licence")
            verdict = ("already here" if s["sha256"] in pins else f"copy of {owner[s['sha256']]}" if owner[s["sha256"]] != r["name"] else
                       "no useful description" if len(s["about"]) < 40 else "too short to add a method" if s["words"] < 120 else
                       "no licence" if not said else "terms that are not open" if licences.restricted(said) or licences.RESERVED.search(s["licence"]) else
                       "risk signals" if s["signals"] else "candidate")
            yield r, s, verdict


def encoded(texts, teacher, folder, batch=2000):
    """Vectors of the texts, kept in batches: what was already encoded is not encoded again."""
    import numpy as np
    folder.mkdir(exist_ok=True)
    key, have = lambda t: hashlib.sha256(t.encode()).hexdigest()[:20], {}
    for f in sorted(folder.glob("*.npz")):
        with np.load(f) as z:
            have.update(zip(z["keys"].tolist(), z["vectors"]))
    todo = list(dict.fromkeys(t for t in texts if key(t) not in have))
    for i in range(0, len(todo), batch):
        part = todo[i:i + batch]
        v = teacher(part, "passage: ", limit=96).astype(np.float16)
        np.savez(folder / f"{key(part[0])}.npz", keys=np.array([key(t) for t in part]), vectors=v)
        have.update(zip([key(t) for t in part], v))
        print(f"{i + len(part)} of {len(todo)} descriptions encoded", file=sys.stderr, flush=True)
    return np.array([have[key(t)] for t in texts], np.float32)


def closest(texts, base, model, folder, block=2000):
    """For each text, in order: (what it resembles most in `base`, how much; what it resembles most among the texts before it, how much)."""
    import build_vectors
    import numpy as np
    teacher = build_vectors.Teacher(model)
    there, mine = (encoded(x, teacher, folder) for x in (base, texts))
    mean = there.mean(0)
    norm = lambda m: (m - mean) / np.linalg.norm(m - mean, axis=1, keepdims=True)
    there, mine = norm(there), norm(mine)
    for a in range(0, len(mine), block):
        rows = mine[a:a + block]
        near, before = rows @ there.T, rows @ mine[:a + block].T
        for k in range(len(rows)):
            before[k, a + k:] = -1  # only the ones before it: the first of two that say the same stays
            x, y = int(near[k].argmax()), int(before[k].argmax())
            yield x, float(near[k, x]), y, float(before[k, y])


def proposing(state, least, model):
    import capabilities as c
    import semantic
    sources, judged, pins = known()
    listed = {r["name"]: r for r in rows(state / "repositories.jsonl")}
    looked = {r["name"]: r for r in rows(state / "looked.jsonl")}
    collection = lambda n: bool(COPIES.search(n + " " + listed.get(n, {}).get("about", "")))
    looked = dict(sorted(looked.items(), key=lambda x: (collection(x[0]), -x[1]["stars"])))
    verdicts, kept = collections.Counter(), collections.defaultdict(list)
    chosen = []
    for r, s, verdict in sift(looked.values(), pins, listed):
        if verdict == "candidate":
            chosen.append((r["name"], s))
        else:
            verdicts[re.sub(r"^copy of .*", "copy of another repository", verdict)] += 1
    here = [x for x in c.index().values() if x["status"] == "active"]
    text = [f"{s['name']}: {s['about']}"[:600] for _, s in chosen]
    for (name, s), (x, much, y, same) in zip(chosen, closest(text, [semantic.purpose_text(x) for x in here], model, state / "vectors")):
        s.update(nearest=here[x]["id"], likeness=round(much, 2))
        verdict = "resembles one already here" if much >= least else "resembles another candidate" if same >= least else "candidate"
        verdicts[verdict] += 1
        if verdict == "candidate":
            kept[name].append(s)
    table = [{"repository": n, "stars": looked[n]["stars"], "commit": looked[n]["commit"], "licence": looked[n].get("licence"), "collection": collection(n),
              "skills": [{k: s[k] for k in ("path", "name", "about", "words", "nearest", "likeness")} for s in ss]} for n, ss in kept.items()]
    return {"listed": len(listed), "down_to_stars": min((r["stars"] for r in listed.values()), default=None),
            "triage": dict(collections.Counter(triage(r, sources, judged)[1] for r in listed.values())), "opened": len(looked),
            "could_not_open": sum("error" in r for r in looked.values()), "with_skills": sum(bool(r["skills"]) for r in looked.values()),
            "read_only_in_part": sum(r.get("count", 0) > MOST for r in looked.values()), "skills": dict(verdicts)}, table


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--state", type=Path, default=STATE)
    s = a.add_subparsers(dest="command", required=True)
    b = s.add_parser("list")
    b.add_argument("--top", type=int, default=100_000)
    b = s.add_parser("look")
    b.add_argument("--limit", type=int, default=1000)
    b.add_argument("--workers", type=int, default=8)
    b = s.add_parser("propose")
    b.add_argument("--least", type=float, default=.6, help="likeness from which a skill is taken as covered (0 to 1)")
    b.add_argument("--model", required=True, help="folder of the full model, as in build_vectors.py")
    a = a.parse_args()
    a.state.mkdir(parents=True, exist_ok=True)
    if a.command == "list":
        print(f"{len(listing(a.state, a.top))} repositories")
    elif a.command == "look":
        looking(a.state, a.limit, a.workers)
    else:
        found, table = proposing(a.state, a.least, a.model)
        OUT.write_text(json.dumps(found, ensure_ascii=False, indent=1) + "\n", "utf-8")
        (a.state / "proposals.json").write_text(json.dumps(table, ensure_ascii=False, indent=1) + "\n", "utf-8")
        print(json.dumps(found, indent=1))
        print(f"{len(table)} repositories with something to read, in {a.state / 'proposals.json'}. The count is in {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
