# Chapter 5. Delta Mush: smoothing a deformation while keeping its detail


*Advanced 3D Animation* (Chapter 5) introduced Delta Mush as a deformer that hides weight-painting noise and skinning artefacts with little work. This chapter builds it, because the method is short, because it shows a pattern you will meet again (do the cheap thing, then repair it in a coordinate system that travels with the surface), and because the measurement shows the one setting that decides whether it works: how far the smoothing reaches.

Delta Mush was presented by Mancewicz, Derksen and Wilson at SIGGRAPH 2014 and quickly became standard on film characters. Maya ships it as the Delta Mush deformer. Blender's equivalent is the **Smooth Corrective** modifier (`CORRECTIVE_SMOOTH` in Python, still listed as Corrective Smooth in older versions), which the manual describes as reducing highly distorted areas by smoothing, typically after an Armature modifier.

## The method

Delta Mush needs only the rest mesh and the deformed mesh (usually the output of LBS):

1. **Smooth the rest mesh.** Apply n passes of Laplacian smoothing: move each vertex halfway toward the average of its neighbours. The smoothed rest mesh Rₛ has lost its detail.
2. **Record the detail as deltas in local frames.** At each vertex, the detail is δᵢ = pᵢ − Rₛ,ᵢ. Express it in a frame attached to the smoothed surface at that vertex: the normal, a tangent toward a fixed neighbour, and their cross product. In local coordinates the delta no longer depends on where the surface is or how it is oriented.
3. **Smooth the deformed mesh** with the same n passes. This removes the deformation's artefacts, along with the detail.
4. **Add the detail back.** Build the same local frame on the smoothed deformed surface and rotate each stored delta into it.

$$
x_i = D_{s,i} + F_i(D_s)\, F_i(R_s)^{\top} (p_i - R_{s,i})
$$


where F(·) is the 3 × 3 frame matrix. At rest, D = R, so Dₛ = Rₛ and the formula returns the rest mesh exactly: the listing measures a reconstruction error of 3 × 10⁻¹⁷ m. Away from rest, the smoothing averages away creases and collapses, and the deltas bring back wrinkles, edges and surface detail, carried along by the local frames.

## What it fixes, and the setting that matters

The listing tests three cases on a two-bone tube of radius 0.1 m. A 150° twist with soft weights is the classic candy-wrapper collapse of LBS. The same twist with **rigid** weights (each vertex 100% on one bone) shears the mesh into a tear. A 90° bend with rigid weights folds the inside of the elbow through itself. Two measures follow each case: the radius of the vertex ring at the joint as a fraction of the rest radius (1.00 is perfect, small means collapse) and the largest angle between neighbouring face normals near the joint (large means a crease or fold). Delta Mush runs with 10, 40, 100 and 200 smoothing passes. The same scene is then built in Blender with the Armature and Smooth Corrective modifiers.

