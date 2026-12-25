# Chapter 11: Honest Models on Mod Data


Machine learning on mod data is easy to do and easy to do wrongly. A model that suggests a category for a new upload, or flags mods likely to break on the next update, can save a platform real work. A model that was evaluated carelessly will look excellent in the paper and fail on the first real update. This chapter builds two small models from scratch and spends most of its effort on evaluation, because that is where the mistakes are.

## 11.1 Two tasks

1. **Suggest a category** from a new mod's description, so authors pick the right one and search works. Labels: the categories of existing mods.
2. **Predict breakage** at the next breaking update from features of the mod's code, so the platform can warn authors early and test the riskiest mods first. Labels: which mods the 2.0 update actually broke.

## 11.2 Naive Bayes for text

Multinomial naive Bayes scores each category by how likely its words are to produce the description, assuming words are independent given the category. The assumption is false and the model works anyway, which is why it remains a strong first baseline for short texts. Add-one (Laplace) smoothing stops a word never seen in a category from making that category impossible.

## 11.3 Logistic regression for risk

Logistic regression turns a weighted sum of features into a probability with the sigmoid function. It is fitted here by gradient descent on standardised features, with a small L2 penalty that keeps weights from growing to fit noise. Its weights are readable: a positive weight on "hooks" means more hooks, more risk, other features held equal.

## 11.4 Evaluating honestly

Four rules make the difference between a model you can deploy and one that only looks good.

1. **Split by time.** A model will be used on future mods, so test it on mods newer than any it trained on. A random split lets the model learn from mods made after the ones it is tested on, which it will never get in practice.
2. **Beware leakage.** Kaufman, Rosset and Perlich define leakage as introducing information about the target that would not legitimately be available when predicting. Their example: predicting whether a customer will open a bank account using an account-number field that is only filled in after the account opens. Their remedy for the common case is "a cut at some point in time" between training and evaluation, and a rule they call "no time machine": a feature must be observable no later than the outcome it predicts.
3. **Report uncertainty.** A test set of 63 mods gives a noisy score. A bootstrap interval, from re-scoring on resampled test sets, shows how noisy.
4. **Check calibration.** If the model says 30%, about 30% of such mods should break. A model can rank well and still be badly calibrated, and a platform that acts on probabilities needs them to mean something.

The metrics used here:

- **AUC:** the chance that a random broken mod scores higher than a random unbroken one. 0.5 is guessing, 1.0 is perfect.
- **Precision at 10:** of the ten mods rated riskiest, how many broke. This is what a team with time to check ten mods cares about.
- **Brier score:** the mean squared gap between predicted probability and outcome. Lower is better.

## 11.5 The module

