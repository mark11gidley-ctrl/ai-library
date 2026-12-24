# Chapter 7: Scripting Mods


Data changes what exists; scripts change what happens. This chapter explains the event-driven model almost every modding API shares, then shows real scripting in the languages modders meet most: Lua, C#, Java and Papyrus. It ends with the sandbox that keeps players safe, and the habits that keep scripts fast and compatible.

## 7.1 The event model

A game runs a loop many times a second: read input, update the world, draw a frame. Mods rarely get to run their own loop. Instead the game offers **events** (also called hooks or callbacks) at interesting moments, and your script registers a function to run when each one happens:

- lifecycle events: the mod is loaded, a save is created or loaded, the game version changed;
- world events: an entity is created or destroyed, a day starts, a chunk is generated;
- player events: a player joins, crafts an item, opens a menu, dies;
- time events: every tick, or every N ticks.

The pattern is the same everywhere: subscribe to the narrowest event that tells you what you need, do a small amount of work, and return. Per-tick handlers run tens of times a second for the whole session, so they are where mods most often waste performance.

## 7.2 Lua

Lua is the most common embedded language in games because it is small, fast, easy to sandbox and easy to embed in C and C++. You will find it in Factorio, Garry’s Mod, Don’t Starve, Noita, World of Warcraft’s interface add-ons and many more; Roblox uses Luau, a Lua derivative. *The Lua Handbook* in this library teaches the language itself.

**Factorio** runs mod scripts in a control stage that is separate from the data stage of Chapter 6. A script registers event handlers and keeps its persistent state in a table called `storage`, which the game saves and loads for you (it was called `global` before Factorio 2.0):

```lua
script.on_init(function()
  storage.crafted = {}
end)

script.on_event(defines.events.on_player_crafted_item, function(event)
  local name = event.item_stack.name
  storage.crafted[name] = (storage.crafted[name] or 0) + event.item_stack.count
end)
```

Factorio multiplayer is deterministic lockstep: every player’s computer runs the same simulation and only inputs travel over the network. So a control script must give the same result on every machine. Never use the wall clock or your own random numbers to change game state, and keep all state in `storage`. Chapter 10 builds and tests a complete Factorio mod.

**Garry’s Mod** uses its own Lua dialect, often called GLua, running on LuaJIT. Code runs in realms: server, client or shared, decided by where the file lives. Hooks connect code to game events (not run):

```lua
-- not run: garrysmod/addons/starter_kit/lua/autorun/server/starter_kit.lua
hook.Add("PlayerSpawn", "StarterKit_GiveCrowbar", function(ply)
  ply:Give("weapon_crowbar")
end)
```

The second argument is a unique name for your hook. Unique names let other code remove or replace it, and stop two mods from overwriting each other’s hooks.

## 7.3 Sandboxing: how games keep players safe

A mod script runs on the player’s computer. A game that allowed scripts to open files, run programs or reach the network would let any mod act as malware. Well-designed games run mod scripts in a **sandbox**: an environment that exposes only an approved game API. Knowing how a sandbox works helps you understand why some functions are missing in a game’s Lua, and helps game developers build one.

This host program runs four mods with Lua 5.4 through Python’s lupa library. One is well behaved; one tries to read a file; one loops forever; one tries to load precompiled bytecode, which can bypass Lua’s safety checks:

