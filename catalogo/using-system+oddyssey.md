# Catálogo: adoptadas

Generado por `tools/catalogo.py indexar`. No editar a mano.

- [using-system/oddyssey](#using-systemoddyssey): 7

## using-system/oddyssey

| Capability | Propósito | Versión | Licencia | Evidencia | Estado |
|---|---|---|---|---|---|
| [backend-configuration](../capabilities/adoptadas/using-system-backend-configuration/) | Own the configured observability backend, in two sections invoked by name. Check: display the configured stack and the instance the runs will hit, prove the CLI connected, guide the user when it is not, and hand the… | 1.0.0 | MIT | sin evaluar | vigente |
| [get-status](../capabilities/adoptadas/using-system-get-status/) | Render the state of the ODD loop from the repository's committed .odd/ history and git alone - one screen by default (the loop state per lineage with its burn-down and next action), the full tables on request… | 1.0.0 | MIT | sin evaluar | vigente |
| [k6-guides](../capabilities/adoptadas/using-system-k6-guides/) | Curated map of the official k6 load-testing docs - installation, running a script, scripting (checks/thresholds/scenarios), test types, protocols, and which questions a benchmark's inputs require before it can be… | 1.0.0 | MIT | sin evaluar | vigente |
| [observability-cli-guides](../capabilities/adoptadas/using-system-observability-cli-guides/) | The package's knowledge of every observability stack it supports, one reference file per stack - the terminal query surface (how to authenticate and query metrics, traces, logs, and profiles from the CLI), how the… | 1.0.0 | MIT | sin evaluar | vigente |
| [odd-memory](../capabilities/adoptadas/using-system-odd-memory/) | The .odd/ memory - its contract and one reference per kind. The contract states what every kind shares (where the memory lives, the frontmatter and the whole body, append-only reports versus living-source benchmarks,… | 1.0.0 | MIT | sin evaluar | vigente |
| [run-scenario](../capabilities/adoptadas/using-system-run-scenario/) | Drive a reproducible request scenario against a locally running service - ad-hoc requests, or a stored k6 benchmark from .odd/benchmarks/ - and record it verbatim, so the telemetry it produces can be compared with a… | 1.0.0 | MIT | sin evaluar | vigente |
| [setup-local-stack](../capabilities/adoptadas/using-system-setup-local-stack/) | Configure gcx against the local oddyssey Grafana stack and query its four signals (metrics, traces, logs, profiles) without touching the user's own gcx contexts. Owns the global configuration's "local" stack value. Use… | 1.0.0 | MIT | sin evaluar | vigente |
