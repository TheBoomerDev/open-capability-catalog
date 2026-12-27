# Where the Capabilities come from and how they are chosen

The aim is one good Capability per purpose. When several sources cover the same thing, their judgement is added up in one synthesis; when one covers a gap, it is adopted without touching its text.

| Origin | What it is | How to recognise it |
|---|---|---|
| This catalogue | Syntheses of overlapping sources, and methods from the author's own projects (Savia Labs, Savia Cortex, Savia Domains, Yema) | `provenance.md` says where each criterion comes from |
| Savia | Faithful conversion of Savia | `shared.json`; identifier `savia-…` |
| External | Specialised skills from other repositories, unchanged and with their licence | `remote.json` |

Search shows the synthesis in place of the ones it gathers (`improves`). Those stay available by name, because other skills cite them.

## What was examined

In late December 2026, more than 200 repositories were cloned, in three rounds:

1. **Harnesses and general skills**: 82 repositories with 19,578 `SKILL.md` files; 10,352 after removing exact copies.
2. **By trade**: 80 more on audio, ontologies, presentations, context, specifications, models, desktop programs, law, accounting, business, education, electronics, robotics and science.
3. **Running and governing agents**: digital brains, agent memory, code graphs, governance and agent kernels, inference gateways, telemetry, exploratory testing, regressions, incidents and postmortems.

The result was 106 adopted sources, plus the judgement of others in the syntheses.

5. **By profession**: in late December 2026 the catalogue was measured against 216 trades and the 1,070 jobs they ask for ([docs/professions.md](professions.md)). Where no job of a trade had anything close, about 350 more repositories were examined by trade, and 61 were adopted: health, teaching, construction and installations, agriculture and livestock, transport and customs, hospitality, public service, journalism, music and the crafts. What nobody had published — midwifery, prehospital handover, speech therapy, optometry, occupational therapy, daily care, early years, language teaching, student wellbeing, notarial acts, mediation, reasoned decisions, customs, sea passages, counter service, the trades, craft work, machine maintenance, machining and welding, kitchen production, cleaning, police procedure, administrative procedure, training the body, animal care, office administration, markets, know your customer, personal finance, ceremonies, worldbuilding, visual identity, investigation, game design and music production — was written here, with its sources and its limits.

