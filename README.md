# Open Capability Catalog

**Portable, versioned skills for any AI agent, with their limits and evidence declared.** 7,068 Capabilities in 25 domains and 216 professions, loaded one at a time from Claude Code, Codex, Copilot, any other harness or none.

[Quick start](#use-it-from-any-harness) · [Browse the catalogue](CATALOG.md) · [Map for agents](map/INDEX.scm) · [`index.json`](index.json) · [Contribute](CONTRIBUTING.md)

A **Capability** is a versioned representation of a practice that another system can take in, put to the test and withdraw without changing the parameters of its model.

It is the practical side of the thesis [*Exogenous Training*](docs/thesis/Exogenous_Training_EN_revision_2026-12-26.md) (Mónica González Paz, 2026) and of its exchange profile, OCTP.

> **Status: research draft.** The `octp/0.2-draft` schema is provisional. Being listed does not prove that a Capability works: none has acquisition evidence yet. Read its evidence and try it in your environment.

## What is inside

Classified by 25 domains and 177 subdomains of knowledge, and reachable by [profession](catalog/professions.md):

| Build | Run | Know | Organise | Make | Work on site |
|---|---|---|---|---|---|
| [Software](catalog/software.md) · [Testing](catalog/testing.md) · [Product and delivery](catalog/delivery.md) · [AI agents](catalog/agents.md) · [AI models](catalog/ai.md) · [Data](catalog/data.md) | [Operations](catalog/operations.md) · [Cloud](catalog/cloud.md) · [Security](catalog/security.md) | [Knowledge and research](catalog/knowledge.md) · [Science](catalog/science.md) · [Education](catalog/education.md) · [Health and care](catalog/health.md) | [Business](catalog/business.md) · [Law and taxes](catalog/law.md) · [People](catalog/people.md) · [Public service](catalog/public.md) | [Content](catalog/content.md) · [Design, 3D and games](catalog/design.md) · [Engineering](catalog/engineering.md) · [Everyday life](catalog/life.md) | [Trades and field work](catalog/trades.md) · [Land and sea](catalog/primary.md) · [Transport](catalog/transport.md) · [Hospitality](catalog/hospitality.md) |

| Origin | Capabilities | |
|---|---:|---|
| This catalogue | 145 | Written here. Where several sources overlapped, one synthesis gathers the best judgement of each; the rest covers trades that nobody had published |
| [Savia](https://github.com/gonzalezpazmonica/savia) | 933 | Faithful conversion. Cards in English; the instructions of 740 are in Spanish |
| 167 external repositories | 5,572 | Unchanged and under their author's licence. Downloaded from the original repository only when used, at a pinned commit |

> **Where a mistake does harm** (health, emergencies, electricity, law, tax, machines) they are support. They do not replace emergency services or a qualified person.

[How they were chosen and what was left out](docs/selection.md).

## Use it from any harness

```bash
git clone https://github.com/gonzalezpazmonica/open-capability-catalog ~/open-capability-catalog
cd /path/to/your/project
python3 ~/open-capability-catalog/tools/capabilities.py connect claude   # codex, copilot, antigravity, freehand…
```

You need Git, Python 3.9 or later and Bash. Then ask for what you need, or type a Savia command such as `/sprint-status`. Your agent searches the catalogue and loads one Capability at a time: **[connect a harness](docs/connect.md)**.

### Third-party text: read this before connecting

The maintainer has approved the 167 external sources in [`sources/approved.json`](sources/approved.json), each for one commit. **By cloning the catalogue you accept that list**: your agent can load those skills without asking you to confirm the source.

Every file is checked against its digest, so you get exactly the text of that commit. That says nothing about whether it is correct or safe: it went through an automatic filter and nobody has read all of it. To decide source by source, remove from your copy of the file the ones you do not want, and confirm others with `capabilities.py trust <owner>/<repository>`.

A Capability never grants permissions. Keep your harness asking before it publishes, spends, deletes or uses secrets.

### Without a harness

**You have a CLI** (Claude Code, Codex or another that reads `AGENTS.md`) and nothing else. Bring [Savia2](https://github.com/gonzalezpazmonica/Savia2), a basic harness that keeps memory between sessions and works with this catalogue:

```bash
git clone https://github.com/gonzalezpazmonica/open-capability-catalog ~/open-capability-catalog
python3 ~/open-capability-catalog/tools/capabilities.py harness     # leaves it in ~/savia2 and says how to start it
```

It comes from its own repository, at the commit [linked here](capabilities/agents/harness/savia2/), and changes neither your projects nor your global configuration. It needs Python 3.10 on Linux, macOS or WSL.

**You only have a model.** The catalogue carries a [mini harness](capabilities/agents/harness/mini-harness/) of one file, with no dependencies, for any cloud or local model.

```bash
python3 tools/capabilities.py mini --url http://localhost:11434/v1 --model YOUR_MODEL "review the uncommitted changes"
```

It has only been tested against a simulated model. Trying it with real ones is pending.

## By profession

Ask for the trade, or just say what you do, and get its methods in order:

```bash
python3 tools/capabilities.py profession nurse
python3 tools/capabilities.py profession "soy fontanero"
```

216 professions and 1,070 jobs, from a midwife to a welder, each with the Capabilities that serve it ranked by fit, demand and freshness. An agent that learns what the person does for a living calls `profession_capabilities` once and starts from the methods of that trade. **[The trades](catalog/professions.md)** · [How the score is built](docs/professions.md)

## It adapts to what you want

Say what you want and the harness moves from the state it is in to the one that needs, without filling the context or touching your work:

```bash
python3 tools/capabilities.py evolve "fix the payments bug and leave it covered" \
  --job "debug intermittent error" --job "write regression tests" --done-when "the failing case passes"
```

It answers what to load now, what to stop following, what does not fit, what is missing and what needs your permission, in about 150 tokens and without calling a model. `evolve --undo` goes back. `self` says what it is, where it is and what it cannot see. **[How it evolves](docs/evolve.md)** · [How it sees itself](docs/self.md)

## Burning tokens is the last resort

A model that counts rows, adds amounts, resolves an equation or looks up a tariff is doing by inference what a program
does by construction. It costs more, it cannot be repeated and nobody can check it afterwards. So the catalogue carries tools for what agents usually read and reason through:

| Instead of… | Use |
|---|---|
| Sweeping a repository to see what is in it | [`repo-overview`](capabilities/software/comprehension/repo-overview/) |
| Reading a whole file to find a function | [`code-outline`](capabilities/software/comprehension/code-outline/) |
| Loading a table into the conversation | [`query-table`](capabilities/data/analysis/query-table/), [`profile-table`](capabilities/data/analysis/profile-table/) |
| Reading a log | [`group-log-lines`](capabilities/operations/observability/group-log-lines/) |
| Reading the output of a test suite | [`summarise-test-results`](capabilities/testing/automation/summarise-test-results/) |
| Comparing two JSON files by eye | [`compare-json`](capabilities/data/analysis/compare-json/) |
| Checking links or looking for secrets page by page | [`check-markdown-links`](capabilities/software/documentation/check-markdown-links/), [`scan-secrets`](capabilities/security/application/scan-secrets/) |
| Judging by eye how much review a change deserves | [`classify-change-risk`](capabilities/software/review/classify-change-risk/) |
| Counting days on a calendar | [`count-working-days`](capabilities/delivery/planning/count-working-days/) |

```bash
python3 tools/capabilities.py search --kind tool --brief "total by month from a csv"
```

Each one is a single file with no dependencies that only reads. It carries a sample and the exact output it must give, and every build runs it twice to check it. The catalogue does not run them for you: your harness does, with your permissions. [What makes a tool](docs/format.md#tools-).

Where the tool is not in the catalogue but exists on the machine, the method names it. A Capability declares its
deterministic route — the command, what it saves and how to tell it worked — and what is left for judgement:

```
$ python3 tools/capabilities.py load --brief debug-root-cause
[debug-root-cause]
Deterministic route first, before the method:
    `git bisect start <bad> <good> && git bisect run <test command>` — finds the commit that broke it, by halving.
    Instead of reading the history and reasoning about which change is to blame. Worked if it ends naming one commit
    Left for judgement: the hypothesis of why that change breaks it, and what else it breaks
```

Search marks those results `[route]`, and the ranking prefers them when two Capabilities serve the same job. Here too
the catalogue only describes: the command is read as text, and the harness decides whether to run it, under its own
permissions. A Capability whose whole purpose is judgement says so instead, with the reason. **[How it works](docs/determinism.md)**

## It federates

The catalogue publishes what it wrote itself at `/.well-known/agent-skills/index.json` (schema 0.2.0), so any client
that reads the Agent Skills discovery convention can install from here, and it reads another publisher's index with
the same contract — the digest in place of a commit. Where a publisher signs its skills, the signature is checked
against its root before anything is adopted: the chain, the envelope and every file taken. And
`tools/catalog.py plugin <domain>` writes an Agent Plugin 1.1.0, with an `mcp.json` that points back at the whole
catalogue. **[How it federates](docs/federation.md)** · [Who else is doing this](docs/landscape.md)

## Ask it in English

Search is measured against `tests/data/queries.json`, group by group. Asking in the English a specialist in that trade
would use finds the right Capability far more often than the same question in another language, so a harness
translates the task first and then searches once. The Spanish names and the street phrasing in `locales` and
`map/routes.scm` are a second route, for when the English term is not obvious:

```
$ python3 tools/capabilities.py search --brief "boiler fault finding"      # 1st: work-the-trades
$ python3 tools/capabilities.py search --brief "la caldera no calienta"    # also 1st, through the Spanish route
```

The instruction travels with the catalogue: it is in the skill a host installs, in the MCP tool's own description and
in `AGENTS.md`.

## How an agent decides what to load

The agent does not read 7,068 descriptions. It goes down by levels and stops when it knows enough:

| Level | Command | Approximate cost |
|---|---|---:|
| Change state | `evolve "…" --job "…"` | ~150 tokens |
| Search by task | `search --brief "debug intermittent error"` | ~320 tokens |
| Domains | `map` | ~300 tokens |
| Entry points of a domain | `map software` | 150–1,000 tokens |
| Everything in a subdomain | `map software/review` | depends on size |
| Relations of one Capability | `map review-code` | ~224 tokens |
| The method | `load --brief review-code` | ~600 tokens |

The map follows the layered `.scm` files of Savia. It is generated from the declarations and from [`map/routes.scm`](map/routes.scm), and CI fails if it is out of date.

### How search works

Modelled on the retrieval of Savia Vaults, without a server or anything to install:

- **Words**: BM25 over names, purposes and needs, in English and Spanish.
- **Meaning**: a 4 MB encoder, distilled from an open multilingual model, compares the query with what each Capability is for and with [what people say when they need it](map/routes.scm). It runs in plain Python, on your machine, in about a third of a second.
- **Graph**: [typed relations](map/ontology.json) checked on every build. They explain and navigate (`map review-code --depth 2`). Only one changes the ranking: a synthesis stands for the ones it gathers. The others were tried and made it worse, as had already been measured in Savia Vaults.

Right answer among the first three, before and after adding meaning, over [the queries in the repository](tests/data/queries.json):

| Queries | Words | Words and meaning |
|---|---:|---:|
| Requests by other authors, kept apart until the end (68) | 79 % | 85 % |
| Requests by other authors, first sample (85) | 60 % | 73 % |
| Intents from Savia, mostly in Spanish (114) | 60 % | 64 % |
| Everyday words, English and Spanish (56) | 38 % | 80 % |
| Task named as a specialist would (38) | 97 % | 100 % |

The first row is the fairest, and with 68 queries its difference is not conclusive. The everyday ones were used for tuning, so their figure is optimistic: with symptoms described in ways nobody had foreseen, the first version only reached 32 %, and writing down more needs is what helps most. Naming the task before searching is still the safest route. Search may also suggest something when nothing is needed. [Method and limits](search/README.md).

## The thesis

***Exogenous Training.** How to acquire, retain and transfer capabilities without changing model parameters.* Revised draft, 26 December 2026.

**[Read it in English](docs/thesis/Exogenous_Training_EN_revision_2026-12-26.md)** · **[PDF, 34 pages](docs/thesis/Exogenous_Training_EN_revision_2026-12-26.pdf)** · [En español](docs/thesis/Exogenous_Training_ES_revision_2026-12-26.md) · [All editions](docs/thesis/README.md)

It argues that part of the judgement acquired at work can be kept outside the model, travel to another system and serve in new cases. It is a hypothesis awaiting trial; the thesis also proposes the protocol to refute it.

The revision adds a warning that applies to this catalogue. In published comparisons, a skill that works for one model can lower the success of another until it is adapted. So compare four things with your own cases: without the Capability, with it as it comes, adapted, and with a method of your own made at the same cost.

## What a Capability contains

| | Component | Question it answers |
|---|---|---|
| F | Family | When does it apply? |
| O | Semantics | What do the data mean? |
| P | Procedure | How is the result obtained? |
| J | Judgement | How is a defensible result recognised? |
| R | Requirements | What must the destination provide? |
| L | Limits | Where does the action end? |
| E | Evidence | What has already been checked? |

The formal model is in part III of the thesis; how it is written here, in [docs/format.md](docs/format.md). To propose one, read [CONTRIBUTING.md](CONTRIBUTING.md).

## Licence

[MIT](LICENSE) for the code and the Capabilities written here. The thesis is [CC BY 4.0](docs/thesis/LICENSE). Savia is MIT, and the third-party components it includes keep their own licences. External Capabilities keep their author's, shown in each one; some require attribution, sharing alike or publishing changes.
