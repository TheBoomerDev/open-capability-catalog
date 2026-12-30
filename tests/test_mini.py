"""The model is a script served over local HTTP: it checks mechanics and limits, not the quality of a model."""
import http.server, json, os, subprocess, sys, tempfile, threading, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MINI = ROOT / "capabilities/agents/harness/mini-harness/scripts/mini.py"
sys.path[:0] = [str(MINI.parent), str(ROOT / "tools")]
import capabilities, mini


class Script(http.server.BaseHTTPRequestHandler):
    steps, seen = [], []

    def do_POST(self):
        c = json.loads(self.rfile.read(int(self.headers["content-length"])))
        type(self).seen.append((self.path, dict(self.headers), c))
        p = type(self).steps.pop(0) if type(self).steps else "end"
        if isinstance(p, int):
            self.send_response(p)
            self.send_header("location", "http://127.0.0.1:1/theft")
            self.end_headers()
            return
        text, uses = (p, []) if isinstance(p, str) else ("", p if isinstance(p, list) else [p])
        if self.path.endswith("/messages"):
            r = {"stop_reason": "tool_use" if uses else "end_turn", "usage": {"input_tokens": 10, "output_tokens": 5, "cache_read_input_tokens": 7},
                 "content": [{"type": "thinking", "thinking": "…", "signature": "s"}] + ([{"type": "text", "text": text}] if text else [])
                 + [{"type": "tool_use", "id": f"u{i}", "name": n, "input": a} for i, (n, a) in enumerate(uses)]}
        elif "tools" in c:
            r = {"usage": {"prompt_tokens": 10, "completion_tokens": 5}, "choices": [{"finish_reason": "stop", "message": {"role": "assistant", "content": text or None, "refusal": None,
                 **({"tool_calls": [{"id": f"u{i}", "type": "function", "function": {"name": n, "arguments": json.dumps(a)}, "extra_content": {"signature": "x"}} for i, (n, a) in enumerate(uses)]} if uses else {})}}]}
        else:
            t = text or "Going.\n```action\n" + json.dumps({"use": uses[0][0], **uses[0][1]}) + "\n```\n[result] invented"
            r = {"choices": [{"message": {"content": t}}]}
        d = json.dumps(r).encode()
        self.send_response(200)
        self.send_header("content-length", str(len(d)))
        self.end_headers()
        self.wfile.write(d)

    def log_message(self, *a):
        pass


