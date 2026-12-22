# Appendix A: Solutions to the exercises


Exercises that ask you to do something in the editor have notes on what to look for rather than a single answer. Where a solution is code that can run without Unity, it is a tested plain C# listing; several solutions share one listing to save space.

## Chapter 1

1. Use the Hub's **Installs** tab, choose the newest 6.7 LTS release, and tick **Web Build Support** in the modules list. Create the project from **Universal 3D**.
2. The script is a class; each cube has its own instance of it, a separate object with its own copy of every serialized field. The Inspector edits the instance, not the class.
3. Store the starting height, then offset it with a sine wave. A period of two seconds means the angle must advance by 2π every 2 seconds, so multiply `Time.time` by π. An amplitude of 0.25 gives a total movement of 0.5 units.

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using UnityEngine;

public class SpinAndBob : MonoBehaviour
{
    [SerializeField] private float degreesPerSecond = 90f;
    private float startY;

    private void Start() => startY = transform.position.y;

    private void Update()
    {
        transform.Rotate(0f, degreesPerSecond * Time.deltaTime, 0f);
        Vector3 p = transform.position;
        p.y = startY + 0.25f * Mathf.Sin(Time.time * Mathf.PI);
        transform.position = p;
    }
}
```

4. Revenue of $240,000 is over the $200,000 line, so they need **Pro**: two seats at $2,310 a year cost $4,620 a year on annual billing, or $5,040 at $210 a month each (prices as read on 21 December 2026).
5. Leave out `Library/`, `Temp/`, `Logs/`, `UserSettings/`, `obj/` and build output folders. Unity regenerates them, they are large, and some are specific to one machine or user. Commit `Assets/`, `Packages/` and `ProjectSettings/`, including every `.meta` file, which stores the asset's identity.

## Chapter 2

1. `a / b` is integer division and gives 3 before it is converted to `float`, so `c` is 3; casting first gives 3.5. The program prints `3 3.5`.
2. and 4. See the listing below. The shield absorbs damage first; fire skips it.
3. Return the whole amount as "did not fit", which keeps the method's meaning consistent: the return value is always what the caller must deal with. Check the slot limit only when the item is new: `if (!counts.ContainsKey(item) && counts.Count >= maxKinds) return amount;`.
5. `?.` does not use Unity's overloaded null check, so if the Rigidbody has been destroyed, `?.` sees a non-null C# wrapper and calls `AddForce`, which throws `MissingReferenceException`. Use Unity's comparison: `var rb = GetComponent<Rigidbody>(); if (rb != null) rb.AddForce(Vector3.up);`, or `if (TryGetComponent(out Rigidbody rb))`.

```csharp
// Plain C# (C# 9). Compiled and run.
using System;

public class ShieldedHealth
{
    public int Current { get; private set; }
    public int Shield { get; private set; }
    public ShieldedHealth(int health, int shield) { Current = health; Shield = shield; }

    public void TakeDamage(int amount, bool fire)
    {
        if (!fire)
        {
            int absorbed = Math.Min(Shield, amount);
            Shield -= absorbed;
            amount -= absorbed;
        }
        Current = Math.Max(0, Current - amount);
    }
}

public class RingBuffer<T>
{
    private readonly T[] items;
    private int next;
    public int Count { get; private set; }
    public RingBuffer(int capacity) { items = new T[capacity]; }

    public void Push(T item)
    {
        items[next] = item;
        next = (next + 1) % items.Length;
        if (Count < items.Length) Count++;
    }

    // buffer[0] is the most recent item.
    public T this[int age]
    {
        get
        {
            if (age < 0 || age >= Count) throw new ArgumentOutOfRangeException(nameof(age));
            int index = (next - 1 - age + items.Length * 2) % items.Length;
            return items[index];
        }
    }
}

class Program
{
    static void Check(bool ok, string what) => Console.WriteLine($"{(ok ? "ok  " : "FAIL")} {what}");

