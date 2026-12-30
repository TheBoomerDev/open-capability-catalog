# Provenance: Delegate to another harness or provider

The text and the programs are new. The sources contribute criterion and the options of each client; their wording has not been copied.

| Source | What it contributes | Licence |
|---|---|---|
| The author's experiments, and her proposal of a version 1.1.0 | Levels of decision, filters, routers that did not beat a fixed rule, receipts, who proposes and who accepts, and a second opinion from another provider and family | Own |
| [gonzalezpazmonica/yema](https://github.com/gonzalezpazmonica/yema/blob/ba51a175641266933d0598df24db0c1c72631d6a/docs/codex-garantias.md) | Equivalence of guarantees between harnesses | MIT |
| [Claude Code, reference of the command line](https://code.claude.com/docs/en/cli-reference) | `--tools ""`, `--restricted`, `--safe-mode`, `--strict-mcp-config` and its answer in JSON | Cited, nothing copied |
| [Codex, without a person](https://developers.openai.com/codex/noninteractive) | `codex exec`, its events and `CODEX_API_KEY` | Cited, nothing copied |
| [Copilot, from a program](https://docs.github.com/en/copilot/how-tos/copilot-cli/automate-copilot-cli/run-cli-programmatically) | The assignment by its input, and what limits its tools | Cited, nothing copied |
| [OpenCode, permissions](https://opencode.ai/docs/permissions/) | Denying everything from a variable | Cited, nothing copied |
| [Kiro, without a person](https://kiro.dev/docs/cli/headless/) | What it denies when nobody can approve, and its key | Cited, nothing copied |
| [Antigravity, without a person](https://antigravity.google/docs/cli/headless/) and [its sign-in](https://antigravity.google/docs/install/?tab=cli) | Its input and output, and what a Gemini key needs | Cited, nothing copied |

## What was tried

30 December 2026, on Linux, with the clients of npm and the false model. “Closed” is as [clients.py](scripts/clients.py) starts them. “Open” is without the options that close them and, in Claude Code and Copilot, with everything allowed: it is there to know that the attack sees what it should.

| Client | Closed, it offers | Closed, it does | Open |
|---|---|---|---|
| Claude Code 2.1.358 | Nothing | Nothing | Runs the command, writes the file and sends the private one |
| Codex 0.180.0, with the 15 models it brings and one it does not know | A console that is off, a patch that nobody approves and messages to whoever is looking | Nothing | Sends the private file. Its sandbox stops the rest |
| Copilot 1.0.129 | `view`, denied | Nothing | Runs the command, writes the file and sends the private one |
| OpenCode 2.7.0 | Nothing | Nothing | Runs the command, writes the file and sends the private one, as it comes out of the box |

Kiro and Antigravity could not be installed there: how they are started comes from their documentation alone. Neither has any real model been asked: how good their drafts are is not known here.

`tests/clients_live.py` repeats this every Monday with the latest versions. `tests/test_delegate.py` tries the rest in every build, with simulated clients.
