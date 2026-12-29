"""A long method, by parts: nothing is lost, and what limits it is never hidden."""
import re, sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import capabilities as c, evolve as e, parts, server

FILL = "Some advice that takes its place and says little. " * 90  # about 1,100 tokens
LONG = f"""# Run the machine

It cuts, folds and packs.

## Prepare

Clean it first. Then look at the blades. {FILL}

```bash
# this is a comment, not a heading
## nor this
```

## Cut

{FILL}

### By hand

{FILL}

### With the arm

{FILL}

## When not to use it

With wet hands.

## Safety limits of the arm

{FILL * 2}

## Pack

{FILL}
"""
bare = lambda t: re.sub(r"\s+", "", t)


class Parts(unittest.TestCase):
    def test_what_limits_is_never_hidden(self):
        first = parts.opening(LONG, "`--part`")
        self.assertLess(parts.tokens(first), 600)
        self.assertIn("It cuts, folds and packs.", first)
        self.assertIn("With wet hands.", first)  # it fits, so it is there
        self.assertRegex(first, r"4! Safety limits of the arm .*\d+\)")  # it does not fit, so it is marked
        self.assertIn("Read those marked ! before acting", first)
        self.assertIn("1 Prepare (~", first)
        self.assertIn("Then look at the blades.", first)
        self.assertIn("2.2 With the arm", first)

    def test_nothing_is_lost(self):
        start, found = parts.split(LONG)
        self.assertEqual([t for t, _ in found], ["Prepare", "Cut", "When not to use it", "Safety limits of the arm", "Pack"])
        self.assertEqual(bare(start + "".join(b for _, b in found)), bare(LONG))
        self.assertEqual(bare(parts.pick(LONG, "0,1,2,3,4,5")), bare(LONG))
        # Headings at only one level, or none but the third: there is always somewhere to cut.
        for deep in ("#", "###"):
            text = "\n\n".join(f"{deep} Step {n}\n\n{FILL * 2}" for n in range(4))
            self.assertEqual(len(parts.split(text)[1]), 4)
            self.assertTrue(parts.splits(text))
        self.assertFalse(parts.splits(FILL * 9))  # with nowhere to cut, it goes whole

    def test_the_parts_asked_for(self):
        self.assertTrue(parts.pick(LONG, "2.2").startswith("### With the arm"))
        both = parts.pick(LONG, "5, 1")
        self.assertLess(both.index("## Prepare"), both.index("## Pack"))  # in the order of the text
        self.assertEqual(parts.pick(LONG, "2 2.1"), parts.pick(LONG, "2"))  # a part holds its own
        self.assertEqual(parts.pick(LONG, "all"), LONG)
        for bad in ("9", "2.7", "", "cut"):
            with self.assertRaises(ValueError):
                parts.pick(LONG, bad)

    def test_through_the_client(self):
        long_, short, script = "savia-context-resolver", "debug-root-cause", "savia-guard-data-sovereignty-gate"
        first = c.instructions(long_, brief=True)
        self.assertIn("Long text (~", first)
        self.assertIn(f"load --brief {long_} --part 3,5", first)
        self.assertLess(parts.tokens(first), 1500)
        for whole in (short, c.CORE, script):  # it is short, they are principles, and a comment is not a heading
            self.assertNotIn("Long text (~", c.instructions(whole, brief=True), whole)
        served = server.call("load_capability", {"id": long_, "part": "1"})
        self.assertIn("part 1", served.splitlines()[0])
        self.assertIn("with `part`", server.call("load_capability", {"id": long_}))
        with self.assertRaises(c.Failure):
            c.instructions(long_, part="99")

    def test_it_fits_in_the_budget(self):
        """A long one no longer takes the whole budget of a task, and the line to choose by says what it is."""
        long_ = max((x for x in c.index().values() if x.get("remote")), key=e.whole)
        self.assertGreater(e.whole(long_), e.BUDGET)
        self.assertEqual(e.cost(long_), parts.FIRST)
        self.assertIn("by parts", e.card(long_["id"], {}))
