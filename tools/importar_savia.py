#!/usr/bin/env python3
"""Convierte Savia en Capabilities a partir de un clon local, sin ejecutar nada de él.

    python tools/importar_savia.py /ruta/al/clon/de/savia

Genera `compartido/savia/` (la base operativa, con su disposición original),
`capabilities/savia/<id>/` (una Capability por habilidad) y el informe de conversión.
"""
import collections, hashlib, json, os, re, shutil, subprocess, sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cierre import Fondo, canonica, RUTA

RAIZ = Path(__file__).resolve().parent.parent
FONDO, DESTINO = RAIZ / "compartido/savia", RAIZ / "capabilities/savia"
VERSION = "0.1.0"

INCLUIR = ("scripts/", ".claude/", ".opencode/", ".codex/", "docs/rules/", "docs/readme/", "docs/savia-flow/",
           "config/", "schemas/", "hooks/", "laws/", "templates/", "rules/", "references/", "contracts/",
           "containment/", "external/", "mcp/", "regulatory/", "intent/", "data/", "vault/", "skills-registry/",
           ".scm/", ".context-index/", "zeroclaw/", "projects/PROJECT_TEMPLATE")
RAICES = {"AGENTS.md", "CLAUDE.md", "CRITERIO.md", "SKILLS.md", "LICENSE", "LICENSE-ENTERPRISE.md", "TRADEMARK.md",
          "ACKNOWLEDGMENTS.md", "SECURITY.md", "control-bands.yaml", "skills-manifest.json", "skills-schema.json",
          "requirements-vector.txt", ".gitleaks.toml", "opencode.json", "mcp.json", "plugin.json", ".gitignore",
          "projects/README.md", "docs/RESOLVER.md", "docs/critical-facts.md"}
# Estado, copias de seguridad, datos de prueba y material que no interviene en la ejecución.
EXCLUIR = re.compile(r"^(\.claude/(corporate/(?!model\.md|rbac-model\.md)|external-memory/|plans/|\.project-authorizations|"
                     r"settings\.json\.bak)|tests/|CHANGELOG|.*/__pycache__/|.*/__tests__/|.*\.test\.ts$|scripts/test-(contribute|stress-hooks)\.sh$|.*\.(apk|jar|png|jpe?g|gif|mp4|wav|zip|gz)$)")

PROGRAMAS = {"az": "Azure CLI", "gh": "GitHub CLI", "jq": "jq", "docker": "Docker", "node": "Node.js", "npm": "npm",
             "npx": "npx", "python3": "Python 3", "dotnet": ".NET SDK", "terraform": "Terraform", "kubectl": "kubectl",
             "nmap": "nmap", "nuclei": "Nuclei", "sqlite3": "SQLite", "ffmpeg": "FFmpeg", "adb": "Android adb",
             "gitleaks": "gitleaks", "semgrep": "Semgrep", "trivy": "Trivy", "curl": "curl", "git": "Git"}
ENTORNO = re.compile(r"\$\{?([A-Z][A-Z0-9]*_[A-Z0-9_]*(?:PAT|TOKEN|KEY|SECRET|URL|ORG|ORGANIZATION|PROJECT|TEAM|HOST|WEBHOOK|PAT_FILE))\b")
CONFIG = {".claude/profiles/active-user.md": "Perfil de la persona (opcional; sin él se usa el comportamiento por defecto).",
          ".claude/rules/pm-config.local.md": "Configuración local de proyectos y conexiones.",
          ".claude/.env": "Variables de entorno locales."}
