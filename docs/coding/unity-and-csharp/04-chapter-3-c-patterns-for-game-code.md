# Chapter 3: C# patterns for game code


Game code is mostly about things reacting to other things over time: a door opens when a switch is pressed, a health bar shrinks when the player is hit, a power-up wears off after ten seconds. This chapter covers the C# features that express those reactions cleanly: delegates and events, interfaces, iterators (the basis of Unity coroutines), `async` and `await`, and simple state machines.

## 3.1 Delegates and lambdas

A **delegate** is a value that refers to a method. You can store it, pass it and call it later. The base library defines general-purpose delegate types, so you rarely declare your own:

- `Action` takes no arguments and returns nothing; `Action<int>` takes an `int`; and so on up to sixteen parameters.
- `Func<float>` returns a `float`; `Func<int, bool>` takes an `int` and returns a `bool`.

A **lambda** writes a small method inline: `x => x * 2`, or `() => Console.WriteLine("hi")`. Lambdas can use variables from the surrounding method, which is called **capturing**. Captured variables are shared, not copied, so a lambda sees later changes to them. In a `for` loop, all lambdas created in the loop capture the same loop variable; copy it into a local inside the loop body if each lambda needs its own value. (`foreach` gives each iteration a fresh variable, so it does not have this problem.)

## 3.2 Events: let things announce what happened

An **event** is a delegate that other code can subscribe to but only the owning class can raise. It is the standard way to keep game systems loosely coupled. The health component should not know that a health bar, a sound effect and an achievement tracker all care when it changes; it should announce the change and let them listen.

```csharp
// Plain C# (C# 9). Compiled and run.
using System;

public class Health
{
    public event Action<int, int> Changed;   // (current, max)
    public event Action Died;

    public int Max { get; }
    public int Current { get; private set; }

    public Health(int max) { Max = max; Current = max; }

    public void TakeDamage(int amount)
    {
        if (Current == 0 || amount <= 0) return;
        Current = Math.Max(0, Current - amount);
        Changed?.Invoke(Current, Max);
        if (Current == 0) Died?.Invoke();
    }
}

public class HealthBar
{
    public void Show(int current, int max) =>
        Console.WriteLine($"[bar] {new string('#', current / 10)}{new string('.', (max - current) / 10)}");
}

class Program
{
    static void Main()
    {
        var hp = new Health(50);
        var bar = new HealthBar();
        int hitsTaken = 0;

        hp.Changed += bar.Show;                         // method group
        hp.Changed += (cur, max) => hitsTaken++;        // lambda
        hp.Died += () => Console.WriteLine("[audio] play death sound");

        hp.TakeDamage(20);
        hp.Changed -= bar.Show;                         // unsubscribe
        hp.TakeDamage(40);
        Console.WriteLine($"hits: {hitsTaken}");
    }
}
// Expected output:
// [bar] ###..
// [audio] play death sound
// hits: 2
```

