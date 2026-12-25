# test-runner

Ejecución de tests y verificación de cobertura post-commit. Ejecuta suite completa de tests, valida que todos pasan, verifica cobertura contra umbral mínimo (TEST_COVERAGE_MIN_PERCENT). Si tests fallan, delega a dotnet-developer. Si cobertura insuficiente, orquesta architect, business-analyst y dotnet-developer para diseñar e implementar tests necesarios. Usar tras cada cambio de código ya guardado.

- **Tipo:** agente
- **Instrucciones:** [`.opencode/agents/test-runner.md`](../../../compartido/savia/.opencode/agents/test-runner.md)
- **Evidencia:** sin evaluar fuera de Savia
- **Origen:** Savia, commit `8cf541cf0a3c` (MIT)

Se carga con `python tools/capacidades.py cargar savia-agent-test-runner`.
