# Open Capability Catalog

**Portable, versioned skills for any AI agent, with their limits and evidence declared.** 4,110 Capabilities in 19 domains, loaded one at a time from Claude Code, Codex, Copilot, any other harness or none.

[Quick start](#use-it-from-any-harness) · [Browse the catalogue](CATALOG.md) · [Map for agents](map/INDEX.scm) · [`index.json`](index.json) · [Contribute](CONTRIBUTING.md)

A **Capability** is a versioned representation of a practice that another system can take in, put to the test and withdraw without changing the parameters of its model.

It is the practical side of the thesis [*Exogenous Training*](docs/thesis/Exogenous_Training_ES.md) (Mónica González Paz, 2026) and of its exchange profile, OCTP.

> **Status: research draft.** The `octp/0.2-draft` schema is provisional. Being listed does not prove that a Capability works: none has acquisition evidence yet. Read its evidence and try it in your environment.

## What is inside

Classified by 19 domains and 140 subdomains of knowledge:

| Build | Run | Know | Organise | Make |
|---|---|---|---|---|
| [Software](catalog/software.md) · [Testing](catalog/testing.md) · [Product and delivery](catalog/delivery.md) · [AI agents](catalog/agents.md) · [AI models](catalog/ai.md) · [Data](catalog/data.md) | [Operations](catalog/operations.md) · [Cloud](catalog/cloud.md) · [Security](catalog/security.md) | [Knowledge and research](catalog/knowledge.md) · [Science](catalog/science.md) · [Education](catalog/education.md) | [Business](catalog/business.md) · [Law and taxes](catalog/law.md) · [People](catalog/people.md) | [Content](catalog/content.md) · [Design, 3D and games](catalog/design.md) · [Engineering](catalog/engineering.md) · [Everyday life](catalog/life.md) |

| Origin | Capabilities | |
|---|---:|---|
| This catalogue | 96 | Written here. Where several sources overlapped, one synthesis gathers the best judgement of each |
| [Savia](https://github.com/gonzalezpazmonica/savia) | 933 | Faithful conversion. Cards in English; the instructions of 740 are in Spanish |
| 105 external repositories | 3,081 | Unchanged and under their author's licence. Downloaded from the original repository only when used, at a pinned commit |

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

The maintainer has approved the 105 external sources in [`sources/approved.json`](sources/approved.json), each for one commit. **By cloning the catalogue you accept that list**: your agent can load those skills without asking you to confirm the source.

Every file is checked against its digest, so you get exactly the text of that commit. That says nothing about whether it is correct or safe: it went through an automatic filter and nobody has read all of it. To decide source by source, remove from your copy of the file the ones you do not want, and confirm others with `capabilities.py trust <owner>/<repository>`.

A Capability never grants permissions. Keep your harness asking before it publishes, spends, deletes or uses secrets.

### Without a harness

The catalogue carries its own: a [mini harness](capabilities/agents/harness/mini-harness/) of one file, with no dependencies, for any cloud or local model.

```bash
python3 tools/capabilities.py mini --url http://localhost:11434/v1 --model YOUR_MODEL "review the uncommitted changes"
```

It has only been tested against a simulated model. Trying it with real ones is pending.

## How an agent decides what to load

The agent does not read 4,110 descriptions. It goes down by levels and stops when it knows enough:

| Level | Command | Approximate cost |
|---|---|---:|
| Search by task | `search --brief "debug intermittent error"` | ~320 tokens |
| Domains | `map` | ~300 tokens |
| Entry points of a domain | `map software` | 150–1,000 tokens |
| Everything in a subdomain | `map software/review` | depends on size |
| Relations of one Capability | `map review-code` | ~130 tokens |
| The method | `load --brief review-code` | ~600 tokens |

The map follows the layered `.scm` files of Savia. It is generated from the declarations and from [`map/routes.scm`](map/routes.scm), with no model involved, and CI fails if it is out of date.

**What search can and cannot do.** Right answer among the first three, over [the queries in the repository](tests/data/queries.json):

| Queries | Descriptions only | With the routes |
|---|---:|---:|
| Task named as a specialist would (38) | 84 % | 97 % |
| Everyday words, written after tuning (56) | 21 % | 38 % |

Search compares words; it does not understand symptoms. That is why the bridge tells the agent to name the task before searching, and to use the map when search misses. The catalogue's author wrote both sets of queries, so take the figures as a guide. The path through the map has not been measured with real models.

## The thesis

***Exogenous Training.** How to acquire, keep and transfer abilities without changing the parameters of the model.* Public edition in Spanish, 24 December 2026.

**[Read online](docs/thesis/Exogenous_Training_ES.md)** · **[PDF, 28 pages](docs/thesis/Exogenous_Training_ES.pdf)**

It argues that part of the judgement acquired at work can be kept outside the model, travel to another system and serve in new cases. It is a hypothesis awaiting trial; the thesis also proposes the protocol to refute it.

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