`Changed?.Invoke(...)` raises the event only if someone is subscribed. (This is a plain C# delegate, not a Unity object, so `?.` is correct here.) The `event` keyword means outside code can only use `+=` and `-=`; it cannot raise the event or wipe out other subscribers.

**Always unsubscribe.** A subscription keeps the subscriber alive and keeps calling it. In Unity, if a health bar subscribes to the player's events and the bar's GameObject is destroyed without unsubscribing, the next event calls into a destroyed object. Subscribe in `OnEnable` and unsubscribe in `OnDisable`; Chapter 5 explains why those two methods are the right pair.

**In Unity**, there is also `UnityEvent` (namespace `UnityEngine.Events`). A `UnityEvent` field shows in the Inspector, where designers can wire it to methods on other objects without code. Buttons in Unity's UI use them. Use C# events for code-to-code connections, where they are faster and easier to trace, and `UnityEvent` when non-programmers need to hook things up.

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using UnityEngine;
using UnityEngine.Events;

public class PressurePlate : MonoBehaviour
{
    [SerializeField] private UnityEvent onPressed;   // wire it up in the Inspector

    private void OnTriggerEnter(Collider other)
    {
        if (other.CompareTag("Player"))
            onPressed.Invoke();
    }
}
```

## 3.3 Interfaces: depend on what a thing can do

An **interface** declares members without implementing them. Any class can promise to implement it. Code that works with the interface works with every class that implements it, without knowing which one it has.

In Ember Run, the player's dash can damage drones, crates and breakable lanterns. Rather than checking for each type, define what "damageable" means:

```csharp
// Plain C# (C# 9). Compiled and run.
using System;
using System.Collections.Generic;

public interface IDamageable
{
    bool IsDestroyed { get; }
    void TakeHit(int damage);
}

public class Crate : IDamageable
{
    private int hitsLeft = 2;
    public bool IsDestroyed => hitsLeft <= 0;
    public void TakeHit(int damage) { hitsLeft--; Console.WriteLine($"crate cracks ({hitsLeft} left)"); }
}

public class Drone : IDamageable
{
    private int hp = 30;
    public bool IsDestroyed => hp <= 0;
    public void TakeHit(int damage) { hp -= damage; Console.WriteLine($"drone hp {hp}"); }
}

class Program
{
    static void Dash(IEnumerable<IDamageable> inPath, int damage)
    {
        foreach (var target in inPath)
            if (!target.IsDestroyed) target.TakeHit(damage);
    }

    static void Main()
    {
        var things = new List<IDamageable> { new Crate(), new Drone() };
        Dash(things, 20);
        Dash(things, 20);
        Dash(things, 20);
        Console.WriteLine(things.TrueForAll(t => t.IsDestroyed));
    }
}
// Expected output:
// crate cracks (1 left)
// drone hp 10
// crate cracks (0 left)
// drone hp -10
// True
```

**In Unity**, `GetComponent` and `TryGetComponent` accept interfaces, so a collision handler can find whatever damageable component an object has:

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using UnityEngine;

public class DashHitbox : MonoBehaviour
{
    [SerializeField] private int damage = 20;

    private void OnTriggerEnter(Collider other)
    {
        if (other.TryGetComponent(out IDamageable target) && !target.IsDestroyed)
            target.TakeHit(damage);
    }
}
```

This works only for interfaces implemented by components (classes derived from `MonoBehaviour`). Unity cannot show interface-typed fields in the Inspector, so you cannot drag "any IDamageable" into a slot; reference a concrete component there instead.

## 3.4 Inheritance and composition

C# classes can inherit from one base class. Unity uses inheritance itself (`MonoBehaviour` derives from `Behaviour`, which derives from `Component`), and you can too: an `Enemy` base class with `Drone` and `Turret` subclasses that override a `virtual` or `abstract` method.

Use it sparingly. Deep hierarchies (Enemy, FlyingEnemy, ShootingFlyingEnemy...) break as soon as a design needs a combination the tree did not anticipate. Unity's whole architecture is built on the alternative, **composition**: a GameObject is a bag of small components, and behaviour comes from which components are on it. A flying shooting enemy is an object with a `Flyer` component and a `Shooter` component. Chapter 4 develops this. The clean code book's chapter on composition over inheritance gives the general argument.

## 3.5 Iterators, and how coroutines really work

A method that uses `yield return` is an **iterator**. Calling it does not run its body; it returns an object (an `IEnumerator`) that runs the body one step at a time. Each call to `MoveNext()` runs until the next `yield return`, pauses there, and remembers where it was.

Unity's **coroutines** are iterators that Unity steps once per frame. When a coroutine yields `null`, Unity resumes it next frame. When it yields a `WaitForSeconds`, Unity resumes it once that much game time has passed. Nothing runs on another thread; it is all the main thread, taking turns.

The best way to understand that is to build a tiny version. This scheduler steps iterators frame by frame, just as Unity does:

```csharp
// Plain C# (C# 9). Compiled and run.
using System;
using System.Collections;
using System.Collections.Generic;

public class WaitSeconds { public float Seconds; public WaitSeconds(float s) { Seconds = s; } }

public class MiniScheduler
{
    private class Running { public IEnumerator Routine; public float WakeAt; }
    private readonly List<Running> running = new List<Running>();
    public float Time { get; private set; }

    public void Start(IEnumerator routine) => running.Add(new Running { Routine = routine });

    public void Tick(float deltaTime)
    {
        Time += deltaTime;
        for (int i = running.Count - 1; i >= 0; i--)
        {
            var r = running[i];
            if (Time < r.WakeAt) continue;
            if (!r.Routine.MoveNext()) { running.RemoveAt(i); continue; }
            if (r.Routine.Current is WaitSeconds w) r.WakeAt = Time + w.Seconds;
        }
    }
}

class Program
{
    static MiniScheduler sched = new MiniScheduler();

    static IEnumerator PowerUp()
    {
        Console.WriteLine($"t={sched.Time:0.0} shield on");
        yield return new WaitSeconds(1.0f);
        Console.WriteLine($"t={sched.Time:0.0} shield flickering");
        for (int i = 0; i < 2; i++) yield return null;   // wait two frames
        Console.WriteLine($"t={sched.Time:0.0} shield off");
    }

    static void Main()
    {
        sched.Start(PowerUp());
        for (int frame = 0; frame < 8; frame++) sched.Tick(0.25f);
    }
}
// Expected output:
// t=0.3 shield on
// t=1.3 shield flickering
// t=1.8 shield off
```

The first step runs on the first tick (at 0.25 s, printed rounded to 0.3). The wait resumes it once at least a second has passed, at 1.25 s. Then two `null` yields cost two frames, so it ends at 1.75 s. Unity's real scheduler is more elaborate, but the mechanics are these.

Here is the same idea in Unity, a power-up that wears off:

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using System.Collections;
using UnityEngine;

public class ShieldPowerUp : MonoBehaviour
{
    [SerializeField] private GameObject shieldVisual;
    [SerializeField] private float duration = 5f;
    private Coroutine running;

    public void Activate()
    {
        if (running != null) StopCoroutine(running);   // restart the timer
        running = StartCoroutine(ShieldRoutine());
    }

    private IEnumerator ShieldRoutine()
    {
        shieldVisual.SetActive(true);
        yield return new WaitForSeconds(duration - 1f);
        for (int i = 0; i < 5; i++)                      // flicker for the last second
        {
            shieldVisual.SetActive(!shieldVisual.activeSelf);
            yield return new WaitForSeconds(0.2f);
        }
        shieldVisual.SetActive(false);
        running = null;
    }
}
```

Coroutines belong to the MonoBehaviour that started them. They stop when that object is disabled or destroyed. `WaitForSeconds` uses scaled game time, so it pauses when you set `Time.timeScale` to zero; use `WaitForSecondsRealtime` for things that must run while paused, such as a pause-menu animation.

## 3.6 async, await and Awaitable

C#'s `async` and `await` keywords offer another way to write code that waits. An `async` method runs until it reaches an `await` on something that is not finished, returns to its caller, and resumes later where it left off. The compiler builds the state machine for you, much as it does for iterators.

Unity provides its own awaitable type, `Awaitable`, designed for games ([Unity, 2026f](https://docs.unity.com/en-us/engine/6000.6/manual/scripting/programming-distribute-work-threads/async-await-support/async-awaitable-introduction)). Its static methods mirror coroutine waits: `Awaitable.NextFrameAsync()`, `Awaitable.WaitForSecondsAsync(seconds)`, `Awaitable.EndOfFrameAsync()` and `Awaitable.FixedUpdateAsync()`. `Awaitable.BackgroundThreadAsync()` and `Awaitable.MainThreadAsync()` move the rest of a method onto a worker thread and back. Awaitables are pooled, so they barely allocate, and for the same reason **you must never await the same `Awaitable` instance twice.**

The shield again, with `async`:

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using System;
using UnityEngine;

public class ShieldPowerUpAsync : MonoBehaviour
{
    [SerializeField] private GameObject shieldVisual;
    [SerializeField] private float duration = 5f;

    public async Awaitable ActivateAsync()
    {
        shieldVisual.SetActive(true);
        try
        {
            await Awaitable.WaitForSecondsAsync(duration, destroyCancellationToken);
            shieldVisual.SetActive(false);
        }
        catch (OperationCanceledException)
        {
            // The GameObject was destroyed while we waited. Nothing to clean up.
        }
    }
}
```

The important difference from coroutines: **an async method does not stop when its GameObject is destroyed.** It resumes and touches objects that no longer exist. Every MonoBehaviour has a `destroyCancellationToken` that is cancelled when it is destroyed; pass it to every wait so the method stops with an `OperationCanceledException`, which you catch.

Which to use? Coroutines are simpler and stop automatically with their object; use them for gameplay sequences on one object. `Awaitable` is better when you need a return value (`Awaitable<T>`), want to combine waits with other async APIs such as web requests or file IO, or want to do work on a background thread. Avoid `async void` except for Unity event methods such as `Start`, because exceptions from `async void` methods are hard to observe.

## 3.7 State machines

Many game objects are always in exactly one of a few states, and behave differently in each: a drone patrols, chases, or is stunned. Writing that as a tangle of booleans (`isChasing`, `isStunned`, `wasStunnedRecently`) leads to impossible combinations. An explicit **state machine** makes the states and transitions visible. The game programming fundamentals book covers state machines in depth, including the State pattern with one class per state. For a handful of states, an enum and a switch is enough:

```csharp
// Plain C# (C# 9). Compiled and run.
using System;

public enum DroneState { Patrol, Chase, Stunned }

public class DroneBrain
{
    public DroneState State { get; private set; } = DroneState.Patrol;
    private float stunLeft;
    private const float SightRange = 6f;
    private const float LoseRange = 9f;

    public void Stun(float seconds) { State = DroneState.Stunned; stunLeft = seconds; }

    public void Tick(float dt, float distanceToPlayer)
    {
        switch (State)
        {
            case DroneState.Patrol:
                if (distanceToPlayer < SightRange) Enter(DroneState.Chase);
                break;
            case DroneState.Chase:
                if (distanceToPlayer > LoseRange) Enter(DroneState.Patrol);
                break;
            case DroneState.Stunned:
                stunLeft -= dt;
                if (stunLeft <= 0f) Enter(distanceToPlayer < SightRange ? DroneState.Chase : DroneState.Patrol);
                break;
        }
    }

    private void Enter(DroneState next)
    {
        Console.WriteLine($"{State} -> {next}");
        State = next;
    }
}

class Program
{
    static void Main()
    {
        var brain = new DroneBrain();
        float[] distances = { 10f, 7f, 5f, 8f, 10f, 4f };
        foreach (float d in distances) brain.Tick(0.5f, d);
        brain.Stun(1f);
        brain.Tick(0.5f, 3f);
        brain.Tick(0.5f, 3f);
    }
}
// Expected output:
// Patrol -> Chase
// Chase -> Patrol
// Patrol -> Chase
// Stunned -> Chase
```

Note the two different ranges: the drone notices the player at 6 units but only gives up at 9. That gap, called **hysteresis**, stops it flickering between states when the player hovers at the boundary. Keeping the brain in plain C#, separate from the MonoBehaviour that moves the drone, means you can test it like this without running the engine. The Game AI book takes these ideas much further.

## 3.8 Exercises

1. Write a `Timer` class with an `event Action Finished`, a `Start(float seconds)` method and a `Tick(float dt)` method. Fire the event exactly once.
2. In the events listing, what would happen if `HealthBar` were destroyed but never unsubscribed, in plain C#? What would happen in Unity if `HealthBar` were a MonoBehaviour?
3. Extend `MiniScheduler` so a routine can yield another `IEnumerator` and resume only when that inner routine finishes. (Unity supports `yield return StartCoroutine(...)` for the same purpose.)
4. Rewrite the coroutine `ShieldPowerUp` flicker loop with `Awaitable`, including correct cancellation.
5. Add a `Returning` state to `DroneBrain`: after losing the player, the drone flies back to its patrol route for two seconds before patrolling. Draw the state diagram first.
