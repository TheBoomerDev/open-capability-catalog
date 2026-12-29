#!/usr/bin/env python3
"""Validate, pack, verify and index Capabilities. Never runs their content."""
import argparse, base64, functools, hashlib, json, re, stat, sys, zipfile
from pathlib import Path, PurePosixPath

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.serialization import load_pem_private_key, load_pem_public_key
from jsonschema import Draft202012Validator

sys.path.insert(0, str(Path(__file__).resolve().parent))
import amendments, discovery, evolve, graph, plugins, professions, signals, taxonomy
from closure import Pool

ROOT = Path(__file__).resolve().parent.parent
SCHEMA = json.loads((ROOT / "schemas/capability.schema.json").read_text("utf-8"))
VALIDATOR = Draft202012Validator(SCHEMA)
KINDS = {f"application/vnd.octp.capability+json;version={v}": f"octp/{v}" for v in ("0.1-draft", "0.2-draft")}
SOURCE, ENVELOPE, SHARED, REMOTE = "capability.json", "capability.ocp", "shared.json", "remote.json"
MAX_FILES, MAX_FILE, MAX_TOTAL = 1000, 10 * 2**20, 50 * 2**20


class Failure(Exception):
    pass


def require(condition, message):
    if not condition:
        raise Failure(message)


def read_json(data, name):
    try:
        return json.loads(data)
    except ValueError as e:
        raise Failure(f"{name}: invalid JSON ({e})")


def safe_path(path):
    p = PurePosixPath(path)
    return bool(p.parts) and not p.is_absolute() and ".." not in p.parts \
        and "\\" not in path and ":" not in path and "\0" not in path and str(p) == path


def check(decl, paths):
    """Schema, existing paths and closure of the declared needs."""
    errors = [f"{'/'.join(map(str, e.path)) or 'root'}: {e.message}"
               for e in VALIDATOR.iter_errors(decl)]
    require(not errors, "invalid declaration:\n  " + "\n  ".join(errors))
    cited = decl["semantics"] + decl["procedure"] + decl["judgment"] \
        + decl["evidence"]["resources"] + list(decl["entrypoints"].values())
    requirements = {r["id"] for r in decl["requirements"]}
    missing = [r for r in cited if r not in paths]
    for n in decl["needs"]:
        target = n["resolved_by"]
        is_req = target.startswith("requirement:")
        if (is_req and target[12:] not in requirements) or (not is_req and target not in paths):
            missing.append(f"{n['concept']} -> {target}")
    require(not missing, "unresolved references: " + "; ".join(missing))


TOOL, MAX_TOOL = ("tool.py", "tool.sh"), 32768


def check_tool(decl, resources):
    """A tool is one file that explains itself: a harness can take it, rehearse it and keep it. It is read here, never run."""
    if decl.get("kind") != "tool":
        require("tool" not in decl, "only the kind `tool` declares how to call a program")
        return
    require("tool" in decl, "a tool declares its usage and its sample")
    program = [f for f in TOOL if f in resources]
    require(len(program) == 1, f"a tool has one program: {' or '.join(TOOL)}")
    code = resources[program[0]]
    require(len(code) <= MAX_TOOL, "a tool fits in 32 KB")
    require(code.startswith((b"#!/usr/bin/env python3\n", b"#!/bin/sh\n")), "the first line names python3 or sh")
    require("expected.txt" in resources, "a tool carries the expected output of its sample")
    require(not decl["limits"]["effects"], "a tool of the catalogue only reads")


def tool_card(folder, decl):
    file = next(f for f in TOOL if (folder / f).is_file())
    sha = lambda f: hashlib.sha256((folder / f).read_bytes()).hexdigest()
    return {**decl["tool"], "file": file, "sha256": sha(file), "expected": sha("expected.txt")}


@functools.lru_cache(None)
def pool(name):
    require(name.isidentifier(), f"pool not allowed: {name}")
    m = read_json((ROOT / "shared" / f"{name}.json").read_bytes(), name)["files"]
    root = ROOT / "shared" / name
    actual = {p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file() or p.is_symlink()}
    require(actual == set(m), f"pool {name} does not match its manifest: {sorted(actual ^ set(m))[:5]}")
    f = Pool(root, m)
    bad = [r for r in m if hashlib.sha256(f.read(r)).hexdigest() != m[r]["sha256"]]
    require(not bad, f"wrong digests in {name}: {bad[:5]}")
    return f


