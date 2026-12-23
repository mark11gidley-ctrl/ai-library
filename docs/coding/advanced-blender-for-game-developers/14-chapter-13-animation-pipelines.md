# Chapter 13: Animation pipelines


Chapters 11 and 12 built a rig that animators enjoy and a skin that deforms well. Neither reaches the player directly. What ships is a set of clips: named, trimmed, looped, baked to the deform skeleton, with gameplay events attached, and exported so the engine can find each one by name. The steps between "the animator is happy" and "the engine plays it" are the animation pipeline, and most animation bugs in games are pipeline bugs: a loop that hitches, a character that drifts off its capsule, a clip that exports with the controls still attached, a footstep sound that plays half a stride late.

This chapter builds that pipeline for the Scavenger. It starts inside Blender 5.3's layered actions, because every script that touches animation now has to deal with layers, strips, channelbags and slots. It then makes a seven-clip animation set, extracts root motion, bakes the IK control rig down to plain bone keys, layers an additive flinch on top of the walk, imports and retargets a motion capture file, turns markers into events, and exports the library as one glTF animation per clip, measuring what each sampling option costs.

## 13.1 Actions in 5.3: layers, strips, channelbags and slots

Book one, chapter 10 introduced slotted actions and showed that `action.fcurves` is gone. Here is the full structure, because pipeline code has to read and write it directly:

| Level | Python | What it holds |
| --- | --- | --- |
| Action | `bpy.data.actions["walk"]` | Frame range, cyclic flag, pose markers, custom properties, slots, layers |
| Slot | `action.slots` | "Who this animation is for": a name plus an ID type (object, shape key, material) |
| Layer | `action.layers` | In 5.3, at most one; reserved for future layered animation |
| Strip | `layer.strips` | In 5.3, one keyframe strip per layer |
| Channelbag | `strip.channelbags` | The F-curves and channel groups for one slot |
| F-curve | `channelbag.fcurves` | Keys for one property channel, such as `pose.bones["hips"].location[2]` |

The manual puts the distinction in one sentence: "The Action name describes the animation, the Slot names describe the subjects of that animation." Slots let one action animate several data-blocks together. A breathing cycle that moves the chest bone and drives a `breathe_in` shape key is one performance, so it can live in one action with two slots:

```python
# file: ch13_layered_actions.py
"""Chapter 13: Blender 5.3 actions from the inside: layers, strips, slots, channelbags."""
import bpy
from bpy_extras import anim_utils
import adv_common as C

C.reset()
rig = C.make_scavenger_armature()
body = C.make_scavenger_base()
body.shape_key_add(name="Basis")
body.shape_key_add(name="breathe_in")

# One action for a whole performance: the rig and the body's shape keys,
# each in its own slot. Build every level explicitly.
act = bpy.data.actions.new("Breathe")
print(f"new action: layered={act.is_action_layered} legacy={act.is_action_legacy} empty={act.is_empty}")
layer = act.layers.new("Base")
try:
    act.layers.new("Extra")
except RuntimeError as e:
    print("second layer:", str(e).strip().replace("Error: ", ""))
strip = layer.strips.new(type='KEYFRAME')
s_rig = act.slots.new(id_type='OBJECT', name="Scavenger_Rig")
s_key = act.slots.new(id_type='KEY', name="Key")
print("slots:", [(s.identifier, s.target_id_type) for s in act.slots])

# Two ways to key: the strip's key_insert (no RNA lookup, needs no object) ...
for frame, z in ((1, 0.0), (25, 0.012), (49, 0.0)):
    strip.key_insert(s_rig, 'pose.bones["chest"].location', 1, z, frame)   # Y = along the bone
for frame, v in ((1, 0.0), (25, 1.0), (49, 0.0)):
    strip.key_insert(s_key, 'key_blocks["breathe_in"].value', 0, v, frame)

# ... or the familiar keyframe_insert, once the ID uses the action and a slot.
rig.animation_data_create()
rig.animation_data.action = act
rig.animation_data.action_slot = s_rig
pb = rig.pose.bones["head"]
for frame, w in ((1, 1.0), (25, 0.9998), (49, 1.0)):
    pb.rotation_quaternion = (w, (1 - w * w) ** 0.5, 0, 0)
    pb.keyframe_insert("rotation_quaternion", frame=frame)
key = body.data.shape_keys
key.animation_data_create()
key.animation_data.action = act
key.animation_data.action_slot = s_key
act.use_fake_user = True
act.use_frame_range, act.frame_range = True, (1, 48)
act.use_cyclic = True

# Inspect: layers -> strips -> channelbags (one per slot) -> F-curves.
for L in act.layers:
    for st in L.strips:
        for cb in st.channelbags:
            groups = [g.name for g in cb.groups]
            print(f"layer '{L.name}' strip {st.type} slot '{cb.slot.identifier}': "
                  f"{len(cb.fcurves)} F-curves, groups {groups}")
            for fc in cb.fcurves:
                print(f"    {fc.data_path}[{fc.array_index}] keys "
                      f"{[(int(k.co.x), round(k.co.y, 4)) for k in fc.keyframe_points]}")
# The helper that replaces the removed action.fcurves, as in book one:
cb = anim_utils.action_get_channelbag_for_slot(act, s_rig)
print(f"helper finds {len(cb.fcurves)} rig F-curves; users of the action: {act.users}")
print("suitable slots for the body's Key:", [s.identifier for s in key.animation_data.action_suitable_slots])

bpy.context.scene.frame_set(25)
print(f"frame 25: chest moved {rig.pose.bones['chest'].location.y:.4f} m along its bone, "
      f"breathe_in {key.key_blocks['breathe_in'].value:.2f}")
```

```text
new action: layered=True legacy=True empty=True
second layer: An Action may not have more than one layer
slots: [('OBScavenger_Rig', 'OBJECT'), ('KEKey', 'KEY')]
layer 'Base' strip KEYFRAME slot 'OBScavenger_Rig': 5 F-curves, groups ['head']
    pose.bones["head"].rotation_quaternion[0] keys [(1, 1.0), (25, 0.9998), (49, 1.0)]
    pose.bones["head"].rotation_quaternion[1] keys [(1, 0.0), (25, 0.02), (49, 0.0)]
    pose.bones["head"].rotation_quaternion[2] keys [(1, 0.0), (25, 0.0), (49, 0.0)]
    pose.bones["head"].rotation_quaternion[3] keys [(1, 0.0), (25, 0.0), (49, 0.0)]
    pose.bones["chest"].location[1] keys [(1, 0.0), (25, 0.012), (49, 0.0)]
layer 'Base' strip KEYFRAME slot 'KEKey': 1 F-curves, groups []
    key_blocks["breathe_in"].value[0] keys [(1, 0.0), (25, 1.0), (49, 0.0)]
helper finds 5 rig F-curves; users of the action: 3
suitable slots for the body's Key: ['KEKey']
frame 25: chest moved 0.0120 m along its bone, breathe_in 1.00
```

Points to take from the output:

- **A new action is empty and counts as both kinds.** `is_action_layered` and `is_action_legacy` are both true until something is added. Do not use either flag alone to decide how to read an action.
- **One layer only.** The second `layers.new()` raises "An Action may not have more than one layer". The manual says layers and strips are "not currently exposed in the UI" and exist "in preparation for future animation features". Treat them as fixed plumbing: one layer, one keyframe strip.
- **Slot identifiers carry the ID type.** The rig's slot is `OBScavenger_Rig` and the shape key slot is `KEKey`. The two-letter prefix is the ID code, which is why two slots may share a name if their types differ.
- **Two ways to key.** `strip.key_insert(slot, data_path, index, value, frame)` writes keys with no object assigned and no property lookup, which is what an importer or a procedural generator wants. `pose_bone.keyframe_insert()` needs the ID to use the action and a slot first, and creates channel groups (the `head` group above) as the UI does.
- **The helper is the stable path.** `bpy_extras.anim_utils.action_get_channelbag_for_slot(action, slot)` returns the channelbag, or `None` if the slot has no animation. Use it, and `action_ensure_channelbag_for_slot` when writing, instead of indexing `layers[0].strips[0]` by hand, so your code survives when Blender starts using more layers.

## 13.2 An animation set for a game character

A game character's clips are a contract with gameplay code. Programmers wire states to clip names, designers tune speeds to clip distances, and audio hooks events to frames. Settle these before animating:

| Decision | Scavenger choice | Why |
| --- | --- | --- |
| Frame rate | 24 fps authored, sampled at export | Engines play at any rate; clips are resampled |
| Naming | lower_snake_case verbs: `idle`, `walk`, `run`, `jump`, `attack`, `hit`, `die` | Names become state-machine keys; no spaces, no version numbers |
| Variants | `attack_02`, `idle_look` later, never `attack_final` | Sort and filter by prefix |
| Loops | `use_cyclic` on, range includes the repeated first pose | Seamless wrap on export |
| Travel | Walk 1.2 m/s, run 2.4 m/s, measured | Gameplay sets move speed from these |
| Skeleton | Deform bones plus a `root` at the floor | Root motion and a clean engine hierarchy |

