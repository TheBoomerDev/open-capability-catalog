---
name: disenar-interfaz
description: "Diseña o mejora una interfaz con una dirección visual elegida para ese encargo, evitando el aspecto genérico, y la comprueba en pantalla. Úsala para páginas, aplicaciones, componentes o rediseños (UI, frontend, landing, design, UX, CSS)."
---

# Diseñar interfaces con criterio propio

El encargo manda. Si pide una estética, síguela aunque te parezca vista. El criterio propio se ejerce donde el encargo deja libertad.

## 1. Reconoce el tipo de superficie

| La persona viene a… | Prioriza |
|---|---|
| Decidir (portada, precios) | Una idea dominante y un siguiente paso claro |
| Trabajar (aplicación, panel) | Rapidez de lectura, constancia y patrones conocidos |
| Entender (documentación) | Estructura y tipografía de lectura |
| Vivir algo (portafolio, muestra) | La obra delante y la interfaz detrás |

**Mejorar** conserva identidad, textos y comportamiento. **Rediseñar** conserva contenido y función, y sustituye el aspecto. Aclara cuál es.

## 2. Escribe un plan breve antes del código

- **Asunto:** qué objetos, materiales, lenguaje o gestos pertenecen al mundo de este encargo.
- **Color:** de cuatro a seis valores con su papel.
- **Tipografía:** una o dos familias, escala y pesos.
- **Composición:** en una frase por zona.
- **Rasgo propio:** una cosa que solo tendría esta interfaz.

Léelo y pregúntate si serviría igual para otro cliente. Si la respuesta es sí, cámbialo.

## 3. Lo que delata una página automática

Fondo crema con serif y acento terracota. Negro con un color ácido. Degradado morado. Tarjetas idénticas con la misma sombra. Tres columnas de icono, título y texto. Etiqueta en mayúsculas sobre cada título. Numeración 01, 02, 03 sin secuencia. Una sola palabra del titular en cursiva o en otro color. Todo aparece subiendo al hacer scroll. Emojis como iconos. Cifras y testimonios inventados.

Ninguno está prohibido. Lo que falla es elegirlos por inercia.

## 4. Construye

- Reutiliza los componentes y las variables del proyecto.
- Contenido real, o marcado como ejemplo. Nada de clientes ni datos ficticios que parezcan ciertos.
- Diseña los estados: vacío, cargando, error, texto largo, un elemento y mil.
- Los botones dicen lo que hacen. Los errores dicen qué pasó y cómo salir.
- El movimiento responde a una acción o dirige la mirada una vez. Respeta `prefers-reduced-motion`.
- Teclado, foco visible, contraste, etiquetas y tamaño táctil desde el principio.

## 5. Mira el resultado

Haz capturas en móvil y escritorio. Comprueba desbordes, alineación, jerarquía al entrecerrar los ojos y consola limpia. Usa la acción principal con ratón y con teclado. Señala la parte más floja y arréglala antes de entregar. Si no puedes verla, dilo.
