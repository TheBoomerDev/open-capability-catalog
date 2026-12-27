---
name: walk-through-a-change
description: "Guides a person through a commit, a pull request or a folder in small blocks, from why it exists to its details, so that they understand and judge it without reading everything in file order. Use it when somebody has to approve code they did not write, above all if an agent wrote it (guided review, walkthrough, explain this diff)."
---

# Walk a person through a change

The scarce thing is the person's attention. Here the agent does not judge: it puts the change within reach of whoever does. To look for defects, `review-code`.

## Prepare

Read the request, the plan and the messages of the change before the code. If what it is for remains unclear, ask. Then divide:

| Block | Contains |
|---|---|
| **1. Why** | What it was wanted for and why now, in the words of the request, and where you took it from |
| **2. General picture** | Three to five places to open first, in order, with a sentence each. Opening them has to be enough to understand the mechanism |
| **Middle ones** | **One concern each, not one file.** First how it works, then where to look |
| **Last** | Documentation, configuration and minor pieces. One line each |

A repeated change in forty files is a single block: one or two examples and the list of the rest. Say apart **what did not follow the pattern**.

## Go through it

1. One block at a time, with references that can be opened. Then stop.
2. Offer one to three things to do there: see it run, draw it, look for who uses it, break it on purpose, compare with how it was.
3. Answer what they ask without changing block. **A block is finished when the person says so.** Silence is not approval, nor is having edited something.
4. If they reject how a block is told, tell it their way, and the following ones too.
5. Keep apart, in a file, the findings, decisions and which blocks are accepted, so it can be resumed another day.

## Speak plainly

What seems risky to you is said in its block, as a fact: “this deletes without confirmation”. Do not sell the change or say it is fine. If you wrote it, say so.

## Finish

Which blocks were accepted, which were not looked at and what is pending. Merging or publishing the review is a separate decision of the person.
