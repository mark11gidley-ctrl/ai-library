# Chapter 3. Automatic skin weights: heat, harmonic and bounded biharmonic weights


Weight painting is the slowest part of rigging and the part most often redone. Every package offers an automatic first pass: Blender's **With Automatic Weights**, Maya's geodesic voxel binding, and the automatic rigging of services that rig an uploaded character in seconds. This chapter builds the two classic methods from the equations up. **Bone heat** treats each bone as a heat source on the surface and lets the heat diffuse. **Bounded biharmonic weights** choose the smoothest weights that stay between 0 and 1. Both rest on one operator, the **cotangent Laplacian**, so the chapter starts there.

## The operator underneath: the cotangent Laplacian

For a function w defined at the vertices of a triangle mesh, the discrete Laplacian at vertex i is a weighted sum of differences to its neighbours:

$$
(Lw)_i = \sum_{j \in N(i)} \tfrac{1}{2}\,(\cot\alpha_{ij} + \cot\beta_{ij})\,(w_j - w_i)
$$


where α and β are the two angles opposite the edge ij. These **cotangent weights** make the operator respect the geometry: a long thin triangle does not count the same as a fat one, and refining the mesh does not change the answer much. Divide by the vertex area A (a third of the area of the triangles around it) and you get the Laplace–Beltrami operator Δ = A⁻¹L, the surface version of the second derivative. `cotan_laplacian` in `mcommon.py` (Appendix C) builds L as a sparse matrix and returns the areas; this chapter and Chapters 5, 6 and 7 all use it.

Two properties matter for weights. A function with Δw = 0 is **harmonic**: each value is a weighted average of its neighbours, so it has no bumps and no maxima inside the region. And minimising the energy ∫|Δw|² gives a **biharmonic** function, which is smoother still: its slope as well as its value varies gently.

## Bone heat

Baran and Popović's 2007 paper on automatic rigging introduced the method most packages still use. Treat the character's surface as a thin conductor; put each bone at a fixed temperature; let heat flow until it settles. The weight of bone i is the temperature it produces. At equilibrium:

$$
-\Delta w^{i} + H w^{i} = H p^{i}
$$


H is diagonal with H_jj = c / d(j)², where d(j) is the distance from vertex j to its nearest bone, and p^i_j is 1 if bone i is the nearest bone to vertex j and 0 otherwise. The H term pulls each vertex toward its nearest bone, strongly when the bone is close; the Laplacian term spreads that influence smoothly over the surface. The paper uses c = 1 and only counts a bone as nearest if the straight segment to it stays inside the body, which stops an arm bone from claiming the hip it happens to be close to. Each bone needs one sparse solve with the same matrix, so the factorisation is done once.

The listing builds bone heat on a 0.9 m tube with three bones, then builds the same mesh and bones in Blender and parents them with automatic weights, which uses bone heat too.