The set is animated on a compact control rig: the chapter 11 ideas reduced to what a script can key, a `root` bone at the floor, IK feet with knee poles, and FK arms. `ch13_anim_set.py` keys seven clips procedurally. The walk and run are travelling cycles: the hips move forward and each planted foot stays fixed in the world.

```python
# file: ch13_anim_set.py
"""Chapter 13: a game animation set for the Scavenger on a compact control rig."""
import math
import bpy
from mathutils import Matrix, Vector
import adv_common as C

C.reset()
body = C.make_scavenger_base()
rig = C.make_scavenger_armature(body)
arm = rig.data
# Skeleton v2: a deform `root` at the floor above the hips, for root motion.
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='EDIT')
eb = arm.edit_bones
root = eb.new("root")
root.head, root.tail = (0, 0, 0), (0, 0.25, 0)
eb["hips"].parent = root
for s, x in (("L", 0.11), ("R", -0.11)):
    f = eb.new(f"foot_ik.{s}")                       # controls: not deforming
    f.head, f.tail, f.parent = eb[f"foot.{s}"].head, eb[f"foot.{s}"].tail, root
    p = eb.new(f"knee_pole.{s}")
    p.head, p.tail, p.parent = (x, -0.6, 0.5), (x, -0.7, 0.5), f
    f.use_deform = p.use_deform = False
bpy.ops.object.mode_set(mode='POSE')
pb = rig.pose.bones
for s in ("L", "R"):
    ik = pb[f"shin.{s}"].constraints.new('IK')
    ik.target, ik.subtarget, ik.chain_count = rig, f"foot_ik.{s}", 2
    ik.pole_target, ik.pole_subtarget = rig, f"knee_pole.{s}"
    cr = pb[f"foot.{s}"].constraints.new('COPY_ROTATION')
    cr.target, cr.subtarget = rig, f"foot_ik.{s}"
    best = min(range(-180, 180, 2), key=lambda a: (setattr(ik, "pole_angle", math.radians(a)),
               bpy.context.view_layer.update(),
               (pb[f"shin.{s}"].tail - arm.bones[f"shin.{s}"].tail_local).length)[2])
    ik.pole_angle = math.radians(best)
bpy.ops.object.mode_set(mode='OBJECT')
rig.animation_data_create()

def reset_pose():
    for p in pb:
        p.location, p.rotation_quaternion, p.scale = (0, 0, 0), (1, 0, 0, 0), (1, 1, 1)

def aim(name, direction):
    """Rotate a bone (with its parent already posed) to point along `direction`."""
    bpy.context.view_layer.update()
    p = pb[name]
    cur = (p.matrix.to_3x3() @ Vector((0, 1, 0)))
    q = cur.rotation_difference(Vector(direction).normalized())
    p.matrix = Matrix.Translation(p.matrix.translation) @ q.to_matrix().to_4x4() @ p.matrix.to_3x3().to_4x4()

def key_all(frame, bones):
    bpy.context.view_layer.update()
    for n in bones:
        pb[n].keyframe_insert("location", frame=frame)
        pb[n].keyframe_insert("rotation_quaternion", frame=frame)

def arms_down(swing=0.0, bend=20.0):
    for s, x in (("L", 1), ("R", -1)):
        sw = swing * (1 if s == "L" else -1)
        aim(f"upper_arm.{s}", (0.35 * x, math.sin(math.radians(sw)), -1.0))
        aim(f"forearm.{s}", (0.2 * x, math.sin(math.radians(sw + bend)) * 1.0 - 0.1, -1.0))

def set_loc(name, world_offset):
    """Offset a bone from rest by a world-space vector (root at origin, no rotation)."""
    p = pb[name]
    p.location = p.bone.matrix_local.to_3x3().inverted() @ Vector(world_offset)

BODY = ["root", "hips", "spine", "chest", "neck", "head", "foot_ik.L", "foot_ik.R",
        "upper_arm.L", "forearm.L", "upper_arm.R", "forearm.R"]
ACTIONS = {}

def new_action(name, length, loop):
    act = bpy.data.actions.new(name)
    act.use_fake_user = True
    # A cyclic range includes the duplicated first pose one loop later
    # (1-25 for a 24-frame walk), so exporters write a seamless loop.
    act.use_frame_range, act.use_cyclic = True, loop
    act.frame_range = (1, length + 1 if loop else length)
    rig.animation_data.action = act
    ACTIONS[name] = act
    reset_pose()
    return act

def cycle(name, frames, dist, lift, drop, swing, lean):
    """A travelling cycle: hips move forward (-Y), feet plant in the world."""
    act = new_action(name, frames, True)
    half = frames // 2
    for f in range(1, frames + 2, 2):
        t = (f - 1) / frames
        reset_pose()
        set_loc("hips", (0, -dist * t, -drop + 0.015 * math.cos(4 * math.pi * t)))
        pb["spine"].rotation_quaternion = Matrix.Rotation(math.radians(lean), 3, 'X').to_quaternion()
        for s, phase in (("L", 0.0), ("R", 0.5)):
            u = (t + phase) % 1.0                    # 0..0.5 stance, 0.5..1 swing
            k = math.floor(t + phase)                # which step this foot is on
            plant = -dist * 0.25 - dist * (k - phase)  # where it is (or was last) planted
            if u < 0.5:
                y, z = plant, 0.0
            else:
                w = (u - 0.5) * 2
                y, z = plant - dist * (0.5 * (1 - math.cos(math.pi * w))), lift * math.sin(math.pi * w)
            set_loc(f"foot_ik.{s}", (0, y, z))
        arms_down(swing * math.cos(2 * math.pi * t))
        key_all(f, BODY)
    # Footsteps: heel strike frames, read by the engine for sound and dust.
    act.pose_markers.new("footstep_L").frame = 1
    act.pose_markers.new("footstep_R").frame = 1 + half
    return act

# The IK target is the ankle, so the stride is limited by leg length (0.82 m):
# a longer stride or a higher pelvis overextends the leg and the foot slides.
cycle("walk", 24, 1.2, 0.10, 0.08, 18, 4)       # 1.2 m/s
cycle("run", 16, 1.6, 0.20, 0.15, 40, 12)       # 2.4 m/s, a jog

act = new_action("idle", 48, True)
for f in (1, 25, 49):
    reset_pose()
    set_loc("hips", (0, 0, -0.03 - 0.012 * (f == 25)))
    pb["chest"].rotation_quaternion = Matrix.Rotation(math.radians(2 if f == 25 else 0), 3, 'X').to_quaternion()
    for s, x in (("L", 0.13), ("R", -0.13)):
        set_loc(f"foot_ik.{s}", (x - (0.11 if s == "L" else -0.11), 0, 0))
    arms_down(0, 15 + 5 * (f == 25))
    key_all(f, BODY)

act = new_action("jump", 30, False)
for f, hz, fz in ((1, -0.05, 0), (8, -0.28, 0), (12, 0.10, 0.0), (16, 0.45, 0.30),
                  (21, 0.10, 0.05), (24, -0.28, 0), (30, -0.05, 0)):
    reset_pose()
    set_loc("hips", (0, 0, hz))
    for s in ("L", "R"):
        set_loc(f"foot_ik.{s}", (0, 0, fz))
    arms_down(-60 if hz > 0.2 else 10, 30)
    key_all(f, BODY)
act.pose_markers.new("takeoff").frame = 12
act.pose_markers.new("land").frame = 24

act = new_action("attack", 20, False)
for f, wind in ((1, 0), (7, -70), (11, 85), (20, 0)):
    reset_pose()
    set_loc("hips", (0, 0, -0.06))
    pb["chest"].rotation_quaternion = Matrix.Rotation(math.radians(wind * 0.3), 3, 'Z').to_quaternion()
    arms_down(0, 20)
    aim("upper_arm.R", (-0.3, math.sin(math.radians(-wind)), -math.cos(math.radians(wind)) * 0.6))
    key_all(f, BODY)
act.pose_markers.new("hit_frame").frame = 11

act = new_action("hit", 12, False)
for f, back in ((1, 0), (3, 1), (12, 0)):
    reset_pose()
    set_loc("hips", (0, 0.05 * back, -0.05))
    pb["chest"].rotation_quaternion = Matrix.Rotation(math.radians(-18 * back), 3, 'X').to_quaternion()
    pb["head"].rotation_quaternion = Matrix.Rotation(math.radians(-15 * back), 3, 'X').to_quaternion()
    arms_down(30 * back, 25)
    key_all(f, BODY)

act = new_action("die", 40, False)
for f, fall in ((1, 0.0), (10, 0.25), (25, 0.85), (40, 1.0)):
    reset_pose()
    set_loc("hips", (0, 0.35 * fall, -0.72 * fall))
    pb["hips"].rotation_quaternion = Matrix.Rotation(math.radians(-75 * fall), 3, 'X').to_quaternion()
    for s in ("L", "R"):
        set_loc(f"foot_ik.{s}", (0, -0.3 * fall, 0.0))
    arms_down(70 * fall, 10)
    key_all(f, BODY)

for name, a in ACTIONS.items():
    rig.animation_data.action = a
    n = sum(len(fc.keyframe_points) for L in a.layers for st in L.strips
            for cb in st.channelbags for fc in cb.fcurves)
    print(f"{name:7s} frames {int(a.frame_range[0])}-{int(a.frame_range[1]):<3d} "
          f"{'loop' if a.use_cyclic else 'once'}  {n:4d} keys  markers "
          f"{[(m.name, m.frame) for m in a.pose_markers]}")

# Sanity: during the walk the planted foot must not slide in the world.
rig.animation_data.action = ACTIONS["walk"]
sc = bpy.context.scene
ys = []
for f in range(1, 13):
    sc.frame_set(f)
    ys.append((rig.matrix_world @ pb["foot.L"].head).y)
print(f"walk: left foot planted frames 1-12, slides {(max(ys) - min(ys)) * 1000:.1f} mm")
sc.frame_set(13)
print(f"walk: hips travel {-(rig.matrix_world @ pb['hips'].head).y:.3f} m by frame 13 (expect 0.600)")
bpy.ops.wm.save_as_mainfile(filepath=C.work("ch13_anim_set.blend"))
```

