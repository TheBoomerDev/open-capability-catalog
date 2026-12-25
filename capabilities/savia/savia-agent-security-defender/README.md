# security-defender

Agente Blue Team que propone correcciones para las vulnerabilidades encontradas por el attacker. Genera patches, configuraciones seguras y recomendaciones de hardening siguiendo mejores prácticas (OWASP, NIST, CIS Benchmarks). Usar cuando security-attacker entrega vulnerabilidades que corregir.

- **Tipo:** agente
- **Instrucciones:** [`.opencode/agents/security-defender.md`](../../../compartido/savia/.opencode/agents/security-defender.md)
- **Evidencia:** sin evaluar fuera de Savia
- **Origen:** Savia, commit `8cf541cf0a3c` (MIT)

Se carga con `python tools/capacidades.py cargar savia-agent-security-defender`.
