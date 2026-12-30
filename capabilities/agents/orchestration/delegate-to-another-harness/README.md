# Delegate to another harness or provider

Hands one bounded draft, or an independent review, to another command-line agent (Claude Code, Codex, Copilot, OpenCode, Kiro, Antigravity or a program of yours) without giving it tools, files or authority. Use it to combine providers, to spend the quota of another subscription, or to have work refuted by a model of another family (second opinion, multi-provider, model routing, meta-orchestration).

- [Method](SKILL.md)
- [How to prepare it and use the program](OPERATIONS.md)
- [The program](scripts/delegate.py), [how each client is started](scripts/clients.py) and [the false model that attacks it](scripts/fake_model.py)
- Examples: [policy](examples/policy.json), [job](examples/job.json) and [a program of yours for a model on your machine](examples/ask_local.py)
- [Cases to check it](cases.md)
- [Provenance, and what was tried](provenance.md)

**You get:** a draft or a review with its evidence, the record of who saw what, and a client that was tried before it saw anything.

**Do not use it for:** splitting work among subagents of the same harness (`orchestrate-agents`), nor to let another agent change things: here it only answers.
