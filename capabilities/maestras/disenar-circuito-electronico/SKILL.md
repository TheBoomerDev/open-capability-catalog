---
name: disenar-circuito-electronico
description: "Lleva una idea a esquema, componentes, placa y prueba, con márgenes calculados, hojas de datos y verificación antes de fabricar. Úsala para electrónica, PCB, KiCad, microcontroladores, sensores o reparación de baja tensión (electronics, PCB, schematic, KiCad, datasheet, embedded)."
---

# Diseñar un circuito electrónico

**Seguridad:** la parte conectada a la red, los condensadores de alta tensión y las baterías de litio pueden matar o arder. Usa fuentes certificadas y deja esa parte a una persona cualificada.

## 1. Requisitos

Tensiones, corriente normal y máxima, autonomía, señales, temperatura, tamaño, coste, unidades, normativa. Un diagrama de bloques y el **presupuesto de energía**.

## 2. Componentes

Lee la hoja de datos: límites absolutos, condiciones recomendadas, circuito de aplicación y erratas. Diseña con las recomendadas, nunca al límite. Comprueba existencias, ciclo de vida y encapsulado que puedas soldar. No inventes una referencia ni un pin: si no lo has visto en la hoja, está sin comprobar.

## 3. Esquema

- Condensador de desacoplo junto a cada alimentación.
- Entradas sin usar con nivel definido. Pines de arranque del microcontrolador revisados.
- Niveles lógicos compatibles. Resistencias en buses I²C.
- Protección contra polaridad inversa, sobretensión, descarga estática y retroceso de cargas inductivas.
- Puntos de prueba, programación y un LED de vida.
- Calcula y anota: divisores, disipación, corriente de pines, caída en reguladores.

Pasa las reglas eléctricas y explica cada aviso ignorado. Simula lo dudoso.

## 4. Placa

Coloca antes de trazar: conectores, potencia, bucles de conmutación cortos y analógico lejos del ruido. Plano de masa continuo. Ancho de pista según corriente y calentamiento. Impedancia controlada cuando la señal lo pida. Reglas del fabricante cargadas desde el principio. Fijaciones, antenas y altura de componentes.

## 5. Revisión antes de fabricar

Otra persona, o tú al día siguiente: huellas contra hoja de datos a escala 1:1, orientación, pin 1, alimentación de cada integrado, reglas de diseño sin errores, archivos abiertos en un visor distinto. Pide pocas.

## 6. Puesta en marcha

1. Inspección visual y continuidad entre alimentación y masa **sin tensión**.
2. Fuente con límite de corriente bajo. Mide el consumo.
3. Tensiones por orden, antes de montar lo caro.
4. Programa mínimo; después, un periférico cada vez.
5. Anota medidas y compara con lo calculado. Prueba con frío, calor y carga máxima.

El firmware se versiona junto a la revisión de la placa.
