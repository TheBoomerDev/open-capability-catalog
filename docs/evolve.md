# How it evolves

The catalogue lives next to the model you already use. When your goal changes, it changes what the model has around it: which method it follows, which one it drops, what it must check at the end.

```text
what you want -> jobs (the model) -> self + search + budget (computed) -> new state -> work -> check -> experience
                                                                             \-> undo
```

## The cycle

| Step | Command | Who does it |
|---|---|---|
| Know where it is | `self` | Program |
| Turn the goal into one to four jobs and a finish line | `--job`, `--done-when`; with a single job, `--said` with the person's own words | The model, which understands it better |
| Choose, fit in the budget and compare with what is active | `evolve` | Program |
| Correct a close call | `evolve --add --without <this> --pick <that>` | The model |
| Work | `load --brief` | The model, with its own tools and permissions |
| Check before finishing | `evolve --check` | The model shows the evidence |
| Go back | `evolve --undo` | Anyone. The last 20 states are kept |
| Note how it went | `evolve --outcome ok --witness test` | Whoever saw it |

`evolve --plan` shows the change without making it.

## Why it is like this

**The program chooses, not a large model.** In [a study with several models](https://arxiv.org/abs/2605.30621), which one updated the harness mattered little: at most 3.1 points. What did matter was that the model loaded the method and kept following it. That is why a change costs about 150 tokens, `self` says what is active and was never loaded, and `--check` repeats at the end what each method had to leave.

**Few things at a time.** Up to four jobs and 8,000 tokens of method. The budget is a limit: when the closest method does not fit, a smaller one that is good enough by itself takes its place and the plan names both; if there is none, it waits, and the plan says with which `--budget` it would enter. `--add` keeps the one already agreed.

**What is offered is good enough by itself.** A test from outside asked what a plate of croquettes costs. The right method came first and its source was unconfirmed, so the plan offered Azure prices, which could be loaded. Now a stand-in needs a good score of its own, close to that of the one it replaces. If there is none, the right one waits, the plan says which source the person has to confirm, and nothing takes its place.

**What is pending is not forgotten.** What did not fit, what waits for its source and what nobody serves stay in the state. `--check` lists them as not done, along with the conditions under which each method stops and asks a person. They leave when they are served, or with `--add --without "<the job>"`.

**What is withdrawn does not come back.** The state keeps the version and digest of each method. If one is withdrawn, `--undo` does not restore it and `--check` asks to leave it; if its text changes, `--check` asks to load it again.

**Always with a way back.** In [another study](https://arxiv.org/abs/2604.25850), only 11.8 % of the regressions the agent predicted were right. It is safer to undo than to trust the forecast.

**Experience lowers and never grants.** Three verified failures, without successes that offset them, put another candidate first. Successes give no permission and no preference. The word of the agent about its own work does not count. The idea comes from Savia: learning proposes, a person decides.

**The graph does not choose here either.** Taking into account the relations between jobs was tried with 55 jobs from 20 goals: 42 right at best, against 39 without it. Too little to justify it, with [so few cases](../tests/data/goals.json). Showing the alternatives when it is not sure does help.

## Your work is safe

- `evolve` and `self` write only in `~/.capability-catalog/evolution`. A single function lets them write, and it refuses any other path, links included.
- From the project they read the names of the first level, the names of the installed skills (also those of your user) and the state of Git. They do not open your files.
- A test compares a whole project before and after the complete cycle: contents, permissions and dates.
- The goals you write stay in that folder, readable only by your user. `evolve --forget project`, `experience`, `gaps` or `all` deletes them.

This covers what the catalogue does. What the model does while it works depends on your harness and its permissions.

## It knows itself

[`map/self.json`](../map/self.json) declares its organs, what each one uses and writes, and what it promises. The build compares it with the code: every module and command must belong to an organ, every dependency must be declared, and every promise needs a test. The result is [its portrait](self.md). The first time it ran, it found a dependency nobody had declared.

It also says what it does not know: your model, how full the context is, your permissions, or whether the model follows what it loads.

## How the catalogue itself grows

`evolve --gaps` lists the jobs nobody served on your machine. It is the raw material for new routes and Capabilities. It does not leave your machine, and nothing enters the catalogue without a pull request that a person merges.

## Not yet

- Its choices were measured on 27 December 2026 with 115 jobs: the 55 of the repository, 30 from ten real tasks of the maintainer and 30 written as a control before changing anything. It served 67 with a right method, and 73 after three changes: a smaller method takes the place of one that does not fit, the budget went from 6,000 to 8,000 tokens, and for a job that nobody serves well each candidate comes with its size and what it is for, so that the model can take one. On average it loads about 3,300 tokens. In the ten real tasks it serves 16 of 30; one plain search of the whole task reaches 23, with 7,500 tokens and a criterion that favours it, because any method of the right domain counts even if it is no use.
- Tried and left out: reading a vague job in the light of the whole goal. It brought no more right choices and added wrong ones.
- It has not been measured with real agents: whether they call `evolve` when they should and finish better work. That is the test that matters.
- Two sessions in the same project share the state. An MCP server started elsewhere serves a project when `evolve` names it; what is loaded next counts for that project.
- An agent could write a failure or a success as seen by a test. The worst it achieves is changing the order of the candidates, and `--forget experience` undoes it.
- It does not adjust the rest of the harness: tools, model or memory. It says what is missing and leaves it to you.
