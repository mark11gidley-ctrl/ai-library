# Chapter 10: Animation


Animation in Blender is values changing over time, stored as **keyframes** on **F-curves**, grouped in **actions**. A game needs short, looping clips with clean names, such as Walk, Run and Idle, that the engine can blend and switch between. This chapter keys the Walker's walk cycle and idle, using the Blender 5 animation system with **slotted actions**, and shows the parts of the API that changed in Blender 5.0.

## 10.1 Keyframes

Hover over any property and press **I** to insert a keyframe at the current frame; a keyed property turns yellow, and green when animated but not keyed on this frame. In the 3D Viewport, **I** keys the selected objects' or bones' transforms. Move to another frame, change the value, key again, and Blender interpolates between.

The editors:

| Editor | Use |
| --- | --- |
| Timeline | Play (Space), scrub, set the frame range |
| Dope Sheet | Keyframe timing: move, copy, scale keys in time |
| Graph Editor | The shape of each F-curve: easing, overshoot, cycles |
| NLA Editor | Arrange whole actions as strips, layer and blend them |

## 10.2 F-curves and interpolation

An **F-curve** is one animated value, such as the Z location of the pelvis, as a curve over time. Each keyframe has handles that shape the curve. **T** in the Graph Editor sets interpolation for the selected keys:

| Interpolation | Shape | Use |
| --- | --- | --- |
| Bezier (default) | Smooth ease in and out | Most motion |
| Linear | Straight line, constant speed | Feet sliding on the ground, conveyor belts, spinning |
| Constant | Jumps at each key | Blinking lights, stepped animation |

The default handle type, **Auto Clamped**, never overshoots at a key that is a peak or a valley. It can still dip between two equal keys if the next key pulls the handle, which the project meets below.

F-curves can have **modifiers**. The **Cycles** modifier repeats the curve forever, which is how you make looping clips without keying every loop. A clean loop needs the last key to equal the first, one cycle length later.

## 10.3 Actions and slots in Blender 5

An **action** is a reusable clip of animation, such as Walk. Since Blender 4.4 actions are **slotted**: one action can hold animation for several data-blocks, each in its own **slot**, and the keys live in a **channelbag** for each slot. Since Blender 5.0, the old shortcut `action.fcurves` is gone. To reach an action's F-curves in Python:

```python
from bpy_extras import anim_utils
channelbag = anim_utils.action_get_channelbag_for_slot(action, slot)
for fcurve in channelbag.fcurves:
    print(fcurve.data_path, fcurve.array_index)
```

When you assign an action to an object (`ob.animation_data.action = action`), Blender picks or creates a suitable slot, and `ob.animation_data.action_slot` tells you which. Most tutorials and add-ons written before 2025 use `action.fcurves` and fail on Blender 5.x with an `AttributeError`.

Give each game clip **Fake User** (the shield icon beside its name) so it is saved even when not assigned, and set its **Manual Frame Range**, which exporters use as the clip length.

## 10.4 The walk cycle

A walk cycle has four key poses per step. For one leg:

1. **Contact**: heel strikes, foot in front, body at its lowest.
2. **Down and passing**: the foot is under the body, carrying the weight, while the other leg swings past.
3. **Toe off**: the foot is behind, about to lift.
4. **Swing**: the foot is in the air, moving forward to the next contact.

The other leg does the same half a cycle later. For an **in-place** cycle, which is what most games want, the body stays at the origin and the planted foot slides backward at constant speed; the game moves the character forward at the matching speed. The stride length divided by the time the foot is planted gives that speed. If the game's speed does not match, the feet appear to skate.

The pelvis bobs down at each contact and up at each passing pose. Because the Walker's legs are fully straight at rest, the pelvis must stay lower than rest throughout, or the IK chain cannot reach the feet and lifts them off the floor. That is true of any IK leg: a straight leg has nowhere to go.

## 10.5 Running project: Walk and Idle

The Walk action loops in 24 frames, one second at 24 fps, with a 40 cm stride. The Idle loops in 48 frames with a slow bob and a little sway of the guns.

