---
name: disenar-modulos-y-apis
description: "Diseña o mejora las fronteras entre partes del software para que hagan mucho con poco que aprender y cueste usarlas mal. Úsala al crear una API, un módulo, un esquema o al revisar una arquitectura que cuesta cambiar (API design, interface, architecture, module, contract)."
---

# Diseñar módulos y APIs

La interfaz es todo lo que hay que saber para usar algo bien: firma, orden, errores, configuración, coste. Un buen módulo esconde mucho detrás de poco.

## Antes de diseñar

- Escribe dos o tres llamadas reales tal como te gustaría hacerlas. El contrato sale de ahí.
- Lee las decisiones y el vocabulario del proyecto. Usa sus palabras.
- **Prueba de borrado:** si quitas el módulo, ¿la complejidad se reparte entre quienes lo usan o desaparece? En el segundo caso, sobra.
- Una sola implementación rara vez justifica un punto de sustitución. Con dos, ya es real.

## Explora antes de elegir

Diseña tres opciones distintas de verdad: la mínima, la más flexible y la más cómoda para el caso habitual. Compáralas en lo que obligan a saber, lo que permiten hacer mal y lo que costará cambiar. Elige una y anota por qué.

## El contrato

1. **Entradas y salidas** con tipos que impidan combinaciones imposibles.
2. **Errores:** una sola forma en todo el sistema, con código estable y mensaje útil. Sin detalles internos.
3. **Repetición:** qué pasa si se llama dos veces. Usa una clave de idempotencia cuando haya efectos.
4. **Listas** con paginación desde el primer día.
5. **Validación** donde entra algo externo; dentro, confía en los tipos.
6. **Autorización** en la operación, no solo en la entrada.
7. **Tiempo:** plazos, cancelación y zona horaria.

## Evolución

Todo lo observable acabará siendo usado por alguien: el orden, el texto de un error, el tiempo de respuesta. Expón poco. Añade campos opcionales y evita cambiar el significado de los existentes. Piensa ya cómo se retirará.

## Mejorar una arquitectura existente

Empieza por lo que más cambia (`git log`), no por lo más feo. Busca conceptos que obligan a saltar entre muchos archivos, módulos que solo reenvían, partes que se conocen demasiado y zonas que no se pueden probar por su interfaz. Presenta pocas propuestas con archivos, problema, beneficio y fuerza de la recomendación. Deja que la persona elija antes de tocar nada.
