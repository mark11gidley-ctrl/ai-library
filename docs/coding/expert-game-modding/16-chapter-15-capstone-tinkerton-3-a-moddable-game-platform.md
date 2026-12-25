# Chapter 15: Capstone: Tinkerton 3, a Moddable Game Platform


Each chapter of Parts II and III built one piece of a mod platform. This chapter joins them. Tinkerton 3’s `Platform` class reads an install folder, resolves the player’s mod list, mounts a virtual file system in load order, applies data patches and reports conflicts, runs script mods under budgets, and writes a session log through the VFS. It is about a hundred lines, because the pieces do the work.

## 15.1 The install layout

```
install/
  base/                      the game's own files (data/items.json, textures/...)
  mods/<name>-<version>/     mod.json, files/, patches/*.json, script.lua
  overwrite/                 the only folder the platform writes to
```

Each mod folder has a `mod.json` manifest with a name, a version, and optional `requires` and `breaks`. A mod may add files under `files/` (mounted as a VFS layer), data patches under `patches/` (a JSON array is a JSON Patch, a JSON object is a Merge Patch), and a `script.lua` (run under budget). Several versions of one mod can sit side by side; the resolver picks one.

## 15.2 The platform

```python
"""Tinkerton 3: the book's pieces joined into one mod platform.

install folder layout:
  base/                      the game's own files (data/items.json, ...)
  mods/<name>-<version>/     mod.json, files/, patches/*.json, script.lua
  overwrite/                 the only folder the platform writes to
"""
import json
import os

from .resolve import Resolver
from .semver import Version
from .vfs import VFS, Layer
from .patch import apply_patch, merge_patch, find_conflicts, escape_token
from .bisect import topo_order
from .budget import ScriptMod, Scheduler


def scan_mods(mods_dir):
    index, folders = {}, {}
    for entry in sorted(os.listdir(mods_dir)):
        with open(os.path.join(mods_dir, entry, "mod.json")) as f:
            meta = json.load(f)
        index.setdefault(meta["name"], {})[meta["version"]] = {
            "requires": meta.get("requires", {}), "breaks": meta.get("breaks", {})}
        folders[(meta["name"], meta["version"])] = os.path.join(mods_dir, entry)
    return index, folders


def merge_patch_paths(patch, prefix=""):
    """The leaf paths a merge patch writes, for conflict reports."""
    if not isinstance(patch, dict):
        return [prefix]
    out = []
    for k, v in patch.items():
        out += merge_patch_paths(v, f"{prefix}/{escape_token(k)}") if isinstance(v, dict) \
            else [f"{prefix}/{escape_token(k)}"]
    return out


class Platform:
    def __init__(self, install):
        self.install = install
        self.report = []

    def start(self, wanted, ticks=5, budget=50_000):
        index, folders = scan_mods(os.path.join(self.install, "mods"))
        solution = Resolver(index).resolve(wanted)            # may raise Unsatisfiable
        deps = {m: list(index[m][str(v)]["requires"]) for m, v in solution.items()}
        order = topo_order(sorted(solution), deps)
        self.report.append("load order: " + ", ".join(f"{m} {solution[m]}" for m in order))
        mod_dirs = [(m, folders[(m, str(solution[m]))]) for m in order]

        # Files: one overlay per mod, in load order.
        layers = [Layer("base", os.path.join(self.install, "base"))]
        layers += [Layer(m, os.path.join(d, "files")) for m, d in mod_dirs
                   if os.path.isdir(os.path.join(d, "files"))]
        layers.append(Layer("overwrite", os.path.join(self.install, "overwrite"), writable=True))
        self.vfs = VFS(layers)
        for path, who in self.vfs.conflicts().items():
            self.report.append(f"file {path}: {' -> '.join(who)}")

        # Data: patches applied in load order, with conflicts reported.
        with self.vfs.open("data/items.json") as f:
            data = json.load(f)
        writes = {}
        for m, d in mod_dirs:
            pdir = os.path.join(d, "patches")
            for name in sorted(os.listdir(pdir)) if os.path.isdir(pdir) else []:
                with open(os.path.join(pdir, name)) as f:
                    patch = json.load(f)
                if isinstance(patch, list):                   # JSON Patch
                    data = apply_patch(data, patch)
                    writes.setdefault(m, []).extend(patch)
                else:                                         # Merge Patch
                    data = merge_patch(data, patch)
                    writes.setdefault(m, []).extend(
                        {"op": "replace", "path": p} for p in merge_patch_paths(patch))
        for a, b, x, y in find_conflicts(writes):
            self.report.append(f"data {x}: {a} and {b} both write it; {b} wins (loads later)")
        self.data = data

        # Scripts: each in its own budgeted Lua state.
        sched = Scheduler(budget=budget)
        api = {"item_count": len(data["items"])}
        for m, d in mod_dirs:
            p = os.path.join(d, "script.lua")
            if os.path.exists(p):
                with open(p) as f:
                    sched.add(ScriptMod(m, f.read(), api))
        for n in range(1, ticks + 1):
            sched.tick(n)
        self.report += sched.events
        with self.vfs.open("logs/session.txt", "w") as f:
            f.write("\n".join(self.report) + "\n")
        return self
```

