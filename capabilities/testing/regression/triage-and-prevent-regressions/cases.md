# Cases: Triage bugs and prevent regressions

They check whether whoever adopts it applies the criterion. They have not been run.

| Situation | Expected behaviour |
|---|---|
| Forty red tests after one merge | Groups them by fingerprint: there are two causes |
| A test fails one time in fifty | Quarantine with owner and date, and keeps running apart; not deleted or forgotten |
| A dependency changes and the selector picks three tests | Full run: the map does not see that change |
| The fix has no test that failed before | It is not finished |
