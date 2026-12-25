#!/usr/bin/env python3
"""Valida, empaqueta, verifica e indexa Capabilities. Nunca ejecuta su contenido."""
import argparse, base64, functools, hashlib, json, stat, sys, zipfile
from pathlib import Path, PurePosixPath

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.serialization import load_pem_private_key, load_pem_public_key
from jsonschema import Draft202012Validator

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cierre import Fondo

RAIZ = Path(__file__).resolve().parent.parent
ESQUEMA = json.loads((RAIZ / "schemas/capability.schema.json").read_text("utf-8"))
VALIDADOR = Draft202012Validator(ESQUEMA)
TIPOS = {f"application/vnd.octp.capability+json;version={v}": f"octp/{v}" for v in ("0.1-draft", "0.2-draft")}
FUENTE, SOBRE, COMPARTIDO, REMOTO = "capability.json", "capability.ocp", "compartido.json", "remoto.json"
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
               for e in VALIDADOR.iter_errors(decl)]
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


@functools.lru_cache(None)
def fondo(nombre):
    exigir(nombre.isidentifier(), f"fondo no admitido: {nombre}")
    m = leer_json((RAIZ / "compartido" / f"{nombre}.json").read_bytes(), nombre)["files"]
    raiz = RAIZ / "compartido" / nombre
    reales = {p.relative_to(raiz).as_posix() for p in raiz.rglob("*") if p.is_file() or p.is_symlink()}
    exigir(reales == set(m), f"el fondo {nombre} no coincide con su manifiesto: {sorted(reales ^ set(m))[:5]}")
    f = Fondo(raiz, m)
    malas = [r for r in m if hashlib.sha256(f.leer(r)).hexdigest() != m[r]["sha256"]]
    exigir(not malas, f"huellas incorrectas en {nombre}: {malas[:5]}")
    return f


@functools.lru_cache(None)
def externa(nombre):
    exigir("/" not in nombre and ".." not in nombre, f"origen no admitido: {nombre}")
    m = leer_json((RAIZ / "externas" / f"{nombre}.json").read_bytes(), nombre)
    malas = [r for r in m["files"] if not ruta_segura(r)]
    exigir(not malas, f"rutas no admitidas en {nombre}: {malas[:5]}")
    return m


def cargar_adoptada(carpeta, traer):
    """El contenido vive en su repositorio. Aquí se comprueba la declaración contra el manifiesto de huellas."""
    exigir({p.name for p in carpeta.iterdir()} == {FUENTE, REMOTO}, f"{carpeta}: una adoptada solo lleva {FUENTE} y {REMOTO}")
    decl, r = (leer_json((carpeta / f).read_bytes(), f) for f in (FUENTE, REMOTO))
    m = externa(r["source"])
    exigir(r["skill"] in m["skills"], f"{carpeta}: ausente del manifiesto {r['source']}")
    ficha = m["skills"][r["skill"]]
    sin = [f for f in ficha["files"] if f not in m["files"]]
    exigir(not sin and ficha["license"] in ficha["files"], f"{carpeta}: manifiesto incompleto {sin[:5]}")
    comprobar(decl, set(ficha["files"]))
    o = decl.get("origin", {})
    exigir((o.get("repository"), o.get("commit")) == (m["repository"], m["commit"]), f"{carpeta}: el origen no coincide con el manifiesto")
    if not traer:
        return decl, {}
    import capacidades
    base = capacidades.traer(r["source"], r["skill"])
    return decl, {f: (base / f).read_bytes() for f in ficha["files"]}


