# Summarise test results

Reads JUnit XML or .NET TRX result files and prints the totals, each failure with its message and the slowest tests. Use it after running a test suite instead of reading its output (failed tests, junit, trx, pytest, dotnet test, surefire).

```bash
python3 tool.py FILE_OR_FOLDER [--limit N]
```

For the [sample](sample/), `python3 ../tool.py results` prints:

```text
3 tests in 1 files: 2 passed, 0 failed, 1 skipped, 2.6 s
slowest: cart.slow 2.5 s
```

- **Gives:** totals, failures with their message, slowest tests.
- **Not for:** running the tests or explaining why they fail.
- **Keep in mind:** exit code 1 if something failed, could not be read or is incomplete: a result without an outcome, or a suite that announces more tests or failures than it details, is not counted as a pass.
- It only reads and uses no network. `python3 tool.py --help` lists its options.
