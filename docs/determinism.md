# The deterministic route of a method

Part of [burning tokens is the last resort](../README.md#burning-tokens-is-the-last-resort). The other part is the
`tool` kind: Capabilities that are themselves a program, described in [`docs/format.md`](format.md#tools-). This page
is about the field a *method* uses to name the tool that resolves its mechanical part — one in this catalogue, or one
that lives on the machine.

A model that counts rows, adds amounts, resolves an equation or looks up a tariff is doing by inference what a
program does by construction. It costs more, it cannot be repeated, and nobody can check it afterwards. So a
Capability may declare the deterministic route for its purpose: which tool resolves the mechanical part, and what is
left for judgement.

This is a preference, not a requirement. Most trades in this catalogue have method where no tool exists, and a route
nobody has written down does not make the method worse.

## The field

`determinism` is optional in `capability.json` ([schema](../schemas/capability.schema.json)):

```json
"determinism": {
  "tools": [
    {"name": "git bisect",
     "run": "git bisect start <bad> <good> && git bisect run <test command>",
     "does": "finds the commit that broke it, by halving",
     "instead_of": "reading the history and reasoning about which change is to blame",
     "checks": "it ends naming one commit"}
  ],
  "model_for": "the hypothesis of why that change breaks it, and what else it breaks"
}
```

- `run` is the command as it is typed, with `<placeholders>` the host fills in.
- `instead_of` names the work in tokens it saves. Without that, the tool is decoration.
- `checks` says how to tell from the output that it worked, so the host does not read the result into the context to
  find out.
- `model_for` is what genuinely needs judgement once the tools have run. A Capability whose whole purpose is
  judgement declares `none` instead, with the reason: `detect-missing-criterion`, `draft-reasoned-decision` and
  `ask-for-a-decision` do.

## What the catalogue does with it

| Where | What |
|---|---|
| `load` and `load --brief` | The route is printed before the method, not as a footnote |
| `search` | The result is marked `[route]`; a Capability that is itself a program is marked `(tool)` |
| `profession` | A small preference in the score (`TOOLED`), enough to order two Capabilities that serve the same job |
| `evolve` | Between candidates within `CLOSE` of each other, the one with a route wins |
| `status` | How many Capabilities declare one |

## What it does not do

The catalogue describes the route; it does not run it. The client keeps to the standard library, has no network and
produces no effects, so a declared command is a description the host decides to execute under its own permissions and
its own guardrails. A declaration grants nothing: `run` is read as text, never as authorisation.

Where the catalogue already carries the tool, the route names it, so the host has one less thing to install:
`map-code` points at `repo-overview` and `code-outline`, `review-security` at `scan-secrets`,
`finish-with-evidence` at `summarise-test-results`, `keep-accounts` at `query-table`.

Two consequences worth stating. A tool named here may not exist on the machine, and the host checks before trusting
the route. And a command that comes from an external source is third-party text like the rest of its method: read it
before running it.
