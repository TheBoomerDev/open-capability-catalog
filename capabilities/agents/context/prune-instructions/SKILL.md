---
name: prune-instructions
description: "Reduces accumulated prompts, rules, skills and controls, keeping only what prevents an observable failure. Use it when the fixed context grows, the agent ignores rules or you change model (prompt pruning, AGENTS.md, CLAUDE.md, context budget, ablation)."
---

# Prune agent instructions

Every fixed line is paid for in every conversation. What stays is what prevents a failure that happens today.

## Classify

| Class | What it is | Destination |
|---|---|---|
| **Model shortfall** | Corrects format, tone or slips | Remove and measure. New models usually do not need it |
| **Authority and boundaries** | Separates power from permission | Not pruned. Moves from prose to code |
| **Knowledge** | How something is done | On demand, with a one-line trigger |
| **Ritual** | A step nobody knows which decision it serves | Out |

Independent review, budgets, expiry and the separation between who executes and who approves never fall. Models still cannot certify their own work.

## Ablation

1. Measure the fixed cost per turn.
2. Write the hypothesis: “without this, that measure does not get worse”.
3. Run real tasks with and without, on equal terms and several times.
4. If it does not get worse, retire it. If it does, return **the minimum** that recovers it.
5. Record the result, also if it goes wrong.

Remove one block at a time. Ten changes together teach nothing.

## Before adding a rule

Climb only one rung: nothing if it happened once → a line where it is used → a script → a skill → a blocking control. Explain why the previous one is not enough.

## Signs that it is time to prune

Two rules contradict each other. Capitals everywhere. A rule cites a file that no longer exists. The agent follows the letter and misses the reason. It was added after an incident nobody remembers.
