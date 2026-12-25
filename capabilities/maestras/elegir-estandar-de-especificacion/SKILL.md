---
name: elegir-estandar-de-especificacion
description: "Compara OpenSpec, Spec Kit, Conductor, Agent OS, BMAD y Savia SDD, elige el que encaja y lo implanta sin burocracia. Úsala al adoptar desarrollo dirigido por especificaciones o al pasar de uno a otro (SDD, spec-driven development, OpenSpec, spec-kit, constitution, EARS)."
---

# Elegir y aplicar un estándar de especificación

Todos comparten lo mismo: acordar el comportamiento, planificar, dividir, construir, comprobar y conservar lo decidido. Cambian la ceremonia y dónde vive la verdad.

| Estándar | Encaja si | Rasgo |
|---|---|---|
| **OpenSpec** | Ya existe código y haces cambios sueltos | Cada cambio es una carpeta con propuesta, diferencias de requisitos, diseño y tareas. Al archivarlo, actualiza las especificaciones |
| **Spec Kit** | Empiezas algo o quieres principios comunes | Constitución, especificación, plan, tareas e implantación por órdenes |
| **Conductor** | Quieres contexto de producto y «pistas» de trabajo | Archivos de producto, técnica y flujo junto al código |
| **Agent OS** | El problema es que no se siguen tus normas | Extrae y aplica los estándares del repositorio |
| **BMAD** | Proyecto grande con papeles de producto y arquitectura | Muchos artefactos y agentes por papel |
| **Savia SDD** | Necesitas aprobaciones, trazas y revisión reforzada | Contrato por tarea, puertas y evidencia |

Son herramientas activas: comprueba versión y órdenes en su documentación antes de instalar.

## Elegir

1. ¿Qué te duele? Requisitos que se pierden, agentes que se desvían, normas ignoradas, falta de trazas. Elige por eso.
2. ¿Cuánto cuesta un cambio pequeño? **Si arreglar una errata exige cinco documentos, nadie lo usará.**
3. ¿Funciona en los harnesses del equipo?
4. ¿Se puede abandonar? Prefiere Markdown en el repositorio.

Uno solo. Dos estándares crean dos verdades.

## Implantar

- Prueba con un cambio real y mediano. Mide tiempo, retrabajo y lo que alguien tuvo que preguntar.
- Define el umbral: por debajo de cierto tamaño, sin especificación.
- Escribe requisitos comprobables: «CUANDO ocurre X, el sistema DEBE hacer Y», con un ejemplo de éxito y otro de fallo.
- La especificación se revisa como el código, y cambia en la misma entrega.
- Al terminar, compara lo construido con lo pedido. Lo que falta se dice.

## Migrar

Traslada solo lo vigente. Lo histórico se queda en el control de versiones. Un documento generado a partir del código describe lo que hay, no lo que debería haber: que lo valide alguien.