```python
# file: walker_animate.py
"""Chapter 10: key a looping walk cycle and an idle, the Blender 5 way (slotted actions)."""
import math
import bpy
from bpy_extras import anim_utils
from mathutils import Vector

bpy.ops.wm.open_mainfile(filepath="walker_rig.blend")
scene = bpy.context.scene
scene.render.fps = 24
rig = bpy.data.objects["WalkerRig"]
pose = rig.pose.bones
rig.animation_data_create()

def set_offset(pb, offset):
    """Place a root-parented control `offset` metres from rest, in armature axes."""
    rest_rot = pb.bone.matrix_local.to_3x3()
    pb.location = rest_rot.inverted() @ Vector(offset)

def key(pb, frame, offset=None, rot_z=None):
    if offset is not None:
        set_offset(pb, offset)
        pb.keyframe_insert("location", frame=frame)
    if rot_z is not None:
        pb.rotation_mode = "XYZ"
        pb.rotation_euler = (0, 0, math.radians(rot_z))
        pb.keyframe_insert("rotation_euler", frame=frame)

def new_action(name):
    action = bpy.data.actions.new(name)
    action.use_fake_user = True                # keep it even when unassigned
    rig.animation_data.action = action          # Blender also assigns a slot
    return action

def finish(action, cycle_end):
    """Cyclic F-curves; linear foot slides so the stance foot never skates."""
    slot = rig.animation_data.action_slot
    channelbag = anim_utils.action_get_channelbag_for_slot(action, slot)
    for fc in channelbag.fcurves:
        fc.modifiers.new("CYCLES")
        for kp in fc.keyframe_points:
            kp.interpolation = "BEZIER"
    action.frame_range = (1, cycle_end)
    action.use_frame_range = True               # exporters read this range
    return channelbag

# Walk: one stride every 12 frames, a full cycle in 24 (one second).
STRIDE = 0.40                                  # metres the stance foot slides
walk = new_action("Walk")
for side, phase in (("L", 0), ("R", 12)):
    foot = pose[f"foot_ik.{side}"]
    f = lambda frame: 1 + (frame + phase) % 24
    key(foot, f(0), (0, -STRIDE / 2, 0.0))      # heel strike, foot in front
    key(foot, f(12), (0, STRIDE / 2, 0.0))      # toe off, foot behind
    key(foot, f(18), (0, 0.0, 0.12))            # swing: lifted, passing
    first = (0, STRIDE / 2 if phase else -STRIDE / 2, 0.0)
    key(foot, 25, first)                        # frame 25 = frame 1: clean loop
# The legs are straight at rest, so the pelvis must drop to let the knees bend.
for frame, z, tilt in ((1, -0.08, 4), (7, -0.04, 0), (13, -0.08, -4), (19, -0.04, 0), (25, -0.08, 4)):
    key(pose["pelvis"], frame, (0, 0, z), rot_z=tilt)
bag = finish(walk, 24)
HEEL_STRIKE = {"L": {1, 25}, "R": {13}}          # stance runs heel strike -> toe off
for fc in bag.fcurves:
    for side, frames in HEEL_STRIKE.items():
        if fc.data_path == f'pose.bones["foot_ik.{side}"].location':
            for kp in fc.keyframe_points:
                if int(kp.co.x) in frames:
                    kp.interpolation = "LINEAR"     # flat, constant-speed stance

# Idle: slow breathing bob and a little gun sway, two seconds long.
for pb in pose:
    pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0)
    pb.rotation_euler = (0, 0, 0)
idle = new_action("Idle")
for frame, z in ((1, 0.0), (25, -0.015), (49, 0.0)):
    key(pose["pelvis"], frame, (0, 0, z))
for frame, angle in ((1, 0), (25, 3), (49, 0)):
    key(pose["gun.L"], frame, rot_z=angle)
    key(pose["gun.R"], frame, rot_z=-angle)
finish(idle, 48)

# Inspect: every action, its slot, and its F-curves (action.fcurves is gone in 5.x).
for action in (walk, idle):
    for slot in action.slots:
        cb = anim_utils.action_get_channelbag_for_slot(action, slot)
        keys = sum(len(fc.keyframe_points) for fc in cb.fcurves)
        print(f"{action.name}: slot '{slot.identifier}', {len(cb.fcurves)} F-curves, "
              f"{keys} keys, frames {tuple(int(f) for f in action.frame_range)}")

# Play the walk and sample the left ankle at the key poses.
rig.animation_data.action = walk
for frame in (1, 7, 13, 19, 25):
    scene.frame_set(frame)
    ankle = rig.matrix_world @ pose["foot.L"].head
    print(f"frame {frame:2d}: left ankle y={ankle.y:+.3f} z={ankle.z:.3f}  "
          f"pelvis z={(rig.matrix_world @ pose['pelvis'].head).z:.3f}")

# Stash Idle on an NLA track so both actions travel with the file and exporters.
track = rig.animation_data.nla_tracks.new()
track.name = "Idle"
track.strips.new("Idle", 1, idle)
track.mute = True
scene.frame_start, scene.frame_end = 1, 24
bpy.ops.wm.save_as_mainfile(filepath="walker_anim.blend")
```

