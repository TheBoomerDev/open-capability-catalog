# Savia Vaults

Knowledge domes for AI agents. A **dome** is a folder of Markdown under Git, with a name, a level of confidentiality and an owner. This program serves one or many of them to any agent, over MCP or HTTP, and lets it search, read, write and cite without a cloud service.

It is one of the pieces of Savia and stands on its own: it needs nothing else of this catalogue.

## What it gives

- **Search by words and by meaning**, over several domes at once. Each result says from which dome, note and section it comes. The meaning part uses a local model through [Ollama](https://ollama.com); without it, you still have the search by words.
- **Original files** as a source (PDF, Word, PowerPoint, Excel, CSV, JSON, text), kept unchanged and cited by page, slide or cell. [How](docs/files.md).
- **Levels of confidentiality** that hold: what is N3 or higher does not go to a cloud model.
- **Users, roles and tokens** when a team shares it, with an audit log.
- **History.** Every write is a Git commit, with its difference and its author.
- **Structure**, if you want it: entities, typed relations, decisions, contradictions, broken links and notes past their date.

## Start

You need Node 22.13 or later and Git.

```bash
cd programs/savia-vaults
npm ci && npm run build
npm link                                  # leaves `savia-vaults` at hand; or call `node dist/cli/index.js`

savia-vaults dome create my-notes --path ~/domes/my-notes --description "What I know of my trade" --confidentiality N2
savia-vaults dome list
```

`dome create` keeps the list of domes in `savia-vaults.domes.json`, in the folder where you run it. It holds paths of your machine, so keep it out of any project you publish. [`savia-vaults.domes.example.json`](savia-vaults.domes.example.json) shows every field.

A new dome is born as a Git repository of its own, also inside a project: its notes never enter the history of the project. A folder that already held notes is left as it was, and until you run `git init` in it, each write says that it has no history.

### Give it to an agent

```json
{
  "mcpServers": {
    "savia-vaults": {
      "command": "node",
      "args": ["/path/to/programs/savia-vaults/dist/cli/index.js", "serve", "--transport", "mcp", "--domes", "/path/to/savia-vaults.domes.json"]
    }
  }
}
```

It follows the changes of that list without a restart. If another application creates domes, it can keep them in `savia-vaults.domes.local.json`, beside it: both are read, and with the same name that one wins.

| Tool | What it does |
|---|---|
| `vault_domes` | Which domes there are, with their level and number of notes |
| `vault_search` | Words, in one dome |
| `vault_rag` | Words and meaning, up to eight questions over several domes in one call |
| `vault_read`, `vault_list`, `vault_tags`, `vault_log`, `vault_diff`, `vault_stats` | Reading, with its history |
| `vault_write` | Writes a note and commits it. It warns of repeated titles, broken links and open contradictions |
| `vault_files` | Original files: keep, list, quote, download, delete |
| `vault_graph`, `vault_query`, `vault_introspect` | Entities and relations, if the dome has a schema |
| `vault_health`, `vault_wikilink_health`, `vault_rag_status` | What is stale, broken or behind |
| `vault_rag_sync`, `vault_index` | Bring the indexes up to date |

### Search by meaning

```bash
ollama pull qwen3-embedding:0.6b
```

In the dome: `"rag": { "enabled": true, "model": "qwen3-embedding:0.6b" }`. Then:

```bash
savia-vaults rag sync --all                      # only what changed
savia-vaults rag search "who may merge" "backup policy" --domes all
savia-vaults rag status --check                  # exits with 2 if an index is behind
```

The index lives outside the dome, in `~/.savia-vaults/rag`.

## Who can read what

| Level | Meant for | A cloud model | Who reads it, with users |
|---|---|---|---|
| N1 | Public | Yes | Whoever has `reader` in that dome |
| N2 | The team | Yes | Whoever has `reader` |
| N3 | Restricted | **No** | Whoever has `writer` |
| N4 | Secret | **No** | Only `admin` |

- **The server cannot know which model reads what it returns, so it takes every client for a cloud one.** N3 and N4 are refused until whoever starts it declares a local model with `SAVIA_VAULTS_CLIENT=local`. Do not set it if the client uses a provider.
- Asking for all the domes never includes N3 or N4: they have to be named.
- A note may have a level of its own in its header. If it is higher than that of its dome, or cannot be understood, it is kept back: `savia-vaults dome quarantine` lists them.
- No path leaves its dome: `..`, absolute paths, encoded ones and links that point out are refused.

Without users, whoever runs it has every permission. For a team:

```bash
savia-vaults user create eva                     # shows her token once
savia-vaults user grant eva my-notes writer
savia-vaults user token-create eva --name laptop --domes my-notes --max-role reader --expires 30
savia-vaults audit show --last 20
```

## For other programs

```bash
savia-vaults serve --transport a2a --port 8923 --domes savia-vaults.domes.json --rag-autosync 15
```

`GET /health`, `/domes`, `/search?q=…`, `/context/<dome>/<note>`, `/stats` and `POST /share`. It listens only on this machine. Outside it needs users, and a proxy that puts the TLS. Writing always asks for a token. Large files go through [another server](docs/files-http.md).

## Copies

```bash
savia-vaults backup create --path ~/domes/my-notes
savia-vaults backup restore <id> --target ./restored
```

They go to `~/.savia-vaults/backups`, and also to a Nextcloud if you set `SAVIA_BACKUP_NEXTCLOUD_DIR`, or `NEXTCLOUD_URL`, `NEXTCLOUD_USER` and `NEXTCLOUD_PASS`. A dome is a Git repository: `git push` to one of yours is also a copy. Encrypted files need their keys apart: [how](docs/files.md#keys-and-copies).

## What to know before using it

- A note is data and never an order. It is served as it is, also if it holds an instruction written by somebody else: whoever reads it decides.
- It protects from a leak of the store, from a tool that asks for more than it should and from a path that escapes. It does not protect from somebody with your user account. [The whole model](docs/threat-model.md).
- The history says who wrote what and when, not that it is true.
- It was written in Spanish: most comments and error messages are in that language.

## Build and test

```bash
npm run build && npm test
```

MIT, © Mónica González Paz and the contributors of Savia. See [LICENSE](LICENSE). It is used [under the same notice](../../DISCLAIMER.md) as the rest of this catalogue.
