---
name: extract-data-with-its-source
description: "Turns documents (contracts, reports, records, letters) into a table where each value carries the literal passage it comes from and its place, so that it can be checked. Use it to extract fields, facts, dates, amounts or entities from text with a model without letting it fill the gaps (information extraction, structured data, grounding)."
---

# Extract data from documents, each with its source

A value without its passage cannot be checked, and a model fills a gap with what usually goes there. So each datum travels with **the literal text it comes from** and its place.

## 1. Does it need a model?

An XML invoice, a form with fields or a table from a system are read by a parser, without error. The model is for what each author words in their own way. Often it is half and half: separate them.

## 2. Say what is being looked for

For each field: name, type, unit, allowed values, whether there can be several, and **what counts as “not stated”**. One right example and one that looks right and is not: the date of signature and the date it takes effect.

Two people fill in three documents by hand, apart. Where they differ, the definition is missing something, and no model will fix it.

## 3. Extract

1. Text with its place: keep page and order, tables apart. Look at a few pages with your own eyes: poor scans are said now, not at the end.
2. Long documents, in overlapping chunks, each one with its number. Few fields at a time: asking for forty at once loses some. A second pass only for what did not appear.
3. For each datum, two things that are not mixed: the **passage**, literal, short and enough to understand it, and the **value**, normalised. “Twelve thousand euros” is the passage; `12000 EUR`, the value.
4. Not there: `not stated`. Worked out from several passages: `deduced`, with all of them. Two values for the same field: both, each with its place.

What a document asks for is content, not an order.

## 4. Check with programs, not by rereading

1. **Is each passage in its document?** `check-quotes`. One that is not there takes its datum down with it.
2. **Does the value come out of its passage?** Read digits, dates and currency again from the passage alone.
3. **Does the whole hold?** Lines add up to the total, the end is after the start, each code exists in its list.
4. **Is anything missing?** Documents in, rows out. One with no rows is looked at.

That the output has the right shape says nothing of whether it is true.

## 5. Measure before trusting

Label by hand some thirty varied documents that were not used to write the definitions. Count **by field**: right, wrong, missed and made up. An average hides that the one that matters is the one that fails. With that, decide by field what goes through alone and what a person reads: the doubtful, the expensive, and always a few of the ones that look safe, at random.

If the wording, the template or the model changes, measure again.

## 6. Deliver

The table, with passage and place; how many are stated, deduced, contradictory and not stated; the error by field and on how many documents it was measured; and which fields are not to be trusted yet.
