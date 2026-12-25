---
name: especificar-y-planificar
description: "Convierte una intención acordada en una especificación verificable y en tareas que otro agente o persona pueda ejecutar sin la conversación. Úsala en trabajos de varios pasos, para repartir tareas o antes de delegar (spec, plan, tickets, tasks, PRD técnico)."
---

# Especificar y planificar

Escribe para alguien competente que no ha visto el código ni la conversación. Lo que no puede adivinar es lo que tú has decidido.

## La especificación

1. **Problema y resultado**, desde quien lo sufre.
2. **Comportamiento**, con ejemplos de entrada y salida, también los de error.
3. **Decisiones** y su motivo: contratos, datos, nombres, límites. Valores exactos.
4. **Fuera de alcance.**
5. **Aceptación:** condiciones que se comprueban con una orden o una observación. Incluye al menos una negativa: qué debe seguir sin ocurrir.
6. **Lo que la especificación no dice:** las cinco situaciones más probables que morderían a alguien.

Evita rutas y fragmentos que caducan, salvo cuando fijen una decisión mejor que la prosa.

## Las tareas

- **Rebanadas verticales.** Cada una atraviesa las capas y deja algo que se puede enseñar o comprobar.
- **Tamaño:** cabe en una sesión limpia y tiene su propio ciclo de prueba. Divide solo donde alguien podría aceptar una y rechazar la otra.
- **Dependencias explícitas.** Señala lo que ya puede empezar y lo que puede ir en paralelo sin tocar los mismos archivos.
- **Primero lo que puede tumbar el plan:** la incógnita técnica, la integración, el permiso.
- **Cambio mecánico enorme** (renombrar algo en todo el código): amplía, migra a los que lo usan y después retira. Una rebanada vertical ahí no funciona.

Formato de cada tarea: objetivo, archivos o zona, qué recibe y qué produce, pasos con resultado comprobable, orden que la da por buena y qué no debe tocar.

## Revisa el plan antes de ejecutarlo

- Cada requisito aparece en una tarea y cada tarea sirve a un requisito.
- Los nombres y tipos coinciden entre tareas.
- No quedan «etcétera», «manejar errores» ni «según convenga».
- Si la sesión se cortara, otra podría continuar solo con esto.

## Durante la ejecución

El plan es un argumento; la especificación manda. Si la realidad lo contradice, corrige el documento, anota el motivo y avisa si cambia el alcance. Una regla vieja del plan no vence a una corrección posterior de la persona.
