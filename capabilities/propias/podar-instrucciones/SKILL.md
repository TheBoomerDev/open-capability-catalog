---
name: podar-instrucciones
description: "Reduce prompts, reglas, skills y controles acumulados quedándose solo con lo que evita un fallo observable. Úsala cuando el contexto fijo crece, el agente ignora reglas o cambia de modelo (prompt pruning, AGENTS.md, CLAUDE.md, context budget, ablation)."
---

# Podar instrucciones de agentes

Cada línea fija se paga en todas las conversaciones. Se queda la que evita un fallo que hoy ocurre.

## Clasifica

| Clase | Qué es | Destino |
|---|---|---|
| **Carencia del modelo** | Corrige formato, tono u olvidos | Quitar y medir. Los modelos nuevos suelen no necesitarla |
| **Autoridad y fronteras** | Separa poder de permiso | No se poda. Pasa de prosa a código |
| **Conocimiento** | Cómo se hace algo | Bajo demanda, con un disparador de una línea |
| **Ritual** | Paso que nadie sabe a qué decisión sirve | Fuera |

Nunca caen la revisión independiente, los presupuestos, la caducidad ni la separación entre quien ejecuta y quien aprueba. Los modelos siguen sin poder certificar su propio trabajo.

## Ablación

1. Mide el coste fijo por turno.
2. Escribe la hipótesis: «sin esto, tal medida no empeora».
3. Ejecuta tareas reales con y sin, en igualdad y varias veces.
4. Si no empeora, retíralo. Si empeora, devuelve **lo mínimo** que lo recupera.
5. Registra el resultado, también si sale mal.

Quita un bloque cada vez. Diez cambios juntos no enseñan nada.

## Antes de añadir una regla

Sube solo un escalón: nada si ocurrió una vez → una línea donde se usa → un script → una skill → un control que bloquea. Explica por qué no basta el anterior.

## Señales de que toca podar

Dos reglas se contradicen. Hay mayúsculas por todas partes. Una regla cita un archivo que ya no existe. El agente cumple la letra y falla el motivo. Se añadió por un incidente que nadie recuerda.
