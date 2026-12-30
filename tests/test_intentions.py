"""From what a person says to the method the agent ends up following. Data and findings from an outside test."""
import json, os, shlex, subprocess, sys, tempfile, unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import capabilities as c, evolve as e, intent, professions

DATA = json.loads((ROOT / "tests/data/intentions.json").read_text("utf-8"))


class Reading(unittest.TestCase):
    def test_nothing_to_start_is_not_a_job(self):
        for text in DATA["idle"]:
            self.assertTrue(intent.idle(text), text)
            self.assertEqual(c.search(text), [], text)
            self.assertEqual(e.slate(text, set(), {})[0], [], text)
            self.assertEqual(c.hint(text), "", text)

    def test_a_farewell_starts_nothing(self):
        for text in ("Adiós", "hasta luego, gracias", "Goodbye!", "see you tomorrow", "Nos vemos"):
            self.assertEqual(c.search(text), [], text)
        self.assertFalse(intent.idle("write a farewell message for a colleague"))

    def test_a_real_request_is_never_taken_for_silence(self):
        groups = json.loads((ROOT / "tests/data/queries.json").read_text("utf-8"))
        asked = [x[0] for k, v in groups.items() if k != "note" for x in v if x[1]]
        asked += [x[k] for x in DATA["intentions"] for k in ("es", "en", "task_es", "task")]
        asked += ["Revisa la PR pero no la fusiones", "Review the PR but do not merge it", "No borres nada y arregla el login", "No arranca el servidor",
                  "No puedes entrar en la web", "I don't know why it fails", "No quiero perder los datos al migrar", "stop the service", "no hot water"]
        self.assertEqual([t for t in asked if intent.idle(t)], [])
        self.assertEqual(c.search("Revisa la PR pero no la fusiones")[0]["id"], "review-code")

    def test_what_not_to_do_is_not_the_errand(self):
        for text, want in {"Traduce al inglés «coste por ración», sin hacer cálculos.": "coste", "Non analices o CSV. Ponlle un nome ao ficheiro.": "analices",
                           "Só quero saber os ingredientes deste prato, non o seu custo.": "custo"}.items():
            self.assertNotIn(want, intent.core(text), text)
        for text in ("El botón «Enviar» no funciona", "No quiero perder datos, migra la tabla", "Revisa la PR pero no la fusiones"):
            self.assertEqual(intent.core(text), text)
        self.assertTrue(intent.idle("Non envíes a factura"))

    def test_whose_trade_it_is(self):
        """Their own trade is recognised; one they left, somebody else's or one they want to hire is not theirs."""
        right = 0
        for text, trade in DATA["trades"]:
            found = professions.detect(text)
            if trade is None:
                self.assertEqual(found, [], text)
                self.assertIn("somebody else's trade", professions.show(text), text)
            else:
                right += bool(found) and found[0][1] == trade
        self.assertGreaterEqual(right, 15)


