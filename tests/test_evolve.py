import hashlib, json, os, subprocess, sys, tempfile, unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import capabilities as c, evolve as e

FIX = dict(intention="fix the payments bug", jobs=["debug intermittent error"], pick=["debug-root-cause"], done_when="the case passes")
SLIDES = dict(jobs=["make a slide deck for the board"], pick=["make-presentations"])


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
        second = self.go(intention="show the results", **SLIDES)
        self.assertIn("Stop following: debug-root-cause", second)
        self.assertEqual(self.active(), ["make-presentations"])
        self.assertIn("already serves", self.go(intention="show the results", **SLIDES))

    def test_add_keeps_what_is_active(self):
        self.go()
        self.go(intention="", add=True, **SLIDES)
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
        self.go(), self.go(intention="other", jobs=["review a pull request"], pick=[]), e.loaded("review-code", self.project)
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
        self.go(), self.go(intention="show the results", **SLIDES)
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
        text = self.go(jobs=["debug intermittent error", "make a slide deck for the board"], pick=["debug-root-cause", "make-presentations"], budget=800)
        self.assertEqual(self.active(), ["debug-root-cause"])
        self.assertIn("Does not fit now: make-presentations", text)
        with self.assertRaisesRegex(c.Failure, "saturate"):
            self.go(jobs=[f"job {n}" for n in range(5)], pick=[])

    def test_says_when_nothing_fits(self):
        text = self.go(jobs=["zxqv wkjh"], pick=[])
        self.assertEqual(self.active(), [])
        self.assertIn("? ", text)
        self.assertIn("zxqv wkjh", e.gaps())

    def test_the_program_finds_and_the_model_chooses(self):
        """Certain ones enter alone. The rest is shown, a line per candidate, and chosen with a number and a letter."""
        text = self.go(jobs=["review a pull request", "write regression tests"], pick=[])
        self.assertEqual(self.active(), ["review-code"])
        line = next(x for x in text.split("\n") if " test-first (" in x)
        self.assertRegex(line, r"^   1[a-d] test-first \(~\d+.*\): \S")
        self.go(intention="", jobs=[], add=True, pick=[line.split()[0]])
        self.assertEqual(self.active(), ["review-code", "test-first"])
        self.assertEqual(e.current(self.project)["gaps"], [])
        with self.assertRaisesRegex(c.Failure, "no such candidate"):
            self.go(intention="", jobs=[], add=True, pick=["7a"])

    def test_the_right_one_is_in_sight(self):
        """Over goals with several jobs. A floor, not a goal."""
        jobs = [j for g in json.loads((ROOT / "tests/data/goals.json").read_text("utf-8")) for j in g["jobs"]]
        seen = alone = right = 0
        for job, good in jobs:
            options, sure, _ = e.slate(job, set(), {})
            hit = [x["id"].startswith(tuple(good)) for x in options]
            seen, alone, right = seen + any(hit), alone + sure, right + (sure and hit[0])
        self.assertGreaterEqual(seen / len(jobs), .8)
        self.assertGreaterEqual(right / max(alone, 1), .85)

    def test_a_right_one_in_sight_over_jobs_judged_blind(self):
        """Grades by a judge that did not know where each method came from: 2 serves, 1 helps in part, 0 does not. What
        nobody has judged does not count as right. A floor, not a goal."""
        seen = 0
        for g in json.loads((ROOT / "tests/data/jobs.json").read_text("utf-8")):
            for j in g["jobs"]:
                options, *_ = e.slate(j["job"], set(), {}, field=c.fields(j["field"]))
                seen += any(j["grades"].get(x["id"]) == 2 for x in options)
        self.assertGreaterEqual(seen, 21)

    def test_what_nobody_covers_can_be_learned(self):
        """It offers the way to learn, and does not take it by itself."""
        out = self.go(intention="control a kiln", jobs=["engineering: operate the Zorblax 9000 kiln controller"], pick=[])
        self.assertIn("load --brief learn-a-missing-capability", out)
        self.assertEqual(self.active(), [])
        self.assertNotIn("learn-a-missing-capability", self.go())

    def test_a_method_and_its_tool_take_one_place(self):
        """The method in sight names its tool, and the place it leaves goes to something else."""
        options, *_ = e.slate("food labelling and allergens", set(), {})
        ids = [x["id"] for x in options]
        self.assertEqual(ids[0], "label-a-food-product")
        self.assertNotIn("calculate-nutrition-label", ids)
        self.assertIn("with the tool calculate-nutrition-label", e.card(ids[0], {}))

    def test_a_job_can_say_its_field(self):
        self.assertEqual(e.placed("education, health: write a care plan"), (("education", "health"), "write a care plan"))
        self.assertEqual(e.placed("fix this: it fails"), ((), "fix this: it fails"))
        law = lambda field: sum(x["domain"] == "law" for x in e.slate("write the letter", set(), {}, field=field)[0])
        self.assertGreater(law(("law",)), law(()))
        with self.assertRaisesRegex(c.Failure, "no field"):
            c.fields("cookery")

    def test_only_verified_failures_lower(self):
        """It is no longer decided alone, and it says so. It stays in sight: the one who chooses knows more."""
        job, usual = "review a pull request", "review-code"
        sure = lambda: e.slate(job, set(), e.experience())[1]
        self.assertTrue(sure())
        for witness, times in (("agent", 5), ("test", 3)):
            for n in range(times):
                self.go(intention=f"{witness} {n}", jobs=[job], pick=[usual])
                e.loaded(usual, self.project)
                e.outcome("fail", witness, self.project)
            if witness == "agent":
                self.assertEqual(e.experience(), {})
                self.assertTrue(sure())
        self.assertFalse(sure())
        self.assertRegex(self.go(jobs=[job], pick=[]), r"1a review-code \(.*has failed here before")
        e.forget("experience")
        self.assertTrue(sure())

    def test_what_serves_one_product_gives_way(self):
        tied = "tanstack-ai-debug-logging"
        self.assertTrue(c.foreign(tied, "debug intermittent error"))
        self.assertFalse(c.foreign(tied, "debug logging in TanStack AI"))
        self.assertIn(tied, [x["id"] for x in c.search("debug logging in TanStack AI", limit=3)])
        self.assertFalse(any(i.startswith(("media-", "privacy-", "practice-")) for i in c.products()))

    def test_a_narrow_trade_gives_way(self):
        """Hundreds of methods for whoever structures funds also speak of revenue: they wait to be asked for."""
        fund = next(i for i, x in c.index().items() if x["subdomain"] == "investment")
        self.assertTrue(c.foreign(fund, "decompose a revenue drop by channel"))
        self.assertFalse(c.foreign(fund, "compare two investment funds"))
        self.assertFalse(c.foreign("review-code", "decompose a revenue drop by channel"))

    def test_success_gives_nothing(self):
        job = "debug intermittent error"
        self.assertEqual(e.slate(job, set(), {"debug-root-cause": {"ok": 1000, "fail": 0}}), e.slate(job, set(), {}))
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

    def test_an_unconfirmed_source_is_marked(self):
        with mock.patch.object(c, "confirmed", lambda *a: False):
            self.assertRegex(self.go(jobs=["integrate Stripe payments"], pick=[]), r"stripe-\S+ \(.*unconfirmed source")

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
        self.assertIn("State 0 -> 1", run("evolve", "fix a bug", "--job", "software: debug intermittent error", "--pick", "debug-root-cause").stdout)
        self.assertNotIn("(not loaded)", (run("load", "--brief", "debug-root-cause"), run("self"))[1].stdout)
        self.assertEqual(run("evolve").returncode, 1)
        ask = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": "evolve", "arguments": {"action": "check"}}})
        r = subprocess.run([sys.executable, str(ROOT / "tools/capabilities.py"), "mcp"], cwd=self.project, env=env, input=ask + "\n", capture_output=True, text=True)
        self.assertIn("must leave", r.stdout)
        self.assertEqual(list(self.project.iterdir()), [])


if __name__ == "__main__":
    unittest.main()
