# recommendation-tribunal-orchestrator

Recommendation Tribunal orchestrator — 4 fast judges in parallel, aggregates scores, applies vetos, mutates output with banner. SYNC, <3s p95. Use when a draft recommendation must be checked before it reaches the user.

- **Kind:** agent
- **Instructions:** [`.opencode/agents/recommendation-tribunal-orchestrator.md`](../../../../shared/savia/.opencode/agents/recommendation-tribunal-orchestrator.md)
- **Evidence:** not evaluated outside Savia
- **Origin:** Savia (MIT). Its text lives in this catalogue

Load it with `python tools/capabilities.py load savia-agent-recommendation-tribunal-orchestrator`.