```python
"""How a game can run untrusted Lua mod scripts safely-ish (pip install lupa).

The host gives each mod its own environment table holding only a small,
approved API, rejects precompiled bytecode, and stops scripts that run too long.
"""
from lupa import lua54

lua = lua54.LuaRuntime(unpack_returned_tuples=True, register_eval=False)

lua.execute(r'''
SANDBOX = {}
local SAFE = { "assert", "error", "ipairs", "next", "pairs", "pcall", "select",
               "tonumber", "tostring", "type", "unpack" }
local SAFE_LIBS = { math = math, string = string, table = table }

function SANDBOX.run(mod_id, source, api, max_steps)
  local env = {}
  for _, name in ipairs(SAFE) do env[name] = _G[name] end
  for lib, t in pairs(SAFE_LIBS) do       -- copies, so mods cannot alter the real libs
    local copy = {}
    for k, v in pairs(t) do copy[k] = v end
    env[lib] = copy
  end
  env.string.dump = nil                   -- no bytecode out
  env.game = api                          -- the only door into the game
  env.print = function(...) api.log(mod_id, table.concat({...}, " ")) end

  local chunk, err = load(source, "=" .. mod_id, "t", env)   -- "t": text only
  if not chunk then return false, err end
  local steps = 0
  debug.sethook(function()
    steps = steps + 1000
    if steps > max_steps then error("script ran too long", 2) end
  end, "", 1000)
  local ok, result = pcall(chunk)
  debug.sethook()
  return ok, result
end
''')

log = []
api = lua.table_from({
    "log": lambda mod, msg: log.append(f"[{mod}] {msg}"),
    "add_item": lambda name, value: log.append(f"registered item {name} = {value}"),
})

mods = {
    "good_mod": 'game.add_item("lantern", 15); print("hello from good_mod")',
    "nosy_mod": 'local f = io.open("/etc/passwd")',
    "loop_mod": 'while true do end',
    "bytecode_mod": '\x1bLua',
}
for mod_id, src in mods.items():
    ok, result = lua.globals().SANDBOX.run(mod_id, src, api, 1_000_000)
    print(f"{mod_id:<13} ok={ok!s:<5} {'' if ok else result}")
print("\n".join(log))
```

```text
$ python3 sandbox.py
good_mod      ok=True  
nosy_mod      ok=False nosy_mod:1: attempt to index a nil value (global 'io')
loop_mod      ok=False loop_mod:1: script ran too long
bytecode_mod  ok=False attempt to load a binary chunk (mode is 't')
registered item lantern = 15
[good_mod] hello from good_mod
```

Three techniques do the work. Each mod gets its own environment table, so the `io` and `os` libraries simply do not exist for it. Loading in text-only mode (`"t"`) refuses bytecode. And a count hook stops runaway scripts so one bad mod cannot freeze the game. Real games add more: memory limits, per-mod error isolation, and API functions that check their arguments. *Advanced Lua* in this library builds a fuller sandboxed mod loader.

Not every game sandboxes. Many C# and Java mods (tModLoader, SMAPI, Minecraft loaders, BepInEx) run with the same rights as the game itself. That is one more reason to install mods only from trusted sources, and to ship only what your mod needs.

## 7.4 C#

C# is the language of Unity games and of several major modding frameworks. *Unity and C#* in this library covers the language.

**tModLoader** (Terraria) mods are C# projects compiled by tModLoader itself. Each item is a class; its sprite is a PNG with the same name beside the source file (not run):

```csharp
// not run: tModLoader 1.4.4, file Content/Items/RubySword.cs (sprite: RubySword.png)
using Terraria;
using Terraria.ID;
using Terraria.ModLoader;

namespace RubyMod.Content.Items
{
    public class RubySword : ModItem
    {
        public override void SetDefaults()
        {
            Item.damage = 40;
            Item.DamageType = DamageClass.Melee;
            Item.width = 40;
            Item.height = 40;
            Item.useTime = 20;
            Item.useAnimation = 20;
            Item.useStyle = ItemUseStyleID.Swing;
            Item.knockBack = 6f;
            Item.value = Item.buyPrice(silver: 50);
            Item.rare = ItemRarityID.Green;
            Item.UseSound = SoundID.Item1;
            Item.autoReuse = true;
        }

        public override void AddRecipes()
        {
            CreateRecipe()
                .AddIngredient(ItemID.Ruby, 8)
                .AddIngredient(ItemID.GoldBar, 10)
                .AddTile(TileID.Anvils)
                .Register();
        }
    }
}
```

The item’s display name and tooltip live in tModLoader’s localisation files (`.hjson`), not in code, so translators can work without touching C#.

**SMAPI** (Stardew Valley) code mods are .NET 6 class libraries with a `ModEntry` class. Events are C# events on the helper object (not run):

```csharp
// not run: SMAPI 4 code mod for Stardew Valley 1.6
using StardewModdingAPI;
using StardewModdingAPI.Events;
using StardewValley;

namespace MorningReport
{
    internal sealed class ModEntry : Mod
    {
        public override void Entry(IModHelper helper)
        {
            helper.Events.GameLoop.DayStarted += this.OnDayStarted;
        }

        private void OnDayStarted(object? sender, DayStartedEventArgs e)
        {
            this.Monitor.Log($"Day {Game1.dayOfMonth} of {Game1.currentSeason} started.", LogLevel.Info);
        }
    }
}
```

