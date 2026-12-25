# Chapter 4: How Long Mods Live


"Most mods are abandoned within a year" is the kind of claim everyone repeats and nobody measures properly. Measuring it properly needs one idea from medical statistics, censoring, and two tools built on it: the Kaplan-Meier estimator and the log-rank test. This chapter builds both and then uses the second to show how easily a careful-looking test can mislead.

## 4.1 Censoring

Define a mod's **maintained life** as the days from its first release to its last update. For a mod whose author stopped updating it during the study, that is a complete observation. For a mod still being updated on the last day of the study, it is not: we only know it lived at least that long. It is **censored**.

Censoring is not a small detail. In Tinkerton 3, 73 of 300 mods were still maintained when the study ended. There are two tempting mistakes:

- **Drop the censored mods** and average the rest. This throws away the longest-lived mods and makes lives look short.
- **Treat censored mods as if they stopped on the last day.** This also makes lives look short, because many of them will go on for years.

## 4.2 Kaplan-Meier

Kaplan and Meier's estimator, published in the *Journal of the American Statistical Association* in 1958, uses censored observations correctly. Walk through the event times in order. At each time t where d mods stop, with n mods still at risk (neither stopped nor censored before t), the chance of surviving past t, given you reached it, is 1 − d/n. The survival curve is the running product:

$$
\hat S(t) = \prod_{t_i \le t} \left(1 - \frac{d_i}{n_i}\right)
$$


A censored mod counts as at risk up to its censoring time and then leaves quietly; it never counts as stopping. Greenwood's formula gives a standard error for each point, S(t) times the square root of the sum of d/(n(n − d)) up to t, which the module reports alongside the curve.

## 4.3 The log-rank test

To compare two groups, such as mods that hook game functions and mods that do not, the log-rank test asks: at each time someone stops, did group A lose more mods than its share of those at risk would predict? It adds up observed minus expected stops across all times and divides by its variance, giving a chi-square statistic with one degree of freedom. A small p-value says the curves differ more than chance usually makes them.

## 4.4 The survival module

```python
"""Survival analysis for mods: how long do they stay maintained?

A mod that was still being updated when the study ended has not 'died'; we
only know it lasted at least that long. That is called censoring, and the
Kaplan-Meier estimator is built to handle it."""
import math


def kaplan_meier(durations, events):
    """durations: days observed; events: True if the mod was abandoned
    (the event happened), False if it was still alive at the end (censored).
    Returns a list of (time, survival, at_risk, events, greenwood_se)."""
    pairs = sorted(zip(durations, events))
    n = len(pairs)
    s, var_sum, out, i = 1.0, 0.0, [], 0
    while i < n:
        t = pairs[i][0]
        d = c = 0
        while i < n and pairs[i][0] == t:
            if pairs[i][1]:
                d += 1
            else:
                c += 1
            i += 1
        if d:
            at_risk = n - (i - d - c)
            s *= 1 - d / at_risk
            if at_risk > d:
                var_sum += d / (at_risk * (at_risk - d))
            out.append((t, s, at_risk, d, s * math.sqrt(var_sum)))
    return out


def survival_at(curve, t):
    s = 1.0
    for time, surv, *_ in curve:
        if time > t:
            break
        s = surv
    return s


def median_survival(curve):
    for time, surv, *_ in curve:
        if surv <= 0.5:
            return time
    return None        # never fell to one half: report "not reached"


def logrank(group_a, group_b):
    """Two-sample log-rank test. Each group is a list of (duration, event).
    Returns (chi-square statistic, p-value) with one degree of freedom."""
    times = sorted({t for t, e in group_a + group_b if e})
    o_minus_e = var = 0.0
    for t in times:
        na = sum(1 for d, _ in group_a if d >= t)
        nb = sum(1 for d, _ in group_b if d >= t)
        da = sum(1 for d, e in group_a if d == t and e)
        db = sum(1 for d, e in group_b if d == t and e)
        n, dt = na + nb, da + db
        if n < 2:
            continue
        o_minus_e += da - dt * na / n
        var += dt * (na / n) * (nb / n) * (n - dt) / (n - 1)
    chi2 = o_minus_e ** 2 / var
    p = math.erfc(math.sqrt(chi2 / 2))     # upper tail of chi-square, 1 df
    return chi2, p
```

