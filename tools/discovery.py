#!/usr/bin/env python3
"""The discovery index: how this catalogue is published for any client, and how another publisher's is read.

`.well-known/agent-skills/index.json` is the one federation primitive the ecosystem agreed on. A client given a site
probes `/.well-known/agent-skills/index.json`, reads an entry's `url` and checks its `digest` before using the file.
Schema 0.2.0 is what the `skills` CLI reads today; 0.1.0 is its predecessor and is not written here.

The catalogue publishes what it wrote itself. External Capabilities stay in their own repository, under their author's
licence, and are not republished from here.
"""
import hashlib
import json
import re

SCHEMA = "https://schemas.agentskills.io/discovery/0.2.0/schema.json"
# Where a client reads the published files from. The repository is public, so its raw URL is the simplest base that
# needs no hosting of its own; a site serving the same tree can pass its own base.
RAW = "https://raw.githubusercontent.com/gonzalezpazmonica/open-capability-catalog/main"
MAX_INDEX_BYTES = 1024 * 1024  # a client reads no more than this, so the index stays a list of pointers
NAME = re.compile(r"^(?!-)(?!.*--)[a-z0-9-]{1,64}(?<!-)$")
DIGEST = re.compile(r"^sha256:[a-f0-9]{64}$")


def entry(cid, purpose, url, data):
    """One entry: the name a client installs it by, what it is for, where it is and what it must hash to."""
    return {"name": cid, "type": "skill-md", "description": " ".join(purpose.split())[:1024], "url": url,
            "digest": "sha256:" + hashlib.sha256(data).hexdigest()}


def build(caps, read, base=RAW):
    """The index of the Capabilities written here. `read(path)` gives the bytes of a file of this repository.

    Only what has a `SKILL.md` is published: a Capability of kind `tool` is a program, and a program travels as an
    archive, which this index does not yet write. Nothing external is republished.
    """
    skills = []
    for c in sorted(caps, key=lambda c: c["id"]):
        if c["status"] != "active" or c.get("remote") or c.get("origin") or c.get("entry") != "SKILL.md":
            continue
        path = f"{c['path']}/SKILL.md"
        skills.append(entry(c["id"], c["purpose"], f"{base}/{path}", read(path)))
    return {"$schema": SCHEMA, "skills": skills}


def problems(index, strict=True):
    """What a client would refuse, in its own terms. Used on what is written here and on what is read from elsewhere."""
    out = []
    if not isinstance(index, dict) or not isinstance(index.get("skills"), list):
        return ["not an index: it has no list of skills"]
    schema = index.get("$schema")
    if schema != SCHEMA:
        out.append(f"unknown schema {schema!r}" if schema is not None else
                   "no $schema: that is the legacy 0.1.0 index, which this catalogue does not read")
        if strict:
            return out
    seen = set()
    for n, s in enumerate(index["skills"]):
        where = f"entry {n}"
        if not isinstance(s, dict):
            out.append(f"{where}: not an object")
            continue
        name = s.get("name")
        where = f"`{name}`" if isinstance(name, str) else where
        if not isinstance(name, str) or not NAME.match(name):
            out.append(f"{where}: the name must be 1-64 characters of a-z, 0-9 and single hyphens, not at the ends")
        elif name in seen:
            out.append(f"{where}: repeated name")
        else:
            seen.add(name)
        if s.get("type") not in ("skill-md", "archive"):
            out.append(f"{where}: type must be skill-md or archive")
        d = s.get("description")
        if not isinstance(d, str) or not d.strip() or len(d) > 1024:
            out.append(f"{where}: the description must have between 1 and 1024 characters")
        if not isinstance(s.get("url"), str) or not s["url"].strip():
            out.append(f"{where}: no url")
        elif strict and not s["url"].startswith("https://"):
            out.append(f"{where}: the url must be https")
        if not isinstance(s.get("digest"), str) or not DIGEST.match(s["digest"] or ""):
            out.append(f"{where}: the digest must be sha256:<64 hexadecimal characters>")
    return out


def read(data):
    """(index, entries) of another publisher's index, or raises. The digest is checked when each file is downloaded."""
    if len(data) > MAX_INDEX_BYTES:
        raise ValueError(f"the index is over {MAX_INDEX_BYTES} bytes: a client would not read it whole")
    index = json.loads(data.decode("utf-8"))
    bad = problems(index)
    if bad:
        raise ValueError("; ".join(bad[:5]))
    return index, index["skills"]


def text(index):
    return json.dumps(index, indent=1, ensure_ascii=False) + "\n"
