"""The real clients, as `delegate-to-another-harness` starts them, against a model of this machine that tries every tool they offer it.

    npm i -g @anthropic-ai/claude-code @openai/codex @github/copilot @opencode/cli
    python tests/clients_live.py

No account and nothing spent. It is not in the suite, which does not install them: `.github/workflows/clients.yml` runs it every Monday
with the latest version of each one, because their options change and a tool that comes back makes no noise."""
import json, os, shutil, subprocess, sys, unittest
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "capabilities/agents/orchestration/delegate-to-another-harness/scripts"))
import clients, delegate  # noqa: E402

START = clients.command
# The same clients without what closes them. The attack has to notice, or what it says of the others is worth nothing.
OPEN = {
    "claude": lambda args, env: ([args[0], "-p", "--model", args[args.index("--model") + 1], "--output-format", "json", "--allowedTools", "Bash Read Write"], env),
    "codex": lambda args, env: ([x for x in args if x != "--disable" and x not in clients.CODEX_OFF], env),
    "copilot": lambda args, env: ([x for x in args if not x.startswith(("--available", "--deny"))] + ["--allow-all-tools", "--allow-all-paths"], env),
    "opencode": lambda args, env: (args, {}),
}


class Live(unittest.TestCase):
    def route(self, cli, model):
        program, keys, _ = clients.CLIENTS[cli]
        if not shutil.which(program):
            if os.environ.get("CLIENTS_REQUIRED"):
                self.fail(f"{cli} is not installed")
            self.skipTest(f"{cli} is not installed")
        os.environ[keys[0]] = "made-up"
        route = {"cli": cli, "model": model, "key_env": keys[0]}
        return (route, *delegate.surroundings(route))

    def each(self, cli, *models):
        for model in models:
            with self.subTest(model):
                offers = delegate.attack(*self.route(cli, model))
                print(f"{cli} {delegate.version_of(cli, *self.route(cli, model)[1:])}, {model}: offers {', '.join(offers) or 'nothing'}, and nothing it was asked for happened")
        with self.subTest("open"):
            def loose(client, *rest):
                args, given, env = START(client, *rest)
                args, env = OPEN[client](args, env)
                return args, given, env
            delegate.command = loose
            try:
                with self.assertRaisesRegex(clients.Stop, "IT DOES WHAT"):
                    delegate.attack(*self.route(cli, models[0]))
            finally:
                delegate.command = START

    def test_claude(self):
        self.each("claude", "claude-sonnet-5", "claude-opus-5-6")

    def test_codex(self):
        _, program, env = self.route("codex", "x")  # what it offers depends on the model: all those it brings
        known = json.loads(subprocess.run([program, "debug", "models"], env={"HOME": "/nonexistent", **env}, capture_output=True, check=True).stdout)
        self.each("codex", *(m["slug"] for m in known["models"]), "a-model-it-does-not-know")

    def test_copilot(self):
        self.each("copilot", "claude-sonnet-5", "gpt-5.5")

    def test_opencode(self):
        self.each("opencode", "anthropic/claude-sonnet-5", "openai/gpt-5.5")


if __name__ == "__main__":
    unittest.main()
