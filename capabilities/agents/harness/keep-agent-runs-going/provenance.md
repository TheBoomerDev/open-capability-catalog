# Provenance: Keep an agent's run going after a cut

The text and the programs are new. The sources contribute criterion; their wording has not been copied.

| Source | What it contributes | Licence |
|---|---|---|
| [n8n-io/werk, Durable threads](https://github.com/n8n-io/werk/blob/8b3ea9b9bcf42ab27e6dd9410091049b40d86fc2/docs/design/durable-threads.md) | A log with one owner and an inbox, resting only with the inbox empty, a call cut halfway that is told and not repeated, the limit of tries, killing at every save, and taking each rule out | Apache-2.0 |
| [Resume Means Resume](https://arxiv.org/abs/2608.03836) (S. Khan, 2026) | What frameworks do after a real kill, with their versions, and that a question resumed twice fires twice | Cited, nothing copied |
| [Measuring Session State Recovery for Crashed LLM Agents](https://arxiv.org/abs/2612.00477) (Suneja et al., 2026) | What starting again costs, what the conversation is enough for, and saving each result before handing it over | Cited, nothing copied |
| [How to do distributed locking](https://martin.kleppmann.com/2016/02/08/how-to-do-distributed-locking.html) (M. Kleppmann, 2016) | A paused process does not know that its time ran out: whoever keeps the data checks the token | Cited, nothing copied |
| Tests of the reference in this folder | Twenty points to cut at, and each two of them, without faults; and a fault for each rule taken out | MIT |
