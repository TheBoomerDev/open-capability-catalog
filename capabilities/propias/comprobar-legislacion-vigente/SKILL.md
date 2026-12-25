---
name: comprobar-legislacion-vigente
description: "Localiza la norma aplicable, su texto vigente en la fecha que importa y sus cambios, en BOE, EUR-Lex y diarios autonómicos, y cita el artículo exacto. Úsala antes de responder sobre leyes, plazos, tipos u obligaciones (legislación, BOE, EUR-Lex, normativa, law, regulation)."
---

# Comprobar la legislación vigente

La memoria de un modelo mezcla versiones, borradores y países. **Consulta siempre la fuente oficial.**

## 1. Encuadra

¿Qué país, comunidad y municipio? ¿Qué fecha importa: la del hecho, la de hoy o una futura? ¿Qué materia? ¿Quién pregunta: empresa, trabajadora, consumidor?

## 2. Busca en origen

| Ámbito | Fuente |
|---|---|
| España | BOE, con legislación **consolidada** |
| Unión Europea | EUR-Lex, texto consolidado y versión original |
| Comunidad o provincia | Su diario oficial |
| Impuestos | Agencia Tributaria y consultas vinculantes de la DGT |
| Convenios | REGCON |
| Sentencias | CENDOJ, Tribunal Constitucional y CURIA |

El BOE ofrece una interfaz abierta sin clave:

```
https://boe.es/datosabiertos/api/legislacion-consolidada/id/{BOE-A-AAAA-N}
…/texto/indice        lista de artículos
…/texto/bloque/{id}   un artículo con sus versiones (solo XML)
…/metadatos           fechas, rango y estado de consolidación
```

Pide `Accept: application/xml`; índice y metadatos también admiten `application/json`.

## 3. Verifica la vigencia

1. ¿Está publicada o es un **proyecto**, anuncio o acuerdo político?
2. ¿Ha **entrado en vigor**? Mira disposiciones finales y transitorias: a veces cada artículo tiene su fecha.
3. ¿Qué redacción regía en la fecha del hecho?
4. ¿Se ha modificado, derogado, suspendido o anulado? Un decreto ley puede no convalidarse.
5. ¿Hay norma autonómica, convenio o contrato que cambie la respuesta?

El texto consolidado es informativo y puede tardar unos días en actualizarse. Para efectos jurídicos vale la publicación oficial.

## 4. Lee entero lo necesario

El artículo, sus excepciones, las definiciones y las remisiones. «Podrá» y «deberá» no significan lo mismo. Calcula plazos diciendo si son días hábiles o naturales y desde cuándo cuentan.

## 5. Contesta

- Respuesta en una frase.
- **Norma, artículo, versión y fecha de consulta**, con enlace.
- Qué dice y, separado, cómo lo interpretas.
- Qué hechos cambiarían la respuesta.
- Cuándo acudir a un profesional: plazos en marcha, sanciones, despidos, menores, vía penal.

Una noticia o un blog ayuda a encontrar la norma; no la sustituye. Si las fuentes discrepan, dilo.
