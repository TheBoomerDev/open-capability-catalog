---
name: aprender-del-trabajo
description: "Decide qué merece conservarse de un trabajo terminado y lo guarda en la forma más barata que evita repetir el error. Úsala tras resolver algo difícil, en retrospectivas o cuando el agente repite un fallo (retro, lessons learned, compound, memory, AGENTS.md)."
---

# Aprender del trabajo

## ¿Merece guardarse?

Imagina a alguien competente dentro de un mes, sin este recuerdo. ¿Tropezaría de nuevo con un coste apreciable? ¿Podría deducirlo del código, las pruebas o la documentación? Si no tropezaría o puede deducirlo, **no guardes nada** y di por qué.

Una vez no es un patrón. Una corrección repetida, sí.

## Elige la forma más barata que lo evita

1. **Rediseñar** para que el error no se pueda cometer.
2. **Comprobar** con el compilador, el analizador o una prueba.
3. **Automatizar** el paso que se hace mal a mano.
4. **Escribir una línea** donde se va a mirar.
5. **Una skill** si son varios pasos con un disparador claro.
6. **Un control que bloquea**, solo con evidencia de que lo anterior se ignora o si el daño es alto.

Un texto que se puede olvidar es peor que una prueba que falla.

## Antes de generalizar

Propón dos explicaciones del mismo error y busca el caso que las separa. Escribe el **ámbito** donde vale, la fuente y qué la haría caducar. Si no se sabe cuál es la correcta, guarda la duda como duda.

## Escríbelo

- Situación en la que aparece, con las palabras que se usarían al buscarla.
- Qué se creyó y qué era.
- Qué hacer ahora.
- Enlace a la prueba.

Un aprendizaje por nota. Si ya hay una parecida, actualízala. Si alguna quedó falsa, corrígela: es peor que no tenerla.

## Mantenimiento

Mide si el error vuelve. Revisa lo guardado cuando cambie el código al que se refiere y retira lo que nadie usa. El agente propone reglas; la persona decide las que cambian su autoridad o sus límites.
