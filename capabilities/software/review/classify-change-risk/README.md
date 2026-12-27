# Classify the risk of a change

Says how risky a change is from the files it touches: low, medium, high or critical, with the reason for each one. Use it to decide how much human review a branch or a pull request deserves before merging (risk tier, blast radius, merge gate).

```bash
python3 tool.py --since origin/main [--rule LEVEL:PATTERN]
```

For example, `python3 tool.py src/cart.ts db/migrations/0042_prices.sql docs/guide.md .github/workflows/ci.yml src/author.py assets/blob.xyz` prints:

```text
risk: critical. Production, permissions or the controls themselves. A person approves it before it is applied.
6 files: 1 critical, 2 high, 2 medium, 1 low
  critical: .github/workflows/ci.yml (decides what runs or who may do it)
  high: assets/blob.xyz (a kind of file it does not know)
  high: db/migrations/0042_prices.sql (a change of stored data)
  medium: src/author.py (code)
  medium: src/cart.ts (code)
  low: docs/guide.md (documentation)
note: it changes code and no tests
```

- **Gives:** the highest risk with what it asks for, and each file with its reason.
- **Not for:** finding errors in the change, or approving it. A low risk is not a permission to merge.
- **Keep in mind:** it judges by names, so a dangerous line in a harmless file goes unnoticed. What it does not recognise is high. The files that govern an agent (Claude, Codex, Gemini, Cursor, Copilot, OpenCode, MCP) are all critical. `--rule critical:config/limits/*` adds a rule of your project, which goes before the rest.
- It only reads and uses no network. `python3 tool.py --help` lists its options.

The idea of grading a change to decide its review comes from [Savia](https://github.com/gonzalezpazmonica/savia/blob/8cf541cf0a3ceb37fa66ee3d27f4ca03a8571ecd/scripts/risk-tier.py). The rules here are new and fit any repository.
