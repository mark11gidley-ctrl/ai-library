# Chapter 9: Rigging


A **rig** is the set of controls that moves a model. For games it is an **armature**, a skeleton of bones, with the mesh bound to it so each vertex follows one or more bones. The engine receives the bones and the weights and plays animation on them. This chapter builds the Walker's rig: eleven deforming bones that the game will see, plus control bones with inverse kinematics that only the animator uses.

## 9.1 Armatures and bones

Add an armature with **Shift+A > Armature**. Tab into its Edit Mode and you edit bones: each has a **head** (the pivot), a **tail** (which sets its length and its Y axis) and a **roll** (rotation around that axis). **E** extrudes a new bone from a selected tail, **Shift+A** adds a free bone, and **Ctrl+P** parents selected bones to the active one, either **Connected** (the child's head snaps to the parent's tail) or **Keep Offset**.

Armatures have three modes:

| Mode | Tab key | What you change |
| --- | --- | --- |
| Object Mode | | The whole armature object |
| Edit Mode | Tab | The **rest pose**: bone positions, parents, roll |
| Pose Mode | Ctrl+Tab | The **pose**: bone rotations and locations for animation |

Bones are named like objects, and the same `.L` and `.R` suffixes mark sides. **Armature > Symmetrize** in Edit Mode copies `.L` bones to `.R` across X. In the Bone properties, **Deform** decides whether the bone moves vertices. Turn it off for control bones.

## 9.2 Binding the mesh: weights

The mesh follows the armature through an **Armature modifier**, which reads **vertex groups** whose names match bone names. A vertex in group `shin.L` with weight 1.0 moves fully with the shin bone. A vertex in two groups with weights 0.5 each moves halfway between them, which is how soft, organic deformation works.

There are three ways to make the weights:

1. **Automatic weights.** Select the mesh, Shift+select the armature, **Ctrl+P > With Automatic Weights**. Blender calculates smooth weights by bone proximity. Good first pass for organic characters, usually needing cleanup.
2. **Weight painting.** In **Weight Paint** mode you paint weights with a brush: red is 1.0, blue is 0. Select a bone with Ctrl+click to paint its group.
3. **Rigid weights by script or by assignment.** Each part is fully in one group. Perfect for robots, vehicles and anything with hard joints.

The Walker already has rigid weights from chapter 5, so its binding is just the Armature modifier and a parent.

Game engines limit how many bones may influence one vertex, commonly four, and some mobile setups two. Use **Weights > Limit Total** in Weight Paint mode to enforce it, and **Normalize All** so each vertex's weights add up to 1.

## 9.3 Forward and inverse kinematics

With **forward kinematics** (FK) you rotate each bone in the chain yourself: thigh, then shin, then foot. It gives full control and is natural for arcs such as arm swings.

With **inverse kinematics** (IK) you move a target, such as a foot control, and Blender rotates the chain to reach it. IK is natural for anything that must stay planted: feet on the ground, hands on a wheel. An IK constraint on the shin with a **chain length** of 2 rotates the shin and thigh. A **pole target** decides which way the knee points.

The standard leg setup, which the Walker uses:

1. Deforming bones `thigh`, `shin`, `foot`, connected in a chain.
2. A control bone `foot_ik`, parented to the root, not deforming, at the ankle and aligned with the foot.
3. A control bone `knee_pole` in front of the knee, parented to the root, not deforming.
4. An **IK** constraint on the shin, target `foot_ik`, pole `knee_pole`, chain length 2.
5. A **Copy Rotation** constraint on the foot, target `foot_ik`, so the foot stays flat when the leg moves.

The **pole angle** rotates the chain around the line from hip to ankle. If the knee twists sideways when you add the pole, the pole angle is wrong: try −90°, 90°, 0° and 180° until the rest pose does not move. The script below measures this as "rest-pose drift" so you can see when it is right.

## 9.4 Rigs and game engines

Engines import only bones and weights. Constraints, IK, drivers and custom shapes stay in Blender. That is fine, because the exporter **bakes** the result: it samples every bone's final pose at every frame and writes plain rotations and positions. So you can animate with all of Blender's tools and still ship a simple skeleton. Two consequences:

1. Keep the **deforming skeleton** clean and named the way the engine and any shared animations expect.
2. Mark control bones non-deforming and export **deform bones only**, so the game never sees `foot_ik` or `knee_pole`.

