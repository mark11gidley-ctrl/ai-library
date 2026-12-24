# Appendix A: Exercise Solutions


Solutions with code were run, and the output shown is what they printed. Discussion questions have model answers; yours may differ and still be right.

## Chapter 1

1. Answers depend on the game. Evidence for official support: a `mods` folder, an official editor, documentation from the developer. Evidence for a community framework: a separate loader you install first. Evidence for asset replacement only: guides that tell you to copy files into the data folder.
2. (a) Balance. (b) Content, approaching an overhaul. (c) Utility. (d) Cosmetic.
3. One possible ladder: change the value of an existing fish item; replace one fish texture; add one new fish item that can be sold; add a script that gives the fish when the player uses a rod at water; add five fish, a rod and a setting for catch rate; only then add a fishing minigame.

## Chapter 2

1. Answers depend on the game. A good summary names what is allowed (for example, sharing free mods), what is forbidden (for example, selling them or redistributing game files) and anything about online play.
2. The edited file contains the developer's original work, so sharing it redistributes their copyrighted file. Better: ship only new files the game loads alongside the original (an override or add-on), or ship a patch that applies the change on the player's machine.
3. (a) Acceptable: you run the server and server-side mods are the supported route. (b) Not acceptable without the developer's explicit permission: competitive online games often ban any client modification, and it risks other players' experience and your account. (c) Acceptable if the game's policy allows donations and the mod stays free. (d) Not acceptable: ask first, follow the library's licence, and credit the author.

## Chapter 3

1. Answers depend on the games.
2. A suitable `.gitignore`:

```text
dist/
*.blend1
*.kra~
```

3. With three plates, the run prints `Gear <- 3 Iron Plate (1.0s)`. Restore the base file afterwards.

## Chapter 4

1. Answers depend on the games. Typical clues: `UnityPlayer.dll` and a `_Data` folder for Unity, `.pak` files under `Content/Paks` for Unreal, `.pck` for Godot, `.vpk` for Source, `.esm` and `.bsa` for Bethesda.
2. Put the new signatures at the front of the list so they are checked first:

```python
import sniff
sniff.MAGIC[:0] = [(b"fLaC", "FLAC audio"), (b"BM", "bitmap image")]
print(sniff.sniff("a.flac"), "|", sniff.sniff("b.bmp"))
```

```text
FLAC audio | bitmap image
```

Two-byte signatures such as `BM` can match unrelated files by chance, so treat them as hints, not proof.

3. `hard_mode` still wins. With no `load_after`, it has no ordering constraints, so it is sorted alphabetically among the mods that are ready: `copper_age`, then `electric_tools` (which became ready after `copper_age`), then `faster_smelting`, then `hard_mode`. Running the game confirms the same load order. The lesson: alphabetical luck is not a plan. If your mod must load after another, say so in its manifest.

## Chapter 5

1. Answers depend on the files. Any image whose width or height is not a power of two is flagged.
2. Scale (the model was built in different units, often centimetres versus metres) and orientation or origin (the up axis or the pivot point differs from the original). Fix both by importing the original model into Blender, matching its scale, axes and origin, and exporting with the same settings.
3. `assets/minecraft/textures/item/diamond_sword.png` inside the resource pack.

## Chapter 6

1. and 2. The `steel_works` mod: `mods/steel_works/mod.json`:

```json
{"id": "steel_works", "name": "Steel Works", "version": "1.0.0"}
```

`mods/steel_works/data/steel.json`:

```json
{
  "items":   {"steel": {"name": "Steel", "value": 14}},
  "recipes": {"steel": {"inputs": {"iron_plate": 2}, "output": "steel", "time": 5.0}}
}
```

And for exercise 2, `mods/steel_works/patches.json`:

```json
[{"op": "add", "path": "recipes.gear.inputs.iron_plate", "value": 1}]
```

The recipes in the output now include steel, and gears cost three plates:

```text
Recipes:
  Circuit        <- 3 Copper Wire, 1 Iron Plate  (2.0s)
  Copper Plate   <- 1 Copper Ore  (3.2s)
  Gear           <- 3 Iron Plate  (1.0s)
  Iron Plate     <- 2 Iron Ore  (1.6s)
  Steel          <- 2 Iron Plate  (5.0s)
  Copper Wire    <- 1 Copper Plate  (0.5s)
```

`add` is safer than setting the value to 3 because it builds on whatever the value already is. If another mod had already raised the cost to 4, `add` makes it 5 and keeps both mods' intent; setting 3 would silently undo the other mod.

3. A reference checker that runs after loading:

