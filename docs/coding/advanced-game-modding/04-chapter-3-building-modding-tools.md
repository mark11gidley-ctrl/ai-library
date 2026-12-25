# Chapter 3: Building Modding Tools


Every mature modding community stands on tools somebody wrote: unpackers, editors, validators, converters, conflict checkers and build scripts. Writing them is often the most valuable contribution an advanced modder can make, because one good tool improves thousands of mods. This chapter sets out what makes a tool trustworthy, then builds `modtool`, a validator and differ for Tinkerton 2 data, and uses it to triage a game update.

## 3.1 What modders need from tools

| Kind of tool | What it does | Well-known examples |
| --- | --- | --- |
| Unpacker and repacker | Reads and writes the game’s archives | BSA/BA2 tools for Bethesda games, UnrealPak and retoc for Unreal |
| Data editor | Edits records with a view of what every mod changes | xEdit for Bethesda games |
| Validator | Checks data for type errors, bad references and impossible values | Schema checks in CI, the game’s own log warnings |
| Differ and conflict checker | Shows what changed between versions or which mods touch the same records | xEdit conflict views, Tinkerton’s conflict report |
| Converter | Turns assets into the game’s formats | Blender exporters, texture converters |
| Build and release script | Turns a source repository into a clean package | The first book’s `pack_mod.py` |
| Mod manager | Installs, orders and switches sets of mods without touching the game folder | Mod Organizer 2, Vortex, r2modman, Prism Launcher |

Before you write a tool, look for one. If one exists and is maintained, contribute to it. Write your own when nothing exists, when the existing tool cannot be extended, or when you need a small script for your own project.

## 3.2 Principles of trustworthy tools

Players and modders run your tool on files they care about. These principles keep that trust.

1. **Never change input files in place.** Read inputs, write outputs somewhere else. If a tool must edit in place, make a backup first and say so.
2. **Be deterministic.** The same input gives the same output, byte for byte where possible. Sort keys and file lists; never depend on dictionary order from older languages, file system order, time stamps or random numbers.
3. **Report precisely.** Every error names the file and the path inside it, like `recipes.wire.time: must be > 0`, so the user can fix it without guessing.
4. **Use exit codes.** Return 0 on success and non-zero on failure, so the tool works in scripts and continuous integration (Chapter 13).
5. **Start with a command line.** A command-line tool can be scripted, tested and wrapped in a graphical interface later. A graphical tool rarely becomes scriptable.
6. **Keep game files out.** A tool must never ship the game’s own files or keys. It should work on the user’s own install.
7. **Document the formats it understands** and the game versions it was tested against.

## 3.3 modtool: validating data

Data mods fail in predictable ways: a number typed as text, a negative time, a recipe that points to an item that does not exist. The game may crash, or worse, load silently and misbehave. A validator catches these at build time.

```python
"""modtool.py: a small command-line toolkit for Tinkerton 2 data.

  python3 modtool.py validate DATA.json        check types, ranges and references
  python3 modtool.py diff OLD.json NEW.json    list every added, removed and changed value
"""
import json
import sys

SCHEMA = {   # field -> (type, rule); a rule returns an error string or None
    "items": {"name": (str, None),
              "value": ((int, float), lambda v: None if v >= 0 else "must be >= 0")},
    "recipes": {"inputs": (dict, None), "output": (str, None),
                "time": ((int, float), lambda v: None if v > 0 else "must be > 0")},
}


def validate(data):
    errors = []
    for section, fields in SCHEMA.items():
        for key, entry in data.get(section, {}).items():
            for field, (kind, rule) in fields.items():
                where = f"{section}.{key}.{field}"
                if field not in entry:
                    errors.append(f"{where}: missing")
                elif not isinstance(entry[field], kind) or isinstance(entry[field], bool):
                    errors.append(f"{where}: expected {getattr(kind, '__name__', 'number')}, "
                                  f"got {type(entry[field]).__name__}")
                elif rule and (msg := rule(entry[field])):
                    errors.append(f"{where}: {msg}")
    items = data.get("items", {})
    for rid, r in data.get("recipes", {}).items():     # references must resolve
        for iid in list(r.get("inputs", {})) + [r.get("output")]:
            if iid not in items:
                errors.append(f"recipes.{rid}: unknown item '{iid}'")
    return errors


def diff(old, new, path=""):
    """Yield (kind, path, old, new) for every difference, in sorted key order."""
    for key in sorted(set(old) | set(new)):
        here = f"{path}.{key}" if path else key
        if key not in new:
            yield ("removed", here, old[key], None)
        elif key not in old:
            yield ("added", here, None, new[key])
        elif isinstance(old[key], dict) and isinstance(new[key], dict):
            yield from diff(old[key], new[key], here)
        elif old[key] != new[key]:
            yield ("changed", here, old[key], new[key])


def main(argv):
    if len(argv) == 2 and argv[0] == "validate":
        errors = validate(json.load(open(argv[1], encoding="utf-8")))
        for e in errors:
            print("ERROR", e)
        print(f"{len(errors)} error(s)")
        return 1 if errors else 0
    if len(argv) == 3 and argv[0] == "diff":
        old, new = (json.load(open(p, encoding="utf-8")) for p in argv[1:])
        for kind, path, a, b in diff(old, new):
            detail = {"added": f"= {b!r}", "removed": f"(was {a!r})",
                      "changed": f"{a!r} -> {b!r}"}[kind]
            print(f"{kind:<8} {path} {detail}")
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
```