```text
walk    frames 1-25  loop  1092 keys  markers [('footstep_L', 1), ('footstep_R', 13)]
run     frames 1-17  loop   756 keys  markers [('footstep_L', 1), ('footstep_R', 9)]
idle    frames 1-49  loop   252 keys  markers []
jump    frames 1-30  once   588 keys  markers [('takeoff', 12), ('land', 24)]
attack  frames 1-20  once   336 keys  markers [('hit_frame', 11)]
hit     frames 1-12  once   252 keys  markers []
die     frames 1-40  once   336 keys  markers []
walk: left foot planted frames 1-12, slides 0.0 mm
walk: hips travel 0.600 m by frame 13 (expect 0.600)
```

<figure markdown="span">
  ![One key pose from each clip: idle, walk (passing), run (push-off), jump (apex), attack (hit frame), hit, die (last frame).](images/blender-advanced/fig_ch13_pose_strip.png){ loading=lazy }
  <figcaption>One key pose from each clip: idle, walk (passing), run (push-off), jump (apex), attack (hit frame), hit, die (last frame).</figcaption>
</figure>

Two checks at the end prove the walk is usable: the left foot slides 0.0 mm during its stance (frames 1 to 12), and the hips travel exactly 0.600 m by frame 13, half the 1.2 m stride. A foot that slides by even 10 mm reads as skating once the character is on a textured floor, so measure it on every locomotion clip.

Look at the frame ranges. A 24-frame walk has the range 1-25, a 16-frame run 1-17, the 48-frame idle 1-49. The manual's definition of **Cyclic Animation** is precise: "the range should include the duplicated initial key of the loop." The first version of this script set the walk to 1-24, and the export in 13.8 came out 0.958 seconds long instead of 1.000. An engine that loops a 0.958 s clip jumps from frame 24 straight to frame 1 and never shows the interval between them: a hitch every second. Include the repeated pose and the engine's wrap lands exactly on it.

## 13.3 Root motion or in place

A travelling clip moves the hips through space. An engine has two ways to use it:

| | In place | Root motion |
| --- | --- | --- |
| Clip content | Hips bob but stay over the origin; feet slide backwards when planted | A root bone carries the travel; the body moves relative to it |
| Who moves the character | Gameplay code, at a speed tuned to match the clip | The engine reads the root's motion each frame and applies it to the character |
| Feet | Slide unless code speed matches the clip exactly | Planted, because body and capsule move together |
| Good for | Responsive player control, networked movement | Attacks with lunges, vaults, NPCs, anything where the path matters |
| Costs | Foot sliding when speeds differ; separate speed tuning | Less direct control; turning and stopping must be animated |

The Scavenger's skeleton has a `root` bone at the floor for exactly this. Extraction takes the smooth, horizontal part of the hips' travel, puts it on the root, and removes it from everything parented to the root (the hips and the two IK feet). The vertical bob stays in the hips, because a root that bobs would move the character's capsule up and down.

```python
# file: ch13_root_motion.py
"""Chapter 13: extract root motion from the travelling walk, then bake it back."""
import bpy
from bpy_extras import anim_utils
from mathutils import Vector
import adv_common as C

bpy.ops.wm.open_mainfile(filepath=C.work("ch13_anim_set.blend"))
rig = bpy.data.objects["Scavenger_Rig"]
pb = rig.pose.bones
sc = bpy.context.scene
DEFORM = [b.name for b in rig.data.bones if b.use_deform]
BODY = [n for n in DEFORM if n != "root"]        # the root is meant to differ
CHILDREN = ["hips", "foot_ik.L", "foot_ik.R"]          # everything parented to root

def sample(action, frames):
    """World matrices of all deform bones, per frame."""
    rig.animation_data.action = action
    out = []
    for f in frames:
        sc.frame_set(f)
        out.append({n: (rig.matrix_world @ pb[n].matrix).copy() for n in DEFORM})
    return out

def bag(action):
    return anim_utils.action_get_channelbag_for_slot(action, action.slots[0])

def shift(action, bone, offset_of_frame, sign):
    """Add sign * world offset to a root child's location keys (root never rotates)."""
    inv = rig.data.bones[bone].matrix_local.to_3x3().inverted()
    fcs = [bag(action).fcurves.find(f'pose.bones["{bone}"].location', index=i) for i in range(3)]
    # Subtracting a straight line is an affine map of the (frame, value) plane,
    # so shifting every Bezier control point (keys AND handles) by the line's
    # value at that point's own frame changes the curve by exactly the line.
    d = lambda f: inv @ (offset_of_frame(f) * sign)
    for i in range(3):
        for kp in fcs[i].keyframe_points:
            kp.handle_left_type = kp.handle_right_type = 'FREE'   # keep them put
            for pt in (kp.co, kp.handle_left, kp.handle_right):
                pt.y += d(pt.x)[i]
    for fc in fcs:
        fc.update()

walk = bpy.data.actions["walk"]
frames = list(range(1, 26))
before = sample(walk, frames)
start = before[0]["hips"].translation
end = before[-1]["hips"].translation
speed = (end - start) / 24 * sc.render.fps
print(f"walk travels {(end - start).length:.3f} m per cycle: {speed.length:.2f} m/s along "
      f"({speed.x:+.2f}, {speed.y:+.2f}, {speed.z:+.2f})")

# Root motion: the smooth, horizontal part of the hips' travel. A straight
# line per cycle is what engines integrate best; the bob stays in the hips.
v = Vector((speed.x, speed.y, 0)) / sc.render.fps
offset = lambda f: v * (f - 1)

rm = walk.copy()
rm.name = "walk_rootmotion"
for b in CHILDREN:
    shift(rm, b, offset, -1)
root_inv = rig.data.bones["root"].matrix_local.to_3x3().inverted()
rig.animation_data.action = rm
for f in frames[::2] + [25]:
    pb["root"].location = root_inv @ offset(f)
    pb["root"].keyframe_insert("location", frame=f)
for fc in bag(rm).fcurves:
    if fc.data_path.startswith('pose.bones["root"]'):
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR'                 # constant speed, no easing
after = sample(rm, frames)
err = max((a[n].translation - b[n].translation).length for a, b in zip(before, after) for n in BODY)
print(f"root motion clip: body bones match the original to {err * 1000:.3f} mm")
r25 = after[-1]["root"].translation
print(f"root at frame 25: ({r25.x:+.3f}, {r25.y:+.3f}, {r25.z:+.3f})")

# In place: what the engine plays when it consumes the root's motion itself.
local = [{n: m["root"].inverted() @ m[n] for n, m in ((n, fr) for n in DEFORM)} for fr in after]
loop = max((local[0][n].translation - local[-1][n].translation).length for n in DEFORM)
hy = [m["hips"].translation.y for m in local]
print(f"in root space: hips stay within {(max(hy) - min(hy)) * 1000:.0f} mm in Y; "
      f"frame 25 matches frame 1 to {loop * 1000:.3f} mm, so the clip loops")

# Bake it back: for an engine without root motion, fold the root into the hips.
back = rm.copy()
back.name = "walk_baked_back"
for b in CHILDREN:
    shift(back, b, offset, +1)
for fc in list(bag(back).fcurves):
    if fc.data_path.startswith('pose.bones["root"]'):
        bag(back).fcurves.remove(fc)
pb["root"].location = (0, 0, 0)
again = sample(back, frames)
err = max((a[n].translation - b[n].translation).length for a, b in zip(before, again) for n in DEFORM)
print(f"baked back: matches the original travelling walk to {err * 1000:.3f} mm")
for a in (rm, back):
    a.use_fake_user = True
bpy.ops.wm.save_as_mainfile(filepath=C.work("ch13_root_motion.blend"))
```

