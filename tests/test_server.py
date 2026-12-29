"""The MCP server: clients of both eras, and skills served as the extension asks."""
import base64, hashlib, json, os, re, subprocess, sys, tempfile, unittest
from pathlib import Path
from unittest import mock

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import capabilities as c
import evolve, frontmatter, server, skills

META = {"io.modelcontextprotocol/protocolVersion": server.MODERN, "io.modelcontextprotocol/clientCapabilities": {}}


def ask(method, _meta=META, **params):
    return server.reply(json.dumps({"jsonrpc": "2.0", "id": 7, "method": method, "params": {**params, **({"_meta": _meta} if _meta is not None else {})}}))


class Core(yaml.SafeLoader):
    """The types of YAML 1.2, which are the ones clients read: `yes` and a date are text."""


Core.yaml_implicit_resolvers = {}
for tag, form, first in (("bool", r"true|True|TRUE|false|False|FALSE", "tTfF"), ("null", r"~|null|Null|NULL|", ["~", "n", "N", ""]),
                         ("int", r"[-+]?[0-9]+", "-+0123456789"), ("float", r"[-+]?(\.[0-9]+|[0-9]+(\.[0-9]*)?)([eE][-+]?[0-9]+)?", "-+.0123456789")):
    Core.add_implicit_resolver("tag:yaml.org,2002:" + tag, re.compile(f"^(?:{form})$"), list(first))
Core.add_constructor("tag:yaml.org,2002:int", lambda loader, node: int(node.value))


class Eras(unittest.TestCase):
    def test_each_request_stands_alone(self):
        """Without having opened anything, any of them is answered, and says what the protocol asks."""
        for method in ("server/discover", "tools/list", "prompts/list", "resources/templates/list"):
            r = ask(method)["result"]
            self.assertEqual((r["resultType"], r["cacheScope"], r["ttlMs"] > 0), ("complete", "public", True), method)
            self.assertEqual(r["_meta"]["io.modelcontextprotocol/serverInfo"]["name"], "capability-catalog")
        found = ask("server/discover")["result"]
        self.assertEqual(found["supportedVersions"], [server.MODERN])
        self.assertEqual(found["capabilities"]["extensions"], {"io.modelcontextprotocol/skills": {}})
        self.assertIn("resources", found["capabilities"])  # the extension requires it
        self.assertIn(c.PERSON, found["instructions"])
        self.assertIn("software", ask("tools/call", name="capability_map", arguments={})["result"]["content"][0]["text"])

    def test_what_is_refused(self):
        code = lambda r: r["error"]["code"]
        old = {**META, "io.modelcontextprotocol/protocolVersion": "1900-01-01"}
        self.assertEqual(code(ask("tools/list", _meta=old)), -32022)
        self.assertEqual(ask("tools/list", _meta=old)["error"]["data"], {"supported": [server.MODERN], "requested": "1900-01-01"})
        self.assertEqual(code(ask("tools/list", _meta={"io.modelcontextprotocol/protocolVersion": server.MODERN})), -32602)
        self.assertEqual(code(ask("server/discover", _meta=None)), -32602)
        for method in ("initialize", "ping", "resources/directory/read", "nothing"):  # the first two are of the earlier era
            self.assertEqual(code(ask(method)), -32601, method)
        self.assertEqual(code(ask("tools/call", name="nothing")), -32602)
        self.assertEqual(code(ask("prompts/get", name="nothing")), -32602)
        self.assertEqual(code(server.reply("[]")), -32600)
        self.assertEqual(code(server.reply('{"id": 1, "method": "ping", "params": 3}')), -32602)
        self.assertIsNone(server.reply('{"method": "notifications/cancelled"}'))
        self.assertIsNone(server.reply('{"id": 1, "result": {}}'))

    def test_the_earlier_era(self):
        for asked, given in (("2025-06-18", "2025-06-18"), ("2030-01-01", server.LEGACY[0])):
            self.assertEqual(ask("initialize", _meta=None, protocolVersion=asked)["result"]["protocolVersion"], given)
        self.assertEqual(ask("ping", _meta=None)["result"], {})
        self.assertEqual(set(ask("tools/list", _meta=None)["result"]), {"tools"})


