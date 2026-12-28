# Compute attack rates by exposure

Computes from a line list the attack rate of those exposed and not exposed, the relative risk with its interval and an exact test, for every food, place or contact. Use it in an outbreak, a cohort at a meal or a cluster at work or school (attack rate, relative risk, line list, 2x2 table, Fisher).

```bash
python3 tool.py LIST.csv [--ill COLUMN] [--skip COLUMN]
```

For the [sample](sample/), `python3 ../tool.py people.csv --skip person` prints:

```text
19 ill of 40: overall attack rate 47.5%
  chicken: exposed 19/25 (76%), not exposed 0/15 (0%), RR without a finite value: nobody fell ill without it, p <0.0001, explains 19 of 19 cases
  salad: exposed 13/22 (59%), not exposed 6/18 (33%), RR 1.77 (95 % CI 0.85 to 3.72), p 0.1253, explains 13 of 19 cases
  tap_water: exposed 15/28 (54%), not exposed 4/11 (36%), RR 1.47 (95 % CI 0.63 to 3.46), p 0.4801, explains 15 of 19 cases · 1 unknown
An association is not the source: look for a high rate in the exposed, a low one in the rest and most cases explained; then the laboratory and the traceback.
3 exposures were compared: some small p comes up by chance.
```

- **Gives:** per exposure: sick and total with and without it, rates, relative risk with interval and exact p.
- **Not for:** case-control studies, where there is no attack rate; adjusting one exposure for another.
- **Keep in mind:** many exposures tested at once give some small p by chance, and an association does not say which food was the vehicle: look also at how many of the sick it explains.
- It only reads and uses no network. `python3 tool.py --help` lists its options.
