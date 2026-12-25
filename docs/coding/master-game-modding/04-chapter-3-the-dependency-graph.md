# Chapter 3: The Dependency Graph


Every ecosystem has a shape, and the shape is set by dependencies. A few libraries are needed by most mods, and the authors of those libraries hold more of the ecosystem in their hands than anyone else. This chapter measures that shape: who depends on whom, how far a failure spreads, and which accounts could do the most harm if they were misused.

## 3.1 Edges and their direction

Draw an arrow from each mod to each mod it requires. Two questions need the arrows read in opposite directions:

- **What does this mod need?** Follow arrows forward. This is what a resolver does.
- **What breaks if this mod breaks?** Follow arrows backwards, from a library to everything that requires it, directly or through other mods. The number of mods you reach is the library's **reach**.

Reach matters more than direct dependents. A library with 5 direct dependents, one of which is itself a library with 100 dependents, can take down 105 mods.

## 3.2 PageRank for libraries

Reach treats every dependent equally. PageRank, introduced by Brin and Page to rank web pages, weighs them: a mod is important if important mods depend on it. Their formula, for a page A linked to by pages T1 to Tn, is PR(A) = (1 − d) + d(PR(T1)/C(T1) + ... + PR(Tn)/C(Tn)), where C(T) is the number of links out of T and d is a damping factor that they "usually set to 0.85". In the random-surfer picture, someone follows links at random and now and then jumps to a random page; a page's rank is how often they land there.

For mods, point the edges from each mod to its dependencies, so importance flows down to the libraries. Mods with no dependencies are "dangling" nodes with nowhere to send their rank; the usual fix, used below, spreads their rank evenly over all mods.

## 3.3 Cycles

Dependency cycles (A needs B, B needs A) break simple resolvers and load-order sorts. Tarjan's algorithm finds them in one pass by computing **strongly connected components**: groups of mods that can all reach each other. Any component with more than one member is a cycle. The version below is written without recursion, because a long chain of dependencies would otherwise hit Python's recursion limit.

## 3.4 Author reach

Zimmermann, Staicu, Tenny and Pradel studied the npm registry, then over 800,000 packages, and showed that a very small number of maintainer accounts could reach most of the ecosystem: if any of those accounts were taken over, an attacker could push malicious code to a huge share of packages through the dependency graph. Mod ecosystems have the same shape and the same risk. An author's reach is the number of distinct mods affected if every mod they own shipped a bad update: their own mods plus everything that depends on them.

## 3.5 The graph module

```python
"""The dependency graph of an ecosystem: who depends on whom, which mods
everything rests on, and which authors could break the most."""
from collections import defaultdict, deque


def dependents_map(mods):
    """dep id -> set of mods that list it directly."""
    rev = defaultdict(set)
    for m in mods:
        for d in m["deps"]:
            rev[d].add(m["id"])
    return rev


def reach(mods):
    """For every mod, how many mods depend on it directly or transitively.
    If it broke, this many mods could break with it."""
    rev = dependents_map(mods)
    out = {}
    for m in mods:
        seen, queue = set(), deque([m["id"]])
        while queue:
            for nxt in rev.get(queue.popleft(), ()):
                if nxt not in seen:
                    seen.add(nxt)
                    queue.append(nxt)
        out[m["id"]] = len(seen)
    return out


def pagerank(mods, d=0.85, iters=100, tol=1e-12):
    """PageRank with edges from each mod to the mods it depends on, so
    importance flows to the libraries underneath. Mods with no dependencies
    spread their rank evenly (the usual fix for 'dangling' nodes)."""
    ids = [m["id"] for m in mods]
    n = len(ids)
    out = {m["id"]: m["deps"] for m in mods}
    pr = {i: 1 / n for i in ids}
    for _ in range(iters):
        dangling = sum(pr[i] for i in ids if not out[i])
        new = {i: (1 - d) / n + d * dangling / n for i in ids}
        for i in ids:
            for dep in out[i]:
                new[dep] += d * pr[i] / len(out[i])
        delta = sum(abs(new[i] - pr[i]) for i in ids)
        pr = new
        if delta < tol:
            break
    return pr


def cycles(mods):
    """Strongly connected components with more than one member (Tarjan's
    algorithm, written without recursion). Each is a dependency cycle."""
    graph = {m["id"]: m["deps"] for m in mods}
    index, low, on_stack, stack, comps = {}, {}, set(), [], []
    counter = 0
    for root in graph:
        if root in index:
            continue
        work = [(root, iter(graph[root]))]
        index[root] = low[root] = counter; counter += 1
        stack.append(root); on_stack.add(root)
        while work:
            node, children = work[-1]
            advanced = False
            for child in children:
                if child not in index:
                    index[child] = low[child] = counter; counter += 1
                    stack.append(child); on_stack.add(child)
                    work.append((child, iter(graph.get(child, []))))
                    advanced = True
                    break
                if child in on_stack:
                    low[node] = min(low[node], index[child])
            if advanced:
                continue
            work.pop()
            if work:
                low[work[-1][0]] = min(low[work[-1][0]], low[node])
            if low[node] == index[node]:
                comp = []
                while True:
                    x = stack.pop(); on_stack.discard(x); comp.append(x)
                    if x == node:
                        break
                if len(comp) > 1:
                    comps.append(sorted(comp))
    return comps


def author_risk(mods):
    """How many distinct mods an author could affect if their account were
    misused: their own mods plus everything that depends on them."""
    rev = dependents_map(mods)
    owned = defaultdict(set)
    for m in mods:
        owned[m["author"]].add(m["id"])
    risk = {}
    for author, own in owned.items():
        seen, queue = set(own), deque(own)
        while queue:
            for nxt in rev.get(queue.popleft(), ()):
                if nxt not in seen:
                    seen.add(nxt)
                    queue.append(nxt)
        risk[author] = (len(own), len(seen))
    return risk
```

