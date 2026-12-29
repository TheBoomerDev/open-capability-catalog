---
name: measure-performance
description: "Improves speed or consumption from measurements, not hunches, and stops it getting worse later. Use it for slowness, memory use, heavy queries or performance budgets (slow, optimise, latency, profiling, N+1, Core Web Vitals)."
---

# Measure and improve performance

1. **Set the goal.** Which operation, with which data, on which machine and what figure would be enough. Use percentiles: the average hides those who suffer most.
2. **Measure the baseline.** Same environment, several repetitions, note the variation. Data of realistic size.
3. **Find where the time goes** with a profiler, the query plan or the network waterfall. Split the total: if a part weighs 5 %, fixing it will not be noticed. Say what the limit is now; if you cannot, you do not know what you measured, and it may be the program that generates the load.
4. **Formulate a cause** and predict how much it will improve.
5. **Change one thing** and repeat the same measurement.
6. **Decide.** If the improvement does not exceed the variation, undo the change.
7. **Protect it** with a limit in the tests or an alert.

## Where to look first

| Symptom | Usual suspect |
|---|---|
| Grows with the number of rows | One query per item, missing index, loading everything into memory |
| Slow only the first time | Start-up, connection, cold cache |
| Slow with many users | Locks, exhausted connections, serial work |
| The page takes long to show | Server response, blocking resources, main image |
| The page responds late | Long work on the main thread |
| The page jumps | Unreserved sizes |

On the web, the usual references are LCP up to 2.5 s, INP up to 200 ms and CLS up to 0.1, measured with real users.

## Fixes, from cheapest to dearest

Do not do it. Do it once. Do it in batches. Do it later. Do it in parallel. Cache it, with a clear rule for when it expires. Change the algorithm. Change the architecture.

## Traps

- Comparing with a warm cache in one version and a cold one in the other. Alternate the order.
- Measuring in development mode, or one side tuned and the other as it comes: that compares settings.
- A gain larger than the weight of what was changed. Something else was measured: a cache, an error, work that did not happen.
- Fast answers that are errors. Count failures and check that the outputs are right.
- Optimising a test unlike real use.
- Gaining speed by losing accuracy, without saying so.

## Deliver

Before, after, variation, conditions to repeat it and what was sacrificed.
