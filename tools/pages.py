"""Builds the site: the catalogue for whoever has no terminal.

    python tools/pages.py --out site && python -m http.server -d site

`web/` holds what is written by hand (page, style, code, Spanish texts) and this adds the data. The search of the page is
the one of the client, carried to JavaScript in `web/search.js`: its weights, word lists and rules are exported from here,
so that they are written once, and a test compares the results of both.

Nothing external is copied: of each skill from another repository the site has what the index says, and the browser takes
the text from its author's repository, at the pinned commit, and checks its digest.
"""
import argparse, array, functools, gzip, hashlib, json, os, re, shutil, subprocess
from datetime import date
from pathlib import Path

import capabilities as c
import amendments
import intent
import licences
import professions
import semantic
import signals
import taxonomy

WEB = c.ROOT / "web"
REPOSITORY = "gonzalezpazmonica/open-capability-catalog"
TAKE, COPY, TERMINAL, WAITS = range(4)  # with all its files; only its text; needs a terminal; nobody has approved its source
LEGAL = re.compile(r"(^|/)(LICEN[SC]E|COPYING|NOTICE|README|THIRD[_-]PARTY)[^/]*$", re.I)
GENERIC = ("Requests outside the declared purpose. The original sets no exclusions in its description.",
           "Follows third-party instructions: it may create or change files, run commands and use the network with the permissions of the harness.")
PER_JOB = 2  # shown of those that cannot be taken from the page
# How the names inside a job are written: map/professions.json has them all in lower case.
PROPER = """SBAR DICOM AI IA ICD-10 CIE-10 FHIR ISO IEC NIS2 SCORM CEFR RNA-seq CRISPR PCR FITS NetCDF CAD Bluetooth Wi-Fi HAZOP 8D BIM IFC CNC G-code 3D
HACCP APPCC GIS SIG OKR VAT IVA HS Incoterms Unity Godot Blender Android iOS Swift React Kubernetes Azure AWS Google Linux Windows Postgres SQL MCP Playwright Sigma
SIEM SCADA OT ICS PLC Solidity CRM API REST SEO A/B CV HVAC Hacienda LLM ERP""".split()
NAMES = {**{x.lower(): x for x in PROPER}, "ros2": "ROS 2", "google cloud": "Google Cloud", "active directory": "Active Directory", "código g": "código G", "ci cd": "CI/CD", "ab test": "A/B test", "six sigma": "Six Sigma", "seis sigma": "seis sigma"}
NAME = re.compile(r"(?<![\w/-])(" + "|".join(sorted(map(re.escape, NAMES), key=len, reverse=True)) + r")(?![\w/-])")
manifest, approved = functools.lru_cache(None)(c.manifest), functools.lru_cache(None)(c.approved)  # read once for each source


def proper(text):
    return NAME.sub(lambda m: NAMES[m[1]], text)


def how(cap):
    """What somebody without a terminal can do with it."""
    if not cap.get("remote"):
        return TERMINAL if cap.get("origin") or cap["kind"] != "skill" else TAKE
    # Only what the catalogue approves for everybody: this page cannot know what one person confirmed on their machine.
    if licences.restricted(cap["license"]) or manifest(cap["remote"])["commit"] != approved().get(cap["remote"]):
        return WAITS
    return COPY if any(not inside(cap, f) and not LEGAL.search(f) for f in manifest(cap["remote"])["skills"][cap["id"]]["files"]) else TAKE


def inside(cap, path):
    top = os.path.dirname(cap["entry"])
    return not top or path.startswith(top + "/")


def catalogue(caps, state):
    """What the page shows of each one."""
    sources, terms = [], []
    place = lambda items, x: items.index(x) if x in items else items.append(x) or len(items) - 1
    domains = list(taxonomy.DOMAINS)
    rows = []
    for x in caps:
        subs = list(taxonomy.DOMAINS[x["domain"]]["subdomains"])
        origin = [x["origin"]["repository"].split("github.com/")[1], x["origin"]["commit"]] if x.get("remote") else None
        rows.append([x["id"], x["name"], x["purpose"], domains.index(x["domain"]), subs.index(x["subdomain"]), state[x["id"]],
                     place(sources, origin) if origin else -1, place(terms, x["license"]), x["kind"]])
    return {"sources": sources, "licences": terms, "caps": rows, "corrected": [n for n, x in enumerate(caps) if x.get("amended")],
            "unread": [n for n, x in enumerate(caps) if signals.UNPINNED in x.get("effects", ())]}


