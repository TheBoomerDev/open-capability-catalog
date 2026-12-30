# Files over the network

A server to upload and download large files: uploads that go on where they stopped, with [tus 1.0](https://tus.io/protocols/resumable-upload), and downloads by ranges.

```bash
savia-vaults user create eva                       # shows her token once
savia-vaults user grant eva projects writer
savia-vaults serve --transport http --port 8924 --domes savia-vaults.domes.json
```

It does not start without users. Outside this machine it asks for a TLS of its own (`--host 0.0.0.0 --tls-cert cert.pem --tls-key key.pem`) or for one in a proxy (`--behind-proxy`).

## Upload

`POST /v1/files/<dome>/uploads` creates the upload, and `PATCH`, `HEAD` and `DELETE` on the address it returns carry it on. Any tus client works:

```js
new tus.Upload(file, {
  endpoint: 'https://vaults.example/v1/files/projects/uploads',
  headers: { Authorization: 'Bearer ' + token },
  metadata: { filename: file.name },
}).start();
```

- It goes on after a cut, also if the server restarted. What is not finished expires after 24 hours.
- In an encrypted dome no piece is ever on the disk as plain text.
- At the end it is a document like any other: scanned, read, with its receipt.

## Read

| Address | What it gives |
|---|---|
| `GET /v1/files/<dome>/documents` | Only what that user may read |
| `GET /v1/files/<dome>/documents/<id>` | One document |
| `GET /v1/files/<dome>/documents/<id>/content` | The original. It takes `Range`, `If-None-Match` and `?revision=` |
| `GET /v1/files/<dome>/operations/<id>` | How an operation went, and its receipt |
| `GET /v1/health` | `{ "ok": true }` |

## From a conversation

A model should not carry gigabytes. With `SAVIA_FILES_HTTP_URL` set in the MCP server, `vault_files` with `upload` gives an address and a token of one use, good for an hour, and with `link` a download that lasts 15 minutes. The person opens them. Both act in the name of whoever asked, with the permissions they have at that moment.

## Permissions

- The personal token gives what its user may do, and it always expires.
- If a permission is withdrawn in the middle of a transfer, the transfer stops: it is checked again every 8 MiB or 30 seconds.
- A link with its token may stay in the logs of a proxy, which is why it lasts so little and serves for one document.

Behind nginx, turn off the buffers: `proxy_request_buffering off; proxy_buffering off; client_max_body_size 0;`.

| Variable | If not set | What for |
|---|---|---|
| `SAVIA_FILES_HTTP_URL` | | Public address, for `upload` and `link` |
| `SAVIA_FILES_HTTP_RATE` | 600 | Requests a minute for each user |
| `SAVIA_FILES_MAX_ACTIVE_UPLOADS` | 20 | Unfinished uploads for each user |
