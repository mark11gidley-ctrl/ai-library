# Chapter 14: Performance and profiling


A game that stutters feels broken, however good its design. Performance work in Unity follows one rule above all: **measure, then change one thing, then measure again**. This chapter explains the frame budget, the tools that show where time goes, and the fixes that matter most often in small and medium games.

## 14.1 The frame budget

To run at a steady frame rate, every frame must finish within a fixed time:

| Target | Budget per frame |
| --- | --- |
| 30 fps | 33.3 ms |
| 60 fps | 16.7 ms |
| 90 fps (common VR minimum) | 11.1 ms |
| 120 fps | 8.3 ms |

The budget covers everything: your scripts, physics, animation, UI, rendering on the CPU and work on the GPU. Smoothness matters more than the average: a game that alternates between 10 ms and 40 ms frames averages 25 ms yet feels far worse than one that holds a steady 33 ms. So look at the worst frames, the **spikes**, not only the average.

Leave headroom. Mobile devices slow down as they heat up ("thermal throttling"), so a phone game that just fits its budget in a short test will drop frames after ten minutes of play. Aim to use about 65 to 70 percent of the budget on mobile.

## 14.2 The profiling tools

| Tool | Opens from | Shows |
| --- | --- | --- |
| **Profiler** | **Window > Analysis > Profiler** | Where CPU time goes each frame, plus GPU, memory, rendering, physics and audio modules |
| **Frame Debugger** | **Window > Analysis > Frame Debugger** | Every draw call that built a frame, in order |
| **Memory Profiler** package | Package Manager | Detailed snapshots of what is using memory |
| **Project Auditor** | **Window > Analysis > Project Auditor** | Static checks for common performance and upgrade problems in code and settings |
| **Stats** overlay | Game view toolbar | A quick summary: frame time, batches, triangles |

In the Profiler's CPU module, select a slow frame and switch the lower pane to **Hierarchy** view, sorted by **Total ms**, to see which calls cost most. The **Timeline** view shows the same frame laid out over time across threads, which reveals waits between the main thread and the render thread. **Deep Profile** instruments every method call, which gives detail at the price of slowing everything down and distorting timings; use it only to narrow down a problem you have already found.

**Profile builds, not just the editor.** The editor itself takes time every frame and runs your code differently. For real numbers, make a **Development Build** with **Autoconnect Profiler** ticked in the Build Profile (Chapter 15), run it on the target device, and the Profiler connects to it. For mobile and web games this is the only measurement that counts.

## 14.3 Marking your own code

The Profiler shows Unity's own work and your event functions. To see inside your methods, add markers:

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using Unity.Profiling;
using UnityEngine;

namespace EmberRun
{
    public class DroneSwarm : MonoBehaviour
    {
        private static readonly ProfilerMarker ThinkMarker = new ProfilerMarker("EmberRun.DroneSwarm.Think");

        [SerializeField] private DroneController[] drones;
        [SerializeField] private Transform player;

        private void FixedUpdate()   // drones move kinematic Rigidbodies, so they think on physics steps
        {
            using (ThinkMarker.Auto())
            {
                Vector3 target = player.position;
                for (int i = 0; i < drones.Length; i++)
                    drones[i].Think(target, Time.fixedDeltaTime);
            }
        }
    }
}
```

`ProfilerMarker` (namespace `Unity.Profiling`) costs almost nothing when the Profiler is not recording, and in release builds its calls are compiled away. This example also shows a common optimisation for large numbers of objects: one manager calls a plain method on each object, instead of every object having its own `Update` or `FixedUpdate`. Unity's per-object event calls carry overhead that becomes noticeable in the thousands; for a dozen drones it does not matter, which is why you measure before restructuring.

## 14.4 Garbage and the collector

C# frees memory automatically with a **garbage collector** (GC). When your code allocates objects on the managed heap, the GC eventually has to find and reclaim the ones no longer used. Unity's GC is **incremental** by default, spreading that work across frames, but heavy allocation every frame still means GC work every frame and occasional spikes. In games the goal is simple: **in code that runs every frame, allocate nothing**.

Common hidden allocations:

| Allocates every call | Allocation-free alternative |
| --- | --- |
| String concatenation and interpolation for display | Rebuild text only when the value changes (Chapter 9) |
| LINQ queries | Plain `for` loops |
| `new List<T>()` or arrays in `Update` | Create once and `Clear()` or reuse |
| Lambdas that capture variables | Cache the delegate in a field |
| `Physics.OverlapSphere`, `RaycastAll` | The `NonAlloc` versions with a reused array |
| `GetComponents<T>()` returning an array | The overload that fills a `List<T>` you pass |
| `foreach` over some non-generic collections; boxing a struct to `object` | `for` loops; generic collections |
| `Instantiate` and `Destroy` in bursts | Object pooling |

The Profiler's **GC Alloc** column shows bytes allocated per call. This plain C# program shows the effect of the first fix on the right, measuring allocations with a .NET API (`GC.GetAllocatedBytesForCurrentThread`, which is not in Unity's .NET Standard 2.1 profile; in Unity, read the Profiler instead):

```csharp
// Plain C# (C# 9). Compiled and run.
using System;

