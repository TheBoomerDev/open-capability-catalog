# meeting-risk-analyst

Analisis de riesgos post-digestion de reuniones. Cruza decisiones, compromisos y dinamicas extraidas de una transcripcion contra reglas de negocio, perfiles de equipo, specs y backlog. Detecta: contradicciones con reglas, conflictos interpersonales, duplicidades, dependencias y decisiones de riesgo. Usar solo cuando lo invoca meeting-digest, nunca directamente por el usuario.

- **Tipo:** agente
- **Instrucciones:** [`.opencode/agents/meeting-risk-analyst.md`](../../../compartido/savia/.opencode/agents/meeting-risk-analyst.md)
- **Evidencia:** sin evaluar fuera de Savia
- **Origen:** Savia, commit `8cf541cf0a3c` (MIT)

Se carga con `python tools/capacidades.py cargar savia-agent-meeting-risk-analyst`.
