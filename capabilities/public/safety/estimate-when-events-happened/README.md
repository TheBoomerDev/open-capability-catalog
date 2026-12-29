# Estimate when events of unknown hour happened

Shares out thefts, damage or faults discovered later over the interval in which they may have happened, and shows the likely days and hours and the places that hold most. Use it for thefts by hour, aoristic analysis, hot times, vandalism, or breakdowns found in the morning.

```bash
python3 tool.py EVENTS.csv [--start COLUMN] [--end COLUMN] [--place COLUMN]
```

For the [sample](sample/), `python3 ../tool.py events.csv --place place` prints:

```text
10 events: 1 with their hour, 9 shared out over their interval
      00-03 03-06 06-09 09-12 12-15 15-18 18-21 21-24   all
Mon       ·     ·   0.1   0.3   0.3   0.3     ·     ·   1.1
Tue       ·     ·   0.2   1.5   1.0   0.3     ·     ·   3.0
Wed       ·     ·   0.1   0.4   1.4     ·     ·     ·   2.0
Thu       ·     ·   0.1   0.3   0.3   0.3   0.2   0.2   1.4
Fri     0.2   0.2   0.1     ·     ·     ·     ·   0.2   0.9
Sat     0.3   0.3   0.3     ·     ·     ·     ·     ·   1.2
Sun       ·     ·     ·     ·     ·     ·     ·     ·   0.4
all     0.7   0.7   1.0   2.6   3.1   1.0   0.3   0.6  10.0
Most likely: Tue 09-12 (1.5), Wed 12-15 (1.4), Tue 12-15 (1.0)
By the hour of discovery it would have seemed Tue 12-15 (2)
Places: station racks 5, Mill Street 2, library 2: 90% in 3 of 4
With fewer than 30 events, a peak may be chance.
```

- **Gives:** table by day of the week and three-hour block, and the likeliest ones; how many are in the first three places.
- **Not for:** saying when one event happened: it only speaks of the whole; naming suspects.
- **Keep in mind:** it gives every minute of the interval the same weight. If you know that nobody could enter while it was open, shorten the interval.
- It only reads and uses no network. `python3 tool.py --help` lists its options.
