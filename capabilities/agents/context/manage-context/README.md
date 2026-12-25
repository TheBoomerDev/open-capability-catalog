# Manage an agent's context

Decides what goes in, what is summarised, what is searched and when to start afresh so the agent stays accurate in long work. Use it when the window fills up, the agent forgets instructions, repeats work or costs rise (context engineering, compaction, context rot, KV cache).

- [Instructions](SKILL.md)
- [Test cases](cases.md)
- [Provenance](provenance.md)

**You get:** Context allocation, cut-off point and proof that it improves.

**Do not use it for:** Memory across projects: use memory-with-approval; Trimming fixed rules: use prune-instructions.
