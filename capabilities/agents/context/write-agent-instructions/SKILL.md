---
name: write-agent-instructions
description: "Creates, adopts or refreshes the AGENTS.md or CLAUDE.md of a repository: what deserves a line, what belongs in a linked document or an automatic check, and what may be deleted from the one already there. Use it when agents keep making the same mistakes in a project or its instructions have aged (project context, coding agents, onboarding)."
---

# Write the instructions of a repository for agents

Each line is paid for in every session. The question is not whether the agent could find it out, but **what it costs when it does not**.

## 1. Look before writing

Read what is there: instruction files, contributing and testing guides, build files, continuous integration. Open every script a command would run: `test` sometimes does nothing. Check each path.

## 2. What deserves a line

- Policy the code does not show: protected branches, generated files, frozen areas, secrets. Said by a person or read from a control, never deduced.
- Commands whose **obvious form is wrong here**, and warnings no file states: a service that has to be up, a slow suite, a check only the integration server runs.
- Conventions that differ from the usual ones of the language.
- Mistakes **seen**, with their correction.
- Rules between parts that cannot be seen from the file being edited.
- Where each guide is, with a trigger that can be observed: “when touching `src/importer/`, read …”. “If the task is complex” triggers nothing.

A ban goes with its alternative on the same line.

## 3. What stays out

Directory trees, lists of technologies, copies of other documents, style a formatter already corrects, history, plans, commonplaces. If a check can enforce a rule, propose the check; the line leaves **when the check is live**, not before.

About 60 to 120 lines. If there is only evidence for ten, ten.

## 4. If there is already a file

It is the starting point, not raw material: somebody paid for each line, usually by watching an agent fail. Go through them one by one, *keep, reword, move, automate* or *delete*. Deleting needs one of four reasons:

1. what it names no longer exists, or it was never true;
2. a live check already fails when it is broken;
3. it contradicts another rule in force, and loses;
4. the person approves **that** deletion, asked on its own.

“Nothing has failed lately” is not a reason: a rule that works erases its own proof. Nor is “it can be deduced”. Moving it to a file nobody opens is deleting it.

## 5. Ask what no search reaches

What agents keep getting wrong, what is off limits, what each word of the business means, why a restriction exists. Few questions, and none the repository answers. If the repository contradicts the person, show both.

## 6. Show and write

The exact difference and where each old line went. It is written with approval, with the date and commit it was checked against. The next review starts from what changed since then.
