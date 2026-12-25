import json, shutil, sys, tempfile, unittest, zipfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "tools"))
import catalogo as c
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.serialization import Encoding, NoEncryption, PrivateFormat, PublicFormat


class Pruebas(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.tmp = Path(t.name)
        shutil.copytree(RAIZ / "capabilities/independencia-de-fuentes", self.tmp / "capabilities/independencia-de-fuentes")
        (self.tmp / "retiradas.json").write_text("[]")
        self.cap = self.tmp / "capabilities/independencia-de-fuentes"

    def clave(self, nombre):
        k = Ed25519PrivateKey.generate()
        priv, pub = self.tmp / f"{nombre}.pem", self.tmp / f"{nombre}.pub"
        priv.write_bytes(k.private_bytes(Encoding.PEM, PrivateFormat.PKCS8, NoEncryption()))
        pub.write_bytes(k.public_key().public_bytes(Encoding.PEM, PublicFormat.SubjectPublicKeyInfo))
        return priv, pub

    def reescribir(self, origen, cambios=None, extra=()):
        destino = self.tmp / "alterado.zip"
        with zipfile.ZipFile(origen) as a, zipfile.ZipFile(destino, "w") as b:
            for n in a.namelist():
                b.writestr(n, (cambios or {}).get(n, a.read(n)))
            for n in extra:
                b.writestr(n, "x")
        return destino

    def editar(self, f):
        p = self.cap / c.FUENTE
        d = json.loads(p.read_text("utf-8"))
        f(d)
        p.write_text(json.dumps(d), "utf-8")

    def falla(self, texto, f, *a):
        with self.assertRaisesRegex(c.Fallo, texto):
            f(*a)

    def test_firma(self):
        priv, pub = self.clave("a")
        _, otra = self.clave("b")
        z = c.empaquetar(self.cap, self.tmp / "d", priv)
        self.assertTrue(c.verificar(z, pub)[1])
        self.assertFalse(c.verificar(z)[1])
        self.falla("ninguna firma", c.verificar, z, otra)

    def test_sin_firmar_no_pasa_con_clave(self):
        _, pub = self.clave("a")
        self.falla("ninguna firma", c.verificar, c.empaquetar(self.cap, self.tmp / "d"), pub)

    def test_reproducible(self):
        a = c.empaquetar(self.cap, self.tmp / "1").read_bytes()
        self.assertEqual(a, c.empaquetar(self.cap, self.tmp / "2").read_bytes())

    def test_alteraciones(self):
        z = c.empaquetar(self.cap, self.tmp / "d")
        self.falla("huella", c.verificar, self.reescribir(z, {"README.md": b"otro"}))
        self.falla("difieren", c.verificar, self.reescribir(z, extra=["intruso.txt"]))
        self.falla("ruta no admitida", c.verificar, self.reescribir(z, extra=["../fuera"]))
        self.falla("duplicadas", c.verificar, self.reescribir(z, extra=["readme.md"]))

    def test_cierre(self):
        self.editar(lambda d: d["needs"].append({"concept": "x", "resolved_by": "requirement:no-existe"}))
        self.falla("sin resolver", c.cargar_carpeta, self.cap)

    def test_evidencia_exige_recursos(self):
        self.editar(lambda d: d["evidence"].update(status="evaluated"))
        self.falla("inválida", c.cargar_carpeta, self.cap)

    def test_retirada(self):
        d = json.loads((self.cap / c.FUENTE).read_text("utf-8"))
        r = {k: d[k] for k in ("publisher", "id", "version")}
        (self.tmp / "retiradas.json").write_text(json.dumps([{**r, "issuer": "x", "effective": "2026-12-25", "reason": "prueba"}]))
        self.assertEqual(json.loads(c.construir_indice(self.tmp)["index.json"])["capabilities"][0]["status"], "withdrawn")
        (self.tmp / "retiradas.json").write_text(json.dumps([r]))
        self.falla("incompleta", c.construir_indice, self.tmp)

    def test_savia_se_empaqueta_autocontenida(self):
        for i in ("savia-command-sprint-status", "savia-agent-court-orchestrator"):
            z = c.empaquetar(RAIZ / "capabilities/savia" / i, self.tmp / "d")
            d, _ = c.verificar(z)
            self.assertEqual(d["id"], i)
            self.assertIn("LICENSE", {r["path"] for r in d["inventory"]})


if __name__ == "__main__":
    unittest.main()
