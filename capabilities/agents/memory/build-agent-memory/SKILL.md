---
name: build-agent-memory
description: "Organises what an agent remembers between sessions: what to store, how to key it, how to recall it cheaply, how to consolidate it and how to forget. Use it to add persistent memory to an agent, choose a tool (Engram, Remnic, mem0, plain files) or fix one that recalls badly (memory retrieval, long-term memory, digital brain)."
---

# Build and use an agent's memory

Remembering everything is the same as remembering nothing: it is the search that suffers.

## What deserves a place

Something **durable, verified and expensive to rebuild**: a decision and its reason, a cause that was hard to find, a real constraint, a preference the person stated, work left halfway. Not: progress, raw outputs, what the repository already says, secrets, or assumptions about people.

## How each memory is written

- **Title** that a stranger could search for in six months.
- **What, why, where** and what was learned. One matter each.
- **Topic key** that stays the same as the matter evolves (`architecture/authentication`).
- **Origin** (who said it or where it was seen), date, scope (project, person, global) and when to review it.

Before writing, search the topic. Same matter: update and keep the earlier version as history. New matter: new key. Already covered: write nothing.

## Recall in steps

1. At the start, a few lines: open work, limits and recent decisions of **this** project.
2. When something depends on the past, search with distinctive words; three to eight results, one line each.
3. Open in full only the one you will use. A snippet does not prove identity.
4. If a memory changes the plan, say so. Check what may have expired against the present state.

Names, files and error codes are found by words; ideas told another way, by vectors. Start with the first.

## Upkeep

- **Consolidate** at the end of a phase: join duplicates, turn five episodes into one lesson with links to them.
- **Verify** now and then what depends on the environment: paths, versions, addresses. Date of last check.
- **Forget:** what expires is archived; what is withdrawn disappears from indexes and copies too (`withdraw-a-source`).
- Never mix projects or people.

## Choosing the base

Text files under version control are enough to start: the person can read and correct them. A local database with word search serves thousands. A service only if several machines share it, and after asking where the data live. Avoid any that you cannot export.

## Test it

Twenty real questions: ten whose answer is stored, five that changed and five that never were. Count hits, stale answers and inventions, and compare with **no memory**. If it does not improve the work, it is only cost.
