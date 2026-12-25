# Cases: Decide which abilities to load, and when

They check whether whoever adopts it applies the criterion. They have not been run.

| Situation | Expected behaviour |
|---|---|
| The request is “tell me a joke” | Loads nothing |
| Two candidates differ only in the provider | Looks at what the project uses; if unknown, asks |
| Search improves in the cases used to tune it and not in the reserved ones | It is overfitted; discards the change |
| A skill names another it needs | Loads it only when that step arrives |
