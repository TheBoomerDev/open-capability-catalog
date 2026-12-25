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

## 3. Look for what breaks elsewhere

The list of callers comes from a search. The damage is usually where the search does not reach: the JSON another service consumes, a column, a permission, the shutdown order, a pinned version of a dependency. Identify **the fact on which the safety of the change depends** and prove it by running something.

## 4. Try to knock down each finding

Before reporting: is it already solved elsewhere?, can that input arrive?, does a test cover it?, did it already happen before the change? Discard what does not hold. Mark as **unverified** what you cannot check.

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