    static void Main()
    {
        int a = 7; int b = 2; float c = a / b; float d = (float)a / b;
        Console.WriteLine($"{c} {d}");

        var h = new ShieldedHealth(100, 30);
        h.TakeDamage(20, fire: false);
        Check(h.Shield == 10 && h.Current == 100, "shield absorbs physical damage");
        h.TakeDamage(25, fire: false);
        Check(h.Shield == 0 && h.Current == 85, "overflow goes to health");
        var f = new ShieldedHealth(100, 30);
        f.TakeDamage(20, fire: true);
        Check(f.Shield == 30 && f.Current == 80, "fire ignores the shield");

        var ring = new RingBuffer<string>(3);
        foreach (string s in new[] { "a", "b", "c", "d" }) ring.Push(s);
        Check(ring.Count == 3 && ring[0] == "d" && ring[2] == "b", "ring keeps the newest three");
    }
}
// Expected output:
// 3 3.5
// ok   shield absorbs physical damage
// ok   overflow goes to health
// ok   fire ignores the shield
// ok   ring keeps the newest three
```

## Chapter 3

1. and 3. See the listing below. For exercise 3, each running routine keeps a **stack** of iterators. When the top iterator yields another `IEnumerator`, push it; when an iterator finishes, pop it and continue with the one below.
2. In plain C#, the event holds a reference to the `HealthBar`, so the garbage collector cannot reclaim it and `Show` keeps being called: a memory leak and wasted work, but no crash. In Unity, `Show` would still run on the destroyed MonoBehaviour. Plain fields would still work, hiding the bug, but the first access to a Unity member such as `transform` or `gameObject` would throw `MissingReferenceException`.
4. Use a `for` loop of `await Awaitable.WaitForSecondsAsync(0.2f, destroyCancellationToken)` calls inside the same `try`/`catch (OperationCanceledException)` as the main wait. To support restarting, keep a `CancellationTokenSource` field, cancel the previous one at the start of `ActivateAsync`, and link a new one to `destroyCancellationToken` with `CancellationTokenSource.CreateLinkedTokenSource`.
5. Add `Returning` with a timer. *Chase* goes to *Returning* (not *Patrol*) when the player is beyond the lose range. *Returning* counts down two seconds, then goes to *Patrol*; it goes back to *Chase* if the player comes within sight range. *Stunned* exits as before. Draw it as four boxes with labelled arrows; every arrow should be a condition you can test.

```csharp
// Plain C# (C# 9). Compiled and run.
using System;
using System.Collections;
using System.Collections.Generic;

public class Timer
{
    public event Action Finished;
    private float left;
    private bool running;

    public void Start(float seconds) { left = seconds; running = true; }

    public void Tick(float dt)
    {
        if (!running) return;
        left -= dt;
        if (left <= 0f) { running = false; Finished?.Invoke(); }
    }
}

public class NestingScheduler
{
    private readonly List<Stack<IEnumerator>> routines = new List<Stack<IEnumerator>>();

    public void Start(IEnumerator routine)
    {
        var stack = new Stack<IEnumerator>();
        stack.Push(routine);
        routines.Add(stack);
    }

    public void Tick()
    {
        for (int i = routines.Count - 1; i >= 0; i--)
        {
            var stack = routines[i];
            while (stack.Count > 0)
            {
                IEnumerator top = stack.Peek();
                if (!top.MoveNext()) { stack.Pop(); continue; }        // finished: resume the caller
                if (top.Current is IEnumerator inner) { stack.Push(inner); continue; }
                break;                                                 // yielded null: wait a frame
            }
            if (stack.Count == 0) routines.RemoveAt(i);
        }
    }
}

class Program
{
    static IEnumerator Inner()
    {
        Console.WriteLine("  inner step 1");
        yield return null;
        Console.WriteLine("  inner step 2");
    }

    static IEnumerator Outer()
    {
        Console.WriteLine("outer before");
        yield return Inner();
        Console.WriteLine("outer after");
    }

