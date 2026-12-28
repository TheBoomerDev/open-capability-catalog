# Cost a working vehicle per kilometre

Works out what a taxi, van or lorry costs per kilometre and per occupied kilometre, and what each hour has to bring in to earn what is wanted. Use it for operating cost, price per km, empty running, break-even or fares.

```bash
python3 tool.py COSTS.csv --km KM [--occupied PERCENT] [--hours HOURS] [--want AMOUNT]
```

For the [sample](sample/), `python3 ../tool.py taxi.csv --km 55000 --occupied 55 --hours 2100 --want 24000` prints:

```text
13380.00 a year · 0.243 per km driven: 0.096 for moving, 0.147 for having it
  depreciation: 4200.00 (31 %)
  fuel: 3355.00 (25 %)
  insurance: 2220.00 (17 %)
  tyres and servicing: 1925.00 (14 %)
  licence and fees: 900.00 (7 %)
  cleaning: 780.00 (6 %)
each occupied km has to bring in 1.236 to earn 24000.00
each hour has to bring in 17.80 to earn 24000.00
Without the VAT that is recovered. Depreciation is a cost even if nobody sends a bill for it.
```

- **Gives:** fixed and variable cost, per km and per occupied km, and what an hour has to bring in.
- **Not for:** taxes of a country; setting a regulated fare.
- **Keep in mind:** depreciation and the driver's own pay are costs even if nobody sends an invoice for them: include them.
- It only reads and uses no network. `python3 tool.py --help` lists its options.
