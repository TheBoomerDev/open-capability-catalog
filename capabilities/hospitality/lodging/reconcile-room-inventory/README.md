# Reconcile rooms by night and channel

Counts the free rooms of each night and type from the bookings of every channel, with duplicates and repeated cancellations counted once and rooms out of service taken away, and warns of overbooking. Use it in hotels, guest houses and holiday lets (room inventory, availability, cancellations, channel manager).

```bash
python3 tool.py ROOMS BOOKINGS [--blocked CSV] [--from YYYY-MM-DD] [--nights N]
```

For the [sample](sample/), `python3 ../tool.py rooms.csv bookings.csv --blocked blocked.csv --nights 2` prints:

```text
night	type	rooms	sold	blocked	free
2027-03-05	double	3	1	0	2
2027-03-05	single	2	0	0	2
2027-03-06	double	3	1	1	1
2027-03-06	single	2	1	0	1
note: R2 has several lines: the last of the file counts, cancelled
note: R2 came twice cancelled: counted once
2 bookings in force, 1 cancelled, 0 nights overbooked
```

- **Gives:** rooms sold, blocked and free by night, and the nights overbooked.
- **Not for:** changing rates, bookings or channels; deciding who is moved when there is overbooking.
- **Keep in mind:** the same booking from two channels with different references counts twice: it cannot know they are the same guest. A status it does not know is an error, not a guess. Exit code 1 if a night is overbooked.
- It only reads and uses no network. `python3 tool.py --help` lists its options.