4. **Harnesses that evolve**: nine more on self-improving agents. Only [archify](https://github.com/tt-a1i/archify), which draws systems, was adopted. The judgement of the rest is in `evolve-harness`.

6. **By everyday need**: an outside review, on 27 December 2026, looked for what people ask and the catalogue did not answer: whether there is time to change trains, what a dish costs, how many bars to buy, whether a column can be removed. It proposed 65 repositories. From them came nine tools and two methods written here, 27 skills from 19 sources, which wait for the maintainer's approval, and criteria for the methods that already existed.

## Examined and not adopted

Repositories worth a look that gave the catalogue nothing to adopt, so that the decision is not taken twice:

| Repository | What it is | Why nothing was taken |
|---|---|---|
| [HeyPuter/everything](https://github.com/HeyPuter/everything) | 51 open-source web applications — spreadsheet, documents, presentation, whiteboard, CAD, CRM, point of sale | Applications, not method: it holds no `SKILL.md`. Its licensing is also mixed — MIT at the root, AGPL-3.0-only in 15 of the applications and nothing declared in 30 |
| [context-dot-dev/blood-browser](https://github.com/context-dot-dev/blood-browser) | A browser in a single 26 MB file, written from scratch for scraping and automation, MIT | A program, not method. It belongs in the deterministic route of a Capability that reads pages, not in a Capability of its own |
| [future-agi/future-agi](https://github.com/future-agi/future-agi) | Infrastructure for self-improving agents: traces, evaluations and simulations, Apache-2.0 | Its eleven `SKILL.md` files are starter templates for its own skills hub, with `{{name}}` and `{{description}}` where the frontmatter should be, or are tied to its own repository. Two of them — writing an evaluation from a requirement and debugging an agent from trace evidence — are worth reading, and their criterion belongs in `evaluate-agents` and `trace-agents` rather than in a copy with no description for search to read |
| [bmad-code-org/BMAD-METHOD](https://github.com/bmad-code-org/BMAD-METHOD) | A method for building products with a cast of agents, MIT | Its skills need its own runtime: most `SKILL.md` files only launch a script of `_bmad/`, which is not there in another project. Its criteria did come in: four methods written here (`write-agent-instructions`, `walk-through-a-change`, `test-an-idea`, `distill-documents`) and improvements to `review-code`, `specify-and-plan`, `learn-from-work` and `debug-root-cause` |
| [zavora-ai/skill-inventory-warehouse](https://github.com/zavora-ai/skill-inventory-warehouse) | Warehouse stock, Apache-2.0 | It needs its own server. The order of the picking route is covered by another source |
| [masmeert/skills](https://github.com/masmeert/skills) | A GTFS explorer | No licence file. `validate-transit-feed` was written from the standard |
| [Agents365-ai/drawio-skill](https://github.com/Agents365-ai/drawio-skill) | Editable diagrams, until December 2026 in the catalogue as MIT | Its licence is not MIT but one of its own that excludes some users. `draw-diagrams` does not carry its text |
| Libraries and engines such as OpenTripPlanner, VROOM, OR-Tools, EPUBCheck, Ace, OpenLineage, pySHACL or JHOVE | Programs, not method | Named in the method that needs them, as an optional route |

## Who else is doing this

A survey of the other catalogues and registries — skills.sh, NVIDIA, Google, Microsoft, OpenAI's Agent Plugins,
Alibaba, the MCP Registry — and of where this one could federate with them, is in
[docs/landscape.md](landscape.md).

## How it is decided

1. **Go to the original.** Aggregators copy other people's skills; they are discarded and the author is sought.
2. **Check the right to redistribute**, in the repository and in the folder. Without a clear licence, or with a ban on commercial use, it is not adopted.
3. **Pass the security filter**: invisible characters, orders to ignore instructions or hide things, credential reading, binaries and symbolic links. A signal is only lifted after reading its context, and the reading is tied to the file digest in [`sources/reviewed.json`](../sources/reviewed.json).
4. **Require closure.** Files the skill cites outside its folder are included. If it cites references that do not exist, it is rejected, unless they were read and turned out to be examples.
5. **Reject padding.** Skills that repeat the same text under another title are discarded by similarity.
6. **Check the packages they tell you to install.** If the name does not exist in its registry, anyone could take it.
7. **Resolve overlap.** What is general and repeated goes to a synthesis. What is specific to a technology or trade is adopted. Between two very similar ones, one stays.

## How a licence is read

A licence is not guessed. [`tools/licences.py`](../tools/licences.py) takes the header only if it is a complete expression of known SPDX identifiers, and keeps it whole: in `Apache-2.0 AND CC-BY-4.0` both bind. If the header points at a file or says nothing, it reads the file. If the header reserves rights and the file does not, the skill is rejected until a person decides, and the decision is written in the selection. Each manifest keeps what the header said and which file proves it.

It replaced a search for abbreviations that found `MPL` in “complete”. All of them were read again, not only the eight reported, and 267 labels were wrong: 193 had lost half of a double licence, six said MPL and were Apache-2.0 or MIT, five took the licence of the root when their folder said MIT, one hid scripts under the GPL, four carried an open label over reserved rights and are no longer here, and the 58 of OpenAccountants are not AGPL: their texts are under terms of their own.

What is not under an open licence is labelled `LicenseRef-…`. Approving its source is not enough: each person reads the terms and confirms it, because whether they allow a use depends on who uses it.

## What was left out

| Reason | Examples |
|---|---|
| Collections that copy others | sickn33, davila7, ComposioHQ, affaan-m |
| General collections of roles and methods, not reviewed one by one | alirezarezvani, wshobson, Jeffallan. They may hold judgement that is not here yet |
| Non-commercial, restrictive, doubtful or missing licence | deanpeters, context-mode, oh-my-openagent, awesome-qa-skills; Anthropic's document skills, and copies of them under another name |
| They depend on the inside of a specific harness or project | Hermes, OpenClaw, Codex, Gemini CLI, Qwen Code, Cline, Pi |
| Undocumented interface with the person's session | notebooklm-py and similar. For podcasts there are open alternatives |
| Licence that limits use to one product | Unity |
| Broken references or packages that do not exist | Some of Orchestra, Microsoft, .NET, CLI-Anything and Honeycomb |
| Their judgement is already in a synthesis | Several of phuryn, awesome-copilot, Superpowers, Sentry, Addy Osmani and Matt Pocock |

## What it guarantees and what it does not

The catalogue guarantees that external text is, byte for byte, that of the stated commit. **It does not guarantee that it is correct or safe.** It went through an automatic filter, and nobody has read all of it. The Capabilities written here have not been measured either: their evidence is `not_evaluated`.

Several methods from Savia Labs rest on small experiments or synthetic data; where it matters, the text says so.

Those on law, tax, people, electricity, robots and security carry their own notice when loaded. Spanish tax ones come from a source with official links, but many are not signed by an accountant. Legal ones may miss recent case law.

## Update or add a source

The selection is in [`sources/selection.json`](../sources/selection.json): repository, commit, licence and skills.

```bash
git clone https://github.com/stripe/ai /tmp/sources/stripe+ai     # at the commit you are going to pin
python tools/import_external.py --sources /tmp/sources            # needs every repository in the selection
python tools/catalog.py index
```

The importer stops if a skill breaks the rules or has no domain. Changing the commit makes each person confirm that source again, and cancels its approval.
