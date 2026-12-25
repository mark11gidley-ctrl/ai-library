# Chapter 4: How Code Gets into a Game


A code mod is code that runs inside a program written by someone else. Something has to load it, at the right moment, with access to the game’s functions. This chapter explains how that happens for each kind of game, so that when a loader misbehaves you know which layer to look at. It explains mechanisms; it does not teach you to write injectors, because for every game where code mods are acceptable, a community loader already exists and you should use it.

## 4.1 Three routes in

| Route | How it works | Examples | Your responsibilities |
| --- | --- | --- | --- |
| Official scripting | The game embeds a scripting language and loads mod scripts through a documented API, usually sandboxed | Factorio (Lua), Garry’s Mod (Lua), Roblox (Luau), Minecraft Bedrock add-ons (JavaScript) | Stay inside the API; respect performance and determinism rules |
| Official or blessed code loaders | The game or a long-standing community project loads compiled code mods with full access | tModLoader for Terraria, Fabric and NeoForge for Minecraft Java, RimWorld’s built-in assembly loading | Compatibility with other mods; following the loader’s conventions |
| Community loaders for games without support | A loader starts before the game’s code and opens a door for mods | BepInEx and MelonLoader for Unity games, UE4SS for Unreal games, script extenders such as SKSE for Bethesda games | Single-player only unless the developer allows more; checking the game’s terms; accepting that updates break things |

The further down the table, the more power you have and the more responsibility comes with it. Always use the highest route the game offers.

## 4.2 The bootstrap problem

A loader must run before the game’s own code finishes starting, so it can load mods before the game uses the things mods want to change. Community loaders solve this in a few well-known ways:

1. **A launcher** starts the game process with extra arguments or environment that make the runtime load the mod loader first. Java games can be started with extra class path entries or an agent; Minecraft loaders install a launcher profile that starts the game through the loader’s own entry point.
2. **A library the game loads anyway.** On Windows, a program looks for some system libraries in its own folder before the system folder. Unity Doorstop, the bootstrap that BepInEx and MelonLoader use, ships a small library named like one the game loads at start-up; it starts the loader and then forwards every call to the real system library.
3. **A replacement executable or a script extender launcher**, as Bethesda script extenders use, which starts the game and loads the extender before the game’s main code runs.

All three only change how the game starts on the player’s own machine, and the player chooses to install them. That is what makes them modding tools. The same techniques used to load code into a game that is protected by anti-cheat, or into another person’s process, are not modding (Chapter 1, 1.3).

## 4.3 Managed, IL2CPP, JVM and native games

What a loader can do once it runs depends on how the game was built.

| Game built as | What the code looks like at runtime | How mods change it | Typical tools |
| --- | --- | --- | --- |
| Unity with Mono | .NET assemblies containing IL (intermediate language), compiled just in time | Load extra assemblies; patch methods by generating new IL | BepInEx 5, MelonLoader, Harmony |
| Unity with IL2CPP | IL converted to C++ and compiled to native code, plus metadata | Generate stand-in .NET assemblies from the metadata, then patch native functions through them | BepInEx 6, MelonLoader, Il2CppInterop |
| Java (Minecraft) | JVM bytecode loaded class by class | Transform classes as they load | Fabric Loader with Mixin, NeoForge |
| Unreal Engine | Native C++ with a reflection system for engine objects and Blueprints | Call and hook functions the reflection system knows about; load extra content packages | UE4SS, the engine’s own pak mounting |
| Other native C++ engines | Native code with no reflection | Hook functions at known addresses, which change with every build | Game-specific script extenders with version-matched address tables |

Two consequences follow. Managed and JVM games are much easier to mod robustly, because methods have names and types that survive most updates. Native games without reflection depend on addresses that change with every patch, which is why script extenders must be updated for each game version and why they publish address libraries that map stable IDs to the current addresses.

## 4.4 A loader in miniature

Python can show the whole sequence in forty lines. The game is a package with a `combat` module and a `main` module that knows nothing about mods. The mod declares which game module it wants and a function to run when that module loads:

```python
"""mods/sharper_swords.py: a mod that adds +3 damage once the combat module exists."""
TARGET = "game.combat"


def on_module_loaded(module):
    original = module.damage

    def damage(attack, armour):
        return original(attack, armour) + 3
    module.damage = damage
    print("sharper_swords: patched", module.__name__ + ".damage")
```

