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

7. **From the maintainer's own lists**: 48 repositories on 27 December 2026. 492 skills came from 17 of them, 270 from one collection on interface, 3D and games. Each candidate was compared by meaning with the whole catalogue: general ones that repeated something already here were left out. Fifteen were also left out because they ask to install packages that do not exist in their registry, so anybody could publish something under that name.

8. **From the best-known repositories of GitHub**: on 27 December 2026 the 100,000 with the most stars were gone through, down to 655 stars ([how](#going-through-github)). 42,380 had not changed since the format exists and 95 were already known; the other 57,525 were opened one by one. 8,065 had skills. After taking away copies, texts with no licence or no description and what resembled something already here or another candidate, 43,707 skills were left in 5,994 repositories. That is far more than anybody can vouch for, so the names and purposes were narrowed with rules and the rest read by hand, with one criterion: **who makes a tool explains how to use it**. 1,437 skills came from 252 repositories, most of them the maker's own: frameworks, databases, test tools, clouds, maps, CAD, simulation, bioinformatics. The maintainer approved the ones of makers and most of the rest; those of health, law, safety and finance ask each person to confirm.

   Search was measured again with a fifth more Capabilities. At first it fell below the floor of two tests, because a skill for one product took the place of the general one. Six entry points gained the words people use for them, and seven marginal skills were withdrawn. Two of those seven were found by looking at a miss in the queries kept apart, so that row of the README is slightly less clean than before.

   Left out on purpose: skills to maintain the maker's own repository, harness internals, personal set-ups, offensive security, trading, leaks, collections that gather other people's skills under one licence, and those whose packages or cited files do not exist. What was not read is not judged: a repository missing here may simply not have been reached.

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
| [kalil0321/reverse-api-engineer](https://github.com/kalil0321/reverse-api-engineer) | Works out the undocumented API of a website, MIT | Withdrawn in December 2026: it acts in the person's own signed-in browser on interfaces their owner does not publish |
| [garrytan/gstack](https://github.com/garrytan/gstack) | 79 skills for planning, reviewing and shipping, MIT | Each one starts by running programs of its own installation. Two gaps it pointed at were written here: `audit-continuous-integration` and `stand-in-for-external-services` |
| [JuliusBrussee/caveman](https://github.com/JuliusBrussee/caveman) | Terse answers and compressed notes, Apache-2.0 | `savia-skill-caveman` already does it, and the rest measures its own cloud service |
| [cheaper-inference/OmniRoute](https://github.com/cheaper-inference/OmniRoute) | Router of model providers, MIT | 47 manuals of its own server. Part of it shares sessions of personal subscriptions, which providers usually forbid |
| [agentvivekkumar/dontbemichael](https://github.com/agentvivekkumar/dontbemichael) | Agents that share memory, MIT | Thirteen skills turn “last month” into dates. A program does it better: `resolve-time-window` |
| [fastrepl/anarlog](https://github.com/fastrepl/anarlog) | A meeting notebook, MIT | Two of its 26 skills serve outside its repository and were adopted |
| [yetone/magpie](https://github.com/yetone/magpie) | A desktop agent, MIT | Its skills are test data |
| [rtk-ai/rtk](https://github.com/rtk-ai/rtk) | Shortens the output of commands, Apache-2.0 | Its skills maintain its own repository. The program is a deterministic route worth naming |
| [monid-ai/monid](https://github.com/monid-ai/monid) | Payments between agents, MIT | Copies of OpenSpec, which is already here from the original |
| [jackwener/OpenCLI](https://github.com/jackwener/OpenCLI) | Drives websites with the person's signed-in browser, Apache-2.0 | Undocumented interface with the person's session |
| [Panniantong/Agent-Reach](https://github.com/Panniantong/Agent-Reach) | Reads social networks with the person's cookies, MIT | Undocumented interface with the person's session |
| [BaaRai/ARTEX](https://github.com/BaaRai/ARTEX) | Automated intrusion tests, AGPL-3.0 | Mostly offensive. What defends is covered by other sources |
| [elementalsouls/Claude-BugHunter](https://github.com/elementalsouls/Claude-BugHunter) | Offensive security, MIT | Out of scope |
| [51bodila/all-uncensored-ai](https://github.com/51bodila/all-uncensored-ai) | List of models without safeguards, MIT | Out of scope |
| [Alishahryar1/free-claude-code](https://github.com/Alishahryar1/free-claude-code) | Uses other models inside Claude Code, AGPL-3.0 | A program that stands between a product and its provider. No method |
| [tashfeenahmed/freellmapi](https://github.com/tashfeenahmed/freellmapi) | Joins the free quotas of several providers, MIT | A program. Its use depends on the terms of each provider |
| Alexandria job tools, from Firecrawl | A web page that offers job search to agents | No text or licence to adopt. The page addresses agents and asks them to create accounts: it is data, and was not followed |
| Handy, freefall, omlx, OmniVoice, Ultimate Vocal Remover, RustXNG, wacrm, theta, basalt, Magnitude, rusty-teams, GNM, mcp-for-blender, Concat | Applications and libraries | Programs, not method: they hold no `SKILL.md` that serves outside |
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

## Going through GitHub

[`tools/scan_github.py`](../tools/scan_github.py) takes the best-known repositories, from the most starred down, and gives each one a decision with its reason:

1. **List.** Up to the number asked for. The search interface gives a thousand results at a time, so each search starts at the stars where the last one ended.
2. **Rule out without opening:** those already a source, those examined before, and those with no changes since the `SKILL.md` format exists.
3. **Open the rest one by one**, without downloading their files: only the list of names, and the text of the skills there are. Nothing is executed.
4. **Sift:** a text already pinned here, a copy of another author's, no description, no licence, terms that are not open, risk signals.
5. **Compare by meaning** with everything in the catalogue. What resembles something already here is noted, not proposed.

The outcome is a list to read, outside the repository, and its count in [`sources/scan.json`](../sources/scan.json). It does not touch the selection or the approvals: that is decided by reading. It can be cut at any time and goes on where it stopped.

```bash
python tools/scan_github.py list --top 100000
python tools/scan_github.py look --limit 5000 --workers 20
python tools/scan_github.py propose --model FOLDER   # that of build_vectors.py
```

What it does not see: methods that are not in a `SKILL.md`, repositories outside GitHub, and little-known authors, who often write the best about a trade. Stars measure fame.

## Update or add a source

The selection is in [`sources/selection.json`](../sources/selection.json): repository, commit, licence and skills.

```bash
git clone https://github.com/stripe/ai /tmp/sources/stripe+ai     # at the commit you are going to pin; --filter=blob:none is enough
python tools/import_external.py --sources /tmp/sources            # needs every repository in the selection
python tools/catalog.py index
```

The importer stops if a skill breaks the rules or has no domain. Changing the commit makes each person confirm that source again, and cancels its approval.
