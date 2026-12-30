---
name: merge-duplicate-records
description: "Joins the repeated records of a person, firm or product, or two lists with no common identifier, so that nobody is confused with somebody else and every union can be undone: what counts as the same, how sure to be by the harm of each error, who sees the doubtful ones, which value stays, and whether the data may be crossed. Use it to clean a file of customers, patients, members or suppliers, or to join two systems (deduplication, entity resolution, golden record, master data, record linkage)."
---

# Join repeated records without confusing anybody

Two people in one record is worse than one person in two: somebody receives another's data, another's debt or another's medicine, and nobody notices.

## 1. Before crossing anything

- **What for, and who allows it.** Crossing files of people is processing their data. It needs the purpose they were collected for, or a basis of its own. If the files come from two controllers or served two purposes, that is already one of the signs that ask for an impact assessment (GDPR art. 35); health, minors or a large scale is the second.
- **What each error does.** It decides how sure to be:

| File | Two people in one | One person in two | So |
|---|---|---|---|
| Patients, debts, sanctions, identity | Grave, and hard to undo | Grave | No union that a person has not seen |
| Customers, members, employees | A data breach | A nuisance | Automatic only when sure; the rest, a person |
| A mailing, a count | Little | A biased figure | Automatic, stating the error |

## 2. What to compare

1. A shared identifier first: tax number, contract, confirmed e-mail. **The same number with another name is not the same person until somebody looks**: numbers are mistyped and lent.
2. Look at each column with `profile-table`. What was typed to get past the form (1 January 1900, 000 000 000, “unknown”, the shop's own e-mail) is empty, not a coincidence.
3. Tell apart what belongs to the person (first name, birth) from what they share with those they live or work with (surname, address, telephone, the family's e-mail). Forget this and every household becomes one person.

## 3. Find the pairs

Run `match-records`: it needs both lists of fields and gives three groups, the same, to look at, and the rest. For millions of records, [Splink](https://github.com/moj-analytical-services/splink), the same model on a database. Do not ask a model to read the records and say which are alike: it costs more, it does not repeat itself, and it sees everybody's data.

## 4. Check before believing it

- **The doubtful ones, all, by a person who has something more** than the two records: an order, a document, a call. With the same data a person does no better than the program.
- **A sample of the sure ones, at random.** None wrong in 300 means under 1 % with 95 % confidence; none in 60, under 5 %.
- **Pairs whose answer you already know**, of both kinds: some that are the same, and brothers, twins, and a father and son of one name.
- **What cannot be**: a purchase after a death, two places at once. Each one seen hides others that are not seen.
- **Who is left out.** Compare the joined with the rest: foreign names, surnames changed on marriage, minors, people without a telephone. If a group is joined less, every figure about that group is wrong.

## 5. Join so that it can be undone

- The originals stay. The union is a table, `record → person`, with the chance, the rule or the person who decided, and the date.
- Which value stays is a rule by field, written down: the verified one, then the latest. An address comes whole from one record, never in pieces of two.
- **The strictest preference wins.** If one of the records said no to advertising, or asked to be erased or not to be shared, the union says so.
- “They are not the same” is kept too, or the pair comes back next month.
- What points to the old identifiers (orders, permissions, invoices) follows the union. On a copy first: the same number of orders and the same total before and after.
- Undo one union, whole, before the first large run.

## 6. So that they do not come back

Search before creating a record, check the telephone and the identity number on entry, and run the new ones against the file every so often. Count how many appear and through which door.

## 7. Deliver

Records, pairs taken for the same, pairs seen by a person and what they decided, errors in the sample, who is left out, the rule for each field, and how to undo it.