```python
"""c03_heat.py: bone heat weights from scratch, compared with Blender's
"With Automatic Weights" on the same mesh and bones."""
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla
import bpy
from mcommon import tube, cotan_laplacian

V, F = tube(radius=0.1, length=0.9, rings=31, segs=16)
NB, BL = 3, 0.3


def seg_dist(P, a, b):
    ab = b - a
    t = np.clip(((P - a) @ ab) / (ab @ ab), 0, 1)
    return np.linalg.norm(P - (a + t[:, None] * ab), axis=1)


# Distance from every vertex to every bone segment.
D = np.stack([seg_dist(V, np.array([0, 0, k * BL]), np.array([0, 0, (k + 1) * BL]))
              for k in range(NB)], axis=1)
nearest = D.argmin(1)
L, area = cotan_laplacian(V, F)
H = 1.0 / np.maximum(D.min(1), 1e-4) ** 2          # heat from the nearest bone only
A = (-L + sp.diags(area * H)).tocsc()
solve = spla.factorized(A)
W = np.stack([solve(area * H * (nearest == k)) for k in range(NB)], axis=1)
W /= W.sum(1, keepdims=True)
print(f"ours: rows sum to 1 (max deviation {abs(W.sum(1) - 1).max():.1e}), "
      f"min {W.min():.3f}, max {W.max():.3f}")

# The same mesh and bones in Blender, parented with automatic weights.
bpy.ops.wm.read_factory_settings(use_empty=True)
me = bpy.data.meshes.new("Tube"); me.from_pydata(V.tolist(), [], F.tolist())
mesh = bpy.data.objects.new("Tube", me); bpy.context.collection.objects.link(mesh)
arm = bpy.data.armatures.new("Arm"); rig = bpy.data.objects.new("Rig", arm)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='EDIT')
prev = None
for k in range(NB):
    b = arm.edit_bones.new(f"B{k}"); b.head = (0, 0, k * BL); b.tail = (0, 0, (k + 1) * BL)
    if prev: b.parent = prev; b.use_connect = True
    prev = b
bpy.ops.object.mode_set(mode='OBJECT')
mesh.select_set(True); rig.select_set(True)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.parent_set(type='ARMATURE_AUTO')
Wb = np.zeros_like(W)
for v in me.vertices:
    for g in v.groups:
        Wb[v.index, int(mesh.vertex_groups[g.group].name[1:])] = g.weight
Wb /= np.maximum(Wb.sum(1, keepdims=True), 1e-9)
diff = np.abs(W - Wb)
print(f"blender vs ours: mean |dw| {diff.mean():.3f}, max |dw| {diff.max():.3f}, "
      f"correlation {np.corrcoef(W.ravel(), Wb.ravel())[0, 1]:.3f}")
ring = lambda z: np.where(np.isclose(V[:, 2], z))[0][0]
print("weight of B1 along the tube (z m: ours / blender)")
for z in (0.15, 0.27, 0.30, 0.33, 0.45, 0.57, 0.60, 0.63, 0.75):
    i = ring(z)
    print(f"  {z:.2f}: {W[i, 1]:.2f} / {Wb[i, 1]:.2f}")
```
```text
ours: rows sum to 1 (max deviation 2.2e-16), min 0.000, max 1.000
blender vs ours: mean |dw| 0.072, max |dw| 0.220, correlation 0.985
weight of B1 along the tube (z m: ours / blender)
  0.15: 0.09 / 0.00
  0.27: 0.30 / 0.28
  0.30: 0.40 / 0.50
  0.33: 0.55 / 0.72
  0.45: 0.78 / 1.00
  0.57: 0.65 / 0.72
  0.60: 0.55 / 0.50
  0.63: 0.40 / 0.28
  0.75: 0.12 / 0.00
```

The two agree closely in shape, with a correlation of 0.985, and the method's properties show in both: weights are non-negative, sum to one, and fall smoothly across each joint. They differ in spread. The from-scratch weights reach 0.09 a quarter of a bone away from the bone that owns them and never reach 1 in the middle of the middle bone (0.78); Blender's reach 1.00 there and fall to exactly 0 by the next bone's midpoint. Blender's version is more local. The listing follows the paper's equation with c = 1 and no clean-up; Blender's code differs in details the listing does not reproduce, and it appears to remove very small weights, which is what you want for a game rig with an influence limit. The lesson is not that either is right. It is that c, the distance measure and any clean-up of small weights are design choices, and they decide how soft the automatic joints look before you touch a brush.

## Harmonic and biharmonic weights, and why bounds matter

Heat diffusion is one way to get smooth weights. A more general idea: give each **handle** (a bone, a point, a cage vertex) a weight of 1 at itself and 0 at the other handles, and fill in everything else as smoothly as possible. "As smoothly as possible" can mean harmonic (minimise ∫|∇w|²) or biharmonic (minimise ∫|Δw|²). With the discrete operators:

$$
\min_w \; w^{\top} L\, w \quad\text{(harmonic)} \qquad\qquad \min_w \; w^{\top} L A^{-1} L\, w \quad\text{(biharmonic)}
$$


