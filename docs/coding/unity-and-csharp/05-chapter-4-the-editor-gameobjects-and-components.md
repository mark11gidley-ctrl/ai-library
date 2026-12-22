# Chapter 4: The editor, GameObjects and components


Everything in a Unity scene is a **GameObject**, and everything a GameObject does comes from its **components**. This chapter tours the editor, explains GameObjects, transforms and components, and shows how scripts find and talk to each other. By the end, Ember Run has an arena and a patrolling drone.

## 4.1 A tour of the editor

The default layout has six windows. You can drag them anywhere, and **Window > Layouts** restores the defaults.

| Window | What it shows | What you do there |
| --- | --- | --- |
| **Hierarchy** | Every GameObject in the open scenes, as a tree | Create, select, rename, parent and reorder objects |
| **Scene** | An editable 3D or 2D view of the scene | Move, rotate and scale objects; build levels |
| **Game** | The view through the game's camera | Play and test |
| **Inspector** | The components of the selected object or asset, with their settings | Change values; add and remove components |
| **Project** | Everything in the `Assets` folder | Organise, import and create assets |
| **Console** | Log messages, warnings and errors | Read `Debug.Log` output and fix errors |

Learn a few Scene view controls early: hold the right mouse button and use **W A S D** to fly; press **F** to frame the selected object; and use **W**, **E**, **R** and **T** to switch between the move, rotate, scale and rect tools. Hold **Ctrl** (Cmd on macOS) while dragging to snap.

**Play mode changes do not last.** While the game is playing, you can change anything in the Inspector, which is the fastest way to tune values. When you stop, every change made during Play mode is undone, because Unity restores the scene as it was. To keep a value you found, right-click the component header during Play mode, choose **Copy Component**, stop, then right-click again and choose **Paste Component Values**. Many people tint the editor during Play mode as a reminder: **Edit > Preferences > Colors > Playmode tint**.

## 4.2 GameObjects

A GameObject on its own does almost nothing. It has:

- a **name**, shown in the Hierarchy;
- an **active** flag. An inactive object and all its children are effectively switched off: not drawn, not simulated, and their scripts' `Update` methods are not called;
- a **tag**, one string label for quick identification, such as `Player`. Set tags in **Edit > Project Settings > Tags and Layers**;
- a **layer**, used by cameras to choose what to draw and by physics to choose what collides with what (Chapter 8);
- a **Transform** component, which every GameObject has and cannot remove;
- any number of other components.

Make an empty GameObject with **GameObject > Create Empty**. Empty objects are useful as folders in the Hierarchy and as pivot points.

## 4.3 Transforms and hierarchies

The **Transform** stores an object's position, rotation and scale, and its place in the hierarchy. If you drag one object onto another in the Hierarchy, it becomes a **child**, and its transform becomes relative to its parent: move the parent, and the child moves with it.

That gives every transform two sets of coordinates:

| Property | Meaning |
| --- | --- |
| `transform.position`, `rotation` | World space: relative to the scene origin |
| `transform.localPosition`, `localRotation`, `localScale` | Local space: relative to the parent |
| `transform.forward`, `right`, `up` | The object's own axes, as world-space unit vectors |

The Inspector shows local values. Rotations are stored as **quaternions** (`Quaternion`), which avoid the problems of storing three angles; the Inspector displays them as Euler angles for convenience. In code, build rotations with helpers such as `Quaternion.Euler(0, 90, 0)`, `Quaternion.LookRotation(direction)` and `Quaternion.RotateTowards(from, to, maxDegrees)` rather than editing quaternion components. The game programming fundamentals book explains vectors, matrices and quaternions properly; here you need only the habits:

- A **position** is a point; a **direction** is a vector you usually keep at length 1 (`.normalized`).
- `b - a` is the vector from `a` to `b`; its `.magnitude` is the distance.
- Multiply a direction by speed and by `Time.deltaTime` to move at a steady rate.

