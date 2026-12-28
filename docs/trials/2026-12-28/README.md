# Trial of 28 December 2026: does an agent work better with the catalogue?

**This pilot does not answer it, and it shows that the full experiment, as designed, would not have either.** It was meant to calibrate cost and tasks before spending on 40 of them.

| What it had to find out | Result |
|---|---|
| Cost of a run | About 60,000 tokens (56,301 to 65,469), nearly all fixed context of the client. 120 runs would be over 7 million |
| Whether the tasks tell arms apart | **No.** The agent alone met every critical requirement in 6 of 6. With the catalogue, in 5 of 5. There is no room to improve |
| Whether the catalogue is used | Little. Of the four runs whose commands are known, all searched, one loaded a method, one was refused because its source is not approved, and two found nothing they wanted |

Eleven of the eighteen runs were made. Each change to the plan is in [DEVIATIONS.md](DEVIATIONS.md); the main one is that the third arm was dropped so as not to exceed the spending approved.

## What it says

- **A current mid-size model solves by itself a well-explained office task with its data in front.** It found the duplicated rows, the mixed units, the two anticoagulants given together. A general method adds nothing there. The catalogue has to be tried where such an agent fails, or with smaller models.
- **There was no method for labelling a food** (nutrition declaration, allergens, claims). Two searches in good English found none.
- Searching cost between 500 and 7,000 tokens more per run, without a benefit in these tasks.

## What it does not say

That the catalogue is useless, nor that it is useful. Nobody marked blind: the coordinator, who knew the arm, compared each answer with the sealed key. Author, workers and coordinator are models of the same family. The answers were not kept, only their marks, because the client leaves no record on disk.

## Before the next one

1. **Admit a task only if the agent alone fails it** in at least one of two attempts. That is paid before, and saves the rest.
2. Look for the failures where a method can help: long procedures with an order that matters, conventions of a trade that are not in the data, calculations with a tool of the catalogue, conversations in which something has to be asked.
3. Add a small model as a second condition: that is who a written method should help most.
4. A clean client, without the 55,000 tokens of fixed context.

[Protocol](PROTOCOL.md), sealed before the tasks existed · [seal](SEAL) · [runs](runs.json) · [tasks](tasks/) · [keys](keys/)
