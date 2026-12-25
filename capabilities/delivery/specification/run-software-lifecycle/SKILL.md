---
name: run-software-lifecycle
description: "Orders a project from idea to retirement, with the test cycle in parallel, and fits control to risk. Use it to define a team's process, prepare a release or fit agents into the cycle (SDLC, STLC, TDLC, release, DevSecOps, quality gates)."
---

# Run the software and test lifecycle

Tests start with the first question, not when the code is ready.

| Phase | Leaves when | Tests in parallel |
|---|---|---|
| **Discover** | There is a problem with data and someone responsible | How will we know it helped? |
| **Define** | Behaviour, limits and what stays out | Every requirement is checkable; edge and abuse cases |
| **Design** | Parts, contracts, data and threats | Strategy, environments and test data |
| **Build** | Small change, reviewed and integrated | Unit and contract tests next to the code |
| **Verify** | Meets the definition in a realistic environment | Integration, security, performance, accessibility, recovery |
| **Release** | It can be deployed and **rolled back** | Smoke and gradual release |
| **Operate** | Objectives, alerts and incident guide | Monitoring and restore tests |
| **Retire** | No users, with data kept or deleted | Check that nothing depended on it |

The test cycle itself: analyse requirements → plan by risk → design cases → prepare environment and data → run → record defects → close with what was learned.

## Fit it to the risk

- **Low** (internal, reversible): review, basic tests and direct deployment.
- **Medium** (customers): contracts, gradual release and a rehearsed rollback.
- **High** (money, health, sensitive data, physical safety): threats, traceability from requirement to test, independent review and named approval.

A gate exists if it ever stops something. One that always passes is unnecessary.

## Test strategy

Many fast ones in the logic, enough at the boundaries, few end-to-end on the journeys that bring money or trust. An unstable one is fixed or removed within days. Coverage points to what was not touched; it does not prove what was tested.

## With agents

An agent can do almost any phase. What does not change: whoever builds does not approve themselves, people decide scope, risk and release, and each step leaves evidence. As writing gets faster, the bottleneck moves to review: limit work in progress.

## Measure the system

Time from idea to use, release frequency, percentage of changes that fail and recovery time. Do not measure people or lines.