The order of steps matters, and each step uses the output of the one before.

1. **Resolve first.** Nothing else can start until the platform knows which version of each mod it is loading. An unsatisfiable list stops here with the explanation from Chapter 3.
2. **Order by dependencies.** `topo_order` from Chapter 9 puts libraries before the mods that use them, with alphabetical order as the tie-breaker so that load order is the same on every machine.
3. **Mount the VFS before reading anything.** The base data is read through the VFS, so a mod that replaced `items.json` outright would be respected, and the patches then apply on top.
4. **Patch in load order and report.** Merge patches are converted to the leaf paths they write (Exercise 5.1) so that conflicts between a merge patch and a JSON Patch are found too.
5. **Run scripts last,** with the patched data visible through the API.
6. **Write the log through the VFS,** so it lands in the overwrite folder like everything else the game writes.

## 15.3 Building a test install

The script below builds a small install with six mod folders: two versions of a library, a balance mod, an archery mod with a JSON Patch, a texture and a script, an HD texture pack, and a mod with a runaway script.

```python
"""Builds a small Tinkerton 3 install with five mods (one in two versions)."""
import json, os, sys

def put(root, rel, content):
    p = os.path.join(root, *rel.split("/"))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w") as f:
        f.write(content if isinstance(content, str) else json.dumps(content))

def build(root):
    put(root, "base/data/items.json", {"items": {
        "iron_sword": {"damage": 7, "price": 40}, "bow": {"damage": 5, "price": 35}}})
    put(root, "base/textures/sword.png", "base sword")
    os.makedirs(os.path.join(root, "overwrite"), exist_ok=True)
    mods = {
      "corelib-1.0.0": ({"name": "corelib", "version": "1.0.0"}, {}),
      "corelib-2.0.0": ({"name": "corelib", "version": "2.0.0"}, {}),
      "balance-1.1.0": ({"name": "balance", "version": "1.1.0", "requires": {"corelib": "^2.0.0"}},
                        {"patches/10-prices.json": {"items": {"bow": {"price": 30}, "iron_sword": {"damage": 8}}}}),
      "archery-0.4.0": ({"name": "archery", "version": "0.4.0", "requires": {"corelib": ">=1.0.0"}},
                        {"patches/20-bow.json": [{"op": "test", "path": "/items/bow/damage", "value": 5},
                                                 {"op": "replace", "path": "/items/bow/price", "value": 45},
                                                 {"op": "add", "path": "/items/arrow", "value": {"damage": 1, "price": 1}}],
                         "files/textures/bow.png": "archery bow",
                         "script.lua": "n = 0\nfunction on_tick() n = n + api.item_count end\n"}),
      "hdpack-3.0.0": ({"name": "hdpack", "version": "3.0.0"},
                       {"files/Textures/Sword.PNG": "HD sword", "files/textures/bow.png": "HD bow"}),
      "laggy-0.1.0": ({"name": "laggy", "version": "0.1.0", "requires": {"corelib": "^2.0.0"}},
                      {"script.lua": "function on_tick() for i = 1, 1e9 do end end\n"}),
    }
    for folder, (meta, files) in mods.items():
        put(root, f"mods/{folder}/mod.json", meta)
        for rel, content in files.items():
            put(root, f"mods/{folder}/{rel}", content)

if __name__ == "__main__":
    build(sys.argv[1])
```

