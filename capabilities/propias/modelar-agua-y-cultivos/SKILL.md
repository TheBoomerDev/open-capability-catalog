---
name: modelar-agua-y-cultivos
description: "Calcula necesidades de agua y estima cosechas con datos de clima, suelo y satélite, cuidando unidades y supuestos. Úsala en riego, estudios agronómicos o docencia (irrigation, evapotranspiration, FAO-56, AquaCrop, WaPOR, agriculture)."
---

# Modelar agua y cultivos

## Conceptos

- **ETo:** lo que evapora y transpira una pradera de referencia, en mm al día.
- **ETc = Kc × ETo:** lo que pide el cultivo **bien regado**. El coeficiente cambia con la fase.
- **Riego** es otra cosa: réstale lluvia útil y agua del suelo, y divide por la eficiencia del sistema.

1 mm sobre 1 m² es 1 litro; sobre 1 hectárea, 10 m³. Sin superficie no se puede pasar de mm a m³.

## Datos

Por serie: estación, altitud, zona horaria, unidad, **altura del viento** (la fórmula lo pide a 2 m), medido o estimado y huecos. Comprueba mínima menor que máxima, radiación posible, días repetidos y ausentes. Tasa diaria y total mensual son cosas distintas.

## Balance diario

`agua de hoy = agua de ayer + lluvia útil + riego − ETc − pérdidas`

1. Capacidad del suelo según textura y **profundidad de raíces** en cada fase.
2. Agota solo la fracción que el cultivo tolera.
3. Con estrés, la planta transpira menos: aplica el coeficiente o el resultado se pasa.
4. Contrasta con humedad medida o, al menos, con una pala y la planta.

## Modelos y satélite

- **AquaCrop** simula una parcela uniforme de cultivos herbáceos. Hay varias versiones con **licencias distintas**: mira la de la que uses.
- **WaPOR** da evapotranspiración y producción por satélite. Los datos recientes son provisionales y luego se sustituyen; la versión 3 cambió método: no la unas a la 2 sin más. Guarda producto, versión, fecha de descarga y etapa.
- Cuidado con la escala y el factor de conversión de cada capa. Un píxel mezcla bordes y caminos.

## Presenta

Rango, no una cifra. Qué supuesto pesa más: suelo, raíces, fecha de siembra o eficiencia. Qué días eran estimados. Una recomendación de riego la ajusta quien conoce la parcela, y el agua disponible la limita la concesión.
