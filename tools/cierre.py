"""Cierre de dependencias dentro de un fondo compartido. Solo biblioteca estándar."""
import functools, posixpath, re
from pathlib import Path

RUTA = re.compile(r"[\w@.~-]*(?:/[\w@.+-]+)+\.[A-Za-z0-9]{1,6}|[\w-]+\.(?:sh|py|md|json|ya?ml|js|mjs|ts)")
TEXTO = (".sh", ".py", ".md", ".json", ".yaml", ".yml", ".js", ".mjs", ".ts", ".toml")
ALIAS = ((".opencode/skills/", ".claude/skills/"), (".opencode/commands/", ".claude/commands/"),
         (".opencode/hooks/", ".claude/hooks/"), (".agents/skills/", ".claude/skills/"),
         (".opencode/docs/", "docs/"), (".opencode/scripts/", "scripts/"))


def canonica(ruta):
    ruta = posixpath.normpath(ruta)
    for a, b in ALIAS:
        if ruta.startswith(a):
            return b + ruta[len(a):]
    return ruta


class Fondo:
    def __init__(self, raiz, archivos):
        self.raiz, self.archivos = Path(raiz), frozenset(archivos)

    @functools.lru_cache(None)
    def leer(self, ruta):
        return (self.raiz / ruta).read_bytes()

    @functools.lru_cache(None)
    def referencias(self, ruta):
        """Archivos del fondo que `ruta` menciona, por ruta desde la raíz o relativa."""
        if not ruta.endswith(TEXTO) or (self.raiz / ruta).stat().st_size > 400_000:
            return frozenset()
        texto, base, halladas = self.leer(ruta).decode("utf-8", "replace"), posixpath.dirname(ruta), set()
        for m in set(RUTA.findall(texto)):
            m = m.lstrip("/@")
            for c in (canonica(m), canonica(posixpath.join(base, m))):
                if c in self.archivos and c != ruta:
                    halladas.add(c)
                    break
        return frozenset(halladas)

    def cierre(self, entradas):
        """Las entradas, lo que citan y, a partir del código, todo lo que este necesita.

        Los documentos citados por otros documentos no se arrastran: llegarían a incluir
        casi todo el fondo. Se resuelven bajo demanda en el espacio de trabajo.
        """
        vistos, cola = set(entradas), list(entradas)
        while cola:
            f = cola.pop()
            if f.endswith(".md") and f not in entradas:
                continue
            for r in self.referencias(f) - vistos:
                vistos.add(r)
                cola.append(r)
        return vistos
