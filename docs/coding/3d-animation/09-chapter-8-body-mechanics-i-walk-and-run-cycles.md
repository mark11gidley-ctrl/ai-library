# Chapter 8. Body mechanics I: walk and run cycles


The walk cycle is the most important exercise in character animation because it combines everything at once: weight, timing, arcs, overlap and personality. A walk is a controlled fall, repeated: the body tips forward, a leg swings out to catch it, and the cycle starts again. This chapter breaks the walk into its four key poses, builds one with a script, and then covers runs and personality.

## The four key poses

Each step (one foot moving from behind to in front) has four main poses. A full **cycle** is two steps, left and right, after which the character is back where it started.

| Pose | What happens | Hips | Feet |
| --- | --- | --- | --- |
| **Contact** | The front heel touches the ground; the legs are at their widest | Middle height | Front heel down, back toe about to leave |
| **Down** (recoil) | The front leg bends to absorb the weight | **Lowest** point | Front foot flat, back foot lifting |
| **Passing** | The swing leg passes the support leg | Rising | Swing foot at its highest, beside the support leg |
| **Up** (high point) | The support leg pushes the body up and forward | **Highest** point | Support heel lifts, swing leg reaches forward |

The hips trace a smooth wave, two bumps per cycle: down after each contact, up before the next one. Students often reverse this (highest at passing) because the passing pose looks tall; it is the *up* pose, where the support leg straightens and pushes, that is highest.

## Timing a walk

An average adult walks at about 1.3 to 1.4 m/s, taking roughly 100 to 120 steps a minute, so a step lasts about half a second. At 24 fps that is the classic **12 frames per step, 24 per cycle**. Other timings change the character:

| Frames per step (24 fps) | Reads as |
| --- | --- |
| 8 | Brisk, hurried |
| 12 | Normal |
| 16 | Relaxed, strolling |
| 20 or more | Slow, tired, old, sneaking |

## Building a cycle

There are two ways to animate a cycle:

1. **In place** (treadmill): the hips stay over the origin and the planted foot slides backwards at a constant speed. The character’s forward motion comes from somewhere else: the root bone, the NLA or the game engine. This is how game cycles are built.
2. **Travelling**: the character really moves forward, and planted feet stay fixed in the world. Better for film shots, where the character walks across a set.

The script below builds a treadmill cycle with empties standing in for the hips and feet, so you can see the data that a walk is made of. It keys the four poses of the left step, mirrors them for the right step, closes the loop, and adds a Cycles F-curve modifier so the motion repeats forever. Planted-foot Y curves are linear, so the foot moves at exactly the treadmill speed. It was run with `bpy` 5.3.1.

```python
import bpy
from bpy_extras import anim_utils
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = 24
scene.frame_start, scene.frame_end = 1, 24     # 24 frames = 2 steps = one cycle

def empty(name):
    ob = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(ob)
    return ob

hips, foot_l, foot_r = empty("hips"), empty("foot.L"), empty("foot.R")

# Walk in place (a treadmill cycle): the root moves forward in the game or the NLA.
# Key poses for the left step (frames 1-13); the right step mirrors it.
#   frame: pose      hips Z  | left foot (Y fwd, Z up) | right foot
STEP = 0.7   # step length in metres
poses = {
    1:  ("contact",  0.95, ( STEP/2, 0.00), (-STEP/2, 0.00)),
    4:  ("down",     0.90, ( STEP/4, 0.00), (-STEP/4, 0.08)),
    7:  ("passing",  0.97, ( 0.00,   0.00), ( 0.00,   0.12)),
    10: ("up",       1.00, (-STEP/4, 0.00), ( STEP/4, 0.06)),
}
def key(ob, frame, y, z):
    ob.location = (ob.location.x, y, z)
    ob.keyframe_insert("location", frame=frame)

for f, (name, hz, (ly, lz), (ry, rz)) in poses.items():
    key(hips, f, 0, hz)
    key(foot_l, f, ly, lz); key(foot_r, f, ry, rz)
    # mirrored half: same hips, feet swapped, 12 frames later
    key(hips, f + 12, 0, hz)
    key(foot_l, f + 12, ry, rz); key(foot_r, f + 12, ly, lz)
# Close the loop: frame 25 equals frame 1 so the curves meet
for ob in (hips, foot_l, foot_r):
    bag = anim_utils.action_get_channelbag_for_slot(ob.animation_data.action,
                                                    ob.animation_data.action_slot)
    for fc in bag.fcurves:
        first = fc.keyframe_points[0]
        fc.keyframe_points.insert(25, first.co.y)
        if ob.name.startswith("foot") and fc.array_index == 1:
            for kp in fc.keyframe_points:   # constant speed, so planted feet match the treadmill
                kp.interpolation = 'LINEAR'
        fc.modifiers.new('CYCLES')

def val(ob, i, f):
    bag = anim_utils.action_get_channelbag_for_slot(ob.animation_data.action,
                                                    ob.animation_data.action_slot)
    return bag.fcurves.find("location", index=i).evaluate(f)

print("frame  pose      hipsZ  L(y,z)        R(y,z)")
for f in (1, 4, 7, 10, 13, 16, 19, 22, 25):
    label = poses.get(((f - 1) % 12) + 1, ("",))[0]
    print(f"{f:>5}  {label:<8} {val(hips,2,f):5.2f}  "
          f"({val(foot_l,1,f):5.2f},{val(foot_l,2,f):4.2f})  ({val(foot_r,1,f):5.2f},{val(foot_r,2,f):4.2f})")
print("loop seam (frame 24.5 vs 0.5) hips Z:", round(val(hips, 2, 24.5), 3), round(val(hips, 2, 0.5), 3))
speed = 2 * STEP / (24 / scene.render.fps)
print(f"cycle: 2 steps x {STEP} m in 1.0 s -> character must move at {speed:.2f} m/s")
```