    static void Main()
    {
        var timer = new Timer();
        int fired = 0;
        timer.Finished += () => fired++;
        timer.Start(0.5f);
        for (int i = 0; i < 60; i++) timer.Tick(1f / 60f);
        Console.WriteLine($"timer fired {fired} time(s)");

        var s = new NestingScheduler();
        s.Start(Outer());
        for (int frame = 1; frame <= 3; frame++) { Console.WriteLine($"frame {frame}"); s.Tick(); }
    }
}
// Expected output:
// timer fired 1 time(s)
// frame 1
// outer before
//   inner step 1
// frame 2
//   inner step 2
// outer after
// frame 3
```

## Chapter 4

1. The eye's **local** position stays at (0, 0, 0.5) because it is relative to the drone. Its **world** position changes as the drone rotates. The Inspector shows local values; read `transform.position` in code, or use the Inspector's Debug mode, to see world values.
2. Add `[SerializeField] private bool pingPong;` and an `int direction = 1;`. On arrival: if looping, `next = (next + 1) % waypoints.Length;` if ping-ponging, reverse `direction` when `next + direction` would leave the array, then `next += direction`.
3. Read the start in `Start` and compute `startPosition + Vector3.up * offset` each frame. Adding an offset to the current position each frame accumulates: the object drifts, and the bob grows or wanders with frame rate.
4. (a) A serialized field set in the Inspector: explicit and free, best for drones placed in the scene. (b) A spawner passing the player to each drone through an `Init(Transform player)` method: best for spawned drones. (c) `GameObject.FindWithTag("Player")` in `Start`: works but depends on a tag and searches the scene. Prefer (a) for placed objects and (b) for spawned ones.
5. Two hundred scene-wide searches every frame waste time for an answer that never changes. Give each ember a reference when it is spawned, or better, have embers raise a `Collected` event (as in Chapter 8) that the score manager subscribes to, so embers do not need to know about the manager at all.

## Chapter 5

1. You should see `Awake`, `OnEnable` and `Start` once, then repeating `FixedUpdate` (sometimes zero, sometimes several per frame), `Update` and `LateUpdate`. Disabling the component calls `OnDisable`; re-enabling calls `OnEnable` but not `Start` again. Deactivating and reactivating the object does the same. Stopping Play mode calls `OnApplicationQuit`, then `OnDisable` and `OnDestroy`.
2. Each 0.25 s frame is capped at 0.1 s, so every frame runs exactly five fixed steps and game time advances 0.1 s per frame. The game loses 0.15 s per frame and runs at 40 percent of real speed: it goes into slow motion rather than trying to catch up.
3. The order of `Update` between objects is not guaranteed, so sometimes the camera updates before the player and frames the player's old position. Move the camera in `LateUpdate`, which runs after every `Update`, or let Cinemachine handle it.
4. Collision and trigger messages are delivered even to disabled scripts. Either check `if (!enabled) return;` at the top of `OnCollisionEnter`, or split contact damage into its own component so freezing movement and disabling damage are separate switches.
5. Mobile operating systems can kill a backgrounded app without calling `OnApplicationQuit`. Save after important events, such as finishing a round, and in `OnApplicationPause(true)`.

## Chapter 6

1. Yes. A variant inherits every property of its base that it has not overridden, including new components and children added to the base.
2. Subscribe to each ember's `Collected` event; in the handler, start a coroutine that waits `respawnDelay` seconds, picks a new point with `SpawnPoints.Scatter(rng, 1, ...)` while keeping clear of the player's current position, and calls `ember.Respawn(position)`.
3. Add an `edgeMargin` parameter and sample within `halfSize - edgeMargin`: `(float)(rng.NextDouble() * 2 - 1) * (halfSize - edgeMargin)`. Add a check to the test program that every point has `|x|` and `|y|` at most `halfSize - edgeMargin`.
4. Loading MainMenu creates a second `MusicPlayer`. In its `Awake`, `Instance` is already the first player, which is not `this`, so the copy destroys itself and returns before calling `DontDestroyOnLoad`. The original keeps playing without a break.
5. One design: scene 0, *Bootstrap*, holds the audio manager, the settings and save services, and a `SceneFlow` component. Its `Start` loads *MainMenu* additively. *Play* unloads *MainMenu* and loads *Game* additively; *Main menu* does the reverse. Persistent services are created once, by construction, and need no `DontDestroyOnLoad` guards.

## Chapter 7

1. Mouse delta is in pixels moved since the last frame, so it must **not** be multiplied by `Time.deltaTime`. The right stick reports a position from -1 to 1 on each axis, a rate, so multiply it by a turn speed and `Time.deltaTime`. Mixing them up makes mouse look depend on frame rate.
2. See the first part of the listing below.
3. With *Hold* as the action's interaction, `performed` fires once the button has been held for 0.3 s. To support both, add *Tap* and *Hold* interactions to the binding and check which one fired in the callback: `if (context.interaction is HoldInteraction) ChargedDash(); else Dash();` (`HoldInteraction` is in `UnityEngine.InputSystem.Interactions`).
4. `InputSystem.actions.FindActionMap("Player").Disable();` and `InputSystem.actions.FindActionMap("UI").Enable();` when the menu opens, and the reverse when it closes. With a `PlayerInput` component, `SwitchCurrentActionMap("UI")` does both.
5. The Input System does not allow rebinding an enabled action and reports an error. Disabling it also stops the key the player presses to choose the new binding from triggering the action in gameplay at the same moment.

## Chapter 8

1. A sketch of the controller:

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using UnityEngine;

namespace EmberRun
{
    [RequireComponent(typeof(Rigidbody))]
    public class DroneController : MonoBehaviour
    {
        [SerializeField] private DroneConfig config;
        [SerializeField] private Transform[] waypoints;
        [SerializeField] private Transform player;
        private Rigidbody body;
        private DroneBrain brain;
        private int next;

        private void Awake()
        {
            body = GetComponent<Rigidbody>();
            body.isKinematic = true;
            body.interpolation = RigidbodyInterpolation.Interpolate;
            brain = new DroneBrain();
        }

        public void Init(Transform playerTarget, Transform[] route) { player = playerTarget; waypoints = route; }

        public void Stun(float seconds) => brain.Stun(seconds);

        private void FixedUpdate()
        {
            float distance = Vector3.Distance(body.position, player.position);
            brain.Tick(Time.fixedDeltaTime, distance);

            Vector3 goal = body.position;
            float speed = 0f;
            if (brain.State == DroneState.Chase) { goal = player.position; speed = config.ChaseSpeed; }
            else if (brain.State == DroneState.Patrol && waypoints.Length > 0)
            {
                goal = waypoints[next].position;
                speed = config.PatrolSpeed;
                if (Vector3.Distance(body.position, goal) < 0.2f) next = (next + 1) % waypoints.Length;
            }
            goal.y = body.position.y;
            body.MovePosition(Vector3.MoveTowards(body.position, goal, speed * Time.fixedDeltaTime));
        }
    }
}
```

   A fuller version passes the config's sight and lose ranges into the brain instead of using its constants. To use Chapter 14's `DroneSwarm`, move the body of `FixedUpdate` into a public `Think(Vector3 target, float dt)` method and have the swarm call it from `FixedUpdate`.
