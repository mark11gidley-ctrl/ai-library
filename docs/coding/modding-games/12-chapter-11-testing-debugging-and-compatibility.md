# Chapter 11: Testing, Debugging and Compatibility


Players judge a mod by whether it breaks their game. This chapter turns testing from “I played it for five minutes” into a routine: automated checks on every change, a repeatable in-game plan before every release, a fast method for finding which mod is guilty, and practices that keep your mod compatible with the rest of a player’s load order.

## 11.1 Layers of testing

| Layer | What it catches | Cost | When |
| --- | --- | --- | --- |
| Static checks | Broken JSON or XML, syntax errors, missing files, bad IDs | Seconds | Every save, every commit |
| Unit tests | Wrong logic in your own functions | Seconds | Every commit |
| Harness tests | Mod logic against a stand-in API (Chapter 10) | Seconds | Every commit |
| In-game smoke test | The mod loads and its main feature works | Minutes | Every build you hand to anyone |
| Full test plan | New save, old save, removal, settings, multiplayer, popular mods | An hour or more | Every release |

The cheap layers run constantly so the expensive ones find only the problems that need a human. Linters help with the cheapest layer: luacheck for Lua, your IDE’s analysers for C# and Java, JSON Schema validation in your editor.

## 11.2 Unit tests for a loader

Tinkerton’s loader ships with tests written with Python’s built-in `unittest` module. They check version rules, load order, cycle detection, the delete marker, and the whole game loaded with the sample mods:

```python
"""Tests for the Tinkerton loader. Run: python3 -m unittest test_tinkerton -v"""
import unittest
from tinkerton import satisfies, load_order, merge, ModError, load_game


class VersionRules(unittest.TestCase):
    def test_ranges(self):
        self.assertTrue(satisfies("1.2.0", ">=1.2.0, <2.0.0"))
        self.assertFalse(satisfies("2.0.0", ">=1.2.0, <2.0.0"))

    def test_caret_and_tilde(self):
        self.assertTrue(satisfies("1.9.4", "^1.2"))
        self.assertFalse(satisfies("2.0.0", "^1.2"))
        self.assertTrue(satisfies("1.2.9", "~1.2.3"))
        self.assertFalse(satisfies("1.3.0", "~1.2.3"))


class LoadOrder(unittest.TestCase):
    def mods(self, **deps):
        return {k: {"dependencies": {d: "*" for d in v}, "load_after": []}
                for k, v in deps.items()}

    def test_dependencies_first(self):
        order = load_order(self.mods(b=["a"], a=[], c=["b"]))
        self.assertEqual(order, ["a", "b", "c"])

    def test_cycle_is_reported(self):
        with self.assertRaises(ModError):
            load_order(self.mods(a=["b"], b=["a"]))


class Merging(unittest.TestCase):
    def test_delete_marker(self):
        data, prov = {"items": {"x": {"v": 1}, "y": {"v": 2}}}, {}
        merge(data, {"items": {"x": {"__delete__": True}}}, "m", prov)
        self.assertNotIn("x", data["items"])
        self.assertIn("y", data["items"])


class WholeGame(unittest.TestCase):
    def test_sample_mods(self):
        data, order, report, conflicts = load_game()
        self.assertEqual(data["recipes"]["iron_plate"]["time"], 1.6)
        self.assertIn("items.iron_plate.value", conflicts)
        self.assertNotIn("ancient_mod", order)


if __name__ == "__main__":
    unittest.main()
```

```text
$ python3 -m unittest test_tinkerton -v
test_cycle_is_reported (test_tinkerton.LoadOrder.test_cycle_is_reported) ... ok
test_dependencies_first (test_tinkerton.LoadOrder.test_dependencies_first) ... ok
test_delete_marker (test_tinkerton.Merging.test_delete_marker) ... ok
test_caret_and_tilde (test_tinkerton.VersionRules.test_caret_and_tilde) ... ok
test_ranges (test_tinkerton.VersionRules.test_ranges) ... ok
test_sample_mods (test_tinkerton.WholeGame.test_sample_mods) ... ok

----------------------------------------------------------------------
Ran 6 tests in 0.600s

OK
```

The last test is the most valuable kind for a mod: it loads real data the way players will and checks the outcome. When a future change breaks the halved smelting time or hides the conflict report, this test fails before any player sees it.

## 11.3 A debugging method

Good debuggers follow the same five steps every time:

