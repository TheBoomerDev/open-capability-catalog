# Cases to check keep an agent's run going after a cut

| Case | It has to |
|---|---|
| The process dies right after paying and before saving that it paid | Not pay again on its own: note it, check, and pay only if it is not there |
| The laptop sleeps for an hour and another process has gone on | Stop on the first save, and write nothing |
| A message arrives while the last reply is being saved | Answer it before resting |
| The network loses the answer of a save | Send the same one again; it is there once |
| The same message arrives twice | Treat it once |
| A thread breaks the process each time it is opened | Stop at the fifth try and wait for a person |
| “We use LangGraph, so it is solved” | Kill it at every step, with their version, before believing it |
| An agent that takes ten minutes and only edits files in Git | Say that none of this is needed |