The launcher runs first, loads the mods, installs an import hook, then starts the game normally:

```python
"""launcher.py: start the game with mods, the way a loader bootstraps.

1. Run before any game code (as Doorstop or a launcher does for real games).
2. Load mod code and learn which game modules each mod wants.
3. Install an import hook so each mod runs the moment its target module loads.
4. Hand control to the game's normal entry point.
"""
import importlib.abc
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
waiting = {}                                   # module name -> [mods]


class ModHookFinder(importlib.abc.MetaPathFinder):
    def find_spec(self, name, path, target=None):
        if name not in waiting:
            return None
        sys.meta_path.remove(self)             # find the real module normally
        try:
            spec = importlib.util.find_spec(name)
        finally:
            sys.meta_path.insert(0, self)
        loader = spec.loader
        original_exec = loader.exec_module

        def exec_module(module):
            original_exec(module)              # the game's own code runs first
            for mod in waiting.pop(name):
                mod.on_module_loaded(module)   # then each mod gets its chance
        loader.exec_module = exec_module
        return spec


for path in sorted((HERE / "mods").glob("*.py")):
    spec = importlib.util.spec_from_file_location(f"mods.{path.stem}", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    waiting.setdefault(mod.TARGET, []).append(mod)
    print(f"loader: {path.stem} waits for {mod.TARGET}")

sys.meta_path.insert(0, ModHookFinder())
import game.main                                # noqa: E402  the game starts here
game.main.run()
```

Started through the launcher, then directly:

```
Output
loader: sharper_swords waits for game.combat
sharper_swords: patched game.combat.damage
game: sword hits goblin for 11
---
game: sword hits goblin for 8
```

Every part has a real counterpart. Running before the game is Doorstop’s job. Loading mod code and reading what it wants is BepInEx reading plugin attributes, or Fabric reading `fabric.mod.json`. Waiting for a module to load before changing it is what Mixin does when the JVM loads a class, and what plugins do when they apply Harmony patches once the game’s assemblies are loaded. Starting the game through its normal entry point keeps the game unaware of mods.

## 4.5 Timing bugs

Many strange code-mod bugs are timing bugs.

- **Patching too late.** If the game has already copied a function reference or cached a value, patching the function afterwards changes nothing for that copy. In the Python example, a game module that ran `from game.combat import damage` before the mod loaded would keep the unpatched function. The fix is to patch earlier, or patch the code that uses the copy.
- **Patching too early.** Touching a game class before the game has initialised it can trigger its static set-up at the wrong time, with missing data. Loaders offer events such as “game data loaded” or “main menu ready” for this reason.
- **Order between mods.** Two mods that patch the same function at the same moment depend on load order. Declare order explicitly (Chapter 5, 5.2).

## 4.6 Fail safe on unknown versions

A code mod that assumes the wrong game version can corrupt saves or crash in confusing ways. Every serious code mod should check where it is before it acts:

1. Read the game’s version or build number at start-up.
2. Compare it with the versions you tested. For managed games, also check that each method you patch exists with the signature you expect.
3. If anything does not match, do not patch. Log one clear line, such as `MyMod 2.3 supports game 1.4.x; found 1.5.0. MyMod is disabled.`, and show it in the game if the loader allows.

A disabled mod with a clear message costs a player a minute. A mod that half-patches costs them a save.

## 4.7 Choosing the route for a game

| Situation | Choose |
| --- | --- |
| The game has official scripting that can do what you need | Official scripting, even if it is slower to write |
| The game has an established community loader | That loader and its usual frameworks, never a second loader |
| The game is Unity with no loader yet | BepInEx or MelonLoader, after checking the game’s terms and anti-cheat |
| The game is Unreal | Content packs first; UE4SS for logic, single-player only |
| The game uses anti-cheat or forbids code mods | Only the official tools, or no code mod at all |

## Exercises

1. Change the miniature loader so a mod can list several target modules (`TARGETS = [...]`) and receives each as it loads.
2. Add a module `game/shop.py` that does `from game.combat import damage` at import time and prints the damage. Import it from `game.main` before `combat` is used. Does the mod’s patch reach it? Explain using 4.5, then fix it without changing the game.
3. Add a version check to the loader: give the game a `VERSION` constant and each mod a `SUPPORTS` range, and skip mods that do not support the running version with a one-line message.
4. For a Unity game you own, find out whether it is built with Mono or IL2CPP by looking at its install folder. Which files told you?