```python
"""Machine learning on mod data with nothing but the standard library:
naive Bayes for text, logistic regression for risk, and honest evaluation."""
import math
import random
import re
from collections import Counter, defaultdict


def tokens(text):
    return re.findall(r"[a-z]+", text.lower())


class NaiveBayes:
    """Multinomial naive Bayes with add-one (Laplace) smoothing."""

    def fit(self, texts, labels):
        self.prior = Counter(labels)
        self.counts = defaultdict(Counter)
        for t, y in zip(texts, labels):
            self.counts[y].update(tokens(t))
        self.vocab = {w for c in self.counts.values() for w in c}
        self.totals = {y: sum(c.values()) for y, c in self.counts.items()}
        self.n = len(labels)
        return self

    def log_scores(self, text):
        v = len(self.vocab)
        out = {}
        for y in self.prior:
            s = math.log(self.prior[y] / self.n)
            for w in tokens(text):
                if w in self.vocab:
                    s += math.log((self.counts[y][w] + 1) / (self.totals[y] + v))
            out[y] = s
        return out

    def predict(self, text):
        scores = self.log_scores(text)
        return max(scores, key=scores.get)


class LogisticRegression:
    """Batch gradient descent with L2 regularisation on standardised features."""

    def __init__(self, l2=0.01, lr=0.5, epochs=2000):
        self.l2, self.lr, self.epochs = l2, lr, epochs

    def fit(self, X, y):
        n, d = len(X), len(X[0])
        self.mean = [sum(r[j] for r in X) / n for j in range(d)]
        self.std = [math.sqrt(sum((r[j] - self.mean[j]) ** 2 for r in X) / n) or 1.0
                    for j in range(d)]
        Z = [self._scale(r) for r in X]
        self.w, self.b = [0.0] * d, 0.0
        for _ in range(self.epochs):
            gw, gb = [0.0] * d, 0.0
            for z, t in zip(Z, y):
                err = self._sigmoid(sum(wi * zi for wi, zi in zip(self.w, z)) + self.b) - t
                for j in range(d):
                    gw[j] += err * z[j]
                gb += err
            for j in range(d):
                self.w[j] -= self.lr * (gw[j] / n + self.l2 * self.w[j])
            self.b -= self.lr * gb / n
        return self

    def _scale(self, r):
        return [(v - m) / s for v, m, s in zip(r, self.mean, self.std)]

    @staticmethod
    def _sigmoid(x):
        return 1 / (1 + math.exp(-x)) if x > -30 else 0.0

    def predict_proba(self, r):
        z = self._scale(r)
        return self._sigmoid(sum(wi * zi for wi, zi in zip(self.w, z)) + self.b)


# --- evaluation ------------------------------------------------------------------

def auc(scores, labels):
    """Probability that a random positive scores above a random negative."""
    pos = [s for s, y in zip(scores, labels) if y]
    neg = [s for s, y in zip(scores, labels) if not y]
    wins = sum(1.0 if p > q else 0.5 if p == q else 0.0 for p in pos for q in neg)
    return wins / (len(pos) * len(neg))


def brier(probs, labels):
    return sum((p - y) ** 2 for p, y in zip(probs, labels)) / len(labels)


def calibration(probs, labels, bins=4):
    """Rows of (bin range, count, mean predicted, observed rate)."""
    rows = []
    for b in range(bins):
        lo, hi = b / bins, (b + 1) / bins
        idx = [i for i, p in enumerate(probs) if lo <= p < hi or (b == bins - 1 and p == 1)]
        if idx:
            rows.append((f"{lo:.2f}-{hi:.2f}", len(idx),
                         sum(probs[i] for i in idx) / len(idx),
                         sum(labels[i] for i in idx) / len(idx)))
    return rows


def precision_at(scores, labels, k):
    top = sorted(range(len(scores)), key=lambda i: -scores[i])[:k]
    return sum(labels[i] for i in top) / k


def bootstrap_auc(scores, labels, reps=1000, seed=0):
    """95% interval for AUC by resampling the test set."""
    rng = random.Random(seed)
    n, vals = len(scores), []
    for _ in range(reps):
        idx = [rng.randrange(n) for _ in range(n)]
        ys = [labels[i] for i in idx]
        if 0 < sum(ys) < n:
            vals.append(auc([scores[i] for i in idx], ys))
    vals.sort()
    return vals[int(0.025 * len(vals))], vals[int(0.975 * len(vals))]
```

The breakage features come only from what is visible in a mod's code and manifest before the update:

```python
"""Features for predicting whether a game update will break a mod. Only things
visible in the mod's code and manifest before the update."""
from tinklab.scan import scan

CATEGORIES = ["graphics", "gameplay", "ui", "audio", "content", "library"]
NAMES = ["hooks", "replace hooks", "deps", "lines", "capabilities"] + CATEGORIES


def breakage_features(m):
    s = scan(m["script"])
    return [len(s.hooks), sum(1 for _, mode in s.hooks if mode == "replace"),
            len(s.requires), m["loc"], len(s.caps)] + [m["category"] == c for c in CATEGORIES]
```

## 11.6 Results

```python
from collections import Counter
from tinklab import ecosystem, ml
from tinklab import features as features_mod

mods = ecosystem.generate()
content = [m for m in mods if m["category"] != "library"]

# --- 1. Suggest a category from the description ------------------------------------
train = [m for m in content if m["created"] < 400]          # older mods teach
test = [m for m in content if m["created"] >= 400]          # newer mods are judged
nb = ml.NaiveBayes().fit([m["description"] for m in train], [m["category"] for m in train])
pred = [nb.predict(m["description"]) for m in test]
acc = sum(p == m["category"] for p, m in zip(pred, test)) / len(test)
base = Counter(m["category"] for m in train).most_common(1)[0]
print(f"category from description: {len(train)} train, {len(test)} test")
print(f"  accuracy {acc:.0%}; always guessing '{base[0]}' would score"
      f" {sum(m['category'] == base[0] for m in test) / len(test):.0%}")
wrong = [(m["description"], m["category"], p) for p, m in zip(pred, test) if p != m["category"]]
print(f"  one mistake: '{wrong[0][0]}' is {wrong[0][1]}, guessed {wrong[0][2]}")

# --- 2. Which mods will the next breaking update break? ---------------------------
features = features_mod.breakage_features

def leaky(m):                           # adds a count recorded after the update
    return features(m) + [m["reports_after_2_0"]]

before = [m for m in mods if m["created"] < ecosystem.BREAKING_UPDATE]
old = [m for m in before if m["created"] < 250]
new = [m for m in before if m["created"] >= 250]
y_old = [int(m["broke_on_2_0"]) for m in old]
y_new = [int(m["broke_on_2_0"]) for m in new]
print(f"\nbreakage at 2.0: train on {len(old)} mods made before day 250,"
      f" test on {len(new)} made on days 250-399 ({sum(y_new)} broke)")
for name, f in (("code features", features), ("plus a leaked feature", leaky)):
    model = ml.LogisticRegression().fit([f(m) for m in old], y_old)
    p = [model.predict_proba(f(m)) for m in new]
    lo, hi = ml.bootstrap_auc(p, y_new)
    print(f"  {name:22} AUC {ml.auc(p, y_new):.2f} (95% {lo:.2f}-{hi:.2f}),"
          f" precision@10 {ml.precision_at(p, y_new, 10):.1f}, Brier {ml.brier(p, y_new):.3f}")
    if f is features:
        honest = p
        top = sorted(zip(model.w, features_mod.NAMES), key=lambda t: -abs(t[0]))[:4]
        print("    largest weights:", ", ".join(f"{n} {w:+.2f}" for w, n in top))

print("\n  calibration of the honest model:")
print("    predicted  mods  mean predicted  observed")
for rng, n, mp, obs in ml.calibration(honest, y_new):
    print(f"    {rng}  {n:4}  {mp:14.2f}  {obs:8.2f}")
```

