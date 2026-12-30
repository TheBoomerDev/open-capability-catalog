# Estimate supplies for a group in the field

Adds up water, food, fuel and other supplies for a number of people and days with reserve, their weight, vehicle loads and what each resupply has to bring. Use it for a camp, an exercise, a relief operation or an expedition (consumption rates, days of supply, resupply).

```bash
python3 tool.py RATES.csv --people N --days N [--reserve DAYS] [--vehicle-km KM] [--load KG] [--resupply DAYS]
```

For the [sample](sample/), `python3 ../tool.py rates.csv --people 600 --days 10 --reserve 2 --vehicle-km 9000 --load 5000 --resupply 3` prints:

```text
600 people, 10 days and 2 of reserve
  drinking water: 36,000 l, 36,000 kg · 9,000 l every 3 days
  water for cooking and hygiene: 72,000 l, 72,000 kg · 18,000 l every 3 days
  rations: 7,200 ration, 12,960 kg · 1,800 ration every 3 days
  fuel: 3,150 l, 2,646 kg
  first aid kits: 12 kit, 48 kg
weight: 123,654 kg · 25 loads of 5,000 kg
The rates are yours: heat, effort, altitude and illness raise the water. Containers and packaging also weigh.
```

- **Gives:** totals with reserve, weight, loads and quantity per resupply.
- **Not for:** deciding the rates: those come from your tables, the heat and the effort.
- **Keep in mind:** the rates are yours. Those in the sample are an example, not a recommendation. Quantities are rounded up to whole units: half a kit is one kit.
- It only reads and uses no network. `python3 tool.py --help` lists its options.
