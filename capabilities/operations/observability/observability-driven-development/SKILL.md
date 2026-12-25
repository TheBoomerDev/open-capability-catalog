---
name: observability-driven-development
description: "Uses traces, metrics and logs as part of development: define what must be seen, instrument, watch a real run and correct with before-and-after evidence. Use it for observability- or outcome-driven development, and for failures tests do not see (ODD, OpenTelemetry, traces)."
---

# Observability-driven development

ODD is used in two senses that complement each other: development driven by **observability**, which looks at what the system does, and by **outcomes**, which looks at whether it helped. Here they go together.

## Before programming

1. **Outcome:** what changes for the user and which data will show it.
2. **Questions:** what will I want to know when it fails? Who suffered it, where was it slow, what did it decide?
3. **Signals** that answer them. If no decision depends on a signal, do not add it.

## Instrument

- One trace per request, end to end, with context also propagated through queues.
- Attributes you will want to filter by: version, client type, size, result.
- OpenTelemetry standard names before your own.
- No personal data, keys or full content.
- In agents: model, tokens, cost, tool, retries and stop reason.

## Observe

1. Write a **repeatable scenario**: one command, fixed data and initial state.
2. Record version and time. Warm up and discard the first runs.
3. Run and **predict before looking**. What surprises you is the valuable part.
4. Look for repeated queries, serial waits, swallowed errors, hidden retries and work nobody asked for.

## Correct and compare

Change one thing. Repeat the **same** scenario. Compare with several samples and percentiles. Keep the before and after traces as evidence. If it does not improve, undo it.

Turn each finding into a check: a query limit, a maximum time or an expected trace in the tests.

## In production

Release to a few users, watch the planned signal and decide: expand, correct or withdraw. A feature without its agreed signal is not finished. And if weeks later nobody got the outcome, remove it.
