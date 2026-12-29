"""Professions: the ranking, the detection of a trade and the data behind both."""
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import capabilities, professions, server


class Data(unittest.TestCase):
    def setUp(self):
        self.profs = professions.professions()
        self.order = professions.read()

    def test_every_profession_is_complete(self):
        ids = set()
        for p in self.profs:
            self.assertRegex(p["id"], r"^[a-z0-9]+(-[a-z0-9]+)*$")
            self.assertNotIn(p["id"], ids)
            ids.add(p["id"])
            self.assertTrue(p["jobs"] and all(j.strip() for j in p["jobs"]), p["id"])
            self.assertTrue(all(re.fullmatch(r"\d{4}", c) for c in p["isco"]), p["id"])
            self.assertTrue(p["aliases"]["es"], f"{p['id']} has no Spanish name")

    def test_ranking_points_at_live_capabilities(self):
        caps = {c["id"]: c for c in professions.index()}
        self.assertEqual(sorted(self.order), sorted(p["id"] for p in self.profs))
        for name, rows in self.order.items():
            self.assertTrue(rows, name)
            for i, score, fit, demand, fresh in rows:
                self.assertIn(i, caps, name)
                self.assertEqual(caps[i]["status"], "active")
                self.assertNotEqual(caps[i]["kind"], "guard")
                for v in (score, fit, demand, fresh):
                    self.assertGreaterEqual(v, -1)
                    self.assertLessEqual(v, 1.5)
            self.assertEqual([r[1] for r in rows], sorted((r[1] for r in rows), reverse=True), name)

    @unittest.skipUnless(professions.can_rank(), "the ranking needs numpy")
    def test_a_catalogue_without_capabilities_does_not_break_the_build(self):
        order, caps, serves = professions.rank([], self.profs)
        self.assertEqual([len(p["jobs"]) for p in self.profs], [len(serves[p["id"]]) for p in self.profs])
        self.assertEqual(caps, {})
        self.assertEqual(sorted(order), sorted(p["id"] for p in self.profs))

    def test_each_job_has_what_anybody_can_load(self):
        caps, jobs = capabilities.index(), professions.read_jobs()
        self.assertEqual({p["id"]: len(p["jobs"]) for p in self.profs}, {i: len(x) for i, x in jobs.items()})
        listed = [i for x in jobs.values() for best in x for i in best]
        self.assertTrue(all(capabilities.usable(caps[i]) for i in set(listed)))
        self.assertGreater(sum(bool(best) for x in jobs.values() for best in x) / sum(map(len, jobs.values())), .95)
        self.assertIn("practice-nursing-care-plan", jobs["nurse"][0][:2])

    def test_the_map_matches_the_data(self):
        """`catalog.py index --check` is what keeps it so; here only that nobody edited it by hand."""
        text = professions.MAP.read_text("utf-8")
        self.assertIn("do not edit by hand", text)
        for p in self.profs:
            self.assertIn(f"\n{p['id']}: ", text)


class Ranking(unittest.TestCase):
    def test_fit_weighs_more_than_demand(self):
        """Two identical Capabilities, one that fits better and one that everybody uses: the one that fits wins."""
        close = professions.VALUE * 0.7
        self.assertGreater(close, professions.DEMAND)
        self.assertGreater(professions.VALUE, professions.DEMAND + professions.FRESHNESS)
        self.assertAlmostEqual(professions.VALUE + professions.DEMAND + professions.FRESHNESS, 1.0)

    def test_freshness_falls_with_the_years(self):
        from datetime import date
        today = date(2026, 12, 26)
        dates = {"a/b": "2026-12-01", "c/d": "2024-12-26", "e/f": "2020-01-01"}
        new = professions.freshness({"remote": "a+b"}, dates, today)
        old = professions.freshness({"remote": "c+d"}, dates, today)
        ancient = professions.freshness({"remote": "e+f"}, dates, today)
        self.assertGreater(new, old)
        near = lambda days: professions.freshness({"remote": "x+y"}, {"x/y": str(today - __import__("datetime").timedelta(days=days))}, today)
        self.assertAlmostEqual(near(91), 1.0, 2)
        self.assertAlmostEqual(near(91 + 731), 0.5, 2)
        self.assertGreater(old, ancient)
        self.assertEqual(professions.freshness({}, dates, today), 1.0)
        self.assertLess(professions.freshness({"origin": {}}, dates, today), 1.0)

    def test_quality_rewards_what_can_be_checked(self):
        own = professions.quality({"exclusions": ["Designing a harness"], "effects": ["none"]})
        external = professions.quality({"remote": "a+b", "exclusions": ["Requests outside the declared purpose. The original sets no exclusions in its description."]})
        self.assertGreater(own, external)

    def test_a_trade_gets_capabilities_of_its_own(self):
        order = professions.read()
        for name in ("nurse", "electrician", "farmer", "journalist", "lawyer"):
            self.assertGreaterEqual(len(order[name]), 5, name)
            self.assertGreaterEqual(max(r[2] for r in order[name]), 0.4, name)


class Detection(unittest.TestCase):
    def test_detects_a_trade_from_its_words(self):
        for text, expected in [("soy matrona en un hospital", "midwife"), ("I am an electrician", "electrician"),
                               ("trabajo de abogada en un despacho", "lawyer"), ("I teach primary school", "teacher"),
                               ("I fix air conditioners and heat pumps", "hvac-technician")]:
            found = professions.detect(text)
            self.assertEqual(found[0][1], expected, f"{text} -> {found}")

    def test_an_unrelated_text_does_not_look_certain(self):
        found = professions.detect("the weather today is pleasant and the cat is asleep")
        self.assertLess(found[0][0], 0.9, found)

    def test_show_accepts_the_identifier_and_the_words(self):
        by_id = professions.show("midwife")
        by_words = professions.show("soy matrona")
        self.assertIn("midwife", by_id)
        self.assertEqual(by_id, by_words)
        with self.assertRaises(KeyError):
            professions.show("qwerty zxcvb")


class Client(unittest.TestCase):
    def test_command_and_mcp_answer_the_same(self):
        text = capabilities.profession("nurse")
        self.assertIn("registered nurse", text)
        answer = server.call("profession_capabilities", {"work": "enfermera", "limit": 3})
        self.assertIn("registered nurse", answer)
        self.assertEqual(answer.count("\n| `"), 3)
        self.assertIn("Can be loaded", answer)

    def test_without_a_name_it_lists_the_trades(self):
        text = capabilities.profession()
        self.assertIn("`nurse`", text)
        self.assertIn("professions", text)

    def test_detect_only_names_trades(self):
        text = capabilities.profession("soy técnico de climatización", detect=True)
        self.assertIn("hvac-technician", text.split("\n")[0])
        self.assertNotIn("|", text)


if __name__ == "__main__":
    unittest.main()
