#!/usr/bin/env python3
"""Reads another publisher's discovery index and proposes what to adopt from it.

The git importer ties what it brings to a commit. A site has no commit, so the digest in the index does that job:
what is fetched must hash to what the index says, and what is adopted is recorded with that digest. Everything else
is the same contract — a licence that allows redistribution, a description worth reading, risk signals read by a
person — and the last word is still a person's: this writes a proposal into `sources/wellknown.json`, and only
`sources/approved.json`, which a person merges, makes a source usable.

  python tools/import_wellknown.py https://example.com            # look at what a site publishes
  python tools/import_wellknown.py https://example.com --propose  # write the proposal

Reads over the network, so only the maintainer runs it. The client never fetches an index by itself.
"""
import argparse
import hashlib
import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import discovery  # noqa: E402
from import_external import exclusions, frontmatter, slug  # noqa: E402
from signals import SIGNALS  # noqa: E402

PROPOSALS = ROOT / "sources/wellknown.json"
PATHS = (".well-known/agent-skills/index.json", ".well-known/skills/index.json")
MAX_SKILL_BYTES = 256 * 1024
AGENT = "open-capability-catalog (+https://github.com/gonzalezpazmonica/open-capability-catalog)"


def get(url, limit):
    """The bytes of a URL, up to a limit. https only: an index served over http proves nothing about its publisher."""
    if urllib.parse.urlparse(url).scheme != "https":
        raise ValueError(f"not https: {url}")
    request = urllib.request.Request(url, headers={"User-Agent": AGENT, "Accept": "application/json, text/markdown, */*"})
    with urllib.request.urlopen(request, timeout=30) as response:  # noqa: S310 - the scheme is checked above
        data = response.read(limit + 1)
    if len(data) > limit:
        raise ValueError(f"over {limit} bytes: {url}")
    return data


def find(site):
    """(url, index, entries) of the first discovery index the site serves, as a client would probe for it."""
    base = site if site.endswith("/") else site + "/"
    tried = []
    for path in PATHS:
        url = urllib.parse.urljoin(base, path)
        try:
            data = get(url, discovery.MAX_INDEX_BYTES)
        except (urllib.error.URLError, OSError, ValueError) as e:
            tried.append(f"{url}: {e}")
            continue
        index, entries = discovery.read(data)
        return url, index, entries
    raise SystemExit("No index this catalogue reads:\n  " + "\n  ".join(tried))


def look(entry, index_url, fetch=None):
    """What the entry promises and what its file actually is. Raises when the digest does not match."""
    if entry["type"] != "skill-md":
        raise ValueError("an archive: this importer takes one SKILL.md per entry")
    url = urllib.parse.urljoin(index_url, entry["url"])
    data = (fetch or get)(url, MAX_SKILL_BYTES)
    got = "sha256:" + hashlib.sha256(data).hexdigest()
    if got != entry["digest"]:
        raise ValueError(f"the file is not the one the index declares ({got})")
    text = data.decode("utf-8", "replace")
    head = frontmatter(text)
    signals = sorted(name for name, rx in SIGNALS.items() if rx.search(text))
    purpose = " ".join(str(head.get("description") or entry["description"]).split())
    return {"url": url, "digest": entry["digest"], "bytes": len(data), "license": head.get("license"),
            "purpose": purpose, "exclusions": exclusions(purpose), "signals": signals,
            "id": slug(entry["name"]), "name": head.get("name") or entry["name"]}


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("site", help="the site to probe, such as https://example.com")
    a.add_argument("--propose", action="store_true", help="write the proposal into sources/wellknown.json")
    a.add_argument("--limit", type=int, default=50, help="how many entries to look at")
    o = a.parse_args()
    index_url, index, entries = find(o.site)
    print(f"{index_url}: {len(entries)} entries, schema {index.get('$schema', '0.1.0 (legacy)')}")
    taken, left = {}, []
    for entry in entries[:o.limit]:
        try:
            found = look(entry, index_url)
        except (urllib.error.URLError, OSError, ValueError) as e:
            left.append(f"{entry['name']}: {e}")
            continue
        if len(found["purpose"]) < 40:
            left.append(f"{entry['name']}: no useful description")
            continue
        taken[found["id"]] = found
        mark = " · signals: " + ", ".join(found["signals"]) if found["signals"] else ""
        print(f"  {found['id']} ({found['license'] or 'licence not declared'}, {found['bytes']} bytes){mark}")
    for line in left:
        print(f"  left out · {line}")
    if not o.propose:
        print("\nNothing written. Add --propose to record it; a person still has to approve the source.")
        return
    proposals = json.loads(PROPOSALS.read_text("utf-8")) if PROPOSALS.is_file() else {}
    proposals[o.site] = {"index": index_url, "read": sorted(taken), "skills": taken,
                         "state": "proposed: no licence checked by a person, nothing adopted yet"}
    PROPOSALS.write_text(json.dumps(dict(sorted(proposals.items())), ensure_ascii=False, indent=1) + "\n", "utf-8")
    print(f"\nWritten to {PROPOSALS.relative_to(ROOT)}. A person reads the licences and the signals, then decides.")


if __name__ == "__main__":
    main()