Unity's units are metres by convention, and the physics engine assumes it. A human-sized character should be about 1.8 units tall. Getting the scale wrong makes physics feel floaty or twitchy.

## 4.4 Components

Components give GameObjects their abilities. The cube you made in Chapter 1 has four:

- **Transform:** where it is.
- **Mesh Filter:** which mesh (shape) it has.
- **Mesh Renderer:** how to draw that mesh, with which materials.
- **Box Collider:** its shape for physics.

Add a **Rigidbody** and it falls under gravity. Add an **Audio Source** and it can play sounds. Add your own script and it does whatever you wrote. This is composition, introduced in Chapter 3: rather than a `Cube` class that knows how to be drawn, collide and fall, you combine small independent parts.

Design your own components the same way. Prefer several small scripts with one job each (`Mover`, `Health`, `ContactDamage`) over one `Player` script that does everything. Small components are easier to reuse, test and understand, and designers can combine them in new ways without asking a programmer.

## 4.5 Writing a component

A script component is a class that derives from `MonoBehaviour`. Here is the pattern this book uses for every component:

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using UnityEngine;

namespace EmberRun
{
    [DisallowMultipleComponent]
    public class DronePatrol : MonoBehaviour
    {
        [Header("Route")]
        [Tooltip("Points the drone visits in order, then loops.")]
        [SerializeField] private Transform[] waypoints;

        [Header("Movement")]
        [SerializeField, Min(0f)] private float speed = 3f;
        [SerializeField, Range(0f, 720f)] private float turnSpeed = 360f;
        [SerializeField, Min(0.01f)] private float arriveDistance = 0.1f;

        private int next;

        public float Speed => speed;

        private void Update()
        {
            if (waypoints == null || waypoints.Length == 0) return;

            Vector3 target = waypoints[next].position;
            Vector3 toTarget = target - transform.position;

            if (toTarget.magnitude <= arriveDistance)
            {
                next = (next + 1) % waypoints.Length;
                return;
            }

            transform.position = Vector3.MoveTowards(transform.position, target, speed * Time.deltaTime);
            Quaternion facing = Quaternion.LookRotation(toTarget.normalized, Vector3.up);
            transform.rotation = Quaternion.RotateTowards(transform.rotation, facing, turnSpeed * Time.deltaTime);
        }

