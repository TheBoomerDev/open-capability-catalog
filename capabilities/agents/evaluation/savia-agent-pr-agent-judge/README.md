# pr-agent-judge

External 5th judge of the Code Review Court — wraps qodo-ai/pr-agent OSS (SPEC-124). Opt-in via COURT_INCLUDE_PR_AGENT=true. Use when the Code Review Court is in session with COURT_INCLUDE_PR_AGENT=true.

- **Kind:** agent
- **Instructions:** [`.opencode/agents/pr-agent-judge.md`](../../../../shared/savia/.opencode/agents/pr-agent-judge.md)
- **Evidence:** not evaluated outside Savia
- **Origin:** Savia (MIT). Its text lives in this catalogue

Load it with `python tools/capabilities.py load savia-agent-pr-agent-judge`.
