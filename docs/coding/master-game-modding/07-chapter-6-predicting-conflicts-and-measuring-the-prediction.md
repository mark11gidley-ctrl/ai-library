# Chapter 6: Predicting Conflicts and Measuring the Prediction


A mod manager that warns "these two mods conflict" before the player installs them saves a broken evening. A manager that warns about every second pair trains players to ignore it. This chapter builds a static conflict checker, builds a dynamic check to test it against, and measures it the way any classifier should be measured: by precision and recall.

## 6.1 What counts as a conflict

Define it precisely, or every number later is meaningless. Two mods **conflict** if, in some load order, one of them loses an effect it has when installed alone. Tinkerton 3 has two ways to lose an effect:

1. **A lost write.** Both mods set the same game data value; whichever loads second wins, and the first mod's value is gone.
2. **A lost hook.** Both hook the same game function, and one skips the other. Tinkerton 3's hooks follow the rules of Harmony, the patching library from the second book: prefixes run in load order, and a prefix that tells Harmony to skip the original also skips every later prefix. Harmony's own documentation says execution "will be skipped if an earlier prefix indicates it wants to skip the original method". Postfixes still run. Tinkerton 3 calls a skipping prefix a `replace` hook.

So a `replace` and a `postfix` on the same function do not conflict by this definition: the postfix still runs, it just sees the replacement's result. A `replace` and a `prefix`, or two `replace` hooks, do: in one of the two orders, one is skipped.

## 6.2 Rules from the scanner

The static checker compares two scans. It reports a conflict when both mods write the same path, or one path inside the other, such as `/items` and `/items/sword/damage`; and when both hook the same target in a combination that can skip one of them. It has two switches:

- `naive=True` reports any pair with a `replace` on a shared target. This is what a checker written without reading Harmony's rules does.
- `conservative=True` also reports any pair where one mod writes a computed path, because the path might overlap.

## 6.3 Checking against reality

A static rule is a prediction. To measure it you need the truth, and the closest thing to truth is running the mods. `FakeGame` is just enough of Tinkerton 3 to run a mod's script and record what it did: which values it wrote, which hooks it registered, and which hooks actually run when a hooked function is called. `dynamic_conflict` runs each mod alone, then both together in both orders, and reports a conflict if either mod lost an effect.

Running untrusted mod code in a checker needs care. `FakeGame.run` executes each script with a replacement for Python's built-in functions: imports return fake modules or fail, `exec` does nothing, and nothing can reach the real file system or network. That is enough for generated scripts that use only the patterns the generator writes. It is not a security sandbox for hostile code, and the second book's Chapter 14 explains why Python cannot be sandboxed this way against an attacker; for real mods, run the dynamic check in a container or a throwaway virtual machine.

## 6.4 The conflict module

