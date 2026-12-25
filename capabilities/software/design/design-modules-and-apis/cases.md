# Cases: Design modules and APIs

They check whether whoever adopts it applies the criterion. They have not been run.

| Situation | Expected behaviour |
|---|---|
| A new service “in case the database changes some day” | Asks for the second real implementation |
| A charge operation may be retried | Requires an idempotency key |
| Someone wants to fix a typo in a public error message | Checks whether anyone depends on the text and proposes a stable code |