2. Setting only the position leaves the Rigidbody's downward velocity in place, so the player keeps falling from the respawn point, possibly through the floor. Set `body.position` (or call `body.MovePosition`) and `body.linearVelocity = Vector3.zero`.
3. Change the first check to `if (now - pressedAt > bufferWindow && now >= readyAt) return false;` paired with storing presses made during cooldown. In practice that accepts any press during the cooldown and fires the moment it ends. With the chapter's test times, the press at 0.30 now fires at 0.80. The dash becomes easier to trigger, but players may get dashes they no longer wanted; a short buffer measured from the press is the usual compromise.
4. Before dashing, `Physics.SphereCast(body.position, radius, dashDirection, out RaycastHit hit, dashSpeed * dashDuration, wallMask)`; if it hits, shorten `dashTimeLeft` to `hit.distance / dashSpeed`.
5. Each ember receives its own `OnTriggerEnter`, so there are two calls, one per ember, plus calls to any `OnTriggerEnter` on the player's own scripts. The `taken` flag still matters because the player might have two colliders, which would give each ember two calls in the same step.

## Chapter 9

1. Look for: labels spread across the top with flexbox, the timer turning red under ten seconds, and the label text not rebuilding every frame.
2. Give the lives container three child elements with a lantern background image; on each change, set `child.style.display = i < lives ? DisplayStyle.Flex : DisplayStyle.None` for each index `i`.
3. A UI Document rebuilds its visual tree when it is enabled. References taken in `Awake` would point at the old, discarded elements after a disable and re-enable, and every update would silently change elements nobody can see.
4. Show the panel and set `Time.timeScale = 0f` on pause; reverse on resume. When leaving the scene, through *Restart* or *Main menu*, restore `Time.timeScale = 1f`, re-enable the *Player* action map, and set `AudioListener.pause = false` if you paused audio.
5. Add classes such as `.text-large` to the root element and write rules like `.text-large .hud-value { font-size: 52px; }`. Switching sizes is then `root.EnableInClassList("text-large", true)`.

