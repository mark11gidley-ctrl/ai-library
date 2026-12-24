# Chapter 6: Data-Driven Mods


The most powerful mods often contain no code at all. When a game keeps its items, recipes, creatures and rules in data files, a mod can add or rebalance content by supplying more data. This chapter teaches the three ways to change data (add, override, patch), shows them in JSON, XML and Lua tables, and ends with validation and balancing practice.

## 6.1 Add, override, patch

| Technique | What it does | Strength | Risk |
| --- | --- | --- | --- |
| Add | Defines new things with new IDs | Never conflicts if IDs are namespaced | None, beyond balance |
| Override | Redefines an existing thing completely | Simple | Wipes every other mod’s change to that thing |
| Patch | Changes one field or list entry of an existing thing | Plays well with other mods | Breaks if the target’s structure changes |

Prefer adding, then patching. Override only when you truly replace something. The single biggest cause of mod incompatibility is two mods overriding the same record when each only wanted to change one field.

## 6.2 JSON: Tinkerton’s mods

Tinkerton merges every mod’s data files into the base data. Dictionaries merge field by field; any other value replaces the old one. The `copper_age` mod adds new items and recipes, and slips in one change to an existing item:

```json
{
  "items": {
    "copper_ore":   {"name": "Copper Ore",   "value": 2},
    "copper_plate": {"name": "Copper Plate", "value": 5},
    "wire":         {"name": "Copper Wire",  "value": 3},
    "iron_plate":   {"value": 6}
  },
  "recipes": {
    "copper_plate": {"inputs": {"copper_ore": 1}, "output": "copper_plate", "time": 3.2},
    "wire":         {"inputs": {"copper_plate": 1}, "output": "wire", "time": 0.5}
  }
}
```

Notice `"iron_plate": {"value": 6}`. Because dictionaries merge, this changes only the value and keeps the item’s name. A careless override that rewrote the whole item would have deleted its name.

Merging cannot express everything. “Make smelting twice as fast” depends on the current value, which another mod may already have changed. For that, Tinkerton supports explicit patch operations, as many real games do. The whole `faster_smelting` mod is a manifest and this `patches.json`:

```json
[{"op": "multiply", "path": "recipes.iron_plate.time", "by": 0.5}]
```

And its manifest, `mod.json`, which states the game versions it supports:

```json
{"id": "faster_smelting", "name": "Faster Smelting", "version": "1.1.0", "game_version": ">=1.2"}
```

A multiply patch composes with other mods: if another mod had already set the time to 4.0, this one makes it 2.0 rather than resetting it to a fixed number.

## 6.3 XML: RimWorld-style definitions and patches

RimWorld defines nearly all content in XML files called Defs, and lets mods change other mods’ Defs with **patch operations** that select nodes with XPath, a query language for XML. A simplified Def file:

```xml
<Defs>
  <ThingDef>
    <defName>Steel</defName>
    <label>steel</label>
    <statBases>
      <MarketValue>1.9</MarketValue>
      <Mass>0.5</Mass>
    </statBases>
  </ThingDef>
  <ThingDef>
    <defName>Plasteel</defName>
    <label>plasteel</label>
    <statBases>
      <MarketValue>9</MarketValue>
    </statBases>
  </ThingDef>
</Defs>
```

A patch file with four operations: replace a value, add a field, remove a field, and one that targets a Def that does not exist:

```xml
<Patch>
  <Operation Class="PatchOperationReplace">
    <xpath>ThingDef[defName="Steel"]/statBases/MarketValue</xpath>
    <value><MarketValue>2.5</MarketValue></value>
  </Operation>
  <Operation Class="PatchOperationAdd">
    <xpath>ThingDef[defName="Plasteel"]/statBases</xpath>
    <value><Mass>0.4</Mass></value>
  </Operation>
  <Operation Class="PatchOperationRemove">
    <xpath>ThingDef[defName="Steel"]/statBases/Mass</xpath>
  </Operation>
  <Operation Class="PatchOperationAdd">
    <xpath>ThingDef[defName="Uranium"]/statBases</xpath>
    <value><Mass>1.0</Mass></value>
  </Operation>
</Patch>
```

In real RimWorld patches the XPath starts from the document root, as in `/Defs/ThingDef[defName="Steel"]/statBases`. Here the paths are relative because the miniature below evaluates them from the `Defs` element, using Python’s built-in ElementTree, which supports a useful subset of XPath:

