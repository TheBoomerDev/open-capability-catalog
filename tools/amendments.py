#!/usr/bin/env python3
"""What this catalogue corrects in a text of others, without touching it where it lives.

An external skill is brought byte for byte from the commit its author published, and sometimes what it says is wrong. An
amendment, `amendments/<identifier>.json`, says which passage, what should be read instead, why, and the source where
anybody can check it. It is applied on the machine of whoever loads the skill, once the text has been brought and its
digest checked. Each place is marked, and the reasons open the text, so that nobody takes for the author's what is not.

It is sealed to the text it corrects: if the author changes it, the build stops until somebody looks again.

  python tools/amendments.py seal ID...     # check that each passage is there once, and seal the result
  python tools/amendments.py check [ID...]  # the same, writing nothing. It needs the network
  python tools/amendments.py show ID        # what changes, line by line
  python tools/amendments.py letter ID      # what its author could be told. It is not sent
"""
import argparse, datetime, difflib, hashlib, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FOLDER = "amendments"
HEADER = re.compile(r"\A\ufeff?---\s*\n.*?\n---\s*\n", re.S)
TITLE = re.compile(r"\s*# [^\n]*\n")
KEYS = {"find", "put", "why", "es", "source", "checked", "by", "file", "label"}
NAME = re.compile(r"[^\W\d_](?:[^\W\d_]|[ .'’-]){1,59}")  # whoever signs, as they want to be called: no address and no account
READABLE = (".md", ".txt")  # a program is not corrected from here: whoever runs it has to see one text


class Wrong(ValueError):
    pass


def read(ident, root=ROOT):
    return json.loads((root / FOLDER / f"{ident}.json").read_text("utf-8"))


def digest(data):
    return hashlib.sha256(data).hexdigest()


def numbered(a, entry, path=None):
    """[(number, change)] of one file, or of all."""
    return [(n, x) for n, x in enumerate(a["changes"], 1) if path in (None, x.get("file", entry))]


def mark(n, change):
    return f"[{'amended' if 'find' in change else 'note'} {n}]"


def reasons(a, entry, path):
    """A line for each change. The file that is read first tells them all; any other, its own."""
    return [f"> - {mark(n, x)}{'' if x.get('file', entry) == path else ' In `' + x['file'] + '`.'} {x['why']} Source: {x['source']} Checked on {x['checked']}{' by ' + x['by'] if x.get('by') else ''}."
            for n, x in numbered(a, entry, None if path == entry else path)]


def opening(a, entry, path, original):
    changed = any("find" in x for _, x in numbered(a, entry, None if path == entry else path))
    said = ("**Corrected by this catalogue.** Follow the text as it is here. What is marked was not written by its author, who has not reviewed it." if changed else
            "**Note of this catalogue.** The text below is as its author wrote it.")
    return "\n".join([f"> {said} Original: {original}", ">", *reasons(a, entry, path)])


def correct(a, entry, path, text, original):
    """The text of a file with every correction in its place, marked, and the reasons after its title."""
    head = HEADER.match(text)
    head = head[0] if head else ""
    body, cuts = text[len(head):], []
    for n, x in numbered(a, entry, path):
        if "find" not in x:
            continue
        at = body.find(x["find"])
        if at < 0 or body.find(x["find"], at + 1) >= 0:
            raise Wrong(f"correction {n}: its passage {'is not in the text' if at < 0 else 'appears more than once'}")
        put = x["put"].replace("[*]", mark(n, x)) if "[*]" in x["put"] else f"{x['put']} {mark(n, x)}".lstrip()
        cuts.append((at, at + len(x["find"]), put))
    cuts.sort()
    if any(after[0] < before[1] for before, after in zip(cuts, cuts[1:])):
        raise Wrong("two corrections touch the same passage")
    out, last = [], 0
    for start, end, put in cuts:
        out += [body[last:start], put]
        last = end
    body = "".join(out) + body[last:]
    title = TITLE.match(body)
    cut = title.end() if title else 0
    return f"{head}{body[:cut]}\n{opening(a, entry, path, original)}\n\n{body[cut:]}"


def said_in(a, entry, text):
    """The reasons of the marks that a piece of the text shows."""
    lines = reasons(a, entry, entry)
    return [line for (n, x), line in zip(numbered(a, entry), lines) if mark(n, x) in text]


def card(a):
    """What the index says of it, so that nobody has to open it to know that it is there."""
    label = next((x["label"] for x in a["changes"] if x.get("label")), None)
    return {"changes": sum("find" in x for x in a["changes"]), "notes": sum("find" not in x for x in a["changes"]),
            **({"label": label} if label else {}), "digest": edition(a)}


