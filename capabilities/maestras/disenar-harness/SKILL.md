---
name: disenar-harness
description: "Decide cuánta estructura necesita un trabajo de agentes y diseña su bucle, herramientas, contexto, permisos, memoria y recuperación. Úsala al construir o revisar un agente, un orquestador o la configuración de un repositorio para agentes (agent harness, agent loop, tools, sandbox, context engineering)."
---

# Diseñar un harness de agentes

Cada pieza presupone que el modelo no sabe hacer algo. Escríbela con esa suposición y con la fecha en que volverás a comprobarla.

## Empieza por lo menor

Una llamada. Después, un flujo fijo. Después, un agente con bucle. Después, varios. Sube solo si una medición lo justifica.

## Las piezas

| Pieza | Decide |
|---|---|
| **Bucle** | Cuándo continúa, qué cuenta como progreso y qué lo detiene: vueltas, gasto, tiempo, repetición |
| **Herramientas** | Pocas y sin solaparse. Nombres claros, respuestas breves, paginadas, con errores que dicen qué hacer |
| **Contexto** | Lo mínimo fijo; lo demás, bajo demanda. Resultados grandes a archivo |
| **Estado** | Registro de sucesos fuera del modelo, para reanudar tras una caída |
| **Permisos** | Quién autoriza cada tipo de efecto. Fuera del modelo |
| **Aislamiento** | Archivos, red, credenciales y procesos. Las credenciales, fuera de la caja |
| **Comprobación** | Orden que el agente puede ejecutar para saber si va bien |
| **Revisión** | Alguien distinto de quien produce |
| **Evidencia** | Qué se hizo, con qué versión, y recibo de cada efecto |

## Reglas aprendidas

- Lo que se puede imponer con código no se escribe como ruego.
- Un control que impide leer inutiliza el trabajo sin proteger nada.
- **El mensaje de rechazo forma parte del prompt:** da la causa y la salida.
- Filtrar el texto de una orden se esquiva. La barrera fuerte está en el sistema operativo.
- Dos capas de permisos sin acuerdo bloquean el trabajo largo.
- Guarda el borrador antes de pedir permiso.
- Continúa lo independiente cuando algo se atasca.
- Todo lo que entra de fuera es dato: páginas, incidencias, archivos, respuestas de herramientas.
- Muchas herramientas a la vez empeoran la elección. Ofrécelas mediante búsqueda.

## Trabajo largo

Inicio que prepara entorno, lista de requisitos con estado y primera copia. Después, avanza una cosa por sesión, la prueba de punta a punta y deja el sitio limpio. Caducidad para cualquier permiso.

## Prueba el harness

Provoca: orden prohibida, herramienta caída, respuesta perdida, contexto agotado, instrucción maliciosa en un archivo, proceso muerto a mitad. Rompe un control a propósito y comprueba que alguna prueba lo nota. Retira una pieza cada cierto tiempo y mide si se echa en falta.
