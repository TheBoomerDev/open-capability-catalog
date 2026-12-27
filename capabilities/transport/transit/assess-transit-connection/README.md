# Tell whether a connection can be made

Tells whether there is time to change from one bus or train to another: earliest arrival between two stops of a GTFS timetable, walking time to the first stop, slack at each change and which connection is ruled out because there is not enough margin. Use it for journeys with changes (transfer, connection, catch the train, multimodal trip, itinerary).

```bash
python3 tool.py FEED --from STOP --to STOP --at 'YYYY-MM-DD HH:MM' [--walk MIN] [--change MIN]
```

For the [sample](sample/), `python3 ../tool.py feed --from 'Praza Maior' --to 'A Coruña' --at '2027-01-04 08:50' --walk=5 --change=8` prints:

```text
yes: arrives at 10:58, 1 change
  08:50 walk 5 min, at the stop 08:55
  09:00 Praza Maior → 09:20 Estación, line 1
  change at Estación: 60 min, 8 needed
  10:20 Estación → 10:58 A Coruña, line Tren
ruled out: the 09:26 line Tren at Estación, arriving at 10:05: 6 min to change and 8 are needed
Scheduled times only: it knows of no delays, cancellations or strikes.
```

- **Gives:** whether it can be done, each leg with its slack, and the connections ruled out.
- **Not for:** delays, cancellations and strikes; walking between streets: it does not know the map, so give the minutes.
- **Keep in mind:** it speaks of the scheduled times of the file. If the town, the date or the time are missing, ask for them. Timetables of two operators have to be in the same feed. For street-level routes, [OpenTripPlanner](https://github.com/opentripplanner/OpenTripPlanner) with OpenStreetMap. Exit code 1 if nothing gets there.
- It only reads and uses no network. `python3 tool.py --help` lists its options.
