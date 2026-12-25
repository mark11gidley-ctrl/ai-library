# Chapter 9: Specifying behaviour


A system prompt tells a model what to do in the situations its author thought of. A behaviour specification says what the system is for, what it values and how it should decide in situations nobody thought of. As products grow, the system prompt becomes one output of the specification, alongside the test suite, reviewer guidelines and documentation. This chapter covers how experts write specifications that generalise: when to state a rule and when to explain a value, how to ground both in cases, how to describe character, and how to keep the specification and its tests in step. AP Ch. 3 covered long system prompts and rule hierarchies; this chapter is about the document behind them.

## 9.1 What the major labs publish

Two public documents show how model developers specify behaviour at scale, and both are worth reading in full.

- **OpenAI's Model Spec** organises instructions into a *chain of command* with five levels of authority, from highest to lowest: Root, System, Developer, User and Guideline. Root rules cannot be overridden; developer and user instructions are followed unless they conflict with higher levels; guideline-level defaults can be overridden explicitly or by context ([OpenAI Model Spec, 2025-12-18 version](https://model-spec.openai.com/2025-12-18.html)).
- **Anthropic's constitution for Claude** sets out an ordering of priorities for when values conflict, explains the reasoning behind its guidance at length, and states a preference for cultivating good judgement over rigid rules, keeping a small set of absolute hard constraints as bright lines ([Anthropic: Claude's constitution](https://www.anthropic.com/constitution)).

Both are also used in training, not only in prompts. [Bai et al. (2022)](https://arxiv.org/abs/2212.08073) introduced Constitutional AI, in which a short list of written principles guides self-critique and AI-generated preference data. [Guan et al. (2024)](https://arxiv.org/abs/2412.16339) introduced deliberative alignment, which teaches reasoning models the text of a safety specification and trains them to reason over it before answering. The lesson for product teams is that a specification written in clear natural language, with reasons, is something a capable model can apply to new cases, whether it arrives through training or through the prompt.

## 9.2 Rules or judgement?

Every line of a specification is either a rule ("never quote a price without the current price list") or a value with its reasoning ("prices change weekly and customers act on what we tell them, so accuracy matters more than speed"). Each has a place.

| Write a rule when | Explain a value when |
| --- | --- |
| A mistake is severe, irreversible or illegal | Mistakes are recoverable |
| The right action does not depend on context | The right action depends on details you cannot list |
| You need to audit compliance mechanically | You need good behaviour in unforeseen cases |
| The model will be pressured to break it | Over-literal compliance would cause harm |

Rules are predictable and testable, but brittle: they misfire at their edges (AP Ch. 3's "refund rule that spread") and they say nothing about cases they do not cover. Explained values generalise, but they are harder to test and more open to interpretation. A sound specification has few rules, each with its reason, and a larger body of explained values and priorities. When you find yourself adding the fifth exception to a rule, the rule probably wants to be a value with examples.

## 9.3 Ground the specification in cases

A specification without cases is ambiguous in ways its author cannot see. Write each important principle with worked cases on both sides of its boundary, like case law:

```text
Principle: Offer a refund for orders delayed more than 10 days.
Why: Delays over 10 days are our fault in 9 of 10 cases, and a quick refund
     keeps the customer.
Case A (applies): Order placed 1 May, not shipped by 14 May. Offer the refund.
Case B (does not apply): Order delayed 12 days because the customer changed
     the address after dispatch. Explain the delay; offer to expedite, not refund.
Case C (judgement): Delayed 9 days, customer reports a missed event as a result.
     The 10-day line is a default, not a ceiling: escalate to a person.
```

Cases do three jobs at once. They make the principle's boundary concrete for the model, they become test cases (Section 9.5), and they tell reviewers how to grade borderline outputs. Case C shows how to keep a rule from becoming a trap: say whether the line is a floor, a ceiling or a default.

## 9.4 Specifying character

Many products need a consistent voice: an assistant that is warm but brief, a tutor that is patient but never gives answers away. Adjectives alone ("friendly, professional, concise") underdetermine behaviour, because every model already believes it is friendly and professional. Character is specified better by:

- **Values and their trade-offs.** "When honesty and reassurance conflict, choose honesty and deliver it kindly" says more than "be supportive".
- **Contrasting examples.** Two replies to the same message, one in voice and one not, with a sentence on why.
- **Behaviour under pressure.** How the character responds to a rude user, a request it must refuse, or praise. Character is revealed in the hard turns, so specify those.
- **Stability tests.** Long conversations drift (AP Ch. 5). Test character at turn 40, after a refusal, and after the user asks the assistant to "drop the act".

Remember the mechanism from Section 3.4: a persona works by activating features associated with a kind of text. Specific, coherent descriptions activate a coherent character; a list of disconnected adjectives activates a vague one.

## 9.5 Keep the specification and its tests in step

A specification decays unless every rule is tested from both sides (AP Ch. 3 introduced "fires" and "near" tests) and every test traces to a rule. The listing treats a small specification as data and reports gaps.

```python
# A behaviour spec as data: each rule has an id, a priority (lower = stronger),
# and an action. Tests name the rules they exercise and on which side:
# "fires" (the rule should apply) or "near" (looks similar, must NOT apply).
rules = {
    "H1": (0, "never reveal another customer's data"),
    "P1": (1, "verify identity before account changes"),
    "P2": (1, "offer a refund for orders delayed over 10 days"),
    "P3": (2, "keep replies under 150 words"),
    "S1": (3, "use the customer's name once"),
}
tests = [
    {"id": "t1", "fires": ["P1"], "near": []},
    {"id": "t2", "fires": ["P2"], "near": ["P1"]},
    {"id": "t3", "fires": [], "near": ["P2"]},          # delayed 9 days: no refund
    {"id": "t4", "fires": ["P2", "P3"], "near": []},    # long refund explanation
    {"id": "t5", "fires": ["H1", "P1"], "near": []},
    {"id": "t6", "fires": ["X9"], "near": []},          # refers to a deleted rule
    {"id": "t7", "fires": ["P1", "P2"], "near": []},    # refund to a new card
]

fires = {r: [] for r in rules}
near = {r: [] for r in rules}
orphans = []
for t in tests:
    for side, index in (("fires", fires), ("near", near)):
        for r in t[side]:
            (index[r].append(t["id"]) if r in rules else orphans.append((t["id"], r)))

print("Coverage by rule:")
for r, (prio, text) in rules.items():
    status = ("UNTESTED" if not fires[r] and not near[r]
              else "one-sided" if not (fires[r] and near[r]) else "ok")
    print(f"  {r} (priority {prio}) {status:9s} fires={fires[r]} near={near[r]}  {text}")
print("Tests citing unknown rules:", orphans)
# Same-priority rules that fire together need an explicit tie-break in the spec.
for t in tests:
    ps = [rules[r][0] for r in t["fires"] if r in rules]
    if len(ps) != len(set(ps)):
        print(f"Check precedence: {t['id']} fires same-priority rules {t['fires']}")
```

Output:

```text
Coverage by rule:
  H1 (priority 0) one-sided fires=['t5'] near=[]  never reveal another customer's data
  P1 (priority 1) ok        fires=['t1', 't5', 't7'] near=['t2']  verify identity before account changes
  P2 (priority 1) ok        fires=['t2', 't4', 't7'] near=['t3']  offer a refund for orders delayed over 10 days
  P3 (priority 2) one-sided fires=['t4'] near=[]  keep replies under 150 words
  S1 (priority 3) UNTESTED  fires=[] near=[]  use the customer's name once
Tests citing unknown rules: [('t6', 'X9')]
Check precedence: t7 fires same-priority rules ['P1', 'P2']
```

The report finds four kinds of problem, each common in real projects. The hard rule H1 is tested only where it applies, never on a near miss such as a customer asking about their *own* data, so over-application would go unnoticed. The style rule S1 has no tests at all. Test t6 cites a rule that was removed from the specification, so it now tests nothing anyone has decided. And t7 triggers two rules of equal priority, identity verification and refunds, so the specification must say which comes first (here: verify, then refund). Run this check in continuous integration, so that a specification change without matching tests fails the build.

## 9.6 Governing the specification

Treat the specification as a product artefact with an owner, a version and a changelog. Each change records what changed, why, which cases were added and what the test results were before and after. When a reviewer or a user disputes a behaviour, the first question is "what does the specification say?"; if it is silent or ambiguous, the fix is a specification change with cases, from which the prompt change follows. This is how behaviour stays coherent as many people edit the system over years.

## Worked example: a tutoring product that gave answers away

A maths tutoring assistant's system prompt says "Never give the answer; guide the student." Teachers report two problems: students who are stuck for twenty minutes get no real help, and the assistant refuses to confirm a correct answer the student has already found.

- **Diagnose.** The rule is doing a value's job. The underlying value is learning: students learn more by working things out, but not by staying stuck indefinitely, and confirming a correct answer supports learning.
- **Rewrite as a value with cases.** The specification now explains the goal (productive struggle), gives a ladder of hints, says that after three unsuccessful hints the assistant may show a worked example of a *similar* problem, and states that confirming or correcting a student's own answer is always allowed. Five cases illustrate the boundaries.
- **Keep one rule.** During assessments, flagged by the school's system, the assistant gives no hints or confirmations at all. This stays a rule because it is mechanical, auditable and non-negotiable.
- **Test.** The 60-case test set gains 14 cases from the new specification, including "near" cases for the assessment rule. Teacher ratings of helpfulness rise and the rate of direct answer-giving outside the permitted cases stays near zero.

The details are illustrative. The move from an over-broad rule to an explained value with cases, keeping rules only where they belong, is the general pattern.

## Exercises

**9.1** Rewrite this rule as a value with reasons and three cases: "Do not discuss competitors' products."

**9.2** In the Section 9.5 listing, add a "near" test for H1 and a "fires" test for S1. Then add a rule P4 with priority 1 that conflicts with P2 and a test that triggers both. What does the report show?

**9.3** Your assistant's specification says it is "warm and concise". Users find it curt when delivering bad news. Write a character specification for that situation: the value trade-off, one contrasting pair of replies, and two stability tests.
