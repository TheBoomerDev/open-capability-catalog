# Cómo proponer una Capability

1. Copia `capabilities/independencia-de-fuentes` a `capabilities/<id>` y adapta `capability.json`.
2. Elimina datos personales, secretos y material que no tengas derecho a distribuir.
3. Declara en `needs` cada concepto o recurso del que dependa una decisión, y dónde se resuelve.
4. Usa `not_evaluated` mientras no haya resultados. Con `partial` o `evaluated`, adjunta la evidencia e indica su alcance.
5. Ejecuta `python tools/catalogo.py indexar` y `python -m unittest discover -s tests`.
6. Abre una pull request.

La revisión comprueba si alguien ajeno a la práctica puede aplicarla, o al menos decir con precisión qué le falta.

## Antes de añadir una

Busca primero: `python tools/capacidades.py buscar "lo que hace"`. Si ya hay una con ese propósito, mejórala con tu criterio y añade la fuente en `sources` y `procedencia.md`. Una Capability nueva cubre un hueco. Si el texto es de otro autor, sigue [este proceso](docs/seleccion.md#actualizar-o-añadir-una-fuente).

## Nuevas versiones y retiradas

Una edición publicada no se modifica: cualquier cambio de contenido sube `version`. El catálogo muestra la última; las anteriores quedan en el historial y en los ZIP publicados.

Para retirar una edición, añade a `retiradas.json` un objeto con `publisher`, `id`, `version`, `issuer`, `effective` y `reason`.

## Capabilities de Savia

No edites a mano `capabilities/savia/`, `compartido/`, `capabilities/adoptadas/` ni los manifiestos de `externas/`: se regeneran. Corrige el original en Savia y [vuelve a convertirlo](docs/formato.md#convertir-una-versión-nueva-de-savia).