Two details matter. Python counts `True` as an integer, so the type check rejects booleans explicitly. And reference checks run after type checks, across the whole data set: a validator that checks one record at a time cannot see that a recipe points nowhere.

Run against the merged data of a broken mod:

```
Output
ERROR items.copper_wire.value: expected number, got str
ERROR recipes.wire.time: must be > 0
ERROR recipes.gear: unknown item 'gear'
ERROR recipes.wire: unknown item 'copper_plate'
4 error(s)
```

The mod deleted the `gear` item but left a recipe that makes it, added wire made from a copper plate nobody defined, typed a value as the word “two”, and gave a recipe a negative time. All four would have reached players without the check. For larger projects, describe your schema in JSON Schema and use an existing validator library; the hand-written version here shows what such libraries do.

## 3.4 modtool: diffing data

A differ answers two questions you ask constantly: what exactly does my mod change, and what changed between two versions of the game? `diff` walks both trees in sorted order and reports every leaf that was added, removed or changed. Comparing base data with the same broken mod:

```
Output
added    items.copper_wire = {'name': 'Copper wire', 'value': 'two'}
removed  items.gear (was {'name': 'Gear', 'value': 8})
changed  items.iron_plate.value 3 -> 4
changed  recipes.iron_plate.inputs.iron_ore 1 -> 2
added    recipes.wire = {'inputs': {'copper_plate': 1}, 'output': 'copper_wire', 'time': -1}
```

Put this output in your release notes and your pull request descriptions. It is the most honest description of a data mod there is.

## 3.5 Triage after a game update

When a game updates, most of its changes do not affect your mod. The ones that do are changes to anything your mod also sets. A triage tool intersects the two:

```python
"""triage.py: which game changes touch what my mod changes?

  python3 triage.py OLD_BASE.json NEW_BASE.json MOD.json
"""
import json
import sys
from modtool import diff


def leaf_paths(data, path=""):
    for key, value in data.items():
        here = f"{path}.{key}" if path else key
        if isinstance(value, dict) and value:
            yield from leaf_paths(value, here)
        else:
            yield here


def related(a, b):
    """True if one path equals the other or contains it."""
    return a == b or a.startswith(b + ".") or b.startswith(a + ".")


old, new, mod = (json.load(open(p, encoding="utf-8")) for p in sys.argv[1:4])
touched = list(leaf_paths(mod))
hits = 0
for kind, path, a, b in diff(old, new):
    mine = [t for t in touched if related(t, path)]
    if mine:
        hits += 1
        print(f"CHECK {kind:<8} {path}  (your mod sets: {', '.join(mine)})")
print(f"{hits} game change(s) touch your mod; "
      f"{sum(1 for _ in diff(old, new)) - hits} other change(s) do not")
```

Game version 1.3 renames the gear recipe from `gear` to `iron_gear`, renames the gear item’s display name, and adds steel. The mod speeds up the gear and iron plate recipes and raises the gear’s value. The full diff between the versions has five entries:

```
Output
changed  items.gear.name 'Gear' -> 'Iron gear'
added    items.steel = {'name': 'Steel', 'value': 12}
removed  recipes.gear (was {'inputs': {'iron_plate': 2}, 'output': 'gear', 'time': 0.5})
added    recipes.iron_gear = {'inputs': {'iron_plate': 2}, 'output': 'gear', 'time': 0.5}
added    recipes.steel = {'inputs': {'iron_plate': 5}, 'output': 'steel', 'time': 16}
```

Triage narrows it to the one that matters:

```
Output
CHECK removed  recipes.gear  (your mod sets: recipes.gear.time)
1 game change(s) touch your mod; 4 other change(s) do not
```

This is exactly the kind of break that slips through manual testing. After the update, the mod’s `recipes.gear.time` would create a new recipe holding only a time, with no inputs or output, while the real recipe, now `iron_gear`, keeps its old speed. The validator from 3.3 would flag the half-built recipe as missing fields; triage tells you why it happened and where to look. Run both in your update checklist.

## 3.6 When to build an editor

A graphical editor is worth building when the data is large, interlinked or visual: dialogue trees, maps, skill trees, or thousands of records where users need to see what each mod changes. Before you start, check three things:

1. **Can an existing general tool do it?** Map editors such as Tiled, spreadsheet exports, or a JSON editor with your schema loaded cover many cases.
2. **Is the command-line core finished?** Build the editor on top of the same reader, writer, validator and differ, never beside them, so the editor cannot write files the tools would reject.
3. **Who will maintain it?** Editors take far more upkeep than scripts. A browser-based editor that reads and writes files locally (no server, no uploads) is often the easiest to keep running across operating systems.

## 3.7 Releasing a tool

Treat a tool like a mod with a wider audience. Give it a licence (MIT or Apache 2.0 are common for tools), a README with examples, a list of supported game versions and formats, a changelog, and releases built by a script with published checksums. Keep sample files that you made yourself in the repository for tests; never commit the game’s files. If the tool must ship as an executable, build it in continuous integration from tagged source so users can see exactly what went into it.

## Exercises

1. Extend `validate` so a recipe whose inputs include its own output (a recipe that consumes what it makes) is reported.
2. Teach `diff` to report likely renames: a removed key and an added key in the same section whose values are equal. Run it on the 1.2 and 1.3 data and confirm it reports `recipes.gear` renamed to `recipes.iron_gear`.
3. Add a `--json` option to `modtool diff` that prints the changes as a JSON list, so other tools can consume them.
4. A user asks you to make `modtool` fix errors automatically. Which of the four errors in 3.3 could a tool safely fix, and which must a human decide? Explain.

# Part II: Code Inside the Game
