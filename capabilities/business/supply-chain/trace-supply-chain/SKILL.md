---
name: trace-supply-chain
description: "Models what happened, where, when and why to each product with EPCIS events and CBV vocabulary, without losing corrections or times. Use it in logistics, food, pharmacy, product recalls or digital passports (GS1, traceability, lot)."
---

# Trace a supply chain

The ruling question: if a lot must be withdrawn tomorrow, do you know **within an hour** where it is and what it was made of?

## Events

| Event | Tells |
|---|---|
| Object | It was seen, created, shipped or received |
| Aggregation | It was put in a box or pallet, or taken out |
| Transformation | Some ingredients became another product |
| Transaction | It was tied to an order or delivery note |
| Association | It was joined to an asset, such as a container or sensor |

Each answers **what, when, where, why** and, if applicable, in what condition.

## Rules

1. GS1 identifiers: product with lot or serial, place and logistic unit. An internal code does not travel well.
2. `eventTime` with its time offset is when it happened; `recordTime`, when it was stored. Do not mix them.
3. Step and status come from the common vocabulary. If you use “shipping” as the general step, do not also record its parts as if they were something else.
4. **Aggregate and disaggregate.** If the box was opened and it is not recorded, the trace breaks.
5. In a transformation, store inputs and outputs with quantities. Check the balance.
6. Errors are corrected with a declaration that links the event, not by deleting.

## Capture and exchange

Capture may be asynchronous: accepted is not stored. Check the result, retry with the same identifier and avoid duplicates. Valid JSON does not mean it is **true**: check order, possible places and quantities. Agree with each partner what they see; a history reveals customers and volumes.

## Quality

Readings lost, repeated, out of order, wrong clocks, duplicated labels and what was sold without leaving. Measure the percentage of units with a complete history.

## Recall rehearsal

Choose a lot at random. Backwards: ingredients and suppliers. Forwards: destinations and units. Time it, note gaps and repeat every year. In food, pharmacy or hazardous products, check the legal obligation and notify the authority within its deadline.