```text
walk travels 1.200 m per cycle: 1.20 m/s along (+0.00, -1.20, +0.00)
root motion clip: body bones match the original to 0.000 mm
root at frame 25: (+0.000, -1.200, +0.000)
in root space: hips stay within 32 mm in Y; frame 25 matches frame 1 to 0.000 mm, so the clip loops
baked back: matches the original travelling walk to 0.000 mm
```

The extraction is exact: body bones match the original to 0.000 mm, the root ends the cycle at -1.200 m, and in the root's own space frame 25 matches frame 1, so the clip loops in place while the root carries the travel. Baking the root back into the hips also returns the original exactly, which is the conversion you need for an engine or a state that does not use root motion.

The `shift()` function contains a detail that matters for any curve editing. The first version subtracted the line only at each key and moved its two handles by the same amount. The keys were right but the curve between them was not, and the body was off by 27 mm between keys. A Bezier curve is defined by its keys and handles, and subtracting a straight line from it is an affine map of the frame-value plane. So the correct edit moves every control point, handles included, by the line's value at that point's own frame. After the fix the error is zero at every frame, and the hips' remaining Y motion in root space, 32 mm, is the real ease in and out of the original curve rather than an artefact.

Root motion has conventions you agree with the engine team: which bone is the root (usually the skeleton's top bone, at the floor, facing the character's forward), whether its rotation is used (turning in place), and whether vertical motion is allowed (jumps). Keep the root linear in a cycle (constant speed), as here, unless the clip is meant to accelerate.

## 13.4 Baking the control rig to the deform skeleton

Engines do not run Blender constraints. The IK legs, foot roll and pole targets that make the walk easy to animate exist only in Blender, so before export every frame of the deform bones' motion has to be turned into plain keys. The glTF exporter does this itself when it samples (13.9), but an explicit bake gives you a file you can inspect, clean, retarget or hand to another tool.

```python
# file: ch13_bake.py
"""Chapter 13: bake the IK control rig down to plain deform-bone keys."""
import time
import bpy
from bpy_extras import anim_utils
import adv_common as C

bpy.ops.wm.open_mainfile(filepath=C.work("ch13_anim_set.blend"))
rig = bpy.data.objects["Scavenger_Rig"]
pb, sc = rig.pose.bones, bpy.context.scene
DEFORM = [b.name for b in rig.data.bones if b.use_deform]
walk = bpy.data.actions["walk"]
rig.animation_data.action = walk
FR = range(1, 25)

def world(frames):
    out = []
    for f in frames:
        sc.frame_set(f)
        out.append({n: (rig.matrix_world @ pb[n].matrix).copy() for n in DEFORM})
    return out

def nkeys(act):
    bag = anim_utils.action_get_channelbag_for_slot(act, act.slots[0])
    return f"{len(bag.fcurves)} F-curves, {sum(len(fc.keyframe_points) for fc in bag.fcurves)} keys"

def err(a, b):
    return max((x[n].translation - y[n].translation).length for x, y in zip(a, b) for n in DEFORM) * 1000

truth = world(FR)
print(f"source 'walk': {len(rig.data.bones)} bones, {sum(len(p.constraints) for p in pb)} constraints, {nkeys(walk)}")

# 1. Manual matrix bake. Sample armature-space matrices, then turn each into
#    the bone's own channels with pure math. No depsgraph update inside the
#    loop, so keys already written cannot overwrite the pose being solved.
t = time.perf_counter()
poses = []
for f in FR:
    sc.frame_set(f)
    poses.append({n: pb[n].matrix.copy() for n in DEFORM})
man = bpy.data.actions.new("walk_manual_bake")
rig.animation_data.action = man
for f, pose in zip(FR, poses):
    for n in DEFORM:
        b = rig.data.bones[n]
        if b.parent:   # pose = parent_pose @ (parent_rest^-1 @ rest) @ basis
            rel = b.parent.matrix_local.inverted() @ b.matrix_local
            basis = rel.inverted() @ pose[b.parent.name].inverted() @ pose[n]
        else:
            basis = b.matrix_local.inverted() @ pose[n]
        loc, rot, _ = basis.decompose()
        pb[n].location, pb[n].rotation_quaternion = loc, rot
        pb[n].keyframe_insert("location", frame=f)
        pb[n].keyframe_insert("rotation_quaternion", frame=f)
dt = time.perf_counter() - t
for p in pb:
    for c in p.constraints:
        c.mute = True
print(f"manual bake: {nkeys(man)}, {dt * 1000:.0f} ms; constraints muted, matches to {err(truth, world(FR)):.3f} mm")
for p in pb:
    for c in p.constraints:
        c.mute = False

# 2. The operator (Pose > Animation > Bake Action). Visual keying records the
#    constrained result; only selected bones are baked; constraints removed.
#    Bones the clip does not key (thighs, shins) keep whatever channels they
#    last had, and the IK solve starts from them: clear them first, as Alt+G,
#    Alt+R and Alt+S would. Skipping this cost 1.6 mm at the knees.
rig.animation_data.action = walk
for p in pb:
    p.location, p.rotation_quaternion, p.scale = (0, 0, 0), (1, 0, 0, 0), (1, 1, 1)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='POSE')
for p in pb:
    p.select = p.bone.use_deform
t = time.perf_counter()
bpy.ops.nla.bake(frame_start=1, frame_end=24, only_selected=True, visual_keying=True,
                 clear_constraints=True, use_current_action=False, clean_curves=False,
                 bake_types={'POSE'}, channel_types={'LOCATION', 'ROTATION', 'SCALE'})
dt = time.perf_counter() - t
baked = rig.animation_data.action
baked.name = "walk_baked"
print(f"nla.bake: {nkeys(baked)}, {dt * 1000:.0f} ms; constraints left: "
      f"{sum(len(p.constraints) for p in pb)}; matches to {err(truth, world(FR)):.3f} mm")
bpy.ops.nla.bake(frame_start=1, frame_end=24, only_selected=True, visual_keying=True,
                 use_current_action=False, clean_curves=True, bake_types={'POSE'})
clean = rig.animation_data.action
print(f"nla.bake with clean_curves: {nkeys(clean)}, matches to {err(truth, world(FR)):.3f} mm")
bpy.ops.object.mode_set(mode='OBJECT')
rig.animation_data.action = baked

# 3. The game skeleton: delete the control bones so only deform bones export.
bpy.ops.object.mode_set(mode='EDIT')
for eb in [e for e in rig.data.edit_bones if not e.use_deform]:
    rig.data.edit_bones.remove(eb)
bpy.ops.object.mode_set(mode='OBJECT')
print(f"game skeleton: {len(rig.data.bones)} bones; baked clip still matches to {err(truth, world(FR)):.3f} mm")
```

```text
source 'walk': 22 bones, 4 constraints, 84 F-curves, 1092 keys
manual bake: 126 F-curves, 3024 keys, 15 ms; constraints muted, matches to 0.002 mm
nla.bake: 180 F-curves, 4320 keys, 11 ms; constraints left: 0; matches to 0.002 mm
nla.bake with clean_curves: 180 F-curves, 1152 keys, matches to 0.003 mm
game skeleton: 18 bones; baked clip still matches to 0.002 mm
```

**Pose > Animation > Bake Action...** (`bpy.ops.nla.bake`) with **Visual Keying** records the result of the constraints rather than the channel values. With **Clear Constraints** it also removes them, and **Only Selected Bones** restricts the bake to the deform bones you selected. It produced 180 F-curves (18 bones with location, quaternion and scale), 4,320 keys, and matched the rig to 0.002 mm. **Clean Curves** removed redundant keys and cut that to 1,152 with no loss (0.003 mm).

The manual bake shows what the operator does. Sample every deform bone's armature-space matrix, then solve each bone's own channels with the parenting formula:

```text
pose = parent_pose @ (parent_rest^-1 @ rest) @ basis
basis = (parent_rest^-1 @ rest)^-1 @ parent_pose^-1 @ pose
```

Solving with this math rather than by setting `pose_bone.matrix` matters. Assigning `matrix` needs a depsgraph update per bone so the children see their parent's new pose, and once keys exist each update re-evaluates the action and overwrites the pose you are building. The math needs no update and ran in 15 ms. Write your own bake when you need a custom frame list, sub-frame sampling, or a different target armature, as in retargeting below.

