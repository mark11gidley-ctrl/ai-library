# Chapter 9: Modpacks: Reproducible, Testable, Bisectable


A modpack is a curated set of mods with fixed versions and settings, shipped as one installable unit. Large packs contain hundreds of mods. When a pack works, it works because a curator tested that exact combination; when it breaks, someone has to find which of hundreds of mods, or which combination of them, is responsible. This chapter covers building packs that every player gets identically, testing them automatically, and finding culprits with as few game launches as possible.

## 9.1 Reproducible packs

A pack is reproducible when two players who install it get byte-identical mods and settings. That needs four things.

1. **A lockfile** with exact versions and archive hashes (3.7), not just ranges.
2. **Pinned settings.** Config files are part of the pack, versioned with it, and applied with the three-way merge of 5.5 so that player edits survive pack updates.
3. **Load order in the pack**, derived from dependencies where possible and written down where the curator chose it by hand.
4. **The game version** the pack was tested with, and a launcher that warns when the installed game differs.

With those in place, "it crashes for me" becomes a reproducible bug, because the curator can install exactly what the player has.

## 9.2 Testing a pack automatically

The cheapest useful test is a **smoke test**: launch the game with the pack, load a test world, run a few hundred ticks, save, quit, and check the log for errors. It catches most load-order mistakes, missing dependencies and crashes on start. Most games can be launched headless or with a dedicated server build that makes this practical in continuous integration (second book, Chapter 13).

When the smoke test fails, the question is which mod caused it. Bisection answers that with few launches, and launches are the expensive part.

## 9.3 Bisection with dependencies

Git's `git bisect` uses binary search to find the commit that introduced a bug, and `git bisect run` drives the search with a script whose exit code says good (0), bad (1 to 127 except 125) or untestable (125). Mod bisection applies the same idea to a set of mods: enable half, launch, keep the half that still fails, and repeat. A pack of 64 mods takes six launches instead of up to 64.

Mods have dependencies, which makes this subtler than it looks. You cannot enable a mod without its dependencies, so each test enables a half *plus its dependencies*. The dependencies can belong to the other half. A naive bisection then tests mods it believes it excluded and can blame the wrong half. The fix is to keep suspects in dependency order, libraries before the mods that use them, and always test a prefix of that order: everything a prefix needs is then inside the prefix or already ruled out.

When the failure needs two or more mods together, for example two mods that each edit the same recipe in incompatible ways, bisection cannot find it at all, because no half contains both. **Delta debugging** can. Andreas Zeller and Ralf Hildebrandt's ddmin algorithm, published in IEEE Transactions on Software Engineering in 2002, reduces a failing input to a subset that still fails and from which no single element can be removed. Their paper reduced a Mozilla browser crash after 95 user actions to the 3 actions that mattered, and 896 lines of HTML to the single line that caused a failure, in 139 automated test runs. A failing modpack is exactly such an input.

ddmin splits the input into n parts and tests each part, then each complement (everything except one part). If a part fails alone, it continues with that part. If a complement fails, it drops the part that was left out. If neither, it splits more finely. It stops when it cannot remove any single element.

```python
"""Finding the mods behind a failure: bisection that respects dependencies,
and delta debugging (ddmin) for failures that need several mods together."""


def closure(mods, deps):
    """Add every dependency of every mod in the set."""
    out, stack = set(), list(mods)
    while stack:
        m = stack.pop()
        if m not in out:
            out.add(m)
            stack += deps.get(m, [])
    return out


def topo_order(mods, deps):
    """Dependencies before the mods that need them; otherwise keep the order."""
    out, seen = [], set()
    def visit(m, stack=()):
        if m in seen:
            return
        if m in stack:
            raise ValueError(f"dependency cycle through {m}")
        for d in deps.get(m, []):
            visit(d, stack + (m,))
        seen.add(m)
        out.append(m)
    for m in mods:
        visit(m)
    return [m for m in out if m in set(mods)]


def bisect_mods(mods, deps, fails):
    """Binary search for one culprit, assuming one mod alone causes the failure.

    Suspects are kept in dependency order and each test enables a prefix of
    them. A prefix's dependencies all sit inside the prefix (or outside the
    suspects), so a test never drags in a suspect from the other side."""
    suspects = topo_order(mods, deps)
    tests = 0
    while len(suspects) > 1:
        prefix = suspects[: len(suspects) // 2]
        tests += 1
        if fails(closure(prefix, deps)):
            suspects = prefix
        else:
            suspects = suspects[len(prefix):]
    return suspects[0], tests


def ddmin(items, fails):
    """Zeller and Hildebrandt's minimizing delta debugging: return a subset that
    still fails, from which no single element can be removed."""
    items, n, tests = list(items), 2, 0
    while len(items) >= 2:
        size = len(items) // n
        chunks = [items[i:i + size] for i in range(0, len(items), size)]
        reduced = False
        for i, chunk in enumerate(chunks):                    # try each subset
            tests += 1
            if fails(chunk):
                items, n, reduced = chunk, 2, True
                break
        if not reduced:
            for i in range(len(chunks)):                      # try each complement
                comp = [x for j, c in enumerate(chunks) if j != i for x in c]
                tests += 1
                if fails(comp):
                    items, n, reduced = comp, max(n - 1, 2), True
                    break
        if not reduced:
            if n >= len(items):
                break
            n = min(len(items), n * 2)
    return items, tests
```

