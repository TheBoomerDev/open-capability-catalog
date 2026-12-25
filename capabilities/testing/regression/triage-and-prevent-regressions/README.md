# Triage bugs and prevent regressions

Sorts incoming failures, removes duplicates, assigns severity and turns each fixed bug into a guard that stops it coming back, choosing which regression tests to run. Use it for bug backlogs, red or flaky CI, escaped defects or releases that break what worked (bug triage, regression testing, flaky tests, QA, test impact analysis).

- [Instructions](SKILL.md)
- [Test cases](cases.md)
- [Provenance](provenance.md)

**You get:** Ordered failures with evidence and owner, regression set and gaps.

**Do not use it for:** Finding the cause of one failure: use debug-root-cause; The service is down now: use respond-and-learn-from-incidents.
