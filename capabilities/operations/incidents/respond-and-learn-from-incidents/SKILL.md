---
name: respond-and-learn-from-incidents
description: "Guides an incident from the first alert to the postmortem and its follow-up: severity, roles, mitigation, communication, timeline, causes and actions that get done. Use it when production is down or degraded, for on-call, incident management, status notices or writing a postmortem (incident response, SRE, outage, root cause analysis, blameless)."
---

# Respond to an incident and learn from it

First stop the harm, then understand it. Everything noted with its time.

## 1. In the first minutes

1. **Is it real and how many does it affect?** Severity by effect on people, not by the noise of the alarm. If in doubt, the higher one: lowering it is easy.
2. **One person coordinates.** Another operates, another communicates. If you are alone, say so and ask for help early.
3. **Open the record:** time, what is observed, what is done. In UTC.
4. **What changed?** Deployment, configuration, certificate, traffic, supplier, quota.

## 2. Mitigate

Go back, switch off the feature, divert, add capacity, limit. Prefer what is **reversible and known** to a brilliant fix. One change at a time, announced, with what is expected to happen; look, and undo it if it does not help. Before restarting or cleaning, save logs and state: you will need them.

**Is there a written procedure for this alarm?** Match it by the exact name of the alarm and of the service. One that only resembles it is not it; if there are several, ask which. Say apart what the procedure says and what you have seen. If there is none, do not say that one was followed.

An agent can gather data, propose hypotheses with their evidence and prepare the command. What touches production, a person authorises.

## 3. Communicate

Who is affected, what does not work, what they can do meanwhile and **when the next notice will come**, even if there is no news. No guesses about the cause. One channel for those working and another for those waiting.

## 4. Close

The service works **for the users**, with the measure that detected it, during a reasonable time. Remove temporary fixes or write down who will. If personal data were affected, legal deadlines run from when it is known: notify the responsible person today.

## 5. Postmortem

Write one if there was noticeable harm, data loss, a manual rescue, slow detection, a repeat or a near miss. Within a week, and with those who were there.

- **Summary and effect** in figures: people, duration, money, data.
- **Timeline** with evidence: started, detected, understood, mitigated, resolved. The longest gap is usually the best improvement.
- **Causes, in plural.** What triggered it, what let it through and what made it last. Ask “how did it make sense at that moment?”, and look for the case where the explanation does not hold.
- What worked, what did not, where there was luck.
- **Few actions:** prevent, detect earlier, recover faster. Each with an owner, a date and a check that it works. “Pay more attention” is not an action.

No names as causes. Look for precedents: others have suffered it.

## 6. Afterwards

Unknown or repeated cause: a **problem** record that stays open until it is found. Each cause leaves a test, an alert or a limit. Review overdue actions monthly and measure whether that kind of incident returns: that is the only proof of having learned.
