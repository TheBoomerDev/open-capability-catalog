---
name: orchestrate-agents
description: "Decides whether to split work among agents and, if so, splits it with self-contained briefs, limits and review. Use it for parallel tasks, long plans or when the context fills up (subagents, multi-agent, parallel, dispatch, delegation)."
---

# Orchestrate agents

## Is it needed?

Start with one agent. Split when one of these holds:

- there is bulky reading whose detail you will not need later;
- tasks are independent and touch different files;
- you need a judgement that has not seen how it was done;
- two parts require incompatible instructions.

**Each agent added yields less than the one before.** On five hard programming tasks, with six hours, one agent passed 19 % of the tests and 128 passed 29 %. The same authors report that 16 agents during 6 hours beat one during 96. A team pays when the work is big, splits cleanly and there is a hurry.

Split by **needed context**, not by profession. A chain of specialists passing summaries loses information at each step. If a pair of agents always goes together, merge them.

## The brief

Whoever receives it knows nothing of your conversation. Include:

- the goal and why it matters;
- context as **paths**, not as your summary, and the person's literal sentences;
- what it may touch and what not;
- expected result, format and where to leave it;
- limit of time, turns or spend;
- what to do if a decision is missing: stop and write it down.

Do not give away the conclusion you expect.

## Execution

1. Give each agent its working copy. No sharing of a branch or Git index.
2. Launch at once only what is independent.
3. Keep a log in a file: task, status, decision taken and its reason.
4. **While they work, move on with something else.** Do not invent their result.
5. When they return, review the diff and run the tests. First whether it meets the brief, then the quality.
6. If it fails, give one repair round with the concrete failure. If it repeats, the brief was wrong or the task too big.
7. Integrate one at a time and review the whole at the end. If two changes collide, neither author decides: a third one does, knowing what each was after.

Without anybody coordinating, a shared board does it: each one claims its piece there before starting, and says what it found when it ends.

## Deciding without stopping the work

Resolve minor ambiguities yourself and note them: what, why and what it would cost if you are wrong. Stop at the irreversible, at what affects security, at effects outside the working copy and at a plan that no longer holds. If a task gets stuck, those that do not depend on it go on.

## Limits best set outside the model

Delegation depth, number of agents at once, retries and total spend, counting descendants. A limit per process does not protect if each grandchild starts from zero.

## Several competing solutions

Useful in design: give the same brief to several, with evaluation criteria fixed beforehand that they do not see. Score by criterion, choose a base and bring in one or two ideas from the others. Do not blend them all.