EFECTOS = (
    (r"\bgit push\b|\bgh pr (create|merge)\b|\bgh release\b|/repos-pr-create|/pr-plan\b", "Puede publicar cambios en un repositorio Git remoto."),
    (r"\baz (boards|devops|pipelines|repos)\b|Azure DevOps|\bWIQL\b", "Puede leer o modificar datos en Azure DevOps."),
    (r"\b(Slack|Nextcloud Talk|WhatsApp|NCTalk|LinkedIn|Teams)\b", "Puede enviar mensajes o publicar en servicios externos."),
    (r"\b(Jira|Notion|Confluence|Linear|Google Drive|Google Sheets|Figma|Sentry)\b", "Puede leer o modificar datos en servicios de terceros."),
    (r"\b(nmap|nuclei|pentest\w*|exploit\w*)\b", "Puede enviar tráfico a sistemas objetivo; exige autorización de su titular."),
    (r"\b(terraform|kubectl|helm)\b|\bdeploy", "Puede actuar sobre infraestructura."),
    (r"\b(curl|WebFetch|WebSearch|web-research|scrapling)\b", "Puede consultar la red."),
    (r"\b(bash|python3|node) \.?[\w./-]*(scripts|hooks)/", "Ejecuta scripts locales del espacio de trabajo de Savia."),
    (r"\boutput/|\bmkdir -p\b|\bWrite\b|\bEdit\b", "Puede crear o modificar archivos locales."),
)
PARADAS = ["Falta un requisito declarado o no se puede comprobar.",
           "La acción publica, fusiona, despliega, usa secretos o es irreversible, y la persona no la ha autorizado de forma expresa."]
PROHIBIDO = ["Aprobar, fusionar o decidir en nombre de la persona.", "Escribir credenciales en texto claro.",
             "Presentar como comprobado algo que no se ha verificado."]
TIPO_ES = {"skill": "skill", "command": "comando", "agent": "agente", "guard": "guardarraíl", "context": "contexto"}
SECRETOS = re.compile(rb"ghp_[A-Za-z0-9]{36}|github_pat_\w{60,}|AKIA[0-9A-Z]{16}|sk-(?:ant|proj)-[\w-]{30,}|xox[bp]-\d{8,}-[\w-]+|"
                      rb"AIza[\w-]{35}|-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----\s+[A-Za-z0-9+/=]{40}")


def slug(t):
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")


def cabecera(texto):
    m = re.match(r"---\r?\n(.*?)\r?\n---\r?\n", texto, re.S)
    if not m:
        return {}
    try:
        d = yaml.safe_load(m.group(1))
        return d if isinstance(d, dict) else {}
    except yaml.YAMLError:
        return dict(re.findall(r"^([\w-]+):[ \t]*(\S.*)$", m.group(1), re.M))


def plano(t):
    return re.sub(r"\s+", " ", str(t or "")).strip().strip('"')


def comentario(texto):
    """Primera descripción útil del comentario inicial de un hook."""
    lineas = [l.lstrip("# ").strip() for l in texto.splitlines()[1:45] if l.startswith("#")]
    utiles = [l for l in lineas if len(l) > 15 and not re.match(r"(shellcheck|spec|profile|ref|hook-audit|usage|set )", l, re.I)]
    t = utiles[0] if utiles else ""
    return re.sub(r"^[\w.-]+\.sh\s*[—:-]*\s*", "", t)


def seleccionar(origen):
    git = lambda *a: subprocess.check_output(["git", "-C", str(origen), *a], text=True)
    lineas = [l.split(None, 3) for l in git("ls-files", "-s").splitlines()]
    modos = {l[3]: l[0] for l in lineas}
    archivos = {f for f, m in modos.items() if m.startswith("100") and not EXCLUIR.match(f)}
    enlaces = {f: os.readlink(origen / f) for f, m in modos.items() if m == "120000"}
    base = {f for f in archivos if f.startswith(INCLUIR) or f in RAICES}
    # Se añade lo que citan directamente las instrucciones y lo que necesita el código.
    todo, cola = Fondo(origen, archivos), list(base)
    while cola:
        f = cola.pop()
        directa = re.match(r"\.claude/(commands|skills)/|\.opencode/agents/", f)
        if f.endswith(".md") and not directa:
            continue
        for r in todo.referencias(f) - base:
            if directa or not r.endswith(".md"):
                base.add(r)
                cola.append(r)
    enlaces = {a: b for a, b in enlaces.items() if (a.startswith((".opencode/", ".agents/")) or a == "skills")
               and not b.endswith("projects")}
    return base, enlaces, modos, git("rev-parse", "HEAD").strip()