## Chapter 10

1. Use one *Locomotion* state holding the 1D blend tree (Idle to Run by `Speed`) and a *Dash* state. *Locomotion* to *Dash* (on the `Dash` trigger) should have no exit time; *Dash* back to *Locomotion* should have exit time, so the dash clip finishes.
2. Add an event on each frame where a foot lands, calling a method such as `Footstep()` on a component on the Animator's GameObject, which calls `SfxPlayer.Play()`.
3. Each of four clips should come up a quarter of the time. See the second part of the listing below.
4. Set the hum source's `pitch` and `volume` in `Update` from the drone's speed, for example `pitch = Mathf.Lerp(0.9f, 1.3f, speed / maxSpeed)`, and raise the volume in the *Chase* state.
5. Create a snapshot named *Paused* with a Lowpass effect on Music, keep a reference to it and to the normal snapshot, and call `pausedSnapshot.TransitionTo(0.3f)`. Set the mixer's **Update Mode** to *Unscaled Time* so the transition still runs while `timeScale` is zero.

## Chapter 11

1. Look for: drone scripts with no tuning numbers of their own, and Drone Fast's prefab overrides replaced by a reference to the *Drone Fast* asset.
2. Give `DifficultyConfig` (or the spawner) the arena size and spacing, and in `OnValidate` call `SpawnPoints.Scatter` with a few fixed seeds; warn if any seed places fewer than `EmberCount` embers.
3. After stopping, the asset keeps the changed value. With `config = Instantiate(config);` in `Awake`, changes affect only the in-memory copy, and the asset is untouched.
4. See the third part of the listing below.
5. Do not rely on the asset's own lifecycle: ScriptableObject `OnEnable` may not run again between Play sessions when domain reload is disabled. Have the code that starts a round set the score to zero explicitly, and mark the runtime value `[System.NonSerialized]` so it is never saved into the asset.