Its `manifest.json` uses `EntryDll` instead of the `ContentPackFor` field you saw in Chapter 6. SMAPI’s modding pages on the Stardew Valley wiki include a project template and the build package that copies your mod into the game folder.

**RimWorld** C# mods are .NET Framework class libraries placed in a mod’s `Assemblies` folder. They usually work alongside XML Defs: Defs declare content, and C# adds behaviour through custom classes the Defs name, plus Harmony patches (Chapter 8) where the game offers no hook.

## 7.5 Java

Minecraft Java Edition mods are Java, loaded by Fabric or NeoForge. From version 26.1 (2026), Minecraft ships unobfuscated with Mojang’s own names for classes and methods, needs Java 25, and Fabric’s Loom build plugin no longer remaps the game, which removed a whole layer of tooling from modding. Registering an item with Fabric for 26.1 looks like this (not run):

```java
// not run: Fabric for Minecraft 26.1 (Mojang names, Java 25)
package com.example.rubymod;

import java.util.function.Function;
import net.fabricmc.api.ModInitializer;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.item.Item;

public class RubyMod implements ModInitializer {
    public static final String MOD_ID = "rubymod";

    public static final Item RUBY = register("ruby", Item::new, new Item.Properties());

    static Item register(String name, Function<Item.Properties, Item> factory, Item.Properties props) {
        ResourceKey<Item> key = ResourceKey.create(Registries.ITEM, Identifier.fromNamespaceAndPath(MOD_ID, name));
        Item item = factory.apply(props.setId(key));
        return Registry.register(BuiltInRegistries.ITEM, key, item);
    }

    @Override
    public void onInitialize() {
        // Static fields above register on class load; this log line confirms it.
        System.out.println(MOD_ID + " registered " + BuiltInRegistries.ITEM.getKey(RUBY));
    }
}
```

The item still needs a model, a texture and a language entry in the mod’s `assets` folder, exactly like a resource pack (Chapter 5). Class names in this area have changed between versions (`Identifier` was called `ResourceLocation` in older mappings), so treat the Fabric documentation for your exact version as the source of truth.

## 7.6 Papyrus

Bethesda’s Creation Engine games (Skyrim, Fallout 4, Starfield) use Papyrus, an event-driven language compiled by the Creation Kit. Scripts attach to objects and react to events. A shrine that blesses the player when activated (not run):

```papyrus
; not run: Skyrim Special Edition, compiled in the Creation Kit
Scriptname BlessingShrineScript extends ObjectReference

Spell Property BlessingSpell Auto

Event OnActivate(ObjectReference akActionRef)
    if akActionRef == Game.GetPlayer()
        BlessingSpell.Cast(akActionRef, akActionRef)
        Debug.Notification("You feel blessed.")
    endif
EndEvent
```

The `Property` is filled in the Creation Kit, not in code: you pick which spell the shrine casts in the editor. That split between code and editor-configured data is typical of Bethesda modding. Papyrus scripts are stored in saves while they run, which is one reason removing script-heavy mods mid-playthrough is risky.

## 7.7 Habits of good mod scripts

1. **Prefer events to polling.** React to “item crafted” rather than checking every inventory every tick.
2. **Budget per-tick work.** If you must scan, spread the work: check a few entities each tick rather than all of them at once.
3. **Cache lookups** such as prototype tables and settings, and refresh the cache when the game tells you settings changed.
4. **Be defensive.** Entities can be destroyed between events. Check that a reference is still valid before using it.
5. **Namespace everything:** global names, hook names, save data keys, network message names.
6. **Keep state where the game saves it** (`storage` in Factorio, the save data APIs in SMAPI and tModLoader), never in files you write yourself.
7. **Log with a prefix** that names your mod, and at the right level, so users can send you useful logs.
8. **Respect determinism and authority in multiplayer:** change game state only where the game says it is safe, usually on the server.

## Exercises

1. Change `sandbox.py` so the sandbox also blocks `string.rep`, which a malicious script could use to allocate huge strings. Prove it with a test mod.
2. Add a fifth test mod to `sandbox.py` that calls `game.add_item` with the wrong argument types. Make the API function reject it with a clear error instead of registering a broken item.
3. Rewrite the Garry’s Mod hook so it gives the crowbar only on a player’s first spawn of the session. (Hint: keep a table keyed by the player’s SteamID.)
4. For the Factorio script in Section 7.2, explain why `os.time()` would be a bad way to timestamp crafts in a multiplayer game.
