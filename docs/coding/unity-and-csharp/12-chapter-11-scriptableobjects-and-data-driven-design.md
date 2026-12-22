# Chapter 11: ScriptableObjects and data-driven design


So far, tuning values such as drone speed live on components in scenes and prefabs. That works until a designer wants three difficulty levels, ten drone types and a balance pass across all of them. This chapter moves game data into **ScriptableObject** assets, explains what Unity can and cannot serialize, and shows patterns for keeping data valid.

## 11.1 What a ScriptableObject is

A `ScriptableObject` is a class whose instances are **assets**, saved in the project like materials or prefabs, rather than components on GameObjects. You define the class in code, create as many asset instances as you like in the Project window, and edit them in the Inspector. Any number of scripts can reference the same asset.

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using UnityEngine;

namespace EmberRun
{
    [CreateAssetMenu(fileName = "DroneConfig", menuName = "Ember Run/Drone Config")]
    public class DroneConfig : ScriptableObject
    {
        [field: SerializeField, Min(0f)] public float PatrolSpeed { get; private set; } = 3f;
        [field: SerializeField, Min(0f)] public float ChaseSpeed { get; private set; } = 5f;
        [field: SerializeField, Min(0f)] public float SightRange { get; private set; } = 6f;
        [field: SerializeField, Min(0f)] public float LoseRange { get; private set; } = 9f;
        [field: SerializeField, Min(0f)] public float KnockbackImpulse { get; private set; } = 9f;
        [field: SerializeField] public Color Tint { get; private set; } = Color.white;

        private void OnValidate()
        {
            if (LoseRange < SightRange)
            {
                Debug.LogWarning($"{name}: Lose Range should be at least Sight Range; fixing.", this);
                LoseRange = SightRange;
            }
        }
    }
}
```

`[CreateAssetMenu]` adds an entry to the **Create** menu, so designers can make new drone types with a right-click: *Drone Normal*, *Drone Fast*, *Drone Heavy*. Each drone prefab gets a `[SerializeField] private DroneConfig config;` field and reads its numbers from there.

`[field: SerializeField]` applies the attribute to the hidden field behind an auto-property, so the value is serialized and editable while code sees a read-only property. `OnValidate` runs in the editor whenever a value changes in the Inspector, which makes it the place to enforce rules such as the hysteresis gap from Chapter 3.

## 11.2 Why data assets help

- **One place for each fact.** Ten drone prefabs that share *Drone Fast* all change when you edit it. With values on components you would edit ten prefabs and miss one.
- **Designers own the numbers.** Balancing happens in assets, without touching code or scenes, and merges in version control are smaller.
- **Memory.** Instances referencing one asset share its data instead of each storing a copy.
- **Swappable configurations.** Difficulty levels become three assets, and choosing difficulty means choosing which asset the game uses.

The design principle underneath is the one the clean code book calls separating policy from mechanism: code says *how* a drone chases; data says *how fast* and *from how far*.

## 11.3 A trap: play mode edits to assets stick

Changes made to a component during Play mode are undone when you stop (Chapter 4). **Changes made to a ScriptableObject asset during Play mode are not undone**, because the asset is not part of the scene. In the editor, if your code writes `config.ChaseSpeed = 20f` during play, the asset on disk now says 20.

In a build, assets are read-only snapshots: runtime changes last only until the game quits. So the same code behaves differently in the editor and in a build, which is the worst kind of bug. Two rules avoid it:

1. Treat config assets as **read-only at run time**. The private setters above enforce this.
2. When you need mutable per-run state based on an asset, copy it first: `DroneConfig runtimeCopy = Instantiate(config);` creates an in-memory clone you can change freely.

## 11.4 What Unity serializes

Serialization is how Unity saves your fields into scenes, prefabs and assets, and how the Inspector knows what to show. Its rules are narrower than C#'s:

| Serialized | Not serialized |
| --- | --- |
| Public fields, and private fields with `[SerializeField]` | Properties (unless `[field: SerializeField]` on an auto-property) |
| Primitive types, enums, strings | `static`, `const` and `readonly` fields |
| Unity types: `Vector3`, `Color`, `AnimationCurve`, `LayerMask`... | Dictionaries |
| References to `UnityEngine.Object`s: assets, components, GameObjects | Multidimensional and jagged arrays |
| Arrays and `List<T>` of serializable types | Nested lists (`List<List<int>>`) |
| Your own classes and structs marked `[System.Serializable]` | Interfaces and abstract types, unless the field uses `[SerializeReference]` |

Your own `[Serializable]` classes are stored **by value** inside the object that holds them. Two components cannot share one instance of a plain serializable class; if they need to share, make it a ScriptableObject asset, which is stored by reference. `[SerializeReference]` is the exception: it stores plain C# objects by reference and supports polymorphism (a `List<IAbility>` holding different ability classes), at the cost of a less friendly Inspector.

## 11.5 Lookups the Inspector can edit

The Inspector cannot show a `Dictionary`, but designers often need lookup tables, and games need fast lookups. The standard pattern is to serialize a list of entries and build a dictionary from it at load time, validating as you go. Difficulty over time is a good example: Ember Run adds drones as the clock runs down.

```csharp
// Plain C# (C# 9). Compiled and run.
using System;
using System.Collections.Generic;

