---
name: audit-continuous-integration
description: "Finds why the checks of each change take so long or cost so much: critical path, waiting, repeated work, useless caches, oversized machines and failures that burn minutes. Use it when the pipeline is slow, the runner bill grows or people stop waiting for the result (CI, GitHub Actions, build time, runner minutes, cache)."
---

# Audit the speed and cost of continuous integration

Two different questions, with different answers: **how long somebody waits** and **how many minutes are paid**. Splitting a job in four shortens the first and raises the second.

## 1. Measure

Take two weeks of real runs from the provider's interface or its export. For each workflow: median and 95th percentile from the push to the verdict, minutes paid by kind of machine, percentage failed and cancelled. An average hides the bad days.

Draw the **critical path**: the chain of jobs that decides when it ends. Speeding up a job outside it changes nothing for whoever waits.

## 2. Look in this order

| Look for | Sign | Usual way out |
|---|---|---|
| Work of a dead version | Runs go on after a new push | Cancel the previous one of the same change, never on the main branch |
| Repeated work | The same thing triggered by push and by pull request | One trigger |
| Light behind heavy | Style and types wait for the build | Start them at once |
| One long job | One takes several times what the others do | Split by measured time, not by number of files |
| A cache that does not pay | It is hardly ever hit, or saving takes longer than it saves | Stable key by lock file, or remove it |
| Waiting while paying | `sleep` and polling on a large machine | React to the event, or a small machine |
| Oversized machine | Processor at 20 % | The next size down, and compare |
| Everything always | A text change runs the browser tests | Select by what is affected, and everything on the main branch |
| No limit | A hung job runs for hours | A time limit per job, somewhat above its 95th percentile |
| Full history | The whole repository is cloned to compile | The last commit, if nothing reads the history |

## 3. Failures count

A run that fails for no reason is paid twice and teaches people to ignore red. Separate failures of the change, unstable tests and failures of the infrastructure. For unstable ones, `triage-and-prevent-regressions`.

## 4. What is not touched

No check is removed to gain time without saying **which defect would get through** and who accepts it. Moving it to every night delays it: say how late the notice would come. Permissions, secrets and signatures stay out of this audit.

## 5. Deliver

A list ordered by minutes on the critical path and by money, with the evidence of each one, the change proposed and how to undo it. Estimates labelled as such: the saving is confirmed by **measuring the following two weeks** the same way. Change one thing at a time.
