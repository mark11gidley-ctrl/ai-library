# Chapter 2. Keyframes, interpolation and the Graph Editor


A keyframe stores a value at a frame; the curve between keys decides everything the audience sees between them, so learning to read and shape curves is the core technical skill of 3D animation. This chapter covers what a key is, the three editors you use to manage keys, the interpolation types, Bezier handles, and the curve shapes every animator learns to recognise.

## Keys, channels and actions

Any animatable property (location X, a bone’s rotation, a light’s strength, a shape key’s value) is a **channel**. Setting a key on a channel stores its value at the current frame. The sequence of keys on one channel forms an **F-curve** (function curve): value on the vertical axis, time on the horizontal.

Blender groups F-curves into an **action**, a reusable data block that holds all the animation for one character or object. Since Blender 4.4, actions have **slots**, so one action can hold animation for several data blocks at once, such as a character’s armature and its face shape keys. *Advanced Blender for Game Developers* (chapter 13) covers slotted action libraries for games; for now, think of an action as “one take”.

| Term | Blender | Maya | 3ds Max |
| --- | --- | --- | --- |
| Curve of one channel | F-curve | Animation curve | Function curve |
| Curve editor | Graph Editor | Graph Editor | Curve Editor |
| Key overview | Dope Sheet | Dope Sheet | Dope Sheet |
| Reusable clip | Action | Clip (Time Editor or Trax) | Motion clip (Motion Mixer) |

## The three editors

1. **Timeline.** A strip of frame numbers with the keys of the selected objects. Use it for playback and quick key moves.
2. **Dope Sheet.** Every key as a diamond, one row per channel, with no values shown. This is where you control **timing**: select keys and slide them earlier or later, scale groups of keys to speed up an action, and offset parts against each other.
3. **Graph Editor.** Every F-curve as a curve, with values. This is where you control **spacing**: the shape of the motion between keys.

A practical rule: block timing in the Dope Sheet, shape motion in the Graph Editor, and never try to do both at once.

## Interpolation

Interpolation is the rule that fills values between two keys. Blender offers three families (set with T in the Graph Editor):

| Mode | What it does | Use it for |
| --- | --- | --- |
| Constant | Holds the value until the next key, then jumps | Blocking (chapter 4), on/off switches, stepped visibility |
| Linear | A straight line, constant speed | Mechanical motion, cycles that must not ease, some impacts |
| Bezier | A smooth curve shaped by two handles per key | Almost all finished animation |
| Easing presets (Sine, Quad, Cubic, Quart, Quint, Expo, Circ) | Mathematical ease curves with ease in, ease out or both | Motion graphics, falling objects, UI |
| Dynamic presets (Back, Bounce, Elastic) | Overshoot, bounce or spring built into the curve | Quick motion graphics; rarely character work |

The script below keys a ball drop and prints its height at every second frame from the top (frame 1) to the impact (frame 13) under three interpolations. It uses Blender 5.x’s API, where F-curves live in a channelbag for the action slot rather than directly on the action.

```python
import bpy
from bpy_extras import anim_utils

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = 24
scene.frame_start, scene.frame_end = 1, 25

bpy.ops.mesh.primitive_uv_sphere_add(radius=0.5)
ball = bpy.context.active_object
ball.name = "Ball"

# Drop from 4 m, hit the ground on frame 13, back up on 25
for frame, z in [(1, 4.0), (13, 0.5), (25, 4.0)]:
    ball.location.z = z
    ball.keyframe_insert(data_path="location", index=2, frame=frame)

action = ball.animation_data.action
slot = ball.animation_data.action_slot
bag = anim_utils.action_get_channelbag_for_slot(action, slot)
fc = bag.fcurves.find("location", index=2)
print("action:", action.name, "| slot:", slot.identifier, "| keys:", len(fc.keyframe_points))

def sample(label):
    vals = [round(fc.evaluate(f), 2) for f in range(1, 14, 2)]
    print(f"{label:<10}", vals)

sample("BEZIER")
for kp in fc.keyframe_points:
    kp.interpolation = 'LINEAR'
sample("LINEAR")
# A bounce: slow at the top, fast at the ground
kp_top, kp_hit, kp_top2 = fc.keyframe_points
kp_top.interpolation = 'QUAD'; kp_top.easing = 'EASE_IN'
kp_hit.interpolation = 'QUAD'; kp_hit.easing = 'EASE_OUT'
sample("QUAD")
```

```text
action: BallAction | slot: OBBall | keys: 3
BEZIER     [4.0, 3.74, 3.09, 2.25, 1.41, 0.76, 0.5]
LINEAR     [4.0, 3.42, 2.83, 2.25, 1.67, 1.08, 0.5]
QUAD       [4.0, 3.9, 3.61, 3.12, 2.44, 1.57, 0.5]
```

