# code-twin-agent

Agente especializado en consultar el Application Code Twin de un proyecto. Usa code-twin-load.sh, code-twin-sync-check.sh y code-twin-simulate.sh para responder preguntas sobre la arquitectura y detectar CTFs obsoletos. Usar cuando se pregunta cómo funciona una clase o servicio, se quiere saber si el twin está sincronizado, o se necesita explorar el código via proxy de baja latencia sin leer el fuente completo.

- **Tipo:** agente
- **Instrucciones:** [`.opencode/agents/code-twin-agent.md`](../../../compartido/savia/.opencode/agents/code-twin-agent.md)
- **Evidencia:** sin evaluar fuera de Savia
- **Origen:** Savia, commit `8cf541cf0a3c` (MIT)

Se carga con `python tools/capacidades.py cargar savia-agent-code-twin-agent`.
