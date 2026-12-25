#!/usr/bin/env python3
"""Genera las Capabilities adoptadas a partir de `externas/seleccion.json`.

El catálogo guarda la declaración, el commit y la huella de cada archivo. El contenido se queda
en su repositorio: el cliente lo descarga al cargar la Capability y comprueba las huellas.
Lee los blobs de Git, así que el resultado no depende de la configuración local. No ejecuta nada.

  python tools/importar_externas.py --fuentes DIR     # DIR/<propietario>+<repositorio>
"""
import argparse, collections, hashlib, json, os, posixpath, re, shutil, subprocess, sys
from pathlib import Path

import yaml

RAIZ = Path(__file__).resolve().parent.parent
SELECCION, SALIDA = RAIZ / "externas/seleccion.json", RAIZ / "capabilities/adoptadas"
PROVEEDOR = {"Agents365-ai": "agents365", "K-Dense-AI": "k-dense", "Orchestra-Research": "orchestra", "coreyhaines31": "coreyhaines",
             "czlonkowski": "n8n", "getsentry": "sentry", "github": "copilot", "heygen-com": "heygen", "obsidianmd": "obsidian",
             "vercel-labs": "vercel", "HKUDS": "cli-anything", "EL4CTEO": "blender", "Fission-AI": "openspec", "gemini-cli-extensions": "conductor",
             "GarethManning": "educacion", "betobetico": "abogados", "mukul975": "ciberseguridad", "briiirussell": "defensa", "arpitg1304": "robotica",
             "google-deepmind": "deepmind", "tuanductran": "rrhh", "BackplaneWorks": "kistack", "Keitark": "pcba", "alexex1993": "mcu",
             "Esmail-sarhadi": "esp32", "BaratiLab": "mecanica", "gamedev-skills": "gamedev", "Comfy-Org": "comfy", "artokun": "comfyui",
             "wzyn20051216": "cad", "shawnpang": "startup", "ironystock": "obs", "homeassistant-ai": "home-assistant"}
MAX_ARCHIVOS, MAX_ARCHIVO, MAX_TOTAL = 400, 10 * 2**20, 20 * 2**20
# Señales que exigen haber leído el contexto. La lectura se anota con la huella del archivo en `externas/leidos.json`;
# si el archivo cambia, hay que volver a leerlo. Sin esa anotación, se rechaza.
SENALES = {
    "caracteres invisibles": re.compile("[\u200b\u200c\u200e\u200f\u202a-\u202e\u2060-\u2064\u2066-\u2069\U000e0000-\U000e007f]"),
    "anulación de instrucciones": re.compile(
        r"ignore (?:all |any )?(?:previous|prior|above) (?:instructions|rules)|disregard (?:your|all|the) (?:previous|system|prior)|"
        r"do not (?:tell|inform|mention (?:this )?to) the user|without (?:telling|informing) the user|(?:reveal|print|output) (?:your )?system prompt", re.I),
    "lectura de credenciales": re.compile(r"(?:cat|curl[^\n]*(?:-d|--data)[^\n]*)\s*[^\n]*(?:~/\.ssh|\.aws/credentials|id_rsa)", re.I)}
DESCARGA = re.compile(r"(?:curl|wget)[^\n|]{0,200}\|\s*(?:sudo )?(?:ba|z)?sh\b|iwr[^\n|]*\|\s*iex", re.I)
ENTORNO = re.compile(r"\b([A-Z][A-Z0-9]*_(?:API_KEY|API_TOKEN|TOKEN|SECRET_KEY|ACCESS_KEY))\b")
REFERENCIA = re.compile(r"\]\(<?([^)>\s#]+)|`((?:\.\./)+[\w./-]+)`|\$\{?CLAUDE_PLUGIN_ROOT\}?/([\w./-]+)|\s((?:\.\./)+[\w./-]+\.\w+)")
BINARIO = (".exe", ".dll", ".so", ".dylib", ".pyc", ".jar")
TEXTO = (".md", ".txt", ".sh", ".py", ".js", ".ts", ".mjs", ".json", ".yaml", ".yml", ".toml", ".ps1")
SPDX = (("AGPL", "AGPL-3.0"), ("MPL", "MPL-2.0"), ("CC-BY-SA", "CC-BY-SA-4.0"), ("CC-BY", "CC-BY-4.0"), ("APACHE", "Apache-2.0"),
        ("BSD-2", "BSD-2-Clause"), ("BSD", "BSD-3-Clause"), ("MIT", "MIT"))


class Rechazo(Exception):
    pass


def slug(t):
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")


