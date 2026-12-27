# Federation: what this catalogue publishes, and what it takes from others

The survey of the other catalogues is in [landscape.md](landscape.md). This page is what came of it: four routes,
built, and what each one does not do.

## 1. The discovery index

`/.well-known/agent-skills/index.json` is the one primitive the ecosystem agreed on. A client given a site probes for
it, reads an entry's `url`, fetches the file and refuses it if the `digest` does not match.

The index is generated with the rest of the catalogue (`tools/catalog.py index`) by `tools/discovery.py`, against
schema `0.2.0`:

```json
{
 "$schema": "https://schemas.agentskills.io/discovery/0.2.0/schema.json",
 "skills": [
  {"name": "debug-root-cause", "type": "skill-md",
   "description": "…",
   "url": "https://raw.githubusercontent.com/gonzalezpazmonica/open-capability-catalog/main/capabilities/software/debugging/debug-root-cause/SKILL.md",
   "digest": "sha256:…"}
 ]
}
```

What is in it: the Capabilities **written here** that have a `SKILL.md`. What is not: anything from another
repository, which stays with its author under its own licence; and the Capabilities of kind `tool`, which are
programs — a program travels as an archive, and the index does not write archives yet.

The build refuses an index a client would refuse, by the client's own rules: the name, the description's length, the
type, the URL and the shape of the digest, and the total size a client is willing to read.

## 2. Reading another publisher's index

`tools/import_wellknown.py` is the same contract as the git importer, with a URL in place of a commit:

```bash
python tools/import_wellknown.py https://example.com            # look
python tools/import_wellknown.py https://example.com --propose  # write the proposal
```

It probes the two paths a client probes, reads only `https`, refuses an index over the size a client reads, fetches
each `SKILL.md`, and **rejects any file whose bytes do not hash to the declared digest**. It then reads the same risk
signals the git importer reads, and writes what it found to `sources/wellknown.json` as a proposal.

A proposal is not a source. Nothing is adopted until a person has read the licence and the signals and merged the
entry into `sources/approved.json`, as with every other source.

## 3. Signatures

A manifest proves that what was downloaded is what was recorded. It says nothing about who recorded it.
`tools/signatures.py` checks, in this order:

1. the certificate chain, up to the publisher's root kept in [`sources/keys/`](../sources/keys/README.md);
2. the DSSE envelope, pre-authentication encoding included, under the leaf's key;
3. every file taken from the source against the statement the publisher signed.

A signature that does not hold is a rejection, not a warning, and a file the statement does not name is reported as
unsigned rather than vouched for. NVIDIA is the first publisher read this way, and the check earned its keep at once:

| What was found | How many | What was done |
|---|---|---|
| Signature verified against the published root | 543 | Adopted, with the publisher's own card as evidence |
| Signed by an internal root NVIDIA does not publish | 6 | Left out: the signature cannot be checked here |
| `SKILL.md` in the repository is not the file its own signature covers | 3 | Left out |

## 4. Agent Plugins

`python tools/catalog.py plugin <domain>` writes an Agent Plugin 1.1.0: `plugin.json` with the closed set of portable
fields, `skills/<name>/SKILL.md`, an `mcp.json` that points at this catalogue's own MCP server, the licence and a
README. Codex, ChatGPT, Cursor, GitHub Copilot, Kiro and VS Code read that layout.

A plugin carries only what was written here, without the catalogue's own declaration files. Everything it does not
carry is still reachable through the MCP server it declares, which is the point of shipping both in one directory.

The `mcp.json` holds the absolute path of the catalogue on the machine that wrote it: on another one, write the plugin again there, or leave the connection out with `--no-mcp`. A domain with nothing of our own that is a `SKILL.md`, such as `data` or `trades`, cannot travel, and the command says why.

Plugins are written on demand, into `dist/plugins/` by default, and are not committed: a plugin is a copy, and a copy
in the repository would be one more thing to keep in step with the Capability it came from.

## What federation does not change

Reading another publisher means trusting a server rather than a commit, which is weaker, and it brings third-party
text in faster than anyone can read it. The two rules that held before hold here: nothing is adopted without a licence
that allows redistribution, and nothing becomes `confirmed` without a person merging it.
