# Chapter 8: Mod Loaders, Frameworks and Patching


A mod loader is the program that turns a folder of mods into a running, modded game. This chapter opens up Tinkerton’s loader to show exactly what that involves, compares manifests and dependency rules across real games, surveys the big community frameworks, and teaches runtime patching with Harmony and Mixin, the techniques behind most code mods for games without official APIs.

## 8.1 Inside a loader

Tinkerton’s `load_game` function does what every loader does, in this order:

1. **Discover** mod folders in the mods directory.
2. **Read manifests** and reject broken ones with a clear reason.
3. **Check** game version, dependencies and incompatibilities, repeating until nothing changes, because rejecting one mod can break another that depends on it.
4. **Sort** a load order that puts dependencies first.
5. **Apply** each mod’s data, then its patches, recording who changed what.
6. **Report** skipped mods, failed patches and conflicts.

The heart of step 4 is a topological sort: an ordering in which every mod comes after everything it depends on or asked to load after. Ties are broken alphabetically, so every player with the same mods gets the same order:

```python
def load_order(mods):
    """Topological sort: dependencies and load_after come first.
    Ties are broken alphabetically so the order is the same on every PC."""
    after = {mid: set() for mid in mods}
    for mid, m in mods.items():
        for dep in list(m["dependencies"]) + m["load_after"]:
            if dep in mods:  # load_after on an absent mod is simply ignored
                after[mid].add(dep)
    order, ready = [], sorted(mid for mid, deps in after.items() if not deps)
    while ready:
        mid = ready.pop(0)
        order.append(mid)
        for other, deps in after.items():
            if mid in deps:
                deps.discard(mid)
                if not deps and other not in order and other not in ready:
                    ready.append(other)
                    ready.sort()
    if len(order) != len(mods):
        stuck = sorted(set(mods) - set(order))
        raise ModError(f"load order cycle between: {', '.join(stuck)}")
    return order
```

If two mods each insist on loading after the other, no order exists. The loader names the cycle instead of guessing, because a guessed order would behave differently on different machines. The full loader is in Appendix D.

## 8.2 Manifests compared

Every loader reads a manifest that identifies the mod. The details differ, but the questions are the same.

| Game or loader | Manifest file | ID field | Dependencies expressed as |
| --- | --- | --- | --- |
| Tinkerton | `mod.json` | `id` | `dependencies` with version ranges, `load_after`, `incompatible` |
| Factorio | `info.json` | `name` | strings such as `"base >= 2.1"`, with prefixes `?` optional, `!` incompatible, `~` no load order effect |
| Stardew Valley (SMAPI) | `manifest.json` | `UniqueID` | `Dependencies` list with `MinimumVersion` and `IsRequired` |
| RimWorld | `About/About.xml` | `packageId` | `modDependencies`, `loadBefore`, `loadAfter`, `incompatibleWith` |
| Minecraft Fabric | `fabric.mod.json` | `id` | `depends`, `recommends`, `breaks` with version ranges |
| Minecraft NeoForge | `META-INF/neoforge.mods.toml` | `modId` | `[[dependencies.<modid>]]` entries with type and version range |
| tModLoader | `build.txt` | the mod’s folder name | `modReferences`, `weakReferences` |
| BepInEx plugin | attributes in code | `[BepInPlugin]` GUID | `[BepInDependency]` attributes |

A Fabric manifest for the Java example in Chapter 7:

```json
{
  "schemaVersion": 1,
  "id": "rubymod",
  "version": "1.0.0",
  "name": "Ruby Mod",
  "description": "Adds rubies.",
  "authors": ["YourName"],
  "license": "MIT",
  "environment": "*",
  "entrypoints": {
    "main": ["com.example.rubymod.RubyMod"]
  },
  "depends": {
    "fabricloader": ">=0.18.4",
    "minecraft": "~26.1",
    "java": ">=25",
    "fabric-api": "*"
  }
}
```

From Minecraft 26.1, mods that need Fabric API depend on the ID `fabric-api`; the older `fabric` ID no longer exists.

## 8.3 Versions and dependency ranges

Most mod ecosystems use **semantic versioning**: MAJOR.MINOR.PATCH. Raise PATCH for fixes, MINOR for new features that do not break anything, and MAJOR when you break compatibility (removed items, renamed IDs, changed APIs other mods use). Dependents can then ask for safe ranges. Tinkerton’s `satisfies` function supports the common notations:

| Rule | Meaning | 1.2.0 | 1.9.4 | 2.0.0 |
| --- | --- | --- | --- | --- |
| `>=1.2.0, <2.0.0` | at least 1.2, below 2 | yes | yes | no |
| `^1.2` | same major version, at least 1.2 | yes | yes | no |
| `~1.2.3` | same minor version, at least 1.2.3 | no | no | no |
| `*` | anything | yes | yes | yes |

Every cell was checked by running Tinkerton’s `satisfies` function, and Chapter 11’s unit tests cover the same rules. As a dependent, ask for the lowest version that has what you use and cap below the next major version. As a library author, take the promise seriously: a breaking change in a minor release breaks every mod that trusted you.

## 8.4 The big frameworks

Where a game has no official mod support, community frameworks fill the gap. They are often larger engineering projects than the mods built on them.

