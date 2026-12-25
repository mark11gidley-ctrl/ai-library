# Chapter 14: Doing prompt research


Everything in this book rests on experiments, and many published prompting experiments do not hold up. This final chapter is about doing the work well yourself: asking a question an experiment can answer, designing it so that the answer is not an accident of one wording, reporting it so that others can check it, and resisting the temptation to claim more than the data shows. It applies the general methods of *AI Research Methods* to the special difficulties of prompts.

## 14.1 Ask a question an experiment can answer

Prompting questions come in two kinds, and they need different designs.

- **Product questions** ask which design works best for one system: "Does adding the policy summary improve our refund answers?" The population is your traffic, the model is yours, and the answer only has to hold for them.
- **Scientific questions** ask whether a technique works in general: "Does putting examples after the instructions help?" The population is tasks, models and wordings, and the answer must hold across them.

Most published prompting claims are worded as scientific questions but tested like product questions: one model, one task, one wording. Decide which kind you are asking before you design anything, and word your conclusion to match.

## 14.2 The prompt variant is a unit of analysis

A method such as "chain of thought" or "persona prompting" is not one prompt; it is a family of possible wordings. When you test a method with a single wording, you have a sample of one from that family, and the wording's own quirks (Section 1.2) are mixed into the method's effect. Standard statistics on items alone will then report too much confidence, because they treat the wording as fixed when it is really one random draw.

The listing shows how large the error is. Two methods differ truly by two points; each is written as *V* wordings, and every study runs 1,000 items. For each design it reports how much the estimated gap really varies across repeated studies, the naive standard error computed from items alone, and how often the naive 95% interval contains the true gap.

```python
import random, statistics as st

# Two prompting methods. Each is written as V prompt variants (wordings) and run
# on N items. Variant-to-variant differences (sd 0.03) are real and do not
# cancel; the true difference between methods is +0.02.
TRUE_GAP, VARIANT_SD, BASE = 0.02, 0.03, 0.70

def run_study(V, N, rng):
    """Return (estimated gap, naive standard error that ignores variants)."""
    diffs = []
    var_effects = {m: [rng.gauss(0, VARIANT_SD) for _ in range(V)] for m in (0, 1)}
    for _ in range(N):
        item = rng.gauss(0, 0.15)                 # item difficulty: shared, cancels in pairs
        v = rng.randrange(V)
        p0 = BASE + item + var_effects[0][v]
        p1 = BASE + item + TRUE_GAP + var_effects[1][v]
        diffs.append((rng.random() < p1) - (rng.random() < p0))
    return st.mean(diffs), st.stdev(diffs) / len(diffs) ** 0.5

rng = random.Random(9)
print(" V     N   true spread of estimate   naive SE   coverage of naive 95% CI")
for V, N in ((1, 1000), (4, 1000), (16, 1000)):
    est, ses = [], []
    for _ in range(1500):
        e, se = run_study(V, N, rng)
        est.append(e); ses.append(se)
    spread = st.stdev(est)
    cover = sum(abs(e - TRUE_GAP) <= 1.96 * s for e, s in zip(est, ses)) / len(est)
    print(f"{V:2d}  {N:4d}           {spread:.4f}             {st.mean(ses):.4f}      {cover:.0%}")
```

Output:

```text
 V     N   true spread of estimate   naive SE   coverage of naive 95% CI
 1  1000           0.0462             0.0192      59%
 4  1000           0.0287             0.0192      82%
16  1000           0.0219             0.0192      91%
```