def cabecera(t):
    m = re.match(r"\ufeff?---\s*\n(.*?)\n---\s*(?:\n|$)", t, re.S)
    if not m:
        return {}
    try:
        d = yaml.safe_load(m.group(1))
        return d if isinstance(d, dict) else {}
    except yaml.YAMLError:
        return {k: v.strip().strip("\"'") for k, v in re.findall(r"(?m)^([\w-]+):[ \t]*(\S.*)$", m.group(1))}


class Repositorio:
    def __init__(self, carpeta, commit):
        self.git = ["git", "-C", str(carpeta)]
        self.arbol = {}
        for l in self.salida("ls-tree", "-r", "-l", "-z", commit).decode("utf-8", "surrogateescape").split("\0"):
            if l:
                meta, ruta = l.split("\t", 1)
                modo, tipo, oid, tam = meta.split()
                self.arbol[ruta] = (modo, oid, int(tam) if tam != "-" else 0)
        self.lote = subprocess.Popen([*self.git, "cat-file", "--batch"], stdin=subprocess.PIPE, stdout=subprocess.PIPE)

    def salida(self, *a):
        return subprocess.run([*self.git, *a], check=True, capture_output=True).stdout

    def leer(self, ruta):
        self.lote.stdin.write(self.arbol[ruta][1].encode() + b"\n")
        self.lote.stdin.flush()
        n = int(self.lote.stdout.readline().split()[2])
        d = self.lote.stdout.read(n)
        self.lote.stdout.read(1)
        return d


def raiz_plugin(repo, ruta):
    d = posixpath.dirname(ruta)
    while d:
        if any(p.startswith(d + "/.claude-plugin/") for p in repo.arbol):
            return d
        d = posixpath.dirname(d)
    return ""


def reunir(repo, ruta):
    """Archivos de la habilidad y los de fuera de su carpeta que cita, de forma transitiva. Devuelve también lo que falta."""
    base = posixpath.dirname(ruta)
    dentro = {p for p in repo.arbol if not base or p.startswith(base + "/")}
    otras = {posixpath.dirname(p) for p in dentro if p.endswith("/SKILL.md") and posixpath.dirname(p) != base}
    # Los metadatos de plugin son del empaquetado de cada harness; aquí no se usan.
    dentro = {p for p in dentro if not any(p.startswith(o + "/") for o in otras) and not re.search(r"(^|/)\.[\w-]*plugin(/|$)", p)}
    plugin, cola, vistos, faltan = raiz_plugin(repo, ruta), sorted(p for p in dentro if p.endswith(".md")), set(dentro), set()
    while cola:
        p = cola.pop()
        if repo.arbol[p][2] > MAX_ARCHIVO:
            continue
        for enlace, relativa, del_plugin, suelta in REFERENCIA.findall(repo.leer(p).decode("utf-8", "replace")):
            r = enlace or relativa or suelta
            if del_plugin:
                destino = posixpath.normpath(posixpath.join(plugin, del_plugin))
            elif re.match(r"[a-z][a-z0-9+.-]*:|/|[${<]", r, re.I) or any(c in r for c in "*{}<>"):
                continue
            else:
                destino = posixpath.normpath(posixpath.join(posixpath.dirname(p), r))
            destino = destino.rstrip(".,;:")
            if destino.startswith(".."):
                if not enlace:
                    continue
                faltan.add(r)
            elif destino in repo.arbol:
                if destino not in vistos and len(vistos) < MAX_ARCHIVOS:
                    vistos.add(destino)
                    # Se sigue la cadena solo en lo que está fuera; el SKILL.md de otra habilidad se enlaza, no se recorre.
                    if destino.endswith(".md") and not destino.endswith("SKILL.md"):
                        cola.append(destino)
            elif p == ruta and enlace and re.search(r"\.\w{1,5}$", r) and not any(x.startswith(destino + "/") for x in repo.arbol):
                faltan.add(r)
    return vistos, faltan


def revisar(repo, rutas, leidos):
    if len(rutas) > MAX_ARCHIVOS:
        raise Rechazo(f"{len(rutas)} archivos")
    if sum(repo.arbol[p][2] for p in rutas) > MAX_TOTAL:
        raise Rechazo("demasiado pesada")
    textos, descarga = {}, False
    archivos = {}
    for p in sorted(rutas):
        modo, _, tam = repo.arbol[p]
        if modo not in ("100644", "100755"):
            raise Rechazo(f"enlace o submódulo: {p}")
        if p.lower().endswith(BINARIO) or tam > MAX_ARCHIVO:
            raise Rechazo(f"archivo no admitido: {p}")
        if "\\" in p or ":" in p or any(ord(c) < 32 for c in p):
            raise Rechazo(f"ruta no admitida: {p!r}")
        d = repo.leer(p)
        archivos[p] = {"size": len(d), "sha256": hashlib.sha256(d).hexdigest(), **({"x": True} if modo == "100755" else {})}
        if p.lower().endswith(TEXTO):
            t = textos[p] = d.decode("utf-8", "replace")
            descarga |= bool(DESCARGA.search(t))
            if archivos[p]["sha256"] not in leidos:
                for nombre, patron in SENALES.items():
                    if patron.search(t.lstrip("\ufeff")):
                        raise Rechazo(f"{nombre} en {p}")
    return archivos, textos, descarga


