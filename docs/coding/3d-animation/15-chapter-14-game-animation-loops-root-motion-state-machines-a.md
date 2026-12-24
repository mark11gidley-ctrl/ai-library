# Chapter 14. Game animation: loops, root motion, state machines and blending


Game animation is interactive: instead of one fixed performance, you build a library of short clips that the engine selects, blends and adjusts in real time in response to the player. That changes the craft. Clips must loop and connect cleanly, respond instantly, and keep feet on uneven ground the animator never saw. This chapter covers what game animators deliver and how engines put it together.

## The animation set

A typical third-person character needs dozens to hundreds of clips:

| Category | Examples | Notes |
| --- | --- | --- |
| Locomotion cycles | Idle, walk, jog, run, sprint, crouch walk, strafes in 4 or 8 directions | Must loop seamlessly; speeds must match gameplay |
| Starts, stops and turns | Walk start, run stop, turn on the spot 90 and 180 degrees, pivots | Make movement feel grounded instead of sliding |
| Actions | Attacks, reloads, interacts, pick up, open door | Need clear gameplay timing: when the hit lands, when the action can be cancelled |
| Reactions | Hit reacts, knockdowns, get up, deaths | Often several variations to avoid repetition |
| Traversal | Jump start, loop and land; climb, vault, ledge grab | Usually split into parts so jumps of any height work |
| Additives | Breathing, leaning, aim offsets, flinches | Layered on top of other clips |
| Facial and dialogue | Expressions, lip sync | Often a separate system |

## Loops

A looping clip’s last frame must lead seamlessly into its first. In Blender, key the first pose, copy it to the frame after the end (so the curves can ease into it), set the action’s end one frame earlier so that duplicate frame is not exported, and check the curves with a Cycles modifier as in chapter 8. Common faults are a pop at the seam (values differ) and a hitch (values match but the slopes do not).

## Root motion versus in-place animation

There are two ways to move a character through a game world:

1. **In-place animation.** Clips are authored on a treadmill. Gameplay code moves the character’s capsule, and the animation’s speed is tuned to match. This gives the designers full control and is very responsive, but feet slide if the speeds disagree.
2. **Root motion.** Clips contain the real travel, stored on the **root** bone. The engine reads the root’s movement each frame and applies it to the character’s capsule. Movement then matches the animation exactly, which is ideal for attacks, vaults and anything with an irregular path, but the animation now controls gameplay, which can feel less responsive.

Most games mix them: in-place or speed-matched locomotion, root motion for actions. Either way, the animator must put the right motion on the root. The script below takes a walk whose hips travel through the world (as motion capture delivers it) and extracts the smooth forward travel onto a root bone, leaving only the bob, sway and stride surge on the hips. It was run with `bpy` 5.3.1.

```python
import bpy
from bpy_extras import anim_utils
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = 30                      # games usually author at 30 fps
scene.frame_start, scene.frame_end = 1, 30

def empty(name, parent=None):
    ob = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(ob)
    ob.parent = parent
    return ob

def curve(ob, i):
    bag = anim_utils.action_get_channelbag_for_slot(ob.animation_data.action,
                                                    ob.animation_data.action_slot)
    return bag.fcurves.find("location", index=i)

# An "in-world" walk, as capture delivers it: the hips travel 1.4 m forward in
# one second, with a 5 cm bob, a 2 cm sway and a small surge in each step.
root = empty("root")
hips = empty("hips", parent=root)
for f in range(1, 31):
    t = (f - 1) / 30
    hips.location = (0.02 * ((f % 30) / 15 - 1), 1.4 * t + 0.03 * ((f % 15) / 7.5 - 1) ** 2,
                     0.95 + 0.05 * abs(((f - 1) % 15) / 7.5 - 1))
    hips.keyframe_insert("location", frame=f)

# Root motion extraction: move the smooth forward travel onto the root,
# leave the bob, sway and stride variation on the hips.
hy = curve(hips, 1)
start, end = hy.evaluate(1), hy.evaluate(30)
speed_per_frame = (end - start) / 29
for f in range(1, 31):
    root_y = start + speed_per_frame * (f - 1)          # straight, constant-speed line
    root.location.y = root_y
    root.keyframe_insert("location", index=1, frame=f)
for kp in hy.keyframe_points:
    f = kp.co.x
    kp.co.y -= start + speed_per_frame * (f - 1)
hy.update()                                        # recalculate the handles

def world_y(f):
    scene.frame_set(f)
    return root.matrix_world.translation.y, hips.matrix_world.translation.y

print(f"root speed: {speed_per_frame * 30:.2f} m/s")
for f in (1, 8, 15, 22, 30):
    r, h = world_y(f)
    print(f"frame {f:>2}: root {r:5.3f}  hips world {h:5.3f}  hips local {curve(hips, 1).evaluate(f):+.3f}")
```