def edition(a):
    return digest(json.dumps(a, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode())[:12]


def content(a):
    return digest(json.dumps(a["changes"], ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode())


def touched(a, entry):
    return sorted({entry} | {x.get("file", entry) for x in a["changes"]})


def problems(ident, a, cap, files, forbidden=(), today=None):
    """Why it cannot be used, for the build. `files` is {path: digest} of what its author published; `cap`, its entry in the index."""
    if a.get("id") != ident or set(a) - {"id", "changes", "seal"} or not a.get("changes"):
        return ["it needs `id`, the one of its file, and `changes`, and nothing else but its `seal`"]
    if not cap or not cap.get("remote"):
        return ["it is not a Capability from another repository: what is written here is corrected in its place"]
    out, today = [], (today or datetime.datetime.now(datetime.timezone.utc).date() + datetime.timedelta(1)).isoformat()
    closed = "LicenseRef-" in cap["license"] or re.search(r"-ND\b", cap["license"])
    for n, x in enumerate(a["changes"], 1):
        said = [x.get(k, "") for k in ("why", "es", "put", "label", "by")]
        if set(x) - KEYS or ("find" in x) != ("put" in x) or x.get("find") == "" or x.get("find") == x.get("put") and "find" in x:
            out.append(f"{n}: it is `find` and `put`, or neither for a note, with {', '.join(sorted(KEYS - {'find', 'put'}))}")
        if not 20 <= len(x.get("why", "")) <= 700 or any("\n" in t for t in said[:2]):
            out.append(f"{n}: `why` is one line that says what was wrong")
        if not re.fullmatch(r"https://\S+", x.get("source", "")):
            out.append(f"{n}: `source` is the address where anybody can check it")
        if not re.fullmatch(r"\d{4}-\d\d-\d\d", x.get("checked", "")) or x["checked"] > today:
            out.append(f"{n}: `checked` is the day somebody looked at that source")
        if "by" in x and not NAME.fullmatch(x["by"]):
            out.append(f"{n}: `by` is the name of whoever asked to sign it, and nothing else")
        if len(x.get("label", "")) > 40:
            out.append(f"{n}: `label` goes beside the name in a search: a few words")
        if closed and "find" in x:
            out.append(f"{n}: {cap['license']} does not let others change the text: say it in a note")
        path = x.get("file", cap["entry"])
        if path not in files or not path.lower().endswith(READABLE):
            out.append(f"{n}: {path} is not a text of this skill")
        for name, pattern in dict(forbidden).items():
            if any(pattern.search(t) for t in said):
                out.append(f"{n}: {name}")
    held = a.get("seal", {})
    if not out and (held.get("changes") != content(a) or sorted(held.get("files", {})) != touched(a, cap["entry"])):
        out.append("it was edited after being sealed, or never was: run `tools/amendments.py seal`")
    if not out:
        out += [f"its author has changed {f}: read it again and run `tools/amendments.py seal`" for f, x in held["files"].items() if x["was"] != files[f]]
    if not out and held.get("commit") != cap["origin"]["commit"]:
        out.append("its source is at another commit: run `tools/amendments.py seal`")
    return out


def seal(a, entry, commit, bring, where):
    """What ties an amendment to the text it corrects and to the result. `bring` gives the bytes of a file and `where`, its address."""
    files = {}
    for path in touched(a, entry):
        was = bring(path)
        now = correct(a, entry, path, was.decode("utf-8"), where(path)).encode("utf-8")
        files[path] = {"was": digest(was), "is": digest(now), "size": len(now)}
    return {"commit": commit, "changes": content(a), "files": files}


def write(a, root=ROOT):
    (root / FOLDER / f"{a['id']}.json").write_text(json.dumps({k: a[k] for k in ("id", "changes", "seal")}, ensure_ascii=False, indent=1) + "\n", "utf-8")


# --- Writing them -------------------------------------------------------------------------------

def original(c, cap, path):
    """The text as its author published it. It is read to be corrected, not followed: no permission is needed."""
    m = c.manifest(cap["remote"])
    d = m["files"][path]
    data = c.download(f"{c.ORIGIN}/{m['repository'].split('github.com/', 1)[1]}/{m['commit']}/{c.urllib.parse.quote(path)}", d["size"])
    if digest(data) != d["sha256"]:
        raise Wrong(f"{path} does not match the catalogue digest")
    return data


def sealed(c, cap, a):
    """The seal it should have, with the text as it is in its repository."""
    return seal(a, cap["entry"], c.manifest(cap["remote"])["commit"], lambda path: original(c, cap, path), lambda path: c.address(cap, path))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("do", choices=("seal", "check", "show", "letter"))
    p.add_argument("ids", nargs="*", metavar="ID")
    o = p.parse_args()
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import capabilities as c
    names = o.ids or sorted(f.stem for f in (ROOT / FOLDER).glob("*.json"))
    if o.do != "check" and not o.ids:
        p.error("which one?")
    bad = 0
    for ident in names:
        cap, a = c.index().get(ident), read(ident)
        try:
            if not cap or not cap.get("remote"):
                raise Wrong("it is not a Capability from another repository")
            due = sealed(c, cap, a)
            if o.do == "seal":
                write({"id": ident, "changes": a["changes"], "seal": due})
                print(f"{ident}: sealed, {len(a['changes'])} changes")
            elif o.do == "check":
                if a.get("seal") != due:
                    raise Wrong("its seal does not hold")
            else:
                for path in touched(a, cap["entry"]):
                    was = original(c, cap, path).decode("utf-8")
                    if o.do == "show":
                        now = correct(a, cap["entry"], path, was, c.address(cap, path))
                        print("\n".join(difflib.unified_diff(was.splitlines(), now.splitlines(), path, f"{path}, amended", lineterm="", n=1)))
                    for n, x in numbered(a, cap["entry"], path) if o.do == "letter" else ():
                        line = was[:was.index(x["find"])].count("\n") + 1 if "find" in x else 1
                        print(f"- {c.address(cap, path)}#L{line}\n  {x['why']}\n  {x['source']}" + (f"\n  Instead: {x['put'].replace('[*]', '').strip()}" if x.get("put") else ""))
        except (Wrong, c.Failure) as e:
            bad += 1
            print(f"{ident}: {e}", file=sys.stderr)
    if o.do == "check":
        print(f"{len(names) - bad} of {len(names)} amendments hold")
    sys.exit(bool(bad))


if __name__ == "__main__":
    main()