For humanoid characters, the bundled **Rigify** add-on generates a complete rig with FK/IK switching from a meta-rig, plus a separate deform skeleton. Unity's Humanoid avatar, Unreal's retargeting and Godot's skeleton profile can map a Rigify-style skeleton to their own. For a simple mech, a hand-built rig like the Walker's is clearer and lighter.

## 9.5 Running project: rig the Walker

The bones, in armature space (metres):

| Bone | Head | Tail | Parent | Deforms |
| --- | --- | --- | --- | --- |
| root | (0, 0, 0) | (0, 0.4, 0) | | no |
| pelvis | (0, 0, 0.95) | (0, 0, 1.07) | root | yes |
| torso | (0, 0, 1.07) | (0, 0, 1.55) | pelvis, connected | yes |
| head | (0, −0.25, 1.55) | (0, −0.25, 1.70) | torso | yes |
| gun.L | (0.45, 0.05, 1.32) | (0.45, −0.35, 1.32) | torso | yes |
| thigh.L | (0.30, 0, 0.95) | (0.30, −0.02, 0.52) | pelvis | yes |
| shin.L | (0.30, −0.02, 0.52) | (0.30, 0, 0.10) | thigh.L, connected | yes |
| foot.L | (0.30, 0, 0.10) | (0.30, −0.20, 0.04) | shin.L, connected | yes |
| foot_ik.L | (0.30, 0, 0.10) | (0.30, −0.20, 0.04) | root | no |
| knee_pole.L | (0.30, −0.60, 0.52) | (0.30, −0.70, 0.52) | root | no |

The right side mirrors X. The knee sits 2 cm in front of the line from hip to ankle. That small bend tells the IK solver which way the knee should fold, so it never snaps backwards.

```python
# file: walker_rig.py
"""Chapter 9: build an armature with IK legs and bind the Walker with rigid weights."""
import math
import bpy
from mathutils import Matrix, Vector

bpy.ops.wm.open_mainfile(filepath="walker_baked.blend")
walker = bpy.data.objects["Walker"]

arm_data = bpy.data.armatures.new("WalkerRig")
rig = bpy.data.objects.new("WalkerRig", arm_data)
bpy.context.scene.collection.objects.link(rig)
rig.show_in_front = True
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")             # bones are created in Edit Mode

def bone(name, head, tail, parent=None, deform=True, connect=False):
    eb = arm_data.edit_bones.new(name)
    eb.head, eb.tail = Vector(head), Vector(tail)
    eb.parent = arm_data.edit_bones[parent] if parent else None
    eb.use_connect = connect
    eb.use_deform = deform
    return eb

bone("root", (0, 0, 0), (0, 0.4, 0), deform=False)
bone("pelvis", (0, 0, 0.95), (0, 0, 1.07), "root")
bone("torso", (0, 0, 1.07), (0, 0, 1.55), "pelvis", connect=True)
bone("head", (0, -0.25, 1.55), (0, -0.25, 1.70), "torso")
for side, x in (("L", 0.30), ("R", -0.30)):
    gx = 0.45 if side == "L" else -0.45
    bone(f"gun.{side}", (gx, 0.05, 1.32), (gx, -0.35, 1.32), "torso")
    bone(f"thigh.{side}", (x, 0, 0.95), (x, -0.02, 0.52), "pelvis")
    bone(f"shin.{side}", (x, -0.02, 0.52), (x, 0, 0.10), f"thigh.{side}", connect=True)
    bone(f"foot.{side}", (x, 0, 0.10), (x, -0.20, 0.04), f"shin.{side}", connect=True)
    # Controls the animator moves; they never deform the mesh.
    bone(f"foot_ik.{side}", (x, 0, 0.10), (x, -0.20, 0.04), "root", deform=False)
    bone(f"knee_pole.{side}", (x, -0.60, 0.52), (x, -0.70, 0.52), "root", deform=False)
bpy.ops.object.mode_set(mode="POSE")

for side in ("L", "R"):
    ik = rig.pose.bones[f"shin.{side}"].constraints.new("IK")
    ik.target, ik.subtarget = rig, f"foot_ik.{side}"
    ik.pole_target, ik.pole_subtarget = rig, f"knee_pole.{side}"
    ik.pole_angle = math.radians(-90)
    ik.chain_count = 2                             # shin + thigh
    rot = rig.pose.bones[f"foot.{side}"].constraints.new("COPY_ROTATION")
    rot.target, rot.subtarget = rig, f"foot_ik.{side}"   # foot stays level
bpy.ops.object.mode_set(mode="OBJECT")

# Bind: parent the mesh and add an Armature modifier that uses vertex groups.
walker.parent = rig
mod = walker.modifiers.new("Armature", "ARMATURE")
mod.object = rig
mod.use_vertex_groups = True

deform = {b.name for b in arm_data.bones if b.use_deform}
groups = {g.name for g in walker.vertex_groups}
print("Deforming bones:", len(deform), "| vertex groups:", len(groups),
      "| groups without a bone:", sorted(groups - deform) or "none")

def drift(rig):
    """Largest angle (degrees) between each bone's rest and posed direction."""
    bpy.context.view_layer.update()
    worst = 0.0
    for pb in rig.pose.bones:
        rest = pb.bone.matrix_local.to_3x3() @ Vector((0, 1, 0))
        posed = pb.matrix.to_3x3() @ Vector((0, 1, 0))
        worst = max(worst, math.degrees(rest.angle(posed)))
    return worst
print(f"Rest-pose drift with IK on: {drift(rig):.2f} degrees")

# Test the leg: lift the left foot control 20 cm and move it 15 cm forward.
ctrl = rig.pose.bones["foot_ik.L"]
# pb.location is in the bone's own axes; pb.matrix is in armature space,
# so set the matrix to move the control in plain world-style terms.
ctrl.matrix = Matrix.Translation((0, -0.15, 0.20)) @ ctrl.matrix
bpy.context.view_layer.update()
knee = rig.matrix_world @ rig.pose.bones["shin.L"].head
foot = rig.matrix_world @ rig.pose.bones["foot.L"].head
print(f"Left knee now at y={knee.y:+.3f} z={knee.z:.3f} (bends forward: {knee.y < -0.02})")
print(f"Left ankle now at y={foot.y:+.3f} z={foot.z:.3f}")
ctrl.location = (0, 0, 0)
bpy.ops.wm.save_as_mainfile(filepath="walker_rig.blend")
```

