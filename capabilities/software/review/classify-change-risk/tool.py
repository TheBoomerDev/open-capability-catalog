#!/usr/bin/env python3
"""Risk of a change from the paths it touches: how much human review it deserves. It does not read the content."""
import argparse
import fnmatch
import re
import subprocess
import sys

LEVELS = ["low", "medium", "high", "critical"]
ADVICE = {
    "low": "Reversible and without behaviour. An ordinary look is enough.",
    "medium": "Reversible with tests. One person reviews it.",
    "high": "Hard to undo, or touches access, money or data. A person who knows the area decides.",
    "critical": "Production, permissions or the controls themselves. A person approves it before it is applied.",
}
# Whole words of the path, so that `author` is not `auth`. The first rule that fits gives the reason.
RULES = [
    ("critical", "decides what runs or who may do it", r"(^|/)(\.github/workflows|\.circleci|\.gitlab-ci\.yml|azure-pipelines[^/]*|jenkinsfile|codeowners)(/|$)"),
    ("critical", "instructions, permissions or hooks of an agent", r"(^|/)(claude\.md|agents\.md|gemini\.md|\.cursorrules|\.claude/(settings[^/]*\.json|(hooks|skills|agents|commands)/.*)|\.codex/.*|\.gemini/(settings\.json|hooks/.*)|\.mcp\.json|\.(cursor|vscode)/mcp\.json|\.cursor/(rules/.*|hooks\.json)|opencode\.jsonc?|\.github/copilot-instructions\.md)$"),
    ("critical", "infrastructure", r"\.(tf|tfvars|bicep)$|(^|/)(terraform|infra|infrastructure|k8s|kubernetes|helm|charts)/"),
    ("critical", "production", r"(^|[/._-])(prod|production)([/._-]|$)"),
    ("high", "a secret or a key", r"(^|/)\.env(\.|$)|\.(pem|key|pfx|p12)$|(^|[/._-])(secrets?|credentials?)([/._-]|$)"),
    ("high", "a change of stored data", r"(^|[/._-])migrations?([/._-]|$)|\.sql$"),
    ("high", "access or identity", r"(^|[/._-])(auth|authn|authz|authentication|authorization|login|oauth|sso|permissions?|rbac|crypto)([/._-]|$)"),
    ("high", "money", r"(^|[/._-])(payments?|billing|invoices?|checkout)([/._-]|$)"),
    ("high", "delivery", r"(^|/)(dockerfile|docker-compose|compose)[^/]*$|(^|[/._-])(deploy|deployment|release)([/._-]|$)"),
    ("high", "a public contract", r"(^|/)(openapi|swagger)[^/]*$|\.(proto|graphql)$"),
    ("medium", "dependencies", r"(^|/)(package(-lock)?\.json|pnpm-lock\.yaml|yarn\.lock|pyproject\.toml|poetry\.lock|uv\.lock|requirements[^/]*\.txt|go\.(mod|sum)|cargo\.(toml|lock)|pom\.xml|build\.gradle[^/]*|directory\.packages\.props|[^/]*\.csproj|gemfile(\.lock)?|composer\.(json|lock))$"),
    ("low", "tests", r"(^|/)(tests?|specs?|__tests__)/|(^|[/._-])(test|tests|spec)\.[a-z]+$|(^|/)test_[^/]*$"),
    ("low", "documentation", r"\.(md|mdx|rst|txt|adoc)$|(^|/)(docs|licen[sc]e|notice)(/|$)|\.(png|jpe?g|gif|svg|webp)$"),
    ("medium", "code", r"\.(py|pyi|cs|csx|ts|tsx|js|jsx|mjs|cjs|java|kt|go|rs|rb|php|swift|scala|c|h|cc|cpp|hpp|sh|ps1|html|css|scss|vue|svelte|razor|cshtml|dart|lua|r)$"),
    ("medium", "configuration", r"\.(json|ya?ml|toml|ini|cfg|xml|props|editorconfig)$|(^|/)\.git(ignore|attributes)$"),
]
RULES = [(level, why, re.compile(rule)) for level, why, rule in RULES]


def judge(path, own=()):
    """What nobody recognises is high: it is not assumed to be harmless. The rules of the project go first."""
    for level, shape in own:
        if fnmatch.fnmatch(path.replace("\\", "/"), shape):
            return level, f"rule of this project: {shape}"
    name = re.sub(r"([a-z0-9])([A-Z])", r"\1-\2", path.replace("\\", "/")).lower()
    plain = path.replace("\\", "/").lower()
    for level, why, rule in RULES:
        if rule.search(plain) or rule.search(name):
            return level, why
    return "high", "a kind of file it does not know"


def changed(ref, folder):
    """Paths of the change, both names if one was renamed. Includes what is not committed yet."""
    if ref.startswith("-"):
        raise ValueError("that is not a revision")
    def git(*args):
        done = subprocess.run(["git", "-C", folder, *args], capture_output=True, timeout=60)
        if done.returncode:
            raise ValueError("Git could not compare with " + ref)
        return done.stdout.decode("utf-8", "replace").split("\0")
    base = git("merge-base", ref, "HEAD")[0].strip()
    rows, found = git("diff", "--name-status", "-z", "-M", base, "--"), []
    while rows and rows[0]:
        take = 2 if rows[0][0] in "RC" else 1
        found += rows[1 : 1 + take]
        rows = rows[1 + take :]
    return found + [p for p in git("ls-files", "-o", "--exclude-standard", "-z", "--full-name", ":/") if p]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("paths", nargs="*", help="changed files, or - to read them from the standard input")
    p.add_argument("--since", metavar="REF", help="compare with this revision, such as origin/main")
    p.add_argument("--repo", default=".", help="folder of the repository, with --since")
    p.add_argument("--rule", action="append", default=[], metavar="LEVEL:PATTERN", help="a rule of this project, such as critical:config/limits/*; repeatable")
    p.add_argument("--limit", type=int, default=20, help="files to print")
    a = p.parse_args()
    own = [tuple(x.split(":", 1)) for x in a.rule]
    if any(len(x) != 2 or x[0] not in LEVELS or not x[1] for x in own):
        p.error("a rule is LEVEL:PATTERN, with low, medium, high or critical")
    try:
        paths = changed(a.since, a.repo) if a.since else a.paths
    except (OSError, ValueError, subprocess.TimeoutExpired) as e:
        sys.exit(f"error: {e}")
    if paths == ["-"]:
        paths = [r.strip() for r in sys.stdin.read().splitlines() if r.strip()]
    paths = sorted(set(paths))
    if not paths:
        sys.exit("error: no changed files, so there is nothing to judge")
    judged = sorted(((path, *judge(path, own)) for path in paths), key=lambda x: (-LEVELS.index(x[1]), x[0]))
    top = judged[0][1]
    print(f"risk: {top}. {ADVICE[top]}")
    count = ", ".join(f"{n} {level}" for level in reversed(LEVELS) if (n := sum(j[1] == level for j in judged)))
    print(f"{len(paths)} files: {count}")
    for path, level, why in judged[: a.limit]:
        print(f"  {level}: {path} ({why})")
    if len(judged) > a.limit:
        print(f"  {len(judged) - a.limit} more: use --limit")
    kinds = {why for _, _, why in judged}
    if "code" in kinds and "tests" not in kinds:
        print("note: it changes code and no tests")


main()
