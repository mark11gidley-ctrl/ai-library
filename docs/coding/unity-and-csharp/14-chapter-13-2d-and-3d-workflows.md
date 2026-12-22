# Chapter 13: 2D and 3D workflows


Unity makes 2D and 3D games with the same engine, editor and C#. What differs is the content pipeline: how art comes in, how it is drawn and lit, and which physics components you use. This chapter covers both, builds a short 2D platformer level to show the 2D side, and finishes Ember Run's 3D presentation with a proper camera, lighting and post-processing.

## 13.1 Choosing 2D or 3D

The Hub's **Universal 2D** and **Universal 3D** templates set up URP for each: the 2D template uses URP's 2D Renderer, with 2D lights and sprite-friendly defaults, and puts the Scene view into 2D mode. You can mix the two later, for example 3D models in a side-scrolling game (often called 2.5D), but the template sets sensible defaults, so pick the one closest to your game.

In 2D, everything happens in the X–Y plane, the camera is usually **orthographic** (no perspective), and the Z axis is mostly used for nothing. Draw order comes from **Sorting Layers** and **Order in Layer**, not from depth.

## 13.2 Sprites

A **sprite** is a 2D image used as a game object's graphic. Importing a PNG into a 2D project makes it a sprite automatically. The import settings that matter:

| Setting | Meaning | Typical value |
| --- | --- | --- |
| **Pixels Per Unit** | How many image pixels make one world unit | Match your art: 16 or 32 for pixel art; 100 is the default |
| **Filter Mode** | How the image is sampled when scaled | *Point (no filter)* for crisp pixel art; *Bilinear* otherwise |
| **Compression** | Texture compression | *None* for pixel art, which compression smears |
| **Sprite Mode** | *Single* image or *Multiple* sprites in one sheet | *Multiple* for sprite sheets, sliced in the **Sprite Editor** |

Choose Pixels Per Unit so that physics sizes are sensible: a character about 1 to 2 units tall. Pack sprites that appear together into a **Sprite Atlas** asset, which combines them into one texture so they can be drawn in fewer draw calls (Chapter 14).

A **Sprite Renderer** component draws a sprite. Its `flipX` property mirrors it, which is how most 2D characters face left and right.

## 13.3 Tilemaps

Levels made of a grid of tiles are built with the **Tilemap** system:

1. **GameObject > 2D Object > Tilemap > Rectangular** creates a **Grid** with a **Tilemap** child.
2. **Window > 2D > Tile Palette** opens the palette. Drag sprites into a new palette to make **Tile** assets.
3. Paint tiles into the Scene view with the brush tools.

For collision, add a **Tilemap Collider 2D** to the tilemap. On its own it creates one collider shape per tile, which is slow and lets characters catch on seams between tiles. Set its **Composite Operation** to *Merge* and add a **Composite Collider 2D** (which adds a static Rigidbody 2D) so neighbouring tiles merge into smooth outlines. Use separate tilemaps for layers that behave differently: solid ground, decoration with no collider, and hazards set as triggers.

## 13.4 2D physics

2D physics uses separate components from 3D, and the two never interact:

| 3D | 2D |
| --- | --- |
| `Rigidbody` | `Rigidbody2D` |
| `BoxCollider`, `SphereCollider`, `CapsuleCollider` | `BoxCollider2D`, `CircleCollider2D`, `CapsuleCollider2D` |
| `OnCollisionEnter(Collision)` | `OnCollisionEnter2D(Collision2D)` |
| `OnTriggerEnter(Collider)` | `OnTriggerEnter2D(Collider2D)` |
| `Physics.Raycast`, `Physics.OverlapSphere` | `Physics2D.Raycast`, `Physics2D.OverlapCircle` |

Forgetting the `2D` suffix on a callback is a classic silent bug: `OnTriggerEnter(Collider)` in a 2D game is never called. A `Rigidbody2D` has a **Body Type** of *Dynamic*, *Kinematic* or *Static*, and a **Gravity Scale**; its velocity is `linearVelocity`, as in 3D.

## 13.5 A platformer that feels fair

Platformer jumping has two famous forgiveness rules. **Coyote time** lets the player jump for a moment after running off a ledge, because they pressed jump when it looked as if they were still on it. A **jump buffer** remembers a press made just before landing. Together they make controls feel responsive rather than strict. **Variable jump height** cuts the jump short when the button is released early. The rules are plain logic:

