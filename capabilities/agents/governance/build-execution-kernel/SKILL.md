---
name: build-execution-kernel
description: "Designs the layer that gives agents identity, bounded authority, a deterministic decision on each action, evidence and suspension, whatever the model or framework. Use it for AI agent governance, agent operating systems, control planes, policy engines or multi-agent platforms (agentic kernel, execution kernel, runtime governance, agent identity, audit trail)."
---

# Build the governance kernel of an agent

The model proposes. A small, deterministic program decides, executes and records. The person grants and withdraws authority.

## Four questions, four pieces

| Question | Piece |
|---|---|
| Who is it? | **Identity** of the agent and of whoever it acts for, not shared between agents |
| What may it do? | **Authority:** purpose, tools, parameters with limits, budget, expiry |
| What did it do? | **Record** that can only be appended to, with chained digests |
| Who authorised it? | **Chain** from a person to this action |

Organisation, team, role and task add up as restrictions: any of them can deny; none can widen what the one above gave.

## Path of an action

`proposal → normalise → identity → authority → state → policy → execute → receipt → budget`

1. **Normalise:** real path, resolved address, typed parameters. Whatever cannot be understood is denied.
2. **State:** decide on a snapshot and check it again just before executing. Between the two, something may have changed.
3. **Policy:** same input, same answer. No model inside. The version of the policy goes in the receipt.
4. **Execute** with the minimum credential, issued for that action, and an idempotency key.
5. **Receipt:** what was asked for, decision, reason, versions, result. Without the secret content.

Three answers: **allow, deny, ask a person**. Silence, error and timeout are “deny”.

## After a cut, find out; do not repeat

A cut between sending the order and reading the answer leaves an effect that may have happened. Repeating it can pay twice or send twice; taking it as done can leave it undone.

1. **Write it down before sending**, with its arguments and its key: `intended`. Then `sent`, and `confirmed` or `failed` with what was seen.
2. On resuming, each action that is not closed is **uncertain**. Nothing that depends on it starts.
3. Look at the real state with a fresh reading: the order in the list, the file with its digest, the message in the outbox. It closes as done or not done, with that proof.
4. Only what is shown not done is sent again, with the same key. If it cannot be seen, a person decides.

## Finished means shown

The agent asks to close; the kernel closes. Each condition cites a reading recorded **after** the last action that could change it, and no action is left uncertain. That the reading exists is checked by code. That it proves the condition is still a judgement: a tool or a person decides it, not whoever did the work.

## Data does not command

Mark where each value comes from: the person, a trusted system or outside. A value from outside may be read and summarised, but it does not choose a recipient, a command or an amount. Look at the **origin and shape** of the value before its meaning: a well-written lie reads well. If something suspicious appears, authority only narrows; only a person widens it again.

## Delegation

A child receives a part of what its parent has, with its own identity, expiry and budget **discounted from the common one**. Revoking the parent revokes the children. Messages between agents are signed and are still data.

## Beyond each action

Correct actions can add up to a wrong result. Watch by windows: spend, denials, repetition, distance from the purpose. On a threshold, **suspend**: stop taking work, keep state and notify. Resuming is a person's decision. Rehearse the stop button.

## Do not reinvent

Identity with what the organisation already uses, a known policy language, OpenTelemetry for traces. Start with policy and record; add the rest when a risk asks for it. A kernel nobody understands gets switched off.

## Attack it

- Unknown tool, chained command, link out of the folder, parameter out of range.
- Expired, replayed or another agent's permission.
- Instruction hidden in a document. Policy service down. Two simultaneous spends of the last unit of budget.
- Altered receipt. Emergency stop halfway through an action.
- The process killed just after sending, and before noting the answer: on resuming, one effect, not two.

And legitimate work: how much is wrongly blocked and how much time each decision adds.

## Say what it does not govern

Whatever does not go through the kernel: another process with the same user, what an allowed program does inside, what the model says in a conversation. That is covered by the operating system, the network and people. Write it on the first page.
