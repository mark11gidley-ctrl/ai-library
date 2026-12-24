# Chapter 10: A Complete Mod, Start to Finish


This chapter builds one real mod from idea to release: **Reinforced Gears** for Factorio 2.1. It adds a mid-game part, unlocks it with research, works it into a base-game recipe, adds a player setting, and tracks a milestone at runtime. Along the way it uses everything from Parts I to IV: data, scripts, localisation, testing and packaging. Factorio is the example because its official API is stable and documented, and because its Lua logic can be tested outside the game. The steps transfer to any game.

## 10.1 Write a one-page design

Before any code, write down what the mod does and what it does not do:

- **Goal:** give steel a mid-game use in machinery, without adding a new production chain.
- **Content:** one item (reinforced gear: 2 iron gear wheels and 1 steel plate, 2 seconds), unlocked by a technology after steel processing.
- **Integration:** the base engine unit recipe uses 1 reinforced gear instead of its plain gear.
- **Script:** count reinforced gears each player crafts by hand and print a message at every milestone; the milestone size is a map setting.
- **Out of scope:** new machines, new graphics beyond an icon, changes to other mods’ recipes.
- **Compatibility:** if another mod has already changed the engine recipe so it has no plain gear, change nothing.
- **Saves:** safe to add to an existing save; safe to remove (the item disappears; engine recipes return to normal).

This page answers most future questions from players, and it stops the mod growing without a decision.

## 10.2 The file layout

```text
reinforced-gears/
  info.json              identity, version, target game version, dependencies
  settings.lua           mod settings (settings stage)
  data.lua               new prototypes (data stage, first pass)
  data-updates.lua       changes to other prototypes (data stage, second pass)
  control.lua            runtime script (control stage)
  locale/en/locale.cfg   every player-visible string
  graphics/icons/reinforced-gear.png
  thumbnail.png          144x144 image for the mod portal
  changelog.txt          shown in the in-game mod browser
```

## 10.3 Identity: info.json

```json
{
  "name": "reinforced-gears",
  "version": "1.0.0",
  "title": "Reinforced Gears",
  "author": "YourName",
  "factorio_version": "2.1",
  "description": "Adds reinforced gears, a mid-game part made from gears and steel, with a milestone tracker.",
  "dependencies": ["base >= 2.1.0"]
}
```

`name` is the permanent ID and must never change. `version` follows semantic versioning. `factorio_version` declares the major game version the mod targets; the game will not load a mod built for a different one.

## 10.4 A player setting: settings.lua

```lua
data:extend({
  {
    type = "int-setting",
    name = "reinforced-gears-milestone",
    setting_type = "runtime-global",
    default_value = 100,
    minimum_value = 10,
    maximum_value = 10000,
    order = "a"
  }
})
```

`runtime-global` means one value per save, changeable while playing, and the same for every player in multiplayer. Every setting name is prefixed with the mod name, because settings share one global namespace.

## 10.5 Content: data.lua

```lua
local MOD = "__reinforced-gears__"

data:extend({
  {
    type = "item",
    name = "reinforced-gear",
    icon = MOD .. "/graphics/icons/reinforced-gear.png",
    icon_size = 64,
    subgroup = "intermediate-product",
    order = "c[iron-gear-wheel]-b[reinforced-gear]",
    stack_size = 100
  },
  {
    type = "recipe",
    name = "reinforced-gear",
    enabled = false,
    energy_required = 2,
    ingredients = {
      { type = "item", name = "iron-gear-wheel", amount = 2 },
      { type = "item", name = "steel-plate", amount = 1 }
    },
    results = { { type = "item", name = "reinforced-gear", amount = 1 } }
  },
  {
    type = "technology",
    name = "reinforced-gears",
    icon = MOD .. "/graphics/icons/reinforced-gear.png",
    icon_size = 64,
    prerequisites = { "steel-processing" },
    effects = { { type = "unlock-recipe", recipe = "reinforced-gear" } },
    unit = {
      count = 50,
      ingredients = { { "automation-science-pack", 1 }, { "logistic-science-pack", 1 } },
      time = 15
    }
  }
})
```

Three details are worth noticing. `__reinforced-gears__` is how a Factorio path refers to a mod’s own folder. The recipe starts disabled because the technology enables it. And `order` sorts the item next to the iron gear wheel in menus, so it feels like part of the base game.

## 10.6 Integration: data-updates.lua

