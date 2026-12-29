---
name: review-specifications
description: "Reviews requirements, specs, stories or acceptance criteria to find ambiguity, contradictions, gaps and untestable points while they are still cheap to fix. Use it before planning or giving a spec to an agent, and to refine a backlog (spec review, requirements analysis, refinement, grooming, definition of ready, acceptance criteria)."
---

# Review a specification before building

A spec error found here costs a sentence. In production, a migration.

## 1. Does it serve the purpose?

Compare with the original words of the request. What is missing, what was added, what was interpreted? Who suffers the problem and how will it be known that it was solved? If you cannot say it in two sentences, stop here.

## 2. Read it like someone who will build it

For each requirement:

1. **One reading.** Mark “fast”, “secure”, “appropriate”, “etc.”, “if necessary”, passive voices with no subject. Try to understand it wrongly on purpose: if you can, so will an agent.
2. **Checkable.** Write the test in a line: given, when, then. If you cannot, it is a wish.
3. **The unhappy path.** Empty, maximum, repeated, simultaneous, without permission, supplier down, halfway cut.
4. **What must not happen.** At least one negative per important rule.
5. **Possible.** Check against the real code, the contract of the other system and the physical or legal limit. Do not trust that a named function exists.
6. **Origin.** Requirement, decision or assumption? Assumptions are listed and someone accepts them.

**Have it said back first.** Give the text alone, without the conversation behind it, to another person or a clean session, and ask what will be built, in their own words, before any criticism. Where they get it wrong, the text is ambiguous and there is nothing to argue. What you know and it does not say is missing.

## 3. Read it as a whole

- Contradictions between requirements, or with an earlier decision.
- Same thing with two names, or two things with the same name.
- Data: who creates, reads, corrects and deletes it, and for how long.
- Existing users: migration, compatibility, how to go back.
- Security, accessibility, cost and operation: requirements, not extras.
- What stays out, in writing.

## 4. Look for the unknown

What do we know, what do we know is missing, what does everyone take for granted without having said it and what has nobody looked at? For the last two, a concrete example or a sketch extracts more than a question.

## 5. Report

Ordered by what it would cost to discover it later. Each finding: where, two possible readings or the case that breaks it, consequence and **proposed wording**. The questions, together and answerable with a yes.

**Ready** when another person could build and test it without asking. Not when it is perfect: a reversible doubt is noted and decided along the way. Match the effort to the risk: a small change is reviewed in five minutes.
