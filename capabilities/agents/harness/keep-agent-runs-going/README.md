# Keep an agent's run going after a cut

Makes the run of an agent survive a crash, a restart, a sleeping laptop or a lost connection, without losing a message or doing anything twice: what to save and when, one owner at a time, an inbox for the rest, what to do with an action cut halfway, when to stop trying, and how to prove it by killing the process at every step. Use it to build or review a harness, a bot or a long-running agent that somebody depends on (durable execution, resume, checkpoint, crash recovery, idempotency, lease, fencing token).

- [Method](SKILL.md)
- [Reference: a thread that goes on after a cut](scripts/threads.py)
- [The proof: killing it everywhere](scripts/cut_everywhere.py)
- [Cases to check it](cases.md)
- [Provenance](provenance.md)
