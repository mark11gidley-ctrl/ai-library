# Chapter 7: Unity and Unreal Games Without Official Tools


Most commercial games are built on Unity or Unreal Engine, and most of them ship without modding support. Communities still mod many of them, for single-player play, through BepInEx, MelonLoader and UE4SS. This chapter covers how to work in these games professionally: what to check before you start, how plugins live inside the engine’s object model, how to add new content, and what breaks when the game updates. All listings here are **not run**, because they need a specific game.

## 7.1 Before you start

Games without official tools are where the rules from Chapter 1 matter most. Before writing anything, check:

1. **The terms.** Some publishers welcome mods, some tolerate them, some forbid them. Read the licence and any official statement.
2. **Anti-cheat.** If the game uses an anti-cheat system, even in single-player modes, do not load code into it. Some developers provide an offline mode without anti-cheat for exactly this purpose; use it only if they offer it.
3. **Multiplayer.** Keep mods out of online play unless the developer allows them there. A good mod detects an online session and disables itself.
4. **The existing community.** If a loader and framework are already established for the game, use them, and read their rules about which mods they host.

## 7.2 Living inside Unity

A Unity game is a tree of **GameObjects** in **scenes**, each carrying **components** (classes derived from `MonoBehaviour`) whose methods Unity calls every frame: `Awake`, `Start`, `Update`, `LateUpdate`, `OnDestroy`. A plugin fits into this model best by owning a component of its own, rather than doing everything from patches.

A BepInEx 5 plugin (Mono games) that keeps a per-frame component alive across scene loads and reacts when a scene finishes loading:

```csharp
// not run: BepInEx 5 plugin for a Mono Unity game
using BepInEx;
using BepInEx.Configuration;
using BepInEx.Logging;
using UnityEngine;
using UnityEngine.SceneManagement;

[BepInPlugin("com.example.photomode", "Photo Mode", "1.4.0")]
public class PhotoModePlugin : BaseUnityPlugin
{
    internal static ManualLogSource Log;
    internal static ConfigEntry<KeyboardShortcut> ToggleKey;

    private void Awake()
    {
        Log = Logger;
        ToggleKey = Config.Bind("Controls", "Toggle", new KeyboardShortcut(KeyCode.F8),
                                "Opens and closes photo mode");
        SceneManager.sceneLoaded += OnSceneLoaded;
        Log.LogInfo("Photo Mode loaded");
    }

    private void OnSceneLoaded(Scene scene, LoadSceneMode mode)
    {
        // Find game objects after the scene exists, not in Awake.
        var camera = Camera.main;
        Log.LogInfo($"Scene {scene.name}: main camera {(camera ? camera.name : "missing")}");
    }

    private void Update()
    {
        if (ToggleKey.Value.IsDown()) PhotoMode.Toggle();
    }

    private void OnDestroy() => SceneManager.sceneLoaded -= OnSceneLoaded;
}
```

Three habits keep Unity plugins healthy:

- **Find objects when they exist.** Scene objects do not exist during `Awake`. Use scene events, or look them up lazily and cache the result, checking it is still alive (Unity destroyed objects compare equal to null).
- **Do little per frame.** `Update` runs 60 or more times a second. Searching the scene with `FindObjectsOfType` every frame is a classic cause of modded stutter (Chapter 12).
- **Unsubscribe what you subscribe.** Every event handler you add should be removed when your object is destroyed, or old objects keep running after a scene change.

## 7.3 IL2CPP games

In an IL2CPP build there are no game assemblies to load. BepInEx 6 and MelonLoader generate stand-in assemblies from the game’s metadata (through Il2CppInterop), so you can compile against the game’s types, and they bridge calls between your managed code and the native game. Differences you will notice:

| Topic | Mono game | IL2CPP game |
| --- | --- | --- |
| Plugin base class (BepInEx) | `BaseUnityPlugin`, itself a `MonoBehaviour` | `BasePlugin`, not a `MonoBehaviour`; add components through `AddComponent<T>()` |
| Your own `MonoBehaviour` types | Work directly | Must be registered with the native runtime (BepInEx’s `AddComponent` and Il2CppInterop’s `ClassInjector` do this) |
| Game collections and strings | Normal .NET types | Il2Cpp wrapper types; convert when you pass them across |
| Methods available | Everything in the assemblies | Only what the build kept; unused code may have been stripped |
| Patching | Harmony on IL | HarmonyX through native detours; inlined methods cannot be reached |

```csharp
// not run: BepInEx 6 plugin for an IL2CPP Unity game
using BepInEx;
using BepInEx.Unity.IL2CPP;
using UnityEngine;

[BepInPlugin("com.example.photomode", "Photo Mode", "1.4.0")]
public class PhotoModePlugin : BasePlugin
{
    public override void Load()
    {
        Log.LogInfo("Photo Mode loaded");
        AddComponent<PhotoModeBehaviour>();      // registers the type with IL2CPP, then adds it
    }
}

public class PhotoModeBehaviour : MonoBehaviour
{
    private void Update()
    {
        if (Input.GetKeyDown(KeyCode.F8)) PhotoMode.Toggle();
    }
}
```

