---
name: finish-with-evidence
description: "Checks that work is done before claiming it, with freshly run commands and requirement by requirement. Use it before saying “done”, committing, opening a PR or accepting what another agent delivers (verification, definition of done)."
---

# Finish with evidence

A successful write does not prove the deliverable works. Each claim needs its own check, done now.

## Procedure

1. **Recover what was asked** in their literal words and number it. Do not use your summary: it has usually lost something.
2. **Give each point a check** that could fail. If you cannot think of one, the point is badly defined; clarify it.
3. **Run the whole command.** Read all the output, the exit code and the count. An earlier or partial run does not count.
4. **Reopen the deliverable** the way its recipient will: open the file, visit the page, install from scratch.
5. **Look at the real difference** (`git status`, `git diff`). Look for changes nobody asked for and forgotten files.
6. **State where it stands.**

| Claim | Enough proof | Not enough |
|---|---|---|
| Tests pass | Output from now with zero failures and the expected number of tests | “They should pass”, an earlier run |
| The bug is fixed | The original symptom no longer happens | The code has changed |
| The new test protects | It fails when the fix is removed | It passes once |
| The agent finished | Its diff and the tests, reviewed by you | Its success message |
| Requirements are met | A point-by-point list | Everything green |
| It is published | The remote shows that commit | The command gave no error |
| The screen does it | One capture for each claim, reached as a person would: clicking and typing | A state set by hand, or the capture of a step that failed |

## Claims checked with code

Counts, percentages, existence of files and “no test skipped” are verified with a command. A model acting as judge counts badly, and the confidence it declares barely tells hits from errors.

## Signs of a false finish

- Zero tests run also ends green.
- A check that never started, because an earlier step failed, counted as passed. It is *not run*, and it is listed.
- Two checks disagree and only the good one is told.
- A test was deleted, skipped or relaxed along the way.
- An exception was swallowed, or there is a `|| true`.
- A lost reply is not a rejection. Check whether the effect happened before repeating it.

## Deliver

First what is missing or went wrong, with its cost. Then what is done, each thing with its proof. Use “unchecked” when it applies: it is a valid answer.

Close with the decisions you took without being sure, each with the alternative you set aside. Leave out those with a clear answer: the list says where to look.
