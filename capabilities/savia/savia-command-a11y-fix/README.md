# a11y-fix

Correcciones automáticas de accesibilidad con verificación y preview. Genera código de fix para issues detectados por /a11y-audit. Preview antes de aplicar. Verifica que no introduce nuevos problemas. Covers: alt text, ARIA attributes, focus traps, skip links, color contrast.

- **Tipo:** comando
- **Instrucciones:** [`.claude/commands/a11y-fix.md`](../../../compartido/savia/.claude/commands/a11y-fix.md)
- **Evidencia:** sin evaluar fuera de Savia
- **Origen:** Savia, commit `8cf541cf0a3c` (MIT)

Se carga con `python tools/capacidades.py cargar savia-command-a11y-fix`.