## 7.4 New content in Unity: asset bundles

To add new models, textures, sounds or prefabs, build them into a Unity **asset bundle** with the same major Unity version the game uses (the version is usually readable from the game’s data files or its log), then load the bundle from your plugin:

```csharp
// not run: load a prefab from an asset bundle shipped beside the plugin
string path = Path.Combine(Path.GetDirectoryName(Info.Location), "lanterns.bundle");
AssetBundle bundle = AssetBundle.LoadFromFile(path);
if (bundle == null) { Log.LogError("lanterns.bundle failed to load"); return; }
GameObject lanternPrefab = bundle.LoadAsset<GameObject>("Lantern");
```

Materials in your bundle must use shaders the game includes, or they render pink. Many modding communities publish a small Unity project for their game with the right version and shader stand-ins already set up; start from it if one exists. Ship only assets you made or have permission to use.

## 7.5 Unreal Engine: content mods and logic mods

Unreal mods come in two layers.

**Content mods** replace or add assets by mounting extra packages. Unreal loads packaged content from `.pak` files, and in Unreal Engine 5 games usually from IoStore containers (a `.pak`, `.utoc` and `.ucas` file together). Mounted packages with higher priority win when they contain the same asset path, and many games give priority to files whose names end in `_P` placed in a `~mods` folder under `Content/Paks`. Your assets must be cooked with the same engine version as the game, and paths must match the game’s own asset paths exactly to replace them. Community tools exist to inspect and package these files; use them to study the paths you need, and package only your own assets.

**Logic mods** change behaviour. UE4SS injects a Lua runtime and an API built on Unreal’s reflection system, which knows every class, property and function that the engine and Blueprints expose. A UE4SS mod lives in `Mods/<ModName>/Scripts/main.lua` and is switched on in the `mods.txt` list (or with an `enabled.txt` file in its folder):

```lua
-- not run: UE4SS Lua mod; Mods/LongerDays/Scripts/main.lua
local config = { dayLengthMultiplier = 2.0 }

-- Run after the game calls a Blueprint or native function the reflection system knows.
RegisterHook("/Script/Engine.PlayerController:ClientRestart", function(context)
    local controller = context:get()
    print(string.format("[LongerDays] player restarted: %s\n", controller:GetFullName()))
end)

-- React whenever an object of a class is created.
NotifyOnNewObject("/Script/MyGame.DayNightCycle", function(cycle)
    ExecuteInGameThread(function()
        cycle.DayLengthSeconds = cycle.DayLengthSeconds * config.dayLengthMultiplier
    end)
end)

RegisterKeyBind(Key.F7, function()
    local cycle = FindFirstOf("DayNightCycle")
    if cycle:IsValid() then
        print(string.format("[LongerDays] day length is %.0f s\n", cycle.DayLengthSeconds))
    end
end)
```

The class names and properties (`DayNightCycle`, `DayLengthSeconds`) are placeholders: UE4SS can dump the game’s reflection data (its “object dump” and generated header features) so you find the real names. Always check `IsValid()` before using an object you looked up, because Unreal objects can be destroyed at any time, and change game objects on the game thread.

UE4SS also loads Blueprint-based mods (its “logic mods” folder), which lets artists and designers build mod behaviour in the Unreal editor against a project that mirrors the game’s classes.

## 7.6 When the game updates

Games without official tools change underneath you. Plan for it:

| What changed | Unity effect | Unreal effect | What to do |
| --- | --- | --- | --- |
| Game code updated | Harmony targets moved or renamed; IL2CPP stand-ins must be regenerated | Hooked functions renamed; properties moved | Version check at start-up (Chapter 4, 4.6); keep a list of every name you depend on |
| Engine version updated | Asset bundles may stop loading; loader may need an update | Paks must be re-cooked with the new engine | Wait for the loader update; rebuild content |
| Assets reorganised | Prefab or scene names differ | Asset paths differ, so replacements silently stop applying | Run your triage tool (Chapter 3) against a list of paths and names |

Keep the list of game names your mod depends on in a single file and check them all at start-up. When a check fails, disable that feature and say which name is missing. That one file turns “the mod broke” into “the game renamed `DayNightCycle` to `WorldClock`”.

## Exercises

1. Write a short checklist, in your own words, that you would run before starting a mod for an Unreal game you have never modded.
2. The Unity plugin in 7.2 looks up `Camera.main` once in `OnSceneLoaded`. Describe a situation where the cached camera becomes invalid during a scene, and change the design so photo mode always uses a live camera.
3. Write a UE4SS Lua function `safe_find(className)` that returns the first valid object of a class or nil, and logs a single warning the first time a class is not found.
4. A player reports that your Unreal content mod stopped working after a game patch, with no errors. List three causes from 7.5 and 7.6, in the order you would check them.

# Part III: Systems
