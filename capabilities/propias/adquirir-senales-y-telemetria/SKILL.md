---
name: adquirir-senales-y-telemetria
description: "Diseña lecturas de sensores y telemetría industrial con unidades, calidad, calibración y tiempo, sin convertir fallos en datos. Úsala con ADC, sensores, OPC UA, MQTT, Modbus, laboratorio o IoT (sensors, telemetry, OPC UA, calibration, time series, IoT)."
---

# Adquirir señales y telemetría

Una lectura sin unidad, hora ni calidad no es un dato.

## Contrato de muestra

`sensor · canal · valor bruto · unidad · valor calibrado · id de calibración · hora de origen · hora de recepción · secuencia · calidad`

Conserva bruto y derivado. No sobrescribas.

## Adquirir

1. Lee la hoja de datos: rango, resolución, referencia, impedancia, tiempo de respuesta.
2. Frecuencia: más del doble de la más alta que importe, **con filtro analógico delante**.
3. Un solo proceso dueño del bus. Dos lecturas a la vez mezclan canales.
4. Reloj monótono para intervalos y hora universal para comparar. No calcules antigüedad con relojes sin sincronizar.
5. Empieza con un sensor simulado.

## Calibrar

Compara con una referencia adecuada en varios puntos del rango. Guarda fecha, condiciones, coeficientes e incertidumbre. Más bits no son más exactitud.

## Fallos

| Ocurre | Registra | Nunca |
|---|---|---|
| Error de lectura | Hueco con motivo | Un cero |
| Valor fuera de rango | Marca de calidad | Recortarlo en silencio |
| Sensor atascado | Alarma por falta de variación | Darlo por estable |
| Desconexión | Hueco y nueva época al volver | Rellenar sin decirlo |
| Cola llena | Muestras perdidas | Ocultarlo |

## OPC UA, MQTT y Modbus

- En OPC UA, el intervalo pedido puede no ser el concedido: guarda el **revisado**. Un aviso de «sigo vivo» no es una lectura nueva. Usa `Bad`, `Uncertain` y la hora de origen. Resuelve el índice por su URI en cada conexión.
- En MQTT, decide retención, último mensaje y entrega repetida: que procesar dos veces no duplique.
- En Modbus, confirma direcciones, orden de palabras y escala. No lleva autenticación: aíslalo.

Leer es lo normal; **escribir en un equipo exige permiso, límites y una persona responsable**. La telemetría no sustituye a un sistema de seguridad.

## Comprueba

Desconecta el cable, satura la entrada, reinicia el servidor, cambia la hora. El sistema debe decir qué pasó. Compara el total de muestras esperado con el recibido.
