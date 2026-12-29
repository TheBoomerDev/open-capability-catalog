#!/usr/bin/env python3
"""What a new version of a page, or of a site, changes for search engines: from what breaks it to what is only different.

BEFORE and AFTER are two saved pages, or two folders whose pages have the same names. It reads the HTML as it was saved:
if the page is built in the browser, save it already built.
"""
import argparse
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

LEVELS = ("critical", "warning", "note")


def fail(text):
    sys.exit(f"error: {text}")


class Page(HTMLParser):
    def __init__(self, text):
        super().__init__(convert_charrefs=True)
        self.title, self.meta, self.canonical, self.languages, self.lang = None, {}, [], {}, ""
        self.h1, self.data, self.broken, self.links, self.words, self.images = [], set(), 0, 0, 0, 0
        self._in, self._text = "", []
        self.feed(text)
        self.close()

    def handle_starttag(self, tag, attrs):
        a = {k: (v or "").strip() for k, v in attrs}
        rel = a.get("rel", "").lower().split()
        if tag == "html":
            self.lang = a.get("lang", "").lower()
        elif tag == "meta" and (name := (a.get("name") or a.get("property", "")).lower()):
            self.meta.setdefault(name, a.get("content", ""))
        elif tag == "link" and "canonical" in rel:
            self.canonical.append(a.get("href", ""))
        elif tag == "link" and "alternate" in rel and a.get("hreflang"):
            self.languages[a["hreflang"].lower()] = a.get("href", "")
        elif tag == "a" and re.match(r"(?!(?:mailto|tel|javascript|data):|#)", a.get("href", "#"), re.I):
            self.links += 1
        elif tag == "img" and "alt" not in a:
            self.images += 1
        if tag in ("title", "h1", "style", "script"):
            self._in = "data" if tag == "script" and a.get("type", "").lower() == "application/ld+json" else tag
            self._text = []

    def handle_endtag(self, tag):
        if tag not in ("title", "h1", "style", "script") or not self._in:
            return
        text = " ".join("".join(self._text).split())
        if self._in == "title" and self.title is None:
            self.title = text
        elif self._in == "h1":
            self.h1.append(text)
            self.words += len(text.split())
        elif self._in == "data":
            try:
                self.types(json.loads("".join(self._text)))
            except ValueError:
                self.broken += 1
        self._in = ""

    def handle_data(self, data):
        if self._in:
            self._text.append(data)
        else:
            self.words += len(data.split())

    def types(self, value):
        if isinstance(value, dict):
            kinds = value.get("@type", [])
            self.data.update(str(k) for k in (kinds if isinstance(kinds, list) else [kinds]))
            value = list(value.values())
        if isinstance(value, list):
            for v in value:
                self.types(v)

    def robots(self):
        said = ",".join(self.meta.get(k, "") for k in ("robots", "googlebot")).lower()
        return {x.strip() for x in said.split(",") if x.strip()}


def address(url):
    u = urlsplit(url)
    return u.scheme.lower(), (u.hostname or ""), u.path.rstrip("/") or "/", u.query


def compare(a, b, few):
    """(level, what happens) for each difference that a search engine would see."""
    gone = lambda name, one, two, level: [(level, f"{name} disappears (it was “{one}”)")] if one and not two else []
    changed = lambda name, one, two, level: [(level, f"{name} changes: “{one}” → “{two}”")] if one and two and one != two else []
    stop, before = b.robots() & {"noindex", "none"}, a.robots() & {"noindex", "none"}
    if stop and not before:
        yield "critical", "it asks not to be indexed (noindex)"
    if before and not stop:
        yield "warning", "it no longer asks not to be indexed: check that this is meant"
    if b.robots() & {"nofollow", "none"} and not a.robots() & {"nofollow", "none"}:
        yield "warning", "it asks not to follow its links (nofollow)"
    one, two = (a.canonical or [""])[0], (b.canonical or [""])[0]
    if len({*b.canonical}) > 1:
        yield "critical", f"it has {len({*b.canonical})} canonical addresses that disagree"
    elif one and not two:
        yield "critical", f"the canonical address disappears (it was {one})"
    elif one and two and address(one) != address(two):
        yield "warning" if address(one)[1:] == address(two)[1:] else "critical", f"the canonical address changes: {one} → {two}"
    elif two and not one:
        yield "note", f"it now has a canonical address: {two}"
    yield from gone("the title", a.title, b.title, "critical")
    yield from changed("the title", a.title, b.title, "note")
    for name, key in (("the description", "description"), ("the image for sharing", "og:image"), ("the setting for phones", "viewport")):
        yield from gone(name, a.meta.get(key), b.meta.get(key), "warning")
        yield from changed(name, a.meta.get(key), b.meta.get(key), "note")
    yield from gone("the main heading", " / ".join(a.h1), " / ".join(b.h1), "warning")
    yield from changed("the main heading", " / ".join(a.h1), " / ".join(b.h1), "note")
    if a.lang != b.lang:
        yield "warning", f"the declared language changes: “{a.lang}” → “{b.lang}”"
    if lost := sorted(a.languages.keys() - b.languages.keys()):
        yield "warning", f"it no longer names its versions in {', '.join(lost)} (hreflang)"
    if moved := sorted(k for k in a.languages.keys() & b.languages.keys() if address(a.languages[k]) != address(b.languages[k])):
        yield "warning", f"its versions in {', '.join(moved)} have another address (hreflang)"
    if b.broken > a.broken:
        yield "critical", "its structured data is no longer valid JSON"
    if lost := sorted(a.data - b.data):
        yield "warning", f"it loses structured data: {', '.join(lost)}"
    if new := sorted(b.data - a.data):
        yield "note", f"it gains structured data: {', '.join(new)}"
    for name, x, y in (("links", a.links, b.links), ("words of text", a.words, b.words)):
        if x >= 10 and y < x * (1 - few):
            yield "warning", f"it has far fewer {name}: {x} → {y}"
    if b.images > a.images:
        yield "note", f"{b.images - a.images} more images without alternative text"


