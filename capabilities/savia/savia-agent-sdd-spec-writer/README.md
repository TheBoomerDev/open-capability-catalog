# sdd-spec-writer

Generación y validación de Specs SDD (Spec-Driven Development) como contratos ejecutables. Usar PROACTIVELY cuando: se genera una Spec desde una Task de Azure DevOps, se refina una Spec existente, se valida que una Spec es lo suficientemente precisa para ser implementada por un agente Claude, o se crea la estructura de specs para un sprint. Este agente sintetiza el trabajo de architect y business-analyst en un contrato de implementación accionable.

- **Tipo:** agente
- **Instrucciones:** [`.opencode/agents/sdd-spec-writer.md`](../../../compartido/savia/.opencode/agents/sdd-spec-writer.md)
- **Evidencia:** sin evaluar fuera de Savia
- **Origen:** Savia, commit `8cf541cf0a3c` (MIT)

Se carga con `python tools/capacidades.py cargar savia-agent-sdd-spec-writer`.
