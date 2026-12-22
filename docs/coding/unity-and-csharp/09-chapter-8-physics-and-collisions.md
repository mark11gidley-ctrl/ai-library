# Chapter 8: Physics and collisions


Unity's 3D physics runs on NVIDIA PhysX and its 2D physics on Box2D. Both simulate rigid bodies that fall, bounce, collide and push each other, and both tell your scripts when things touch. This chapter covers the 3D side; Chapter 13 shows what changes in 2D. By the end, Ember Run's player moves and dashes with physics, collects embers, and gets knocked about by drones.

## 8.1 Rigidbodies and colliders

Two components make an object physical:

- A **collider** gives it a shape for collisions. Use primitive colliders (Box, Sphere, Capsule) whenever you can: they are fast and robust. A **Mesh Collider** follows a mesh exactly and suits static level geometry; on a moving object it must be marked *Convex*.
- A **Rigidbody** makes it move under physics: gravity, forces, collisions. An object with a collider but no Rigidbody is **static**: walls and floors that never move.

A Rigidbody can be **dynamic** (moved by forces and collisions) or **kinematic** (`isKinematic = true`), which ignores forces and is moved only by your code, while still pushing dynamic bodies out of its way. Moving platforms and scripted enemies are often kinematic.

Important Rigidbody settings:

| Setting | What it does |
| --- | --- |
| **Mass** | Kilograms. Only relative masses matter for collisions |
| **Linear Damping**, **Angular Damping** | Slow motion over time, like air resistance. Called Drag and Angular Drag before Unity 6 |
| **Use Gravity** | Whether gravity applies |
| **Interpolate** | Smooths drawing between physics steps (Chapter 5). Turn it on for the player and anything the camera follows |
| **Collision Detection** | *Discrete* is cheapest. *Continuous* modes stop fast objects tunnelling through thin walls |
| **Constraints** | Freeze movement or rotation on chosen axes. Freeze X and Z rotation on a character so it never topples |

