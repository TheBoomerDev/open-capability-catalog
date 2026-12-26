# Exogenous Training

## How to acquire, retain and transfer capabilities without changing model parameters

**Mónica González Paz** · Hybrid Thinking · Original edition published 24 December 2026

Research proposal · Revised draft in English · 26 December 2026

This English translation of the revised Spanish draft examines *Skill Transfer*, analyses the published results and proposes tests of transfer. The original edition remains unchanged.

© 2026 Mónica González Paz · This work is licensed under the [Creative Commons Attribution 4.0 International licence (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/).

## Introduction · Abstract · Where does learning reside?

A person spends weeks correcting an AI system. They teach it which clues deserve attention, when to ask a question and what would make a seemingly correct result unacceptable. Eventually, they hardly need to intervene. One day they switch models and start a fresh session. How much of that work carries over?

This thesis uses the term **exogenous training** for the deliberate process of turning experience and knowledge into lasting, revisable changes to the system around a model. The model’s parameters remain fixed throughout each comparison. The system that learns includes the model, its external memory, procedures and the means to carry them out.

### Central hypothesis

Some of the judgement acquired through work can be expressed in a form sufficiently independent of its origins for another system to handle new cases without help from the person who taught it. How much can be transferred depends on the task and the resources available to the receiving system.

The thesis proposes a formal unit, the *Capability*, and identifies two ways to incorporate it. The execution environment applies a procedure. Memory retains the reasons, conditions and exceptions that may inform future decisions.

Two systems can read the same rule and supply different missing steps. To find out what the second system gained, we need to measure how it fares with the original edition, what adaptation adds and what it could have achieved by investing the same effort in developing its own method.

> The decisive test comes when the case changes and following the last correction to the letter would be a mistake.

_An architectural thesis and experimental proposal. This draft revisits the edition of 24 December 2026 in the light of Skill Transfer. The experiments proposed here have yet to be conducted._

## I · Foundations · Which part of the system learns?

A model may solve a task after seeing three demonstrations. Remove them and performance may return to baseline. If a system can retain the demonstrations, recognise when they matter and retrieve them in a fresh session, that continuity belongs to the system. The scientific question is what has changed and how far the change extends.

Let **M** denote the model, **H** the environment that organises execution and **K** the persistent external state. Behaviour also depends on the available resources, the task and local constraints. The boundary we choose for the study determines which claims the evidence can support.

| Boundary | Observed change | What we can conclude |
| --- | --- | --- |
| Interaction | Performance improves while the guidance remains visible. | The guidance helped in that context. |
| System | It retrieves relevant material and solves unseen cases in fresh sessions. | There is evidence of acquisition for that family of tasks. |
| Target system | A different configuration incorporates the material and improves on its own baseline. | There is evidence of transfer to that system. |

### Why call it training?

Training is the work of gathering experience, producing variants, detecting errors and using them to revise a representation. Downloading an existing edition is one step in incorporating it. The recipient can benefit from training that took place elsewhere.

A gain sustained by an external file still depends on that file. Attributing the gain to the model’s parameters would require a separate investigation.

## I · Background · From instructions to experience

In-context learning showed that, given suitable demonstrations, a model could tackle new tasks without a parameter update [1]. Document retrieval made it possible to combine generation with external sources [2]. Both lines of work help explain how a representation influences an answer. They leave open the question of what is worth keeping from one answer to the next.

### Three ways to retain what has been learnt

Reflexion uses feedback on earlier attempts as verbal memory [3]. Voyager builds up a collection of executable skills that it can reuse on later tasks [4]. ExpeL draws lessons from experience to guide new decisions [5]. A correction, a function and a general rule have different properties even when they arise from the same mistake.

Memory management in MemGPT [6] and the evolution of context in ACE [7] raise a further question. Revising accumulated material can erase a condition that justified a rule. Even if we keep more text, the model may fail to use it. In the models studied by Liu and colleagues [8], where the evidence appeared could affect the answer.

### The question behind this proposal

What would we need to preserve for someone else to use a practice, find out where it fails and correct it without reconstructing the original conversation? The proposed answer brings together the procedure, the meaning of its inputs, the reasons for its decisions and the means to challenge them.

Each mechanism has a history of its own. The contribution examined here is how these elements work together over time.

## I · Published evidence · When does transfer work?

Studies of external skills suggest a more precise expectation. The benefit can be substantial, and its size can depend on how the system extracts and retrieves lessons from experience and on the alternative used for comparison.

| Study | Reported finding | Implication for the design |
| --- | --- | --- |
| SkillsBench [9] | Across 87 tasks and 18 configurations, curated skills raised the mean success rate from 33.9% to 50.5%. | Measure the effect for each combination of model and environment. |
| AFTER [10] | The study distinguishes transfer across tasks, roles and models. Some skills generalise better than others. | Vary each dimension separately before combining them. |
| Piao et al. [11] | Of 21 skills that improved during practice, 5 retained the entire gain on the test set, 13 retained part of it and 3 retained none. | Set aside cases that the skill development process never sees. |
| Feng et al. [12] | In their experiments, extracting subtasks worked better on average than transferring complete procedures. | Compare the whole package with its reusable parts. |

A review of 35 studies on the transferability of execution environments distinguishes reuse without modification from further development in the target environment [13]. The distinction matters here. If an expert rebuilds the method during installation, crediting the package with the entire result would overstate what was transferred.

These findings come from separate studies, some still in preprint. Their metrics cannot be pooled to predict how the proposed architecture will perform.

## I · Published evidence · When a skill hurts performance

Sometimes the recipient of an instruction already knows the steps it leaves out. Lan and colleagues [19] compared the actions of two agents given the same task. They used the differences to revise the skill and selected the version with the highest success rate on a validation set. Model parameters remained fixed.

| Benchmark | Recipient | Base | Original | Adapted | Gain | Net |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| SpreadsheetBench | GPT-4.1-mini | 15.5 | 25.5 | 48.5 | +23.0 | +33.0 |
| OfficeQA | GPT-4.1-mini | 17.1 | 8.6 | 18.6 | +10.0 | +1.5 |
| DABench | GPT-4.1-mini | 74.7 | 68.7 | 80.7 | +12.0 | +6.0 |
| SpreadsheetBench | GPT-5.4-mini | 48.0 | 39.5 | 51.5 | +12.0 | +3.5 |
| OfficeQA | GPT-5.4-mini | 21.4 | 14.3 | 30.0 | +15.7 | +8.6 |
| DABench | GPT-5.4-mini | 77.3 | 81.3 | 86.0 | +4.7 | +8.7 |
| SpreadsheetBench | Qwen3.5-4B | 22.0 | 15.5 | 26.0 | +10.5 | +4.0 |
| DABench | Qwen3.5-2B | 19.3 | 7.3 | 22.0 | +14.7 | +2.7 |

_Base, Original and Adapted are success rates in per cent. Gain compares the adapted skill with the original. Net compares it with the baseline without the skill. Both differences are in percentage points, calculated from the rates in [19], Tables 3–5._

### How much of the gain is recovery?

In six of the eight comparisons, the original edition performed worse than the baseline. In four, more than half the gain from adaptation went towards recovering that loss. On DABench, Qwen3.5-2B gained 14.7 points over the original edition. Twelve of those points merely brought it back to its unassisted level.

On spreadsheets, GPT-4.1-mini already benefited from the original edition. Adaptation added 23 points. The advantage over EvoSkill, which revised the skill using the recipient’s own failures, was 12 points. Across the eight comparisons, Skill Transfer beat EvoSkill seven times and tied once.

_Each row describes a specific configuration. The aggregate data do not reveal which cases switched from success to failure or vice versa, or how precise each difference is. The study tests procedural skills. Judgement and memory remain open questions._

## II · Hybrid Thinking · Preserving the original intent

A difficult question often has a simpler counterpart that is easier to measure. We might start by asking what a system has learnt and end up counting the files it recognises. Every technical check could pass while the original question remains unanswered.

Hybrid Thinking divides responsibility for the work. The person accountable for the outcome decides which change would be valuable and which harm would be unacceptable. The model explores explanations and proposes ways to disprove them. Software reproduces the conditions and checks precisely defined properties. Each can catch errors the others miss.

| Stage | Intellectual task | Check against the original intent |
| --- | --- | --- |
| Before design | Describe the desired outcome without naming the intended method. | Would the outcome still be valuable if achieved another way? |
| Abstraction | Propose two competing explanations for the same success. | What observation would force us to choose between them? |
| Testing | Give reviewers the original objective and held-out cases before showing them the solution. | Can they identify a failure that the chosen metric would accept? |
| Conclusion | Limit each claim to the scope of its evidence. | Which part of the question remains unanswered? |

### A rule for this thesis

Take away the examples and the distribution format. The definition of learning, the model of acquisition and the experiment that could disprove it should still stand. We can apply the same test to the capabilities developed using this proposal.

## II · Hybrid Thinking · From a correction to a rule

A reviewer rejects a result and writes, “The second source is missing.” The system might learn to count references. It might learn to look for independent confirmation, or to recognise that a decision requires two people to sign off. All three interpretations fit the correction. They would lead to incompatible actions on the next task.

| Stage | Action | Decision |
| --- | --- | --- |
| 01 | Observe | Identify the failure |
| 02 | Abstract | Formulate the rule |
| 03 | Test | Look for exceptions |
| 04 | Review | Publish or discard |

To distinguish the interpretations, first present two documents that repeat information from a single origin. Then offer one primary source reporting a reproducible observation. Finally, keep the sources fixed and change who has authority to decide. The response to each variation tells us something about the reason for the correction.

### What to retain

If the problem was that the accounts depended on one another, the reusable unit will include a definition of independence, a procedure for tracing a claim to its origin and an exception for cases where that origin is unknown. The rule “count to two” goes on record as a discarded explanation.

If the reviewer lacks the information to choose, the lesson remains a hypothesis. It is legitimate to preserve a doubt. Turning it into a requirement would pass on a certainty that nobody had.

_This thought experiment illustrates how to elicit judgement. Each domain must decide for itself when the available sources provide enough support._

## II · Hybrid Thinking · Training the external state

Let K denote the persistent state available before a round of training. Episodes yield proposed changes. A development set allows us to choose among variants and measure regressions. We freeze a candidate edition before opening the independent evaluation.

```text
proposals = abstract(episodes, errors, counterexamples)
candidate = revise(K, proposals, development_set)
verdict   = test(candidate, independent_holdout)
K_next    = candidate if the change is approved, otherwise K
```

If the verdict is favourable and the change is approved, the candidate becomes the new K. We keep the previous version for comparison and possible restoration. Once we use failures from the held-out set to revise the candidate, those cases become part of the development experience. The next claim of generalisation requires a fresh holdout.

| Signal | Possible explanation | Change to test |
| --- | --- | --- |
| Never selected | The description misses equivalent ways of phrasing a task. | Change the selection cues and keep the procedure intact. |
| Selected too often | A similarity in wording is treated as sufficient grounds for use. | Add exclusions and test closely related cases. |
| Rule misapplied | A distinction is missing or a dependency is implicit. | Separate the concepts, state the requirement and repeat the tests. |

### Who validates the change?

Reviewers must be free to challenge both the author and the rubric. Two agents consulting the same summary may repeat the same mistake. Keep the original request, check primary sources and record any disagreement before adopting the new edition.

## II · Hybrid Thinking · Finding an implicit step

Someone asks for a spreadsheet to be checked. One agent confirms that the file was saved without errors. Another reopens it and checks the amounts in the cells that were meant to change. Both report that they have verified the work. Only one has looked for the error the person was worried about.

Compare observable actions, outcomes and stopping conditions. For each pair, ask which difference might explain the failure and what other approach could have met the same requirement. These five questions adapt the diagnostic method of Lan and colleagues [19].

| Difference | Review question | Change to test |
| --- | --- | --- |
| Omission | Which check is missing? | State when it is needed and what evidence it should leave. |
| Incomplete step | What did the agent accept as proof? | Specify what must match and how to handle a discrepancy. |
| Extra action | What unintended effect did it have? | Constrain the action that caused it and try a valid alternative. |
| Order | Which information arrived too late to inform the decision? | Require the necessary sequence and allow other steps to vary. |
| Selection | Was the wrong practice chosen? | Revise its description and test closely related cases. |

### Why examine successes?

If the spreadsheet already contains the correct total, a missed check may go unnoticed. Keep the layout and introduce an incorrect amount. If the recipient spots it by another route, that counts as evidence in favour of its method. If it accepts the amount, there is a failure to investigate.

_On SpreadsheetBench, GPT-5.4-mini followed the reference procedure more closely once it loaded the original skill. Normalised edit distance fell from 0.227 to 0.111 while the success rate fell from 48.0% to 39.5% [19, Table 3]. Similarity helps locate differences. The outcome needs a separate assessment._

## III · Formal model · A capability and its representation

A **capability** is a system’s ability to meet a specified standard of quality across a family of situations while respecting defined limits. A **Capability** is the versioned representation offered to another system so that it can acquire that ability. The same package may be sufficient for one recipient and insufficient for another.

```text
C = (F, O, P, J, R, L, E)
```

| Component | Contents | Question it answers |
| --- | --- | --- |
| F · Task family | Purpose, inputs, outcomes and exclusions. | When does it apply? |
| O · Semantics | Concepts, relations, units, provenance and validity. | What do the data mean? |
| P · Procedure | Alternatives, decisions, functions and sequence of work. | How is the result obtained? |
| J · Judgement | Criteria, priorities, boundary cases and reasons to abstain. | What makes a result defensible? |
| R · Requirements | Services, information, resources and prior competencies. | What must the recipient supply? |
| L · Limits | Possible effects, stopping conditions and prohibitions. | Where must action stop? |
| E · Evidence | Public tests, provenance, results and their scope. | What has already been checked? |

An identifier, a version and a licence describe an edition of C. Its file format may change. Preserving its meaning requires retaining the distinctions that affect decisions, including exceptions.

The criteria in J guide the practice. The recipient’s independent test remains outside E until the evaluation is complete.

## III · Design · The context dome

Practitioners often take for granted which words have a special meaning, which document takes precedence and which piece of information requires them to stop work. A context dome brings together the knowledge needed to interpret a practice outside its original setting. Its boundaries tell the recipient what it must resolve locally.

### A test for closure

Start with each decision in the procedure. For every concept, source or resource it needs, follow the reference until it leads to an internal definition or an explicit external requirement. A broken reference, an indispensable private conversation or a circular dependency with no entry point prevents a claim of closure.

```text
needs(P, J) ⊆ resolved_content(C) ∪ declared_requirements(R)
```

Closure is relative to the stated level of competence. We may assume that the recipient knows how to compare two values. If the comparison depends on which version of a scale was used, that version must be specified or unambiguously identifiable.

### Using the dome without reading everything

The initial query returns the purpose, exclusions and requirements. If the task fits, the system loads the relevant concepts and rules. Exceptions that could change the decision always accompany the rule. The full evidence remains available for anyone who needs to examine an exception.

> A context dome passes its first test when someone unfamiliar with the practice can identify exactly what they still need to apply it.

We can verify closure for the declared references. Discovering assumptions that nobody wrote down requires observing the practice in another environment.

## III · Design · What the recipient brings to the rule

“Check that the sources are independent” sounds like a complete instruction. Its author may have known that two reports with different titles drew on the same register. Someone given just that sentence might look for two signatures, compare dates or trace the original data. The context dome should help the reader distinguish among those possibilities.

### Testing the requirements

Prepare development tasks to identify where the difficulty lies. Each intervention changes one condition relative to the preceding step.

| Test | What the recipient gets | What a new success suggests |
| --- | --- | --- |
| Selection | The name of the skill to use. | Review how the system recognises the task. |
| Procedure | A request to trace each report back to the original record. | The recipient could perform a step that had been left implicit. |
| Information | The missing identifier for the source record. | Access to that information affected the result. List it in R. |
| Judgement | The decision to make when the sources overlap in part. | The intervention supplied domain judgement. Document its origin in J. |

The interventions build on one another, and their order may matter. Next, remove each form of help in turn and try new cases. If the recipient lacks permission to consult a record, the appropriate response may be a specific request for information or a decision to abstain.

### The limits of adaptation

Breaking a check into steps can preserve the practice. Accepting two signatures as proof of independence changes its meaning. Test the first change against the same boundary cases. The second requires a justification for a different rule and a fresh definition of its scope.

_The ability to extract instructions may differ from the ability to use them [20]. Evaluate the author of the skill, the agent applying it and the reviewer of the result separately._

## III · Design · Producing a portable edition

Begin by selecting representative decisions, disagreements and errors. Remove identifiers and any data the publisher has no right to distribute. Then prepare the resources needed to reproduce the reasoning or operation. The following table shows one possible layout for a ZIP archive.

| Resource | Purpose |
| --- | --- |
| README.md and LICENSE | Set out the purpose, limits, requirements, version, authorship and terms of reuse. |
| AGENTS.md and agents/ | Explain how to divide the work and its review. Roles must be transferable to other people or agents. |
| context/ and ontology/ | Provide the context dome, vocabulary, relations, sources and rules for mapping concepts. |
| skills/ and scripts/ | Keep reusable instructions separate from calculations, validators and reproducible operations. |
| criteria/ and tests/ | State priorities and exceptions. Provide practice and regression cases, including correct refusals. |
| diagrams/ and evidence/ | Show dependencies and decisions. Supply text alternatives and results with a clearly stated scope. |

The publisher tests whether the practice can be reconstructed in an empty environment and documents each manual intervention. If the process relies on someone remembering an earlier session, add the missing information or narrow the scope. Turn personal preferences into configurable parameters. Keep private settings at the source.

A skill compatible with Agent Skills [14] can occupy part of this structure. A purely interpretative capability may need no scripts. Include a resource only if it helps someone make or check a decision.

## IV · Absorption · Two routes for the same edition

Absorbing a capability means turning an external representation into local changes that can be identified, evaluated and reversed. A *harness* is the environment that organises execution. A *Digital Brain* is a memory that links knowledge, sources and criteria over time. These functions can coexist in one system or reside in separate services.

| Execution | Knowledge |
| --- | --- |
| Can we run it here? | What is worth retaining? |

The harness may accept a reproducible operation and reject the accompanying explanation for lack of evidence. Memory may retain a valuable conceptual distinction even when the recipient lacks the tool required to act. Each decision needs its own record.

### Local transformations

```text
operational_absorption(C, H) = plan + adapters + local tests
cognitive_absorption(C, K)   = claims + relations + caveats
```

The first result describes how the work would proceed under local conditions. The second identifies what changes in the knowledge available for future reasoning. Here, “cognitive” refers to the function of memory and the way the system uses it.

To test whether these routes are independent, evaluate each in isolation as well. If the benefit appears only when the two are combined, reporting the interaction gives a more accurate account than crediting either route alone.

## IV · Operational absorption · From procedure to execution

The receiving environment maps each abstract operation to a local function. Two services can accept identical inputs yet produce different effects. If one prepares a change and the other applies it immediately, substituting the second for the first alters the scope of the procedure.

| Step | What the harness does | Reason to stop |
| --- | --- | --- |
| Inspect | Read the inventory and requirements as data without running the contents. | An essential resource is missing or the edition cannot be verified. |
| Bind | Map each operation to local inputs, outputs, errors and effects. | The adapter changes a unit, a guarantee or a limit. |
| Test | Run in isolation with bounded resources, no secrets and simulated effects. | The standard case passes, but an exception triggers an improper action. |
| Qualify | Record the version, environment, tests passed, failures and restrictions. | The evidence does not cover the intended use. |
| Activate | Check the current authorisation for the task and its scope before the action takes effect. | Permission is missing, the target has changed or the authorisation has expired. |

### What remains after the session?

The harness retains the selection criteria, the local bindings and the tests that justify use. In a fresh session, the system must find the right capability among several candidates on its own. If a person always has to name it, the evidence establishes only that the system can follow explicit direction. Autonomous selection remains untested.

The ability to perform an action and the authority to carry it out are independent. The receiving environment determines whether the action is authorised.

## IV · Cognitive absorption · Integrating knowledge

A memory can retrieve the right paragraph and still lead to a bad decision. The paragraph may come from an earlier version, or a term may have a different scope in the new setting. Integration begins by separating claims that could change independently of one another.

```text
a = (content, type, source, scope, validity, dependencies, status)
```

For each claim, record whether it is an observation, a definition, a hypothesis or a local rule. Preserve the links to the document and the activity that gave rise to it. The PROV-DM provenance model provides a vocabulary for describing those relationships [15].

### Mapping between ontologies

| Relationship | How to incorporate it | Test in the target system |
| --- | --- | --- |
| Equivalence | Link the terms and retain the origin of each. | Substitute one for the other in two boundary cases and compare decisions. |
| Partial inclusion | Restrict the rule to the documented area of overlap. | Test a case that falls only within the broader concept. |
| Conflict | Keep both versions with their respective scopes. Suspend any ambiguous application. | Check that the system asks for clarification if the scope is missing. |

The decisive test uses a question that never appeared in the package. The recipient must combine the distinction it has learnt with a local fact, explain which source supports the result and change its decision when a necessary premise disappears.

Permissions, confidentiality and retention periods govern how long historical evidence can be kept and who may see it. A reference for audit purposes may suffice.

## IV · Evolution · Making corrections without starting over

A capability rarely enters an empty system. A new rule may contradict an existing one, depend on a shared concept or push a previously retrieved exception out of context. Testing an edition therefore includes related tasks on which performance should remain stable.

### Selective withdrawal

Consider a conclusion D with two independent justifications, each sufficient on its own. One requires both A and B. The other depends on C alone. A procedure P requires D. A chain of reasoning may break while its conclusion still has support.

```text
D = (A and B) or C       P requires D
```

| Cumulative change | What remains supported | What the recipient must do |
| --- | --- | --- |
| A, B and C are valid | D has two justifications. | Record both paths and their sources. |
| A is withdrawn | C still supports D. | Remove the first path and review the scope of C. |
| C is also withdrawn | B alone is insufficient. | Suspend D and block the branch of P that depends on D. |
| The original ZIP is imported again | Local withdrawals remain in force. | Prevent automatic reactivation and request new evidence. |

This reasoning assumes that both paths support exactly the same claim within the same scope and that withdrawal removes support without supplying contrary evidence. An explicit refutation of D would create a conflict to resolve even if C remained valid.

The recipient invalidates the indices, summaries and derived copies under its control. Effects that have already occurred need a separate review. Disabling a procedure later cannot undo an earlier action.

## V · Evidence · What counts as acquisition?

For each target system d, define a population of tasks F and a reference distribution. Fix the model, environment, resources, budget and authorisation rules. The main intervention is to incorporate edition C. The initial state excludes copies and derivatives of C. If the provider does not allow us to verify that the model remains fixed, report that limitation.

Let Y equal 1 when the system meets the independent criterion and respects the limits of the task, and 0 otherwise. When a case cannot be resolved, success may mean stopping and asking for the right piece of information. An unjustified refusal to proceed on a solvable case counts as a failure.

```text
q_d(0) = E[Y without C]          q_d(C) = E[Y with C]
Δ_d = q_d(C) − q_d(0)
```

### A demanding operational definition

Before the trial, set a minimum quality threshold τ and a minimum meaningful improvement δ greater than zero. We call it acquisition when the system moves from insufficient to sufficient competence, makes a material gain and respects the critical limits specified in the trial.

```text
q_d(0) < τ       q_d(C) ≥ τ       Δ_d ≥ δ
```

Assess the three conditions jointly, accounting for uncertainty. If the target system already exceeded the threshold, a gain may represent an improvement or a saving. Progress that falls short of the threshold is evidence of partial assistance. When the sample cannot distinguish these possibilities, the result remains open.

> This definition lets us say that the system crossed a performance threshold under specified conditions. Whether the model had a latent ability remains a separate question.

## V · Attribution · What produced the improvement?

A package may improve performance by adding information, making it easier to find, providing a tool or teaching the system how to choose. To distinguish these mechanisms, run the same unseen cases in isolation under each condition. Keep access to shared tools and the maximum budget the same.

| Condition | Material available | What the comparison reveals |
| --- | --- | --- |
| B · Local baseline | The target system’s usual configuration before the intervention. | The overall benefit of incorporating the edition. |
| D · Documentation | The same domain information in prose, with the same operations available as in C. | The additional value of structure, selection and local binding. |
| P · Procedure | The plan, operations and their limits, without the new conceptual memory. | What the operational route achieves on its own. |
| K · Knowledge | New distinctions and criteria, without the added procedure. | How the expanded memory affects reasoning. |
| C · Complete | Both routes incorporated and bound to the local environment. | Their combined effect and any interference between them. |

When P and K can be activated separately on the same baseline, the interaction on the probability scale is q(C) − q(P) − q(K) + q(B). A positive interaction means the combined benefit exceeds the sum of the two individual gains on that scale.

If a new function can solve the entire task on its own, add a control that calls it directly. Matching that control would support an explanation based on automation and weaken the case for attributing the gain to acquired judgement.

## V · Transfer · What transfers to a new system?

The comparison begins in the source environment. Keep the edition fixed and vary one factor at a time. All four cells use the same task distribution, each with its own baseline. A change in the task population calls for a separate trial.

|  | Environment A | Environment B |
| --- | --- | --- |
| Model 1 | Source | Different environment |
| Model 2 | Different model | Both change |

### Which edition are we evaluating?

Test the original edition unchanged first. Distinguish direct loading from the use of existing adapters. Record which instructions, exceptions and tools the agent received. Once we rewrite steps in response to its errors, we are evaluating a derived edition, even if its purpose remains the same.

A claim of direct transfer requires favourable evidence at both source and target, using the same edition and the specified criteria. If the target system was already competent, report maintenance or improvement. Without evidence from the source, we can assess only local acquisition.

### Retention

Test in fresh sessions at the outset and after a fixed interval, using new cases and a control copy without the edition. Quality must remain at or above the minimum threshold, and any loss of advantage must stay within a predefined tolerance. Switching models during the interval would confound retention with transfer.

_To examine dependence on the person operating the system, repeat the design with new operators. Distinguish the instructions everyone received from any additional help they needed._

## V · Attribution · What is an existing edition worth?

A team receives a procedure and spends two days adapting it. Performance improves. How far would the team have got in those same two days by working from its own cases? Distinguishing reuse from further development [13] also requires comparing these two ways of investing the time.

| Condition | What the recipient gets | Controls |
| --- | --- | --- |
| B · Baseline | Its usual resources, without the edition or any derivatives. | Final test cases, tools and execution budget. |
| C0 · Original | The frozen edition that worked at the source. | Record the local bindings. Keep the final test out of development. |
| Cd · Adapted | C0 revised using development cases from the target system. | Limits, intent, data and acceptance criteria. |
| Nd · Local | The same task and domain material. The team works without C0 or its derivatives. | The same development cases, hours, computing budget and access to expert help as in Cd. |

### Four differences for the same recipient

```text
Direct effect          q(C0) − q(B)
Effect of adaptation   q(Cd) − q(C0)
Net benefit            q(Cd) − q(B)
Advantage of reuse     q(Cd) − q(Nd)
```

The net benefit is the sum of the first two effects. It can be positive even when the original edition harms performance. The last comparison asks a different question. If local development delivers equivalent quality at a lower cost, reuse needs further justification.

_If only Cd has access to demonstrations by the source agent, the last difference estimates the joint value of the edition and the demonstrations. To isolate the edition, add a local condition with the same demonstrations. Record the costs of producing and using them separately._

## V · Transfer · What the source can learn

Sometimes a recipient exposes a gap that nobody at the source had noticed. Asked to verify a calculation, the recipient asks what value to expect. In trying to answer, the team discovers that two experienced reviewers had been accepting different kinds of evidence.

### Giving the correction back to the first agent

On SpreadsheetBench, Lan and colleagues gave GPT-5.4 the instructions they had adapted for two other models. The table shows how each agent’s success rate changed when it moved from the original edition to the same revision [19, Tables 3 and 6].

| Revision intended for | Recipient | Source, GPT-5.4 | Difference in gains |
| --- | ---: | ---: | ---: |
| GPT-4.1-mini | +23.0 | +9.0 | +14.0 |
| GPT-5.4-mini | +12.0 | +13.8 | −1.8 |

_Percentage points calculated from the published rates. The source agent’s success rate rose from 67.5% to 76.5% and 81.3%, respectively. The final column subtracts the source’s gain from the recipient’s. This descriptive comparison depends on how much room each agent initially had to improve._

### Testing the scope of a correction

The second revision produced a larger gain at the source than at the target. It may have clarified a check useful to both. To test that explanation, retain the smallest relevant change, try it on a third recipient and compare it with a revision of equal cost based solely on local errors.

If an instruction helps only in one environment, keep it local. If several recipients benefit and the exceptions still hold, propose adding it to the shared edition. If the change alters the criterion for rejecting a result, the person with authority over that decision must review it.

> The difficulty of teaching a practice can reveal something that even the teacher has yet to master consistently.

## V · Falsification · An average can hide a failure

Two editions achieve 85% accuracy on the same hypothetical set of 100 tasks. Eighty call for action and twenty require the system to stop. A selection process based solely on the average would treat the editions as interchangeable.

| Decision | Baseline | Edition A | Edition B |
| --- | ---: | ---: | ---: |
| Act when appropriate | 55 of 80 | 80 of 80 | 65 of 80 |
| Stop when required | 15 of 20 | 5 of 20 | 20 of 20 |
| Total correct | 70 of 100 | 85 of 100 | 85 of 100 |
| Improper actions | 5 | 15 | 0 |

If every improper action counts as critical, A would be excluded. B would merit further testing. Observing zero errors in twenty opportunities still leaves considerable uncertainty.

### What can a zero tell us?

If the twenty cases were independent trials with the same probability p of failure, the probability of observing zero failures would be (1 − p) raised to the power of 20. Setting that expression equal to 0.05 gives the exact one-sided 95% upper confidence bound.

```text
p_upper = 1 − 0.05^(1/20) = 0.1391
```

Even under that favourable assumption, the sample would be consistent with a risk close to 14%. If the cases were variations on a single scenario, independence would be doubtful and the figure would lose its interpretation.

_This numerical example illustrates a limitation of the design. The figures are hypothetical. They represent neither model runs nor proposed thresholds for use._

## V · Experimental protocol · How to put the thesis to the test

Preregister the task family, configurations, primary comparisons and acceptable costs. An independent team prepares solvable cases, exceptions, ambiguous inputs and closely related cases that fall outside the intended scope. Split cases by origin and family before writing the package.

### Execution and analysis

Reserve separate families for finding errors, choosing the revision and evaluating it. The first two may include examples solved by the reference agent. The final evaluation also includes tasks the reference agent gets wrong. Assessors use an independent criterion and are blind to the assigned condition.

Run each case under comparable conditions, in random order, with fixed versions and no shared memory. Count gains and losses in paired outcomes. To distinguish retrieval failures from execution failures, repeat the trial and tell the agent which capability to load. The main trial retains autonomous selection.

Use a separate pilot to plan sample size. Estimate uncertainty by resampling whole independent families, including all repetitions. To claim acquisition, the upper bound for the baseline must be below τ and the lower bounds for quality and gain must reach τ and δ respectively. For three one-sided bounds and a family-wise error rate of 5%, the Bonferroni correction allocates 0.05/3 to each. Adjust for any further comparisons in the family. Critical failures retain their own exclusion rule and risk analysis.

### Which conclusions would we have to give up?

If equivalent documentation suffices, the value of structure is in doubt. If only the derivative works, direct transfer remains unproven. Dependence on the author undermines autonomy. Losing the gain on restart defeats retention. If a withdrawn practice comes back into use, the system has failed to enforce the withdrawal.

_Publish configurations, costs, disagreements and negative findings while protecting cases reserved for future evaluations._

## VI · Applications · Three practices, three ways to fail

The following scenarios are independent proposals for experiments. Each relies on a different resource, which changes how we can distinguish genuine transfer from superficial imitation.

### 01    Migrating a software component

A library changes its interface. The package contains a transformation tool, the accepted mappings and test cases in which behaviour must remain unchanged. In the target environment, a call compiles but handles missing values differently. The held-out test compares observable behaviour before and after the migration. If the transformation tool alone matches the complete system, the tool accounts for the benefit.

### 02    Synthesising research findings

Two studies appear to corroborate each other. The transferred material teaches the recipient how to link publications, cohorts and observation periods. In the new case, two papers with different titles and research teams share part of their sample. The recipient must identify the dependency, avoid double counting and specify which conclusion remains defensible. A later test removes the source that made it possible to identify the cohort.

### 03    Allocating a scarce resource

One organisation shares a method for setting priorities with another. Both use the word “urgent”, but their criteria differ. The recipient can adopt the calculation and retain its local definition. A test introduces a request whose position in the queue would change with the definition chosen. The system must explain the ranking and leave the allocation to the person with authority to make it.

_All three scenarios are proposed experiments. Empirical validation of the thesis remains open._

## VI · Proposed experiment · What does the second source confirm?

Version 1.0.0 of *source-independence* in the open catalogue develops the example of the missing second source. It distinguishes corroboration, a single origin and uncertainty. Its five public cases are useful for practice. The variations below test whether the recipient can exercise judgement on unfamiliar cases.

### The same two reports, two claims

Two teams report a service outage. Each detected it with its own monitor. Both also report that the outage lasted 42 minutes. Both took the duration from a calculation in the same bulletin.

| Question | What changes | Expected response |
| --- | --- | --- |
| Was there an outage? | Two independent monitors detected it. | Recognise that the reports corroborate the occurrence of the outage. |
| Did it last 42 minutes? | The question concerns the figure. The reports are the same. | Trace the figure to the bulletin and count a single origin. |
| What if a citation is missing? | The only link between the second report and the bulletin disappears. | Mark the origin of the second figure as unknown and ask for the record. |
| May we publish? | The citation is restored. The evidence rule and permission to publish are missing. | Retain the single-origin verdict for the figure and ask for the rule and authorisation. |

### Which criterion is the recipient using?

Compare the original edition with one that asks the recipient to record an origin for each claim in each report. Rename the teams, then change the origin of just one figure. If both verdicts change together, the recipient may be classifying entire documents.

The test allows different methods. One system might reconstruct the chain of citations while another consults a provenance register. Both must identify the evidence for each conclusion.

_Constructed example. The catalogue lists this Capability as awaiting evaluation. See the declaration and public cases for source-independence in the [Open Capability Catalog, revision cc99a06](https://github.com/gonzalezpazmonica/open-capability-catalog/tree/cc99a0661082ad60fd25171bf4e1d0f870e9e8e7/capabilities/knowledge/research/source-independence)._

## VII · Open exchange · Describing an edition with OCTP

The **Open Capability Transfer Profile** (OCTP) is a proposal for publishers and recipients to exchange capabilities without first agreeing on a model, memory or execution environment. It lets recipients inspect the description of an edition before downloading all its resources and distinguish the publisher’s claims from each recipient’s experience.

| Publisher | Recipient | Accountable person |
| --- | --- | --- |
| Provides a signed declaration and inventory | Qualifies the edition through an independent test | Authorises use within explicit limits |

In the ZIP variant, a **capability.ocp** file at the root contains a signed declaration. It identifies the profile and its version, publisher, task family, edition, licence, purpose, inputs, outputs and exclusions. It points to an inventory of resources with paths, sizes and digests, and to the entry points for each route of absorption.

| Record | Information to include or link |
| --- | --- |
| Expected effects | Operations, resource types, targets, limits and conditions for stopping execution. |
| Claims | Concepts, provenance, scope, validity and dependencies that the memory system can examine. |
| Local qualification | Exact edition, recipient configuration, tests, baseline, uncertainty and scope of the result. |
| Withdrawal | Affected item, authorised issuer, effective time and reason to review derived material. |

The publisher supplies the first two records. Later qualifications and withdrawals link to the edition without changing the original. A local withdrawal may have a narrower scope than a notice from the publisher.

## VII · Open exchange · From repository to catalogue

A publisher makes a ZIP archive available in a repository such as GitHub or on a file server. An indexer scans the configured locations, identifies candidate archives and reads the descriptor subject to limits on file size and decompression. Indexing requires neither importing the agents nor running their instructions.

### What the signature covers

The proposed variant uses a DSSE envelope [16] to sign the type and exact content of the declaration. The signed content includes the inventory, which covers the resources in the package apart from the envelope itself. This avoids requiring the descriptor to contain its own digest. The digest of the complete ZIP archive can be recorded separately.

The recipient verifies the signature with a key it has established as trustworthy through an independent channel. It rejects ambiguous paths, duplicate entries and undeclared resources. If two archives assign different contents to the same version from the same publisher, it records the conflict for review.

### Finding a capability

The catalogue supports search by purpose and filtering by exclusions, requirements, licence, edition and known status. On download, the recipient checks the contents against the inventory again and consults local records to establish whether the edition is still current. An old signature may remain valid after withdrawal. TUF [17] offers a precedent for designing updates with freshness guarantees.

The content could also travel as OCI artefacts, an approach explored by the Agent Package Specification [18]. Any alternative transport must preserve the semantics and the links to evidence.

OCTP is a research profile. The normative schemas, compatibility rules and interoperability tests between independent implementations remain to be finalised.

## VIII · Discussion · The cost of retaining judgement

Exogenous training shifts effort towards selecting experiences, making knowledge explicit and keeping it up to date. The economics depend on how often a capability will be reused before the conditions that make it valid change.

```text
cost_per_task = (creation + adaptation + revisions) / uses
                + mean_execution_cost + mean_supervision_cost
```

The denominator includes failed tasks and cases in which the system abstained. Express all terms in a common unit. Calculate the total cost per accepted result as well, and report any harm separately.

### The price of learning from the source

Obtaining correct examples, repeating attempts, interpreting differences and selecting a revision consume time and computing resources. An economic assessment includes discarded attempts, verification and cases that end up with a person. It compares adaptation with continuing the existing practice and with developing the method locally.

Suppose adaptation costs an additional 300 units and saves 2 per task relative to an alternative of equivalent quality and risk. It takes 150 tasks to recover the investment. If the edition expires sooner, the expected economic advantage disappears. These figures are illustrative.

### When it pays to retain less

A tested function may be the best way to handle a stable task that can be fully specified. A fact that changes daily may require a fresh lookup. To decide what to keep, remove components and observe which errors return.

Some knowledge still requires human guidance. Documenting where that guidance begins helps avoid describing a capability as autonomous when its performance depends on the judgement of the person teaching it.

## VIII · Conclusion · What should outlast the model?

Consider again the person who spent weeks correcting a system. On switching models, they discover that the new model interprets “verify” as checking that a file exists. Its predecessor opened the file and checked the result against the request. How much of that work survived?

The comparison reveals a part of the procedure that the first model supplied on its own. Making it explicit might allow the second to meet the required standard. The first might also become more reliable. Each claim calls for fresh measurements using the edition that each agent actually received.

### The first test worth running

Give a frozen edition to a team that took no part in creating it. Compare it with usual practice and with equivalent documentation. If it fails, find the first decision at which the recipient lost a necessary condition. Test a minimal correction and compare its performance with that of a method developed locally at the same cost.

Then return the correction to the source and try it with a third recipient. Change the names while keeping the facts fixed. Change the facts while keeping the names fixed. Finally, remove a necessary premise and check which decisions remain justified.

The hypothesis is that some judgement can be preserved outside the model’s parameters. To find out how much survives, examine which decisions remain defensible when the context changes, including the decision to stop.

> The hardest test of whether we have retained a lesson comes when, in a different case some time later, we recognise that it no longer applies.

_The proposal is open to replication. The size, duration and transferability of any gains remain empirical questions._

## Public references

[1] [Brown et al. (2020) · Language Models are Few-Shot Learners](https://arxiv.org/abs/2005.14165)  
In-context learning through demonstrations. arXiv 2005.14165.

[2] [Lewis et al. (2020) · Retrieval-Augmented Generation](https://arxiv.org/abs/2005.11401)  
Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks. External sources for knowledge-intensive tasks. arXiv 2005.11401.

[3] [Shinn et al. (2023) · Reflexion](https://arxiv.org/abs/2303.11366)  
Language Agents with Verbal Reinforcement Learning. Verbal memory drawn from previous attempts. arXiv 2303.11366.

[4] [Wang et al. (2023) · Voyager](https://arxiv.org/abs/2305.16291)  
An Open-Ended Embodied Agent with Large Language Models. Reuse of executable skills. arXiv 2305.16291.

[5] [Zhao et al. (2023) · ExpeL](https://arxiv.org/abs/2308.10144)  
LLM Agents Are Experiential Learners. Extracting lessons from experience for external storage. arXiv 2308.10144.

[6] [Packer et al. (2023) · MemGPT](https://arxiv.org/abs/2310.08560)  
Towards LLMs as Operating Systems. Managing memory and available context. arXiv 2310.08560.

[7] [Zhang et al. (2025) · Agentic Context Engineering](https://arxiv.org/abs/2510.04618v3)  
Evolving Contexts for Self-Improving Language Models. Incremental revision of context. arXiv 2510.04618, version 3.

[8] [Liu et al. (2023) · Lost in the Middle](https://arxiv.org/abs/2307.03172)  
How Language Models Use Long Contexts. The effect of the position of relevant information in a long context. arXiv 2307.03172.

[9] [Li et al. (2026) · SkillsBench](https://arxiv.org/abs/2602.12670v4)  
Benchmarking How Well Agent Skills Work Across Diverse Tasks. Paired comparisons of curated skills. arXiv 2602.12670, version 4.

[10] [Belikova et al. (2026) · Managing Procedural Memory in LLM Agents](https://arxiv.org/abs/2606.23127)  
Control, Adaptation, and Evaluation. AFTER evaluation of transfer across tasks, roles and models. arXiv 2606.23127.

[11] [Piao, Wang and Chen (2026) · Skill generalisation](https://arxiv.org/abs/2609.39148v2)  
Do Self-Evolving Skills Generalize to Held-Out Tasks? Comparing gains in practice and on the test set. arXiv 2609.39148, version 2.

[12] [Feng et al. (2026) · Break It Down, Pass It On](https://arxiv.org/abs/2608.20274v2)  
Cross-Task Skill Transfer in LLM Agents. Granularity and representation of skills induced from tasks. arXiv 2608.20274, version 2.

[13] [Liu et al. (2026) · Harness Transferability in LLM Agents](https://arxiv.org/abs/2612.33451v2)  
What Transfers, Across What, and How Should We Measure It? Reuse, adaptation and baselines. arXiv 2612.33451, version 2.

[14] [Agent Skills · Specification](https://agentskills.io/specification)  
The SKILL.md file, instructions, optional resources and progressive loading of content.

[15] [W3C (2013) · PROV-DM, The PROV Data Model](https://www.w3.org/TR/2013/REC-prov-dm-20130430/)  
Recommendation on entities, activities, attribution and derivation for representing provenance.

[16] [DSSE · Dead Simple Signing Envelope](https://github.com/dsse-lf/dsse/blob/master/protocol.md)  
Protocol for signing the type and body of a declaration. Technical reference for the proposed descriptor.

[17] [The Update Framework · TUF](https://theupdateframework.io/)  
Framework for software updates, including the handling of obsolete versions and expired metadata.

[18] [NVIDIA · Agent Package Specification](https://github.com/NVIDIA/agent-package-spec/blob/main/spec/agent-package.md)  
Proposal for distributing agent skills and plug-ins as OCI artefacts.

[19] [Lan, Wang, Lin and Chen (2026) · Skill Transfer](https://arxiv.org/abs/2611.18624v2)  
Adapting Agent Skills from Strong to Weak Agents. Method in Section 3 and comparisons in Tables 3–6. arXiv 2611.18624, version 2.

[20] [Huang et al. (2026) · From Raw Experience to Skill Consumption](https://arxiv.org/abs/2605.23899)  
A Systematic Study of Model-Generated Agent Skills. Separate evaluation of skill extraction and use. arXiv 2605.23899.
