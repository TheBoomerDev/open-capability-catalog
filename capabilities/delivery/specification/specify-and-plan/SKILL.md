---
name: specify-and-plan
description: "Turns an agreed intention into a verifiable specification and tasks that another agent or person can carry out without the conversation. Use it for multi-step work, to split tasks or before delegating (spec, plan a feature, tickets, tasks, technical PRD)."
---

# Specify and plan

Write for someone competent who has seen neither the code nor the conversation. What they cannot guess is what you have decided.

## The specification

1. **Problem and result**, from whoever suffers it.
2. **Behaviour**, with examples of input and output, including errors.
3. **Decisions** and their reason: contracts, data, names, limits. Exact values.
4. **Out of scope.**
5. **Acceptance:** conditions checked with a command or an observation. Include at least one negative: what must still not happen.
6. **What the specification does not say:** the five most likely situations that would bite someone.

Avoid paths and fragments that expire, except when they fix a decision better than prose.

## The tasks

- **Vertical slices.** Each one crosses the layers and leaves something that can be shown or checked.
- **Size:** fits in a clean session and has its own test cycle. Split only where someone could accept one and reject the other.
- **Explicit dependencies.** Point out what can start now and what can go in parallel without touching the same files.
- **First, whatever could sink the plan:** the technical unknown, the integration, the permission.
- **A huge mechanical change** (renaming something across the code): expand, migrate its users and then retire. A vertical slice does not work there.

Format of each task: goal, files or area, what it receives and produces, steps with a checkable result, the command that approves it and what it must not touch.

How large? **Story**: a journey that can be checked in one sitting. **Epic**: a capability somebody sees working. **Initiative**: several that share a goal. The level comes from the work, not from the team or the calendar. Preparing the environment and going live are not stories of their own: they go in the first and last journey that need them. If two tasks touch the same code, one goes after the other or they are one.

## Review the plan before running it

- Every requirement appears in a task and every task serves a requirement.
- Names and types match across tasks.
- No “etc.”, “handle errors” or “as appropriate” remain.
- If the session were cut, another could go on with this alone.

## If something changes halfway

1. **Reach of the change:** what is done, in progress and not started, and which documents it makes false.
2. Pause what is in progress and affected. **What is finished is not rewritten:** it gets a new task that corrects it.
3. Correct the requirement first, keeping its identifier, and then the tasks that cite it.
4. Remove what no longer applies, and free whatever was waiting for it.
5. Write the reason and the date. The person decides the scope.

## During execution

The plan is an argument; the specification rules. If reality contradicts it, correct the document, note the reason and warn if the scope changes. An old rule in the plan does not beat a later correction by the person.
