#!/usr/bin/env python3
"""Writes an Agent Plugin: the packaging a client installs, built from what this catalogue wrote itself.

Agent Plugins 1.1.0 is a directory with `plugin.json` at its root, skills under `skills/<name>/SKILL.md` and, where
there are tools to connect, `mcp.json`. Codex, ChatGPT, Cursor, GitHub Copilot, Kiro and VS Code read that layout, so
a domain of this catalogue can travel as a plugin without the catalogue becoming one.

Only what was written here is packaged. An external Capability stays in its repository under its author's licence;
what travels for those is the catalogue itself, through the MCP server in `mcp.json`.
"""
import json
import re
import shutil

SCHEMA = "https://agent-plugins.org/schemas/1.1.0/plugin.schema.json"
NAME = re.compile(r"^(?!.*--)(?!.*\.\.)[a-z0-9][a-z0-9.-]{0,62}[a-z0-9]$")
HOME = "https://github.com/gonzalezpazmonica/open-capability-catalog"
# What is not a skill's own content: the catalogue's declaration and the pointer it uses to share Savia's files.
INTERNAL = ("capability.json", "shared.json", "remote.json")


def manifest(name, description, version, keywords=()):
    """The closed manifest. Only the fields the specification allows travel; anything else would be ignored."""
    if not NAME.match(name):
        raise ValueError(f"`{name}` is not a plugin name: 1-64 characters of a-z, 0-9, - and ., ending in a letter or digit")
    return {"$schema": SCHEMA, "name": name, "displayName": "Open Capability Catalog", "version": version,
            "description": description, "author": {"name": "Open Capability Catalog", "url": HOME},
            "homepage": HOME, "repository": HOME, "license": "MIT", "keywords": sorted(keywords)[:12]}


def servers(command):
    """`mcp.json`: the catalogue itself, so a plugin also reaches what it does not package."""
    return {"$schema": "https://agent-plugins.org/schemas/1.1.0/mcp.schema.json",
            "mcpServers": {"open-capability-catalog": {"type": "stdio", "command": command[0], "args": list(command[1:])}}}


def mine(caps, where=None):
    """The Capabilities written here, optionally of one domain or one `domain/subdomain`."""
    out = []
    for c in sorted(caps, key=lambda c: c["id"]):
        if c["status"] != "active" or c.get("remote") or c.get("origin") or c.get("entry") != "SKILL.md":
            continue
        place = f"{c['domain']}/{c['subdomain']}"
        if where and place != where and c["domain"] != where:
            continue
        out.append(c)
    return out


def write(caps, root, out, where=None, version="0.1.0", command=None):
    """Writes the plugin and returns (folder, how many skills). `root` is this repository; `out` the folder to fill."""
    chosen = mine(caps, where)
    if not chosen:
        there = [c for c in caps if c["status"] == "active" and where in (None, c["domain"], f"{c['domain']}/{c['subdomain']}")]
        if not there:
            raise ValueError(f"there is no `{where}`; `capabilities.py map` lists the domains" if where else "nothing to package")
        tools = sum(c["kind"] == "tool" for c in there)
        raise ValueError(f"`{where}` has {len(there)} Capabilities and none can travel in a plugin: {tools} are tools, which are programs and not a "
                         f"SKILL.md, and {len(there) - tools} belong to other authors and stay in their repositories. They are reached by connecting the catalogue")
    slug = (where or "all").replace("/", ".")
    name = f"open-capability-catalog.{slug}"
    subject = f"the {where} domain of" if where else "every Capability written in"
    one = len(chosen) == 1
    description = (f"{len(chosen)} portable skill{'' if one else 's'} from {subject} the Open Capability Catalog, "
                   f"{'with' if one else 'each with'} its limits, its exclusions and the state of its evidence declared.")
    folder = out / slug
    if folder.exists():
        shutil.rmtree(folder)
    (folder / "skills").mkdir(parents=True)
    keywords = {c["domain"] for c in chosen} | {c["subdomain"] for c in chosen}
    (folder / "plugin.json").write_text(json.dumps(manifest(name, description, version, keywords), indent=1) + "\n", "utf-8")
    if command:
        (folder / "mcp.json").write_text(json.dumps(servers(command), indent=1) + "\n", "utf-8")
    (folder / "LICENSE").write_text((root / "LICENSE").read_text("utf-8"), "utf-8")
    lines = ["# " + description, "", "Installed with any client that reads Agent Plugins 1.1.0. The catalogue it comes "
             f"from, with the other {len(mine(caps)) - len(chosen)} skills written there and thousands more from other "
             f"repositories, is at {HOME}.", "", "| Skill | What it is for |", "|---|---|"]
    for c in chosen:
        source = root / c["path"]
        target = folder / "skills" / c["id"]
        target.mkdir()
        for f in sorted(source.iterdir()):
            if f.is_file() and f.name not in INTERNAL:
                shutil.copy2(f, target / f.name)
            elif f.is_dir():
                shutil.copytree(f, target / f.name)
        lines.append(f"| `{c['id']}` | {c['purpose'][:160].replace('|', '-')} |")
    (folder / "README.md").write_text("\n".join(lines) + "\n", "utf-8")
    return folder, len(chosen)