```python
"""c05_deltamush.py: Delta Mush from scratch on an elbow, checked against
Blender's Corrective Smooth modifier on the same mesh, weights and poses."""
import numpy as np
import bpy
from mcommon import tube, lbs, smooth_weights, rot_x

V, F = tube(radius=0.1, length=0.9, rings=37, segs=16)
n = len(V)
W_soft = smooth_weights(V, 2, 0.45, width=0.35)
W_rigid = np.eye(2)[(V[:, 2] > 0.45).astype(int)]   # every vertex 100% one bone
nbrs = [set() for _ in range(n)]
for a, b, c in F:
    nbrs[a] |= {b, c}; nbrs[b] |= {a, c}; nbrs[c] |= {a, b}
nbrs = [np.array(sorted(s)) for s in nbrs]
ring = np.where(np.isclose(V[:, 2], 0.45))[0]       # the vertex ring at the joint


def smooth(X, iters, step=0.5):
    for _ in range(iters):
        X = X + step * (np.stack([X[nb].mean(0) for nb in nbrs]) - X)
    return X


def frames(X):
    """An orthonormal frame per vertex: normal from its faces, tangent to a neighbour."""
    N = np.zeros_like(X)
    fn = np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]])
    for k in range(3):
        np.add.at(N, F[:, k], fn)
    N /= np.linalg.norm(N, axis=1, keepdims=True)
    T = X[[nb[0] for nb in nbrs]] - X
    T -= (T * N).sum(1, keepdims=True) * N
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    return np.stack([T, np.cross(N, T), N], axis=2)


def delta_mush(rest, deformed, iters=10):
    Rs = smooth(rest, iters)
    delta = np.einsum('vji,vj->vi', frames(Rs), rest - Rs)   # rest detail in local frames
    Ds = smooth(deformed, iters)
    return Ds + np.einsum('vij,vj->vi', frames(Ds), delta)


def pose(kind, deg):
    """World and rest matrices of the two bones; bone 1 bends about X or twists about Z."""
    a = np.radians(deg)
    R = rot_x(a) if kind == "bend" else np.array(
        [[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])
    M1 = np.eye(4); M1[:3, :3] = R; M1[2, 3] = 0.45
    R1 = np.eye(4); R1[2, 3] = 0.45
    return [np.eye(4), M1], [np.eye(4), R1]


def ring_radius(X):
    """Mean distance of the joint ring from the joint, as a fraction of the 0.1 m radius."""
    return np.linalg.norm(X[ring] - [0, 0, 0.45], axis=1).mean() / 0.1


def crease(X):
    """Largest angle between neighbouring face normals near the joint, degrees."""
    fn = np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]])
    fn /= np.linalg.norm(fn, axis=1, keepdims=True)
    near = np.where(np.abs(V[F].mean(1)[:, 2] - 0.45) < 0.1)[0]
    worst, shared = 0.0, {}
    for f in near:
        for e in ((F[f, 0], F[f, 1]), (F[f, 1], F[f, 2]), (F[f, 2], F[f, 0])):
            key = tuple(sorted(e))
            if key in shared:
                worst = max(worst, np.degrees(np.arccos(np.clip(fn[f] @ fn[shared[key]], -1, 1))))
            shared[key] = f
    return worst


print(f"delta mush at rest reproduces the mesh to {np.abs(delta_mush(V, V) - V).max():.1e} m")
TESTS = [("twist", 150, W_soft, "soft"), ("twist", 150, W_rigid, "rigid"), ("bend", 90, W_rigid, "rigid")]
print("joint ring radius (1.00 = rest) / worst crease near the joint")
print(f"{'':16s}" + "".join(f"{k} {d} {w}".rjust(20) for k, d, w in [(t[0], t[1], t[3]) for t in TESTS]))
cells = [f"{ring_radius(D):.2f} / {crease(D):5.1f}°".rjust(20)
         for D in [lbs(V, W, *pose(k, d)) for k, d, W, _ in TESTS]]
print("LBS".ljust(16) + "".join(cells))
ours = {}
for it in (10, 40, 100, 200):
    row = []
    for k, d, W, w in TESTS:
        M = delta_mush(V, lbs(V, W, *pose(k, d)), it); ours[(k, w, it)] = M
        row.append(f"{ring_radius(M):.2f} / {crease(M):5.1f}°".rjust(20))
    print(f"mush, {it} iters".ljust(16) + "".join(row))

# Blender: armature modifier + Corrective Smooth (rest source: original coordinates).
bpy.ops.wm.read_factory_settings(use_empty=True)
me = bpy.data.meshes.new("Tube"); me.from_pydata(V.tolist(), [], F.tolist())
ob = bpy.data.objects.new("Tube", me); bpy.context.collection.objects.link(ob)
arm = bpy.data.armatures.new("Arm"); rig = bpy.data.objects.new("Rig", arm)
bpy.context.collection.objects.link(rig); bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='EDIT')
b0 = arm.edit_bones.new("B0"); b0.head = (0, 0, 0); b0.tail = (0, 0, 0.45)
b1 = arm.edit_bones.new("B1"); b1.head = (0, 0, 0.45); b1.tail = (0, 0, 0.9)
b1.parent = b0; b1.use_connect = True
bpy.ops.object.mode_set(mode='OBJECT')
groups = [ob.vertex_groups.new(name=f"B{k}") for k in range(2)]
ob.modifiers.new("Armature", 'ARMATURE').object = rig
cs = ob.modifiers.new("CorrectiveSmooth", 'CORRECTIVE_SMOOTH')
cs.rest_source = 'ORCO'; cs.iterations = 100; cs.factor = 0.5; cs.smooth_type = 'SIMPLE'
pb = rig.pose.bones["B1"]; pb.rotation_mode = 'XYZ'
for kind, deg, W, wname in TESTS:
    M = ours[(kind, wname, 100)]
    for k, g in enumerate(groups):
        for i in range(n):
            g.add([i], float(W[i, k]), 'REPLACE')
    # A bone's local Y axis runs along it: bend is about local X, twist about local Y.
    pb.rotation_euler = (np.radians(deg), 0, 0) if kind == "bend" else (0, np.radians(deg), 0)
    dg = bpy.context.evaluated_depsgraph_get(); dg.update()
    ev = ob.evaluated_get(dg); em = ev.to_mesh()
    X = np.array([v.co for v in em.vertices]); ev.to_mesh_clear()
    gap = np.linalg.norm(X - M, axis=1) * 1000
    print(f"Blender, 100 iters, {kind} {deg} {wname}: ring radius {ring_radius(X):.2f}, crease {crease(X):.1f}°; "
          f"vs ours: median {np.median(gap):.2f} mm, largest {gap.max():.2f} mm")
```
```text
delta mush at rest reproduces the mesh to 2.8e-17 m
joint ring radius (1.00 = rest) / worst crease near the joint
                      twist 150 soft     twist 150 rigid       bend 90 rigid
LBS                    0.26 /  99.6°       1.00 / 179.0°       1.00 / 176.1°
mush, 10 iters         0.28 / 155.0°       0.36 / 178.1°       0.82 / 178.8°
mush, 40 iters         0.74 /  73.0°       0.77 /  87.6°       1.02 / 171.0°
mush, 100 iters        0.98 /  18.1°       0.99 /  18.4°       1.14 / 103.8°
mush, 200 iters        1.00 /  15.2°       1.00 /  15.2°       1.33 /  38.4°
Blender, 100 iters, twist 150 soft: ring radius 0.96, crease 17.9°; vs ours: median 0.15 mm, largest 1.94 mm
Blender, 100 iters, twist 150 rigid: ring radius 0.97, crease 18.2°; vs ours: median 0.18 mm, largest 1.96 mm
Blender, 100 iters, bend 90 rigid: ring radius 1.14, crease 94.9°; vs ours: median 0.31 mm, largest 1.76 mm
```