class Program
{
    static string label = "";
    static int lastScore = -1;

    static void NaiveHud(int score) => label = $"Score: {score}";      // new string every frame

    static void CachedHud(int score)
    {
        if (score == lastScore) return;                                 // only when it changes
        lastScore = score;
        label = $"Score: {score}";
    }

    static long Measure(Action<int> hud)
    {
        hud(0);                                                          // warm up
        long before = GC.GetAllocatedBytesForCurrentThread();
        for (int frame = 0; frame < 6000; frame++)                       // 100 s at 60 fps
            hud(frame / 300);                                            // score changes every 5 s
        return GC.GetAllocatedBytesForCurrentThread() - before;
    }

    static void Main()
    {
        long naive = Measure(NaiveHud);
        long cached = Measure(CachedHud);
        Console.WriteLine($"naive allocates more than 100 KB: {naive > 100_000}");
        Console.WriteLine($"cached allocates under 5 KB: {cached < 5_000}");
        Console.WriteLine($"label: {label}");
    }
}
// Expected output:
// naive allocates more than 100 KB: True
// cached allocates under 5 KB: True
// label: Score: 19
```

The naive version builds 6,000 strings, about 180 kilobytes of garbage over 100 seconds; the cached one builds 20.

## 14.5 Object pooling

Instantiating and destroying objects is expensive: `Instantiate` copies a whole object tree and runs its `Awake` and `OnEnable`, and destroyed objects become garbage. Projectiles, hit effects, floating score text and enemies that spawn in waves are better **pooled**: deactivate an object instead of destroying it, and reactivate it the next time one is needed.

The idea in plain C#, with statistics to show what it saves:

```csharp
// Plain C# (C# 9). Compiled and run.
using System;
using System.Collections.Generic;

public class SimplePool<T> where T : class
{
    private readonly Stack<T> inactive = new Stack<T>();
    private readonly Func<T> create;
    public int Created { get; private set; }
    public int ActiveCount { get; private set; }

    public SimplePool(Func<T> create) { this.create = create; }

    public T Get()
    {
        ActiveCount++;
        if (inactive.Count > 0) return inactive.Pop();
        Created++;
        return create();
    }

    public void Release(T item)
    {
        ActiveCount--;
        inactive.Push(item);
    }
}

class Spark { public float Life; }

class Program
{
    static void Main()
    {
        var pool = new SimplePool<Spark>(() => new Spark());
        var live = new List<Spark>();
        int spawned = 0;

        for (int frame = 0; frame < 600; frame++)
        {
            if (frame % 6 == 0)                       // a burst of 3 sparks ten times a second
                for (int i = 0; i < 3; i++) { var s = pool.Get(); s.Life = 0.4f; live.Add(s); spawned++; }

            for (int i = live.Count - 1; i >= 0; i--) // sparks fade out after 0.4 s
            {
                live[i].Life -= 1f / 60f;
                if (live[i].Life <= 0f) { pool.Release(live[i]); live.RemoveAt(i); }
            }
        }
        Console.WriteLine($"spawned {spawned}, created {pool.Created}, active now {pool.ActiveCount}");
    }
}
// Expected output:
// spawned 300, created 12, active now 9
```

Three hundred sparks were shown, but only twelve objects were ever created: the most that were alive at once. Unity ships a production version in `UnityEngine.Pool`:

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using UnityEngine;
using UnityEngine.Pool;

namespace EmberRun
{
    public class SparkSpawner : MonoBehaviour
    {
        [SerializeField] private ParticleSystem sparkPrefab;
        private ObjectPool<ParticleSystem> pool;

        private void Awake()
        {
            pool = new ObjectPool<ParticleSystem>(
                createFunc: () => Instantiate(sparkPrefab, transform),
                actionOnGet: p => p.gameObject.SetActive(true),
                actionOnRelease: p => p.gameObject.SetActive(false),
                actionOnDestroy: p => Destroy(p.gameObject),
                collectionCheck: true,      // editor check against releasing the same object twice
                defaultCapacity: 16,
                maxSize: 64);
        }

        public void BurstAt(Vector3 position)
        {
            ParticleSystem sparks = pool.Get();
            sparks.transform.position = position;
            sparks.Play();
            ReleaseWhenDone(sparks);
        }

        private async void ReleaseWhenDone(ParticleSystem sparks)
        {
            try
            {
                await Awaitable.WaitForSecondsAsync(sparks.main.duration, destroyCancellationToken);
                pool.Release(sparks);
            }
            catch (System.OperationCanceledException) { }
        }
    }
}
```

