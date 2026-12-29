# Compute delivery metrics from a list of deployments

Computes the five DORA metrics of each service from a CSV of deployments: lead time, frequency, change fail rate, recovery and rework, with how many cases there are behind each. Use it for engineering metrics with no platform to buy, or before and after a change (DORA metrics, change failure rate).

```bash
python3 tool.py DEPLOYMENTS.csv [--service COLUMN]
```

For the [sample](sample/), `python3 ../tool.py deployments.csv` prints:

```text
shop: 12 deployments from 2026-03-02 to 2026-03-25
  deployment frequency   3.6 a week
  change lead time       half in 27.0 h or less, nine in ten in 4.3 days
  change fail rate       2 of 12 (17%)
  recovery from failure  half in 45 min or less, the longest 5.3 h
  deployment rework rate 2 of 12 (17%)
billing: 3 deployments from 2026-03-03 to 2026-03-24
  deployment frequency   1.0 a week
  change lead time       half in 11.3 days or less, nine in ten in 19.4 days
  change fail rate       1 of 3
  recovery from failure  half in 15.0 h or less, the longest 15.0 h
  deployment rework rate 1 of 3
  Under 10 deployments: look at the cases, not at the rates.
Compare each service with itself over time. Do not add services up, nor use it to judge people.
```

- **Gives:** per service: frequency, lead time, failures, recovery and rework.
- **Not for:** figures by person; comparing teams with each other.
- **Keep in mind:** the lead time runs from the commit to production. If a deployment carries several commits, write the oldest one, and always the same way.
- It only reads and uses no network. `python3 tool.py --help` lists its options.
