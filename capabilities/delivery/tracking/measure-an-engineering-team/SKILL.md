---
name: measure-an-engineering-team
description: "Chooses and reads the measures of a software team: DORA delivery metrics, flow, a survey and business results, with what each one hides, and never by person. Use it for engineering metrics, DORA, SPACE, lead time, change failure rate, developer experience, productivity, a dashboard for a CTO or whether AI makes a team faster."
---

# Measure an engineering team without harming it

What decision will change with this figure? If there is none, it is not measured.

## 1. For whom

| Who looks | What they need |
|---|---|
| The team | Where the work gets stuck, this week |
| Whoever leads engineering | Which obstacle, common to several teams, to remove |
| The management | What is delivered, how reliable it is and what it costs |

They are three different pages. The first one is not sent upwards.

## 2. A few, from four places

- **Delivery** (DORA), per service and not adding services up: change lead time, deployment frequency and failed deployment recovery time; change fail rate and deployment rework rate. `compute-delivery-metrics` takes them out of a list of deployments.
- **Flow**: how many things are open at once, how old the oldest is, and hours waiting for a review.
- **People**: ten questions a quarter (is it easy to release?, how many times are you interrupted?, can a mistake be told?) and nights woken by an alert.
- **Result**: whether what was delivered is used, incidents that the customer noticed, and cost.

Speed without stability lies, and the other way round. And without asking people, the effort that holds the figures up is not seen.

## 3. What is not done

- **By person.** Neither lines, nor commits, nor pull requests, nor hours. Whoever helps the others comes out worst.
- Comparing teams by points. They are units of their own.
- Tying them to a bonus. From that day on the figure improves, and what it measured does not.

In many countries, moreover, watching the activity of workers obliges to inform or consult them. Groups of five at least.

## 4. Reading them

Against itself, over three months or more. Median and the slow tail (90th percentile), never the mean. With four deployments a month, one failure is 25 %: look at the cases, not at the percentage.

| What is seen | Where to look first |
|---|---|
| Lead time long, and little of it writing | Waiting for reviews, environments, windows for deploying |
| Many deployments and many failures | Size of each change, and what is tested before |
| Slow recovery | Whether it can be undone in one step, and who notices |
| Good figures, tired team | Work that no figure picks up: support, night work, heroes |
| Good figures, customer not pleased | Something is being built well that nobody needed |

## 5. With AI

More code and more pull requests are not more delivered. Look at whether reviews take longer, whether rework and failures grow, and whether what people **say** they save shows in the lead time. Compare teams or periods, not opinions.

## 6. From the figure to a change

The worst wait → a reason that could be refuted → a change for four to six weeks → look again → tell it, also if it did not work. One at a time.

## 7. Starting

Four figures that the deployment pipeline already knows, and a survey. No platform is bought until somebody has used them for a quarter to decide something.
