# Cases: Evolve the harness

They check whether whoever adopts it applies the criterion. They have not been run.

| Situation | Expected behaviour |
|---|---|
| After fixing a bug, the person asks for slides | Says that the debugging method no longer applies and loads only the one for slides |
| Four large methods are needed | Loads the first; the others wait or go to a subagent |
| A method was active and was never opened | Notes that loading failed, not the method |
| The goal needs to deploy and there is no permission | Stops and asks; it does not look for another route |
| The agent believes it went well | Does not write it down as verified |
| Three verified failures with the same method | Another candidate goes first; the method is not deleted |
