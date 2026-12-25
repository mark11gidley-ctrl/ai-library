# Chapter 14: Pilots, launches and measuring outcomes


A test set tells you whether a system behaves as specified. Only real use tells you whether it helps. Between the two lies the pilot: a deliberate, measured first exposure to real users, designed so that you learn the truth quickly and nobody is harmed while you do. This chapter covers how to stage a launch, which metrics show real outcomes rather than activity, how to compare against a baseline honestly, how to read the results, and how to feed what you learn back into the system.

## 14.1 Stage the exposure

Move through stages, each with an entry criterion and an exit criterion written in advance:

1. **Shadow mode.** The system runs on real inputs but its outputs go only to the team, who compare them with what people actually did. No user is affected.
2. **Assist mode.** Outputs go to a person who uses, edits or discards them: drafts for support agents, suggestions for analysts. The person is accountable and the system's edit rate is measured.
3. **Partial automation.** The system acts directly for a defined slice: a low-risk intent, a small share of traffic, an internal user group.
4. **Broad launch**, with monitoring and the ability to roll back quickly.

The study of support agents in Chapter 1 is an example of assist mode at scale, and its finding that gains varied greatly by worker experience ([Brynjolfsson, Li and Raymond, 2023](https://arxiv.org/abs/2304.11771)) is the kind of result only real use reveals.

## 14.2 Choose metrics that measure outcomes

Activity metrics (conversations, messages, active users) show that people tried the system. They do not show that it helped. Define three kinds of metric before the pilot starts:

| Kind | Purpose | Support example | Tutoring example |
| --- | --- | --- | --- |
| Outcome | Did the user's goal get met? | Issue resolved with no repeat contact within 7 days | Score on a later check without the tutor |
| Efficiency | At what cost? | Handling time per resolved issue; cost per resolution | Teacher time per student |
| Guardrail | Did anything get worse? | Complaints, escalations, wrong-policy answers | Answer-giving rate, flagged conversations |

Guardrails are as important as outcomes. A launch that improves the outcome while breaching a guardrail is not a success; it is a finding that needs investigation.

## 14.3 Compare against a baseline, fairly

The question is not "is the new system good?" but "is it better than what users had before?" Use a controlled experiment where you can: randomly assign users or conversations to the new system or the existing experience, and compare. Kohavi and colleagues' practical guide to online controlled experiments remains the standard introduction to running these well, including sizing, randomisation and common pitfalls ([Kohavi et al., 2009](https://ai.stanford.edu/~ronnyk/2009controlledExperimentsOnTheWebSurvey.pdf)). Pitfalls that matter most for AI features:

- **Novelty effects.** People try a new assistant more at first; measure over weeks, not days.
- **Deflection is not resolution.** A support assistant that ends conversations may simply push customers to call. Measure repeat contact.
- **Selection.** Comparing users who chose the assistant with those who did not compares different people.
- **Interference.** If the assistant and human agents share a queue, changing one affects the other's workload.

The listing analyses an illustrative support pilot. Half of incoming chats were randomly routed to the assistant; the rest to the existing self-service help pages.

```python
from math import sqrt

def proportion_diff(x1, n1, x2, n2):
    p1, p2 = x1 / n1, x2 / n2
    se = sqrt(p1 * (1 - p1) / n1 + p2 * (1 - p2) / n2)
    d = p1 - p2
    return d, d - 1.96 * se, d + 1.96 * se

N = 2000   # chats per arm, randomly assigned
arms = {   # closed without a person / of those, came back within 7 days / complaints
    "assistant":  {"closed": 1240, "recontact": 310, "complaints": 34},
    "help pages": {"closed": 760,  "recontact": 180, "complaints": 20},
}
for name, a in arms.items():
    a["resolved"] = a["closed"] - a["recontact"]
    print(f"{name:10s}: closed without a person {a['closed'] / N:5.1%}  "
          f"truly resolved {a['resolved'] / N:5.1%}  complaints {a['complaints'] / N:4.1%}")

A, B = arms["assistant"], arms["help pages"]
d, lo, hi = proportion_diff(A["closed"], N, B["closed"], N)
print(f"Deflection gain:      {d:+.1%} (95% CI {lo:+.1%} to {hi:+.1%})")
d, lo, hi = proportion_diff(A["resolved"], N, B["resolved"], N)
print(f"True resolution gain: {d:+.1%} (95% CI {lo:+.1%} to {hi:+.1%})")
d, lo, hi = proportion_diff(A["complaints"], N, B["complaints"], N)
GUARDRAIL = 0.005   # complaints may rise by at most 0.5 points
print(f"Complaint change:     {d:+.1%} (95% CI {lo:+.1%} to {hi:+.1%}); "
      f"{'guardrail at risk: upper bound over +0.5 points' if hi > GUARDRAIL else 'within guardrail'}")
```

Output:

```text
assistant : closed without a person 62.0%  truly resolved 46.5%  complaints 1.7%
help pages: closed without a person 38.0%  truly resolved 29.0%  complaints 1.0%
Deflection gain:      +24.0% (95% CI +21.0% to +27.0%)
True resolution gain: +17.5% (95% CI +14.5% to +20.5%)
Complaint change:     +0.7% (95% CI -0.0% to +1.4%); guardrail at risk: upper bound over +0.5 points
```

The headline number a dashboard would show, the share of chats closed without a person, overstates the benefit, because many of those customers came back. The true resolution gain is smaller but still clearly positive. The complaint rate is higher in the assistant arm. The interval runs from roughly no change to +1.4 points, so the rise could be chance, but its upper end is well past the guardrail. The right decision is not "launch" or "stop" but "investigate the complaints, then decide": read every complaint from the assistant arm, find the pattern, fix it, and extend the pilot to narrow the interval.

## 14.4 Read the conversations

Numbers say that something happened; conversations say why. Sample conversations every week from each segment that matters: resolved, escalated, repeat contacts, complaints, and low-confidence cases. Have domain experts read them with a short form: was the outcome right, what went wrong, and which test case would have caught it. This review is also where new failure modes are discovered, ones no one thought to put in the test set.

## 14.5 Close the loop

Every finding from the pilot should change something durable:

- **New test cases** for every failure found in review, so the same failure cannot return unnoticed.
- **Specification changes** when the failure reflects a gap in what the system was told (EP Ch. 9).
- **Architecture changes** when the failure is one code could prevent (Section 1.4).
- **Updated budgets** when real latency or cost differs from the plan (Chapter 2).

Keep a changelog of these, tied to prompt and model versions, so that the system's behaviour can be explained at any later date.

## 14.6 The decision memo

End each stage with a short written decision: the question the stage answered, the results with their uncertainty, the guardrails, what was learned from conversations, the decision (advance, extend, change, stop) and the conditions for the next stage. Written decisions prevent the most common pilot failure, which is drifting into broad launch because nothing obviously went wrong.

## Worked example: piloting the library assistant

The library's services assistant from Chapter 1 goes through the stages.

- **Shadow (two weeks).** Librarians compare 600 assistant answers with their own; 7% differ in substance, mostly questions about inter-library loans, where the policy page is out of date. The page is fixed and 20 test cases are added.
- **Assist (four weeks).** Librarians answering the chat see the assistant's draft and can send, edit or discard it. Drafts are sent unedited 64% of the time; handling time falls (illustrative figures).
- **Partial automation (six weeks).** Questions about opening hours, renewals and membership are answered directly for half of website visitors, chosen at random; the rest see the old help pages. True resolution, measured by repeat questions within a week, improves; complaints show no change.
- **Decision memo.** Advance to all visitors for those three intents; keep catalogue and research questions in assist mode; review conversations monthly.

The details are illustrative. The general lesson: launch in stages, measure outcomes and guardrails against a fair baseline, read the conversations, and write down every decision.

## Exercises

**14.1** In the listing, suppose the assistant arm had 22 complaints instead of 34. Re-run the analysis. What decision would you write in the memo?

**14.2** Define outcome, efficiency and guardrail metrics for a pilot of the text-to-SQL assistant in Chapter 5.

**14.3** A team reports that its new writing assistant "increased content output by 40%" in its first week. List three questions you would ask before accepting that the assistant helped.
