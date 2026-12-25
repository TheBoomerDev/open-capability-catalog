# security-auto-remediation

Flujo de auto-remediacion post-pipeline: aplica fixes validados por el auditor, ejecuta tests y crea PR Draft en rama agent/security-fix-*. Invocado por security-pipeline Fase 4 (SPEC-029). No invocar directamente.

- **Tipo:** comando
- **Instrucciones:** [`.claude/commands/security-auto-remediation.md`](../../../compartido/savia/.claude/commands/security-auto-remediation.md)
- **Evidencia:** sin evaluar fuera de Savia
- **Origen:** Savia, commit `8cf541cf0a3c` (MIT)

Se carga con `python tools/capacidades.py cargar savia-command-security-auto-remediation`.
