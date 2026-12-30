# Query tables with SQL

Runs a SQL query over CSV, TSV, JSON or JSON lines files, each one as a table, to filter, join, group, sum or rank without loading the data into the conversation. Use it for any total, average, count or join over exported data (csv, spreadsheet export, aggregate, pivot).

```bash
python3 tool.py 'SELECT …' FILE [FILE…] [--decimal ,|.] [--limit N]
```

For the [sample](sample/), `python3 ../tool.py 'SELECT substr(date,1,7) month, shop, sum(units) units, count(*) rows FROM sales GROUP BY 1,2 ORDER BY 1,2' sales.csv` prints:

```text
month	shop	units	rows
2026-01	Lugo	2	1
2026-01	Vigo	1	1
2026-02	Lugo		2
(3 rows)
```

- **Gives:** the result as tab-separated text.
- **Not for:** changing the files, or reading Excel workbooks.
- **Keep in mind:** `--decimal ,` reads `1.234,50` as 1234.5. A column with `1.250` can be 1250 or 1.25: until you say it with `--decimal ,` or `--decimal .`, it is shown as it was written, and the tool refuses to add, compare or sort it. A row with more fields than the header is an error, not a cut row.
- It only reads and uses no network. `python3 tool.py --help` lists its options.
