---
name: auditar-con-mutantes
description: "Comprueba si las pruebas detectan errores introduciendo fallos pequeños a propósito, y refuerza las que no se enteran. Úsala con código crítico, cobertura alta sospechosa o pruebas generadas por IA (mutation testing, test quality, coverage, zombie tests)."
---

# Auditar pruebas con mutantes

La cobertura dice qué líneas se ejecutan. Un mutante dice si alguien se daría cuenta de que están mal.

## Procedimiento

1. **Acota** a un módulo crítico y trabaja en una copia. La batería debe pasar antes de empezar.
2. **Elige cambios que serían fallos reales**, uno por mutante: `<` por `<=`, límite más uno, condición negada, comprobación eliminada, error ignorado, valor por defecto distinto, orden de dos pasos, permiso omitido.
3. **Ejecuta** toda la batería con cada uno y anota qué prueba falla primero. Restaura siempre.
4. **Clasifica:**
   - *Detectado:* alguna prueba falla por el motivo correcto.
   - *Superviviente:* todo sigue en verde.
   - *Equivalente:* el comportamiento no cambia. Justifícalo; es la excusa habitual.
   - *Inválido:* no compila o agota el tiempo por otra causa.
5. **Para cada superviviente**, escribe una prueba de comportamiento que falle con él y pase sin él. Si no puedes, quizá ese código sobra.
6. **Repite** solo con los supervivientes.

## Cuenta bien

`detectados / (total − equivalentes − inválidos)`. Publica también el recuento bruto, la lista de mutantes, el commit y la orden. Un 100 % se refiere a los mutantes que elegiste.

## Prioriza

Autorización, dinero, validación de entradas, borrado, concurrencia y restauración. En los controles de seguridad, el mutante más útil consiste en quitar el control: si nada falla, no estaba probado.

## Trampas

- Una prueba que falla con cualquier cambio está atada a la implementación.
- La herramienta marca «detectado» porque la batería ya estaba roja.
- Pruebas añadidas que copian la fórmula del código.
