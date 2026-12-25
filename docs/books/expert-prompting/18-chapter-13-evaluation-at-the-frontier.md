# Chapter 13: Evaluation at the frontier


AP Ch. 11 made evaluation statistically sound: confidence intervals, paired comparisons, repeated runs and checking a judge against people. This chapter covers the harder problems that appear as systems get better. Outputs become long and open-ended, so judges replace exact checks; judges have systematic biases that a simple agreement score misses; comparisons among many systems need a rating model; and public benchmarks leak into training data. Each problem has a known remedy, and an expert applies them by default.

## 13.1 What we know about model judges

Using a strong model to grade outputs is now standard, and the evidence on its reliability is mixed in specific, predictable ways.

- **Agreement is often good on average.** [Zheng et al. (2023)](https://arxiv.org/abs/2306.05685) found that strong judges such as GPT-4 agreed with human preferences over 80% of the time, about the level at which humans agree with each other.
- **Position bias.** The same paper documented a preference for answers in a particular position. [Wang et al. (2023)](https://arxiv.org/abs/2305.17926) showed how large it could be: with ChatGPT as judge, Vicuna-13B could be made to win 66 of 80 comparisons against ChatGPT simply by ordering the answers favourably. They proposed calibration strategies including *balanced position calibration*, which scores every pair in both orders.
- **Verbosity bias.** Judges tend to prefer longer answers. [Dubois et al. (2024)](https://arxiv.org/abs/2404.04475) built a length-controlled version of AlpacaEval that adjusts for output length; it was more robust to changes in verbosity and raised its Spearman correlation with Chatbot Arena rankings from 0.94 to 0.98.
- **Self-preference.** [Panickssery et al. (2024)](https://arxiv.org/abs/2404.13076) found that models can recognise their own outputs better than chance and that stronger self-recognition went with stronger self-preference. A judge from the same family as the system under test is not neutral.

None of these makes judges useless. They make an unexamined judge dangerous, because its biases are systematic: they do not average out with more data, they accumulate.

## 13.2 Engineering a judge

A production judge is a prompted system and gets the same engineering as any other (AP Ch. 11 covers measuring agreement):

1. **Prefer pairwise comparison to absolute scores** for close decisions; people and models are both more consistent at "which is better" than at "rate from 1 to 10".
2. **Score both orders** and count a win only when the judge prefers the same answer both ways; treat disagreement as a tie.
3. **Control for length.** Either instruct and test the judge to ignore length, cap lengths, or adjust statistically as length-controlled AlpacaEval does.
4. **Use a rubric of checkable criteria** rather than "overall quality": "states the refund amount", "cites the policy section", "no unsupported claims". Criteria can be scored separately and audited.
5. **Give the judge a reference** where one exists: a gold answer, the source documents, or the specification (Chapter 9).
6. **Use a judge from a different model family** from the systems being compared, or an ensemble of judges from several families.
7. **Calibrate against people regularly**, on fresh samples, and track agreement over time; judge drift after a model update is a silent failure.

## 13.3 From pairwise preferences to ratings

To rank several systems or prompt versions from pairwise judgements, fit a rating model. The Bradley-Terry model gives each system a strength, and the probability that one beats another depends on the difference in strength. Chatbot Arena ranks models this way from crowdsourced human votes, over 240,000 at the time of its paper ([Chiang et al., 2024](https://arxiv.org/abs/2403.04132)).

The listing simulates a judge with position bias comparing four systems, measures the bias, and fits Bradley-Terry strengths from comparisons run in one order and in both orders.

```python
import math, random

rng = random.Random(4)
TRUE = {"A": 0.0, "B": 0.4, "C": 0.8, "D": 0.9}   # true Bradley-Terry strengths
POSITION_BIAS = 0.6                                # judge's extra pull toward the first answer

def judge(first, second):
    """Simulated pairwise judge: True if it prefers `first`."""
    logit = TRUE[first] - TRUE[second] + POSITION_BIAS
    return rng.random() < 1 / (1 + math.exp(-logit))

def collect(both_orders, n=300):
    wins = {(a, b): 0 for a in TRUE for b in TRUE if a != b}
    first_wins = shown = 0
    systems = list(TRUE)
    for _ in range(n):
        a, b = rng.sample(systems, 2)
        orders = [(a, b), (b, a)] if both_orders else [(a, b)]
        for x, y in orders:
            winner = x if judge(x, y) else y
            loser = y if winner == x else x
            wins[winner, loser] += 1
            first_wins += winner == x
            shown += 1
    return wins, first_wins / shown

def bradley_terry(wins, iters=200):
    """Fit strengths with the standard minorise-maximise updates."""
    p = {s: 1.0 for s in TRUE}
    for _ in range(iters):
        new = {}
        for i in TRUE:
            w = sum(wins[i, j] for j in TRUE if j != i)
            d = sum((wins[i, j] + wins[j, i]) / (p[i] + p[j]) for j in TRUE if j != i)
            new[i] = w / d
        g = math.exp(sum(math.log(v) for v in new.values()) / len(new))
        p = {s: v / g for s, v in new.items()}
    return {s: round(math.log(v), 2) for s, v in p.items()}

for both in (False, True):
    wins, first_rate = collect(both)
    label = "both orders" if both else "one order  "
    ranking = sorted(bradley_terry(wins).items(), key=lambda kv: -kv[1])
    print(f"{label}: first-position win rate {first_rate:.2f}; fitted strengths {ranking}")
print("true strengths:", sorted(TRUE.items(), key=lambda kv: -kv[1]))
```

Output:

```text
one order  : first-position win rate 0.60; fitted strengths [('D', 0.32), ('B', 0.16), ('C', 0.05), ('A', -0.53)]
both orders: first-position win rate 0.61; fitted strengths [('D', 0.42), ('C', 0.33), ('B', -0.05), ('A', -0.7)]
true strengths: [('D', 0.9), ('C', 0.8), ('B', 0.4), ('A', 0.0)]
```

The first-position win rate of about 0.60 is the bias made visible: with fair ordering it should be near 0.50, so measure it on every judge you deploy. With one order per comparison, the bias adds noise that the ranking cannot absorb, and B is placed above C. Scoring both orders recovers the true ranking. The fitted strengths are on a different scale from the true ones (they are centred, and noise compresses them); rankings and the gaps between neighbours are what to read. In practice, add confidence intervals by bootstrapping over comparisons, as Arena-style leaderboards do, before claiming that two close systems differ.

## 13.4 Contamination

A benchmark that appeared in a model's training data measures memory, not ability. Evidence that this matters:

- [Zhang et al. (2024)](https://arxiv.org/abs/2405.00332) wrote GSM1k, a new set of grade-school maths problems matched to GSM8K. Some model families scored up to 8% lower on it, and the size of the gap correlated with how likely a model was to generate GSM8K problems, suggesting partial memorisation; many frontier models showed little sign of overfitting.
- [Oren et al. (2023)](https://arxiv.org/abs/2310.17623) proposed a test that can prove contamination without access to training data: if a model assigns much higher likelihood to a benchmark's examples in their canonical order than in shuffled orders, it has probably seen the dataset. Applied to five public models, it found little evidence of widespread contamination.
- [Golchin and Surdeanu (2023)](https://arxiv.org/abs/2308.08493) detected contamination by prompting a model to complete partial benchmark instances and comparing the completions with the originals, matching expert judgements with 92 to 100% accuracy across seven datasets.

For your own evaluations the defences are simple and mostly about process: keep private test sets that never leave your systems; refresh them with new cases from production; write perturbed versions of public items (new numbers, names and wording) and compare scores; and be wary of any vendor or paper result on a public benchmark that is many years old.

## 13.5 When the task has no single right answer

For open-ended work, such as research summaries, plans, code reviews and agent runs, combine three kinds of evidence:

- **Checkable outcomes** wherever they exist: tests pass, the booking exists, the cited source says what the summary claims.
- **Rubric judgements** by model judges engineered as in Section 13.2, on criteria that matter to users.
- **Expert review** of a stratified sample, focused on the cases where judges disagree or confidence is low.

Report the three separately. A system that passes all its checkable outcomes but loses on expert review has a problem the judges are missing; one that wins on judges but fails outcomes is being flattered.

## Worked example: a leaderboard that rewarded length

A team ranks eight prompt variants for a research-assistant product with a single model judge scoring each answer from 1 to 10. The winner writes answers 70% longer than the original, and users of an early pilot complain about verbosity.

- **Measure the bias.** On 200 pairs of answers with equal expert ratings but different lengths, the judge prefers the longer answer 71% of the time.
- **Re-engineer the judge.** Switch to pairwise comparisons in both orders, with a rubric of five checkable criteria and an explicit instruction that length is not a criterion; use a judge from a different family from the system under test.
- **Re-rank.** Fit Bradley-Terry strengths with bootstrap intervals. The previous winner drops to fourth; the new top two are statistically tied, and the team picks the shorter.
- **Check against people.** On 150 fresh pairs, the new judge agrees with expert raters 84% of the time, against 69% for the old one.

The numbers are illustrative. The lesson is that a judge's bias becomes your product's bias unless you measure it.

## Exercises

**13.1** A judge prefers the answer shown first 58% of the time on pairs where experts rated the answers equal. What does this mean for an evaluation that showed each pair in one random order, and what would you change?

**13.2** In the Section 13.3 listing, set `POSITION_BIAS = 0`. Do the one-order and both-order rankings now agree? What does this tell you about when scoring both orders is essential?

**13.3** Your model scores 91% on a public benchmark released three years ago and 78% on 200 freshly written items of the same type. List three explanations and how you would tell them apart.
