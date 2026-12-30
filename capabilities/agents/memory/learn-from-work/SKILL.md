---
name: learn-from-work
description: "Decides what is worth keeping from finished work and stores it in the cheapest form that prevents repeating the error. Use it after solving something hard, in retrospectives or when the agent repeats a mistake (retro, lessons learned, continuous learning, AGENTS.md)."
---

# Learn from work

## Is it worth storing?

Picture someone competent a month from now, without this memory. Would they stumble again at a noticeable cost? Could they work it out from the code, the tests or the documentation? If they would not stumble or can work it out, **store nothing** and say why.

Once is not a pattern. A repeated correction is.

## Choose the cheapest form that prevents it

1. **Redesign** so the error cannot be made.
2. **Check** with the compiler, a linter or a test.
3. **Automate** the step that goes wrong by hand.
4. **Write one line** where people will look.
5. **A skill** if it takes several steps with a clear trigger.
6. **A blocking control**, only with evidence that the above is ignored, or if the harm is high.

A text that can be forgotten is worse than a test that fails.

## Looking back over a finished piece

Go to what was left behind, not to memory: commits, reviews, failed runs, notes, what was marked as unverified. **Each lesson cites where it was seen**; without that, it falls. Then ask in this order:

1. Which mistake would an automatic check have caught? Does it exist and is it switched off?
2. Which rule is surplus or nobody follows? Propose removing it.
3. Where was time lost looking for something? One line with the path.
4. Which tool was slow or gave no answer that could be used?

What depends on judgement goes where the reviewer reads, not in the instructions of every session. Show the exact change and apply what is approved. It is not the time to redo the code.

## Before generalising

Say first **what failed**: the method, whoever followed it, or something around them, such as a permission, the network, a missing program or another version. Only the first one teaches anything about the method, and only about the edition that was used.

Propose two explanations of the same error and find the case that separates them. Write the **scope** where it holds, the source and what would make it expire. If it is not clear which one is right, store the doubt as a doubt.

## Write it

- The situation where it appears, in the words one would search for.
- What was believed and what was true.
- What to do now.
- Link to the evidence.

One lesson per note. If a similar one exists, update it. If one has become false, correct it: it is worse than having none.

## Upkeep

Measure whether the error comes back. Review what is stored when the code it refers to changes, and drop what nobody uses. The agent proposes rules; the person decides those that change its authority or limits.