The pool's lambdas are created once, in `Awake`, so they do not allocate per spawn. Pooled objects must be reset when reused: anything a previous use changed, such as health, velocity or a running coroutine, must be restored in `actionOnGet` or by the object's own `OnEnable`.

## 14.6 Rendering costs

On the rendering side, the usual suspects:

- **Draw calls and batches.** Each draw call costs CPU time to prepare. URP's **SRP Batcher**, on by default, makes draws that share a shader much cheaper. Share materials and shaders where you can, and use Sprite Atlases in 2D. Unity 6's **GPU Resident Drawer** can draw many copies of the same mesh with very little CPU work; it is a setting on the URP asset.
- **Overdraw.** Drawing the same pixel many times, typically with stacked transparent particles or full-screen UI, costs GPU time, especially on mobile. The Scene view's *Overdraw* draw mode shows it.
- **Shadows.** Real-time shadows redraw the scene from each shadow-casting light. Limit shadow-casting lights and shadow distance; bake shadows for static scenery.
- **Textures.** Use the smallest size that looks right, with compression appropriate to the platform, and enable mipmaps for 3D textures. Textures are usually most of a game's memory.
- **Geometry.** Use **LOD Groups** to swap distant models for simpler ones, and **occlusion culling** in enclosed levels so hidden objects are not drawn.

The Frame Debugger shows exactly what each frame draws and why batches break.

## 14.7 Frame rate settings

By default, Unity on desktop runs as fast as it can or synchronises with the display (**VSync**), depending on quality settings. On mobile it defaults to 30 fps to save battery. Set your target explicitly:

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using UnityEngine;

public static class FrameRateSetup
{
    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
    private static void Apply()
    {
#if UNITY_ANDROID || UNITY_IOS
        Application.targetFrameRate = 60;   // ask for 60 on phones; the default is 30
#else
        QualitySettings.vSyncCount = 1;     // match the monitor's refresh rate
#endif
    }
}
```

When `vSyncCount` is above zero, `targetFrameRate` is ignored on most platforms; vertical sync wins. On the web, the browser controls frame timing.

## 14.8 When you need much more speed

Some games need thousands of active entities. Unity offers three technologies for that, usually adopted together:

- The **C# Job System** runs work on all CPU cores safely, with automatic checks against data races.
- The **Burst** compiler turns a subset of C# into highly optimised native code, often many times faster for maths-heavy loops.
- **Entities** (ECS, the Entity Component System) stores game objects as tightly packed data designed for jobs and Burst.

They demand a different, data-oriented style, and most small games never need them. Profile first; reach for them when the Profiler shows that ordinary scripts cannot fit the budget. The data structures and algorithms book's chapters on memory layout and complexity explain why data-oriented code is fast.

## 14.9 Exercises

1. Profile Ember Run in a Development Build. Record the three most expensive items on the main thread in a typical frame and in the worst frame.
2. Find and remove every per-frame allocation in your Ember Run scripts, using the Profiler's GC Alloc column. Which was the largest?
3. In `SimplePool`, what happens if code releases the same spark twice? Add a check that catches it, and explain why `ObjectPool`'s `collectionCheck` is editor-only by default.
4. Change the spark test so bursts are random (between 0 and 6 sparks). How does `Created` relate to the peak number alive?
5. Spawn 2,000 embers with individual `Update` methods for their bobbing, profile, then move the bobbing into one manager. Measure both. Was the change worth it at 2,000? At 50?
