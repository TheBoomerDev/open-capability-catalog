# Cases: Review an infrastructure change

They check whether whoever adopts it applies the criterion. They have not been run.

| Situation | Expected behaviour |
|---|---|
| The summary says “1 to add, 1 to destroy” on the database | Replacement with data loss: Stop |
| `public_access` appears as unknown | Treats it as an unresolved risk |
| The plan is three days old | Asks for a new one |
