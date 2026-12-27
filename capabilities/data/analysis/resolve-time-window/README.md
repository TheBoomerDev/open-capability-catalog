# Turn “last quarter” into dates

Turns a time expression in English or Spanish into exact first and last day: last quarter, this month so far, last 30 days, Q3 2026, la semana pasada; with time zone, first day of the week and business year. Use it before filtering a report or a query by a relative period (date range, time window, relative date, calendar).

```bash
python3 tool.py WINDOW [--today YYYY-MM-DD] [--zone ZONE] [--week-starts sunday] [--fiscal MONTH]
```

For the [sample](sample/), `python3 ../tool.py 'el trimestre pasado' --today 2026-12-27 --zone Europe/Madrid` prints:

```text
2026-07-01 to 2026-09-30: 92 days, both included
read as the whole quarter before this one. Counted from 2026-12-27, Europe/Madrid.
for a query: >= 2026-07-01T00:00:00+02:00 and < 2026-10-01T00:00:00+02:00
```

- **Gives:** first and last day, how it was read, and the instants to filter by.
- **Not for:** counting working days: use count-working-days; vague expressions such as “recently”.
- **Keep in mind:** it always says how it read the expression: “last 3 months” are the three whole months before this one, and “last 30 days” include today. Read it back to whoever asked. What it does not understand is an error.
- It only reads and uses no network. `python3 tool.py --help` lists its options.