```lua
-- Runs after every mod's data.lua, so other mods' recipes exist by now.
-- Make the base game's engine unit use one reinforced gear instead of its
-- plain gears, if (and only if) the recipe looks the way we expect.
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

This is a patch, not an override (Chapter 6). It edits one ingredient in place and leaves the rest of the recipe, including any other mod’s changes, untouched. If the recipe is missing or has no plain gear, it does nothing, which is exactly the compatibility promise in the design.

## 10.7 Behaviour: control.lua

```lua
-- Runtime script: count reinforced gears each player crafts by hand and
-- announce a milestone every N gears (N comes from the mod setting).

local function init_storage()
  storage.crafted = storage.crafted or {}
end

script.on_init(init_storage)                 -- new save, or mod added to a save
script.on_configuration_changed(init_storage) -- mod or game version changed

script.on_event(defines.events.on_player_crafted_item, function(event)
  if event.item_stack.name ~= "reinforced-gear" then return end
  local index = event.player_index
  local before = storage.crafted[index] or 0
  local after = before + event.item_stack.count
  storage.crafted[index] = after

  local step = settings.global["reinforced-gears-milestone"].value
  if math.floor(after / step) > math.floor(before / step) then
    local player = game.get_player(index)
    player.print({ "reinforced-gears.milestone", math.floor(after / step) * step })
  end
end)
```

`on_init` runs when the mod first meets a save, including an old save the player adds it to. `on_configuration_changed` runs when mods or the game update, and calling the same initialiser there means a save made with an older version gets any new storage fields. The milestone check compares before and after with integer division, so crafting 40, then 50, then 30 gears announces 100 exactly once, even though no single craft landed on 100. The message is a localised string reference, not English text, so translators can change it.

## 10.8 Words: locale/en/locale.cfg

```ini
[item-name]
reinforced-gear=Reinforced gear

[item-description]
reinforced-gear=A steel-banded gear for engines and heavy machinery.

[technology-name]
reinforced-gears=Reinforced gears

[mod-setting-name]
reinforced-gears-milestone=Milestone size

[reinforced-gears]
milestone=You have crafted __1__ reinforced gears.
```

`__1__` is replaced by the first parameter passed with the string. A translator adds `locale/de/locale.cfg` with the same keys, and the mod speaks German with no code change.

## 10.9 Test the logic outside the game

Starting Factorio to test a typo is slow. A small harness that imitates the API calls the mod uses lets you run the mod’s Lua in seconds. This harness provides `data`, `data:extend`, a simplified copy of the base engine recipe, and the runtime objects the control script touches:

```lua
-- A stand-in for the parts of Factorio's API the example mod touches.
-- It lets you run the mod's logic in a plain Lua interpreter. It is NOT Factorio:
-- the real game checks every prototype field, which this harness does not.
local harness = {}

-- Data stage --------------------------------------------------------------
data = { raw = { item = {}, recipe = {}, technology = {}, ["int-setting"] = {} } }
function data:extend(list)
  for _, proto in ipairs(list) do
    assert(proto.type and proto.name, "prototype needs type and name")
    self.raw[proto.type] = self.raw[proto.type] or {}
    self.raw[proto.type][proto.name] = proto
  end
end
-- A simplified copy of the base game's engine recipe, for data-updates.lua to find.
data.raw.recipe["engine-unit"] = {
  type = "recipe", name = "engine-unit", energy_required = 10,
  ingredients = {
    { type = "item", name = "steel-plate", amount = 1 },
    { type = "item", name = "iron-gear-wheel", amount = 1 },
    { type = "item", name = "pipe", amount = 2 },
  },
  results = { { type = "item", name = "engine-unit", amount = 1 } },
}

-- Runtime stage -----------------------------------------------------------
harness.handlers, harness.messages = {}, {}
storage = {}
defines = { events = { on_player_crafted_item = 1 } }
script = {
  on_init = function(f) harness.on_init = f end,
  on_configuration_changed = function(f) harness.on_config = f end,
  on_event = function(id, f) harness.handlers[id] = f end,
}
game = {
  get_player = function(i)
    return { index = i, print = function(msg)
      table.insert(harness.messages, { player = i, key = msg[1], arg = msg[2] })
    end }
  end,
}
function harness.craft(player_index, count)
  harness.handlers[defines.events.on_player_crafted_item]({
    player_index = player_index,
    item_stack = { name = "reinforced-gear", count = count },
  })
end
return harness
```

A Python driver runs the mod’s stages in the game’s order against the harness, then checks the results:

```python
"""Run the Reinforced Gears mod against harness.lua and check the results.
Needs: pip install lupa.  Uses Lua 5.4 (Factorio embeds a modified Lua 5.2;
nothing in this mod depends on the difference)."""
from pathlib import Path
from lupa import lua54

