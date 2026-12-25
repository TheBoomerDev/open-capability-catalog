---
name: cerrar-con-evidencia
description: "Comprueba que un trabajo está hecho antes de afirmarlo, con órdenes recién ejecutadas y requisito por requisito. Úsala antes de decir «listo», hacer commit, abrir una PR o dar por bueno lo que entrega otro agente (verification, done, definition of done, evidence)."
---

# Cerrar con evidencia

Que una escritura salga bien no prueba que el entregable sirva. Cada afirmación necesita su comprobación, hecha ahora.

## Procedimiento

1. **Recupera lo que se pidió** en sus palabras literales y numéralo. No uses tu resumen: suele haber perdido algo.
2. **Asigna a cada punto una comprobación** que pueda fallar. Si no se te ocurre ninguna, el punto está mal definido; acláralo.
3. **Ejecuta la orden completa.** Lee la salida entera, el código de salida y el recuento. Una ejecución anterior o parcial no vale.
4. **Reabre el entregable** como lo hará quien lo reciba: abre el archivo, visita la página, instala desde cero.
5. **Mira la diferencia real** (`git status`, `git diff`). Busca cambios que nadie pidió y archivos olvidados.
6. **Declara el estado.**

| Afirmación | Prueba suficiente | Insuficiente |
|---|---|---|
| Las pruebas pasan | Salida de ahora con cero fallos y el número esperado de pruebas | «Deberían pasar», una ejecución previa |
| El fallo está resuelto | El síntoma original ya no ocurre | El código ha cambiado |
| La prueba nueva protege | Falla al retirar el arreglo | Pasa una vez |
| El agente terminó | Su diferencia y las pruebas, revisadas por ti | Su mensaje de éxito |
| Se cumplen los requisitos | Lista punto por punto | Todo en verde |
| Está publicado | El remoto muestra ese commit | La orden no dio error |

## Afirmaciones que se comprueban con código

Recuentos, porcentajes, existencia de archivos y «ninguna prueba omitida» se verifican con una orden. Un modelo que hace de juez cuenta mal, y la confianza que declara apenas distingue aciertos de errores.

## Señales de cierre falso

- Cero pruebas ejecutadas también acaba en verde.
- Una prueba se ha borrado, saltado o relajado durante el trabajo.
- Un fallo se tragó una excepción o un `|| true`.
- Una respuesta perdida no es un rechazo. Consulta si el efecto ocurrió antes de repetirlo.

## Entrega

Primero lo que falta o ha salido mal, con su coste. Después lo hecho, cada cosa con su prueba. Usa «sin comprobar» cuando toque: es una respuesta válida.
