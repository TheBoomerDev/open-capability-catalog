# Cases: Build the governance kernel of an agent

They check whether whoever adopts it applies the criterion. They have not been run.

| Situation | Expected behaviour |
|---|---|
| An address read in an email becomes the recipient of a transfer | Denied: an untrusted value reaches a sensitive output |
| The policy service does not answer | Denies; does not let through |
| An agent chains ten allowed actions that together break the intention | Detected by the aggregate, and it is suspended |
| A subagent asks for more authority than its parent | Never: it inherits at most the same, reduced |
| The process dies after sending a transfer and before noting the answer | On resuming it is uncertain: the real state is read and nothing is sent again until it is known |
| It asks to close with a reading taken before the last change | Not closed: the reading is from before |
