# Chapter 13. Procedural and scripted animation with Blender Python


Scripts let you generate motion that would be tedious or impossible to key by hand, such as overlap on a long chain, springy secondary motion, crowds of objects or data-driven animation, and they automate the repetitive parts of an animator’s day. This chapter covers the four ways to animate with code in Blender (writing keys, drivers, handlers and baked simulations), with tested examples. It assumes the `bpy` basics from *Blender for Game Developers*, chapter 13.

## Four ways to animate with code

| Method | How it works | Best for | Drawback |
| --- | --- | --- | --- |
| Write keyframes | A script inserts keys once; the result is normal animation | Generating cycles, overlap, crowds; anything an animator will edit afterwards | Must rerun the script if inputs change |
| Drivers | An expression is evaluated live every update | Rig behaviour, simple procedural motion (spins, bobs) | Limited to expressions; hard to debug in bulk |
| Handlers (`bpy.app.handlers.frame_change_pre` and others) | A Python function runs on every frame change | Live procedural systems during previews | Slow; does not travel to game engines; needs scripts enabled |
| Bake a simulation | Run your own physics or logic in Python, then write the result as keys | Springs, flocking, anything stateful | Must re-bake after changes |

The first and last methods produce ordinary keys, which is what you want for anything that must be exported to a game engine or edited by an animator. Live methods are fine for renders made inside Blender.

## Example 1: procedural overlap on a chain

Chapter 9 described overlap on a tail as “animate the base, then offset each child”. The script below does exactly that: it designs one motion for the base of a five-bone tail and writes keys for every bone, each playing the motion 2 frames later than its parent and slightly stronger toward the tip. It was run with `bpy` 5.3.1.

```python
import bpy, math
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = 24
scene.frame_start, scene.frame_end = 1, 48

# Build a five-bone tail chain along -Y
arm = bpy.data.armatures.new("TailRig")
rig = bpy.data.objects.new("TailRig", arm)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='EDIT')
parent = None
names = []
for i in range(5):
    b = arm.edit_bones.new(f"tail.{i+1:02d}")
    b.head = (0, -0.3 * i, 1.0)
    b.tail = (0, -0.3 * (i + 1), 1.0)
    if parent:
        b.parent, b.use_connect = parent, True
    parent = b
    names.append(b.name)
bpy.ops.object.mode_set(mode='POSE')

def base_swing(f):
    """The only hand-designed motion: the base swings side to side twice in 48 frames."""
    return math.radians(25) * math.sin((f - 1) / 24 * math.tau)

DELAY = 2      # frames each bone lags its parent
GAIN = 1.15    # each bone swings a little more than the one before (looser tip)
for f in range(1, 49):
    for i, name in enumerate(names):
        pb = rig.pose.bones[name]
        pb.rotation_mode = 'XYZ'
        # Bone i plays the base motion i*DELAY frames late, scaled up toward the tip.
        # Rotations are local, so the chain's total bend adds up along the tail.
        pb.rotation_euler.z = base_swing(f - i * DELAY) * (GAIN ** i) / (1 + i * 0.6)
        pb.keyframe_insert("rotation_euler", index=2, frame=f)

def tip_x(f):
    scene.frame_set(f)
    return (rig.matrix_world @ rig.pose.bones[names[-1]].tail).x

base_peak = max(range(1, 25), key=lambda f: base_swing(f))
tip_peak = max(range(1, 25), key=lambda f: tip_x(f))
print(f"base reaches its extreme on frame {base_peak}, tip on frame {tip_peak}")
print("tip X every 4 frames:", [round(tip_x(f), 2) for f in range(1, 25, 4)])
```

```text
base reaches its extreme on frame 7, tip on frame 9
tip X every 4 frames: [-0.55, 0.6, 1.06, 0.55, -0.6, -1.06]
```

The tip reaches its extreme 2 frames after the base, and on frame 1 it is still swinging from the previous cycle (X = -0.55) while the base is centred: a wave travels down the tail. Because the sine has a whole number of cycles in 48 frames, the result loops. Change `DELAY` and `GAIN` to make the tail stiffer or looser. The keys are ordinary keys, so an animator can open the Graph Editor and adjust any frame by hand.

## Example 2: a baked spring and a driver

Secondary motion such as an antenna, a ponytail or a backpack responds to the body’s acceleration. A **damped spring** models this: the follower accelerates toward its target in proportion to the distance (stiffness) and loses speed in proportion to its velocity (damping). The script simulates the spring in Python, bakes the result to keys, and then adds a keyless hover bob with a driver that uses the built-in `frame` variable.

