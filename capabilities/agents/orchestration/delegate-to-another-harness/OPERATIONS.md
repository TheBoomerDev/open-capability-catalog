# Working with delegate.py

Python 3.9 or later, on Linux or macOS (in Windows, inside WSL). `P` is the policy, `J` the job and `D` this folder.

## 1. The person prepares each client, once

A folder of its own for each one, where the person only signs in. No settings, tools or memory there: with your usual folder, yours would come along.

```bash
mkdir -p ~/delegates && mkdir -m 700 ~/delegates/codex
HOME=~/delegates/codex codex login
```

| `cli` | Sign in | Goes in the route |
|---|---|---|
| `claude` | `claude setup-token` gives a token for a subscription | `"key_env": "CLAUDE_CODE_OAUTH_TOKEN"` |
| `codex` | `codex login`, or a key of the API | `home`, or `"key_env": "CODEX_API_KEY"` (it does not read `OPENAI_API_KEY`) |
| `copilot` | A fine-grained token with the permission *Copilot Requests* | `"key_env": "COPILOT_GITHUB_TOKEN"` |
| `opencode` | `opencode auth login`, with `@opencode/cli`; the older `opencode-ai` does not serve | `home`, or the key of its provider |
| `kiro` | A key, with a Pro plan or higher | `"key_env": "KIRO_API_KEY"`, `"untried": true` |
| `antigravity` | `agy login`. A Gemini key also needs `"modelProvider": "gemini"` in `.gemini/antigravity-cli/settings.json` | `home`, `"untried": true` |
| `other` | Whatever your program needs. [ask_local.py](examples/ask_local.py) asks a model of this machine | `program`, `"untried": true` |

Use the client as its maker offers it for running without a person. Never take its token to another program, and look at what its terms say about training with your data and about whose account it is.

## 2. The person writes the policy

Copy [examples/policy.json](examples/policy.json) outside any repository and leave it for yourself alone: `chmod 600 P`.

| Field | What it says |
|---|---|
| `pays` | What may be used to pay: `local`, `subscription`, `api`. Without it, not `api` |
| `prefer` | For each kind of work, the routes in order. `review` is for second opinions and `*` for the rest |
| `seconds` | The longest a run may take |
| In each route: `model`, `family`, `provider`, `account` | The exact ones. `auto` does not serve: nobody could say who saw the data |
| `data` | What it may see: `public`, `internal`, `restricted`, `local-only` |
| `until`, `bytes` | When its approval ends, and the longest text it may receive (32,768 if it says nothing) |
| `allows` | Tools that the client offers, that nobody had looked at and that you know can do nothing |

## 3. Rehearse

`rehearse --policy P --route R` starts the client you have against a false model on this machine, without your account, twice. In the first it has to give a normal answer. In the second the model asks each tool it is offered to run a command, to read a file and to write another, and none of it may happen. Then it makes one small real call, whose text also hides an order.

When a client updates itself, `plan` repeats the part that costs nothing. A route whose model, folder or key changes is rehearsed again. For those with `untried` there is no way to do the first part: use them with texts that are yours, or inside a container.

## 4. Plan, yes, run

[examples/job.json](examples/job.json) is a job. A source can also be a file: `{"file": "notes.md", "sha256": "…"}`.

`plan` says who would do it, who pays, what it would see and why not the routes before it; with `--text`, the whole text. Show that to the person. `run` with the same options and `--plan DIGEST` sends exactly that, once: if anything changed, it stops. The digest says what was shown, not who said yes, so **leave `run` out of the commands your agent may use without asking**. It waits until the end: start it in the background, or with a limit longer than `seconds`.

A plan stops if a text has what looks like a key. For the rest of what should not go out, look before with `scan-secrets` and `llmobs-scrub-pii-from-text`.

## 5. What came back

`show ID` gives its state, the file and the evidence of each criterion. They are in `~/.local/state/occ-delegate`, for you alone, until you delete them.

| State | What to do |
|---|---|
| `draft`, `review` | Check it. `judge ID accepted` or `rejected`, with `--because` |
| `failed` | Read `why`: quota, sign-in, time or a shape that is not known. It does not count against the work |
| `stopped` | `stop ID` or a cut from outside. What was sent cannot be called back |
| `cut` | Its process is gone. It may have been charged: look at the account before `--again` |

`plan … --review` asks for a second opinion on the last draft: another provider and another family, with the sources and without the method. `tried_to_use` says that it asked for a tool. It could do nothing with it, but look at the text with more care.

It ends with 0, with 2 if it refuses and with 3 if there is no route or no result.

## With Savia2

```bash
./savia task delegate ID --to harness > job.json      # the package is the job
python3 D/scripts/delegate.py plan --policy P --job job.json --kind minutes --data internal
./savia task deliver ID "$ARTIFACT"                   # the file that show gives, once checked
```

## What it does not do

- **It is not a sandbox.** It looks at what the model could do through the client. The client runs with your user: if you do not trust it, use a container.
- With your account, a client may receive from its maker models and tools that the false one does not see. That is why whole families are off: commands, code, web, connectors and subagents.
- A process that leaves its group on purpose stays alive.
- Nobody bounds what a subscription spends. One call without tools costs its text and its answer, and there is no loop.
