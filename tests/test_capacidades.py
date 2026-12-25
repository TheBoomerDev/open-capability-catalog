import json, os, subprocess, sys, tempfile, unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
CLI = [sys.executable, str(RAIZ / "tools/capacidades.py")]


class Pruebas(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._t = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls._t.cleanup)
        cls.tmp = Path(cls._t.name)
        cls.esp = cls.tmp / "espacio con espacios"
        cls.env = {**os.environ, "SAVIA_ESPACIO": str(cls.esp), "HOME": str(cls.tmp)}

    def cli(self, *a, entrada=None, cwd=None):
        return subprocess.run([*CLI, *a], text=True, capture_output=True, env=self.env, input=entrada, cwd=cwd or self.tmp, encoding="utf-8")

    def mcp(self, *mensajes):
        r = self.cli("mcp", entrada="\n".join(m if isinstance(m, str) else json.dumps(m) for m in mensajes) + "\n")
        self.assertEqual(r.returncode, 0, r.stderr)
        return [json.loads(l) for l in r.stdout.splitlines()]

    def test_busqueda(self):
        casos = {"estado del sprint": "savia-command-sprint-status", "/spec-generate": "savia-command-spec-generate",
                 "guardar una decisión en memoria": "savia-command-memory-save", "redactar un contrato": "savia-skill-legal-contract-reviewer",
                 "análisis de flujo de caja": "savia-skill-finance-cash-flow-analyst", "programar en C#": "savia-agent-dotnet-developer",
                 "threat model": "savia-command-threat-model"}
        for q, esperado in casos.items():
            self.assertIn(esperado, "\n".join(self.cli("buscar", q).stdout.splitlines()[:3]), q)

    def test_todas_se_cargan(self):
        sys.path.insert(0, str(RAIZ / "tools"))
        os.environ["SAVIA_ESPACIO"] = str(self.esp)
        import capacidades as c
        c.ESPACIO = self.esp
        for i, cap in c.indice().items():
            if cap.get("remote"):
                continue  # se descargan; tests/test_externas.py comprueba ese camino sin red
            texto = c.cargar(i)
            self.assertIn("## Instrucciones", texto, i)
            self.assertGreater(len(texto), 300, i)

    def test_mcp(self):
        r = self.mcp({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18"}},
                     {"jsonrpc": "2.0", "method": "notifications/initialized"}, "basura",
                     {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
                     {"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "cargar_capability", "arguments": {"id": "/sprint-status", "argumentos": "alpha"}}},
                     {"jsonrpc": "2.0", "id": 4, "method": "tools/call", "params": {"name": "cargar_capability", "arguments": {"id": "no-existe"}}},
                     {"jsonrpc": "2.0", "id": 5, "method": "nada"})
        self.assertEqual(r[0]["result"]["protocolVersion"], "2025-06-18")
        self.assertEqual(r[1]["error"]["code"], -32700)
        self.assertEqual(len(r[2]["result"]["tools"]), 4)
        self.assertIn("**Argumentos:** alpha", r[3]["result"]["content"][0]["text"])
        self.assertTrue(r[4]["result"]["isError"])
        self.assertEqual(r[5]["error"]["code"], -32601)

    def test_lectura_confinada(self):
        self.assertIn("RESOLVER", self.cli("leer", "docs/RESOLVER.md").stdout.upper())
        for ruta in ("/etc/passwd", "../../../../etc/passwd"):
            self.assertNotEqual(self.cli("leer", ruta).returncode, 0)

    def test_script_real_conserva_estado(self):
        self.cli("estado")
        corre = lambda *a: subprocess.run(["bash", "scripts/memory-store.sh", *a], cwd=self.esp, env=self.env, text=True, capture_output=True, encoding="utf-8")
        self.assertEqual(corre("save", "--type", "decision", "--title", "Dato de prueba", "--content", "x", "--source", "user:explicit").returncode, 0)
        self.assertIn("Dato de prueba", corre("search", "prueba").stdout)

    def test_no_pisa_cambios_locales(self):
        otro = self.tmp / "otro"
        env = {**self.env, "SAVIA_ESPACIO": str(otro)}
        corre = lambda: subprocess.run([*CLI, "estado"], env=env, text=True, capture_output=True, encoding="utf-8").stdout
        corre()
        estado = json.loads((otro / ".capability-state.json").read_text())
        (otro / "CRITERIO.md").write_text("mi criterio")
        estado["commit"] = "anterior"
        (otro / ".capability-state.json").write_text(json.dumps(estado))
        self.assertIn("CRITERIO.md", corre())
        self.assertEqual((otro / "CRITERIO.md").read_text(), "mi criterio")

    def test_guardias(self):
        for orden, codigo in (("ls -la", 0), ("git status", 0), ("git push --force origin main", 2), ("rm -rf /", 2)):
            self.assertEqual(self.cli("guardia", "--comando", orden).returncode, codigo, orden)
        self.assertEqual(self.cli("guardia", entrada="no es json").returncode, 2)

    def test_conectar_respeta_lo_existente(self):
        p = self.tmp / "proyecto"
        p.mkdir()
        (p / ".mcp.json").write_text('{"mcpServers": {"otro": {"command": "x"}}}')
        for h in ("claude", "codex"):
            for _ in range(2):
                self.assertEqual(self.cli("conectar", h, "--proyecto", str(p), "--guardias").returncode, 0)
        self.assertEqual(set(json.loads((p / ".mcp.json").read_text())["mcpServers"]), {"otro", "savia"})
        self.assertEqual((p / ".codex/config.toml").read_text().count("[mcp_servers.savia]"), 1)
        self.assertEqual(len(json.loads((p / ".claude/settings.json").read_text())["hooks"]["PreToolUse"]), 1)
        (p / "opencode.json").write_text("{ // comentario\n}")
        self.assertNotEqual(self.cli("conectar", "opencode", "--proyecto", str(p)).returncode, 0)
        self.assertEqual((p / "opencode.json").read_text(), "{ // comentario\n}")

    def test_vincular(self):
        p = self.tmp / "real"
        p.mkdir(exist_ok=True)
        self.assertEqual(self.cli("vincular", "demo", str(p)).returncode, 0)
        self.assertEqual((self.esp / "projects/demo").resolve(), p.resolve())
        self.assertNotEqual(self.cli("vincular", "../fuera", str(p)).returncode, 0)


if __name__ == "__main__":
    unittest.main()
