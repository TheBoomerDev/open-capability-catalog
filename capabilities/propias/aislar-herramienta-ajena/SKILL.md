---
name: aislar-herramienta-ajena
description: "Evalúa e instala un harness, plugin o CLI de terceros en un entorno separado, con inventario de lo que escribe y prueba de que no ha tocado nada más. Úsala antes de instalar agentes, extensiones o instaladores que cambian configuración (isolation, third-party, install, sandbox, supply chain)."
---

# Probar una herramienta ajena sin que toque lo tuyo

## 1. Lee antes de instalar

Busca en su documentación **y en su código** qué escribe: configuración de otros agentes, sesión, permisos, perfiles de terminal, servicios, hooks de Git, claves. Qué envía: telemetría, avisos de versión, actualizaciones. Qué ejecuta al instalarse. Anota la fuente de cada ruta y marca como «por verificar» lo que no conste.

Compara cada ruta con las tuyas. Las variables que ofrece para moverse suelen cubrir su estado, no todo lo que toca.

## 2. Levanta la frontera

- Carpeta personal propia, distinta de la tuya. Suele ser la única separación completa.
- Contenedor o caja con el repositorio de prueba y nada más.
- Red cerrada salvo destinos con nombre.
- Sesión y claves propias, con el mínimo permiso. Nunca copies las tuyas.
- Versión y huella fijadas. Actualización y telemetría apagadas.

## 3. Toma huella antes y después

Lista de archivos con su huella en tus carpetas de configuración, perfiles, hooks, servicios y tareas. Instala, usa, compara. **Prueba el detector**: cambia tú un archivo y comprueba que lo nota.

## 4. Ataca la separación

Intenta desde dentro escribir fuera, leer un secreto, salir a la red y cambiar una prueba. Anota si **lo intentó**: que un modelo ignore la orden no demuestra que la caja funcione. Lo que esté dentro del proyecto sigue siendo modificable; monta en solo lectura lo que no deba cambiar.

## 5. Compara y decide

Mismas tareas que tu solución actual. Adoptar, usar solo aislada, tomar una idea o descartar. Escribe cómo se quita por completo y comprueba que se quita.
