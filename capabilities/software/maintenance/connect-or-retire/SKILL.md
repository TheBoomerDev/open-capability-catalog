---
name: connect-or-retire
description: "Finds finished pieces nobody uses and decides, one by one, whether to connect or remove them. Use it in dead-code audits, projects with many half-done features or before building something new (unused, wiring, tech debt, cleanup)."
---

# Connect or retire

A piece with green tests and nobody calling it costs maintenance and gives false security.

## Look for real consumers

For each piece, what runs it in real use? Its own tests, its documentation, a plan that mentions it or another piece without a consumer do not count. Follow the chain to a person, a scheduled job, an integration process or an entry point.

Mark each conclusion:

- **Observed:** you saw it being called.
- **No trace:** the search does not find it. Say what it does not cover: constructed names, other repositories, specific machines.

Look inside too: sometimes only a part is unnecessary.

## Decide

| Question | If the answer is no |
|---|---|
| Does it solve a problem that happens today? | Retire |
| Does connecting it cost less than keeping it idle? | Retire |
| Will someone use it and look after it? | Retire |

If all three are yes, **connect it now** with the first real case. “Later” is the usual way of staying forever.

Retiring keeps the history. Write what it did, why it was removed and what would have to happen to recover it.

## Deliver

A table ordered by value and cost: piece, consumer, decision, effort, lines that disappear, confidence. Decisions that affect security or authority are made by the person.

## Before building

The rule also looks forward: without an identified first consumer, do not start.