```text
frame  pose      hipsZ  L(y,z)        R(y,z)
    1  contact   0.95  ( 0.35,0.00)  (-0.35,0.00)
    4  down      0.90  ( 0.17,0.00)  (-0.17,0.08)
    7  passing   0.97  ( 0.00,0.00)  ( 0.00,0.12)
   10  up        1.00  (-0.17,0.00)  ( 0.17,0.06)
   13  contact   0.95  (-0.35,0.00)  ( 0.35,0.00)
   16  down      0.90  (-0.17,0.08)  ( 0.17,0.00)
   19  passing   0.97  ( 0.00,0.12)  ( 0.00,0.00)
   22  up        1.00  ( 0.17,0.06)  (-0.17,0.00)
   25  contact   0.95  ( 0.35,0.00)  (-0.35,0.00)
loop seam (frame 24.5 vs 0.5) hips Z: 0.962 0.962
cycle: 2 steps x 0.7 m in 1.0 s -> character must move at 1.40 m/s
```

Three checks every cycle needs, all visible in the output:

1. **The loop is seamless.** Frame 25 equals frame 1, and the half-frame values either side of the seam match (0.962), so there is no hitch when it repeats. In Blender, set the scene’s end frame to 24, not 25, so frame 25 is not played twice.
2. **The planted foot moves at a constant speed.** The left foot moves back 0.175 m every 3 frames while planted, exactly matching the 1.40 m/s that the root must travel. Any mismatch reads as **foot sliding**, the most common fault in game animation.
3. **The hips are lowest on down and highest on up.** The wave has two cycles per walk cycle.

<figure markdown="span">
  ![Hips height and both foot heights over one 24-frame walk cycle, with the eight key poses marked](images/3d-animation/fig_walk.png){ loading=lazy }
  <figcaption>Hips height and both foot heights over one 24-frame walk cycle, with the eight key poses marked</figcaption>
</figure>

*Figure 8.1. The curves of the cycle built by the script. The hips dip to their lowest on each down pose and peak on each up pose; each foot lifts only while the other is planted, peaking at passing.*

## The rest of the body

With the legs and hips working, add the upper body in this order:

1. **Hip rotation.** Seen from above, the hips rotate so the leg swinging forward carries its hip forward; seen from the front, the hip on the swing side drops slightly.
2. **Spine and shoulders.** Shoulders counter-rotate against the hips: when the left leg is forward, the right shoulder is forward. This twist is what makes a walk look natural.
3. **Arms.** Arms swing opposite to the legs, in FK, as pendulums from the shoulder. They reach their extreme a frame or two after the legs do (overlap), and the forearms trail the upper arms.
4. **Head.** The head counteracts the body’s bob to keep the eyes level, so it rises and falls less than the hips and slightly later.
5. **Feet details.** Heel strike, foot roll onto the ball, toe push-off, and the toes flexing up at the start of the swing.

## Runs

A run differs from a walk in one decisive way: a walk always has at least one foot on the ground, while a run has a **flight phase** with both feet off the ground. Other differences:

|  | Walk | Run |
| --- | --- | --- |
| Ground contact | Always at least one foot; both feet during double support | Never both; a flight phase between steps |
| Lowest hip position | Just after contact (down) | Just after contact (down), and much lower |
| Highest hip position | Up pose | Mid-flight |
| Typical step timing at 24 fps | 12 frames | 6 to 8 frames (a sprint can be 4 to 5) |
| Body lean | Nearly upright | Forward, more with speed |
| Arms | Loose, relaxed swing | Bent at about 90 degrees, driving |

Run key poses are usually named contact, down, passing (push-off) and up (flight).

## Personality

Once the mechanics work, a walk is a character sketch. Change one thing at a time and see what it says:

- **Timing:** faster steps read as eager or nervous; slower as confident, sad or heavy.
- **Bounce:** a big hip wave reads as happy or cartoony; a flat one as stealthy or depressed.
- **Posture:** the chest leading reads as proud; the head leading, as determined or rushed; hips leading, as relaxed or sexy; slumped shoulders, as tired or sad.
- **Step length and width:** long strides read as confident; short, narrow steps as timid; wide steps as heavy or swaggering.
- **Asymmetry:** a limp, a favoured side, a hand in a pocket.

Treat personality walks as acting: decide who the character is and what they want, then shoot reference of yourself walking that way.

## Exercises

1. **Brisk walk.** Change the script to 8 frames per step (16 per cycle). What speed must the character now move at?
2. **Find the fault.** A walk cycle’s hips are highest at the passing pose. What does it look like, and how do you fix it?
3. **Run.** Adapt the script into a run cycle of 16 frames (8 per step) with a flight phase in which both feet are off the ground for 2 frames per step.
4. **Three walks.** Animate the same character walking as: late for a train; walking home after bad news; sneaking past a guard.