```text
root speed: 1.41 m/s
frame  1: root 0.023  hips world 0.023  hips local +0.000
frame  8: root 0.351  hips world 0.327  hips local -0.024
frame 15: root 0.679  hips world 0.683  hips local +0.004
frame 22: root 1.008  hips world 0.980  hips local -0.028
frame 30: root 1.383  hips world 1.383  hips local +0.000
```

The hips’ world positions are unchanged (the character looks identical), but the motion is now split into two useful parts. The root travels in a straight line at a constant 1.41 m/s, which the engine can apply to the capsule or use as the clip’s authored speed. The hips keep only a few centimetres of surge, which is the part of the motion that makes a walk look alive. For a looping clip, check that the root’s travel per cycle divided by the cycle length matches the gameplay speed.

## State machines

An **animation state machine** decides which clip plays. Each **state** plays a clip or a blend of clips, and **transitions** between states fire on conditions from gameplay (speed, a jump button, being hit) with a blend time.

| From | To | Condition | Blend |
| --- | --- | --- | --- |
| Locomotion | Jump start | Jump pressed and on the ground | 0.05 to 0.1 s |
| Jump start | Jump loop (falling) | Jump start clip finished | 0.1 s |
| Jump loop | Land | Touched the ground | 0.05 s |
| Land | Locomotion | Land clip finished, or the player moves (early exit) | 0.15 to 0.2 s |
| Any state | Hit react | Took damage | 0.05 s |

Names by engine: Unity’s **Animator Controller** (Mecanim), Unreal’s **Animation Blueprint** state machines, Godot’s **AnimationTree** with an AnimationNodeStateMachine. All share the same ideas: states, transitions, parameters set by gameplay code, and sub-state machines for grouping.

Animator jobs in a state machine:

- **Exit times and cancel windows.** Mark the frame where an attack can be interrupted or chained, usually with an **animation event** (Unity) or **notify** (Unreal) at that frame. Events also trigger footstep sounds, particle effects and hit detection.
- **Matching poses at transitions.** A transition blends from wherever the current clip is, so clips that start and end in a shared neutral pose blend more cleanly.
- **Short blend times for responsiveness.** Long blends look smooth but feel laggy to the player.

## Blend spaces

A **blend space** (Unreal’s term; Unity calls it a **blend tree**; Godot a BlendSpace1D or BlendSpace2D) blends several clips by one or two parameters, such as speed and direction. The engine computes weights for the clips nearest the current parameter value and, for cycles, keeps them **synchronised** so the feet stay in phase. The plain-Python script below does the arithmetic a 1D speed blend space performs every frame.

