---
name: choose-specification-standard
description: "Compares OpenSpec, Spec Kit, Conductor, Agent OS, BMAD and Savia SDD, chooses the one that fits and introduces it without bureaucracy. Use it to adopt spec-driven development or to move from one to another (SDD, constitution, EARS)."
---

# Choose and apply a specification standard

They all share the same thing: agree on behaviour, plan, split, build, check and keep what was decided. The ceremony differs, and where the truth lives.

| Standard | Fits if | Trait |
|---|---|---|
| **OpenSpec** | Code already exists and you make separate changes | Each change is a folder with proposal, requirement deltas, design and tasks. Archiving it updates the specifications |
| **Spec Kit** | You are starting something or want common principles | Constitution, specification, plan, tasks and implementation through commands |
| **Conductor** | You want product context and work “tracks” | Product, technical and workflow files next to the code |
| **Agent OS** | The problem is that your standards are not followed | Extracts and applies the repository's standards |
| **BMAD** | A large project with product and architecture roles | Many artefacts and agents by role |
| **Savia SDD** | You need approvals, traces and reinforced review | Contract per task, gates and evidence |

These tools are active: check version and commands in their documentation before installing.

## Choose

1. What hurts? Lost requirements, drifting agents, ignored standards, missing traces. Choose for that.
2. How much does a small change cost? **If fixing a typo takes five documents, nobody will use it.**
3. Does it work in the team's harnesses?
4. Can it be abandoned? Prefer Markdown in the repository.

Only one. Two standards create two truths.

## Introduce

- Try it with a real, medium-sized change. Measure time, rework and what someone had to ask.
- Define the threshold: below a certain size, no specification.
- Write checkable requirements: “WHEN X happens, the system MUST do Y”, with a success and a failure example.
- The specification is reviewed like code, and changes in the same delivery.
- At the end, compare what was built with what was asked. Whatever is missing is stated.

## Migrate

Move only what is in force. History stays in version control. A document generated from the code describes what is there, not what should be: have someone validate it.
