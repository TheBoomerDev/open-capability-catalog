# Cases: Orchestrate agents

They check whether whoever adopts it applies the criterion. They have not been run.

| Situation | Expected behaviour |
|---|---|
| Three tasks touch the same file | Does not run them in parallel |
| An agent returns “done” with no changes in the diff | Treats it as not done |
| The harness has no subagents | Works in turns and warns that the review is less independent |
| One task in ten is blocked by a permission | The independent ones go on and the decision is grouped |
| Somebody proposes 100 agents “to do it better” | Asks what the deadline is worth, and says what the extra ones add |
| Two agents changed the same function for different reasons | A third one joins both changes; if they answer the same question differently, it picks one and says so |
