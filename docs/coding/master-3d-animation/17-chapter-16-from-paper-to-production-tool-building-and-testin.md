# Chapter 16. From paper to production tool: building and testing a Blender extension


Every method in this book started as a paper. The last skill this book teaches is the one that turns a paper into something an animation team uses on Monday: reading it for what matters, reproducing it, measuring it honestly, cutting it down to what production needs, and shipping it as a tool with tests. The chapter ends by building one such tool, a corrective baker that turns any slow deformer into something a game engine can play.

## Reading a paper as a production engineer

1. **Read the abstract and the figures first.** What does the method claim to do better, and on what? A method demonstrated on a 2,000-vertex armadillo may not survive a 60,000-vertex character with eyelashes.
2. **Find the one equation that is the method.** For bone heat it is −Δw + Hw = Hp; for ARAP the energy and its two steps; for LRA one inequality per particle. Everything else is setup, proof or variation.
3. **List the parameters and their defaults.** Pinocchio's c = 1, Delta Mush's pass count, DFTL's s_damping. These are where production tuning will happen, and where reproductions most often go wrong.
4. **Read the limitations section, and then look for the ones that are not in it.** The paper's examples rarely include what failed.
5. **Check what came after.** Direct Delta Mush followed Delta Mush; bounded biharmonic weights followed harmonic coordinates; motion matching followed motion graphs. Search for later papers that cite the one you are reading.

## Reproducing and measuring

Reproduce on the smallest case that shows the method's claim, exactly as this book's chapters did: a tube, a bar, a C-shaped cage, a cape. Then measure against two things: a baseline (LBS, plain Laplacian editing, a local solver without LRA, a spline) and, where one exists, the production tool's implementation (Blender's automatic weights, Smooth Corrective, Mesh Deform, cloth). The comparisons in this book found real things a reading of the papers would not: Delta Mush does nothing with a default pass count; a damped projector inverts IK priorities; a ten-bone decomposition fits worse than a six-bone one; harmonic binding in Blender still leaks a little across a gap. Write such findings down. They are the knowledge that makes a tool trustworthy.

## Cutting it down

Production rarely needs the whole paper. Decide what the tool must do for the people who will use it, and drop the rest: a game team needs the corrective at the poses its animations reach, not a general deformation framework. Prefer the variant that is predictable over the one that is best on average. Measure the cost on the production's real assets.

## The tool: a corrective baker

