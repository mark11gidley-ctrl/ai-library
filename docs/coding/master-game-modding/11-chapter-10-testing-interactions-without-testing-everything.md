# Chapter 10: Testing Interactions Without Testing Everything


The third book found the one mod behind a crash with bisection and delta debugging. This chapter answers two different questions. First, before anything has crashed: how do you test a set of popular mods for **interaction bugs**, which only appear when two particular mods are installed together, without launching every pair? Second, after a game update: how do you find the **several** broken mods among hundreds, with far fewer launches than testing each one?

## 10.1 Why pairs

Interaction bugs need a combination. Two mods that each work alone can clash when installed together, and three-way clashes exist but are rarer. NIST's work on combinatorial testing found that across many kinds of software, most failures were triggered by one or two parameters, with progressively fewer needing three or more, and that "all or nearly all failures involve only 1 to 6 factors". For mods, a "factor" is whether a mod is installed, so covering every pair catches most interaction bugs.

Testing each pair alone costs one launch per pair. Sixty popular mods have 1,770 pairs: 1,770 launches. But one launch with 15 mods tests 105 pairs at once. A **covering suite** is a set of launches in which every pair of mods appears together at least once.

## 10.2 Building a covering suite

Finding the smallest covering suite is hard in general, but a greedy method does well: start each launch with a pair not yet covered, then keep adding whichever mod covers the most new pairs, up to the launch's size limit. The size limit is real: a game with 60 mods installed may not start for reasons unrelated to any one pair, and a smaller launch is easier to diagnose. Mods whose authors already declare them incompatible are never put in the same launch.

When a launch fails, two steps find the culprit pair. First, any pair that appeared in a passing launch is cleared. Second, inside each failing launch, find the pair with two binary searches: the shortest prefix of the launch that still fails ends with one member of the pair, and the latest start that still fails, with that member added, gives the other. That costs about 2 log2(n) launches for a launch of n mods.

## 10.3 Finding several broken mods

After a breaking update, suppose a handful of 288 mods fail to load. Testing each costs 288 launches. **Group testing**, invented by Robert Dorfman in 1943 to screen soldiers for syphilis during the Second World War, tests pools instead. Dorfman's scheme pools items into groups of k, tests each pool once, and retests every member of a failing pool individually. When failures are rare, most pools pass and clear k items in one test. His paper, "The Detection of Defective Members of Large Populations", appeared in *The Annals of Mathematical Statistics* that December.

The best pool size depends on the failure rate p: the expected tests per item are 1/k + 1 − (1 − p)^k, minimised over k. **Binary splitting** is adaptive: test a group, and if it fails, split it in half and test each half, recursing until single mods remain. Hwang's generalised binary splitting refines this and stays close to the theoretical minimum number of tests.

Group testing has two conditions, and mods break both if you are careless:

- **A pool must fail if and only if it contains a broken mod.** Interaction bugs violate this, because a pool can fail from a pair of working mods. Run pair coverage first, or keep pools small.
- **Dependencies come along.** A mod cannot load without its libraries, so every pool includes the libraries its members need, as the third book's dependency-aware bisection did (Chapter 9). Here libraries are installed in every launch.

## 10.4 The module