Output:

```text
Walk: slot 'OBWalkerRig', 12 F-curves, 54 keys, frames (1, 24)
Idle: slot 'OBWalkerRig', 9 F-curves, 27 keys, frames (1, 48)
frame  1: left ankle y=-0.200 z=0.100  pelvis z=0.870
frame  7: left ankle y=+0.000 z=0.100  pelvis z=0.910
frame 13: left ankle y=+0.200 z=0.100  pelvis z=0.870
frame 19: left ankle y=+0.000 z=0.220  pelvis z=0.910
frame 25: left ankle y=-0.200 z=0.100  pelvis z=0.870
```

Reading the samples: at frame 1 the left ankle is 20 cm in front (y = −0.200), at frame 13 it is 20 cm behind, in between it passes the middle at floor height, and at frame 19 it is lifted to 22 cm in the swing. Frame 25 matches frame 1 exactly, so the loop is seamless. The pelvis alternates between 0.870 and 0.910 m.

Three problems came up while writing this script, and each is a classic:

1. **Overextended legs.** A first version bobbed the pelvis 2 cm *above* rest at the passing pose. The leg could not reach, and the planted foot rose 2 cm off the floor at frame 7. Keeping the pelvis below rest fixed it.
2. **A loop that was not a loop.** The Cycles modifier repeats from the first key to the last key. Without a key at frame 25 equal to frame 1, the left foot's cycle was 18 frames long and the right foot's 12, so the feet drifted apart. Adding the closing key made both cycles 24 frames.
3. **A foot that sank.** With Bezier keys, the planted foot's height dipped 2 cm below the floor between contact and toe off, because the swing key after it bent the handle. Setting the key at heel strike to **Linear** makes the whole planted phase flat and constant-speed.

## 10.6 The NLA Editor

The **Nonlinear Animation** editor arranges actions as **strips** on **tracks**, like clips in a video editor. You can blend a layer of gun recoil over the walk, or sequence a cut scene. For export, the NLA is also where you **stash** actions: pushing an action down to a track keeps it attached to the object. The glTF exporter's default mode exports every action that is active or stashed on the object as its own animation, named after the action.

The script stashes Idle on a muted NLA track and leaves Walk active. Chapter 12 shows both arriving in the `.glb`.

## 10.7 Shape keys

**Shape keys** store alternative vertex positions for a mesh, such as a blink or a dented panel, and blend between them with a value from 0 to 1. They export to glTF as **morph targets** and to FBX as blend shapes. Game uses include facial expressions, corrective shapes for elbows and damage states. Add them in **Object Data > Shape Keys**: the first is the **Basis**, and each new key is edited in Edit Mode while it is selected. Animate the key's value like any other property. Keep their number low; every morph target costs memory and GPU time in the engine.

## 10.8 Walkthrough: the Graph Editor

The Graph Editor is where animation goes from "moving" to "feeling right".

1. Select the rig, enter Pose Mode, select `foot_ik.L`, and open a **Graph Editor** (in the Animation workspace, change the Dope Sheet to it, or Ctrl+Tab in the Dope Sheet).
2. In the channel list on the left, click the `Z Location` channel only. **Home** frames its curve.
3. Select a key and press **V** for the handle type menu (Auto Clamped, Vector, Aligned, Free) or **T** for interpolation.
4. With **Shift+E** add a cyclic extrapolation, the same as the Cycles modifier the script adds.
5. Use the **View > Only Selected Keyframes Handles** option to reduce clutter, and **N** for the sidebar, which shows the exact frame and value of the active key and its F-curve modifiers.

The **Dope Sheet** is the right place for timing: **G** moves keys, **S** scales their timing around the current frame, and **Shift+D** duplicates them. The Graph Editor is the right place for spacing and easing.

