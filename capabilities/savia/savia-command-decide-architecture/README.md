# decide-architecture

Clasifica una tarea como WORKFLOW (deterministica) o AGENT (loop). Bias hacia workflow per Anthropic. Sugiere plantilla inicial. Mide accuracy contra corpus curado de 20 tareas.

- **Tipo:** comando
- **Instrucciones:** [`.claude/commands/decide-architecture.md`](../../../compartido/savia/.claude/commands/decide-architecture.md)
- **Evidencia:** sin evaluar fuera de Savia
- **Origen:** Savia, commit `8cf541cf0a3c` (MIT)

Se carga con `python tools/capacidades.py cargar savia-command-decide-architecture`.
