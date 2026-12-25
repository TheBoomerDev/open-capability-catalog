---
name: calibrar-y-aplazar
description: "Ajusta cuánto fiarse de un juicio según aciertos anteriores y evidencia, y decide si actuar, pedir datos, replantear o reducir autonomía. Úsala en decisiones automatizadas, agentes que se autoevalúan o estimaciones con confianza (calibration, confidence, postpone, risk, metacognition)."
---

# Calibrar la confianza y saber aplazar

La confianza que un modelo declara dice poco. En una medición con dos modelos pequeños, apenas distinguió aciertos de errores. Usa señales de fuera.

## Señales, de más a menos fiables

1. Una comprobación ejecutable.
2. El historial de aciertos **en este tipo de tarea**.
3. Acuerdo entre orígenes independientes.
4. Desacuerdo entre lo que dice el modelo y lo que consta en los datos: baja la confianza.
5. Lo que el propio modelo dice sobre su seguridad.

## Decide

| Situación | Acción |
|---|---|
| Evidencia suficiente y efecto reversible | Actuar |
| Falta un dato que cambia la decisión | **Aplazar** y decir cuál y cómo obtenerlo |
| La evidencia contradice la tesis | **Replantear** |
| Mal historial en este tipo de tarea | **Reducir autonomía**: proponer en vez de hacer |
| Irreversible con duda razonable | Llevarla a la persona |

Aplazar tiene un coste. Pon fecha, siguiente paso y qué ocurre si nadie contesta. El silencio no es un permiso.

## Aprende si acertaste

Registra predicción, confianza, decisión y resultado real. Agrupa por franjas: entre las que dijiste un 80 %, ¿acertaste ocho de cada diez? Corrige por tipo de tarea. Marca «sin resultado conocido» lo que no se pudo comprobar; no lo cuentes como acierto ni como fallo.

Si no guardas los aplazamientos con su desenlace, no sabrás si aplazas demasiado. Mide también el trabajo válido que se quedó sin hacer.

Los umbrales salen de tus datos y del coste de equivocarse. Un número copiado de otro sistema es solo un punto de partida.