```python
"""Testing many mods together without testing every combination:
pairwise covering suites for interaction bugs, and group testing for
finding the few broken mods among hundreds."""
import itertools
import math


def pairwise_suite(mods, max_size, incompatible=frozenset()):
    """Greedy suite of test loadouts so that every pair of mods that may be
    installed together is enabled together in at least one test.
    incompatible: pairs (as frozensets) the authors already declared."""
    uncovered = {frozenset(p) for p in itertools.combinations(mods, 2)} - set(incompatible)
    suite = []
    while uncovered:
        # Seed each test with an uncovered pair, then add whatever covers most.
        test = set(next(iter(sorted(uncovered, key=sorted))))
        while len(test) < max_size:
            best, gain = None, 0
            for m in mods:
                if m in test or any(frozenset((m, t)) in incompatible for t in test):
                    continue
                g = sum(1 for t in test if frozenset((m, t)) in uncovered)
                if g > gain:
                    best, gain = m, g
            if best is None:
                break
            test.add(best)
        uncovered -= {frozenset(p) for p in itertools.combinations(test, 2)}
        suite.append(sorted(test))
    return suite


def diagnose(suite, failed):
    """Pairs that occur in some failing test and in no passing test."""
    cleared, suspects = set(), set()
    for test, bad in zip(suite, failed):
        pairs = {frozenset(p) for p in itertools.combinations(test, 2)}
        (suspects if bad else cleared).update(pairs)
    return suspects - cleared


# --- group testing ----------------------------------------------------------------

class Counter:
    """Wraps a test so we can count how many game launches each method costs."""
    def __init__(self, broken):
        self.broken, self.launches = set(broken), 0

    def __call__(self, group):
        self.launches += 1
        return bool(self.broken & set(group))       # True = the group fails


def individual(mods, test):
    return {m for m in mods if test([m])}


def dorfman(mods, test, size):
    found = set()
    for i in range(0, len(mods), size):
        pool = mods[i:i + size]
        if test(pool):
            found |= {m for m in pool if test([m])}
    return found


def binary_splitting(mods, test):
    """Adaptive: test a group; if it fails, split it in half and recurse."""
    if not test(mods):
        return set()
    if len(mods) == 1:
        return set(mods)
    mid = len(mods) // 2
    return binary_splitting(mods[:mid], test) | binary_splitting(mods[mid:], test)


def dorfman_best_size(p):
    """Pool size that minimises expected tests per item: 1/k + 1 - (1-p)^k."""
    best = min(range(2, 60), key=lambda k: 1 / k + 1 - (1 - p) ** k)
    return best, 1 / best + 1 - (1 - p) ** best


def isolate_pair(test, fails):
    """Inside one failing loadout, find a pair that fails together with about
    2*log2(n) launches. fails(group) -> True if launching group fails.
    Assumes the failure needs two mods and neither fails alone."""
    lo, hi = 2, len(test)                     # smallest failing prefix length
    while lo < hi:
        mid = (lo + hi) // 2
        if fails(test[:mid]):
            hi = mid
        else:
            lo = mid + 1
    second = test[lo - 1]
    rest = test[:lo - 1]
    lo, hi = 0, len(rest) - 1                 # largest start that still fails
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if fails(rest[mid:] + [second]):
            lo = mid
        else:
            hi = mid - 1
    return frozenset((rest[lo], second))
```

## 10.5 Testing Tinkerton 3

```python
import math, random
from tinklab import ecosystem, combi

mods = [m for m in ecosystem.generate() if m["category"] != "library"]
popular = [m["id"] for m in sorted(mods, key=lambda m: -m["installs"])[:60]]

# 1. Interaction bugs between pairs of the 60 most-installed mods.
declared = set()            # pairs whose authors already say they are incompatible
pairs = math.comb(len(popular), 2)
print(f"{len(popular)} mods: {pairs} pairs; testing each pair alone = {pairs} launches")
for k in (10, 15, 20):
    suite = combi.pairwise_suite(popular, k, declared)
    bound = math.ceil(pairs / math.comb(k, 2))
    print(f"  up to {k:2} mods per launch: {len(suite):3} launches (lower bound {bound})")

suite = combi.pairwise_suite(popular, 15, declared)
rng = random.Random(4)
hidden = {frozenset(rng.sample(popular, 2)) for _ in range(3)}   # the real bugs
failed = [any(p <= set(t) for p in hidden) for t in suite]
suspects = combi.diagnose(suite, failed)
print(f"\n{sum(failed)} of {len(suite)} launches failed; {len(suspects)} pairs are"
      " in a failing launch and in no passing one")

launches = 0
def fails(group):
    global launches
    launches += 1
    return any(p <= set(group) for p in hidden)

found = {combi.isolate_pair(t, fails) for t, bad in zip(suite, failed) if bad}
print(f"isolating inside each failing launch: {launches} more launches,"
      f" found {len(found & hidden)} of {len(hidden)} bad pairs;"
      f" total {len(suite) + launches} launches instead of {pairs}")

# 2. Group testing: which of 288 mods fail to load on a beta build?
ids = [m["id"] for m in mods]
for n_broken in (6, 30, 90):
    broken = set(random.Random(n_broken).sample(ids, n_broken))
    p = n_broken / len(ids)
    size, per_item = combi.dorfman_best_size(p)
    row = []
    for name, method in (("one by one", lambda t: combi.individual(ids, t)),
                         (f"Dorfman k={size}", lambda t: combi.dorfman(ids, t, size)),
                         ("binary splitting", lambda t: combi.binary_splitting(ids, t))):
        t = combi.Counter(broken)
        assert method(t) == broken
        row.append(f"{name}: {t.launches}")
    print(f"{n_broken:2} broken (p={p:.2f}): " + ", ".join(row))
```

