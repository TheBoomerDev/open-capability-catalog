# parallel-dispatch

Usar cuando se necesitan subagentes en paralelo con admission-handle — lanza N tareas en background y recoge resultados después, sin bloquear el turno padre. Triggers: lanza subagentes en paralelo, paraleliza esto, admission-handle, recoge resultados.

- **Tipo:** skill
- **Instrucciones:** [`.claude/skills/parallel-dispatch/SKILL.md`](../../../compartido/savia/.claude/skills/parallel-dispatch/SKILL.md)
- **Evidencia:** sin evaluar fuera de Savia
- **Origen:** Savia, commit `8cf541cf0a3c` (MIT)

Se carga con `python tools/capacidades.py cargar savia-skill-parallel-dispatch`.
