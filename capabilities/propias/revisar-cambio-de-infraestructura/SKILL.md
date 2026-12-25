---
name: revisar-cambio-de-infraestructura
description: "Lee un plan de Terraform, OpenTofu, Bicep, CloudFormation o Ansible y dice qué se destruye, qué se expone y qué no se sabe antes de aplicarlo. Úsala en PR de infraestructura, importaciones, refactorizaciones de módulos o deriva (IaC, terraform plan, drift, state, import, moved)."
---

# Revisar un cambio de infraestructura

El código dice la intención; **el plan dice lo que ocurrirá**. Revisa el plan guardado y aplica ese mismo.

## Busca, por orden

1. **Destrucción.** `delete` y también las **sustituciones**: `["delete","create"]` y `["create","delete"]`. Bases de datos, discos, claves, IP y DNS.
2. **Exposición.** Abierto a cualquiera, almacenamiento público, permisos con comodín, cifrado desactivado.
3. **Lo desconocido.** `after_unknown` significa que no se sabe. No lo leas como «no».
4. **Corte.** ¿Reinicia? ¿Cambia algo que otros usan?
5. **Coste.** Tamaño, réplicas, tráfico. Una alarma de presupuesto avisa; no detiene el gasto.
6. **Lo que no esperabas.** Un plan con más cambios que el código indica deriva, otra versión u otro entorno.

## Comprueba el contexto

Cuenta, región y espacio de trabajo correctos. Versiones fijadas en el archivo de bloqueo. Plan reciente. Estado remoto con bloqueo, versiones y acceso limitado.

**El estado y el plan pueden contener secretos en claro**, aunque la pantalla diga `sensitive`. No los pegues en una PR.

Códigos de salida de `plan -detailed-exitcode`: 0 sin cambios, 1 error, 2 hay cambios.

## Adoptar y reorganizar

- **Importar:** un recurso real, una sola dirección. Tras importar, el plan debe quedar sin cambios o con diferencias explicadas.
- **Mover:** bloques `moved` para renombrar sin destruir. No los borres mientras alguien venga de una versión antigua.
- **Deriva:** averigua quién cambió y por qué antes de pisarlo. Pudo ser el arreglo de un incidente.

En Ansible, el modo de comprobación tiene límites: algunas tareas se ejecutan igualmente.

## Veredicto

**Adelante · Adelante con condiciones · Para.** Cada riesgo con recurso, efecto, si se puede volver atrás y qué copia existe. Los datos sin copia comprobada son «Para».

Aplica primero en un entorno parecido. En producción, una persona aprueba, y se vigila después con la vuelta atrás preparada.
