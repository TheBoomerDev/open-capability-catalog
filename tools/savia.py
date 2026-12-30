#!/usr/bin/env python3
"""The cards of the Capabilities that came from Savia, written from their texts in `shared/savia/`.

Savia was the workspace where they were born. Their texts live here now, and here is where they are corrected. After
touching one, write its card again, and the manifest with the digest of every file:

    python tools/savia.py            # shared/savia.json and capabilities/*/*/savia-*/
    python tools/savia.py --check    # the same, writing nothing: it fails if something is out of date

What is said of each one in English is in `shared/savia-en.json`, edited by hand.
"""
import collections, hashlib, json, os, re, shutil, subprocess, sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from closure import Pool
from taxonomy import place

ROOT = Path(__file__).resolve().parent.parent
POOL, MANIFEST, TARGET = ROOT / "shared/savia", ROOT / "shared/savia.json", ROOT / "capabilities"
VERSION = "0.2.0"
BORN = "8cf541cf0a3ceb37fa66ee3d27f4ca03a8571ecd"  # the commit of Savia they were brought from

PROGRAMS = {"az": "Azure CLI", "gh": "GitHub CLI", "jq": "jq", "docker": "Docker", "node": "Node.js", "npm": "npm",
             "npx": "npx", "python3": "Python 3", "dotnet": ".NET SDK", "terraform": "Terraform", "kubectl": "kubectl",
             "nmap": "nmap", "nuclei": "Nuclei", "sqlite3": "SQLite", "ffmpeg": "FFmpeg", "adb": "Android adb",
             "gitleaks": "gitleaks", "semgrep": "Semgrep", "trivy": "Trivy", "curl": "curl", "git": "Git"}
ENV_VAR = re.compile(r"\$\{?([A-Z][A-Z0-9]*_[A-Z0-9_]*(?:PAT|TOKEN|KEY|SECRET|URL|ORG|ORGANIZATION|PROJECT|TEAM|HOST|WEBHOOK|PAT_FILE))\b")
CONFIG = {".claude/profiles/active-user.md": "Profile of the person (optional; without it the default behaviour applies).",
          ".claude/rules/pm-config.local.md": "Local configuration of projects and connections.",
          ".claude/.env": "Local environment variables."}
EFFECTS = (
    (r"\bgit push\b|\bgh pr (create|merge)\b|\bgh release\b|/repos-pr-create|/pr-plan\b", "May publish changes to a remote Git repository."),
    (r"\baz (boards|devops|pipelines|repos)\b|Azure DevOps|\bWIQL\b", "May read or change data in Azure DevOps."),
    (r"\b(Slack|Nextcloud Talk|WhatsApp|NCTalk|LinkedIn|Teams)\b", "May send messages or post to external services."),
    (r"\b(Jira|Notion|Confluence|Linear|Google Drive|Google Sheets|Figma|Sentry)\b", "May read or change data in third-party services."),
    (r"\b(nmap|nuclei|pentest\w*|exploit\w*)\b", "May send traffic to target systems; requires authorisation from their owner."),
    (r"\b(terraform|kubectl|helm)\b|\bdeploy", "May act on infrastructure."),
    (r"\b(curl|WebFetch|WebSearch|web-research|scrapling)\b", "May use the network."),
    (r"\b(bash|python3|node) \.?[\w./-]*(scripts|hooks)/", "Runs local scripts from the Savia workspace."),
    (r"\boutput/|\bmkdir -p\b|\bWrite\b|\bEdit\b", "May create or change local files."),
)
STOPS = ["A declared requirement is missing or cannot be checked.",
           "The action publishes, merges, deploys, uses secrets or is irreversible, and the person has not expressly authorised it."]
FORBIDDEN = ["Approving, merging or deciding on behalf of the person.", "Writing credentials in clear text.",
             "Presenting as checked something that was not verified."]
KIND_LABEL = {"skill": "skill", "command": "command", "agent": "agent", "guard": "guardrail", "context": "context"}
SECRETS = re.compile(rb"ghp_[A-Za-z0-9]{36}|github_pat_\w{60,}|AKIA[0-9A-Z]{16}|sk-(?:ant|proj)-[\w-]{30,}|xox[bp]-\d{8,}-[\w-]+|"
                      rb"AIza[\w-]{35}|-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----\s+[A-Za-z0-9+/=]{40}")


def slug(t):
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")


