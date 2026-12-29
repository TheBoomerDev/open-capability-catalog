"""The skills of the catalogue as MCP serves skills (extension `io.modelcontextprotocol/skills`).

A client that knows the extension shows them among its own, asks the person before loading each version and checks every
file against the digest announced here. Two rules follow from that:

- Only what works whole from its own folder is served. A Savia method needs its workspace, a program is run and not
  followed, and some skills use files of their neighbours: those are loaded with `load_capability`, which prepares what
  they need. The error says so.
- Few are listed. A client keeps in context the name and description of each one it is shown, so the list holds what
  `evolve` left active in this project and nothing else. The rest are served as well to whoever asks for their address.
"""
import base64, contextlib, mimetypes, os, re
from urllib.parse import quote, unquote

import capabilities as c
import evolve
import frontmatter

EXTENSION = "io.modelcontextprotocol/skills"
SCHEME = "skill://"
NAME = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")
FILES, BYTES = 512, 16 * 2**20  # what any client has to accept in one skill
LEGAL = re.compile(r"(^|/)(LICEN[SC]E|COPYING|NOTICE|README|THIRD[_-]PARTY)[^/]*$", re.I)


def files(cap):
    """Folder of the skill and its files: {path inside: (digest, size)}. Nothing is downloaded to know it."""
    if cap["status"] != "active":
        raise c.Failure(f"{cap['id']} is withdrawn: {cap['withdrawal']['reason']}")
    if os.path.basename(cap["entry"]) != "SKILL.md" or cap["kind"] != "skill":
        raise c.Failure(f"{cap['id']} is not a skill: use load_capability")
    if not cap.get("remote"):
        if cap.get("origin"):
            raise c.Failure(f"{cap['id']} needs the Savia workspace: use load_capability, which prepares it")
        folder = c.ROOT / cap["path"]
        return folder, {f: (c.digest(folder / f), (folder / f).stat().st_size) for f in cap["entries"]}
    if not c.usable(cap):
        c.fetch(cap["remote"], cap["id"])  # says who confirms the source, and how
    m, top = c.manifest(cap["remote"]), os.path.dirname(cap["entry"])
    every = m["skills"][cap["id"]]["files"]
    inside = {os.path.relpath(f, top or "."): (m["files"][f]["sha256"], m["files"][f]["size"]) for f in every if not top or f.startswith(top + "/")}
    outside = [f for f in every if top and not f.startswith(top + "/") and not LEGAL.search(f)]
    if outside:
        raise c.Failure(f"{cap['id']} uses files outside its folder, such as {outside[0]}: use load_capability, which brings them")
    return c.EXTERNAL / cap["remote"] / m["commit"] / top, inside


def entry(cap, network=True):
    """What a client is told of a skill before it reads it, and the folder it is served from."""
    folder, found = files(cap)
    if len(found) > FILES or sum(size for _, size in found.values()) > BYTES:
        raise c.Failure(f"{cap['id']} is larger than what clients have to accept: use load_capability")
    if cap.get("remote"):
        if network:
            c.fetch(cap["remote"], cap["id"])
        elif not all((folder / f).is_file() and c.digest(folder / f) == digest for f, (digest, _) in found.items()):
            raise c.Failure(f"{cap['id']} has not been downloaded yet")
    try:
        head = frontmatter.read((folder / "SKILL.md").read_bytes().decode("utf-8"))
    except ValueError as e:
        raise c.Failure(f"the header of {cap['id']} cannot be read ({e}): use load_capability") from None
    name, purpose = head.get("name"), head.get("description")
    if not (isinstance(name, str) and len(name) <= 64 and NAME.fullmatch(name) and isinstance(purpose, str) and 0 < len(purpose) <= 1024):
        raise c.Failure(f"the name or the description of {cap['id']} is not a valid one for a skill: use load_capability")
    # The identifier of the catalogue goes first and does not change; the last part has to be the name its author gave it.
    root = SCHEME + (cap["id"] if name == cap["id"] else f"{cap['id']}/{name}")
    return folder, {"uri": f"{root}/SKILL.md", "frontmatter": head,
                    "resources": [{"uri": f"{root}/{quote(f)}", "digest": f"sha256:{digest}", "size": size} for f, (digest, size) in sorted(found.items())]}


def at(uri):
    """The skill that an address belongs to."""
    ident = uri[len(SCHEME):].split("/")[0] if isinstance(uri, str) and uri.startswith(SCHEME) else ""
    cap = c.index().get(unquote(ident))
    if not cap:
        raise c.Failure(f"no skill is served at {uri}")
    return cap


def get(uri):
    _, skill = entry(at(uri))
    if unquote(uri) != unquote(skill["uri"]):
        raise c.Failure(f"no skill is served at {uri}; the one with that identifier is at {skill['uri']}")
    return skill


def listed():
    """The active ones of this project that are already on this machine: connecting never waits for the network."""
    out = []
    for a in evolve.current(evolve.root_of())["active"]:
        with contextlib.suppress(c.Failure, OSError, KeyError):
            out.append(entry(c.index()[a["id"]], network=False)[1])
    return out


def described(skill):
    """The same, for a client that only knows resources."""
    head = skill["frontmatter"]
    return {"uri": skill["uri"], "name": head["name"], "description": head["description"], "mimeType": "text/markdown"}


def read(uri):
    """One file of a skill, byte for byte."""
    cap = at(uri)
    folder, skill = entry(cap)
    root = skill["uri"][:-len("SKILL.md")]
    known = {unquote(r["uri"]): unquote(r["uri"][len(root):]) for r in skill["resources"]}
    if unquote(uri) not in known:
        raise c.Failure(f"{cap['id']} has no such file: {uri}")
    path = known[unquote(uri)]
    data = (folder / path).read_bytes()
    if path == "SKILL.md":
        evolve.loaded(cap["id"])
    kind = "text/markdown" if path.endswith(".md") else mimetypes.guess_type(path)[0]
    try:
        return {"uri": uri, "mimeType": kind or "text/plain", "text": data.decode("utf-8")}
    except UnicodeDecodeError:
        return {"uri": uri, "mimeType": kind or "application/octet-stream", "blob": base64.b64encode(data).decode("ascii")}
