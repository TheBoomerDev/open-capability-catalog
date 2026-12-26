# Evolve the harness

Moves an agent's harness from its current state to the one a new goal needs, with the least context, without touching the person's work and with a way back. Use it when the goal changes, when the context fills with methods no longer needed, or to improve a harness from what failed (evolve, adapt, self-improving, reconfigure).

- [Instructions](SKILL.md)
- [Test cases](cases.md)
- [Provenance](provenance.md)

**You get:** New state of the harness, what entered and left and why, and how to go back.

**Do not use it for:** Designing an agent from scratch: use design-agent-harness. Splitting work among several agents: use orchestrate-agents. Comparing two versions with tasks: use evaluate-agents.
