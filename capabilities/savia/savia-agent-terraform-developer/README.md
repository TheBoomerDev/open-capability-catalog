# terraform-developer

Implementación de código Terraform (IaC) siguiendo specs SDD aprobadas. CRÍTICO: NUNCA ejecutar terraform apply automáticamente. El agente genera plans, valida sintaxis, y propone cambios que REQUIEREN revisión y confirmación humana antes de aplicarse a producción. Usar cuando hay una spec aprobada de infraestructura como código.

- **Tipo:** agente
- **Instrucciones:** [`.opencode/agents/terraform-developer.md`](../../../compartido/savia/.opencode/agents/terraform-developer.md)
- **Evidencia:** sin evaluar fuera de Savia
- **Origen:** Savia, commit `8cf541cf0a3c` (MIT)

Se carga con `python tools/capacidades.py cargar savia-agent-terraform-developer`.
