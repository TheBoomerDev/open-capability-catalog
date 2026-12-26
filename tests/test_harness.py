"""The linked harness: installed apart, at one commit, without overwriting anything. No network."""
import json, os, re, subprocess, sys, tempfile, unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import harness

# Same answers as Savia2 to the only two commands the installer uses.
STUB = '''#!/usr/bin/env python3
import json, os, sys
f = os.environ["STUB_STATE"]
state = json.load(open(f)) if os.path.exists(f) else {"source": "none"}
if sys.argv[1:4] == ["component", "use", "catalog"]:
    state = {"source": "path", "edition": "e%d" % (int(state.get("edition", "e0")[1:]) + 1), "repo": sys.argv[5]}
    json.dump(state, open(f, "w"))
print(json.dumps({"catalog": state}))
'''


def git(*a):
    return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com", "-c", "commit.gpgsign=false", *map(str, a)],
                          check=True, text=True, capture_output=True).stdout.strip()


@unittest.skipIf(os.name == "nt", "the harness needs Linux or macOS")
class Harness(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory(); self.addCleanup(d.cleanup)
        self.d = Path(d.name).resolve(); self.repo = self.d / "origin"; self.at = self.d / "home/savia2"
        self.repo.mkdir(); git("init", "-q", "-b", "main", self.repo)
        (self.repo / "savia").write_text(STUB); (self.repo / "savia").chmod(0o755)
        self.first = self.commit("one"); self.state = self.d / "stub.json"
        self.link = self.d / "link.json"; self.point(self.first)
        for p in (patch.object(harness, "LINK", self.link), patch.object(harness, "DATA", self.d / "data"),
                  patch.dict(os.environ, {"STUB_STATE": str(self.state)})):
            p.start(); self.addCleanup(p.stop)

    def commit(self, text):
        (self.repo / "note").write_text(text); git("-C", self.repo, "add", "."); git("-C", self.repo, "commit", "-qm", text)
        return git("-C", self.repo, "rev-parse", "HEAD")

    def point(self, commit):
        self.link.write_text(json.dumps({"name": "Stub", "repository": str(self.repo), "commit": commit, "python": "3.0"}))

    def head(self):
        return git("-C", self.at, "rev-parse", "HEAD")

    def test_installs_the_linked_commit_and_joins(self):
        self.commit("two")  # the repository moves on; the link does not
        out = harness.install(self.at)
        self.assertIn("installed", out); self.assertEqual(self.head(), self.first)
        self.assertEqual(json.loads(self.state.read_text())["repo"], str(ROOT))
        self.assertEqual(sorted(p.name for p in self.at.parent.iterdir()), ["savia2"])
        self.assertIn("already there", harness.install(self.at))

    def test_moves_forward_and_never_back(self):
        harness.install(self.at); two = self.commit("two"); self.point(two)
        self.assertIn("updated", harness.install(self.at)); self.assertEqual(self.head(), two)
        self.point(self.first)
        self.assertIn("newer", harness.install(self.at)); self.assertEqual(self.head(), two)

    def test_never_overwrites(self):
        other = self.d / "mine"; other.mkdir(); (other / "a").write_text("a")
        with self.assertRaisesRegex(harness.Problem, "something else"):
            harness.install(other)
        self.assertEqual([p.name for p in other.iterdir()], ["a"])
        harness.install(self.at); (self.at / "note").write_text("my change"); self.point(self.commit("two"))
        with self.assertRaisesRegex(harness.Problem, "changes of yours"):
            harness.install(self.at)
        self.assertEqual((self.at / "note").read_text(), "my change"); self.assertEqual(self.head(), self.first)
        with self.assertRaisesRegex(harness.Problem, "outside the catalogue"):
            harness.install(ROOT / "x")

    def test_failed_download_leaves_nothing(self):
        for change in ({"commit": "0" * 40}, {"repository": str(self.d / "absent")}):
            self.link.write_text(json.dumps({**json.loads(self.link.read_text()), **change}))
            with self.assertRaises(harness.Problem):
                harness.install(self.at)
            self.assertEqual(list(self.at.parent.iterdir()), [])

    def test_keeps_the_catalogue_the_person_chose(self):
        chosen = {"source": "managed", "edition": "e7"}; self.state.write_text(json.dumps(chosen))
        self.assertIn("keeps the catalogue", harness.install(self.at))
        self.assertEqual(json.loads(self.state.read_text()), chosen)

    def test_update_hands_over_only_its_own_edition(self):
        self.assertEqual(harness.refresh(), "")
        harness.install(self.at)
        self.assertIn("uses it already", harness.refresh())
        other = {"source": "path", "edition": "e50", "repo": "another copy"}; self.state.write_text(json.dumps(other))
        self.assertEqual(harness.refresh(), ""); self.assertEqual(json.loads(self.state.read_text()), other)

    def test_link_is_exact(self):
        link = json.loads((ROOT / "capabilities/agents/harness/savia2/link.json").read_text("utf-8"))
        self.assertRegex(link["commit"], r"^[0-9a-f]{40}$"); self.assertTrue(link["repository"].startswith("https://github.com/"))
        self.assertTrue(re.fullmatch(r"3\.\d+", link["python"]))


if __name__ == "__main__":
    unittest.main()