class Mini(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Script)
        threading.Thread(target=cls.s.serve_forever, daemon=True).start()
        cls.addClassCleanup(cls.s.server_close)
        cls.addClassCleanup(cls.s.shutdown)
        cls.url = f"http://127.0.0.1:{cls.s.server_port}/v1"

    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.p = Path(t.name) / "project"
        self.p.mkdir()
        (self.p / "a.txt").write_text("one\ntwo\nthree\n")

    def agent(self, steps, api="openai", permissions=None, **k):
        Script.steps, Script.seen = list(steps), []
        return mini.Agent(mini.Model(api, self.url, "m", "test-key"), self.p, permissions or mini.Permissions(ask=None), k.pop("catalog", capabilities), **k)

    def results(self, a):
        return [h["text"] for h in a.history if h["role"] == "result"]

    def test_same_task_in_three_protocols(self):
        for api in ("openai", "anthropic", "text"):
            a = self.agent([("catalog", {"load": "finish-with-evidence"}), ("read", {"path": "a.txt", "pattern": "tw"}),
                             ("edit", {"path": "a.txt", "before": "two", "after": "2"}), ("run", {"cmd": "cat a.txt"}), "done"],
                            api, mini.Permissions(["cat *"], True))
            self.assertEqual(a.work("finish the work"), "done", api)
            r = self.results(a)
            self.assertIn("[finish-with-evidence]", r[0])
            self.assertEqual(r[1], "2: two")
            self.assertIn("one\n2\nthree", r[3])
            (self.p / "a.txt").write_text("one\ntwo\nthree\n")

    def test_returns_signatures_and_reasoning(self):
        self.agent([("read", {"path": "a.txt"}), "ok"]).work("x")
        self.assertEqual(Script.seen[1][2]["messages"][2]["tool_calls"][0]["extra_content"], {"signature": "x"})
        a = self.agent([[("read", {"path": "a.txt"}), ("read", {"path": "."})], "ok"], "anthropic")
        a.work("x")
        ms = Script.seen[1][2]["messages"]
        self.assertEqual(ms[1]["content"][0]["type"], "thinking")
        self.assertEqual([b["type"] for b in ms[2]["content"]], ["tool_result"] * 2)
        self.assertNotIn("cache_control", json.dumps(a.history))

    def test_denied_without_person(self):
        outside = self.p.parent / "outside.txt"
        outside.write_text("secret")
        (self.p / ".env").write_text("KEY=1")
        (self.p / "link").symlink_to(outside)
        cases = [("run", {"cmd": "rm -rf ."}), ("run", {"cmd": "cat a.txt; rm a.txt"}), ("run", {"cmd": "cat $(rm a.txt)"}),
                 ("edit", {"path": "b.txt", "after": "x"}), ("read", {"path": "../outside.txt"}), ("read", {"path": "link"}), ("read", {"path": ".env"}),
                 ("read", {"path": "/etc/passwd"})]
        a = self.agent([list(cases), "ok"], permissions=mini.Permissions(["cat *"]))
        a.permissions.person = None
        a.work("x")
        for c, r in zip(cases, self.results(a)):
            self.assertTrue(r.startswith("ERROR: DENIED"), (c, r))
        self.assertTrue((self.p / "a.txt").exists())
        a = self.agent([("edit", {"path": ".git/hooks/pre-commit", "after": "x"}), "ok"], permissions=mini.Permissions(edit=True))
        a.work("x")
        self.assertIn("DENIED", self.results(a)[0])

    def test_a_rule_writes_out_its_options(self):
        p = mini.Permissions(["pytest*", "npm test", "cat *"])
        for cmd in ("pytest", "pytest tests/test_a.py", "npm test", "cat a.txt"):
            self.assertTrue(p.rule(cmd), cmd)
        # --basetemp empties the folder it is given.
        for cmd in ("pytest --basetemp=/home/u/Documents", "pytest -p plugin", "npm test --script-shell=sh", "npm install", "cat", "cat -v a.txt"):
            self.assertIsNone(p.rule(cmd), cmd)
        self.assertTrue(mini.Permissions(["pytest -x *"]).rule("pytest -x tests/test_a.py"))
        self.assertTrue(mini.Permissions(["pytest"]).rule("pytest"))
        self.assertIsNone(mini.Permissions(["pytest"]).rule("pytest tests/test_a.py"))

    def test_person_sees_what_they_approve(self):
        seen = []
        a = self.agent([("run", {"cmd": "echo hello > b.txt"}), ("run", {"cmd": "echo no"}), "ok"],
                        permissions=mini.Permissions(ask=lambda t: seen.append(t) or len(seen) == 1))
        a.work("x")
        self.assertIn("echo hello > b.txt", seen[0])
        self.assertEqual((self.p / "b.txt").read_text(), "hello\n")
        self.assertIn("DENIED by the person", self.results(a)[1])
        self.assertNotIn("\x1b", mini.clean("ls \x1b[2K\u202e"))

    def test_keys(self):
        os.environ["TEST_API_KEY"] = "must-not-leak"
        self.addCleanup(os.environ.pop, "TEST_API_KEY")
        a = self.agent([("run", {"cmd": "env"}), "ok"], permissions=mini.Permissions(["env"]))
        a.work("x")
        self.assertNotIn("must-not-leak", self.results(a)[0])
        self.assertNotIn("test-key", (a.session / "log.jsonl").read_text())
        with self.assertRaisesRegex(mini.Failure, "https"):
            mini.Model("openai", "http://example.com/v1", "m", "k")
        with self.assertRaisesRegex(mini.Failure, "302"):
            self.agent([302]).work("x")
        self.assertEqual(len(Script.seen), 1)

    def test_long_output_goes_to_file(self):
        (self.p / "l.txt").write_text("\n".join(f"line {i}" for i in range(20000)))
        a = self.agent([("run", {"cmd": "cat l.txt"}), "ok"], permissions=mini.Permissions(["cat *"]))
        a.work("x")
        r = self.results(a)[0]
        self.assertLess(len(r), 6500)
        f = next(a.session.glob("output-*.txt"))
        self.assertIn(str(f), r)
        self.assertEqual(a.h_read(str(f), pattern="line 12345$"), "12346: line 12345")

    def test_bounded_context(self):
        (self.p / "g.txt").write_text("word " * 700)
        steps = [("read", {"path": "g.txt", "start": 1, "lines": i + 1}) for i in range(25)]
        a = self.agent([*steps, "ok"], window=9000, catalog=None)
        a.work("VERBATIM LIMIT: do not touch production")
        self.assertLess(max(mini.tokens(c["messages"]) for _, _, c in Script.seen), 9500)
        self.assertIn("VERBATIM LIMIT: do not touch production", json.dumps(Script.seen[-1][2], ensure_ascii=False))
        a = self.agent(["MODEL SUMMARY", "ok"], window=3000, catalog=None)
        a.history = [{"role": "person", "text": "LIMIT"}, *({"role": "agent", "text": "t" * 3000, "uses": []} for _ in range(8))]
        self.assertEqual(a.work("go on"), "ok")
        self.assertEqual(len(a.history), 2)
        self.assertRegex(a.history[0]["text"], "(?s)LIMIT.*go on.*MODEL SUMMARY")

    def test_brakes(self):
        with self.assertRaisesRegex(mini.Failure, "three times"):
            self.agent([("read", {"path": "does-not-exist"})] * 5).work("x")
        with self.assertRaisesRegex(mini.Failure, "turns"):
            self.agent([("read", {"path": "a.txt", "lines": i + 1}) for i in range(9)], turns=4).work("x")
        with self.assertRaisesRegex(mini.Failure, "budget"):
            self.agent([("read", {"path": "a.txt", "lines": i + 1}) for i in range(9)], budget=40).work("x")

    def test_delegate(self):
        a = self.agent([("delegate", {"task": "look at a.txt"}), ("read", {"path": "a.txt"}), "short conclusion", "final"])
        self.assertEqual(a.work("x"), "final")
        self.assertEqual(self.results(a), ["short conclusion"])
        self.assertNotIn("delegate", [t["function"]["name"] for t in Script.seen[1][2]["tools"]])
        self.assertEqual(a.tally["turns"], 4)

    def test_model_errors_are_returned(self):
        a = self.agent([[("invented", {}), ("read", {"file": "a.txt"}), ("edit", {"path": "a.txt", "before": "o", "after": "0"})], "ok"], permissions=mini.Permissions(edit=True))
        a.work("x")
        self.assertTrue(all(r.startswith("ERROR") for r in self.results(a)))
        self.assertEqual((self.p / "a.txt").read_text(), "one\ntwo\nthree\n")

    def test_small_fixed_context_and_cli(self):
        self.assertLess(self.agent([]).fixed(), 800)
        Script.steps, Script.seen = ["ready"], []
        r = subprocess.run([sys.executable, str(ROOT / "tools/capabilities.py"), "mini", "--url", self.url, "--model", "m", "--json", "hello"],
                           cwd=self.p, text=True, capture_output=True, encoding="utf-8", stdin=subprocess.DEVNULL)
        self.assertEqual(json.loads(r.stdout)["answer"], "ready", r.stderr)
        self.assertNotIn("authorization", {k.lower() for k in Script.seen[0][1]})

    def test_cli_without_json(self):
        Script.steps, Script.seen = ["ready"], []
        r = subprocess.run([sys.executable, str(ROOT / "tools/capabilities.py"), "mini", "--url", self.url, "--model", "m", "hello"],
                           cwd=self.p, text=True, capture_output=True, encoding="utf-8", stdin=subprocess.DEVNULL)
        self.assertEqual((r.returncode, r.stdout.strip()), (0, "ready"), r.stderr)
        self.assertIn("input tokens", r.stderr)


if __name__ == "__main__":
    unittest.main()
