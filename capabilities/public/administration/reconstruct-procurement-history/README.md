# Rebuild the history of a public contract

Rebuilds a public contract from its open data releases: what was announced, awarded, signed and modified, on what date and by how much the value or the deadline changed, without counting an amendment as another contract. Use it for transparency, journalism, control and audit of public procurement (OCDS, open contracting, tender, award, amendment).

```bash
python3 tool.py FILE… [--process OCID] [--limit N]
```

For the [sample](sample/), `python3 ../tool.py releases.json` prints:

```text
1 processes from 4 releases

ocds-xxxxxx-0001: 3 releases, buyer Concello de Exemplo
  2026-02-01 tender
    tender: title School roof repair
    tender: status active
    tender: value 60,000 EUR
    tender: method open
  2026-04-10 award/contract
    CHANGES tender: status from active to complete
    tender: bidders 3
    award A1: status active
    award A1: value 52,000 EUR
    award A1: suppliers Cubertas Norte
    contract C1: status active
    contract C1: value 52,000 EUR
    contract C1: award A1
    contract C1: ends 2026-08-31
  2026-07-20 contractAmendment
    CHANGES contract C1: value from 52,000 EUR to 57,200 EUR
    CHANGES contract C1: ends from 2026-08-31 to 2026-10-15
    contract C1: amendment M1 2026-07-18 Hidden damage in the beams
  in all: 1 awards, 1 contracts; contract C1 52,000 EUR → 57,200 EUR
  not published in these files: payments
note: ocds-xxxxxx-0001: release 3 came twice, the same: counted once
A change is not an irregularity: it asks for its reason in the file, not for a verdict.
```

- **Gives:** each process in order, with what changes and what is not published.
- **Not for:** declaring that there is an irregularity; data that are not in the OCDS standard.
- **Keep in mind:** a change asks for its reason in the file, not for a verdict. It sees only what those files publish. To validate the data against the schema, [Lib CoVE OCDS](https://github.com/open-contracting/lib-cove-ocds); for risk indicators, [Cardinal](https://github.com/open-contracting/cardinal-rs).
- It only reads and uses no network. `python3 tool.py --help` lists its options.
