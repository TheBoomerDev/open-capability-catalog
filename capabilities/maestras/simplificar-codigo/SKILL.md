---
name: simplificar-codigo
description: "Consigue lo mismo con menos código, tanto al escribirlo como al limpiar lo existente, sin perder comportamiento ni protecciones. Úsala ante sobreingeniería, abstracciones sin uso, código redundante o generado (simplify, refactor, YAGNI, cleanup, deslop)."
---

# Simplificar código

La pereza se aplica a la solución. El encargo se termina entero.

## Al escribir: quédate con el primer escalón que funcione

1. ¿Tiene que existir? Deja fuera lo que nadie pidió y dilo en una línea.
2. ¿Ya está en este proyecto?
3. ¿Lo da el lenguaje o la plataforma?
4. ¿Lo da una dependencia ya instalada? No añadas otra por cuatro líneas.
5. ¿Cabe en una línea que se entienda a la primera?
6. Si no, el mínimo que funciona.

Sin interfaces con una sola implementación, opciones que nadie usa, envoltorios que solo reenvían ni código «para más adelante».

## Al limpiar

1. **Fija el comportamiento** con las pruebas. Si no hay, escribe unas pocas en el borde.
2. Entiende por qué está así: historial, comentarios, incidencias. Lo raro a veces protege de algo.
3. Un tipo de cambio cada vez, con las pruebas en verde entre medias: borrar lo muerto, juntar lo duplicado, aplanar condiciones, renombrar.
4. Prefiere borrar a añadir. Si el resultado es más largo o más ingenioso, deshazlo.
5. No toques lo que está fuera del encargo.

**Señales de código automático:** comentarios que repiten la línea, comprobaciones de casos imposibles, `try` que se traga todo, funciones auxiliares de un solo uso, conversiones innecesarias, nombres como `data`, `helper` o `manager`.

## Dos duplicados no obligan a una abstracción

Junta código cuando cambia por el mismo motivo. Dos trozos parecidos con motivos distintos están mejor separados.

## Lo que nunca se recorta

Validación en las fronteras, errores que evitan perder datos, seguridad, accesibilidad, ajustes de hardware real y lo que la persona pidió expresamente. Un atajo con límite conocido se deja escrito: cuál es y cuándo habrá que cambiarlo.

## Entrega

Qué se quitó, cómo se sabe que nada cambió y qué no se pudo comprobar.
