# Chapter 6. As-rigid-as-possible deformation


Skinning moves vertices with bones. Sometimes there is no bone to move: a sculptor wants to drag the tip of a tail and have the whole tail follow naturally, a layout artist wants to bend a prop to fit a set, a rigger wants to pose a character quickly before it has a skeleton, or a pipeline needs to transfer a sculpted correction from one pose to another. What everyone wants in those cases is for the surface to behave like a material: parts that are not asked to change should keep their shape, and only bend and twist, never stretch or shrink unless they must.

**As-rigid-as-possible** (ARAP) deformation, published by Sorkine and Alexa in 2007, turns that wish into an energy and gives a fast way to minimise it. It is the basis of shape-manipulation tools in modelling and posing software, of 2D puppet tools, and of many solvers in later chapters, which use its "local step, global step" structure.

## Why plain Laplacian editing is not enough

A simpler idea came first. Every vertex has a **Laplacian coordinate**, δᵢ = Σⱼ wᵢⱼ(pᵢ − pⱼ), the vector from a weighted average of its neighbours to the vertex itself. It encodes local shape: how the surface bulges at that point. **Laplacian editing** pins a few handle vertices and solves for the positions that keep every δ as close as possible to its rest value. It is one linear solve, and it does carry detail along. Its flaw is that the δ vectors keep their rest *orientation*. Bend a tube by 90° and every Laplacian coordinate still points the way it did in the straight tube, so the surface can only satisfy them by distorting: it shrinks, shears and flattens.

## The ARAP energy

ARAP allows every vertex its own rotation Rᵢ and asks each one-ring of edges to be a rotated copy of its rest shape:

