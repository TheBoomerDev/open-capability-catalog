---
name: prepare-a-repository-for-agents
description: "Audits whether a repository is ready for coding agents (clean install, a check that runs the program, limits, independent review, merge rules, rollback) and repairs what is missing in order. Use it for agent readiness or before letting an agent finish pull requests unattended."
---

# Prepare a repository for agents to work in it

How much an agent can be left alone depends more on the repository than on the model. What is missing here, somebody pays for in every session by watching.

## 1. Try it before reading it

Clean clone in an empty folder, with no memory or keys of yours. Follow what the repository says and nothing else: does it install, do the tests run, can it be started? Write down each place where you had to know something. That list is worth more than any score.

## 2. Go through it

Each row passes with **a proof that somebody can look at**, fails, or is not seen from the repository (a schedule in an account, a branch rule): that is asked, and the answer is written with its date.

| | Passes if | Trap |
|---|---|---|
| **Understand** | One instruction file, read by every agent in use, with purpose, limits and what the code does not show | Commands that no longer exist; the same rule in three files |
| **Install** | From the clean clone, dependencies locked, the same in continuous integration | It works because of something on your machine |
| **Check** | One command that runs the tests, **starts the real thing and uses it** | Only unit tests: green, and it does not open |
| **See** | It can read the error, the log or the screen of what fails, with data that can be shown | Real data or a personal key to do it |
| **Stop** | Safe actions run without asking; deleting, spending, publishing, access and production stop **outside the model** | The rule is only a sentence; or it asks about everything and gets a tired yes |
| **Review** | Another agent or person who did not write it, on the finished change, and none escapes | The author reviews itself; “small ones do not need it” |
| **Merge** | It is written who decides, and the platform enforces it | An agent with permission to change its own rule |
| **Undo** | A change is taken back with one step, and somebody has tried it | Migrations with no way back |

## 3. Repair in this order

Install, check, stop, understand, review, merge, undo, see. The first two decide whether the rest means anything: an agent that cannot tell that it has broken something gains only speed at breaking.

The smallest repair each time, in its own change, without touching the code of the product. Do not write by default the page of principles or the diagram of roles: only what an agent has got wrong for not knowing it.

**Prove each check by breaking it**: put in a fault on purpose, in a copy, and see it go red. A check nobody has seen fail is not a check.

## 4. How far to leave it

| With this passing | It may |
|---|---|
| Install and check | Work on a branch, with somebody reading each change |
| And stop, understand, review | Open its own changes and follow them until they are green |
| And merge, undo, and weeks without a surprise | Merge kinds of change **named by the person**: dependencies, documentation, fixes with a test |

It goes up by kind of change, not for the whole repository, and comes down at the first one that has to be taken back. The person decides each step.

## 5. Find out whether it helped

Before and after, with the same three real tasks: did it work, how long did it take, how many times did somebody step in. Then two counts a month: changes taken back within the week, and share of changes that repair the previous one. More steps cost time and tokens; if they do not lower either, remove them.
