---
name: disenar-ontologia
description: "Modela los conceptos, relaciones y reglas de un dominio para que personas y sistemas usen el mismo significado, y lo comprueba con preguntas. Úsala al crear ontologías, vocabularios, taxonomías, grafos de conocimiento o un lenguaje común (ontology, OWL, SKOS, SHACL, RDF, knowledge graph, taxonomy)."
---

# Diseñar una ontología

No hay un único modelo correcto. Hay uno que contesta tus preguntas con el menor compromiso posible.

## 1. Preguntas de competencia

Escribe entre diez y veinte preguntas reales que debe responder, con su respuesta esperada. Son a la vez el alcance y las pruebas. Anota lo que queda fuera.

## 2. Reutiliza

Busca vocabularios existentes: Dublin Core, schema.org, PROV, SKOS, FOAF, GS1, SNOMED o el estándar de tu sector. Comprueba licencia y mantenimiento. Enlaza en vez de copiar, y no fuerces una equivalencia que solo es parecida.

## 3. Elige el lenguaje más sencillo que baste

| Necesitas | Usa |
|---|---|
| Términos, sinónimos y jerarquía | **SKOS** |
| Clases y propiedades compartidas | **RDFS** |
| Deducir hechos nuevos | **OWL** |
| Validar que los datos están completos | **SHACL** |
| Un vocabulario interno de equipo | Un glosario en Markdown con identificadores |

OWL supone que lo que no consta podría ser cierto; SHACL comprueba lo que hay. Confundirlos produce validaciones que nunca fallan.

## 4. Modela

1. Reúne términos de textos y personas. Junta sinónimos y separa palabras con dos sentidos.
2. Decide qué es **clase**, qué es **ejemplar**, qué es **relación** y qué es solo un **atributo**.
3. En cada «es un», comprueba que todo lo que vale para el padre vale para el hijo. «Es parte de», «desempeña el papel de» y «fue» son relaciones distintas.
4. Define cada concepto en una frase que permita decidir si un caso entra o no. Añade un ejemplo que entra y otro que no.
5. Da identificadores estables sin significado. Las etiquetas cambian; los identificadores, no.
6. Registra procedencia, fechas y unidades. Un cargo o un precio valen durante un periodo.

## 5. Comprueba por separado

Que se puede leer, que es coherente al razonar, que los datos cumplen las restricciones, que contesta las preguntas y que una persona experta lo reconoce como su dominio. Incluye casos que **deben** fallar. Lo que no se haya ejecutado consta como «sin comprobar».

## 6. Gobierna

Persona responsable, versión y registro de cambios. Lo generado por un modelo entra como borrador y lo certifica una persona. Un término retirado se marca y apunta a su sustituto; no se reutiliza su identificador.

## Olores

Una clase por cada valor posible. Jerarquías de más de cinco niveles sin preguntas que las usen. Relaciones llamadas «relacionado con». Un modelo que copia las tablas actuales con sus defectos.
