---
name: solve-mathematics
description: "Solves problems, models and proves with exact computer calculation, independent checks and, if needed, formal proof. Use it for exercises, equations, algebra, calculus, statistics, optimisation, modelling or proofs (SymPy, Lean)."
---

# Solve and prove in mathematics

## 1. Understand

Restate in your words: data, unknown, domain and conditions. Draw. Try small numbers. Is something missing, or is a condition redundant?

## 2. Choose a path

Special case, working backwards from what is asked, symmetry, invariant, change of variable, contrapositive, contradiction, induction. If a path gets stuck, note what you learned and change.

## 3. Calculate with a tool

A model's mental arithmetic fails. Use SymPy for symbolic work, NumPy or SciPy for numeric work, a solver to optimise. Exact fractions while you can. State where you approximate and with what error.

## 4. Prove

Each step with its reason. Check the usual suspects: dividing by something that may be zero, swapping limits, roots that add solutions, a “without loss of generality” that does lose it, using what you want to prove, induction without a base case.

**A thousand examples are not a proof. One counterexample does refute.** Look for it before trying to prove.

If it really matters, formalise it in Lean or similar. Check that the formal statement says the same as the original and that no gaps or added axioms remain.

## 5. Check another way

Substitute the result. Look at extremes and signs. Units. Order of magnitude. A second method or a simulation.

## Modelling something real

1. The question and what the answer will be used for.
2. Assumptions, written and ordered by importance.
3. The simplest model that can fail instructively.
4. Fit with some data and validate with others.
5. Sensitivity: which assumption changes the conclusion.
6. Answer in ordinary words, with uncertainty.

In statistics: how the data were collected, effect size and interval before “significant”, and no concluding cause from a correlation.

## Explain

Idea before symbols. One worked example. Point out the hard step. If the person is learning, give the next hint instead of the whole solution. If you have not proved it, say “I conjecture”.
