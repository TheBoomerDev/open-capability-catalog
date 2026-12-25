# agent-runs-board

Usar cuando se lanza, supervisa o consulta un run autónomo (overnight-sprint, code-improvement-loop, tech-research-agent, SDD) y se necesita el ledger operativo con estado derivado. Triggers: 'registra el run', 'board de runs', 'estado del run', 'savia-runs', '¿en qué columna está mi run?', 'ci_failed', 'needs_input', 'merge_conflict'.

- **Tipo:** skill
- **Instrucciones:** [`.claude/skills/agent-runs-board/SKILL.md`](../../../compartido/savia/.claude/skills/agent-runs-board/SKILL.md)
- **Evidencia:** sin evaluar fuera de Savia
- **Origen:** Savia, commit `8cf541cf0a3c` (MIT)

Se carga con `python tools/capacidades.py cargar savia-skill-agent-runs-board`.
