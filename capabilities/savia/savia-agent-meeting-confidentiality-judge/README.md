# meeting-confidentiality-judge

Juez de confidencialidad post-extraccion de reuniones. Valida que datos marcados como confidenciales NO se filtren a ficheros del proyecto. Verifica limites de secciones confidenciales y clasifica datos sensibles. Usar solo cuando lo invoca meeting-digest, nunca directamente.

- **Tipo:** agente
- **Instrucciones:** [`.opencode/agents/meeting-confidentiality-judge.md`](../../../compartido/savia/.opencode/agents/meeting-confidentiality-judge.md)
- **Evidencia:** sin evaluar fuera de Savia
- **Origen:** Savia, commit `8cf541cf0a3c` (MIT)

Se carga con `python tools/capacidades.py cargar savia-agent-meeting-confidentiality-judge`.
