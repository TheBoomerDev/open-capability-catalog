---
layer: peripheral
name: research-lab
description: "Usar cuando se investiga, experimenta o audita epistemicamente. Triggers: 'investiga', 'experimento', 'hipotesis', 'preregistro', 'labs', 'divergencia', 'certificado de ignorancia', 'corpus de desconocidos', 'auditoria de reclutamiento', 'federacion epistemica', 'diversidad de calidad', 'desconocidos desconocidos', 'punto ciego', 'preregistrar'."
metadata:
  # --- metadata.savia.* (SE-333) ---
  savia.category: research
  savia.maturity: beta
  savia.context: project
  savia.priority: medium
  savia.tags: "labs, investigacion, epistemologia, experimentos, preregistro, divergencia"
---

# Laboratorio — Investigacion Epistemica

Cupula de investigacion sobre desconocidos desconocidos.

## Disciplina

1. **Preregistro obligatorio**: toda hipotesis se registra ANTES de ejecutar
2. **Resultados negativos de primera clase**: confirmacion, refutacion e inconcluso
3. **Reproducibilidad**: version de modelo, revision vault, semilla, hash corpus
4. **Validacion humana**: descubrimiento maquina, validacion humano
5. **Presupuesto por ciclo**: tokens y horas declarados antes de empezar
6. **Intuición junto a su traducción**: guardar el enunciado
   original de la persona al lado de la hipótesis formalizada. Si la persona
   corrige el sentido, eso no valida la conclusión técnica.
7. **Afirmación con fuente y alcance**: cada afirmación lleva su
   fuente y dice si es conjetura, comprobación local, reproducción o réplica.
   Ninguna de las cuatro implica las demás.
8. **Negativos y retractaciones en el traspaso**: cada traspaso
   dice qué no funcionó, en qué condiciones y qué se retractó. Las conclusiones
   que dependían de una premisa retractada se marcan para revisión y la
   historia no se reescribe.

Las prácticas 6 a 8 no requieren código.

## Comandos

- `/labs preregister` — preregistrar hipotesis
- `/labs hypotheses` — listar hipotesis activas
- `/labs results` — consultar resultados
- `/labs notebook` — leer cuaderno de laboratorio
- `/labs protocol <line>` — ver protocolo de una linea
- `/labs health` — estado del laboratorio

## Lineas de investigacion

Cada laboratorio define las suyas. Ejemplos:

| Linea | Hipotesis |
|---|---|
| L1 | Divergencia grafo-modelo predice error mejor que confianza declarada |
| L2 | Certificados estructurados de ignorancia producen mas resoluciones |
| L3 | Preguntas cross-dominio producen mayor confabulacion |
| L4 | Brecha entre capacidad aislada y despliegue bajo carga |
| L5 | Divergencia entre instancias federadas localiza infradeterminacion |
| L6 | Busqueda por diversidad descubre clases de fallo no aleatorias |

## Vault

- Cúpula: `research` (SaviaVaults)
- **IMPORTANTE**: la cúpula de investigación ES la persistencia
  viva e inmediata, NO un destino de copia ni un backup. Todo artefacto de
  trabajo (preregistro, hipótesis, protocolo, experimento, resultado, notebook)
  se escribe DIRECTAMENTE en la cúpula en el momento del trabajo.
- **Acceso SIEMPRE por MCP, nunca por filesystem**: usar las herramientas
  `savia-vaults_*` (`vault_write`, `vault_read`, `vault_search`, `vault_list`,
  `vault_graph`) para leer y escribir la cúpula. El directorio
  `vaults/research/` es la implementación interna del servidor; otros Savias
  consumen la cúpula vía MCP y este workspace ES el servidor que las sirve.
  Escribir por `Read`/`Edit`/`Write`/`cp` sobre el directorio rompe el contrato
  (no indexa, no commitea con content-hash, no propaga).
- `labs/` raíz es symlink a la cúpula SOLO como comodidad de los scripts bash
  del bucle (PURE_BASH no habla MCP); el consumo de conocimiento es por MCP.
- Schema: `projects/savia-vaults/schema/entities/`
- Tipos: hypothesis, experiment, result, protocol
