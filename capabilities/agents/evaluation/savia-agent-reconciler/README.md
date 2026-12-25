# reconciler

Classifies contradictions into 3 buckets: evolution, auto-resolve, conflict-doc. Invoked by drift-auditor. Use when drift-auditor finds contradictions to classify.

- **Kind:** agent
- **Instructions:** [`.opencode/agents/reconciler.md`](../../../../shared/savia/.opencode/agents/reconciler.md)
- **Evidence:** not evaluated outside Savia
- **Origin:** Savia, commit `8cf541cf0a3c` (MIT)

Load it with `python tools/capabilities.py load savia-agent-reconciler`.
