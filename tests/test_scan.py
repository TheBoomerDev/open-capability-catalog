"""The scanner decides by rules that can be checked without a network."""
import json, sys, tempfile, unittest, urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import scan_github as g


def repo(name, stars, pushed="2026-12-01", about=""):
    return {"name": name, "stars": stars, "pushed": pushed, "about": about}


def skill(text="a", about="Checks the timetable of a bus before it is published", **k):
    return {"path": "SKILL.md", "sha256": text, "words": 500, "name": "x", "about": about, "licence": "", "signals": [], **k}


class Tests(unittest.TestCase):
    def test_the_list_goes_past_a_thousand_and_resumes(self):
        world = [{"full_name": f"o/r{i}", "stargazers_count": 5000 - i // 3} for i in range(2600)]

        def fetch(url):
            q = urllib.parse.parse_qs(urllib.parse.urlparse(url).query)
            roof = q["q"][0].rpartition("..")[2]
            hits = [x for x in world if not roof.isdigit() or x["stargazers_count"] <= int(roof)][:1000]
            n = int(q["page"][0])
            return json.dumps({"items": hits[(n - 1) * 100:n * 100]}).encode()

        with tempfile.TemporaryDirectory() as t:
            self.assertEqual(len(g.listing(Path(t), 1500, fetch, lambda s: None)), 1500)
            found = g.listing(Path(t), 2500, fetch, lambda s: None)
            self.assertEqual(list(found), [f"o/r{i}" for i in range(2500)])
            self.assertEqual(len(g.rows(Path(t) / "repositories.jsonl")), 2500)

    def test_every_repository_gets_a_reason(self):
        t = lambda r: g.triage(r, {"a/source"}, {"a/seen"})
        self.assertEqual(t(repo("A/source", 9)), (False, "already a source"))
        self.assertEqual(t(repo("a/seen", 9)), (False, "examined before"))
        self.assertEqual(t(repo("a/old", 9, "2024-01-01")), (False, "no changes since the format exists"))
        self.assertTrue(t(repo("a/new", 9))[0])

    def test_a_copy_belongs_to_its_author(self):
        """A famous collection does not take the place of the author, however many stars it has."""
        looked = [{**repo("big/awesome-skills", 9000), "licence": "MIT", "skills": [skill("same")]}, {**repo("ana/bus", 40), "licence": "MIT", "skills": [skill("same"), skill("pinned"), skill("b", signals=["credential reading"]), skill("c", about="Short"), skill("d", licence="Proprietary")]}]
        found = {(r["name"], s["sha256"]): v for r, s, v in g.sift(looked, {"pinned"}, {})}
        self.assertEqual(found["big/awesome-skills", "same"], "copy of ana/bus")
        self.assertEqual([found["ana/bus", k] for k in ("same", "pinned", "b", "c", "d")], ["candidate", "already here", "risk signals", "no useful description", "terms that are not open"])

    def test_a_line_half_written_is_not_read(self):
        with tempfile.TemporaryDirectory() as t:
            f = Path(t) / "x.jsonl"
            f.write_text('{"a": 1}\n{"a": ', "utf-8")
            self.assertEqual(g.rows(f), [{"a": 1}])

    def test_it_approves_nothing(self):
        text = (ROOT / "tools/scan_github.py").read_text("utf-8")
        for file in ("approved.json", "TRUST"):
            self.assertNotIn(file, text)


if __name__ == "__main__":
    unittest.main()