```python
"""Chapter 6, exercise 3: report recipes that name unknown items."""
from tinkerton import load_game


def check_references(data):
    problems = []
    items = data["items"]
    for rid, recipe in sorted(data["recipes"].items()):
        for name in list(recipe["inputs"]) + [recipe["output"]]:
            if name not in items:
                problems.append(f"recipe '{rid}' uses unknown item '{name}'")
    return problems


if __name__ == "__main__":
    data, order, report, conflicts = load_game()
    for p in check_references(data):
        print("ERROR", p)
```

With a test mod whose recipe misspells `iron_plate` and forgets to define its output item `bolt`:

```text
ERROR recipe 'bolt' uses unknown item 'iron_plat'
ERROR recipe 'bolt' uses unknown item 'bolt'
```

Call `check_references` inside `load_game` and skip or disable the broken recipe, so the game reports the problem instead of crashing.

4. The patch:

```xml
<Patch>
  <Operation Class="PatchOperationAdd">
    <xpath>ThingDef[defName="Plasteel"]/statBases</xpath>
    <value><Flammability>0</Flammability></value>
  </Operation>
</Patch>
```

```text
op 1 PatchOperationAdd: 1 match(es)
    <defName>Plasteel</defName>
    <label>plasteel</label>
    <statBases>
      <MarketValue>9</MarketValue>
      <Flammability>0</Flammability>
    </statBases>
  </ThingDef>
```

## Chapter 7

1. and 2. Add one line to the sandbox after `env.string.dump = nil`:

```lua
  env.string.rep = nil                    -- no giant strings
```

Then make the API function check its arguments. The host raises a Python exception, which lupa turns into a Lua error that the sandbox's `pcall` catches:

```python
def add_item(name, value):
    if not isinstance(name, str) or not isinstance(value, (int, float)):
        raise TypeError(f"add_item(name: string, value: number), got {name!r}, {value!r}")
    log.append(f"registered item {name} = {value}")
```

With two new test mods, `rep_mod` (`local s = string.rep("x", 1e9)`) and `sloppy_mod` (`game.add_item(42, "cheap")`):

```text
good_mod      ok=True  
nosy_mod      ok=False nosy_mod:1: attempt to index a nil value (global 'io')
loop_mod      ok=False loop_mod:1: script ran too long
bytecode_mod  ok=False attempt to load a binary chunk (mode is 't')
rep_mod       ok=False rep_mod:1: attempt to call a nil value (field 'rep')
sloppy_mod    ok=False add_item(name: string, value: number), got 42, 'cheap'
registered item lantern = 15
[good_mod] hello from good_mod
```

Removing `string.rep` is a blunt fix. A real game would rather keep it and enforce a memory limit through a custom allocator.

3. Not run:

```lua
-- not run: Garry's Mod, server realm
local given = {}
hook.Add("PlayerSpawn", "StarterKit_GiveCrowbar", function(ply)
  local id = ply:SteamID()
  if given[id] then return end
  given[id] = true
  ply:Give("weapon_crowbar")
end)
```

4. `os.time()` returns each computer's own clock, which differs between players. Factorio multiplayer requires every machine to compute identical state, so storing different values desyncs the game. Factorio removes such functions from its Lua for this reason. Use `game.tick` instead, which is identical on every machine.

## Chapter 8

1. Treat optional mods like `load_after` entries: add them to the ordering constraints only if they are present. In `load_order`, change the list of wanted mods to `list(m["dependencies"]) + m["load_after"] + m.get("optional", [])`; the existing `if dep in mods` test already ignores absent ones. Tested with a compatibility mod that names a larger mod as optional:

```text
with zzz_big:    ['zzz_big', 'aaa_compat']
without zzz_big: ['aaa_compat']
```

2. The game stops with:

```text
ModError: load order cycle between: a, c
```

Guessing would produce an order that depends on details such as file system order, so two players with the same mods could get different results, and bugs would be impossible to reproduce. A clear error lets the authors fix their manifests.

3. Factorio `info.json` (Factorio names use hyphens by convention):

```json
{"dependencies": ["base >= 2.1.0", "copper-age >= 1.2.0"]}
```

RimWorld `About.xml` fragment:

```xml
<ModMetaData>
  <packageId>yourname.electrictools</packageId>
  <modDependencies>
    <li>
      <packageId>yourname.copperage</packageId>
      <displayName>Copper Age</displayName>
    </li>
  </modDependencies>
  <loadAfter>
    <li>yourname.copperage</li>
  </loadAfter>
</ModMetaData>
```

RimWorld dependencies do not state minimum versions, so put version requirements on the mod page.

4. When a prefix returns false, Harmony skips the original method and the remaining prefixes. Postfixes still run, but they now see a result the original never produced, and any mod that relied on the original's side effects breaks. Rewrite as a postfix that reads and adjusts `__result`, or as a prefix that only changes arguments and returns nothing.

