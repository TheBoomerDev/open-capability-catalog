# diagram-architect

Architecture diagram analyst. Reviews an existing Mermaid diagram against the project's stack and business rules, detects inconsistencies, and proposes a Feature/PBI breakdown. Read-only: it returns a report and writes no files. Use when a Mermaid architecture diagram needs review before planning.

- **Kind:** agent, instructions in Spanish
- **Instructions:** [`.opencode/agents/diagram-architect.md`](../../../../shared/savia/.opencode/agents/diagram-architect.md)
- **Evidence:** not evaluated outside Savia
- **Origin:** Savia (MIT). Its text lives in this catalogue

Load it with `python tools/capabilities.py load savia-agent-diagram-architect`.
