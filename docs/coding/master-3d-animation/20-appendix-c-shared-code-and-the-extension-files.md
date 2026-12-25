# Appendix C. Shared code and the extension files


## mcommon.py

The helper module the listings import from Chapter 3 on. Put it in the same folder as the scripts.

```python
"""mcommon.py: small helpers shared by the book's NumPy listings.

A closed tube mesh (the stand-in for an arm, a tail or a finger), a bone
chain with forward kinematics, linear blend skinning and the cotangent
Laplacian. Nothing here is specific to one chapter.
"""
import numpy as np
import scipy.sparse as sp


def tube(radius=0.1, length=1.0, rings=21, segs=16):
    """Closed tube along +Z: rings of `segs` vertices plus two cap centres."""
    verts = []
    for i in range(rings):
        z = length * i / (rings - 1)
        for j in range(segs):
            a = 2 * np.pi * j / segs
            verts.append((radius * np.cos(a), radius * np.sin(a), z))
    bottom = len(verts); verts.append((0.0, 0.0, 0.0))
    top = len(verts); verts.append((0.0, 0.0, length))
    tris = []
    for i in range(rings - 1):
        for j in range(segs):
            a = i * segs + j
            b = i * segs + (j + 1) % segs
            c = a + segs
            d = b + segs
            tris += [(a, b, d), (a, d, c)]
    last = (rings - 1) * segs
    for j in range(segs):
        tris.append((bottom, (j + 1) % segs, j))
        tris.append((top, last + j, last + (j + 1) % segs))
    return np.array(verts, float), np.array(tris, int)


def rot_x(angle):
    c, s = np.cos(angle), np.sin(angle)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]], float)


def chain_fk(angles, bone_len):
    """Bones along +Z, each bending about X by angles[k] at its head.
    Returns 4x4 world matrices of each bone (rest bones have identity rotation)
    and the matching rest matrices."""
    world, rest = [], []
    R = np.eye(3); p = np.zeros(3)
    for k, a in enumerate(angles):
        R = R @ rot_x(a)
        M = np.eye(4); M[:3, :3] = R; M[:3, 3] = p
        world.append(M)
        Rm = np.eye(4); Rm[2, 3] = k * bone_len
        rest.append(Rm)
        p = p + R @ np.array([0, 0, bone_len])
    return world, rest


def lbs(rest_verts, weights, world, rest):
    """Linear blend skinning: v' = sum_k w_k * W_k * R_k^-1 * v."""
    vh = np.c_[rest_verts, np.ones(len(rest_verts))]
    out = np.zeros_like(rest_verts)
    for k in range(len(world)):
        S = world[k] @ np.linalg.inv(rest[k])
        out += weights[:, k:k + 1] * (vh @ S.T)[:, :3]
    return out


def smooth_weights(verts, n_bones, bone_len, width=0.6):
    """Distance-to-joint weights with a soft falloff; rows sum to one."""
    z = verts[:, 2]
    centres = (np.arange(n_bones) + 0.5) * bone_len
    w = np.exp(-((z[:, None] - centres[None, :]) / (width * bone_len)) ** 2)
    return w / w.sum(1, keepdims=True)


def cotan_laplacian(V, F):
    """Symmetric cotangent Laplacian L (negative semi-definite, rows sum to 0)
    and the lumped (barycentric) vertex areas."""
    n = len(V)
    I, J, W = [], [], []
    area = np.zeros(n)
    for (i, j, k) in F:
        for (a, b, c) in ((i, j, k), (j, k, i), (k, i, j)):
            u, v = V[a] - V[c], V[b] - V[c]
            cot = np.dot(u, v) / (np.linalg.norm(np.cross(u, v)) + 1e-12)
            I += [a, b]; J += [b, a]; W += [0.5 * cot, 0.5 * cot]
        A = 0.5 * np.linalg.norm(np.cross(V[j] - V[i], V[k] - V[i]))
        area[[i, j, k]] += A / 3
    L = sp.coo_matrix((W, (I, J)), shape=(n, n)).tocsr()
    L = L - sp.diags(np.asarray(L.sum(1)).ravel())
    return L, area


def volume(V, F):
    """Signed volume of a closed triangle mesh (divergence theorem)."""
    a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]
    return np.einsum('ij,ij->i', a, np.cross(b, c)).sum() / 6.0


def edges(F):
    E = np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]])
    E.sort(1)
    return np.unique(E, axis=0)
```

## The Corrective Baker extension

`blender_manifest.toml`:

```toml
schema_version = "1.0.0"

id = "corrective_baker"
version = "1.0.0"
name = "Corrective Baker"
tagline = "Bake any deformer's result into a pose-space shape key"
maintainer = "Your Name <you@example.com>"
type = "add-on"
blender_version_min = "4.2.0"
license = ["SPDX:GPL-3.0-or-later"]
tags = ["Animation", "Rigging"]
```

`__init__.py`:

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


def menu(self, context):
    self.layout.operator(CORRECTIVE_OT_bake.bl_idname)


def register():
    bpy.utils.register_class(CORRECTIVE_OT_bake)
    bpy.types.MESH_MT_shape_key_context_menu.append(menu)


def unregister():
    bpy.types.MESH_MT_shape_key_context_menu.remove(menu)
    bpy.utils.unregister_class(CORRECTIVE_OT_bake)
```
