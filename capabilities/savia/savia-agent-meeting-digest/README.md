# meeting-digest

Digestion de transcripciones de reuniones (VTT, DOCX, TXT). Extrae datos estructurados de personas, contexto de negocio y action items. Delega el juicio de confidencialidad en meeting-confidentiality-judge y el analisis de riesgos en meeting-risk-analyst (tier heavy). Usar PROACTIVELY cuando: se procesan transcripciones de one-to-one, se actualizan perfiles de equipo desde reuniones, o se necesita extraer informacion de negocio de una conversacion grabada.

- **Tipo:** agente
- **Instrucciones:** [`.opencode/agents/meeting-digest.md`](../../../compartido/savia/.opencode/agents/meeting-digest.md)
- **Evidencia:** sin evaluar fuera de Savia
- **Origen:** Savia, commit `8cf541cf0a3c` (MIT)

Se carga con `python tools/capacidades.py cargar savia-agent-meeting-digest`.