```csharp
// Plain C# (C# 9). Compiled and run.
using System;

public class JumpRules
{
    public float CoyoteTime = 0.1f;
    public float BufferTime = 0.1f;
    private float lastGroundedAt = float.NegativeInfinity;
    private float lastPressedAt = float.NegativeInfinity;

    public void ReportGrounded(float now) => lastGroundedAt = now;
    public void ReportPressed(float now) => lastPressedAt = now;

    public bool ShouldJump(float now)
    {
        bool recentlyGrounded = now - lastGroundedAt <= CoyoteTime;
        bool recentlyPressed = now - lastPressedAt <= BufferTime;
        if (!recentlyGrounded || !recentlyPressed) return false;
        lastPressedAt = float.NegativeInfinity;     // consume the press
        lastGroundedAt = float.NegativeInfinity;    // and the ground, so one press is one jump
        return true;
    }
}

class Program
{
    static void Main()
    {
        const float dt = 1f / 60f;

        // 1. Pressed 4 frames (0.067 s) after running off a ledge: coyote time allows it.
        var a = new JumpRules();
        a.ReportGrounded(0f);
        a.ReportPressed(4 * dt);
        Console.WriteLine($"late press off a ledge: {a.ShouldJump(4 * dt)}");

        // 2. Pressed 10 frames (0.167 s) after leaving the ledge: too late.
        var b = new JumpRules();
        b.ReportGrounded(0f);
        b.ReportPressed(10 * dt);
        Console.WriteLine($"very late press: {b.ShouldJump(10 * dt)}");

        // 3. Pressed 3 frames before landing: the buffer jumps on the landing frame.
        var c = new JumpRules();
        c.ReportPressed(0f);
        bool jumped = false;
        for (int frame = 1; frame <= 3; frame++) jumped |= c.ShouldJump(frame * dt);   // airborne
        c.ReportGrounded(3 * dt);
        jumped = c.ShouldJump(3 * dt);
        Console.WriteLine($"early press before landing: {jumped}");

        // 4. One press never produces two jumps.
        Console.WriteLine($"second jump from same press: {c.ShouldJump(4 * dt)}");
    }
}
// Expected output:
// late press off a ledge: True
// very late press: False
// early press before landing: True
// second jump from same press: False
```

The controller feeds the rules from input and a ground check:

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using UnityEngine;
using UnityEngine.InputSystem;

[RequireComponent(typeof(Rigidbody2D))]
public class PlatformerController2D : MonoBehaviour
{
    [SerializeField] private float runSpeed = 7f;
    [SerializeField] private float jumpSpeed = 12f;
    [SerializeField, Range(0f, 1f)] private float jumpCutMultiplier = 0.5f;
    [SerializeField] private Vector2 groundCheckSize = new Vector2(0.8f, 0.1f);
    [SerializeField] private Vector2 groundCheckOffset = new Vector2(0f, -0.5f);
    [SerializeField] private LayerMask groundMask;
    [SerializeField] private SpriteRenderer sprite;

    private Rigidbody2D body;
    private InputAction move, jump;
    private readonly JumpRules rules = new JumpRules();
    private bool jumpReleased;

    private void Awake()
    {
        body = GetComponent<Rigidbody2D>();
        move = InputSystem.actions.FindAction("Player/Move", throwIfNotFound: true);
        jump = InputSystem.actions.FindAction("Player/Jump", throwIfNotFound: true);
    }

    private void Update()
    {
        if (jump.WasPressedThisFrame()) rules.ReportPressed(Time.time);
        if (jump.WasReleasedThisFrame()) jumpReleased = true;
    }

    private void FixedUpdate()
    {
        Vector2 velocity = body.linearVelocity;
        float x = move.ReadValue<Vector2>().x;
        velocity.x = x * runSpeed;
        if (Mathf.Abs(x) > 0.01f) sprite.flipX = x < 0f;

        Vector2 checkCentre = body.position + groundCheckOffset;
        if (Physics2D.OverlapBox(checkCentre, groundCheckSize, 0f, groundMask) != null)
            rules.ReportGrounded(Time.time);

        if (rules.ShouldJump(Time.time))
            velocity.y = jumpSpeed;

        if (jumpReleased && velocity.y > 0f)
            velocity.y *= jumpCutMultiplier;                 // variable jump height
        jumpReleased = false;

        body.linearVelocity = velocity;
    }

