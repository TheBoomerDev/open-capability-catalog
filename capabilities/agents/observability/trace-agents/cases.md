# Cases: Trace, measure and explain what an agent did

They check whether whoever adopts it applies the criterion. They have not been run.

| Situation | Expected behaviour |
|---|---|
| The final answer is wrong | Walks the tree to the first step that deviated; does not start by changing the prompt |
| Spend triples | Tokens per step: usually the whole context is resent each turn |
| Someone wants to store every conversation “just in case” | Structure and counts by default; content only with a purpose, redaction and expiry |
| The trace shows success and the file does not exist | Adds the check of the effect, not only of the call |
| Ten minutes without events between two calls | Says so; does not fill them in with what probably happened |
