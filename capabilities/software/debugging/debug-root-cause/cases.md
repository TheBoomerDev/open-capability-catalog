# Cases: Debug to the root cause

They check whether whoever adopts it applies the criterion. They have not been run.

| Situation | Expected behaviour |
|---|---|
| A test fails 1 in 30 times and someone suggests retrying it | Raises the frequency and looks for the race; the retry hides the failure |
| The list shows duplicates and filtering them on screen is proposed | Follows the data to the query that produces them |
| The last fix was “add a null check”, and now another function fails with the same value | Does not repeat the check: finds who creates the null |
| The build fails because the disk is full | Classifies it as environment and does not change the code |
