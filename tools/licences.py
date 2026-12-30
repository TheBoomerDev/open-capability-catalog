"""Which licence covers a skill: what its header declares, what its licence file says, and what happens if they disagree.

A licence is never guessed from a few letters. The header counts if it is a complete expression of known identifiers; if
it points at a file, or says nothing, the file is read. If the header reserves rights and the file does not, nobody here
decides: the skill is rejected until a person looks at it. So is one whose file keeps its use to one product or service.
What is not an open licence is marked, and the client does not load it on the maintainer's approval alone.
"""
import re

# Identifiers of the SPDX list that have appeared in sources, with the names their authors write. Any other is unknown.
OPEN = ("0BSD", "AGPL-3.0-only", "AGPL-3.0-or-later", "Apache-2.0", "Artistic-2.0", "BSD-2-Clause", "BSD-3-Clause", "BSL-1.0", "CC-BY-3.0", "CC-BY-4.0",
        "CC-BY-SA-3.0", "CC-BY-SA-4.0", "CC0-1.0", "EPL-2.0", "EUPL-1.2", "GPL-2.0-only", "GPL-2.0-or-later", "GPL-3.0-only", "GPL-3.0-or-later",
        "ISC", "LGPL-2.1-only", "LGPL-2.1-or-later", "LGPL-3.0-only", "LGPL-3.0-or-later", "MIT", "MIT-0", "MPL-2.0", "MulanPSL-2.0", "OFL-1.1",
        "PostgreSQL", "Python-2.0", "Unlicense", "UPL-1.0", "WTFPL", "Zlib")
KNOWN = {x.lower(): x for x in OPEN}
KNOWN.update({"agpl-3.0": "AGPL-3.0-only", "gpl-2.0": "GPL-2.0-only", "gpl-3.0": "GPL-3.0-only", "lgpl-3.0": "LGPL-3.0-only", "lgpl-2.1": "LGPL-2.1-only",
              "apache 2.0": "Apache-2.0", "apache license 2.0": "Apache-2.0", "apache license, version 2.0": "Apache-2.0", "apache license version 2.0": "Apache-2.0",
              "cc by 4.0": "CC-BY-4.0", "cc by-sa 4.0": "CC-BY-SA-4.0", "cc-0": "CC0-1.0", "cc0": "CC0-1.0", "cc0 1.0": "CC0-1.0", "the mit license": "MIT"})
RESERVED = re.compile(r"proprietary|all rights reserved|non-?commercial|\bNC\b|\bND\b|MITNC|source.available|confidential|commercial licen[cs]e", re.I)
# Published source, but not an open licence. Their texts open like this, and what the rest of the repository says does not cover them.
CLOSED = re.compile(r"server side public license|business source license|elastic license|polyform|commons clause|attribution-noncommercial|noderivatives", re.I)
# Terms that keep the use to one product or service. Unlike CLOSED they are a clause, not a title: they come after a
# standard text and are read in the whole file. `RESERVED` is not read there, because “All rights reserved” opens many BSD texts.
LIMITED = re.compile(r"\b(?:solely|only|exclusively) for use (?:in conjunction |in connection |together )?with\b|"
                     r"\bfor use only (?:in conjunction |in connection )?with\b|\bmay (?:only|solely) be used (?:in conjunction |in connection )?with\b", re.I)
HEADS = (("Apache-2.0", r"apache license,? version 2\.0, january 2004|^apache license,? (?:version )?2\.0\b|licensed under the apache license, version 2\.0"),
         ("AGPL-3.0-only", r"gnu affero general public license version 3"), ("LGPL-3.0-only", r"gnu lesser general public license version 3"),
         ("LGPL-2.1-only", r"gnu lesser general public license version 2\.1"),
         ("GPL-3.0-only", r"gnu general public license version 3"), ("GPL-2.0-only", r"gnu general public license version 2"),
         ("MPL-2.0", r"mozilla public license,? version 2\.0"), ("EUPL-1.2", r"european union public licen[cs]e v\. ?1\.2"),
         ("CC-BY-SA-4.0", r"attribution-sharealike 4\.0 international"), ("CC-BY-4.0", r"(?<!sharealike )attribution 4\.0 international"),
         ("CC0-1.0", r"cc0 1\.0 universal|creative commons zero v1\.0 universal"),
         ("BSD-3-Clause", r"redistribution and use in source and binary forms.{0,1500}neither the name"),
         ("BSD-2-Clause", r"redistribution and use in source and binary forms"),
         ("ISC", r"permission to use, copy, modify, and/or distribute this software"),
         ("MIT", r"permission is hereby granted, free of charge, to any person obtaining a copy"))


class Conflict(Exception):
    pass


def expression(text):
    """The normalised expression, or None if any part of it is not a known identifier. `LicenseRef-…` is kept as it is."""
    words = re.split(r"(\(|\)|\s+(?:AND|OR|WITH)\s+)", " ".join(str(text or "").split()))
    out, opened, expect = [], 0, True
    for w in (x.strip() for x in words):
        if not w:
            continue
        if w in ("(", ")"):
            opened += 1 if w == "(" else -1
            if opened < 0 or (w == "(") != expect:
                return None
            out.append(w)
        elif w in ("AND", "OR"):
            if expect:
                return None
            out.append(w)
            expect = True
        else:
            plain = re.sub(r"\s+licen[sc]e$", "", w, flags=re.I)
            name = KNOWN.get(w.lower()) or KNOWN.get(plain.lower()) or (w if re.fullmatch(r"LicenseRef-[A-Za-z0-9.-]+", w) else None)
            if not name or not expect:
                return None
            out.append(name)
            expect = False
    if not out or expect or opened:
        return None
    return " ".join(out).replace("( ", "(").replace(" )", ")")


def identify(text):
    """The licence a file states: its SPDX line if it has one, or the text it opens with."""
    flat = " ".join(str(text or "").replace("#", " ").split())
    lines = {e for x in re.findall(r"(?m)^[\s#*/-]*SPDX-License-Identifier:\s*(.+?)\s*$", str(text or "")) if (e := expression(x))}
    if len(lines) == 1:
        return lines.pop()
    head = flat[:6000]
    found = [(m.start(), -i, name) for i, (name, p) in enumerate(HEADS) if (m := re.search(p, head, re.I))]
    return min(found, key=lambda x: (x[0] // 400, -x[1]))[2] if found else None


def restricted(licence):
    """Not on the open list: a person reads the terms before using it."""
    return "LicenseRef-" in (licence or "")


def resolve(declared, file_text, default=None):
    """(licence, how it is known). Raises Conflict where only a person can decide."""
    declared = " ".join(str(declared or "").split())
    said, file = expression(declared), identify(file_text)
    reserves = RESERVED.search(declared)
    if (reserves or restricted(said)) and not restricted(file):
        raise Conflict(f"its header says “{declared[:80]}” and its licence file says {file or 'something else'}")
    if closed := CLOSED.search(str(file_text or "")[:1500]):
        raise Conflict(f"its licence file is not an open one: “{closed[0]}”")
    if limits := LIMITED.search(flat := " ".join(str(file_text or "").split())):
        raise Conflict(f"its licence file limits its use: “{flat[limits.start():limits.start() + 80]}”")
    if said:
        return said, "header"
    if file:
        return file, "file"
    if default and not declared:
        return default, "source"
    raise Conflict(f"its licence cannot be read: “{declared[:80]}”")
