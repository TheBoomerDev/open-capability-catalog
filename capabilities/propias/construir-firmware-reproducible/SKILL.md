---
name: construir-firmware-reproducible
description: "Consigue que dos compilaciones independientes produzcan el mismo binario y que se sepa qué hay dentro, en STM32, nRF, ESP32, RP2040 o AVR. Úsala al preparar entregas de firmware, integración continua o auditoría (firmware, reproducible build, Zephyr, ESP-IDF, Pico SDK, embedded, SBOM)."
---

# Construir firmware reproducible

«Vuelve a compilar» es repetible. **Reproducible** es obtener los mismos bytes en dos máquinas.

## Fija todo

| Plataforma | Fija |
|---|---|
| **Zephyr** | `west manifest --freeze`, SDK, Python, `.config` y árbol de dispositivos finales |
| **ESP-IDF** | Versión, `dependencies.lock`, `sdkconfig`, tabla de particiones y `CONFIG_APP_REPRODUCIBLE_BUILD=y` |
| **Pico SDK** | Commit del SDK y submódulos, placa, plataforma y compilador |
| **Arduino / AVR** | Placa exacta, núcleo, bibliotecas y compilador |

Añade el contenedor o la definición del entorno. «latest» no es una versión.

## Quita lo que varía

Fecha y hora en macros, rutas absolutas, orden de archivos, identificadores de compilación, idioma y zona horaria. Usa `SOURCE_DATE_EPOCH` y remapeo de rutas.

## Comprueba

1. Compila dos veces, en carpetas **y máquinas** distintas, desde cero.
2. Compara huellas del archivo que se graba, no solo del intermedio.
3. Si difieren, `diffoscope` indica dónde.
4. Introduce una diferencia a propósito y comprueba que la detectas.

## Separa la firma

La firma y los datos únicos de cada equipo cambian el archivo: compara antes de firmar. Las claves no viven en el repositorio ni en el registro de integración.

## Entrega

Commit, versiones, configuración final, tamaño, huella, lista de componentes con licencia y órdenes exactas. Conserva los símbolos de depuración.

## No confundas

Que sea reproducible no indica que sea correcto, seguro ni que cumpla los tiempos. Eso exige pruebas en la placa: arranque, periféricos, consumo, perro guardián, corte de alimentación durante la actualización y vuelta atrás. Grabar eFuses o activar arranque seguro puede ser **irreversible**: pide permiso.