## Chapter 9

1. Answers depend on the game.
2. First, that the plugin is enabled and loaded at all (the mod manager's plugin list). Second, its position in load order: a later plugin may override the same records; check with xEdit, which shows the winning record. Third, missing masters or requirements (a framework or script extender the mod needs, at the right version for the game executable).
3. Factorio's server makes every client download the same mods automatically, so joining is one click. Stardew Valley content mods usually must be installed by each player by hand. Factorio's approach is easier for players, and it is possible because the game controls mod loading and distribution itself.
4. (1) Read the game's terms and any modding statement; stop if mods are forbidden. (2) Choose a loader that supports the game's build (BepInEx or MelonLoader, Mono or IL2CPP). (3) Study the game's code only as far as needed, without publishing any of it. (4) Write a small plugin that patches one method with a Harmony postfix, single-player only. (5) Publish only your own plugin, with clear install and uninstall steps, on the site the game's community uses.

## Chapter 10

1. Add the setting to `settings.lua`:

```lua
data:extend({
  {
    type = "bool-setting",
    name = "reinforced-gears-announce",
    setting_type = "runtime-global",
    default_value = true,
    order = "b"
  }
})
```

In `control.lua`, keep counting but return before printing when announcements are off:

```lua
  if not settings.global["reinforced-gears-announce"].value then return end
  local step = settings.global["reinforced-gears-milestone"].value
```

The harness needs `["bool-setting"] = {}` in `data.raw`. Crafting 150 gears with each value gives (count, messages):

```text
announce on : (150, 1)
announce off: (150, 0)
```

2. Replace the harness engine recipe's gear with another mod's `brass-gear` before running `data-updates.lua`. The recipe is left alone:

```text
[('steel-plate', 1), ('brass-gear', 2), ('pipe', 2)]
```

3. `locale/de/locale.cfg`:

```ini
[item-name]
reinforced-gear=Verstärktes Zahnrad

[item-description]
reinforced-gear=Ein stahlbeschlagenes Zahnrad für Motoren und schwere Maschinen.

[technology-name]
reinforced-gears=Verstärkte Zahnräder

[mod-setting-name]
reinforced-gears-milestone=Meilensteingröße

[reinforced-gears]
milestone=Du hast __1__ verstärkte Zahnräder hergestellt.
```

4. Convert old numbers to tables in the initialiser that both `on_init` and `on_configuration_changed` call. It is safe to run more than once:

```lua
local function init_storage()
  storage.crafted = storage.crafted or {}
  for index, value in pairs(storage.crafted) do
    if type(value) == "number" then                   -- old format: convert
      storage.crafted[index] = { total = value, last_tick = game.tick }
    end
  end
end
```

Run against a version 1.0.0 save state, twice:

```text
1 {'last_tick': 5000, 'total': 205}
2 {'last_tick': 5000, 'total': 99}
```

The event handler must then read and write `storage.crafted[index].total`.

## Chapter 11

1. A test that calls the loader's `check` function directly:

```python
import unittest
from tinkerton import check


class TooOldDependency(unittest.TestCase):
    def test_skipped_with_reason(self):
        mods = {
            "lib": {"version": "1.0.0", "game_version": "*", "dependencies": {},
                    "incompatible": []},
            "addon": {"version": "1.0.0", "game_version": "*",
                      "dependencies": {"lib": ">=2.0"}, "incompatible": []},
        }
        report = []
        check(mods, report)
        self.assertNotIn("addon", mods)
        self.assertIn("lib", mods)
        self.assertEqual(report, ["SKIP  addon: needs lib >=2.0, found 1.0.0"])
```

It passes.

2. Eight rounds. Each round halves the suspects: 150, 75, 38, 19, 10, 5, 3, 2, 1. Equivalently, 2 to the power of 7 is 128, which is less than 150, and 2 to the power of 8 is 256, which covers it.
3. Record each file's original spelling as well as its lower-case key, and warn when one key has several spellings:

```python
from collections import defaultdict
from pathlib import Path

def overrides(folders):
    owners, spellings = defaultdict(list), defaultdict(set)
    for folder in folders:
        for p in Path(folder).rglob("*"):
            if p.is_file():
                rel = p.relative_to(folder).as_posix()
                owners[rel.lower()].append(Path(folder).name)
                spellings[rel.lower()].add(rel)
    for key, names in sorted(owners.items()):
        if len(names) > 1:
            print(f"{key}: provided by {', '.join(names)}; winner: {names[-1]}")
        if len(spellings[key]) > 1:
            print(f"  WARNING case differs: {sorted(spellings[key])} (breaks on case-sensitive systems)")
```

```text
textures/rock.dds: provided by ModA, ModB; winner: ModB
  WARNING case differs: ['Textures/Rock.dds', 'textures/rock.dds'] (breaks on case-sensitive systems)
```

4. (1) Start the game through SMAPI and confirm no red errors in the console. (2) Load a save, spawn or buy the spiced tea, and check its name, description, price and sprite. (3) Drink it and confirm it restores energy. (4) Check a parsnip's sell price is 30. (5) Quit, remove the mod, and confirm the save still loads.

## Chapter 12

1. A content pack packager:

```python
"""Chapter 12, exercise 1: package a Stardew Valley content pack."""
import json
import re
import sys
import zipfile
from pathlib import Path

REQUIRED = ("Name", "Author", "Version", "UniqueID", "ContentPackFor")
SKIP = {".kra", ".psd", ".xcf", ".zip", ".log"}


def pack(folder, out_dir):
    manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8-sig"))
    missing = [k for k in REQUIRED if k not in manifest]
    if missing:
        raise SystemExit(f"manifest.json is missing: {', '.join(missing)}")
    if not re.fullmatch(r"\d+\.\d+\.\d+", manifest["Version"]):
        raise SystemExit("Version must look like 1.2.3")
    safe_name = re.sub(r"[^A-Za-z0-9]+", "", manifest["Name"])
    target = out_dir / f"{safe_name}-{manifest['Version']}.zip"
    if target.exists():
        raise SystemExit(f"{target.name} already exists: bump the version first")
    out_dir.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
        for path in sorted(folder.rglob("*")):
            if path.is_file() and path.suffix.lower() not in SKIP:
                z.write(path, f"{folder.name}/{path.relative_to(folder).as_posix()}")
    print(target.name, zipfile.ZipFile(target).namelist())


if __name__ == "__main__":
    pack(Path(sys.argv[1]), Path(sys.argv[2]))
```

Run on the Chapter 6 content pack, with a stray source file `objects.kra` in its `assets` folder:

```text
SpicedTea-1.0.0.zip ['SpicedTea/assets/objects.png', 'SpicedTea/content.json', 'SpicedTea/manifest.json']
```

The `utf-8-sig` encoding accepts manifests saved with a byte order mark, which some Windows editors add.

2. Add to `pack` before building:

```python
import re

def changelog_mentions(text, version):
    return re.search(rf"^Version:\s*{re.escape(version)}\s*$", text, re.M) is not None
```

and stop with an error when `changelog_mentions((folder / "changelog.txt").read_text(), info["version"])` is false. Against the Chapter 10 changelog it returns True for 1.0.0 and False for 1.0.1.

3. Model summary: "Adds reinforced gears, a steel mid-game part used in engines, unlocked by research." The other parts follow Section 12.4, using the design page from Section 10.1.

## Chapter 13

1. `git init`, add the `.gitignore`, commit, and `git tag v1.0.0`; `git tag` lists the tag.
2. (1) Add `wire_copper` as a new item and switch every recipe to it. (2) Keep `copper_wire` registered, hidden from menus. (3) On load, convert every stored `copper_wire` to `wire_copper` (a migration). (4) Release, and say in the changelog that the old item will be removed later. (5) Several versions later, after players have loaded their saves, remove `copper_wire`.
3. Factorio changelog format:

```text
---------------------------------------------------------------------------------------------------
Version: 1.1.0
Date: 2027-02-01
  Features:
    - Setting to turn milestone messages off.
---------------------------------------------------------------------------------------------------
Version: 1.0.1
Date: 2027-01-10
  Bugfixes:
    - Fixed the technology icon size.
---------------------------------------------------------------------------------------------------
Version: 1.0.0
Date: 2026-12-24
  Features:
    - Reinforced gear item, recipe and technology.
```

## Chapter 14

1. Model questions: Is it safe to add to an existing save? (Yes.) Is it safe to remove? (Yes; reinforced gears disappear.) Does it work in multiplayer? (Yes; the server syncs it.) Does it change other mods' recipes? (Only the base engine unit, and only if unchanged.) How do I turn the messages off? (Map settings, from version 1.1.0.)
2. "Sorry your save is in trouble. I'd like to fix this. Could you share your game version, the mod version, your full log file and, if possible, the save? Until then, a backup from before the problem started is the safest option."
3. Model plan: the item in the crafting menu (3 s), researching the technology (5 s), hand-crafting gears with the milestone message appearing (10 s), the engine recipe using the gear (5 s), the mod settings screen (4 s), the mod name and portal link (3 s).
4. Answers depend on your mod.
