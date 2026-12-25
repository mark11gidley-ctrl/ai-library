# Chapter 3: Dependency Resolution That Explains Itself


The first book (8.3) introduced version ranges in mod manifests. A mod manager with a dozen mods can check them one by one. A platform with hundreds of mods, each with several versions and each declaring dependencies and incompatibilities, needs a resolver: a program that finds one version of each mod such that every requirement holds, or proves that none exists and explains why. This chapter builds one and shows why the explanation matters as much as the answer.

## 3.1 The problem

Each mod version declares two kinds of rule.

- **Requires:** `farming 1.2.0` requires `corelib >=1.4.0` and `uikit >=2.0.0`.
- **Breaks:** `newmaps 1.0.0` breaks every version of `oldmaps`.

The player supplies a list of mods they want, possibly with ranges. The resolver must pick exactly one version of each mod it installs. In general this problem is NP-complete: version selection with arbitrary constraints can encode Boolean satisfiability. In practice mod dependency graphs are small and shallow, and a well-built backtracking search solves them in milliseconds. The hard part is not speed. It is telling a player, in words they understand, why their list cannot work.

## 3.2 Versions and ranges

Semantic Versioning 2.0.0 defines a version as MAJOR.MINOR.PATCH with an optional pre-release after a hyphen and optional build metadata after a plus sign. Its precedence rules say that a pre-release sorts below its release (`1.0.0-alpha` < `1.0.0`), that pre-release identifiers are compared one at a time with numeric identifiers compared as numbers and ranking below alphanumeric ones, that a longer set of identifiers ranks higher when all earlier ones are equal, and that build metadata is ignored for precedence.

The specification does not define ranges. The caret (`^`) and tilde (`~`) operators that mod manifests use come from package managers such as npm and Cargo, and different tools differ in the details. Tinkerton 3 uses the common meanings:

- `^1.2.0` means `>=1.2.0 <2.0.0`. Below 1.0.0, the caret is narrower: `^0.3.1` means `>=0.3.1 <0.4.0`, because pre-1.0 minor versions are allowed to break things.
- `~1.2.0` means `>=1.2.0 <1.3.0`.
- Bounds can be combined with spaces (AND), alternatives with `||` (OR), and `*` matches anything.
- A pre-release only matches a range that names a pre-release of the same version, so `^1.0.0` does not quietly install `1.1.0-rc.1`.

```python
"""Semantic versions and version constraints, enough for a mod loader."""
import re

_V = re.compile(r"^(\d+)\.(\d+)\.(\d+)(?:-([0-9A-Za-z.-]+))?(?:\+[0-9A-Za-z.-]+)?$")


class Version:
    def __init__(self, text):
        m = _V.match(text.strip())
        if not m:
            raise ValueError(f"not a semantic version: {text!r}")
        self.text = text.strip()
        self.core = tuple(int(g) for g in m.group(1, 2, 3))
        self.pre = tuple(m.group(4).split(".")) if m.group(4) else ()

    def _key(self):
        # A release sorts after its pre-releases: 1.0.0-rc.1 < 1.0.0.
        pre = tuple((0, int(p)) if p.isdigit() else (1, p) for p in self.pre)
        return (self.core, 0 if self.pre else 1, pre)

    def __lt__(self, o): return self._key() < o._key()
    def __le__(self, o): return self._key() <= o._key()
    def __eq__(self, o): return self._key() == o._key()
    def __hash__(self): return hash(self._key())
    def __repr__(self): return self.text


def _caret_upper(v):
    major, minor, patch = v.core
    if major > 0:
        return Version(f"{major + 1}.0.0")
    if minor > 0:
        return Version(f"0.{minor + 1}.0")
    return Version(f"0.0.{patch + 1}")


class Constraint:
    """'^1.2.0', '~1.2.0', '>=1.0.0 <2.0.0', '1.4.2', '*', joined by '||'."""
    def __init__(self, text):
        self.text = text.strip()
        self.alternatives = []           # list of [(op, Version)]
        for alt in self.text.split("||"):
            parts = []
            for tok in alt.split():
                if tok == "*":
                    continue
                if tok.startswith("^"):
                    v = Version(tok[1:])
                    parts += [(">=", v), ("<", _caret_upper(v))]
                elif tok.startswith("~"):
                    v = Version(tok[1:])
                    parts += [(">=", v), ("<", Version(f"{v.core[0]}.{v.core[1] + 1}.0"))]
                else:
                    m = re.match(r"^(>=|<=|>|<|=)?(.+)$", tok)
                    parts.append((m.group(1) or "=", Version(m.group(2))))
            self.alternatives.append(parts)

    def allows(self, v):
        for parts in self.alternatives:
            ok = True
            for op, bound in parts:
                if op == ">=" and not bound <= v: ok = False
                elif op == ">" and not bound < v: ok = False
                elif op == "<=" and not v <= bound: ok = False
                elif op == "<" and not v < bound: ok = False
                elif op == "=" and not v == bound: ok = False
            # Pre-releases match only if a bound in this range names one.
            if ok and v.pre and not any(b.pre and b.core == v.core for _, b in parts):
                ok = False
            if ok:
                return True
        return False

    def __repr__(self): return self.text
```

