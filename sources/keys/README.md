# Publisher root certificates

One PEM per publisher that signs its skills, named after the owner in lower case (`nvidia.pem`). The importer checks
each signature's chain against the root kept here; without the root, the signature is recorded as present and not
checked, and nothing claims an author.

A root arrives through a channel of its own — the publisher's repository or its documentation — and is committed by a
person who looked at it. `tools/signatures.py` says what is checked and in which order.

| File | Publisher | Where it came from |
|---|---|---|
| `nvidia.pem` | NVIDIA Corporation, Agent Capabilities Root 01 | `nv-agent-root-cert.pem` of [NVIDIA/skills](https://github.com/NVIDIA/skills) |
