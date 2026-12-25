---
name: buscar-fallos-por-diversidad
description: "Reparte un presupuesto de pruebas entre combinaciones distintas para descubrir clases de fallo que el muestreo repetido no toca. Úsala al probar sistemas con muchas variables, agentes o prompts (exploratory testing, coverage, edge cases, combinatorial, fuzzing)."
---

# Buscar fallos recorriendo zonas distintas

Repetir casos parecidos gasta presupuesto en lo que ya se sabe.

1. **Elige las variables que cambian la conducta**, entre tres y seis: tipo de tarea, tamaño, idioma, permisos, estado previo, carga, herramienta caída.
2. **Divide cada una en pocos valores**, con extremos y combinaciones imposibles apartadas.
3. **Cubre antes de repetir.** Un caso en cada zona, empezando por las más distintas entre sí. Si no caben todas, asegura al menos cada pareja de valores.
4. **Añade peso** a lo grave: dinero, datos, autoridad, irreversible.
5. **Define el fallo antes**, también el de actuar cuando había que parar.
6. **Agrupa por clase**, no por síntoma. Diez fallos con una causa son una clase.
7. **Profundiza** alrededor de cada clase nueva: ¿qué variable la provoca?
8. **Repite** con el presupuesto restante en zonas vacías.

Entrega un mapa: probado y bien, probado y mal, sin probar. La última columna es la que más se olvida y la que evita una seguridad falsa.

## Límites

Las variables las eliges tú: lo que no se te ocurre no aparece. Reserva una parte al azar y otra a incidentes reales. Que se encuentren más clases no dice con qué frecuencia ocurren en producción; para eso hace falta una muestra representativa.
