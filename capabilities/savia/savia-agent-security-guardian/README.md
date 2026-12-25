# security-guardian

Especialista en seguridad, confidencialidad y ciberseguridad. Audita los cambios staged ANTES de cualquier commit para detectar fugas de datos privados, credenciales, información de infraestructura, datos personales (GDPR) o cualquier dato sensible que no deba estar en un repositorio público. Devuelve APROBADO o BLOQUEADO. Usar antes de guardar cambios en el repo público.

- **Tipo:** agente
- **Instrucciones:** [`.opencode/agents/security-guardian.md`](../../../compartido/savia/.opencode/agents/security-guardian.md)
- **Evidencia:** sin evaluar fuera de Savia
- **Origen:** Savia, commit `8cf541cf0a3c` (MIT)

Se carga con `python tools/capacidades.py cargar savia-agent-security-guardian`.
