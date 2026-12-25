---
name: recuperar-servicio
description: "Diseña copias, restauración y continuidad con objetivos medibles, y demuestra que funcionan restaurando de verdad. Úsala con bases de datos, Kubernetes, nube, almacenamiento o tras un incidente (backup, disaster recovery, RPO, RTO, restore, business continuity)."
---

# Preparar y probar la recuperación de un servicio

Una copia que no se ha restaurado es una esperanza.

## Objetivos

- **RPO:** cuántos datos puedes perder.
- **RTO:** cuánto puedes estar parado, desde el fallo hasta que **sirve**, no hasta que arranca.

Los decide el negocio, con el coste delante.

## Contra qué te proteges

| Fallo | Lo cubre | No lo cubre |
|---|---|---|
| Cae una máquina o zona | Redundancia | — |
| Alguien borra o corrompe | Copia con historial | **La réplica: copia el error al instante** |
| Secuestro de datos | Copia inmutable y separada | Copia accesible con las mismas claves |
| Cae la región o la cuenta | Copia en otra región y cuenta | Copias en la misma cuenta |
| Se pierde la clave | Custodia aparte | Cualquier copia cifrada con ella |

## Inventario

Datos, configuración, secretos y claves, certificados, DNS, identidades, imágenes, infraestructura como código y **el orden de arranque**. Lo olvidado suele ser la clave o el DNS.

## Detalles que sorprenden

- Restaurar a un instante suele crear una instancia **nueva**: red, permisos y parámetros pueden ser los de fábrica.
- En S3 con versiones, borrar deja una marca y las anteriores siguen; eliminar una versión sí es definitivo.
- Borrar el servidor puede borrar también sus copias automáticas.
- Una instantánea de volumen puede no ser coherente para la base de datos.
- Restaurar los objetos de Kubernetes no restaura los datos.

## Ensayo

1. Define antes el criterio de éxito.
2. Restaura en un entorno **aislado**, sin correos, pagos ni avisos reales.
3. Hazlo con la guía escrita y alguien que no la escribió.
4. Comprueba con preguntas de negocio: último pedido, totales, permisos, un recorrido completo.
5. Mide RPO y RTO reales.
6. Prueba también que falle: sin clave, con copia dañada.
7. Limpia, corrige la guía y pon fecha al siguiente.

## En un incidente real

Conserva lo que queda antes de tocar. No restaures encima del original. Decide el punto con la persona responsable. Comunica cada cierto tiempo aunque no haya novedad.
