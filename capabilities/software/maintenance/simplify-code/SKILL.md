---
name: simplify-code
description: "Achieves the same with less code, both when writing it and when cleaning what exists, without losing behaviour or protections. Use it for over-engineering, unused abstractions, redundant or generated code (simplify, refactor, YAGNI, cleanup)."
---

# Simplify code

Laziness applies to the solution. The request is finished in full.

## When writing: stay on the first rung that works

1. Does it have to exist? Leave out what nobody asked for and say so in one line.
2. Is it already in this project?
3. Does the language or platform provide it?
4. Does an installed dependency provide it? Do not add another for four lines.
5. Does it fit in one line that is understood at first sight?
6. If not, the minimum that works.

No interfaces with a single implementation, options nobody uses, wrappers that only forward, or code “for later”.

## When cleaning

1. **Pin the behaviour** with tests. If there are none, write a few at the edge.
2. Understand why it is like that: history, comments, issues. The odd sometimes protects from something.
3. One kind of change at a time, with tests green in between: delete the dead, merge duplicates, flatten conditions, rename.
4. Prefer deleting to adding. If the result is longer or cleverer, undo it.
5. What looks unreachable may be called by a name built at run time, a configuration or a plugin. Search for the name as text, and check what is delivered, not only that it compiles.
6. Do not touch what is outside the request.

**Signs of automatic code:** comments that repeat the line, checks for impossible cases, a `try` that swallows everything, single-use helper functions, unnecessary conversions, names such as `data`, `helper` or `manager`.

## Two duplicates do not force an abstraction

Join code when it changes for the same reason. Two similar pieces with different reasons are better apart.

## What is never cut

Validation at the boundaries, errors that prevent data loss, security, accessibility, tuning for real hardware and what the person expressly asked for. A shortcut with a known limit is written down: what it is and when it will have to change.

## Deliver

What was removed, how it is known that nothing changed and what could not be checked.