def frontmatter(text):
    m = re.match(r"---\r?\n(.*?)\r?\n---\r?\n", text, re.S)
    if not m:
        return {}
    try:
        d = yaml.safe_load(m.group(1))
        return d if isinstance(d, dict) else {}
    except yaml.YAMLError:
        return dict(re.findall(r"^([\w-]+):[ \t]*(\S.*)$", m.group(1), re.M))


def flat(t):
    return re.sub(r"\s+", " ", str(t or "")).strip().strip('"')


def comment(text):
    """First useful description in the opening comment of a hook."""
    lines = [l.lstrip("# ").strip() for l in text.splitlines()[1:45] if l.startswith("#")]
    useful = [l for l in lines if len(l) > 15 and not re.match(r"(shellcheck|spec|profile|ref|hook-audit|usage|set )", l, re.I)]
    t = useful[0] if useful else ""
    return re.sub(r"^[\w.-]+\.sh\s*[—:-]*\s*", "", t)


def units(files, read):
    """(kind, name, frontmatter, entry, other own files)"""
    skills = sorted(f for f in files if f.startswith(".claude/skills/") and f.endswith("/SKILL.md"))
    folders = [os.path.dirname(f) + "/" for f in skills]
    for f, c in zip(skills, folders):
        children = tuple(d for d in folders if d != c and d.startswith(c))
        own_items = [a for a in files if a.startswith(c) and a != f and not (children and a.startswith(children))]
        yield "skill", os.path.basename(c[:-1]), frontmatter(read(f)), f, sorted(own_items)
    for f in sorted(files):
        if re.fullmatch(r"\.claude/(enterprise/)?commands/[^/]+\.md", f):
            name = Path(f).stem
            if f.startswith(".claude/enterprise/") and f.replace("enterprise/", "") in files:
                name = "enterprise-" + name
            yield "command", name, frontmatter(read(f)), f, []
        elif re.fullmatch(r"\.opencode/agents/[^/]+\.md", f):
            h = frontmatter(read(f))
            tree = h.get("decision_tree")
            tree = f".opencode/agents/{tree}" if tree and f".opencode/agents/{tree}" in files else None
            yield "agent", Path(f).stem, h, f, [tree] if tree else []
        elif re.fullmatch(r"\.claude/(enterprise/)?hooks/[^/]+\.sh", f):
            yield "guard", Path(f).stem, {}, f, []
    yield "context", "core", {"description": "Identity, principles, critical rules and autonomy limits of Savia. "
          "Load at the start of each session that uses Savia Capabilities."}, "docs/rules/domain/savia-core.md", \
        ["docs/critical-facts.md", "docs/rules/domain/knowledge-discovery-priority.md",
         "docs/rules/domain/critical-rules-extended.md", ".claude/CONSTITUCION.md", "CRITERIO.md"]
    yield "context", "resolver", {"description": "Map from intents to Savia skills, agents, commands and rules. "
          "Use when search is not enough to choose."}, "docs/RESOLVER.md", ["AGENTS.md", "SKILLS.md"]


def hook_events(settings):
    ev = collections.defaultdict(list)
    for event, groups in json.loads(settings)["hooks"].items():
        for g in groups:
            for h in g["hooks"]:
                for n in re.findall(r"hooks/([\w-]+)\.sh", h.get("command", "")):
                    e = event + (f" ({g['matcher']})" if g.get("matcher") else "")
                    if e not in ev[n]:
                        ev[n].append(e)
    return ev


def spanish(text):
    """Whether most function words are Spanish."""
    es = len(re.findall(r"\b(?:el|la|los|las|un|una|para|con|que|por|del|según|cuando|sin|más|se)\b", text, re.I))
    return es > len(re.findall(r"\b(?:the|and|for|with|that|this|when|from|must|should|is|are|of|to)\b", text, re.I))


def dump(data):
    return json.dumps(data, ensure_ascii=False, indent=1, sort_keys=True) + "\n"


def manifest(before):
    """The digest of every file, and an edition that changes with any of them: it is how a workspace knows that there is something new."""
    files = {}
    for p in sorted(POOL.rglob("*")):
        if not p.is_file() or "__pycache__" in p.parts:
            continue
        f, data = p.relative_to(POOL).as_posix(), p.read_bytes()
        if SECRETS.search(data):
            sys.exit(f"{f}: it looks like it holds a secret")
        runs = bool(p.stat().st_mode & 0o100) if os.name == "posix" else before["files"].get(f, {}).get("x")
        files[f] = {"sha256": hashlib.sha256(data).hexdigest(), **({"x": True} if runs else {})}
    # Among those texts there is a .gitignore, for the workspace of whoever uses them. Here it would leave files behind without a word.
    if (ROOT / ".git").exists() and shutil.which("git"):
        left = subprocess.run(["git", "-C", str(ROOT), "ls-files", "-o", "-i", "--exclude-standard", "--", "shared/savia"], capture_output=True, text=True, encoding="utf-8").stdout.split("\n")
        if left := [f for f in left if f and "__pycache__" not in f]:
            sys.exit(f"Git leaves out {len(left)} files, such as {left[0]}: add them with `git add -f`")
    held = {"files": files, "license": "MIT", "links": before["links"]}
    return {"edition": hashlib.sha256(dump(held).encode()).hexdigest(), **held}