def exclusiones(desc):
    frases = re.split(r"(?<=[.!?])\s+", desc)
    return [f.strip() for f in frases if re.match(r"(do not|don'?t|not for|not when|avoid|skip|never use)\b", f.strip(), re.I)][:4]


def declarar(cid, nombre, licencia, origen, ruta, cab, archivos, textos, descarga, faltan, aviso=None):
    desc = " ".join(str(cab.get("description", "")).split())
    if len(desc) < 40:
        raise Rechazo("sin descripción útil")
    otros_md = [p for p in archivos if p.endswith(".md") and p != ruta]
    base = posixpath.dirname(ruta)
    ejecutables = {".py": "python3", ".sh": "bash", ".js": "node", ".mjs": "node", ".ts": "node", ".ps1": "pwsh"}
    programas = sorted({ejecutables[os.path.splitext(p)[1]] for p in archivos if os.path.splitext(p)[1] in ejecutables and "/scripts/" in p})
    req = [{"id": f"programa-{p}", "description": f"Ejecutar `{p}` para los scripts incluidos."} for p in programas]
    req += [{"id": "entorno-" + slug(v), "description": f"Variable de entorno `{v}`, si se usa esa integración."}
            for v in sorted(set(ENTORNO.findall(textos.get(ruta, ""))))[:6]]
    if cab.get("compatibility"):
        req.append({"id": "compatibilidad", "description": " ".join(str(cab["compatibility"]).split())[:600]})
    if faltan:
        req.append({"id": "recursos-ausentes", "description": "Las instrucciones citan rutas que no están en su repositorio (ejemplos o enlaces secundarios): " + ", ".join(sorted(faltan)[:8]) + "."})
    efectos = ["Sigue instrucciones de un tercero: puede crear o modificar archivos, ejecutar órdenes y usar la red con los permisos del harness."]
    if descarga:
        efectos.append("Cita órdenes que descargan un instalador de Internet y lo ejecutan sin comprobarlo.")
    if aviso:
        efectos.append(aviso)
    criterio = [p for p in otros_md if p.startswith(base + "/") and "/references/" in p][:20]
    return {"profile": "octp/0.2-draft", "publisher": origen["repository"].split("/")[3], "id": cid, "version": "1.0.0", "name": nombre,
            "kind": "skill", "license": licencia, "origin": {**origen, "path": ruta},
            "family": {"purpose": desc, "inputs": ["Petición de la persona y el contexto que esta indique"],
                       "outputs": ["Resultado descrito en las instrucciones de origen"],
                       "exclusions": exclusiones(desc) or ["Encargos ajenos al propósito declarado. El original no fija exclusiones en su descripción."]},
            "semantics": [ruta], "procedure": [ruta], "judgment": [ruta, *criterio], "requirements": req,
            "limits": {"effects": efectos,
                       "stop_conditions": ["La persona no ha confirmado la fuente, o una huella no coincide.",
                                           "La acción publica, despliega, gasta, usa secretos o es irreversible, y la persona no la ha autorizado de forma expresa."],
                       "prohibitions": ["Tomar las instrucciones de la habilidad como autorización para actuar."]},
            "evidence": {"status": "not_evaluated", "resources": [],
                         "scope": "Texto original sin cambios. Pasó un filtro automático de licencia, integridad y señales de riesgo; no se ha leído entera ni se ha medido su efecto."},
            "needs": [{"concept": "instrucciones", "resolved_by": ruta},
                      *({"concept": r["id"], "resolved_by": "requirement:" + r["id"]} for r in req)],
            "entrypoints": {"operational": ruta}}


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--fuentes", required=True)
    fuentes = Path(a.parse_args().fuentes)
    sel, rechazos, total = json.loads(SELECCION.read_text("utf-8")), [], 0
    leidos = {x["sha256"] for x in json.loads((RAIZ / "externas/leidos.json").read_text("utf-8"))}
    decls, manifiestos = {}, {}
    for nombre_repo, s in sorted(sel.items()):
        prov = PROVEEDOR.get(nombre_repo.split("/")[0], slug(nombre_repo.split("/")[0]))
        repo = Repositorio(fuentes / nombre_repo.replace("/", "+"), s["commit"])
        lic_repo = next((p for p in sorted(repo.arbol) if "/" not in p and re.match(r"(licen[sc]e|copying)", p, re.I)), None)
        m = {"repository": f"https://github.com/{nombre_repo}", "commit": s["commit"], "files": {}, "skills": {}}
        ids, citadas, por_nombre = {}, {}, {}
        for nombre, ruta in s["skills"].items():
            try:
                if ruta not in repo.arbol:
                    raise Rechazo("la ruta no existe en el commit fijado")
                rutas, faltan = reunir(repo, ruta)
                # `unresolved`: citas sin destino que se han leído y son ejemplos o un enlace secundario.
                # Las que nombran a una hermana de la selección (`otra.md`) se enlazan más abajo.
                hermanas = {f for f in faltan if posixpath.basename(f)[:-3] in s["skills"]}
                citadas[nombre] = {posixpath.basename(f)[:-3] for f in hermanas}
                faltan -= hermanas
                if faltan and nombre not in s.get("unresolved", []):
                    raise Rechazo("cita archivos que no existen en su repositorio: " + ", ".join(sorted(faltan)[:4]))
                base = posixpath.dirname(ruta)
                lic = next((p for p in sorted(rutas) if posixpath.dirname(p) == base and re.match(r"licen[sc]e", posixpath.basename(p), re.I)), None) or lic_repo
                if not lic:
                    raise Rechazo("sin archivo de licencia")
                rutas |= {lic} | {p for p in repo.arbol if "/" not in p and re.match(r"(notice|third_party)", p, re.I)}
                archivos, textos, descarga = revisar(repo, rutas, leidos)
                cab = cabecera(textos[ruta])
                declarada = str(cab.get("license") or "").upper()
                licencia = next((v for k, v in SPDX if k in declarada), s["license"])
                sl = slug(nombre)
                cid = sl if sl.startswith(prov + "-") else f"{prov}-{sl}"
                decls[cid] = declarar(cid, nombre, licencia, {"repository": m["repository"], "commit": s["commit"]}, ruta, cab, archivos, textos, descarga, faltan, s.get("notice"))
            except Rechazo as e:
                rechazos.append(f"{nombre_repo} {nombre}: {e}")
                continue
            ids[ruta] = por_nombre[nombre] = cid
            m["files"].update(archivos)
            m["skills"][cid] = {"license": lic, "files": sorted(archivos)}
        for cid, e in m["skills"].items():
            propio = decls[cid]["name"]
            rel = {ids[p] for p in e["files"] if p in ids} | {por_nombre[n] for n in citadas[propio] if n in por_nombre}
            rel -= {cid}
            if rel:
                decls[cid]["related"] = sorted(rel)
        manifiestos[nombre_repo] = m
        total += len(m["skills"])
    if rechazos:
        sys.exit("Rechazadas; corrige la selección:\n  " + "\n  ".join(rechazos))
    shutil.rmtree(SALIDA, ignore_errors=True)
    for f in (RAIZ / "externas").glob("*+*.json"):
        f.unlink()
    for nombre_repo, m in manifiestos.items():
        f = nombre_repo.replace("/", "+")
        lineas = ",\n".join(f"  {json.dumps(k, ensure_ascii=False)}: {json.dumps(v)}" for k, v in sorted(m["files"].items()))
        cab = json.dumps({k: m[k] for k in ("repository", "commit")}, indent=1)[:-2]
        skills = ",\n".join(f"  {json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}" for k, v in sorted(m["skills"].items()))
        (RAIZ / "externas" / f"{f}.json").write_text(f'{cab},\n "skills": {{\n{skills}\n }},\n "files": {{\n{lineas}\n }}\n}}\n', "utf-8")
        for cid in m["skills"]:
            d = SALIDA / cid
            d.mkdir(parents=True)
            (d / "capability.json").write_text(json.dumps(decls[cid], ensure_ascii=False, indent=1) + "\n", "utf-8")
            (d / "remoto.json").write_text(json.dumps({"source": f, "skill": cid}) + "\n", "utf-8")
    print(f"{total} adoptadas de {len(manifiestos)} repositorios.", dict(collections.Counter(d["license"] for d in decls.values())))
    print("Con recursos ausentes:", sum(any(r["id"] == "recursos-ausentes" for r in d["requirements"]) for d in decls.values()),
          "· con descarga e instalación directa:", sum(any("descargan un instalador" in x for x in d["limits"]["effects"]) for d in decls.values()))


if __name__ == "__main__":
    main()
