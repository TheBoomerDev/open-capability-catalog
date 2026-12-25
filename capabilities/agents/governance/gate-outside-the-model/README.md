# A gate outside the model

Designs or reviews the control that decides each action of an agent from external code, fails closed and leaves a receipt. Use it to create hooks, permissions, policies or agent guardrails (permission gate, fail closed).

- [Instructions](SKILL.md)
- [Test cases](cases.md)
- [Provenance](provenance.md)

**You get:** Gate design with negative tests and declared limits.

**Do not use it for:** Writing the specific permission: use execution-contract; The whole layer of identity, policy, audit and suspension: use build-execution-kernel.
