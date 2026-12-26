"""Typed graph of the catalogue. Built on demand from the index, the routes and `map/ontology.json`: nothing to keep in step."""
import json
import re

import taxonomy

ONTOLOGY = json.loads((taxonomy.MAP / "ontology.json").read_text("utf-8"))
RELATIONS = ONTOLOGY["relations"]
IDENTIFIER = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)+")


def edges(caps, routes):
    """(from, relation, to). Capabilities by identifier; the other nodes carry their type: `need:…`, `source:…`"""
    for d, info in taxonomy.DOMAINS.items():
        for s in info["subdomains"]:
            yield f"subdomain:{d}/{s}", "part-of", f"domain:{d}"
    for i, c in caps.items():
        yield i, "in", f"subdomain:{c['domain']}/{c['subdomain']}"
        for signal in routes.get(i, []):
            yield i, "answers", f"need:{signal}"
        for x in c.get("improves", []):
            yield i, "gathers", x
        # “Designing a harness of your own: use design-agent-harness” names the alternative.
        other = {x for e in c["exclusions"] for x in IDENTIFIER.findall(e) if x in caps and x != i}
        for x in sorted(other):
            yield i, "instead", x
        for x in c["related"]:
            if x not in other:
                yield i, "related", x
        for r in c["requirements"]:
            yield i, "needs", f"requirement:{r['id']}"
        if "origin" in c:
            yield i, "from", f"source:{c['origin']['repository'].split('github.com/')[-1]}"


def kind(node):
    head = node.split(":", 1)[0]
    return head if ":" in node and head in ONTOLOGY["types"] else "capability"


def problems(caps, routes):
    """What breaks the ontology. Empty if all is well."""
    out, gathers = [], {}
    for a, r, b in edges(caps, routes):
        rule = RELATIONS.get(r)
        if not rule or (kind(a), kind(b)) != (rule["from"], rule["to"]):
            out.append(f"{a} {r} {b}: not allowed by the ontology")
        elif kind(b) == "capability" and b not in caps:
            out.append(f"{a} {r} {b}: does not exist")
        elif a == b:
            out.append(f"{a} {r} itself")
        elif rule.get("acyclic"):
            gathers.setdefault(a, []).append(b)

    def loops(node, path):
        return node in path or any(loops(x, path | {node}) for x in gathers.get(node, []))
    return out + [f"{a} gathers itself through others" for a in gathers if loops(a, frozenset())]


def neighbours(caps, routes):
    out = {}
    for a, r, b in edges(caps, routes):
        out.setdefault(a, []).append((r, b))
        out.setdefault(b, []).append((RELATIONS[r]["inverse"], a))
    return out


def walk(near, start, depth, relations=None):
    """Breadth-first: [(level, from, relation, to)], each node once."""
    seen, level, out = {start}, [start], []
    for n in range(1, depth + 1):
        following = []
        for a in level:
            for r, b in near.get(a, []):
                if b not in seen and (not relations or r in relations):
                    seen.add(b)
                    following.append(b)
                    out.append((n, a, r, b))
        level = following
    return out