[Serializable]
public struct WaveStep
{
    public float AfterSeconds;   // elapsed time at which this step begins
    public int DroneCount;
    public WaveStep(float after, int count) { AfterSeconds = after; DroneCount = count; }
}

public class WaveTable
{
    private readonly List<WaveStep> steps;

    public WaveTable(List<WaveStep> steps) { this.steps = steps; }

    public List<string> Validate()
    {
        var problems = new List<string>();
        if (steps.Count == 0) { problems.Add("table is empty"); return problems; }
        if (steps[0].AfterSeconds != 0f) problems.Add("first step must start at 0 s");
        for (int i = 1; i < steps.Count; i++)
        {
            if (steps[i].AfterSeconds <= steps[i - 1].AfterSeconds)
                problems.Add($"step {i} starts at {steps[i].AfterSeconds} s, not after step {i - 1}");
            if (steps[i].DroneCount < steps[i - 1].DroneCount)
                problems.Add($"step {i} has fewer drones than step {i - 1}");
        }
        return problems;
    }

    // Step function: the last step whose start time has passed.
    public int DronesAt(float elapsed)
    {
        int count = steps[0].DroneCount;
        foreach (var s in steps)
        {
            if (elapsed < s.AfterSeconds) break;
            count = s.DroneCount;
        }
        return count;
    }
}

class Program
{
    static void Main()
    {
        var good = new WaveTable(new List<WaveStep> {
            new WaveStep(0, 2), new WaveStep(30, 3), new WaveStep(60, 5) });
        Console.WriteLine($"problems: {good.Validate().Count}");
        foreach (float t in new[] { 0f, 29.9f, 30f, 75f })
            Console.WriteLine($"t={t}: {good.DronesAt(t)} drones");

        var bad = new WaveTable(new List<WaveStep> {
            new WaveStep(5, 2), new WaveStep(40, 4), new WaveStep(40, 3) });
        foreach (string p in bad.Validate()) Console.WriteLine($"- {p}");
    }
}
// Expected output:
// problems: 0
// t=0: 2 drones
// t=29.9: 2 drones
// t=30: 3 drones
// t=75: 5 drones
// - first step must start at 0 s
// - step 2 starts at 40 s, not after step 1
// - step 2 has fewer drones than step 1
```

The ScriptableObject wraps it, reporting problems in the editor through `OnValidate`:

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using System.Collections.Generic;
using UnityEngine;

namespace EmberRun
{
    [CreateAssetMenu(fileName = "Difficulty", menuName = "Ember Run/Difficulty")]
    public class DifficultyConfig : ScriptableObject
    {
        [SerializeField] private float roundSeconds = 90f;
        [SerializeField] private int emberCount = 12;
        [SerializeField] private DroneConfig droneType;
        [SerializeField] private List<WaveStep> waves = new List<WaveStep> { new WaveStep(0, 2) };

        private WaveTable table;

        public float RoundSeconds => roundSeconds;
        public int EmberCount => emberCount;
        public DroneConfig DroneType => droneType;
        public WaveTable Waves => table ??= new WaveTable(waves);   // plain C# object: ??= is fine

        private void OnValidate()
        {
            table = null;   // rebuild after edits
            foreach (string problem in new WaveTable(waves).Validate())
                Debug.LogWarning($"{name}: {problem}", this);
        }
    }
}
```

