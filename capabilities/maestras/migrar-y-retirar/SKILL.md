---
name: migrar-y-retirar
description: "Sustituye o elimina código, APIs, datos o servicios sin dejar a nadie atrás y con vuelta atrás. Úsala al reemplazar una librería, cambiar un esquema, apagar una función o quitar código muerto (migration, deprecation, legacy, sunset, upgrade)."
---

# Migrar y retirar

## Decide si procede

¿Qué aporta todavía? ¿Quién depende de ello, incluido lo que no se ve en el código: tareas programadas, informes, socios, personas? ¿El sustituto cubre los usos reales, también los raros? ¿Cuánto cuesta no hacerlo? Si no existe sustituto, constrúyelo antes de anunciar nada.

## Inventario

Busca por nombre, por cadena, por configuración y por datos de uso. Una búsqueda sin resultados no demuestra que no se use: puede cargarse por nombre construido o desde otro repositorio. Añade un registro de uso si tienes tiempo de esperar.

## Fases

1. **Ampliar.** Lo nuevo convive con lo viejo. Nada se rompe.
2. **Migrar** a quienes lo usan, por lotes que se puedan deshacer. Automatiza lo mecánico y revisa una muestra.
3. **Comparar.** Ejecuta los dos con la misma entrada y mira las diferencias. Decide cuáles son errores y cuáles eran el error antiguo.
4. **Cortar.** Impide usos nuevos de lo viejo.
5. **Retirar** código, pruebas, documentación, permisos, tareas y alertas.

En datos: copia de seguridad **restaurada en una prueba**, migración repetible, lotes pequeños, recuento antes y después. Borrar columnas va en un despliegue distinto y posterior.

## Reglas

- Quien retira hace el trabajo de migrar o entrega la herramienta. Un aviso no migra a nadie.
- Aviso opcional si lo viejo es estable. Fecha límite solo si hay riesgo o un coste que no se puede sostener.
- Define antes qué señal obliga a volver atrás, y ensáyalo.
- Un sistema a medio migrar indefinidamente cuesta más que cualquiera de los dos.

## Entrega

Qué se retiró, prueba de que nadie lo usa, diferencias aceptadas y quién las aceptó, y cómo volver.
