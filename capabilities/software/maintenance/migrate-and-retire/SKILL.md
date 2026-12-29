---
name: migrate-and-retire
description: "Replaces or removes code, APIs, data or services without leaving anyone behind and with a way back. Use it to replace a library, change a schema, switch off a feature or remove dead code (migration, deprecation, legacy, sunset, upgrade)."
---

# Migrate and retire

## Decide whether to go ahead

What does it still provide? Who depends on it, including what is not visible in the code: scheduled jobs, reports, partners, people? Does the replacement cover real uses, the rare ones too? How much does not doing it cost? If there is no replacement, build it before announcing anything.

## Inventory

Search by name, by string, by configuration and by usage data. A search with no results does not prove it is unused: it may be loaded by a constructed name or from another repository. Add a usage log if you have time to wait.

## Phases

1. **Expand.** The new lives alongside the old. Nothing breaks.
2. **Migrate** its users, in batches that can be undone. Automate the mechanical part and review a sample.
3. **Compare.** Record what the old one answers to real inputs, errors included, before writing the new one. Then run both side by side, **answering still from the old one**, and look at the differences. Decide which are errors and which were the old error. Check that the new one really ran and did not fall back in silence.
4. **Cut.** Prevent new uses of the old.
5. **Retire** code, tests, documentation, permissions, jobs and alerts.

For data: a backup **restored in a trial**, repeatable migration, small batches, counts before and after. Dropping columns goes in a separate, later deployment.

## Rules

- Whoever retires does the migration work or delivers the tool. A notice migrates nobody.
- Optional notice if the old is stable. A deadline only if there is a risk or a cost that cannot be sustained.
- Define beforehand which signal forces a rollback, and rehearse it.
- A system half migrated indefinitely costs more than either of the two.

## Deliver

What was retired, proof that nobody uses it, accepted differences and who accepted them, and how to go back.