class Finding(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.found = [[x["id"] for x in c.search(i["task"], limit=3, said=i["es"])] for i in DATA["intentions"]]

    def test_both_voices_find_more_than_either(self):
        """A floor, not a goal: the weight was chosen on this same sample."""
        first = sum(f[0] in i["right"] for f, i in zip(self.found, DATA["intentions"]) if f)
        self.assertGreaterEqual(first, 55)
        self.assertGreaterEqual(sum(bool({*f} & {*i["right"]}) for f, i in zip(self.found, DATA["intentions"])), 57)

    def test_the_program_decides_only_when_it_is_certain(self):
        """What it settles by itself is right; for the rest, the right one is among the candidates."""
        alone = right = seen = 0
        for i in DATA["intentions"]:
            options, sure, _ = e.slate(i["task"], set(), {}, i["es"])
            alone, right = alone + sure, right + (sure and options[0]["id"] in i["right"])
            seen += any(x["id"] in i["right"] for x in options)
        self.assertGreaterEqual(right / max(alone, 1), .9)
        self.assertGreaterEqual(seen, 57)



class Language(unittest.TestCase):
    """The catalogue is in English and the program cannot translate: it has to say so to whoever can."""

    def test_without_a_translator_it_still_finds(self):
        """The everyday words of map/glossary.json, only when what was said finds little. A floor, not a goal."""
        found = [([x["id"] for x in c.search(i["es"], limit=3)], i["right"]) for i in DATA["intentions"]]
        self.assertGreaterEqual(sum(f[0] in right for f, right in found if f), 42)
        self.assertGreaterEqual(sum(bool({*f} & {*right}) for f, right in found), 48)
        self.assertEqual([c.glossed(t) for t in ("arreglar una tubería", "limpiar xyzzy", "xyzzy")], ["fix pipe", "clean xyzzy", ""])

    def test_it_is_recognised(self):
        texts = json.loads((ROOT / "tests/data/intentions.json").read_text("utf-8"))["intentions"]
        self.assertGreaterEqual(sum(intent.not_english(x["es"]) for x in texts), 57)
        self.assertEqual([x[k] for x in texts for k in ("en", "task") if intent.not_english(x[k])], [])
        for text in ("la caldera no calienta", "o meu can non come", "ma chaudière ne marche pas", "meine Heizung ist kaputt", "ボイラーが動かない"):
            self.assertTrue(intent.not_english(text), text)

    def test_whoever_searches_is_told_before_the_results(self):
        mine = "la caldera no calienta"
        self.assertTrue(c.find(mine, limit=2).startswith("TRANSLATE FIRST"))
        self.assertIn(f'--said "{mine}"', c.find(mine, limit=2))
        self.assertNotIn("TRANSLATE", c.find("boiler fault finding", limit=2, said=mine))
        self.assertIn("! TRANSLATE FIRST", e.evolve("Fix it", jobs=[mine], dry=True))


class State(unittest.TestCase):
    COSTING = "Calculate restaurant recipe cost per serving with yield loss"

    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.tmp = Path(t.name).resolve()
        self.project = self.tmp / "p"
        self.project.mkdir()
        m = mock.patch.object(e, "HOME", self.tmp / "data/evolution")
        m.start()
        self.addCleanup(m.stop)

    def go(self, intention="Sales", **k):
        return e.evolve(intention, project=self.project, **k)

    def state(self):
        return e.current(self.project)

    def withdraw(self, ident):
        caps = {**c.index()}
        caps[ident] = {**caps[ident], "status": "withdrawn", "withdrawal": {"reason": "a test"}}
        m = mock.patch.object(c, "index", lambda: caps)
        m.start()
        self.addCleanup(m.stop)

    def test_the_right_one_waits_for_its_source(self):
        """Without the tool written here since, the case an outside test found: only the external one costs a recipe."""
        self.withdraw("cost-a-recipe")
        # How far ahead of the next one it is changes with what the catalogue holds, and it is not what this looks at.
        with mock.patch.object(c, "confirmed", lambda *a: False), mock.patch.object(e, "AHEAD", 0):
            text = self.go("Restaurant", jobs=[self.COSTING])
            self.assertEqual(self.state()["active"], [])
            self.assertEqual(self.state()["waiting"][0]["id"], "restaurant-recipe-costing")
            self.assertIn("the person decides with `trust ", text)
            self.assertIn("NOT DONE", e.check(self.project))
            # Choosing it by name keeps it for its own job.
            self.go("", add=True, pick=["restaurant-recipe-costing"])
            self.assertEqual((self.state()["waiting"], self.state()["active"][0]["jobs"]), ([], [self.COSTING]))

    def test_what_is_withdrawn_does_not_come_back(self):
        self.go("Podcast", pick=["create-podcast"])
        e.loaded("create-podcast", self.project)
        self.go("Slides", pick=["make-presentations"])
        self.withdraw("create-podcast")
        text = e.undo(self.project)
        self.assertNotIn("Follow again: create-podcast", text)
        self.assertIn("does not come back, withdrawn: a test", text)
        self.assertEqual(self.state()["active"], [])
        self.assertIn("NOT DONE", e.check(self.project))
        with self.assertRaisesRegex(c.Failure, "cannot be chosen"):
            self.go(pick=["create-podcast"])

    def test_check_asks_to_leave_what_was_withdrawn(self):
        self.go("Podcast", pick=["create-podcast"])
        e.loaded("create-podcast", self.project)
        self.withdraw("create-podcast")
        self.assertIn("stop following it, withdrawn: a test", e.check(self.project))
        self.assertIn("WITHDRAWN", c.show_map("create-podcast"))
        self.assertIn("no longer followed", self.go("", add=True, pick=["make-presentations"]))

    def test_the_same_state_is_the_whole_state(self):
        both = dict(pick=["query-table", "make-presentations"])
        self.go(pick=["query-table"], budget=500)
        self.assertIn("make-presentations", self.go(**both, budget=400, dry=True))
        self.assertIn("Does not fit now: make-presentations", self.go(**both, budget=400))
        self.assertEqual((self.state()["budget"], self.state()["later"][0]["id"]), (400, "make-presentations"))
        self.assertIn("Still pending", self.go(**both, budget=400))
        self.go(pick=["query-table"], jobs=["zxqv wkjh"], budget=400)
        self.assertEqual(self.state()["gaps"][0]["job"], "zxqv wkjh")
        self.assertIn("zxqv wkjh", e.gaps())

    def test_what_is_pending_stays_until_it_is_served_or_dropped(self):
        self.go(pick=["query-table"], jobs=["zxqv wkjh"], budget=400)
        self.go("", add=True, pick=["compare-json"], budget=5000)
        self.assertEqual([g["job"] for g in self.state()["gaps"]], ["zxqv wkjh"])
        self.go("", add=True, avoid=["zxqv wkjh"])
        self.assertEqual(self.state()["gaps"], [])

    def test_closing_says_when_a_person_is_needed(self):
        """No Capability of our own is closed without its stop conditions, and what did not fit is not forgotten."""
        self.go(pick=["query-table", "make-presentations"], budget=400, done_when="Total and slides")
        e.loaded("query-table", self.project)
        text = e.check(self.project)
        self.assertIn("NOT DONE", text)
        self.assertIn("make-presentations", text)
        self.assertRegex(text, r"ask a person if: \w")
        for x in c.index().values():
            if not x.get("remote") and not x.get("origin"):
                d = json.loads((ROOT / x["path"] / "capability.json").read_text("utf-8"))
                self.assertTrue(d["limits"]["stop_conditions"], x["id"])

    def test_the_budget_is_a_limit(self):
        for wrong in (0, -1, 1.5):
            with self.assertRaisesRegex(c.Failure, "whole number"):
                self.go(pick=["query-table"], budget=wrong)
        self.assertIn("larger than the whole budget", self.go(pick=["query-table"], budget=1))
        self.assertEqual(self.state()["used"], 0)
        self.go(pick=["query-table"], budget=400)
        self.go("", add=True, pick=["make-presentations"])
        self.assertEqual(self.state()["budget"], 400)
        self.assertLessEqual(self.state()["used"], 400)

    def test_contradictions_are_said(self):
        with self.assertRaisesRegex(c.Failure, "asked for and left out"):
            self.go(pick=["compare-json"], avoid=["compare-json"])
        self.go(pick=["query-table"])
        self.go("", add=True, avoid=["query-table"])
        self.assertEqual((self.state()["active"], self.state()["gaps"]), ([], []))

    def test_two_jobs_one_method(self):
        jobs = ["Aggregate CSV sales by store and month with SQL", "Sum CSV amounts per region with SQL"]
        self.go(jobs=jobs, pick=["query-table"])
        self.assertEqual([a["id"] for a in self.state()["active"]], ["query-table"])
        self.assertEqual(self.state()["active"][0]["jobs"], jobs)

    def test_nothing_to_start_changes_nothing(self):
        self.assertIn("Nothing to start", self.go("No code review please."))
        self.assertFalse(e.folder(self.project).exists())

    def test_what_is_loaded_counts_for_its_project(self):
        """An MCP server started in one folder serves a project in another."""
        env = {**os.environ, "CAPABILITY_DATA": str(self.tmp / "d")}
        away = self.tmp / "away"
        away.mkdir()
        calls = [("evolve", {"intention": "Compare documents", "pick": ["compare-json"], "project": str(self.project)}),
                 ("load_capability", {"id": "compare-json", "project": str(self.project)}), ("evolve", {"action": "check", "project": str(self.project)}),
                 ("evolve", {"action": "check", "project": str(away)})]
        ask = "".join(json.dumps({"jsonrpc": "2.0", "id": n, "method": "tools/call", "params": {"name": a, "arguments": b}}) + "\n" for n, (a, b) in enumerate(calls))
        r = subprocess.run([sys.executable, str(ROOT / "tools/capabilities.py"), "mcp"], cwd=away, env=env, input=ask, capture_output=True, text=True)
        said = [json.loads(x)["result"]["content"][0]["text"] for x in r.stdout.splitlines()]
        self.assertIn(f"load --brief compare-json --project {shlex.quote(str(self.project))}", said[0])  # the server does not remember it
        self.assertIn("compare-json must leave", said[2])
        self.assertIn("Nothing is active", said[3])


class Building(unittest.TestCase):
    def test_the_ranking_does_not_look_at_the_clock(self):
        text = (ROOT / "tools/professions.py").read_text("utf-8")
        self.assertNotIn("today()", text)
        dates = {"a/b": "2026-12-01", "c/d": "2024-09-01"}
        self.assertEqual(str(professions.reference_date(dates)), "2026-12-01")

    def test_the_documents_state_the_weights_in_use(self):
        doc, search = (ROOT / "docs/professions.md").read_text("utf-8"), (ROOT / "search/README.md").read_text("utf-8")
        self.assertIn(professions.formula(), doc)
        self.assertIn(f"{c.PURPOSE} × purpose + best(need, job, purpose) + {c.WORDS} / position", search)
        self.assertIn(f"plus {c.DOOR} for an entry point and {c.URGENT} for what is done in an emergency", search)
        self.assertIn(f"less {c.JOB}, or less what the {c.CROWD} closest have in common when it is more: `mean − {c.LEVEL}`", search)
        self.assertIn(f"{c.SAID} × their words + {1 - c.SAID:.1f} × the task", search)

    def test_a_domain_that_cannot_travel_says_why(self):
        ours = {e["domain"] for e in json.loads((ROOT / "index.json").read_text("utf-8"))["capabilities"] if e["kind"] == "skill" and "remote" not in e}
        for where in set(json.loads((ROOT / "map/taxonomy.json").read_text("utf-8"))["domains"]) - ours:
            with self.subTest(where), tempfile.TemporaryDirectory() as out:
                r = subprocess.run([sys.executable, str(ROOT / "tools/catalog.py"), "plugin", where, "--output", out], capture_output=True, text=True)
                self.assertEqual((r.returncode, os.listdir(out)), (1, []))
                self.assertNotIn("Traceback", r.stderr)
                self.assertIn("none can travel in a plugin", r.stderr)

    def test_our_own_links_work(self):
        tool = ROOT / "capabilities/software/documentation/check-markdown-links/tool.py"
        for where in ("README.md", "CATALOG.md", "docs", "catalog"):
            r = subprocess.run([sys.executable, str(tool), str(ROOT / where)], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stdout[-600:])


if __name__ == "__main__":
    unittest.main()
