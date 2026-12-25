# social-networks

Coordinador agnóstico de redes sociales (SE-385). Selecciona proveedor, comprueba credenciales y permisos (capability negotiation), delega en skills de proveedor, distingue operaciones read-only de write, invoca gates de publicación externa y genera receipts. Jamás publica sin aprobación humana explícita con approval hash. Ref: docs/specs/SE-385-linkedin-integration.spec.md Usar cuando se lee o publica en una red social.

- **Tipo:** agente
- **Instrucciones:** [`.opencode/agents/social-networks.md`](../../../compartido/savia/.opencode/agents/social-networks.md)
- **Evidencia:** sin evaluar fuera de Savia
- **Origen:** Savia, commit `8cf541cf0a3c` (MIT)

Se carga con `python tools/capacidades.py cargar savia-agent-social-networks`.