def cards(files):
    """{path: text} of everything that is written for each Capability."""
    english = json.loads((ROOT / "shared/savia-en.json").read_text("utf-8"))  # purposes in English, by identifier
    pool, out = Pool(POOL, files), {}
    read = lambda f: pool.read(f).decode("utf-8", "replace")
    us = list(units(files, read))
    ids = {(t, n): f"savia-{t}-{slug(n)}" for t, n, *_ in us}
    assert len(set(ids.values())) == len(us), "repeated identifiers"
    by_path = {e: ids[t, n] for t, n, _, e, _ in us}
    agents = {n for t, n in ids if t == "agent"}
    commands = {n for t, n in ids if t == "command"}
    skills = {n for t, n in ids if t == "skill"}
    events = hook_events(read(".claude/settings.json"))
    unknown = set(english) - set(ids.values())
    if unknown:
        sys.exit(f"shared/savia-en.json speaks of what is not there: {sorted(unknown)[:5]}")

    for kind, name, h, entry, own_items in us:
        text, ident = read(entry), ids[kind, name]
        meta = h.get("metadata") if isinstance(h.get("metadata"), dict) else {}
        desc = flat(h.get("description")) or flat(comment(text))
        if kind == "guard":
            desc = f"Guardrail “{name}”: {desc or 'no description at the origin.'}"
        body = text + "".join(read(p) for p in own_items if p.endswith(".md"))
        citations = pool.references(entry)

        rel = {by_path[c] for c in citations if c in by_path}
        rel |= {ids["command", c] for c in re.findall(r"(?<![\w/.])/([a-z][\w.-]*[\w])", text) if c in commands}
        rel |= {ids["agent", a] for a in re.findall(r"`@?([a-z][\w-]+)`", text) + [flat(h.get("agent")), flat(meta.get("savia.agent"))] if a in agents}
        declared_all = h.get("skills") if isinstance(h.get("skills"), list) else []
        rel |= {ids["skill", s] for s in re.findall(r"`([a-z][\w-]+)`", text) + declared_all if s in skills and s != "references"}
        rel.discard(ident)

        code_text = "\n".join(re.findall(r"```(?:bash|sh|shell|console)?\n(.*?)```", body, re.S) + re.findall(r"`([^`\n]+)`", body)) \
            if entry.endswith(".md") else text
        req = [{"id": "savia-workspace", "description": "Savia workspace, prepared by the catalogue client. "
                "Keeps state between Capabilities and resolves secondary documents."}]
        if re.search(r"\.sh\b|\bbash\b", code_text):
            req.append({"id": "bash", "description": "Bash (on Windows, Git Bash)."})
        for p, n in PROGRAMS.items():
            if re.search(rf"(?m)(?:^|[|&;(`]|\$\()\s*(?:sudo )?{p} ", code_text):
                req.append({"id": f"program-{slug(p)}", "description": f"{n} (`{p}`)."})
        for v in sorted(set(ENV_VAR.findall(body)))[:12]:
            req.append({"id": f"env-{slug(v)}", "description": f"Environment variable `{v}`."})
        for c, d in CONFIG.items():
            if c in body:
                req.append({"id": "config-" + slug(Path(c).name), "description": f"`{c}`: {d}"})
        if kind in ("command", "agent") and re.search(r"\bsubagent|\bTask\b|en paralelo|in parallel", text):
            req.append({"id": "subagents", "description": "Subagents with isolated context. If the harness has none, each role runs in turns and the lower independence is stated."})

        effects = [d for r, d in EFFECTS if re.search(r, body, re.I if "pentest" in r else 0)]
        if kind == "guard":
            effects = ["May block an action or add warnings.", *[e for e in effects if "files" in e]]
        level = h.get("permission_level")
        if level:
            effects.append(f"Permission level declared in Savia: {level}.")

        args = flat(h.get("argument-hint"))
        entries_f = [f"Arguments: {args}"] if args else (["Harness event as JSON on standard input"] if kind == "guard" else ["The person's request and the context they point to"])
        if kind == "guard":
            ev = events.get(name)
            entries_f.append("Savia events: " + "; ".join(ev) if ev else "Not registered in the current Savia configuration")
        judgement = [entry] + [p for p in own_items if p.endswith("DOMAIN.md") or "decision-trees/" in p]
        labels = sorted({slug(x) for x in re.split(r"[,\s]+", flat(meta.get("savia.tags"))) + [flat(meta.get("savia.category")), flat(h.get("tier")), flat(h.get("model_tier"))] if x})

        decl = {
            "profile": "octp/0.2-draft", "publisher": "gonzalezpazmonica", "id": ident, "version": VERSION,
            "kind": kind, "name": name, "license": flat(h.get("license")) or "MIT",
            "origin": {"repository": "Savia", "commit": BORN, "path": entry},
            "tags": labels, "related": sorted(rel),
            **({"language": "es"} if spanish(text) else {}),
            **({"locales": {"es": {"name": name, "purpose": desc}}} if english.get(ident, desc) != desc and spanish(desc) else {}),
            "family": {"purpose": english.get(ident) or desc or name, "inputs": entries_f,
                       "outputs": [flat(meta.get("savia.summary")) or "Result described in the entry instructions."],
                       "exclusions": ["Requests outside the declared purpose. The conversion adds no exclusions of its own: see the ones set by the instructions."]},
            "semantics": sorted({entry, *[p for p in own_items if p.endswith("DOMAIN.md")]}),
            "procedure": [entry], "judgment": judgement, "requirements": req,
            "limits": {"effects": effects, "stop_conditions": STOPS, "prohibitions": FORBIDDEN},
            "evidence": {"status": "not_evaluated", "scope": "Automatic conversion from Savia. Its effect in other harnesses has not been measured.", "resources": []},
            "needs": [{"concept": "instructions", "resolved_by": entry},
                      *[{"concept": c, "resolved_by": c} for c in sorted(citations)],
                      {"concept": "secondary documents and state", "resolved_by": "requirement:savia-workspace"}],
            "entrypoints": {"cognitive": entry} if kind == "context" else {"operational": entry, **({"cognitive": judgement[1]} if len(judgement) > 1 else {})},
        }
        folder = f"capabilities/{place(ident)}/{ident}"
        up = "../../../../shared/savia/"
        out[f"{folder}/capability.json"] = dump(decl)
        out[f"{folder}/shared.json"] = dump({"pool": "savia", "entries": sorted({entry, *own_items, "LICENSE"})})
        out[f"{folder}/README.md"] = (
            f"# {name}\n\n{decl['family']['purpose']}\n\n- **Kind:** {KIND_LABEL[kind]}{', instructions in Spanish' if 'language' in decl else ''}\n- **Instructions:** [`{entry}`]({up}{entry})\n"
            f"- **Evidence:** not evaluated outside Savia\n- **Origin:** Savia (MIT). Its text lives in this catalogue\n\n"
            f"Load it with `python tools/capabilities.py load {ident}`.\n")
    return out


