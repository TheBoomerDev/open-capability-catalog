---
name: trabajar-en-bucle
description: "Diseña un ciclo en el que un agente repite trabajo por sí mismo con tareas pequeñas, estado en disco, comprobación externa y condiciones de parada. Úsala para trabajo autónomo largo, nocturno o de mejora continua (agent loop, ralph, looping, autonomous, overnight, autoresearch)."
---

# Trabajar en bucle

Un bucle multiplica lo que ya funciona. Si una vuelta hecha a mano no sale bien, automatizarla produce errores más deprisa.

## Dos tipos

| Tipo | Avanza cuando | Termina cuando |
|---|---|---|
| **Lista** | Una tarea pasa su comprobación | No quedan tareas |
| **Mejora** | La medida sube sin romper lo demás | Se alcanza el objetivo o deja de mejorar |

## Piezas

1. **Tareas que caben en una vuelta.** Si no puedes describirla en tres frases, divídela. Ordénalas por dependencia.
2. **Contexto limpio en cada vuelta.** El estado vive en archivos: tareas, decisiones, aprendizajes y commits.
3. **Comprobación que el agente no puede editar**: pruebas, tipos, medida, revisión visual.
4. **Un cambio por vuelta**, guardado si pasa y deshecho si no.
5. **Registro**: qué intentó, resultado y motivo, también de lo descartado.

## Freno

Escríbelo antes de arrancar:

- número máximo de vueltas, tiempo y gasto;
- **tres fallos iguales seguidos** → parar y explicar;
- dos vueltas sin progreso → parar;
- presupuesto casi agotado → cerrar en limpio;
- archivo o señal que la persona puede usar para detenerlo.

Trabaja en una rama o copia. Nada de publicar, fusionar, borrar datos ni gastar sin un permiso concreto.

## Trampas

- **Aprobarse solo.** Quien hace no decide si está hecho.
- **Aprender la prueba.** Reserva casos que el bucle no vea y úsalos al final.
- **Acumular** instrucciones tras cada fallo. Corrige lo mínimo que cambia la decisión.
- **Reintentar una acción externa** sin mirar si la anterior llegó a hacerse.
- **Bajar el listón** para que pase. Un cambio en las pruebas detiene el bucle.

## Primera ejecución

Tres vueltas mirando. Después, diez sin mirar, y revisa todo. Solo entonces déjalo una noche.

## Al terminar

Resumen por tarea: hecho, descartado y bloqueado, con enlaces. Los cambios llegan como borrador para que alguien los revise. Diez cambios pequeños se revisan; uno de tres mil líneas, no.
