#!/usr/bin/env python3
"""Finds in a folder of documentation the sections that speak of something, and prints only the one that is asked for."""
import argparse
import collections
import math
import os
import re
import sys
import unicodedata
from html.parser import HTMLParser
from pathlib import Path

MARKDOWN, HTML = (".md", ".markdown", ".mdx"), (".html", ".htm")
COMMON = set("a an and are as at be by can do does for from how i in is it of on or that the this to vs what when which why with "
             "al como con cual cuando de del el en es esta hacer la las lo los mi o para por que se si sin su un una y".split())


class Section:
    def __init__(self, level, title, anchor=""):
        self.level, self.title, self.anchor, self.text, self.trail = level, title, anchor, "", []


def markdown(text):
    """The sections of a Markdown page. What looks like a heading inside a block of code is not one."""
    out, body, fence = [Section(0, "")], [], None
    lines = re.sub(r"\A---\n.*?\n---\n", "", text, count=1, flags=re.S).split("\n")
    for n, line in enumerate(lines):
        mark = re.match(r"\s{0,3}(`{3,}|~{3,})", line)
        if mark:
            fence = mark[1] if not fence else None if line.strip().startswith(fence) else fence
        head = None if fence else re.match(r"\s{0,3}(#{1,6})\s+(.*?)\s*#*\s*$", line)
        under = not fence and re.fullmatch(r"(={3,}|-{3,})\s*", line) and body and body[-1].strip() and (len(body) < 2 or not body[-2].strip())
        if head or (under and not re.match(r"\s*([-*+>|]|\d+\.)", body[-1])):
            title = head[2] if head else body.pop().strip()
            out[-1].text, body = "\n".join(body), []
            out.append(Section(len(head[1]) if head else 1 if line[0] == "=" else 2, re.sub(r"\[([^\]]*)\]\([^)]*\)|[`*]", r"\1", title)))
        else:
            body.append(line)
    out[-1].text = "\n".join(body)
    return out


class Page(HTMLParser):
    """The sections of a web page as plain text: code in blocks, tables by rows, and without its menus."""
    ASIDE = {"title", "script", "style", "nav", "footer", "aside", "button", "svg", "template", "noscript"}
    BLOCK = {"p", "div", "section", "article", "figure", "figcaption", "details", "summary", "blockquote", "dl", "dt", "dd", "ul", "ol", "header", "br"}

    def __init__(self):
        super().__init__()
        self.sections, self.parts, self.head, self.away, self.pre = [Section(0, "")], [], None, 0, 0

    def close_text(self):
        self.sections[-1].text = "".join(self.parts)
        self.parts = []

    def handle_starttag(self, tag, attrs):
        if tag in self.ASIDE:
            self.away += 1
        elif self.away:
            return
        elif re.fullmatch("h[1-6]", tag):
            self.close_text()
            self.head = Section(int(tag[1]), "", dict(attrs).get("id") or "")
        elif tag == "pre":
            self.pre += 1
            self.parts.append("\n```\n")
        elif tag == "li":
            self.parts.append("\n- ")
        elif tag in ("table", "tr", "td", "th"):
            self.parts.append({"table": "\n\n", "tr": "\n|"}.get(tag, " "))
        elif tag == "code" and not self.pre and not self.head:
            self.parts.append("`")
        elif tag in self.BLOCK:
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in self.ASIDE:
            self.away = max(0, self.away - 1)
        elif self.away:
            return
        elif self.head and re.fullmatch("h[1-6]", tag):
            self.head.title = " ".join(self.head.title.split())
            self.sections.append(self.head)
            self.head = None
        elif tag == "pre" and self.pre:
            self.pre -= 1
            self.parts.append("\n```\n")
        elif tag in ("td", "th"):
            self.parts.append(" |")
        elif tag == "code" and not self.pre and not self.head:
            self.parts.append("`")
        elif tag in self.BLOCK:
            self.parts.append("\n")

    def handle_data(self, data):
        if self.away:
            return
        if self.head:
            self.head.title += data
        else:
            self.parts.append(data if self.pre else re.sub(r"\s+", " ", data))


def web(text):
    page = Page()
    page.feed(text)
    page.close()
    page.close_text()
    return page.sections


def sections(path):
    """The sections of a page, each with its anchor and the titles above it."""
    text = path.read_text("utf-8", errors="replace").replace("\r\n", "\n")
    out, above, used = (markdown if path.suffix.lower() in MARKDOWN else web)(text), [], collections.Counter()
    for s in out:
        for wrong, right in ((r"[ \t]+\n", "\n"), (r"(```)\n+(?=\S)", r"\1\n"), (r"(\n- )\s+", r"\1"), (r"\n{3,}", "\n\n")):
            s.text = re.sub(wrong, right, s.text)
        s.text = s.text.strip("\n")
        above = [x for x in above if x.level < s.level]
        s.trail = [x.title for x in above if x.title]
        above.append(s)
        slug = s.anchor or re.sub(r"[^\w\- ]", "", s.title.lower()).strip().replace(" ", "-") or "top"
        s.anchor = f"{slug}-{used[slug]}" if used[slug] else slug
        used[slug] += 1
    return [s for s in out if s.title or s.text.strip()]


def plain(text):
    return "".join(c for c in unicodedata.normalize("NFKD", text.lower()) if not unicodedata.combining(c))


def stem(word):
    """The same for singular and plural, in English and in Spanish."""
    if len(word) > 4 and word.endswith("es"):
        return word[:-2]
    if len(word) > 3 and word.endswith("s") and not word.endswith("ss"):
        return word[:-1]
    return word[:-1] if len(word) > 4 and word.endswith("e") else word


