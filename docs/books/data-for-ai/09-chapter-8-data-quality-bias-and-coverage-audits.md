# Chapter 8. Data Quality, Bias and Coverage Audits


An audit answers three questions before a dataset is trusted: is each record correct, does the dataset cover the cases the model will meet, and does it treat the groups it touches fairly. Aggregate metrics hide all three failures, so audits work on slices.

## 8.1 Dimensions of data quality

| Dimension | Question | Typical check |
| --- | --- | --- |
| Validity | Does each record fit the schema and allowed ranges? | Schema and constraint tests in the pipeline |
| Accuracy | Are labels and values correct? | Expert re-labeling of a random sample; label-error detection |
| Completeness | Are required fields and cases present? | Missing-value rates by field and by slice |
| Consistency | Do duplicates and related fields agree? | Cross-field rules; conflicting labels on near-duplicates |
| Timeliness | Is the data current enough for the task? | Distribution of collection dates |
| Uniqueness | Are records repeated? | Exact and near-duplicate rates (Chapter 3) |
| Representativeness | Does the sample match the target population? | Coverage against reference distributions |

Automate validity and completeness as tests that fail the pipeline, using tools such as Great Expectations or pandera, the same way unit tests fail a build.

## 8.2 Finding label errors

*Confident learning* ([Northcutt, Jiang and Chuang, 2021](https://arxiv.org/abs/1911.00068)) finds likely label errors from a model’s out-of-fold predicted probabilities: an example is suspect when the model is confidently sure it belongs to a different class than its label, using per-class thresholds so that hard classes are not over-flagged. The open-source cleanlab library implements the full method.

```python
import numpy as np
from sklearn.datasets import load_digits
from sklearn.svm import SVC
from sklearn.calibration import CalibratedClassifierCV
from sklearn.model_selection import cross_val_predict

X, y_true = load_digits(return_X_y=True)
rng = np.random.default_rng(1)
y = y_true.copy()
flip = rng.choice(len(y), size=90, replace=False)  # corrupt 5% of labels
y[flip] = (y[flip] + rng.integers(1, 10, len(flip))) % 10

# Out-of-fold probabilities: each example is scored by a model that never saw it
proba = cross_val_predict(CalibratedClassifierCV(SVC(), ensemble=False), X, y, cv=5, method="predict_proba")
t = np.array([proba[y == k, k].mean() for k in range(10)])  # per-class thresholds
above = proba >= t
above[np.arange(len(y)), y] = False  # ignore the given label
cand = np.where(above, proba, 0)
suspect = above.any(1) & (cand.max(1) > proba[np.arange(len(y)), y])
caught = np.isin(np.where(suspect)[0], flip)
print(suspect.sum(), caught.sum(), caught.mean(), caught.sum() / len(flip))
```

With scikit-learn 1.10 this flagged 116 examples, 70 of them truly corrupted: precision 0.60 and recall 0.78 for the 90 injected errors. The other flags are mostly genuinely ambiguous digits, which are worth reviewing too. Use the method to *rank* records for human review, never to delete labels automatically.

Other tools for finding harmful or valuable examples include influence functions ([Koh and Liang, 2017](https://arxiv.org/abs/1703.04730)), which estimate how much one training example affects a prediction, and Data Shapley ([Ghorbani and Zou, 2019](https://arxiv.org/abs/1904.02868)), which assigns each example a share of model performance.

## 8.3 Coverage and representation

Coverage failures are documented across modalities:

- [Shankar et al. (2017)](https://arxiv.org/abs/1711.08536) found that about 45% of ImageNet images came from the United States, while China and India, with over a third of the world’s population, contributed a few percent between them.
- [DeVries et al. (2019)](https://arxiv.org/abs/1906.02659) found commercial object-recognition systems markedly less accurate on household objects photographed in lower-income homes and countries.
- [Buolamwini and Gebru (2018)](https://proceedings.mlr.press/v81/buolamwini18a.html), *Gender Shades*, found commercial gender classifiers with error rates up to 34.7% for darker-skinned women against 0.8% for lighter-skinned men, tracing the gap partly to unrepresentative benchmarks.

A coverage audit compares the dataset with the target population along dimensions you choose in advance: language and dialect, geography, device, age band, skin tone, accent, document type, time period. Where demographic attributes are sensitive or unavailable, use proxies carefully, sample and annotate a subset under clear consent, or audit on a purpose-built evaluation set.

## 8.4 Spurious correlations and shortcuts

Models learn whatever signal predicts the label, including signals you did not intend ([Geirhos et al., 2020](https://arxiv.org/abs/2004.07780)). Classic examples:

- Pneumonia classifiers that partly learned which hospital an X-ray came from, and performed worse at other hospitals ([Zech et al., 2018](https://doi.org/10.1371/journal.pmed.1002683)).
- The *Waterbirds* benchmark, where bird type correlates with background and models classify the background ([Sagawa et al., 2020](https://arxiv.org/abs/1911.08731)).

To find shortcuts: train a model on metadata alone (hospital, device, source domain) and see how well it predicts the label; inspect errors on counterfactual or deliberately mismatched slices; and break correlations by collecting examples where the shortcut and the label disagree.

## 8.5 Slice-based evaluation

Always report results per slice, with counts, alongside the aggregate:

```python
import pandas as pd

df = pd.DataFrame({"correct": (proba.argmax(1) == y_true),
                   "group": np.where(X[:, 20] > 8, "thick strokes", "thin strokes")})
print(df.groupby("group")["correct"].agg(n="size", accuracy="mean").round(3))
```

Continuing the example above, this printed accuracy 0.949 on 763 thick-stroke digits and 0.962 on 1,034 thin-stroke digits. In real audits, slices come from metadata (region, device, language) or are discovered automatically by clustering errors in embedding space, as in Domino ([Eyuboglu et al., 2022](https://arxiv.org/abs/2203.14960)). Add confidence intervals: a slice of 40 examples cannot support a two-point difference.

## 8.6 Running an audit

1. **Scope:** name the intended use, population and the harms that matter most.
2. **Profile:** schema, missingness, duplicates, distributions, collection dates.
3. **Sample and read:** have people read a stratified random sample of a few hundred records. Nothing replaces this.
4. **Label errors:** rank with confident learning, review the top of the list.
5. **Coverage:** compare slices to the target population.
6. **Shortcuts:** metadata-only baselines and counterfactual slices.
7. **Report:** findings, fixes, residual risks and the slices that still lack data, recorded in the dataset’s documentation (Chapter 10).

## Summary

- Check validity, accuracy, completeness, consistency, timeliness, uniqueness and representativeness, and automate what you can as pipeline tests.
- Use out-of-fold confidence to rank likely label errors for human review.
- Coverage gaps and shortcuts cause the most damaging failures; audit and report by slice, with counts and intervals.

## Exercises

1. Rerun the label-error example with logistic regression instead of the calibrated SVM. Why does precision fall?
2. For a speech-recognition dataset, list the coverage dimensions you would audit and the reference data for each.

## Reading list

- Northcutt, Jiang and Chuang (2021), *Confident Learning: Estimating Uncertainty in Dataset Labels*, JAIR.
- Buolamwini and Gebru (2018), *Gender Shades*, FAccT.
- Geirhos et al. (2020), *Shortcut Learning in Deep Neural Networks*.
- Shankar et al. (2017), *No Classification without Representation*.
- Koh and Liang (2017), *Understanding Black-box Predictions via Influence Functions*.
