"""A publisher's signature: what holds, what does not, and what the catalogue recorded for the ones that sign."""
import base64
import datetime
import hashlib
import json
import pathlib
import sys
import unittest

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.x509.oid import NameOID

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import signatures  # noqa: E402

KEYS = ROOT / "sources/keys"


def certificate(subject, key, issuer_name=None, issuer_key=None, ca=True):
    """A certificate for the test: self-signed when no issuer is given."""
    name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, subject)])
    now = datetime.datetime.now(datetime.timezone.utc)
    builder = (x509.CertificateBuilder()
               .subject_name(name).issuer_name(issuer_name or name)
               .public_key(key.public_key()).serial_number(x509.random_serial_number())
               .not_valid_before(now - datetime.timedelta(days=1)).not_valid_after(now + datetime.timedelta(days=30))
               .add_extension(x509.BasicConstraints(ca=ca, path_length=None), critical=True))
    return builder.sign(issuer_key or key, hashes.SHA384())


class Chain(unittest.TestCase):
    """A leaf signed by an intermediate, signed by a root, over a statement about two files."""

    @classmethod
    def setUpClass(cls):
        cls.root_key, cls.ica_key, cls.leaf_key = (ec.generate_private_key(ec.SECP384R1()) for _ in range(3))
        cls.root = certificate("Test Root", cls.root_key)
        cls.ica = certificate("Test ICA", cls.ica_key, cls.root.subject, cls.root_key)
        cls.leaf = certificate("Test Signer", cls.leaf_key, cls.ica.subject, cls.ica_key, ca=False)
        cls.root_pem = cls.root.public_bytes(serialization.Encoding.PEM)
        cls.files = {"SKILL.md": b"# A skill\n", "references/one.md": b"detail\n"}

    def bundle(self, files=None, key=None, chain=None):
        files = self.files if files is None else files
        claim = {"_type": signatures.STATEMENT, "subject": [{"name": "a-skill"}],
                 "predicateType": "https://model_signing/signature/v1.0",
                 "predicate": {"resources": [{"algorithm": "sha256", "name": n,
                                              "digest": hashlib.sha256(d).hexdigest()} for n, d in sorted(files.items())]}}
        payload = json.dumps(claim).encode()
        sig = (key or self.leaf_key).sign(signatures.pae("application/vnd.in-toto+json", payload), ec.ECDSA(hashes.SHA384()))
        certs = chain if chain is not None else [self.leaf, self.ica, self.root]
        return json.dumps({
            "mediaType": signatures.BUNDLE + ".v0.3+json",
            "verificationMaterial": {"x509CertificateChain": {"certificates": [
                {"rawBytes": base64.b64encode(c.public_bytes(serialization.Encoding.DER)).decode()} for c in certs]}},
            "dsseEnvelope": {"payload": base64.b64encode(payload).decode(),
                             "payloadType": "application/vnd.in-toto+json",
                             "signatures": [{"sig": base64.b64encode(sig).decode(), "keyid": ""}]}}).encode()

    def test_a_whole_signature_holds(self):
        kept, uncovered, _ = signatures.verdict(self.bundle(), self.root_pem, self.files)
        self.assertEqual(set(kept), set(self.files))
        self.assertEqual(uncovered, [])

    def test_a_changed_file_is_not_signed(self):
        """The promise of map/self.json: the file taken has to be the file signed."""
        changed = dict(self.files, **{"SKILL.md": b"# Another skill\n"})
        with self.assertRaises(signatures.Unsigned):
            signatures.verdict(self.bundle(), self.root_pem, changed)

    def test_a_file_the_statement_does_not_name_is_reported_as_such(self):
        more = dict(self.files, **{"scripts/run.sh": b"echo\n"})
        kept, uncovered, _ = signatures.verdict(self.bundle(), self.root_pem, more)
        self.assertEqual(uncovered, ["scripts/run.sh"])
        self.assertNotIn("scripts/run.sh", kept)

    def test_another_root_does_not_vouch_for_it(self):
        other = certificate("Another Root", ec.generate_private_key(ec.SECP384R1()))
        with self.assertRaises(signatures.Unsigned):
            signatures.verdict(self.bundle(), other.public_bytes(serialization.Encoding.PEM), self.files)

    def test_a_broken_link_in_the_chain_is_refused(self):
        stranger = certificate("Stranger ICA", ec.generate_private_key(ec.SECP384R1()), self.root.subject, self.root_key)
        with self.assertRaises(signatures.Unsigned):
            signatures.verdict(self.bundle(chain=[self.leaf, stranger, self.root]), self.root_pem, self.files)

    def test_a_signature_by_another_key_is_refused(self):
        with self.assertRaises(signatures.Unsigned):
            signatures.verdict(self.bundle(key=ec.generate_private_key(ec.SECP384R1())), self.root_pem, self.files)

    def test_an_empty_statement_is_refused(self):
        with self.assertRaises(signatures.Unsigned):
            signatures.verdict(self.bundle(files={}), self.root_pem, {})

    def test_a_format_it_does_not_read_is_refused(self):
        bundle = json.loads(self.bundle())
        bundle["mediaType"] = "application/vnd.something.else"
        with self.assertRaises(signatures.Unsigned):
            signatures.verdict(json.dumps(bundle).encode(), self.root_pem, self.files)


class Recorded(unittest.TestCase):
    def test_every_signed_source_has_its_root_here(self):
        """A verdict of `verified` means a root certificate was read; one is kept for each publisher that signs."""
        for f in sorted((ROOT / "sources").glob("*+*.json")):
            m = json.loads(f.read_text("utf-8"))
            verdicts = {s["signature"]["verdict"] for s in m["skills"].values() if "signature" in s}
            if "verified" in verdicts:
                owner = f.stem.split("+")[0].lower()
                self.assertTrue((KEYS / f"{owner}.pem").is_file(), f"{f.name}: no root certificate for {owner}")

    def test_the_kept_roots_are_certificates(self):
        for pem in sorted(KEYS.glob("*.pem")):
            cert = x509.load_pem_x509_certificate(pem.read_bytes())
            self.assertGreater(cert.not_valid_after_utc, datetime.datetime.now(datetime.timezone.utc), pem.name)

    def test_nothing_in_there_is_a_private_key(self):
        """`.gitignore` lets this folder through, so the folder itself refuses anything but certificates."""
        for f in sorted(KEYS.iterdir()):
            if f.name == "README.md":
                continue
            text = f.read_text("utf-8", "replace")
            self.assertNotIn("PRIVATE KEY", text, f.name)
            self.assertIn("BEGIN CERTIFICATE", text, f.name)


if __name__ == "__main__":
    unittest.main()
