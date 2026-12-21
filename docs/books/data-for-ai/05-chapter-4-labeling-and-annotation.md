# Chapter 4. Labeling and Annotation


A label is a human judgment frozen into data, and its quality is set by three things: how clearly the task is defined, who makes the judgment, and how disagreements are handled. Most labeling failures are specification failures, not worker failures.

## 4.1 Writing annotation guidelines

Good guidelines are a product you iterate on. A strong set contains:

- **Purpose:** what the labels will train or evaluate, in one paragraph.
- **Label definitions:** each class with a crisp definition, two or three positive examples and the most confusable negative examples.
- **Decision rules for edge cases:** ordered rules for ambiguous items ("if both bug and billing apply, choose the one the customer asks to fix first").
- **An escape hatch:** an "unsure" or "cannot judge" option, so annotators are not forced to guess.
- **Change log:** every rule change dated, so you can tell which labels used which version.

Pilot the guidelines on 50 to 200 items with several annotators, read every disagreement, and revise. Two or three pilot rounds usually raise agreement more than any later quality control.

## 4.2 Measuring agreement

Raw percent agreement overstates quality because annotators agree by chance. Chance-corrected coefficients fix this:

- **Cohen's kappa** ([Cohen, 1960](https://doi.org/10.1177/001316446002000104)): two annotators, categorical labels.
- **Fleiss' kappa:** a fixed number of annotators per item.
- **Krippendorff's alpha:** any number of annotators, missing data, and nominal, ordinal or interval labels. It is the most general choice.

$$
\kappa = \frac{p_o - p_e}{1 - p_e}
$$


Here p\_o is observed agreement and p\_e is agreement expected by chance from each annotator's label frequencies.

```python
import numpy as np
from sklearn.metrics import cohen_kappa_score

a = ["bug","bug","billing","other","bug","billing","other","other","bug","billing","bug","other"]
b = ["bug","billing","billing","other","bug","billing","bug","other","bug","billing","bug","bug"]
print(np.mean([x == y for x, y in zip(a, b)]), cohen_kappa_score(a, b))
```

