"""Domains and subdomains of knowledge, and the routes that lead to an entry point. Data in `map/`."""
import json
import re
from pathlib import Path

MAP = Path(__file__).resolve().parent.parent / "map"
_data = json.loads((MAP / "taxonomy.json").read_text("utf-8"))
DOMAINS = _data["domains"]
_RULES = [(re.compile(p), d) for p, d in _data["rules"]]


def place(ident):
    """`domain/subdomain` of an identifier: the first rule that matches decides."""
    for rule, where in _RULES:
        if rule.search(ident):
            return where
    raise ValueError(f"no domain for `{ident}`; add a rule to map/taxonomy.json")


def routes(text):
    """`id: signal, signal` per line -> {id: [signals]}. Signals are in the words of whoever asks, in English and Spanish."""
    out = {}
    for n, line in enumerate(text.splitlines(), 1):
        if not line.strip() or line.startswith("#"):
            continue
        ident, sep, signals = line.partition(": ")
        if not sep or ident in out:
            raise ValueError(f"map/routes.scm:{n}: repeated or malformed route")
        out[ident] = [s.strip() for s in re.split(r"[,;]", signals) if s.strip()]
    return out


def brief(text, limit=110):
    return text if len(text) <= limit else text[:limit - 1].rsplit(" ", 1)[0] + "…"