A quick check against the precedence chain and some ranges:

```python
from tinkerton3.semver import Version as V, Constraint as C
print(sorted(V(x) for x in ["1.0.0","1.0.0-rc.1","1.0.0-alpha","0.9.9","1.0.0-alpha.2","1.0.0-beta"]))
for c,v in [("^1.2.0","1.9.9"),("^1.2.0","2.0.0"),("^0.3.1","0.3.9"),("^0.3.1","0.4.0"),("~1.2.0","1.3.0"),(">=1.0.0 <2.0.0 || ^3.0.0","3.1.0"),("^1.0.0","1.1.0-rc.1"),(">=1.1.0-rc.1","1.1.0-rc.2")]:
    print(c, v, C(c).allows(V(v)))
```

```
Output
[0.9.9, 1.0.0-alpha, 1.0.0-alpha.2, 1.0.0-beta, 1.0.0-rc.1, 1.0.0]
^1.2.0 1.9.9 True
^1.2.0 2.0.0 False
^0.3.1 0.3.9 True
^0.3.1 0.4.0 False
~1.2.0 1.3.0 False
>=1.0.0 <2.0.0 || ^3.0.0 3.1.0 True
^1.0.0 1.1.0-rc.1 False
>=1.1.0-rc.1 1.1.0-rc.2 True
```

## 3.3 Backtracking with good choices

A resolver is a search. At each step it picks a mod that something requires but no version has been chosen for, tries its versions newest first, and recurses. If it runs out of versions, it goes back and changes an earlier choice. Two choices make this fast in practice.

1. **Most constrained first.** Decide the mod with the fewest remaining candidates. A mod with one possible version is not really a choice, and deciding it early exposes conflicts early.
2. **Check against what is already chosen.** Before trying a version, check that its own requirements and breaks agree with every version already chosen, not only that it satisfies the requirements on it.

The second point is easy to miss. The first draft of this chapter's resolver checked only the rules *on* a candidate, and it happily chose `uikit 3.0.0`, which needs `corelib ^2.0.0`, after it had already chosen `corelib 1.4.0`. The fix is the third check in `_candidates` below.

## 3.4 Learning from conflicts

Plain backtracking has a weakness. Suppose a player has twenty texture packs, each with several versions, plus two mods that can never share a library. The search chooses the texture packs, reaches the two mods, fails, and then dutifully tries every other version of every texture pack, failing identically each time, because the conflict had nothing to do with them.

**Conflict-directed backjumping** fixes this. When a step fails, it returns not just "failed" but the set of earlier decisions that caused the failure. Each decision then checks: was I part of the cause? If not, trying my other versions cannot help, so it passes the failure straight up. If it was, it tries its next version and, if all fail, passes up the union of causes minus itself.

PubGrub, the algorithm Natalie Weizenbaum designed for the Dart package manager pub and announced in April 2018, goes further. It represents every rule as an incompatibility, a set of terms that cannot all be true, and when it hits a conflict it derives a new incompatibility that records the root cause, a technique from SAT solvers called conflict-driven clause learning. Each derived incompatibility remembers the two it came from, which forms a proof, and PubGrub turns that proof into plain English. Backjumping is a smaller step on the same road, and it is enough for most mod platforms.

