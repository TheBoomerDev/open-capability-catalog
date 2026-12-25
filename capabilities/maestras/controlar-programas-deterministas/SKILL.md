---
name: controlar-programas-deterministas
description: "Maneja Blender, Audacity, OBS, GIMP, Inkscape, LibreOffice, FreeCAD, QGIS, KiCad, FFmpeg y similares por su API, terminal o formato de archivo, con resultados repetibles y verificados. Úsala cuando un programa existente haga mejor el trabajo que generar el resultado con IA (automation, headless, CLI, blender, audacity, obs studio, deterministic)."
---

# Controlar programas de escritorio con precisión

El modelo decide **qué** hacer; el programa lo ejecuta. Si existe software que calcula, convierte o dibuja con exactitud, úsalo en lugar de imitar su resultado.

## Elige la vía más estable

1. **Órdenes o modo sin ventana:** `blender --background`, `soffice --headless`, `ffmpeg`, `inkscape --export…`, `kicad-cli`, `openscad`.
2. **API o scripts del programa:** Python en Blender, FreeCAD, GIMP y QGIS.
3. **Conexión oficial o MCP:** OBS por WebSocket, Audacity por su canal de scripts.
4. **Formato del archivo**, si está documentado.
5. **Ratón y pantalla**, solo si no queda otra: es lento y frágil.

| Tarea | Programa |
|---|---|
| 3D, render, animación | Blender |
| Audio | Audacity, SoX, FFmpeg |
| Escenas y grabación | OBS Studio |
| Vídeo | FFmpeg, Kdenlive, Shotcut |
| Imagen y vector | GIMP, Krita, Inkscape |
| Ofimática y PDF | LibreOffice |
| Piezas | FreeCAD, OpenSCAD |
| Mapas | QGIS |
| Partituras | MuseScore |
| Circuitos | KiCad |

## Procedimiento

1. **Comprueba** que está instalado y su versión. Las API cambian entre versiones: consulta la ayuda local.
2. **Trabaja sobre una copia.** Si la persona lo tiene abierto con cambios sin guardar, pregunta.
3. **Inspecciona** el archivo: unidades, escala, frecuencia, duración, capas, fuentes.
4. **Guion pequeño y repetible**, con parámetros arriba. Semilla fija si hay azar.
5. **Muestra barata** antes de lo caro: un fotograma, diez segundos, baja resolución.
6. **Comprueba el resultado**, no el código de salida: ábrelo, míralo o escúchalo; mide duración, tamaño, picos y dimensiones. Un proceso puede acabar «bien» con un archivo negro, mudo o vacío.
7. **Entrega** resultado, proyecto editable y la orden.

## Errores habituales

- Efectos que se ven en la ventana y se pierden al exportar por otra vía.
- Tiempos que se desplazan por fotogramas no enteros.
- Fuentes que faltan y se sustituyen en silencio.
- Metros por milímetros al exportar.
- Rutas con espacios y sobrescritura sin avisar.

## Cuidado

Los archivos de proyecto pueden contener código: abre los ajenos con la ejecución automática desactivada. Instala complementos y paquetes desde su origen y comprueba que el nombre existe y es de quien dice. Emitir en directo o grabar pantalla y micrófono exige permiso expreso en ese momento.