class Skills(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.tmp = Path(t.name).resolve()
        self.active = []
        for target, name, value in ((evolve, "root_of", lambda p=None: self.tmp), (evolve, "current", lambda p: {"active": [{"id": i} for i in self.active]}),
                                    (evolve, "loaded", lambda i, p=None: self.active.append("read:" + i))):
            p = mock.patch.object(target, name, value)
            p.start()
            self.addCleanup(p.stop)

    def refused(self, uri, why):
        for method in ("skills/get", "resources/read"):
            e = ask(method, uri=uri)["error"]
            self.assertEqual(e["code"], -32602)
            self.assertRegex(e["message"], why)

    def test_only_the_active_ones_are_listed(self):
        self.assertEqual(ask("skills/list")["result"]["skills"], [])
        self.active = ["debug-root-cause", "query-table", "savia-skill-consensus-validation", "gone"]
        r = ask("skills/list")["result"]
        self.assertEqual([s["uri"] for s in r["skills"]], ["skill://debug-root-cause/SKILL.md"])
        self.assertEqual((r["ttlMs"], r["cacheScope"]), (0, "private"))  # it changes with what `evolve` leaves active
        self.assertEqual([x["name"] for x in ask("resources/list")["result"]["resources"]], ["debug-root-cause"])
        self.assertEqual(r["skills"][0], ask("skills/get", uri=r["skills"][0]["uri"])["result"]["skill"])

    def test_every_method_of_this_catalogue_is_served_as_it_is(self):
        """A client compares the header field by field and every file with its digest. One that differs is not loaded."""
        own = [x for x in c.index().values() if not x.get("remote") and not x.get("origin") and x["kind"] == "skill" and x["status"] == "active"]
        self.assertGreater(len(own), 150)
        for cap in own:
            with self.subTest(cap["id"]):
                uri = f"skill://{cap['id']}/SKILL.md"
                skill = ask("skills/get", uri=uri)["result"]["skill"]
                text = (ROOT / cap["path"] / "SKILL.md").read_text("utf-8")
                self.assertEqual(skill["frontmatter"], yaml.load(frontmatter.HEAD.match(text).group(1), Core))
                self.assertEqual(len({r["uri"] for r in skill["resources"]}), len(cap["entries"]))
                self.assertIn(uri, [r["uri"] for r in skill["resources"]])
        for r in skill["resources"]:
            got = ask("resources/read", uri=r["uri"])["result"]["contents"][0]["text"].encode()
            self.assertEqual((r["size"], r["digest"]), (len(got), "sha256:" + hashlib.sha256(got).hexdigest()))
        self.assertIn("read:" + cap["id"], self.active)  # `evolve --check` knows that it was opened

    def test_what_is_not_served_says_how_to_have_it(self):
        self.refused("skill://query-table/README.md", "not a skill: use load_capability")
        self.refused("skill://savia-skill-consensus-validation/consensus-validation/SKILL.md", "needs the Savia workspace: use load_capability")
        self.refused("skill://nobody-wrote-this/SKILL.md", "no skill is served")
        self.refused("skill://debug-root-cause/other/SKILL.md", "no such file|the one with that identifier is at skill://debug-root-cause/SKILL.md")
        for uri in ("https://example.com/SKILL.md", "", None, "skill://"):
            self.refused(uri, "no skill is served")
        for uri in ("skill://debug-root-cause/../../../README.md", "skill://debug-root-cause/%2e%2e/%2e%2e/taxonomy.json", "skill://debug-root-cause/capability.json"):
            self.assertIn("no such file", ask("resources/read", uri=uri)["error"]["message"])

    def test_one_from_another_repository(self):
        """It comes from its pinned commit once its source is confirmed. Here the origin is a local folder."""
        commit, texts = "a" * 40, {"kit/SKILL.md": b"---\nname: demo\ndescription: >-\n  Shows\n  it.\nmetadata: {version: 1.0}\n---\n# Demo\n",
                                   "kit/a b/logo.png": b"\x89PNG\xff\x00", "LICENSE": b"MIT"}
        for f, data in texts.items():
            (self.tmp / "origin/eva/kit" / commit / f).parent.mkdir(parents=True, exist_ok=True)
            (self.tmp / "origin/eva/kit" / commit / f).write_bytes(data)
        m = {"repository": "https://github.com/eva/kit", "commit": commit, "skills": {"eva-demo": {"license": "LICENSE", "files": sorted(texts)}},
             "files": {f: {"size": len(d), "sha256": hashlib.sha256(d).hexdigest()} for f, d in texts.items()}}
        cap = {"id": "eva-demo", "kind": "skill", "status": "active", "remote": "eva+kit", "entry": "kit/SKILL.md", "license": "MIT"}
        self.active = ["eva-demo"]
        with mock.patch.multiple(c, EXTERNAL=self.tmp / "d/external", TRUST=self.tmp / "d/trust.json", ORIGIN=(self.tmp / "origin").as_uri(),
                                 manifest=lambda s: m, index=lambda: {"eva-demo": cap}):
            uri = "skill://eva-demo/demo/SKILL.md"
            self.refused(uri, "trust eva/kit")
            (self.tmp / "d").mkdir()
            c.TRUST.write_text(json.dumps({"eva+kit": {"commit": commit}}))
            self.assertEqual(ask("skills/list")["result"]["skills"], [])  # connecting does not wait for a download
            skill = ask("skills/get", uri=uri)["result"]["skill"]
            self.assertEqual(skill["frontmatter"], {"name": "demo", "description": "Shows it.", "metadata": {"version": 1.0}})
            self.assertEqual([r["uri"] for r in skill["resources"]], [uri, "skill://eva-demo/demo/a%20b/logo.png"])  # the licence is not in its folder
            self.assertEqual(ask("skills/list")["result"]["skills"], [skill])
            for form in ("a%20b", "a b"):
                r = ask("resources/read", uri=f"skill://eva-demo/demo/{form}/logo.png")["result"]["contents"][0]
                self.assertEqual((r["mimeType"], base64.b64decode(r["blob"])), ("image/png", texts["kit/a b/logo.png"]))
            m["files"]["shared/style.md"] = {"size": 1, "sha256": ""}
            m["skills"]["eva-demo"]["files"].append("shared/style.md")
            self.refused(uri, "files outside its folder, such as shared/style.md: use load_capability")

    def test_from_the_client(self):
        r = subprocess.run([sys.executable, str(ROOT / "tools/capabilities.py"), "mcp"], cwd=self.tmp, env={**os.environ, "CAPABILITY_DATA": str(self.tmp / "d")},
                           input=json.dumps({"jsonrpc": "2.0", "id": 1, "method": "skills/get", "params": {"uri": "skill://review-code/SKILL.md", "_meta": META}}) + "\n",
                           capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(json.loads(r.stdout)["result"]["skill"]["frontmatter"]["name"], "review-code", r.stderr)


class Header(unittest.TestCase):
    READ = r"""a: text
a: text with "quotes", it's fine # and a comment
a: "one\ttwo\u00e9 \"three\"" # comment
a: 'it''s'
a: 1
a: -1.50
a: 1e3
a: 007
a: true
a: yes
a: null
a: ~
a:
a: 2026-12-29
a: 1.2.3
a: https://example.com/#here
a: C# and a:b
a: [one, "two, three", 4, [five], {six: 7}]
a: []
a: {}
a: {b: one, c: [two], 'd': "three"}
"a b": one
'c''d': two
a: one¶  two¶¶  three¶b: 1
a: "one¶  two¶¶  three"
a: 'one¶  two¶¶  '
a: |¶  one¶    two¶¶  three¶¶b: 1
a: |-¶  one¶
a: |+¶  one¶¶b: 1
a: >¶  one¶  two¶¶  three¶    four¶  five¶b: 1
a: >-¶  one¶  two
a: |2¶   one¶  two
a:¶- one¶- two¶b: 1
a:¶  - one¶  - "two"¶  -¶  - [3]
a:¶  - b: 1¶    c: 2¶  - b: 3
a:¶  - - one¶    - two¶  - three
a:¶  b:¶    c: one¶  d: two¶e: 3
a: [one,¶  two, # three¶  four]
# comment¶a: 1¶¶  # another¶b: 2
a: >¶¶  one""".split("\n")
    # What it does not cover, and what no reader of YAML accepts.
    REFUSED = r"""a: &x one
a: *x
a: !!str 1
a: one: two
a: - one
a: [- one]
a: @one
a: "one
a: "\x4"
a: "one" two
a: [one
a: [one, two] three
a: 1¶a: 2
a: 1¶ b: 2
a:¶  b: 1¶   c: 2
a:¶	- one
<<: {a: 1}
? a¶: b
- a
one
a: "one¶two"
a: .inf
a: 'one'two""".split("\n")
    text = staticmethod(lambda case: "---\n" + case.replace("¶", "\n") + "\n---\n# Body\n")

    def test_it_reads_the_same_as_a_whole_parser(self):
        for case in self.READ:
            with self.subTest(case):
                self.assertEqual(frontmatter.read(self.text(case)), yaml.load(case.replace("¶", "\n") + "\n", Core))

    def test_or_says_that_it_cannot(self):
        for case in self.REFUSED:
            with self.subTest(case), self.assertRaises(frontmatter.Unreadable):
                frontmatter.read(self.text(case))
        for whole in ("# no header\n", "---\na: 1\n", "", "---\n---\n"):
            with self.subTest(whole), self.assertRaises(frontmatter.Unreadable):
                frontmatter.read(whole)

    def test_real_headers(self):
        """Those of Savia, written by hand over a year. Refusing one is allowed; reading it differently is not."""
        same, refused = 0, []
        for cap in c.index().values():
            if cap.get("origin") and not cap.get("remote") and cap["entry"].endswith("SKILL.md"):
                text = (ROOT / "shared/savia" / cap["entry"]).read_text("utf-8")
                try:
                    head = frontmatter.read(text)
                except frontmatter.Unreadable:
                    refused.append(cap["id"])
                    continue
                self.assertEqual(head, yaml.load(frontmatter.HEAD.match(text).group(1) + "\n", Core), cap["id"])
                same += 1
        self.assertGreater(same, 150)
        self.assertLess(len(refused), 5, refused)


if __name__ == "__main__":
    unittest.main()