This prints raw agreement 0.75 and kappa 0.62. [Landis and Koch (1977)](https://doi.org/10.2307/2529310) call 0.61 to 0.80 "substantial", but such labels are conventions, not laws. The right bar depends on the task: medical triage needs far more than sentiment does. Report the coefficient, the number of items and annotators, and the confusion between classes, which shows *where* people disagree.

Disagreement is also information. [Aroyo and Welty (2015)](https://doi.org/10.1609/aimag.v36i1.2564) argue that for subjective tasks (offensiveness, sentiment, relevance) there is no single truth, and averaging away disagreement discards signal. Consider keeping the full label distribution as a soft target.

## 4.3 Who labels

| Workforce | Strengths | Weaknesses | Good for |
| --- | --- | --- | --- |
| Domain experts | Accuracy on hard, specialist items | Expensive, slow, scarce | Medicine, law, code review, evaluation sets |
| Managed vendor teams | Training, consistency, QA processes | Cost, less domain depth | Large, stable labeling programs |
| Open crowdsourcing | Fast, cheap, diverse | Noise, low motivation, LLM use by workers | Simple, well-specified tasks with redundancy |
| LLM annotators | Very cheap, instant, consistent | Systematic biases, shared blind spots with the model being trained | Pre-labeling, triage, easy cases with human audit |
| Users (implicit) | Free, matches deployment | Proxy labels, feedback loops | Ranking, recommendation |

Evidence to know:

- [Snow et al. (2008)](https://aclanthology.org/D08-1027/) found that for several NLP tasks, combining the labels of a few non-expert crowd workers approached expert quality.
- [Gilardi, Alizadeh and Kubli (2023)](https://doi.org/10.1073/pnas.2305016120) reported ChatGPT beating crowd workers on several text-annotation tasks at a fraction of the cost.
- [Veselovsky, Ribeiro and West (2023)](https://arxiv.org/abs/2306.07899) estimated that 33% to 46% of crowd workers on one summarization task used LLMs, so "human" crowd labels may not be human.

Treat LLM labels as a strong baseline that still needs a human-labeled audit sample, and never let the model being evaluated label its own test set. Pay and treat annotators fairly: rushed, underpaid workers produce worse data, and exposure to harmful content requires wellbeing support.

## 4.4 Quality control

- **Gold questions:** seed items with known answers; flag annotators who fall below a threshold.
- **Redundancy:** label each item two to five times for noisy tasks, then aggregate.
- **Adjudication:** route disagreements to a senior annotator, and feed their reasoning back into the guidelines.
- **Drift checks:** re-label a fixed sample monthly; falling agreement signals fatigue or guideline drift.

## 4.5 Aggregating noisy labels

Majority vote treats every annotator as equally reliable. The [Dawid-Skene (1979)](https://doi.org/10.2307/2346806) model instead learns a confusion matrix per annotator with expectation-maximization, so reliable annotators count for more.

```python
import numpy as np

def dawid_skene(labels, n_classes, iters=50):
    """labels: (items, annotators) int array, -1 = missing. Returns item posteriors."""
    n_items, n_ann = labels.shape
    T = np.zeros((n_items, n_classes))
    for i in range(n_items):
        for j in range(n_ann):
            if labels[i, j] >= 0:
                T[i, labels[i, j]] += 1
    T /= T.sum(1, keepdims=True)  # start from soft majority vote
    for _ in range(iters):
        prior = T.mean(0)
        conf = np.full((n_ann, n_classes, n_classes), 1e-6)  # conf[j, true, given]
        for i in range(n_items):
            for j in range(n_ann):
                if labels[i, j] >= 0:
                    conf[j, :, labels[i, j]] += T[i]
        conf /= conf.sum(2, keepdims=True)
        logT = np.tile(np.log(prior), (n_items, 1))
        for i in range(n_items):
            for j in range(n_ann):
                if labels[i, j] >= 0:
                    logT[i] += np.log(conf[j, :, labels[i, j]])
        T = np.exp(logT - logT.max(1, keepdims=True))
        T /= T.sum(1, keepdims=True)
    return T

rng = np.random.default_rng(0)
truth = rng.integers(0, 2, 200)
acc = [0.95, 0.9, 0.85, 0.55, 0.55]  # two near-random annotators
L = np.array([[t if rng.random() < p else 1 - t for p in acc] for t in truth])
print(np.mean((L.sum(1) >= 3) == truth), np.mean(dawid_skene(L, 2).argmax(1) == truth))
```

In this simulation majority vote scored 0.955 and Dawid-Skene 0.975, because the model learned to discount the two near-random annotators. Gains are largest when annotator quality varies widely; the model can fail with very few labels per annotator.

## 4.6 Labeling less: active learning

Active learning lets the model choose which unlabeled items to label next ([Settles, 2009](https://burrsettles.com/pub/settles.activelearning.pdf)). Common strategies:

- **Uncertainty sampling:** label items where the model is least confident.
- **Query by committee:** label items where an ensemble disagrees most.
- **Diversity sampling:** pick items that cover the embedding space, so batches are not redundant.

In practice, combine uncertainty with diversity, keep a random slice for unbiased evaluation, and remember that actively selected data is not a random sample of anything: never use it alone as a test set.

## 4.7 Labeling without labelers: weak supervision

Weak supervision replaces hand labels with many noisy *labeling functions*: keyword rules, regular expressions, knowledge-base lookups, other models. [Snorkel (Ratner et al., 2017)](https://arxiv.org/abs/1711.10160) learns each function's accuracy and correlations without ground truth and outputs probabilistic labels to train a final model. It works best when experts can write rules faster than they can label, and when a small hand-labeled set is available to check the result.

## Summary

- Iterate on guidelines with pilots; most label noise is a specification problem.
- Report chance-corrected agreement and the confusion between classes, and treat disagreement on subjective tasks as signal.
- Match the workforce to the task; audit LLM and crowd labels with expert samples.
- Aggregate with annotator-aware models, and use active learning and weak supervision to label less.

## Exercises

1. Rerun the Dawid-Skene simulation with three near-random annotators out of five. When does it stop beating majority vote?
2. Write guidelines for labeling "toxic" comments. List the five edge cases you expect to cause most disagreement.

## Reading list

- Dawid and Skene (1979), *Maximum Likelihood Estimation of Observer Error-Rates Using the EM Algorithm*.
- Snow et al. (2008), *Cheap and Fast, But is it Good? Evaluating Non-Expert Annotations for Natural Language Tasks*.
- Aroyo and Welty (2015), *Truth Is a Lie: Crowd Truth and the Seven Myths of Human Annotation*.
- Settles (2009), *Active Learning Literature Survey*.
- Ratner et al. (2017), *Snorkel: Rapid Training Data Creation with Weak Supervision*.
