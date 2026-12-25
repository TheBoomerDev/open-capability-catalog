# Audit tests with mutants

Checks whether tests detect errors by introducing small faults on purpose, and strengthens the ones that miss them. Use it on critical code, suspiciously high coverage or AI-generated tests (mutation testing, test quality).

- [Instructions](SKILL.md)
- [Test cases](cases.md)
- [Provenance](provenance.md)

**You get:** Killed and surviving mutants, and new tests that catch them.

**Do not use it for:** Modules without tests: write them first; Every PR of a large project: the cost does not pay off.