def unidades(archivos, leer):
    """(tipo, nombre, cabecera, entrada, otros archivos propios)"""
    skills = sorted(f for f in archivos if f.startswith(".claude/skills/") and f.endswith("/SKILL.md"))
    carpetas = [os.path.dirname(f) + "/" for f in skills]
    for f, c in zip(skills, carpetas):
        hijas = tuple(d for d in carpetas if d != c and d.startswith(c))
        propios = [a for a in archivos if a.startswith(c) and a != f and not (hijas and a.startswith(hijas))]
        yield "skill", os.path.basename(c[:-1]), cabecera(leer(f)), f, sorted(propios)
    for f in sorted(archivos):
        if re.fullmatch(r"\.claude/(enterprise/)?commands/[^/]+\.md", f):
            nombre = Path(f).stem
            if f.startswith(".claude/enterprise/") and f.replace("enterprise/", "") in archivos:
                nombre = "enterprise-" + nombre
            yield "command", nombre, cabecera(leer(f)), f, []
        elif re.fullmatch(r"\.opencode/agents/[^/]+\.md", f):
            h = cabecera(leer(f))
            arbol = h.get("decision_tree")
            arbol = f".opencode/agents/{arbol}" if arbol and f".opencode/agents/{arbol}" in archivos else None
            yield "agent", Path(f).stem, h, f, [arbol] if arbol else []
        elif re.fullmatch(r"\.claude/(enterprise/)?hooks/[^/]+\.sh", f):
            yield "guard", Path(f).stem, {}, f, []
    yield "context", "nucleo", {"description": "Identidad, principios, reglas críticas y límites de autonomía de Savia. "
          "Cargar al principio de cada sesión que use Capabilities de Savia."}, "docs/rules/domain/savia-core.md", \
        ["docs/critical-facts.md", "docs/rules/domain/knowledge-discovery-priority.md",
         "docs/rules/domain/critical-rules-extended.md", ".claude/CONSTITUCION.md", "CRITERIO.md"]
    yield "context", "resolver", {"description": "Mapa de intenciones a skills, agentes, comandos y reglas de Savia. "
          "Consultar cuando la búsqueda no baste para elegir."}, "docs/RESOLVER.md", ["AGENTS.md", "SKILLS.md"]


def eventos_de_hooks(ajustes):
    ev = collections.defaultdict(list)
    for evento, grupos in json.loads(ajustes)["hooks"].items():
        for g in grupos:
            for h in g["hooks"]:
                for n in re.findall(r"hooks/([\w-]+)\.sh", h.get("command", "")):
                    e = evento + (f" ({g['matcher']})" if g.get("matcher") else "")
                    if e not in ev[n]:
                        ev[n].append(e)
    return ev