In Unity 6 the velocity property is `Rigidbody.linearVelocity`; older tutorials use `velocity` ([Unity, 2026i](https://docs.unity.com/en-us/engine/6000.7/script-reference/unityengine/rigidbody/linearvelocity)).

## 8.2 Moving physics objects correctly

Once an object has a dynamic Rigidbody, physics owns its position. Setting `transform.position` directly teleports it and fights the simulation. Instead, use one of:

| Approach | Use for |
| --- | --- |
| `AddForce(f, ForceMode.Force)` | Continuous pushes, such as thrusters, applied every `FixedUpdate` |
| `AddForce(f, ForceMode.Impulse)` | Instant kicks, such as explosions, jumps and knockback |
| `ForceMode.Acceleration`, `ForceMode.VelocityChange` | The same, ignoring mass |
| Setting `linearVelocity` | Responsive character control, where you want exact speeds |
| `MovePosition`, `MoveRotation` | Kinematic bodies, moved along a path you compute |

Do this in `FixedUpdate`. An `AddForce(..., ForceMode.Force)` in `Update` would be applied more times per physics step on a fast machine than on a slow one.

## 8.3 Dash with a buffer and a cooldown

Ember Run's dash has two rules that make it feel good. A **cooldown** stops it being spammed. An **input buffer** remembers a press for a short window, so a player who presses dash a fraction of a second before the cooldown ends still gets their dash instead of a dropped input. The rules are pure logic, so they live in a plain C# class:

```csharp
// Plain C# (C# 9). Compiled and run.
using System;

public class DashGate
{
    private readonly float bufferWindow;
    private readonly float cooldown;
    private float pressedAt = float.NegativeInfinity;
    private float readyAt;

    public DashGate(float bufferWindow, float cooldown)
    {
        this.bufferWindow = bufferWindow;
        this.cooldown = cooldown;
    }

    public void Press(float now) => pressedAt = now;

    // Call once per physics step. True means "dash now".
    public bool TryConsume(float now)
    {
        if (now - pressedAt > bufferWindow) return false;   // no recent press
        if (now < readyAt) return false;                    // still cooling down; keep the press buffered
        pressedAt = float.NegativeInfinity;
        readyAt = now + cooldown;
        return true;
    }
}

class Program
{
    static void Main()
    {
        var gate = new DashGate(bufferWindow: 0.12f, cooldown: 0.8f);
        void Step(float t) { if (gate.TryConsume(t)) Console.WriteLine($"dash at {t:0.00}"); }

        gate.Press(0.00f); Step(0.00f);          // dashes immediately
        gate.Press(0.30f); Step(0.30f);          // cooling down: dropped once the buffer expires
        Step(0.40f); Step(0.50f);
        gate.Press(0.72f);                       // pressed 0.08 s before the cooldown ends
        Step(0.74f); Step(0.78f); Step(0.80f);   // buffered press fires at 0.80
        gate.Press(1.70f); Step(1.70f);
    }
}
// Expected output:
// dash at 0.00
// dash at 0.80
// dash at 1.70
```

The motor component turns input into velocity. It accelerates towards the desired speed rather than snapping to it, which gives a slight weight to the movement, and moves relative to the camera so "up" on the stick always means "away from the camera":

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using UnityEngine;

namespace EmberRun
{
    [RequireComponent(typeof(Rigidbody))]
    public class PlayerMotor : MonoBehaviour
    {
        [SerializeField] private PlayerInputReader input;
        [SerializeField] private Transform cameraTransform;
        [SerializeField] private float maxSpeed = 6f;
        [SerializeField] private float acceleration = 40f;
        [SerializeField] private float dashSpeed = 16f;
        [SerializeField] private float dashDuration = 0.15f;
        [SerializeField] private float dashCooldown = 0.8f;
        [SerializeField] private float dashBuffer = 0.12f;

        private Rigidbody body;
        private DashGate dashGate;
        private Vector3 dashDirection;
        private float dashTimeLeft;

        public bool IsDashing => dashTimeLeft > 0f;

        private void Awake()
        {
            body = GetComponent<Rigidbody>();
            body.interpolation = RigidbodyInterpolation.Interpolate;
            body.constraints = RigidbodyConstraints.FreezeRotation;
            dashGate = new DashGate(dashBuffer, dashCooldown);
        }

        private void OnEnable()  => input.DashPressed += OnDashPressed;
        private void OnDisable() => input.DashPressed -= OnDashPressed;

        private void OnDashPressed() => dashGate.Press(Time.time);   // recorded in Update...

        private void FixedUpdate()                                     // ...consumed here
        {
            Vector3 wish = CameraRelative(input.Move);

            if (dashGate.TryConsume(Time.time))
            {
                dashDirection = wish.sqrMagnitude > 0.01f ? wish.normalized : transform.forward;
                dashTimeLeft = dashDuration;
            }

            Vector3 velocity = body.linearVelocity;
            Vector3 horizontal = new Vector3(velocity.x, 0f, velocity.z);

            if (IsDashing)
            {
                horizontal = dashDirection * dashSpeed;
                dashTimeLeft -= Time.fixedDeltaTime;
            }
            else
            {
                horizontal = Vector3.MoveTowards(horizontal, wish * maxSpeed,
                                                 acceleration * Time.fixedDeltaTime);
            }

            body.linearVelocity = new Vector3(horizontal.x, velocity.y, horizontal.z);   // keep gravity's y

            if (horizontal.sqrMagnitude > 0.01f)
                body.MoveRotation(Quaternion.LookRotation(horizontal, Vector3.up));
        }

        private Vector3 CameraRelative(Vector2 stick)
        {
            Vector3 forward = cameraTransform.forward;
            forward.y = 0f;
            forward.Normalize();
            Vector3 right = new Vector3(forward.z, 0f, -forward.x);
            return Vector3.ClampMagnitude(forward * stick.y + right * stick.x, 1f);
        }
    }
}
```

Inside `FixedUpdate`, `Time.time` returns the time of the current physics step, so the gate sees consistent times. Set the player's Rigidbody mass to 1 and give the arena floor a Box Collider.

## 8.4 Collisions and triggers

When colliders touch, physics can respond in two ways.

- **Collisions** are solid: objects bounce off and push each other. Unity calls `OnCollisionEnter`, `OnCollisionStay` and `OnCollisionExit` with a `Collision` argument describing the contact points, the relative velocity and the other object.
- **Triggers** are not solid. A collider with **Is Trigger** ticked lets things pass through and calls `OnTriggerEnter`, `OnTriggerStay` and `OnTriggerExit` with the other `Collider`. Use triggers for pickups, checkpoints, damage zones and detection areas.

For any of these messages to arrive, **at least one of the two objects must have a Rigidbody** (kinematic is fine). Two static colliders never report contacts, because physics assumes static things never meet. This is the most common reason a trigger "does nothing".

Embers are triggers:

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using System;
using UnityEngine;

namespace EmberRun
{
    [RequireComponent(typeof(Collider))]
    public class Ember : MonoBehaviour
    {
        public event Action<Ember> Collected;
        private bool taken;

        private void Reset()
        {
            GetComponent<Collider>().isTrigger = true;   // Reset runs when the component is first added
        }

        private void OnTriggerEnter(Collider other)
        {
            if (taken || !other.CompareTag("Player")) return;
            taken = true;
            Collected?.Invoke(this);
            gameObject.SetActive(false);
        }

        public void Respawn(Vector3 position)
        {
            transform.position = position;
            taken = false;
            gameObject.SetActive(true);
        }
    }
}
```

The `taken` flag matters: a player with two colliders, or two physics steps in one frame, could otherwise collect the same ember twice before it disappears. `CompareTag` is the efficient way to test a tag; `other.tag == "Player"` allocates a string.

The drones use collisions. A drone hitting the player knocks them back; a dashing player hitting a drone stuns it instead:

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using UnityEngine;

namespace EmberRun
{
    public class DroneContact : MonoBehaviour
    {
        [SerializeField] private float knockbackImpulse = 9f;
        [SerializeField] private float stunSeconds = 2f;
        [SerializeField] private DroneController drone;

        private void OnCollisionEnter(Collision collision)
        {
            Rigidbody other = collision.rigidbody;
            if (other == null || !other.TryGetComponent(out PlayerMotor player)) return;

            if (player.IsDashing)
            {
                drone.Stun(stunSeconds);
                return;
            }

            Vector3 away = other.position - transform.position;
            away.y = 0f;
            other.AddForce(away.normalized * knockbackImpulse + Vector3.up * 2f, ForceMode.Impulse);
        }
    }
}
```

`collision.rigidbody` is the other object's Rigidbody (or `null`), which is where the player's components live even if the collider that touched is on a child object. `DroneController` is the drone's MonoBehaviour that owns a `DroneBrain` from Chapter 3 and moves a kinematic Rigidbody with `MovePosition`; the chapter's exercises ask you to write it.

## 8.5 Layers and the collision matrix

Not everything should collide with everything. Drones should hit the player but not each other; embers should be detected only by the player. Put objects on **layers** (set in the top right of the Inspector, defined in **Tags and Layers**), then untick pairs in **Edit > Project Settings > Physics > Layer Collision Matrix**. Physics skips unticked pairs entirely, which is both correct and fast.

For Ember Run, create layers `Player`, `Drone`, `Pickup` and `Ground`, and untick *Drone–Drone*, *Pickup–Drone*, *Pickup–Ground* and *Pickup–Pickup*.

## 8.6 Asking the physics world questions

You can query the physics world without waiting for collisions:

| Query | Answers |
| --- | --- |
| `Physics.Raycast` | Does a ray hit anything, and where? |
| `Physics.SphereCast`, `CapsuleCast`, `BoxCast` | Would a moving shape hit anything? |
| `Physics.OverlapSphere`, `OverlapBox`, `OverlapCapsule` | What colliders are inside this shape now? |

All of them take a **layer mask** to limit what they consider, and a `QueryTriggerInteraction` to say whether triggers count. Here is a ground check and an ember magnet power-up that pulls nearby embers in:

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using UnityEngine;

namespace EmberRun
{
    public class PlayerSenses : MonoBehaviour
    {
        [SerializeField] private LayerMask groundMask;
        [SerializeField] private LayerMask pickupMask;
        [SerializeField] private float magnetRadius = 4f;
        [SerializeField] private float magnetSpeed = 10f;
        [SerializeField] private bool magnetActive;

        private readonly Collider[] nearby = new Collider[16];   // reused: no allocation per query

        public bool IsGrounded { get; private set; }

        private void FixedUpdate()
        {
            Vector3 origin = transform.position + Vector3.up * 0.1f;
            IsGrounded = Physics.Raycast(origin, Vector3.down, out RaycastHit hit, 0.3f,
                                         groundMask, QueryTriggerInteraction.Ignore);
            Debug.DrawRay(origin, Vector3.down * 0.3f, IsGrounded ? Color.green : Color.red);

            if (!magnetActive) return;
            int count = Physics.OverlapSphereNonAlloc(transform.position, magnetRadius, nearby,
                                                      pickupMask, QueryTriggerInteraction.Collide);
            for (int i = 0; i < count; i++)
            {
                Transform ember = nearby[i].transform;
                ember.position = Vector3.MoveTowards(ember.position, transform.position,
                                                     magnetSpeed * Time.fixedDeltaTime);
            }
        }
    }
}
```

`OverlapSphereNonAlloc` fills an array you supply instead of returning a new one, so it produces no garbage ([Unity, 2026j](https://docs.unity.com/en-us/engine/6000.7/script-reference/unityengine/physics/overlapspherenonalloc)). If the array fills up, extra colliders are silently ignored, so size it for the worst case. Moving the embers' transforms directly is acceptable here because embers have no Rigidbody; they are static triggers being repositioned.

A `LayerMask` field shows as a multi-select dropdown in the Inspector. In code, a mask for one layer is `1 << LayerMask.NameToLayer("Ground")`, or `LayerMask.GetMask("Ground", "Drone")` for several.

## 8.7 Physics materials, character controllers and joints

A **Physics Material** asset (`PhysicsMaterial` in code; `PhysicMaterial` before Unity 6) sets friction and bounciness on a collider. Give the drones a bouncy material and the arena's walls a frictionless one so the player slides along them instead of sticking.

The **Character Controller** component is an alternative to a Rigidbody for characters. It moves with `controller.Move(delta)`, slides along walls and climbs steps and slopes, but does not respond to forces; you write gravity and pushes yourself. Choose it when you want precise, non-physical control of a walking character, as in many first- and third-person games. Choose a Rigidbody, as Ember Run does, when the character should be knocked about by the world.

**Joints** (Hinge, Spring, Fixed, Configurable) connect Rigidbodies: doors on hinges, chains, ragdolls. They are beyond this book's scope; the Unity Manual's joint pages are a good next step.

## 8.8 Common physics problems

| Symptom | Likely cause | Fix |
| --- | --- | --- |
| Trigger or collision message never arrives | Neither object has a Rigidbody; or layers do not collide; or method name or signature misspelled | Add a kinematic Rigidbody; check the matrix; check `OnTriggerEnter(Collider other)` exactly |
| Fast object passes through walls | Discrete detection skips over thin colliders | Continuous collision detection; thicker colliders |
| Character jitters on camera | No interpolation, or camera moved in `Update` | Turn on Interpolate; move the camera in `LateUpdate` |
| Object behaves differently at different frame rates | Forces applied in `Update` | Move them to `FixedUpdate` |
| Everything feels floaty or heavy | World scale wrong | Model at real-world scale; 1 unit = 1 metre |

## 8.9 Exercises

1. Write `DroneController`: a kinematic Rigidbody that chases the player with `MovePosition` while its `DroneBrain` (Chapter 3) is in the *Chase* state, follows waypoints in *Patrol*, and stays still in *Stunned*.
2. Add a `KillZone`: a large trigger below the arena that, when the player enters, resets them to the start point and zeroes their velocity. Why must you set `linearVelocity` as well as the position?
3. Change `DashGate` so the buffer window is measured from the end of the cooldown instead of from the press. Is the dash easier or harder to use? Test both with the same press times.
4. Use `Physics.SphereCast` to stop the dash short of walls instead of slamming into them.
5. Two embers overlap and the player touches both in the same step. How many `OnTriggerEnter` calls happen, on which objects? Does Ember's `taken` flag still matter?
