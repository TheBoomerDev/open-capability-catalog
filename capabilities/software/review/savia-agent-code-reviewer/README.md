# code-reviewer

Reviews .NET code as a quality gate before merge: vulnerabilities, SOLID, compliance with the approved spec and a report for the human reviewer.

- **Kind:** agent, instructions in Spanish
- **Instructions:** [`.opencode/agents/code-reviewer.md`](../../../../shared/savia/.opencode/agents/code-reviewer.md)
- **Evidence:** not evaluated outside Savia
- **Origin:** Savia, commit `8cf541cf0a3c` (MIT)

Load it with `python tools/capabilities.py load savia-agent-code-reviewer`.
