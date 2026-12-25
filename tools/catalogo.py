#!/usr/bin/env python3
"""Valida, empaqueta, verifica e indexa Capabilities. Nunca ejecuta su contenido."""
import argparse, base64, hashlib, json, stat, sys, zipfile
from pathlib import Path, PurePosixPath

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.serialization import load_pem_private_key, load_pem_public_key
from jsonschema import Draft202012Validator

RAIZ = Path(__file__).resolve().parent.parent
ESQUEMA = json.loads((RAIZ / "schemas/capability.schema.json").read_text("utf-8"))
TIPO = "application/vnd.octp.capability+json;version=0.1-draft"
FUENTE, SOBRE = "capability.json", "capability.ocp"
MAX_ARCHIVOS, MAX_ARCHIVO, MAX_TOTAL = 1000, 10 * 2**20, 50 * 2**20


class Fallo(Exception):
    pass


def exigir(condicion, mensaje):
    if not condicion:
        raise Fallo(mensaje)


def leer_json(datos, nombre):
    try:
        return json.loads(datos)
    except ValueError as e:
        raise Fallo(f"{nombre}: JSON inválido ({e})")


def ruta_segura(ruta):
    p = PurePosixPath(ruta)
    return bool(p.parts) and not p.is_absolute() and ".." not in p.parts \
        and "\\" not in ruta and ":" not in ruta and "\0" not in ruta and str(p) == ruta


def comprobar(decl, rutas):
    """Esquema, rutas existentes y cierre de las necesidades declaradas."""
    errores = [f"{'/'.join(map(str, e.path)) or 'raíz'}: {e.message}"
               for e in Draft202012Validator(ESQUEMA).iter_errors(decl)]
    exigir(not errores, "declaración inválida:\n  " + "\n  ".join(errores))
    citadas = decl["semantics"] + decl["procedure"] + decl["judgment"] \
        + decl["evidence"]["resources"] + list(decl["entrypoints"].values())
    requisitos = {r["id"] for r in decl["requirements"]}
    faltan = [r for r in citadas if r not in rutas]
    for n in decl["needs"]:
        destino = n["resolved_by"]
        es_req = destino.startswith("requirement:")
        if (es_req and destino[12:] not in requisitos) or (not es_req and destino not in rutas):
            faltan.append(f"{n['concept']} -> {destino}")
    exigir(not faltan, "referencias sin resolver: " + "; ".join(faltan))


def cargar_carpeta(carpeta):
    carpeta = Path(carpeta)
    exigir((carpeta / FUENTE).is_file(), f"{carpeta}: falta {FUENTE}")
    recursos = {}
    for p in sorted(carpeta.rglob("*")):
        rel = p.relative_to(carpeta).as_posix()
        exigir(not p.is_symlink(), f"enlace simbólico no admitido: {rel}")
        if p.is_file() and rel != FUENTE:
            exigir(rel != SOBRE, f"{SOBRE} lo genera la herramienta")
            exigir(ruta_segura(rel), f"ruta no admitida: {rel}")
            recursos[rel] = p.read_bytes()
    for r in ("README.md", "LICENSE"):
        exigir(r in recursos, f"{carpeta}: falta {r}")
    decl = leer_json((carpeta / FUENTE).read_bytes(), FUENTE)
    exigir("inventory" not in decl, "inventory se genera al empaquetar")
    comprobar(decl, recursos)
    return decl, recursos


def pae(tipo, cuerpo):
    """Codificación previa a la firma de DSSE v1."""
    t = tipo.encode()
    return b"DSSEv1 %d %s %d %s" % (len(t), t, len(cuerpo), cuerpo)


