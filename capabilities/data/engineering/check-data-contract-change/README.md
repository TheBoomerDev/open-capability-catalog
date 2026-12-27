# Check a change of data contract

Compares two versions of a data contract and says whether removing or changing a column breaks a report, who reads it, what is asked of whoever writes and what is harmless; also checks a CSV delivery against the new contract. Use it before changing a table others read (ODCS, data contract, breaking change, schema evolution).

```bash
python3 tool.py OLD NEW [--consumers CSV] [--data CSV] [--table NAME]
```

For the [sample](sample/), `python3 ../tool.py v1.yaml v2.yaml --consumers consumers.csv --data orders.csv` prints:

```text
1.2.0 → 1.3.0: compatible (0 breaking, 0 new demands, 1 harmless)
  harmless: orders.channel is new
delivery orders.csv: keeps the new contract
```

- **Gives:** breaking, demanding and harmless changes, with those affected.
- **Not for:** connecting to a database or a warehouse; rules of quality written in SQL.
- **Keep in mind:** it only knows the readers written in the list; “nobody documented reads it” is not “nobody reads it”. It reads plain YAML and refuses what it does not understand. For quality rules against real stores, [Data Contract CLI](https://github.com/datacontract/datacontract-cli). Exit code 1 if something breaks.
- It only reads and uses no network. `python3 tool.py --help` lists its options.
