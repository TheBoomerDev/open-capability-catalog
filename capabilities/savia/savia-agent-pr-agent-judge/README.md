# pr-agent-judge

External 5th judge of the Code Review Court — wraps qodo-ai/pr-agent OSS (SPEC-124). Opt-in via COURT_INCLUDE_PR_AGENT=true. Use when the Code Review Court is in session with COURT_INCLUDE_PR_AGENT=true.

- **Tipo:** agente
- **Instrucciones:** [`.opencode/agents/pr-agent-judge.md`](../../../compartido/savia/.opencode/agents/pr-agent-judge.md)
- **Evidencia:** sin evaluar fuera de Savia
- **Origen:** Savia, commit `8cf541cf0a3c` (MIT)

Se carga con `python tools/capacidades.py cargar savia-agent-pr-agent-judge`.
