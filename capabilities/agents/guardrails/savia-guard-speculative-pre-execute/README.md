# speculative-pre-execute

Guardrail “speculative-pre-execute”: Fires after each tool call. Reads the tool output + turn context and

- **Kind:** guardrail
- **Instructions:** [`.claude/hooks/speculative-pre-execute.sh`](../../../../shared/savia/.claude/hooks/speculative-pre-execute.sh)
- **Evidence:** not evaluated outside Savia
- **Origin:** Savia, commit `8cf541cf0a3c` (MIT)

Load it with `python tools/capabilities.py load savia-guard-speculative-pre-execute`.
