# Conectar un harness con el catálogo

Requisitos: Git, Python 3.9 o posterior y Bash (en Windows, Git Bash). El cliente no instala nada más.

```bash
git clone https://github.com/gonzalezpazmonica/capability-catalog ~/capability-catalog
cd /ruta/a/tu/proyecto
python3 ~/capability-catalog/tools/capacidades.py conectar claude
```

Cambia `claude` por el harness que uses. El comando añade la conexión sin tocar el resto de tu configuración e instala una skill puente que explica al modelo cómo buscar, cargar y seguir las Capabilities.

| Harness | Valor | Conexión que escribe en el proyecto | Comprobado |
|---|---|---|---|
| Claude Code | `claude` | `.mcp.json` | El CLI conecta con el servidor |
| OpenAI Codex | `codex` | `.codex/config.toml` | El CLI reconoce la configuración |
| GitHub Copilot (CLI y VS Code) | `copilot` | `.github/mcp.json` y `.vscode/mcp.json` | El CLI reconoce la configuración; VS Code, sin probar |
| Google Antigravity | `antigravity` | `.agents/mcp_config.json` | Según su documentación; sin probar |
| Freehand | `freehand` | Solo la skill puente; usa la terminal | El CLI busca y carga Capabilities por MCP |
| OpenCode | `opencode` | `opencode.json` | El CLI conecta con el servidor |
| Cursor | `cursor` | `.cursor/mcp.json` | Sin probar |
| Cualquier otro | `otro` | Solo la skill puente; usa la terminal | — |

Las comprobaciones son de conexión. Falta medir cómo trabaja cada modelo con las Capabilities.

La skill se instala en `.claude/skills/savia/` para Claude y en `.agents/skills/savia/` para los demás. La configuración contiene rutas de tu máquina, así que conviene no subirla a un repositorio compartido.

**Al abrir el proyecto**, acepta el servidor `savia` y confía en la carpeta si el harness lo pide.

**Freehand** guarda los servidores MCP por persona. La terminal le basta, pero si quieres usar MCP:

```bash
freehand mcp add savia -- python3 ~/capability-catalog/tools/capacidades.py mcp
```

## Uso

Habla con normalidad («revisa esta rama con el tribunal de código») o escribe un comando de Savia, como `/sprint-status alpha`. El harness busca la Capability, la carga y la ejecuta con sus propias herramientas y permisos.

Para trabajar sobre un proyecto real donde Savia espera `projects/<nombre>`:

```bash
python3 ~/capability-catalog/tools/capacidades.py vincular alpha /ruta/a/alpha
```

## Habilidades de otros repositorios

Las adoptadas aparecen en las búsquedas como «externa sin confirmar». Su texto lo ha escrito un tercero y tu agente lo seguirá, así que la primera vez decides tú si confías en cada fuente:

```bash
python3 ~/capability-catalog/tools/capacidades.py confiar                      # lista las fuentes
python3 ~/capability-catalog/tools/capacidades.py confiar trailofbits/skills   # muestra qué es y pide confirmación
python3 ~/capability-catalog/tools/capacidades.py confiar --todas
python3 ~/capability-catalog/tools/capacidades.py confiar trailofbits/skills --retirar
```

- La confirmación se escribe en un terminal; por MCP no se puede dar. Vale para un commit: si el catálogo lo cambia, se vuelve a pedir.
- Los archivos se descargan de GitHub al cargar la Capability, se comparan con las huellas del catálogo y se guardan en `~/.capability-catalog/externas`. Si uno no coincide, no se carga nada.
- Las maestras, las propias y las de Savia vienen en el catálogo y no necesitan confirmación ni red.

**Límite:** un agente con acceso a tu terminal y tu usuario podría simular la confirmación. Para impedirlo, veta `capacidades.py confiar` en los permisos de tu harness.

Cómo se eligieron: [selección y procedencia](seleccion.md).

## Dónde quedan los datos

El espacio de trabajo es `~/.capability-catalog/savia`. Reúne scripts, plantillas, memoria, perfiles e informes, y lo comparten todos los harnesses: lo que guarda uno lo encuentra otro. El cliente solo usa la red para actualizarse y para descargar habilidades externas confirmadas. Para cambiar la ubicación, define `SAVIA_ESPACIO` antes de conectar; `CAPABILITY_DATOS` cambia la de las externas.

## Actualizar

```bash
python3 ~/capability-catalog/tools/capacidades.py actualizar
```

Una sesión abierta ve las Capabilities nuevas sin reiniciar. Si has modificado archivos de la base, se conservan y el comando indica cuántos.

## Guardarraíles

Savia bloquea acciones peligrosas mediante hooks. Fuera de Savia hay dos niveles:

- **Automático**, en Claude Code y Codex: añade `--guardias` al conectar. Codex pide confiar en los hooks con `/hooks`.
- **Voluntario**, en los demás: la skill puente pide al modelo que consulte `capacidades.py guardia --comando "…"`. Un modelo puede olvidarlo, así que esto no sustituye a los permisos del harness.

Se aplican seis guardarraíles de terminal, los mismos que Savia usa con Codex. Son estrictos: por ejemplo, solo admiten `git push` a ramas `agent/*`. Con `--todos` se evalúan todos los de tipo `PreToolUse`.

## Qué cambia respecto a Savia

| Aspecto | En otro harness |
|---|---|
| Instrucciones, scripts, plantillas y memoria | Los mismos archivos de Savia |
| Tribunales y otros flujos con varios agentes | Dependen de que haya subagentes. Sin ellos, los roles se ejecutan por turnos y la revisión es menos independiente |
| Hooks de sesión, compactación o captura automática de memoria | No se disparan solos. La memoria se guarda cuando se pide |
| Azure DevOps, Jira, Slack y otros servicios | Necesitan tus credenciales y tu conexión en ese harness |
| Aplicaciones propias (Savia Web, móvil, Monitor, Vaults, Sonora) | No se convierten: son programas independientes |
