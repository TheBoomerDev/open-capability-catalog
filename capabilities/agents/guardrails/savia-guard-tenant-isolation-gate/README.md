# tenant-isolation-gate

Guardrail “tenant-isolation-gate”: prevents access between tenants.

- **Kind:** guardrail
- **Instructions:** [`.claude/enterprise/hooks/tenant-isolation-gate.sh`](../../../../shared/savia/.claude/enterprise/hooks/tenant-isolation-gate.sh)
- **Evidence:** not evaluated outside Savia
- **Origin:** Savia, commit `8cf541cf0a3c` (MIT)

Load it with `python tools/capabilities.py load savia-guard-tenant-isolation-gate`.
