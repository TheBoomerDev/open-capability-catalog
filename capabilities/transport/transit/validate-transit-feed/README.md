# Validate a public transport timetable

Checks a GTFS timetable of buses, trains, trams or ferries before it is published: missing files, stops and trips that do not exist, impossible times and coordinates, days without service. Also explains what runs on a given day, with holidays and departures after midnight such as 25:10. Use it to review a transit feed (GTFS schedule, stop_times, calendar_dates, bus timetable).

```bash
python3 tool.py FEED [--day YYYY-MM-DD] [--limit N]
```

For the [sample](sample/), `python3 ../tool.py feed --day 2027-01-06` prints:

```text
no errors found: 2 routes, 5 trips, 4 stops; it runs from 2027-01-01 to 2027-12-31
service day 2027-01-06 (wednesday): 1 trips, services fest
  exceptions that day: removed week, added fest
  24:50 at plaza (trip L1-night) is 00:50 on 2027-01-07, still the service of the day before
  25:10 at est (trip L1-night) is 01:10 on 2027-01-07, still the service of the day before
```

- **Gives:** errors with file and line, warnings, and what runs on the day asked.
- **Not for:** live positions or delays (GTFS Realtime); planning a journey: use assess-transit-connection.
- **Keep in mind:** it checks the core of the standard. Before publishing officially, also pass the [canonical validator](https://github.com/MobilityData/gtfs-validator), which knows every rule. Exit code 1 if there are errors.
- It only reads and uses no network. `python3 tool.py --help` lists its options.
