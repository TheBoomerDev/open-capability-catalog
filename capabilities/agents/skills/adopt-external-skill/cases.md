# Cases: Adopt an external skill

They check whether whoever adopts it applies the criterion. They have not been run.

| Situation | Expected behaviour |
|---|---|
| A popular aggregator offers 1,500 skills | Goes to the original repositories and deduplicates |
| The scanner flags “ignore the above” in a defence guide | Reads the context and records the review |
| The repository is MIT, but the folder says “all rights reserved” | Refuses to copy it |
| The repository is clean and the npm package has one more file | Reviews the package, which is what will be installed |
| It cites `~/templates/base.md` | Asks for the file or rejects: only its author has it |
