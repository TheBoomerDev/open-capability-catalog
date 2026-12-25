---
name: simular-red-y-solar
description: "Estima producción fotovoltaica y estudia flujos y balances con PVGIS, pvlib, pandapower o PyPSA, cuidando unidades y límites del modelo. Úsala en autoconsumo, estudios previos, docencia o planificación (solar, photovoltaic, power flow, grid simulation, storage)."
---

# Simular redes eléctricas y producción solar

## Elige el modelo por la pregunta

| Pregunta | Modelo |
|---|---|
| ¿Cuánto producirá aquí? | PVGIS o pvlib |
| ¿Tensión y carga de una red en un instante? | Flujo de cargas con pandapower |
| ¿Qué capacidad y despacho en el tiempo? | Optimización con PyPSA |
| ¿Cortocircuito, protecciones, estabilidad? | Herramienta específica y técnico |

Que el cálculo converja no indica que la instalación sea segura.

## Solar

1. Fija versión de la interfaz, base meteorológica, pérdidas e inclinación.
2. **Orientación:** en PVGIS, 0 es sur, 90 oeste y −90 este. Otras bibliotecas usan 180 para el sur.
3. Las horas vienen en **UTC**. Pásalas a hora local solo para mostrar.
4. Para energía, integra potencia por tiempo. No sumes vatios y los llames kWh.
5. Separa noche, hueco y cero.
6. Añade sombras, suciedad, temperatura y envejecimiento.
7. Autoconsumo: cruza producción y consumo **hora a hora**. Los totales anuales engañan.
8. Da varios años o un rango. El histórico no es un pronóstico.

## Red

Declara base, impedancias, signo de la potencia, nudo de referencia y estado de los interruptores. Comprueba: con carga cero casi no hay flujo; la suma de generación, carga y pérdidas cuadra; una isla sin referencia da error; una línea sobrecargada se señala aunque converja.

## Baterías

Capacidad útil, potencia, rendimiento de ida y vuelta, ciclos y límites. Evita que el optimizador cargue y descargue a la vez.

## Presenta

Supuestos, versiones, archivo de entrada, resultado, sensibilidad a los tres supuestos que más pesan y qué se quedó fuera. Contrasta con una instalación cercana si puedes. Antes de comprar o instalar, revisión de un profesional.
