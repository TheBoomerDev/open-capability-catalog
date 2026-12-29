# Work in a loop

Designs a loop in which an agent repeats work by itself, or watches something and speaks only when it changes, with small tasks, state on disk, external checks and stop conditions. Use it for long, overnight or continuous-improvement autonomous work and for alerts (agent loop, ralph, unattended, autoresearch, monitor, watch).

- [Instructions](SKILL.md)
- [Test cases](cases.md)
- [Provenance](provenance.md)

**You get:** Bounded loop with a log of each turn and a reviewable result.

**Do not use it for:** A task that finishes in one session; Splitting among several agents at once: use orchestrate-agents.
