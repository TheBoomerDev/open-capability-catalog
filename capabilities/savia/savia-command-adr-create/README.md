# adr-create

Crea un Architecture Decision Record (ADR) para documentar una decisión arquitectónica importante. Delega al agente architect para analizar el contexto y producir el ADR. Se guarda en projects/{proyecto}/adrs/ con numeración secuencial.

- **Tipo:** comando
- **Instrucciones:** [`.claude/commands/adr-create.md`](../../../compartido/savia/.claude/commands/adr-create.md)
- **Evidencia:** sin evaluar fuera de Savia
- **Origen:** Savia, commit `8cf541cf0a3c` (MIT)

Se carga con `python tools/capacidades.py cargar savia-command-adr-create`.
