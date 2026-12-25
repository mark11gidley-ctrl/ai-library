# Chapter 4. Advanced rigging: spaces, spines and twist


A beginner’s rig makes a character pose. A production rig makes a character easy to animate for months: controls that stay where you put them, a spine that bends like a spine, forearms that twist without collapsing, and playback fast enough to judge timing. *Advanced Blender for Game Developers* (chapter 11) builds a full control rig, including IK/FK snapping and stretchy limbs. This chapter covers the next layer: space switching, twist distribution, spline spines, volume-preserving squash and rig speed, with the mathematics behind each.

## Rig layers

Professional rigs separate three layers of bones, and every technique in this chapter lives in one of them:

| Layer | What it holds | Who touches it |
| --- | --- | --- |
| Controls | Shapes the animator grabs and keys | Animators |
| Mechanism | IK chains, twist calculators, spline curves, helper bones, constraints | Riggers only; hidden |
| Deform | The bones the mesh is skinned to; the only layer exported to engines | Nobody directly; follows the mechanism |

Keeping them apart means a rigger can rebuild the mechanism without breaking animation keyed on the controls, and the export skeleton stays clean.

## Space switching

A control’s **space** is what it moves with. A hand in chest space travels with the torso; in world space it stays put while the body moves; in head space it can hold a phone to the ear. Characters need different spaces in different parts of a shot: a hand on a railing should be in world space while the character walks along it, then in chest space when they let go and swing their arms.

Rigs implement this with several parent constraints (Child Of in Blender, parent constraints in Maya) and an enum or a set of influence attributes that choose between them. The difficulty is the moment of the switch. A control’s keyed values are local to its current space, so the same numbers mean a different place in a different space, and the control pops.

The fix is **compensation**: on the switch frame, key new local values that put the control exactly where it was. The mathematics is one line. If W is the world matrix you want to keep and P is the new space’s world matrix, the new local matrix is L = P⁻¹ · W. For world space, P is the identity and L = W.

```python
# space_switch.py: a hand that follows the chest, then switches to world space
import bpy
from mathutils import Matrix
from bpy_extras import anim_utils

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

def empty(name):
    o = bpy.data.objects.new(name, None); scene.collection.objects.link(o); return o

chest = empty("chest"); hand = empty("hand_ctrl")
chest.location = (0, 0, 1.3); chest.keyframe_insert("location", frame=1)
chest.location = (1.0, 0, 1.1); chest.keyframe_insert("location", frame=40)
chest.rotation_euler = (0, 0, 0); chest.keyframe_insert("rotation_euler", frame=1)
chest.rotation_euler = (0, 0, 0.8); chest.keyframe_insert("rotation_euler", frame=40)

con = hand.constraints.new("CHILD_OF")
con.target = chest
con.inverse_matrix = Matrix.Identity(4)     # local values are in chest space
hand.location = (0.4, -0.2, 0.0)
hand.keyframe_insert("location", frame=1)

SWITCH = 20
con.influence = 1.0; con.keyframe_insert("influence", frame=SWITCH - 1)
con.influence = 0.0; con.keyframe_insert("influence", frame=SWITCH)
# (influence keys set to CONSTANT interpolation)

def world_pos(f):
    scene.frame_set(f); return hand.matrix_world.translation.copy()

print(f"naive switch: hand jumps {(world_pos(SWITCH) - world_pos(SWITCH - 1)).length*100:.1f} cm")

# Compensated: key local values on the switch frame that keep the world position.
scene.frame_set(SWITCH - 1)
target_world = hand.matrix_world.copy()
hand.location = target_world.translation    # world space: L = W
hand.keyframe_insert("location", frame=SWITCH)
# (location keys set to CONSTANT so the values change on the switch frame)
print(f"compensated switch: hand moves {(world_pos(SWITCH) - world_pos(SWITCH - 1)).length*100:.2f} cm")
for f in (SWITCH - 1, SWITCH, 40):
    print(f"frame {f}: hand at {tuple(round(v, 3) for v in world_pos(f))}")
```

Output (run):

```text
naive switch: hand jumps 131.4 cm
compensated switch: hand moves 0.00 cm
frame 19: hand at (0.887, -0.049, 1.212)
frame 20: hand at (0.887, -0.049, 1.212)
frame 40: hand at (0.887, -0.049, 1.212)
```

Without compensation the hand jumps 1.3 m, because the local value (0.4, −0.2, 0) suddenly means a spot near the world origin. With it, the hand stays exactly where it was and then holds in world space while the chest keeps moving. A production version also compensates rotation (decompose L into location, rotation and scale and key all three), works on pose bones (where `bone.matrix` is in armature space and the rest pose enters the sum), and is wrapped in an operator with a menu of spaces. Chapter 11 builds that tool.

Two practical rules: switch on a held or slow frame, never mid-swing, because even a perfect switch changes how the curves interpolate on each side; and give animators a visible indicator of the current space on the control, because the most common space bug is an animator who does not know which space they are in.

## Twist distribution

When the hand turns palm-up, the radius rolls over the ulna along the whole forearm. If the forearm is one deform bone, all the twist happens at the wrist and the skin collapses into the familiar **candy-wrapper** pinch. Rigs fix this with **twist bones**: two to four deform bones along the forearm, each taking a share of the wrist’s twist.

To share the twist you first have to separate it from the rest of the wrist rotation. That is the **swing-twist decomposition**: any rotation q can be written as q = swing · twist, where twist is the rotation about the bone’s own axis and swing is what remains. The twist quaternion is found by projecting q’s vector part onto the bone axis and normalising.