Make three assets, *Easy*, *Normal* and *Hard*. The menu stores the player's choice and the game scene reads it (Chapter 6 listed ways to pass it between scenes; a field on a persistent settings object is simplest).

Because `WaveStep` is a `[Serializable]` struct with public fields, Unity shows the list in the Inspector as rows with *After Seconds* and *Drone Count* columns.

## 11.6 ScriptableObjects as shared variables and events

Some teams push the idea further, using ScriptableObject assets for runtime state and messaging. The pattern became widely known from Ryan Hipple's talk at Unite Austin 2017 ([Hipple, 2017](https://legacymicrosites.schellgames.com/blog/game-architecture-with-scriptable-objects)) and is shown in Unity's own e-book on ScriptableObjects ([Unity, 2025](https://unity.com/resources/create-modular-game-architecture-scriptableobjects-unity-6)):

- A **variable asset**, such as an `IntVariable` called *Score*, holds a value that the game writes and the HUD reads. Neither knows about the other; both know the asset.
- An **event channel asset**, such as a `GameEvent` called *Ember Collected*, has `Raise()` and a C# event. Systems that care subscribe to the asset instead of to each other.

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using System;
using UnityEngine;

namespace EmberRun
{
    [CreateAssetMenu(fileName = "GameEvent", menuName = "Ember Run/Game Event")]
    public class GameEvent : ScriptableObject
    {
        public event Action Raised;
        public void Raise() => Raised?.Invoke();
    }
}
```

The benefits are real: scenes can be tested in isolation, and designers can wire systems together by dragging assets. The costs are also real: the flow of control becomes invisible in code ("who raises this?" means searching assets), and runtime values live in assets, which brings back the Play mode trap from Section 11.3 unless you reset them on start. A sensible middle ground is to use ScriptableObjects freely for **configuration**, and to use event channels only for a few genuinely global events, such as *Game Over*, where many unrelated systems need to hear.

## 11.7 Loading data that is not referenced

Unity includes in a build only the assets that something in the included scenes references, directly or indirectly. That keeps builds small, but it means you cannot load an asset by name at run time unless you plan for it.

- **Serialized references** are the default and best option.
- The **Resources** folder: assets in any folder named `Resources` are always included and can be loaded with `Resources.Load<T>("path")`. Simple, but everything in them ships whether used or not, and they slow start-up in large projects. Use sparingly.
- **Addressables** is Unity's package for loading assets by address, asynchronously, from the build or from a server. It suits large games and downloadable content.
- **TextAsset**: a `.json`, `.csv` or `.txt` file in the project imports as a `TextAsset`, whose `text` property you can parse. Designers who prefer spreadsheets can export balance tables as CSV and keep them under version control.

## 11.8 Exercises

1. Move every tuning value from `DronePatrol` and `DroneController` into `DroneConfig`, then create *Drone Normal* and *Drone Fast* assets. Update the Drone Fast prefab variant to use the new asset instead of overrides.
2. Write the `OnValidate` check that warns when `DifficultyConfig.EmberCount` is larger than the arena can fit, using `SpawnPoints.Scatter` from Chapter 6.
3. Demonstrate the Play mode trap: write code that changes a `DroneConfig` value during play, stop, and inspect the asset. Then fix it with `Instantiate`.
4. Add a `Linear` option to `WaveTable` that interpolates drone counts between steps (rounding down). Write checks for times halfway between steps.
5. Design, on paper, an `IntVariable` asset for the score. How would you make sure it is zero at the start of every round in the editor and in builds?
