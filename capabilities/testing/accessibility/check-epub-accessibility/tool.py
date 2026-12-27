#!/usr/bin/env python3
"""Opens an e-book (EPUB) and says, apart, what is broken in the file, what hinders reading it and what a person has to decide."""
import argparse
import html.entities
import posixpath
import re
import sys
import urllib.parse
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

X, OPF, DC, EPUB = "{http://www.w3.org/1999/xhtml}", "{http://www.idpf.org/2007/opf}", "{http://purl.org/dc/elements/1.1/}", "{http://www.idpf.org/2007/ops}"
MIME = "application/epub+zip"
MAX = 200 * 2 ** 20


class Book:
    def __init__(self, path):
        path = Path(path)
        self.zip = None if path.is_dir() else zipfile.ZipFile(path)
        if self.zip:
            self.names = [i.filename for i in self.zip.infolist() if not i.is_dir()]
            if sum(i.file_size for i in self.zip.infolist()) > MAX:
                raise ValueError("it takes more than 200 MB unpacked")
        else:
            self.names, self.root = sorted(p.relative_to(path).as_posix() for p in path.rglob("*") if p.is_file()), path

    def read(self, name):
        return self.zip.read(name) if self.zip else (self.root / name).read_bytes()

    def tree(self, name):
        raw = self.read(name)
        if re.search(rb"<!ENTITY", raw[:20000], re.I):
            raise ValueError("it declares entities of its own")
        old = re.search(rb"<!DOCTYPE[^>]*XHTML 1", raw[:2000], re.I)
        if old:  # EPUB 2 takes the names of HTML entities from its DTD, which is not downloaded
            raw = re.sub(rb"&([A-Za-z][A-Za-z0-9]*);", lambda m: b"&#%d;" % html.entities.name2codepoint[m[1].decode()]
                         if m[1].decode() in html.entities.name2codepoint and m[1] not in (b"amp", b"lt", b"gt", b"quot") else m[0], raw)
        return ET.fromstring(raw)


def text(e):
    return " ".join("".join(e.itertext()).split()) if e is not None else ""


def page(book, name, t, broken, barrier, decide, seen):
    root = t
    lang = root.get("lang") or root.get("{http://www.w3.org/XML/1998/namespace}lang")
    if not lang:
        seen["no lang"].append(name)
    if not text(root.find(f"{X}head/{X}title")):
        barrier.append(f"{name}: the page has no title")
    for img in root.iter(f"{X}img"):
        if "alt" not in img.attrib:
            barrier.append(f"{name}: image {img.get('src')} has no description")
        elif not img.get("alt").strip():
            seen["decorative"].append(f"{name}: {img.get('src')}")
        elif re.search(r"\.(jpe?g|png|gif|svg|webp)$|^(image|imagen|imaxe|figure|figura|photo|foto)\s*\d*$", img.get("alt").strip(), re.I):
            barrier.append(f"{name}: the description of {img.get('src')} says nothing (“{img.get('alt').strip()}”)")
    last = 0
    for h in root.iter():
        m = re.fullmatch(re.escape(X) + r"h([1-6])", h.tag if isinstance(h.tag, str) else "")
        if m:
            n = int(m[1])
            if last and n > last + 1:
                barrier.append(f"{name}: jumps from heading {last} to {n} at “{text(h)[:50]}”")
            last = n
    for tb in root.iter(f"{X}table"):
        if next(tb.iter(f"{X}th"), None) is None:
            seen["table"].append(name)
    for m in [*root.iter(f"{X}audio"), *root.iter(f"{X}video")]:
        if next(m.iter(f"{X}track"), None) is None:
            seen["media"].append(name)


def links(name, t, ids, book, broken):
    for a in t.iter(f"{X}a"):
        href = a.get("href")
        if href is None or re.match(r"[a-z][a-z0-9+.-]*:|//", href, re.I):
            continue
        file, _, mark = urllib.parse.unquote(href).partition("#")
        target = posixpath.normpath(posixpath.join(posixpath.dirname(name), file)) if file else name
        if target not in book.names:
            broken.append(f"{name}: the link {href} leads to a file that is not in the book")
        elif mark and target in ids and mark not in ids[target]:
            broken.append(f"{name}: the link {href} leads nowhere")


