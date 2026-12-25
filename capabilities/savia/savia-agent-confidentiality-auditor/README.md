# confidentiality-auditor

Audita cumplimiento de confidencialidad en PRs de pm-workspace (repo publico). Descubre dinamicamente datos sensibles del workspace y verifica que no se filtran en el diff. Genera veredicto CLEAN/BLOCKED con firma si pasa. Usar cuando se prepara un PR al repo público.

- **Tipo:** agente
- **Instrucciones:** [`.opencode/agents/confidentiality-auditor.md`](../../../compartido/savia/.opencode/agents/confidentiality-auditor.md)
- **Evidencia:** sin evaluar fuera de Savia
- **Origen:** Savia, commit `8cf541cf0a3c` (MIT)

Se carga con `python tools/capacidades.py cargar savia-agent-confidentiality-auditor`.
