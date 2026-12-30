import json, re, shutil, subprocess, sys, tempfile, unittest, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import catalog as c
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.serialization import Encoding, NoEncryption, PrivateFormat, PublicFormat


class Tests(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.tmp = Path(t.name)
        shutil.copytree(ROOT / "capabilities/knowledge/research/source-independence", self.tmp / "capabilities/knowledge/research/source-independence")
        (self.tmp / "withdrawals.json").write_text("[]")
        (self.tmp / "map").mkdir()
        (self.tmp / "map/routes.scm").write_text("")
        self.cap = self.tmp / "capabilities/knowledge/research/source-independence"

    def key(self, name):
        k = Ed25519PrivateKey.generate()
        priv, pub = self.tmp / f"{name}.pem", self.tmp / f"{name}.pub"
        priv.write_bytes(k.private_bytes(Encoding.PEM, PrivateFormat.PKCS8, NoEncryption()))
        pub.write_bytes(k.public_key().public_bytes(Encoding.PEM, PublicFormat.SubjectPublicKeyInfo))
        return priv, pub

    def rewrite(self, origin, changes=None, extra=()):
        target = self.tmp / "altered.zip"
        with zipfile.ZipFile(origin) as a, zipfile.ZipFile(target, "w") as b:
            for n in a.namelist():
                b.writestr(n, (changes or {}).get(n, a.read(n)))
            for n in extra:
                b.writestr(n, "x")
        return target

    def edit(self, f):
        p = self.cap / c.SOURCE
        d = json.loads(p.read_text("utf-8"))
        f(d)
        p.write_text(json.dumps(d), "utf-8")

    def fails(self, text, f, *a):
        with self.assertRaisesRegex(c.Failure, text):
            f(*a)

    def test_signature(self):
        priv, pub = self.key("a")
        _, other = self.key("b")
        z = c.pack(self.cap, self.tmp / "d", priv)
        self.assertTrue(c.verify(z, pub)[1])
        self.assertFalse(c.verify(z)[1])
        self.fails("no signature", c.verify, z, other)

    def test_unsigned_fails_with_key(self):
        _, pub = self.key("a")
        self.fails("no signature", c.verify, c.pack(self.cap, self.tmp / "d"), pub)

    def test_reproducible(self):
        a = c.pack(self.cap, self.tmp / "1").read_bytes()
        self.assertEqual(a, c.pack(self.cap, self.tmp / "2").read_bytes())

    def test_tampering(self):
        z = c.pack(self.cap, self.tmp / "d")
        self.fails("digest", c.verify, self.rewrite(z, {"README.md": b"other"}))
        self.fails("differ", c.verify, self.rewrite(z, extra=["intruder.txt"]))
        self.fails("path not allowed", c.verify, self.rewrite(z, extra=["../outside"]))
        self.fails("duplicate", c.verify, self.rewrite(z, extra=["readme.md"]))

    def test_python_cache_stays_out(self):
        before = c.build_index(self.tmp)["index.json"]
        (self.cap / "__pycache__").mkdir()
        (self.cap / "__pycache__/x.pyc").write_bytes(b"x")
        self.assertEqual(c.build_index(self.tmp)["index.json"], before)
        self.assertNotIn("__pycache__/x.pyc", c.load_folder(self.cap)[1])

    def test_closure(self):
        self.edit(lambda d: d["needs"].append({"concept": "x", "resolved_by": "requirement:none"}))
        self.fails("unresolved", c.load_folder, self.cap)

    def test_evidence_needs_resources(self):
        self.edit(lambda d: d["evidence"].update(status="evaluated"))
        self.fails("invalid", c.load_folder, self.cap)

    def test_withdrawal(self):
        d = json.loads((self.cap / c.SOURCE).read_text("utf-8"))
        r = {k: d[k] for k in ("publisher", "id", "version")}
        (self.tmp / "withdrawals.json").write_text(json.dumps([{**r, "issuer": "x", "effective": "2026-12-25", "reason": "test"}]))
        self.assertEqual(json.loads(c.build_index(self.tmp)["index.json"])["capabilities"][0]["status"], "withdrawn")
        (self.tmp / "withdrawals.json").write_text(json.dumps([r]))
        self.fails("incomplete", c.build_index, self.tmp)

    def test_savia_packs_self_contained(self):
        for i in ("savia-command-sprint-status", "savia-agent-court-orchestrator"):
            z = c.pack(next((ROOT / "capabilities").glob(f"*/*/{i}")), self.tmp / "d")
            d, _ = c.verify(z)
            self.assertEqual(d["id"], i)
            self.assertIn("LICENSE", {r["path"] for r in d["inventory"]})

    def test_what_came_from_savia_is_written_from_its_text(self):
        """Its texts are corrected here, so a card that no longer says what its text says would go unseen."""
        r = subprocess.run([sys.executable, str(ROOT / "tools/savia.py"), "--check"], capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(r.returncode, 0, r.stderr)

    @unittest.skipUnless((ROOT / ".git").exists() and shutil.which("git"), "needs the Git copy")
    def test_nothing_points_at_a_repository_nobody_can_open(self):
        """A link to a private repository is of no use to whoever reads this, and tells what its owner keeps there."""
        r = subprocess.run(["git", "-C", str(ROOT), "grep", "-hoIiE", r"github(usercontent)?\.com[/:]gonzalezpazmonica/[A-Za-z0-9_.-]+"], capture_output=True, text=True, encoding="utf-8")
        there = {re.sub(r"\.(git)?$", "", x.lower()).rsplit("/", 1)[1] for x in r.stdout.split()}
        self.assertIn("open-capability-catalog", there)
        self.assertEqual(there - {"open-capability-catalog", "savia2", "savia-cortex", "yema"}, set())


if __name__ == "__main__":
    unittest.main()
