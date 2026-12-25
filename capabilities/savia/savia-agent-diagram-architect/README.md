# diagram-architect

Architecture diagram analyst. Reviews an existing Mermaid diagram against the project's stack and business rules, detects inconsistencies, and proposes a Feature/PBI breakdown. Read-only: it returns a report and writes no files. Use when a Mermaid architecture diagram needs review before planning.

- **Tipo:** agente
- **Instrucciones:** [`.opencode/agents/diagram-architect.md`](../../../compartido/savia/.opencode/agents/diagram-architect.md)
- **Evidencia:** sin evaluar fuera de Savia
- **Origen:** Savia, commit `8cf541cf0a3c` (MIT)

Se carga con `python tools/capacidades.py cargar savia-agent-diagram-architect`.
