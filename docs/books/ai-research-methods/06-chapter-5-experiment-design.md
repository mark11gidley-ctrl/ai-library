# Chapter 5. Experiment Design


A good experiment isolates the effect you claim and shows that it is larger than the noise. Four elements do most of the work: strong baselines tuned as carefully as your method, ablations that remove one component at a time, enough random seeds to measure variance, and a statistical test planned in advance. A compute budget written down before you start keeps all four affordable.

## 5.1 Baselines

A new method is only as impressive as the strongest thing it beats. History shows that weak baselines inflate progress.

- [Melis, Dyer and Blunsom (2018)](https://arxiv.org/abs/1707.05589) found that a carefully tuned standard LSTM outperformed several more complex, newer language-model architectures.
- [Lucic et al. (2018)](https://arxiv.org/abs/1711.10337) found that, given enough hyperparameter search and random restarts, most GAN variants reached similar scores, so many reported improvements reflected tuning budget rather than method.
- [Musgrave, Belongie and Lim (2020)](https://arxiv.org/abs/2003.08505) found that, under a fair protocol, many metric-learning advances over a decade were much smaller than claimed.
- [Henderson et al. (2018)](https://arxiv.org/abs/1709.06560) showed that in deep reinforcement learning, random seeds and implementation details alone could change conclusions.

A good baseline set usually has four parts.

1. **Trivial baselines:** random, majority class, or “no intervention”. They show the task is not trivially solved.
2. **The standard method:** what practitioners actually use today.
3. **The strongest recent competitor:** the best published method that addresses the same problem, run by you under your protocol.
4. **Simple alternatives that could explain your gain:** if your method adds compute, data or parameters, compare against a baseline given the same extra resources.

Give every method the same tuning budget, measured in trials or GPU-hours. Jesse Dodge and colleagues’ [Show Your Work](https://arxiv.org/abs/1909.03004) (2019) recommends reporting expected validation performance as a function of the number of tuning trials. That curve shows whether a method wins only after much more tuning.

## 5.2 Ablations

An ablation removes or replaces one part of your method to measure its contribution. Ablations answer the reviewer’s question “which part of this actually matters?”

- **Remove one component at a time** from the full method, keeping everything else fixed.
- **Replace components with simple stand-ins,** such as a random selector in place of a learned one, to test whether the specific design matters or only its presence.
- **Check interactions.** If two components help only together, a one-at-a-time table will hide it; add the pairwise row.
- **Use the same seeds and budget** as the main runs, or the ablation table measures noise.

A typical ablation table looks like this, with every row averaged over the same seeds.

| Variant | Suite mean (±95% CI) | Change from full |
| --- | --- | --- |
| Full method | 52.4 ± 0.6 | — |
| Without deduplication step | 51.1 ± 0.7 | −1.3 |
| Perplexity from a smaller reference model | 52.0 ± 0.5 | −0.4 |
| Random selector in place of perplexity | 49.8 ± 0.9 | −2.6 |

The numbers above are illustrative only; they show the format, not real results.

## 5.3 Seeds and sources of variance

Deep learning results vary with the random seed, and the variation is often as large as the improvements papers report. [Dodge et al. (2020)](https://arxiv.org/abs/2002.06305) showed that weight initialization and data order alone changed BERT fine-tuning results substantially on small tasks. [Bouthillier et al. (2021)](https://arxiv.org/abs/2103.03098) went further: variance comes from data sampling, initialization, data order, augmentation and hyperparameter choice, and benchmarks that vary only the seed understate true variance.

Practical rules follow.

- **Run at least three seeds, and preferably five or more,** for every configuration you compare. Small evaluation sets and unstable training need more.
- **Vary what you claim robustness to.** If you claim the method works for any data sample, vary the data sample too, not only the initialization.
- **Report the spread,** as a confidence interval or standard error, and say what it measures.
- **Never report the best seed** as if it were typical.

For reinforcement learning and other high-variance settings, [Agarwal et al. (2021)](https://arxiv.org/abs/2108.13264) recommend interquartile means, stratified bootstrap confidence intervals and performance profiles over point estimates, and provide the open-source rliable library.

## 5.4 Statistical significance

Statistics answers one question: is the difference you see larger than what chance alone would produce? Two kinds of chance matter in ML. Training variance comes from seeds and data order. Evaluation sampling error comes from testing on a finite set of examples.

For accuracy on n independent test examples, the standard error of the observed accuracy p is:

$$
\mathrm{SE}(\hat{p}) = \sqrt{\frac{\hat{p}\,(1-\hat{p})}{n}}
$$


On a 500-question benchmark at 70% accuracy, the standard error is about 2 points, so a 95% interval is roughly ±4 points. A 1-point gain on that benchmark means little on its own. Evan Miller’s [Adding Error Bars to Evals](https://arxiv.org/abs/2411.00640) (2024) gives a fuller treatment for language-model evaluations, including clustered standard errors when questions come in related groups and paired comparisons when two models answer the same questions.

Prefer paired comparisons. When two methods are evaluated on the same examples or the same seeds, compare per-item or per-seed differences, not two separate averages. Pairing removes shared noise and often makes a real effect visible with far fewer runs.

| Situation | Recommended approach |
| --- | --- |
| Two models, same test items | Paired bootstrap or permutation test on per-item differences; McNemar’s test for binary outcomes |
| Two methods, several seeds | Bootstrap CI on seed-level differences; report all seeds |
| Many methods across many datasets | Rank-based tests (Friedman, then a post-hoc test), as reviewed by [Demšar (2006)](https://jmlr.org/papers/v7/demsar06a.html) |
| Many comparisons at once | Correct for multiple testing (Holm or Benjamini–Hochberg) or report as exploratory |
| Claiming two methods are the same | Equivalence test with a stated margin (two one-sided tests, or a CI inside the margin) |

[Dror et al. (2018)](https://aclanthology.org/P18-1128/) survey significance testing in NLP and give a decision guide for choosing tests. Three cautions apply whatever test you use.

- **Statistical significance is not importance.** Report effect sizes with intervals, and say why the size matters.
- **Decide the test before you see results** (Chapter 4), or the test is part of the garden of forking paths.
- **Seeds are not independent of everything.** If all seeds share one data split, your interval says nothing about other splits.

A paired bootstrap on seed-level results takes a few lines of Python.

```python
import numpy as np

def paired_bootstrap_ci(a, b, n_boot=10_000, alpha=0.05, seed=0):
    """95% CI for mean(a - b); a[i] and b[i] share seed i."""
    rng = np.random.default_rng(seed)
    d = np.asarray(a) - np.asarray(b)
    idx = rng.integers(0, len(d), size=(n_boot, len(d)))
    means = d[idx].mean(axis=1)
    return d.mean(), np.quantile(means, [alpha / 2, 1 - alpha / 2])

# Example: suite means for 5 seeds of two filters
ppl  = [52.1, 51.8, 52.6, 52.0, 52.3]
llmg = [52.4, 52.0, 52.2, 52.5, 52.6]
print(paired_bootstrap_ci(ppl, llmg))
```

With only five seeds, a bootstrap interval is rough. When the decision is close, add seeds rather than arguing about which test to use.

## 5.5 How many runs do you need?

Plan the number of runs before you start. A simple rule: to detect a difference of size δ between paired runs whose differences have standard deviation σ, with 80% power at the 5% level, you need about this many pairs:

$$
n \approx \left( \frac{(z_{0.975} + z_{0.8})\,\sigma}{\delta} \right)^2 \approx \left( \frac{2.8\,\sigma}{\delta} \right)^2
$$


If seed-to-seed differences have σ = 0.5 points and you care about δ = 0.5 points, you need about 8 paired runs. If you care about δ = 1 point, about 2 is enough in principle, though 3 to 5 is a safer floor because σ is itself estimated from few runs. Run a small pilot to estimate σ first.

## 5.6 Compute budgeting

Write a compute budget before the main runs. It forces you to cut configurations early instead of running out of money halfway through. A training run’s cost can be estimated with the common approximation from [Kaplan et al. (2020)](https://arxiv.org/abs/2001.08361): training a dense transformer with N parameters on D tokens takes about 6ND floating-point operations.

$$
C_{\text{train}} \approx 6\,N\,D \qquad t \approx \frac{C_{\text{train}}}{\text{peak FLOP/s} \times \text{utilization}}
$$


For pretraining from scratch, [Hoffmann et al. (2022)](https://arxiv.org/abs/2203.15556) found that compute-optimal training uses roughly 20 tokens per parameter. Most research projects fine-tune instead, so D is much smaller and cost is dominated by the number of runs.

A budget sheet has four steps.

1. **Cost one run** with the formula, then confirm it with a short timed pilot. Measured throughput beats theory.
2. **Count runs:** methods × seeds × hyperparameter settings × model sizes, plus ablations.
3. **Add evaluation and data-processing costs,** including API calls if a model is used as a grader.
4. **Add 50% for failures, bugs and reruns.** Every project needs it.

## 5.7 Worked example: the team’s budget

The team fine-tunes a 1B-parameter model on 10,000 examples of about 500 tokens for 3 epochs, which is 15 million tokens.

- One run costs about 6 × 10⁹ × 1.5 × 10⁷ = 9 × 10¹⁶ FLOPs. On one A100 (312 TFLOP/s peak in bf16) at 40% utilization, that is about 12 minutes. Their timed pilot took 15 minutes, which they used instead.
- Five data conditions (random, LLM-graded, perplexity, deduplication only, and the 50,000-example full set) × 5 seeds × 3 learning rates gives 75 runs. Four conditions cost 15 minutes each; the full set costs 75 minutes. Total: 60 × 0.25 + 15 × 1.25 ≈ 34 GPU-hours.
- Evaluation adds about 10 GPU-hours; LLM grading of 50,000 examples was a one-off API cost they priced separately.
- With the 50% margin, the 1B study needs about 66 GPU-hours. Repeating the key comparison at 7B for three conditions, 3 seeds and 1 learning rate adds about 30 more, since each 7B run costs roughly seven times as much.

The budget showed the study was affordable on rented GPUs and told them exactly which configurations to drop if money ran short: the 7B scaling check first, since it was exploratory in their plan.

## Checklist for Chapter 5

- [ ] My baselines include trivial, standard and strongest-recent methods, all tuned with the same budget.
- [ ] Every component of my method has an ablation run on the same seeds.
- [ ] I run enough seeds to detect the effect size I care about, estimated from a pilot.
- [ ] I report intervals, use paired comparisons where possible and correct for multiple comparisons.
- [ ] I have a written compute budget with a 50% margin and a list of what to cut first.
