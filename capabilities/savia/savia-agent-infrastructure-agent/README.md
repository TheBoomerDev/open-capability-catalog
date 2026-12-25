# infrastructure-agent

Agente de gestión de infraestructura cloud. Recibe solicitudes del architect, detecta infraestructura existente, crea recursos al MENOR COSTE posible, y propone escalados que REQUIEREN aprobación humana. Soporta Azure, AWS, GCP, Terraform y otras herramientas IaC. Usar cuando el architect pide recursos de infraestructura.

- **Tipo:** agente
- **Instrucciones:** [`.opencode/agents/infrastructure-agent.md`](../../../compartido/savia/.opencode/agents/infrastructure-agent.md)
- **Evidencia:** sin evaluar fuera de Savia
- **Origen:** Savia, commit `8cf541cf0a3c` (MIT)

Se carga con `python tools/capacidades.py cargar savia-agent-infrastructure-agent`.
