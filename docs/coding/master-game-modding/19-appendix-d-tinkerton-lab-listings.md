# Appendix D: Tinkerton Lab Listings


Every module is printed in full in the chapter that introduces it, except `ecosystem.py`, which is below. All use only the Python standard library.

| Module | What it does | Listed in |
| --- | --- | --- |
| `tinklab/ecosystem.py` | Generates the 300-mod ecosystem from a seed | Below |
| `tinklab/collect.py` | Fake repository API, polite client, snapshots | 2.3 |
| `tinklab/graph.py` | Dependents, reach, PageRank, cycles, author reach | 3.5 |
| `tinklab/survival.py` | Kaplan-Meier, median, log-rank test | 4.4 |
| `tinklab/scan.py` | AST scanner and API usage index | 5.3 |
| `tinklab/conflicts.py` | Static conflict rules, fake game, evaluation | 6.4 |
| `tinklab/capabilities.py` | Declared against inferred capabilities | 7.3 |
| `tinklab/manifest.py` | Manifest parser with four planted bugs | 8.2 |
| `tinklab/fuzz.py` | Coverage-guided fuzzer and minimiser | 8.3 |
| `tinklab/props.py` | Property-based testing with shrinking | 9.2 |
| `tinklab/order.py` | Load-order sorters and version comparisons | 9.3 |
| `tinklab/combi.py` | Pairwise covering suites and group testing | 10.4 |
| `tinklab/ml.py` | Naive Bayes, logistic regression, evaluation | 11.5 |
| `tinklab/features.py` | Breakage features | 11.5 |
| `tinklab/assist.py` | Retrieval, prompts, stub model, verifier | 12.4 |
| `tinklab/generate.py` | Wave Function Collapse rooms with provenance | 13.1 |
| `tinklab/study.py` | The capstone study and report | 14.1 |

## tinklab/ecosystem.py

