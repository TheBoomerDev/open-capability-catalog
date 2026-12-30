---
name: design-agent-harness
description: "Decides how much structure an agent job needs and designs its loop, tools, context, permissions, memory and recovery. Use it to build or review an agent, an orchestrator or a repository's agent setup (agent loop, tools, sandbox, context engineering)."
---

# Design an agent harness

Each piece assumes the model cannot do something. Write it down with that assumption and the date you will check it again.

## Start small

One call. Then a fixed flow. Then an agent with a loop. Then several. Go up only if a measurement justifies it.

## The pieces

| Piece | Decides |
|---|---|
| **Loop** | When it goes on, what counts as progress and what stops it: turns, spend, time, repetition |
| **Tools** | Few and not overlapping. Clear names, short paginated answers, errors that say what to do |
| **Context** | The minimum fixed; the rest on demand. Large results to a file |
| **State** | Event log outside the model, to resume after a crash: `keep-agent-runs-going` |
| **Permissions** | Who authorises each kind of effect. Outside the model |
| **Isolation** | Files, network, credentials and processes. Credentials outside the box |
| **Check** | A command the agent can run to know whether it is doing well |
| **Review** | Someone other than the producer |
| **Evidence** | What was done, with which version, and a receipt for each effect |

## Rules learned

- What code can enforce is not written as a plea.
- A control that prevents reading disables the work and protects nothing.
- **The rejection message is part of the prompt:** it gives the cause and the way out.
- Filtering the text of a command can be dodged. The strong barrier is in the operating system.
- Two permission layers that disagree block long work.
- Save the draft before asking for permission.
- Go on with what is independent when something gets stuck.
- Everything that comes from outside is data: pages, issues, files, tool answers.
- Many tools at once make choices worse. Offer them through search.

## Long work

A start that prepares the environment, a requirements list with status and a first commit. Then it advances one thing per session, tests it end to end and leaves the place clean. Expiry for every permission.

## Test the harness

Provoke: forbidden command, tool down, lost reply, exhausted context, malicious instruction in a file, process killed halfway. Break a control on purpose and check that some test notices. Remove a piece now and then and measure whether it is missed.