MOD = Path(__file__).parent / "reinforced-gears"
lua = lua54.LuaRuntime(unpack_returned_tuples=True)
run = lambda name: lua.execute((MOD / name).read_text())

h = lua.execute((Path(__file__).parent / "harness.lua").read_text())
for stage in ("settings.lua", "data.lua", "data-updates.lua"):
    run(stage)

raw = lua.globals().data.raw
setting = raw["int-setting"]["reinforced-gears-milestone"]
assert raw.item["reinforced-gear"].stack_size == 100
assert raw.recipe["reinforced-gear"].enabled is False
engine = [(i.name, i.amount) for i in raw.recipe["engine-unit"].ingredients.values()]
print("engine-unit ingredients:", engine)
assert ("reinforced-gear", 1) in engine

# runtime: settings.global is built from the setting's default value
lua.execute(f'settings = {{ global = {{ ["reinforced-gears-milestone"] = '
            f'{{ value = {setting.default_value} }} }} }}')
run("control.lua")
h.on_init()
for count in (40, 50, 30, 85):      # player 1 crafts 205 gears in four batches
    h.craft(1, count)
h.craft(2, 99)                       # player 2 stays below the first milestone
print("crafted:", dict(lua.globals().storage.crafted))
for m in h.messages.values():
    print("message to player", m.player, "->", m.key, m.arg)
assert [m.arg for m in h.messages.values()] == [100, 200]
print("all checks passed")
```

```text
$ python3 run_harness.py
engine-unit ingredients: [('steel-plate', 1), ('reinforced-gear', 1), ('pipe', 2)]
crafted: {1: 205, 2: 99}
message to player 1 -> reinforced-gears.milestone 100
message to player 1 -> reinforced-gears.milestone 200
all checks passed
```

The harness proves the logic: the engine recipe is patched, each player’s count is separate, and milestones fire exactly once each. It cannot prove that Factorio accepts every prototype field, that the icon loads, or that the technology appears in the tree. Only the game can.

## 10.10 Test in the game

The in-game tests could not be run for this book, because the game is not available in the environment where the examples were checked. This is the test plan to follow on your own machine, and it is the plan any professional mod release should pass:

1. Link the mod folder into Factorio’s `mods` folder (Chapter 3) and start the game. Fix any error the game reports while loading; it names the file and line.
2. Start a new freeplay game. Use the editor or cheat research to unlock steel processing, then confirm the Reinforced gears technology appears with the right icon, cost and prerequisite.
3. Research it, hand-craft 100 reinforced gears in batches, and confirm one milestone message.
4. Change the milestone size in map settings and confirm the new value takes effect.
5. Open the engine unit recipe and confirm it uses one reinforced gear.
6. Load a save made before the mod was installed. It must load without error, and the counter must start at zero.
7. Remove the mod and load the save again. Factorio should report the removed item and recipe and continue.
8. Host a local multiplayer game with a second client and craft on both. Each player gets their own messages, and no desync occurs.

## 10.11 Package and publish

The packaging script from Chapter 12 checks `info.json`, leaves out work files such as a stray `.psd`, names the zip as Factorio requires (`name_version.zip`, with a top folder of the same name), and refuses to overwrite a version that was already built:

```text
$ python3 pack_mod.py reinforced-gears dist
wrote reinforced-gears_1.0.0.zip: 9 files, 3349 bytes
sha256 298b258487b5a9625b6c24f03accba29548b7e30b0a4ef724777eb8e53cd5352
$ python3 pack_mod.py reinforced-gears dist
reinforced-gears_1.0.0.zip already exists: bump the version first
```

To publish, sign in to the Factorio Mod Portal with your Factorio account, create a new mod, and upload the zip; the portal reads the name, title and version from `info.json`. Add a description written from your design page, screenshots, tags and a source link. Later versions are uploaded the same way, and the in-game mod browser offers them to players automatically.

## Exercises

1. Add a second setting, `reinforced-gears-announce`, a boolean that turns milestone messages off. Update `control.lua` and the harness test so both values are checked.
2. Extend the harness with a recipe from an imaginary mod that has already replaced the engine’s gear. Show that `data-updates.lua` leaves it alone.
3. Add a German locale file for every string in Section 10.8.
4. Version 1.1.0 changes `storage.crafted` from a number per player to a table `{ total = n, last_tick = t }`. Write the code in `on_configuration_changed` that converts old saves.