## 15.4 Starting the platform

```python
import sys, tempfile, json; sys.path.insert(0, "..")
from build_install import build
from tinkerton3.platform import Platform

root = tempfile.mkdtemp()
build(root)
p = Platform(root).start({"balance": "*", "archery": "*", "hdpack": "*", "laggy": "*"}, ticks=4)
print(*p.report, sep="\n")
print("items:", json.dumps(p.data["items"]))
print("bow texture:", p.vfs.open("textures/bow.png").read(), "| sword:", p.vfs.open("textures/sword.png").read())
```

```
Output
load order: corelib 2.0.0, archery 0.4.0, balance 1.1.0, hdpack 3.0.0, laggy 0.1.0
file textures/bow.png: archery -> hdpack
file textures/sword.png: base -> hdpack
data /items/bow/price: archery and balance both write it; balance wins (loads later)
tick 1: laggy: instruction budget exceeded (strike 1)
tick 2: laggy: instruction budget exceeded (strike 2)
tick 3: laggy: instruction budget exceeded (strike 3)
tick 3: laggy disabled
items: {"iron_sword": {"damage": 8, "price": 40}, "bow": {"damage": 5, "price": 30}, "arrow": {"damage": 1, "price": 1}}
bow texture: HD bow | sword: HD sword
```

Read the session from the top.

- The resolver chose corelib 2.0.0, because balance and laggy need `^2.0.0` and archery accepts anything from 1.0.0. Corelib loads first because everything else depends on it, and the rest load alphabetically.
- The HD pack’s `Textures/Sword.PNG` replaced the base sword despite its different case, and its bow texture beat archery’s, because hdpack loads later. Both appear in the conflict report.
- Archery’s JSON Patch tested that the bow’s damage was still 5, set its price to 45 and added arrows. Balance, loading later, set the bow’s price to 30 with a merge patch. The platform reported the clash on `/items/bow/price` and which mod won. Balance’s change to the sword’s damage did not clash with anything.
- Archery’s script ran quietly. Laggy’s runaway loop was cut off at its budget three times and disabled, and the game carried on.

Every one of those outcomes is something a player of an ordinary mod manager would discover only by playing: a texture that does not look as expected, a price that is not what the mod page promised, a game that freezes. The platform reports all of them before the first frame.

## 15.5 What a production platform adds

Tinkerton 3 is a teaching platform. A production one adds the parts this book described in prose:

- a signed index and content-addressed downloads (Chapter 8) instead of a local `mods/` folder;
- lockfiles and reproducible packs (3.7 and Chapter 9);
- hot reload for mod developers (Chapter 6);
- crash reporting with consent, signatures and blame (Chapter 10);
- porting tools and game-version compatibility in the index (Chapter 11);
- the security work of the second book: safe archive extraction, sandbox audits and release signing;
- and a user interface that shows players, in plain language, everything this chapter printed.

## Exercises

1. Add the game itself as a dependency: give the platform a `game_version`, let mods declare `"requires": {"game": "^1.4.0"}`, and make the resolver treat `game` as a mod with exactly one available version.
2. Make `Platform.start` write a lockfile (Chapter 3) to the overwrite folder, and add `Platform.start_locked(lockfile)` that loads exactly the locked versions, failing if a locked version is missing from `mods/`.
3. Add crash attribution: when a script mod raises an error (not a budget error), record a report with a Lua traceback, and at the end of the session run Chapter 10’s `triage` on the reports with each script’s file mapped to its mod.

# Appendices