## 3.6 The shape of Tinkerton 3

```python
from tinklab import ecosystem, graph

mods = ecosystem.generate()
by_id = {m["id"]: m for m in mods}
direct = graph.dependents_map(mods)
far = graph.reach(mods)
pr = graph.pagerank(mods)

print("mods with at least one dependency:", sum(1 for m in mods if m["deps"]))
print("\ntop 5 by PageRank:")
print(f"{'mod':5} {'name':18} {'direct':>6} {'reach':>5} {'pagerank':>8}")
for i in sorted(pr, key=pr.get, reverse=True)[:5]:
    print(f"{i:5} {by_id[i]['name']:18} {len(direct.get(i, ())):>6} {far[i]:>5} {pr[i]:8.4f}")

share = sum(1 for m in mods if far[m["id"]] > 0) / len(mods)
print(f"\nmods that something else depends on: {share:.0%}")
print("dependency cycles:", graph.cycles(mods))

risk = graph.author_risk(mods)
print("\nauthors who could affect the most mods:")
for a, (own, affects) in sorted(risk.items(), key=lambda kv: -kv[1][1])[:4]:
    print(f"  {a}: owns {own:2}, could affect {affects:3} ({affects/len(mods):.0%})")
```

It prints:

```
Output
mods with at least one dependency: 171

top 5 by PageRank:
mod   name               direct reach pagerank
m000  Ultimate Config        81   113   0.1530
m005  Tiny Config            59    68   0.0848
m001  Smart Utilities        32    38   0.0446
m002  Smart Shared           35    39   0.0421
m011  Deep Config             5     6   0.0087

mods that something else depends on: 11%
dependency cycles: []

authors who could affect the most mods:
  author11: owns 10, could affect 117 (39%)
  author00: owns 51, could affect 105 (35%)
  author44: owns  4, could affect  43 (14%)
  author25: owns  2, could affect  40 (13%)
```

Four findings stand out.

1. **Concentration.** Ultimate Config (`m000`) is required directly by 81 mods and reaches 113, which is 38% of the ecosystem. Only 11% of mods have anything depending on them at all. That is the classic shape: most mods are leaves, and a handful hold the rest up.
2. **PageRank agrees with reach at the top but not below it.** Smart Utilities (`m001`) has fewer direct dependents than Smart Shared (`m002`) but slightly higher PageRank, because its dependents are themselves depended on.
3. **No cycles.** The generator only lets a mod depend on mods that existed before it, so cycles cannot form. Real ecosystems are messier; Exercise 3.1 plants one.
4. **Author reach.** `author11` owns 10 mods but could affect 117, almost two in five. `author00` owns 51 mods, far more than anyone else, but reaches fewer, because most of those mods are leaves. Counting mods per author would have pointed at the wrong person.

## 3.7 What to do with the answer

Graph metrics are a starting point for decisions, not a verdict on people.

- **Review effort follows reach.** A platform reviewing updates by hand should start with high-reach libraries.
- **Account security follows author reach.** Two-factor sign-in and signed releases (third book, Chapter 8) matter most for the few accounts with large reach.
- **Funding follows reach too.** If 38% of the ecosystem rests on one library, its maintainer's burnout is everyone's problem; the second book's chapter on sustaining a project applies.
- **Publish aggregates.** "One account could affect 39% of mods" makes the case. Naming that account in public does not help anyone and can put a volunteer at risk.

## Exercises

1. Make `m011` depend on `m020` and `m020` depend on `m011`, and show that `cycles` finds the cycle. Then explain what a resolver from the third book should report to the player.
2. PageRank depends on the damping factor. Compute the top five mods with d = 0.5 and d = 0.95 and say how the ranking changes and why.
3. "If a library breaks, how many players are affected?" is a better question than "how many mods?". Write `player_reach(mods)` that sums the installs of every mod in a library's reach, and compare its top five with the reach top five.
