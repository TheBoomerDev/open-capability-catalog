---
name: dibujar-diagramas
description: "Elige el tipo de diagrama según la pregunta, lo dibuja en un formato editable y comprueba que se lee y que es cierto. Úsala para arquitectura, flujos, secuencias, datos, organización o explicaciones visuales (diagram, mermaid, C4, excalidraw, drawio, flowchart, sequence, ERD)."
---

# Dibujar diagramas

Un diagrama contesta **una** pregunta. Si contesta tres, son tres diagramas.

## Elige por la pregunta

| Pregunta | Tipo |
|---|---|
| ¿Qué partes hay y quién habla con quién? | Contexto o contenedores (C4) |
| ¿En qué orden ocurre? | Secuencia |
| ¿Qué decisiones se toman? | Flujo |
| ¿Por qué estados pasa? | Estados |
| ¿Cómo se relacionan los datos? | Entidad y relación |
| ¿Dónde se ejecuta y qué frontera cruza? | Despliegue o flujo de datos |
| ¿Cuándo? | Cronograma |
| ¿Quién depende de quién? | Árbol o grafo |

Si una tabla o tres frases lo explican mejor, úsalas.

## Elige el formato

- **Mermaid:** vive en el repositorio y se compara en cada cambio. Pocos nodos, sin control fino.
- **draw.io / Excalidraw:** se retoca a mano y en grupo.
- **SVG o HTML:** acabado cuidado o interacción.
- **PlantUML / Graphviz / D2:** grafos grandes generados desde datos.

Conserva siempre la fuente editable, además de la imagen.

## Dibuja

1. **Saca los elementos de la realidad**: código, configuración, documentos. Marca lo que supones.
2. Entre cinco y doce elementos. Si hay más, agrupa o baja un nivel en otro diagrama.
3. Un nivel de detalle por diagrama. No mezcles «Cliente» con el nombre de una función.
4. Dirección constante, de izquierda a derecha o de arriba abajo. Reduce cruces.
5. **Cada flecha lleva un verbo** y una dirección. «Usa» no informa; «pide saldo, HTTPS» sí.
6. El color y la forma significan algo y se explican en la leyenda. Que se entienda también sin color.
7. Título con lo que demuestra, fecha y fuente.

## Comprueba

Exporta y mira la imagen al tamaño en que se usará: textos cortados, solapes, flechas sin destino. Sigue un caso real con el dedo. Pide a alguien que lo explique sin ayuda. Si vive con el código, actualízalo en el mismo cambio.
