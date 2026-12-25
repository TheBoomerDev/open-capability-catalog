# Cases: Serve models and govern their use

They check whether whoever adopts it applies the criterion. They have not been run.

| Situation | Expected behaviour |
|---|---|
| One person, a laptop | Ollama or llama.cpp; no gateway or Kubernetes |
| “It gives 5,000 tokens per second” | With how many simultaneous users, which lengths and what time to first token? |
| The main provider fails and the gateway switches to a cheaper one | Only if that one may see the data and passes the same tests; and it is recorded |
| Out of memory with long contexts | Calculates the KV cache before changing the card |
