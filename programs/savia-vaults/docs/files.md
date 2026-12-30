# Original files

A dome can keep PDF, Word, PowerPoint, Excel, CSV, JSON and text files as they came, read their text and cite each piece by page, slide, element or cell.

It is off until you turn it on for a dome in `savia-vaults.domes.json`:

```json
{ "name": "projects", "path": "/home/you/domes/projects", "confidentiality": "N2",
  "rag": { "enabled": true }, "files": { "enabled": true, "scan": "auto" } }
```

## Use

```bash
savia-vaults files add contract.pdf budget.xlsx --dome projects --tags contract
savia-vaults files list --dome projects
savia-vaults files text f_3c… --dome projects                  # [p. 2] Clause 7…
savia-vaults files get f_3c… --dome projects -o copy.pdf       # checked by its SHA-256
savia-vaults files add contract-v2.pdf --dome projects --replaces f_3c…
savia-vaults files rm f_3c… --dome projects                    # for good
savia-vaults rag search "penalty for delay" --domes projects   # cites “contract.pdf › p. 2”
```

An agent does the same with `vault_files`. Up to 20 MiB go through the conversation; for more, `upload` and `link` give an address and a token of one use ([server](files-http.md)).

## What you can count on

- **The original does not change.** It is stored by its digest, and every reading checks it. Replacing one makes a new revision and keeps the previous ones.
- **It says what it could not read.** Each revision has a state: `READY`, `PARTIAL` with what was skipped, `ARCHIVE_ONLY` when there is no usable text, `FAILED`, or `QUARANTINED` if the antivirus found something. A scanned PDF without text is never `READY`: there is no OCR.
- **Every operation leaves a receipt** signed with Ed25519, in a Git repository of its own that never leaves the machine. Trying again with the same `idempotencyKey` does nothing twice, and what was cut halfway is finished with `files recover`.
- **Deleting is deleting.** In an encrypted dome the key of that revision is destroyed, so an old copy of the store is of no use either. The nightly copy of the keys keeps it until it rotates.

## Reading documents and scanning them

Text, CSV and JSON need nothing. For the rest there are two pieces, which are installed in `~/.savia-vaults/tools` without being an administrator:

```bash
savia-vaults files status                    # what there is and what is missing
savia-vaults files setup                     # both; or --extractor, or --antivirus
savia-vaults files setup --uninstall
```

| Piece | What for | Size | Without it |
|---|---|---|---|
| Document reader: Python, [Docling](https://github.com/docling-project/docling) and openpyxl | PDF, Word, PowerPoint, Excel | About 2.2 GB, with the models for PDF | They are kept and can be downloaded, without text |
| [ClamAV](https://www.clamav.net) | Antivirus | About 150 MB | `"scan": "auto"` goes on; `"required"` refuses the file |

Versions and digests are fixed in the code, and nothing is installed if one does not match. The reader works in a process of its own, without network, with limits of time and memory. It never runs macros and does not recalculate formulas. Only Linux x86_64 installs by itself; elsewhere, set `SAVIA_FILES_PYTHON` and `SAVIA_FILES_CLAMSCAN`.

ClamAV reads 2 GiB at most. A larger file is refused with `required`, and marked as not scanned with `auto`.

## Encryption

Domes at N3 and N4 are always encrypted; the others, with `"files": { "enabled": true, "encryption": true }`. The original, its text, its record and the index of the search are sealed with [libsodium](https://libsodium.org), each revision with its own key. A dome that was encrypted does not go back.

It protects from a copy or a leak of the store and of its backups. It does not protect from somebody with your user account, who can read the key.

## Keys and copies

Without a copy of the keys, losing the disk is losing the encrypted files. Do this as soon as you have one:

```bash
savia-vaults files keys export --dir ~/recovery     # a recovery file and a phrase
savia-vaults files keys backup --out keys.sealed    # every night: only the recovery file opens it
```

Keep the phrase in your password manager and the file away from the computer. To restore:

```bash
savia-vaults files keys import savia-claves.recovery --phrase-file phrase.txt --backup keys.sealed
savia-vaults files verify --dome projects --deep
```

`files keys rotate --dome projects` changes the key without decrypting the originals.

## Who sees a document

The permissions of the dome, and on top of them those of the document, which only restrict:

```bash
savia-vaults files policy f_3c… --dome projects --readers ana,luis --writers ana
savia-vaults files policy f_3c… --dome projects --readers-inherit --level N2
```

Whoever may not read it does not know it exists: it is missing from the list, and asking for it says `NOT_FOUND`. A change holds in the next question, also in the searches.

## Settings

| Variable | If not set | What for |
|---|---|---|
| `SAVIA_FILES_HOME` | `~/.savia-vaults/files` | Where the files are kept. Never inside a Git repository |
| `SAVIA_FILES_KEYS_HOME` | `~/.savia-vaults/keys/files` | Where the keys are |
| `SAVIA_FILES_MAX_BYTES` | 1 GiB, up to 10 | Largest file. `files.maxBytes` lowers it for a dome |
| `SAVIA_FILES_MAX_EXTRACT_BYTES` | 256 MiB | Above it, the file is kept and not read |
| `SAVIA_FILES_EXTRACT_TIMEOUT_MS` | 300000 | Longest reading |
| `SAVIA_FILES_WORKERS` | 1 | Readers at the same time, each with about 1.2 GB of memory |

## Not yet

OCR, sound and video, and a level for each part of a document. The private history keeps the identifiers and digests of what was deleted, never its name or its text.
