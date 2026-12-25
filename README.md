# Capability Catalog

Catálogo abierto de **Capabilities**: representaciones versionadas de una práctica que otro sistema puede incorporar, poner a prueba y retirar sin modificar los parámetros de su modelo.

Es la aplicación práctica de la tesis [*Exogenous Training*](docs/tesis/Exogenous_Training_ES.md) (Mónica González Paz, 2026) y de su perfil de intercambio, OCTP.

> **Estado: borrador de investigación.** El esquema `octp/0.2-draft` es una concreción provisional y puede cambiar. Figurar en el catálogo no acredita que una Capability funcione: consulta su evidencia y pruébala en tu entorno.

**[Ver el catálogo](CATALOGO.md)** · [`index.json`](index.json) para consultarlo por programa

| | Capabilities | De dónde salen |
|---|---:|---|
| **[Maestras](CATALOGO.md#maestras)** | 48 | Síntesis: donde varias fuentes se pisaban, se ha reunido el mejor criterio de cada una |
| **[Propias](CATALOGO.md#propias)** | 38 | Métodos de Savia Labs, Savia Domains, [Savia Cortex](https://github.com/gonzalezpazmonica/savia-cortex) y [Yema](https://github.com/gonzalezpazmonica/yema) |
| **[Savia](CATALOGO-SAVIA.md)** | 933 | Conversión de [Savia](https://github.com/gonzalezpazmonica/savia) |
| **[Adoptadas](CATALOGO-ADOPTADAS.md)** | 2.586 | 68 repositorios: Google, Microsoft, NVIDIA, DeepMind, Anthropic, Trail of Bits, K-Dense, Hugging Face… Sin cambios y con su licencia |

Cubren ingeniería de software y agentes, IA y modelos, nube, seguridad, ciencia y matemáticas, electrónica y robótica, Blender, Audacity, OBS y otros programas, podcasts, presentaciones y diagramas, derecho y contabilidad en España, empresa, personas, educación, primeros auxilios y emergencias.

> **Donde un error hace daño** (salud, emergencias, electricidad, derecho, impuestos, máquinas) sirven de apoyo. No sustituyen a los servicios de emergencia ni a una persona cualificada.

[Cómo se han elegido y qué quedó fuera](docs/seleccion.md).

## En cualquier harness

Claude Code, Codex, Copilot, Antigravity, Freehand y otros buscan las Capabilities y las cargan una a una, sin llenar el contexto. De Savia están sus 558 comandos, 157 skills, 83 agentes, 133 guardarraíles y 2 de contexto.

```bash
git clone https://github.com/gonzalezpazmonica/capability-catalog ~/capability-catalog
cd /ruta/a/tu/proyecto
python3 ~/capability-catalog/tools/capacidades.py conectar codex   # claude, copilot, antigravity, freehand…
```

Después basta con pedir lo que necesites o escribir un comando de Savia, como `/sprint-status`. La primera vez que uses una habilidad adoptada, tendrás que confirmar su fuente. La guía explica la conexión, las fuentes externas, los guardarraíles y las diferencias con Savia: **[Conectar un harness](docs/conectar.md)**.

Ninguna tiene todavía evidencia de adquisición: falta medir su efecto en cada destino.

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

## Mantener el catálogo

```bash
pip install -r requirements.txt
python tools/catalogo.py validar capabilities/independencia-de-fuentes
python tools/catalogo.py empaquetar capabilities/independencia-de-fuentes
python tools/catalogo.py verificar dist/independencia-de-fuentes-0.1.0.zip
python tools/catalogo.py indexar
```

Estas herramientas leen las Capabilities como datos y nunca ejecutan su contenido. En el cliente, la única excepción es `guardia`, que evalúa una acción con los guardarraíles de Savia. La autorización para actuar se decide siempre en el destino.

Para proponer una, lee [CONTRIBUTING.md](CONTRIBUTING.md).

## Licencia

[CC BY 4.0](LICENSE), también para la tesis, salvo que una Capability declare otra. Las de Savia y su base compartida son MIT; los componentes de terceros que incluye conservan sus propias licencias. Las adoptadas mantienen la de su autor, indicada en cada una, y su contenido se descarga del repositorio original.