<figure markdown="span">
  ![The walk cycle's four key poses, rendered from the side by the script in 10.9: contact, passing, contact and passing (frames 1, 7, 13 and 19). The near leg is the left one; the pelvis is lowest at the contacts.](images/blender/fig_walk_sheet.png){ loading=lazy }
  <figcaption>The walk cycle's four key poses, rendered from the side by the script in 10.9: contact, passing, contact and passing (frames 1, 7, 13 and 19). The near leg is the left one; the pelvis is lowest at the contacts.</figcaption>
</figure>

## 10.9 A contact sheet from Python

A **contact sheet** puts key poses side by side so you can review timing and silhouettes at a glance, and share them with a team. This script renders the walk's four key frames from the side and tiles them into one image with NumPy:

```python
# file: contact_sheet.py
"""Chapter 10: render the walk's key poses and tile them into one contact sheet."""
import os
import numpy as np
import bpy

bpy.ops.wm.open_mainfile(filepath="walker_render.blend")
scene = bpy.context.scene
scene.render.resolution_x, scene.render.resolution_y = 320, 360
scene.render.resolution_percentage = 100
scene.cycles.samples = 16
cam = scene.camera
cam.location = (3.4, 0.0, 1.0)                   # side view: the stride reads best
os.makedirs("renders", exist_ok=True)

FRAMES = (1, 7, 13, 19)                          # contact, passing, contact, passing
tiles = []
for frame in FRAMES:
    scene.frame_set(frame)
    path = os.path.abspath(f"renders/walk_{frame:02d}.png")
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    img = bpy.data.images.load(path)
    px = np.empty(img.size[0] * img.size[1] * 4, dtype=np.float32)
    img.pixels.foreach_get(px)
    tiles.append(px.reshape(img.size[1], img.size[0], 4))

sheet = np.concatenate(tiles, axis=1)            # side by side, left to right
h, w = sheet.shape[:2]
out = bpy.data.images.new("WalkSheet", w, h)
out.pixels.foreach_set(sheet.ravel())
out.filepath_raw = "renders/walk_contact_sheet.png"
out.file_format = "PNG"
out.save()
print(f"Contact sheet {w}x{h} from frames {FRAMES}")
```

Output:

```text
Contact sheet 1280x360 from frames (1, 7, 13, 19)
```

## 10.10 Animation principles for game characters

The classic principles of animation apply to games, with a twist: game animation must respond instantly to input and loop or blend cleanly.

| Principle | In the Walker's walk | In games generally |
| --- | --- | --- |
| Weight | The pelvis drops at each contact | Heavier characters drop further and recover slower |
| Timing | One second per cycle | Faster cycles read as lighter, smaller or more energetic |
| Overlap and follow-through | The guns could lag the torso by a frame or two | Antennas, cables and cloth add life cheaply |
| Anticipation | None in a loop | Keep it short in attacks so input still feels responsive |
| Arcs | Feet lift in an arc during the swing | Arcs read as natural; straight lines read as mechanical (which may suit a mech) |

Keep game clips short, start and end in poses that blend well with neighbours, and match the movement speed in code to the stride, as section 10.4 explains.

## 10.11 Common animation mistakes

| Mistake | Symptom | Fix |
| --- | --- | --- |
| Loop's last key differs from the first | A pop every cycle | Add a closing key one cycle later equal to the first |
| Both first and last frame exported in a loop | A one-frame hitch | Set the action's frame range to end one frame before the closing key, as the Walker does (1 to 24 with the closing key at 25) |
| IK target out of reach | Foot lifts or slides | Lower the pelvis or shorten the stride |
| Keys on control bones only, export without sampling | Legs do not move in the engine | Export with sampling on, or bake the action |
| Different speed in game and animation | Foot skating | Match the game speed to stride ÷ stance time |

## Exercises

1. **A run from the walk.** Write a script that copies the Walk action as Run and squeezes its keys into a 16-frame cycle by scaling the frame of every key and handle around frame 1. Sample the left ankle at frames 1, 5, 9, 13 and 17 to check that the loop still closes. What else would make it read as a run rather than a fast walk?
2. **Root motion.** Change the walk so the `root` bone moves forward 0.8 m over the 24 frames and the planted feet stay still in world space. What must the game do differently with a root-motion clip compared with an in-place one?
3. **Gun recoil layer.** Make a 6-frame action `Fire` that kicks `gun.L` back 5 cm and returns, and add it on an NLA track above Walk with **Add** blending. Play both together. How would you play the same thing in an engine?
4. **Overlap on the guns.** Add a follow-through to the Walk: key `gun.L` and `gun.R` rotating 2 degrees on X, one frame after each pelvis drop. Render a new contact sheet and describe the difference.
5. **Graph Editor drill.** In the Graph Editor, change the swing foot's lift so it rises quickly and lowers slowly, using handles only. Then do the same in Python by setting `handle_left` and `handle_right` on the swing key of the `Z Location` F-curve.