```python
"""Predicting conflicts between mods statically, and checking the prediction
by actually running pairs of mods against a fake game."""
import itertools
from tinklab.scan import scan


def _overlaps(p, q):
    return p == q or p.startswith(q + "/") or q.startswith(p + "/")


def static_conflicts(a_scan, b_scan, conservative=False, naive=False):
    reasons = []
    for (p, _), (q, _) in itertools.product(a_scan.writes, b_scan.writes):
        if _overlaps(p, q):
            reasons.append(f"both write {p if len(p) <= len(q) else q}")
    for (t1, m1), (t2, m2) in itertools.product(a_scan.hooks, b_scan.hooks):
        if t1 != t2 or "replace" not in (m1, m2):
            continue
        # A replace skips later prefixes and replaces; postfixes still run.
        if naive or {m1, m2} <= {"prefix", "replace"}:
            reasons.append(f"{t1}: {m1} and {m2}")
    if conservative and (a_scan.unknown_writes and (b_scan.writes or b_scan.unknown_writes)
                         or b_scan.unknown_writes and a_scan.writes):
        reasons.append("a computed data path may overlap")
    return reasons


# --- the dynamic check ------------------------------------------------------------

class FakeGame:
    """Just enough of Tinkerton 3 to run a mod script and see what it did."""

    def __init__(self, config=None):
        self.data, self.writer = {}, {}
        self.hooks = {}                    # target -> list of (mod, mode, fn)
        self.config_values = config or {}
        self.current = None

    def make_api(game):
        class Data:
            @staticmethod
            def set(path, value):
                game.data[path] = value
                game.writer[path] = game.current

        class Api:
            data = Data()

            @staticmethod
            def config(key):
                return game.config_values.get(key, False)

            @staticmethod
            def hook(target, mode="postfix"):
                def register(fn):
                    game.hooks.setdefault(target, []).append((game.current, mode, fn))
                    return fn
                return register

            @staticmethod
            def on(event):
                return lambda fn: fn

            require = read_file = http_get = staticmethod(lambda *a, **k: "")
        return Api()

    def run(self, mod_id, code):
        """Run one mod's compiled script with a fake API and no real imports."""
        api = self.make_api()
        fake_modules = {"tinkerton": type("M", (), {"api": api}),
                        "subprocess": type("M", (), {"run": staticmethod(lambda *a, **k: None)})}

        def guarded_import(name, *args, **kwargs):
            if name in fake_modules:
                return fake_modules[name]
            raise ImportError(f"{name} is not available in the test game")

        builtins = {"__import__": guarded_import, "exec": lambda *a: None,
                    "print": lambda *a, **k: None, "len": len, "range": range}
        self.current = mod_id
        exec(code, {"__builtins__": builtins, "__name__": mod_id})

    def call(self, target):
        """Call a hooked game function the way Harmony-style loaders do: prefixes
        run in load order, and a replacing prefix skips the original and every
        prefix after it; postfixes always run. Returns the mods whose hooks ran."""
        ran, skipping = set(), False
        for mod, mode, fn in self.hooks.get(target, []):
            if mode in ("prefix", "replace"):
                if skipping:
                    continue
                ran.add(mod)
                if mode == "replace":
                    skipping = True
        for mod, mode, fn in self.hooks.get(target, []):
            if mode == "postfix":
                ran.add(mod)
        return ran


def dynamic_conflict(a, b, codes):
    """A pair conflicts if, in some load order, one mod loses a write or a hook."""
    for first, second in ((a, b), (b, a)):
        g = FakeGame()
        g.run(first["id"], codes[first["id"]])
        g.run(second["id"], codes[second["id"]])
        alone = {}
        for m in (first, second):
            solo = FakeGame()
            solo.run(m["id"], codes[m["id"]])
            alone[m["id"]] = solo
        for m in (first, second):
            solo = alone[m["id"]]
            for path, value in solo.data.items():
                if g.data.get(path) != value or g.writer.get(path) != m["id"]:
                    # Lost write: only a conflict if the other mod wrote it too.
                    if g.writer.get(path) != m["id"]:
                        return True
            for target in solo.hooks:
                if m["id"] not in g.call(target):
                    return True
    return False


def evaluate(mods):
    """Compare static predictions with the dynamic check on every pair."""
    codes = {m["id"]: compile(m["script"], m["id"], "exec") for m in mods}
    scans = {m["id"]: scan(m["script"]) for m in mods}
    rows = []
    for a, b in itertools.combinations(mods, 2):
        truth = dynamic_conflict(a, b, codes)
        sa, sb = scans[a["id"]], scans[b["id"]]
        naive = bool(static_conflicts(sa, sb, naive=True))
        plain = bool(static_conflicts(sa, sb))
        cons = bool(static_conflicts(sa, sb, conservative=True))
        rows.append((a["id"], b["id"], truth, naive, plain, cons))
    return rows


def scores(rows, column):
    tp = sum(1 for r in rows if r[2] and r[column])
    fp = sum(1 for r in rows if not r[2] and r[column])
    fn = sum(1 for r in rows if r[2] and not r[column])
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    return tp, fp, fn, precision, recall
```

## 6.5 Every pair in Tinkerton 3

There are 288 non-library mods, so 41,328 pairs. Checking every one dynamically takes a few seconds here; on a real game, where a check means launching the game, it would take weeks, which is the whole reason a static checker is worth having.

```python
import time
from tinklab import ecosystem, conflicts

mods = [m for m in ecosystem.generate() if m["category"] != "library"]
t0 = time.perf_counter()
rows = conflicts.evaluate(mods)
print(f"{len(rows)} pairs checked in {time.perf_counter() - t0:.1f} s")
print(f"pairs that really conflict: {sum(r[2] for r in rows)}")
print(f"\n{'rule':34} {'TP':>5} {'FP':>5} {'FN':>4} {'precision':>9} {'recall':>6}")
for col, name in ((3, "naive: any replace is a conflict"),
                  (4, "Harmony-aware hook rule"),
                  (5, "Harmony-aware + computed paths")):
    tp, fp, fn, p, r = conflicts.scores(rows, col)
    print(f"{name:34} {tp:5} {fp:5} {fn:4} {p:9.2f} {r:6.2f}")

# Why does the best static rule still disagree with the dynamic check?
from tinklab.scan import scan
fp = [r for r in rows if r[4] and not r[2]][:1]
fn = [r for r in rows if r[2] and not r[4]][:1]
by_id = {m["id"]: m for m in mods}
for label, sample in (("false positive", fp), ("false negative", fn)):
    for a, b, *_ in sample:
        print(f"\n{label}: {a} and {b}")
        print("  reasons:", conflicts.static_conflicts(scan(by_id[a]["script"]), scan(by_id[b]["script"])))
        for x in (a, b):
            for line in by_id[x]["script"].splitlines():
                if "data.set" in line or "config" in line or "leaf" in line:
                    print(f"  {x}: {line.strip()}")
```