def words(text):
    """Its words, and also the pieces of the names in code: CompletableFuture is found by “future”."""
    text = unicodedata.normalize("NFKD", text)
    whole = re.findall(r"[a-z0-9]+", plain(text))
    pieces = [p for name in re.findall(r"[a-z0-9]+(?:[A-Z][a-z0-9]+)+|(?:[A-Z][a-z0-9]+){2,}", text) for p in re.findall(r"[A-Z]?[a-z0-9]+", name)]
    return [stem(w) for w in whole + [p.lower() for p in pieces]]


def pages(folder):
    for base, dirs, names in os.walk(folder):
        dirs[:] = sorted(d for d in dirs if not d.startswith(".") and d != "node_modules")
        for name in sorted(names):
            if name.lower().endswith(MARKDOWN + HTML):
                yield Path(base, name)


def search(folder, asked):
    """[(score, path, section, words it lacks)], best first: BM25 over sections, where a heading counts more than its text."""
    asked = re.findall(r"[a-z0-9]+", plain(asked))
    terms = {stem(w): w for w in asked if w not in COMMON} or {stem(w): w for w in asked}
    found, many = [], collections.Counter()
    for path in pages(folder):
        raw = plain(path.read_text("utf-8", errors="replace"))
        if not any(t in raw for t in terms):
            continue
        for s in sections(path):
            body, title, above = words(s.text), words(s.title), words(" ".join(s.trail))
            count = {t: body.count(t) + 4 * title.count(t) + 2 * above.count(t) for t in terms}
            many.update(t for t in terms if count[t])
            found.append((path, s, count, len(body) + 1))
    mean = sum(x[3] for x in found) / len(found) if found else 1
    out = []
    for path, s, count, size in found:
        has = [t for t in terms if count[t]]
        if has:
            weight = sum(math.log(1 + (len(found) - many[t] + .5) / (many[t] + .5)) * count[t] * 2.2 / (count[t] + 1.2 * (.5 + .5 * size / mean)) for t in has)
            out.append((weight * (len(has) / len(terms)) ** 2, path, s, [w for t, w in terms.items() if not count[t]]))
    return sorted(out, key=lambda x: (-x[0], str(x[1]), x[2].anchor)), terms


def excerpt(s, terms, size=110):
    lines = [" ".join(x.split()) for x in s.text.split("\n") if len(x.split()) > 3]
    line = max(lines, key=lambda x: len(set(words(x)) & set(terms)), default="")
    return line if len(line) <= size else line[:size].rsplit(" ", 1)[0] + "…"


def read(folder, where, limit):
    name, _, anchor = where.partition("#")
    path = (folder / name).resolve()
    if folder.resolve() not in path.parents or not path.is_file():
        sys.exit(f"error: {name} is not a page of {folder}")
    all_ = sections(path)
    def same(x):
        return re.sub("-+", "-", x)
    start = next((n for n, s in enumerate(all_) if same(s.anchor) == same(anchor)), None) if anchor else 0
    if start is None:
        sys.exit(f"error: that page has no section {anchor}. It has: " + ", ".join(s.anchor for s in all_))
    first, page = all_[start], next((s for s in all_ if s.level == 1), all_[0])
    end = next((n for n in range(start + 1, len(all_)) if anchor and all_[n].level <= first.level), len(all_))
    if first is not page and anchor:
        # What the page says of itself, such as the version it was checked against, goes with any of its sections.
        print(f"[{page.title}] {' · '.join(x.strip() for x in page.text.split(chr(10)) if x.strip())[:400]}\n")
    text = "\n\n".join((f"{'#' * max(1, s.level)} {s.title}\n\n" if s.title else "") + s.text for s in all_[start:end]).strip()
    shown = text if not limit or len(text) <= limit else text[:limit].rsplit("\n", 1)[0]
    print(shown + ("\n```" if shown.count("```") % 2 else ""))
    if limit and len(text) > limit:
        parts = [s.anchor for s in all_[start + 1:end]]
        print(f"\n[cut at {limit} of {len(text)} characters: --limit 0 prints it whole" + (f", or read one of its parts: {', '.join(parts)}" if parts else "") + "]")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path, help="folder with the documentation, in Markdown or HTML")
    p.add_argument("words", nargs="*", help="what is looked for; without words it lists the pages")
    p.add_argument("--read", metavar="PAGE#SECTION", help="print that section, with the ones inside it")
    p.add_argument("--top", type=int, default=5, help="how many sections to list (5)")
    p.add_argument("--limit", type=int, default=6000, help="most characters of a section to print, 0 for all (6000)")
    a = p.parse_args()
    if not a.folder.is_dir():
        sys.exit(f"error: {a.folder} is not a folder")
    if a.read:
        return read(a.folder, a.read, a.limit)
    if not a.words:
        n = 0
        for path in pages(a.folder):
            all_, n = sections(path), n + 1
            print(f"{path.relative_to(a.folder).as_posix()}  {next((s.title for s in all_ if s.title), '')} ({len(all_)} sections)")
        print(f"{n} pages")
        return None
    found, terms = search(a.folder, " ".join(a.words))
    for _, path, s, lacks in found[:a.top]:
        print(f"{path.relative_to(a.folder).as_posix()}#{s.anchor}\n    {' › '.join([*s.trail, s.title or '(start of the page)'])}"
              + (f"  [without: {', '.join(lacks)}]" if lacks else ""))
        line = excerpt(s, terms)
        if line:
            print(f"    {line}")
    print(f"{min(a.top, len(found))} of {len(found)} sections. To read one: --read PAGE#SECTION" if found else "No section speaks of that. Try other words, or list the pages without any.")
    return None


if __name__ == "__main__":
    main()
