# Calculate the lights a room needs

Works out by the lumen method how many luminaires a room needs for a level of light, what they draw and the watts per square metre. Use it for a home office, a classroom, a workshop or a shop (lux, lumens, lighting layout, utilisation factor).

```bash
python3 tool.py --room LxW --lux LUX --lumens LUMENS [--watts WATTS] [--height H] [--use U] [--maintenance M]
```

For example, `python3 tool.py --room 4x3 --lux 300 --lumens 1500 --watts 14` prints:

```text
6 luminaires of 1,500 lm: 327 lux maintained, 409 when new
  room 12.0 m2, room index 1.01, use 0.54 (estimated), maintenance 0.80, 8,260 lm in all
  84 W, 7.0 W/m2
It is an average over the whole room: it says nothing of glare, shadows or evenness. For one desk, light the desk and leave the room lower.
```

- **Gives:** number of luminaires, level reached, power.
- **Not for:** glare, uniformity and daylight; emergency lighting.
- **Keep in mind:** it gives the average. On a desk, 500 lux are better reached with 300 in the room and a lamp than with more ceiling lights.
- It only reads and uses no network. `python3 tool.py --help` lists its options.
