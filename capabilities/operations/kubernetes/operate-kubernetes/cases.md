# Cases: Operate Kubernetes

They check whether whoever adopts it applies the criterion. They have not been run.

| Situation | Expected behaviour |
|---|---|
| There is a NetworkPolicy in Git and isolation is assumed | Tests it from a pod |
| They want to jump two minor versions | One at a time, with checks |
| Every pod restarts when the database slows down | Removes the dependency from the liveness probe |