| Framework | Game or engine | What it provides | Language |
| --- | --- | --- | --- |
| SMAPI | Stardew Valley | Loader, events, content API, update checks, error isolation | C# |
| tModLoader | Terraria | A modded build of the game with a full API and in-game mod browser | C# |
| Fabric | Minecraft Java | Lightweight loader plus Fabric API; Mixin for patching | Java |
| NeoForge | Minecraft Java | Full-featured loader with a large API and event bus | Java |
| SKSE, F4SE, SFSE | Skyrim, Fallout 4, Starfield | Script extenders: native plugins that add Papyrus functions | C++ |
| BepInEx | Many Unity games (and others) | Plugin loader with configuration and logging; bundles HarmonyX | C# |
| MelonLoader | Many Unity games | Plugin loader supporting Mono and IL2CPP games | C# |
| UE4SS | Many Unreal Engine games | Lua scripting and C++ mods for Unreal games | Lua, C++ |

Two technical distinctions explain why some frameworks break more often than others. **Managed versus native:** Mono-based Unity games keep their code in .NET assemblies that tools can read and patch at a high level; IL2CPP games and C++ engines compile to native machine code, which needs heavier tools and breaks more easily. **Version-bound versus version-independent:** script extenders hook specific addresses in a specific executable, so every game patch breaks them until they update. Community address libraries reduce, but do not remove, that churn.

## 8.5 Runtime patching with Harmony

Harmony is a .NET library that changes methods at runtime without editing game files. It is used by RimWorld mods, BepInEx plugins (through HarmonyX, its fork), and many other .NET games. Harmony offers four patch types:

| Patch | Runs | Use it to |
| --- | --- | --- |
| Prefix | Before the original method | Inspect or change arguments; skip the original by returning false |
| Postfix | After the original method | Read or change the result; react to what happened |
| Transpiler | At patch time, on the method’s IL instructions | Change code inside the method; powerful and fragile |
| Finalizer | After the original, even if it threw | Handle or suppress exceptions |

A BepInEx plugin that doubles the experience the player gains, using a postfix on a hypothetical game method (not run; `PlayerStats.GainExperience` stands for whatever method your game really has):

```csharp
// not run: BepInEx 5 plugin with Harmony; PlayerStats is a stand-in for a real game class
using BepInEx;
using BepInEx.Configuration;
using HarmonyLib;

[BepInPlugin("com.yourname.doublexp", "Double XP", "1.0.0")]
public class DoubleXpPlugin : BaseUnityPlugin
{
    internal static ConfigEntry<float> Multiplier;

    private void Awake()
    {
        Multiplier = Config.Bind("General", "Multiplier", 2.0f, "Experience multiplier");
        new Harmony("com.yourname.doublexp").PatchAll();
        Logger.LogInfo($"Double XP loaded, multiplier {Multiplier.Value}");
    }
}

[HarmonyPatch(typeof(PlayerStats), nameof(PlayerStats.GainExperience))]
internal static class GainExperiencePatch
{
    // Prefix: change the argument before the game uses it.
    private static void Prefix(ref int amount)
    {
        amount = (int)(amount * DoubleXpPlugin.Multiplier.Value);
    }
}
```

Rules that keep Harmony mods compatible with each other:

1. **Prefer postfixes,** then prefixes that do not skip the original. A prefix that returns false stops every other mod’s prefixes and the original from running.
2. **Avoid transpilers** unless nothing else works, and fail safely if the instruction pattern you expect is not found.
3. **Use a unique Harmony ID** (reverse domain style, like `com.yourname.modname`) so patches can be identified and removed.
4. **Patch the narrowest method** that does the job, and patch as few methods as you can.
5. **Log what you patch** at startup, so users and other modders can trace conflicts.

## 8.6 Mixins in Minecraft

Minecraft Java loaders use Mixin, a bytecode transformation library, for the same job. A mixin class describes changes to a game class with annotations: inject code at the head or return of a method, redirect a call, or modify a value. An injection that runs after a living entity jumps (not run):

```java
// not run: Fabric mixin for Minecraft 26.1; list it in rubymod.mixins.json
package com.example.rubymod.mixin;

import net.minecraft.world.entity.LivingEntity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(LivingEntity.class)
public abstract class LivingEntityJumpMixin {
    @Inject(method = "jumpFromGround", at = @At("TAIL"))
    private void rubymod$afterJump(CallbackInfo ci) {
        // Runs after every jump by any living entity. Keep it cheap.
    }
}
```

The same compatibility rules apply as for Harmony: prefer injections over overwrites, prefix your handler names with your mod ID (`rubymod$`) to avoid clashes, and use loader events instead of mixins whenever the loader offers one.

## 8.7 If you make games: design for modders

If you build your own game (the *Unity and C#* and *Godot and GDScript* books cover that), these choices make it a good modding platform:

1. Keep content in documented data files, loaded the same way for base content and mods. Factorio’s base game is itself a mod called `base`.
2. Give everything stable, namespaced IDs, and never rename them.
3. Version your modding API, publish a changelog, and deprecate before you remove.
4. Provide a mods folder, a manifest format, load order rules and a conflict report.
5. Isolate errors: a broken mod should be disabled with a clear message, not crash the game.
6. Sandbox scripts if mods can be downloaded automatically.
7. Write logs that name the mod responsible for each error.
8. Ship your own tools: an editor, documentation, an example mod, and a way to publish.

Tinkerton does items 1, 4 and 5 in 250 lines, which shows how much modders gain from a little design.

## Exercises

1. Add optional dependencies to Tinkerton: a manifest field `optional` listing mods that should load first if present, but whose absence is not an error. Test it.
2. Give Tinkerton three mods `a`, `b`, `c` where `a` loads after `c` and `c` loads after `a`. Run it and read the error. Then explain why guessing an order would be worse.
3. Translate the Tinkerton manifest of `electric_tools` into a Factorio `info.json` dependencies list and a RimWorld `About.xml` fragment.
4. A Harmony prefix in your mod returns false to skip the original method. Another mod’s postfix on the same method stops working for some users. Explain why, and rewrite the plan using a postfix.

# Part IV: Field Guide
