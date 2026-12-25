# Chapter 11: Saves and Data Migration


Players forgive a crash. They do not forgive a lost save. Every mod that stores anything in a save takes on a duty to read that data correctly in every later version. The first book gave the rules in one section (first book, 13.3). This chapter turns them into a system: versioned mod data, a chain of migrations that upgrades old saves one step at a time, safe handling of removed content and uninstalled mods, and a test library that proves it all works.

## 11.1 What a save remembers about mods

| Kind of data | Example | What breaks it |
| --- | --- | --- |
| IDs of your content | `copper_age:gear` in an inventory | Renaming or removing an item |
| Your mod’s own state | A quest’s progress, a machine’s buffer | Changing the structure of that state |
| The mod list | Which mods and versions made the save | Removing a mod; loading with an older version |
| Derived data | Cached totals, indexes | Usually nothing, if you rebuild it on load instead of saving it |

The last row is a design rule: save only what you cannot recompute. Every field you save is a field you must migrate forever.

## 11.2 Version the data, not just the mod

Store a **data version** with your mod’s saved data: a single integer that changes only when the shape or meaning of the saved data changes. It is separate from the mod’s release version. Mod 2.7.3 might still write data version 4, because only some releases change the data. An integer makes migrations a simple chain: from 1 to 2, from 2 to 3, and so on.

## 11.3 A migration chain

`migrate.py` stores each mod’s data with its data version, registers one migration per step, and upgrades data on load. It refuses saves from a newer version of the mod, and it keeps the data of mods that are not installed instead of deleting it:

```python
"""migrate.py: versioned save data with a chain of migrations.

A save stores, per mod, {"data_version": N, "data": {...}}. On load each mod's
data is upgraded one step at a time to the version the installed mod expects.
"""
import copy
import json

MIGRATIONS = {}            # (mod_id, from_version) -> function(data) -> data


def migration(mod_id, from_version):
    def register(fn):
        MIGRATIONS[(mod_id, from_version)] = fn
        return fn
    return register


class SaveError(Exception):
    pass


def upgrade(mod_id, entry, target, report):
    version, data = entry["data_version"], copy.deepcopy(entry["data"])
    if version > target:
        raise SaveError(f"{mod_id}: save has data version {version}, but the installed "
                        f"mod only understands up to {target}. Update the mod; the save "
                        f"was not changed.")
    while version < target:
        step = MIGRATIONS.get((mod_id, version))
        if step is None:
            raise SaveError(f"{mod_id}: no migration from data version {version}")
        data = step(data)
        report.append(f"{mod_id}: data version {version} -> {version + 1}")
        version += 1
    return {"data_version": version, "data": data}


def load_save(text, installed):
    """installed: mod_id -> current data version. Unknown mods' data is kept, untouched."""
    save, report = json.loads(text), []
    for mod_id, entry in save["mods"].items():
        if mod_id in installed:
            save["mods"][mod_id] = upgrade(mod_id, entry, installed[mod_id], report)
        else:
            report.append(f"{mod_id}: not installed; its data is kept for when it returns")
    return save, report


# ---- the "copper_age" mod's history -----------------------------------------
@migration("copper_age", 1)
def v1_to_v2(data):
    """2.0 renamed the gear item. Old IDs in inventories become the new ID."""
    data["inventory"] = [("iron_gear" if i == "gear" else i) for i in data["inventory"]]
    return data


@migration("copper_age", 2)
def v2_to_v3(data):
    """3.0 stores inventories as counts instead of one entry per item."""
    counts = {}
    for item in data["inventory"]:
        counts[item] = counts.get(item, 0) + 1
    data["inventory"] = dict(sorted(counts.items()))
    return data


@migration("copper_age", 3)
def v3_to_v4(data):
    """4.0 removed the 'tin_ore' item. Refund it as copper ore, and say so."""
    tin = data["inventory"].pop("tin_ore", 0)
    if tin:
        data["inventory"]["copper_ore"] = data["inventory"].get("copper_ore", 0) + tin
        data.setdefault("notices", []).append(f"{tin} tin ore converted to copper ore")
    return data


if __name__ == "__main__":
    old_save = json.dumps({"game_version": "1.2.0", "mods": {
        "copper_age": {"data_version": 1,
                       "data": {"inventory": ["gear", "gear", "tin_ore", "copper_ore"]}},
        "lanterns": {"data_version": 2, "data": {"lit": 14}}}})
    save, report = load_save(old_save, {"copper_age": 4})
    print("\n".join(report))
    print(json.dumps(save["mods"]["copper_age"], sort_keys=True))
    # loading twice gives the same result (migrations run once per version step)
    again, report2 = load_save(json.dumps(save), {"copper_age": 4})
    print("second load changes:", [r for r in report2 if "->" in r], "| same:", again == save)
    try:
        load_save(json.dumps(save), {"copper_age": 3})
    except SaveError as e:
        print("SaveError:", e)
```