def rules(text):
    """What robots.txt forbids to everybody."""
    out, mine, group = set(), False, False
    for row in text.splitlines():
        key, _, value = (x.strip() for x in row.split("#")[0].partition(":"))
        if key.lower() == "user-agent":
            mine = (group and mine) or value == "*"
            group = True
        elif key:
            group = False
            if mine and key.lower() == "disallow" and value:
                out.add(value)
    return out


def site(a, b):
    """What is compared once for the whole site."""
    text = lambda folder, name: (folder / name).read_text("utf-8", "replace") if (folder / name).is_file() else None
    one, two = text(a, "robots.txt"), text(b, "robots.txt")
    if two is not None:
        for rule in sorted(rules(two) - rules(one or "")):
            yield "critical" if rule in ("/", "/*") else "warning", "robots.txt", f"it now forbids {rule} to every search engine"
    one, two = text(a, "sitemap.xml"), text(b, "sitemap.xml")
    if one is not None:
        lost = sorted({*re.findall(r"<loc>\s*(.*?)\s*</loc>", one, re.S)} - {*re.findall(r"<loc>\s*(.*?)\s*</loc>", two or "", re.S)})
        if lost:
            yield "warning", "sitemap.xml", f"{len(lost)} addresses are no longer in it, such as {lost[0]}"


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("before", type=Path)
    p.add_argument("after", type=Path)
    p.add_argument("--drop", type=float, default=30, help="a fall of links or of text over this percentage is a warning (default: 30)")
    p.add_argument("--json", action="store_true")
    p.add_argument("--strict", action="store_true", help="exit code 1 if anything is critical")
    a = p.parse_args()
    for x in (a.before, a.after):
        if not x.exists():
            fail(f"{x} does not exist")
    if a.before.is_dir() != a.after.is_dir():
        fail("compare two pages or two folders")
    found = []
    if a.before.is_dir():
        pages = lambda top: {f.relative_to(top).as_posix(): f for f in sorted(top.rglob("*")) if f.suffix.lower() in (".html", ".htm") and f.is_file()}
        one, two = pages(a.before), pages(a.after)
        if not one:
            fail(f"there are no .html pages in {a.before}")
        found += [("critical", name, "the page is not in the new version") for name in one if name not in two]
        found += site(a.before, a.after)
        pairs, new = [(name, one[name], two[name]) for name in one if name in two], len(two.keys() - one.keys())
    else:
        pairs, new = [(a.after.name, a.before, a.after)], 0
    for name, x, y in pairs:
        found += [(level, name, what) for level, what in compare(Page(x.read_text("utf-8", "replace")), Page(y.read_text("utf-8", "replace")), a.drop / 100)]
    found.sort(key=lambda x: (LEVELS.index(x[0]), x[1]))
    if a.json:
        print(json.dumps([{"level": x, "page": y, "what": z} for x, y, z in found], ensure_ascii=False, indent=1))
    else:
        same = sum(name not in {y for _, y, _ in found} for name, _, _ in pairs)
        print(f"{len(pairs)} pages compared: " + ", ".join(f"{sum(x == level for x, _, _ in found)} {level}" for level in LEVELS) + f"; {same} without differences" + (f"; {new} new" if new else ""))
        for level, name, what in found:
            print(f"{level}  {name}: {what}")
    sys.exit(1 if a.strict and any(x == "critical" for x, _, _ in found) else 0)


main()
