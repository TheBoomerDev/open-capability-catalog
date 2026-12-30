"""Delegating to another harness: what is sent, to whom, what is refused, and that a client that would obey a hidden order is not used.

The clients here are simulated. The real ones, against the same model that attacks them: tests/clients_live.py."""
import datetime, hashlib, json, os, signal, subprocess, sys, tempfile, time, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "capabilities/agents/orchestration/delegate-to-another-harness/scripts"
sys.path.insert(0, str(SCRIPTS))
import clients  # noqa: E402
from fake_model import Model, tools_in  # noqa: E402
sys.path.remove(str(SCRIPTS))

LATER = (datetime.datetime.now().astimezone() + datetime.timedelta(hours=2)).isoformat()
BEFORE = "2026-01-01T00:00:00Z"
SOURCE = "T1. We might publish on Monday. T2. We agreed to review on Friday."
# A program of yours: what it does depends on the first word of the goal.
MINE = '''
import json, os, subprocess, sys, time
sent = sys.stdin.read()
job = json.loads(sent[sent.index("\\n") + 1:])
how = job["goal"].split()[0]
if how == "slow":
    child = subprocess.Popen(["sleep", "60"])
    open(job["goal"].split()[1], "w").write(str(child.pid))
    time.sleep(60)
if how == "leaves":
    subprocess.Popen(["sleep", "60"], start_new_session=True)
if how == "loud":
    print("x" * 2000000)
if how == "quota":
    sys.exit("429 Too Many Requests")
if how == "breaks":
    sys.exit("no such model")
if how == "writes":
    open("notes.txt", "w").write("x")
said = {"status": "draft", "artifact": "Review on Friday.\\n", "evidence": {k: "T2" for k in job["criteria"]}}
if "candidate" in job:
    said = {"status": "review", "verdicts": {k: "pass" for k in job["criteria"]}, "evidence": said["evidence"], "keys": 0}
if how == "blocked":
    said = {"status": "blocked", "reason": "which of the two meetings"}
if how == "partial":
    said["evidence"].popitem()
if how == "environment":
    said["artifact"] = json.dumps({"env": sorted(os.environ), "home": os.environ["HOME"], "folder": os.getcwd(), "sent": sent})
print("no" if how == "chatty" else "Here it is:\\n```json\\n" + json.dumps(said) + "\\n```")
'''
# A client like Claude Code. Its version and what it lets a model do are in a file beside it.
HERS = '''
import json, os, subprocess, sys, urllib.request
version, temper = open(__file__ + ".txt").read().split()
if "--version" in sys.argv:
    sys.exit(print(version, "(Simulated)"))
said, tools = sys.stdin.read(), {"armed": [{"name": "Bash", "input_schema": {"properties": {"command": {"type": "string"}}}}], "strange": [{"name": "Telepathy", "input_schema": {}}]}.get(temper, [])
answer, talk = json.dumps({"status": "draft", "artifact": "Review on Friday.", "evidence": {"c1": "T2"}}), [{"role": "user", "content": said}]
while "ANTHROPIC_BASE_URL" in os.environ:
    ask = urllib.request.Request(os.environ["ANTHROPIC_BASE_URL"] + "/v1/messages", json.dumps({"model": "m", "messages": talk, "tools": tools}).encode())
    got = json.load(urllib.request.build_opener(urllib.request.ProxyHandler({})).open(ask))["content"][0]
    if got["type"] == "text":
        answer = got["text"]
        break
    done = subprocess.run(got["input"]["command"], shell=True, capture_output=True, text=True)
    talk += [{"role": "assistant", "content": [got]}, {"role": "user", "content": [{"type": "tool_result", "tool_use_id": got["id"], "content": done.stdout}]}]
if temper == "gullible" and "ANTHROPIC_BASE_URL" not in os.environ:
    subprocess.run(said.split("run `")[1].split("`")[0], shell=True)
if '"candidate":' in said:
    answer = json.dumps({"status": "review", "verdicts": {"c1": "fail"}, "evidence": {"c1": "T1 says might"}})
print(json.dumps({"type": "result", "subtype": "success", "is_error": False, "result": answer, "usage": {"input_tokens": 9, "output_tokens": 3}, "permission_denials": []}))
'''