def cargar_carpeta(carpeta, traer=False):
    carpeta = Path(carpeta)
    exigir((carpeta / FUENTE).is_file(), f"{carpeta}: falta {FUENTE}")
    if (carpeta / REMOTO).is_file():
        return cargar_adoptada(carpeta, traer)
    recursos = {}
    for p in sorted(carpeta.rglob("*")):
        rel = p.relative_to(carpeta).as_posix()
        exigir(not p.is_symlink(), f"enlace simbólico no admitido: {rel}")
        if p.is_file() and rel != FUENTE:
            exigir(rel != SOBRE, f"{SOBRE} lo genera la herramienta")
            exigir(ruta_segura(rel), f"ruta no admitida: {rel}")
            recursos[rel] = p.read_bytes()
    if COMPARTIDO in recursos:
        c = leer_json(recursos.pop(COMPARTIDO), COMPARTIDO)
        f = fondo(c["pool"])
        ajenas = [e for e in c["entries"] if e not in f.archivos]
        exigir(not ajenas, f"{carpeta}: entradas ausentes del fondo: {ajenas}")
        for r in f.cierre(c["entries"]):
            exigir(ruta_segura(r) and r not in (SOBRE, FUENTE), f"ruta no admitida: {r}")
            recursos.setdefault(r, f.leer(r))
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
    decl, recursos = cargar_carpeta(carpeta, traer=True)
    decl["inventory"] = [{"path": r, "size": len(d), "sha256": hashlib.sha256(d).hexdigest()}
                         for r, d in sorted(recursos.items())]
    cuerpo = json.dumps(decl, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    tipo = next(t for t, p in TIPOS.items() if p == decl["profile"])
    firmas = []
    if clave:
        privada = load_pem_private_key(Path(clave).read_bytes(), None)
        firmas = [{"sig": base64.b64encode(privada.sign(pae(tipo, cuerpo))).decode()}]
    sobre = json.dumps({"payloadType": tipo, "payload": base64.b64encode(cuerpo).decode(),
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
    exigir(tipo in TIPOS, f"tipo de contenido desconocido: {tipo}")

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
    exigir(decl["profile"] == TIPOS[tipo], "el perfil no coincide con el tipo firmado")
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


# Archivo -> [(título, condición)]. Se reparte en tres para que GitHub pueda mostrarlos.
def en(carpeta, tipo=None):
    return lambda e: e["path"].startswith(f"capabilities/{carpeta}") and tipo in (None, e["kind"])


TABLAS = {
    "CATALOGO.md": [("Maestras", en("maestras/")), ("Propias", lambda e: e["path"].split("/")[1] not in ("maestras", "adoptadas", "savia"))],
    "CATALOGO-SAVIA.md": [("Contexto", en("savia/", "context")), ("Skills", en("savia/", "skill")), ("Comandos", en("savia/", "command")),
                          ("Agentes", en("savia/", "agent")), ("Guardarraíles", en("savia/", "guard"))],
    "CATALOGO-ADOPTADAS.md": None}  # una sección por repositorio


def construir_indice(raiz=RAIZ):
    retiradas = {}
    for r in leer_json((raiz / "retiradas.json").read_bytes(), "retiradas.json"):
        exigir(all(r.get(k) for k in ("publisher", "id", "version", "issuer", "effective", "reason")),
               "retirada incompleta: hacen falta publisher, id, version, issuer, effective y reason")
        retiradas[r["publisher"], r["id"], r["version"]] = r
    entradas, vistas = [], set()
    for f in sorted((raiz / "capabilities").rglob(FUENTE)):
        d, _ = cargar_carpeta(f.parent)
        clave = d["publisher"], d["id"], d["version"]
        exigir(clave not in vistas, f"edición repetida: {clave}")
        exigir(f.parent.name == d["id"], f"la carpeta {f.parent.name} debe llamarse {d['id']}")
        vistas.add(clave)
        compartido, remoto = f.parent / COMPARTIDO, f.parent / REMOTO
        propias = sorted(p.relative_to(f.parent).as_posix() for p in f.parent.rglob("*") if p.is_file() and p.name not in (FUENTE, COMPARTIDO))
        salida = d["family"]["outputs"][0]
        entradas.append({
            **{k: d[k] for k in ("publisher", "id", "version", "name", "license")},
            "kind": d.get("kind", "skill"), "purpose": d["family"]["purpose"],
            **({"summary": salida} if not salida.startswith("Resultado descrito") else {}),
            "exclusions": d["family"]["exclusions"], "requirements": d["requirements"], "effects": d["limits"]["effects"],
            "tags": d.get("tags", []), "related": d.get("related", []), "evidence": d["evidence"]["status"],
            "routes": sorted(d["entrypoints"]), "entry": d["entrypoints"].get("operational") or d["entrypoints"]["cognitive"],
            **({"improves": d["improves"]} if d.get("improves") else {}),
            **({"remote": leer_json(remoto.read_bytes(), REMOTO)["source"]} if remoto.is_file() else
               {"entries": leer_json(compartido.read_bytes(), COMPARTIDO)["entries"] if compartido.is_file() else propias}),
            **({"origin": d["origin"]} if "origin" in d else {}),
            "status": "withdrawn" if clave in retiradas else "active",
            "withdrawal": retiradas.get(clave), "path": f.parent.relative_to(raiz).as_posix()})
    ids = {e["id"] for e in entradas}
    exigir(len(ids) == len(entradas), "hay identificadores repetidos")
    sueltas = {(e["id"], r) for e in entradas for r in [*e["related"], *e.get("improves", [])] if r not in ids}
    exigir(not sueltas, f"relaciones con Capabilities inexistentes: {sorted(sueltas)[:5]}")
    huerfanas = set(retiradas) - vistas
    exigir(not huerfanas, f"retiradas sin edición: {sorted(huerfanas)}")
    filas = ",\n".join(json.dumps(e, ensure_ascii=False, separators=(",", ":")) for e in entradas)
    indice = '{"profile":"octp/0.2-draft","capabilities":[\n' + filas + "\n]}\n"
    celda = lambda s: s.replace("|", "\\|").replace("<", "&lt;").replace("\n", " ")
    corto = lambda s: s if len(s) <= 220 else s[:219].rsplit(" ", 1)[0] + "…"
    fuentes = sorted({e["remote"] for e in entradas if "remote" in e})
    tablas = {k: v for k, v in TABLAS.items() if v}
    # GitHub no muestra archivos Markdown de más de 512 KB: una página por fuente.
    paginas = {f"catalogo/{f}.md": f for f in fuentes}
    tablas.update({a: [(f.replace("+", "/"), lambda e, f=f: e.get("remote") == f)] for a, f in paginas.items()})
    ancla = lambda t: "".join(c for c in t.lower() if c.isalnum() or c in "-_ ").replace(" ", "-")
    salida, puestas = {"index.json": indice}, 0
    for archivo, grupos in tablas.items():
        subir = "../" if archivo in paginas else ""
        md = ["# " + {"CATALOGO.md": "Catálogo", "CATALOGO-SAVIA.md": "Catálogo: Savia"}.get(archivo, "Catálogo: adoptadas"), "",
              "Generado por `tools/catalogo.py indexar`. No editar a mano.", ""]
        grupos = [(t, [e for e in entradas if cond(e)]) for t, cond in grupos]
        puestas += sum(len(es) for _, es in grupos)
        md += [f"- [{t}](#{ancla(t)}): {len(es)}" for t, es in grupos if es]
        if archivo == "CATALOGO.md":
            md += [f"- [Savia](CATALOGO-SAVIA.md): {sum(e['path'].startswith('capabilities/savia/') for e in entradas)}",
                   f"- [Adoptadas de otros repositorios](CATALOGO-ADOPTADAS.md): {sum('remote' in e for e in entradas)}"]
        for t, es in grupos:
            if es:
                md += ["", f"## {t}", "", "| Capability | Propósito | Versión | Licencia | Evidencia | Estado |", "|---|---|---|---|---|---|"]
                md += [f"| [{celda(e['name'])}]({subir}{e['path']}/) | {celda(corto(e['purpose']))} | {e['version']} | {e['license']} | "
                       f"{EVIDENCIA[e['evidence']]} | {ESTADO[e['status']]} |" for e in es]
        salida[archivo] = "\n".join(md) + "\n"
    md = ["# Catálogo: adoptadas", "", "Generado por `tools/catalogo.py indexar`. No editar a mano.", "", "| Fuente | Capabilities | Licencias |", "|---|---:|---|"]
    for a, f in paginas.items():
        suyas = [e for e in entradas if e.get("remote") == f]
        md.append(f"| [{f.replace('+', '/')}]({a.replace('+', '%2B')}) | {len(suyas)} | {', '.join(sorted({e['license'] for e in suyas}))} |")
    salida["CATALOGO-ADOPTADAS.md"] = "\n".join(md) + "\n"
    exigir(puestas == len(entradas), "alguna Capability no aparece en el catálogo, o aparece dos veces")
    return salida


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
                    f.parent.mkdir(exist_ok=True)
                    f.write_text(texto, "utf-8")
            print("Catálogo al día")
    except (Fallo, OSError) as e:
        sys.exit(f"Error: {e}")


if __name__ == "__main__":
    main()