It prints:

```
Output
category from description: 199 train, 89 test
  accuracy 76%; always guessing 'content' would score 17%
  one mistake: 'improved fixes lightweight tinkerton dungeon shader' is graphics, guessed content

breakage at 2.0: train on 148 mods made before day 250, test on 63 made on days 250-399 (14 broke)
  code features          AUC 0.89 (95% 0.78-0.97), precision@10 0.7, Brier 0.108
    largest weights: hooks +0.99, lines +0.61, replace hooks +0.57, audio -0.41
  plus a leaked feature  AUC 0.99 (95% 0.96-1.00), precision@10 1.0, Brier 0.039

  calibration of the honest model:
    predicted  mods  mean predicted  observed
    0.00-0.25    43            0.06      0.09
    0.25-0.50     8            0.37      0.12
    0.50-0.75     9            0.61      0.67
    0.75-1.00     3            0.81      1.00
```

**Categories.** Trained on mods made before 2.0 and tested on those made after, naive Bayes picks the right category 76% of the time, against 17% for always guessing the most common one. Its mistakes are understandable: "improved fixes lightweight tinkerton dungeon shader" has one graphics word and one content word. For a suggestion the author confirms, 76% is useful. For filing mods automatically, it is not.

**Breakage.** The honest model, using only code features, reaches AUC 0.89 with a 95% interval of 0.78 to 0.97, and seven of its ten riskiest mods really broke. The interval is wide because only 14 of the 63 test mods broke: report it. The largest weights say what the generator built in: hooks and replace hooks raise risk, and audio mods are safer.

**The leak.** Adding one feature, the number of bug reports filed in the month after 2.0, pushes AUC to 0.99 and precision at 10 to 1.0. It looks like a better model. It is useless: those reports do not exist until after the update has broken the mods, which is exactly when you no longer need a prediction. Leaks are rarely this obvious. "Last updated", "number of open issues" and "downloads this month" all change after the event and can carry the answer back in time.

**Calibration.** At the low end the model is well calibrated: it predicts 6% for 43 mods and 9% of them broke. In the middle it is not: it predicts 37% for 8 mods and only 12% broke. With 8 mods in a bin that could be chance, but a platform should not show authors "37% risk" until a larger test set confirms the number means something. Ranking mods for testing is safer than quoting probabilities.

## 11.7 Deploying a model responsibly

- **Use it to order work, not to judge people.** "Test these 20 mods first" is a good use. "This author's mods are high risk" on a public page is not.
- **Show the reason.** With logistic regression you can say "flagged because it replaces three game functions", which an author can act on.
- **Retrain after every breaking update** and compare with the last model. An update that changes a different part of the API breaks different mods.
- **Measure in production.** After the next update, check how the warnings did. A model nobody re-checks drifts quietly into uselessness.

## Exercises

1. Evaluate the breakage model with a random 70/30 split instead of the time split, over 20 random splits. Is the AUC higher or lower on average, and why can a random split mislead here even without a leaky feature?
2. Add one more legitimate feature you can compute from the script before the update, retrain, and report whether AUC improves beyond its bootstrap interval.
3. Naive Bayes confused graphics and content once. Print the confusion matrix for the category model and say which pair of categories is confused most, using the word lists in `ecosystem.py` to explain why.
