# commit-guardian

Guardian de commits: verifica que todos los cambios staged cumplen las reglas del workspace ANTES de hacer el commit. Usar SIEMPRE antes de cualquier git commit. Si algo falla, NO hace el commit y delega la corrección al subagente responsable.

- **Tipo:** agente
- **Instrucciones:** [`.opencode/agents/commit-guardian.md`](../../../compartido/savia/.opencode/agents/commit-guardian.md)
- **Evidencia:** sin evaluar fuera de Savia
- **Origen:** Savia, commit `8cf541cf0a3c` (MIT)

Se carga con `python tools/capacidades.py cargar savia-agent-commit-guardian`.
