# Chapter 5. Rigging I: armatures, bones and skinning


A rig is the puppet that animators move: a hierarchy of bones that deforms a mesh, plus controls that make the bones easy to pose. Animators who understand rigging animate faster, file better bug reports and can fix small rig problems themselves. This chapter covers the skeleton and skinning; chapter 6 covers the control layer on top, and chapter 7 the face. For a full production rig build, see *Advanced Blender for Game Developers*, chapters 11 and 12.

## Bones and hierarchy

In Blender a skeleton is an **armature** object containing **bones**. Each bone has a head (its pivot), a tail and a roll (its twist around its own length). Bones are arranged in a **hierarchy**: a child bone inherits the transforms of its parent, so rotating the upper arm carries the forearm and hand with it.

Armatures have three modes:

| Mode | What you edit | Used by |
| --- | --- | --- |
| Edit Mode | Bone placement, length, roll and parenting (the rest pose) | Riggers |
| Pose Mode | Bone transforms over time | Animators |
| Object Mode | The armature object as a whole | Scene layout |

A typical humanoid deform skeleton has 50 to 70 bones (without fingers about 20 to 25), arranged as root ▸ hips ▸ spine chain ▸ neck ▸ head, with arms branching from the upper spine and legs from the hips. The **root** bone sits on the ground between the feet and moves the whole character; game engines use it for root motion (chapter 14).

## Bone orientation and naming

Two conventions save hours of pain:

1. **Consistent axes.** Point every bone’s Y axis along its length (Blender does this automatically) and choose a consistent roll so that the main bending axis is the same across limbs. Then “rotate X to bend” works for every elbow, knee and finger. Recalculate roll (Shift N in Edit Mode) with a consistent option and check with the bone axes overlay.
2. **Symmetrical names.** Name paired bones with a side suffix such as `.L` and `.R` (`upper_arm.L`, `upper_arm.R`). Blender’s mirror tools, pose copy and paste flipped, and symmetrize all rely on these suffixes. Maya rigs usually use prefixes (`L_arm`, `R_arm`); retargeting tools can map either.

## Skinning: binding the mesh to the bones

**Skinning** (Blender calls it parenting with an Armature modifier; Maya calls it binding) makes each vertex follow one or more bones. Each bone has a **vertex group** of the same name, and each vertex stores a weight from 0 to 1 per group. In standard **linear blend skinning**, a vertex’s final position is the weighted average of where each influencing bone would move it.

Three ways to set weights:

1. **Automatic weights** (bone heat). Blender spreads weights based on distance and visibility from each bone. Fast and often good for a first pass.
2. **Weight painting.** Paint weights by hand in Weight Paint mode. Every production rig is finished this way.
3. **Data transfer.** Copy weights from a similar, already weighted mesh, such as a body to its clothing, with the Data Transfer modifier.

The script below builds a tube, a three-bone chain and binds them with automatic weights, then prints the weights at five heights and bends the chain. It was run with `bpy` 5.3.1.

