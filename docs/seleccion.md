# De dónde salen las Capabilities y cómo se eligen

El objetivo es que haya una buena por propósito. Cuando varias fuentes tratan lo mismo, su criterio se suma en una síntesis; cuando una cubre un hueco, se adopta sin tocar su texto.

| Nivel | Carpeta | Qué contiene |
|---|---|---|
| **Maestras** | `capabilities/maestras/` | Una síntesis por cada tema en el que se pisaban varias fuentes. Texto nuevo, con la procedencia de cada criterio en `procedencia.md` |
| **Propias** | `capabilities/propias/` | Métodos de Savia Labs, Savia Cortex, Savia Domains y Yema |
| **Savia** | `capabilities/savia/` | Conversión fiel de Savia |
| **Adoptadas** | `capabilities/adoptadas/` | Habilidades especializadas de otros repositorios, sin cambios y con su licencia |

El buscador muestra la maestra en lugar de las que reúne (`improves`). Las reunidas siguen disponibles por su nombre, porque otras habilidades las citan.

## Qué se examinó

El 25 de diciembre de 2026 se clonaron 82 repositorios de harnesses y habilidades. Contenían 19.578 archivos `SKILL.md`; quitando copias exactas quedaban 10.352. Se revisaron como candidatas 2.389 de los repositorios de origen.

Ese mismo día se amplió con otros 80, elegidos por tema: audio y podcasts, ontologías, presentaciones, contexto, especificaciones, modelos, programas de escritorio, derecho, contabilidad, empresa, educación, electrónica, robótica y ciencia. Aportaron 43 fuentes adoptadas y criterio para 25 maestras.

## Cómo se decide

1. **Ir al original.** Los agregadores copian habilidades ajenas; se descartan y se busca el autor.
2. **Comprobar el derecho a redistribuir**, en el repositorio y en la carpeta. Sin licencia clara, o con prohibición de uso comercial, no se adopta.
3. **Pasar el filtro de seguridad**: caracteres invisibles, órdenes de ignorar instrucciones u ocultar cosas, lectura de credenciales, binarios y enlaces simbólicos. Un aviso solo se levanta tras leer su contexto, y la lectura queda ligada a la huella del archivo en [`externas/leidos.json`](../externas/leidos.json).
4. **Exigir el cierre.** Se incluyen los archivos que la habilidad cita fuera de su carpeta. Si cita referencias que no existen, se rechaza.
5. **Rechazar el relleno.** Las que repiten el mismo texto con otro título se descartan por similitud. Así cayeron 12 de ESP32 y 42 de ciberseguridad.
6. **Comprobar los paquetes que mandan instalar.** Si el nombre no existe en su registro, cualquiera podría ocuparlo. Por eso faltan varias de CLI-Anything.
7. **Resolver el solapamiento.** Lo general y repetido pasa a una maestra. Lo específico de una tecnología o un oficio se adopta. Entre dos muy parecidas, queda una.

## Qué quedó fuera

| Motivo | Ejemplos |
|---|---|
| Colecciones que copian a otros | sickn33, davila7, ComposioHQ, affaan-m |
| Colecciones generales de roles y métodos, sin revisar una a una | alirezarezvani, wshobson, Jeffallan, BMAD. Pueden contener criterio que aún no está aquí |
| Licencia no comercial, restrictiva, dudosa o ausente | deanpeters, context-mode, oh-my-openagent; las habilidades de documentos de Anthropic |
| Dependen del interior de un harness concreto | Hermes, OpenClaw, Codex, Gemini CLI, Qwen Code, Cline, Pi |
| Interfaz no documentada con la sesión de la persona | notebooklm-py y similares. Para podcasts hay alternativas abiertas |
| Licencia que limita el uso a un producto | Unity |
| Referencias rotas | 12 de Orchestra, Microsoft y .NET |
| Su criterio ya está en una maestra | Varias de phuryn, awesome-copilot, Superpowers, Sentry, Addy Osmani y Matt Pocock |

## Qué garantiza y qué no

El catálogo garantiza que el texto adoptado es, byte a byte, el del commit indicado. **No garantiza que sea correcto ni seguro.** Las adoptadas pasaron un filtro automático y nadie las ha leído todas enteras. Las maestras y las propias tampoco se han medido: su evidencia es `not_evaluated`.

Los métodos que proceden de Savia Labs se han redactado como criterio general. Varios se apoyan en experimentos pequeños o con datos sintéticos; donde importa, el propio texto lo dice.

Las de derecho, impuestos, personas, electricidad, robots y seguridad llevan un aviso propio al cargarse. Las de fiscalidad española proceden de una fuente con enlaces oficiales, pero muchas no tienen la firma de una persona contable. En las jurídicas puede faltar jurisprudencia reciente.

## Actualizar o añadir una fuente

La selección está en [`externas/seleccion.json`](../externas/seleccion.json): repositorio, commit, licencia y habilidades.

```bash
git clone https://github.com/stripe/ai /tmp/fuentes/stripe+ai    # con el commit que vayas a fijar
python tools/importar_externas.py --fuentes /tmp/fuentes         # necesita todos los repositorios de la selección
python tools/catalogo.py indexar
```

El importador se detiene si alguna habilidad incumple las reglas. Cambiar el commit obliga a cada persona a confirmar de nuevo esa fuente.