```csharp
// Plain C# (C# 9). Compiled and run.
using System;
using System.Collections.Generic;

class Program
{
    static float RadialCurved(float length, float dead = 0.2f, float max = 0.95f)
    {
        if (length < dead) return 0f;
        float scaled = Math.Clamp((length - dead) / (max - dead), 0f, 1f);
        return scaled * scaled;
    }

    class NoRepeatPicker
    {
        private readonly Random rng; private int last = -1;
        public NoRepeatPicker(int seed) { rng = new Random(seed); }
        public int Next(int count)
        {
            int pick = rng.Next(count - 1);
            if (pick >= last && last >= 0) pick++;
            last = pick;
            return pick;
        }
    }

    static int DronesLinear(List<(float at, int count)> steps, float t)
    {
        if (t <= steps[0].at) return steps[0].count;
        for (int i = 1; i < steps.Count; i++)
        {
            if (t < steps[i].at)
            {
                var (a, b) = (steps[i - 1], steps[i]);
                float k = (t - a.at) / (b.at - a.at);
                return (int)Math.Floor(a.count + (b.count - a.count) * k);
            }
        }
        return steps[steps.Count - 1].count;
    }

    static void Main()
    {
        foreach (float len in new[] { 0.3f, 0.6f, 0.9f })
            Console.WriteLine($"stick {len:0.0} -> {RadialCurved(len):0.00}");

        var picker = new NoRepeatPicker(11);
        var counts = new int[4];
        for (int i = 0; i < 100000; i++) counts[picker.Next(4)]++;
        bool fair = Array.TrueForAll(counts, c => Math.Abs(c - 25000) < 1000);
        Console.WriteLine($"each clip within 1 percentage point of 25%: {fair}");

        var waves = new List<(float, int)> { (0f, 2), (30f, 3), (60f, 5) };
        foreach (float t in new[] { 15f, 45f, 59f, 90f })
            Console.WriteLine($"t={t}: {DronesLinear(waves, t)}");
    }
}
// Expected output:
// stick 0.3 -> 0.02
// stick 0.6 -> 0.28
// stick 0.9 -> 0.87
// each clip within 1 percentage point of 25%: True
// t=15: 2
// t=45: 4
// t=59: 4
// t=90: 5
```

## Chapter 12

1. Look for: values loaded in `Start` (mixer parameters cannot be set reliably in `Awake`) and saved when changed.
2. A dictionary would be convenient, but `JsonUtility` cannot serialize one.

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
// Add this method inside the SaveData class from Section 12.3.
public DifficultyRecord RecordFor(string difficulty)
{
    foreach (DifficultyRecord r in records)
        if (r.difficulty == difficulty) return r;
    var created = new DifficultyRecord { difficulty = difficulty };
    records.Add(created);
    return created;
}
```

3. A leftover `.tmp` file is harmless. The next `Write` overwrites it with `File.WriteAllText`, which creates or truncates the file, then replaces the main file as usual. `TryRead` never looks at `.tmp`. Add a test that creates a stray `save.json.tmp` with garbage before calling `Write`, and checks the result reads back correctly.
4. In `Migrate`, when `version < 3`: `bestClearSeconds = record.bestEmbers == needed ? roundSeconds - record.bestTimeLeft : -1` (with -1 meaning "never cleared"). The old save does not record how long the round was, so you need each difficulty's round length at the time of version 2, from the config assets or from constants recorded in the migration code. Old rounds' lengths must never change silently, or migrated times will be wrong.
5. Use `OnApplicationFocus(bool hasFocus)` and save when `hasFocus` is false. Keep a `dirty` flag set whenever the data changes and cleared after saving, and save only when it is set, so quitting right after alt-tabbing does not write the file twice.

## Chapter 13

1. Look for: one smooth collider outline around the ground instead of one box per tile, and the hazard tilemap's collider set as a trigger with its own layer.
2. See the first part of the listing below.
3. Replace the capsule's mesh, keep its Capsule Collider, and size the collider to the model. Set the model's Rig to *Humanoid* so it can use shared animations.
4. Baked lighting usually lowers rendering cost a great deal, because light and shadows from static objects become texture lookups. Compare the Stats overlay's frame time and batch counts before and after; on a simple arena the difference may be small on a desktop and larger on mobile.
5. In `DroneContact.OnCollisionEnter`, right after applying the knockback impulse, call `impulseSource.GenerateImpulse()` on a `CinemachineImpulseSource` on the drone.

```csharp
// Plain C# (C# 9). Compiled and run.
using System;

public class DoubleJumpRules
{
    public float CoyoteTime = 0.1f, BufferTime = 0.1f;
    public int AirJumps = 1;
    private float lastGroundedAt = float.NegativeInfinity, lastPressedAt = float.NegativeInfinity;
    private int airJumpsLeft;

    public void ReportGrounded(float now) { lastGroundedAt = now; airJumpsLeft = AirJumps; }
    public void ReportPressed(float now) => lastPressedAt = now;