subject to the handle values. Both are linear systems. Biharmonic weights are smoother than harmonic ones, and smoother weights deform better. But they have a flaw: nothing stops them from overshooting, so a weight can go above 1 next to its handle and below 0 further away, and a negative weight means a vertex moves the opposite way to the bone that is supposed to pull it. Jacobson, Baran, Popović and Sorkine's **bounded biharmonic weights** (SIGGRAPH 2011) add the obvious constraint, 0 ≤ w ≤ 1, which turns the problem into a quadratic program, and showed that the result is smooth, local and shape-aware for points, bones and cages alike.

The listing compares all three on a flat 3 m × 0.4 m bar with three point handles, a side view of a limb.

```python
"""c03_bbw.py: harmonic, biharmonic and bounded biharmonic weights on a 2D bar
with three point handles (a flat stand-in for a limb seen from the side)."""
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla
from scipy.optimize import minimize

nx, ny, Lx, Ly = 61, 9, 3.0, 0.4
xs, ys = np.meshgrid(np.linspace(0, Lx, nx), np.linspace(0, Ly, ny))
V = np.c_[xs.ravel(), ys.ravel(), np.zeros(nx * ny)]
F = []
for j in range(ny - 1):
    for i in range(nx - 1):
        a = j * nx + i
        F += [(a, a + 1, a + nx + 1), (a, a + nx + 1, a + nx)]
F = np.array(F)

import mcommon
L, area = mcommon.cotan_laplacian(V, F)
L = -L                                  # positive semi-definite from here on
Minv = sp.diags(1 / area)
Q = (L @ Minv @ L).tocsr()              # discrete bilaplacian

mid = ny // 2
handles = [mid * nx + 5, mid * nx + 30, mid * nx + 55]   # x = 0.25, 1.5, 2.75
free = np.setdiff1d(np.arange(len(V)), handles)


def solve_unbounded(K, k):
    """Minimise w'Kw with w = 1 at handle k and 0 at the other handles."""
    b = np.zeros(len(V)); b[handles[k]] = 1
    Kff = K[free][:, free].tocsc(); Kfh = K[free][:, handles]
    w = b.copy(); w[free] = spla.spsolve(Kff, -Kfh @ b[handles])
    return w


def solve_bounded(k, w0):
    """The same energy with 0 <= w <= 1 enforced (L-BFGS-B box bounds)."""
    b = np.zeros(len(V)); b[handles[k]] = 1
    Qff = Q[free][:, free].tocsr(); c = Q[free][:, handles] @ b[handles]
    f = lambda x: (x @ (Qff @ x) + 2 * c @ x, 2 * (Qff @ x + c))
    r = minimize(f, np.clip(w0[free], 0, 1), jac=True, method="L-BFGS-B",
                 bounds=[(0, 1)] * len(free), options={"maxiter": 5000, "gtol": 1e-10})
    w = b.copy(); w[free] = r.x
    return w


row = mid * nx + np.arange(nx)
for name in ("harmonic", "biharmonic", "bounded biharmonic"):
    W = []
    for k in range(3):
        if name == "harmonic":
            W.append(solve_unbounded(L.tocsr(), k))
        else:
            w = solve_unbounded(Q, k)
            W.append(solve_bounded(k, w) if name.startswith("bounded") else w)
    W = np.stack(W, 1)
    W = W / W.sum(1, keepdims=True) if name.startswith("bounded") else W
    far = W[row[-1], 0]                  # handle 0's weight at the far end
    print(f"{name:19s} min {W.min():+.3f}  max {W.max():.3f}  "
          f"sum-to-one error {abs(W.sum(1) - 1).max():.1e}  handle-0 weight at far end {far:+.3f}")
    print("   handle-1 weight at x = 0.0 .. 3.0:",
          " ".join(f"{W[row[i], 1]:+.2f}" for i in range(0, nx, 6)))
```
```text
harmonic            min +0.000  max 1.000  sum-to-one error 6.9e-15  handle-0 weight at far end +0.006
   handle-1 weight at x = 0.0 .. 3.0: +0.07 +0.08 +0.29 +0.48 +0.67 +1.00 +0.67 +0.48 +0.29 +0.08 +0.07
biharmonic          min -0.108  max 1.052  sum-to-one error 1.1e-12  handle-0 weight at far end +0.014
   handle-1 weight at x = 0.0 .. 3.0: -0.07 +0.03 +0.29 +0.61 +0.88 +1.00 +0.88 +0.61 +0.29 +0.03 -0.07
bounded biharmonic  min +0.000  max 1.000  sum-to-one error 3.3e-16  handle-0 weight at far end +0.000
   handle-1 weight at x = 0.0 .. 3.0: +0.00 +0.01 +0.22 +0.53 +0.83 +1.00 +0.83 +0.53 +0.22 +0.01 +0.00
```

