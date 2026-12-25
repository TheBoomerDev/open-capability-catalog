---
name: pruebas-primero
description: "Desarrolla comportamiento con ciclos cortos: una prueba que falla, el código mínimo y limpieza. Úsala al añadir una función, arreglar un fallo o cambiar un comportamiento (TDD, test-driven, tests, red green refactor)."
---

# Pruebas primero, por rebanadas

Una prueba describe lo que el sistema hace, visto desde fuera. Si cambias el interior y el comportamiento se mantiene, la prueba debe seguir pasando.

## Antes del primer ciclo

1. Descubre cómo se prueba este proyecto: orden, estructura, ayudas existentes. Úsalas.
2. Elige por dónde se prueba. Cuantos menos puntos y más altos, mejor.
3. Lista los comportamientos, incluidos los de error, y ordénalos por riesgo. Acuérdalos con la persona si cambian el alcance.

## El ciclo

1. **Rojo.** Escribe una sola prueba. Ejecútala y mira que falla por lo que esperas, no por un error de sintaxis o de importación.
2. **Verde.** Escribe el código más simple que la haga pasar. Ejecuta toda la batería.
3. **Limpia.** Con todo en verde, mejora nombres y duplicación. No añadas comportamiento.
4. Repite con la siguiente rebanada.

Escribir todas las pruebas de golpe produce pruebas del diseño que imaginabas. La primera rebanada debe atravesar el sistema de punta a punta.

## Qué hace buena una prueba

- Su nombre se lee como una regla del dominio.
- El valor esperado se calcula por otra vía. Copiar la fórmula del código solo comprueba que está copiada.
- Usa piezas reales cuando son rápidas. Simula lo que sale del proceso: red, reloj, azar, pagos.
- Comprueba resultados, no qué métodos se llamaron.
- Cubre vacío, límite, error y repetición.

## Si ya hay código

- **Fallo:** primero la prueba que lo reproduce.
- **Código heredado sin pruebas:** captura lo que hace hoy en el borde que vas a tocar y después cámbialo.
- **Escribiste el código antes:** retíralo, comprueba que la prueba falla y devuélvelo.

## Cuidado con

Cambiar una prueba existente para que tu cambio pase. Si la prueba está equivocada, explica por qué y pide que se acepte como un cambio de comportamiento.
