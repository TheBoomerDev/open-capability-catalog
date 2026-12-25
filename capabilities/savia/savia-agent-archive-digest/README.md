# archive-digest

Digestión de formatos de archivo y contenido comprimido via markitdown (SE-172). Soporta ZIP (itera contenidos), EPub, Outlook .msg. Usa markitdown como capa 0 universal de extracción e indexa el output en memoria del proyecto. Usar cuando aparece un ZIP, EPub o .msg que hay que digerir.

- **Tipo:** agente
- **Instrucciones:** [`.opencode/agents/archive-digest.md`](../../../compartido/savia/.opencode/agents/archive-digest.md)
- **Evidencia:** sin evaluar fuera de Savia
- **Origen:** Savia, commit `8cf541cf0a3c` (MIT)

Se carga con `python tools/capacidades.py cargar savia-agent-archive-digest`.
