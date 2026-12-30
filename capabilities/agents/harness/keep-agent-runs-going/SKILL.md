---
name: keep-agent-runs-going
description: "Makes the run of an agent survive a crash, a restart, a sleeping laptop or a lost connection, without losing a message or doing anything twice: what to save and when, one owner at a time, an inbox for the rest, what to do with an action cut halfway, when to stop trying, and how to prove it by killing the process at every step. Use it to build or review a harness, a bot or a long-running agent that somebody depends on (durable execution, resume, checkpoint, crash recovery, idempotency, lease, fencing token)."
---

# Keep an agent's run going after a cut

A run is what it has saved. Everything else goes away with the process.

## 1. How much of this does it need?

| The run… | It is enough with |
|---|---|
| Lasts minutes and only touches files under Git | Starting again |
| Lasts hours, or somebody waits for it | Rules 1 and 3 |
| Pays, sends, publishes or deletes | Also rule 5 |
| Can go on from two processes, computers or a telephone | All of them |

Starting again is not free. In two sets of tasks cut on purpose it cost 22 and 25 % more tokens, and 5 and 22 % of what used to come out well no longer did. With the conversation and the results of the tools saved, nothing was lost; but there the work lived in services. If it lives in files, save the files too: a commit or a copy for each step.

If you already have an engine for this (Temporal, Restate, DBOS), use it. Do not write one to avoid a dependency.

## 2. Five rules

1. **A log that only grows, and nothing goes on until the step is saved.** Message, call, result, question, answer, reply. The result of a tool is saved before the model sees it. Going back is one more entry, not a deletion.
2. **One owner at a time, and it is checked on every save.** Whoever runs the thread takes it with a token nobody had before, for thirty seconds that it renews. A process that slept longer still believes it is the owner: checking on taking is not enough. The save says its place in the log and its token, and is refused if either is not the next.
3. **Everybody else writes in an inbox**: messages, answers, stop. Each with an identifier, so that the same one twice counts once.
4. **Resting and looking at the inbox are one transaction.** If something came in, it does not rest.
5. **A call without a result is not run again.** It may have taken effect. The agent is told so, and told to check first. Give what goes outside a key of its own: if the other side recognises it, repeating is safe; if it does not, nothing you save here can promise “exactly once”.

A save sent again because its answer got lost is recognised by its place and its owner, and is not an error.

## 3. Going on

There is no recovery code. A cut run is a thread that says “running” and has nobody alive; whoever takes it enters the same loop. What comes next is decided only by the last entry:

| The log ends with | Then |
|---|---|
| A message, or the result of a tool | Ask the model |
| A call without a result, or a yes without one | Note that it was cut and may have taken effect; ask the model |
| A question without an answer | Go on waiting. If something else comes in, close it as not done; a yes that arrives later decides nothing |
| A reply | Look at the inbox and rest |

- **The try is counted before the log is read**, and it stops at five, even if it advanced in between. A thread that breaks whoever opens it would otherwise break them for ever. An orderly restart gives its try back.
- If the person was the one who left, it waits for them. If the cut is old (an hour on a desktop, a day on a server), it asks: the world has moved.
- **What cannot be saved is said**: commands in the background, variables of a script, half a reply. An agent that finds a value missing takes it for work not done.

## 4. The model and the network

- Losing the thread and losing the connection are two different errors. On the first, stop and throw away the memory. On the second, send the same save again for half a minute; if it does not come back, stop before the next step.
- Silence has a limit too, longer than the slowest answer you accept, and the person sees that it is waiting.
- Count separately the quick failures (two more tries, spaced and with some chance in them) and the long silences (one). None after a stop.

## 5. Do not take a framework's word for it

In August 2026 LangGraph 1.2.9 and CrewAI 1.15.2 ran finished work again after a real kill, and pydantic-graph 1.107 could not go on when cut inside a step. Two processes that resumed the same question fired its effect twice. Try yours, with your version.

## 6. Prove it

[`scripts/threads.py`](scripts/threads.py) is a reference to read and adapt, with SQLite and nothing else. [`scripts/cut_everywhere.py`](scripts/cut_everywhere.py) proves it:

```
python3 scripts/cut_everywhere.py
```

- It kills the process **at every point**: before and after each save, and between an effect and its result. Then at each two of them. Each effect has to be there once, each message once, and nothing left to do.
- It tries what no kill shows: two processes at once, one asleep longer than its time, a lost answer, a message at the last moment, an old yes, a thread that breaks whoever opens it.
- **It takes the rules out one by one, and something has to fail.** If nothing does, the check says nothing about that rule.

Put your runner in the place of the reference and leave the rest. If others will depend on the protocol, model it as well (`pdd-tla`): the order of events that breaks it is one that nobody writes by hand.

## 7. Once it is running

Count the runs that were cut, picked up and given up; the saves refused for not being the owner; the retries by cause; and how long a save takes, since every step waits for one.