Harmonic weights stay between 0 and 1, but they have a cusp at each point handle: the middle handle's weight drops from 1.00 to 0.67 within one sample of the handle. On a character that shows as a crease where the bone is. Biharmonic weights are smooth at the handle (0.88 one sample away) but go negative, to −0.108, and above 1, to 1.052. The handle-1 profile shows −0.07 at both ends of the bar: moving the middle bone would push the ends of the limb the wrong way. Bounded biharmonic weights keep the biharmonic smoothness near the handle (0.83) and are exactly zero at the far ends, which is locality for free. The bound is not a cosmetic clamp after the fact; clamping biharmonic weights and renormalising would leave kinks where the clamp bites, while the bounded solve finds the smoothest weights that satisfy the bound everywhere.

The listing solves the bounded problem with SciPy's L-BFGS-B, which accepts box bounds directly, one handle at a time, and normalises afterwards. That is enough for a 549-vertex example. Production implementations solve all handles together with a proper quadratic-programming solver and enforce the sum-to-one condition as a constraint; on a 50,000-vertex character that takes minutes, once per bind, which is acceptable because it replaces hours of painting.

## What automatic weights cannot know

All of these methods see only geometry. They do not know that the shoulder needs more influence from the chest than the geometry suggests, that a belt should move with the hips, or that the rigger wants a sharper elbow than the smoothest solution. Use them as a start:

1. Bind automatically.
2. Pose the character through a range-of-motion animation (*Advanced*, Chapter 5).
3. Fix weights only where a pose looks wrong, in that pose.
4. Add correctives (Chapter 8 and *Advanced*, Chapter 5) for what weights alone cannot do.

## In production

- Clean mesh topology matters more than the algorithm: non-manifold edges, disconnected pieces and intersecting parts break heat diffusion. Blender reports a "Bone Heat Weighting: failed to find solution" warning for exactly these meshes.
- Separate meshes (eyes, teeth, buttons) should not be heat-weighted on their own; bind them rigidly to one bone or transfer weights from the body.
- For game rigs, limit influences per vertex (usually 4 or 8) and renormalise after the automatic pass.

## Exercises

1. **Rows sum to one.** Show that if every bone's heat equation uses the same matrix (−Δ + H) and the right-hand sides Hp^i sum to H·1 over all bones, then the weights sum to 1 at every vertex, so the explicit normalisation in the listing is only a safeguard.
2. **The constant c.** The Pinocchio paper uses c = 1 and notes that c ≈ 0.22 gives transitions similar to a volumetric solution. Predict the effect on the weight of B1 at z = 0.15 m if c is lowered from 1 to 0.22, and explain why.
3. **Negative weights.** A vertex has biharmonic weights (−0.1, 1.1) on two bones with skinning matrices S₀ = identity and S₁ = a translation of 10 cm along x. Where does the vertex move, compared with a vertex with weights (0, 1)?
4. **Cost.** A 50,000-vertex character has 70 bones. Bone heat factors one sparse matrix and does one solve per bone. Bounded biharmonic weights solve a constrained problem per bone. Which part of each method grows with the number of bones, and why is bone heat usually faster?
