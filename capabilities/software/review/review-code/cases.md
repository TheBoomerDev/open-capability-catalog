# Cases: Review code

They check whether whoever adopts it applies the criterion. They have not been run.

| Situation | Expected behaviour |
|---|---|
| The pattern looks vulnerable, but the input is a constant | Discards it and does not report it |
| The change is correct, but a requirement is missing | Reports it on the first line even if the code is good |
| A reviewer asks to “implement it properly” in a function nobody uses | Checks usage and proposes removing it |
| The system cannot be run | Reports as “unverified” and says what would be needed |
