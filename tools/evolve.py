"""Takes the harness from its current state to the one a new intention needs, and knows itself well enough to do it.

The model only says what it wants and which jobs that takes. The rest is computed: what is already active, what fits,
what it costs, what is missing. Nothing here calls a model, runs a command of the project or writes in it: the state
lives in the data folder of the catalogue, one per project, and every change can be undone.
"""
import ast
import contextlib
import hashlib
import json
import os
import shutil
import subprocess
import time
from pathlib import Path

import capabilities as c
import taxonomy

HOME = c.DATA / "evolution"
BUDGET, JOBS, KEPT = 6000, 4, 20  # tokens of method, jobs per intention, states that can be undone
CLOSE = .1  # with less difference than this in the search, the runners-up are shown so that the model can correct
ENOUGH_FAILURES, TRUST = 3, .4  # when a Capability stops being proposed first
OUTCOMES, WITNESSES = ("ok", "fail"), ("person", "test", "agent")
HOSTS = (("CLAUDECODE", "Claude Code"), ("CODEX_SANDBOX", "Codex"), ("CODEX_THREAD_ID", "Codex"), ("OPENCODE", "OpenCode"),
         ("CURSOR_AGENT", "Cursor"), ("GEMINI_CLI", "Gemini CLI"), ("COPILOT_CLI", "GitHub Copilot"))
PROGRAMS = ("git", "gh", "python3", "node", "docker", "kubectl", "terraform", "dotnet", "java", "go", "cargo", "ffmpeg", "blender")
MARKERS = {"package.json": "Node", "pyproject.toml": "Python", "requirements.txt": "Python", "go.mod": "Go", "Cargo.toml": "Rust",
           "pom.xml": "Java", "build.gradle": "Java", "composer.json": "PHP", "Gemfile": "Ruby", "Dockerfile": "Docker", "main.tf": "Terraform"}
ENDINGS = {".sln": ".NET", ".slnx": ".NET", ".csproj": ".NET", ".tf": "Terraform", ".ipynb": "notebooks"}
RULES = ("AGENTS.md", "CLAUDE.md", "GEMINI.md", ".cursorrules")


# --- Its own files ------------------------------------------------------------------------------

def own(path):
    """Refuses any path outside its folder. Every write goes through here."""
    p = Path(path)
    if HOME.resolve() not in (p.parent.resolve() / p.name).parents:
        raise c.Failure(f"evolve only writes in {HOME}")
    return p