With a single wording per method, the estimate actually varies about two and a half times as much as the naive standard error suggests, and the "95%" interval contains the true value only 59% of the time. Spreading the same 1,000 items over 16 wordings brings the real spread close to the naive one and the coverage to 91%. This is the formal version of the lesson in Section 1.2, and it matches the call by [Mizrahi et al. (2023)](https://arxiv.org/abs/2401.00595) for multi-prompt evaluation. Two rules follow:

1. **Test methods with several independently written wordings**, ideally written by different people who know only the method's description.
2. **Compute uncertainty with wordings as a random factor**, for example by bootstrapping over wordings and items together, or with a mixed-effects model, rather than over items alone.

## 14.3 A design checklist

Before running a prompt experiment, write down:

| Decision | Good practice |
| --- | --- |
| Hypothesis | One sentence, with the direction and the smallest effect you would care about |
| Population | Which tasks, models and wordings the claim is about |
| Conditions | The method and a strong baseline, at matched compute (Section 5.4) |
| Wordings | Several per condition, written independently; incidental features varied (Section 1.2) |
| Models | At least two, from different families, if the claim is general |
| Sample size | Chosen in advance from a power calculation (AP Ch. 11), counting wordings as well as items |
| Metric and grader | Fixed in advance; judges engineered and checked as in Chapter 13 |
| Analysis | Written in advance, including how wordings enter the uncertainty |
| Stopping rule | Fixed in advance; no peeking and stopping when the result looks good (AP Ch. 11) |

Writing this down before seeing results, even in an internal document, is a lightweight form of pre-registration. Its value is simple: it separates the analyses you planned from the ones you chose after seeing the data, and it makes that separation visible to readers.

## 14.4 Reproducibility

Prompt experiments are unusually hard to reproduce, because so many details matter and so few are reported. [Biderman et al. (2024)](https://arxiv.org/abs/2405.14782), drawing on three years of building the widely used lm-eval evaluation framework, documented how sensitivity to setup, difficult comparisons between methods and weak reproducibility undermine results, with concrete cases. Record and, where you can, release:

- **The exact model identifier and snapshot date**, and the date the experiment ran. Hosted models change behind stable names.
- **Every prompt in full**, including system prompts, templates, examples and their order.
- **All generation settings**: temperature, maximum tokens, reasoning effort, stop sequences, seeds where supported.
- **The scoring code and any judge prompt**, with the judge's model identifier.
- **Raw outputs**, not only scores, so that others can re-grade them.
- **The test items**, or a description and a private-access route if they cannot be released.

A useful internal standard is that a colleague should be able to rerun your experiment from your record alone, a month later, and get results within your reported uncertainty.

## 14.5 Reporting honestly

The checklist in Section 1.5 is the reader's side of this; here is the author's.

- **Report effect sizes with intervals**, not only significance. "2.1 points (95% interval −0.4 to 4.6) across 12 wordings and two models" is informative; "significant improvement" is not.
- **Report the spread across wordings and models**, not only the mean. A method that helps on one model and hurts on another is a different finding from a uniform gain.
- **Report cost.** Tokens, calls and latency per item, so that readers can judge gains at matched compute.
- **Report what failed.** Negative results and abandoned variants keep others from repeating your dead ends, and they show readers how many forks your analysis took.
- **State the scope.** Name the models, dates and task types your result covers, and say plainly that it may not transfer beyond them.
- **Separate exploration from confirmation.** Ideas found by looking at the data should be labelled as such and, if important, tested again on fresh data.

## 14.6 The expert's posture

Prompting changes fast, and much of what is believed about it is folklore with a short half-life. The durable skill is not a library of phrases but a method: know what is established and how strongly; measure what is not; design experiments that cannot be fooled by one wording, one model or one judge; and report what you found, including its limits. That is what turns prompting from a craft of tricks into an engineering discipline, and it is what this series has tried to teach.

## Worked example: is "examples after instructions" better?

A team lead wants to set a house rule that few-shot examples always go after the instructions, citing a blog post.

- **Classify the question.** It is meant to be general (a house rule for all products), so it needs a scientific design.
- **Design.** Six tasks from three products; two models from different families; for each task, four independently written prompts, each tested in both orders (examples before and after instructions); 150 items per task. The hypothesis, analysis (bootstrapping over items and wordings, by model) and the smallest effect worth acting on (2 points) are written down first.
- **Result.** Averaged over everything, "after" is better by 0.6 points (95% interval −1.1 to 2.3). The effect differs by task: one extraction task shows a 3-point gain, two classification tasks show small losses. Neither model alone shows a reliable effect.
- **Decision.** No house rule. The extraction team adopts "after" for its task, where the effect replicated on fresh items, and the report, including the null overall result, goes into the team's prompt-research log.

The numbers are illustrative. The value of the design is that it protected the team from a rule that would have been wrong for a third of its tasks.

## Exercises

**14.1** Rewrite this conclusion so that it matches what was tested: "Persona prompting improves reasoning by 5%." (Tested: one persona wording, one model, one math benchmark, 300 items.)

**14.2** In the Section 14.2 listing, set `VARIANT_SD = 0.0`. Predict, then check, the coverage of the naive interval for each design. What does this tell you about when wordings can be ignored?

**14.3** Write a reproducibility record (the items in Section 14.4) for a prompt experiment you have run or would like to run. Which item would be hardest to supply, and why?
