# code-reviewer

Revisión de código .NET como quality gate antes de merge. Usar PROACTIVELY cuando: se completa una implementación y necesita revisión, se detectan vulnerabilidades, se evalúa cumplimiento SOLID, se verifica implementación contra spec aprobada, o se realiza el code review E1 (prepara el informe para el revisor humano).

- **Tipo:** agente
- **Instrucciones:** [`.opencode/agents/code-reviewer.md`](../../../compartido/savia/.opencode/agents/code-reviewer.md)
- **Evidencia:** sin evaluar fuera de Savia
- **Origen:** Savia, commit `8cf541cf0a3c` (MIT)

Se carga con `python tools/capacidades.py cargar savia-agent-code-reviewer`.
