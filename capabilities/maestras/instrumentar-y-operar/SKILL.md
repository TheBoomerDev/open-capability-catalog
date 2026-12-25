---
name: instrumentar-y-operar
description: "Añade registros, métricas, trazas y alertas que respondan a las preguntas de quien atienda un fallo. Úsala al crear funciones para producción, integraciones, trabajos en segundo plano o al revisar alertas (observability, logging, metrics, tracing, alerts, SLO)."
---

# Instrumentar para poder operar

## Empieza por las preguntas

Escribe entre dos y cuatro preguntas que hará quien esté de guardia: ¿a cuántas personas afecta?, ¿desde cuándo?, ¿falla lo nuestro o un proveedor?, ¿se ha perdido algo? Cada señal debe ayudar a contestar alguna. Si no, sobra.

| Señal | Contesta |
|---|---|
| Métrica | Que algo va mal y cuánto |
| Traza | Dónde se va el tiempo o se rompe |
| Registro | Por qué pasó en un caso concreto |

## Registros

- Un evento con nombre estable y campos, en lugar de frases.
- Un identificador que acompañe a la petición de principio a fin, también a los trabajos en cola. Indica además por dónde entró: usuario, programación o repetición manual.
- `error` para lo que alguien debe mirar; `warn` para lo degradado y resuelto; `info` para hechos de negocio.
- Registra el fallo una vez, donde se decide qué hacer.
- **Nunca** contraseñas, tokens, datos personales ni cuerpos completos. Usa listas de campos permitidos.

## Métricas

Tráfico, errores, duración por percentiles y saturación. En trabajos: último éxito, antigüedad de la cola y elementos descartados. No uses identificadores de usuario como etiqueta: disparan el coste.

## Alertas

Avisa por lo que sufre la persona usuaria, no por cada causa posible. Cada alerta dice qué pasa, a quién afecta y qué hacer primero. Si se ignora tres veces, cámbiala o quítala. **La ausencia de datos también debe avisar.**

## Compruébalo

Provoca un fallo en un entorno de pruebas y responde a tus preguntas solo con la telemetría. Confirma que la alerta llega y que no hay datos sensibles.
