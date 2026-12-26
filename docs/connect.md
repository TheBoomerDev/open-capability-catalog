# Connect a harness to the catalogue

You need Git, Python 3.9 or later and Bash (on Windows, Git Bash). The client installs nothing else.

```bash
git clone https://github.com/gonzalezpazmonica/open-capability-catalog ~/open-capability-catalog
cd /path/to/your/project
python3 ~/open-capability-catalog/tools/capabilities.py connect claude
```

Replace `claude` with your harness. The command adds the connection, leaves the rest of your configuration alone, and installs a bridge skill that tells the model how to search, load and follow Capabilities.

| Harness | Value | Connection it writes in the project | Checked |
|---|---|---|---|
| Claude Code | `claude` | `.mcp.json` | The CLI connects to the server |
| OpenAI Codex | `codex` | `.codex/config.toml` | The CLI recognises the configuration |
| GitHub Copilot (CLI and VS Code) | `copilot` | `.github/mcp.json` and `.vscode/mcp.json` | The CLI recognises the configuration; VS Code, untested |
| Google Antigravity | `antigravity` | `.agents/mcp_config.json` | From its documentation; untested |
| Freehand | `freehand` | Only the bridge skill; uses the terminal | The CLI searches and loads Capabilities over MCP |
| OpenCode | `opencode` | `opencode.json` | The CLI connects to the server |
| Cursor | `cursor` | `.cursor/mcp.json` | Untested |
| Any other | `other` | Only the bridge skill; uses the terminal | — |

These checks were made on the previous edition, whose server had another name, and only cover the connection. How well each model works with the Capabilities is still to be measured.

The skill goes to `.claude/skills/capability-catalog/` for Claude and `.agents/skills/capability-catalog/` for the rest. The configuration contains paths of your machine, so keep it out of shared repositories.

**When you open the project**, accept the `capability-catalog` server and trust the folder if the harness asks.

**Freehand** stores MCP servers per person. The terminal is enough, but if you want MCP:

```bash
freehand mcp add capability-catalog -- python3 ~/open-capability-catalog/tools/capabilities.py mcp
```

## Working inside this repository

Harnesses that read `CLAUDE.md` or `AGENTS.md` find the instructions and the skill here already. There is nothing to connect.

## Use

Speak normally (“review this branch with the code court”) or type a Savia command, such as `/sprint-status alpha`. The harness finds the Capability, loads it and runs it with its own tools and permissions.

To work on a real project where Savia expects `projects/<name>`:

```bash
python3 ~/open-capability-catalog/tools/capabilities.py link alpha /path/to/alpha
```

For a task with several steps, the agent calls `evolve` first: it says the goal, the jobs and the finish line, and gets what to load and what to drop. See [how it evolves](evolve.md).

## A basic harness for a bare CLI

`connect` adds the catalogue to the harness you have. If your CLI has none, bring Savia2, which adds memory between sessions, delegation and review:

```bash
python3 ~/open-capability-catalog/tools/capabilities.py harness     # --dir PATH for another folder
```

| CLI | Start | Checked |
|---|---|---|
| Claude Code | `cd ~/savia2 && ./savia`, then `./savia open` | Setup, memory and search from a terminal, without a model |
| Codex | `codex -C ~/savia2 --add-dir ~/.local/state/savia2 --add-dir PROJECT` | Memory and search inside its sandbox (0.180.0), without a model |
| Another | Open it in `~/savia2`; it reads `AGENTS.md` | No |

Choose one of the two for the same work: Savia2 already searches this catalogue. Details in [its Capability](../capabilities/agents/harness/savia2/SKILL.md).

## Mini harness

For a machine without a harness, a local model, a script or CI. One file, standard library only.

```bash
C=~/open-capability-catalog/tools/capabilities.py
python3 $C mini --url http://localhost:11434/v1 --model YOUR_MODEL "summarise the open TODOs"     # Ollama, vLLM, LM Studio…
ANTHROPIC_API_KEY=… python3 $C mini --api anthropic --model YOUR_MODEL --key-env ANTHROPIC_API_KEY
python3 $C mini --api text --url … --model …                                                      # models without tool calling
```

It reads freely inside the project and asks before editing or running anything; `--allow 'pytest*'` and `--edit` give permission beforehand. What it always sends is about 540 tokens. Details in [its Capability](../capabilities/agents/harness/mini-harness/SKILL.md).

## Skills from other repositories

A third party wrote their text and your agent will follow it, so each source has to be trusted for a specific commit. There are two ways.

**Approved for everyone.** The maintainer approves a source in [`sources/approved.json`](../sources/approved.json) by merging the change. Whoever clones the catalogue accepts that list, which also serves cloud sessions, where there is no terminal to confirm at. Today it holds the 106 sources. To leave one out, delete its line in your copy; `update` may then ask you to resolve the difference.

**Confirmed by you.** The rest appear in results as “unconfirmed source” until you confirm them:

```bash
python3 $C trust                         # list the sources
python3 $C trust trailofbits/skills      # show what it is and ask for confirmation
python3 $C trust --all
python3 $C trust trailofbits/skills --remove   # only undoes your own confirmation
```

- Confirmation is typed at a terminal; it cannot be given over MCP. It holds for one commit: if the catalogue changes it, you are asked again.
- Files are downloaded from GitHub when the Capability is loaded, compared with the digests in the catalogue and kept in `~/.capability-catalog/sources`. If one does not match, nothing is loaded.
- Those written here and Savia's come with the catalogue and need neither confirmation nor network.

**Limit:** an agent with your terminal and your user could simulate the confirmation, and one with write access to `main` could approve a source. Deny `capabilities.py trust` in your harness permissions; in a copy of your own, protect `main`.

## Where the data stay

The workspace is `~/.capability-catalog/savia`. It holds scripts, templates, memory, profiles and reports, and every harness shares it: what one saves, another finds. The client only uses the network to update itself and to download confirmed external skills. To change the location, set `SAVIA_WORKSPACE` before connecting; `CAPABILITY_DATA` changes that of the external ones and of `evolution/`, where `evolve` keeps one state per project.

## Update

```bash
python3 $C update
```

An open session sees new Capabilities without restarting. Files of the base that you have changed are kept, and the command says how many.

## Guardrails

Savia blocks dangerous actions through hooks. Outside Savia there are two levels:

- **Automatic**, in Claude Code and Codex: add `--guards` when connecting. Codex asks you to trust the hooks with `/hooks`.
- **Voluntary**, in the rest: the bridge skill asks the model to check `capabilities.py guard --command "…"`. A model can forget, so this does not replace the harness permissions.

Six terminal guardrails apply, the same ones Savia uses with Codex. They are strict: for instance, they only allow `git push` to `agent/*` branches. With `--every`, all the `PreToolUse` ones are evaluated.

## What changes compared with Savia

| Aspect | In another harness |
|---|---|
| Instructions, scripts, templates and memory | The same files as Savia |
| Courts and other multi-agent flows | Depend on subagents. Without them, roles run in turns and the review is less independent |
| Session, compaction or automatic memory hooks | Do not fire on their own. Memory is saved on request |
| Azure DevOps, Jira, Slack and other services | Need your credentials and your connection in that harness |
| Savia's own applications (Web, mobile, Monitor, Vaults, Sonora) | Not converted: they are separate programs |
