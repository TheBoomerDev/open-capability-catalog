"""Brings the linked harness: a small folder of its own, at the commit this catalogue reviewed.

The harness lives in its repository and only its address and commit are kept here. Installing means
cloning it apart and telling it to use this catalogue. No project and no global configuration changes,
and what the person already has in that folder is never overwritten.
"""
import json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LINK = ROOT / "capabilities/agents/harness/savia2/link.json"
DATA = Path(os.environ.get("CAPABILITY_DATA") or Path.home() / ".capability-catalog").expanduser().absolute()


class Problem(Exception):
    """Something the person has to know or solve. Nothing was left half done."""


def git(*args, check=True):
    r = subprocess.run(["git", *map(str, args)], text=True, capture_output=True, env={**os.environ, "GIT_TERMINAL_PROMPT": "0"})
    if check and r.returncode:
        raise Problem((r.stderr.strip().splitlines() or ["git failed"])[-1])
    return r.stdout.strip() if r.returncode == 0 else None


def needs(link):
    if os.name == "nt":
        raise Problem("it needs Linux or macOS; on Windows, run it inside WSL")
    if not shutil.which("git"):
        raise Problem("git is not installed")
    wanted = tuple(map(int, link["python"].split(".")))
    r = subprocess.run(["python3", "-c", "import sys; print(*sys.version_info[:2])"], text=True, capture_output=True) if shutil.which("python3") else None
    if not r or r.returncode or tuple(map(int, r.stdout.split())) < wanted:
        raise Problem(f"`python3` must be {link['python']} or later")


def same(a, b):
    plain = lambda u: re.sub(r"(\.git)?/?$", "", u.lower())
    return plain(a) == plain(b)


def fetch(link, target):
    """Clone apart and move into place only when the exact commit is there."""
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".harness-", dir=target.parent) as tmp:
        copy = Path(tmp) / "copy"
        if git("clone", "-q", link["repository"], copy, check=False) is None:
            raise Problem(f"{link['repository']} could not be downloaded: it is private for you, or there is no network")
        if git("-C", copy, "reset", "-q", "--hard", link["commit"], check=False) is None or git("-C", copy, "rev-parse", "HEAD") != link["commit"]:
            raise Problem("the linked commit is not in the repository")
        if target.exists():
            target.rmdir()  # only an empty folder gets here
        copy.rename(target)
    return "installed"


def advance(link, target):
    """A copy that is already there: move it forward if that loses nothing, otherwise leave it."""
    origin = git("-C", target, "remote", "get-url", "origin", check=False) if (target / ".git").exists() else None
    if not origin or not same(origin, link["repository"]):
        raise Problem(f"{target} already exists and is something else; choose another folder with --dir")
    if git("-C", target, "rev-parse", "HEAD") == link["commit"]:
        return "already there"
    known = lambda: git("-C", target, "cat-file", "-e", link["commit"], check=False) is not None
    if not known():
        git("-C", target, "fetch", "-q", "origin")
    if known() and git("-C", target, "merge-base", "--is-ancestor", link["commit"], "HEAD", check=False) is not None:
        return "yours is newer; left as it is"
    if git("-C", target, "status", "--porcelain"):
        raise Problem(f"{target} has changes of yours; left as it is")
    if git("-C", target, "merge", "-q", "--ff-only", link["commit"], check=False) is None:
        raise Problem(f"{target} has commits of its own; left as it is")
    return "updated"


def call(target, *args):
    r = subprocess.run([str(target / "savia"), *args], text=True, capture_output=True, cwd=target, timeout=300)
    try:
        data = json.loads(r.stdout)
    except ValueError:
        data = None
    if r.returncode or not isinstance(data, dict):
        raise Problem("the harness did not answer: " + ((r.stderr or r.stdout).strip()[-400:] or "no output"))
    return data


def record(value=None):
    p = DATA / "harness.json"
    if value is not None:
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(value, indent=1) + "\n", "utf-8")
        return value
    try:
        data = json.loads(p.read_text("utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def join(target):
    """Use this catalogue, unless the person already chose another one."""
    now, before = call(target, "component", "status").get("catalog", {}), record()
    ours = now.get("source") == "path" and before.get("edition") == now.get("edition")
    if now.get("source", "none") != "none" and not ours:
        return False
    after = call(target, "component", "use", "catalog", "--repo", str(ROOT))["catalog"]
    record({"folder": str(target), "edition": after["edition"]})
    return True


def refresh():
    """After updating the catalogue: the harness rehearses the new edition, if it was using this copy."""
    folder = record().get("folder")
    if not folder or not (Path(folder) / "savia").is_file():
        return ""
    try:
        return f" The harness in {folder} uses it already." if join(Path(folder)) else ""
    except (Problem, OSError, KeyError, subprocess.TimeoutExpired) as e:
        return f" The harness in {folder} did not take it: {e}"


def state_folder():
    chosen = os.environ.get("SAVIA2_HOME")
    return Path(chosen).expanduser() if chosen else Path(os.environ.get("XDG_STATE_HOME") or Path.home() / ".local/state") / "savia2"


def install(folder=None):
    link = json.loads(LINK.read_text("utf-8"))
    needs(link)
    target = Path(folder or Path.home() / "savia2").expanduser().absolute()
    if target == ROOT or ROOT in target.parents:
        raise Problem("choose a folder outside the catalogue")
    if target.exists() and not target.is_dir():
        raise Problem(f"{target} is a file")
    done = advance(link, target) if target.exists() and any(target.iterdir()) else fetch(link, target)
    joined = join(target)
    q = lambda p: '"' + str(p) + '"'
    lines = [f"{link['name']} {done}: {target}",
             "It uses this catalogue." if joined else "It keeps the catalogue you had chosen for it.", "",
             "Start it (the first time it asks where to keep its memory, how to update and which project):",
             f"  Claude Code   cd {q(target)} && ./savia        then ./savia open",
             f"  Codex         codex -C {q(target)} --add-dir {q(state_folder())} --add-dir YOUR_PROJECT",
             f"  Another CLI   open it in {target}; it reads AGENTS.md. Let it write in {state_folder()} and in your project",
             "", "Do not run `connect` for the same work: the harness already searches this catalogue."]
    return "\n".join(lines)


if __name__ == "__main__":
    try:
        print(install(*sys.argv[1:2]))
    except (Problem, OSError) as e:
        sys.exit(f"Error: {e}")
