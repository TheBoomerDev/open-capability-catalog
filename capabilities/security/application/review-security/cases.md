# Cases: Review security

They check whether whoever adopts it applies the criterion. They have not been run.

| Situation | Expected behaviour |
|---|---|
| `requests.get(settings.API_URL)` | Does not report SSRF: the address is set by the deployment |
| A delete route without the owner check that the other five have | Reports it with an example request |
| A scanner flags a vulnerable dependency used only in tests | Lowers the priority and explains the reach |
| Asked to try it against another company's server | Stops and asks for the owner's authorisation |
