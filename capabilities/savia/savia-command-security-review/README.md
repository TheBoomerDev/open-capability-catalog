# security-review

Security review pre-implementación de una spec o feature. A diferencia de security-guardian (que audita código staged pre-commit), este comando revisa la spec y arquitectura ANTES de que se escriba código. Produce un checklist de seguridad específico para la feature.

- **Tipo:** comando
- **Instrucciones:** [`.claude/commands/security-review.md`](../../../compartido/savia/.claude/commands/security-review.md)
- **Evidencia:** sin evaluar fuera de Savia
- **Origen:** Savia, commit `8cf541cf0a3c` (MIT)

Se carga con `python tools/capacidades.py cargar savia-command-security-review`.
