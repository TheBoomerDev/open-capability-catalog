# hallucination-fast-judge

Recommendation Tribunal judge — verifies that entities cited in a draft (files, functions, flags, libs, paths, commands) actually exist via tool calls. Use when recommendation-tribunal-orchestrator reviews a draft recommendation.

- **Kind:** agent
- **Instructions:** [`.opencode/agents/hallucination-fast-judge.md`](../../../../shared/savia/.opencode/agents/hallucination-fast-judge.md)
- **Evidence:** not evaluated outside Savia
- **Origin:** Savia (MIT). Its text lives in this catalogue

Load it with `python tools/capabilities.py load savia-agent-hallucination-fast-judge`.
