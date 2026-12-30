# SaviaVaults — Dominio

## Por que existe esta skill

Las cupulas de contexto (SaviaVaults) son el sistema de gestion de conocimiento persistente de Savia. Sin una skill operativa que guie a los agentes en la interaccion con vaults, cada agente implementaria su propio protocolo de busqueda e indexacion, generando drift entre sesiones y duplicacion de conocimiento. Esta skill centraliza el uso del CLI `vaults` y las MCP tools para operaciones rutinarias, delegando las decisiones estrategicas al agente `context-dome-manager`.

## Conceptos de dominio

- **Cupula de contexto (Dome)**: repositorio git-backed que almacena notas markdown con frontmatter y busqueda BM25
- **Protocolo dual**: MCP por stdio para agentes y A2A por HTTP para otros programas

## Reglas de negocio que implementa

- NO borrar dome sin backup previo
- NO exponer domes sensibles sin autenticacion
- NO modificar `.savia-vault/` a mano; usar `vaults` CLI
- NO indexar `.git` o `node_modules`

## Relacion con otras skills

- **Upstream**: context-dome (generacion de CONTEXT_DOME.md), knowledge-graph (grafo de entidades)
- **Downstream**: ubiquitous-language (glosarios indexables en domes)
- **Paralelo**: savia-memory (memoria de sesion, distinta de cupulas de documentacion)

## Decisiones clave

- Degradacion sin caida: una cupula que no responde se omite y se dice, y las demas se devuelven
- Delegacion de diseno estrategico al agente `context-dome-manager` (heavy, L2)