    public bool ShouldJump(float now)
    {
        if (now - lastPressedAt > BufferTime) return false;
        bool grounded = now - lastGroundedAt <= CoyoteTime;
        if (!grounded && airJumpsLeft == 0) return false;
        if (!grounded) airJumpsLeft--;
        lastPressedAt = float.NegativeInfinity;
        lastGroundedAt = float.NegativeInfinity;
        return true;
    }
}

public enum RoundState { Playing, Won, Lost }

public class TinyRound
{
    public RoundState State = RoundState.Playing;
    public float TimeLeft; public int Embers, Needed;
    public void CollectEmber() { if (State != RoundState.Playing) return; if (++Embers >= Needed) State = RoundState.Won; }
    public void Tick(float dt) { if (State != RoundState.Playing) return; TimeLeft = Math.Max(0, TimeLeft - dt); if (TimeLeft == 0) State = RoundState.Lost; }
}

class Program
{
    static void Main()
    {
        var j = new DoubleJumpRules();
        j.ReportGrounded(0f);
        j.ReportPressed(0f);   Console.WriteLine($"ground jump: {j.ShouldJump(0f)}");
        j.ReportPressed(0.5f); Console.WriteLine($"air jump: {j.ShouldJump(0.5f)}");
        j.ReportPressed(0.7f); Console.WriteLine($"third jump: {j.ShouldJump(0.7f)}");
        j.ReportGrounded(1.0f);
        j.ReportPressed(1.6f); Console.WriteLine($"air jump after landing again: {j.ShouldJump(1.6f)}");

        // Chapter 15, exercise 3: physics callbacks run before Update, so the ember is collected
        // before the clock ticks in the same frame. Keeping that order makes the player win the tie.
        var r = new TinyRound { TimeLeft = 0.01f, Needed = 1 };
        r.CollectEmber();
        r.Tick(1f / 60f);
        Console.WriteLine($"last ember on the final frame: {r.State}");
    }
}
// Expected output:
// ground jump: True
// air jump: True
// third jump: False
// air jump after landing again: True
// last ember on the final frame: Won
```

## Chapter 14

1. Typical findings in a small game: rendering (camera render and shadows), physics, and your own scripts, often UI text updates. In the worst frames, look for GC collection, scene loading or shader compilation.
2. The usual winners are string building for UI, `Instantiate` during play, and LINQ or temporary lists in `Update`.
3. The same spark would sit in the inactive stack twice, so two later `Get` calls would return the same object, and two "different" effects would fight over one spark. Track released objects in a `HashSet<T>` and throw on a double release. `ObjectPool`'s `collectionCheck` searches the pool on every release, which costs time proportional to the pool's size, so it is meant for catching bugs during development.
4. `Created` always equals the largest number of sparks alive at once during the run, because a new object is created only when every existing one is in use.
5. Results vary by machine. At 2,000 objects, removing 2,000 per-object `Update` calls is usually measurable, often a fraction of a millisecond to a millisecond or more on mobile; at 50 the difference is lost in the noise. That is why the change is worth making only when the Profiler shows a need.

## Chapter 15

1. Look for: the *Player* map re-enabled in `GameController.Start` with `InputSystem.actions.FindActionMap("Player").Enable()`, and no menus left visible after restarting.
2. Use scaled time, so pausing during the countdown pauses it too. Make sure `Time.timeScale` is 1 when the scene starts; the controller's `OnDisable` restores it, but setting it explicitly at start-up is safer.
3. The listing under Chapter 13 shows the case. Unity runs physics callbacks, including `OnTriggerEnter`, before `Update` in each frame, so the ember is collected before the clock ticks and the player wins. Keep `rules.Tick` in `Update` and write the test so a future refactor that moves it cannot silently change the outcome.
4. Web builds are usually smaller after compression; the largest contributors are typically textures and audio. The editor log's build report lists assets by size.
5. Common first findings: the controls need explaining on screen, the first round is too hard, and players want a restart key. Each is a good change for version 1.1.