```python
# swing_twist.py
import numpy as np

def swing_twist(q, axis):
    """Return (swing, twist) with q = swing * twist and twist about `axis`."""
    axis = np.asarray(axis, float) / np.linalg.norm(axis)
    proj = np.dot(q[1:], axis) * axis           # vector part projected on the axis
    twist = np.array([q[0], *proj])
    n = np.linalg.norm(twist)
    twist = np.array([1.0, 0, 0, 0]) if n < 1e-9 else twist / n
    swing = qmul(q, qconj(twist))
    return swing, twist

# The wrist bends 40 degrees (about X) and turns 90 degrees about the bone axis (Y).
bone_axis = [0, 1, 0]
q = qmul(quat_from_axis_angle([1, 0, 0], 40), quat_from_axis_angle(bone_axis, 90))
swing, twist = swing_twist(q, bone_axis)
t = signed_twist_deg(twist, bone_axis)
for i, share in enumerate((0.25, 0.5, 0.75), 1):
    print(f"twist bone {i}: {share*t:5.1f} deg")
```

Output (run):

```text
total rotation     96.7 deg
swing              40.0 deg
twist              90.0 deg
swing * twist == q: True
twist bone 1:  22.5 deg
twist bone 2:  45.0 deg
twist bone 3:  67.5 deg
```

The 96.7 degree wrist rotation splits cleanly into a 40 degree bend and a 90 degree twist, and three twist bones take 22.5, 45 and 67.5 degrees of it. (The helper functions `qmul`, `qconj` and `quat_from_axis_angle` are standard and are in Appendix B.) This is exactly what Blender’s **Damped Track** plus **Copy Rotation** twist setups and Maya’s twist extraction nodes compute; knowing the decomposition lets you build it in an engine too, where runtime twist correction is common for characters whose forearms are driven by IK.

One warning: swing-twist is undefined when the swing is 180 degrees, and twist values flip as they pass 180. Forearms rarely twist that far, but shoulders can, which is why upper-arm twist setups often extract twist relative to a reference that moves with the clavicle instead of the rest pose.

## Spline spines

A chain of FK spine bones bends as a series of joints. A real spine, a tail, a tentacle or a snake bends as a smooth curve. Three tools give that curve:

1. **Spline IK** (Blender’s Spline IK constraint, Maya’s IK spline handle) fits a bone chain to a curve whose control points are driven by a few controls, usually hips, mid-spine and chest. The chain can stretch to the curve’s length or keep its length. Twist comes from the controls at each end and is blended along the chain.
2. **Bendy bones** (B-Bones in Blender) split one bone into segments that follow a Bezier curve defined by the bone’s ends and handles. They are ideal for cartoony limbs and for the in-between bones of a ribbon setup, and they export to engines only after baking to real bones.
3. **Ribbons** (common in Maya rigs): a NURBS surface driven by a few controls, with follicles riding on it to drive deform bones. The surface gives each bone a stable twist frame, which is why ribbons are popular for long, twisting limbs.

Animator-facing rules matter more than the technique: give the spine an **FK option** for broad posing and an **IK or spline option** for hips-driven motion, keep the chest control’s position independent of hip rotation if animators ask for it (many do), and make the mid-spine control optional so it does not add work in simple shots.

## Squash and stretch with volume

A cartoon rig needs limbs and heads that squash and stretch. Real flesh keeps its volume, so when a part stretches by a factor s along its length, it should thin by 1/√s in the other two directions: s · (1/√s)² = 1. Blender’s **Stretch To** constraint has volume preservation built in (its Volume Variation setting sets how strongly the bone thins), and B-Bones have ease and scale-in/out settings for the same job. A useful extra is a **volume multiplier** on the control, so animators can push past physical volume for a punchy stretch and get it back on the next frame.

As *Advanced Blender for Game Developers* explains in its section on stretchy limbs, engines often dislike scale on bones: some ignore it, some compress it poorly, and non-uniform scale can skew children. Keep stretch on the controls and mechanism layers for film work, and for games, bake it or limit it to bones the engine is known to handle.

## Rig speed

An animator who cannot see real-time playback cannot judge timing. Treat speed as a feature:

- **Measure.** Play a 100-frame range with the viewport set to show frame rate. Blender’s playback shows the achieved FPS; test with only the rig visible, then with the mesh.
- **Drivers.** Simple expressions (arithmetic and common functions) are evaluated without full Python in Blender and are fast; expressions that need Python, or many scripted drivers, slow playback. Prefer driving with constraints or Single Property and Transform Channel drivers.
- **Proxy meshes.** Give animators a low-resolution or cut-up mesh parented to bones (no skinning) for blocking, and the full skinned mesh for review.
- **Modifier order.** Heavy modifiers after the Armature modifier (subdivision, corrective smooth, cloth) should be disabled in the viewport during animation.
- **Evaluation.** Use Blender’s simplify settings and disable unneeded collections; Maya rigs use parallel evaluation and its profiler. In both, constraints that create cycles force slow re-evaluation and should be removed.

## Exercises

1. **Head space.** Extend `space_switch.py` with a third space, the head, and switch the hand from chest to head at frame 30 with compensation. Print the jump with and without compensation.
2. **Two twist bones.** A forearm has only two twist bones. Which shares of the twist would you give them, and why might a rigger choose 1/3 and 2/3 rather than 0.5 and 1.0?
3. **Volume.** A head control stretches to 1.6 times its height. By how much should its width and depth scale to keep volume? What if the animator sets the volume multiplier so only half the thinning applies?