Output:

```text
Deforming bones: 11 | vertex groups: 11 | groups without a bone: none
Rest-pose drift with IK on: 0.00 degrees
Left knee now at y=-0.334 z=0.678 (bends forward: True)
Left ankle now at y=-0.150 z=0.300
```

The test at the end moves the left foot control 15 cm forward and 20 cm up. The ankle follows exactly, to (−0.150, 0.300), and the knee comes forward and up to y = −0.334, which is a correct, forward-bending knee. Drift 0.00 degrees means the IK and Copy Rotation constraints leave the rest pose untouched.

An early version of this rig had `foot_ik` lying flat while the foot bone pointed slightly down toward the toe. The Copy Rotation constraint then rotated the foot by the difference, and the drift check reported 16.7 degrees. Aligning the control with the bone it drives fixed it. Measuring the rest pose like this catches rig mistakes before they reach the animation.

Two API details:

1. **Bones are created in Edit Mode** as `edit_bones`. Pose-mode data (`pose.bones`) and constraints exist only after leaving Edit Mode. Edit bones are invalid outside Edit Mode, so never keep references to them.
2. **`pose_bone.location` is in the bone's own axes**, relative to its rest position, not in world axes. The foot control points forward and down, so moving it "up" means a mix of its local Y and Z. The script sets `pose_bone.matrix`, which is in armature space, to move it in plain terms. Chapter 10 converts offsets to bone space for keyframing instead.

## 9.6 Walkthrough: weight painting

Weight painting matters as soon as a mesh must bend smoothly: a character's elbow, a hose or a tail. The workflow:

1. Select the armature, then the mesh (so the mesh is active and the armature selected), and switch to **Weight Paint** mode (Ctrl+Tab cycles modes).
2. **Ctrl+click** a bone to make its vertex group active. The mesh shows that group's weights: red is 1, blue is 0.
3. Paint with the **Draw** brush. In the Tool settings set **Weight**, **Radius** (F) and **Strength** (Shift+F). **Ctrl** while painting subtracts.
4. Use the **Blur** brush to smooth transitions and the **Gradient** tool in the toolbar for long, even falloffs.
5. Pose the bone in Pose Mode while painting (with the armature selected you can rotate bones directly) and check the deformation as you go.
6. Finish with **Weights > Normalize All** and **Weights > Limit Total** (4) so the mesh meets engine limits.

