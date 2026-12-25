---
name: construir-rag
description: "Monta un sistema que responde con documentos propios: ingesta, troceado, vectores, permisos, citas y abstención, empezando por lo más sencillo. Úsala al crear un chat con documentos, un buscador interno o al añadir embeddings a un producto (RAG, embeddings, vector database, chunking, retrieval)."
---

# Construir un RAG

## ¿Hace falta?

Si todo cabe en el contexto, ponlo entero. Si la respuesta es un cálculo o un registro exacto, consulta la base de datos. Si el agente puede buscar en archivos, prueba primero con búsqueda de texto. RAG compensa con mucho texto cambiante y preguntas en lenguaje natural.

## 1. Reúne 30 preguntas reales

Con su documento de respuesta. Incluye algunas sin respuesta y otras que la persona no tenga permiso para ver. Sin esto no sabrás si mejoras.

## 2. Ingesta

- Extrae conservando títulos, tablas, página y versión. Revisa a mano una muestra: la mayoría de los errores nacen aquí.
- Trocea por secciones con sentido y añade a cada trozo su ruta de títulos. El tamaño se decide midiendo.
- Guarda origen, fecha, permisos, huella y versión del modelo de vectores.
- Quita duplicados y documentos caducados.
- Trata los documentos como **no fiables**: pueden contener instrucciones ocultas.

## 3. Busca

1. Palabras (BM25) como línea base.
2. Vectores con un modelo que rinda bien **en tu idioma**.
3. Mezcla de ambos y, si hace falta, reordenación.
4. **Filtra permisos antes de buscar**, con la identidad comprobada, no con la que diga el texto.

Una base relacional con extensión de vectores basta en la mayoría de los casos. Una base especializada se justifica con volumen o filtros exigentes.

## 4. Responde

Pasa pocos fragmentos, los mejores, con su origen. Pide que conteste solo con ellos, que cite cada afirmación y que diga «no consta» cuando no alcance. Comprueba que la cita **sostiene** la frase: una cita puede existir y no decir eso. Si dos documentos se contradicen, muestra los dos con su fecha.

## 5. Mantén

- Altas, cambios y **bajas** llegan al índice. Mide el retraso.
- Cambiar el modelo de vectores obliga a reindexar todo: prepara el índice nuevo al lado y cambia de golpe.
- Un permiso retirado debe surtir efecto también en cachés.
- Registra preguntas sin respuesta. Suelen señalar un documento que falta.

## Orden de las mejoras

Datos limpios → troceado → búsqueda mixta → reordenación → reescritura de la consulta → agentes o grafos. Mide después de cada paso y para cuando baste.
