# Check whether damp is condensation

Works out the dew point and the humidity right at a wall from three readings, says whether condensation or mould can form there, how to avoid it and whether opening the window dries. Use it for mould in corners, wet windows, cold bridges or ventilation (dew point, relative humidity).

```bash
python3 tool.py --air C --humidity % --surface C [--outside C %]
```

For example, `python3 tool.py --air 20 --humidity 65 --surface 14 --outside 6 80` prints:

```text
Dew point 13.2 C; the wall is at 14.0. Humidity right at the wall: 95 %
It is not wet, but above 80 % for days mould grows: condensation explains it.
To stay below 80 %: the air at 55 % or less, or the wall at 16.7 C or more.
Water in the air: 11.2 g/m3 inside, 5.8 outside: ventilating now dries.
One reading is one moment. Take several, with the day and the hour.
```

- **Gives:** dew point, humidity at the wall and what it means; limit of humidity or of temperature so that mould does not grow.
- **Not for:** leaks and rising damp: it only confirms or rules out condensation; moisture inside the wall.
- **Keep in mind:** an infrared thermometer misreads shiny surfaces: stick a piece of matt tape on them and measure the tape.
- It only reads and uses no network. `python3 tool.py --help` lists its options.
