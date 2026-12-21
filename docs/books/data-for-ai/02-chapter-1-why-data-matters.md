# Chapter 1. Why Data Matters


For a fixed model architecture and compute budget, the data you train on is the largest lever you control over quality, cost, safety and legal risk. Architectures converge and are widely published; datasets, and the judgment that built them, are what separate systems.

## 1.1 Data-centric AI

*Model-centric* work holds the dataset fixed and iterates on the model. *Data-centric* work holds the model fixed and iterates on the data: fixing labels, rebalancing coverage, removing duplicates, sharpening guidelines, adding the hard cases. Andrew Ng popularized the term in 2021; [Zha et al. (2023)](https://arxiv.org/abs/2303.10158) survey the field and split it into training-data development, inference-data development and data maintenance.

The case for data-centric work rests on three observations:

- **Data problems compound silently.** [Sambasivan et al. (2021)](https://dl.acm.org/doi/10.1145/3411764.3445518) interviewed 53 practitioners on high-stakes projects and found that 92% had experienced at least one *data cascade*: a data issue upstream that caused harm downstream, often discovered late.
- **Benchmarks themselves are noisy.** [Northcutt, Athalye and Mueller (2021)](https://arxiv.org/abs/2103.14749) estimated an average of at least 3.3% label errors across the test sets of 10 widely used benchmarks, enough to change which model ranks first.
- **Curation beats raw volume.** Models trained on filtered, higher-quality text consistently beat models trained on more unfiltered text at the same compute; Chapter 5 gives the evidence from FineWeb, DataComp-LM and the *phi* series.

## 1.2 Data and scaling

Scaling-law work made data a first-class budget item. [Kaplan et al. (2020)](https://arxiv.org/abs/2001.08361) showed loss falling as a power law in parameters, data and compute. [Hoffmann et al. (2022)](https://arxiv.org/abs/2203.15556) (“Chinchilla”) found that compute-optimal training scales parameters and tokens roughly equally, about 20 tokens per parameter, implying earlier large models were undertrained on data.

Three refinements matter in practice:

- **Data is finite.** [Villalobos et al. (2024)](https://arxiv.org/abs/2211.04325) estimate the stock of public human-generated text at roughly 300 trillion tokens and project it could be fully used by frontier training between 2026 and 2032. This drives interest in repetition, synthetic data (Chapter 6) and other modalities.
- **Repetition has limits.** [Muennighoff et al. (2023)](https://arxiv.org/abs/2305.16264) found that up to about 4 epochs of repeated data is nearly as good as fresh data, with returns falling off sharply after that.
- **Pruning can bend the curve.** [Sorscher et al. (2022)](https://arxiv.org/abs/2206.14486) showed, in theory and on vision benchmarks, that selecting informative examples can beat power-law scaling, provided you have a good pruning metric.

## 1.3 The data lifecycle

Every dataset in this book passes through the same stages. Each later chapter takes one stage in depth.

1. **Specify:** write down the task, the population the model will serve, and what a good example looks like.
2. **Source and collect** (Chapter 2): crawl, license, log or measure.
3. **Clean, deduplicate and filter** (Chapters 3 and 5).
4. **Label or generate** (Chapters 4, 6 and 7).
5. **Audit** for quality, coverage, bias and contamination (Chapters 8 and 9).
6. **Version, document and govern** (Chapter 10), under privacy and licensing constraints (Chapters 11 and 12).
7. **Train, evaluate, monitor**, then feed failures back into step 1.

The loop in step 7 is the point. Production data drifts, users find failure modes, and laws change. A dataset is a maintained asset, not a one-off deliverable.

## 1.4 Worked example: label noise versus model choice

The snippet below trains the same logistic regression on the scikit-learn digits dataset while corrupting a growing share of training labels. Nothing about the model changes.

```python
import numpy as np
from sklearn.datasets import load_digits
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split

X, y = load_digits(return_X_y=True)
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.3, random_state=0, stratify=y)
rng = np.random.default_rng(0)

def with_label_noise(labels, rate):
    noisy = labels.copy()
    flip = rng.random(len(labels)) < rate
    noisy[flip] = rng.integers(0, 10, flip.sum())  # random label, sometimes still correct
    return noisy

for rate in [0.0, 0.1, 0.2, 0.4]:
    model = LogisticRegression(max_iter=2000).fit(X_tr, with_label_noise(y_tr, rate))
    print(f"label noise {rate:.0%}: test accuracy {model.score(X_te, y_te):.3f}")
```

On scikit-learn 1.10 this printed 0.961, 0.898, 0.878 and 0.881. Ten percent random label noise cost about six points of accuracy, more than the gap between many competing architectures on this task. Noise in real datasets is rarely uniform: it clusters on hard, ambiguous or minority examples, so its real cost is usually concentrated where you can least afford it.

## 1.5 Where the cost and risk sit

| Concern | Where data decides it | Chapter |
| --- | --- | --- |
| Accuracy | Label quality, coverage of hard cases, deduplication | 3, 4, 8 |
| Honest evaluation | Clean, uncontaminated, representative test sets | 9 |
| Fairness | Who is represented and how they are labeled | 8 |
| Safety | Toxic, dangerous or private content in training data | 3, 5, 11 |
| Legal exposure | Source licenses, consent, personal data | 11, 12 |
| Reproducibility | Versioning, lineage, documentation | 10 |

## Summary

- With architecture and compute fixed, data is the main lever on quality, and data problems compound silently.
- Compute-optimal training needs on the order of 20 tokens per parameter, and the public human text stock is finite.
- Treat a dataset as a maintained asset that moves through a repeating lifecycle.

## Exercises

1. Rerun the worked example with noise applied only to digits 3, 5 and 8. How does per-class accuracy change?
2. Pick a dataset you use. Write the one-paragraph *specification* from step 1 of the lifecycle. What does it reveal that you had not written down?

## Reading list

- Sambasivan et al. (2021), *“Everyone wants to do the model work, not the data work”: Data Cascades in High-Stakes AI*, CHI.
- Zha et al. (2023), *Data-centric Artificial Intelligence: A Survey*.
- Hoffmann et al. (2022), *Training Compute-Optimal Large Language Models*.
- Villalobos et al. (2024), *Will we run out of data? Limits of LLM scaling based on human-generated data*.
