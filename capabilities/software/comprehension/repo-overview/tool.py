#!/usr/bin/env python3
"""What a repository is made of: languages, lines, manifests, largest files and folders."""
import argparse
import os
import subprocess
from collections import Counter
from pathlib import Path

SKIP = {"node_modules", "vendor", "bin", "obj", "dist", "build", "target", "__pycache__", ".git", ".venv", "venv"}
LANGUAGES = {
    "C#": "cs csx", "Python": "py pyi", "TypeScript": "ts tsx mts cts", "JavaScript": "js jsx mjs cjs", "Java": "java",
    "Kotlin": "kt kts", "Go": "go", "Rust": "rs", "C and C++": "c h cc cpp cxx hpp", "Ruby": "rb", "PHP": "php", "Swift": "swift",
    "Shell": "sh bash zsh", "PowerShell": "ps1 psm1", "SQL": "sql", "HTML": "html htm cshtml razor vue svelte", "CSS": "css scss sass less",
    "Markdown": "md mdx", "JSON": "json jsonc", "YAML": "yml yaml", "XML": "xml csproj props targets xaml", "Terraform": "tf tfvars",
    "Bicep": "bicep", "Scala": "scala", "Dart": "dart", "Lua": "lua", "R": "r", "Protobuf": "proto", "TOML": "toml",
}
BY_ENDING = {e: k for k, v in LANGUAGES.items() for e in v.split()}
MANIFESTS = {"package.json", "pyproject.toml", "requirements.txt", "go.mod", "Cargo.toml", "pom.xml", "build.gradle", "build.gradle.kts",
             "Gemfile", "composer.json", "Dockerfile", "docker-compose.yml", "compose.yaml", "Makefile", "justfile", "azure-pipelines.yml",
             "global.json", "Directory.Build.props"}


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


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", nargs="?", default=".")
    p.add_argument("--top", type=int, default=8, help="how many large files and folders")
    a = p.parse_args()
    top = Path(a.folder)
    if not top.is_dir():
        p.error("that folder does not exist")
    count, lines, other, sizes, folders, manifests = Counter(), Counter(), Counter(), [], Counter(), []
    for f in files(top):
        rel = f.relative_to(top)
        if rel.name in MANIFESTS or rel.suffix in (".sln", ".slnx", ".csproj"):
            manifests.append(rel.as_posix())
        body = text(f)
        if body is None:
            other["binary or over 5 MB"] += 1
            continue
        n = body.count("\n") + (not body.endswith("\n") and body != "")
        kind = BY_ENDING.get(rel.suffix.lstrip(".").lower())
        if kind is None:
            other[rel.suffix or rel.name] += 1
            continue
        count[kind] += 1
        lines[kind] += n
        sizes.append((-n, rel.as_posix()))
        folders[rel.parts[0] + "/" if len(rel.parts) > 1 else "(top)"] += n
    print(f"{sum(count.values()) + sum(other.values())} files, {sum(lines.values())} lines in known languages")
    for k in sorted(count, key=lambda k: (-lines[k], k)):
        print(f"  {k}: {lines[k]} lines, {count[k]} files")
    if other:
        print("other: " + ", ".join(f"{k} {n}" for k, n in sorted(other.items(), key=lambda x: (-x[1], x[0]))[: a.top]))
    if manifests:
        print("manifests: " + ", ".join(manifests[:20]) + (f" and {len(manifests) - 20} more" if len(manifests) > 20 else ""))
    print("folders: " + ", ".join(f"{k} {n}" for k, n in sorted(folders.items(), key=lambda x: (-x[1], x[0]))[: a.top]))
    print("largest: " + ", ".join(f"{name} {-n}" for n, name in sorted(sizes)[: a.top]))


main()
