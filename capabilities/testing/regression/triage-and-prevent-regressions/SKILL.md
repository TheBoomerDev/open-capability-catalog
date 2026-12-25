---
name: triage-and-prevent-regressions
description: "Sorts incoming failures, removes duplicates, assigns severity and turns each fixed bug into a guard that stops it coming back, choosing which regression tests to run. Use it for bug backlogs, red or flaky CI, escaped defects or releases that break what worked (bug triage, regression testing, flaky tests, QA, test impact analysis)."
---

# Triage bugs and prevent regressions

A fixed bug without a test is a loan.

## Intake

Each report needs: what was expected, what happened, exact steps or data, version, environment and since when. If something is missing, ask for it once, with an example. Try to reproduce it before discussing priority.

## Duplicates

Compare with a **fingerprint** calculated by a program: type of error, first own lines of the trace, component; without numbers, times or addresses. A model is good at explaining and grouping what looks different, bad at deciding alone that two are the same. Join, but keep every report: how many suffer it is information.

## Two different scales

| | Question |
|---|---|
| **Severity** | How much harm does it do and is there a way around it? |
| **Priority** | When do we fix it, given who suffers it and what else there is? |

First: data loss, security, money, and **what used to work and no longer does**. Say what will not be fixed.

## Classify a red result

| Class | Clue | Action |
|---|---|---|
| Real regression | Fails always since a change | Locate the change by bisection; go back or fix |
| Obsolete test | The behaviour changed on purpose | Update it citing who decided |
| Unstable | Same code, different result | Reproduce by repetition; fix the cause: time, order, shared state, network |
| Environment | Fails in many unrelated tests | Fix the environment; do not touch the code |

Retrying hides. If you do it, count it: a test that needs retries is failing.

## From fix to guard

1. Reduce the case. Test at the **lowest** level where it reproduces.
2. See it fail with the old code and pass with the new. Remove the fix and see it fail again.
3. Look for siblings: the same cause in other places.
4. Note which net should have caught it: test, type, review, alert. Mend that one.

## What to run

`affected by the change ∪ failed recently ∪ new ∪ critical journeys`. **Everything** if build, dependencies or configuration change, or the map does not know the file; and always before a release or every night. Check now and then that the full run finds nothing the selection missed.

## Upkeep

Remove tests that repeat others, that cannot fail or whose behaviour no longer exists, with the reason. Look every month at: escaped defects by cause, time until detection, reopened and unstable ones. If one cause repeats, the answer is a design change, not one more test.
