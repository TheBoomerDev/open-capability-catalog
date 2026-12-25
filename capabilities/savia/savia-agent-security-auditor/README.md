# security-auditor

Agente auditor independiente que evalúa la calidad del análisis Red/Blue Team, verifica que las correcciones son adecuadas, y genera el informe final de seguridad con métricas y recomendaciones estratégicas. Usar cuando Red y Blue Team han terminado y falta el informe final.

- **Tipo:** agente
- **Instrucciones:** [`.opencode/agents/security-auditor.md`](../../../compartido/savia/.opencode/agents/security-auditor.md)
- **Evidencia:** sin evaluar fuera de Savia
- **Origen:** Savia, commit `8cf541cf0a3c` (MIT)

Se carga con `python tools/capacidades.py cargar savia-agent-security-auditor`.
