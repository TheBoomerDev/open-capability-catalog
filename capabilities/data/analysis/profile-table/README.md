# Profile a table

Describes the columns of a CSV, TSV, JSON or JSON lines file: type, empty cells, distinct values, range, mean, most frequent values and repeated rows. Use it as the first look at an unknown dataset or to check data quality (nulls, duplicates, outliers, schema).

```bash
python3 tool.py FILE [--decimal ,|.]
```

For the [sample](sample/), `python3 ../tool.py sales.csv` prints:

```text
4 rows, 4 columns, 1 repeated rows
- date: date; 0 empty; 3 distinct; 2026-01-03 to 2026-02-02; top 2026-02-02 (2), 2026-01-03 (1), 2026-01-20 (1)
- shop: text; 0 empty; 2 distinct; top Lugo (3), Vigo (1)
- units: integer; 2 empty; 2 distinct; 1 to 2, mean 1.5, median 1.5
- price: number; 0 empty; 2 distinct; 8 to 10.5, mean 9.25, median 9.25; top 10.5 (2), 8 (2)
```

- **Gives:** one line per column, plus rows and repeated rows.
- **Not for:** deciding whether the data are right for a purpose.
- **Keep in mind:** it says which columns have numbers with a decimal comma, and which ones could have it: `1.250` is 1250 in half the world and 1.25 in the other half. `--decimal ,` or `--decimal .` reads them. The number 1 and the text “1” are two values. A row with more fields than the header is an error.
- It only reads and uses no network. `python3 tool.py --help` lists its options.
