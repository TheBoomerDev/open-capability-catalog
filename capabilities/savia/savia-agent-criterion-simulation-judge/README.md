# criterion-simulation-judge

Criterion Simulation Layer judge — SPEC-194. Executes 4 meta-questions (frame challenge, historical priors, operator state, alternative reframing) to detect when a task's framing may be wrong. NOT real judgment; explicit heuristic-pause simulation. Output: verdict FRAME_OK|FRAME_DOUBT|FRAME_REJECT + banner_text + confidence. NEVER blocks execution; challenges the frame visibly.

- **Tipo:** agente
- **Instrucciones:** [`.opencode/agents/criterion-simulation-judge.md`](../../../compartido/savia/.opencode/agents/criterion-simulation-judge.md)
- **Evidencia:** sin evaluar fuera de Savia
- **Origen:** Savia, commit `8cf541cf0a3c` (MIT)

Se carga con `python tools/capacidades.py cargar savia-agent-criterion-simulation-judge`.
