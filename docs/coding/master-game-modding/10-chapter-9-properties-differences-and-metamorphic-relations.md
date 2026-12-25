# Chapter 9: Properties, Differences and Metamorphic Relations


A unit test checks one example: "this mod list sorts to this order". A **property** checks a rule over thousands of generated examples: "every mod loads after the mods it needs". When the rule fails, a property-based testing tool **shrinks** the failing example to a small one a person can read. This chapter builds a small property-based testing library and uses it three ways: to test a rule, to compare two implementations, and to test a program whose correct output you do not know.

## 9.1 Properties and shrinking

Koen Claessen and John Hughes introduced QuickCheck for Haskell at ICFP in 2000, and the idea has spread to every language; Hypothesis is the best-known Python version. The ingredients are:

- **Generators** that produce random values of a type: integers in a range, lists, tuples, and values built from them.
- **A property**, a function that returns true for every valid input.
- **A shrinker** for each generator, which proposes smaller versions of a value: shorter lists, smaller numbers.

When a property fails, the tool repeatedly tries the shrinker's candidates and keeps any that still fail, until no candidate fails. The result is usually small enough to understand at a glance.

## 9.2 The library

```python
"""A small property-based testing library in the spirit of QuickCheck and
Hypothesis: generate random inputs, and when a property fails, shrink the
input to a small counterexample a person can read."""
import random


class Gen:
    def __init__(self, generate, shrink=lambda v: iter(())):
        self.generate, self.shrink = generate, shrink

    def map(self, f):
        # Shrinking does not pass through map; keep maps at the edges.
        return Gen(lambda r, s: f(self.generate(r, s)))


def integers(lo, hi):
    def shrink(v):
        target = lo if lo > 0 else min(max(0, lo), hi)
        while v != target:
            v = target + (v - target) // 2 if abs(v - target) > 1 else target
            yield v
    return Gen(lambda r, s: r.randint(lo, min(hi, lo + s)), shrink)


def sampled_from(items):
    items = list(items)
    def shrink(v):
        for x in items[:items.index(v)]:
            yield x
    return Gen(lambda r, s: r.choice(items), shrink)


def lists(elem, max_len=20):
    def gen(r, s):
        return [elem.generate(r, s) for _ in range(r.randint(0, min(max_len, s)))]

    def shrink(v):
        n = len(v)
        size = n // 2
        while size >= 1:                       # drop chunks, big ones first
            for i in range(0, n - size + 1, size):
                yield v[:i] + v[i + size:]
            size //= 2
        for i, x in enumerate(v):              # then shrink single elements
            for smaller in elem.shrink(x):
                yield v[:i] + [smaller] + v[i + 1:]
    return Gen(gen, shrink)


def tuples(*gens):
    def shrink(v):
        for i, g in enumerate(gens):
            for smaller in g.shrink(v[i]):
                yield v[:i] + (smaller,) + v[i + 1:]
    return Gen(lambda r, s: tuple(g.generate(r, s) for g in gens), shrink)


def check(prop, gen, runs=300, seed=0):
    """Return None if prop held on every input, else (smallest failing input,
    the input first found, number of tests run, shrink steps)."""
    rng = random.Random(seed)
    for i in range(runs):
        size = 1 + i * 30 // runs                # start small, grow
        value = gen.generate(rng, size)
        if not _holds(prop, value):
            first, steps = value, 0
            improved = True
            while improved:
                improved = False
                for smaller in gen.shrink(value):
                    if not _holds(prop, smaller):
                        value, steps, improved = smaller, steps + 1, True
                        break
            return value, first, i + 1, steps
    return None


def _holds(prop, value):
    try:
        return bool(prop(value))
    except Exception:                            # noqa: BLE001 - a crash is a failure
        return False
```

Generation starts small and grows (`size`), because small failing inputs are easier to shrink and many bugs show up early. The list shrinker drops chunks before shrinking single elements, which removes irrelevant parts quickly.

## 9.3 The code under test

`tinklab/order.py` holds two load-order sorters and two version comparisons. In each pair, the first is correct and the second is a shortcut someone might write: sort mods by how many dependencies they have, and compare version strings as text.

