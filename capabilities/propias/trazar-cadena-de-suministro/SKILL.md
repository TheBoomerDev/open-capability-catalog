---
name: trazar-cadena-de-suministro
description: "Modela qué pasó, dónde, cuándo y por qué con cada producto mediante eventos EPCIS y vocabulario CBV, sin perder correcciones ni horas. Úsala en logística, alimentación, farmacia, retiradas de producto o pasaporte digital (EPCIS, GS1, traceability, supply chain, recall)."
---

# Trazar una cadena de suministro

La pregunta que manda: si mañana hay que retirar un lote, ¿sabes **en una hora** dónde está y de qué se hizo?

## Eventos

| Evento | Cuenta |
|---|---|
| Objeto | Se vio, creó, envió o recibió |
| Agregación | Se metió en una caja o palé, o se sacó |
| Transformación | Unos ingredientes se convirtieron en otro producto |
| Transacción | Se ligó a un pedido o albarán |
| Asociación | Se unió a un activo, como un contenedor o sensor |

Cada uno responde a **qué, cuándo, dónde, por qué** y, si procede, en qué estado.

## Reglas

1. Identificadores GS1: producto con lote o serie, lugar y unidad logística. Un código interno no viaja bien.
2. `eventTime` con su desfase horario es cuándo ocurrió; `recordTime`, cuándo se guardó. No los mezcles.
3. Paso y estado salen del vocabulario común. Si usas «enviado» como paso general, no registres además sus partes como si fueran otra cosa.
4. **Agrega y desagrega.** Si la caja se abrió y no consta, el rastro se rompe.
5. En una transformación, guarda entradas y salidas con cantidades. Revisa el balance.
6. Los errores se corrigen con una declaración que enlaza el evento, no borrando.

## Capturar e intercambiar

La captura puede ser asíncrona: aceptado no es guardado. Consulta el resultado, reintenta con el mismo identificador y evita duplicados. Que el JSON sea válido no significa que sea **cierto**: comprueba orden, lugares posibles y cantidades. Acuerda con cada socio qué ve; un historial revela clientes y volúmenes.

## Calidad

Lecturas perdidas, repetidas, fuera de orden, relojes mal, etiquetas duplicadas y lo que se vendió sin salir. Mide el porcentaje de unidades con historia completa.

## Ensayo de retirada

Elige un lote al azar. Hacia atrás: ingredientes y proveedores. Hacia delante: destinos y unidades. Cronometra, anota huecos y repite cada año. En alimentación, farmacia o producto peligroso, consulta la obligación legal y avisa a la autoridad según su plazo.
