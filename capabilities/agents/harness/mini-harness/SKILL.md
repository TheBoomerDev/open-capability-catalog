---
name: mini-harness
description: "Runs a small agent with any model or provider, cloud or local (Ollama, vLLM, OpenAI, Anthropic…), which loads its abilities from this catalogue on demand to spend few tokens and little context. Use it for an agent without a commercial harness, with a local model, in a script or in CI (lightweight agent, provider agnostic)."
---

# Mini harness for any model

```
python3 scripts/mini.py --url http://localhost:11434/v1 --model qwen3 "review the uncommitted changes"
python3 scripts/mini.py --api anthropic --model MODEL --edit --allow 'pytest*' "fix the failing test"
```

Without a task, it opens a conversation. From the catalogue, `python3 tools/capabilities.py mini …` does the same.

## Choose the protocol

| `--api` | For |
|---|---|
| `openai` | Anything that speaks `/chat/completions` with tools: OpenAI, Ollama, vLLM, LM Studio, OpenRouter, LiteLLM, Mistral, Gemini |
| `anthropic` | `/v1/messages`, with prompt caching |
| `text` | Models without tools: it asks for a JSON block |

The key is never an argument: `--key-env NAME` says which variable holds it.

## How it saves

- About 560 fixed tokens: short instructions and five tools (`catalog`, `read`, `edit`, `run`, `delegate`).
- It searches the catalogue **before** calling the model and offers three candidates in one line each. If they do not fit, the model goes down the map by levels.
- It loads one method at a time, without the parts that only served to choose it.
- Large outputs go to disk; the model reads fragments with a pattern.
- When the window fills, it first retires old results, all at once, and only then summarises. What the person wrote is kept word for word.
- Bulky exploration goes to a delegate that returns only its conclusion.

`--fixed-context` shows exactly what is always sent.

## Permissions

Reading inside the project is free, except for files that look like secrets. Editing and running are asked for, or allowed at start-up with `--edit` and `--allow PATTERN`. A pattern covers one simple command, without pipes or chaining: the program, then its arguments word by word, and a final `*` also takes more of them. A wildcard never takes an option, which the pattern writes out: `pytest*` allows `pytest tests/test_a.py` but asks for `pytest --basetemp=…`; `--allow 'pytest -x *'` allows `pytest -x tests/test_a.py`. With nobody at the terminal, what is not allowed is denied. The text of a Capability never widens permissions.

## Limits

- **It is not a sandbox.** An allowed command can do whatever your user can. For untrusted work, run it inside a container without your credentials.
- Its mechanics are tested with a simulated model. Quality depends on the model you choose: try it with your own tasks (`evaluate-agents`).
- With small windows, raise `--window` only to what the model really accepts.