```python
"""Two ways to compute a load order, and two ways to compare versions.
In each pair the first is correct and the second has a bug that looks fine
on everyday inputs."""
import heapq


def load_order(deps):
    """deps: {mod: [mods it needs]}. Kahn's algorithm, ties broken by name."""
    indeg = {m: 0 for m in deps}
    users = {m: [] for m in deps}
    for m, ds in deps.items():
        for d in ds:
            if d in deps:
                indeg[m] += 1
                users[d].append(m)
    ready = [m for m, n in indeg.items() if n == 0]
    heapq.heapify(ready)
    out = []
    while ready:
        m = heapq.heappop(ready)
        out.append(m)
        for u in users[m]:
            indeg[u] -= 1
            if indeg[u] == 0:
                heapq.heappush(ready, u)
    if len(out) != len(deps):
        raise ValueError("dependency cycle")
    return out


def load_order_quick(deps):
    """A shortcut someone wrote: load mods with fewer dependencies first."""
    return sorted(deps, key=lambda m: (len(deps[m]), m))


def version_key(v):
    return tuple(int(x) for x in v.split("."))


def newer(a, b):
    return version_key(a) > version_key(b)


def newer_quick(a, b):
    """Compares the strings directly. Right for 1.2.0 and 1.3.0..."""
    return a > b
```

## 9.4 Three kinds of test

```python
import itertools, random
from tinklab import props as p, order, ecosystem, conflicts, scan

# --- 1. A property: every mod loads after the mods it needs ---------------------
# Generate small acyclic graphs: mod i may only depend on mods with lower numbers.
def graph_from(edges):
    names = [f"m{i}" for i in range(6)]
    deps = {n: [] for n in names}
    for a, b in edges:
        if a > b and names[b] not in deps[names[a]]:
            deps[names[a]].append(names[b])
    return deps

edges = p.lists(p.tuples(p.integers(0, 5), p.integers(0, 5)), max_len=12)

def respects_deps(sorter):
    def prop(e):
        deps = graph_from(e)
        out = sorter(deps)
        pos = {m: i for i, m in enumerate(out)}
        return sorted(out) == sorted(deps) and all(pos[d] < pos[m] for m in deps for d in deps[m])
    return prop

for sorter in (order.load_order, order.load_order_quick):
    result = p.check(respects_deps(sorter), edges)
    if result is None:
        print(f"{sorter.__name__}: property held on 300 inputs")
    else:
        small, first, n, steps = result
        print(f"{sorter.__name__}: fails after {n} tests; {len(first)} edges shrunk"
              f" to {small} in {steps} steps")
        print("   deps:", {k: v for k, v in graph_from(small).items() if v},
              "-> order", sorter(graph_from(small)))

# --- 2. A differential test: the quick version comparison against the real one ---
# map() would lose shrinking, so generate the numbers and build the strings
# inside the property.
nums = p.tuples(*(p.integers(0, 12) for _ in range(6)))
def agree(t):
    a, b = ".".join(map(str, t[:3])), ".".join(map(str, t[3:]))
    return order.newer(a, b) == order.newer_quick(a, b)
small, first, n, steps = p.check(agree, nums)
a, b = ".".join(map(str, small[:3])), ".".join(map(str, small[3:]))
print(f"\nnewer_quick disagrees after {n} tests: is {a} newer than {b}?"
      f" real: {order.newer(a, b)}, quick: {order.newer_quick(a, b)}")

# --- 3. A metamorphic test: load order must not matter for mods that do not conflict
mods = [m for m in ecosystem.generate() if m["category"] != "library"]
scans = {m["id"]: scan.scan(m["script"]) for m in mods}
codes = {m["id"]: compile(m["script"], m["id"], "exec") for m in mods}
rng = random.Random(1)
checked = 0
for _ in range(200):
    group = rng.sample(mods, 5)
    if any(conflicts.static_conflicts(scans[a["id"]], scans[b["id"]], conservative=True)
           for a, b in itertools.combinations(group, 2)):
        continue
    states = set()
    for perm in itertools.permutations(group):
        g = conflicts.FakeGame()
        for m in perm:
            g.run(m["id"], codes[m["id"]])
        states.add(tuple(sorted(g.data.items())))
    checked += 1
    assert len(states) == 1, [m["id"] for m in group]
print(f"\nmetamorphic test: {checked} conflict-free groups of 5, all 120 orders"
      " each gave identical game data")
```

