"""Burning tokens is the last resort: what the catalogue promises about the deterministic route."""
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import capabilities as c  # noqa: E402
import professions as p  # noqa: E402


def declared():
    return {x["id"]: x["determinism"] for x in c.index().values() if x.get("determinism")}


class Declarations(unittest.TestCase):
    def test_every_declaration_is_whole(self):
        """A tool without a command, or a command without what it does, would be decoration."""
        for i, d in declared().items():
            self.assertTrue(d.get("tools") or d.get("none"), i)
            for t in d.get("tools", []):
                for k in ("name", "run", "does"):
                    self.assertTrue(str(t.get(k, "")).strip(), f"{i}: {k}")

    def test_judgement_only_capabilities_say_why(self):
        for i, d in declared().items():
            if not d.get("tools"):
                self.assertGreater(len(d["none"]), 30, i)

    def test_the_route_comes_before_the_method(self):
        """The promise of map/self.json: it is read first, not as a footnote."""
        i = next(iter(k for k, d in declared().items() if d.get("tools")))
        text = c.instructions(i, brief=True)
        run = declared()[i]["tools"][0]["run"]
        self.assertIn(run, text)
        self.assertLess(text.index(run), 400)

    def test_a_capability_without_a_route_reads_the_same_as_before(self):
        i = next(k for k, v in c.index().items() if not v.get("determinism") and not v.get("remote") and v["status"] == "active")
        self.assertNotIn("Deterministic route", c.instructions(i, brief=True))

    def test_search_marks_it(self):
        """A method with a route is marked [route]; a Capability that is itself a tool, (tool). Never both."""
        i = next(iter(k for k, d in declared().items() if d.get("tools") and c.index()[k]["kind"] != "tool"))
        self.assertIn("[route]", c.listing([c.index()[i]], brief=True))
        t = next(k for k, v in c.index().items() if v["kind"] == "tool")
        self.assertIn("(tool)", c.listing([c.index()[t]], brief=True))

    def test_the_declared_command_is_never_run(self):
        """The client describes; the host decides. Nothing here reaches a shell."""
        text = (ROOT / "tools/capabilities.py").read_text("utf-8")
        route = text[text.index("def route("):text.index("def listing(")]
        for forbidden in ("subprocess", "os.system", "shutil.which", "popen"):
            self.assertNotIn(forbidden, route)

    def test_the_ranking_prefers_it_only_a_little(self):
        """Enough to order two that serve the same job; not enough to put a tool before a fitting method."""
        self.assertGreater(p.TOOLED, 0)
        self.assertLess(p.TOOLED, p.FRESHNESS)


if __name__ == "__main__":
    unittest.main()
