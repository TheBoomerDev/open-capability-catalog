---
name: evaluar-agentes
description: "Compara agentes, modelos, prompts o skills con tareas reales, pruebas ocultas y juicio a ciegas, y lee el resultado con honestidad. Úsala antes de adoptar un modelo, un harness o una skill, o al afirmar que algo mejora (evals, benchmark, LLM judge, A/B, baseline)."
---

# Evaluar agentes

## Diseña antes de ejecutar

1. **Pregunta y decisión.** Qué harás si gana cada una.
2. **Un cambio cada vez:** modelo, entorno, instrucciones o herramientas.
3. **Criterios, umbral y análisis por escrito** antes de ver resultados. Guarda su huella.
4. **Las mismas condiciones que en uso real.** Si a una le faltan herramientas, medirás la configuración.
5. Incluye la alternativa simple: sin skill, o con la misma información en prosa.

## Construye el banco

- Parte de fallos y encargos reales ya resueltos.
- **Admite una tarea solo si la prueba falla antes del arreglo y pasa después**, con los mismos archivos.
- Prepara la copia en el estado anterior y elimina la solución del historial. Comprueba que ya no se puede recuperar.
- Las pruebas de aceptación no aparecen en el encargo ni en la copia. Fija en el encargo los nombres públicos que las pruebas usarán.
- Incluye casos en los que lo correcto es **no actuar**.
- Separa los casos de ajuste y los de examen por familia, no solo por redacción.

Diez tareas buenas ya sirven para empezar.

## Puntúa

1. Primero lo determinista: pruebas, recuentos, archivos.
2. Un modelo juez, solo para lo que no se puede comprobar así. Dale criterios por separado, oculta qué variante es cada una y altera el orden.
3. **Calibra al juez** con casos de respuesta conocida: cuántas falsas rechaza y cuántas ciertas aprueba. Un juez pequeño puede fallar por exceso de rechazo.
4. No uses la confianza que declara como probabilidad.
5. Lee transcripciones, no solo notas.

## Ejecuta y lee

Orden alternado, sesiones limpias, varias repeticiones. Cuenta también las ejecuciones fallidas y las veces que no se activó la skill.

- Informa de aciertos, **fallos críticos aparte**, coste, tiempo e intervenciones humanas. Una media puede esconder un fallo inaceptable.
- Da intervalos. Cero fallos en veinte casos independientes todavía es compatible con un riesgo cercano al 14 %.
- «No se ve diferencia» no significa «son iguales».
- Si cambiaste criterios tras ver datos, el resultado es exploratorio.
- Publica los adversos.
