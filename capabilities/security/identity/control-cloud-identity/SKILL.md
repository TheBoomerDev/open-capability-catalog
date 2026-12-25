---
name: control-cloud-identity
description: "Reviews who can do what in AWS, Azure, Google Cloud, Kubernetes and pipelines, replaces long-lived keys with federation and checks revocation. Use it in IAM audits, CI OIDC, access or staff departures (least privilege, workload identity, RBAC)."
---

# Control identities and permissions in the cloud

Trusting an identity and allowing it something are two decisions. Review both.

## Order of preference

| Who | Use | Avoid |
|---|---|---|
| Person | Single sign-on, second factor and temporary elevation | Local user with a key |
| Service in the cloud | Managed identity or role | Secret in configuration |
| Pipeline | OIDC with a credential lasting minutes | Key stored in the repository |
| Container | Its own identity per service | The node's |

## OIDC in pipelines

Check **issuer, audience and subject**. The subject must fix repository **and** branch or environment. A wide wildcard lets in any branch, or another repository. A workflow that runs code from a fork cannot have secrets.

## Effective permissions

Reading one policy is not enough. Combine the identity's, the resource's, organisation limits, boundaries and session. An explicit denial wins. A boundary **limits, it does not grant**. Use the provider's simulator and test with the real identity in a trial environment.

Look for: wildcards in action and resource, permission to create or pass roles, public access, external accounts, groups with many people, unused identities and old keys.

## Reduce

1. See what was used in the last months.
2. Propose a policy with that. Ask about yearly tasks.
3. Apply in observation mode, if it exists.
4. Remove and watch denials. Keep the way back ready.

## Revoke

Removing the permission does not always cut access: **issued tokens** may be valid until they expire and there are caches lasting hours. For a departure or an incident: block the identity, close sessions, rotate keys, review what it created and **check with a request that it no longer gets in**. Note how long it took.

## Emergency account

Two, not depending on single sign-on, with guarded keys, an alarm when used and periodic testing.

Kubernetes secrets are encoded, not encrypted: check encryption of the store and who can read them.
