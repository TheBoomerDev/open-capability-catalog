# Cases: Design an ontology

They check whether whoever adopts it applies the criterion. They have not been run.

| Situation | Expected behaviour |
|---|---|
| “Director” is modelled as a subclass of “Person” | It is a role with dates, not a kind of person |
| They want OWL to validate that every invoice has a tax number | Uses SHACL; OWL would not detect it |
| Nobody can say which questions it answers | Stops and writes them before modelling |
| Tonight's load brings 12 terms where there were 400 | Deletes nothing: stops and asks whether the source was cut |
| Two agents count last month's lost customers and differ | Looks for the definition and its filter, and corrects the one that counted test accounts |