It prints:

```
Output
60 mods: 1770 pairs; testing each pair alone = 1770 launches
  up to 10 mods per launch:  61 launches (lower bound 40)
  up to 15 mods per launch:  28 launches (lower bound 17)
  up to 20 mods per launch:  16 launches (lower bound 10)

4 of 28 launches failed; 230 pairs are in a failing launch and in no passing one
isolating inside each failing launch: 23 more launches, found 3 of 3 bad pairs; total 51 launches instead of 1770
 6 broken (p=0.02): one by one: 288, Dorfman k=7: 84, binary splitting: 73
30 broken (p=0.10): one by one: 288, Dorfman k=4: 176, binary splitting: 231
90 broken (p=0.31): one by one: 288, Dorfman k=3: 285, binary splitting: 397
```

**Pairs.** With up to 15 mods per launch, 28 launches cover all 1,770 pairs of the 60 most-installed mods. The lower bound, the number of launches if every launch covered only new pairs, is 17, so the greedy suite is within a factor of two of anything possible. Three hidden bad pairs made 4 launches fail. After clearing pairs seen in passing launches, 230 suspects remained, too many to test one by one; isolating the pair inside each failing launch took 23 more launches and found all three. In total, 51 launches did the work of 1,770.

**Several broken mods.** With 6 broken mods out of 288, binary splitting needs 73 launches and Dorfman pools of 7 need 84, against 288 one at a time. With 30 broken the advantage shrinks, and with 90 broken (31%) pooling is no better than testing each mod, and binary splitting is worse: almost every group fails, so the splits only add launches. Group testing pays when failures are rare. After a big breaking update like 2.0, which broke 24% of mods, test individually, or pool only the mods a model like Chapter 11's rates as safe.

## 10.6 In practice

- **Launches are not free or identical.** A launch can fail for reasons nothing to do with mods: a flaky graphics driver, a slow disk. Repeat a failing launch before trusting it.
- **Automate the launch.** Every method here assumes a script can start the game with a given mod set and report pass or fail: the third book's Chapter 9 built that harness for bisection, and the same harness serves here.
- **Use structure.** Mods that touch nothing in common cannot clash through data or hooks. Chapter 6's static checker can remove most pairs from the suite before you build it; Exercise 10.2 does this.

## Exercises

1. How many launches does a covering suite need for all 288 non-library mods with up to 20 mods per launch? Compare with the lower bound and with the number of pairs.
2. Use Chapter 6's static checker to keep only pairs that share a data path, a data prefix or a hook target, and build a covering suite for just those pairs among the 60 popular mods. How many launches does it take?
3. Write `generalised_binary_splitting(mods, test, d)` that first tests groups of size 2^a, with a chosen from the expected number of broken mods d as in Hwang's method, and compare its launch count with plain binary splitting for 6 broken mods.

# Part IV: Machine Learning and AI
