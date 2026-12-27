"""The tools of the catalogue keep their word. This is the only place where they run."""
import hashlib, json, os, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import capabilities, catalog

TOOLS = {c["id"]: c for c in json.loads((ROOT / "index.json").read_text("utf-8"))["capabilities"] if c["kind"] == "tool"}


def snapshot(folder):
    return {p.relative_to(folder).as_posix(): (p.read_bytes() if p.is_file() else None, p.stat().st_mtime_ns) for p in folder.rglob("*")}


class Tests(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.tmp = Path(t.name)

    def run_tool(self, name, *args, cwd=None):
        c = TOOLS[name]
        env = {"PATH": os.environ["PATH"], "HOME": str(self.tmp), "LC_ALL": "C.UTF-8", "TZ": "UTC"}
        cmd = [sys.executable if c["tool"]["file"].endswith(".py") else "sh", str(ROOT / c["path"] / c["tool"]["file"]), *args]
        done = subprocess.run(cmd, cwd=cwd or self.tmp, env=env, capture_output=True, timeout=60)
        self.assertNotIn(b"Traceback", done.stderr)
        return done.returncode, (done.stdout + done.stderr).decode()

    def write(self, **files):
        for name, body in files.items():
            (self.tmp / name.replace("__", ".")).write_text(body, "utf-8")

    def test_each_tool_keeps_its_word(self):
        self.assertGreaterEqual(len(TOOLS), 10)
        for name, c in TOOLS.items():
            with self.subTest(name):
                box = self.tmp / name
                source = ROOT / c["path"]
                shutil.copytree(source / "sample", box) if (source / "sample").is_dir() else box.mkdir()
                before = snapshot(box)
                first, again = (self.run_tool(name, *c["tool"]["sample"], cwd=box) for _ in range(2))
                self.assertEqual(first, (0, (source / "expected.txt").read_text("utf-8")))
                self.assertEqual(first, again)
                self.assertEqual(snapshot(box), before)
                self.assertEqual(hashlib.sha256((source / c["tool"]["file"]).read_bytes()).hexdigest(), c["tool"]["sha256"])
                self.assertLess(len(first[1]), 1600)
                self.assertEqual(self.run_tool(name, "--help")[0], 0)

    def test_what_is_not_a_tool_is_refused(self):
        def broken(change):
            box = self.tmp / "count-working-days"
            shutil.rmtree(box, ignore_errors=True)
            shutil.copytree(ROOT / TOOLS["count-working-days"]["path"], box)
            decl = json.loads((box / "capability.json").read_text("utf-8"))
            change(box, decl)
            (box / "capability.json").write_text(json.dumps(decl), "utf-8")
            with self.assertRaises(catalog.Failure):
                catalog.load_folder(box)

        broken(lambda b, d: d.pop("tool"))
        broken(lambda b, d: d.update(kind="skill"))
        broken(lambda b, d: d["limits"].update(effects=["It writes files."]))
        broken(lambda b, d: (b / "tool.sh").write_text("#!/bin/sh\n"))
        broken(lambda b, d: (b / "tool.py").write_text("print(1)\n"))
        broken(lambda b, d: (b / "tool.py").write_text("#!/usr/bin/env python3\n" + "#" * 40000))
        broken(lambda b, d: (b / "expected.txt").unlink())

    def test_found_and_explained_without_its_code(self):
        for query, name in {"total by month from a csv": "query-table", "enlaces rotos en la documentación": "check-markdown-links",
                            "which tests failed": "summarise-test-results", "días laborables entre dos fechas": "count-working-days",
                            "how risky is this change": "classify-change-risk"}.items():
            self.assertEqual(capabilities.search(query, "tool")[0]["id"], name)
            self.assertIn(name, [c["id"] for c in capabilities.search(query)[:3]])
        text = capabilities.instructions("query-table", brief=True)
        self.assertIn("query-table/tool.py", text)
        self.assertNotIn("import sqlite3", text)
        self.assertIn("(tool)", capabilities.listing([TOOLS["query-table"]], brief=True))

    def test_a_query_only_reads(self):
        self.write(t__csv="a;b\n1;007\n2;x\n")
        self.assertIn("007", self.run_tool("query-table", "SELECT b FROM t WHERE a=1", "t.csv")[1])
        for sql in ("ATTACH 'z.db' AS z", "DROP TABLE t", "INSERT INTO t VALUES (1,2)", "PRAGMA database_list", "SELECT load_extension('x')"):
            code, text = self.run_tool("query-table", sql, "t.csv")
            self.assertEqual((code, "error" in text), (1, True))
        self.assertFalse((self.tmp / "z.db").exists())

    def test_failures_are_not_hidden(self):
        self.write(r__xml='<testsuite><testcase name="ok"/><testcase name="ko"><failure message="1 is not 2"/></testcase></testsuite>',
                   n__trx='<TestRun xmlns="http://x"><Results><UnitTestResult testName="Pay" outcome="Failed" duration="00:00:01.5"><Output><ErrorInfo>'
                          '<Message>Boom</Message></ErrorInfo></Output></UnitTestResult></Results></TestRun>', cut__xml="<testsuite><testc")
        code, text = self.run_tool("summarise-test-results", ".")
        self.assertEqual(code, 1)
        for part in ("2 failed", "FAILED ko: 1 is not 2", "FAILED Pay: Boom", "not read: cut.xml"):
            self.assertIn(part, text)
        (self.tmp / "r.xml").unlink(), (self.tmp / "n.trx").unlink()
        self.write(ok__xml='<testsuite><testcase name="ok"/></testsuite>')
        self.assertEqual(self.run_tool("summarise-test-results", ".")[0], 1)

    def test_a_secret_is_found_and_not_repeated(self):
        value = "k8Jq2vN9" + "xL0pZr"
        self.write(a__py=f'password = "{value}"\nurl = "postgres://app:{value}@db"\nother = os.environ["PASSWORD"]\n')
        code, text = self.run_tool("scan-secrets", ".")
        self.assertEqual((code, "2 possible secrets" in text, value in text), (1, True, False))

    def test_broken_links_are_named(self):
        self.write(a__md="# Café & té\n[x](gone.md) [y](#café--té) [z](#nope) `[w](no.md)`\n```\n[v](no.md)\n```\n")
        code, text = self.run_tool("check-markdown-links", ".")
        self.assertEqual(code, 1)
        self.assertIn("3 relative links in 1 files, 2 broken", text)

    def test_the_risk_of_a_change(self):
        def risk(*paths):
            return self.run_tool("classify-change-risk", *paths)[1].split()[1].rstrip(".")
        for level, paths in {
            "low": ["docs/a.md", "tests/test_a.py", "src/cart.spec.ts"],
            "medium": ["src/author.py", "src/keyboard.ts", "package.json", "src/tokenizer.go"],
            "high": ["src/AuthService.cs", "db/migrations/1.py", ".env.local", "api/openapi.yaml", "odd.xyz"],
            "critical": [".github/workflows/ci.yml", "infra/main.tf", "AGENTS.md", ".claude/settings.json", "config/prod.json"],
        }.items():
            for path in paths:
                self.assertEqual(risk(path), level, path)
        self.assertEqual(risk("docs/a.md", "src/a.py", "infra/main.tf"), "critical")
        self.assertEqual(self.run_tool("classify-change-risk")[0], 1)

    def test_the_risk_of_a_branch_sees_both_names_and_what_is_not_committed(self):
        def git(*args):
            subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *args], cwd=self.tmp, check=True, capture_output=True)
        git("init", "-q", "-b", "main")
        (self.tmp / "auth").mkdir()
        (self.tmp / "auth/a.py").write_text("x = 1\n" * 30)
        git("add", "."), git("commit", "-qm", "a"), git("checkout", "-qb", "work"), git("mv", "auth/a.py", "plain.py"), git("commit", "-qam", "b")
        (self.tmp / "with space.md").write_text("x")
        text = self.run_tool("classify-change-risk", "--since", "main")[1]
        for part in ("risk: high", "auth/a.py (access", "plain.py (code)", "with space.md"):
            self.assertIn(part, text)
        for ref in ("nope", "--output=x"):
            self.assertNotEqual(self.run_tool("classify-change-risk", f"--since={ref}")[0], 0)
        self.assertFalse((self.tmp / "x").exists())

    def test_odd_files_do_not_break_them(self):
        self.write(null__json="null", deep__json="[" * 100000, empty__csv="", odd__cs="a(" * 5000, odd__md="[" * 60000, big__py="x = (" * 500)
        (self.tmp / "bytes.csv").write_bytes(b"\xff\xfea,b\n\x001")
        if hasattr(os, "mkfifo"):
            os.mkfifo(self.tmp / "pipe.md")
        for name in ("repo-overview", "code-outline", "check-markdown-links", "scan-secrets"):
            self.assertEqual(self.run_tool(name, ".")[0], 0, name)
        for f in ("null.json", "deep.json", "empty.csv", "bytes.csv"):
            self.run_tool("profile-table", f), self.run_tool("query-table", "SELECT 1", f), self.run_tool("compare-json", f, f)
        for args in (["2026-02-30", "3"], ["2026-01-02", "2026-01-01"], ["9999-12-30", "9"]):
            self.assertEqual(self.run_tool("count-working-days", *args)[0], 1)
        self.assertIn("2025-12-31", self.run_tool("count-working-days", "2026-01-01", "-1")[1])

    def test_an_incomplete_report_is_not_a_pass(self):
        self.write(one__trx='<TestRun><Results><UnitTestResult testName="pay" /></Results></TestRun>')
        code, out = self.run_tool("summarise-test-results", "one.trx")
        self.assertEqual(code, 1)
        self.assertIn("INCOMPLETE one.trx: 1 without an outcome: pay", out)
        self.write(ok__xml='<testsuite tests="1" failures="0"><testcase name="a"/></testsuite>', bad__xml='<testsuite tests="3" failures="3"/>')
        code, out = self.run_tool("summarise-test-results", ".")
        self.assertEqual(code, 1)
        self.assertIn("bad.xml: announces 3 tests and 3 failures, and details 0 and 0", out)
        (self.tmp / "nested").mkdir()
        (self.tmp / "nested/n.xml").write_text('<testsuites tests="2" failures="1"><testsuite tests="1" failures="0"><testcase name="a"/></testsuite>'
                                               '<testsuite tests="1" failures="1"><testcase name="b"><failure message="no"/></testcase></testsuite></testsuites>')
        self.assertNotIn("INCOMPLETE", self.run_tool("summarise-test-results", "nested")[1])

    def test_decimal_commas_and_wide_rows(self):
        self.write(v__csv="zone;amount\nNorth;10,50\nNorth;1.003,75\n", w__csv="zone;amount\nNorth;12;EXTRA\n", t__csv="zone;amount\nNorth;12;\n")
        ask = "SELECT SUM(amount) AS total FROM v"
        code, out = self.run_tool("query-table", ask, "v.csv")
        self.assertEqual(code, 1)
        self.assertIn("repeat with --decimal ,", out)
        self.assertIn("1014.25", self.run_tool("query-table", ask, "v.csv", "--decimal", ",")[1])
        self.assertIn("decimal comma", self.run_tool("profile-table", "v.csv")[1])
        for tool, args in (("query-table", ("SELECT * FROM w", "w.csv")), ("profile-table", ("w.csv",))):
            code, out = self.run_tool(tool, *args)
            self.assertEqual(code, 1)
            self.assertIn("row 2 has 3 fields", out)
        self.assertEqual(self.run_tool("profile-table", "t.csv")[0], 0)  # an empty extra field loses nothing

    def test_values_that_only_look_the_same(self):
        self.write(m__json='[{"x":1},{"x":"1"}]', a__json='{"n":0.1234567890123456789,"k":1.0}', b__json='{"n":0.1234567890123456790,"k":1}')
        self.assertIn("2 distinct", self.run_tool("profile-table", "m.json")[1])
        out = self.run_tool("compare-json", "a.json", "b.json")[1]
        self.assertIn("1 differences", out)
        self.assertIn("0.1234567890123456789 -> 0.1234567890123456790", out)

    def test_every_agent_is_governed_the_same(self):
        for path in (".claude/settings.json", ".codex/config.toml", ".gemini/settings.json", "GEMINI.md", ".vscode/mcp.json", "opencode.json"):
            self.assertIn("risk: critical", self.run_tool("classify-change-risk", path)[1], path)
        self.assertIn("risk: medium", self.run_tool("classify-change-risk", "app/config.toml")[1])
        self.assertIn("rule of this project", self.run_tool("classify-change-risk", "app/config.toml", "--rule", "critical:app/*.toml")[1])
        self.assertEqual(self.run_tool("classify-change-risk", "a.py", "--rule", "huge:a.py")[0], 2)

    def test_underlined_headings_are_headings(self):
        self.write(a__md="First part\n===========\n\nSecond\n------\n\n[one](#first-part) [two](#second) [no](#third)\n\n- item\n---\n")
        out = self.run_tool("check-markdown-links", "a.md")[1]
        self.assertIn("3 relative links in 1 files, 1 broken", out)


if __name__ == "__main__":
    unittest.main()
