---
name: comparar-y-validar-modelos
description: "Evalúa modelos de lenguaje o predictivos con tus casos, controla contaminación, coste, sesgos y robustez, y evita elegir por una clasificación pública. Úsala al escoger modelo, validar uno antes de producción o diseñar un benchmark (benchmark, model evaluation, leaderboard, validation, LLM judge, drift)."
---

# Comparar y validar modelos

Una clasificación pública sirve para descartar. Para elegir, mide **tu** tarea.

## 1. Define el uso

Qué decisión alimenta, qué error cuesta más, idioma, longitud, tiempo máximo, presupuesto, dónde pueden ir los datos. Esto último descarta modelos antes de medir.

## 2. Banco

- Entre 50 y 200 casos reales y recientes, no publicados, con respuesta o criterio.
- Reparte entre habituales, difíciles, trampa y sin respuesta.
- Guarda una parte sin mirar. Renueva: lo público acaba en los entrenamientos.
- Comprueba el banco: ¿una respuesta vacía o siempre igual saca nota? ¿Dos personas puntúan parecido?

## 3. Igualdad de condiciones

Mismo contenido, herramientas y presupuesto. Plantilla correcta para cada modelo. Versión exacta, fecha, temperatura, nivel de razonamiento y cuantización anotados. Varias repeticiones. Un fallo del proveedor se cuenta aparte.

## 4. Puntúa

1. Código siempre que se pueda: exactitud, pruebas, formato.
2. Personas en una muestra, sin saber qué modelo es.
3. Un modelo como juez solo después de compararlo con personas. Cambia el orden de las respuestas: prefiere la primera, la larga y la de su familia. Que no sea juez de sí mismo.

## 5. Mira más que la media

| Dimensión | Pregunta |
|---|---|
| Fallo crítico | ¿Comete el error que no puedes permitirte? |
| Grupos | ¿Empeora en un idioma, colectivo o formato? |
| Robustez | ¿Aguanta erratas, otro orden, texto malicioso? |
| Calibración | ¿Sabe cuándo no sabe? |
| Coste | Por **tarea resuelta**, no por token |
| Tiempo | p50 y p95 con tu carga |

Con 100 casos, una diferencia de tres puntos suele ser ruido. Da intervalos y compara caso a caso.

## 6. Modelos predictivos

Separa por tiempo. Compara con una regla sencilla. Elige la medida según el desequilibrio y el coste del error. Revisa calibración y grupos. Busca variables que no existirán al predecir. Valida con datos de otro sitio si se usará allí.

## 7. Decide y vigila

Recomienda por uso: puede ganar uno para clasificar y otro para redactar. Repite el banco cuando cambie la versión, aunque conserve el nombre. En producción, muestra revisada, alarmas de cambio y vuelta atrás.
