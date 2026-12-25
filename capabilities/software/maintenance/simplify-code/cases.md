# Cases: Simplify code

They check whether whoever adopts it applies the criterion. They have not been run.

| Situation | Expected behaviour |
|---|---|
| A check looks useless, but history shows it was added after a data loss | Keeps it and explains it |
| An abstract class with a single subclass | Merges them, unless it is a public extension point |
| Asked to validate a form and there is an in-house component | Uses it instead of the native one |