The problem: Chapter 5 showed that Delta Mush (Blender's Smooth Corrective) repairs twisting limbs beautifully, and that game engines cannot afford to run it. The standard production answer is a **pose-space corrective**: at a key pose, store the difference between the good deformation and plain skinning as a shape key, and drive the shape key by the pose (*Advanced*, Chapter 5, built the driving side with RBF interpolation). The engine then needs only skinning and morph targets.

There is one subtlety. A shape key is applied *before* the Armature modifier, in rest space, but the correction was measured *after* skinning, in posed space. So the baker must undo the skinning. For a vertex with skinning matrix M = Σₖ wₖ Sₖ (the blend of its bones' pose-times-inverse-rest matrices), LBS maps a rest-space offset δ to the posed offset Aδ, where A is the 3 × 3 linear part of M. To produce a posed correction c, the rest-space shape key must hold

$$
\delta = A^{-1}\,\big(x_{\text{target}} - \mathrm{LBS}(p)\big)
$$


The extension below implements exactly that as an operator, Bake Corrective Shape Key, which appears in the shape key menu. It is an add-on extension in Blender's current format: a folder with `__init__.py` and a `blender_manifest.toml` that gives the required fields (`schema_version`, `id`, `version`, `name`, `tagline`, `maintainer`, `type`, `blender_version_min` of at least 4.2.0, and `license`). Both files are printed in Appendix C. The core is the skinning-matrix function and the operator's `execute`:

```python
"""Corrective Baker: store what a slow deformer (Corrective Smooth, a
simulation, a sculpt) does at the current pose as a shape key that works
under the Armature modifier, so a game engine can play it with LBS alone."""
import bpy
import numpy as np


def _skin_matrices(ob, arm_ob):
    """3x4 skinning matrix per vertex: sum_k w_k * (pose_k @ rest_k^-1), object space."""
    me = ob.data
    n = len(me.vertices)
    to_obj = ob.matrix_world.inverted() @ arm_ob.matrix_world
    bone_mats = {}
    for pb in arm_ob.pose.bones:
        S = to_obj @ pb.matrix @ pb.bone.matrix_local.inverted() @ to_obj.inverted()
        bone_mats[pb.name] = np.array(S)[:3]
    M = np.zeros((n, 3, 4)); total = np.zeros(n)
    names = [g.name for g in ob.vertex_groups]
    for v in me.vertices:
        for g in v.groups:
            S = bone_mats.get(names[g.group])
            if S is not None and g.weight > 0:
                M[v.index] += g.weight * S; total[v.index] += g.weight
    M /= np.maximum(total, 1e-12)[:, None, None]
    return M


class CORRECTIVE_OT_bake(bpy.types.Operator):
    """Bake the evaluated mesh at this pose into a rest-space shape key"""
    bl_idname = "corrective.bake"
    bl_label = "Bake Corrective Shape Key"
    bl_options = {'REGISTER', 'UNDO'}

    key_name: bpy.props.StringProperty(name="Shape Key", default="Corrective")

    @classmethod
    def poll(cls, context):
        ob = context.object
        return ob and ob.type == 'MESH' and any(m.type == 'ARMATURE' for m in ob.modifiers)

    def execute(self, context):
        ob = context.object
        arm_mod = next(m for m in ob.modifiers if m.type == 'ARMATURE')
        if arm_mod.object is None:
            self.report({'ERROR'}, "The Armature modifier has no armature")
            return {'CANCELLED'}
        dg = context.evaluated_depsgraph_get()
        ev = ob.evaluated_get(dg)
        em = ev.to_mesh()
        if len(em.vertices) != len(ob.data.vertices):
            ev.to_mesh_clear()
            self.report({'ERROR'}, "A modifier changes the vertex count; bake needs a one-to-one mesh")
            return {'CANCELLED'}
        target = np.array([v.co for v in em.vertices]); ev.to_mesh_clear()
        rest = np.array([v.co for v in ob.data.vertices])
        M = _skin_matrices(ob, arm_mod.object)
        lbs = np.einsum('vij,vj->vi', M, np.c_[rest, np.ones(len(rest))])
        # Undo the skinning: delta_rest = A^-1 (target - LBS), A = linear part of M.
        delta = np.linalg.solve(M[:, :, :3], (target - lbs)[:, :, None])[:, :, 0]
        if ob.data.shape_keys is None:
            ob.shape_key_add(name="Basis", from_mix=False)
        key = ob.data.shape_keys.key_blocks.get(self.key_name) or ob.shape_key_add(name=self.key_name, from_mix=False)
        key.data.foreach_set("co", (rest + delta).ravel())
        ob.data.update()
        self.report({'INFO'}, f"Baked {len(rest)} vertices into '{key.name}' "
                              f"(largest correction {np.linalg.norm(delta, axis=1).max():.4f})")
        return {'FINISHED'}
```

## Testing it headless

A tool without a test is a rumour. The test builds a two-bone tube with an Armature modifier and a 100-pass Smooth Corrective modifier, twists the second bone by 150°, bakes, then switches Smooth Corrective off (the engine does not have it), turns the shape key on and checks that the Armature modifier alone now reproduces the smoothed result. It also checks that the rest pose is unchanged with the key off.

```python
"""c16_test.py: headless test of the Corrective Baker extension. Bake the
Corrective Smooth result at a twisted pose, switch Corrective Smooth off,
turn the shape key on, and check the Armature modifier alone reproduces it."""
import sys
import numpy as np
import bpy

sys.path.insert(0, "c16_ext")
import corrective_baker
from mcommon import tube, smooth_weights

bpy.ops.wm.read_factory_settings(use_empty=True)
corrective_baker.register()
V, F = tube(radius=0.1, length=0.9, rings=37, segs=16)
W = smooth_weights(V, 2, 0.45, width=0.35)
me = bpy.data.meshes.new("Arm"); me.from_pydata(V.tolist(), [], F.tolist())
ob = bpy.data.objects.new("Arm", me); bpy.context.collection.objects.link(ob)
arm = bpy.data.armatures.new("Rig"); rig = bpy.data.objects.new("Rig", arm)
bpy.context.collection.objects.link(rig); rig.location = (0.3, 0, 0); ob.location = (0.3, 0, 0)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='EDIT')
b0 = arm.edit_bones.new("B0"); b0.head = (0, 0, 0); b0.tail = (0, 0, 0.45)
b1 = arm.edit_bones.new("B1"); b1.head = (0, 0, 0.45); b1.tail = (0, 0, 0.9); b1.parent = b0
bpy.ops.object.mode_set(mode='OBJECT')
for k in range(2):
    g = ob.vertex_groups.new(name=f"B{k}")
    for i in range(len(V)):
        g.add([i], float(W[i, k]), 'REPLACE')
ob.modifiers.new("Armature", 'ARMATURE').object = rig
cs = ob.modifiers.new("Smooth", 'CORRECTIVE_SMOOTH'); cs.iterations = 100; cs.rest_source = 'ORCO'
pb = rig.pose.bones["B1"]; pb.rotation_mode = 'XYZ'; pb.rotation_euler = (0, np.radians(150), 0)


def evaluated():
    dg = bpy.context.evaluated_depsgraph_get(); dg.update()
    ev = ob.evaluated_get(dg); X = np.array([v.co for v in ev.to_mesh().vertices]); ev.to_mesh_clear()
    return X


target = evaluated()
bpy.context.view_layer.objects.active = ob
print("poll:", corrective_baker.CORRECTIVE_OT_bake.poll(bpy.context))
print("bake:", bpy.ops.corrective.bake(key_name="Twist150"))
cs.show_viewport = False                      # the engine has no Corrective Smooth
key = me.shape_keys.key_blocks["Twist150"]
key.value = 0.0; plain = evaluated()
key.value = 1.0; baked = evaluated()
print(f"Armature only, key off: differs from Corrective Smooth by up to "
      f"{1000 * np.linalg.norm(plain - target, axis=1).max():.1f} mm")
print(f"Armature only, key on : differs by up to {1000 * np.linalg.norm(baked - target, axis=1).max():.4f} mm")
pb.rotation_euler = (0, 0, 0); key.value = 0.0
print(f"rest pose with key off: largest change {1000 * np.abs(evaluated() - V).max():.4f} mm")
corrective_baker.unregister()
```
```text
poll: True
Info: Baked 594 vertices into 'Twist150' (largest correction 0.4717)
bake: {'FINISHED'}
Armature only, key off: differs from Corrective Smooth by up to 122.1 mm
Armature only, key on : differs by up to 0.0000 mm
rest pose with key off: largest change 0.0000 mm
```

Without the corrective, plain skinning is up to 122 mm from the smoothed result: the candy-wrapper collapse. With the baked key at full strength, the Armature modifier alone reproduces Smooth Corrective to within 0.0000 mm, as the algebra promises, and the rest pose is untouched.

The test also exposed something the algebra hides. The operator reported its largest rest-space correction as 0.47 m, on a limb of radius 0.1 m. At a 150° twist, the soft-weighted vertices at the joint are blended half and half between two bones rotated 150° apart, so A is close to singular, and undoing it multiplies the correction enormously. At the baked pose, at full strength, the key is exact. But a pose-space driver fades the key in on the way into the pose, at smaller twists where A is no longer near-singular, and there those vertices receive a large share of the 0.47 m offset and bulge far out of the limb. A production baker must handle this. Two standard answers, both left as exercises: bake at several intermediate poses so that no single key carries an extreme correction, and replace A⁻¹ with a damped inverse (Aᵀ(AAᵀ + λ²I)⁻¹, the same damping as Chapter 1) that limits the correction where skinning has collapsed, accepting a small error there.

## Validating and building the extension

Blender's manual documents `blender --command extension validate` and `blender --command extension build`. The same tool ships inside the `bpy` module as `blender_ext.py`, so the listing below ran it directly:

```text
Success parsing TOML in "corrective_baker"
building: corrective_baker-1.0.0.zip
complete
created: "../../out/ext/corrective_baker-1.0.0.zip", 1909
```

The result is a 1.9 KB zip containing the manifest and `__init__.py`, ready for Install from Disk or for upload to the Blender Extensions Platform, where the manual says it is reviewed before publication.

## What the tool still needs before a team uses it

- The damped inverse and multi-pose baking described above, with a test for each.
- A driver set-up step that creates the pose driver (RBF or a simple angle driver) for the baked key.
- A check that refuses modifier stacks that change vertex count before the Armature modifier, which the operator already does for the evaluated mesh.
- Documentation in the add-on's manifest `website` field, and a changelog.
- A version number that follows semantic versioning, which the manifest requires.

## Closing the series

The four books in this series have gone from the bouncing ball to the algorithms inside every tool an animator touches. The craft has not changed in that journey: timing, spacing, weight, appeal and acting are still what audiences see. What changes with mastery is how much of the craft you can put into the tools, so that the people who animate with them spend their time on performance rather than on fighting a rig, a deformer or a simulation. Build tools that do what animators mean, measure them honestly, and keep the animator in control.

## Exercises

1. **Undoing the skinning.** Show that if the shape key holds p + δ with δ = A⁻¹(x − LBS(p)), the Armature modifier produces exactly x. Which assumption about the Armature modifier does this rely on?
2. **The singular case.** A vertex has weights 0.5 and 0.5 on two bones whose rotations differ by 150° about the bone axis, with no translation. Compute the smallest singular value of A = 0.5 I + 0.5 R. How much does A⁻¹ amplify a correction in that direction?
3. **Damped inverse.** Write the damped version of the bake for one vertex. What happens to the baked key's accuracy at full strength, and to its behaviour at half strength, as λ grows?
4. **A test you would add.** Write, in words, a test that would have caught the 0.47 m correction automatically, and choose its threshold.
