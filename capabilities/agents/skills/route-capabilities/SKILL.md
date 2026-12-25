---
name: route-capabilities
description: "Organises a large set of skills, tools or documents so the orchestrating model finds the right one with few tokens: domains, routes by task, typed relations and measured search. Use it when there are too many skills to list, the wrong ones load or none does (skill routing, tool selection, progressive disclosure, capability map)."
---

# Decide which abilities to load, and when

The model needs three answers: which one, what it requires and what comes after. A list of a thousand descriptions gives none.

## Four levels

| Level | Content | When it is read |
|---|---|---|
| 1. Domains | About twenty lines: name and when | If search does not settle it |
| 2. Domain | Entry points and their neighbours, one line each | After choosing a domain |
| 3. Ability | The method | On using it |
| 4. Resources | Scripts, references | When a step asks |

Each level says enough to decide whether to go down. None repeats the one below.

## Choose

1. Is it needed? A conversation, a fact or a two-minute task need nothing.
2. Search with a program, not by reading descriptions. The model only **names the task** first, the way a specialist would: in this catalogue, that took hits among the first three from 38 % to 97 %. Two to four candidates, one line each.
3. If the first one clearly fits, load it. If two do, prefer the one that covers the whole task, the most specific for the technology actually present and the one whose source is already approved.
4. If none fits, go through the domains. If there is still nothing, work without one and note the gap.
5. Load **one**. The next, when its step arrives.

## Relations worth storing

`gathers` (this one replaces those), `needs` (without it, it does not work), `next` (what usually follows), `instead` (when it is not this one), `effect` and `requires a person`. Each with its origin: declared by an author or deduced. A deduced relation suggests; it does not decide.

## Write routes with other people's words

Descriptions say what an ability does. People say what happens to them: “it fails now and then”, “I can't make payroll”. Collect those phrases, in every language used, and attach them to the entry point.

## Measure

- At least a hundred real requests with the right answer, some with **none** as the answer.
- Half to adjust and half untouched until the end.
- Hit at one, hit in three, silence when due and tokens spent.
- Compare with the simple search. If the new layer does not improve the reserved half, remove it.

Everything derived is regenerated with the same change, and integration fails if it is stale.