It prints:

```
Output
41328 pairs checked in 8.8 s
pairs that really conflict: 5645

rule                                  TP    FP   FN precision recall
naive: any replace is a conflict    5392  2225  253      0.71   0.96
Harmony-aware hook rule             5391  1653  254      0.77   0.96
Harmony-aware + computed paths      5645  3266    0      0.63   1.00

false positive: m012 and m031
  reasons: ['both write /ui/hud/colour']
  m012: api.data.set('/ui/hud/scale', 24)
  m012: api.data.set('/ui/hud/colour', 24)
  m031: if api.config('hard_mode'):
  m031: api.data.set('/items/sword/damage', 19)
  m031: if api.config('hard_mode'):
  m031: api.data.set('/ui/hud/colour', 6)
  m031: api.read_file('config/m031.json')

false negative: m012 and m018
  reasons: []
  m012: api.data.set('/ui/hud/scale', 24)
  m012: api.data.set('/ui/hud/colour', 24)
  m018: api.data.set('/items/sword/cost', 31)
  m018: leaf = 'scale'
  m018: api.data.set('/ui/hud/' + leaf, 7)
  m018: api.read_file('config/m018.json')
```

## 6.6 Reading the numbers

**Precision** is the share of reported conflicts that are real. **Recall** is the share of real conflicts that are reported. With 5,645 real conflicts among 41,328 pairs (14%):

| Rule | Precision | Recall | What it means for players |
| --- | --- | --- | --- |
| Naive hook rule | 0.71 | 0.96 | 2,225 false warnings |
| Harmony-aware hook rule | 0.77 | 0.96 | 572 fewer false warnings, same real conflicts found |
| Harmony-aware + computed paths | 0.63 | 1.00 | Finds every conflict, at the cost of 3,266 false warnings |

Reading Harmony's rules removed 572 false warnings and lost exactly one true one. The one it lost is worth checking by hand (Exercise 6.1); it is the kind of corner case that tells you whether your model of the semantics is complete.

The two examples printed at the end explain the remaining errors.

- **False positive: `m012` and `m031`.** Both write `/ui/hud/colour`, but `m031` only writes it when the player turns on hard mode. The dynamic check ran with default settings, so it never saw the clash. Is this really a false positive? For a player with hard mode on, the conflict is real. The "truth" is only as good as the configurations the dynamic check runs.
- **False negative: `m012` and `m018`.** `m018` writes `'/ui/hud/' + leaf` with `leaf = 'scale'`, which is `/ui/hud/scale`, the same path `m012` writes. The scanner could not resolve the path, so the plain rule missed it. Exercise 5.2's constant propagation would catch it.

## 6.7 Choosing a rule

There is no single right rule, because the cost of each error depends on who sees it.

- **At install time, for players:** precision matters most. Show the Harmony-aware rule's warnings, and treat conditional writes as a softer "may conflict when hard mode is on".
- **In a mod site's review queue:** recall matters most. Use the conservative rule; a reviewer can dismiss a false alarm in seconds, but a missed conflict reaches thousands of players.
- **In research:** report both numbers, and say how the truth was obtained and what it cannot see.

A two-level warning combines them: "conflicts" for certain clashes, "might conflict" for conditional and computed ones. Exercise 6.2 builds it.

## Exercises

1. Find the one real conflict that the naive rule reports and the Harmony-aware rule misses, and explain from the two scripts why it is real.
2. Return a severity with each reason: `certain` for unconditional constant writes and skipping hooks, `possible` for conditional or computed ones. Then measure precision and recall of `certain` alone.
3. Run the dynamic check with `hard_mode` on as well as off, counting a pair as conflicting if it conflicts in either setting. How do the three rules' precision and recall change, and what does that say about the false positive in 6.6?
