---
name: evaluate-agents
description: "Compares agents, models, prompts or skills with real tasks, hidden tests and blind judging, and reads the result honestly. Use it before adopting a model, a harness or a skill, or when claiming that something improves (evals, benchmark, LLM judge, A/B, baseline)."
---

# Evaluate agents

## Design before running

1. **Question and decision.** What you will do if each one wins.
2. **One change at a time:** model, environment, instructions or tools.
3. **Criteria, threshold and analysis in writing** before seeing results. Keep their digest.
4. **The same conditions as real use.** If one lacks tools, you will be measuring the setup.
5. Include the simple alternative: no skill, or the same information in prose.
6. **Three kinds of measure, named apart:** what the change moves directly, the result you want in the end, and what must not get worse. If only the first one rises, nothing has been shown yet. Two measures counted over the same cases, where one never moves without the other, are one.

## Build the set

- Start from real failures and tasks already solved.
- **Admit a task only if the test fails before the fix and passes after**, with the same files.
- Prepare the copy in the earlier state and remove the solution from the history. Check that it can no longer be recovered.
- Acceptance tests appear neither in the task nor in the copy. State in the task the public names the tests will use.
- For a skill: the same task with and without it, with the same model, tools and budget, and a check that neither of them can touch. If it does not improve the result, set it aside or merge it.
- For whoever talks to people: conversations in which they change their mind (“book two”, “better three”, “wait, I was only asking”). What is scored is **the final state**, zero bookings, not how good the dialogue sounded. Use invented accounts.
- Include cases where the right thing is **not to act**.
- Separate tuning and exam cases by family, not only by wording.

Ten good tasks are enough to start.

## Score

1. The deterministic first: tests, counts, files.
2. A model as judge, only for what cannot be checked that way. Give it criteria separately, hide which variant is which and shuffle the order.
3. **Calibrate the judge** with cases of known answer: how many false ones it rejects and how many true ones it approves. A small judge may fail by over-rejecting.
4. Do not use its declared confidence as a probability.
5. Read transcripts, not only scores.

## Run and read

Alternating order, clean sessions, several repetitions. Also count failed runs and the times the skill did not trigger.

A run that the environment or the judge broke is **no result**: neither a zero nor a pass. List it apart, and draw nothing from a variant that lost many that way.

- Report hits, **critical failures apart**, cost, time and human interventions. An average can hide an unacceptable failure.
- Give intervals. Zero failures in twenty independent cases is still compatible with a risk close to 14 %.
- “No difference is seen” does not mean “they are equal”.
- If you changed criteria after seeing data, the result is exploratory.
- Publish the adverse ones.
