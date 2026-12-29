# Cases: Audit tests with mutants

They check whether whoever adopts it applies the criterion. They have not been run.

| Situation | Expected behaviour |
|---|---|
| The permission check is removed and everything stays green | Priority survivor |
| Changing `i++` to `++i` goes unnoticed | Equivalent, justified |
| It fails by timeout | Checks whether the mutant caused a loop before counting it |
| Two hundred modules and one afternoon | Crosses branches with coverage and starts with the worst five |