```python
import bpy, math
import bmesh
bpy.ops.wm.read_factory_settings(use_empty=True)

# A 3 m tall open tube, built ring by ring
mesh = bpy.data.meshes.new("Tail")
bm = bmesh.new()
rings = 13                      # a ring every 0.25 m gives the bend room to deform
ring_verts = []
for r in range(rings):
    z = r * 0.25
    ring_verts.append([bm.verts.new((0.2 * math.cos(a * math.tau / 16),
                                     0.2 * math.sin(a * math.tau / 16), z))
                       for a in range(16)])
for r in range(rings - 1):
    for a in range(16):
        b = (a + 1) % 16
        bm.faces.new((ring_verts[r][a], ring_verts[r][b],
                      ring_verts[r + 1][b], ring_verts[r + 1][a]))
bm.to_mesh(mesh); bm.free()
tail = bpy.data.objects.new("Tail", mesh)
bpy.context.collection.objects.link(tail)

# A three-bone chain along Z
arm_data = bpy.data.armatures.new("TailRig")
rig = bpy.data.objects.new("TailRig", arm_data)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='EDIT')
parent = None
for i in range(3):
    b = arm_data.edit_bones.new(f"tail.{i+1:02d}")
    b.head = (0, 0, i * 1.0)
    b.tail = (0, 0, (i + 1) * 1.0)
    if parent:
        b.parent = parent
        b.use_connect = True
    parent = b
bpy.ops.object.mode_set(mode='OBJECT')

# Parent with automatic weights (bone heat)
bpy.ops.object.select_all(action='DESELECT')
tail.select_set(True); rig.select_set(True)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.parent_set(type='ARMATURE_AUTO')
print("vertex groups:", [vg.name for vg in tail.vertex_groups])

# Weight of each bone at a few heights along the tail
def weights_at(z):
    v = min(tail.data.vertices, key=lambda v: abs((tail.matrix_world @ v.co).z - z))
    names = {vg.index: vg.name for vg in tail.vertex_groups}
    return {names[g.group]: round(g.weight, 2) for g in v.groups if g.weight > 0.01}
for z in (0.25, 1.0, 1.5, 2.0, 2.75):
    print(f"z={z:<5}", weights_at(z))

# Bend the chain 30 degrees per bone
for pb in rig.pose.bones:
    pb.rotation_mode = 'XYZ'
    pb.rotation_euler.x = math.radians(30)
bpy.context.view_layer.update()
tip = rig.matrix_world @ rig.pose.bones["tail.03"].tail
print("tip after bend:", tuple(round(c, 2) for c in tip))
```

```text
vertex groups: ['tail.01', 'tail.02', 'tail.03']
z=0.25  {'tail.01': 1.0}
z=1.0   {'tail.01': 0.5, 'tail.02': 0.5}
z=1.5   {'tail.02': 0.98}
z=2.0   {'tail.02': 0.5, 'tail.03': 0.5}
z=2.75  {'tail.03': 1.0}
tip after bend: (0.0, -2.37, 1.37)
```

At each joint (z = 1.0 and 2.0) the weights split 50/50, which is what makes the tube bend smoothly instead of creasing. An earlier draft of this script used a cylinder with no rings in the middle: every vertex then sat at the very bottom or top, so automatic weighting gave the middle bone nothing to hold. Bones can only deform the vertices that exist, which is why riggers ask modelers for edge loops at every joint.

## What good weights look like

- **Smooth falloff across joints.** Weights should blend over a short band around the joint, wider for soft areas (belly, shoulders) and narrower for bony ones (knuckles, knees).
- **Normalized.** A vertex’s weights should sum to 1. Use Weights ▸ Normalize All, and turn on Auto Normalize while painting.
- **Limited influences.** Game engines often limit each vertex to 4 bone influences (some allow 8). Use Weights ▸ Limit Total before export.
- **No stray weights.** A vertex on the left hand weighted to the right foot causes spikes when the foot moves. Clean with Weights ▸ Clean.

## Testing deformation

Riggers test every rig with a **range-of-motion** (ROM) animation: each joint bends through its full range, one after another. Check for:

| Problem | Cause | Fix |
| --- | --- | --- |
| Candy-wrapper twist at the wrist or upper arm | One bone carries the whole twist | Add twist bones that share the rotation |
| Elbow or knee collapses to a thin crease | Linear blend skinning loses volume at sharp bends | Preserve Volume (dual quaternion) on the Armature modifier, helper bones, or corrective shape keys (chapter 7) |
| Shoulder breaks when the arm lifts | Shoulders are the hardest joint in rigging | A clavicle bone, careful weights, and correctives |
| Spikes or stray vertices | Weights to the wrong bone | Clean weights; paint them out |

Blender’s Armature modifier offers **Preserve Volume**, which switches to dual quaternion skinning. It keeps volume in twists and bends but can make joints bulge. Many rigs combine both by using a vertex group to choose where Preserve Volume applies.

## Exercises

1. **Bend test.** Run the script above, then change it to 4 rings spaced 1 m apart (`rings = 4` and `z = r * 1.0`) and rerun. Which vertices does the middle bone now fully own, and what will the tube look like when it bends?
2. **ROM test.** Bind any humanoid mesh with automatic weights. Make a 120-frame ROM animation and list every deformation problem you find.
3. **Weight limits.** Find the maximum number of bone influences on any vertex of your mesh, then limit it to 4 and compare the deformation.