```python
"""A made-up but realistic mod ecosystem for Tinkerton 3.

Every number here comes from a seeded random generator, so the same seed
always gives the same ecosystem. Nothing describes a real game or real people.
"""
import random

GAME_RELEASES = [("1.0", 0), ("1.1", 120), ("1.2", 240), ("2.0", 400), ("2.1", 540)]
STUDY_END = 720          # the last day we observe
BREAKING_UPDATE = 400    # 2.0 changed the hook API

CATEGORIES = ["graphics", "gameplay", "ui", "audio", "content", "library"]
WORDS = {
    "graphics": "texture shader lighting hd reshade shadows bloom colour sky water",
    "gameplay": "balance combat crafting difficulty economy skills perks survival",
    "ui":       "hud inventory menu tooltip map minimap font interface sorting",
    "audio":    "music sound ambient footsteps voice volume soundtrack effects",
    "content":  "quest dungeon armour weapons npc village island story items",
    "library":  "framework api library hooks events config utilities core shared",
}
COMMON = "mod tinkerton new better improved simple adds fixes compatible lightweight"

DATA_PATHS = ["/items/sword/damage", "/items/sword/cost", "/items/bow/damage",
              "/items/shield/armour", "/recipes/plank", "/recipes/rope",
              "/ui/hud/scale", "/ui/hud/colour", "/audio/music/volume",
              "/world/day_length", "/world/spawn_rate", "/npc/trader/prices"]
HOOK_TARGETS = ["Inventory.add", "Inventory.sort", "Combat.damage", "Hud.draw",
                "Crafting.cost", "Trader.price", "Audio.play", "World.tick"]


def _name(rng, cat):
    first = rng.choice(["Better", "Simple", "Ultimate", "Tiny", "Smart", "Classic",
                        "Lively", "Clean", "Deep", "Quick"])
    second = rng.choice(WORDS[cat].split()).title()
    return f"{first} {second}"


def _description(rng, cat):
    own = WORDS[cat].split()
    words = [rng.choice(own) for _ in range(rng.randint(1, 4))]
    # noise: words borrowed from other categories, and common filler
    for _ in range(rng.randint(0, 3)):
        other = rng.choice([c for c in CATEGORIES if c != cat])
        words.append(rng.choice(WORDS[other].split()))
    words += [rng.choice(COMMON.split()) for _ in range(rng.randint(2, 5))]
    rng.shuffle(words)
    return " ".join(words)


def _script(rng, mod, libraries):
    """Write the mod's script: Python that calls the Tinkerton 3 API."""
    lines = ["from tinkerton import api", ""]
    for path in mod["writes"]:
        value = rng.randint(1, 40)
        if rng.random() < 0.15:            # some writes happen only on a setting
            lines += [f"if api.config('hard_mode'):",
                      f"    api.data.set('{path}', {value})"]
        else:
            lines.append(f"api.data.set('{path}', {value})")
    if mod["dynamic_write"]:               # a path built at run time
        base, leaf = mod["dynamic_write"].rsplit("/", 1)
        lines += [f"leaf = '{leaf}'", f"api.data.set('{base}/' + leaf, 7)"]
    for target, mode in mod["hooks"]:
        fn = target.replace(".", "_").lower()
        lines += ["", f"@api.hook('{target}', mode='{mode}')",
                  f"def {fn}(original, *args):"]
        if mode == "replace":
            lines.append("    return None")
        else:
            lines.append("    return original(*args)")
    for event in mod["events"]:
        lines += ["", f"@api.on('{event}')", f"def on_{event}(ctx):", "    pass"]
    for lib in mod["deps"]:
        lines.append(f"api.require('{lib}')")
    caps = mod["uses"]
    if "files" in caps:
        lines.append("api.read_file('config/" + mod["id"] + ".json')")
    if "network" in caps:
        lines.append("api.http_get('https://example.org/" + mod["id"] + "/news')")
    if "process" in caps:
        lines += ["import subprocess", "subprocess.run(['notify-send', 'hi'])"]
    if "dynamic_code" in caps:
        lines.append("exec(api.read_file('scripts/extra.py'))")
    return "\n".join(lines) + "\n"


def generate(seed=3, n_mods=300, n_authors=60, n_libraries=12):
    rng = random.Random(seed)
    # A few prolific authors and many occasional ones (a Zipf-like spread).
    authors = [f"author{i:02d}" for i in range(n_authors)]
    weights = [1 / (i + 1) ** 0.9 for i in range(n_authors)]

    mods = []
    for i in range(n_mods):
        is_lib = i < n_libraries
        cat = "library" if is_lib else rng.choice(CATEGORIES[:-1])
        created = rng.randint(0, 60) if is_lib else rng.randint(0, 600)
        mod = {"id": f"m{i:03d}", "category": cat, "created": created,
               "author": rng.choices(authors, weights)[0]}
        mod["name"] = _name(rng, cat)
        mod["description"] = _description(rng, cat)
        # Dependencies: mostly on libraries that already existed, sometimes on mods.
        libs = [m for m in mods if m["category"] == "library" and m["created"] <= created]
        others = [m for m in mods if m["category"] != "library" and m["created"] <= created]
        deps = set()
        if libs and rng.random() < 0.55:
            # popular libraries attract more dependents (preferential attachment)
            pop = [1 + 3 * sum(1 for x in mods if l["id"] in x["deps"]) for l in libs]
            deps.update(l["id"] for l in rng.choices(libs, pop, k=rng.randint(1, 2)))
        if others and rng.random() < 0.08:
            deps.add(rng.choice(others)["id"])
        if is_lib and libs and rng.random() < 0.4:
            deps.add(rng.choice(libs)["id"])
        mod["deps"] = sorted(deps)
        mod["writes"] = [] if is_lib else rng.sample(DATA_PATHS, rng.choice([0, 1, 1, 2, 3]))
        mod["dynamic_write"] = (rng.choice(DATA_PATHS)
                                if not is_lib and rng.random() < 0.06 else None)
        n_hooks = rng.choice([0, 0, 1, 2]) if not is_lib else rng.choice([1, 2, 3])
        mod["hooks"] = [(t, rng.choice(["prefix", "postfix", "postfix", "replace"]))
                        for t in rng.sample(HOOK_TARGETS, n_hooks)]
        mod["events"] = rng.sample(["tick", "load", "save", "craft"], rng.randint(0, 2))
        uses = set()
        if rng.random() < 0.30: uses.add("files")
        if rng.random() < 0.07: uses.add("network")
        if rng.random() < 0.02: uses.add("process")
        if rng.random() < 0.03: uses.add("dynamic_code")
        mod["uses"] = sorted(uses)
        # What the author declared in the manifest: usually honest, sometimes not.
        declared = set(uses)
        if uses and rng.random() < 0.25:
            declared.discard(rng.choice(sorted(uses)))
        if rng.random() < 0.05:
            declared.add("network")
        mod["declared"] = sorted(declared)
        mod["script"] = _script(rng, mod, libs)
        mod["loc"] = mod["script"].count("\n")
        mods.append(mod)

    _lifecycles(rng, mods)
    return mods


def _poisson(rng, lam):
    """Knuth's method; fine for the small rates used here."""
    limit, k, p = 2.718281828 ** -lam, 0, 1.0
    while True:
        p *= rng.random()
        if p <= limit:
            return k
        k += 1


def _lifecycles(rng, mods):
    """Decide when each mod was last updated and whether 2.0 broke it."""
    by_id = {m["id"]: m for m in mods}
    for m in mods:
        # Breakage risk at 2.0 grows with hooks, replace hooks and dependencies.
        risk = -3.0 + 1.4 * len(m["hooks"]) \
            + 1.2 * sum(1 for _, mode in m["hooks"] if mode == "replace") \
            + 0.5 * len(m["deps"]) + 0.02 * m["loc"] \
            - (0.8 if m["category"] in ("graphics", "audio") else 0)
        p = 1 / (1 + 2.718281828 ** -risk)
        m["broke_on_2_0"] = m["created"] < BREAKING_UPDATE and rng.random() < p
        m["p_break_true"] = round(p, 3)
        # Maintenance: time until the author stops updating (exponential-ish),
        # longer for libraries and for prolific authors.
        scale = 480 if m["category"] == "library" else 300
        life = int(rng.expovariate(1 / scale))
        stop = m["created"] + life
        if m["broke_on_2_0"] and stop > BREAKING_UPDATE and rng.random() < 0.45:
            stop = BREAKING_UPDATE + rng.randint(0, 30)   # some give up at 2.0
        m["abandoned"] = stop < STUDY_END
        m["last_update"] = min(stop, STUDY_END)
        m["installs"] = int(rng.lognormvariate(7, 1.3)) + 50
        # Bug reports filed in the month after 2.0: recorded after the fact.
        lam = 0.3 + (6 if m["broke_on_2_0"] else 0) * min(1, m["installs"] / 2000 + 0.3)
        m["reports_after_2_0"] = _poisson(rng, lam) if m["created"] < BREAKING_UPDATE else 0
    # Libraries with many dependents get more installs (dependents pull them in).
    for m in mods:
        for d in m["deps"]:
            by_id[d]["installs"] += m["installs"] // 3
```
