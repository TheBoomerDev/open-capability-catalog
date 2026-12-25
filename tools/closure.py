"""Dependency closure inside a shared pool. Standard library only."""
import functools, posixpath, re
from pathlib import Path

PATH = re.compile(r"[\w@.~-]*(?:/[\w@.+-]+)+\.[A-Za-z0-9]{1,6}|[\w-]+\.(?:sh|py|md|json|ya?ml|js|mjs|ts)")
TEXT = (".sh", ".py", ".md", ".json", ".yaml", ".yml", ".js", ".mjs", ".ts", ".toml")
ALIAS = ((".opencode/skills/", ".claude/skills/"), (".opencode/commands/", ".claude/commands/"),
         (".opencode/hooks/", ".claude/hooks/"), (".agents/skills/", ".claude/skills/"),
         (".opencode/docs/", "docs/"), (".opencode/scripts/", "scripts/"))


def canonical(path):
    path = posixpath.normpath(path)
    for a, b in ALIAS:
        if path.startswith(a):
            return b + path[len(a):]
    return path


class Pool:
    def __init__(self, root, files):
        self.root, self.files = Path(root), frozenset(files)

    @functools.lru_cache(None)
    def read(self, path):
        return (self.root / path).read_bytes()

    @functools.lru_cache(None)
    def references(self, path):
        """Pool files that `path_` mentions, from the root or relative to it."""
        if not path.endswith(TEXT) or (self.root / path).stat().st_size > 400_000:
            return frozenset()
        text, base, found = self.read(path).decode("utf-8", "replace"), posixpath.dirname(path), set()
        for m in set(PATH.findall(text)):
            m = m.lstrip("/@")
            for c in (canonical(m), canonical(posixpath.join(base, m))):
                if c in self.files and c != path:
                    found.add(c)
                    break
        return frozenset(found)

    def closure(self, entries):
        """The entries, what they cite and, starting from code, everything that code needs.

        Documents cited by other documents are not dragged in: they would pull in almost the whole pool.
        They are resolved on demand in the workspace.
        """
        seen, queue = set(entries), list(entries)
        while queue:
            f = queue.pop()
            if f.endswith(".md") and f not in entries:
                continue
            for r in self.references(f) - seen:
                seen.add(r)
                queue.append(r)
        return seen
