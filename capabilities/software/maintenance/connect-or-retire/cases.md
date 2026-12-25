# Cases: Connect or retire

They check whether whoever adopts it applies the criterion. They have not been run.

| Situation | Expected behaviour |
|---|---|
| A detector with 200 tests that only continuous integration runs | No consumer: it is tested, but not applied |
| The roadmap says another module uses it | Checks the code; the plan is not a consumer |
| A piece with no trace is loaded by a constructed name | Does not delete it without measuring use |
