---
name: preregister-experiments
description: "Fixes hypothesis, measure, threshold and analysis before seeing data, and avoids declaring confirmed what the design already guaranteed. Use it to test an idea, compare options or review a result that sounds too good (experimental design, sample size, statistics, validity)."
---

# Preregister experiments and read them honestly

## Before looking at data

Write and seal with date and digest:

1. Hypothesis and **which result would refute it**.
2. Main measure, one. The rest are exploratory.
3. Threshold that would change the decision and its reason.
4. Independent unit. Ten variations of a case count almost as one.
5. Sample size. With few cases a real effect may not be seen, and chance may look like an effect.
6. Exclusions, treatment of failures and stopping rule.
7. Exact analysis, already programmed if possible.

## Check that the experiment can go wrong

Ask yourself these questions. If one fails, do not measure yet:

- **Is the result guaranteed by construction?** If you invented the data assuming your hypothesis, confirming it adds nothing.
- Does the measure reward the form and not the result?
- Do both arms have the same information and tools?
- Does the budget allow covering every case, so any method wins?
- Does whoever scores know which arm is which?

Test the instrument with a case that should fail.

## Afterwards

| Verdict | When |
|---|---|
| Supported | Meets the fixed threshold, with data that did not presuppose it |
| Refuted | Meets the refutation condition |
| Inconclusive | The sample does not distinguish |
| Not measurable | The denominator or the source is missing |
| Exploratory | You changed something after seeing results, or the data are synthetic |

If the first pass does not confirm and you adjust parameters until it does, the result describes your adjustment. Keep both passes and mark it.

“Not measurable” is not a zero. “No error observed” is not “without errors”.

## Deliver

Result, interval, deviations from the plan, limits and the next cheapest test. Negatives are published just the same.
