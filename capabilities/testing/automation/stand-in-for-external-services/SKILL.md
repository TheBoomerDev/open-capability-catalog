---
name: stand-in-for-external-services
description: "Tests whatever talks to a payment, mail, login or any other outside service without its real keys: chooses between the official simulator, a server from the specification, recordings or a small local double, and keeps it faithful to the contract. Use it for webhooks, retries, rate limits and idempotency (fake, mock server, sandbox, third-party API, end-to-end)."
---

# Test against stand-ins for external services

The double replaces the **outside** service, at the network. Your code runs whole. If you replace your own functions, you are testing the double.

## 1. Choose, from least to most work of your own

1. **The provider's simulator or test environment.**
2. **A server generated from its specification** (OpenAPI, GraphQL), with the version pinned in the repository.
3. **Recorded answers**, for reading. Recorded with invented data: they usually drag keys and personal data along.
4. **A small local server**, only for what the previous ones do not give: state between calls, signatures, failures on demand.

## 2. Rules of the double

- It listens **only on the machine itself**, on a free port. The address comes in by configuration, and the test **refuses to start** if it points outside.
- Test keys. If one that looks real shows up, stop.
- It checks what it receives against the contract. A route or a field it does not know is a **noisy error**, never an empty “200”.
- It notes each call. A double nobody called proves nothing: the test fails.

## 3. What has to be tested

| Situation | What is checked |
|---|---|
| The answer is lost and it is retried | One charge, not two |
| The same notice arrives twice, or out of order | The final state is the same |
| A false or old signature | Rejected, without effects |
| “Too many requests” | It waits what it is told and gives up at some point |
| Slowness, a cut, half an answer | It does not hang or leave things half done |
| The service adds a field | Nothing breaks |

Check the **result an outsider would see**: charges, messages, state. Not which internal function was called or in what order.

## 4. That it does not age

The double copies what the service was on one date. Write that down, together with the version of the contract. Every so often run a handful of the same tests against the real test environment; if they differ, the double is the one that is wrong.

## 5. A model is an outside service too

An application with agents is tested with a model that plays written turns: what it has to receive, what it says or which tool it calls. It costs nothing and always does the same. If it receives something else, or the turns run out, the test fails there and says so.

Write also its failures: too many requests, an error, a silence, an answer cut halfway. This proves your program, not the judgement of the model: for that, `evaluate-agents`.

## 6. Say what it does not prove

Login pages, fraud, extra verification, certificates, real quotas and times. That needs a short test in the provider's environment. State it with the result: “passes with doubles” is not “works with the provider”.
