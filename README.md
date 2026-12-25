# Capability Catalog

Catálogo abierto de **Capabilities**: representaciones versionadas de una práctica que otro sistema puede incorporar, poner a prueba y retirar sin modificar los parámetros de su modelo.

Es la aplicación práctica de la tesis [*Exogenous Training*](docs/tesis/Exogenous_Training_ES.md) (Mónica González Paz, 2026) y de su perfil de intercambio, OCTP.

> **Estado: borrador de investigación.** El esquema `octp/0.1-draft` es una primera concreción y puede cambiar. Figurar en el catálogo no acredita que una Capability funcione: consulta su evidencia y pruébala en tu entorno.

**[Ver el catálogo](CATALOGO.md)** · [`index.json`](index.json) para consultarlo por programa

## La tesis

***Exogenous Training.** Cómo adquirir, conservar y transferir capacidades sin modificar los parámetros del modelo.* Edición pública en español, 24 de diciembre de 2026.

**[Leer en línea](docs/tesis/Exogenous_Training_ES.md)** · **[PDF, 28 páginas](docs/tesis/Exogenous_Training_ES.pdf)**

Plantea que una parte del criterio adquirido durante el trabajo puede conservarse fuera del modelo, viajar a otro sistema y servir ante casos nuevos. Es una hipótesis pendiente de ensayo; la tesis propone también el protocolo para refutarla.

| Para entender | Apartado | Páginas del PDF |
|---|---|---|
| Qué significa aprender fuera del modelo | I | 4–6 |
| Cómo se convierte una corrección en una regla | II | 7–9 |
| Qué es una Capability y cómo se construye | III | 10–12 |
| Cómo se incorpora, se corrige y se retira | IV | 13–16 |
| Cómo se demuestra o se refuta la adquisición | V | 17–21 |
| Cómo funcionan OCTP y el catálogo | VII | 23–24 |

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

El modelo formal está en el apartado III de la tesis; su concreción en este repositorio, en [docs/formato.md](docs/formato.md).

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

[CC BY 4.0](LICENSE), también para la tesis, salvo que una Capability declare otra en su carpeta.
