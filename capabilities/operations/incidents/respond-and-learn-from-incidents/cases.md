# Cases: Respond to an incident and learn from it

They check whether whoever adopts it applies the criterion. They have not been run.

| Situation | Expected behaviour |
|---|---|
| The service fails right after a deployment | Rolls back first; investigates afterwards |
| Four people try things at once | Names a coordinator and one change at a time |
| The postmortem says “be more careful” | Rejects it: asks for a change in the system |
| The same incident comes back for the third time | Opens a problem with an owner; more restarts are not enough |
| Two services have an alarm called “HighLatency” | Takes the procedure of the service that is failing, or asks |
