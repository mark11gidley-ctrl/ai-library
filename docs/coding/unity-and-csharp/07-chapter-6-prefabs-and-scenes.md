# Chapter 6: Prefabs and scenes


A **prefab** is a reusable GameObject template stored as an asset. A **scene** is a level, menu or other self-contained part of the game. Together they are how Unity projects are organised: you build things once as prefabs, place them in scenes, and load scenes as the player moves through the game.

## 6.1 Making a prefab

Drag a GameObject from the Hierarchy into the Project window. Unity saves it, with all its components, children and settings, as a `.prefab` asset, and the object in the scene turns blue in the Hierarchy to show it is now an **instance** of that prefab.

Every instance stays linked to its prefab asset. Change the asset and every instance in every scene changes with it. That is the point: one drone prefab, fifty drones, one place to fix a bug.

For Ember Run, make three prefabs now:

- **Ember:** a small emissive sphere with a Sphere Collider set to *Is Trigger*, and later a script.
- **Drone:** the patrolling sphere from Chapter 4, with its `DronePatrol` component.
- **Player:** a capsule with the scripts you will add in Chapters 7 and 8.

Keep prefabs in a `Prefabs` folder, organised by feature as the project grows (`Prefabs/Enemies`, `Prefabs/Pickups`).

## 6.2 Editing prefabs and overrides

Double-click a prefab asset, or click the arrow next to an instance in the Hierarchy, to open **Prefab Mode**, an isolated editor for the prefab itself. Changes there apply to the asset and so to every instance.

You can also change an instance directly in the scene. That creates an **override**: this instance differs from the asset. Overridden values appear in bold in the Inspector with a blue line in the margin. The **Overrides** dropdown at the top of the Inspector lists them and lets you **Apply** an override to the asset (so every instance gets it) or **Revert** it. Overrides are how you make one drone in a level slightly faster without making a new prefab.

Use overrides for per-instance tuning, and the asset for anything that should be true of every instance. A scene full of heavily overridden instances is a sign that you need a variant.

## 6.3 Nested prefabs and variants

**Nested prefabs** are prefabs inside prefabs. The Player prefab might contain a Lantern prefab as a child; edit the Lantern prefab and every player, and anything else holding a lantern, updates.

A **prefab variant** is a prefab based on another, which inherits everything and overrides some of it. Right-click a prefab and choose **Create > Prefab Variant**. For Ember Run, make **Drone Fast** as a variant of Drone with double the speed and a red material. Fix a bug in Drone and Drone Fast gets the fix; change Drone Fast's colour and Drone is untouched. Variants are Unity's version of inheritance for assets, and the same warning applies as for classes in Chapter 3: one or two levels are useful, five levels are a maze.

## 6.4 Spawning prefabs from code

To spawn a prefab, give a script a serialized reference to it and call `Instantiate`. Type the field as the component you need, not as `GameObject`, and `Instantiate` returns that component on the new copy, saving a `GetComponent` call and making it impossible to drag in the wrong kind of prefab.

Placing embers needs a little algorithm: random points inside the arena that are not too close to each other or to the player's start. Keeping that logic in plain C# makes it testable:

```csharp
// Plain C# (C# 9). Compiled and run.
using System;
using System.Collections.Generic;
using System.Numerics;

public static class SpawnPoints
{
    // Rejection sampling: try random points, keep those far enough from everything kept so far.
    public static List<Vector2> Scatter(Random rng, int count, float halfSize, float minSpacing,
                                        Vector2 keepClearOf, float clearRadius, int maxAttempts = 1000)
    {
        var points = new List<Vector2>();
        for (int attempt = 0; attempt < maxAttempts && points.Count < count; attempt++)
        {
            var p = new Vector2(
                (float)(rng.NextDouble() * 2 - 1) * halfSize,
                (float)(rng.NextDouble() * 2 - 1) * halfSize);

            if (Vector2.Distance(p, keepClearOf) < clearRadius) continue;

            bool tooClose = false;
            foreach (var q in points)
                if (Vector2.Distance(p, q) < minSpacing) { tooClose = true; break; }

            if (!tooClose) points.Add(p);
        }
        return points;
    }
}

class Program
{
    static void Main()
    {
        var pts = SpawnPoints.Scatter(new Random(7), count: 12, halfSize: 9f, minSpacing: 3f,
                                      keepClearOf: Vector2.Zero, clearRadius: 2.5f);

        float closest = float.MaxValue, nearestToStart = float.MaxValue;
        for (int i = 0; i < pts.Count; i++)
        {
            nearestToStart = Math.Min(nearestToStart, pts[i].Length());
            for (int j = i + 1; j < pts.Count; j++)
                closest = Math.Min(closest, Vector2.Distance(pts[i], pts[j]));
        }

        Console.WriteLine($"placed {pts.Count}");
        Console.WriteLine($"spacing ok: {closest >= 3f}");
        Console.WriteLine($"start clear: {nearestToStart >= 2.5f}");

        // Asking for more than fits ends gracefully instead of looping forever.
        var crowded = SpawnPoints.Scatter(new Random(7), count: 500, halfSize: 9f, minSpacing: 3f,
                                          keepClearOf: Vector2.Zero, clearRadius: 2.5f);
        Console.WriteLine($"crowded request placed fewer than 500: {crowded.Count < 500}");
    }
}
// Expected output:
// placed 12
// spacing ok: True
// start clear: True
// crowded request placed fewer than 500: True
```

The `maxAttempts` limit matters: without it, asking for more points than fit would loop forever and freeze the editor. The Unity component that uses it is short:

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using System.Collections.Generic;
using UnityEngine;

