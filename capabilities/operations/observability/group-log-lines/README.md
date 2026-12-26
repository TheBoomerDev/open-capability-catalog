# Group log lines

Groups the lines of a log by their pattern, ignoring dates, numbers and identifiers, and counts each one with its first and last line. Use it to find what repeats, what is rare or which errors a large log has before reading it (log analysis, templates, frequency, errors).

```bash
python3 tool.py FILE [--only errors] [--rare] [--limit N]
```

For the [sample](sample/), `python3 ../tool.py app.log` prints:

```text
4 lines, 1 name an error, 2 patterns
      3 × lines 1 to 4: 2026-01-02T10:00:01Z INFO request 101 done in 12 ms
      1 × line 3: 2026-01-02T10:00:03Z ERROR payment 7f3a9c21 refused by 10.0.0.4
```

- **Gives:** patterns with their count, first and last line and one example.
- **Not for:** finding the cause of a failure.
- **Keep in mind:** two different messages can share a pattern.
- It only reads and uses no network. `python3 tool.py --help` lists its options.
