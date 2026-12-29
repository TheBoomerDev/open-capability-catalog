---
name: audit-tests-with-mutants
description: "Checks whether tests detect errors by introducing small faults on purpose, and strengthens the ones that miss them. Use it on critical code, suspiciously high coverage or AI-generated tests (mutation testing, test quality)."
---

# Audit tests with mutants

Coverage says which lines run. A mutant says whether anyone would notice they are wrong.

## Procedure

1. **Narrow it down** to one critical module and work on a copy. The suite must pass before you start.
2. **Choose changes that would be real faults**, one per mutant: `<` to `<=`, limit plus one, negated condition, removed check, ignored error, different default, two steps swapped, permission omitted.
3. **Run** the whole suite with each one and note which test fails first. Always restore.
4. **Classify:**
   - *Killed:* some test fails for the right reason.
   - *Survivor:* everything stays green.
   - *Equivalent:* behaviour does not change. Justify it; it is the usual excuse.
   - *Invalid:* does not compile or times out for another cause.
5. **For each survivor**, write a behaviour test that fails with it and passes without it. If you cannot, that code may be unnecessary.
6. **Repeat** with the survivors only.

## Count properly

`killed / (total − equivalent − invalid)`. Also publish the raw count, the list of mutants, the commit and the command. A 100 % refers to the mutants you chose.

## Prioritise

In a large code base, start with the functions that are at once **branched and hardly covered**: each change there is a guess. Then, by what they protect: Authorisation, money, input validation, deletion, concurrency and restore. For security controls, the most useful mutant is removing the control: if nothing fails, it was not tested.

## Traps

- A test that fails with any change is tied to the implementation.
- The tool reports “killed” because the suite was already red.
- Added tests that copy the formula in the code.
