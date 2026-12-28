#!/usr/bin/env python3
"""Turn Savia into Capabilities from a local clone, without running anything in it.

    python tools/import_savia.py /path/to/savia

Builds `shared/savia/` (the working base, with its original layout), one Capability per skill in its
domain folder, and the conversion report.
"""
import collections, hashlib, json, os, re, shutil, subprocess, sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from closure import Pool, canonical, PATH
from taxonomy import place

ROOT = Path(__file__).resolve().parent.parent
POOL, TARGET = ROOT / "shared/savia", ROOT / "capabilities"
VERSION = "0.1.0"

INCLUDE = ("scripts/", ".claude/", ".opencode/", ".codex/", "docs/rules/", "docs/readme/", "docs/savia-flow/",
           "config/", "schemas/", "hooks/", "laws/", "templates/", "rules/", "references/", "contracts/",
           "containment/", "external/", "mcp/", "regulatory/", "intent/", "data/", "vault/", "skills-registry/",
           ".scm/", ".context-index/", "zeroclaw/", "projects/PROJECT_TEMPLATE")
ROOTS = {"AGENTS.md", "CLAUDE.md", "CRITERIO.md", "SKILLS.md", "LICENSE", "LICENSE-ENTERPRISE.md", "TRADEMARK.md",
          "ACKNOWLEDGMENTS.md", "SECURITY.md", "control-bands.yaml", "skills-manifest.json", "skills-schema.json",
          "requirements-vector.txt", ".gitleaks.toml", "opencode.json", "mcp.json", "plugin.json", ".gitignore",
          "projects/README.md", "docs/RESOLVER.md", "docs/critical-facts.md"}
# State, backups, test data and material that plays no part at run time.
EXCLUDE = re.compile(r"^(\.claude/(corporate/(?!model\.md|rbac-model\.md)|external-memory/|plans/|\.project-authorizations|"
                     r"settings\.json\.bak)|tests/|CHANGELOG|.*/__pycache__/|.*/__tests__/|.*\.test\.ts$|scripts/test-(contribute|stress-hooks)\.sh$|.*\.(apk|jar|png|jpe?g|gif|mp4|wav|zip|gz)$)")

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


def select(origin):
    git = lambda *a: subprocess.check_output(["git", "-C", str(origin), *a], text=True)
    lines = [l.split(None, 3) for l in git("ls-files", "-s").splitlines()]
    modes = {l[3]: l[0] for l in lines}
    files = {f for f, m in modes.items() if m.startswith("100") and not EXCLUDE.match(f)}
    links = {f: os.readlink(origin / f) for f, m in modes.items() if m == "120000"}
    base = {f for f in files if f.startswith(INCLUDE) or f in ROOTS}
    # Adds what the instructions cite directly and what the code needs.
    whole, queue = Pool(origin, files), list(base)
    while queue:
        f = queue.pop()
        direct = re.match(r"\.claude/(commands|skills)/|\.opencode/agents/", f)
        if f.endswith(".md") and not direct:
            continue
        for r in whole.references(f) - base:
            if direct or not r.endswith(".md"):
                base.add(r)
                queue.append(r)
    links = {a: b for a, b in links.items() if (a.startswith((".opencode/", ".agents/")) or a == "skills")
               and not b.endswith("projects")}
    return base, links, modes, git("rev-parse", "HEAD").strip()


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


def main():
    origin = Path(sys.argv[1]).resolve()
    files, links, modes, commit = select(origin)
    suspects = [f for f in sorted(files) if SECRETS.search((origin / f).read_bytes())]
    if suspects:
        sys.exit("Possible secrets; remove them at the origin or list them in EXCLUDE:\n  " + "\n  ".join(suspects))

    shutil.rmtree(POOL, ignore_errors=True)
    for f in list(TARGET.glob("*/*/savia-*/shared.json")):
        shutil.rmtree(f.parent)
    english = json.loads((ROOT / "shared/savia-en.json").read_text("utf-8"))  # purposes in English, by identifier
    manifest = {}
    for f in sorted(files):
        data = (origin / f).read_bytes()
        p = POOL / f
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)
        executable = modes[f] == "100755"
        p.chmod(0o755 if executable else 0o644)
        manifest[f] = {"sha256": hashlib.sha256(data).hexdigest(), **({"x": True} if executable else {})}
    write = lambda p, d: p.write_text(json.dumps(d, ensure_ascii=False, indent=1, sort_keys=True) + "\n", "utf-8")
    write(ROOT / "shared/savia.json", {"origin": "https://github.com/gonzalezpazmonica/savia", "commit": commit,
                                              "license": "MIT", "links": links, "files": manifest})

    pool = Pool(POOL, files)
    read = lambda f: pool.read(f).decode("utf-8", "replace")
    us = list(units(files, read))
    ids = {(t, n): f"savia-{t}-{slug(n)}" for t, n, *_ in us}
    assert len(set(ids.values())) == len(us), "repeated identifiers"
    by_path = {e: ids[t, n] for t, n, _, e, _ in us}
    agents = {n for t, n in ids if t == "agent"}
    commands = {n for t, n in ids if t == "command"}
    skills = {n for t, n in ids if t == "skill"}
    events = hook_events(read(".claude/settings.json"))
    cap = {f.split("/")[0] for f in files if "/" in f}
    broken, tally = {}, collections.Counter()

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
            "origin": {"repository": "https://github.com/gonzalezpazmonica/savia", "commit": commit, "path": entry},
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
        folder = TARGET / place(ident) / ident
        folder.mkdir(parents=True)
        write(folder / "capability.json", decl)
        write(folder / "shared.json", {"pool": "savia", "entries": sorted({entry, *own_items, "LICENSE"})})
        up = "../../../../shared/savia/"
        (folder / "README.md").write_text(
            f"# {name}\n\n{decl['family']['purpose']}\n\n- **Kind:** {KIND_LABEL[kind]}{', instructions in Spanish' if 'language' in decl else ''}\n- **Instructions:** [`{entry}`]({up}{entry})\n"
            f"- **Evidence:** not evaluated outside Savia\n- **Origin:** Savia, commit `{commit[:12]}` (MIT)\n\n"
            f"Load it with `python tools/capabilities.py load {ident}`.\n", "utf-8")
        tally[kind] += 1

        missing = set()
        for m in PATH.findall(text):
            c = canonical(m.lstrip("/@"))
            if "/" in c and c.split("/")[0] in cap and c not in files and c not in CONFIG and not re.search(r"N{3}|X\.md|YYYY|foo", c) \
                    and not c.startswith("projects/") and canonical(os.path.join(os.path.dirname(entry), m)) not in files:
                missing.add(c)
        if missing:
            broken[ident] = {c: ("not included in the base" if (origin / c).exists() else "does not exist in Savia") for c in sorted(missing)}

    write(ROOT / "shared/savia-report.json", {"commit": commit, "converted": dict(tally), "unresolved": broken})
    size = sum((POOL / f).stat().st_size for f in files) / 1e6
    print(f"Savia {commit[:12]}: {dict(tally)} = {sum(tally.values())}; base of {len(files)} files, {size:.1f} MB; "
          f"{len(broken)} with unresolved references")


if __name__ == "__main__":
    main()
