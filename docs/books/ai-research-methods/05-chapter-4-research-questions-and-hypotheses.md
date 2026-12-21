# Chapter 4. Research Questions and Hypotheses


A research question becomes testable only when you can name the result that would prove you wrong. Writing hypotheses before running experiments protects you from the most common failure in empirical ML: finding a pattern after the fact and presenting it as if you had predicted it.

## 4.1 From topic to testable prediction

Each step narrows the one before it. Work down the chain on paper before writing code.

1. **Topic:** data selection for instruction tuning.
2. **Question:** Do cheap filters work as well as costly selectors?
3. **Hypothesis:** A perplexity-based filter gives instruction-tuned models within one point of an LLM-graded filter, at equal data size and tuning budget.
4. **Prediction:** On a fixed evaluation suite, the mean score difference across five seeds will be smaller than one point, with a 95% confidence interval that excludes a two-point gap.
5. **Test:** Train both, evaluate both, compute the interval.

The hypothesis names the comparison, the conditions and the size of effect that matters. The prediction names the measurement and the decision rule. Without them, any result can be read as support.

## 4.2 Kinds of hypotheses in ML

| Kind | Form | Example |
| --- | --- | --- |
| Comparative | Method A beats B on task T under conditions C | A filtered set beats the full set at equal training steps |
| Equivalence | A and B differ by less than a margin that matters | Cheap and costly filters are within one point |
| Scaling | An effect grows, shrinks or holds as size changes | The filter’s benefit shrinks as model size grows |
| Mechanistic | X causes Y through Z | The filter helps by removing near-duplicate examples |
| Existence | A behavior can occur | Models can memorize a test set seen once in pretraining |

Equivalence hypotheses deserve special attention. Showing that two methods perform the same needs a stated margin and enough runs to detect a gap of that size; “no significant difference” with three seeds proves nothing. Chapter 5 shows how to plan for this.

## 4.3 Making a hypothesis falsifiable

Karl Popper argued that a scientific claim must say what observations would refute it. In ML terms, check your hypothesis against four tests.

- **It names a measurable outcome.** “Better reasoning” is not measurable until you name the benchmark, metric and split.
- **It names a size.** “Improves accuracy” is true of a 0.01-point gain. Say what gain matters and why.
- **It names the conditions.** Model family, scale, data and budget all limit where a claim holds.
- **It could fail.** Write down the result that would count against it before you see any results.

## 4.4 Confirmatory and exploratory work

Both kinds of work are legitimate. The problem is mixing them up. Exploratory work looks for patterns and generates hypotheses. Confirmatory work tests hypotheses stated in advance, on data not used to form them.

Andrew Gelman and Eric Loken called the hidden danger the [garden of forking paths](https://www.americanscientist.org/node/3579) (2014). Even without deliberate cheating, a researcher makes many small choices after seeing data: which metric, which checkpoint, which subset, which seed. Each choice is reasonable, but together they make chance findings look real. Norbert Kerr named the related habit of presenting post-hoc hypotheses as if they were planned [HARKing](https://doi.org/10.1207/s15327957pspr0203_4), hypothesizing after the results are known (1998).

Three habits keep the two apart.

- **Write a short pre-analysis plan.** Before the main runs, record the hypotheses, metrics, baselines, number of seeds, checkpoint rule and statistical test. A dated file in your repository is enough.
- **Hold out a final test set you touch once.** Do all development on validation data.
- **Label findings honestly.** In the paper, separate “we predicted” from “we observed”. Exploratory findings are valuable when they are called exploratory.

Formal pre-registration, where a plan is reviewed before results exist, is common in psychology and medicine and rare in ML. Even an informal, dated plan makes your paper more credible and your rebuttal easier.

## 4.5 Worked example: a pre-analysis plan

The running-example team wrote this one-page plan before their main runs and committed it to their repository.

```markdown
# Pre-analysis plan, version 1 (dated before main runs)

H1 (equivalence): Perplexity filter (PPL) is within 1.0 point of LLM-graded
filter (LLMG) on the mean of the evaluation suite, at 10k examples, 1B model.
H2 (comparative): Both filters beat random 10k subsets by at least 1.0 point.
H3 (scaling, exploratory): The PPL-LLMG gap changes between 1B and 7B.

Metrics: suite mean (fixed list of tasks), per-task scores reported.
Baselines: full data; random subset (5 draws); LLMG; PPL; deduplication only.
Seeds: 5 training seeds per configuration.
Checkpoint rule: final checkpoint, no selection on test.
Tuning: same learning-rate sweep (3 values) for every method, chosen on validation.
Test: paired bootstrap 95% CI on seed-level differences (Chapter 5).
Decision: H1 supported if the CI lies inside [-1.0, +1.0].
Anything not listed here is reported as exploratory.
```

The plan cost an afternoon. When a reviewer later asked whether the 7B result had been cherry-picked, the team pointed to the dated file.

## Checklist for Chapter 4

- [ ] My hypothesis names the comparison, the conditions and the effect size that matters.
- [ ] I have written down the result that would count against it.
- [ ] I have a dated pre-analysis plan with metrics, seeds, baselines and the test.
- [ ] My test set is untouched until the final evaluation.
- [ ] The paper will label exploratory findings as exploratory.
