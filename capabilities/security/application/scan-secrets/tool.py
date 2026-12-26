#!/usr/bin/env python3
"""Possible secrets in files, with their place and the value masked. Exits with 1 if it finds any."""
import argparse
import math
import os
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

SKIP = {"node_modules", "vendor", "bin", "obj", "dist", "build", "target", "__pycache__", ".git", ".venv", "venv"}
KNOWN = [(k, re.compile(p)) for k, p in (
    ("private key", r"-----BEGIN (?:[A-Z]+ )*PRIVATE KEY-----"),
    ("AWS key", r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b"),
    ("GitHub token", r"\b(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{60,})"),
    ("GitLab token", r"\bglpat-[A-Za-z0-9_-]{20,}"),
    ("Slack token", r"\bxox[abeprs]-[A-Za-z0-9-]{10,}"),
    ("Google key", r"\bAIza[0-9A-Za-z_-]{35}\b"),
    ("Stripe key", r"\b[sr]k_live_[0-9A-Za-z]{20,}"),
    ("Anthropic key", r"\bsk-ant-[A-Za-z0-9_-]{20,}"),
    ("OpenAI key", r"\bsk-(?:proj-)?[A-Za-z0-9_-]{32,}"),
    ("npm token", r"\bnpm_[A-Za-z0-9]{36}\b"),
    ("Azure storage key", r"AccountKey=[A-Za-z0-9+/]{60,}={0,2}"),
    ("signed token", r"\beyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}"),
    ("password in an address", r"\b[a-z][a-z0-9+.-]*://[^\s:/@\"']+:(?!\$|\{|<|%)[^\s:/@\"']{4,}@[\w.-]+"),
)]
NAMED = re.compile(r"""(?i)\b[\w.-]*(?:password|passwd|pwd|secret|token|api[_-]?key|access[_-]?key|contrase[nñ]a)["']?\s*(?:=|:|=>)\s*(["']?)([^\s"'#,;]{8,})\1""")
EXAMPLE = re.compile(r"(?i)example|changeme|placeholder|dummy|your[_-]?|xxxx|\*\*\*|<|>|\$\{|\$\(|\{\{|process\.env|os\.environ|getenv|configuration|\(|\[|^(?:true|false|null|none|undefined|string)$")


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


def spread(s):
    return -sum(n / len(s) * math.log2(n / len(s)) for n in Counter(s).values())


def masked(s):
    return f"{s[:4]}… ({len(s)} characters)"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("path", nargs="?", default=".")
    p.add_argument("--limit", type=int, default=50, help="findings to print")
    a = p.parse_args()
    if not Path(a.path).exists():
        p.error("that path does not exist")
    found, looked, skipped = [], 0, 0
    for f in files(a.path):
        body = text(f)
        if body is None:
            skipped += 1
            continue
        looked += 1
        for n, row in enumerate(body.split("\n"), 1):
            hits = [(k, m[0]) for k, rule in KNOWN for m in rule.finditer(row[:20000])]
            if not hits:
                hits = [("value of a secret name", m[2]) for m in NAMED.finditer(row[:20000])
                        if not EXAMPLE.search(m[2]) and spread(m[2]) >= 3 and re.search(r"\d", m[2])]
            found += [f"{f.as_posix()}:{n}: {k}, {masked(v)}" for k, v in hits]
    print(f"{looked} files, {len(found)} possible secrets" + (f", {skipped} binary or over 5 MB not read" if skipped else ""))
    print(*found[: a.limit], sep="\n", end="\n" if found else "")
    if len(found) > a.limit:
        print(f"{len(found) - a.limit} more: use --limit")
    sys.exit(1 if found else 0)


main()
