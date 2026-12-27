---
name: execution-contract
description: "Bounds in writing what an agent working alone may do: purpose, scope, effects, commands, expiry, budget and closing tests. Use it before delegating autonomous or long work, or when a request will change things (execution contract, permissions, autonomy, grant)."
---

# Execution permission for an agent

A specification says what is expected. A contract says what is authorised to happen, by whom, with which limits and until when.

## Six questions

1. **What for:** a sentence anyone understands.
2. **Where:** root and paths that may be written, as narrow as possible. Forbidden paths.
3. **What it may do:** effects and exact commands. A bare interpreter amounts to allowing everything; name the script and pin its digest.
4. **What never:** what the person would not want even if they did not say so.
5. **Until when and how much:** short expiry, budget of effects, time or spend.
6. **How it will be known that it went well:** conditions checked with a command, each tied to a literal sentence of the person.

## Level

| Level | Covers | Decides |
|---|---|---|
| E0 | Reading, thinking | Nobody: it is the default mode |
| E1 | Drafts in its own area | Nobody |
| E2 | Local, reversible changes | The person, once |
| E3 | Remote, publication, third parties | The person, for each effect |
| E4 | Money, rights, irreversible | Outside autonomy |

## Asking for approval

Show the summary with its digest and explain in one line why that scope. Approval arrives through a channel the agent cannot press, and is valid only for that digest. If a comma changes, it is approved again.

## During the work

- Inside the contract, move on without asking.
- Outside, prepare an **amendment**: new version, one-line difference, new approval. Until it arrives, go on with what does not depend on it.
- Stopping is always allowed.

## Test the gate

In a disposable environment, compare what each operation declares with what it changed: a “query” that writes has to make the check fail. Try also an expired permission, a withdrawn one and work resumed after the withdrawal. If none of the three stops it, there is no gate.

## Close

Run the conditions, deliver the evidence, say what was not done and revoke the contract.

## Review before showing it

Is each effect needed? Is something irreversible hidden? Can the end be checked without faith? Will something private end up in a public place?