```
Output
copper_age: data version 1 -> 2
copper_age: data version 2 -> 3
copper_age: data version 3 -> 4
lanterns: not installed; its data is kept for when it returns
{"data": {"inventory": {"copper_ore": 2, "iron_gear": 2}, "notices": ["1 tin ore converted to copper ore"]}, "data_version": 4}
second load changes: [] | same: True
SaveError: copper_age: save has data version 4, but the installed mod only understands up to 3. Update the mod; the save was not changed.
```

A save made with version 1 reached version 4 through three small, separately tested steps. A second load changed nothing, because the data version records which steps have run. Loading the upgraded save with an older mod failed with an explanation instead of silently misreading data it does not understand.

## 11.4 Rules for migrations

1. **One step per data version.** Never write a migration that jumps from 1 straight to 4. Each step is small and is written while its change is fresh in your mind.
2. **Never edit a released migration.** Players have saves at every version. Changing an old step changes the result for some of them and not others. Fix mistakes with a new step.
3. **Work on a copy.** If any step fails, the original data is untouched and the player can still go back to the old version.
4. **Refuse the future.** Data from a newer version must never be loaded by an older mod; it may contain fields the old mod would drop when it saves.
5. **Keep what you do not understand.** Data from mods that are not installed, and fields your mod does not know, should survive load and save untouched.
6. **Tell the player about conversions** that change what they own, as the tin ore notice does.
7. **Make steps total.** A migration must handle every value it might meet, including empty inventories and data that earlier bugs wrote.

## 11.5 Removed content and uninstalled mods

When content disappears, a save still refers to it. Choose deliberately:

| Strategy | When to use | Cost |
| --- | --- | --- |
| Convert to something equivalent | The item was replaced or merged | Needs a migration and a notice |
| Refund | The item had a clear value in other resources | Players keep their progress |
| Keep a placeholder | You might bring it back, or another mod might use it | The player sees an unknown item |
| Delete with warning | Nothing sensible remains | Players lose something; say so in the changelog and on load |

Uninstalling is harder, because your code is no longer there to help. Where the game lets you, keep your saved data separate from the game’s so that the game can load without you (the save format in 11.3 does this), and document what happens when your mod is removed. Factorio, for example, removes a missing mod’s entities and items on load and tells the player; many other games simply leave orphaned data. Never promise that removal is safe unless you have tested it.

## 11.6 Writing saves safely

If your mod writes its own files, write them so a crash mid-write cannot destroy the previous version:

1. Write the new data to a temporary file in the same folder.
2. Flush it to disk.
3. Rename it over the old file. On the same disk, a rename replaces the file in one step.
4. Keep the previous version as a backup, and the backup from before the last migration until the player has played a while on the new version.

## 11.7 A test library of saves

The only proof that migrations work is loading real old saves. Keep a folder of **golden saves**, one or more made with each released data version, including awkward ones (empty, very large, made with known bugs). A test loads each through the current chain and checks properties that must hold: the load succeeds, the data version is current, no item IDs are unknown, and nothing the player owned disappeared without a notice. Run it on every change (Chapter 13).

## 11.8 How games provide migrations

| Game | Mechanism |
| --- | --- |
| Factorio | JSON files in a mod’s `migrations` folder rename prototypes (for example `{"item": [["gear", "iron-gear"]]}`); Lua migration files run once per save; `on_configuration_changed` lets scripts upgrade `storage` |
| Minecraft: Java Edition | The game upgrades its own data through its data fixer; mods use the loader’s registry remapping and their own versioned data |
| RimWorld | Save data is read through the game’s scribing system; mods handle missing or renamed fields in their own load code |
| Stardew Valley (SMAPI) | Mods store their own data through SMAPI’s data API, so they control its format and versioning |
| Bethesda games | No migration system; script data persists in saves, so authors document safe update and removal steps |

Use the game’s mechanism where one exists; it knows the save format better than you do. Where none exists, the pattern in 11.3 is enough.

## Exercises

1. Add a step from data version 4 to 5: stacks are capped at 100, and any extra goes to a new `overflow` dictionary with a notice. Test it on a save holding 250 copper ore.
2. Write `save_atomically(path, text)` that follows 11.6, keeping one `.bak` copy of the previous file. Test that a simulated crash after step 1 leaves the old file intact.
3. Write a test that loads every file in a `golden_saves` folder through `load_save` and checks the properties listed in 11.7.
4. A teammate wants to fix a typo bug in the released `v2_to_v3` migration by editing it. Explain what goes wrong for players, and what to do instead.

# Part IV: Large Projects
