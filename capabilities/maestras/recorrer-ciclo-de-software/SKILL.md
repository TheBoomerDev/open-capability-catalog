---
name: recorrer-ciclo-de-software
description: "Ordena un proyecto de la idea a la retirada, con el ciclo de pruebas en paralelo, y adapta el control al riesgo. Úsala al definir el proceso de un equipo, preparar una entrega o encajar agentes en el ciclo (SDLC, STLC, TDLC, test lifecycle, release, DevSecOps, quality gates)."
---

# Recorrer el ciclo de vida del software y de sus pruebas

Las pruebas empiezan con la primera pregunta, no cuando el código está listo.

| Fase | Sale cuando | Pruebas en paralelo |
|---|---|---|
| **Descubrir** | Hay un problema con datos y alguien responsable | ¿Cómo sabremos que sirvió? |
| **Definir** | Comportamiento, límites y lo que queda fuera | Cada requisito es comprobable; casos límite y de abuso |
| **Diseñar** | Partes, contratos, datos y amenazas | Estrategia, entornos y datos de prueba |
| **Construir** | Cambio pequeño, revisado e integrado | Unitarias y de contrato junto al código |
| **Verificar** | Cumple lo definido en un entorno realista | Integración, seguridad, rendimiento, accesibilidad, recuperación |
| **Entregar** | Se puede desplegar y **volver atrás** | Humo y entrega gradual |
| **Operar** | Objetivos, alertas y guía de incidencias | Vigilancia y pruebas de restauración |
| **Retirar** | Sin usuarios, con datos conservados o borrados | Comprobar que nada dependía |

El ciclo de pruebas propio: analizar requisitos → planificar por riesgo → diseñar casos → preparar entorno y datos → ejecutar → registrar defectos → cerrar con lo aprendido.

## Ajusta al riesgo

- **Bajo** (interno, reversible): revisión, pruebas básicas y despliegue directo.
- **Medio** (clientes): contratos, entrega gradual y vuelta atrás ensayada.
- **Alto** (dinero, salud, datos sensibles, seguridad física): amenazas, trazabilidad de requisito a prueba, revisión independiente y aprobación con nombre.

Una puerta existe si alguna vez detiene algo. La que siempre pasa, sobra.

## Estrategia de pruebas

Muchas rápidas en la lógica, suficientes en las fronteras, pocas de extremo a extremo en los recorridos que dan dinero o confianza. Una inestable se arregla o se retira en días. La cobertura señala lo que no se ha tocado; no demuestra lo probado.

## Con agentes

Un agente puede hacer casi cualquier fase. Lo que no cambia: quien construye no se aprueba, las personas deciden alcance, riesgo y entrega, y cada paso deja evidencia. Como se escribe más rápido, el cuello pasa a la revisión: limita el trabajo en curso.

## Mide el sistema

Tiempo de idea a uso, frecuencia de entrega, porcentaje de cambios que fallan y tiempo de recuperación. No midas personas ni líneas.
