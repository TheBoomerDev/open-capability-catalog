# Scan for secrets

Looks for keys, tokens, private keys and passwords written in files, and prints where they are with the value masked. Use it before a commit, before publishing a repository or before sharing a folder (leaked credentials, api key, hardcoded password, gitleaks).

```bash
python3 tool.py PATH
```

For the [sample](sample/), `python3 ../tool.py clean` prints:

```text
1 files, 0 possible secrets
```

- **Gives:** file, line and type of each possible secret, masked.
- **Not for:** looking in the Git history, or proving that there are none.
- **Keep in mind:** exit code 1 if it finds something. It can miss secrets and give false alarms.
- It only reads and uses no network. `python3 tool.py --help` lists its options.
