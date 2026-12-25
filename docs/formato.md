# Formato

Concreción provisional del perfil OCTP. Las decisiones marcadas con † son de este repositorio; la [tesis](tesis/Exogenous_Training_ES.md) las deja abiertas.

## Carpeta de origen

Cada Capability vive en `capabilities/<id>/`, con `README.md`, `LICENSE` y `capability.json`. El resto (`context/`, `skills/`, `criteria/`, `tests/`, `scripts/`, `evidence/`…) se incluye solo si permite tomar o comprobar una decisión.

`capability.json` sigue [este esquema](../schemas/capability.schema.json) †.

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
- La indexación de repositorios externos, todavía sin implementar.
