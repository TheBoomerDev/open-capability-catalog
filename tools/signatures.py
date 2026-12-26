#!/usr/bin/env python3
"""Checks a publisher's detached signature, where the publisher ships one.

The manifest of an external source proves that what is downloaded is what was recorded. It does not prove that the
recorded thing came from its author. A publisher that signs its skills answers that second question, and this module
reads the one format found in the wild: a DSSE envelope over an in-toto statement, inside a Sigstore bundle, with the
certificate chain beside it (`skill.oms.sig`, as NVIDIA publishes).

What is checked, in this order:

1. The chain: each certificate is signed by the next, and the last is the publisher's root, which arrives through
   another channel and is kept in `sources/keys/`.
2. The envelope: the signature covers the payload, pre-authentication encoding included, under the leaf's key.
3. The content: every file taken from the source has the digest the signed statement gives for it.

A failure of 1 or 2 is a rejection. A file the statement does not name is not signed, and is reported as such: this
module never answers "signed" for something nobody signed.
"""
import base64
import datetime
import hashlib
import json

from cryptography import x509
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec, ed25519, padding, rsa

BUNDLE = "application/vnd.dev.sigstore.bundle"
STATEMENT = "https://in-toto.io/Statement/v1"


class Unsigned(Exception):
    """The signature does not hold, or does not cover what it claims to."""


def pae(payload_type, payload):
    """DSSE pre-authentication encoding: what is actually signed, so a payload cannot be read as another type."""
    t, p = payload_type.encode(), payload
    return b"DSSEv1 " + str(len(t)).encode() + b" " + t + b" " + str(len(p)).encode() + b" " + p


def check(cert, data, signature):
    """Raises InvalidSignature if `signature` over `data` does not come from the certificate's key."""
    key, algorithm = cert.public_key(), cert.signature_hash_algorithm or hashes.SHA384()
    if isinstance(key, ec.EllipticCurvePublicKey):
        key.verify(signature, data, ec.ECDSA(algorithm))
    elif isinstance(key, rsa.RSAPublicKey):
        key.verify(signature, data, padding.PKCS1v15(), algorithm)
    elif isinstance(key, ed25519.Ed25519PublicKey):
        key.verify(signature, data)
    else:
        raise InvalidSignature(f"key of a kind this does not check: {type(key).__name__}")


def chain(certificates, root, now=None):
    """The leaf, once every link up to the publisher's root holds. `certificates` are DER, leaf first."""
    certs = [x509.load_der_x509_certificate(c) for c in certificates]
    if not certs:
        raise Unsigned("the signature carries no certificate")
    now = now or datetime.datetime.now(datetime.timezone.utc)
    for c in certs:
        if not (c.not_valid_before_utc <= now <= c.not_valid_after_utc):
            raise Unsigned(f"certificate out of its dates: {c.subject.rfc4514_string()}")
    for a, b in zip(certs, certs[1:]):
        try:
            check(b, a.tbs_certificate_bytes, a.signature)
        except InvalidSignature:
            raise Unsigned(f"{a.subject.rfc4514_string()} is not signed by {b.subject.rfc4514_string()}")
    if root is not None:
        trusted = x509.load_pem_x509_certificate(root) if root.lstrip().startswith(b"-----") else x509.load_der_x509_certificate(root)
        last = certs[-1]
        if last.fingerprint(hashes.SHA256()) != trusted.fingerprint(hashes.SHA256()):
            try:
                check(trusted, last.tbs_certificate_bytes, last.signature)
            except InvalidSignature:
                raise Unsigned("the chain does not end in the root this catalogue keeps for that publisher")
    return certs[0]


def statement(bundle, root, now=None):
    """{file: sha256} of what the publisher signed, after checking the chain and the envelope."""
    if not str(bundle.get("mediaType", "")).startswith(BUNDLE):
        raise Unsigned(f"a signature format this does not read: {bundle.get('mediaType')!r}")
    envelope = bundle.get("dsseEnvelope") or {}
    payload, kind = envelope.get("payload"), envelope.get("payloadType")
    signatures = envelope.get("signatures") or []
    if not payload or not kind or not signatures:
        raise Unsigned("the envelope has no payload or no signature")
    material = (bundle.get("verificationMaterial") or {}).get("x509CertificateChain") or {}
    leaf = chain([base64.b64decode(c["rawBytes"]) for c in material.get("certificates") or []], root, now)
    data = pae(kind, base64.b64decode(payload))
    for s in signatures:
        try:
            check(leaf, data, base64.b64decode(s["sig"]))
            break
        except InvalidSignature:
            continue
    else:
        raise Unsigned("the signature does not cover the payload it carries")
    claim = json.loads(base64.b64decode(payload))
    if claim.get("_type") != STATEMENT:
        raise Unsigned(f"a claim this does not read: {claim.get('_type')!r}")
    signed = {}
    for r in (claim.get("predicate") or {}).get("resources") or []:
        if r.get("algorithm") != "sha256" or not r.get("digest") or not r.get("name"):
            raise Unsigned(f"a resource without a sha256 digest: {r.get('name')!r}")
        signed[r["name"]] = r["digest"]
    if not signed:
        raise Unsigned("the statement names no file")
    return signed


def verdict(bundle_bytes, root, files, now=None):
    """(signed, unsigned, who) for the files taken from the source. `files` is {path: bytes}, paths relative to the skill."""
    signed = statement(json.loads(bundle_bytes.decode("utf-8")), root, now)
    kept, missing = {}, []
    for path, data in sorted(files.items()):
        want = signed.get(path)
        if want is None:
            missing.append(path)
        elif hashlib.sha256(data).hexdigest() != want:
            raise Unsigned(f"{path} is not the file the publisher signed")
        else:
            kept[path] = want
    return kept, missing, None
