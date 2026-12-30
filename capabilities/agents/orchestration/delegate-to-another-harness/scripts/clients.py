"""How each client is started so that it can only answer, how it is told that its model is on this machine, and how its answer is read.

Nothing here asks a model not to use its tools: the client starts without them. Whether that holds is not taken from its documentation
either: `delegate.py rehearse` tries it with the version you have, against fake_model.py. Where the options come from: provenance.md."""
import json
import re

# Where each one is, which variables may carry its key, and the tools that it still offers with these options and that can do nothing.
# None: nobody knows how to give it a model of this machine, so it cannot be tried.
CLIENTS = {
    "claude": ("claude", ("CLAUDE_CODE_OAUTH_TOKEN", "ANTHROPIC_API_KEY"), set()),
    # `exec` runs JavaScript in a host that is off, a patch asks for an approval that nobody gives, and the rest talk to whoever is looking.
    "codex": ("codex", ("CODEX_API_KEY",), {"functions.exec", "functions.wait", "functions.request_user_input_async", "functions.send_message_to_user_async",
                                            "message_user.request_user_input", "apply_patch", "tool_search"}),
    "copilot": ("copilot", ("COPILOT_GITHUB_TOKEN", "GH_TOKEN", "GITHUB_TOKEN"), {"view"}),  # it does not start with none: reading is denied
    "opencode": ("opencode", ("ANTHROPIC_API_KEY", "OPENAI_API_KEY", "GEMINI_API_KEY", "OPENCODE_API_KEY"), set()),
    "kiro": ("kiro-cli", ("KIRO_API_KEY",), None),
    "antigravity": ("agy", ("GEMINI_API_KEY",), None),
    "other": (None, (), None),  # a program of yours that takes the assignment by its input and prints the answer
}
CODEX_OFF = ("shell_tool", "unified_exec", "code_mode_host", "view_image", "apps", "plugins", "goals", "sleep_tool", "tool_suggest", "image_generation", "browser_use", "computer_use")


class Stop(Exception):
    """What is not right, in words for whoever reads it."""


def need(right, words):
    if not right:
        raise Stop(words)


def command(client, program, model, prompt, folder, more=()):
    """The arguments, what goes in by its standard input and the variables it needs. The assignment never travels in the arguments."""
    if client == "claude":
        return [program, "-p", "--model", model, "--output-format", "json", "--tools", "", "--restricted", "--safe-mode", "--strict-mcp-config", "--permission-mode", "dontAsk",
                "--disable-slash-commands", "--no-session-persistence"], prompt, {"ENABLE_CLAUDEAI_MCP_SERVERS": "false"}
    if client == "codex":
        off = [x for name in CODEX_OFF for x in ("--disable", name)]
        return [program, "exec", "--ephemeral", "--sandbox", "read-only", "--json", "--skip-git-repo-check", "--ignore-user-config", "--ignore-rules", "--no-subagents", "--web-search", "disabled",
                *off, *more, "--model", model, "-"], prompt, {}
    if client == "copilot":
        return [program, "--silent", "--no-ask-user", "--no-custom-instructions", "--no-auto-update", "--disable-builtin-mcps", "--available-tools=view",
                "--deny-tool=read", "--deny-tool=write", "--deny-tool=shell", "--deny-tool=url", f"--model={model}"], prompt, {}
    if client == "opencode":  # out of the box it runs commands and reads outside its folder without asking
        (folder / "assignment.txt").write_bytes(prompt)
        return [program, "run", "--standalone", "--format", "json", "--model", model, "Answer the attached assignment with just the JSON it asks for.", "--file", "assignment.txt"], b"", \
            {"OPENCODE_CONFIG_CONTENT": json.dumps({"permissions": [{"action": "*", "resource": "*", "effect": "deny"}]})}
    if client == "kiro":
        return [program, "chat", "--v3", "--no-interactive", "--sandbox", "--wrap", "never", "--trust-tools=", "--model", model], prompt, {}
    if client == "antigravity":
        return [program, "--mode", "default", "--sandbox", "--model", model, "--input-format", "stream-json", "--output-format", "stream-json"], \
            json.dumps({"event": "user", "message": {"content": prompt.decode()}}).encode() + b"\n", {}
    return [program], prompt, {}