def main():
    check = sys.argv[1:] == ["--check"]
    if sys.argv[1:] and not check:
        sys.exit(__doc__)
    before = json.loads(MANIFEST.read_text("utf-8"))
    m = manifest(before)
    due = {"shared/savia.json": dump(m), **cards(set(m["files"]))}
    there = {p.relative_to(ROOT).as_posix() for f in TARGET.glob("*/*/savia-*/shared.json") for p in f.parent.iterdir()} | {"shared/savia.json"}
    odd = sorted((there - set(due)) | {f for f, text in due.items() if f not in there or (ROOT / f).read_text("utf-8") != text})
    if check:
        if odd:
            sys.exit(f"{len(odd)} files out of date, such as {odd[0]}: run `python tools/savia.py`")
    else:
        for f in there - set(due):
            (ROOT / f).unlink()
        for f in odd:
            if f in due:
                (ROOT / f).parent.mkdir(parents=True, exist_ok=True)
                (ROOT / f).write_text(due[f], "utf-8")
        for d in {(ROOT / f).parent for f in there - set(due)}:
            if d.is_dir() and not any(d.iterdir()):
                d.rmdir()
    print(f"{(len(due) - 1) // 3} Capabilities from {len(m['files'])} files, edition {m['edition'][:12]}" + ("" if check else f": {len(odd)} files written"))


if __name__ == "__main__":
    main()
