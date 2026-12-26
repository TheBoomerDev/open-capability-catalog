import sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import capabilities as c, graph, semantic, taxonomy


class Meaning(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.encoder = semantic.Encoder()
        cls.vectors = semantic.Vectors(cls.encoder)

    def like(self, a, b):
        return semantic.dot(self.encoder.encode(a), self.encoder.encode(b))

    def test_same_meaning_across_languages(self):
        self.assertGreater(self.like("the dog eats meat", "el perro come carne"), self.like("the dog eats meat", "los tipos de interés suben") + .2)

    def test_unknown_or_empty_text(self):
        self.assertIsNone(self.encoder.encode(""))
        self.assertEqual(c.search("   "), [])
        c.search("\U0001f600 " * 500)
        c.search("x" * 100_000)

    def test_few_texts_wait_for_their_vector(self):
        # Each one costs every search about 0.15 s, because the small encoder reads it again and again.
        import build_vectors
        self.assertLessEqual(len(build_vectors.missing()), 20, "run tools/build_vectors.py --model FOLDER")

    def test_a_text_without_vector_still_works(self):
        """Adding a Capability does not require the full model."""
        text = "Waters the vegetable garden when the soil is dry"
        self.assertNotIn(semantic.key(text), self.vectors.known)
        q = self.encoder.encode("my tomatoes are drying out")
        self.assertGreater(semantic.similarity(q, self.vectors.of(text)), semantic.similarity(q, self.vectors.of("Reviews a commercial contract")) + .1)

    def test_deterministic(self):
        self.assertEqual(self.encoder.encode("mi web va lenta"), self.encoder.encode("mi web va lenta"))


class Graph(unittest.TestCase):
    def setUp(self):
        self.caps = {i: dict(x) for i, x in c.index().items()}
        self.routes = taxonomy.routes((ROOT / "map/routes.scm").read_text("utf-8"))

    def test_catalogue_follows_the_ontology(self):
        self.assertEqual(graph.problems(self.caps, self.routes), [])

    def test_detects_loops_and_missing(self):
        self.caps["review-code"]["improves"] = ["simplify-code"]
        self.caps["simplify-code"]["improves"] = ["review-code"]
        self.assertTrue(any("through others" in x for x in graph.problems(self.caps, self.routes)))
        self.caps["test-first"]["related"] = ["not-here"]
        self.assertTrue(any("does not exist" in x for x in graph.problems(self.caps, self.routes)))

    def test_walk_ends_and_does_not_repeat(self):
        found = [b for *_, b in graph.walk(graph.neighbours(self.caps, self.routes), "review-code", 4, {"related", "related-by"})]
        self.assertEqual(len(found), len(set(found)))
        self.assertNotIn("review-code", found)

    def test_alternative_comes_from_the_exclusions(self):
        self.assertIn(("mini-harness", "instead", "design-agent-harness"), set(graph.edges(self.caps, self.routes)))


if __name__ == "__main__":
    unittest.main()