Check it on a case small enough to do by hand. Six mods, two of them censored:

```python
from tinklab import survival as sv

# Six mods: days observed, and whether the author stopped (True) or the
# study ended first (False).
days = [1, 2, 2, 3, 4, 5]
stopped = [True, True, False, True, False, True]
for t, s, at_risk, d, se in sv.kaplan_meier(days, stopped):
    print(f"day {t}: {d} stopped of {at_risk} at risk -> S = {s:.3f} (se {se:.3f})")
```

It prints:

```
Output
day 1: 1 stopped of 6 at risk -> S = 0.833 (se 0.152)
day 2: 1 stopped of 5 at risk -> S = 0.667 (se 0.192)
day 3: 1 stopped of 3 at risk -> S = 0.444 (se 0.222)
day 5: 1 stopped of 1 at risk -> S = 0.000 (se 0.000)
```

On day 1, one of six stops: 5/6 = 0.833. On day 2, one of five stops and one is censored: 0.833 × 4/5 = 0.667. The censored mod then leaves, so on day 3 only three are at risk: 0.667 × 2/3 = 0.444. The mod censored on day 4 never counts as stopping. The numbers match the arithmetic.

## 4.5 Tinkerton 3's mods

```python
from tinklab import ecosystem, survival as sv

mods = ecosystem.generate()

def lifetime(m):
    return m["last_update"] - m["created"], m["abandoned"]

data = [lifetime(m) for m in mods]
censored = sum(1 for _, e in data if not e)
print(f"{len(data)} mods, {censored} still maintained at the end (censored)")

curve = sv.kaplan_meier(*zip(*data))
for day in (90, 180, 365):
    print(f"  still maintained after {day:3} days: {sv.survival_at(curve, day):.0%}")
print("  median maintained life:", sv.median_survival(curve), "days")

# The wrong way: drop the censored mods and average the rest.
done = [d for d, e in data if e]
print(f"  naive mean of abandoned mods only: {sum(done)/len(done):.0f} days")

# Do mods that use hooks stop being maintained sooner?
hooks = [lifetime(m) for m in mods if m["hooks"] and m["category"] != "library"]
plain = [lifetime(m) for m in mods if not m["hooks"] and m["category"] != "library"]
for name, g in (("with hooks", hooks), ("no hooks", plain)):
    c = sv.kaplan_meier(*zip(*g))
    print(f"  {name:10}: n={len(g):3}, median {sv.median_survival(c)} days,"
          f" 1 year {sv.survival_at(c, 365):.0%}")
chi2, p = sv.logrank(hooks, plain)
print(f"  log-rank: chi2={chi2:.2f}, p={p:.4f}")

# Breakage at the 2.0 update, among mods that existed before it.
before = [m for m in mods if m["created"] < ecosystem.BREAKING_UPDATE]
broke = [m for m in before if m["broke_on_2_0"]]
print(f"\n2.0 broke {len(broke)} of {len(before)} mods that existed ({len(broke)/len(before):.0%})")
gave_up = [m for m in broke if m["abandoned"] and m["last_update"] <= ecosystem.BREAKING_UPDATE + 30]
print(f"  of those, abandoned within 30 days of 2.0: {len(gave_up)}")
```

It prints:

```
Output
300 mods, 73 still maintained at the end (censored)
  still maintained after  90 days: 71%
  still maintained after 180 days: 54%
  still maintained after 365 days: 30%
  median maintained life: 201 days
  naive mean of abandoned mods only: 178 days
  with hooks: n=147, median 230 days, 1 year 35%
  no hooks  : n=141, median 164 days, 1 year 22%
  log-rank: chi2=5.31, p=0.0212

2.0 broke 51 of 211 mods that existed (24%)
  of those, abandoned within 30 days of 2.0: 32
```

