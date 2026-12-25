---
name: crear-graficos-vectoriales
description: "Dibuja o limpia SVG: iconos, ilustraciones, esquemas técnicos y logotipos originales, con geometría sencilla, accesibles y revisados a varios tamaños. Úsala al generar vectores, SVG, iconos o convertir un mapa de bits (vector, SVG, icon, illustration, inkscape, trace)."
---

# Crear gráficos vectoriales

## Antes

Uso, tamaño mínimo, colores permitidos y si llevará animación. Un icono de 16 píxeles y un cartel son dibujos distintos. Personajes, logotipos y obras ajenas no se copian; se crea algo propio.

## Construye

1. `viewBox` con números cómodos, por ejemplo 24, 100 o 512, y márgenes.
2. **Formas básicas primero:** rectángulos, círculos, líneas y arcos. Las curvas, con pocos puntos.
3. Dibuja en capas con nombre: fondo, masas, detalle, texto.
4. Calcula las coordenadas repetidas. Para rosetas, engranajes o rejillas, genera el SVG con un script.
5. Reutiliza con `<symbol>` y `<use>`; colores en variables o `currentColor`.
6. Trazo constante. Decide si debe escalar o quedarse fijo.
7. El texto importante sigue siendo texto. Conviértelo en trazados solo en logotipos o si la fuente no viajará.

## Mira

Exporta a PNG al tamaño más pequeño y al más grande. Sobre claro y sobre oscuro. ¿Se reconoce la silueta sin color? ¿Hay algo fuera del marco, un hueco o un trazo que se empasta? Corrige y repite. **El código que parece correcto a menudo dibuja otra cosa.**

## Desde una imagen

Vectorizar automáticamente funciona con pocos colores y bordes nítidos. Con una foto produce miles de puntos: redibuja. Simplifica después y compara con el original.

## Entrega

- `<title>` y descripción si aporta información; oculto a lectores de pantalla si es decorativo.
- Sin metadatos del editor ni identificadores repetidos.
- **Sin scripts ni recursos externos.** Un SVG ajeno puede traerlos: límpialo antes de incrustarlo.
- Para corte, bordado o impresión, confirma unidades reales, grosor y perfil de color.
