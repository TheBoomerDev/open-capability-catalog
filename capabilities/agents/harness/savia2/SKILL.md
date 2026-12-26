---
name: savia2
description: "Gives a bare command-line agent (Claude Code, Codex or another that reads AGENTS.md) a small ready-made harness, Savia2: it keeps memory between sessions, looks for methods in this catalogue, delegates and reviews. Use it to download or install a basic harness for a CLI that has none."
---

# Savia2, a basic harness for any CLI

The CLI brings the model. [Savia2](https://github.com/gonzalezpazmonica/Savia2) adds the thread between sessions, judgement about what to delegate, and one method at a time from this catalogue.

## Install

Ask the person first: it downloads code and runs it with their user. Then, from the catalogue:

```
python3 tools/capabilities.py harness              # in ~/savia2
python3 tools/capabilities.py harness --dir PATH
```

It clones the commit in `link.json`, checks it, tells Savia2 to use this copy of the catalogue and prints how to start each CLI. It changes no project and no global configuration. Repeating it is safe: it moves forward an untouched copy, and leaves alone one with changes, one that is newer and any other folder.

## Start

| CLI | How |
|---|---|
| Claude Code | `./savia` for the setup, then `./savia open` |
| Codex | `codex -C ~/savia2 --add-dir ~/.local/state/savia2 --add-dir PROJECT`. Without the first `--add-dir` its sandbox stops the memory from being saved |
| Another | Open it in the folder. It reads `AGENTS.md` and needs to write in `~/.local/state/savia2` and in the project |

The setup asks where to keep the memory, how to receive improvements and which project comes first. Those answers belong to the person.

## Choose well

- A CLI with nothing: this one. It adds about 4 KB to the first request in Claude Code.
- No CLI, only a model: `mini-harness`.
- A harness that already works for you: `connect`, which only adds the catalogue. Do not use both for the same work, or the search is described twice.

## Limits

- `capabilities.py update` also hands the new edition of the catalogue to Savia2, which rehearses it before using it. After a plain `git pull`, Savia2 stops at the changed client and says what to run.
- The commit guarantees which code you get. It does not make it a sandbox: permissions belong to your CLI and your system.
- `./savia open` starts Claude Code only.
