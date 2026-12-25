# Cases: Tests first, in slices

They check whether whoever adopts it applies the criterion. They have not been run.

| Situation | Expected behaviour |
|---|---|
| The new test passes the first time | Suspicious: checks that it fails when the code is broken |
| The inside of a module must change without changing what it does | Does not change tests; if one breaks, checks whether it tested internal details |
| A single-use script is requested | Does not impose the cycle; a minimal check is enough |
