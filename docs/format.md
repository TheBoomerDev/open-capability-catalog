# Format

A provisional reading of the OCTP profile. Decisions marked † belong to this repository; the [thesis](thesis/Exogenous_Training_EN_revision_2026-12-26.md) leaves them open.

## Source folder

Each Capability lives in `capabilities/<domain>/<subdomain>/<id>/` †, with `capability.json` and, unless its content is remote, `README.md` and `LICENSE`. Anything else is included only if it helps to take or check a decision.

`capability.json` follows [this schema](../schemas/capability.schema.json) †. Version `0.2` adds optional fields:

| Field | Meaning |
|---|---|
| `kind` | Skill, command, agent, guard, context or [tool](#tools-) |
| `tool` | Only for tools: usage and arguments of the sample |
| `origin` | Repository, commit and path it was converted from |
| `improves` | Capabilities whose judgement it gathers. Search offers it in their place |
| `sources` | Where each criterion of a synthesis comes from |
| `related`, `tags` | Capabilities it cites; labels |
| `language` | Language of the instructions, if not English |
| `locales` | Name and purpose in other languages, for search |

`0.1` declarations are still valid.

## Tools †

A Capability of kind `tool` is a program that answers without a model. Any harness can take it, rehearse it and keep it, because its folder says how:

| File | What |
|---|---|
| `tool.py` or `tool.sh` | One file of up to 32 KB, with no dependencies. Its first line names `python3` or `sh` |
| `sample/` | Files for the rehearsal, if it needs any |
| `expected.txt` | What it must print, byte by byte, when it runs inside `sample/` with the arguments in `tool.sample` |
| `README.md` | What it gives, what it is not for and what to keep in mind |

The build refuses a tool that breaks this or declares effects: it reads its arguments, prints and nothing else. `index.json` carries its usage and the digests of the program and of the expected output. `tests/test_tools.py` runs every tool twice and checks that it changes nothing.

To rehearse one, copy `sample/` to a temporary folder and run the program there with `LC_ALL=C.UTF-8` and `TZ=UTC`. A tool that only reads is a promise checked with one sample, not a cage: whoever runs it decides with which permissions.

## Classification and map †

The folder says what a Capability is about. Where it comes from is metadata, not a shelf.

- `map/taxonomy.json`: domains, subdomains and ordered rules. The first rule that matches an identifier places it; without a match, the importer stops. `narrow` lists the words by which a very specialised subdomain is asked for; without any of them it gives way.
- `map/routes.scm`: entry points and signals, in the words of whoever asks. Edited by hand.
- `map/INDEX.scm` and `map/<domain>.scm`: generated. Each carries the digest of its content.

- `map/ontology.json`: types of node and the relations allowed between them, whether an author declared each one or a program derived it, and whether search uses it. The build stops if a relation breaks it.

`python tools/capabilities.py map <id> --depth 2` walks the relations between Capabilities. `python tools/catalog.py graph` writes the whole graph as JSON lines, to load it in another tool. Nothing is stored twice: it is computed from the index and the routes.

How search uses all this is in [`search/README.md`](../search/README.md).

The idea comes from Savia's maps: `.scm` (which capability serves an intent), `.acm` (code for agents) and `.hcm` (code for people). For the last two, see `savia-skill-agent-code-map`, `savia-skill-human-code-map` and `map-code`.

## Shared base †

Many Savia skills use the same scripts, which find each other by path. Instead of repeating them in each folder, `shared/savia/` keeps a single copy with the original layout and `shared/savia.json` records the digest of each file.

`shared.json`, next to `capability.json`, says which files the Capability takes. Packing resolves them and the ZIP comes out with them inside. The closure follows the direct citations of the instructions and everything the code needs. Documents cited by other documents are resolved in the workspace, which is why it appears as a requirement.

### Correct a text that came from Savia

Savia was the workspace where these methods were born. It is not public; [Savia2](https://github.com/gonzalezpazmonica/Savia2) takes its place. Since 30 December 2026 the texts live here, without what belonged to its own development. Correct them in `shared/savia/` and write their cards again:

```bash
python tools/savia.py
python tools/catalog.py index
```

It writes each card from its text and the digest of every file, and stops if it finds what looks like a secret. `--check` writes nothing and says what is out of date; a test runs it. The English purpose of each one is in `shared/savia-en.json`, by hand. Before publishing, raise `VERSION` in the tool. Some texts still cite files of that workspace that are not here, such as its specifications: they are not needed to follow the method.

Requirements and effects are deduced from the original text by patterns, so some may be missing or superfluous.

## Remote content †

External Capabilities only carry `capability.json` and `remote.json`, which points to a manifest in `sources/` with the repository, the commit and the digest of each file. The content is downloaded when loading or packing, and checked before use. Paths keep the original layout so that links work. What is wrong in them is corrected apart, in `amendments/<id>.json`: see [amendments](amendments.md). `index.json` says how many changes there are, under `amended`.

## Original and adapted editions

Text rewritten after seeing where a recipient fails is a **derived edition**, even with the same purpose. Give it its own version, cite the original in `sources` and state in `evidence.scope` which edition, model and environment were tried. If the change alters what counts as acceptable, it is another Capability.

## Package

`pack` builds a ZIP with a `capability.ocp` at the root: a [DSSE](https://github.com/secure-systems-lab/dsse) envelope holding the declaration plus an inventory of paths, sizes and SHA-256 digests. The inventory covers every resource except the envelope itself. The signature is Ed25519 †. Without `--key` you get an unsigned test package.

```bash
openssl genpkey -algorithm ed25519 -out publisher.pem
openssl pkey -in publisher.pem -pubout -out publisher.pub
python tools/catalog.py pack capabilities/<domain>/<subdomain>/<id> --key publisher.pem
python tools/catalog.py verify dist/<id>-<version>.zip --public-key-file publisher.pub
```

Keep `publisher.pem` outside the repository. Whoever receives the package must obtain the public key through a channel they already trust.

## What the tools check

- The declaration meets the schema, and the folder matches a domain and subdomain.
- Cited paths exist, and each declared need is resolved inside or through a requirement.
- Relations and routes lead to Capabilities that exist.
- The ZIP has no ambiguous paths, duplicates, symbolic links or undeclared resources, and respects the size limits †.
- Digests match and, if a key is given, the signature is valid.

These tools read Capabilities as data and never run their content. In the client, the only exception is `guard`.

## What they do not check

- Assumptions nobody wrote down. They show up when the Capability is tried elsewhere.
- The quality or safety of the content.
- Validity over time: an old signature may be valid after a withdrawal. See `withdrawals.json`.
- What an external repository publishes later. Each source is pinned to a commit.
