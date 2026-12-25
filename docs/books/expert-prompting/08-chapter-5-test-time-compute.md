# Chapter 5: Test-time compute


A model that is right 60% of the time on a question can often be made right more often by asking it several times and choosing well among the answers. This is the cheapest kind of capability you can buy: no training, no new model, just more inference. But the returns depend on two quantities that practitioners often confuse, and on whether the model's errors are independent. This chapter gives you the arithmetic. It builds on the generator-verifier economics in AP Ch. 6 and goes further into why the returns flatten and sometimes reverse.

## 5.1 Coverage and selection

Every repeated-sampling method has two stages: generate *n* candidates, then select one. Their quality is measured separately.

- **Coverage** (pass@n) is the chance that at least one candidate is correct. [Brown et al. (2024)](https://arxiv.org/abs/2407.21787) found that coverage rises steadily with *n*, often log-linearly. On SWE-bench Lite, one model's coverage rose from 15.9% with one sample to 56% with 250 samples.
- **Selection accuracy** is the chance that the method picks a correct candidate. It can never exceed coverage, and in practice it falls well short when no perfect verifier exists.

High coverage is only valuable if you can select. In domains with an automatic checker, such as unit tests for code, a proof checker or an exact numeric answer, selection approaches coverage and repeated sampling is extraordinarily effective. In domains without one, such as advice, summaries or open questions, selection is the bottleneck, and the gap between coverage and selection is where the engineering effort belongs.

## 5.2 Majority voting and correlated errors

Self-consistency ([Wang et al., 2022](https://arxiv.org/abs/2203.11171)) samples several reasoning paths and returns the most common final answer. On GSM8K it improved chain-of-thought accuracy by 17.9 points. The intuition is Condorcet's jury theorem: if each vote is right with probability above one half and votes are independent, the majority becomes reliable as votes are added.

Neither condition holds uniformly. Per-question accuracy varies, and errors cluster on attractive wrong answers. The listing simulates a test set with easy, medium and hard questions, where wrong samples favour one plausible wrong answer.

```python
import random

def majority_correct(p, n, trials=4000, seed=42):
    """Chance that the majority answer of n samples is correct. Each sample is
    right with probability p; wrong samples favour one 'attractive' wrong
    answer (60% of errors), as real errors tend to, and spread the rest."""
    rng = random.Random(seed)
    wins = 0
    for _ in range(trials):
        votes = [0, 0, 0, 0]                          # index 0 = correct answer
        for _ in range(n):
            if rng.random() < p:
                votes[0] += 1
            else:
                votes[1 if rng.random() < 0.6 else rng.randint(2, 3)] += 1
        best = max(votes)
        wins += rng.choice([i for i, v in enumerate(votes) if v == best]) == 0
    return wins / trials

# Single-sample accuracy for three kinds of question in a 100-question test set.
groups = {"easy": (0.90, 50), "medium": (0.55, 30), "hard": (0.30, 20)}
print(" n   easy  medium  hard   whole set")
for n in (1, 5, 15, 45):
    acc = {g: majority_correct(p, n) for g, (p, _) in groups.items()}
    whole = sum(acc[g] * k for g, (_, k) in groups.items()) / 100
    print(f"{n:2d}   {acc['easy']:.2f}   {acc['medium']:.2f}   {acc['hard']:.2f}   {whole:.3f}")
```

Output:

```text
 n   easy  medium  hard   whole set
 1   0.90   0.57   0.31   0.684
 5   1.00   0.72   0.30   0.774
15   1.00   0.89   0.28   0.823
45   1.00   0.98   0.18   0.831
```

Three patterns appear, and you will see all three in real data:

1. **Easy questions saturate quickly.** By five samples they are always right. Extra samples are wasted on them.
2. **Medium questions benefit most.** They climb from 57% to 98%. This is where voting earns its cost.
3. **Hard questions get worse.** When the attractive wrong answer is more likely than the right one, voting amplifies the error: accuracy falls from 31% to 18% as *n* grows.

The whole-set curve flattens at about 83%, far below 100%, because it is capped by the share of questions where the correct answer is the model's most likely answer. Voting cannot fix questions the model is systematically wrong about; it only removes noise. That leads to a practical rule: **use the vote distribution as a signal.** A 9-to-1 vote is a confident answer; a 4-3-3 split marks a question for a stronger model, retrieval or a person (Chapter 6).

## 5.3 Best-of-n with a verifier

When answers are not directly comparable, a verifier scores each candidate and the highest-scoring one wins. [Cobbe et al. (2021)](https://arxiv.org/abs/2110.14168) trained verifiers for math word problems and found that selecting the top-ranked of many solutions markedly improved accuracy. [Lightman et al. (2023)](https://arxiv.org/abs/2305.20050) compared outcome supervision (scoring only the final answer) with process supervision (scoring each step) and found process-supervised verifiers substantially better on MATH, solving 78% of a representative subset.

A verifier is itself imperfect, and best-of-n has an awkward property: the more candidates you draw, the more chances a wrong answer has to fool the verifier. The listing models a verifier that usually scores correct answers higher, but that rates a small share of wrong answers, 3%, as more convincing than typical correct ones.

```python
import random

def best_of_n(n, p_correct, trials=20000, seed=1):
    """Pick the highest-scoring of n samples using an imperfect verifier.
    Correct answers score ~N(1.5, 1); ordinary wrong answers ~N(0, 1); and 3% of
    wrong answers are 'verifier-fooling' (look right, score ~N(2.5, 1))."""
    rng = random.Random(seed)
    wins = 0
    for _ in range(trials):
        best_score, best_ok = float("-inf"), False
        for _ in range(n):
            ok = rng.random() < p_correct
            if ok:
                s = rng.gauss(1.5, 1)
            elif rng.random() < 0.03:
                s = rng.gauss(2.5, 1)
            else:
                s = rng.gauss(0.0, 1)
            if s > best_score:
                best_score, best_ok = s, ok
        wins += best_ok
    return wins / trials

def coverage(n, p):                      # pass@n: at least one correct sample
    return 1 - (1 - p) ** n

p = 0.4
print("  n  coverage  best-of-n")
for n in (1, 4, 16, 64, 256):
    print(f"{n:3d}   {coverage(n, p):.3f}     {best_of_n(n, p):.3f}")
```

Output:

```text
  n  coverage  best-of-n
  1   0.400     0.399
  4   0.870     0.703
 16   1.000     0.817
 64   1.000     0.782
256   1.000     0.700
```

Coverage reaches 100% by 16 samples. Best-of-n peaks around 16 at 82% and then *declines*, to 70% at 256 samples, because with many samples a verifier-fooling wrong answer is almost always present and outranks the correct ones. This is reward hacking at inference time, and it is why more sampling against a learned judge is not free improvement. Three defences:

- **Find the peak empirically** and cap *n* there, on a held-out set.
- **Combine signals.** Vote among the top-*k* by verifier score, or require agreement between two different verifiers, so that one verifier's blind spot is not decisive.
- **Make the verifier stronger where it is weak.** Collect the cases where best-of-n chose a wrong answer, and use them to improve the verifier's rubric or training.

## 5.4 Choosing a strategy

| Situation | Best strategy | Why |
| --- | --- | --- |
| Exact checker available (tests, solver, exact answer) | Sample many, select by the checker | Selection approaches coverage |
| Short answers, comparable (numbers, labels, entities) | Majority vote; use the vote split as confidence | Cheap, no verifier needed |
| Long answers, a good learned verifier | Best-of-n with *n* capped at the measured peak | Avoid verifier hacking |
| Long answers, no good verifier | One careful sample at higher reasoning effort; or a pairwise judge over two or three candidates | Large *n* adds cost without reliable selection |
| Hard questions with consistent errors | Do not vote; route to a stronger model, retrieval or a person | Voting amplifies systematic errors |

Always compare strategies at **matched compute**. Sampling 16 times at low effort, sampling once at high effort, and asking a larger model once can cost similar amounts. Snell et al. (Section 4.3) found the best choice depends on difficulty; your measurement should too.

## Worked example: unit conversions in a lab assistant

A laboratory assistant answers questions involving dosage and unit conversions. Single-sample accuracy is 88%; errors are unacceptable.

- **Look for a checker.** Conversions can be verified exactly by code. The team changes the design: the model writes the conversion as a small expression, code evaluates it, and the model's prose must quote the computed value (AP Ch. 1: fix it in code).
- **Sample where the checker cannot reach.** For the remaining step, deciding which quantities to convert, they sample five times and vote on the extracted set of conversions.
- **Use the split.** When fewer than four of five samples agree (about 6% of questions), the assistant shows the candidate interpretations and asks the scientist to confirm.
- **Result.** On 500 held-out questions, accuracy on answered questions rises to 99.4%, with 6% routed to confirmation. Five samples per question cost less than one call to the largest model, which reached 94% alone.

The numbers are illustrative; the order of preference (exact checker, then voting, then asking) is the transferable part.

## Exercises

**5.1** Coverage at *n* = 16 is 100% in the Section 5.3 listing, but best-of-n is 82%. Explain the gap in one sentence and name two ways to narrow it.

**5.2** In the Section 5.2 listing, change the share of errors going to the attractive wrong answer from 0.6 to 0.34 (roughly even across the three wrong answers). Predict, then check, what happens to the hard questions as *n* grows.

**5.3** Your product has no automatic checker and no trained verifier. A colleague proposes best-of-32 with the same model acting as judge. Using Section 5.3 and Chapter 13's material on judge bias, list the risks and propose a cheaper, safer alternative.