Here is the resolver, in `tinkerton3/resolve.py`.

```python
"""A backtracking dependency resolver that explains failures.

It uses conflict-directed backjumping: when a choice fails, the resolver
learns which earlier choices caused the failure and jumps straight back to
the most recent of them, instead of trying every alternative in between.
"""
from .semver import Version, Constraint


class Unsatisfiable(Exception):
    def __init__(self, reasons):
        self.reasons = reasons
        super().__init__("\n".join(reasons))


class Resolver:
    def __init__(self, index, backjump=True):
        self.backjump = backjump
        # index: {mod: {version: {"requires": {dep: rng}, "breaks": {dep: rng}}}}
        self.index = {m: {Version(v): meta for v, meta in vs.items()}
                      for m, vs in index.items()}
        self.attempts = 0

    def resolve(self, root_requires):
        reqs = [(dep, Constraint(rng), "your mod list") for dep, rng in root_requires.items()]
        solution, conflict = self._solve({}, reqs, [])
        if solution is None:
            raise Unsatisfiable(conflict[1])
        return {m: v for m, v in sorted(solution.items())}

    # --- internals -------------------------------------------------------
    def _rules_on(self, mod, chosen, reqs):
        """Every constraint touching `mod`: requirements and 'breaks' rules."""
        rules = [(c, src, "requires") for dep, c, src in reqs if dep == mod]
        for other, ver in chosen.items():
            for dep, rng in self.index[other][ver].get("breaks", {}).items():
                if dep == mod:
                    rules.append((Constraint(rng), f"{other} {ver}", "breaks"))
        return rules

    def _candidates(self, mod, chosen, reqs):
        rules = self._rules_on(mod, chosen, reqs)
        ok, blame = [], {}
        for v in sorted(self.index.get(mod, {}), reverse=True):    # newest first
            why = None
            for c, src, kind in rules:
                if (kind == "requires") != c.allows(v):
                    why = (src, kind, c)
                    break
            if why is None:
                # Would this version break something already chosen?
                for dep, rng in self.index[mod][v].get("breaks", {}).items():
                    if dep in chosen and Constraint(rng).allows(chosen[dep]):
                        why = (f"{dep} {chosen[dep]}", "is broken by", Constraint(rng))
                        break
            if why is None:
                # Do this version's own requirements fit what is already chosen?
                for dep, rng in self.index[mod][v].get("requires", {}).items():
                    if dep in chosen and not Constraint(rng).allows(chosen[dep]):
                        why = (f"{dep} {chosen[dep]}", "needs", Constraint(rng))
                        break
            if why is None:
                ok.append(v)
            else:
                blame[v] = why
        return ok, blame

    @staticmethod
    def _source_mod(src):
        return None if src == "your mod list" else src.split()[0]

    def _solve(self, chosen, reqs, path):
        open_mods = sorted({dep for dep, _, _ in reqs if dep not in chosen})
        if not open_mods:
            return dict(chosen), None
        # Decide the most constrained mod first (fewest candidates).
        options = {m: self._candidates(m, chosen, reqs) for m in open_mods}
        mod = min(open_mods, key=lambda m: (len(options[m][0]), m))
        cands, blame = options[mod]

        if mod not in self.index:
            srcs = {src for dep, _, src in reqs if dep == mod}
            causes = {self._source_mod(s) for s in srcs} - {None}
            return None, (causes, [f"{mod} is required by {', '.join(sorted(srcs))}, "
                                   "but no such mod exists in the index"])

        causes, reasons = set(), []
        for v, (src, kind, c) in blame.items():
            if self._source_mod(src):
                causes.add(self._source_mod(src))
        if not cands:
            lines = [f"no version of {mod} can be used:"]
            for v, (src, kind, c) in sorted(blame.items(), reverse=True):
                verb = {"requires": f"requires {mod} {c}",
                        "breaks": f"declares it breaks {mod} {c}",
                        "is broken by": f"is already chosen, and {mod} {v} breaks {src.split()[0]} {c}",
                        "needs": f"is already chosen, but {mod} {v} needs {src.split()[0]} {c}"}[kind]
                lines.append(f"  {mod} {v} is ruled out: {src} {verb}")
            return None, (causes, lines)

        for v in cands:
            self.attempts += 1
            meta = self.index[mod][v]
            new_reqs = reqs + [(d, Constraint(r), f"{mod} {v}")
                               for d, r in meta.get("requires", {}).items()]
            sol, conflict = self._solve({**chosen, mod: v}, new_reqs, path + [mod])
            if sol is not None:
                return sol, None
            c_causes, c_reasons = conflict
            if self.backjump and mod not in c_causes:
                return None, conflict            # backjump: this choice is irrelevant
            causes |= c_causes - {mod}
            reasons += [f"if {mod} is {v}:"] + ["  " + r for r in c_reasons]
        return None, (causes, reasons)


def lockfile(solution, index_hashes):
    """A lockfile pins exact versions and the hash of each archive."""
    return {"lock_version": 1,
            "mods": {m: {"version": str(v), "sha256": index_hashes[(m, str(v))]}
                     for m, v in solution.items()}}
```

