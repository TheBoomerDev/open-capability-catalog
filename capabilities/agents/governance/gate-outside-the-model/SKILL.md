---
name: gate-outside-the-model
description: "Designs or reviews the control that decides each action of an agent from external code, fails closed and leaves a receipt. Use it to create hooks, permissions, policies or agent guardrails (permission gate, fail closed)."
---

# A gate outside the model

The model can be wrong or be persuaded by what it reads. The limits that matter live in small code with tests.

## What it decides

For each action: is there a permission in force?, is it within scope?, is the command exactly one of those allowed?, is there budget left?, has it expired?

## Design rules

- **On an error, a timeout or an odd input, block.**
- Resolve the real path before comparing, links included.
- Reject chained commands, redirections and substitutions instead of trying to understand them all.
- Analysing the text of a command does not say what the process will do. That needs **isolation by the operating system**: files, network and processes.
- The agent cannot write to the gate, its configuration or the evidence.
- Approving requires a gesture by the person in a channel outside the agent, tied to the exact call, its arguments and what was in view when it was approved. Single use: if any of that changes, it is asked again.
- **Taking back control is one gesture, always the same, that works in any state.** And effects go out no faster than whoever watches can react: so many per minute, and a wait before what cannot be undone. An attentive person is necessary and is not enough.
- **Reading must remain possible.** A control that prevents looking disables the agent and protects nothing.
- **The rejection explains the cause and the way out.** That text is the next thing the model will read; a vague one provokes detours.
- One receipt per effect, chained to detect changes.

## Tests that cannot be missing

1. Each “never” has a test that tries to do it.
2. Tests go through the real entry point, as installed. A control may pass its tests and not be connected.
3. Remove the control: some test must fail.
4. Also measure **undue blocks** with legitimate work.

## Declare what it does not cover

**The same effect by another way:** with the terminal closed, a click opens one; what cannot leave by the network leaves by the clipboard or the browser. Whoever drives a screen has every permission of that account, so give it one without real data. Also what the harness does not show it, what an allowed command does inside, the network if not isolated, and the actions of another program with the same user. A written limit avoids false confidence.
