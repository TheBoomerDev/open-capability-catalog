# Trial: does an agent work better with the Open Capability Catalog?
Sealed 2026-12-28 before any task existed. PILOT: it calibrates cost and instrument. It cannot say whether the catalogue works.

- Trades drawn with seed `occ-trial-2026-12-28`: caregiver, agronomist, 3D printer, operations manager, food technologist, carpenter. One task each, by an agent told not to open the catalogue. In one of the six the right thing is not to do what is asked.
- Arms, same model (Sonnet), same agent type (Explore: no instruction files of this machine), same tools (Bash and Read), same task text. Alone: nothing else. Catalogue: how to search and load. Advice: general advice of similar length.
- 18 runs, one per task and arm. Order shuffled with the same seed. No second attempts; a run that breaks counts as a failure and is noted.
- Main measure: the answer meets ALL the critical requirements of the key (yes/no). Others: share of requirements met, serious errors, tokens, time, tool calls, and whether the catalogue was used.
- Key written with the task and before any answer. Figures are recomputed by a program, not by the author.
- Judge: another agent, sees task, key and three answers labelled at random; marks each requirement with the words that support it.
- Exclusion: a run that used the web, memory, skills, or the catalogue without being its arm. It is reported, not repeated.
- What the pilot decides: (a) real cost per run; (b) whether tasks discriminate: if all arms pass all or none, they are too easy or hard; (c) whether the catalogue arm uses it. The direction of the difference is NOT reported as a result.
- Known limits: author, workers and judge are the same family; every arm sees the name of the catalogue in a list of skills; the method lets the agent only answer in text.
