---
name: design-modules-and-apis
description: "Designs or improves the boundaries between parts of software so that they do a lot with little to learn and are hard to misuse. Use it to create an API, a module or a schema, or to review an architecture that is hard to change (API design, interface, contract)."
---

# Design modules and APIs

The interface is everything you must know to use something well: signature, order, errors, configuration, cost. A good module hides a lot behind a little.

## Before designing

- Write two or three real calls the way you would like to make them. The contract comes from there.
- Read the project's decisions and vocabulary. Use its words.
- **Deletion test:** if you remove the module, does the complexity spread to its users or disappear? In the second case, it is unnecessary.
- A single implementation rarely justifies a point of substitution. With two, it is real.

## Explore before choosing

Design three truly different options: the minimal one, the most flexible one and the most convenient for the usual case. Compare what they force you to know, what they let you do wrong and what changing them will cost. Choose one and record why.

## The contract

1. **Inputs and outputs** with types that prevent impossible combinations.
2. **Errors:** a single shape across the system, with a stable code and a useful message. No internal details.
3. **Repetition:** what happens if it is called twice. Use an idempotency key when there are effects.
4. **Lists** with pagination from day one.
5. **Validation** where something external comes in; inside, trust the types.
6. **Authorisation** in the operation, not only at the entrance.
7. **Time:** deadlines, cancellation and time zone.

## Evolution

Everything observable will end up being used by someone: the order, the text of an error, the response time. Expose little. Add optional fields and avoid changing the meaning of existing ones. Think now about how it will be retired.

## Improving an existing architecture

Start with what changes most (`git log`), not with what is ugliest. Look for concepts that force you to jump between many files, modules that only forward, parts that know too much about each other and areas that cannot be tested through their interface. Present few proposals with files, problem, benefit and strength of the recommendation. Let the person choose before touching anything.