```python
"""A miniature of RimWorld-style XML patch operations, using only the standard library.
Usage: python3 xml_patch.py Defs.xml Patch.xml"""
import copy
import sys
import xml.etree.ElementTree as ET


def find_with_parents(root, xpath):
    """Return (parent, element) pairs that match xpath under root."""
    parents = {child: parent for parent in root.iter() for child in parent}
    return [(parents.get(el), el) for el in root.findall(xpath)]


def apply(root, patch_root, log):
    for i, op in enumerate(patch_root.findall("Operation"), 1):
        kind = op.get("Class")
        xpath = op.findtext("xpath").strip()
        matches = find_with_parents(root, xpath)
        if not matches:
            log.append(f"op {i} {kind}: no match for {xpath} (patch failed)")
            continue
        value = op.find("value")
        for parent, el in matches:
            if kind == "PatchOperationAdd":
                for child in value:
                    el.append(copy.deepcopy(child))
            elif kind == "PatchOperationReplace":
                idx = list(parent).index(el)
                parent.remove(el)
                for offset, child in enumerate(value):
                    parent.insert(idx + offset, copy.deepcopy(child))
            elif kind == "PatchOperationRemove":
                parent.remove(el)
            else:
                log.append(f"op {i}: unknown operation {kind}")
                break
        else:
            log.append(f"op {i} {kind}: {len(matches)} match(es)")


if __name__ == "__main__":
    defs = ET.parse(sys.argv[1]).getroot()
    patch = ET.parse(sys.argv[2]).getroot()
    log = []
    apply(defs, patch, log)
    print("\n".join(log))
    ET.indent(defs)
    print(ET.tostring(defs, encoding="unicode"))
```

```text
$ python3 xml_patch.py Steel.xml MyPatch.xml
op 1 PatchOperationReplace: 1 match(es)
op 2 PatchOperationAdd: 1 match(es)
op 3 PatchOperationRemove: 1 match(es)
op 4 PatchOperationAdd: no match for ThingDef[defName="Uranium"]/statBases (patch failed)
<Defs>
  <ThingDef>
    <defName>Steel</defName>
    <label>steel</label>
    <statBases>
      <MarketValue>2.5</MarketValue>
    </statBases>
  </ThingDef>
  <ThingDef>
    <defName>Plasteel</defName>
    <label>plasteel</label>
    <statBases>
      <MarketValue>9</MarketValue>
      <Mass>0.4</Mass>
    </statBases>
  </ThingDef>
</Defs>
```

The failed fourth operation matters. A patch that matches nothing usually means the target changed or a mod it expected is missing. RimWorld logs failed patches as errors, and offers conditional operations (`PatchOperationFindMod`, `PatchOperationConditional`) so a patch can apply only when another mod is present. Use them for compatibility patches instead of letting a patch fail.

## 6.4 Lua tables: Factorio’s data stage

Factorio defines its prototypes (items, recipes, technologies, entities) in Lua during a **data stage** that runs before the game starts. Each mod’s `data.lua` adds prototypes with `data:extend`, and the whole table `data.raw` is open to every mod. Loading runs in three passes, `data.lua`, then `data-updates.lua`, then `data-final-fixes.lua`, each across all mods in order, so a mod can add content first and adjust other mods’ content in a later pass. A new item:

```lua
data:extend({
  {
    type = "item",
    name = "reinforced-gear",
    icon = "__reinforced-gears__/graphics/icons/reinforced-gear.png",
    icon_size = 64,
    subgroup = "intermediate-product",
    order = "c[iron-gear-wheel]-b[reinforced-gear]",
    stack_size = 100
  }
})
```

And a careful patch, written for `data-updates.lua`, that changes one ingredient of a base recipe only if the recipe looks as expected:

```lua
local engine = data.raw.recipe["engine-unit"]
if engine and engine.ingredients then
  for _, ingredient in pairs(engine.ingredients) do
    if ingredient.name == "iron-gear-wheel" then
      ingredient.name = "reinforced-gear"
      ingredient.amount = 1
    end
  end
end
```

Because data is code, Lua data mods can compute: scale every recipe by a setting, copy a prototype with `table.deepcopy` and tweak it, or add variants in a loop. Chapter 10 builds this mod in full and runs it.

## 6.5 Content packs: Stardew Valley with Content Patcher

Stardew Valley’s most popular data framework is Content Patcher, a SMAPI mod that applies JSON edits to the game’s assets. A content pack is a folder with a `manifest.json` and a `content.json`. The manifest names Content Patcher as the framework it is for:

```json
{
  "Name": "Spiced Tea",
  "Author": "YourName",
  "Version": "1.0.0",
  "Description": "Adds spiced tea and makes parsnips a little cheaper.",
  "UniqueID": "YourName.SpicedTea",
  "UpdateKeys": [],
  "ContentPackFor": {
    "UniqueID": "Pathoschild.ContentPatcher"
  }
}
```

The content file loads a sprite sheet, adds a new object with a namespaced ID, and patches one field of a base object (24 is the parsnip):

```json
{
  "Format": "2.3.0",
  "Changes": [
    {
      "Action": "Load",
      "Target": "Mods/{{ModId}}/Objects",
      "FromFile": "assets/objects.png"
    },
    {
      "Action": "EditData",
      "Target": "Data/Objects",
      "Entries": {
        "{{ModId}}_SpicedTea": {
          "Name": "{{ModId}}_SpicedTea",
          "DisplayName": "Spiced Tea",
          "Description": "Warm, sweet and a little peppery.",
          "Type": "Basic",
          "Category": -26,
          "Price": 220,
          "Texture": "Mods/{{ModId}}/Objects",
          "SpriteIndex": 0,
          "Edibility": 30,
          "IsDrink": true
        }
      }
    },
    {
      "Action": "EditData",
      "Target": "Data/Objects",
      "Fields": {
        "24": { "Price": 30 }
      }
    }
  ]
}
```

`Entries` adds or replaces a whole entry; `Fields` patches individual fields, which is the polite choice for base-game content. `Format` tells Content Patcher which version of its format you wrote for; set it to the version you test with (2.0.0 or later for Stardew Valley 1.6). Content Patcher’s author guide lists every action and field, and the Stardew Valley wiki documents each data asset.

## 6.6 Minecraft data packs

Minecraft Java Edition data packs change recipes, loot tables, advancements, world generation and more, with no code and no mod loader. A data pack has a `pack.mcmeta` and a `data/<namespace>/` tree. A shaped crafting recipe at `data/mymod/recipe/golden_lantern.json`:

```json
{
  "type": "minecraft:crafting_shaped",
  "pattern": [
    "GGG",
    "GTG",
    "GGG"
  ],
  "key": {
    "G": "minecraft:gold_nugget",
    "T": "minecraft:torch"
  },
  "result": {
    "id": "minecraft:lantern",
    "count": 1
  }
}
```

Recipe and folder formats have changed several times (folder names became singular in 1.21, and ingredient keys became plain item IDs in 1.21.2), so check the Minecraft Wiki’s recipe page for the exact format of your version. Data pack format numbers differ from resource pack numbers.

## 6.7 Validate everything

A typo in data is the most common mod bug, and many games react with a vague crash. Validate before you test in game:

- **Parse every file** with a strict parser (`python3 -m json.tool file.json`, or an XML parser) as part of your build.
- **Use schemas** where they exist. VS Code validates JSON against a JSON Schema and underlines mistakes as you type; community schemas exist for many games.
- **Check references:** every ID your data mentions should exist in the base game or your mod. Tinkerton’s `craft_report` would crash on a recipe that uses an unknown item; Exercise 3 asks you to catch that early.
- **Read the game log** after the first load of every change.

## 6.8 Balancing with numbers

Data mods are balance mods, whether you intend it or not. A professional habit: model the economy in a spreadsheet before you set values. For a crafting game, compute each item’s raw material cost and crafting time, then compare value per second of crafting. If your new item earns ten times more per minute than anything at its tier, it will dominate play. Write down your intended tier and target numbers in the mod’s design notes, so you can explain every value when players ask.

## Exercises

1. Write a Tinkerton mod called `steel_works` that adds `steel` (made from 2 iron plates in 5 seconds) and depends on nothing. Run the game and confirm the new recipe appears and no conflict is reported.
2. Write a Tinkerton `patches.json` that makes every gear cost one more iron plate, using an `add` operation. Why is `add` safer here than setting the value to 3?
3. Add a reference check to Tinkerton: after loading, report any recipe whose inputs or output name an item that does not exist, instead of crashing. Test it with a mod that has a typo.
4. Write a RimWorld-style patch that adds `<Flammability>0</Flammability>` to Plasteel’s `statBases`, and run it through `xml_patch.py`.

# Part III: Code Mods
