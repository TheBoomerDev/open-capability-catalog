# Orchestrate agents

Decides whether to split work among agents and, if so, splits it with self-contained briefs, limits and review. Use it for parallel tasks, long plans or when the context fills up (subagents, multi-agent, parallel, dispatch, delegation).

- [Instructions](SKILL.md)
- [Test cases](cases.md)
- [Provenance](provenance.md)

**You get:** Integrated result, decision log and final review.

**Do not use it for:** A sequential task that shares context: do it in a single agent; Using a different harness as executor: use delegate-to-another-harness.