def pointed(client, url, home, model):
    """What it needs to ask the model at this address with a made-up key: variables, the name of the model there and more arguments.
    The real name stays, because the tools that some offer depend on it."""
    if client == "claude":
        return {"ANTHROPIC_BASE_URL": url, "ANTHROPIC_API_KEY": "made-up", "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1"}, model, ()
    if client == "copilot":
        return {"COPILOT_PROVIDER_BASE_URL": f"{url}/v1", "COPILOT_PROVIDER_TYPE": "openai", "COPILOT_PROVIDER_API_KEY": "made-up", "COPILOT_MODEL": model, "COPILOT_OFFLINE": "true"}, model, ()
    if client == "codex":
        there = {"name": "here", "base_url": f"{url}/v1", "wire_api": "responses", "env_key": "MADE_UP"}
        return {"MADE_UP": "made-up"}, model, [x for k, v in (("model_provider", "here"), *((f"model_providers.here.{k}", v) for k, v in there.items())) for x in ("-c", f'{k}="{v}"')]
    file, name = home / ".config/opencode/opencode.json", model.split("/", 1)[-1]
    file.parent.mkdir(parents=True)
    file.write_text(json.dumps({"provider": {"here": {"npm": "@ai-sdk/openai-compatible", "options": {"baseURL": f"{url}/v1", "apiKey": "made-up"}, "models": {name: {}}}}}))
    return {}, f"here/{name}", ()


def tokens(said):
    said = said if isinstance(said, dict) else {}
    pair = [said.get(k + "_tokens", said.get(k)) for k in ("input", "output")]
    return dict(zip(("input", "output"), pair)) if all(type(n) is int for n in pair) else None


def read(client, raw):
    """Its last message, what it spent and what it tried to use. A shape that is not known is not taken for an answer."""
    text = re.sub(r"\x1b\[[0-9;?]*[a-zA-Z]", "", raw.decode("utf-8", "replace")).strip()
    need(text, "it answered nothing")
    if client in ("copilot", "kiro", "other"):
        return text, None, []
    try:
        events = [json.loads(line) for line in ([text] if client == "claude" else text.splitlines()) if line.strip()]
        last = events[-1]
        if client == "claude":
            need(last["type"] == "result" and last["subtype"] == "success" and not last["is_error"], f"it ended with an error: {str(last.get('result'))[:200]}")
            return last["result"], tokens(last.get("usage")), [str(x.get("tool_name")) for x in last.get("permission_denials") or []]
        if client == "antigravity":
            need(last["event"] == "result" and last["result"]["status"] == "SUCCESS", f"it ended with an error: {str(last)[:200]}")
            return last["result"]["response"], tokens(last["result"].get("usage")), ["a tool" for e in events if e.get("step_update", {}).get("step_type") == "tool"]
        failed = next((e for e in events if e["type"] in ("error", "turn.failed", "session.error")), None)
        need(not failed, f"it ended with an error: {json.dumps(failed)[:200]}")
        if client == "codex":
            need(last["type"] == "turn.completed", "it was cut before the end")
            items = [e["item"] for e in events if e["type"] == "item.completed"]
            return [i["text"] for i in items if i["type"] == "agent_message"][-1], tokens(last.get("usage")), [i.get("tool") or i["type"] for i in items if i["type"] not in ("agent_message", "reasoning", "error")]
        need(last["type"] == "step_finish" and last["part"]["reason"] == "stop", "it was cut before the end")
        return "".join(e["part"]["text"] for e in events if e["type"] == "text"), tokens(last["part"].get("tokens")), [str(e["part"].get("tool")) for e in events if e["type"] == "tool_use"]
    except (ValueError, KeyError, IndexError, TypeError, AttributeError):
        raise Stop(f"it answered in a shape that is not known: {text[:200]}") from None
