# Chapter 6: Prompt pipelines and orchestration


PAW Ch. 6 introduced prompt chaining: splitting a task into focused steps. This chapter treats multi-call designs as an engineering discipline. It catalogues the main orchestration patterns, explains when each pays for its extra calls, and gives you a way to estimate accuracy and cost before you build. A useful vendor summary of the same patterns, with the advice to start with the simplest design that works, is [Anthropic’s “Building effective agents”](https://www.anthropic.com/engineering/building-effective-agents).

## 6.1 The pattern catalogue

| Pattern | Shape | Use it when | Main risk |
| --- | --- | --- | --- |
| Chain | A then B then C | Steps need different instructions or checks | Errors compound (Ch. 1) |
| Router | Classify, then send to a specialised prompt | Inputs fall into distinct types | Misroutes; the router becomes the bottleneck |
| Map-reduce | Process pieces in parallel, then combine | Input is too large or naturally divided | The combine step loses detail or invents links |
| Generator–verifier | Produce, check, retry on failure | Correctness can be checked more easily than produced | A weak verifier gives false confidence |
| Critique–revise | Model critiques its own draft, then revises | Quality criteria are clear and external feedback exists | Without external signals, revision can make answers worse |
| Ensemble or jury | Several samples or models, then vote or judge | Answers can be compared or voted on | Cost; correlated errors |
| Orchestrator–workers | A planner splits work and delegates dynamically | Subtasks cannot be known in advance | Hard to test; costs vary widely |

Two principles cut across the table. Prefer deterministic structure (code decides the flow) to model-decided structure when the flow is predictable, because code is cheaper to test. And put checks where errors are cheap to detect: a schema check, a quote check, a unit test or a calculation.

## 6.2 Routing

A router is a classification prompt (or a small classifier) whose output selects the next prompt. It earns its place when the specialised prompts are each much better than one general prompt. Design rules:

- Give the router an explicit `other` or `unsure` route that goes to a capable general prompt, not to an error.
- Evaluate the router on its own, with a confusion matrix. A misroute to the wrong specialist is usually worse than no routing.
- Route on what the input *needs*, such as the skills, tools or data required, not on surface topic.
- Routing also saves money: send simple requests to a smaller, cheaper model and hard ones to a stronger model, and measure the quality of each route separately.

## 6.3 Map-reduce

For inputs too large to process well in one call, such as a 400-page report or 3,000 customer reviews, process pieces in parallel (map) and combine the results (reduce). The reduce step is where quality is lost. Make it safer by having the map step output structured, attributable results (claims with a source id and a supporting quote) and having the reduce step work only from those, citing ids. Then you can check every claim in the final output against its piece in code.

## 6.4 Generator–verifier and the economics of checking

The most reliable way to improve a step is often to check it and retry. Verification is frequently easier than generation: checking that code passes tests is easier than writing it; checking that a quote appears in a document is trivial. Research on step-level verification of mathematical reasoning shows the value of a good verifier ([Lightman et al., 2023](https://arxiv.org/abs/2305.20050)).

Whether a verifier helps depends on two numbers: its *recall* (the share of wrong outputs it rejects) and its *false-alarm rate* (the share of right outputs it wrongly rejects). The simulation below compares a single call, majority voting and generate-verify-retry for a generator that is right 85% of the time.

```python
import random
from math import comb

def gen_verify(p, recall, false_alarm, max_tries, trials=100_000, seed=1):
    """Simulate generate -> verify -> retry. p: generator accuracy.
    recall: share of wrong outputs the verifier rejects.
    false_alarm: share of right outputs it wrongly rejects.
    After max_tries, the last output is returned (or escalated)."""
    rng = random.Random(seed)
    right = calls = escalated = 0
    for _ in range(trials):
        for attempt in range(1, max_tries + 1):
            ok = rng.random() < p
            calls += 2                      # one generation + one verification
            rejected = (rng.random() < recall) if not ok else (rng.random() < false_alarm)
            if not rejected:
                right += ok
                break
        else:
            escalated += 1                  # every attempt rejected: send to a person
    return right / trials, calls / trials, escalated / trials

def majority_vote(p, n):
    """Accuracy of an n-sample majority vote on a binary right/wrong outcome,
    assuming independent samples (an optimistic assumption)."""
    return sum(comb(n, k) * p**k * (1 - p)**(n - k) for k in range(n // 2 + 1, n + 1))

p = 0.85
print(f"single call:            accuracy {p:.3f}, calls 1.00")
for n in (3, 5):
    print(f"majority of {n}:          accuracy {majority_vote(p, n):.3f}, calls {n:.2f}")
for recall, fa in ((0.9, 0.05), (0.6, 0.05), (0.9, 0.30)):
    acc, calls, esc = gen_verify(p, recall, fa, max_tries=3)
    print(f"verify r={recall:.1f} fa={fa:.2f}: accuracy {acc:.3f}, calls {calls:.2f}, "
          f"escalated {esc:.3%}")
```

Output:

```text
single call:            accuracy 0.850, calls 1.00
majority of 3:          accuracy 0.939, calls 3.00
majority of 5:          accuracy 0.973, calls 5.00
verify r=0.9 fa=0.05: accuracy 0.977, calls 2.42, escalated 0.535%
verify r=0.6 fa=0.05: accuracy 0.929, calls 2.30, escalated 0.211%
verify r=0.9 fa=0.30: accuracy 0.918, calls 3.08, escalated 5.878%
```

A good verifier (90% recall, 5% false alarms) beats a five-way vote at half the calls, delivering about 1.8% wrong answers (the rest of the gap is escalations). A weak verifier (60% recall) is still useful. A trigger-happy verifier (30% false alarms) costs more calls and escalates nearly 6% of cases to people while catching no more errors. Measure your verifier’s recall and false-alarm rate on labelled cases before you rely on it. The majority-vote figures assume independent errors; real errors are correlated, so real gains from voting are smaller.

## 6.5 Critique–revise, and its limits

In Self-Refine, a model critiques its own output and revises it in a loop, improving results on tasks such as code optimisation and dialogue ([Madaan et al., 2023](https://arxiv.org/abs/2303.17651)). But self-correction is not free improvement. On reasoning tasks without external feedback, models asked to review and fix their own answers often change correct answers to wrong ones ([Huang et al., 2023](https://arxiv.org/abs/2310.01798)). The working rule: critique–revise helps when the critique has something to stand on, such as a rubric, test results, a compiler error, retrieved evidence or a second model’s independent check. Without one, prefer a verifier with a clear criterion, or stop after the first draft.

When you do use it, cap the number of rounds (two is usually enough), keep the best-scoring version rather than the last, and give the critic specific criteria rather than “improve this”.

## 6.6 Juries and debate

Instead of one strong judge, a panel of smaller, different models can be cheaper and less biased toward any one model’s style ([Verga et al., 2024](https://arxiv.org/abs/2404.18796)). Multi-agent debate, in which several model instances argue toward an answer, has improved factuality and reasoning in some studies ([Du et al., 2023](https://arxiv.org/abs/2305.14325)). Both multiply cost, and both work best when the participants differ (models, prompts or evidence) so that their errors are less correlated. Treat them as tools for high-value decisions and evaluation, not defaults.

## 6.7 Estimate before you build

Before building a pipeline, write a one-page estimate: the steps; each step’s expected accuracy (measured, or a guess you will test); the checks and their recall; expected calls, tokens and latency per request; and the resulting end-to-end accuracy and cost. Compare it with the simplest alternative: one call to a stronger model with a better prompt. Surprisingly often, the single strong call wins on cost, latency and accuracy together, and it is always easier to maintain.

## Worked example: summarising 2,000 reviews

A product team wanted a monthly summary of about 2,000 app reviews: top themes, how often each appears, and representative quotes. A single long-context call produced fluent summaries, but spot checks found theme counts off by a factor of two and some quotes that did not exist.

The redesign used map-reduce with checks. The map step processed batches of 50 reviews and output, per review, a theme label from a fixed list (plus `other` with a short description) and a verbatim quote. Code counted themes exactly, verified every quote against the source review, and sent the `other` descriptions to one clustering call that proposed new themes for a person to approve. The reduce step received counts and verified quotes and wrote the narrative, citing review ids. Counts became exact by construction, invented quotes disappeared because they were checked in code, and the narrative step became much shorter and cheaper.

## Exercises

**6.1** A router sends 30% of tickets to a billing specialist prompt. Testing shows the router misroutes 8% of non-billing tickets to billing, where they fail. What two changes would you consider?

**6.2** Using the simulation, explain why a verifier with a high false-alarm rate can raise cost without raising accuracy.

**6.3** Your team proposes a critique–revise loop for answering arithmetic word problems, with no tool use. Based on Section 6.5, what would you propose instead?
