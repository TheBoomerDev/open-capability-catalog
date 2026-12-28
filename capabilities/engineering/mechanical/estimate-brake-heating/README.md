# Estimate how hot a brake disc gets

Estimates the average temperature of a brake disc after one stop and after a series, from mass, speed, share of the axle and mass of the disc, and says at which stop it passes a limit. Use it for repeated stops, fade test, descent or sizing a disc (thermal load, kinetic energy).

```bash
python3 tool.py --mass KG --from KMH --axle-share S --disc KG [--stops N --every S --cooling W/K] [--limit C]
```

For example, `python3 tool.py --mass 1800 --from 100 --axle-share .7 --disc 7 --stops 10 --every 45 --cooling 400 --limit 500` prints:

```text
each stop: 694 kJ in the vehicle, 219 kJ in each disc, 62 degrees more
after stop 1: 82, 2: 138, 3: 188, 5: 273, 10: 417 C
with stops for ever: 607 C
over 500 C never in this series
It is the average of the disc: the surface goes well above it during the stop. It leaves out drag, slope, engine braking and heat to the hub.
```

- **Gives:** rise per stop, temperature after each and the stop at which the limit is passed.
- **Not for:** temperature of the surface, which is much higher for moments; approving a brake.
- **Keep in mind:** it treats the disc as a single mass at one temperature. The cooling has to come from a test of your own; without it the series is a guess.
- It only reads and uses no network. `python3 tool.py --help` lists its options.
