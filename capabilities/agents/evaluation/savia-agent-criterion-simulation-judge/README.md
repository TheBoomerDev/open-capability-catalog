# criterion-simulation-judge

Criterion Simulation Layer judge — SPEC-194. Executes 4 meta-questions (frame challenge, historical priors, operator state, alternative reframing) to detect when a task's framing may be wrong. NOT real judgment; explicit heuristic-pause simulation. Output: verdict FRAME_OK|FRAME_DOUBT|FRAME_REJECT + banner_text + confidence. NEVER blocks execution; challenges the frame visibly.

- **Kind:** agent, instructions in Spanish
- **Instructions:** [`.opencode/agents/criterion-simulation-judge.md`](../../../../shared/savia/.opencode/agents/criterion-simulation-judge.md)
- **Evidence:** not evaluated outside Savia
- **Origin:** Savia (MIT). Its text lives in this catalogue

Load it with `python tools/capabilities.py load savia-agent-criterion-simulation-judge`.
