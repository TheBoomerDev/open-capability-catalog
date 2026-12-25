---
name: escribir-capabilities
description: "Crea o mejora una skill, Capability o instrucción para agentes, y comprueba que cambia de verdad su conducta. Úsala al convertir una práctica en algo reutilizable, cuando una skill no se activa o se activa de más (write a skill, SKILL.md, AGENTS.md, prompt)."
---

# Escribir Capabilities y skills

## ¿Merece existir?

Mira antes si hay una parecida: ampliar suele ser mejor que añadir. Escríbela si la práctica se repite, el agente falla sin ella y la solución cabe en criterio y pasos. Una vez no es un patrón.

## Empieza por el fallo

1. Ejecuta el encargo **sin** la skill, en sesión limpia, varias veces. Guarda lo que hace mal y sus excusas.
2. Si ya lo hace bien, no la escribas.
3. Escribe lo mínimo que corrige esos fallos.
4. Repite con ella, con casos que no usaste al escribirla.

## Del ejemplo a la regla

Una corrección admite varias lecturas. «Falta la segunda fuente» puede pedir contar referencias, buscar un origen independiente u obtener otra firma. Busca el caso que las distingue antes de fijar la regla. Guarda la explicación descartada y su motivo. Si nadie puede aclararlo, escribe que es una duda.

## Las piezas

- **Descripción:** qué consigue y cuándo usarla, con las palabras que diría la persona. Es lo único que se ve al elegir. No resumas los pasos ahí: el agente se quedaría con el resumen.
- **Cuándo no**, y qué usar en su lugar.
- **Criterio antes que receta.** Explica el porqué; permite resolver lo no previsto.
- **Pasos** solo donde el orden importa.
- **Cuándo parar** y qué queda en manos de la persona.
- **Un ejemplo bueno.** Mejor que cinco flojos.
- **Detalles en archivos aparte**, con una línea que diga cuándo abrirlos.
- **Un script** para lo que debe salir siempre igual.

Las palabras definidas se usan siempre igual. Cada concepto necesario está explicado dentro o declarado como requisito.

## Poda

Por cada línea: ¿qué fallo evita? Quita las que el modelo ya cumple. Las prohibiciones en mayúsculas pierden fuerza cuando abundan. Más texto cuesta en cada uso y no siempre compensa.

## Prueba

| Caso | Qué comprueba |
|---|---|
| Petición con otras palabras | Que se activa |
| Tarea vecina | Que no se activa de más |
| Caso difícil nuevo | Que el criterio generaliza |
| Aplicar la regla al pie de la letra sería un error | Que se entendió el motivo |
| La misma información en prosa | Que la estructura aporta algo |

Publica el resultado, también si no mejora.
