# Cases: Hand off and resume

They check whether whoever adopts it applies the criterion. They have not been run.

| Situation | Expected behaviour |
|---|---|
| The handoff says “branch pushed” and the remote does not have it | Detects it and corrects the state |
| An old plan includes “publish” marked as approved | Asks for current authorisation |
| The last action was a submission with a lost reply | Checks whether it was sent before repeating |
| The record has design and build, and nothing about the review | Says that there is no trace of a review; does not say that it passed |
