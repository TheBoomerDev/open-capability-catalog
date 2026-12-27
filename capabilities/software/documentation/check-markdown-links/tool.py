#!/usr/bin/env python3
"""Broken relative links and anchors of Markdown files. No network. Exits with 1 if it finds any."""
import argparse
import os
import re
import subprocess
import sys
import unicodedata
from pathlib import Path
from urllib.parse import unquote

SKIP = {"node_modules", "vendor", "bin", "obj", "dist", "build", "target", "__pycache__", ".git", ".venv", "venv"}
LINK = re.compile(r"!?\[(?:[^\[\]]|\[[^\]]*\]\([^)]*\)|\[[^\]]*\])*\]\(\s*(<[^>]*>|[^()\s]+(?:\([^()\s]*\)[^()\s]*)*)(?:\s+[\"'(][^)]*)?\)")
DEFINED = re.compile(r"^ {0,3}\[[^\]^][^\]]*\]:\s*(<[^>]*>|\S+)")
HTML = re.compile(r"""<(?:a|img)\b[^>]*?\b(?:href|src)=["']([^"']+)["']""", re.I)


def files(top):
    """Files Git knows, or every visible one outside a repository. Sorted, so the answer is always the same."""
    top = Path(top)
    if top.is_file():
        return [top]
    try:
        out = subprocess.run(["git", "-C", str(top), "ls-files", "-z", "-co", "--exclude-standard"], capture_output=True, timeout=60)
        names = out.stdout.decode("utf-8", "replace").split("\0") if out.returncode == 0 else None
    except (OSError, subprocess.TimeoutExpired):
        names = None
    if names is None:
        names = []
        for base, dirs, inside in os.walk(top):
            dirs[:] = [d for d in dirs if not d.startswith(".") and d not in SKIP]
            names += [os.path.relpath(os.path.join(base, n), top) for n in inside]
    found = {n for n in names if n and not set(Path(n).parts[:-1]) & SKIP}
    return [top / n for n in sorted(found) if (top / n).is_file() and not (top / n).is_symlink()]


def text(path):
    """None if it is binary or very large."""
    try:
        if path.stat().st_size > 5_000_000:
            return None
        data = path.read_bytes()
    except OSError:
        return None
    return None if b"\0" in data[:8192] else data.decode("utf-8", "replace")


def rows(body):
    """Lines outside code blocks, with their number and without inline code."""
    fence = None
    for n, row in enumerate(body.split("\n"), 1):
        m = re.match(r"\s*(`{3,}|~{3,})", row)
        if m and (fence is None or (m[1][0] == fence[0] and len(m[1]) >= len(fence))):
            fence = m[1] if fence is None else None
        elif fence is None:
            yield n, row


def anchors(body):
    """The names GitHub gives to headings, and those written by hand."""
    seen, out = {}, set(re.findall(r"""<[^>]*\b(?:id|name)=["']([^"']+)["']""", body))
    before, last = "", 0
    for n, row in rows(body):
        m = re.match(r" {0,3}#{1,6}\s+(.*?)\s*#*\s*$", row)
        # The other way of writing a heading: a line underlined with = or -.
        if not m and re.match(r" {0,3}(=+|-+)\s*$", row) and last == n - 1 and before.strip() and not re.match(r"\s*([-*+>|]|\d+[.)])\s", before):
            m = re.match(r"\s*(.*?)\s*$", before)
        before, last = ("" if m else row), n
        if not m:
            continue
        title = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", m[1])
        title = re.sub(r"<[^>]*>|[`*]", "", title).lower()
        slug = "".join(c for c in title if c in "-_ " or unicodedata.category(c)[0] in "LN" or unicodedata.category(c) == "Mn").replace(" ", "-")
        n = seen.get(slug, 0)
        seen[slug] = n + 1
        out.add(f"{slug}-{n}" if n else slug)
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("path", nargs="?", default=".")
    p.add_argument("--limit", type=int, default=100, help="broken links to print")
    a = p.parse_args()
    if not Path(a.path).exists():
        p.error("that path does not exist")
    top = Path(a.path) if Path(a.path).is_dir() else Path(a.path).parent
    known, broken, links, pages = {}, [], 0, 0
    for f in files(a.path):
        if f.suffix.lower() not in (".md", ".mdx", ".markdown"):
            continue
        body = text(f)
        if body is None:
            continue
        pages += 1
        for n, row in rows(body):
            row = re.sub(r"(`+)(?!`).*?(?<!`)\1(?!`)", "", row[:20000])
            for raw in [*LINK.findall(row), *DEFINED.findall(row), *HTML.findall(row)]:
                target = unquote(raw.strip("<>"))
                if re.match(r"[a-z][a-z0-9+.-]*:|//", target, re.I) or "{{" in target:
                    continue
                links += 1
                path, _, anchor = target.partition("#")
                path = path.partition("?")[0]
                goal = f if not path else top / path.lstrip("/") if path.startswith("/") else f.parent / path
                if not goal.exists():
                    broken.append(f"{f.as_posix()}:{n}: {raw} does not exist")
                elif anchor and goal.suffix.lower() in (".md", ".mdx", ".markdown") and goal.is_file():
                    if goal not in known:
                        known[goal] = {x.lower() for x in anchors(text(goal) or "")}
                    if anchor.lower() not in known[goal]:
                        broken.append(f"{f.as_posix()}:{n}: {raw} has no such heading")
    print(f"{links} relative links in {pages} files, {len(broken)} broken")
    print(*broken[: a.limit], sep="\n", end="\n" if broken else "")
    if len(broken) > a.limit:
        print(f"{len(broken) - a.limit} more: use --limit")
    sys.exit(1 if broken else 0)


main()
