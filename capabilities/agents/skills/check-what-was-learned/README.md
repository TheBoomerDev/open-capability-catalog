# Check what an agent has learned

Says which claims of a draft skill are proven, which are guesses and which are contradicted, in which version, system or configuration each proof holds, how often the simulation was right against the real thing, and whether the skill can be proposed. Use it after learning a new program or writing a skill, and again when its version or environment changes.

```bash
python3 tool.py CLAIMS.csv [--predictions FILE] [--cases FILE] [--where CONDITIONS] [--gate]
```

For the [sample](sample/), `python3 ../tool.py claims.csv --predictions predictions.csv --where todoman=4.7.0` prints:

```text
- Marking a task as done keeps its number and those of the others [fact]: proven; 1 proof kept for other conditions
- `undo` takes back a task marked as done [change]: CONTRADICTED (taking back a task: it demands “works” and “no such command” was seen): rewrite it as what was seen, or find out why they differ; 1 proof kept for other conditions
- After `flush` the numbers belong to other tasks, so list again before touching one [change]: proven
- A new task gets a due date of tomorrow if none is given [change]: proven
- Deleting asks first and does nothing without an answer [change]: GUESS, only from own simulation: try it on the real thing, in a copy or test mode
- Finished tasks can be deleted for good every Friday [choice]: GUESS, only from another Capability: ask the person
claims proven: 3 of 6
simulation: right in 2 of 4 compared with the real thing; never compared: two programs writing at once
  wrong in taking back a task: said “works”, was “no such command”
  wrong in edit from the command line: said “not possible”, was “works”
verdict: DRAFT, 3 claims not proven; it has not been compared with and without the skill · for todoman=4.7.0
```

- **Gives:** state of each claim under the conditions asked for, what to repeat, hits of the simulation, comparison with and without, and a verdict.
- **Not for:** finding the proofs: use learn-a-missing-capability.
- **Keep in mind:** it judges the record, not the world: a row that says “tried” without having tried it passes. Open a few references before believing it. The sample is adapted from a real run.
- It only reads and uses no network. `python3 tool.py --help` lists its options.

## Where a proof counts

`wc -m` counts three characters in “año” on one machine and four on another: it depends on `LC_ALL`. A proof is worth what its conditions are worth, so each file takes a column `where`:

| `where` | Means |
|---|---|
| `todoman=4.7.0; LC_ALL=C.UTF-8` | These mattered. Under others, the proof is kept and does not count |
| `any` | It was looked at and nothing matters. It is a claim too: do not write it to save work |
| empty | Nobody wrote it down. With `--where`, it stays pending |

- `--where` says in which conditions the skill will be used. Without it nothing is checked, and it says so.
- In `predictions.csv`, `claim` and `expected` tie an observation to what the claim demands. If they differ, it is a proof against it, without copying it by hand. A wrong prediction with the right result is only a mistake of the simulation.
- A corrected claim takes a new `id`, and `replaces` names the old one, which stays as history.
- If every claim holds here, the comparison made elsewhere stands. If one does not, correct it and compare again.
- What nobody knows that matters is not in the file. Repeat at least one observation in the new place.

Files without these columns are read as before.