Turn on **Auto Normalize** in the Options so painting one group adjusts the others to keep each vertex's sum at 1. Turn on **X Mirror** for symmetric characters so the `.L` and `.R` groups get painted together.

## 9.7 Bone collections, roll and naming for engines

Since Blender 4.0, bones are organised in **bone collections** instead of the old 32 layers. Use them to show and hide groups of bones while animating: `Deform`, `Controls`, `IK`. In the Armature properties, bone collections can be hidden, made unselectable or shown only in certain modes.

**Bone roll** is the rotation of a bone around its own length. It decides which way "rotate on X" bends a joint. Keep roll consistent, for example all leg bones rolled so their X axis points sideways, so that knees and elbows bend around the same local axis. **Armature > Bone Roll > Recalculate** (Shift+N in Edit Mode) sets roll from a chosen axis.

Engines with humanoid retargeting map your bones to their own skeleton. Unity's Humanoid avatar and Unreal's IK Retargeter can usually guess the mapping from common names such as `hips`, `spine`, `upper_arm.L`, `thigh.L`; Rigify's deform bones (prefixed `DEF-`) map with a little manual help. Keep names simple and consistent, and you save that work for every character.

## 9.8 Rigify in practice

For a humanoid, Rigify saves days:

1. Enable **Rigify** in Preferences > Add-ons (it is bundled).
2. **Shift+A > Armature > Human (Meta-Rig)**. Scale it to your character's size and, in Edit Mode, move the meta-rig's joints to match the character's shoulders, elbows, knees and so on.
3. In the Armature properties, Rigify panel, click **Generate Rig**. Rigify builds a full control rig with FK/IK switches, foot rolls and widgets, plus a separate set of `DEF-` deform bones.
4. Bind the mesh to the generated rig with automatic weights and fix the weights by painting.
5. For export, export only the deform bones. Many studios use a small add-on or script to create a clean game skeleton from the `DEF-` bones.

## 9.9 Common rigging mistakes

| Mistake | Symptom | Fix |
| --- | --- | --- |
| Unapplied scale on the armature or mesh | Mesh explodes or shrinks when posed in the engine | Apply scale to both before binding |
| Wrong pole angle | Knee twists sideways at rest | Measure drift; adjust the pole angle |
| Straight IK chain | IK bends the wrong way or flips | Pre-bend the rest pose slightly |
| Control bones exported | Extra bones in the engine | Turn off Deform; export deform bones only |
| More than four influences | Engine drops weights, mesh jitters | Limit Total, Normalize All |
| Mesh not parented, only modifier | Mesh stays behind when the rig object moves | Parent the mesh to the armature too |

## Exercises

1. **Automatic weights on a soft mesh.** Make a cylinder 2 m tall with 20 loop cuts, add a three-bone chain inside it, and bind it with automatic weights. Bend the middle bone 60 degrees and inspect the deformation. Then bind the Walker the same way and describe why automatic weights are wrong for it.
2. **Find the pole angle by script.** Write a function that tries pole angles of −180° to 180° in steps of 15°, measures the rest-pose drift for each, and returns the best. Run it on a copy of the Walker rig with the knee_pole moved to the side, at (0.9, 0, 0.52).
3. **A head that aims.** Add a control bone `look_target` 2 m in front of the Walker at head height, and a **Damped Track** constraint on the `head` bone so the sensor always points at it. Move the target and check that the export in chapter 12 still contains only the eleven deforming bones.
4. **A soft hose.** Model a 1 m tube with 16 segments, rig it with four bones in a chain, bind it with automatic weights, and smooth the weights with the Blur brush so it bends evenly. Compare a bend of 90 degrees before and after smoothing.
5. **Bone collections in Python.** Write a script that creates bone collections `Deform` and `Controls` on the Walker rig and assigns each bone to one of them according to `use_deform`. Then hide `Controls` and confirm only the eleven deforming bones are visible.