def empaquetar(carpeta, salida, clave=None):
    decl, recursos = cargar_carpeta(carpeta)
    decl["inventory"] = [{"path": r, "size": len(d), "sha256": hashlib.sha256(d).hexdigest()}
                         for r, d in sorted(recursos.items())]
    cuerpo = json.dumps(decl, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    firmas = []
    if clave:
        privada = load_pem_private_key(Path(clave).read_bytes(), None)
        firmas = [{"sig": base64.b64encode(privada.sign(pae(TIPO, cuerpo))).decode()}]
    sobre = json.dumps({"payloadType": TIPO, "payload": base64.b64encode(cuerpo).decode(),
                        "signatures": firmas}, indent=2).encode()
    salida = Path(salida)
    salida.mkdir(parents=True, exist_ok=True)
    destino = salida / f"{decl['id']}-{decl['version']}.zip"
    with zipfile.ZipFile(destino, "w", zipfile.ZIP_DEFLATED) as z:
        for ruta, datos in [(SOBRE, sobre), *sorted(recursos.items())]:
            info = zipfile.ZipInfo(ruta, (1980, 1, 1, 0, 0, 0))  # fecha fija: ZIP reproducible
            info.compress_type, info.external_attr = zipfile.ZIP_DEFLATED, 0o644 << 16
            z.writestr(info, datos)
    return destino


def leer_acotado(z, info):
    with z.open(info) as f:
        datos = f.read(MAX_ARCHIVO + 1)
    exigir(len(datos) <= MAX_ARCHIVO, f"{info.filename}: supera el tamaño máximo")
    return datos


def verificar(ruta_zip, clave_publica=None):
    """Lee el ZIP sin extraerlo. Devuelve (declaración, firma_verificada)."""
    try:
        with zipfile.ZipFile(ruta_zip) as z:
            infos = z.infolist()
            exigir(len(infos) <= MAX_ARCHIVOS, "demasiados archivos")
            nombres = [i.filename for i in infos]
            exigir(len({n.casefold() for n in nombres}) == len(nombres), "entradas duplicadas")
            for i in infos:
                exigir(ruta_segura(i.filename), f"ruta no admitida: {i.filename}")
                exigir(not stat.S_ISLNK(i.external_attr >> 16), f"enlace simbólico: {i.filename}")
            exigir(sum(i.file_size for i in infos) <= MAX_TOTAL, "contenido demasiado grande")
            exigir(SOBRE in nombres, f"falta {SOBRE} en la raíz")
            datos = {i.filename: leer_acotado(z, i) for i in infos}
    except (zipfile.BadZipFile, RuntimeError, NotImplementedError) as e:
        raise Fallo(f"ZIP ilegible: {e}")
    sobre = leer_json(datos.pop(SOBRE), SOBRE)
    try:
        tipo, firmas = sobre["payloadType"], [base64.b64decode(f["sig"], validate=True) for f in sobre["signatures"]]
        cuerpo = base64.b64decode(sobre["payload"], validate=True)
    except (KeyError, TypeError, ValueError):
        raise Fallo("sobre DSSE mal formado")
    exigir(tipo == TIPO, f"tipo de contenido desconocido: {tipo}")

    firmada = False
    if clave_publica:
        publica = load_pem_public_key(Path(clave_publica).read_bytes())
        for f in firmas:
            try:
                publica.verify(f, pae(tipo, cuerpo))
                firmada = True
            except InvalidSignature:
                pass
        exigir(firmada, "ninguna firma corresponde a la clave indicada")

    decl = leer_json(cuerpo, "declaración")
    comprobar(decl, datos)
    exigir("inventory" in decl, "falta el inventario")
    inventario = {r["path"]: r for r in decl["inventory"]}
    exigir(len(inventario) == len(decl["inventory"]), "inventario con rutas repetidas")
    exigir(set(inventario) == set(datos),
           f"inventario y contenido difieren: {sorted(set(inventario) ^ set(datos))}")
    for ruta, d in datos.items():
        r = inventario[ruta]
        exigir(r["size"] == len(d) and r["sha256"] == hashlib.sha256(d).hexdigest(), f"{ruta}: la huella no coincide")
    return decl, firmada


ESTADO = {"active": "vigente", "withdrawn": "retirada"}
EVIDENCIA = {"not_evaluated": "sin evaluar", "partial": "parcial", "evaluated": "evaluada"}


def construir_indice(raiz=RAIZ):
    retiradas = {}
    for r in leer_json((raiz / "retiradas.json").read_bytes(), "retiradas.json"):
        exigir(all(r.get(k) for k in ("publisher", "id", "version", "issuer", "effective", "reason")),
               "retirada incompleta: hacen falta publisher, id, version, issuer, effective y reason")
        retiradas[r["publisher"], r["id"], r["version"]] = r
    entradas, vistas = [], set()
    for f in sorted((raiz / "capabilities").glob(f"*/{FUENTE}")):
        d, _ = cargar_carpeta(f.parent)
        clave = d["publisher"], d["id"], d["version"]
        exigir(clave not in vistas, f"edición repetida: {clave}")
        exigir(f.parent.name == d["id"], f"la carpeta {f.parent.name} debe llamarse {d['id']}")
        vistas.add(clave)
        entradas.append({
            **{k: d[k] for k in ("publisher", "id", "version", "name", "license")},
            "purpose": d["family"]["purpose"], "exclusions": d["family"]["exclusions"],
            "requirements": d["requirements"], "effects": d["limits"]["effects"],
            "evidence": d["evidence"]["status"], "routes": sorted(d["entrypoints"]),
            "status": "withdrawn" if clave in retiradas else "active",
            "withdrawal": retiradas.get(clave), "path": f.parent.relative_to(raiz).as_posix()})
    huerfanas = set(retiradas) - vistas
    exigir(not huerfanas, f"retiradas sin edición: {sorted(huerfanas)}")
    indice = json.dumps({"profile": "octp/0.1-draft", "capabilities": entradas}, ensure_ascii=False, indent=2) + "\n"
    celda = lambda s: s.replace("|", "\\|").replace("\n", " ")
    md = ["# Catálogo", "", "Generado por `tools/catalogo.py indexar`. No editar a mano.", "",
          "| Capability | Versión | Propósito | Evidencia | Estado |", "|---|---|---|---|---|"]
    md += [f"| [{celda(e['name'])}]({e['path']}/) | {e['version']} | {celda(e['purpose'])} | "
           f"{EVIDENCIA[e['evidence']]} | {ESTADO[e['status']]} |" for e in entradas]
    return {"index.json": indice, "CATALOGO.md": "\n".join(md) + "\n"}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    s = p.add_subparsers(dest="orden", required=True)
    a = s.add_parser("validar", help="comprueba una carpeta"); a.add_argument("carpeta")
    a = s.add_parser("empaquetar", help="genera el ZIP con capability.ocp"); a.add_argument("carpeta")
    a.add_argument("--clave", help="clave privada Ed25519 en PEM"); a.add_argument("--salida", default="dist")
    a = s.add_parser("verificar", help="comprueba un ZIP sin extraerlo"); a.add_argument("zip")
    a.add_argument("--clave-publica", help="clave Ed25519 del editor, obtenida por otra vía")
    a = s.add_parser("indexar", help="regenera el catálogo")
    a.add_argument("--comprobar", action="store_true", help="falla si está desactualizado")
    o = p.parse_args()
    try:
        if o.orden == "validar":
            d, _ = cargar_carpeta(o.carpeta)
            print(f"Correcta: {d['id']} {d['version']}")
        elif o.orden == "empaquetar":
            print(empaquetar(o.carpeta, o.salida, o.clave), "(firmado)" if o.clave else "(SIN FIRMAR)")
        elif o.orden == "verificar":
            d, firmada = verificar(o.zip, o.clave_publica)
            print(f"Íntegra: {d['id']} {d['version']}. Firma:", "verificada" if firmada else "NO comprobada")
        else:
            for nombre, texto in construir_indice().items():
                f = RAIZ / nombre
                if o.comprobar:
                    exigir(f.is_file() and f.read_text("utf-8") == texto, f"{nombre} desactualizado: ejecuta indexar")
                else:
                    f.write_text(texto, "utf-8")
            print("Catálogo al día")
    except (Fallo, OSError) as e:
        sys.exit(f"Error: {e}")


if __name__ == "__main__":
    main()
