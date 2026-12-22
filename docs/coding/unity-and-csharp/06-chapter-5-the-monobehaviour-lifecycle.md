# Chapter 5: The MonoBehaviour lifecycle


Unity calls your component's methods at defined moments: when it is created, every frame, at fixed physics steps, and when it is switched off or destroyed. Knowing which moment to use for which job prevents a whole family of bugs, from null references at start-up to physics that behaves differently on fast and slow machines.

## 5.1 The event functions

These are the event functions most games use, in the order Unity calls them for a single object ([Unity, 2026b](https://docs.unity.com/en-us/engine/6000.7/manual/scripting/managing-update-order/execution-order)).

| Method | When Unity calls it | Use it to |
| --- | --- | --- |
| `Awake()` | Once, when the object is first loaded or instantiated, even if the component is disabled | Set up the object itself: cache components, create internal state |
| `OnEnable()` | Each time the component becomes enabled and active, including right after `Awake` | Subscribe to events |
| `Start()` | Once, before the first `Update`, only if the component is enabled | Set up anything that depends on other objects |
| `FixedUpdate()` | Zero or more times per frame, at a fixed rate (default 50 Hz) | Apply physics forces and velocities |
| `OnTriggerXxx`, `OnCollisionXxx` | After each physics step | React to contacts (Chapter 8) |
| `Update()` | Once per frame | Read input, run game logic, move non-physics objects |
| `LateUpdate()` | Once per frame, after every `Update` | Cameras and anything that must follow objects moved in `Update` |
| `OnDisable()` | When the component is disabled, its object deactivated, or before destruction | Unsubscribe from events |
| `OnDestroy()` | When the object is destroyed or its scene unloads | Release resources the object created |
| `OnApplicationPause(bool)` | When a mobile app goes to the background or returns | Save progress |
| `OnApplicationQuit()` | Before the application quits (not reliably on mobile or web) | Final cleanup |

Coroutines resume after `Update` and before `LateUpdate` when they yielded `null`, and after `FixedUpdate` when they yielded `WaitForFixedUpdate`.

You only write the methods you need. Unity finds them by name when the script loads and skips the ones you did not define. An empty `Update` still costs a call every frame, so delete the empty methods that the script template adds.

## 5.2 The rule that prevents start-up bugs

Unity guarantees that all `Awake` calls for objects in a loading scene happen before any `Start` call for those objects. It does **not** guarantee the order of `Awake` between different objects, or of `Start` between different objects, or of `Update` between different objects.

That gives a simple rule:

> **In `Awake`, touch only yourself. In `Start`, you may talk to others.**

Here is the classic bug. The HUD reads the player's health in `Awake`, but the player creates its `Health` in its own `Awake`. If the HUD's `Awake` happens to run first, it gets `null`. It might work for months and then break when someone renames an object and the order changes. Following the rule makes the order irrelevant.

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using UnityEngine;

public class PlayerHealth : MonoBehaviour
{
    [SerializeField] private int maxHealth = 3;
    public Health Health { get; private set; }

    private void Awake()
    {
        Health = new Health(maxHealth);    // only touches itself
    }
}

public class HealthHud : MonoBehaviour
{
    [SerializeField] private PlayerHealth player;
    private Health health;

    private void Start()
    {
        health = player.Health;            // safe: every Awake has already run
        health.Changed += Show;
        Show(health.Current, health.Max);
    }

    private void OnDestroy()
    {
        if (health != null) health.Changed -= Show;
    }

    private void Show(int current, int max) => Debug.Log($"HP {current}/{max}");
}
```

(`Health` here is the plain C# class with a `Changed` event from Chapter 3.)

When you do need one script's methods to run before another's, use **Edit > Project Settings > Script Execution Order**, or put `[DefaultExecutionOrder(-100)]` on the class; lower numbers run earlier. Reach for this rarely. If many scripts need ordering, it usually means responsibilities are tangled.

## 5.3 OnEnable and OnDisable as a pair

`OnEnable` and `OnDisable` run every time a component is switched on and off, which makes them the right place for anything that should only happen while the component is active, especially event subscriptions:

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using UnityEngine;

public class EmberCounterLabel : MonoBehaviour
{
    [SerializeField] private EmberTracker tracker;

    private void OnEnable()  => tracker.EmberCollected += Refresh;
    private void OnDisable() => tracker.EmberCollected -= Refresh;

    private void Refresh(int collected, int total) => Debug.Log($"{collected}/{total}");
}
```

Because `OnDisable` is also called before `OnDestroy`, this one pair covers disabling, deactivating and destroying. There is one subtlety: the first `OnEnable` runs immediately after the object's own `Awake`, before other objects' `Awake` calls may have run. Subscribing there to another object's event is safe only if that object creates the event's owner at field initialisation or earlier. C# events declared as fields, like `EmberCollected`, exist as soon as the object exists, so this pattern is safe; the `PlayerHealth` example above, which creates its `Health` in `Awake`, needs `Start` instead.

## 5.4 enabled, active and what they switch off

The checkbox next to a component's name sets `enabled`. The checkbox next to a GameObject's name sets whether it is active (`SetActive`). They differ:

- Disabling a **component** stops Unity calling its `Update`, `FixedUpdate`, `LateUpdate` and `OnEnable`/`Start`, but its other methods still work if something calls them, and collision callbacks still arrive on a disabled script.
- Deactivating a **GameObject** switches off everything on it and below it: rendering, physics, every component's event functions.

`activeSelf` tells you an object's own flag; `activeInHierarchy` tells you whether it is really active, taking its parents into account.

## 5.5 Time, frames and fixed steps

Frames take different amounts of time on different machines and at different moments. Unity's `Time` class tells you what is going on:

| Property | Meaning |
| --- | --- |
| `Time.deltaTime` | Seconds since the last frame, scaled by `timeScale`. Inside `FixedUpdate` it returns the fixed step instead |
| `Time.fixedDeltaTime` | The fixed physics step, 0.02 s by default |
| `Time.time` | Scaled seconds since the game started |
| `Time.timeScale` | Speed of game time: 1 is normal, 0 pauses, 0.5 is slow motion |
| `Time.unscaledDeltaTime` | Real seconds since the last frame, ignoring `timeScale` |
| `Time.frameCount` | Frames since start |

Physics needs a fixed step to be stable and repeatable, so Unity runs `FixedUpdate` and the physics simulation on an accumulator: each frame it adds the frame's duration to a bank, then runs as many fixed steps as the bank can pay for. On a fast machine some frames run no fixed step; on a slow one, a frame may run several. A cap, **Maximum Allowed Timestep** in **Project Settings > Time**, stops a very slow frame from triggering an ever-growing number of physics steps.

This plain C# simulation shows the scheme with three frame rates:

```csharp
// Plain C# (C# 9). Compiled and run.
using System;
using System.Text;

class FixedStepLoop
{
    private const double FixedDt = 0.02;     // Unity's default fixed step
    private const double MaxDt = 0.1;        // cap on time banked per frame
    private double accumulator;
    public int FixedSteps { get; private set; }

    public int Frame(double frameSeconds)
    {
        accumulator += Math.Min(frameSeconds, MaxDt);
        int stepsThisFrame = 0;
        while (accumulator >= FixedDt - 1e-9)
        {
            accumulator -= FixedDt;          // here Unity calls FixedUpdate, then simulates physics
            stepsThisFrame++;
        }
        FixedSteps += stepsThisFrame;
        return stepsThisFrame;               // then Unity calls Update and LateUpdate once
    }
}

class Program
{
    static void Run(string label, double frameSeconds, int frames)
    {
        var loop = new FixedStepLoop();
        var pattern = new StringBuilder();
        for (int i = 0; i < frames; i++) pattern.Append(loop.Frame(frameSeconds));
        Console.WriteLine($"{label}: steps per frame {pattern}, total {loop.FixedSteps}");
    }

    static void Main()
    {
        Run("144 fps", 1.0 / 144, 12);
        Run(" 60 fps", 1.0 / 60, 12);
        Run(" 20 fps", 1.0 / 20, 12);
    }
}
// Expected output:
// 144 fps: steps per frame 001001001001, total 4
//  60 fps: steps per frame 011111011111, total 10
//  20 fps: steps per frame 232323232323, total 30
```

Twelve frames at 144 fps cover about 0.083 s and run 4 physics steps; at 20 fps the same twelve frames cover 0.6 s and run 30. Game time advances correctly in both cases, but notice the uneven patterns. Two practical consequences follow:

- **Do physics in `FixedUpdate`, everything else in `Update`.** Forces applied in `Update` would be applied a different number of times per physics step depending on the frame rate.
- **Read discrete input in `Update`, not `FixedUpdate`.** A key press lasts one frame. At 144 fps, two out of three frames run no fixed step at all, so a press checked only in `FixedUpdate` can be missed. Record the press in `Update` and consume it in the next `FixedUpdate`. Chapter 8 shows this for jumping.

Because physics moves in 0.02 s steps while frames come at other times, a fast-moving Rigidbody can look jittery. Setting its **Interpolate** option to *Interpolate* makes Unity draw it smoothly between physics positions.

## 5.6 Pausing

Setting `Time.timeScale = 0f` pauses everything that uses scaled time: `Time.deltaTime` becomes zero, `FixedUpdate` stops being called, physics stops and `WaitForSeconds` waits forever. `Update` still runs, so menus keep working, and anything that should animate during the pause should use `Time.unscaledDeltaTime`. Animators and audio have their own settings for this; Chapter 10 covers them. Chapter 15 builds Ember Run's pause menu on this mechanism.

## 5.7 Static state and Enter Play Mode settings

Static fields belong to the class, not to any object, so they survive scene loads. In the editor they can also survive from one Play session to the next, depending on the **Enter Play Mode** options in **Project Settings > Editor**. Reloading the scripting domain on every Play resets statics but takes time in large projects; disabling it makes entering Play mode much faster but leaves static values from the last session in place. Unity 6.7's experimental CoreCLR support changes how code reloads work in the editor, which is part of the same effort to make iteration faster.

If you use statics, reset them explicitly so your game behaves the same either way:

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using UnityEngine;

public static class RunStats
{
    public static int EmbersCollectedThisSession;

    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
    private static void ResetStatics()
    {
        EmbersCollectedThisSession = 0;
    }
}
```

`RuntimeInitializeOnLoadMethod` with `SubsystemRegistration` runs very early on every entry to Play mode and at application start, which makes it the right hook for resetting static state.

## 5.8 Exercises

1. Write a component that logs every lifecycle method it receives with `Time.frameCount`. Attach it to an object, press Play, disable and re-enable the component, deactivate and reactivate the object, then stop. Explain the sequence you see.
2. In `FixedStepLoop`, what happens to the 20 fps pattern if the frame time is 0.25 s? How many fixed steps run, and how much game time is lost per frame because of the cap?
3. A camera follows the player. The player moves in `Update`; the camera also moves in `Update`. Sometimes the camera lags a frame behind and the player appears to jitter. Explain why, and fix it.
4. A designer disables a `DronePatrol` component on one drone to freeze it, but the drone still damages the player on contact through `OnCollisionEnter` in the same script. Explain, and suggest two fixes.
5. Why is `OnApplicationQuit` the wrong place to save a mobile game's progress? Where should the save happen instead?
