---
name: review-code
description: "Reviews a change along two separate lines, what was asked and how it is done, and verifies each finding before reporting it. Use it to review a branch, a PR or a diff before merging, and also to respond to a review received (code review, pull request)."
---

# Review code

A useful finding describes a concrete input and the wrong result it produces. The rest is opinion and is labelled as such.

## 1. Fix the object

Resolve the base and check that the diff is not empty. Include untracked files. Read the full diff; if it is cut, open the files. Above some 400 lines, propose splitting it or warn that attention is spread thin.

## 2. Review along two lines, without mixing them

**Does it do what was asked?** With the request in front of you: what is missing, what is extra, what was interpreted differently.

**Is it well done?** Correctness, swallowed errors, concurrency, compatibility, data, security, performance on real paths, clarity and tests that check something.

If there are subagents, each line goes in one with a clean context. If not, do them in two passes and say so.

Go through the paths before reading what the change says of itself. Then take the message and the description and try to **prove each claim false**: “behaves the same as before” is testimony, not proof, even if a comment repeats it.

Easy to miss:

- **What was deleted.** Did it hold a check or a promise nobody has put back?
- **The rest of the set.** If the change touches two of three states, what happens with the third?
- **The declaration of what is called:** order, number and default of its arguments, also in tests.
- **What is checked twice.** Something in between can invalidate it: what is skipped when the second check fails?

## 3. Look for what breaks elsewhere

The list of callers comes from a search. The damage is usually where the search does not reach: the JSON another service consumes, a column, a permission, the shutdown order, a pinned version of a dependency. Identify **the fact on which the safety of the change depends** and prove it by running something.

## 4. Try to knock down each finding

Before reporting: is it already solved elsewhere?, can that input arrive?, does a test cover it?, did it already happen before the change? It ends up in one of three: **confirmed**, with the line that proves it; **refuted**, with the line that prevents it; or **plausible**, with the check that would settle it. Decide first whether it can happen and only then how serious it is: “it is rare” does not refute.

A missing test is a finding only if you can name **the regression it would catch and who would suffer it**. “This line can be removed and nothing fails” does not reach.

## 5. Report

| Severity | Criterion |
|---|---|
| Blocks | Loses data, opens a hole or fails the request |
| Important | Fails in a foreseeable use |
| Minor | Annoys or confuses |

For each one: `file:line`, scenario, consequence and fix. Omit what the formatter already watches. If there is nothing relevant, say so and state what you looked at and what you did not.

## Receiving a review

1. Read everything before touching anything and clarify what you do not understand; points are often related.
2. Check each comment against the code. Reviewers are wrong too.
3. Answer with the change or with the technical reason not to make it. Courtesy thanks are unnecessary.
4. Fix one at a time and test each time.

## Measured limits

Adding more reviewers does not guarantee more defects found, and all of them raise false alarms on clean code. Changing provider reduces shared bias, but errors remain correlated. Whoever wrote the change should not be its only reviewer.
