# Check what an agent has learned

Says which claims of a draft skill are proven, which are guesses and which are contradicted, how often the simulation was right against the real thing, and whether the skill can be proposed. Use it after learning a new program or writing a skill, before relying on it.

```bash
python3 tool.py CLAIMS.csv [--predictions FILE] [--cases FILE] [--gate]
```

For the [sample](sample/), `python3 ../tool.py claims.csv --predictions predictions.csv` prints:

```text
- Marking a task as done keeps its number and those of the others [fact]: proven
- `undo` takes back a task marked as done [change]: CONTRADICTED: rewrite it as what was seen, or find out why they differ
- After `flush` the numbers belong to other tasks, so list again before touching one [change]: proven
- A new task gets a due date of tomorrow if none is given [change]: proven
- Deleting asks first and does nothing without an answer [change]: GUESS, only from own simulation: try it on the real thing, in a copy or test mode
- Finished tasks can be deleted for good every Friday [choice]: GUESS, only from another Capability: ask the person
claims proven: 3 of 6
simulation: right in 2 of 4 compared with the real thing; never compared: two programs writing at once
  wrong in undo: said “works”, was “no such command”
  wrong in edit from the command line: said “not possible”, was “works”
verdict: DRAFT, 3 claims not proven; it has not been compared with and without the skill
```

- **Gives:** state of each claim, hits of the simulation, comparison with and without, and a verdict.
- **Not for:** finding the proofs: use learn-a-missing-capability.
- **Keep in mind:** it judges the record, not the world: a row that says “tried” without having tried it passes. Open a few references before believing it. The sample is adapted from a real run.
- It only reads and uses no network. `python3 tool.py --help` lists its options.
