---
name: review-security
description: "Looks for exploitable vulnerabilities by following data from whoever can attack them, and discards false positives. Use it to review code, an API, a PR or a scanner finding from a security point of view (security review, vulnerability, OWASP, audit)."
---

# Review security

A finding is real when someone without permission gets something they should not. It needs an attacker, a path and a harm.

## 1. Place the code

Who runs it and with which privileges? Who controls each input? Draw the trust boundaries: user, another organisation, administrator, service, dependency, AI model. Report on the code requested, but investigate the whole repository.

**What is usually trusted:** deployment configuration, environment variables and constants. A URL that comes from configuration is not a forged request.

## 2. Walk from the input to the effect

- **Authorisation on the object**, on top of being logged in. Compare each route with its siblings: the one lacking a check the others have is suspicious.
- Injection in queries, commands, templates and file paths.
- Requests the server makes to addresses chosen by the user.
- **Life cycle** of sessions, tokens, invitations and permissions: are they still valid after expiring, being revoked or changing owner?
- Checking and using at different moments, and two requests at once.
- The same input read in two ways by the proxy and the application.
- Secrets in logs, errors, history or artefacts.
- Dependencies with known faults **that this code reaches**.
- Build chain: workflows that run third-party code with permissions.
- **AI agents:** external text treated as an instruction, tools with more permission than needed, model output used as a command, poisoned memory.

## 3. Try to disprove it

Restate the finding precisely. Many false positives fall there. Then:

1. Does an attacker really control the input?
2. Is there an earlier validation or a framework protection?
3. What could that person already do without the flaw?
4. Can you demonstrate it safely, locally and with fake data?

Models tend to see flaws and exaggerate their severity. A dangerous pattern is a clue, and its being exploitable elsewhere proves nothing here.

| Certainty | Condition | What you do |
|---|---|---|
| Confirmed | Full path demonstrated | Report with severity |
| To verify | One fact is missing | Report apart and say which |
| Theoretical | Good practice with no path | Omit or group in one line |

## 4. Report and look for siblings

For each confirmed one: who attacks, steps, effect, `file:line`, minimal fix and a test that blocks it. Severity goes **on the scale of whoever owns the system**. If they have none, say who can do what and with which harm, and let them rank it: an invented scale looks like a decision that nobody took. Look for the same cause in the rest of the code. List what you did not review: silence is read as approval.

Do not publish an unfixed flaw or include real secrets in the report.
