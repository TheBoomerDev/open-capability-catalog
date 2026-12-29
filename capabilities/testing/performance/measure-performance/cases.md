# Cases: Measure and improve performance

They check whether whoever adopts it applies the criterion. They have not been run.

| Situation | Expected behaviour |
|---|---|
| A 3 % improvement with a 5 % variation | Discards it |
| Adding a cache is requested and the problem is one query per row | Fixes the query |
| The new version was always measured second | Repeats alternating the order |
| Removing a step that takes 10 % makes it twice as fast | Does not believe it: looks for the cache, the error or the work that is no longer done |
