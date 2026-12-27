# Compare JSON files

Compares two JSON files by structure and prints what was added, removed or changed with its path, whatever the order of the keys. Use it for configuration, API answers, contracts or exported data (json diff, drift, breaking change).

```bash
python3 tool.py BEFORE AFTER [--key ID] [--limit N]
```

For the [sample](sample/), `python3 ../tool.py before.json after.json --key id` prints:

```text
4 differences
+ $.new: null
- $.old: true
~ $.port: 80 -> 8080
~ $.users[id=1].name: "Ana" -> "Anna"
```

- **Gives:** one line per difference with its path.
- **Not for:** deciding whether a difference matters.
- **Keep in mind:** decimals are compared digit by digit, without rounding. Lists are compared by position unless --key names a field that identifies each item.
- It only reads and uses no network. `python3 tool.py --help` lists its options.
