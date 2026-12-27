---
name: debug-root-cause
description: "Finds the cause of a failure before touching the code and proves that the fix removes it. Use it for a bug, a broken or flaky test, a build error, a regression or something that stopped working (debug, fix, root cause)."
---

# Debug to the root cause

The main job is to get a signal that turns red with *this* failure. With it, the cause appears. Without it, any theory looks good.

## 1. Build the signal

Get **one command** that reproduces the exact symptom the person described. Try, in this order: a test at the nearest point; a request or CLI call with fixed input; a headless browser; a real trace replayed locally; a throwaway harness with the minimum; random inputs; `git bisect`; the old and new versions with the same input.

The signal is good if you have already run it, it fails for the right reason, always gives the same verdict and takes seconds. Hide secrets in everything you show.

**If it is intermittent**, raise the frequency: repeat a hundred times, add load, narrow the time windows. You can work with 50 %; not with 1 %.

**If you cannot build it**, say so, list what you tried and ask for access to the environment, a capture without sensitive data or permission to instrument. Do not go on with hypotheses alone.

## 2. Reduce it

Remove inputs, configuration and steps one at a time, and run again after each cut. Stop when removing any piece makes the failure disappear.

## 3. Locate the layer

In a system with several parts, record what goes in and out at each boundary before forming an opinion. Follow the bad value back to where it is born. Compare with a similar case that works and note every difference, including those that “cannot matter”.

## 4. Propose several causes

Write three to five, ranked, each with its prediction: “if it is X, changing Y makes the failure disappear”. Any that predicts nothing is out. Test one variable at a time, starting with the one that rules out most.

## 5. Fix at the origin

1. Turn the reduced case into a test and watch it fail.
2. Find every caller of the affected code and fix once, where the problem is born.
3. One change at a time, with no improvements on the side.
4. Check that it passes. Remove the fix and check that it fails again. Restore it.
5. Run the original signal and the rest of the tests.
6. Remove the instrumentation. Give it a mark of its own from the start (`[DEBUG-a1]`), and that way a search proves none is left.

## When to stop

- **Three failed fixes**: the problem is in the design or in your model of the system. Report what you learned before the fourth.
- **The same action repeated with superficial variants** is a loop.
- **The failure is environmental** (disk, quota, expired session): say so. Do not touch the code to dodge it.

## Deliver

Symptom, cause with its proof, change, the command that demonstrates it and what was left unchecked. If you only removed the symptom, say so.
