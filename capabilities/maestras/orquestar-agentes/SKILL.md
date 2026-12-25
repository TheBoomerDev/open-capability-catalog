---
name: orquestar-agentes
description: "Decide si conviene repartir un trabajo entre agentes y, si conviene, lo reparte con encargos autocontenidos, límites y revisión. Úsala con tareas paralelas, planes largos o cuando el contexto se llena (subagents, multi-agent, parallel, dispatch, delegation)."
---

# Orquestar agentes

## ¿Hace falta?

Empieza con un agente. Reparte cuando se cumpla algo de esto:

- hay trabajo de lectura voluminoso cuyo detalle no necesitas después;
- las tareas son independientes y tocan archivos distintos;
- hace falta un juicio que no haya visto cómo se hizo;
- dos partes requieren instrucciones incompatibles.

Divide por **contexto necesario**, no por tipo de profesión. Una cadena de especialistas que se pasan resúmenes pierde información en cada paso. Si una pareja de agentes siempre va seguida, únela.

## El encargo

Quien lo recibe no sabe nada de tu conversación. Incluye:

- objetivo y por qué importa;
- contexto como **rutas**, no como resumen tuyo, y las frases literales de la persona;
- qué puede tocar y qué no;
- resultado esperado, formato y dónde dejarlo;
- límite de tiempo, vueltas o gasto;
- qué hacer si falta una decisión: parar y escribirla.

No le adelantes la conclusión que esperas.

## Ejecución

1. Da a cada agente su copia de trabajo. Nada de compartir rama o índice de Git.
2. Lanza a la vez solo lo independiente.
3. Lleva un registro en archivo: tarea, estado, decisión tomada y su motivo.
4. **Mientras trabajan, avanza en otra cosa.** No inventes su resultado.
5. Al volver, revisa la diferencia y ejecuta las pruebas. Primero si cumple el encargo, después la calidad.
6. Si falla, da una ronda de arreglo con el fallo concreto. Si repite, el encargo estaba mal o la tarea era demasiado grande.
7. Integra de una en una y revisa el conjunto al final.

## Decidir sin parar el trabajo

Resuelve tú las ambigüedades menores y anótalas: qué, por qué y qué costaría si te equivocas. Detente ante lo irreversible, lo que afecte a la seguridad, los efectos fuera de la copia de trabajo y un plan que ya no se sostiene. Si una tarea se atasca, continúan las que no dependen de ella.

## Límites que conviene fijar fuera del modelo

Profundidad de delegación, número de agentes a la vez, reintentos y gasto total, contando a los descendientes. Un límite por proceso no protege si cada nieto empieza de cero.

## Varias soluciones en competencia

Útil en diseño: da el mismo encargo a varios, con criterios de evaluación fijados antes y que ellos no ven. Puntúa por criterio, elige una base e incorpora una o dos ideas de las demás. No las mezcles todas.