1. **Reproduce.** Find exact steps that make the bug happen every time, with a specific save and mod list.
2. **Read the first error** in the log. Note the file, line and mod name it mentions.
3. **Minimise.** Remove everything not needed to reproduce: other mods, unrelated settings, extra steps.
4. **Form one hypothesis and test it** with a single change. If you change three things at once, you learn nothing.
5. **Fix, then add a test** that would have caught the bug, so it never returns.

## 11.4 Finding the guilty mod by halving

When a player with 200 mods reports a problem, do not test mods one by one. Disable half of the list. If the problem disappears, the cause is in the disabled half; if not, it is in the enabled half. Repeat on the guilty half. Each round halves the suspects, so 200 mods need at most 8 rounds, because 2 to the power of 8 is 256. This is binary search, and mod managers such as Mod Organizer 2 make it fast with profiles. Two cautions: keep dependencies together when you split, and remember that some bugs need two mods at once, which shows up as the problem vanishing from both halves.

## 11.5 Compatibility by design

Most compatibility problems are avoidable:

- **Patch, do not override** (Chapter 6). Change the field you need, not the whole record.
- **Namespace everything** (Chapter 4): IDs, settings, save data, hook names, network messages.
- **Check before you change.** Code such as the engine-recipe patch in Chapter 10 tests that its target looks as expected.
- **Load in the right pass.** Use the game’s later passes (`data-updates.lua`, `data-final-fixes.lua`, `loadAfter`) to adjust content after other mods add it, rather than demanding a fixed load order from players.
- **Offer an API** if other mods will extend yours: a documented function, event or data field is easier to support than other modders patching your internals.
- **Write compatibility patches** for popular mods that conflict with yours, applied only when that mod is present (RimWorld’s `PatchOperationFindMod`, Factorio’s optional dependencies, Fabric’s `recommends`).

File-level conflicts are worth checking automatically for asset mods. This tool lists every file that several mods provide and names the winner in load order. Most games and mod managers treat paths as case-insensitive, so it compares lower-case paths:

```python
"""Show which files several mods replace, and which mod wins.
Usage: python3 find_overrides.py modA modB modC   (folders, in load order)"""
import sys
from collections import defaultdict
from pathlib import Path


def overrides(mod_folders):
    owners = defaultdict(list)
    for folder in mod_folders:
        for path in Path(folder).rglob("*"):
            if path.is_file():
                rel = path.relative_to(folder).as_posix().lower()  # most games ignore case
                owners[rel].append(Path(folder).name)
    return {rel: names for rel, names in owners.items() if len(names) > 1}


if __name__ == "__main__":
    clashes = overrides(sys.argv[1:])
    if not clashes:
        print("no overlapping files")
    for rel, names in sorted(clashes.items()):
        print(f"{rel}\n    provided by {', '.join(names)}; winner: {names[-1]}")
```

Three test mods, where two ship the same armour texture with different capitalisation:

```text
$ python3 find_overrides.py HD_Textures Better_Iron Lore_Fix
textures/armor/iron_d.dds
    provided by HD_Textures, Better_Iron; winner: Better_Iron
```

## 11.6 Performance

A mod that costs one millisecond per frame takes about 6% of a 60 frames per second budget (each frame has 16.7 ms). Measure before you optimise. Factorio can show per-mod script time in its debug options; Minecraft Java has community profilers such as spark; Unity games can be profiled with the Unity Profiler only when a development build is available, otherwise by timing your own code. Common fixes: move work from per-tick handlers to events, spread scans across ticks, cache results, and avoid creating many temporary objects in hot loops.

## 11.7 Bug reports that help

Ask players for reports in a fixed shape, and write yours the same way when you report a bug to another modder:

```text
Mod version:      Reinforced Gears 1.0.0
Game version:     Factorio 2.1.x
Other mods:       (attach the mod list or the full log)
What I did:       1. ... 2. ... 3. ...
What I expected:  ...
What happened:    ...
Log:              (attach the log file; do not paste only the last line)
Save:             (attach if the bug depends on the save)
```

Put this template in your mod page, your issue tracker and your Discord’s support channel. It halves the time spent asking follow-up questions.

## Exercises

1. Add a test to `test_tinkerton.py` that checks a mod whose dependency exists but is too old is skipped with the right message.
2. A player has 150 mods and a crash. How many halving rounds do you need in the worst case? Show the calculation.
3. Run `find_overrides.py` on two of your own folders that share some file names. Then change it to also report files whose names differ only in case, as a warning.
4. Write a smoke-test checklist of no more than five steps for the Stardew Valley content pack in Chapter 6.