The output also records a trap that cost 1.6 mm at the knees before it was fixed. Bones that a clip does not key (here the thighs and shins, which only the IK moves) keep whatever channel values they had last, and Blender's IK solver starts from the current pose. After an earlier bake had left values on those bones, the same clip baked to a slightly different knee. Clear the pose first (**Alt+G**, **Alt+R**, **Alt+S** in Pose Mode, or zero the channels in a script) and key every deform bone in every clip.

Finally the script deletes the four control bones. The baked clip still matches, and the armature is now the 18-bone game skeleton. In production you keep the control rig in the animation file and bake into a separate export file, or let the exporter's **Export Deformation Bones Only** option skip the controls.

## 13.5 Additive animation and layers

An additive clip stores a difference from a reference pose rather than a pose. Played on top of any other clip, it adds its motion: a flinch on top of a walk, a breathing cycle on top of any stance, an aim offset on top of a run. Games use additives to multiply variety without multiplying clip count.

For location, the difference is a subtraction. For rotation it has to be a quaternion product: `delta = reference^-1 @ pose`, applied as `base @ delta`. The script makes `hit_additive` from the `hit` clip, relative to its first frame, and layers it over the walk with the NLA:

```python
# file: ch13_additive.py
"""Chapter 13: an additive flinch layered on the walk with the NLA."""
import bpy
from bpy_extras import anim_utils
from mathutils import Quaternion, Vector
import adv_common as C

bpy.ops.wm.open_mainfile(filepath=C.work("ch13_anim_set.blend"))
rig = bpy.data.objects["Scavenger_Rig"]
pb, sc = rig.pose.bones, bpy.context.scene
ad = rig.animation_data
BONES = ["hips", "spine", "chest", "neck", "head"]

def channels(action, frame):
    """Local (location, rotation) of BONES with only `action` playing."""
    ad.action = action
    for p in pb:
        p.location, p.rotation_quaternion = (0, 0, 0), (1, 0, 0, 0)
    sc.frame_set(frame)
    return {n: (pb[n].location.copy(), pb[n].rotation_quaternion.copy()) for n in BONES}

# An additive clip stores the difference from a reference pose (here the
# hit clip's first frame): location minus reference, rotation ref^-1 @ pose.
hit = bpy.data.actions["hit"]
ref = channels(hit, 1)
add = bpy.data.actions.new("hit_additive")
add.use_fake_user = True
ad.action = add
for f in range(1, 13):
    cur = channels(hit, f)
    ad.action = add
    for n in BONES:
        pb[n].location = cur[n][0] - ref[n][0]
        pb[n].rotation_quaternion = ref[n][1].inverted() @ cur[n][1]
        pb[n].keyframe_insert("location", frame=f)
        pb[n].keyframe_insert("rotation_quaternion", frame=f)
ad.action = None
print(f"additive clip: frame 1 rotates the chest {channels(add, 1)['chest'][1].angle * 57.2958:.1f} deg, "
      f"frame 3 {channels(add, 3)['chest'][1].angle * 57.2958:.1f} deg (the flinch peak)")

walk = bpy.data.actions["walk"]
F = 5                                         # walk frame where the hit peaks
FR = range(3, 10)
base = {f: channels(walk, f) for f in FR}     # sampled before the NLA exists
delta = {f: channels(add, f - 2) for f in FR}

# NLA: the walk on the lower track, the additive clip above it.
ad.action = None
t1 = ad.nla_tracks.new(); t1.name = "base"
t1.strips.new("walk", 1, walk)
t2 = ad.nla_tracks.new(); t2.name = "additive"
s = t2.strips.new("flinch", F - 2, add)        # strip frame 3 lands on walk frame 5
s.extrapolation = 'NOTHING'                    # an upper layer must not hold its last pose
for mode in ("COMBINE", "ADD"):
    s.blend_type = mode
    for p in pb:
        p.location, p.rotation_quaternion = (0, 0, 0), (1, 0, 0, 0)
    sc.frame_set(F)
    q = pb["chest"].rotation_quaternion
    want = base[F]["chest"][1] @ delta[F]["chest"][1]
    hl = pb["hips"].location
    hw = base[F]["hips"][0] + delta[F]["hips"][0]
    print(f"{mode:7s}: chest |q| = {q.magnitude:.4f}, off from base @ delta by "
          f"{q.normalized().rotation_difference(want).angle * 57.2958:.3f} deg; hips off from "
          f"base + delta by {(hl - hw).length * 1000:.3f} mm")

# Influence fades the layer: blend_in/out frames ramp it at the strip ends.
s.blend_type = "COMBINE"
s.blend_in, s.blend_out = 2, 4
w = []
for f in FR:
    sc.frame_set(f)
    got = base[f]["chest"][1].inverted() @ pb["chest"].rotation_quaternion
    full = delta[f]["chest"][1].angle
    w.append(f"{f}:{got.angle / full if full > 1e-4 else 0:.2f}")
print(f"strip {s.frame_start:.0f}-{s.frame_end:.0f}, blend in {s.blend_in:.0f} out {s.blend_out:.0f}; "
      f"effective weight per frame {' '.join(w)}")
bpy.ops.wm.save_as_mainfile(filepath=C.work("ch13_additive.blend"))
```

```text
additive clip: frame 1 rotates the chest 0.0 deg, frame 3 18.0 deg (the flinch peak)
COMBINE: chest |q| = 1.0000, off from base @ delta by 0.000 deg; hips off from base + delta by 0.000 mm
ADD    : chest |q| = 1.9938, off from base @ delta by 9.000 deg; hips off from base + delta by 0.000 mm
strip 3-14, blend in 2 out 4; effective weight per frame 3:0.00 4:0.50 5:1.00 6:1.00 7:1.00 8:1.00 9:1.00
```

The NLA has two additive blend modes, and the output shows why only one is right for bones:

- **Combine** adds locations and multiplies quaternion rotations. The chest landed exactly on `base @ delta` (0.000 degrees off) and stayed a unit quaternion.
- **Add** adds every channel, including the four quaternion components. The result had a magnitude of 1.99 and, once normalized, was 9 degrees from the correct rotation. Use **Add** for shape key values and custom properties, never for quaternions.

`blend_in` and `blend_out` ramp the strip's influence at its ends. With a 2-frame blend-in starting at frame 3, the effective weight read 0.00, 0.50, 1.00 on frames 3, 4 and 5. Set an upper layer's **Extrapolation** to **Nothing**: the default for a strip is **Hold**, which keeps applying the last frame of the additive after the strip ends.

Engines implement the same idea in their own animation graphs, with their own reference-pose conventions (often the first frame, sometimes a separate pose). Agree on the reference with the engine team, and export additive clips as full poses if the engine builds the difference itself on import.

## 13.6 Retargeting and BVH import

Retargeting moves motion from one skeleton to another with different names, proportions and bone orientations: motion capture onto your character, or a shared library onto a new creature. The core is simple once you see it as rotations measured from rest:

1. Map bones by name (`LeftUpLeg` to `thigh.L`).
2. For each mapped bone, measure how far the source bone has turned from its rest pose, in world space: `D = source_pose_world @ source_rest_world^-1`.
3. Turn the target bone the same amount from its own rest: `target_world = D @ target_rest_world`, then solve local channels as in 13.4.
4. Scale the root's translation by the ratio of leg lengths so the stride fits.

This works when both rest poses match (both T-poses facing the same way). When they do not, for example an A-pose capture onto a T-pose character, add a fixed per-bone correction measured once in a matching pose.

BVH is the old, plain-text motion capture format: a HIERARCHY section with joint offsets and channel lists, then a MOTION section with one line of numbers per frame. Blender's bundled **BioVision Motion Capture (BVH) format** add-on imports it (**File > Import > Motion Capture (.bvh)**). To keep the example self-contained, the script writes its own 17-joint BVH in the usual mocap conventions (Y up, centimeters, 30 fps, T-pose, facing +Z), imports it, and retargets it:

