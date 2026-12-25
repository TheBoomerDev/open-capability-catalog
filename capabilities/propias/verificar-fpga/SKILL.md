---
name: verificar-fpga
description: "Elige cadena abierta y dispositivo, simula, prueba propiedades y separa lo demostrado de lo supuesto. Úsala con Verilog, SystemVerilog, VHDL, Yosys, nextpnr, cocotb o verificación formal (FPGA, HDL, RTL, formal verification, simulation, Yosys)."
---

# Diseñar y verificar en FPGA con herramientas abiertas

## Elige el dispositivo con la cadena

Que Yosys sepa sintetizar una familia no significa que exista un flujo completo hasta el archivo final. Comprueba **chip, encapsulado y bloques** en la versión que vas a usar.

| Familia | Cadena abierta |
|---|---|
| Lattice iCE40 | Yosys, nextpnr, IceStorm. La más rodada para lógica pequeña |
| Lattice ECP5 | Yosys, nextpnr, Trellis. Más capacidad |
| Gowin | Apicula: depende mucho del modelo |
| Otras | Mira el estado antes de comprar |

## Verifica por capas

1. **Contrato:** reinicio, latencia, qué ocurre si se lee y escribe a la vez, qué pasa lleno y vacío.
2. **Análisis estático** con Verilator. Corrige anchos, enganches y asignaciones múltiples.
3. **Simulación** con comprobación automática: Icarus, Verilator, GHDL o cocotb. Mirar ondas ayuda a depurar; no es una prueba.
4. **Formal** con SBY para control, colas y protocolos.
5. **Síntesis y colocación:** recursos y **frecuencia tras el rutado**.
6. **Placa.**

## Leer un resultado formal

- **Acotado hasta N ciclos** sin fallo: no hay fallo hasta N. Nada más.
- **Prueba** completa: vale para todo estado alcanzable, con los supuestos dados.
- **Cobertura:** existe un camino. Demuestra que la propiedad no es vacía.
- Desconocido, tiempo agotado o herramienta ausente es **no probado**.

Unos supuestos demasiado fuertes hacen que todo pase. Introduce un error a propósito, uno por propiedad: si la prueba sigue verde, no sirve.

## Donde más se falla

Cruces de reloj sin sincronizar, reinicio asíncrono al soltarse, valores sin inicializar que un simulador de dos estados oculta, memoria que no se infiere, y restricciones de reloj que faltan: sin ellas, el informe temporal no dice nada.

## Entrega

Versiones, semilla, restricciones, informe temporal, pruebas ejecutadas y las que no. Una buena simulación no demuestra ni tiempos ni comportamiento eléctrico.
