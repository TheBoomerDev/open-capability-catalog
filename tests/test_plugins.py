"""The Agent Plugin this catalogue writes: the layout a client reads, and what does not travel in it."""
import json
import pathlib
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import capabilities as c  # noqa: E402
import plugins  # noqa: E402


class Manifest(unittest.TestCase):
    def test_only_the_fields_the_specification_allows(self):
        """The schema is closed: a client reports and ignores anything else, so nothing else is written."""
        allowed = {"$schema", "name", "displayName", "version", "description", "author", "homepage", "repository",
                   "license", "privacyPolicyUrl", "termsOfServiceUrl", "keywords", "extensions"}
        m = plugins.manifest("open-capability-catalog.testing", "A description.", "0.1.0", ["testing"])
        self.assertLessEqual(set(m), allowed)
        self.assertEqual(m["$schema"], plugins.SCHEMA)

    def test_a_name_the_specification_refuses(self):
        for name in ("Open-Capability-Catalog", "-leading", "trailing-", "two..dots", "double--hyphen", "x" * 65, ""):
            with self.subTest(name=name), self.assertRaises(ValueError):
                plugins.manifest(name, "A description.", "0.1.0")


class Written(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.folder, cls.count = plugins.write(list(c.index().values()), ROOT, pathlib.Path(cls.tmp.name), "testing",
                                              command=("python3", "tools/capabilities.py", "mcp"))

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_the_layout_is_the_one_a_client_reads(self):
        self.assertTrue((self.folder / "plugin.json").is_file())
        self.assertTrue((self.folder / "mcp.json").is_file())
        for skill in (self.folder / "skills").iterdir():
            self.assertTrue((skill / "SKILL.md").is_file(), skill.name)
        self.assertEqual(len(list((self.folder / "skills").iterdir())), self.count)

    def test_the_catalogue_s_own_declaration_does_not_travel(self):
        """A plugin carries method, not this repository's bookkeeping."""
        for skill in (self.folder / "skills").iterdir():
            for name in plugins.INTERNAL:
                self.assertFalse((skill / name).exists(), f"{skill.name}/{name}")

    def test_nothing_of_anybody_else_is_packaged(self):
        names = {d.name for d in (self.folder / "skills").iterdir()}
        for i in names:
            cap = c.index()[i]
            self.assertFalse(cap.get("remote") or cap.get("origin"), i)

    def test_the_licence_travels_with_it(self):
        self.assertIn("MIT", (self.folder / "LICENSE").read_text("utf-8"))
        self.assertEqual(json.loads((self.folder / "plugin.json").read_text("utf-8"))["license"], "MIT")

    def test_the_mcp_server_is_declared_with_its_transport(self):
        mcp = json.loads((self.folder / "mcp.json").read_text("utf-8"))
        server = mcp["mcpServers"]["open-capability-catalog"]
        self.assertEqual(server["type"], "stdio")
        self.assertEqual(server["args"][-1], "mcp")

    def test_an_empty_domain_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp, self.assertRaises(ValueError):
            plugins.write(list(c.index().values()), ROOT, pathlib.Path(tmp), "law/notarial-not-a-place")


if __name__ == "__main__":
    unittest.main()
