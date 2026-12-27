# Test against stand-ins for external services

Tests whatever talks to a payment, mail, login or any other outside service without its real keys: chooses between the official simulator, a server from the specification, recordings or a small local double, and keeps it faithful to the contract. Use it for webhooks, retries, rate limits and idempotency (fake, mock server, sandbox, third-party API, end-to-end).

- [Method](SKILL.md)
- [Cases to check it](cases.md)
- [Provenance](provenance.md)