Read the numbers as spacing. Bezier eases out of the top *and into the ground*, so the last two-frame step is only 0.26 m: the ball slows down before it hits, which is physically wrong and reads as soft. Linear moves the same 0.58 m every two frames, which reads as mechanical. Quad ease-in accelerates the whole way down, ending with a 1.07 m step into the ground, which is what gravity does. The same three keys produce three different personalities.

<figure markdown="span">
  ![The ball's position on every second frame from the top (frame 1) to the ground (frame 13) under three interpolations](images/3d-animation/fig_spacing.png){ loading=lazy }
  <figcaption>The ball's position on every second frame from the top (frame 1) to the ground (frame 13) under three interpolations</figcaption>
</figure>

*Figure 2.1. The heights printed by the script, rendered in Blender as one ball per two frames. Bezier bunches the balls at both ends, so the ball slows before it hits; Linear spaces them evenly; Quad ease-in spreads them wider and wider as the ball accelerates into the ground.*

## Bezier handles

Each Bezier key has two handles that set the slope (speed) and curvature on either side. Handle types:

| Handle type | Behaviour | When to use |
| --- | --- | --- |
| Auto Clamped (default) | Smooth, and flattens at peaks and valleys so the curve never overshoots the key | General starting point |
| Auto | Smooth through the key, may overshoot | Rarely; can cause unwanted drift |
| Aligned | Two handles stay in a straight line but can have different lengths | Smooth keys you want to shape by hand |
| Free | Handles move independently, giving a sharp corner | Impacts, direction changes, the bottom of a bounce |
| Vector | Each handle points at its neighbour key, giving straight segments | Mechanical motion, sharp contacts |

The bottom of a bounce is the textbook case for **broken** (free or vector) handles: the curve should come in steep and leave steep, forming a sharp V, because the ball changes direction instantly.

## Reading curve shapes

The slope of an F-curve is speed; its curvature is acceleration. Learn these shapes and you can diagnose motion without playing it.

| Curve shape | What you see in playback |
| --- | --- |
| Flat | A hold: no motion |
| Straight diagonal | Constant speed |
| Gets steeper | Acceleration (ease in to the next key) |
| Gets flatter | Deceleration (ease out) |
| Sharp V or peak | An instant change of direction: impact or bounce |
| Rounded peak | A gradual turn-around, like the top of a jump |
| Small bump past the key | Overshoot, then settle |
| Unexpected wiggle between keys | A pop or wobble, usually a mistake |

## Essential Graph Editor tools

- **View All (Home) and Frame Selected (Numpad .)** to see curves, and **Normalize** to show curves of very different ranges on the same scale.
- **Only Show Selected** and channel filters, so you work on one or two curves at a time.
- **Key ▸ Snap** to snap keys to whole frames. Keys on fractional frames are a common cause of jitter in game exports.
- **Key ▸ Clean Channels and Decimate** to reduce dense keys from motion capture or baking (chapter 12).
- **Slider operators** (Blend to Neighbor, Ease, Blend Offset, Push/Pull and others, under Key ▸ Blend), which nudge selected keys toward their neighbours or exaggerate them. These are the 3D animator’s equivalent of a tween machine.
- **F-curve modifiers** in the sidebar (N): Cycles (repeat a curve, used for loops in chapter 8), Noise (procedural shake, used for camera work in chapter 11), Stepped (fake low frame rate), Envelope, Generator and Limits.
- **Extrapolation** (Shift E): Constant holds the first and last values; Linear continues the end slopes forever; Make Cyclic adds a Cycles modifier.

## Rotation channels and gimbal lock

Euler rotation stores three angles applied in an order (XYZ by default). When the middle axis turns 90 degrees, the first and last axes line up and you lose a degree of freedom: **gimbal lock**. Symptoms include a control that suddenly flips, or a curve that jumps by 180 or 360 degrees.

Fixes, in order of preference: choose a rotation order that puts the axis that turns least in the middle (for a head, often YXZ or ZXY depending on the rig’s axes); use **Discontinuity (Euler) Filter** in the Graph Editor (Channel ▸ Discontinuity (Euler) Filter) to remove 360-degree jumps; or switch a bone to quaternion rotation, which never locks but gives you four curves that are hard to edit by hand. Most character rigs use Euler on controls and quaternion on deform bones.

## Exercises

1. **Three personalities.** Key a cube moving 5 m along X in 24 frames. Make three copies: one linear, one default Bezier, one with a slow start and a sharp stop. Describe each in one adjective.
2. **Curve reading.** Sketch the Z curve of a ball that bounces three times, losing height each time. Mark where the handles should be broken.
3. **Script it.** Change the script above so the ball bounces twice with the second bounce at half height, and print the values at frames 13 to 25.
