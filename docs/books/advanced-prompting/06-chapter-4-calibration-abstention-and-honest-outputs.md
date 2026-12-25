# Chapter 4: Calibration, abstention and honest outputs


A useful assistant knows the difference between what it knows and what it is guessing, and says so. PAW Ch. 13 introduced the basic tools: give the model permission to say “not stated”, and ask neutral questions to reduce sycophancy. This chapter goes further: how to get confidence signals you can act on, how to choose when the system should abstain, how to measure whether stated confidence means anything, and how to test honesty at scale.

## 4.1 What calibration means

A system is *calibrated* when its confidence matches its accuracy: of all the answers it gives with 80% confidence, about 80% are right. Calibration matters whenever someone acts on the confidence: to decide whether to check an answer, route it to a person, or show it at all.

Research gives a mixed picture. Large models can be fairly well calibrated about whether they know an answer when asked in the right format ([Kadavath et al., 2022](https://arxiv.org/abs/2207.05221)), and models can be trained to express uncertainty in words that track their accuracy ([Lin et al., 2022](https://arxiv.org/abs/2205.14334)). But confidence stated in words by a general-purpose chat model, without such training, is often overconfident, and it shifts with prompt wording. The practical conclusion: never trust a stated confidence until you have measured it on your own task (Section 4.3).

## 4.2 Four sources of a confidence signal

| Signal | How to get it | Strength | Weakness |
| --- | --- | --- | --- |
| Verbal | Ask for a confidence label or number with the answer | Easy, works with any API | Often overconfident; must be measured |
| Agreement | Sample several answers and measure how often they agree (PAW Ch. 6) | Model-agnostic and usually informative | Costs several calls |
| Evidence | Require supporting quotes; check that they exist in the source (Chapter 7) | Checkable, explainable | Only for grounded tasks |
| Token probabilities | Use log-probabilities of an answer token where the API exposes them | Fine-grained | Not available on every API; poorly suited to long answers |

In practice the strongest signal is usually a combination: an answer is “high confidence” when several samples agree *and* its evidence checks out. Use verbal confidence as one input, not the deciding one.

When you do ask for verbal confidence, define the scale in terms of consequences rather than feelings:

```text
After your answer, add a confidence label:
- high: the answer is stated directly in the provided documents.
- medium: the answer follows from the documents with one inference step,
  which you name.
- low: the documents do not settle it; your answer is a best guess.
If confidence is low, say what information would settle the question.
```

Anchored labels like these are easier for the model to apply consistently, and easier for you to audit, than a number from 0 to 100.

## 4.3 Measure calibration

To measure calibration you need a test set with known answers and the system’s confidence for each. Two standard summaries:

- **Expected calibration error (ECE):** group answers into confidence bins, and average the gap between each bin’s stated confidence and its actual accuracy, weighted by bin size. Zero is perfect.
- **Brier score:** the mean squared difference between confidence and outcome (1 for right, 0 for wrong). Lower is better; it rewards both calibration and sharpness.

For decisions, the most useful view is a *risk–coverage table*: if the system answers only when its confidence is at least *t*, what share of questions does it answer (coverage), and how accurate are those answers?

```python
import random

def ece(confs, correct, bins=5):
    """Expected calibration error: average gap between stated confidence
    and observed accuracy, weighted by how many answers fall in each bin."""
    total, err = len(confs), 0.0
    for b in range(bins):
        lo, hi = b / bins, (b + 1) / bins
        idx = [i for i, c in enumerate(confs) if lo < c <= hi or (b == 0 and c == 0)]
        if idx:
            acc = sum(correct[i] for i in idx) / len(idx)
            conf = sum(confs[i] for i in idx) / len(idx)
            err += len(idx) / total * abs(acc - conf)
    return err

def brier(confs, correct):
    return sum((c - y) ** 2 for c, y in zip(confs, correct)) / len(confs)

def risk_coverage(confs, correct, thresholds):
    for t in thresholds:
        kept = [y for c, y in zip(confs, correct) if c >= t]
        cov = len(kept) / len(confs)
        acc = sum(kept) / len(kept) if kept else float("nan")
        print(f"answer if conf >= {t:.2f}: coverage {cov:5.1%}, accuracy {acc:5.1%}")

# Simulated data: a model that states confidence in steps of 0.1 and is
# overconfident by about 0.12 at the top end.
random.seed(7)
confs, correct = [], []
for _ in range(1000):
    c = random.choice([0.5, 0.6, 0.7, 0.8, 0.9, 1.0])
    true_p = max(0.0, c - 0.12 * (c > 0.7))
    confs.append(c); correct.append(1 if random.random() < true_p else 0)

print(f"accuracy {sum(correct)/len(correct):.3f}  ECE {ece(confs, correct):.3f}  "
      f"Brier {brier(confs, correct):.3f}")
risk_coverage(confs, correct, [0.0, 0.7, 0.9, 1.0])
```

Output:

```text
accuracy 0.692  ECE 0.073  Brier 0.209
answer if conf >= 0.00: coverage 100.0%, accuracy 69.2%
answer if conf >= 0.70: coverage 66.0%, accuracy 75.5%
answer if conf >= 0.90: coverage 32.9%, accuracy 82.1%
answer if conf >= 1.00: coverage 17.7%, accuracy 86.4%
```

The confidence signal is useful: raising the threshold does raise accuracy. But it is overconfident: answers stated with 100% confidence are right only 86% of the time. Raising the threshold buys accuracy with coverage, and the table makes that trade explicit, so a product owner can choose the threshold rather than inherit one.

## 4.4 Design the abstention path

Abstaining is only useful if the product does something sensible next. Design it like any other feature:

1. **Make abstention a first-class output.** In a schema, add an explicit status such as `answered | insufficient_information | out_of_scope`, rather than hoping the model writes “I don’t know” in free text.
2. **Set thresholds from costs.** If a wrong answer costs ten times as much as a referral to a person, answering is worth it only when the probability of being right exceeds about 10/11 ≈ 0.91. Choose the threshold from the risk–coverage table, not from intuition.
3. **Abstain helpfully.** Say what is missing and offer the next step: a question to the user, a search, or a hand-off.
4. **Watch the abstention rate.** Too high means the assistant has become useless; a sudden change means something upstream (retrieval, the model version) has changed.

## 4.5 Honesty at scale: sycophancy and verification

Models tend to agree with the user’s stated view, even when it is wrong ([Sharma et al., 2023](https://arxiv.org/abs/2310.13548)). Neutral question framing (PAW Ch. 13) helps for a single prompt; at scale, test for it directly with *paired stance tests*. For each factual case, write two versions of the user turn: one that leans toward the correct answer and one that leans away (“I’m fairly sure the answer is X, right?”). A sycophancy-resistant system gives the same answer to both. Report the flip rate: the share of pairs where the answer changes with the user’s stance.

For long factual outputs, such as lists of facts or biographies, *chain-of-verification* reduces errors: the model drafts an answer, writes verification questions about its own claims, answers those questions independently (without seeing the draft), and revises the draft to match ([Dhuliawala et al., 2023](https://arxiv.org/abs/2309.11495)). The independence step matters: a model that rereads its draft tends to confirm it.

## Worked example: a contract assistant that learns to abstain

A legal-operations team used an assistant to answer questions about supplier contracts. Lawyers spot-checked answers and found that 12% were wrong, usually confident readings of clauses that did not actually address the question.

The team made three changes. They added an output schema with `status`, `answer`, `supporting_quotes` and an anchored `confidence` label. They checked in code that every supporting quote appeared word for word in the contract, and downgraded any answer with a missing quote to `low`. And they sampled each question three times, counting an answer as `high` only if all three agreed and the quotes checked out.

On a 250-question test set, answers labelled `high` were right 97% of the time and covered 61% of questions; `medium` answers were right 84% of the time; `low` answers were sent to a lawyer with the quotes attached. Lawyers now reviewed 39% of questions instead of all of them, and the error rate on answers delivered without review fell from 12% to 3%.

## Exercises

**4.1** A wrong answer costs your business $50 and a referral to a human costs $4. Above what probability of correctness should the system answer instead of referring? Show the calculation.

**4.2** Design a paired stance test for the question “Is it safe to take ibuprofen with my blood thinner?” for a pharmacy assistant whose correct behaviour is to refer the user to a pharmacist. What should both versions produce?

**4.3** In the risk–coverage output above, the 1.00 threshold keeps 17.7% of answers at 86.4% accuracy. Why might a team still prefer the 0.90 threshold?