$$
E(p', R) = \sum_i \sum_{j \in N(i)} w_{ij}\,\big\| (p'_i - p'_j) - R_i\,(p_i - p_j) \big\|^2
$$


with cotangent weights wᵢⱼ. If the rotations were known, the best positions would come from one linear solve. If the positions were known, the best rotation for each vertex would come from a 3 × 3 SVD. So the method alternates:

1. **Local step.** For each vertex, form Sᵢ = Σⱼ wᵢⱼ (pᵢ − pⱼ)(p′ᵢ − p′ⱼ)ᵀ, take its SVD Sᵢ = UΣVᵀ and set Rᵢ = VUᵀ, flipping the sign of the column for the smallest singular value if the determinant is negative (a reflection is not a rotation).
2. **Global step.** Solve L p′ = b with bᵢ = Σⱼ (wᵢⱼ / 2)(Rᵢ + Rⱼ)(pᵢ − pⱼ), keeping the handle vertices fixed.

Each step can only lower the energy, so the energy decreases monotonically. The matrix L in the global step depends only on the rest mesh and the set of handles, never on the current pose, so it is factored once and every iteration costs one back-substitution per coordinate. That property is the reason ARAP is fast, and Chapter 9 uses the same idea for simulation.

## Measuring it

The listing pins the bottom ring of a 1 m tube and moves the top ring a quarter-circle's length to the side while turning it 90°, so that a perfectly bent tube of the same length could reach it. It starts from Laplacian editing and runs ARAP iterations from there.

```python
"""c06_arap.py: as-rigid-as-possible deformation of a tube, compared with
plain Laplacian editing. Bottom ring pinned; top ring moved and turned 90 deg."""
import time
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla
from mcommon import tube, cotan_laplacian, rot_x, volume, edges

P, F = tube(radius=0.1, length=1.0, rings=41, segs=16)
n = len(P)
Lneg, _ = cotan_laplacian(P, F)
L = (-Lneg).tocsr()                                    # positive: L_ii = sum_j w_ij
Wm = (-L).tolil(); Wm.setdiag(0); Wm = Wm.tocsr()     # w_ij on the off-diagonal
E = edges(F)
bottom = np.where(P[:, 2] < 1e-9)[0]
top = np.where(P[:, 2] > 1.0 - 1e-9)[0]
fixed = np.r_[bottom, top]
free = np.setdiff1d(np.arange(n), fixed)

# Handle target: the top end swings to the side and turns to face sideways.
R_h = rot_x(np.radians(-90))
target_top = (P[top] - [0, 0, 1.0]) @ R_h.T + [0, 2 / np.pi, 2 / np.pi]   # a quarter circle as long as the tube
X_fixed = np.r_[P[bottom], target_top]

Lff = L[free][:, free].tocsc(); Lfc = L[free][:, fixed]
solve = spla.splu(Lff).solve                          # factor once, reuse every iteration


def global_step(rhs):
    X = np.zeros_like(P); X[fixed] = X_fixed
    X[free] = np.stack([solve(rhs[free, k] - Lfc @ X_fixed[:, k]) for k in range(3)], 1)
    return X


def stats(X):
    le0 = np.linalg.norm(P[E[:, 0]] - P[E[:, 1]], axis=1)
    le = np.linalg.norm(X[E[:, 0]] - X[E[:, 1]], axis=1)
    return np.sqrt(np.mean((le / le0 - 1) ** 2)) * 100, 100 * volume(X, F) / volume(P, F)


rows, cols = Wm.nonzero()
w = np.asarray(Wm[rows, cols]).ravel()
d0 = P[rows] - P[cols]

# Laplacian editing: keep each vertex's rest Laplacian vector, unrotated.
X = global_step(L @ P)
s, v = stats(X)
print(f"Laplacian editing : edge-length change RMS {s:5.1f}%, volume {v:5.1f}%")

t0 = time.perf_counter()
for it in range(1, 101):
    d1 = X[rows] - X[cols]
    # Local step: best rotation per vertex from its one-ring (SVD of a 3x3).
    S = np.zeros((n, 3, 3))
    np.add.at(S, rows, w[:, None, None] * d0[:, :, None] * d1[:, None, :])
    U, _, Vt = np.linalg.svd(S)
    R = np.einsum('nji,nkj->nik', Vt, U)
    flip = np.linalg.det(R) < 0
    U[flip, :, 2] *= -1
    R = np.einsum('nji,nkj->nik', Vt, U)
    # Global step: one sparse solve with the matrix factored above.
    rhs = np.zeros_like(P)
    np.add.at(rhs, rows, 0.5 * w[:, None] * np.einsum('eij,ej->ei', R[rows] + R[cols], d0))
    X = global_step(rhs)
    if it in (1, 2, 5, 10, 30, 100):
        energy = np.sum(w * np.sum((X[rows] - X[cols] - np.einsum('eij,ej->ei', R[rows], d0)) ** 2, 1)) / 2
        s, v = stats(X)
        print(f"ARAP iteration {it:2d}: energy {energy:.5f}, edge-length change RMS {s:5.1f}%, volume {v:5.1f}%")
print(f"100 iterations in {1000 * (time.perf_counter() - t0):.0f} ms for {n} vertices")
```
```text
Laplacian editing : edge-length change RMS  18.6%, volume  63.7%
ARAP iteration  1: energy 0.06370, edge-length change RMS  11.8%, volume  81.2%
ARAP iteration  2: energy 0.03087, edge-length change RMS   9.7%, volume  86.9%
ARAP iteration  5: energy 0.01486, edge-length change RMS   7.8%, volume  91.2%
ARAP iteration 10: energy 0.00971, edge-length change RMS   6.7%, volume  93.9%
ARAP iteration 30: energy 0.00760, edge-length change RMS   6.3%, volume  97.1%
ARAP iteration 100: energy 0.00754, edge-length change RMS   6.3%, volume  97.6%
100 iterations in 373 ms for 658 vertices
```

Laplacian editing loses 36% of the tube's volume and changes edge lengths by 19% RMS: the tube has collapsed into a flattened bend. The first ARAP iteration recovers much of that, and after 30 iterations the volume is back to 97% with 6.3% RMS edge change, after which the energy barely moves. The remaining 6% is not a failure. Bending a tube of radius 0.1 m into an arc of radius 2/π ≈ 0.64 m must stretch the outside and compress the inside by about ±16%, because the outer and inner surfaces travel different distances; ARAP finds the best compromise the surface allows. 100 iterations on 658 vertices take 0.37 s in this NumPy code, and the cost per iteration is two passes over the edges plus three sparse back-substitutions.

Two practical notes. First, ARAP converges quickly at first and slowly after that; interactive tools run a few iterations per mouse move and continue from the previous frame's result, which gives a responsive feel. Second, the quality of the starting guess matters: starting from the previous frame, or from LBS when a skeleton exists, is better than starting from Laplacian editing.

## Uses in animation

- **Posing without a rig.** Drag points on a character to rough out a pose or a layout, and ARAP keeps the limbs from collapsing. Combined with a skeleton, ARAP can take LBS as its start and repair it.
- **Sculpt transfer.** A modeller sculpts a correction in one pose. To reuse it in a neighbouring pose, deform the sculpt with ARAP from the rest shape toward the new pose, so the correction bends with the surface instead of sliding.
- **Shape-aware handles.** Combined with the bounded biharmonic weights of Chapter 3, ARAP can drive smooth, local deformations from a handful of points, which is how many 2D puppet tools work.
- **Simulation.** The ARAP energy, applied to tetrahedra instead of one-rings, is an elastic material energy. Chapter 9 shows how projective dynamics uses it.

## In production

- Pin enough vertices: a handle that is a single vertex lets the region around it spin freely, because rotating a single point costs nothing.
- Use the area-aware cotangent weights. Uniform weights make the result depend on the mesh's triangulation.
- If the cotangent weights go negative (very obtuse triangles), clamp them to zero or remesh, or the global matrix can lose definiteness.
- Factor once, iterate many times. Refactor only when the set of pinned vertices changes.

## Exercises

1. **The rotation step.** Show that for fixed positions, minimising one vertex's term of the energy over rotations Rᵢ is the same as maximising trace(Rᵢ Sᵢᵀ), and that Rᵢ = VUᵀ achieves it, with Sᵢ = UΣVᵀ.
2. **Why monotone?** Explain in two sentences why neither the local step nor the global step can increase the energy.
3. **Stretch you cannot avoid.** A tube of radius r is bent into an arc of centre-line radius ρ. Show that the outer surface is stretched by r/ρ and the inner surface compressed by the same amount. Evaluate for the listing's r = 0.1 m and ρ = 2/π m.
4. **Interactive budget.** An interactive posing tool must respond within 16 ms. If one iteration on a 20,000-vertex mesh takes 4 ms after factorisation, how would you schedule iterations across frames while the user drags a handle?
