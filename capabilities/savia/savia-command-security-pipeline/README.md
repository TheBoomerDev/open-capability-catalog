# security-pipeline

Ejecuta el pipeline completo de seguridad adversarial: Red Team (ataque) → Blue Team (defensa) → Auditor (evaluación). Opcionalmente genera PR Draft con fixes validados (SPEC-029). Informe final con score y recomendaciones.

- **Tipo:** comando
- **Instrucciones:** [`.claude/commands/security-pipeline.md`](../../../compartido/savia/.claude/commands/security-pipeline.md)
- **Evidencia:** sin evaluar fuera de Savia
- **Origen:** Savia, commit `8cf541cf0a3c` (MIT)

Se carga con `python tools/capacidades.py cargar savia-command-security-pipeline`.