        private void OnDrawGizmosSelected()
        {
            if (waypoints == null) return;
            Gizmos.color = Color.cyan;
            for (int i = 0; i < waypoints.Length; i++)
            {
                if (waypoints[i] == null) continue;
                Gizmos.DrawWireSphere(waypoints[i].position, 0.25f);
                Transform following = waypoints[(i + 1) % waypoints.Length];
                if (following != null) Gizmos.DrawLine(waypoints[i].position, following.position);
            }
        }
    }
}
```

The pattern's parts:

- **Private serialized fields.** `[SerializeField] private` shows the field in the Inspector without letting other scripts change it. Public fields also appear in the Inspector, but they let any script modify them, which makes bugs hard to trace. Expose read access through properties, as `Speed` does.
- **Inspector attributes.** `[Header]` groups fields, `[Tooltip]` explains them on hover, and `[Min]` and `[Range]` stop designers entering nonsense. `[DisallowMultipleComponent]` prevents adding two by mistake.
- **Defensive checks.** A designer might leave the waypoints empty. Return early rather than throwing an exception every frame.
- **Gizmos.** `OnDrawGizmosSelected` draws editor-only shapes when the object is selected, so the route is visible while you build the level. `OnDrawGizmos` draws them always.

Serialized values are stored in the scene or prefab, not in the script. The default in the code (`speed = 3f`) is used only when the component is first added or reset. If you later change the default in code, objects already in scenes keep their stored value. This catches people out: if a value refuses to change, check the Inspector.

**Try it.** In the `EmberRun` scene, create a flat cylinder or cube as the arena floor, about 20 by 20 units. Make a small sphere called `Drone`, and four empty objects named `Waypoint A` to `D` at the corners of a square. Add `DronePatrol` to the drone, set the array size to 4 and drag the waypoints in. Press Play.

## 4.6 Finding other components

Components constantly need each other. In order of preference:

1. **Serialized references.** Give the script a `[SerializeField] private Health health;` field and drag the object in. The connection is visible in the Inspector, costs nothing at run time, and breaks loudly if the object is missing.
2. **`GetComponent<T>()` on the same object, cached in `Awake`.** For components that always sit together. Combine with `[RequireComponent(typeof(T))]`, which makes Unity add the dependency automatically.
3. **`GetComponentInChildren<T>()` / `GetComponentInParent<T>()`.** For prefab structures such as a model nested under a root.
4. **`TryGetComponent(out T c)`.** For things you meet at run time, such as whatever you just collided with. It returns `false` instead of `null` and avoids an editor-only allocation that `GetComponent` makes when nothing is found.
5. **Global searches** (`FindAnyObjectByType<T>()`, `FindObjectsByType<T>(FindObjectsSortMode.None)`, `GameObject.FindWithTag`). Slow, because they search the whole scene, and fragile, because they depend on names and tags. Use them rarely, never every frame. Older tutorials use `FindObjectOfType`, which Unity 6 has replaced with these methods.

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using UnityEngine;

[RequireComponent(typeof(Rigidbody))]
public class Knockback : MonoBehaviour
{
    [SerializeField] private float force = 8f;
    private Rigidbody body;

    private void Awake()
    {
        body = GetComponent<Rigidbody>();   // guaranteed by RequireComponent; cache it once
    }

    public void Push(Vector3 fromPoint)
    {
        Vector3 away = transform.position - fromPoint;
        away.y = 0f;
        body.AddForce(away.normalized * force, ForceMode.Impulse);
    }
}
```

Do not call `GetComponent` in `Update`. It is not slow in absolute terms, but a few hundred objects doing it every frame add up, and caching is no harder.

## 4.7 Creating and destroying objects

`Instantiate(original)` copies a GameObject or prefab, with all its components and children, and returns the copy. Overloads take a position, rotation and parent. `Destroy(obj)` removes a GameObject or component **at the end of the current frame**, not immediately, and `Destroy(obj, 2f)` does it after two seconds. Because destruction is deferred, code later in the same frame still sees the object; check flags such as `IsDestroyed` in your own components if that matters.

`SetActive(false)` hides and pauses an object without destroying it, and `SetActive(true)` brings it back. Reusing objects this way instead of destroying and re-creating them is called **pooling**; Chapter 14 shows why and how.

## 4.8 Logging and debugging

`Debug.Log("message")`, `Debug.LogWarning` and `Debug.LogError` write to the Console. Pass the object as a second argument, `Debug.Log("Hit!", this)`, and clicking the message highlights the object in the Hierarchy. `Debug.DrawRay(origin, direction, Color.red)` and `Debug.DrawLine` draw lines in the Scene view for one frame, which is invaluable for visualising aim and raycasts.

For real bugs, attach a debugger. In Visual Studio, Rider or VS Code with the Unity extension, choose "Attach to Unity", set a breakpoint, and press Play. Execution stops at the breakpoint with every variable inspectable. Learning this early saves weeks of `Debug.Log` archaeology over a project's life.

## 4.9 Exercises

1. Parent a small cube to the drone as an "eye" offset forward by 0.5 units. Rotate the drone in the Scene view and watch the eye's world and local positions in the Inspector. Which one changes?
2. Make `DronePatrol` optionally ping-pong (A, B, C, D, C, B, A...) instead of looping, controlled by a checkbox.
3. Write a component `Bobber` that moves its object up and down smoothly around its starting height. Store the start position in `Start`. Why must you store it rather than reading `transform.position` each frame?
4. List three ways `DronePatrol` could get a reference to the player's Transform, and say which you would use and why.
5. A teammate's script calls `FindAnyObjectByType<ScoreManager>()` in `Update` on 200 embers. What is wrong, and how would you fix it?
