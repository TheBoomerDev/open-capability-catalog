---
name: controlar-identidad-en-nube
description: "Revisa quién puede hacer qué en AWS, Azure, Google Cloud, Kubernetes y pipelines, sustituye claves duraderas por federación y comprueba la revocación. Úsala en auditorías de IAM, OIDC de CI, accesos o salidas de personal (IAM, OIDC, least privilege, workload identity, RBAC)."
---

# Controlar identidades y permisos en la nube

Confiar en una identidad y permitirle algo son dos decisiones. Revisa las dos.

## Orden de preferencia

| Quién | Usa | Evita |
|---|---|---|
| Persona | Acceso único, segundo factor y elevación temporal | Usuario local con clave |
| Servicio en la nube | Identidad gestionada o rol | Secreto en configuración |
| Pipeline | OIDC con credencial de minutos | Clave guardada en el repositorio |
| Contenedor | Identidad propia por servicio | La del nodo |

## OIDC en pipelines

Comprueba **emisor, audiencia y sujeto**. El sujeto debe fijar repositorio **y** rama o entorno. Un comodín amplio deja entrar a cualquier rama, o a otro repositorio. Un flujo que ejecuta código de una bifurcación no puede tener secretos.

## Permisos efectivos

No basta con leer una política. Combina la de identidad, la del recurso, los límites de organización, las fronteras y la sesión. Una denegación explícita gana. Una frontera **limita, no concede**. Usa el simulador del proveedor y prueba con la identidad real en un entorno de ensayo.

Busca: comodines en acción y recurso, permiso para crear roles o pasarlos, acceso público, cuentas externas, grupos con mucha gente, identidades sin uso y claves antiguas.

## Reducir

1. Mira qué se ha usado en los últimos meses.
2. Propón una política con eso. Pregunta por tareas anuales.
3. Aplica en modo observación, si existe.
4. Quita y vigila denegaciones. Ten la vuelta atrás.

## Revocar

Quitar el permiso no siempre corta: los **testigos emitidos** pueden valer hasta caducar y hay cachés de horas. Para una salida o un incidente: bloquea la identidad, cierra sesiones, rota claves, revisa lo creado por ella y **comprueba con una petición que ya no entra**. Anota cuánto tardó.

## Cuenta de emergencia

Dos, sin depender del acceso único, con claves custodiadas, alarma al usarse y prueba periódica.

Los secretos de Kubernetes van codificados, no cifrados: revisa el cifrado del almacén y quién puede leerlos.
