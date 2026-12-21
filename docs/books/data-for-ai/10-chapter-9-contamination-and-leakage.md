# Chapter 9. Contamination and Leakage


An evaluation is only as honest as the wall between training and test data. *Leakage* is any path by which information about the test answers reaches the model during training; *contamination* is the large-model version, where benchmark items end up in a web-scale training corpus. Both produce scores that do not hold up in deployment.

## 9.1 How common the problem is

- [Kapoor and Narayanan (2023)](https://doi.org/10.1016/j.patter.2023.100804) found data leakage affecting at least 294 published papers across 17 scientific fields that used machine learning, often inflating results enough to reverse conclusions.
- [Zhang et al. (2024)](https://arxiv.org/abs/2405.00332) wrote GSM1k, a fresh set of grade-school math problems matched to GSM8K in style and difficulty. Several model families scored up to about 13 points lower on the new set, consistent with overfitting to the public benchmark; the strongest frontier models showed little or no gap.
- [Sainz et al. (2023)](https://arxiv.org/abs/2310.18018) showed that some models could reproduce test examples of popular NLP benchmarks verbatim.

## 9.2 Types of leakage in classic machine learning

| Type | What happens | Example | Fix |
| --- | --- | --- | --- |
| Target leakage | A feature encodes the label or is recorded after the outcome | “Antibiotics prescribed” used to predict infection | Check when each feature becomes available |
| Preprocessing leakage | Scaling, imputation or feature selection fit on all data | Normalizing with test-set means | Fit transforms inside each training fold only |
| Duplicate leakage | The same or near-same item in train and test | Reposted images, templated documents | Deduplicate across splits (Chapter 3) |
| Group leakage | Records from one person, device or document split across train and test | Ten scans per patient | Split by group |
| Temporal leakage | Training on data from after the prediction time | Random split of a time series | Split by time; train on past, test on future |

Group leakage is the easiest to miss. In this simulation, labels are random per patient, so no honest model can beat 50%:

```python
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import KFold, GroupKFold, cross_val_score

rng = np.random.default_rng(0)
patients, per = 100, 10
groups = np.repeat(np.arange(patients), per)
signature = rng.normal(size=(patients, 5))[groups]   # features identify the patient
X = signature + 0.1 * rng.normal(size=(patients * per, 5))
y = rng.integers(0, 2, patients)[groups]             # random label per patient
model = RandomForestClassifier(n_estimators=100, random_state=0)
print(cross_val_score(model, X, y, cv=KFold(5, shuffle=True, random_state=0)).mean())
print(cross_val_score(model, X, y, cv=GroupKFold(5), groups=groups).mean())
```

The random split reports 0.98 accuracy; the patient-grouped split reports 0.51. The model learned to recognize patients, not disease.

## 9.3 Contamination in large models

Web-scale corpora contain benchmark questions posted on forums, in GitHub repositories, in papers and in study guides, often with answers. Models trained on them can score well by recall rather than ability.

**Prevention during data preparation:**

- **N-gram overlap filtering.** GPT-3 removed training documents sharing 13-gram overlaps with evaluation sets ([Brown et al., 2020](https://arxiv.org/abs/2005.14165)). Shorter n catches more and removes more false positives; normalize case and punctuation first.
- **Canary strings.** Benchmarks such as BIG-bench embed a unique identifier in their files so that crawlers can filter them and auditors can test whether a model has seen them ([Srivastava et al., 2022](https://arxiv.org/abs/2206.04615)).
- **Decontaminate synthetic and fine-tuning data too.** Generators reproduce benchmark items they memorized.

```python
import re

def ngrams(text, n=8):
    w = re.findall(r"\w+", text.lower())
    return {" ".join(w[i:i + n]) for i in range(len(w) - n + 1)}

benchmark = ["Natalia sold clips to 48 of her friends in April, and then she sold half as many clips in May."]
bench_grams = set().union(*(ngrams(q) for q in benchmark))
train_docs = ["Forum post: Natalia sold clips to 48 of her friends in April, and then she sold half as many... answer 72",
              "A short note about selling clips at a school fair."]
for d in train_docs:
    hits = ngrams(d) & bench_grams
    print("CONTAMINATED" if hits else "clean", len(hits))
```

The forum post, a partial copy of the first GSM8K training question, shares ten 8-grams with the benchmark and is flagged; the unrelated note is clean. At corpus scale, store benchmark n-grams in a hash set or Bloom filter and stream documents past it.

**Detection after training,** when you cannot inspect the data:

- **Fresh, matched test sets** in the style of GSM1k: the most convincing evidence.
- **Time-split benchmarks** that only use problems published after a model’s training cutoff, such as LiveCodeBench ([Jain et al., 2024](https://arxiv.org/abs/2403.07974)).
- **Membership signals** such as Min-K% Prob ([Shi et al., 2023](https://arxiv.org/abs/2310.16789)), which flags text whose least likely tokens are unusually likely under the model.
- **Order tests:** [Oren et al. (2023)](https://arxiv.org/abs/2310.17623) show that a model that has memorized a benchmark assigns higher likelihood to its canonical example order than to shuffled orders, a statistical test that needs no training data access.
- **Completion probes:** prompt with the first half of a test item and check for verbatim completion ([Golchin and Surdeanu, 2023](https://arxiv.org/abs/2308.08493)).

No detector is conclusive alone; report several, and report results on fresh data whenever you can.

## 9.4 Protecting your own evaluation sets

1. Keep a private, never-published held-out set, and refresh it on a schedule.
2. Add canary strings to anything you do publish, and ask that it not be used for training.
3. Version evaluation sets and log every model evaluated on them, so that repeated tuning against the test set is visible.
4. Split by group and by time wherever records are related.
5. Re-run decontamination whenever the training corpus changes.

## Summary

- Leakage inflates results across science and industry; check target, preprocessing, duplicate, group and temporal leakage.
- Decontaminate pretraining, fine-tuning and synthetic data against every benchmark you report.
- Detect contamination with fresh matched sets, time splits, membership and order tests, and report several signals.

## Exercises

1. Change the n-gram length in the decontamination example from 8 to 13 and to 5. What are the trade-offs?
2. A sales-forecasting model scores well in cross-validation and poorly in production. List five leakage hypotheses and how to test each.

## Reading list

- Kapoor and Narayanan (2023), *Leakage and the reproducibility crisis in machine-learning-based science*, Patterns.
- Zhang et al. (2024), *A Careful Examination of Large Language Model Performance on Grade School Arithmetic*.
- Oren et al. (2023), *Proving Test Set Contamination in Black Box Language Models*.
- Shi et al. (2023), *Detecting Pretraining Data from Large Language Models*.