def main():
    origen = Path(sys.argv[1]).resolve()
    archivos, enlaces, modos, commit = seleccionar(origen)
    sospechosos = [f for f in sorted(archivos) if SECRETOS.search((origen / f).read_bytes())]
    if sospechosos:
        sys.exit("Posibles secretos; elimínalos en origen o exclúyelos en EXCLUIR:\n  " + "\n  ".join(sospechosos))

    for d in (FONDO, DESTINO):
        shutil.rmtree(d, ignore_errors=True)
    manifiesto = {}
    for f in sorted(archivos):
        datos = (origen / f).read_bytes()
        p = FONDO / f
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(datos)
        ejecutable = modos[f] == "100755"
        p.chmod(0o755 if ejecutable else 0o644)
        manifiesto[f] = {"sha256": hashlib.sha256(datos).hexdigest(), **({"x": True} if ejecutable else {})}
    escribir = lambda p, d: p.write_text(json.dumps(d, ensure_ascii=False, indent=1, sort_keys=True) + "\n", "utf-8")
    escribir(RAIZ / "compartido/savia.json", {"origin": "https://github.com/gonzalezpazmonica/savia", "commit": commit,
                                              "license": "MIT", "links": enlaces, "files": manifiesto})

    fondo = Fondo(FONDO, archivos)
    leer = lambda f: fondo.leer(f).decode("utf-8", "replace")
    us = list(unidades(archivos, leer))
    ids = {(t, n): f"savia-{t}-{slug(n)}" for t, n, *_ in us}
    assert len(set(ids.values())) == len(us), "identificadores repetidos"
    por_ruta = {e: ids[t, n] for t, n, _, e, _ in us}
    agentes = {n for t, n in ids if t == "agent"}
    comandos = {n for t, n in ids if t == "command"}
    skills = {n for t, n in ids if t == "skill"}
    eventos = eventos_de_hooks(leer(".claude/settings.json"))
    tope = {f.split("/")[0] for f in archivos if "/" in f}
    rotas, cuenta = {}, collections.Counter()

    for tipo, nombre, h, entrada, propios in us:
        texto, ident = leer(entrada), ids[tipo, nombre]
        meta = h.get("metadata") if isinstance(h.get("metadata"), dict) else {}
        desc = plano(h.get("description")) or plano(comentario(texto))
        if tipo == "guard":
            desc = f"Guardarraíl «{nombre}»: {desc or 'sin descripción en origen.'}"
        cuerpo = texto + "".join(leer(p) for p in propios if p.endswith(".md"))
        citas = fondo.referencias(entrada)

        rel = {por_ruta[c] for c in citas if c in por_ruta}
        rel |= {ids["command", c] for c in re.findall(r"(?<![\w/.])/([a-z][\w.-]*[\w])", texto) if c in comandos}
        rel |= {ids["agent", a] for a in re.findall(r"`@?([a-z][\w-]+)`", texto) + [plano(h.get("agent")), plano(meta.get("savia.agent"))] if a in agentes}
        declaradas = h.get("skills") if isinstance(h.get("skills"), list) else []
        rel |= {ids["skill", s] for s in re.findall(r"`([a-z][\w-]+)`", texto) + declaradas if s in skills and s != "references"}
        rel.discard(ident)

        codigo = "\n".join(re.findall(r"```(?:bash|sh|shell|console)?\n(.*?)```", cuerpo, re.S) + re.findall(r"`([^`\n]+)`", cuerpo)) \
            if entrada.endswith(".md") else texto
        req = [{"id": "espacio-savia", "description": "Espacio de trabajo de Savia, preparado por el cliente del catálogo. "
                "Conserva el estado entre Capabilities y resuelve los documentos secundarios."}]
        if re.search(r"\.sh\b|\bbash\b", codigo):
            req.append({"id": "bash", "description": "Bash (en Windows, Git Bash)."})
        for p, n in PROGRAMAS.items():
            if re.search(rf"(?m)(?:^|[|&;(`]|\$\()\s*(?:sudo )?{p} ", codigo):
                req.append({"id": f"programa-{slug(p)}", "description": f"{n} (`{p}`)."})
        for v in sorted(set(ENTORNO.findall(cuerpo)))[:12]:
            req.append({"id": f"entorno-{slug(v)}", "description": f"Variable de entorno `{v}`."})
        for c, d in CONFIG.items():
            if c in cuerpo:
                req.append({"id": "config-" + slug(Path(c).name), "description": f"`{c}`: {d}"})
        if tipo in ("command", "agent") and re.search(r"\bsubagent|\bTask\b|en paralelo|in parallel", texto):
            req.append({"id": "subagentes", "description": "Subagentes con contexto aislado. Si el harness no los tiene, cada rol se ejecuta por turnos y se avisa de que la independencia es menor."})

        efectos = [d for r, d in EFECTOS if re.search(r, cuerpo, re.I if "pentest" in r else 0)]
        if tipo == "guard":
            efectos = ["Puede bloquear una acción o añadir avisos.", *[e for e in efectos if "archivos" in e]]
        nivel = h.get("permission_level")
        if nivel:
            efectos.append(f"Nivel de permiso declarado en Savia: {nivel}.")

        args = plano(h.get("argument-hint"))
        entradas_f = [f"Argumentos: {args}"] if args else (["Evento del harness en JSON por la entrada estándar"] if tipo == "guard" else ["Petición de la persona y el contexto que esta indique"])
        if tipo == "guard":
            ev = eventos.get(nombre)
            entradas_f.append("Eventos en Savia: " + "; ".join(ev) if ev else "Sin registrar en la configuración actual de Savia")
        juicio = [entrada] + [p for p in propios if p.endswith("DOMAIN.md") or "decision-trees/" in p]
        etiquetas = sorted({slug(x) for x in re.split(r"[,\s]+", plano(meta.get("savia.tags"))) + [plano(meta.get("savia.category")), plano(h.get("tier")), plano(h.get("model_tier"))] if x})

        decl = {
            "profile": "octp/0.2-draft", "publisher": "gonzalezpazmonica", "id": ident, "version": VERSION,
            "kind": tipo, "name": nombre, "license": plano(h.get("license")) or "MIT",
            "origin": {"repository": "https://github.com/gonzalezpazmonica/savia", "commit": commit, "path": entrada},
            "tags": etiquetas, "related": sorted(rel),
            "family": {"purpose": desc or nombre, "inputs": entradas_f,
                       "outputs": [plano(meta.get("savia.summary")) or "Resultado descrito en las instrucciones de entrada."],
                       "exclusions": ["Encargos ajenos al propósito declarado. La conversión no añade exclusiones propias: consulta las que fijen las instrucciones."]},
            "semantics": sorted({entrada, *[p for p in propios if p.endswith("DOMAIN.md")]}),
            "procedure": [entrada], "judgment": juicio, "requirements": req,
            "limits": {"effects": efectos, "stop_conditions": PARADAS, "prohibitions": PROHIBIDO},
            "evidence": {"status": "not_evaluated", "scope": "Conversión automática desde Savia. No se ha medido su efecto en otros harnesses.", "resources": []},
            "needs": [{"concept": "instrucciones", "resolved_by": entrada},
                      *[{"concept": c, "resolved_by": c} for c in sorted(citas)],
                      {"concept": "documentos secundarios y estado", "resolved_by": "requirement:espacio-savia"}],
            "entrypoints": {"cognitive": entrada} if tipo == "context" else {"operational": entrada, **({"cognitive": juicio[1]} if len(juicio) > 1 else {})},
        }
        carpeta = DESTINO / ident
        carpeta.mkdir(parents=True)
        escribir(carpeta / "capability.json", decl)
        escribir(carpeta / "compartido.json", {"pool": "savia", "entries": sorted({entrada, *propios, "LICENSE"})})
        sube = "../../../compartido/savia/"
        (carpeta / "README.md").write_text(
            f"# {nombre}\n\n{decl['family']['purpose']}\n\n- **Tipo:** {TIPO_ES[tipo]}\n- **Instrucciones:** [`{entrada}`]({sube}{entrada})\n"
            f"- **Evidencia:** sin evaluar fuera de Savia\n- **Origen:** Savia, commit `{commit[:12]}` (MIT)\n\n"
            f"Se carga con `python tools/capacidades.py cargar {ident}`.\n", "utf-8")
        cuenta[tipo] += 1

        faltan = set()
        for m in RUTA.findall(texto):
            c = canonica(m.lstrip("/@"))
            if "/" in c and c.split("/")[0] in tope and c not in archivos and c not in CONFIG and not re.search(r"N{3}|X\.md|YYYY|foo", c) \
                    and not c.startswith("projects/") and canonica(os.path.join(os.path.dirname(entrada), m)) not in archivos:
                faltan.add(c)
        if faltan:
            rotas[ident] = {c: ("no incluido en la base" if (origen / c).exists() else "no existe en Savia") for c in sorted(faltan)}

    escribir(RAIZ / "compartido/savia-informe.json", {"commit": commit, "converted": dict(cuenta), "unresolved": rotas})
    tam = sum((FONDO / f).stat().st_size for f in archivos) / 1e6
    print(f"Savia {commit[:12]}: {dict(cuenta)} = {sum(cuenta.values())}; base {len(archivos)} archivos, {tam:.1f} MB; "
          f"{len(rotas)} con referencias sin resolver")


if __name__ == "__main__":
    main()
