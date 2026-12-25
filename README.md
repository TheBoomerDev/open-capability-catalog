# Capability Catalog

Catálogo abierto de **Capabilities**: representaciones versionadas de una práctica que otro sistema puede incorporar, poner a prueba y retirar sin modificar los parámetros de su modelo.

Parte de la tesis *Exogenous Training* (Mónica González Paz, 2026) y de su perfil de intercambio, OCTP.

> **Estado: borrador de investigación.** El esquema `octp/0.1-draft` es una primera concreción y puede cambiar. Figurar en el catálogo no acredita que una Capability funcione: consulta su evidencia y pruébala en tu entorno.

**[Ver el catálogo](CATALOGO.md)** · [`index.json`](index.json) para consultarlo por programa

## Qué contiene una Capability

| | Componente | Pregunta que resuelve |
|---|---|---|
| F | Familia | ¿Cuándo viene al caso? |
| O | Semántica | ¿Qué significan los datos? |
| P | Procedimiento | ¿Cómo se obtiene el resultado? |
| J | Juicio | ¿Cómo se reconoce un resultado defendible? |
| R | Requisitos | ¿Qué debe aportar el destino? |
| L | Límites | ¿Dónde termina la actuación? |
| E | Evidencia | ¿Qué se ha comprobado ya? |

El detalle está en [docs/formato.md](docs/formato.md).

## Uso

```bash
pip install -r requirements.txt
python tools/catalogo.py validar capabilities/independencia-de-fuentes
python tools/catalogo.py empaquetar capabilities/independencia-de-fuentes
python tools/catalogo.py verificar dist/independencia-de-fuentes-0.1.0.zip
python tools/catalogo.py indexar
```

Las herramientas leen las Capabilities como datos y nunca ejecutan su contenido. La autorización para actuar se decide siempre en el destino.

Para proponer una, lee [CONTRIBUTING.md](CONTRIBUTING.md).

## Licencia

[CC BY 4.0](LICENSE), salvo que una Capability declare otra en su carpeta.