It prints:

```
Output
load_order: property held on 300 inputs
load_order_quick: fails after 117 tests; 11 edges shrunk to [(3, 0), (3, 1), (5, 3)] in 6 steps
   deps: {'m3': ['m0', 'm1'], 'm5': ['m3']} -> order ['m0', 'm1', 'm2', 'm4', 'm5', 'm3']

newer_quick disagrees after 111 tests: is 6.2.0 newer than 6.11.0? real: False, quick: True

metamorphic test: 28 conflict-free groups of 5, all 120 orders each gave identical game data
```

**A property.** The correct sorter held on 300 generated graphs. The shortcut failed on the 117th, and shrinking turned an 11-edge graph into three edges in six steps: `m3` needs `m0` and `m1`, and `m5` needs only `m3`. The shortcut puts `m5` before `m3` because `m5` has fewer dependencies. Nobody would hand-write that test, but once you see it, the bug is obvious.

**A differential test.** There is no simple property for "is a newer than b", but there is a reference implementation. Generate inputs and check that the two agree. They disagreed on the 111th: as text, `6.2.0` sorts after `6.11.0`, so the shortcut calls it newer. Notice that the shrinker stopped at `6.2.0` and `6.11.0` rather than something like `0.2.0` and `0.10.0`. It shrinks one number at a time, and shrinking either `6` alone makes the bug disappear, because the first parts would then differ. That is a **local minimum**. Hypothesis shrinks harder, and real tools shrink in more ways for this reason; the counterexample is still small enough to read.

Differential testing is how to check a rewrite. If you replace a mod manager's resolver or patch engine with a faster one, run both on millions of generated inputs and investigate every disagreement. It also works across versions of a game: run the same mods against 2.0 and 2.1 test builds and diff the resulting game data.

**A metamorphic test.** Often you cannot say what the right output is, but you can say how outputs must relate. Load order must not matter for mods that do not conflict: any permutation of the same conflict-free mods must give the same game data. The test picked groups of five mods, kept the 28 groups whose members pass Chapter 6's conservative static check pairwise, ran each group in all 120 orders and checked that the data was identical every time. It was. If it had not been, either the static checker missed a conflict or the game has order-dependent behaviour it should not have; both are worth knowing.

Metamorphic relations are everywhere in modding:

| Change to the input | What must stay the same |
| --- | --- |
| Reorder mods that do not conflict | Final game data |
| Add a mod that touches nothing | Every other mod's effects |
| Save, then load | Game state, apart from documented fields |
| Apply a patch, then its inverse | The original data |
| Rename a mod's folder | Its behaviour (unless it reads its own path) |

## 9.5 Writing good properties

1. **State a rule the code promises,** not a restatement of how it works. "Every mod comes after its dependencies" is a promise; "the output equals what Kahn's algorithm produces" is just another implementation.
2. **Generate realistic inputs,** including edge cases: empty lists, one item, duplicates, and the largest sizes you support.
3. **Keep generators shrinkable.** In `props_demo.py`, the versions are built inside the property from shrinkable integers, because `Gen.map` drops shrinking.
4. **Save every counterexample** as a regular unit test, so the bug cannot come back.

## Exercises

1. Write a property for `load_order` that checks it raises `ValueError` whenever the generated graph has a cycle, and never otherwise. You will need a generator that can produce cycles.
2. Improve the integer-tuple shrinker so it also tries shrinking pairs of positions by the same amount, and show it shrinks the version counterexample further.
3. Write a metamorphic test for Chapter 5's scanner: renaming the API alias (`from tinkerton import api as t`, with every `api.` replaced by `t.`) must not change any scan result. Run it on all 300 mods.
