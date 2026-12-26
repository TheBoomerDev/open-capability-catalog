#!/usr/bin/env python3
"""Definitions of source files with their line numbers. Python is parsed; other languages are read by patterns."""
import argparse
import ast
import os
import re
import subprocess
import warnings
from pathlib import Path

SKIP = {"node_modules", "vendor", "bin", "obj", "dist", "build", "target", "__pycache__", ".git", ".venv", "venv"}
WORDS = r"(?!(?:if|for|foreach|while|switch|catch|using|lock|return|throw|new|else|await|do|try|case|when|fixed|yield|super|this)\b)"
CURLY = [  # C#, Java and similar
    r"^\s*(?:\[[^\]]*\]\s*)*(?:(?:public|private|protected|internal|static|sealed|abstract|partial|final|readonly|ref|file|unsafe)\s+)*(?:class|interface|struct|enum|record(?:\s+(?:class|struct))?|@interface)\s+\w+.*",
    r"^\s*(?:namespace)\s+[\w.]+",
    r"^\s*(?:(?:public|private|protected|internal|static|virtual|override|abstract|async|sealed|partial|final|synchronized|extern|unsafe|new|default)\s+)+(?:[\w<>\[\],.?() ]+\s+)?\w+\s*(?:<[^>]*>)?\s*\([^;]*$",
    r"^\s*(?:(?:public|private|protected|internal|static|virtual|override|abstract|async|partial|final)\s+)+(?:[\w<>\[\],.?() ]+\s+)?\w+\s*(?:<[^>]*>)?\s*\([^)]*\)\s*(?:=>.*|;)$",
    r"^\s*" + WORDS + r"[\w<>\[\],.?]+\s+\w+\s*(?:<[^>]*>)?\([^;=]*\)\s*;$",
]
SCRIPT = [  # TypeScript and JavaScript
    r"^\s*(?:export\s+)?(?:default\s+)?(?:declare\s+)?(?:abstract\s+)?(?:class|interface|enum|namespace)\s+\w+.*",
    r"^\s*(?:export\s+)?(?:default\s+)?(?:async\s+)?function\s*\*?\s*\w*\s*(?:<[^>]*>)?\(.*",
    r"^\s*(?:export\s+)?type\s+\w+.*",
    r"^\s*(?:export\s+)?(?:const|let|var)\s+\w+\s*(?::[^=]+)?=\s*(?:async\s*)?(?:<[^>]*>)?(?:\([^)]*\)[^=]*|\w+\s*)=>.*",
    r"^\s+(?:(?:public|private|protected|static|async|readonly|override|get|set)\s+)*" + WORDS + r"#?\w+\s*(?:<[^>]*>)?\([^;]*\)\s*(?::[^{]+)?\{\s*$",
]
PATTERNS = {
    ".cs": CURLY, ".java": CURLY, ".ts": SCRIPT, ".tsx": SCRIPT, ".js": SCRIPT, ".jsx": SCRIPT, ".mjs": SCRIPT, ".cjs": SCRIPT,
    ".go": [r"^func\s.*", r"^type\s+\w+.*"],
    ".rs": [r"^\s*(?:pub(?:\([^)]*\))?\s+)?(?:async\s+|const\s+|unsafe\s+)*(?:fn|struct|enum|trait|mod|type)\s+\w+.*", r"^\s*impl\b.*"],
    ".php": [r"^\s*(?:abstract\s+|final\s+|readonly\s+)*(?:class|interface|trait|enum)\s+\w+.*", r"^\s*(?:(?:public|private|protected|static|abstract|final)\s+)*function\s+&?\w+.*"],
}
PATTERNS = {k: [re.compile(p) for p in v] for k, v in PATTERNS.items()}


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


def python(body):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        tree = ast.parse(body)

    def walk(node, depth):
        for x in ast.iter_child_nodes(node):
            if isinstance(x, (ast.FunctionDef, ast.AsyncFunctionDef)):
                back = f" -> {ast.unparse(x.returns)}" if x.returns else ""
                yield x.lineno, depth, x.name, f"{'async ' * isinstance(x, ast.AsyncFunctionDef)}def {x.name}({ast.unparse(x.args)}){back}"
            elif isinstance(x, ast.ClassDef):
                bases = f"({', '.join(map(ast.unparse, x.bases))})" if x.bases else ""
                yield x.lineno, depth, x.name, f"class {x.name}{bases}"
                yield from walk(x, depth + 1)
            elif isinstance(x, (ast.If, ast.Try, ast.With)):
                yield from walk(x, depth)

    return list(walk(tree, 0))


def other(body, patterns):
    out, comment = [], False
    for n, row in enumerate(body.split("\n"), 1):
        plain = row.strip()
        if comment or plain.startswith(("//", "*", "#")):
            comment = comment and "*/" not in plain
            continue
        if plain.startswith("/*"):
            comment = "*/" not in plain
            continue
        if len(row) < 500 and any(p.match(row) for p in patterns):
            indent = len(row.expandtabs(4)) - len(row.expandtabs(4).lstrip())
            shown = re.sub(r"\s*(?:\{\s*\}?|=>.*)$", "", plain)
            out.append((n, (indent + 1) // 2, plain, shown[:160]))
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("path")
    p.add_argument("--find", help="only definitions whose line has this text")
    p.add_argument("--limit", type=int, default=400, help="lines to print")
    a = p.parse_args()
    if not Path(a.path).exists():
        p.error("that path does not exist")
    printed = total = 0
    for f in files(a.path):
        if f.suffix not in PATTERNS and f.suffix != ".py":
            continue
        body = text(f)
        if body is None:
            continue
        try:
            rows = python(body) if f.suffix == ".py" else other(body, PATTERNS[f.suffix])
        except (SyntaxError, ValueError, RecursionError) as e:
            print(f"{f.as_posix()}: not valid Python here ({type(e).__name__})")
            continue
        if a.find:
            rows = [r for r in rows if a.find.lower() in r[2].lower() or a.find.lower() in r[3].lower()]
        total += len(rows)
        if rows and printed < a.limit:
            print(f"{f.as_posix()} ({len(body.splitlines())} lines)")
            for n, depth, _, shown in rows[: a.limit - printed]:
                print(f"{n:>6} {'  ' * depth}{shown}")
            printed += len(rows[: a.limit - printed])
    print(f"{total} definitions" + (f", {total - printed} not shown: use --find or --limit" if total > printed else ""))


main()
