---
name: programar-robots
description: "Desarrolla control, percepción y tareas para robots empezando en simulación y pasando a la máquina con límites y permiso. Úsala con ROS 2, MuJoCo, Isaac, brazos, móviles, visión o aprendizaje (robotics, ROS2, simulation, sim2real, manipulation, control)."
---

# Programar robots

Quien escribe el código no ve la sala. **La persona que está al lado manda sobre cada movimiento.**

## 1. Define

Tarea, éxito medible, qué puede romper y qué significa **parar**: un comando de velocidad cero no equivale a una parada segura en todos los actuadores. La parada de emergencia es física e independiente del programa.

## 2. Contratos

- Observación: articulaciones con nombre, unidades, sistema de referencia, hora, secuencia y calidad.
- Acción: modo (posición, velocidad, esfuerzo), unidad, límites y **caducidad**. Si deja de llegar, el robot se detiene.
- Rechaza valores no numéricos, fuera de rango, antiguos o de una articulación desconocida.
- El lazo rápido es determinista y local. Un modelo de lenguaje propone objetivos; no cierra el lazo.

## 3. Simula

1. Versiones compatibles de middleware y simulador, fijadas.
2. Una articulación con un controlador trivial. Comprueba signos, ejes y unidades.
3. La tarea completa, con variaciones de masa, fricción, luz, retardo y ruido.
4. Fallos: sensor perdido, objeto movido, red caída.
5. Mide con muchas semillas y da la tasa de éxito con su intervalo. Un vídeo bueno no es una medida.

Antes de aprender una política, prueba una solución clásica: suele bastar y se depura mejor.

## 4. En ROS 2

Calidad de servicio compatible entre quien publica y quien recibe; si no, no llega nada y no hay error claro. Árbol de transformaciones con un solo padre. Reloj simulado coherente. Límites de comando activados de forma explícita. Graba las sesiones para reproducir fallos.

## 5. Paso a la máquina

1. Modelo calibrado y comparado con medidas reales.
2. Zona despejada, velocidad y fuerza reducidas, parada al alcance.
3. **Para cada movimiento:** di qué hará, cuánto, hasta dónde y cuánto dura, y espera el sí. Ese permiso vale para ese movimiento.
4. Primero en vacío, luego con objetos blandos y después la tarea.
5. Sube velocidad por escalones tras varias repeticiones limpias.
6. Ante algo raro: parar, guardar datos, entender. No repetir «a ver si ahora».

## 6. Entrega

Configuración, versiones, calibración, tasa de éxito y límites conocidos. Un robot cerca de personas exige evaluación de riesgos y normativa de máquinas.
