# Mini harness for any model

Runs a small agent with any model or provider, cloud or local (Ollama, vLLM, OpenAI, Anthropic…), which loads its abilities from this catalogue on demand to spend few tokens and little context. Use it for an agent without a commercial harness, with a local model, in a script or in CI (lightweight agent, provider agnostic).

- [Instructions](SKILL.md)
- [Test cases](cases.md)
- [Provenance](provenance.md)

**You get:** Answer, project changes and a log with turns and tokens.

**Do not use it for:** Designing a harness of your own: use design-agent-harness; Splitting work between commercial harnesses: use delegate-to-another-harness.