Three results matter.

**The pass count is the whole method.** With 10 passes Delta Mush does almost nothing: the candy wrapper stays collapsed at 0.28 of the radius and the rigid-weight creases stay at 178°. Ten passes of halfway smoothing spread influence over roughly the square root of the pass count times the edge length, about 6 cm on this mesh, which is smaller than the 10 cm radius of the limb. With 100 passes the twist is repaired, ring radius 0.98 and creases of 18°, whether the weights were soft or rigid. The smoothing has to reach across the limb. A rule that follows: set the pass count from the size of the limb and the density of the mesh, not from a default, and subdivide or decimate the mesh and the right count changes with it. Blender's Smooth Corrective modifier calls the pass count **Repeat**, and its default of 5 is far too low for a dense character; this is the most common reason artists conclude that the modifier "does nothing".

**Too much smoothing inflates bends.** At 200 passes the twist is perfect, but the bent elbow's ring grows to 1.33 times its radius: a bulge. Smoothing a bent tube pulls its centre line inward, and the deltas, recorded from a straight tube, push outward. The useful range is limb-sized smoothing, not maximal smoothing. Where one setting cannot satisfy both a twisting forearm and a bending elbow, use a vertex group to vary the strength, which Blender's modifier supports.

**Delta Mush does not remove folds that LBS created.** The rigid 90° bend still has a 104° crease after 100 passes. Delta Mush smooths what it is given; if the input has already folded through itself, the smoothed surface folds too. Good weights first, Delta Mush second, correctives for what remains.

The Blender runs agree with the from-scratch version to a median of 0.15 to 0.31 mm and at most 2 mm, with the same ring radii and creases to within 0.02 and 9°. The residual differences come from how the local frames are built: Blender uses its own tangent construction. The algorithm is the one in this chapter.

## Costs and the game problem

Delta Mush is local, simple and stable, but it is expensive: each pass touches every vertex and its neighbours, and a dense character needs tens of passes. On film that is acceptable. A game engine usually cannot afford it at runtime, and there are two standard answers:

1. **Bake it.** Store what Delta Mush adds at key poses as corrective shapes driven by the pose, or fit them with a learned model (Chapter 8). Chapter 16 builds exactly this baker as a Blender extension.
2. **Make it direct.** Le and Lewis's **Direct Delta Mush** (SIGGRAPH 2019) replaces the iterative smoothing with a direct, skinning-like computation whose cost is in the range of earlier weight-blending methods, and its variants trade a little quality for less computation and storage. It was designed for exactly the real-time case.

## In production

- Put Delta Mush after the skinning and before any detail deformers such as wrinkle maps.
- Paint its strength: full on joints, off on areas that must stay crisp, such as the edges of armour or fingernails.
- Recheck the pass count after any change in mesh density.
- Test on twist and bend separately; they want different amounts of smoothing.

## Exercises

1. **Exact at rest.** Show from the formula that Delta Mush reproduces the rest mesh exactly whatever the pass count, provided the frame construction is the same function on both meshes.
2. **Reach of smoothing.** Smoothing by moving halfway to the neighbour average n times is similar to diffusing for a time proportional to n. If the smoothing distance grows like √n times the edge length h, roughly how many passes reach 10 cm on a mesh with 2.5 cm edges? Compare with the listing's results.
3. **Frame choice.** The listing builds each tangent toward the vertex's first neighbour. What would go wrong if the tangent were built from a fixed world axis instead, for example the cross product of the normal with world X?
4. **Volume.** Blender's modifier has a Scale setting described as compensating for volume loss. When does Delta Mush lose volume, and why is a single scale only a partial fix?