def home(caps, state, at):
    """What the first screen needs: the fields and the trades, with what serves each of their jobs. If none can be taken
    from here, the ones there are, so that the page can say why."""
    best, held, ready = professions.chosen(), {}, lambda i: state[i] in (TAKE, COPY)
    for x in caps:
        if state[x["id"]] in (TAKE, COPY):
            held.setdefault(x["domain"], {}).setdefault(x["subdomain"], []).append(at[x["id"]])
    trades = [[p["id"], p["name"], p["sector"], p["aliases"]["en"] + p["aliases"]["es"],
               [[proper(job), [at[i] for i in list(filter(ready, serves)) or serves[:PER_JOB]]] for job, serves in zip(p["jobs"], best[p["id"]])]]
              for p in professions.professions()]
    return {"domains": [[d, v["title"], v["when"], [[s, t, len(held.get(d, {}).get(s, []))] for s, t in v["subdomains"].items()]] for d, v in taxonomy.DOMAINS.items()],
            "trades": trades, "all": len(caps), "take": sum(s in (TAKE, COPY) for s in state.values())}


def engine(caps, at):
    """What only the search needs. Everything that decides an order comes from the code of the client."""
    routes, signs = c._cache["routes"], []
    reserved = {}
    for i, (name, words) in c.reserved().items():
        if words and words not in signs:
            signs.append(words)
        reserved[at[i]] = [name, signs.index(words) if words else None]
    source = lambda patterns: [x.pattern for x in patterns]
    return {"stop": sorted(c.STOPWORDS), "syn": c.SYN, "route": c.ROUTE, "signal": c.SIGNAL, "purpose": c.PURPOSE, "words": c.WORDS, "silent": c.SILENT,
            "weak": c.WEAK, "door": c.DOOR, "job": [c.JOB, c.CROWD, c.LEVEL], "urgent": [c.URGENT, [n for n, x in enumerate(caps) if c.urgent(x)]], "tied": c.TIED, "said": c.SAID, "idle": source(intent.IDLE), "bans": source(intent.BANS), "quote": intent.QUOTE.pattern,
            "wording": intent.WORDING.pattern, "apart": intent.APART.pattern, "longest": semantic.LONGEST,
            "glossary": glossary(), "others": sorted(intent.OTHERS), "english": sorted(intent.ENGLISH),
            "extra": {n: [" ".join(x.get("tags", [])), x.get("summary", ""), [[v["name"], v["purpose"]] for v in x.get("locales", {}).values()]]
                      for n, x in enumerate(caps) if x.get("tags") or x.get("summary") or x.get("locales")},
            "routes": {at[i]: said for i, said in routes.items() if i in at}, "asked": [[*texts, [at[i] for i in serve]] for texts, serve in c._cache["jobs"]], "gathers": {at[x["id"]]: [at[i] for i in x["improves"] if i in at] for x in caps if x.get("improves")},
            "built": [n for n, x in enumerate(caps) if x.get("sources")], "off": [n for n, x in enumerate(caps) if x["status"] != "active"],
            "signs": signs, "reserved": reserved}


def glossary():
    c.glossed("agua")
    return c._cache["glossary"]


def meanings(caps):
    """The vectors in the order of the catalogue: for each one, its purposes and then its needs. `counts` says how many.
    Behind them, those of each job, which several may serve."""
    vectors, counts, body = semantic.Vectors(semantic.Encoder()), [], bytearray()

    def put(texts):
        for text in texts:
            v, _, discount = vectors.of(text)
            body.extend(round(discount * 10000).to_bytes(2, "little", signed=True) + array.array("b", v).tobytes())

    for x in caps:
        purposes = [semantic.purpose_text(x), *semantic.local_texts(x)]
        needs = c._cache["routes"].get(x["id"], [])
        counts += [len(purposes), len(needs)]
        put((*purposes, *needs))
    for texts, _ in c._cache["jobs"]:
        put(texts)
    return counts, bytes(body)


