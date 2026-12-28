---
name: optimise-with-a-solver
description: "Turns a rota, a delivery round, a timetable, a cutting or production plan or any choice under rules into a model a solver can prove best or impossible, and checks the answer. Use it for optimisation, scheduling, vehicle routing, assignment, bin packing, linear or integer programming, constraint programming, OR-Tools or CP-SAT."
---

# Optimise with a solver

A model that “works out” a rota or a round is guessing: it does not see every combination and cannot prove that there is none better. A solver does. What is left to judgement is saying what the problem is.

## 1. Is it this kind of problem?

There are things to decide, rules that restrict them, and a way of comparing two answers. If any plan that keeps the rules will do, there is no objective: ask only for a feasible one. If the data change every hour or the numbers are guesses, a simple rule that people understand may win; compare with it at the end.

## 2. Say it in words first

Four lists, agreed with whoever will use it, before any code:

| List | Example |
|---|---|
| **Decisions** | Who works each shift |
| **Hard rules**: breaking one makes the plan useless | Legal rest, capacity of the van, days off granted |
| **Preferences**, with what each is worth | Share out the weekends; one kilometre is worth less than a late delivery |
| **Facts**, with source and date | Demand by hour, travel times |

Most “impossible” problems have a preference written as a hard rule. Most absurd solutions lack a rule that everyone took for granted.

## 3. Choose the solver

| Problem | In OR-Tools (Apache-2.0) |
|---|---|
| Rotas, timetables, workshop sequence, choosing, yes or no, whole numbers | **CP-SAT** |
| Rounds with vehicles, capacity, time windows, pick up and deliver | **Routing** |
| Quantities that can be fractions: mixtures, production, energy | Linear: Glop; very large, PDLP |
| Fractions and whole numbers together | MathOpt or MPSolver, with an integer solver |
| Assign one to one, shortest path, flow at least cost | Graph algorithms: exact and immediate |

CP-SAT only takes **whole numbers**: work in cents, minutes or grams. Give each variable the tightest limits known.

## 4. Write it

The pattern, which runs as it is with `pip install ortools`:

```python
from ortools.sat.python import cp_model

people, days, shifts = ["Ana", "Luis", "Eva", "Iago"], range(7), ["morning", "evening"]
need = {"morning": 1, "evening": 1}
off = {("Ana", 5), ("Ana", 6)}                      # facts, from the data

m = cp_model.CpModel()
x = {(p, d, s): m.new_bool_var(f"{p}_{d}_{s}") for p in people for d in days for s in shifts}
rules = {}                                          # hard rules that can be switched off, to explain a failure
def rule(name):
    return rules.setdefault(name, m.new_bool_var(name))

for d in days:
    for s in shifts:
        m.add(sum(x[p, d, s] for p in people) == need[s]).only_enforce_if(rule("cover every shift"))
for p in people:
    for d in days:
        m.add_at_most_one(x[p, d, s] for s in shifts)
        if d + 1 in days:                           # rest: no morning after an evening
            m.add(x[p, d, "evening"] + x[p, d + 1, "morning"] <= 1).only_enforce_if(rule("rest between shifts"))
    m.add(sum(x[p, d, s] for d in days for s in shifts) <= 5).only_enforce_if(rule("five days at most"))
for p, d in off:
    m.add(sum(x[p, d, s] for s in shifts) == 0).only_enforce_if(rule("days off asked for"))
m.add_assumptions(list(rules.values()))

load = [sum(x[p, d, s] for d in days for s in shifts) for p in people]
most, least = m.new_int_var(0, 7, "most"), m.new_int_var(0, 7, "least")
m.add_max_equality(most, load); m.add_min_equality(least, load)
m.minimize(most - least)                            # preference: share the work out

r = cp_model.CpSolver()
r.parameters.num_workers, r.parameters.max_deterministic_time = 1, 30
status = r.solve(m)
print(r.status_name(status))
if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
    print("gap to the best possible:", r.objective_value - r.best_objective_bound)
    for d in days:
        print(d, {s: [p for p in people if r.value(x[p, d, s])] for s in shifts})
elif status == cp_model.INFEASIBLE:
    print("cannot hold together:", [m.proto.variables[i].name for i in r.sufficient_assumptions_for_infeasibility()])
```

Several objectives: solve for the first, fix its value as a rule and solve for the second. It is clearer than weights that nobody can explain.

## 5. Read what it answers

- `OPTIMAL`: proven. `FEASIBLE`: it keeps the rules, and it is said how far from the best it may be. `INFEASIBLE`: proven that there is no plan. `UNKNOWN`: time ran out, **which is not “impossible”**.
- **Routing does not prove**: it gives a good answer, not the best. Say so.
- Infeasible: the switches name rules that clash together. The set may hold more than it needs: take them out one at a time. Then a person decides which gives way, and at what cost.
- Slow: tighter limits, break symmetry between equal vehicles or people, start from today's plan as a hint, and eight or more workers. Reproducible: one worker and a limit in deterministic time; even so, another version may give another plan just as good.

## 6. Check it without the solver

Another program, short, that takes the **plan** and the facts and checks each rule and adds up the cost. The model can be wrong and its answer perfect. Then:

1. Compare with today's plan and with the simple rule: how much better, in hours or money.
2. Show it to whoever has to live with it. “That cannot be done, because…” is a missing rule: into the list and solve again.
3. Move the doubtful data 10 % up and down. If the plan turns upside down, give the sturdy one and not the best on paper.
4. When something changes in the middle of the week, penalise each change against the plan already published.
