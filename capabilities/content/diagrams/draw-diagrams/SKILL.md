---
name: draw-diagrams
description: "Chooses the type of diagram by the question, draws it in an editable format and checks that it is readable and true. Use it for architecture, flows, sequences, data, organisation or visual explanations (mermaid, C4, excalidraw, drawio, flowchart, ERD)."
---

# Draw diagrams

A diagram answers **one** question. If it answers three, it is three diagrams.

## Choose by the question

| Question | Type |
|---|---|
| Which parts are there and who talks to whom? | Context or containers (C4) |
| In what order does it happen? | Sequence |
| Which decisions are taken? | Flow |
| Which states does it go through? | States |
| How do the data relate? | Entity-relationship |
| Where does it run and which boundary does it cross? | Deployment or data flow |
| When? | Timeline |
| Who depends on whom? | Tree or graph |

If a table or three sentences explain it better, use them.

## Choose the format

- **Mermaid:** lives in the repository and is compared in every change. Few nodes, no fine control.
- **draw.io / Excalidraw:** retouched by hand and in groups.
- **SVG or HTML:** careful finish or interaction.
- **PlantUML / Graphviz / D2:** large graphs generated from data.

Always keep the editable source as well as the image.

## Draw

1. **Take the elements from reality**: code, configuration, documents. Mark what you assume.
2. Between five and twelve elements. If there are more, group them or go down a level in another diagram.
3. One level of detail per diagram. Do not mix “Customer” with a function name.
4. Constant direction, left to right or top to bottom. Reduce crossings.
5. **Every arrow carries a verb** and a direction. “Uses” says nothing; “requests balance, HTTPS” does.
6. Colour and shape mean something and are explained in the legend. It must also work without colour.
7. A title with what it shows, date and source.

## Check

Export and look at the image at the size it will be used: cut text, overlaps, arrows going nowhere. Follow a real case with your finger. Ask someone to explain it unaided. If it lives with the code, update it in the same change.
