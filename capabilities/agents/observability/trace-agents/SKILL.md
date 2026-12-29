---
name: trace-agents
description: "Instruments agents and LLM applications to follow each run from request to result: calls, tools, handoffs, cost, quality and causes of failure. Use it to debug an agent, control its spend or watch it in production (agent observability, LLM tracing, OpenTelemetry GenAI, Langfuse, Phoenix, telemetry, traceability)."
---

# Trace, measure and explain what an agent did

The final answer hides where it went wrong. The trace shows it if it has structure.

## Structure

```
run (task, version of the agent, result)
└─ turn (agent, role)
   ├─ model call (model, tokens, cache, time, stop reason)
   ├─ tool (name, result, error, permission)
   ├─ retrieval (query, documents, scores)
   └─ handoff (to whom, what was passed)
```

- A **single identifier** from the person's request to the last effect, across queues and subagents.
- **Versions** of prompt, model, tools, skills and policy: without them two runs cannot be compared.
- Decisions of the permission gate and interventions by people, as events.

## Names

Follow the OpenTelemetry conventions for generative AI in the version you install, and write that version down: they still change. Turn on the framework's instrumentation, then fill the gaps by hand. Check that nested agents hang from the correct parent.

## What has to be redone

If each run records which data it read and wrote, with their version, correcting a table answers at once which reports depend on it and which do not. Record identifiers and digests, not rows. OpenLineage has the vocabulary.

## Content is sensitive

By default, record sizes, identifiers and digests. If you need the text: sampled, redacted **before it leaves the process**, with limited access and expiry. Prompts, documents and tool outputs usually carry personal data and keys. Never record private reasoning as if it were an explanation: it is not proof of the cause.

## What the record proves

That something was done, not that it was right: a run that edited files and ran no test does not carry the same state as one that did. A gap is shown as a gap. What happened in it is not deduced, and “no events” is not “nothing happened”.

## Look at

| Question | Measure |
|---|---|
| Does it finish the work? | Tasks verified, not calls without error |
| What does it cost? | Cost per **finished task**, with retries and subagents |
| Where does the time go? | By model, tool and waiting for a person |
| Is it stuck? | Turns, repeated actions, denials |
| Is it getting worse? | Quality on a sample, by version and by week |

Alert on what the user suffers and on runaway spend. A hard cap goes in the harness; the alert arrives late.

## From the symptom to the cause

1. Take a failed run and a similar good one.
2. Go down the tree to the **first** step whose output departs from what was intended.
3. Was the needed data there? → context. Was it there and ignored? → instruction or model. Did the tool return an error nobody looked at? → harness.
4. Reproduce it with the same input. Group similar failures and count them.
5. Each understood failure becomes a **case in the evaluation set**. That closes the circle.

## Check the telemetry

Break a tool, a subagent and the connection to the backend on purpose. The first two must show; the third must not stop the agent.