```python
# file: ch13_bvh_retarget.py
"""Chapter 13: write a small BVH, import it with io_anim_bvh, retarget it to the Scavenger."""
import math
import bpy
from mathutils import Matrix, Vector
import adv_common as C

# ---- 1. A mocap-style BVH: Y up, centimetres, 30 fps, facing +Z, T-pose rest.
J = [  # name, parent, offset (cm), end-site offset or None
    ("Hips", None, (0, 100, 0), None), ("Spine", "Hips", (0, 12, 0), None),
    ("Chest", "Spine", (0, 20, 0), None), ("Neck", "Chest", (0, 22, 0), None),
    ("Head", "Neck", (0, 10, 0), (0, 18, 0)),
    ("LeftArm", "Chest", (20, 16, 0), None), ("LeftForeArm", "LeftArm", (28, 0, 0), None),
    ("LeftHand", "LeftForeArm", (25, 0, 0), (12, 0, 0)),
    ("RightArm", "Chest", (-20, 16, 0), None), ("RightForeArm", "RightArm", (-28, 0, 0), None),
    ("RightHand", "RightForeArm", (-25, 0, 0), (-12, 0, 0)),
    ("LeftUpLeg", "Hips", (10, -5, 0), None), ("LeftLeg", "LeftUpLeg", (0, -45, 0), None),
    ("LeftFoot", "LeftLeg", (0, -45, 0), (0, -5, 14)),
    ("RightUpLeg", "Hips", (-10, -5, 0), None), ("RightLeg", "RightUpLeg", (0, -45, 0), None),
    ("RightFoot", "RightLeg", (0, -45, 0), (0, -5, 14))]
N = 30

def write_bvh(path):
    out = ["HIERARCHY"]
    def node(name, depth):
        _, parent, off, end = next(j for j in J if j[0] == name)
        tab = "  " * depth
        out.append(f"{tab}{'ROOT' if parent is None else 'JOINT'} {name}\n{tab}{{")
        out.append(f"{tab}  OFFSET {off[0]} {off[1]} {off[2]}")
        ch = "Xposition Yposition Zposition " if parent is None else ""
        out.append(f"{tab}  CHANNELS {6 if parent is None else 3} {ch}Zrotation Xrotation Yrotation")
        for child in [j[0] for j in J if j[1] == name]:
            node(child, depth + 1)
        if end:
            out.append(f"{tab}  End Site\n{tab}  {{\n{tab}    OFFSET {end[0]} {end[1]} {end[2]}\n{tab}  }}")
        out.append(f"{tab}}}")
    node("Hips", 0)
    out += ["MOTION", f"Frames: {N + 1}", f"Frame Time: {1 / 30:.6f}"]
    for i in range(N + 1):
        t = i / N
        s = math.sin(2 * math.pi * t)
        rot = {"Spine": (0, 0, 4 * s),
               "LeftUpLeg": (0, -25 * s, 0), "RightUpLeg": (0, 25 * s, 0),       # thigh swing
               "LeftLeg": (0, 35 * max(0, math.cos(2 * math.pi * t)), 0),         # knee bends back
               "RightLeg": (0, 35 * max(0, -math.cos(2 * math.pi * t)), 0),
               "LeftArm": (-70, 15 * s, 0), "RightArm": (70, -15 * s, 0),       # arms down, swing
               "LeftForeArm": (0, -20, 0), "RightForeArm": (0, -20, 0)}
        row = [0, 100 - 3 * math.cos(4 * math.pi * t), 120 * t]                  # 1.2 m per cycle
        for name, *_ in J:
            row += rot.get(name, (0, 0, 0))                                      # Z X Y order
        out.append(" ".join(f"{v:.4f}" for v in row))
    open(path, "w").write("\n".join(out) + "\n")

C.reset()
path = C.work("ch13_walk.bvh")
write_bvh(path)
print(f"BVH: {len(J)} joints, {N + 1} frames at 30 fps, {len(open(path).read())} bytes")

# ---- 2. Import. global_scale turns centimetres into metres; the axis
#         options convert Y-up/-Z-forward to Blender's Z-up.
for fps_scale in (False, True):
    bpy.ops.import_anim.bvh(filepath=path, global_scale=0.01, use_fps_scale=fps_scale,
                            axis_forward='-Z', axis_up='Y', rotate_mode='NATIVE')
    src = bpy.context.object
    fr = src.animation_data.action.frame_range
    print(f"use_fps_scale={fps_scale}: frames {fr[0]:.0f}-{fr[1]:.1f} at scene {bpy.context.scene.render.fps} fps")
    if not fps_scale:
        bpy.data.objects.remove(src)
sp = src.pose.bones
toe = src.matrix_world @ src.data.bones["LeftFoot"].tail_local
print(f"source '{src.name}': {len(src.data.bones)} bones, rest hips at {src.data.bones['Hips'].head_local.z:.2f} m, "
      f"left toe at ({toe.x:+.2f}, {toe.y:+.2f}, {toe.z:+.2f})")

# ---- 3. Retarget by world-space rotation deltas. Both rest poses are T-poses
#         facing -Y, so "how far each bone turned from rest" transfers directly.
body = C.make_scavenger_base()
rig = C.make_scavenger_armature(body)
tp = rig.pose.bones
MAP = {"Hips": "hips", "Spine": "spine", "Chest": "chest", "Neck": "neck", "Head": "head"}
for side, s in (("Left", "L"), ("Right", "R")):
    MAP.update({f"{side}Arm": f"upper_arm.{s}", f"{side}ForeArm": f"forearm.{s}",
                f"{side}Hand": f"hand.{s}", f"{side}UpLeg": f"thigh.{s}",
                f"{side}Leg": f"shin.{s}", f"{side}Foot": f"foot.{s}"})
INV = {v: k for k, v in MAP.items()}
order = [b.name for b in rig.data.bones]                      # parents before children
ratio = rig.data.bones["thigh.L"].head_local.z / (src.matrix_world @ src.data.bones["LeftUpLeg"].head_local).z
src_rest = {b.name: (src.matrix_world @ b.matrix_local) for b in src.data.bones}
src_hips0 = src_rest["Hips"].translation
print(f"leg-length ratio {ratio:.3f}: hip motion is scaled by it so stride fits the shorter legs")

rig.animation_data_create()
rig.animation_data.action = bpy.data.actions.new("walk_retargeted")
sc = bpy.context.scene
first, last = (round(x) for x in src.animation_data.action.frame_range)
worst = 0.0
for f in range(first, last + 1):
    sc.frame_set(f)
    want = {}
    for n in order:
        b = rig.data.bones[n]
        sname = INV[n]
        D = (src.matrix_world @ sp[sname].matrix).to_quaternion() @ src_rest[sname].to_quaternion().inverted()
        rot = D @ b.matrix_local.to_quaternion()
        if b.parent is None:
            head = b.head_local + ((src.matrix_world @ sp[sname].matrix).translation - src_hips0) * ratio
            M = Matrix.Translation(head) @ rot.to_matrix().to_4x4()
            basis = b.matrix_local.inverted() @ M
        else:
            rel = b.parent.matrix_local.inverted() @ b.matrix_local
            base = want[b.parent.name] @ rel
            basis = (base.to_quaternion().inverted() @ rot).to_matrix().to_4x4()
            M = base @ basis
        want[n] = M
        tp[n].rotation_quaternion = basis.to_quaternion()
        tp[n].location = basis.translation
        tp[n].keyframe_insert("rotation_quaternion", frame=f)
        tp[n].keyframe_insert("location", frame=f)
    sc.frame_set(f)
    for n in order:   # check: every target bone turned exactly as its source did
        d_t = tp[n].matrix.to_quaternion() @ rig.data.bones[n].matrix_local.to_quaternion().inverted()
        d_s = (src.matrix_world @ sp[INV[n]].matrix).to_quaternion() @ src_rest[INV[n]].to_quaternion().inverted()
        worst = max(worst, math.degrees(d_t.rotation_difference(d_s).angle))
print(f"retargeted {last - first + 1} frames x {len(order)} bones; worst rotation error {worst:.4f} deg")
sc.frame_set(first); h0 = tp["hips"].head.copy()
sc.frame_set(last); h1 = tp["hips"].head.copy()
print(f"target hips travel {(h1 - h0).length:.3f} m per cycle (source 1.200 m x {ratio:.3f})")
lows = []
for f in range(first, last + 1):
    sc.frame_set(f)
    lows.append(min((rig.matrix_world @ tp[f"foot.{x}"].tail).z for x in "LR"))
print(f"lowest toe {min(lows) * 1000:.0f} mm, lower toe at most {max(lows) * 1000:.0f} mm "
      f"(rest toe height {rig.data.bones['foot.L'].tail_local.z * 1000:.0f} mm)")
bpy.ops.wm.save_as_mainfile(filepath=C.work("ch13_retarget.blend"))
```

```text
BVH: 17 joints, 31 frames at 30 fps, 14417 bytes
use_fps_scale=False: frames 1-31.0 at scene 24 fps
use_fps_scale=True: frames 1-25.0 at scene 24 fps
source 'ch13_walk': 17 bones, rest hips at 1.00 m, left toe at (+0.10, -0.14, +0.00)
leg-length ratio 0.947: hip motion is scaled by it so stride fits the shorter legs
retargeted 25 frames x 17 bones; worst rotation error 0.0000 deg
target hips travel 1.137 m per cycle (source 1.200 m x 0.947)
lowest toe -3 mm, lower toe at most 101 mm (rest toe height 30 mm)
```

Import settings that matter:

| Option | Value here | Effect |
| --- | --- | --- |
| `global_scale` | 0.01 | Centimeters to meters |
| `axis_forward`, `axis_up` | `-Z`, `Y` (defaults) | Y-up file becomes Z-up; the toe ends up at -Y, facing Blender's front view |
| `use_fps_scale` | True | 31 frames at 30 fps became frames 1-25 at 24 fps: the same one second. Off, the clip plays 25% slow |
| `rotate_mode` | `NATIVE` | Keeps the file's Euler order; `QUATERNION` avoids gimbal problems when you edit the result |

The retarget hits every bone's rotation exactly (0.0000 degrees of error) and scales the stride by 0.947, the ratio of the Scavenger's hip height to the capture skeleton's. The last line is the reminder that retargeting copies rotations, not contacts: the Scavenger's feet are shaped differently, so the toe dips 3 mm below the floor on one frame. Real pipelines follow the rotation transfer with a cleanup pass: IK on the feet to restore contacts, then a bake as in 13.4.

## 13.7 Markers and gameplay events

Footstep sounds, dust puffs, the frame an attack deals damage, the frame a jump leaves the ground: these are events tied to frames of a clip. In Blender they are **pose markers**, which belong to the action (shown in the Action Editor when **Marker > Show Pose Markers** is on), unlike scene markers, which belong to the timeline. `ch13_anim_set.py` added them as it keyed. Hand-placed markers drift when the animation is edited, so this script also finds heel strikes from the motion itself and checks them:

```python
# file: ch13_footsteps.py
"""Chapter 13: find footstep frames from foot motion and check them against markers."""
import bpy
import adv_common as C

bpy.ops.wm.open_mainfile(filepath=C.work("ch13_anim_set.blend"))
rig = bpy.data.objects["Scavenger_Rig"]
pb, sc = rig.pose.bones, bpy.context.scene
fps = sc.render.fps

def contacts(action, side, speed_max=0.05, height_max=0.10):
    """Heel strikes: frames where the ankle becomes slow and low after moving.

    World-space speed suits travelling clips. For an in-place clip the
    planted foot slides backwards, so measure it relative to the root."""
    rig.animation_data.action = action
    a, b = (round(x) for x in action.frame_range)
    pos = []
    for f in range(a, b + 1):
        sc.frame_set(f)
        pos.append(rig.matrix_world @ pb[f"foot.{side}"].head)
    n = len(pos) - 1                       # the last frame repeats the first, one loop on
    speed = [(pos[i + 1] - pos[i]).length * fps for i in range(n)]
    planted = [s < speed_max and pos[i].z < height_max for i, s in enumerate(speed)]
    return [a + i for i in range(n) if planted[i] and not planted[i - 1]], max(speed)

for name in ("walk", "run"):
    act = bpy.data.actions[name]
    marks = {m.name: m.frame for m in act.pose_markers}
    for side in ("L", "R"):
        found, vmax = contacts(act, side)
        print(f"{name:4s} foot.{side}: strikes at {found}, marker footstep_{side} = "
              f"{marks.get('footstep_' + side)}, peak foot speed {vmax:.2f} m/s")

# Turn markers into the event list a game reads: times in seconds from the
# clip start, so the engine's own frame rate does not matter.
for name in ("walk", "run", "jump", "attack"):
    act = bpy.data.actions[name]
    start = act.frame_range[0]
    ev = sorted((round((m.frame - start) / fps, 4), m.name) for m in act.pose_markers)
    print(f"{name:6s} events (s): {ev}")
```

```text
walk foot.L: strikes at [1], marker footstep_L = 1, peak foot speed 3.73 m/s
walk foot.R: strikes at [13], marker footstep_R = 13, peak foot speed 3.73 m/s
run  foot.L: strikes at [1], marker footstep_L = 1, peak foot speed 7.34 m/s
run  foot.R: strikes at [9], marker footstep_R = 9, peak foot speed 7.34 m/s
walk   events (s): [(0.0, 'footstep_L'), (0.5, 'footstep_R')]
run    events (s): [(0.0, 'footstep_L'), (0.3333, 'footstep_R')]
jump   events (s): [(0.4583, 'takeoff'), (0.9583, 'land')]
attack events (s): [(0.4167, 'hit_frame')]
```

A heel strike is the first frame on which the ankle is both low (under 0.10 m) and slow (under 0.05 m/s) after moving. All four detected strikes match the markers. The swing foot peaks at 3.73 m/s in the walk and 7.34 m/s in the run, roughly three times the body's speed, which is why a sliding planted foot is so visible: the eye expects contact speed to be zero.

The second half converts markers to times in seconds from the clip start. Engines schedule events in time, not frames, so the conversion has to happen somewhere. Do it in the pipeline, once, with the authored frame rate.

The glTF exporter does not write pose markers: its source contains no reference to them. It does write an action's custom properties as the glTF animation's `extras` when **Include > Custom Properties** is on. 13.8 uses that to ship the events with each clip.

## 13.8 A clip library: one glTF animation per action

The glTF exporter's **Animation > Mode** decides how actions become glTF animations. Its default, **Actions**, makes one glTF animation per action, and the manual describes it as the mode for "exporting for game engine, with an animation library of a character". It exports an action if it is "the active action on an object, or it is stashed to an NLA track". The script builds that library and reads the result back from the file:

```python
# file: ch13_export_clips.py
"""Chapter 13: one glTF animation per action, and what the sampling options cost."""
import json, os, struct
import bpy
import adv_common as C

bpy.ops.wm.open_mainfile(filepath=C.work("ch13_anim_set.blend"))
rig = bpy.data.objects["Scavenger_Rig"]
CLIPS = ["idle", "walk", "run", "jump", "attack", "hit", "die"]

def gltf(path):
    """Read the JSON chunk of a .glb (12-byte header, then length + type + data)."""
    with open(path, "rb") as fh:
        fh.read(12)
        n, _ = struct.unpack("<II", fh.read(8))
        return json.loads(fh.read(n))

def export(name, **kw):
    path = C.work(name)
    opts = dict(export_format='GLB', export_animations=True, export_def_bones=True,
                export_extras=True)
    opts.update(kw)
    bpy.ops.export_scene.gltf(filepath=path, **opts)
    g = gltf(path)
    anims = g.get("animations", [])
    keys = sum(g["accessors"][s["input"]]["count"] for a in anims for s in a["samplers"])
    return g, anims, keys, os.path.getsize(path)

# Only the active action and actions on NLA tracks are exported. A fake user
# keeps an action in the file but does not put it in the glTF.
rig.animation_data.action = bpy.data.actions["idle"]
_, anims, _, _ = export("ch13_active_only.glb")
print(f"defaults, nothing stashed: {len(anims)} animations {[a['name'] for a in anims]}")
_, anims, _, _ = export("ch13_active_only.glb", export_anim_single_armature=False)
print(f"export_anim_single_armature off: {len(anims)} animation {[a['name'] for a in anims]}")

# The clip library: one NLA track per action, named after the clip. Footstep
# and gameplay markers travel as a custom property, which becomes glTF extras.
for name in CLIPS:
    act = bpy.data.actions[name]
    act["events"] = {m.name: int(m.frame) for m in act.pose_markers}
    tr = rig.animation_data.nla_tracks.new()
    tr.name = name
    st = tr.strips.new(name, int(act.frame_range[0]), act)
    tr.mute = True                        # stashed: stored, not playing
rig.animation_data.action = None
g, anims, keys, size = export("ch13_clips.glb")
skin = g["skins"][0]
print(f"NLA library: {len(anims)} animations, {len(skin['joints'])} joints (deform only), "
      f"{keys} keyframes, {size / 1024:.0f} KB")
for a in anims:
    acc = g["accessors"][a["samplers"][0]["input"]]
    print(f"  {a['name']:7s} {len(a['channels']):3d} channels  {acc['max'][0] - acc['min'][0]:.3f} s  "
          f"extras {a.get('extras', {}).get('events', {})}")

# Sampling and size. The rig uses IK, so the exporter must sample (evaluate
# every Nth frame) to capture the constrained deform bones.
print("frame step | optimize | keyframes | size")
for step, opt in ((1, True), (1, False), (2, True), (4, True)):
    _, _, keys, size = export(f"ch13_step{step}_{int(opt)}.glb", export_frame_step=step,
                              export_optimize_animation_size=opt)
    print(f"{step:10d} | {str(opt):8s} | {keys:9d} | {size / 1024:5.0f} KB")

# Without export_def_bones the IK controls and poles become joints too.
g, _, _, size = export("ch13_all_bones.glb", export_def_bones=False)
print(f"all bones: {len(g['skins'][0]['joints'])} joints, {size / 1024:.0f} KB")
```

