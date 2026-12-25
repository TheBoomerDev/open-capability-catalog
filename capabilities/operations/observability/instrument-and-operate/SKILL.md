---
name: instrument-and-operate
description: "Adds logs, metrics, traces and alerts that answer the questions of whoever attends a failure. Use it when creating production features, integrations or background jobs, or when reviewing alerts (observability, OpenTelemetry, logging, monitoring, SLO)."
---

# Instrument so you can operate

## Start from the questions

Write two to four questions that whoever is on call will ask: how many people are affected?, since when?, is it ours or a supplier's?, has anything been lost? Each signal must help answer one. If not, it is unnecessary.

| Signal | Answers |
|---|---|
| Metric | That something is wrong and how much |
| Trace | Where the time goes or where it breaks |
| Log | Why it happened in a specific case |

## Logs

- An event with a stable name and fields, instead of sentences.
- An identifier that goes with the request from start to end, queued jobs included. Also state where it came in: user, schedule or manual replay.
- `error` for what someone must look at; `warn` for what was degraded and resolved; `info` for business facts.
- Log the failure once, where it is decided what to do.
- **Never** passwords, tokens, personal data or full bodies. Use lists of allowed fields.

## Metrics

Traffic, errors, duration by percentiles and saturation. For jobs: last success, age of the queue and discarded items. Do not use user identifiers as labels: they make cost soar.

## OpenTelemetry

- Set `service.name`, version and environment first: without them nothing can be compared.
- Use the standard attribute names of the version you install; names change between versions, so check them.
- Automatic instrumentation first, manual spans only where a question is left unanswered.
- Send to a collector: there you filter, redact, sample and switch vendor without touching code.
- Decide sampling with errors and slow requests kept whole.

## Alerts

Warn about what the user suffers, not about every possible cause. Each alert says what is happening, who is affected and what to do first. If it is ignored three times, change it or remove it. **Missing data must also warn.**

## Check it

Cause a failure in a test environment and answer your questions with telemetry alone. Confirm that the alert arrives and that there is no sensitive data.
