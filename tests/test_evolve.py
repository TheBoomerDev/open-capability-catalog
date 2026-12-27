import hashlib, json, os, subprocess, sys, tempfile, unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import capabilities as c, evolve as e

FIX = dict(intention="fix the payments bug", jobs=["debug intermittent error"], done_when="the case passes")


def tree(folder):
    return {str(p.relative_to(folder)): (p.lstat().st_mode, p.lstat().st_mtime_ns, hashlib.sha256(p.read_bytes()).hexdigest() if p.is_file() else "")
            for p in sorted(folder.rglob("*"))}


class Evolve(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.tmp = Path(t.name).resolve()
        self.project = self.tmp / "my project"
        self.project.mkdir()
        m = mock.patch.object(e, "HOME", self.tmp / "data/evolution")
        m.start()
        self.addCleanup(m.stop)

    def go(self, **k):
        return e.evolve(project=self.project, **{**FIX, **k})

    def active(self):
        return [a["id"] for a in e.current(self.project)["active"]]

    def test_moves_from_one_state_to_another(self):
        first = self.go()
        self.assertIn("State 0 -> 1", first)
        self.assertIn("load --brief debug-root-cause", first)
        self.assertLess(len(first), 1600)
        second = self.go(intention="show the results", jobs=["make a slide deck for the board"])
        self.assertIn("Stop following: debug-root-cause", second)
        self.assertEqual(self.active(), ["make-presentations"])
        self.assertIn("already serves", self.go(intention="show the results", jobs=["make a slide deck for the board"]))

    def test_add_keeps_what_is_active(self):
        self.go()
        self.go(intention="", jobs=["make a slide deck for the board"], add=True)
        self.assertEqual(self.active(), ["debug-root-cause", "make-presentations"])
        st = e.current(self.project)
        self.assertEqual((st["intention"], st["done_when"]), (FIX["intention"], FIX["done_when"]))

    def test_never_touches_the_project(self):
        git = lambda *a: subprocess.run(["git", "-C", str(self.project), "-c", "user.name=x", "-c", "user.email=x@x", *a], check=True, capture_output=True)
        git("init", "-q")
        for n, t in {"package.json": "{}", "AGENTS.md": "mine", "data.db": "precious", "src/a.py": "x = 1"}.items():
            (self.project / n).parent.mkdir(exist_ok=True)
            (self.project / n).write_text(t)
        git("add", "."), git("commit", "-qm", "x")
        (self.project / "src/a.py").write_text("x = 2  # not saved in git yet")
        before = tree(self.project)
        self.go(), self.go(intention="other", jobs=["review a pull request"]), e.loaded("review-code", self.project)
        e.check(self.project), e.outcome("fail", "test", self.project), e.undo(self.project), e.myself(project=self.project)
        self.go(dry=True), e.forget("project", self.project), e.forget("all", self.project)
        self.assertEqual(tree(self.project), before)

    def test_refuses_to_write_elsewhere(self):
        for p in (self.project / "x", e.HOME / "../../x", Path("/tmp/x"), e.HOME):
            with self.assertRaisesRegex(c.Failure, "only writes"):
                e.own(p)
        e.HOME.mkdir(parents=True)
        (e.HOME / "link").symlink_to(self.project)
        with self.assertRaisesRegex(c.Failure, "only writes"):
            e.save(e.HOME / "link/x.json", {})

    def test_undo(self):
        self.go(), self.go(intention="show the results", jobs=["make a slide deck for the board"])
        self.assertIn("Follow again: debug-root-cause", e.undo(self.project))
        self.assertEqual(self.active(), ["debug-root-cause"])
        e.undo(self.project)
        self.assertEqual(self.active(), [])
        with self.assertRaisesRegex(c.Failure, "no previous"):
            e.undo(self.project)

    def test_plan_changes_nothing(self):
        self.assertIn("nothing has changed", self.go(dry=True))
        self.assertFalse(e.HOME.exists())

    def test_respects_the_budget(self):
        text = self.go(jobs=["debug intermittent error", "make a slide deck for the board"], budget=800)
        self.assertEqual(self.active(), ["debug-root-cause"])
        self.assertIn("Does not fit now: make-presentations", text)
        with self.assertRaisesRegex(c.Failure, "saturate"):
            self.go(jobs=["a job"] * 5)

    def test_says_when_nothing_fits(self):
        text = self.go(jobs=["zxqv wkjh"])
        self.assertEqual(self.active(), [])
        self.assertIn("? ", text)
        self.assertIn("zxqv wkjh", e.gaps())

    def test_close_calls_show_the_alternatives(self):
        """The chosen one is named, and so is what it was close to, so the person can pick another."""
        text = self.go(jobs=["write regression tests"])
        self.assertRegex(text, r"\+ test-first .* or: \S")

    def test_the_right_one_is_in_sight(self):
        """Over goals with several jobs. A floor, not a goal."""
        jobs = [j for g in json.loads((ROOT / "tests/data/goals.json").read_text("utf-8")) for j in g["jobs"]]
        seen = 0
        for job, right in jobs:
            cap, others, _ = e.choose(job, set(), set(), {})
            seen += any(x["id"].startswith(tuple(right)) for x in [cap, *others] if x)
        self.assertGreaterEqual(seen / len(jobs), .75)

    def test_in_a_close_call_the_one_that_fits_wins(self):
        self.go(jobs=["debug intermittent error", "write regression tests"])
        self.assertEqual(self.active(), ["debug-root-cause", "test-first"])

    def test_only_verified_failures_lower(self):
        job = "write regression tests"
        first = lambda: e.choose(job, set(), set(), e.experience())[0]["id"]
        usual = first()
        for witness, times in (("agent", 5), ("test", 3)):
            for n in range(times):
                self.go(intention=f"{witness} {n}", jobs=[job])
                e.loaded(usual, self.project)
                e.outcome("fail", witness, self.project)
            if witness == "agent":
                self.assertEqual(e.experience(), {})
                self.assertEqual(first(), usual)
        self.assertNotEqual(first(), usual)
        e.forget("experience")
        self.assertEqual(first(), usual)

    def test_a_failed_one_with_no_good_replacement_says_so(self):
        cap, others, why = e.choose("debug intermittent error", set(), set(), {"debug-root-cause": {"ok": 0, "fail": 3}})
        self.assertEqual(cap["id"], "debug-root-cause")
        self.assertTrue(others)
        self.assertIn("has failed here before", why)

    def test_a_smaller_one_takes_the_place_of_one_that_does_not_fit(self):
        job = "find where secrets are used"
        near = e.within_reach(job)
        small = min(near, key=e.cost)
        self.assertGreater(len(near), 1)
        with mock.patch.object(e, "cost", lambda x: 10 if x["id"] == small["id"] else 9000), \
             mock.patch.object(e, "choose", lambda *a, **k: (next(x for x in near if x is not small), [], "")):
            _, state, notes = e.plan(self.project, "goal", [job])
        self.assertEqual([a["id"] for a in state["active"]], [small["id"]])
        self.assertIn("takes its place", " ".join(notes))

    def test_a_gap_says_what_each_candidate_is_for(self):
        with mock.patch.object(e, "choose", lambda *a, **k: (None, [c.index()["scan-secrets"]], "weak match")):
            _, state, notes = e.plan(self.project, "goal", ["something odd"])
        text = e.report({"revision": 0, "active": []}, {**state, "revision": 0}, notes, False)
        self.assertIn("scan-secrets (~", text)
        self.assertIn("--pick", text)

    def test_what_serves_one_product_gives_way(self):
        tied = "tanstack-ai-debug-logging"
        self.assertTrue(c.foreign(tied, "debug intermittent error"))
        self.assertFalse(c.foreign(tied, "debug logging in TanStack AI"))
        self.assertIn(tied, [x["id"] for x in c.search("debug logging in TanStack AI", limit=3)])
        self.assertFalse(any(i.startswith(("media-", "privacy-", "practice-")) for i in c.products()))

    def test_success_gives_nothing(self):
        many = {"debug-root-cause": {"ok": 1000, "fail": 0}}
        plain = e.choose("review a pull request", set(), set(), {})[0]["id"]
        self.assertEqual(e.choose("review a pull request", set(), set(), many)[0]["id"], plain)
        remote = next(x for x in c.index().values() if x.get("remote"))
        with mock.patch.object(c, "confirmed", lambda *a: False):
            e.save(e.HOME / "experience.json", {remote["id"]: {"ok": 1000, "fail": 0}})
            self.assertFalse(e.ready(remote))

    def test_outcome_needs_something_loaded_and_counts_once(self):
        self.go()
        with self.assertRaisesRegex(c.Failure, "nothing active was loaded"):
            e.outcome("ok", "person", self.project)
        self.assertIn("never loaded", e.check(self.project))
        e.loaded("debug-root-cause", self.project)
        self.assertIn("Never:", e.check(self.project))
        e.outcome("ok", "person", self.project)
        with self.assertRaisesRegex(c.Failure, "already noted"):
            e.outcome("ok", "person", self.project)

    def test_unconfirmed_source_gives_way(self):
        with mock.patch.object(c, "confirmed", lambda *a: False):
            self.go(jobs=["integrate Stripe payments"])
            for a in e.current(self.project)["active"]:
                if c.index()[a["id"]].get("remote"):
                    self.assertIn("Unconfirmed source", self.go(jobs=["integrate Stripe payments"], dry=True))

    def test_damaged_state_does_not_break_it(self):
        self.go()
        f = e.folder(self.project)
        for text in ("{", "[]", '"x"', ""):
            (f / "state.json").write_text(text)
            self.assertEqual(self.active(), [])
        self.assertIn("State 0 -> 1", self.go())

    def test_private_files(self):
        if os.name == "posix":
            self.go()
            self.assertEqual({oct(p.stat().st_mode & 0o777) for p in e.HOME.rglob("*.json")}, {"0o600"})

    def test_each_project_has_its_state(self):
        self.go()
        other = self.tmp / "other"
        other.mkdir()
        self.assertEqual(e.current(other)["active"], [])

    def test_portrait_matches_the_code(self):
        self.assertEqual(e.drift(), [])
        with mock.patch.dict(e.ANATOMY["organs"]["will"], uses=[]):
            self.assertTrue(any("does not say so" in x for x in e.drift()))
        with mock.patch.dict(e.ANATOMY["organs"]["senses"], commands=["fly"]):
            self.assertIn("command fly does not exist", e.drift())

    def test_self(self):
        text = e.myself(project=self.project)
        self.assertLess(len(text), 1400)
        self.assertIn("I cannot see", text)
        self.assertIn("Promises", e.myself("will"))
        with self.assertRaises(c.Failure):
            e.myself("soul")

    def test_from_the_client(self):
        env = {**os.environ, "CAPABILITY_DATA": str(self.tmp / "d")}
        run = lambda *a: subprocess.run([sys.executable, str(ROOT / "tools/capabilities.py"), *a], cwd=self.project, env=env, capture_output=True, text=True)
        self.assertIn("State 0 -> 1", run("evolve", "fix a bug", "--job", "debug intermittent error").stdout)
        self.assertNotIn("(not loaded)", (run("load", "--brief", "debug-root-cause"), run("self"))[1].stdout)
        self.assertEqual(run("evolve").returncode, 1)
        ask = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": "evolve", "arguments": {"action": "check"}}})
        r = subprocess.run([sys.executable, str(ROOT / "tools/capabilities.py"), "mcp"], cwd=self.project, env=env, input=ask + "\n", capture_output=True, text=True)
        self.assertIn("must leave", r.stdout)
        self.assertEqual(list(self.project.iterdir()), [])


if __name__ == "__main__":
    unittest.main()
