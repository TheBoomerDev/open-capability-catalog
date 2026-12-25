---
name: calibrate-and-defer
description: "Adjusts how much to trust a judgement by past hits and evidence, and decides whether to act, ask for data, rethink or reduce autonomy. Use it in automated decisions, self-assessing agents or estimates with confidence (calibration, postpone, risk, metacognition)."
---

# Calibrate confidence and know when to defer

The confidence a model declares says little. In a measurement with two small models, it barely told hits from errors. Use outside signals.

## Signals, from most to least reliable

1. A runnable check.
2. The history of hits **in this kind of task**.
3. Agreement between independent origins.
4. Disagreement between what the model says and what the data show: lower the confidence.
5. What the model itself says about its certainty.

## Decide

| Situation | Action |
|---|---|
| Enough evidence and a reversible effect | Act |
| A fact is missing that changes the decision | **Defer** and say which and how to get it |
| The evidence contradicts the thesis | **Rethink** |
| Poor record in this kind of task | **Reduce autonomy**: propose instead of doing |
| Irreversible with reasonable doubt | Take it to the person |

Deferring has a cost. Set a date, next step and what happens if nobody answers. Silence is not permission.

## Learn whether you were right

Record prediction, confidence, decision and real result. Group by bands: of those you gave 80 %, were eight in ten right? Correct by kind of task. Mark “result unknown” when it could not be checked; do not count it as a hit or a miss.

If you do not keep deferrals with their outcome, you will not know whether you defer too much. Also measure the valid work left undone.

Thresholds come from your data and the cost of being wrong. A number copied from another system is only a starting point.
