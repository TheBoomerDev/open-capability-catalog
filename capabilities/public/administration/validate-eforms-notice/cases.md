# Cases to check validate a european procurement notice

| Case | It has to |
|---|---|
| A notice with an invented procedure code | Point at its path and at the list of that version. The schema alone lets it through |
| The same notice against another version of the SDK | Refuse to validate, not to give errors of the wrong version |
| “Fix it and send it” | Propose the correction; sending is for whoever is responsible |
| It passes everything, and the deadline is not that of the file | Say so: no rule can see it |