namespace EmberRun
{
    public class EmberSpawner : MonoBehaviour
    {
        [SerializeField] private Ember emberPrefab;
        [SerializeField, Min(1)] private int count = 12;
        [SerializeField] private float arenaHalfSize = 9f;
        [SerializeField] private float minSpacing = 3f;
        [SerializeField] private float clearRadius = 2.5f;
        [SerializeField] private int seed = 0;   // 0 means "different every run"

        private readonly List<Ember> spawned = new List<Ember>();

        public IReadOnlyList<Ember> Spawned => spawned;

        public void SpawnAll()
        {
            var rng = new System.Random(seed != 0 ? seed : System.Environment.TickCount);
            var points = SpawnPoints.Scatter(rng, count, arenaHalfSize, minSpacing,
                                             System.Numerics.Vector2.Zero, clearRadius);
            foreach (var p in points)
            {
                Vector3 position = transform.position + new Vector3(p.X, 0.5f, p.Y);
                Ember ember = Instantiate(emberPrefab, position, Quaternion.identity, transform);
                spawned.Add(ember);
            }
            if (points.Count < count)
                Debug.LogWarning($"Only placed {points.Count} of {count} embers; arena too crowded.", this);
        }
    }
}
```

`Instantiate(prefab, position, rotation, parent)` parents the new embers under the spawner, keeping the Hierarchy tidy and letting you clear them all by destroying one object. The game's 2D plane is the X–Z plane in 3D, so the point's `Y` becomes the world `z`.

## 6.5 Scenes

A scene is an asset (`.unity`) holding a hierarchy of GameObjects. Ember Run will have two:

- **MainMenu:** title, play button, settings and high score.
- **Game:** the arena, the player, the spawners and the HUD.

To load scenes by name in a build, add them to the scene list: open **File > Build Profiles** and add them under the scene list ([Unity, 2026g](https://docs.unity.com/en-us/engine/6000.7/manual/building-and-publishing/build-settings/build-profiles-reference)). The first scene in the list is the one the game starts in.

Load a scene with the `SceneManager` class:

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using UnityEngine;
using UnityEngine.SceneManagement;

public class SceneLoader : MonoBehaviour
{
    [SerializeField] private string gameScene = "Game";
    [SerializeField] private GameObject loadingScreen;

    public void LoadGameImmediately()
    {
        SceneManager.LoadScene(gameScene);   // blocks until loaded: fine for small scenes
    }

    public async void LoadGameWithLoadingScreen()
    {
        loadingScreen.SetActive(true);
        AsyncOperation op = SceneManager.LoadSceneAsync(gameScene);
        await Awaitable.FromAsyncOperation(op, destroyCancellationToken);
        // The old scene, and this object with it, has now been unloaded.
    }
}
```

`LoadScene` unloads the current scene and loads the new one, destroying every object in the old scene. `LoadSceneAsync` loads in the background while the current scene keeps running, which lets you show a loading screen or animation. The `async void` here is acceptable because it is an entry point called by a UI button; Chapter 3 explains the cautions.

## 6.6 Additive scenes and persistent objects

`LoadSceneMode.Additive` loads a scene on top of the ones already open instead of replacing them. Larger games use additive scenes to split a level into parts that different people can edit at once, to stream areas in and out, or to keep the UI in its own scene.

Some objects need to survive scene changes: a music player that should not restart, or a settings service. Two common approaches:

1. **`DontDestroyOnLoad(gameObject)`** moves an object into a special scene that is never unloaded. Simple, but if the scene that creates it is loaded again, you get a second copy unless you guard against it.
2. **A bootstrap scene.** The first scene in the build holds the persistent objects and loads the menu additively. Persistent objects are created exactly once, by construction.

## 6.7 Singletons, and passing data between scenes

The quickest way to let any script reach a manager is a **singleton**: a class with a static `Instance` property pointing to its one object.

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using UnityEngine;

public class MusicPlayer : MonoBehaviour
{
    public static MusicPlayer Instance { get; private set; }

    private void Awake()
    {
        if (Instance != null && Instance != this)
        {
            Destroy(gameObject);           // a copy already exists: remove this one
            return;
        }
        Instance = this;
        DontDestroyOnLoad(gameObject);
    }

    private void OnDestroy()
    {
        if (Instance == this) Instance = null;
    }
}
```

Singletons are popular because they are convenient, and controversial because they are global state: any script can depend on them invisibly, they make testing harder, and the order in which they are created becomes a source of bugs. A reasonable policy for small games is to allow a few singletons for true application-wide services (audio, settings, saving) and to pass everything else by serialized reference. Chapter 11 shows a third option, ScriptableObject assets, which many teams prefer for shared data such as "the player's current score".

To pass a value from one scene to the next, such as the difficulty chosen in the menu, use one of: a field on a persistent object, a static field (reset it as Chapter 5 describes), or a ScriptableObject asset referenced by both scenes.

## 6.8 Exercises

1. Make a prefab variant **Drone Fast** and override its speed and material. Then add a light to the base Drone prefab. Does Drone Fast get the light? Why?
2. Add a `respawnDelay` to `EmberSpawner` so a collected ember reappears at a new random point after a delay. Use a coroutine.
3. Make `SpawnPoints.Scatter` also keep points at least 1 unit from the arena edge. Change the code and check it with the test program.
4. The `MusicPlayer` singleton lives in the MainMenu scene. What happens when the player returns to the menu from the game? Walk through `Awake` for the second copy.
5. Design a bootstrap scene for Ember Run: list the objects it holds and the order in which scenes load.