```python
# Pure Python: the arithmetic a game engine's 1D blend space does every frame.
clips = [            # name, length in seconds, speed the clip was authored for (m/s)
    ("idle", 2.0, 0.0),
    ("walk", 1.0, 1.4),
    ("run",  0.667, 4.8),
]

def blend(speed):
    """Return (weights, playback rates) for a requested movement speed."""
    if speed <= clips[0][2]:
        return {clips[0][0]: 1.0}, {clips[0][0]: 1.0}
    for (a, la, sa), (b, lb, sb) in zip(clips, clips[1:]):
        if speed <= sb:
            t = (speed - sa) / (sb - sa)
            w = {a: 1 - t, b: t}
            # Sync: both cycles play at the same normalised rate so feet stay in phase.
            # The blended cycle length is interpolated, and each clip is time-scaled to it.
            if a == "idle":                          # idle is not a cycle in step with the walk
                rates = {a: 1.0, b: 1.0}
            else:
                length = (1 - t) * la + t * lb
                rates = {a: la / length, b: lb / length}
            return w, rates
    name, _, top = clips[-1]
    return {name: 1.0}, {name: speed / top}          # faster than authored: speed the run up

for s in (0.0, 0.7, 1.4, 2.5, 4.8, 5.5):
    w, r = blend(s)
    ws = ", ".join(f"{k} {v:.2f}" for k, v in w.items())
    rs = ", ".join(f"{k} x{v:.2f}" for k, v in r.items())
    print(f"speed {s:3.1f} m/s -> weights: {ws:<22} playback: {rs}")
```

```text
speed 0.0 m/s -> weights: idle 1.00              playback: idle x1.00
speed 0.7 m/s -> weights: idle 0.50, walk 0.50   playback: idle x1.00, walk x1.00
speed 1.4 m/s -> weights: idle 0.00, walk 1.00   playback: idle x1.00, walk x1.00
speed 2.5 m/s -> weights: walk 0.68, run 0.32    playback: walk x1.12, run x0.75
speed 4.8 m/s -> weights: walk 0.00, run 1.00    playback: walk x1.50, run x1.00
speed 5.5 m/s -> weights: run 1.00               playback: run x1.15
```

At 2.5 m/s the walk speeds up by 12 percent and the run slows down by 25 percent, so both complete a cycle in the same 0.89 s and their foot contacts line up. Two weaknesses are visible too, and they shape what animators are asked for. At 0.7 m/s the walk plays at full speed at half weight, so the feet slide against the ground; games fix this with a dedicated slow walk, with start and stop clips, or by scaling playback. And a blended walk and run is a gait no person uses; it passes at speed but looks odd if a character lingers there, so many games add a jog clip at about 3 m/s.

## Additive animation and layers

An **additive** clip stores the difference from a reference pose rather than a full pose. The engine adds it on top of whatever else is playing: a breathing additive on an idle, an aim offset that bends the spine up and down while the legs run, a flinch while the character keeps walking. **Layers** (Unity: Animator layers with avatar masks; Unreal: layered blend per bone) restrict a clip to part of the body, such as upper-body reloading while the lower body runs.

## Runtime adjustments

Engines modify animation at runtime so a finite set of clips fits an infinite variety of situations:

- **Foot IK** raises and lowers feet and hips to match uneven ground and stairs.
- **Look-at and aim IK** turns the head and spine toward targets.
- **Hand IK** places hands on weapons, ledges and doors.
- **Procedural physics** for secondary motion, ragdolls and hit reactions blended with keyframed animation.
- **Motion matching** picks, many times a second, the frame in a large motion database whose pose and future trajectory best match what the player is asking for. It replaces large hand-built state machines for locomotion in many modern AAA games, and needs long unstructured capture takes rather than tidy cycles.

## Performance budgets

Animation costs memory and processing per character on screen. Keep within budgets by limiting bone counts (often 50 to 100 for a hero, fewer for crowds), limiting skin influences to 4 per vertex where the target platform requires it, using animation compression settings in the engine, and avoiding animating scale unless needed, since scale channels add data.

## Exercises

1. **Root speed.** A run cycle is 20 frames at 30 fps and the root travels 3.2 m per cycle. What gameplay speed should the designers use?
2. **Jog.** Add a 3.0 m/s jog clip of 0.8 s to the blend space script and print the weights and playback rates at 2.5 m/s and 4.0 m/s.
3. **State machine.** Design the states and transitions for a character who can idle, walk, run, crouch, jump and take damage. Draw it on paper, then build it in Unity, Godot or Unreal with placeholder clips.