    private void OnDrawGizmosSelected()
    {
        Gizmos.color = Color.yellow;
        Gizmos.DrawWireCube((Vector2)transform.position + groundCheckOffset, groundCheckSize);
    }
}
```

The jump press is recorded in `Update` and consumed in `FixedUpdate`, the pattern from Chapter 5. Release is recorded the same way. Freeze the Rigidbody 2D's Z rotation so the character does not tip over, and give the ground tilemap its own `Ground` layer for the mask.

**Try it.** Create a Universal 2D project, paint a short level with a gap and a few platforms, and add a square sprite with this controller. Then tune: halve the coyote time, double it, and feel the difference. These numbers are where much of a platformer's feel lives. The game programming fundamentals book discusses "game feel" further.

## 13.6 3D content: models, materials and lighting

In 3D, art arrives as **models**, usually FBX files exported from Blender, Maya or similar. On import, Unity creates a prefab-like model asset with meshes, materials, and animations if present. Check **Scale Factor** so a human comes in about 1.8 units tall, and on the **Rig** tab choose *Humanoid* for characters whose animations should be shareable between models.

**Materials** say how surfaces look by combining a **shader** with textures and values. In URP the standard shader is **Universal Render Pipeline/Lit**, a physically based shader with base colour, metallic, smoothness, normal and emission maps. Ember Run's embers use an emissive material, which glows when post-processing bloom is on.

Lighting has two broad strategies:

- **Real-time lights** update every frame and can move, at a cost that grows with the number of lights and shadows.
- **Baked lighting** precomputes light into lightmaps and light probes in the editor. It looks richer, especially indirect light bouncing between surfaces, and costs almost nothing at run time, but only for objects that do not move. Mark static scenery **Static** (the checkbox at the top right of the Inspector) to include it in baking.

Most games combine them: baked light for the level, a few real-time lights for moving things. URP's **Adaptive Probe Volumes** light moving objects from baked data. Unity 6.7 adds **Surface Cache GI** to URP, its first step towards fully dynamic global illumination ([Unity, 2026a](https://discussions.unity.com/t/unity-6-7-lts-is-now-available/1743329)).

**Post-processing** effects such as bloom, colour grading and vignette are added with a **Volume** component holding a **Volume Profile**. Ember Run uses a global volume with bloom, so embers glow against the night arena, and a cool colour grade.

For building levels quickly, the **ProBuilder** package models simple geometry inside the editor, which is ideal for blocking out ("greyboxing") a level before art exists. For outdoor worlds, the **Terrain** system sculpts and paints large landscapes.

## 13.7 Cameras with Cinemachine

Writing a good game camera takes surprising effort: smoothing, framing, avoiding walls, shaking on impact. The **Cinemachine** package does it with components. Cinemachine 3 uses the namespace `Unity.Cinemachine` and a **Cinemachine Camera** component, replacing version 2's "virtual cameras" ([Unity, 2024c](https://docs.unity3d.com/Packages/com.unity.cinemachine@3.1/manual/CinemachineUpgradeFrom2.html)). The Main Camera gets a **Cinemachine Brain**, which takes its position from whichever Cinemachine Camera is active.

For Ember Run's high three-quarter view:

1. Install Cinemachine from the Package Manager.
2. **GameObject > Cinemachine > Cinemachine Camera**. This also adds a Brain to the Main Camera.
3. Set its **Tracking Target** to the player.
4. Add a **Cinemachine Follow** component for position, with an offset of about (0, 12, -9) and some damping, and a **Cinemachine Rotation Composer** to keep the player framed.
5. Add a **Cinemachine Impulse Listener** to the camera and an **Impulse Source** to the drone, and call `GenerateImpulse()` on the source when a drone knocks the player back, for a short shake.

The 2D platformer uses the same package: a Cinemachine Camera with a **Position Composer** follows the player with dead zones, and a **Cinemachine Confiner 2D** keeps the view inside the level's bounds.

`PlayerMotor` from Chapter 8 moves relative to `cameraTransform`; point it at the Main Camera, which Cinemachine now moves.

## 13.8 Navigation for 3D characters

When enemies need to walk around obstacles rather than fly straight at the player, use the **AI Navigation** package. Bake a **NavMesh Surface** over the level, put a **NavMesh Agent** on each enemy, and call `agent.SetDestination(target)`. The agent plans a path and steers along it, avoiding other agents. Ember Run's arena is open, so its drones fly directly; the Game AI book explains how pathfinding works and how to build smarter behaviour on top of it.

## 13.9 Exercises

1. Build the 2D level from Section 13.5 with a tilemap and a merged composite collider. Add a hazard tilemap as a trigger that resets the player.
2. Add a **double jump** to `JumpRules`: one extra jump in the air, restored on landing. Write checks for it in the style of the test program.
3. Import a free character model (for example from Unity's Starter Assets) into Ember Run, set it up as Humanoid, and replace the capsule, keeping the capsule collider.
4. Bake lighting for the Ember Run arena with the floor and walls marked Static. Compare frame times before and after in the Stats overlay of the Game view.
5. Add a camera shake with Cinemachine Impulse when the player is knocked back. Where in the code do you call `GenerateImpulse`?