Every rule carries its source, either a chosen mod version like `newmaps 1.0.0` or the player's own list. That is what lets a failure name causes, and what lets a decision tell whether it was one of them.

## 3.5 The resolver at work

```python
import sys, json, hashlib; sys.path.insert(0, "..")
from tinkerton3.resolve import Resolver, Unsatisfiable, lockfile

INDEX = {
    "corelib":   {"1.4.0": {}, "2.0.0": {}, "2.1.0": {}},
    "uikit":     {"3.0.0": {"requires": {"corelib": "^2.0.0"}},
                  "2.5.0": {"requires": {"corelib": "^1.2.0"}}},
    "farming":   {"1.2.0": {"requires": {"corelib": ">=1.4.0", "uikit": ">=2.0.0"}}},
    "oldmaps":   {"0.9.0": {"requires": {"corelib": "~1.4.0"}}},
    "newmaps":   {"1.0.0": {"requires": {"corelib": "^2.1.0"},
                            "breaks": {"oldmaps": "*"}}},
}

r = Resolver(INDEX)
sol = r.resolve({"farming": "^1.0.0"})
print("farming alone:", sol, f"({r.attempts} choices)")

r = Resolver(INDEX)
sol = r.resolve({"farming": "^1.0.0", "oldmaps": "*"})
print("farming + oldmaps:", sol, f"({r.attempts} choices)")

hashes = {(m, v): hashlib.sha256(f"{m}-{v}.zip".encode()).hexdigest()[:16]
          for m, vs in INDEX.items() for v in vs}
print(json.dumps(lockfile(sol, hashes), indent=2))

try:
    Resolver(INDEX).resolve({"newmaps": "*", "oldmaps": "*"})
except Unsatisfiable as e:
    print("newmaps + oldmaps cannot be installed together:")
    print(e)

try:
    Resolver(INDEX).resolve({"uikit": "^3.0.0", "oldmaps": "*"})
except Unsatisfiable as e:
    print("uikit 3 + oldmaps cannot be installed together:")
    print(e)
```

```
Output
farming alone: {'corelib': 2.1.0, 'farming': 1.2.0, 'uikit': 3.0.0} (3 choices)
farming + oldmaps: {'corelib': 1.4.0, 'farming': 1.2.0, 'oldmaps': 0.9.0, 'uikit': 2.5.0} (4 choices)
{
  "lock_version": 1,
  "mods": {
    "corelib": {
      "version": "1.4.0",
      "sha256": "d796d0505a72aae9"
    },
    "farming": {
      "version": "1.2.0",
      "sha256": "62823c79e922ec9f"
    },
    "oldmaps": {
      "version": "0.9.0",
      "sha256": "749b5e599a6745fa"
    },
    "uikit": {
      "version": "2.5.0",
      "sha256": "90ecc4f63765a79c"
    }
  }
}
newmaps + oldmaps cannot be installed together:
if newmaps is 1.0.0:
  no version of oldmaps can be used:
    oldmaps 0.9.0 is ruled out: newmaps 1.0.0 declares it breaks oldmaps *
uikit 3 + oldmaps cannot be installed together:
if oldmaps is 0.9.0:
  if corelib is 1.4.0:
    no version of uikit can be used:
      uikit 3.0.0 is ruled out: corelib 1.4.0 is already chosen, but uikit 3.0.0 needs corelib ^2.0.0
      uikit 2.5.0 is ruled out: your mod list requires uikit ^3.0.0
```

