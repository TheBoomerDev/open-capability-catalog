# Formato

Concreción provisional del perfil OCTP. Las decisiones marcadas con † son de este repositorio; la [tesis](tesis/Exogenous_Training_ES.md) las deja abiertas.

## Carpeta de origen

Cada Capability vive en `capabilities/<id>/`, con `README.md`, `LICENSE` y `capability.json`. El resto (`context/`, `skills/`, `criteria/`, `tests/`, `scripts/`, `evidence/`…) se incluye solo si permite tomar o comprobar una decisión.

`capability.json` sigue [este esquema](../schemas/capability.schema.json) †.

La versión `0.2` añade campos opcionales: `kind` (skill, comando, agente, guardarraíl o contexto), `origin`, `tags`, `related`, `improves` (Capabilities cuyo criterio reúne) y `sources` (de dónde sale cada criterio de una síntesis). Las declaraciones `0.1` siguen siendo válidas.

## Base compartida †

Muchas habilidades de Savia usan los mismos scripts, que se localizan entre sí por ruta. En lugar de repetirlos en cada carpeta, `compartido/savia/` guarda una sola copia con la disposición original y `compartido/savia.json` registra el commit y la huella de cada archivo.

`compartido.json`, junto a `capability.json`, indica qué archivos toma la Capability. Al empaquetar se resuelven y el ZIP sale con ellos dentro. El cierre sigue las citas directas de las instrucciones y todo lo que necesita el código. Los documentos citados por otros documentos se resuelven en el espacio de trabajo, y por eso figura como requisito.

### Convertir una versión nueva de Savia

```bash
git clone --depth 1 https://github.com/gonzalezpazmonica/savia /tmp/savia
python tools/importar_savia.py /tmp/savia
python tools/catalogo.py indexar
```

Antes de publicar, sube `VERSION` en el importador. La conversión lee el clon sin ejecutarlo, se detiene si detecta posibles secretos y deja en `compartido/savia-informe.json` las referencias que no se pueden resolver. Ahora hay 117 Capabilities con alguna; la mayoría apunta a archivos que tampoco existen en Savia o que se crean al usarla.

Las declaraciones se deducen del texto original. Requisitos y efectos proceden de patrones, así que pueden omitir o añadir alguno.

## Contenido remoto †

Las adoptadas solo llevan `capability.json` y `remoto.json`, que apunta a un manifiesto de `externas/` con el repositorio, el commit y la huella de cada archivo. El contenido se descarga al cargarla o empaquetarla, y se comprueba antes de usarlo. Las rutas conservan la disposición del repositorio original para que sus enlaces funcionen.

## Paquete

`empaquetar` genera un ZIP con un `capability.ocp` en la raíz: un sobre [DSSE](https://github.com/secure-systems-lab/dsse) cuyo contenido es la declaración más un inventario de rutas, tamaños y huellas SHA-256. El inventario cubre todos los recursos salvo el propio sobre.

La firma es Ed25519 †. Sin `--clave` se obtiene un paquete de prueba sin firmar.

```bash
openssl genpkey -algorithm ed25519 -out editor.pem
openssl pkey -in editor.pem -pubout -out editor.pub
python tools/catalogo.py empaquetar capabilities/<id> --clave editor.pem
python tools/catalogo.py verificar dist/<id>-<version>.zip --clave-publica editor.pub
```

Guarda `editor.pem` fuera del repositorio. Quien recibe el paquete debe obtener la clave pública por una vía en la que ya confíe.

## Qué comprueban las herramientas

- La declaración cumple el esquema.
- Las rutas citadas existen y cada necesidad declarada se resuelve dentro o mediante un requisito.
- El ZIP carece de rutas ambiguas, duplicados, enlaces simbólicos y recursos sin declarar, y respeta los límites de tamaño †.
- Las huellas coinciden y, si se aporta clave, la firma es válida.

## Qué queda fuera

- Los supuestos que nadie escribió. Se detectan probando la Capability en otro entorno.
- La calidad o la seguridad del contenido.
- La vigencia: una firma antigua puede ser válida tras una retirada. Consulta `retiradas.json`.
- Los cambios que publique después un repositorio externo. Cada fuente está fijada a un commit.
