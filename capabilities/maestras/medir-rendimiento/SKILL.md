---
name: medir-rendimiento
description: "Mejora la velocidad o el consumo a partir de mediciones, no de intuiciones, y evita que empeore después. Úsala ante lentitud, consumo de memoria, consultas pesadas o presupuestos de rendimiento (performance, slow, latency, profiling, N+1, Core Web Vitals)."
---

# Medir y mejorar el rendimiento

1. **Fija el objetivo.** Qué operación, con qué datos, en qué equipo y qué cifra sería suficiente. Usa percentiles: la media esconde a quien peor lo pasa.
2. **Mide la base.** Mismo entorno, varias repeticiones, anota la variación. Datos de tamaño realista.
3. **Encuentra dónde se va el tiempo** con un perfilador, el plan de la consulta o la cascada de red. Reparte el total: si una parte pesa el 5 %, arreglarla no se notará.
4. **Formula una causa** y predice cuánto mejorará.
5. **Cambia una cosa** y repite la misma medida.
6. **Decide.** Si la mejora no supera la variación, deshaz el cambio.
7. **Protege** con un límite en las pruebas o una alerta.

## Dónde mirar primero

| Síntoma | Sospecha habitual |
|---|---|
| Crece con el número de filas | Una consulta por elemento, falta de índice, carga completa en memoria |
| Lento solo la primera vez | Arranque, conexión, caché fría |
| Lento con muchos usuarios | Bloqueos, agotamiento de conexiones, trabajo en serie |
| La página tarda en verse | Respuesta del servidor, recursos que bloquean, imagen principal |
| La página responde tarde | Trabajo largo en el hilo principal |
| La página salta | Tamaños sin reservar |

En web, las referencias habituales son LCP hasta 2,5 s, INP hasta 200 ms y CLS hasta 0,1, medidas con usuarios reales.

## Arreglos, del más barato al más caro

No hacerlo. Hacerlo una vez. Hacerlo por lotes. Hacerlo después. Hacerlo en paralelo. Guardarlo en caché, con una regla clara de cuándo deja de valer. Cambiar el algoritmo. Cambiar la arquitectura.

## Trampas

- Comparar con la caché caliente en una versión y fría en la otra. Alterna el orden.
- Medir en modo de desarrollo.
- Optimizar una prueba que no se parece al uso real.
- Mejorar la velocidad perdiendo exactitud, sin decirlo.

## Entrega

Antes, después, variación, condiciones para repetirlo y qué se sacrificó.