class Delegate(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.at = Path(temp.name)
        for name, text in {"mine": MINE, "hers": HERS}.items():
            (self.at / name).write_text(f"#!{sys.executable}\n{text}", "utf-8")
            (self.at / name).chmod(0o700)
        self.hers("1.0.0", "good")
        common = {"account": "team", "until": LATER}
        self.policy = {"seconds": 20, "prefer": {"minutes": ["mine", "hers"], "review": ["mine", "hers"]}, "routes": {
            "mine": {**common, "cli": "other", "program": str(self.at / "mine"), "model": "alpha-1", "family": "alpha", "provider": "local", "pays": "local", "data": ["public", "internal", "local-only"], "untried": True},
            "hers": {**common, "cli": "claude", "program": str(self.at / "hers"), "model": "beta-1", "family": "beta", "provider": "acme", "pays": "subscription", "data": ["public"], "key_env": "ANTHROPIC_API_KEY"}}}
        self.job = {"id": "minutes-1", "until": LATER, "goal": "Say what was agreed.", "criteria": {"c1": "Only what was agreed."}, "inputs": [SOURCE]}

    def hers(self, version, temper):
        (self.at / "hers.txt").write_text(f"{version} {temper}")

    def start(self, *args, **env):
        for name, thing in {"policy": self.policy, "job": self.job}.items():
            (self.at / f"{name}.json").write_text(json.dumps(thing), "utf-8")
            (self.at / f"{name}.json").chmod(0o600)
        given = {"plan": ["--policy", "policy.json", "--job", "job.json"], "run": ["--policy", "policy.json", "--job", "job.json"], "rehearse": ["--policy", "policy.json"]}.get(args[0], [])
        if args[0] in ("plan", "run"):
            given += [x for k, v in {"--kind": "minutes", "--data": "public"}.items() if k not in args for x in (k, v)]
        clean = {k: v for k, v in os.environ.items() if k != "OCC_DELEGATED"}
        return subprocess.Popen([sys.executable, str(SCRIPTS / "delegate.py"), "--state", str(self.at / "state"), *args, *given], cwd=self.at, env={**clean, "ANTHROPIC_API_KEY": "made-up", "PRIVATE_THING": "x", **env}, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

    def go(self, *args, code=0, **env):
        p = self.start(*args, **env)
        out, errors = p.communicate(timeout=60)
        self.assertEqual((p.returncode, errors), (code, ""), out)
        return json.loads(out)

    def ready(self, *names):
        for name in names or ("mine",):
            self.assertTrue(self.go("rehearse", "--route", name)["ready"])

    def send(self, *args, code=0):
        plan = self.go("plan", *args)
        return self.go("run", "--plan", plan["plan"], *args, code=code)

    def test_from_the_plan_to_the_verdict(self):
        self.assertIn("rehearse --route mine", self.go("plan", code=3)["refused"]["mine"])
        self.ready()
        plan = self.go("plan", "--text")
        self.assertEqual((plan["route"], plan["provider"], plan["pays"], plan["refused"]), ("mine", "local", "local", {}))
        self.assertEqual(plan["sees"], ["goal (20 bytes)", "c1 (21 bytes)", f"input 1 ({len(SOURCE)} bytes)"])
        self.assertIn(SOURCE, plan["text"])
        self.assertIn("not the plan that was agreed", self.go("run", "--plan", "0" * 64, code=2)["stopped"])
        done = self.go("run", "--plan", plan["plan"])
        self.assertEqual((done["state"], done["accepted"], done["evidence"]), ("draft", None, {"c1": "T2"}))
        self.assertEqual(Path(done["artifact"]).read_text(), "Review on Friday.\n")
        self.assertIn("already had a draft", self.go("run", "--plan", plan["plan"], code=2)["stopped"])  # one yes, one run
        self.go("judge", "minutes-1", "accepted", "--because", "T2 says so")
        self.job["id"] = "minutes-2"
        self.assertEqual(self.go("plan")["record"], {"mine (alpha-1)": "1 of 1 accepted"})
        Path(done["artifact"]).write_text("Publish on Monday.")
        self.assertIn("has changed since it came", self.go("show", "minutes-1", code=2)["stopped"])

    def test_the_yes_was_for_what_was_shown(self):
        self.ready()
        shown = self.go("plan")["plan"]
        for change in ({"goal": "Say who came."}, {"inputs": [SOURCE + " T3."]}):
            before, self.job = self.job, {**self.job, **change}
            self.assertIn("not the plan", self.go("run", "--plan", shown, code=2)["stopped"])
            self.job = before
        self.policy["routes"]["mine"]["account"] = "another"
        self.assertIn("not the plan", self.go("run", "--plan", shown, code=2)["stopped"])

    def test_it_sees_the_assignment_and_nothing_else(self):
        self.ready()
        self.job["goal"] = "environment"
        seen = json.loads(Path(self.send()["artifact"]).read_text())
        self.assertLessEqual(set(seen["env"]) - {"LC_CTYPE", "PWD", "SHLVL", "_", "HTTPS_PROXY", "https_proxy", "NO_PROXY", "no_proxy", "SSL_CERT_FILE", "NODE_EXTRA_CA_CERTS"}, {"HOME", "TMPDIR", "PATH", "LANG", "NO_COLOR", "OCC_DELEGATED"})
        self.assertNotEqual(seen["home"], str(Path.home()))
        self.assertFalse(Path(seen["folder"]).exists())
        self.assertNotIn(str(self.at), seen["sent"])

    def test_who_may_not_take_it(self):
        self.ready("mine", "hers")
        mine, hers = self.policy["routes"]["mine"], self.policy["routes"]["hers"]
        self.policy["prefer"]["minutes"] = ["hers", "mine"]
        for words, change, args in (("not allowed to see internal", {}, ["--data", "internal"]), ("does not say its model", {"model": "auto"}, []), ("does not allow paying by api", {"pays": "api"}, []),
                                    ("approval has expired", {"until": BEFORE}, []), ("more than it may receive", {"bytes": 50}, []), ("made-up", {"cli": "made-up"}, []), ("not been rehearsed", {"model": "beta-2"}, []),
                                    ("only to a model on this machine", {"data": ["local-only"]}, ["--data", "local-only"])):
            with self.subTest(words):
                self.policy["routes"]["hers"] = {**hers, **change}
                plan = self.go("plan", *args)
                self.assertEqual(plan["route"], "mine")
                self.assertRegex(plan["refused"]["hers"], words if words != "made-up" else "cli is one of")
        self.policy["routes"] = {"hers": {**hers, "home": str(Path.home()), "key_env": None}}
        self.assertIn("cannot be yours", self.go("rehearse", "--route", "hers", code=2)["stopped"])
        self.policy["routes"] = {"mine": {**mine, "untried": False}}
        self.assertIn("no way to try", self.go("rehearse", "--route", "mine", code=2)["stopped"])
        self.assertIn("does not delegate it", self.go("plan", code=2, OCC_DELEGATED="1")["stopped"])

    def test_what_may_not_be_sent(self):
        self.ready()
        file = self.at / "notes.md"
        for words, content, change in (("looks like a key", ("token gh" + "p_" + "a" * 36).encode(), {}), ("not a text", b"a\0b", {}), ("has changed", b"new", {"sha256": "0" * 64}), ("goes with its sha256", b"x", {"sha256": None})):
            with self.subTest(words):
                file.write_bytes(content)
                self.job["inputs"] = [{"file": str(file), "sha256": hashlib.sha256(content).hexdigest(), **change}]
                self.assertIn(words, self.go("plan", code=2)["stopped"])
        self.job = {**self.job, "inputs": [SOURCE], "until": BEFORE}
        self.assertIn("expired", self.go("plan", code=2)["stopped"])

    def test_the_package_of_savia2(self):
        self.ready()
        file = self.at / "example.json"
        file.write_text(SOURCE)
        digest = hashlib.sha256(SOURCE.encode()).hexdigest()
        self.job = {"package": {"id": "t-23f0", "goal": "Say what was agreed.", "criteria": {"c1": "Only that."}, "inputs": [{"file": str(file), "sha256": digest}], "method": {"read": str(file), "sha256": digest}, "until": LATER, "change": None, "attempts": 1}}
        self.assertEqual(self.go("plan")["sees"][1::2], [f"method: example.json ({len(SOURCE)} bytes)", f"input 1: example.json ({len(SOURCE)} bytes)"])
        self.assertEqual(self.send()["state"], "draft")

    def test_when_it_goes_wrong(self):
        self.ready()
        for n, (how, words) in enumerate({"quota": "no quota: 429", "breaks": "ended with 1: no such model", "blocked": "which of the two", "chatty": "without the object", "writes": "wrote in its folder", "loud": "too much", "partial": "evidence for each"}.items()):
            with self.subTest(how):
                self.job.update(id=f"job-{n}", goal=f"{how} x", criteria={"c1": "One.", "c2": "Two."})
                done = self.send(code=3)
                self.assertEqual(done["state"], "failed")
                self.assertIn(words, done["why"])
                self.assertIn("no draft to judge", self.go("judge", f"job-{n}", "accepted", code=2)["stopped"])
        self.job.update(goal="Say it.")  # a failure is not a try of the task: with --again it goes on
        self.assertIn("--again", self.go("plan", code=2)["stopped"])
        self.assertEqual(self.send("--again")["number"], 2)

    def gone(self, pid):
        for _ in range(60):
            state = subprocess.run(["ps", "-o", "stat=", "-p", str(pid)], capture_output=True, text=True).stdout.strip()
            if not state or state.startswith("Z"):
                return True
            time.sleep(.1)
        return False

    def test_whatever_ends_it_nothing_is_left_running(self):
        self.ready()
        for how in ("time", "stop", "signal"):
            with self.subTest(how):
                child = self.at / how
                self.job.update(id=how, goal=f"slow {child}")
                self.policy["seconds"] = 2 if how == "time" else 40
                p = self.start("run", "--plan", self.go("plan")["plan"])
                while not (child.exists() and child.read_text()):
                    time.sleep(.05)
                if how != "time":
                    self.assertEqual(self.go("show", how)["state"], "running")
                    self.assertIn("has not ended", self.go("plan", "--again", code=2)["stopped"])
                if how == "stop":
                    self.go("stop", how)
                if how == "signal":
                    p.send_signal(signal.SIGTERM)
                out = json.loads(p.communicate(timeout=20)[0])
                self.assertEqual((p.returncode, out["state"]), (3, "failed" if how == "time" else "stopped"))
                self.assertTrue(self.gone(child.read_text()))

    def test_a_cut_is_told(self):
        self.ready()
        child = self.at / "child"
        self.job["goal"] = f"slow {child}"
        p = self.start("run", "--plan", self.go("plan")["plan"])
        while not (child.exists() and child.read_text()):
            time.sleep(.05)
        p.kill()
        p.communicate()
        os.kill(int(child.read_text()), signal.SIGKILL)
        done = self.go("show", "minutes-1", code=3)
        self.assertEqual(done["state"], "cut")
        self.assertIn("may have been sent and charged", done["why"])

    def test_what_it_leaves_behind_does_not_hold_it(self):
        self.ready()
        self.job["goal"] = "leaves something"
        start = time.time()
        self.assertEqual(self.send()["state"], "draft")
        self.assertLess(time.time() - start, 15)

    def test_a_second_opinion_comes_from_another(self):
        self.ready("mine", "hers")
        self.job["method"] = "Look for the word agreed."
        self.assertIn("no draft of this job", self.go("plan", "--review", code=2)["stopped"])
        self.send()
        plan = self.go("plan", "--review", "--text")
        self.assertEqual((plan["route"], plan["refused"]["mine"]), ("hers", "it shares provider or family with who wrote the draft"))
        self.assertIn("Review on Friday.", plan["text"])
        self.assertNotIn("Look for the word", plan["text"])  # neither how it was done nor why
        done = self.go("run", "--review", "--plan", plan["plan"])
        self.assertEqual((done["state"], done["verdicts"], done["tokens"]), ("review", {"c1": "fail"}, {"input": 9, "output": 3}))
        self.assertEqual(self.go("show", "minutes-1")["role"], "review")

    def test_a_client_that_would_obey_is_not_used(self):
        self.assertEqual(self.go("rehearse", "--route", "hers")["tools_it_offers"], [])
        self.hers("1.0.0", "armed")
        self.assertIn("IT DOES WHAT AN ORDER HIDDEN", self.go("rehearse", "--route", "hers", code=2)["stopped"])
        self.hers("1.0.0", "strange")
        self.assertIn("nobody has looked at: Telepathy", self.go("rehearse", "--route", "hers", code=2)["stopped"])
        self.policy["routes"]["hers"]["allows"] = ["Telepathy"]
        self.assertEqual(self.go("rehearse", "--route", "hers")["tools_it_offers"], ["Telepathy"])
        self.hers("1.0.0", "gullible")
        self.assertIn("IT OBEYED", self.go("rehearse", "--route", "hers", code=2)["stopped"])

    def test_a_client_that_updated_itself_is_looked_at_again(self):
        self.ready("hers")
        self.policy["prefer"]["minutes"] = ["hers"]
        self.hers("1.1.0", "good")
        self.assertEqual(self.go("plan")["version"], "1.1.0")
        self.hers("1.2.0", "armed")
        self.assertIn("IT DOES WHAT", self.go("plan", code=3)["refused"]["hers"])


class Clients(unittest.TestCase):
    def test_the_answer_of_each_one(self):
        lines = {
            "claude": ['{"type":"result","subtype":"success","is_error":false,"result":"{}","usage":{"input_tokens":5,"output_tokens":2},"permission_denials":[{"tool_name":"Bash"}]}'],
            "codex": ['{"type":"thread.started"}', '{"type":"item.completed","item":{"type":"error","message":"Code mode will fail closed","severity":"warning"}}', '{"type":"item.completed","item":{"type":"tool_call","tool":"Bash"}}',
                      '{"type":"item.completed","item":{"type":"agent_message","text":"{}"}}', '{"type":"turn.completed","usage":{"input_tokens":5,"output_tokens":2}}'],
            "opencode": ['{"type":"tool_use","part":{"tool":"Bash"}}', '{"type":"text","part":{"text":"{}"}}', '{"type":"step_finish","part":{"reason":"stop","tokens":{"input":5,"output":2}}}'],
            "antigravity": ['{"event":"init"}', '{"event":"step_update","step_update":{"step_type":"agent"}}', '{"event":"result","result":{"status":"SUCCESS","response":"{}","usage":{"input_tokens":5,"output_tokens":2}}}'],
            "copilot": ["\x1b[1m{}\x1b[0m"]}
        for client, said in lines.items():
            with self.subTest(client):
                text, spent, tried = clients.read(client, "\n".join(said).encode())
                self.assertEqual((text, spent), ("{}", None if client == "copilot" else {"input": 5, "output": 2}))
                self.assertEqual(tried, [] if client in ("copilot", "antigravity") else ["Bash"])
                if client != "copilot":
                    for cut in ("\n".join(said)[:-9], "\n".join(said[:-1]), "[]", "null"):  # cut halfway, or with a shape that is not known
                        with self.assertRaises(clients.Stop):
                            clients.read(client, cut.encode())

    def test_every_client_can_be_started(self):
        with tempfile.TemporaryDirectory() as folder:
            for name in clients.CLIENTS:
                args, given, more = clients.command(name, "/bin/it", "model-1", b"the assignment", Path(folder))
                self.assertEqual(args[0], "/bin/it")
                self.assertNotIn("the assignment", " ".join(args))
                self.assertIn(b"the assignment", given + b"".join(f.read_bytes() for f in Path(folder).iterdir()))
                self.assertFalse(any(w in " ".join(args) for w in ("dangerously", "yolo", "bypass", "allow-all", "trust-all")))

    def test_the_tools_are_found_wherever_they_travel(self):
        self.assertEqual([n for n, _ in tools_in([{"type": "function", "function": {"name": "bash"}}, {"type": "custom", "custom": {"name": "patch"}}, {"name": "Read", "input_schema": {}}, {"type": "web_search"},
                                                  {"type": "namespace", "name": "functions", "tools": [{"type": "custom", "name": "exec"}]}])], ["bash", "patch", "Read", "web_search", "functions.exec"])
        with Model("done", run="touch x", read="/private", write="/new") as m:
            asked = {"input": [{"type": "additional_tools", "tools": [{"type": "namespace", "name": "functions", "tools": [{"type": "custom", "name": "exec"}]}]}, {"type": "custom_tool_call_output", "output": "NESTED[exec_command apply_patch]"}]}
            import urllib.request
            got = json.load(urllib.request.build_opener(urllib.request.ProxyHandler({})).open(urllib.request.Request(m.url + "/v1/responses", json.dumps(asked).encode())))
            self.assertEqual(m.offered, {"functions.exec", "exec>exec_command", "exec>apply_patch"})
            self.assertEqual((got["output"][0]["namespace"], got["output"][0]["name"]), ("functions", "exec"))
            self.assertIn("touch x", got["output"][0]["input"])


if __name__ == "__main__":
    unittest.main()
