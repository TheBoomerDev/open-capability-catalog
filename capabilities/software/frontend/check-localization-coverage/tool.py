#!/usr/bin/env python3
"""Compares the texts of an application by language: missing keys, lost variables and incomplete plurals."""
import argparse
import json
import re
import sys
from pathlib import Path

# Plural forms each language needs, from Unicode CLDR. `many` in Spanish, French, Italian, Portuguese and Catalan only serves millions: optional.
FORMS = {"one other": "en gl eu de nl sv da nb nn no fi et hu tr el bg es fr it pt ca hi ur bn sq hy ka az kk mn ta te mr gu sw af is",
         "other": "ja zh ko vi th id ms lo my", "one few many other": "pl ru uk be cs sk lt", "one few other": "ro hr sr bs", "one two other": "he iw",
         "one two few other": "sl", "zero one other": "lv", "one two few many other": "ga mt", "zero one two few many other": "ar cy"}
NEED = {code: forms.split() for forms, codes in FORMS.items() for code in codes.split()}
EVERY = ("zero", "one", "two", "few", "many", "other")
PLURAL = re.compile(r"(.+)_(zero|one|two|few|many|other)$")
HOLE = re.compile(r"\{\{-?\s*([\w.]+)[^{}]*\}\}|\$\{\s*([\w.]+)\s*\}|%\((\w+)\)[sdif]|%(?:\d\$)?([sd@])|(?<!\{)\{\s*([\w.]+)\s*(?:,[^{}]*)?\}(?!\})|</?(\w+)\s*/?>")


def flat(d, at=""):
    out = {}
    for k, v in d.items():
        key = f"{at}{k}"
        if isinstance(v, dict):
            out.update(flat(v, key + "."))
        elif isinstance(v, list):
            out.update(flat({str(i): x for i, x in enumerate(v)}, key + "."))
        else:
            out[key] = "" if v is None else str(v)
    return out


def once(pairs):
    d = {}
    for k, v in pairs:
        if k in d:
            raise ValueError(f"the key {k} is repeated in the same file")
        d[k] = v
    return d


def load(folder):
    """{language: {file: {key: text}}}. Either gl.json, en.json… or gl/menu.json, en/menu.json…"""
    root, code = Path(folder), re.compile(r"[a-z]{2,3}(?:[-_][A-Za-z]{2,4})?")
    out = {}
    for p in sorted(root.rglob("*.json")):
        parts = p.relative_to(root).with_suffix("").parts
        where = next((i for i, x in enumerate(parts) if code.fullmatch(x)), None)
        if where is not None:
            try:
                d = json.loads(p.read_text("utf-8-sig"), object_pairs_hook=once)
            except ValueError as e:
                raise ValueError(f"{p.relative_to(root)}: {e}")
            if isinstance(d, dict):
                rest = "/".join(parts[:where] + parts[where + 1:])
                out.setdefault(parts[where], {}).update({(rest + ":" if rest else "") + k: v for k, v in flat(d).items()})
    return out


def holes(t):
    return sorted(next(g for g in m.groups() if g) for m in HOLE.finditer(t))


def compare(base, other, language):
    """(problems, notes) of one language against the reference."""
    bad, notes = [], []
    plural = {m[1] for k in base if (m := PLURAL.fullmatch(k)) and m[2] == "other"}
    single = [k for k in base if not ((m := PLURAL.fullmatch(k)) and m[1] in plural)]
    forms = NEED.get(re.split("[-_]", language)[0].lower())
    for k in single:
        if k not in other:
            bad.append(f"missing: {k}")
        elif not other[k].strip() and base[k].strip():
            bad.append(f"empty: {k}")
        elif holes(base[k]) != holes(other[k]):
            bad.append(f"variables: {k} has {holes(other[k]) or 'none'} and the reference {holes(base[k]) or 'none'}")
    for k in sorted(plural):
        there = {f for f in EVERY if other.get(f"{k}_{f}", "").strip()}
        lack = [f for f in (forms or ["other"]) if f not in there]
        if lack:
            bad.append(f"plural: {k} lacks {', '.join(lack)}")
        want = set(holes(base[f"{k}_other"]))
        for f in sorted(there):
            got = set(holes(other[f"{k}_{f}"]))
            if got - want or (want - got and (f in ("other", "few", "many") or want - got != {"count"})):
                bad.append(f"variables: {k}_{f} has {sorted(got) or 'none'} and the reference {sorted(want) or 'none'}")
    extra = [k for k in other if k not in base and not ((m := PLURAL.fullmatch(k)) and m[1] in plural)]
    if extra:
        notes.append(f"{len(extra)} keys the reference does not have: {', '.join(extra[:4])}")
    same = [k for k in single if len(base[k].split()) > 2 and other.get(k) == base[k]]
    if same:
        notes.append(f"{len(same)} texts identical to the reference, perhaps untranslated: {', '.join(same[:4])}")
    if plural and not forms:
        notes.append(f"the plural forms of {language} are not known here")
    return bad, notes, len(single) + len(plural)


def main():
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("folder", help="folder with one JSON file, or one subfolder, per language")
    a.add_argument("--base", default="en", help="reference language (en)")
    a.add_argument("--only", help="check only this language")
    a.add_argument("--limit", type=int, default=20, help="problems shown per language (20)")
    a = a.parse_args()
    try:
        found = load(a.folder)
        if a.base not in found:
            raise ValueError(f"there is no language {a.base} there: {', '.join(found) or 'no JSON files named by language'}")
        if a.only and a.only not in found:
            raise ValueError(f"there is no language {a.only} there: {', '.join(found)}")
    except (OSError, ValueError) as e:
        sys.exit(f"error: {e}")
    others = [a.only] if a.only else [x for x in found if x != a.base]
    if not others:
        sys.exit(f"error: only {a.base} is there: nothing to compare")
    wrong = 0
    for x in others:
        bad, notes, total = compare(found[a.base], found[x], x)
        wrong += len(bad)
        print(f"{x} against {a.base}: {total} texts, {len(bad)} problems")
        for b in bad[:a.limit]:
            print(f"  {b}")
        if len(bad) > a.limit:
            print(f"  … {len(bad) - a.limit} more")
        for n in notes:
            print(f"  note: {n}")
    sys.exit(1 if wrong else 0)


if __name__ == "__main__":
    main()