@functools.lru_cache(None)
def external(name):
    require("/" not in name and ".." not in name, f"source not allowed: {name}")
    m = read_json((ROOT / "sources" / f"{name}.json").read_bytes(), name)
    bad = [r for r in m["files"] if not safe_path(r)]
    require(not bad, f"paths not allowed in {name}: {bad[:5]}")
    return m


def load_remote(folder, fetch):
    """The content lives in its own repository. Here the declaration is checked against the digest manifest."""
    require({p.name for p in folder.iterdir()} == {SOURCE, REMOTE}, f"{folder}: a remote Capability only holds {SOURCE} y {REMOTE}")
    decl, r = (read_json((folder / f).read_bytes(), f) for f in (SOURCE, REMOTE))
    m = external(r["source"])
    require(r["skill"] in m["skills"], f"{folder}: not in manifest {r['source']}")
    record = m["skills"][r["skill"]]
    without = [f for f in record["files"] if f not in m["files"]]
    require(not without and record["license"] in record["files"], f"{folder}: incomplete manifest {without[:5]}")
    check(decl, set(record["files"]))
    o = decl.get("origin", {})
    require((o.get("repository"), o.get("commit")) == (m["repository"], m["commit"]), f"{folder}: origin does not match the manifest")
    if not fetch:
        return decl, {}
    import capabilities
    base = capabilities.fetch(r["source"], r["skill"])
    return decl, {f: (base / f).read_bytes() for f in record["files"]}


def load_folder(folder, fetch=False):
    folder = Path(folder)
    require((folder / SOURCE).is_file(), f"{folder}: missing {SOURCE}")
    if (folder / REMOTE).is_file():
        return load_remote(folder, fetch)
    resources = {}
    for p in sorted(folder.rglob("*")):
        rel = p.relative_to(folder).as_posix()
        require(not p.is_symlink(), f"symbolic link not allowed: {rel}")
        if p.is_file() and rel != SOURCE and "__pycache__" not in p.parts:
            require(rel != ENVELOPE, f"{ENVELOPE} is generated by the tool")
            require(safe_path(rel), f"path not allowed: {rel}")
            resources[rel] = p.read_bytes()
    if SHARED in resources:
        c = read_json(resources.pop(SHARED), SHARED)
        f = pool(c["pool"])
        foreign = [e for e in c["entries"] if e not in f.files]
        require(not foreign, f"{folder}: entries missing from the pool: {foreign}")
        for r in f.closure(c["entries"]):
            require(safe_path(r) and r not in (ENVELOPE, SOURCE), f"path not allowed: {r}")
            resources.setdefault(r, f.read(r))
    for r in ("README.md", "LICENSE"):
        require(r in resources, f"{folder}: missing {r}")
    decl = read_json((folder / SOURCE).read_bytes(), SOURCE)
    require("inventory" not in decl, "inventory is generated when packing")
    check(decl, resources)
    check_tool(decl, resources)
    return decl, resources


def pae(kind, body):
    """DSSE v1 pre-authentication encoding."""
    t = kind.encode()
    return b"DSSEv1 %d %s %d %s" % (len(t), t, len(body), body)


