---
name: find-failures-by-diversity
description: "Spreads a testing budget over different combinations to discover classes of failure that repeated sampling does not touch. Use it to test systems with many variables, agents or prompts (exploratory testing, edge cases, combinatorial, fuzzing)."
---

# Find failures by covering different areas

Repeating similar cases spends budget on what is already known.

1. **Choose the variables that change behaviour**, three to six: type of task, size, language, permissions, prior state, load, tool down.
2. **Split each into few values**, with extremes, and set impossible combinations aside.
3. **Cover before repeating.** One case in each area, starting with the most different ones. If they do not all fit, make sure of every pair of values at least.
4. **Add weight** to the serious: money, data, authority, irreversible.
5. **Define failure beforehand**, including acting when it should have stopped.
6. **Group by class**, not by symptom. Ten failures with one cause are one class.
7. **Go deeper** around each new class: which variable causes it?
8. **Repeat** with the remaining budget in empty areas.

Deliver a map: tested and fine, tested and wrong, untested. The last column is the one most often forgotten and the one that prevents false security.

## Limits

You choose the variables: what does not occur to you does not appear. Reserve a part for chance and another for real incidents. Finding more classes does not say how often they happen in production; that needs a representative sample.
