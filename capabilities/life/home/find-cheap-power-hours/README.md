# Find the cheapest hours of electricity

Finds the cheapest hours in a row among the electricity prices of a day, and what it saves to run the washing machine, the oven or the charge of the car then. It reads what Red Eléctrica publishes for Spain (PVPC, spot price) or a CSV from anywhere. Use it to choose when to plug something in (electricity price by hour, cheapest hours, off-peak, EV charging).

```bash
python3 tool.py FILE|- [--hours N] [--between HH-HH] [--after YYYY-MM-DDTHH:MM] [--kwh X] [--per-mwh]
```

For the [sample](sample/), `python3 ../tool.py pvpc.json --hours 2 --kwh 1.2` prints:

```text
PVPC: 24 hours, from 0.1199 to 0.3925 €/kWh
Cheapest 2 h in a row: Tue 29 Dec, 03:00 to 05:00, 0.1220 €/kWh
Next, apart from those: Tue 29 Dec, 01:00 to 03:00, 0.1299 €/kWh
Dearest: Tue 29 Dec, 20:00 to 22:00, 0.3906 €/kWh
Using 1.2 kWh: 0.15 € in the cheapest, 0.47 € in the dearest
It only holds for a contract that charges by these prices, such as the PVPC. With a fixed price, the hours are those of the contract.
```

- **Gives:** the cheapest stretch, the next one and the dearest, with their average price; what a consumption costs in each.
- **Not for:** contracts with a fixed price: their hours are the ones they say; choosing a tariff: it compares hours, not contracts.
- **Keep in mind:** the prices are fetched apart, with no key: `curl -s "https://apidatos.ree.es/es/datos/mercados/precios-mercados-tiempo-real?start_date=2026-12-30T00:00&end_date=2026-12-30T23:59&time_trunc=hour" | python3 tool.py -`. Those of the next day are usually out by 20:45, Madrid time. The sample is the PVPC of the mainland on 29 December 2026, from Red Eléctrica. `redata-api` explains the rest of its data.
- It only reads and uses no network. `python3 tool.py --help` lists its options.
