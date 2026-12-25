---
name: recover-service
description: "Designs backups, restore and continuity with measurable objectives, and proves they work by really restoring. Use it with databases, Kubernetes, cloud, storage or after data loss (disaster recovery, RPO, RTO, business continuity)."
---

# Prepare and test the recovery of a service

A backup that has not been restored is a hope.

## Objectives

- **RPO:** how much data you can lose.
- **RTO:** how long you can be down, from the failure until it **serves**, not until it starts.

The business decides them, with the cost in front.

## What you protect against

| Failure | Covered by | Not covered by |
|---|---|---|
| A machine or zone goes down | Redundancy | — |
| Someone deletes or corrupts | Backup with history | **The replica: it copies the error instantly** |
| Ransomware | Immutable, separate backup | A backup reachable with the same keys |
| The region or account goes down | Backup in another region and account | Backups in the same account |
| The key is lost | Separate custody | Any backup encrypted with it |

## Inventory

Data, configuration, secrets and keys, certificates, DNS, identities, images, infrastructure as code and **the start-up order**. What gets forgotten is usually the key or the DNS.

## Surprising details

- Point-in-time restore usually creates a **new** instance: network, permissions and parameters may be the defaults.
- In S3 with versioning, deleting leaves a marker and earlier versions remain; removing a version is final.
- Deleting the server may also delete its automatic backups.
- A volume snapshot may not be consistent for the database.
- Restoring Kubernetes objects does not restore the data.

## Rehearsal

1. Define the success criterion beforehand.
2. Restore in an **isolated** environment, without real emails, payments or notices.
3. Do it with the written guide and someone who did not write it.
4. Check with business questions: last order, totals, permissions, a full journey.
5. Measure real RPO and RTO.
6. Also try it failing: without a key, with a damaged backup.
7. Clean up, correct the guide and set a date for the next.

## In a real incident

Preserve what is left before touching. Do not restore on top of the original. Decide the point with the responsible person. Communicate at intervals even if there is no news.