def pack(folder, output, key=None):
    decl, resources = load_folder(folder, fetch=True)
    decl["inventory"] = [{"path": r, "size": len(d), "sha256": hashlib.sha256(d).hexdigest()}
                         for r, d in sorted(resources.items())]
    body = json.dumps(decl, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    kind = next(t for t, p in KINDS.items() if p == decl["profile"])
    signatures = []
    if key:
        private = load_pem_private_key(Path(key).read_bytes(), None)
        signatures = [{"sig": base64.b64encode(private.sign(pae(kind, body))).decode()}]
    envelope = json.dumps({"payloadType": kind, "payload": base64.b64encode(body).decode(),
                        "signatures": signatures}, indent=2).encode()
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    target = output / f"{decl['id']}-{decl['version']}.zip"
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
        for path, data in [(ENVELOPE, envelope), *sorted(resources.items())]:
            info = zipfile.ZipInfo(path, (1980, 1, 1, 0, 0, 0))  # fixed date: reproducible ZIP
            info.compress_type, info.external_attr = zipfile.ZIP_DEFLATED, 0o644 << 16
            z.writestr(info, data)
    return target


def read_bounded(z, info):
    with z.open(info) as f:
        data = f.read(MAX_FILE + 1)
    require(len(data) <= MAX_FILE, f"{info.filename}: over the size limit")
    return data


def verify(zip_path, public_key_file=None):
    """Read the ZIP without extracting it. Returns (declaration, signature_verified)."""
    try:
        with zipfile.ZipFile(zip_path) as z:
            infos = z.infolist()
            require(len(infos) <= MAX_FILES, "too many files")
            names = [i.filename for i in infos]
            require(len({n.casefold() for n in names}) == len(names), "duplicate entries")
            for i in infos:
                require(safe_path(i.filename), f"path not allowed: {i.filename}")
                require(not stat.S_ISLNK(i.external_attr >> 16), f"symbolic link: {i.filename}")
            require(sum(i.file_size for i in infos) <= MAX_TOTAL, "content too large")
            require(ENVELOPE in names, f"missing {ENVELOPE} at the root")
            data = {i.filename: read_bounded(z, i) for i in infos}
    except (zipfile.BadZipFile, RuntimeError, NotImplementedError) as e:
        raise Failure(f"unreadable ZIP: {e}")
    envelope = read_json(data.pop(ENVELOPE), ENVELOPE)
    try:
        kind, signatures = envelope["payloadType"], [base64.b64decode(f["sig"], validate=True) for f in envelope["signatures"]]
        body = base64.b64decode(envelope["payload"], validate=True)
    except (KeyError, TypeError, ValueError):
        raise Failure("malformed DSSE envelope")
    require(kind in KINDS, f"unknown payload type: {kind}")

    signed = False
    if public_key_file:
        public = load_pem_public_key(Path(public_key_file).read_bytes())
        for f in signatures:
            try:
                public.verify(f, pae(kind, body))
                signed = True
            except InvalidSignature:
                pass
        require(signed, "no signature matches the given key")

    decl = read_json(body, "declaration")
    check(decl, data)
    check_tool(decl, data)
    require(decl["profile"] == KINDS[kind], "the profile does not match the signed type")
    require("inventory" in decl, "missing inventory")
    inventory = {r["path"]: r for r in decl["inventory"]}
    require(len(inventory) == len(decl["inventory"]), "inventory with repeated paths")
    require(set(inventory) == set(data),
           f"inventory and content differ: {sorted(set(inventory) ^ set(data))}")
    for path, d in data.items():
        r = inventory[path]
        require(r["size"] == len(d) and r["sha256"] == hashlib.sha256(d).hexdigest(), f"{path}: digest mismatch")
    return decl, signed


STATE = {"active": "active", "withdrawn": "withdrawn"}
EVIDENCE = {"not_evaluated": "not evaluated", "partial": "partial", "evaluated": "evaluated"}


def build_index(root=ROOT):
    withdrawals = {}
    for r in read_json((root / "withdrawals.json").read_bytes(), "withdrawals.json"):
        require(all(r.get(k) for k in ("publisher", "id", "version", "issuer", "effective", "reason")),
               "incomplete withdrawal: publisher, id, version, issuer, effective and reason are required")
        withdrawals[r["publisher"], r["id"], r["version"]] = r
    entries, seen_all = [], set()
    for f in sorted((root / "capabilities").rglob(SOURCE)):
        d, _ = load_folder(f.parent)
        key = d["publisher"], d["id"], d["version"]
        require(key not in seen_all, f"repeated edition: {key}")
        require(f.parent.name == d["id"], f"folder {f.parent.name} must be called {d['id']}")
        seen_all.add(key)
        where = f.parent.relative_to(root / "capabilities").parts
        require(len(where) == 3 and where[1] in taxonomy.DOMAINS.get(where[0], {}).get("subdomains", {}),
                f"{'/'.join(where)}: must live in capabilities/<domain>/<subdomain>/<id>, with both in map/taxonomy.json")
        shared, remote = f.parent / SHARED, f.parent / REMOTE
        own = sorted(p.relative_to(f.parent).as_posix() for p in f.parent.rglob("*") if p.is_file() and p.name not in (SOURCE, SHARED) and "__pycache__" not in p.parts)
        output = d["family"]["outputs"][0]
        entries.append({
            **{k: d[k] for k in ("publisher", "id", "version", "name", "license")},
            "kind": d.get("kind", "skill"), "domain": where[0], "subdomain": where[1], "purpose": d["family"]["purpose"],
            **{k: d[k] for k in ("language", "locales") if k in d},
            **({"summary": output} if not output.startswith("Result described") else {}),
            "exclusions": d["family"]["exclusions"], "requirements": d["requirements"], "effects": d["limits"]["effects"],
            "tags": d.get("tags", []), "related": d.get("related", []), "evidence": d["evidence"]["status"],
            "routes": sorted(d["entrypoints"]), "entry": d["entrypoints"].get("operational") or d["entrypoints"]["cognitive"],
            **({"improves": d["improves"]} if d.get("improves") else {}),
            **({"determinism": d["determinism"]} if d.get("determinism") else {}),
            **({"tool": tool_card(f.parent, d)} if d.get("kind") == "tool" else {}),
            **({"remote": read_json(remote.read_bytes(), REMOTE)["source"]} if remote.is_file() else
               {"entries": read_json(shared.read_bytes(), SHARED)["entries"] if shared.is_file() else own}),
            **({"origin": d["origin"]} if "origin" in d else {}),
            "status": "withdrawn" if key in withdrawals else "active",
            "withdrawal": withdrawals.get(key), "path": f.parent.relative_to(root).as_posix()})
    ids = {e["id"] for e in entries}
    require(len(ids) == len(entries), "repeated identifiers")
    amend(root, {e["id"]: e for e in entries})
    dangling = {(e["id"], r) for e in entries for r in [*e["related"], *e.get("improves", [])] if r not in ids}
    require(not dangling, f"relations to Capabilities that do not exist: {sorted(dangling)[:5]}")
    orphans = set(withdrawals) - seen_all
    require(not orphans, f"withdrawals without an edition: {sorted(orphans)}")
    rows = ",\n".join(json.dumps(e, ensure_ascii=False, separators=(",", ":")) for e in entries)
    index = '{"profile":"octp/0.2-draft","capabilities":[\n' + rows + "\n]}\n"
    if root == ROOT:
        check_readme(entries, professions.professions())
        trades = professions.professions()
        for file, bad in (("serves", professions.mistakes(entries, trades)), ("said", professions.unsaid(trades))):
            require(not bad, f"map/{file}.json: " + "; ".join(bad[:5]))
    pages = render_catalogue(entries)
    return {"index.json": index, **pages, **render_map(root, entries), **(render_self() if root == ROOT else {})}


def amend(root, by_id):
    """Note in the index what this catalogue corrects in the texts of others, once checked against what their authors published."""
    found = sorted((root / amendments.FOLDER).glob("*.json"))  # what is refused in the text of others is refused here too
    for f in found:
        a, e = read_json(f.read_bytes(), f.name), by_id.get(f.stem)
        m = external(e["remote"]) if e and "remote" in e else {"files": {}, "skills": {f.stem: {"files": []}}}
        wrong = amendments.problems(f.stem, a, e, {p: m["files"][p]["sha256"] for p in m["skills"][f.stem]["files"]}, signals.SIGNALS)
        require(not wrong, f"amendments/{f.name}: " + "; ".join(wrong[:4]))
        e["amended"] = amendments.card(a)


def anchor(title):
    return "".join(c for c in title.lower() if c.isalnum() or c in "-_ ").replace(" ", "-")


def render_catalogue(entries):
    """CATALOG.md with the domains and one page per domain. GitHub does not render Markdown files over 512 KB."""
    cell = lambda s: s.replace("|", "\\|").replace("<", "&lt;").replace("\n", " ")
    short = lambda s: s if len(s) <= 220 else s[:219].rsplit(" ", 1)[0] + "…"
    note = "Generated by `tools/catalog.py index`. Do not edit by hand."
    top, output, placed = ["# Catalogue", "", note, "", "| Domain | Subdomains | Capabilities |", "|---|---|---:|"], {}, 0
    for d, info in taxonomy.DOMAINS.items():
        mine = [e for e in entries if e["domain"] == d]
        subs = [(s, title, [e for e in mine if e["subdomain"] == s]) for s, title in info["subdomains"].items()]
        subs = [x for x in subs if x[2]]
        top.append(f"| [{info['title']}](catalog/{d}.md) | {' · '.join(f'[{t}](catalog/{d}.md#{anchor(t)})' for _, t, _ in subs)} | {len(mine)} |")
        md = [f"# {info['title']}", "", f"{info['when']}. {note}", "", *[f"- [{t}](#{anchor(t)}): {len(es)}" for _, t, es in subs]]
        for _, title, es in subs:
            placed += len(es)
            md += ["", f"## {title}", "", "| Capability | Purpose | Origin | Licence |", "|---|---|---|---|"]
            for e in sorted(es, key=lambda e: (origin_rank(e), e["id"])):
                gone = " **(withdrawn)**" if e["status"] == "withdrawn" else f" [(corrected here)](../amendments/{e['id']}.json)" if "amended" in e else ""
                md.append(f"| [{e['id']}](../{e['path']}/){gone} | {cell(short(e['purpose']))} | {origin_label(e)} | {e['license']} |")
        output[f"catalog/{d}.md"] = "\n".join(md) + "\n"
    require(placed == len(entries), "a Capability is missing from the catalogue, or appears twice")
    by = {}
    for e in entries:
        by[origin_label(e)] = by.get(origin_label(e), 0) + 1
    top += ["", f"Total: {len(entries)}.", "", "| Origin | Capabilities |", "|---|---:|"]
    top += [f"| {k} | {v} |" for k, v in sorted(by.items(), key=lambda x: (x[0] != "This catalogue", x[0] != "Savia", x[0].lower()))]
    output["CATALOG.md"] = "\n".join(top) + "\n"
    output.update(render_professions(entries))
    output[".well-known/agent-skills/index.json"] = render_discovery(entries)
    return output


def check_readme(entries, profs):
    """The figures the README states have to be the figures of the catalogue, or the first page lies."""
    text = (ROOT / "README.md").read_text("utf-8")
    places = {(c["domain"], c["subdomain"]) for c in entries}
    want = {"Capabilities": len(entries), "domains": len({d for d, _ in places}),
            "subdomains": len(places), "professions": len(profs)}
    for what, n in want.items():
        found = {int(x.replace(",", "")) for x in re.findall(rf"([\d,]+)\s+{what}\b", text)}
        require(found, f"README says nothing about how many {what} there are")
        wrong = sorted(x for x in found if x != n)
        if wrong:
            require(False, f"README says {wrong[0]:,} {what} and there are {n:,}: update it")
    # Where they come from, and how many of those sources a clean copy can load without asking.
    number = lambda n: f"{n:,}"
    sources = {e["remote"] for e in entries if "remote" in e}
    approved = json.loads((ROOT / "sources/approved.json").read_text("utf-8"))["sources"]
    ready = [x for x in sources if approved.get(x.replace("+", "/")) == external(x)["commit"]]
    loads = sum("remote" not in e or (e["remote"] in ready and not signals.personal(e)) for e in entries)
    for said in (f"| This catalogue | {number(sum('remote' not in e and 'origin' not in e for e in entries))} |",
                 f"| {number(sum('origin' in e and 'remote' not in e for e in entries))} | Faithful conversion",
                 f"| {len(sources)} external repositories | {number(sum('remote' in e for e in entries))} |",
                 f"approved {len(ready)} of the {len(sources)} external sources",
                 f"{number(loads)} of the {number(len(entries))} Capabilities load"):
        require(said in text, f"README has to say “{said}”: update it")
    said, n = re.search(r"([\d,]+) external Capabilities carry an \[amendment\]", text), sum("amended" in e for e in entries)
    require(said and int(said[1].replace(",", "")) == n, f"README has to say “{number(n)} external Capabilities carry an [amendment]”: update it")
    said = {int(x.replace(",", "")) for x in re.findall(r"does not read ([\d,]+) descriptions", text)}
    if said and said != {len(entries)}:
        require(False, f"README says the agent does not read {sorted(said)[0]:,} descriptions and there are {len(entries):,}")


def render_discovery(entries):
    """The index any client reads to install from here. What is published is what was written here, nothing external."""
    index = discovery.build(entries, lambda path: (ROOT / path).read_bytes())
    bad = discovery.problems(index)
    require(not bad, "the discovery index would be refused by a client: " + "; ".join(bad[:5]))
    require(len(discovery.text(index).encode()) <= discovery.MAX_INDEX_BYTES,
            "the discovery index is over the size a client reads; publish archives per domain instead")
    return discovery.text(index)


def render_professions(entries):
    """Which Capabilities serve each trade, and the page a person reads to find their own."""
    profs = professions.professions()
    ids = {p["id"] for p in profs}
    require(len(ids) == len(profs), "two professions with the same identifier")
    names = {}
    for p in profs:
        for n in [p["name"], *p["aliases"]["en"], *p["aliases"]["es"]]:
            require(n.lower() not in names or names[n.lower()] == p["id"], f"`{n}` names two professions")
            names[n.lower()] = p["id"]
        require(p["jobs"], f"{p['id']} has no jobs")
        require(all(re.fullmatch(r"\d{4}", c) for c in p["isco"]), f"{p['id']}: ISCO-08 codes have four digits")
    approved = json.loads((ROOT / "sources/approved.json").read_text("utf-8"))["sources"]
    usable = lambda e: "remote" not in e or (not signals.personal(e) and approved.get(e["remote"].replace("+", "/")) == external(e["remote"])["commit"])
    order, caps, picked = professions.rank(entries, profs), {e["id"]: e for e in entries}, professions.chosen()
    scm = professions.text(order, profs)
    rows = []
    for p in profs:
        top = order.get(p["id"], [])[:3]
        rows.append(f"| {p['name']} | {', '.join(p['aliases']['es'][:2])} | {'; '.join(p['jobs'][:3])} | " + ", ".join(f"`{i}`" + ("" if usable(caps[i]) else " †") for _, i, *_ in top) + " |")
    jobs = [(p["name"], j, [i for i in best if i in caps]) for p in profs for j, best in zip(p["jobs"], picked[p["id"]])]
    empty = [f"{p}: {j}" for p, j, best in jobs if not best]
    held = sum(bool(best) and not any(usable(caps[i]) for i in best) for *_, best in jobs)
    page = ["# Capabilities by profession", "",
            f"{len(profs)} professions and {len(jobs):,} jobs. {len(jobs) - len(empty):,} of the jobs have at least one Capability that serves them, chosen by reading; "
            f"for {held} of those, all of them wait for a person to confirm their source. Here, the three that score highest for each profession. "
            "`python tools/capabilities.py profession <trade>` shows what serves each job, and takes the words a person uses for their work, in English or Spanish.",
            "", "Generated by `tools/catalog.py index` from `map/professions.json` and `map/serves.json`. The formula is in [docs/professions.md](../docs/professions.md). † The source is not approved: a person confirms it before it is loaded.", "",
            "| Profession | También | Jobs it asks for | Highest scoring |", "|---|---|---|---|", *rows, "",
            f"## Jobs that nobody covers yet ({len(empty)})", "", "Whoever knows one of these trades can [propose a method](../CONTRIBUTING.md).", "", *(f"- {x}" for x in empty)]
    return {"map/professions.scm": scm, "catalog/professions.md": "\n".join(page) + "\n"}


def origin_rank(e):
    return 2 if "remote" in e else 1 if "origin" in e else 0


def origin_label(e):
    return e["remote"].replace("+", "/") if "remote" in e else "Savia" if "origin" in e else "This catalogue"


def render_map(root, entries):
    """The `.scm` maps: what an agent reads to decide what to load. Entry points come from `map/routes.scm`."""
    routes = taxonomy.routes((root / "map/routes.scm").read_text("utf-8"))
    by_id = {e["id"]: e for e in entries}
    unknown = [i for i in routes if i not in by_id]
    require(not unknown, f"routes to Capabilities that do not exist: {unknown[:5]}")
    wrong = graph.problems(by_id, routes)
    require(not wrong, "; ".join(wrong[:5]))
    live = [e for e in entries if e["status"] == "active"]
    output, lines = {}, []
    for d, info in taxonomy.DOMAINS.items():
        mine = [e for e in live if e["domain"] == d]
        lines.append(f"{d} ({len(mine)}) — {info['when']}")
        md = []
        for s, title in info["subdomains"].items():
            es = [e for e in mine if e["subdomain"] == s]
            if not es:
                continue
            doors = [i for i in routes if by_id[i]["domain"] == d and by_id[i]["subdomain"] == s and by_id[i]["status"] == "active"]
            md += [f"## {d}/{s} ({len(es)}) — {title}", *[f"{i} — {taxonomy.brief(by_id[i]['purpose'])}" for i in doors]]
        body = "\n".join(md) + "\n"
        output[f"map/{d}.scm"] = f"# {info['title']}\n> {digest(body)} | {len(mine)} Capabilities | entry points only; `map {d}/<subdomain>` lists the rest\n\n{body}"
    body = "\n".join(lines) + "\n"
    output["map/INDEX.scm"] = f"# Capability map\n> {digest(body)} | {len(live)} Capabilities | next: map/<domain>.scm\n\n{body}"
    return output


def render_self():
    """The portrait of the catalogue, once checked against its code."""
    wrong = evolve.drift()
    require(not wrong, "map/self.json does not match the code: " + "; ".join(wrong[:5]))
    lines, diagram = evolve.portrait()
    promises = "\n".join(f"| {n} | {p['says']} | `{p['test']}` |" for n, o in evolve.ANATOMY["organs"].items() for p in o["promises"])
    note = "Generated by `tools/catalog.py index` from `map/self.json` and the code. Do not edit by hand."
    return {"map/SELF.scm": f"# What this catalogue is made of\n> {digest(lines)} | `self <organ>` expands one\n\n{lines}",
            "docs/self.md": f"# How the catalogue sees itself\n\n{note}\n\n```mermaid\n{diagram}\n```\n\nAn arrow means “uses”. It was read from the imports of the code: if one is missing here, the build fails.\n\n"
                            f"| Organ | Promise | Test that holds it |\n|---|---|---|\n{promises}\n"}


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()[:12]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    s = p.add_subparsers(dest="cmd", required=True)
    a = s.add_parser("validate", help="check a folder"); a.add_argument("folder")
    a = s.add_parser("pack", help="build the ZIP with capability.ocp"); a.add_argument("folder")
    a.add_argument("--key", help="Ed25519 private key in PEM"); a.add_argument("--output", default="dist")
    a = s.add_parser("verify", help="check a ZIP without extracting it"); a.add_argument("zip")
    a.add_argument("--public-key-file", help="publisher's Ed25519 key, obtained through another channel")
    a = s.add_parser("index", help="rebuild the catalogue")
    a.add_argument("--check", action="store_true", help="fail if it is out of date")
    s.add_parser("graph", help="typed graph as JSON lines: from, relation, to, basis")
    a = s.add_parser("plugin", help="write an Agent Plugin with the Capabilities written here")
    a.add_argument("where", nargs="?", help="a domain or domain/subdomain; everything of our own when left out")
    a.add_argument("--output", default="dist/plugins"); a.add_argument("--version", default="0.1.0")
    a.add_argument("--no-mcp", action="store_true", help="leave out mcp.json, which connects the whole catalogue")
    o = p.parse_args()
    try:
        if o.cmd == "validate":
            d, _ = load_folder(o.folder)
            print(f"Valid: {d['id']} {d['version']}")
        elif o.cmd == "pack":
            print(pack(o.folder, o.output, o.key), "(signed)" if o.key else "(UNSIGNED)")
        elif o.cmd == "verify":
            d, signed = verify(o.zip, o.public_key_file)
            print(f"Intact: {d['id']} {d['version']}. Signature:", "verified" if signed else "NOT checked")
        elif o.cmd == "plugin":
            caps = json.loads((ROOT / "index.json").read_text("utf-8"))["capabilities"]
            command = None if o.no_mcp else ("python3", str((ROOT / "tools/capabilities.py").resolve()), "mcp")
            try:
                folder, n = plugins.write(caps, ROOT, Path(o.output), o.where, o.version, command)
            except ValueError as e:
                raise Failure(str(e))
            print(f"{n} skills in {folder}")
            if command:
                print(f"mcp.json starts the catalogue at {command[1]}. On another machine, write it again there or use --no-mcp.")
        elif o.cmd == "graph":
            caps = {c["id"]: c for c in json.loads((ROOT / "index.json").read_text("utf-8"))["capabilities"]}
            for a, r, b in graph.edges(caps, taxonomy.routes((ROOT / "map/routes.scm").read_text("utf-8"))):
                print(json.dumps({"from": a, "relation": r, "to": b, "basis": graph.RELATIONS[r]["basis"]}, ensure_ascii=False))
        else:
            for name, text in build_index().items():
                f = ROOT / name
                if o.check:
                    require(f.is_file() and f.read_text("utf-8") == text, f"{name} is out of date: run index")
                else:
                    f.parent.mkdir(parents=True, exist_ok=True)
                    f.write_text(text, "utf-8")
            print("Catalogue up to date")
    except (Failure, OSError) as e:
        sys.exit(f"Error: {e}")


if __name__ == "__main__":
    main()