Half of all mods stop being updated within 201 days, and 30% are still maintained after a year. The naive mean of only the abandoned mods, 178 days, is shorter, because it ignores the 73 mods still going.

The 2.0 update broke 24% of the mods that existed when it shipped, and 32 of those 51 were abandoned within a month of it. That is the clearest finding in this chapter: a breaking update does not just break mods, it ends many of them, because some authors do not come back to fix them. Chapter 11 tries to predict which ones.

## 4.6 A significant result that means nothing

The comparison by hooks looks like a finding. Mods that hook game functions have a median maintained life of 230 days against 164 for mods that do not, and the log-rank test gives p = 0.021, below the usual 0.05 threshold. A paper could write: "hook-based mods are maintained significantly longer."

But we built this ecosystem, and the generator has no rule that makes hook mods live longer. If anything it makes them live shorter, because hook mods break more often on 2.0 and some of their authors give up. So run the same comparison on ten ecosystems from ten seeds:

```python
from tinklab import ecosystem, survival as sv

# The generator has no rule that makes hook mods live longer or shorter,
# apart from some giving up after 2.0 breaks them. Try ten ecosystems.
print("seed  median with hooks  median without  log-rank p")
for seed in range(1, 11):
    mods = [m for m in ecosystem.generate(seed) if m["category"] != "library"]
    life = lambda m: (m["last_update"] - m["created"], m["abandoned"])
    hooks = [life(m) for m in mods if m["hooks"]]
    plain = [life(m) for m in mods if not m["hooks"]]
    a, b = sv.kaplan_meier(*zip(*hooks)), sv.kaplan_meier(*zip(*plain))
    print(f"{seed:4}  {sv.median_survival(a):17}  {sv.median_survival(b):14}"
          f"  {sv.logrank(hooks, plain)[1]:10.3f}")
```

It prints:

```
Output
seed  median with hooks  median without  log-rank p
   1                156             229       0.027
   2                216             216       0.635
   3                230             164       0.021
   4                191             232       0.630
   5                182             183       0.432
   6                211             228       0.884
   7                142             155       0.195
   8                173             208       0.155
   9                157             190       0.308
  10                192             169       0.936
```

Seed 3, our ecosystem, shows hook mods living longer with p = 0.021. Seed 1 shows the opposite with p = 0.027. The other eight show nothing. With a 0.05 threshold you expect about one false alarm in twenty tests, and we just watched two in ten, pointing in opposite directions.

Three lessons follow, and they apply to every comparison in this book.

1. **One p-value is weak evidence.** Report the effect size and its uncertainty (here, the two medians and their curves), not only whether p crossed a line.
2. **Count your comparisons.** If you test hooks, categories, authors and file size, one of them will come out "significant" by chance. Decide which comparisons you will make before you look (Chapter 1's study plan), or correct for the number you made.
3. **Replicate.** A real finding shows up again on a new snapshot, a second game or a later year. This one would not.

## 4.7 Measuring what you meant

"Last update" is a proxy for "maintained", and it fails in both directions. A finished texture pack may need no updates for years and still work perfectly; a mod can get a version bump every month that only changes its description. Before trusting a survival analysis, read twenty mods by hand at each end of the curve and check that "stopped updating" means what you think it means. That is construct validity from Chapter 1, and no statistic fixes it.

## Exercises

1. Compute the Kaplan-Meier curve by hand for five mods with lives 3, 3, 5, 8 and 10 days, where the mods at 5 and 10 days are censored, then check your answer with `kaplan_meier`.
2. Compare libraries with other mods. Are libraries maintained longer in Tinkerton 3? Report both medians and the log-rank p-value, find the rule in `ecosystem.py` that produces the difference, and explain what the result says about tests on small groups.
3. Repeat the ten-seed experiment of 4.6 with 100 seeds and count how many give p below 0.05. Explain what number you expected and why.

# Part II: Static Analysis of Mods