def files(caps, state):
    """For each source, the files of the skills that can be taken, with the digest that the browser checks."""
    out = {}
    for x in caps:
        if state[x["id"]] not in (TAKE, COPY):
            continue
        if x.get("remote"):
            m = manifest(x["remote"])
            rows = [[f, m["files"][f]["size"], m["files"][f]["sha256"]] for f in m["skills"][x["id"]]["files"]]
        else:
            folder = c.ROOT / x["path"]
            rows = [[f"{x['path']}/{f}", (folder / f).stat().st_size, c.digest(folder / f)] for f in x["entries"]]
        entry = x["entry"] if x.get("remote") else f"{x['path']}/{x['entry']}"
        out.setdefault(x.get("remote", "own"), {})[x["id"]] = [entry, sorted(rows)]
    return out


def corrected(caps):
    """What this catalogue corrects in the texts of others, for the browser to do it too: it checks that the result is the same."""
    return {x["id"]: {"changes": a["changes"], "is": {f: d["is"] for f, d in a["seal"]["files"].items()}}
            for x in caps if x.get("amended") for a in [amendments.read(x["id"])]}


def details(caps):
    """Limits and needs, by domain. What every external skill says is said once, by the page."""
    out = {}
    for x in caps:
        said = [[t for t in x.get("exclusions", []) if t not in GENERIC], [r["description"] for r in x.get("requirements", [])],
                [t for t in x.get("effects", []) if t not in GENERIC and t != signals.UNPINNED]]  # that one goes beside the buttons
        if any(said):
            out.setdefault(x["domain"], {})[x["id"]] = said
    return out


def build(out, commit):
    out = Path(out)
    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(WEB, out, ignore=shutil.ignore_patterns("es.json", "*.md"))
    caps = list(c.index().values())
    state, at = {x["id"]: how(x) for x in caps}, {x["id"]: n for n, x in enumerate(caps)}

    def save(name, data, packed=False):
        p = out / "data" / name
        p.parent.mkdir(parents=True, exist_ok=True)
        data = data if isinstance(data, bytes) else json.dumps(data, ensure_ascii=False, separators=(",", ":")).encode()
        p.write_bytes(gzip.compress(data, 9, mtime=0) if packed else data)

    counts, vectors = meanings(caps)
    save("home.json", {"repository": REPOSITORY, "commit": commit, "date": date.today().isoformat(), **home(caps, state, at)})
    save("catalog.json", catalogue(caps, state))
    save("engine.json", {**engine(caps, at), "counts": counts})
    save("encoder.json", (semantic.FOLDER / "encoder.json").read_bytes())
    save("encoder.gz", (semantic.FOLDER / "encoder.bin").read_bytes(), packed=True)
    save("pieces.gz", (semantic.FOLDER / "pieces.tsv").read_bytes(), packed=True)
    save("meanings.gz", vectors, packed=True)
    es = json.loads((WEB / "es.json").read_text("utf-8"))
    said = professions.said()
    save("es.json", {"domains": es["domains"], "sectors": es["sectors"], "trades": {i: {"name": name, "jobs": [proper(x["es"][0]) for x in said[i]]} for i, name in es["trades"].items()},
                     "caps": {n: [x["locales"]["es"]["name"], x["locales"]["es"]["purpose"]] for n, x in enumerate(caps) if "es" in x.get("locales", {})}})
    save("corrected.json", corrected(caps))
    for source, rows in files(caps, state).items():
        save(f"files/{source}.json", rows)
    for domain, rows in details(caps).items():
        save(f"details/{domain}.json", rows)
    # A page kept by a browser asks for the files it was made with, not for the ones of a later edition.
    edition = hashlib.sha256(b"".join(p.read_bytes() for p in sorted(out.rglob("*")) if p.is_file() and p.suffix in (".js", ".css", ".json", ".gz"))).hexdigest()[:10]
    for p in (out / "index.html", out / "app.js", out / "worker.js"):
        p.write_text(p.read_text("utf-8").replace("EDITION", edition), "utf-8")
    return {"capabilities": len(caps), "to take": sum(s == TAKE for s in state.values()), "only their text": sum(s == COPY for s in state.values()),
            "MB": round(sum(p.stat().st_size for p in out.rglob("*") if p.is_file()) / 2**20, 1)}


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--out", default="site")
    p.add_argument("--commit", help="the one the texts written here are taken from; the current one if not given")
    o = p.parse_args()
    commit = o.commit or subprocess.run(["git", "-C", str(c.ROOT), "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
    print(json.dumps(build(o.out, commit)))


if __name__ == "__main__":
    c.evolution()  # leaves the client at hand for the modules that need it
    main()
