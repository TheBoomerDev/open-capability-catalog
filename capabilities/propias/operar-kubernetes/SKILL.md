---
name: operar-kubernetes
description: "Revisa cargas, red, almacenamiento y actualizaciones de un clúster en EKS, AKS, GKE o propio, evitando supuestos habituales. Úsala al desplegar, actualizar, aislar o depurar en Kubernetes (Kubernetes, upgrade, NetworkPolicy, probes, PVC, EKS, AKS, GKE)."
---

# Operar Kubernetes

## Cargas

- **Startup** da tiempo a arrancar; **readiness** decide si recibe tráfico; **liveness** reinicia. Una prueba de vida que depende de la base de datos convierte una lentitud en una caída general.
- Peticiones de memoria y CPU medidas. Sin límite de memoria, un proceso tumba a sus vecinos.
- Apagado ordenado: deja de recibir, termina y sale.
- El presupuesto de interrupciones protege de mantenimientos **voluntarios**; no de fallos ni del propio despliegue.
- Varias réplicas en nodos y zonas distintas.

## Red

Una política de red **no hace nada si el complemento no la aplica**: pruébala. Las reglas se suman. Selector de espacio y de pod en el mismo elemento es «y»; en elementos separados es «o». Al aislar la salida, permite DNS. Comprueba con un pod que **debería** ser rechazado.

## Almacenamiento

- `ReadWriteOnce` es un **nodo**, no un pod.
- Mira la política de recuperación antes de borrar un volumen: puede llevarse el disco.
- Enlace tardío para respetar zonas.
- Una instantánea no es una copia de seguridad independiente.

## Actualizar

1. Versión soportada y ruta. El plano de control sube **una versión menor cada vez**.
2. API retiradas en manifiestos, complementos y operadores.
3. Compatibilidad de red, DNS, almacenamiento, entrada y mallas. En EKS los complementos no se actualizan solos.
4. Copia restaurada y vuelta atrás: bajar el plano de control no suele ser posible.
5. Entorno previo, plano de control, complementos, nodos por tandas.
6. Vigila errores, pods pendientes y expulsiones antes de cada tanda.

## Depurar

`kubectl get events`, `describe`, registros del contenedor **anterior**, uso real y cambios recientes. *Pending*: recursos, afinidad, volumen o cuota. *CrashLoop*: registros previos y código de salida. *ImagePull*: nombre, permiso o red.

## Seguridad

Sin privilegios, sin raíz, sistema de archivos de solo lectura, cuenta de servicio propia, permisos mínimos y secretos cifrados.

Consulta matriz de versiones y fechas del proveedor el mismo día: cambian.