## 9.4 Finding culprits

The demonstration uses a 64-mod pack with a small dependency web and simulated crashes. In real use, `fails` launches the game with the given mods and returns whether the smoke test failed.

```python
import sys; sys.path.insert(0, "..")
from tinkerton3.bisect import bisect_mods, ddmin, closure

mods = [f"mod{i:02}" for i in range(64)]
deps = {"mod41": ["mod03"], "mod42": ["mod41"], "mod17": ["mod03"]}

# Case 1: mod42 alone crashes the game (it needs mod41, which needs mod03).
calls = []
def crashes(enabled):
    calls.append(len(enabled))
    return "mod42" in enabled
culprit, tests = bisect_mods(mods, deps, crashes)
print(f"bisect: {culprit} after {tests} launches (largest launch had {max(calls)} mods)")
print("launching it also needs:", sorted(closure([culprit], deps) - {culprit}))

# Case 1b: the culprit is mod60, a library that mod05 depends on. A naive
# bisection enables mod00-mod31, which pulls in mod60, and blames the wrong half.
deps2 = deps | {"mod05": ["mod60"]}
def naive(mods, deps, fails):
    s = list(mods)
    while len(s) > 1:
        half = s[: len(s) // 2]
        s = half if fails(closure(half, deps)) else s[len(s) // 2:]
    return s[0]
print("naive bisect blames:", naive(mods, deps2, lambda e: "mod60" in e))
culprit, tests = bisect_mods(mods, deps2, lambda e: "mod60" in e)
print(f"dependency-aware bisect: {culprit} after {tests} launches")

# Case 2: the crash needs two mods together: mod09 and mod50 each edit the
# same recipe. Plain bisection cannot find a pair; ddmin can.
def crashes_pair(enabled):
    enabled = closure(enabled, deps)
    return "mod09" in enabled and "mod50" in enabled
found, tests = ddmin(mods, crashes_pair)
print(f"ddmin: {found} after {tests} launches")

# Case 3: three mods are needed together; two of them depend on mod03.
def crashes_three(enabled):
    enabled = closure(enabled, deps)
    return {"mod17", "mod42", "mod60"} <= enabled
found, tests = ddmin(mods, crashes_three)
print(f"ddmin: {found} after {tests} launches -> with deps {sorted(closure(found, deps))}")
```

```
Output
bisect: mod42 after 6 launches (largest launch had 32 mods)
launching it also needs: ['mod03', 'mod41']
naive bisect blames: mod05
dependency-aware bisect: mod60 after 6 launches
ddmin: ['mod09', 'mod50'] after 80 launches
ddmin: ['mod17', 'mod42', 'mod60'] after 130 launches -> with deps ['mod03', 'mod17', 'mod41', 'mod42', 'mod60']
```

The naive bisection blamed mod05, an innocent mod whose only fault was depending on the real culprit. That is the kind of wrong answer that sends a pack curator to shout at the wrong author. The dependency-aware version found mod60 in the same six launches.

ddmin found the interacting pair in 80 launches and the triple in 130. That sounds expensive next to six, but it is finding something bisection cannot find at all, and the alternative, testing all 2,016 pairs of 64 mods, is far worse. In practice, run bisection first; if it ends on a mod that does not fail alone, switch to ddmin.

## 9.5 Making launches cheaper

Every launch in a culprit search costs real time, so reduce the cost of each.

- **Fail fast.** Stop the game as soon as the error appears in the log, rather than waiting for the full smoke test.
- **Treat "cannot test" separately.** If a subset cannot even load, for example because of a missing optional integration, that is neither good nor bad, which is why `git bisect run` reserves exit code 125 for it. Exercise 9.2 adds this to the bisector.
- **Cache results.** The same subset is sometimes tested twice in ddmin. Remember results by the frozen set of enabled mods.
- **Run in parallel.** ddmin's subset and complement tests within a round are independent and can run on several machines at once.

## Exercises

1. Wrap `fails` in a cache keyed by `frozenset(enabled)` and count how many of ddmin's 130 launches in Case 3 were repeats.
2. Add "cannot test" support to `bisect_mods`: `fails` may return `None` for a subset that cannot be tested. Skip such prefixes by trying a slightly smaller prefix, and stop with a list of remaining suspects if no progress is possible.
3. Write `pack_diff(old_lock, new_lock)` that compares two lockfiles and reports added, removed and changed mods. Then write `bisect_update(old_lock, new_lock, fails)` that finds which single changed mod breaks a pack after an update, testing only the changes.