Read the second run carefully. On its own, farming gets the newest everything. Adding oldmaps, which pins `corelib ~1.4.0`, makes the resolver step uikit back to 2.5.0, the newest version that still works with corelib 1.4.0. A naive "newest of everything" installer would have installed uikit 3.0.0 and crashed at load time.

The last failure reads like an argument: oldmaps forces corelib 1.4.0, uikit 3.0.0 needs corelib 2, and the player asked for uikit 3. Every line names a mod and a version. A mod manager can turn this into a sentence for the player, and Exercise 3.1 asks you to.

## 3.6 How much backjumping saves

```python
import sys; sys.path.insert(0, "..")
from tinkerton3.resolve import Resolver, Unsatisfiable

# Three unrelated texture packs with four versions each...
index = {f"tex{i}": {f"1.{v}.0": {} for v in range(4)} for i in range(3)}
# ...and two mods with five versions each that can never share a library.
index["x"] = {f"1.{v}.0": {"requires": {"shared": "^1.0.0"}} for v in range(5)}
index["y"] = {f"1.{v}.0": {"requires": {"shared": "^2.0.0"}} for v in range(5)}
index["shared"] = {"1.0.0": {}, "2.0.0": {}}
want = {f"tex{i}": "*" for i in range(3)} | {"x": "*", "y": "*"}

for flag in (False, True):
    r = Resolver(index, backjump=flag)
    try:
        r.resolve(want)
    except Unsatisfiable:
        print(f"backjump={flag}: gave up after {r.attempts} choices")
```

```
Output
backjump=False: gave up after 724 choices
backjump=True: gave up after 13 choices
```

Without backjumping, the search retries every combination of texture pack versions, 64 of them, against the same doomed pair. With it, the failure passes straight through the texture packs, which were never among its causes. The 13 choices are the three texture packs plus each of x's five versions and the shared library version each one forces. Add a few more irrelevant mods with a few more versions and the plain search runs for minutes while the backjumping one still finishes at once.

## 3.7 Lockfiles

Resolution answers "what could I install?" A **lockfile** records "what did I install?": exact versions and a hash of each archive. A modpack ships its lockfile, so every player gets byte-identical mods, and the next resolution starts from it. The rules are the same as for any package manager.

- Install from the lockfile when it exists and still satisfies the mod list. Resolve again only when the list changes or the player asks to update.
- Check every archive's hash on download. A mismatch is an error, never a warning.
- When updating one mod, keep every other pinned version unless the update forces a change, and show the player what moved.

Chapter 9 builds reproducible modpacks on top of lockfiles.

## 3.8 Rules for manifest authors

A resolver is only as good as the ranges it is given. Teach your mod authors these rules, and lint for them.

- Require the lowest version you actually tested with, using a caret: `^2.1.0`, not `>=2.1.0`, because the next major version may break you.
- Never require an exact version unless you must. Exact pins make conflicts inevitable when two mods pin different patches.
- Use `breaks` sparingly and precisely. `breaks: {"oldmaps": "<0.9.2"}` is better than `*` when a later version fixed the problem.
- Do not depend on what you do not use. Every extra dependency is another way to fail to resolve.

## Exercises

1. Write `explain(reasons)` that turns the resolver's indented reasons into a short paragraph for a player, such as: "oldmaps 0.9.0 needs corelib 1.4.x. uikit 3.0.0 needs corelib 2.x. You asked for uikit 3, so these cannot be installed together. Try removing oldmaps or allowing uikit 2."
2. Add optional dependencies: `"optional": {"betterui": "^1.0.0"}` means "if betterui is installed, it must match this range, but do not install it just for me". Implement it in `_rules_on` and `_candidates`, and test it.
3. Add `prefer` to `resolve(root_requires, prefer=lockfile_versions)` so that, when several versions are possible, the resolver tries the locked version first. Show that updating one mod's range leaves the others at their locked versions when possible.
