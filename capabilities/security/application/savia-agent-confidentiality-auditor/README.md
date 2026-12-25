# confidentiality-auditor

Audits a pull request for a public repository, looking for sensitive workspace data in the diff, and gives a signed CLEAN or BLOCKED verdict.

- **Kind:** agent, instructions in Spanish
- **Instructions:** [`.opencode/agents/confidentiality-auditor.md`](../../../../shared/savia/.opencode/agents/confidentiality-auditor.md)
- **Evidence:** not evaluated outside Savia
- **Origin:** Savia, commit `8cf541cf0a3c` (MIT)

Load it with `python tools/capabilities.py load savia-agent-confidentiality-auditor`.
