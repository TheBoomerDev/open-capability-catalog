---
name: conectar-o-retirar
description: "Encuentra piezas terminadas que nadie usa y decide, una a una, si conectarlas o quitarlas. Úsala en auditorías de código muerto, proyectos con muchas funciones a medias o antes de construir algo nuevo (dead code, unused, wiring, tech debt, cleanup)."
---

# Conectar o retirar

Una pieza con pruebas en verde y sin nadie que la llame cuesta mantenimiento y da una seguridad falsa.

## Busca consumidores de verdad

Para cada pieza, ¿qué la ejecuta en el uso real? No cuentan sus propias pruebas, su documentación, un plan que la menciona ni otra pieza sin consumidor. Sigue la cadena hasta una persona, una tarea programada, un proceso de integración o un punto de entrada.

Marca cada conclusión:

- **Observado:** lo has visto llamarse.
- **Sin rastro:** la búsqueda no lo encuentra. Di qué no cubre: nombres construidos, otros repositorios, máquinas concretas.

Mira también dentro: a veces solo sobra una parte.

## Decide

| Pregunta | Si la respuesta es no |
|---|---|
| ¿Resuelve un problema que ocurre hoy? | Retirar |
| ¿Conectarla cuesta menos que mantenerla parada? | Retirar |
| ¿Habrá quien la use y la cuide? | Retirar |

Si las tres son sí, **conéctala ya** con el primer caso real. «Más adelante» es la forma habitual de quedarse para siempre.

Retirar conserva el historial. Escribe qué hacía, por qué se quitó y qué tendría que pasar para recuperarla.

## Entrega

Tabla ordenada por valor y coste: pieza, consumidor, decisión, esfuerzo, líneas que desaparecen, confianza. Las decisiones que afectan a seguridad o autoridad las toma la persona.

## Antes de construir

La regla vale hacia delante: sin primer consumidor identificado, no se empieza.