```text
defaults, nothing stashed: 7 animations ['attack', 'die', 'hit', 'idle', 'jump', 'run', 'walk']
export_anim_single_armature off: 1 animation ['idle']
NLA library: 7 animations, 18 joints (deform only), 2722 keyframes, 152 KB
  attack   54 channels  0.792 s  extras {'hit_frame': 11}
  die      54 channels  1.625 s  extras {}
  hit      54 channels  0.458 s  extras {}
  idle     54 channels  2.000 s  extras {}
  jump     54 channels  1.208 s  extras {'takeoff': 12, 'land': 24}
  run      54 channels  0.667 s  extras {'footstep_L': 1, 'footstep_R': 9}
  walk     54 channels  1.000 s  extras {'footstep_L': 1, 'footstep_R': 13}
frame step | optimize | keyframes | size
         1 | True     |      2722 |   152 KB
         1 | False    |     10422 |   252 KB
         2 | True     |      1681 |   139 KB
         4 | True     |      1166 |   131 KB
all bones: 22 joints, 168 KB
```

The first two lines are a surprise worth knowing. With nothing stashed, the defaults still exported all seven clips, because **Export all Armature Actions** (`export_anim_single_armature`) is on by default: for a file with a single armature, every action that fits it is exported. Turned off, only the active `idle` came out. Do not rely on either behavior by accident. Put each clip on its own NLA track named after the clip, mute the tracks so they do not play together in the viewport, and the export is the same with the option on or off, and also works for files with several armatures.

What the library file contains:

- **Seven animations, named after the actions**, each with 54 channels: 18 joints times translation, rotation and scale.
- **18 joints**, because **Export Deformation Bones Only** (`export_def_bones`) skipped the IK targets and poles. Without it the skin had 22 joints, and the four control bones would arrive in the engine as joints that nothing is weighted to.
- **Durations from the frame ranges.** The walk is exactly 1.000 s and the run 0.667 s, thanks to the inclusive cyclic ranges from 13.2.
- **Events in extras.** Each action's `events` dictionary, built from its pose markers, arrived as `extras.events` on the matching animation. The engine-side importer reads them and creates its own event or notify objects.

## 13.9 Sampling and compression

The Scavenger's clips use IK, so the exporter has to **sample**: evaluate the rig every N frames and record the deform bones' resulting transforms. The manual warns that not sampling "can lead to wrong animation export", and the IK legs are exactly that case. The options and their measured cost on the seven-clip library:

| Frame step | Optimize Animation Size | Keyframes | File |
| --- | --- | --- | --- |
| 1 | on (default) | 2,722 | 152 KB |
| 1 | off | 10,422 | 252 KB |
| 2 | on | 1,681 | 139 KB |
| 4 | on | 1,166 | 131 KB |

The mesh and skin are a fixed 45 KB of each file (exported with animation off), so the animation itself is 107 KB at step 1 with optimizing, 207 KB without, and 86 KB at step 4. **Optimize Animation Size** ("removing duplicate keyframes when all identical") is the big win: channels that never change, like every bone's scale and most bones' translation, collapse to almost nothing, and the key count fell by 74%. Leave it on. **Sampling Rate** (frame step) trades accuracy for size. Step 2 halves the keys on moving channels, which is fine for slow motion like an idle but rounds off a fast attack's snap. Keep step 1 for clips with contacts or impacts, and let the engine's own compression do the rest.

Per-key cost is easy to estimate: glTF stores each key's time as a 4-byte float plus the value, 12 bytes for a translation or scale and 16 for a rotation quaternion. A humanoid with 60 joints, with rotation on every joint and translation on 3, costs about 60 x 20 + 3 x 16 = 1,248 bytes per sampled frame, or about 37 KB per second at 30 fps. A 200-clip library averaging 2 seconds is around 15 MB before engine compression. That is the number that makes studios cull joints from clips that do not need them (fingers in a run) and drop scale channels entirely.

## 13.10 Walkthrough: build and export a clip library by hand

1. Select the armature and open the **Dope Sheet**, then switch its mode to **Action Editor**. Pick `idle` in the action selector in the header. The slot selector next to it should show the rig's slot.
2. Open the sidebar (**N**) and its **Action** tab. Enable **Manual Frame Range**, and **Cyclic Animation** for loops. Check that a loop's end frame is the repeated first pose (1-25 for a 24-frame walk).
3. Enable **Marker > Show Pose Markers**. On a heel strike frame press **M** to add a marker, then **F2** to rename it `footstep_L`.
4. Open **Action > Push Down Action**. The action moves to a new NLA track and the action selector empties. Repeat steps 1 to 4 for each clip.
5. Change an editor to **Nonlinear Animation**. Each clip sits on its own track. Double-click each track name and rename it to the clip name, which also becomes the glTF animation name. To edit a clip later, select its strip and press **Tab** for tweak mode.
6. Click the checkbox beside each track to mute it (or select its strip and press **H** to mute the strip). Click the star (Solo) on one track to preview that clip alone.
7. **File > Export > glTF 2.0**. Under **Data > Armature** enable **Export Deformation Bones Only**. Under **Include** enable **Custom Properties**. Under **Animation**, keep **Mode** at **Actions**, keep the **Sampling Animations** subpanel on with **Sampling Rate** 1, and in **Optimize Animations** keep **Optimize Animation Size** on.
8. Import the file into an empty scene (**File > Import > glTF 2.0**). The importer stashes each animation on an NLA track with the same name. Solo each track and play it; loops should wrap without a hitch.

## 13.11 Common mistakes

| Mistake | Symptom | Fix |
| --- | --- | --- |
| Reading `action.fcurves` in 5.x code | AttributeError | Use `anim_utils.action_get_channelbag_for_slot(action, slot)` |
| Loop range without the repeated first pose | One-frame hitch at every wrap | Range 1-25 for a 24-frame cycle, with `use_cyclic` on |
| Editing curves by moving keys but not handles | Errors between keys (27 mm here) | Shift handles by the same function at their own frames |
| Root bone that bobs or rotates unintentionally | Capsule bounces, character drifts off course | Keep only horizontal, linear travel (and yaw if agreed) on the root |
| Baking with leftover pose values | IK bakes differ from the viewport (1.6 mm at the knees) | Clear the pose and key every deform bone in every clip |
| Exporting control bones | Extra joints in the engine skeleton | Export Deformation Bones Only, or delete controls in the export file |
| Additive rotations with Add blending | Non-unit quaternions, rotations 9 degrees off | Use Combine for bones; Add only for scalar channels |
| Upper NLA strip left on Hold | Additive keeps applying after it ends | Extrapolation Nothing on additive strips |
| BVH imported without fps scaling | Mocap plays 25% slow at 24 fps | `use_fps_scale` on, or match the scene fps to the file |
| Relying on unstashed actions exporting | Clips missing when a second armature is added | One NLA track per clip, named after it |
| Expecting pose markers in glTF | No events in the engine | Copy them to a custom property and export extras |

## 13.12 Pro tips

- Write a clip manifest (name, frame range, loop, travel speed, events) from the export script and diff it in version control. A changed walk speed then shows up in review, not in a bug report.
- Measure foot slide and loop error on every locomotion clip in the validator. Both checks take a few lines and catch most animation bugs before anyone plays the game.
- Keep animation files separate from the character model file and link the rig. Animators can then work in parallel, and the export script assembles the library.
- Name slots after the role, not the object (`Scavenger`, not `Scavenger_Rig.001`). Assigning an action to a renamed or duplicated rig is then a slot pick, not a rebuild.
- Bake to a copy, never to the animator's working action. A bake is one-way: the IK intent is gone from the result.
- Re-import every export in a test scene, as in step 8. The importer shows you what the engine will see, including names and durations.

## Exercises

1. **An action inspector.** Write `describe(action)` that prints each layer, strip, slot and channelbag with its F-curve and key counts, lists the bones that have keys, and warns about any slot with no channelbag. Run it on all seven clips from `ch13_anim_set.blend`.
2. **Root motion for the run.** Apply the extraction from 13.3 to `run`. Report the speed, the body-bone error, and the loop error in root space. Then check that the root's per-frame step is constant.
3. **A breathing layer.** Make an additive `breathe` action: the chest rotates 3 degrees around its X axis and back over 48 frames, starting and ending at zero. Layer it over `walk` with **Combine** at influence 0.5, and report the chest's extra rotation at frames 1, 13 and 25.
4. **Round trip.** Import `ch13_clips.glb` into an empty scene. List the actions and NLA tracks the importer created, each clip's frame range and key count, and check that all seven names and the walk's one-second length survived.
5. **Retarget by hand.** In the UI, import `ch13_walk.bvh`, add a Scavenger with `make_scavenger_armature()`, and drive the target's thighs and shins with **Copy Rotation** constraints in **World Space** from the BVH bones. Explain what goes wrong, and why the delta method in 13.6 does not have the problem.