```python
import bpy, math
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = 24
scene.frame_start, scene.frame_end = 1, 48

# A robot body that dashes 2 m along X between frames 1 and 12, then stops dead
body = bpy.data.objects.new("body", None)
bpy.context.collection.objects.link(body)
for f, x in [(1, 0.0), (12, 2.0)]:
    body.location.x = x
    body.keyframe_insert("location", index=0, frame=f)

# An antenna tip that follows the body through a damped spring, baked to keys
antenna = bpy.data.objects.new("antenna_tip", None)
bpy.context.collection.objects.link(antenna)
STIFFNESS, DAMPING = 120.0, 9.0          # per second^2 and per second
dt = 1.0 / scene.render.fps
SUBSTEPS = 4
pos, vel = 0.0, 0.0
log = []
for f in range(1, 49):
    scene.frame_set(f)
    target = body.location.x
    for _ in range(SUBSTEPS):            # semi-implicit Euler, small steps for stability
        acc = STIFFNESS * (target - pos) - DAMPING * vel
        vel += acc * dt / SUBSTEPS
        pos += vel * dt / SUBSTEPS
    antenna.location.x = pos
    antenna.keyframe_insert("location", index=0, frame=f)
    log.append((f, target, pos))

for f, t, p in log[8:30:3]:
    print(f"frame {f:>2}: body {t:4.2f}  antenna {p:4.2f}  lag {p - t:+.2f}")

# A driver can also animate procedurally with no keys at all: a hover bob
drv = body.driver_add("location", 2).driver
drv.expression = "0.05 * sin(frame / 24 * 2 * pi)"
for f in (1, 7, 13, 19):
    scene.frame_set(f)
    print(f"frame {f:>2}: hover z {body.location.z:+.3f}")
```

```text
frame  9: body 1.63  antenna 1.21  lag -0.42
frame 12: body 2.00  antenna 2.01  lag +0.01
frame 15: body 2.00  antenna 2.23  lag +0.23
frame 18: body 2.00  antenna 2.07  lag +0.07
frame 21: body 2.00  antenna 1.95  lag -0.05
frame 24: body 2.00  antenna 1.96  lag -0.04
frame 27: body 2.00  antenna 2.00  lag +0.00
frame 30: body 2.00  antenna 2.01  lag +0.01
frame  1: hover z +0.013
frame  7: hover z +0.048
frame 13: hover z -0.013
frame 19: hover z -0.048
```

The output reads like an animator’s checklist for follow-through: the antenna drags 42 cm behind during the dash, overshoots by 23 cm three frames after the body stops, swings back past the rest point, and settles by frame 27. Raising `DAMPING` settles it faster with less overshoot; raising `STIFFNESS` makes it snappier. Splitting each frame into substeps keeps the simulation stable when the spring is stiff.

The driver uses the scene’s current frame directly. Expressions built from simple maths functions like this one run in Blender’s fast built-in evaluator and do not need scripts enabled.

## Handlers

A **handler** is a Python function Blender calls at a moment such as before or after each frame change, or after loading a file:

```python
import bpy

def spin(scene, depsgraph=None):
    ob = scene.objects.get("Fan")
    if ob:
        ob.rotation_euler.z = scene.frame_current * 0.25

bpy.app.handlers.frame_change_pre.append(spin)
```

Handlers are powerful for live previews, but the motion exists only while the script runs: it is not keyed, it will not export to a game engine, and anyone who opens the file without enabling scripts sees nothing. Use them for tools and previews, and bake to keys for delivery. Run with the bpy module 5.3.1 on an empty named Fan, setting the scene to frames 1, 10 and 20 gave rotations of 0.25, 2.5 and 5.0 radians.

## Other procedural tools

- **F-curve modifiers** (chapter 2): Noise, Cycles and Generator add procedural motion to keyed channels without code.
- **Geometry Nodes** can animate geometry procedurally from the scene time (the Scene Time node), which suits motion graphics, mechanical systems and effects. The Blender books cover Geometry Nodes in depth.
- **Simulation zones** in Geometry Nodes (since Blender 4.0) run frame-to-frame simulations inside a node tree, such as particles that remember their velocity.
- **Physics**: rigid bodies, cloth and soft bodies can generate secondary motion that you bake to keys or caches.

## Automating everyday animation tasks

Scripts also save time on non-creative chores. Useful small tools to write:

| Tool | What it does |
| --- | --- |
| Key snapper | Snaps every key in every action to whole frames before export |
| Euler cleaner | Runs the discontinuity filter over all rotation curves |
| Batch playblast | Renders viewport previews of every shot overnight |
| Pose mirror and reset | Resets selected controls to rest, or mirrors a pose using the `.L` and `.R` naming convention |
| Action report | Lists every action, its frame range, slot and key count for a game’s animation list |

Blender 5.3 added a built-in operator for converting animation between rotation modes (in the Object and Pose Animation menus), which replaces one of the most common custom scripts.

## Exercises

1. **Stiffer tail.** Change Example 1 so the tail is stiff near the base and very loose at the tip. Which two numbers did you change?
2. **Critical damping.** For a spring with stiffness k, critical damping (fastest settle with no overshoot) is 2√k. Set `DAMPING` to that value for `STIFFNESS = 120` and rerun. What is the largest overshoot now?
3. **Action report.** Write a script that prints, for every action in a file, its name, its frame range and the number of F-curves in each of its slots.