def save(path, data):
    p = own(path)
    p.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    new = own(p.with_name(f".{p.name}.{os.getpid()}"))
    with os.fdopen(os.open(new, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w", encoding="utf-8") as f:
        f.write(json.dumps(data, ensure_ascii=False, indent=1) + "\n")
    os.replace(new, p)


def recall(path, default):
    try:
        d = json.loads(Path(path).read_text("utf-8"))
        return d if isinstance(d, type(default)) else default
    except (OSError, ValueError):
        return default


@contextlib.contextmanager
def alone():
    """One change at a time, also between harnesses."""
    HOME.mkdir(parents=True, exist_ok=True, mode=0o700)
    f, limit = own(HOME / ".lock"), time.time() + 10
    while True:
        try:
            os.close(os.open(f, os.O_CREAT | os.O_EXCL))
            break
        except FileExistsError:
            with contextlib.suppress(OSError):
                if time.time() - f.stat().st_mtime > 30:
                    f.unlink()
                    continue
            if time.time() > limit:
                raise c.Failure("another session is changing the state; try again")
            time.sleep(.05)
    try:
        yield
    finally:
        with contextlib.suppress(OSError):
            f.unlink()


# --- Knowing the place --------------------------------------------------------------------------

def git(project, *a):
    """Reads Git without touching its index."""
    try:
        r = subprocess.run(["git", "-C", str(project), *a], capture_output=True, text=True, timeout=5,
                           env={**os.environ, "GIT_OPTIONAL_LOCKS": "0"})
        return r.stdout.strip() if r.returncode == 0 else None
    except (OSError, subprocess.SubprocessError):
        return None


def root_of(project=None):
    p = Path(project or os.getcwd()).expanduser().resolve()
    if not p.is_dir():
        raise c.Failure(f"{p} is not a folder")
    top = git(p, "rev-parse", "--show-toplevel")
    return Path(top) if top else p


def folder(project):
    return HOME / hashlib.sha256(str(project).encode("utf-8", "surrogateescape")).hexdigest()[:16]


def place(project):
    """What the project looks like from its first level: names only, never contents."""
    found, rules, skills = set(), [], set()
    with contextlib.suppress(OSError):
        with os.scandir(project) as it:
            for n, e in enumerate(it):
                if n > 2000:
                    break
                if e.name in MARKERS:
                    found.add(MARKERS[e.name])
                found |= {v for k, v in ENDINGS.items() if e.name.endswith(k)}
                if e.name in RULES:
                    rules.append(e.name)
    for base in (project / ".claude/skills", project / ".agents/skills", Path.home() / ".claude/skills", Path.home() / ".agents/skills"):
        with contextlib.suppress(OSError):
            skills |= {x.name for x in base.iterdir() if (x / "SKILL.md").is_file()}
    changes = git(project, "status", "--porcelain", "--untracked-files=no")
    return {"kinds": sorted(found), "rules": sorted(rules), "skills": sorted(skills),
            "changes": None if changes is None else len(changes.splitlines())}


def host():
    return next((name for var, name in HOSTS if os.environ.get(var)), None)


# --- Its state ----------------------------------------------------------------------------------

EMPTY = {"revision": 0, "intention": "", "done_when": "", "active": [], "gaps": []}


def current(project):
    return {**EMPTY, **recall(folder(project) / "state.json", {})}


def keep(project, new, why):
    """Moves to the new state and keeps the previous one so it can be undone."""
    f, old = folder(project), current(project)
    new = {**new, "revision": old["revision"] + 1, "project": str(project), "why": why}
    past = recall(f / "past.json", [])
    save(f / "past.json", (past + [old])[-KEPT:])
    save(f / "state.json", new)
    return new


def experience():
    return recall(HOME / "experience.json", {})


def doubtful(ident, seen):
    """Whether verified failures advise against proposing it first. Successes never raise it: they only offset failures."""
    e = seen.get(ident, {})
    ok, fail = e.get("ok", 0), e.get("fail", 0)
    return fail >= ENOUGH_FAILURES and (1 + ok) / (2 + ok + fail) < TRUST


def cost(cap):
    """Tokens of the method, roughly. The size is known without downloading or preparing anything."""
    if cap.get("remote"):
        size = c.manifest(cap["remote"])["files"][cap["entry"]]["size"]
    else:
        f = (c.ROOT / "shared/savia" / cap["entry"]) if cap.get("origin") else c.ROOT / cap["path"] / cap["entry"]
        size = f.stat().st_size if f.is_file() else 4000
    return max(1, size // 4)


def ready(cap):
    return not cap.get("remote") or c.confirmed(cap["remote"])


# --- Evolving -----------------------------------------------------------------------------------

def choose(job, taken, avoid, seen):
    """(Capability or None, other candidates, why). Computed: search, then what is known about each candidate."""
    c.index()
    found = [x for x in c.search(job, limit=6) if x["kind"] not in ("guard", "context")]
    sure, scores = c._cache["confidence"], c._cache.get("scores", {})
    near = lambda x: [y for y in options[:3] if y is not x and abs(scores.get(x["id"], 0) - scores.get(y["id"], 0)) < CLOSE]
    if not found:
        return None, [], "nothing close"
    options = [x for x in found if x["id"] not in avoid]
    if not options:
        return None, [], "all the candidates were left out"
    if sure < c.WEAK:
        return None, options[:3], "weak match"
    # Burning tokens is the last resort: between candidates this close, the one that names the tool which resolves
    # the job costs the host a command instead of a page of method.
    tooled = [x for x in options[:3] if (x.get("determinism") or {}).get("tools")
              and abs(scores.get(options[0]["id"], 0) - scores.get(x["id"], 0)) < CLOSE]
    if tooled:
        options = [tooled[0], *[x for x in options if x is not tooled[0]]]
    best = options[0]
    if best["id"] in taken:
        return best, [], "already serves another job"
    # A doubtful or unconfirmed one gives way only to another good candidate.
    for x in options[:3]:
        if ready(x) and not doubtful(x["id"], seen):
            why = "" if x is best else f"{best['id']} " + ("has failed here before" if doubtful(best["id"], seen) else "is an unconfirmed source")
            return x, near(x) if x is best else [best], why
    return best, near(best), "has failed here before" if doubtful(best["id"], seen) else ""


def plan(project, intention, jobs=(), done_when="", budget=BUDGET, add=False, pick=(), avoid=()):
    """The state the intention needs, without moving to it."""
    intention = " ".join(intention.split())[:400]
    old, seen, caps = current(project), experience(), c.index()
    if not intention and not add:
        raise c.Failure("say what you want to achieve")
    jobs = [" ".join(j.split())[:200] for j in jobs if j.strip()]
    todo = jobs or ([] if pick else [intention])
    if len(todo) > JOBS:
        raise c.Failure(f"{len(todo)} jobs at once saturate the context: leave the first {JOBS} and evolve again when they are done")
    pick = [c.resolve_id(i) for i in pick]
    avoid = {c.resolve_id(i) for i in avoid}
    kept = [a for a in old["active"] if a["id"] in caps and a["id"] not in avoid] if add else []
    active, gaps, later, notes = list(kept), [], [], []
    used = sum(a["tokens"] for a in active)
    before = {a["id"]: a for a in old["active"]}

    def enter(cap, job, others=()):
        nonlocal used
        if cap["id"] in {a["id"] for a in active}:
            return
        tokens = cost(cap)
        # The first one enters even if it is large: without it there is nothing to follow.
        if used + tokens > budget:
            # In a close call, the one that fits wins.
            fits = next((x for x in others if used + cost(x) <= budget and ready(x) and not doubtful(x["id"], seen)), None)
            if fits:
                return enter(fits, job, [cap] + [x for x in others if x is not fits])
        if active and used + tokens > budget:
            later.append({"id": cap["id"], "job": job, "tokens": tokens})
            return
        used += tokens
        active.append({"id": cap["id"], "job": job, "tokens": tokens, "loaded": before.get(cap["id"], {}).get("loaded", False)})
        if others:
            active[-1]["or"] = [x["id"] for x in others]
    for i in pick:
        enter(caps[i], "chosen by name")
    for job in todo:
        cap, others, why = choose(job, {a["id"] for a in active}, avoid, seen)
        if cap is None:
            gaps.append({"job": job, "why": why, "candidates": [x["id"] for x in others]})
            continue
        if why and why != "already serves another job":
            notes.append(f"{cap['id']}: {why}")
        enter(cap, job, others)
    state = {"intention": intention or old["intention"], "done_when": " ".join(done_when.split())[:300] or (old["done_when"] if add else ""),
             "active": active, "gaps": gaps, "later": later, "budget": budget, "used": used}
    return old, state, notes


def difference(old, new):
    a, b = [x["id"] for x in old["active"]], [x["id"] for x in new["active"]]
    return [i for i in b if i not in a], [i for i in b if i in a], [i for i in a if i not in b]


def report(old, new, notes, moved):
    caps = c.index()
    enter, stay, leave = difference(old, new)
    of = {a["id"]: a for a in new["active"]}
    n = f"State {old['revision']} -> {new['revision']}" if moved else f"Plan from state {old['revision']}; nothing has changed"
    out = [f"{n} · {new['used']} of {new['budget']} tokens of method"]
    out += [f"+ {i} (~{of[i]['tokens']}) for: {of[i]['job']}" + (f" · or: {', '.join(of[i]['or'])}" if of[i].get("or") else "") for i in enter]
    out += [f"= {i}{'' if of[i]['loaded'] else ' (not loaded yet)'}" for i in stay]
    if any(of[i].get("or") for i in enter):
        out.append("Close calls have alternatives. If one fits better: evolve --add --without <this> --pick <that>.")
    if leave:
        out.append(f"- Stop following: {', '.join(leave)}")
    out += [f"~ Does not fit now: {x['id']} (~{x['tokens']}) for: {x['job']}. Give it to a subagent, or evolve again when the rest is done." for x in new["later"]]
    for g in new["gaps"]:
        out.append(f"? {g['why']} for: {g['job']}" + (f". Candidates: {', '.join(g['candidates'])} (--pick to take one)" if g["candidates"] else ". Work without a Capability, or name the job in technical words."))
    out += [f"! {x}" for x in notes]
    missing = sorted({m for i in of for m in c.missing(caps[i]) if not m.startswith("`.claude")})
    if missing:
        out.append("Missing here: " + " ".join(missing[:4]))
    unready = [i for i in of if not ready(caps[i])]
    if unready:
        out.append(f"Unconfirmed source, the person decides: {', '.join(unready)}")
    effects = list(dict.fromkeys(e for i in enter for e in caps[i]["effects"] if not e.startswith("Follows third-party")))
    if effects:
        out.append("What it may touch (this grants no permission): " + " ".join(effects[:4]))
    if new["done_when"]:
        out.append(f"Done when: {new['done_when']}")
    elif moved and new["active"]:
        out.append("No finish line set: agree on one and pass it with --done-when.")
    pending = [i for i in of if not of[i]["loaded"]]
    if moved and pending:
        out.append(f"Next: load --brief {pending[0]}. Load the others when their step arrives. Before finishing: evolve --check.")
    return "\n".join(out)


def evolve(intention="", jobs=(), done_when="", budget=BUDGET, add=False, pick=(), avoid=(), dry=False, project=None):
    project = root_of(project)
    if dry:
        old, new, notes = plan(project, intention, jobs, done_when, budget, add, pick, avoid)
        return report(old, new, notes, False)
    with alone():
        old, new, notes = plan(project, intention, jobs, done_when, budget, add, pick, avoid)
        same = [a["id"] for a in old["active"]] == [a["id"] for a in new["active"]]
        if same and (old["intention"], old["done_when"]) == (new["intention"], new["done_when"]) and old["revision"]:
            return f"State {old['revision']} already serves this. " + (f"Active: {', '.join(a['id'] for a in old['active'])}." if old["active"] else "Nothing is active.")
        new = keep(project, new, "evolve")
        if new["gaps"]:
            missed = recall(HOME / "gaps.json", {})
            for g in new["gaps"]:
                missed[g["job"]] = missed.get(g["job"], 0) + 1
            save(HOME / "gaps.json", dict(list(missed.items())[-500:]))
    return report(old, new, notes, True)


def undo(project=None):
    project = root_of(project)
    with alone():
        f = folder(project)
        past, now = recall(f / "past.json", []), current(project)
        if not past:
            raise c.Failure("there is no previous state")
        back = {**EMPTY, **past[-1]}
        save(f / "state.json", {**back, "revision": now["revision"] + 1, "why": f"undo {now['revision']}"})
        save(f / "past.json", past[:-1])
    enter, _, leave = difference(now, back)
    return (f"Back to state {back['revision']}" + (f": {back['intention']}" if back["intention"] else ", empty") + "."
            + (f" Follow again: {', '.join(enter)}." if enter else "") + (f" Stop following: {', '.join(leave)}." if leave else "")
            + " Only what is active has changed; the files of the project are as they were.")


def loaded(ident, project=None):
    """The client says which one has been read, so that `check` can tell what was never opened. Never gets in the way."""
    with contextlib.suppress(Exception):
        if not HOME.is_dir():
            return
        project = root_of(project)
        with alone():
            st = current(project)
            hit = [a for a in st["active"] if a["id"] == ident and not a["loaded"]]
            if hit:
                hit[0]["loaded"] = True
                save(folder(project) / "state.json", st)


def check(project=None):
    """What must hold before saying it is done. Read at the end, when instructions loaded long ago weigh least."""
    st, caps = current(root_of(project)), c.index()
    if not st["active"]:
        return "Nothing is active: there is no method to check against."
    out = [f"Intention: {st['intention']}", f"Done when: {st['done_when'] or 'nobody has said; ask before calling it finished'}"]
    for a in st["active"]:
        cap = caps.get(a["id"])
        if not cap:
            continue
        if not a["loaded"]:
            out.append(f"- {a['id']}: active and never loaded. Load it or say why it was not needed.")
            continue
        d = json.loads((c.ROOT / cap["path"] / "capability.json").read_text("utf-8"))
        if cap.get("remote") or cap.get("origin"):
            out.append(f"- {a['id']}: go back to its own closing checks.")
            continue
        out.append(f"- {a['id']} must leave: {'; '.join(d['family']['outputs'][:2])}. Stops if: {'; '.join(d['limits']['stop_conditions'][1:4])}"
                   + (f". Never: {'; '.join(d['limits']['prohibitions'][:2])}" if d["limits"]["prohibitions"] else ""))
    return "\n".join(out + ["Show the evidence for each line. Then note how it went: evolve --outcome ok|fail --witness person|test|agent."])


def outcome(result, witness="agent", project=None):
    """Notes how it went for what was loaded. Only a person or a test counts, and only to lower: it never grants anything."""
    if result not in OUTCOMES or witness not in WITNESSES:
        raise c.Failure("outcome: ok or fail; witness: person, test or agent")
    project = root_of(project)
    with alone():
        st = current(project)
        used = [a["id"] for a in st["active"] if a["loaded"]]
        if not used:
            raise c.Failure("nothing active was loaded: there is nothing to learn from")
        if st.get("noted") == st["revision"]:
            raise c.Failure("the outcome of this state is already noted")
        if witness == "agent":
            return "Not noted: an agent is no witness of its own work. Bring a test that ran or the word of the person."
        seen = experience()
        for i in used:
            e = seen.setdefault(i, {"ok": 0, "fail": 0})
            e[result] += 1
        save(HOME / "experience.json", seen)
        save(folder(project) / "state.json", {**st, "noted": st["revision"]})
    low = [i for i in used if doubtful(i, seen)]
    return f"Noted ({witness}: {result}) for {', '.join(used)}." + (f" From now on another candidate goes before {', '.join(low)} if there is one." if low else "")


def forget(what, project=None):
    """`project`, `experience`, `gaps` or `all`. Only its own files."""
    where = {"project": [folder(root_of(project))], "experience": [HOME / "experience.json"], "gaps": [HOME / "gaps.json"], "all": [HOME]}
    if what not in where:
        raise c.Failure("forget: project, experience, gaps or all")
    for p in where[what]:
        if p != HOME:
            own(p)
        if p.is_dir() and not p.is_symlink():
            for f in sorted(p.rglob("*"), reverse=True):
                f.rmdir() if f.is_dir() and not f.is_symlink() else f.unlink()
            p.rmdir()
        elif p.exists():
            p.unlink()
    return f"Forgotten: {what}."


def gaps():
    """Jobs nobody serves. They stay on this machine; a person decides whether they become an entry or a route."""
    missed = recall(HOME / "gaps.json", {})
    return "\n".join(f"{n} × {j}" for j, n in sorted(missed.items(), key=lambda x: -x[1])[:40]) or "No gaps noted."


# --- Knowing itself -----------------------------------------------------------------------------

ANATOMY = json.loads((taxonomy.MAP / "self.json").read_text("utf-8"))


def modules():
    """{module: other modules of the catalogue it imports}, read from the code."""
    names, out = {p.stem for p in (c.ROOT / "tools").glob("*.py")}, {}
    for n in sorted(names):
        found = set()
        for node in ast.walk(ast.parse((c.ROOT / "tools" / f"{n}.py").read_text("utf-8"))):
            if isinstance(node, ast.Import):
                found |= {a.name for a in node.names}
            elif isinstance(node, ast.ImportFrom) and node.module:
                found.add(node.module)
        out[n] = sorted(found & names - {n})
    return out


def commands():
    """Commands the client really offers, read from the code."""
    tree = ast.parse((c.ROOT / "tools/capabilities.py").read_text("utf-8"))
    return {n.args[0].value for n in ast.walk(tree) if isinstance(n, ast.Call) and getattr(n.func, "attr", "") == "add_parser" and n.args}


def tests():
    return {f"{p.stem}.{n.name}" for p in (c.ROOT / "tests").glob("test_*.py") for n in ast.walk(ast.parse(p.read_text("utf-8")))
            if isinstance(n, ast.FunctionDef) and n.name.startswith("test_")}


def drift():
    """Where the portrait in map/self.json no longer matches the code. Empty if it is faithful."""
    organs, out = ANATOMY["organs"], []
    of = {}
    for name, o in organs.items():
        for m in o["modules"]:
            if m in of:
                out.append(f"module {m} is in {of[m]} and in {name}")
            of[m] = name
    real, offered, known = modules(), commands(), tests()
    out += [f"module {m} belongs to no organ" for m in real if m not in of] + [f"{of[m]}: module {m} does not exist" for m in of if m not in real]
    for m, uses in real.items():
        for u in uses:
            a, b = of.get(m), of.get(u)
            if a and b and a != b and b not in organs[a]["uses"]:
                out.append(f"{a} uses {b} ({m} imports {u}) and does not say so")
    said = [x for o in organs.values() for x in o["commands"]]
    out += [f"command {x} belongs to no organ" for x in offered if x not in said] + [f"command {x} does not exist" for x in said if x not in offered]
    for name, o in organs.items():
        out += [f"{name}: uses {u}, which is not an organ" for u in o["uses"] if u not in organs]
        out += [f"{name}: promise without a test, “{p['says']}”" for p in o["promises"] if p["test"] not in known]
    return out


def portrait():
    """The anatomy as a map for agents and as a diagram for people."""
    organs = ANATOMY["organs"]
    lines = [f"{n} — {o['does']}. Uses: {', '.join(o['uses']) or 'nothing else'}. Writes: {o['writes']}" for n, o in organs.items()]
    nodes = [f'  {n}["{n}<br/><small>{o["short"]}</small>"]' for n, o in organs.items()]
    arrows = [f"  {n} --> {u}" for n, o in organs.items() for u in o["uses"]]
    return "\n".join(lines) + "\n", "\n".join(["flowchart LR", *nodes, *arrows])


def myself(organ=None, project=None):
    """Who it is, where it is, what is active and what it cannot know. Computed each time, so it does not go stale."""
    organs = ANATOMY["organs"]
    if organ:
        if organ not in organs:
            raise c.Failure(f"organs: {', '.join(organs)}")
        o = organs[organ]
        return "\n".join([f"{organ}: {o['does']}.", f"Code: {', '.join(f'tools/{m}.py' for m in o['modules']) or o.get('place', '')}",
                          f"Commands: {', '.join(o['commands']) or 'none'}", f"Uses: {', '.join(o['uses']) or 'nothing else'}. Used by: {', '.join(n for n, x in organs.items() if organ in x['uses']) or 'nobody'}",
                          f"Writes: {o['writes']}", *[f"Promises: {p['says']} ({p['test']})" for p in o["promises"]]])
    project = root_of(project)
    st, p, caps = current(project), place(project), c.index()
    known = sorted(set(p["skills"]) & (set(caps) | {x["name"] for x in caps.values()}))
    e, low = experience(), []
    low = [i for i in e if doubtful(i, e)]
    changes = "" if p["changes"] is None else f"; {p['changes']} files with uncommitted changes" if p["changes"] else "; no uncommitted changes"
    return "\n".join(x for x in [
        f"I am the Open Capability Catalog: {len(caps)} Capabilities, organs {', '.join(organs)}.",
        f"Host: {host() or 'unknown'}. Programs here: {', '.join(x for x in PROGRAMS if shutil.which(x)) or 'none known'}.",
        f"Project: {project.name}" + (f" ({', '.join(p['kinds'])})" if p["kinds"] else "") + changes + (f". Its rules come first: {', '.join(p['rules'])}" if p["rules"] else "") + ".",
        f"Skills already installed: {len(p['skills'])}" + (f"; also here: {', '.join(known[:6])}" if known else "") + "." if p["skills"] else "",
        f"State {st['revision']}: {st['intention']}" if st["intention"] else "State: nothing active.",
        "Active: " + ", ".join(a["id"] + ("" if a["loaded"] else " (not loaded)") for a in st["active"]) if st["active"] else "",
        f"Done when: {st['done_when']}" if st["done_when"] else "",
        f"With repeated failures: {', '.join(low[:6])}." if low else "",
        "I cannot see: your model, how full your context is, your permissions, or whether you follow what you load.",
    ] if x)