def check(book):
    broken, barrier, decide = [], [], []
    seen = {"no lang": [], "decorative": [], "table": [], "media": []}
    if book.zip:
        first = book.zip.infolist()[0] if book.names else None
        if not first or first.filename != "mimetype" or book.read("mimetype") != MIME.encode() or first.compress_type != zipfile.ZIP_STORED:
            broken.append(f"mimetype has to be the first file, uncompressed, and say exactly {MIME}")
    elif "mimetype" not in book.names or book.read("mimetype").strip() != MIME.encode():
        broken.append(f"mimetype is missing or does not say {MIME}")
    try:
        box = book.tree("META-INF/container.xml")
        opf = next(r.get("full-path") for r in box.iter("{urn:oasis:names:tc:opendocument:xmlns:container}rootfile"))
        pack = book.tree(opf)
    except (KeyError, FileNotFoundError, StopIteration, ET.ParseError, TypeError) as e:
        return [*broken, f"the package cannot be opened from META-INF/container.xml: {e or 'it names no file'}"], barrier, decide, ""
    version, meta = pack.get("version", "?"), pack.find(f"{OPF}metadata")
    for f in ("title", "language", "identifier"):
        if meta is None or not text(meta.find(DC + f)):
            broken.append(f"{opf}: dc:{f} is missing")
    here, items = posixpath.dirname(opf), {}
    for i in pack.iter(f"{OPF}item"):
        href = i.get("href", "")
        if re.match(r"[a-z][a-z0-9+.-]*:", href, re.I):
            continue
        path = posixpath.normpath(posixpath.join(here, urllib.parse.unquote(href)))
        if i.get("id") in items:
            broken.append(f"{opf}: the id {i.get('id')} is repeated")
        items[i.get("id")] = (path, i.get("media-type"), i.get("properties") or "")
        if path not in book.names:
            broken.append(f"{opf}: {path} is declared and is not in the book")
    listed = {p for p, _, _ in items.values()} | {opf, "mimetype"}
    for n in book.names:
        if n not in listed and not n.startswith("META-INF/"):
            broken.append(f"{n} is in the book and is not declared")
    order = [r.get("idref") for r in pack.iter(f"{OPF}itemref")]
    broken += [f"{opf}: the reading order names {r}, which is not declared" for r in order if r not in items]
    if not order:
        broken.append(f"{opf}: there is no reading order")
    if version.startswith("3") and not any("nav" in p.split() for _, _, p in items.values()):
        broken.append(f"{opf}: there is no navigation document")
    trees, ids = {}, {}
    for path, kind, _ in items.values():
        if kind == "application/xhtml+xml" and path in book.names:
            try:
                trees[path] = book.tree(path)
                ids[path] = {e.get("id") for e in trees[path].iter() if e.get("id")} | {e.get("name") for e in trees[path].iter(f"{X}a") if e.get("name")}
            except (ET.ParseError, ValueError) as e:
                broken.append(f"{path}: it is not well formed: {e}")
    for path, t in trees.items():
        page(book, path, t, broken, barrier, decide, seen)
        links(path, t, ids, book, broken)
    if seen["no lang"]:
        barrier.append(f"{len(seen['no lang'])} pages do not say their language, so a screen reader may read them with the wrong voice: {', '.join(seen['no lang'][:3])}")
    if seen["table"]:
        barrier.append(f"tables without header cells: {', '.join(sorted(set(seen['table']))[:3])}")
    said = {m.get("property", "").split(":")[-1] for m in (meta if meta is not None else ()) if m.get("property", "").startswith("schema:")} | \
           {m.get("name", "").split(":")[-1] for m in (meta if meta is not None else ()) if m.get("name", "").startswith("schema:")}
    lacks = [f for f in ("accessMode", "accessibilityFeature", "accessibilityHazard", "accessibilitySummary") if f not in said]
    if lacks:
        decide.append(f"the book does not declare {', '.join(lacks)}: whoever knows it has to fill them in, not a program")
    if seen["decorative"]:
        decide.append(f"{len(seen['decorative'])} images are marked as decorative; check that none carries information: {', '.join(seen['decorative'][:3])}")
    if seen["media"]:
        decide.append(f"audio or video without a text track: {', '.join(sorted(set(seen['media']))[:3])}")
    return broken, barrier, decide, f"EPUB {version}, {len(trees)} pages, {len(order)} in reading order"


def main():
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("book", help="EPUB file, or the folder of one unpacked")
    a.add_argument("--limit", type=int, default=15, help="lines of each kind (15)")
    a = a.parse_args()
    try:
        broken, barrier, decide, what = check(Book(a.book))
    except (OSError, ValueError, KeyError, zipfile.BadZipFile) as e:
        sys.exit(f"error: {e}")
    print(f"{what or 'the book could not be read'}: {len(broken)} faults in the file, {len(barrier)} barriers to reading, {len(decide)} things to decide")
    for title, found in (("broken", broken), ("barrier", barrier), ("a person decides", decide)):
        for x in found[:a.limit]:
            print(f"{title}: {x}")
        if len(found) > a.limit:
            print(f"… {len(found) - a.limit} more")
    print("It does not replace EPUBCheck and Ace, nor listening to a chapter with a screen reader.")
    sys.exit(1 if broken or barrier else 0)


if __name__ == "__main__":
    main()
