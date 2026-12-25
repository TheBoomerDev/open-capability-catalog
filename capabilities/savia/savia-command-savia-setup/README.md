# savia-setup

Onboarding interactivo del usuario. Pregunta el stack (frontend × proveedor × capacidades × budget × auth) y persiste en ~/.savia/preferences.yaml. Re-ejecutable idempotentemente cuando el stack cambia.

- **Tipo:** comando
- **Instrucciones:** [`.claude/commands/savia-setup.md`](../../../compartido/savia/.claude/commands/savia-setup.md)
- **Evidencia:** sin evaluar fuera de Savia
- **Origen:** Savia, commit `8cf541cf0a3c` (MIT)

Se carga con `python tools/capacidades.py cargar savia-command-savia-setup`.
