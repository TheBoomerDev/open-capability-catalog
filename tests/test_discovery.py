"""The discovery index: what this catalogue publishes, and what it would accept from another publisher."""
import hashlib
import json
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import capabilities as c  # noqa: E402
import discovery  # noqa: E402

PUBLISHED = ROOT / ".well-known/agent-skills/index.json"


def published():
    return json.loads(PUBLISHED.read_text("utf-8"))


class Published(unittest.TestCase):
    def test_the_published_index_is_what_a_client_accepts(self):
        """The promise of map/self.json. The rules are the ones the `skills` CLI applies to an index it reads."""
        index = published()
        self.assertEqual(index["$schema"], discovery.SCHEMA)
        self.assertEqual(discovery.problems(index), [])
        self.assertLessEqual(len(PUBLISHED.read_bytes()), discovery.MAX_INDEX_BYTES)
        caps = c.index()
        for s in index["skills"]:
            cap = caps[s["name"]]
            self.assertFalse(cap.get("remote") or cap.get("origin"), f"{s['name']} is not ours to republish")
            self.assertEqual(cap["status"], "active")

    def test_every_digest_is_the_file_that_is_published(self):
        for s in published()["skills"]:
            path = s["url"].split("/main/", 1)[1]
            data = (ROOT / path).read_bytes()
            self.assertEqual(s["digest"], "sha256:" + hashlib.sha256(data).hexdigest(), s["name"])

    def test_nothing_external_is_published(self):
        names = {s["name"] for s in published()["skills"]}
        external = {i for i, x in c.index().items() if x.get("remote") or x.get("origin")}
        self.assertFalse(names & external)

    def test_every_own_skill_with_instructions_is_published(self):
        """A Capability written here that has a SKILL.md travels; a tool is a program and waits for archives."""
        mine = {i for i, x in c.index().items()
                if not x.get("remote") and not x.get("origin") and x["status"] == "active" and x.get("entry") == "SKILL.md"}
        self.assertEqual({s["name"] for s in published()["skills"]}, mine)
        self.assertTrue(any(x["kind"] == "tool" for x in c.index().values()))


class Reading(unittest.TestCase):
    def good(self, **changes):
        one = {"name": "a-skill", "type": "skill-md", "description": "What it does and when to use it.",
               "url": "https://example.com/a-skill/SKILL.md", "digest": "sha256:" + "a" * 64}
        one.update(changes)
        return {"$schema": discovery.SCHEMA, "skills": [one]}

    def test_a_correct_index_is_read(self):
        index, entries = discovery.read(json.dumps(self.good()).encode())
        self.assertEqual(entries[0]["name"], "a-skill")
        self.assertEqual(index["$schema"], discovery.SCHEMA)

    def test_the_legacy_index_is_not_read(self):
        with self.assertRaises(ValueError):
            discovery.read(json.dumps({"skills": [{"name": "a", "description": "b", "files": ["SKILL.md"]}]}).encode())

    def test_a_bad_digest_or_name_is_refused(self):
        for changes in ({"digest": "sha256:abc"}, {"digest": "md5:" + "a" * 32}, {"name": "A-Skill"},
                        {"name": "two--hyphens"}, {"name": "-edge"}, {"type": "program"},
                        {"description": ""}, {"description": "x" * 1025}, {"url": ""}):
            with self.subTest(**changes), self.assertRaises(ValueError):
                discovery.read(json.dumps(self.good(**changes)).encode())

    def test_an_index_that_is_too_large_is_refused(self):
        big = json.dumps(self.good()).encode() + b" " * discovery.MAX_INDEX_BYTES
        with self.assertRaises(ValueError):
            discovery.read(big)

    def test_a_repeated_name_is_refused(self):
        index = self.good()
        index["skills"] = [index["skills"][0], dict(index["skills"][0])]
        with self.assertRaises(ValueError):
            discovery.read(json.dumps(index).encode())


if __name__ == "__main__":
    unittest.main()


class ReadingASite(unittest.TestCase):
    """The importer that reads another publisher's index. The network is not touched here."""

    def setUp(self):
        sys.path.insert(0, str(ROOT / "tools"))
        import import_wellknown
        self.imp = import_wellknown

    def test_only_https_is_read(self):
        with self.assertRaises(ValueError):
            self.imp.get("http://example.com/.well-known/agent-skills/index.json", 10)

    def test_a_file_that_is_not_the_declared_one_is_refused(self):
        entry = {"name": "a-skill", "type": "skill-md", "description": "What it does.",
                 "url": "https://example.com/a-skill/SKILL.md", "digest": "sha256:" + "b" * 64}
        with self.assertRaises(ValueError):
            self.imp.look(entry, "https://example.com/.well-known/agent-skills/index.json",
                          fetch=lambda url, limit: b"# Another skill\n")

    def test_a_file_that_matches_its_digest_is_read(self):
        data = b"---\nname: a-skill\ndescription: What it does and when to use it, at some length.\n---\n\nSteps.\n"
        entry = {"name": "a-skill", "type": "skill-md", "description": "What it does.",
                 "url": "https://example.com/a-skill/SKILL.md",
                 "digest": "sha256:" + hashlib.sha256(data).hexdigest()}
        found = self.imp.look(entry, "https://example.com/.well-known/agent-skills/index.json",
                              fetch=lambda url, limit: data)
        self.assertEqual(found["id"], "a-skill")
        self.assertEqual(found["signals"], [])

    def test_an_archive_is_left_for_later(self):
        entry = {"name": "a-skill", "type": "archive", "description": "What it does.",
                 "url": "https://example.com/a-skill.tar.gz", "digest": "sha256:" + "c" * 64}
        with self.assertRaises(ValueError):
            self.imp.look(entry, "https://example.com/.well-known/agent-skills/index.json")

    def test_what_is_read_is_only_a_proposal(self):
        """Nothing becomes usable without a person: the proposal says so in as many words."""
        text = (ROOT / "tools/import_wellknown.py").read_text("utf-8")
        self.assertIn("sources/approved.json", text)
        self.assertIn("proposed:", text)
