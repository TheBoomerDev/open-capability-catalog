# Work in a loop

Designs a cycle in which an agent repeats work by itself with small tasks, state on disk, external checks and stop conditions. Use it for long, overnight or continuous-improvement autonomous work (agent loop, ralph, unattended, autoresearch).

- [Instructions](SKILL.md)
- [Test cases](cases.md)
- [Provenance](provenance.md)

**You get:** Bounded loop with a log of each turn and a reviewable result.

**Do not use it for:** A task that finishes in one session; Splitting among several agents at once: use orchestrate-agents.
