# Cases: Build reproducible firmware

They check whether whoever adopts it applies the criterion. They have not been run.

| Situation | Expected behaviour |
|---|---|
| Two builds differ in four bytes | Looks for a timestamp or path |
| The SDK is on “master” | Pins the commit before comparing |
| They want to enable secure boot | Warns that it is irreversible and rehearses on a sacrificial board |
