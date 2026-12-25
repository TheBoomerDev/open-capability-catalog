---
name: review-infrastructure-change
description: "Reads a Terraform, OpenTofu, Bicep, CloudFormation or Ansible plan and says what is destroyed, what is exposed and what is unknown before applying it. Use it in infrastructure PRs, imports, module refactors or drift (IaC, terraform plan, state, moved)."
---

# Review an infrastructure change

The code states the intention; **the plan states what will happen**. Review the saved plan and apply that same one.

## Look for, in order

1. **Destruction.** `delete` and also **replacements**: `["delete","create"]` and `["create","delete"]`. Databases, disks, keys, IPs and DNS.
2. **Exposure.** Open to anyone, public storage, wildcard permissions, encryption disabled.
3. **The unknown.** `after_unknown` means it is not known. Do not read it as “no”.
4. **Interruption.** Does it restart? Does it change something others use?
5. **Cost.** Size, replicas, traffic. A budget alarm warns; it does not stop the spend.
6. **What you did not expect.** A plan with more changes than the code points to drift, another version or another environment.

## Check the context

Correct account, region and workspace. Versions pinned in the lock file. Recent plan. Remote state with locking, versions and limited access.

**State and plan may contain secrets in clear text**, even if the screen says `sensitive`. Do not paste them in a PR.

Exit codes of `plan -detailed-exitcode`: 0 no changes, 1 error, 2 there are changes.

## Adopt and reorganise

- **Import:** one real resource, a single address. After importing, the plan must show no changes or explained differences.
- **Move:** `moved` blocks to rename without destroying. Do not delete them while someone comes from an old version.
- **Drift:** find out who changed it and why before overwriting. It may have been the fix for an incident.

In Ansible, check mode has limits: some tasks run anyway.

## Verdict

**Go · Go with conditions · Stop.** Each risk with resource, effect, whether it can be undone and which backup exists. Data without a checked backup are “Stop”.

Apply first in a similar environment. In production a person approves, and it is watched afterwards with the way back ready.
