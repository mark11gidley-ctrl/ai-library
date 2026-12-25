# Chapter 9. Projective dynamics: flesh and jiggle you can afford


*Expert 3D Animation* (Chapter 6) built position-based dynamics and its stiffness-correct form, XPBD, for tails, antennae and secondary motion. Those methods solve constraints one at a time, locally. This chapter builds the other family that dominates character simulation, **projective dynamics** (PD), published by Bouaziz, Martin, Liu, Kavan and Pauly at SIGGRAPH 2014. PD solves the whole system globally on every iteration, but in a way that is almost as cheap as a local solver, because the large matrix it needs never changes. That makes it a natural fit for flesh: a belly, jowls, a creature's dewlap, all attached to a skeleton that moves.

## Simulation as optimisation

An implicit Euler step can be written as a minimisation. Given positions x and velocities v at the start of the step, the inertial prediction is y = x + h v + h² g (h is the time step). The new positions are

$$
x_{n+1} = \arg\min_x \; \frac{1}{2h^2}\,\| M^{1/2}(x - y) \|^2 + \sum_c E_c(x)
$$


The first term says "keep moving as you were going"; the second says "satisfy the material". Implicit Euler is very stable, which is why production cloth and flesh solvers use it, but minimising this in general needs Newton's method with a new matrix every iteration.

## The projective trick

PD restricts the material to energies of a special form: each constraint c has a set of shapes it is happy with (an edge of its rest length, a triangle that is a rotated copy of its rest shape, a tetrahedron with the right volume), and its energy is the squared distance to the nearest such shape:

$$
E_c(x) = \frac{w_c}{2} \min_{p_c \in \mathcal{C}_c} \| A_c x - p_c \|^2
$$


Then the optimisation alternates, exactly like ARAP in Chapter 6:

1. **Local step.** For every constraint, project its current shape onto its allowed set: for a spring, rescale the edge to its rest length along its current direction. Constraints are independent, so this runs in parallel.
2. **Global step.** With all projections pᶜ fixed, the energy is quadratic in x, and its minimum solves

$$
\Big(\frac{M}{h^2} + \sum_c w_c A_c^{\top} A_c\Big)\, x = \frac{M}{h^2}\, y + \sum_c w_c A_c^{\top} p_c
$$


The matrix on the left depends on masses, the time step, the constraint weights and the mesh topology, not on the current positions. It is factored once, at setup, and every iteration of every frame is a back-substitution. Bouaziz and colleagues describe the method as a bridge between finite element methods and position-based dynamics, and that is how it behaves: physically grounded energies with PBD-like speed and robustness.

## Measuring it against XPBD

The listing hangs a 5 × 5 × 5 jelly block (125 particles, 1,036 springs) below a bone that moves 20 cm sideways in a quarter of a second and stops, a simplified belly or jowl. It runs PD and XPBD with the same spring stiffness and iteration counts and measures how far the block overshoots the bone after it stops, how long until it settles within 1 mm, its largest stretch at the end and how far it sags.

```python
"""c09_pd.py: projective dynamics versus XPBD on a jelly block hanging from a
bone that swings 20 cm sideways and stops (a belly or a jowl, simplified)."""
import time
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla

nx, ny, nz, h = 5, 5, 5, 0.04
grid = np.array([(i, j, k) for k in range(nz) for j in range(ny) for i in range(nx)], float) * h
X0 = grid - [0.08, 0.08, 0.16]                          # block hangs below the bone at z = 0
n = len(X0)
pinned = np.where(np.isclose(X0[:, 2], 0.0))[0]
springs = []
for a in range(n):
    for b in range(a + 1, n):
        d = np.linalg.norm(X0[a] - X0[b])
        if d < h * 1.75:                                # edges, face and body diagonals
            springs.append((a, b, d))
S = np.array([(a, b) for a, b, _ in springs]); rest = np.array([d for *_, d in springs])
mass, dt, g = 0.02, 1 / 60, np.array([0, 0, -9.81])
free = np.setdiff1d(np.arange(n), pinned)


def bone(t):
    """Bone x position: an eased 20 cm move over 0.25 s, then still."""
    u = np.clip(t / 0.25, 0, 1)
    return 0.2 * (3 * u ** 2 - 2 * u ** 3)


def stretch(X):
    return (np.linalg.norm(X[S[:, 0]] - X[S[:, 1]], axis=1) / rest - 1).max() * 100


def run(method, k, iters, steps=180):
    X = X0.copy(); Vv = np.zeros_like(X); trace = []
    if method == "pd":
        # Global matrix (M/dt^2 + k sum A^T A) on free vertices: constant, factor once.
        rows = np.r_[S[:, 0], S[:, 1], S[:, 0], S[:, 1]]
        cols = np.r_[S[:, 0], S[:, 1], S[:, 1], S[:, 0]]
        vals = np.r_[np.full(len(S), k), np.full(len(S), k), np.full(len(S), -k), np.full(len(S), -k)]
        L = sp.csr_matrix((vals, (rows, cols)), shape=(n, n))
        A = (sp.eye(n) * mass / dt ** 2 + L).tocsr()
        Aff = A[free][:, free].tocsc(); Afp = A[free][:, pinned]
        lu = spla.splu(Aff)
    t0 = time.perf_counter()
    for step in range(steps):
        t = (step + 1) * dt
        pin = X0[pinned] + [bone(t), 0, 0]
        Y = X + dt * Vv + dt ** 2 * g                  # inertial prediction
        Y[pinned] = pin
        Xn = Y.copy()
        if method == "pd":
            for _ in range(iters):
                d = Xn[S[:, 0]] - Xn[S[:, 1]]
                p = d / np.linalg.norm(d, axis=1, keepdims=True) * rest[:, None]   # local step
                rhs = mass / dt ** 2 * Y
                np.add.at(rhs, S[:, 0], k * p); np.add.at(rhs, S[:, 1], -k * p)
                Xn[free] = lu.solve(rhs[free] - Afp @ pin)                         # global step
                Xn[pinned] = pin
        else:
            lam = np.zeros(len(S)); alpha = 1 / (k * dt ** 2)
            wv = np.full(n, 1 / mass); wv[pinned] = 0
            for _ in range(iters):
                for c, (a, b) in enumerate(S):
                    d = Xn[a] - Xn[b]; L_ = np.linalg.norm(d)
                    C = L_ - rest[c]
                    dl = (-C - alpha * lam[c]) / (wv[a] + wv[b] + alpha)
                    lam[c] += dl
                    Xn[a] += wv[a] * dl * d / L_; Xn[b] -= wv[b] * dl * d / L_
        Vv = (Xn - X) / dt; X = Xn
        trace.append(X[free].mean(0)[0] - bone(t))
    ms = (time.perf_counter() - t0) / steps * 1000
    trace = np.array(trace)
    after = np.abs(trace[int(0.25 / dt):])
    settle = next((i for i in range(len(after)) if after[i:].max() < 0.001), None)
    sag = X0[free].mean(0)[2] - X[free].mean(0)[2]
    return ms, after.max() * 100, (settle * dt if settle is not None else float("nan")), stretch(X), sag * 1000


print(f"{n} particles, {len(S)} springs, 60 steps per second, 3 s simulated")
print(f"{'method':6s} {'k N/m':>7s} {'iters':>5s} {'ms/step':>8s} {'overshoot cm':>13s} "
      f"{'settles s':>9s} {'stretch %':>9s} {'sag mm':>7s}")
for method in ("pd", "xpbd"):
    for k, iters in ((50.0, 10), (500.0, 10), (500.0, 40)):
        ms, over, settle, st, sag = run(method, k, iters)
        cost = f"{ms:8.2f}" if method == "pd" else "       -"   # XPBD here is a Python loop
        print(f"{method:6s} {k:7.0f} {iters:5d} {cost} {over:13.2f} {settle:9.2f} {st:9.2f} {sag:7.2f}")
```
```text
125 particles, 1036 springs, 60 steps per second, 3 s simulated
method   k N/m iters  ms/step  overshoot cm settles s stretch %  sag mm
pd          50    10     2.53          5.36      2.02     15.04   10.16
pd         500    10     3.71          0.59      0.13      1.63    1.11
pd         500    40     9.68          0.55      0.12      1.62    1.10
xpbd        50    10        -          5.37      1.82     14.96   10.09
xpbd       500    10        -          0.57      0.12      1.49    1.02
xpbd       500    40        -          0.54      0.12      1.63    1.09
```

The two methods produce almost the same motion at every setting: the same overshoot to within 0.1 cm, settling times within 0.2 s and the same sag to within 0.1 mm. That is the expected result, since both are approximating implicit Euler with the same springs. Stiffness is a direct control in both: at 50 N/m the block overshoots by 5.4 cm and wobbles for 2 s; at 500 N/m it overshoots by 6 mm and settles in 0.13 s. Going from 10 to 40 iterations changes almost nothing here, which says that 10 iterations already converge on this problem. The XPBD timing column is left blank on purpose: the XPBD listing loops over constraints one by one in Python, which is slow for reasons unrelated to the method, and its timing would mislead. The PD listing is vectorised and takes 2.5 to 3.7 ms per step for 10 iterations.

So when does PD win? Its advantages are structural rather than visible in this test:

- **The matrix is constant.** Refactor only when the topology or the attachment set changes. If a character's skin attaches and detaches from the skeleton (a cheek pressed by a hand), each change costs a refactorisation, which XPBD does not need.
- **The local step is embarrassingly parallel and the global step is one sparse solve.** That maps well to GPUs and multi-core CPUs; XPBD's Gauss–Seidel sweep needs graph colouring to parallelise.
- **Convergence on stiff, large systems.** Local solvers propagate a correction one constraint per iteration, so long or stiff structures need many iterations (Chapter 10 shows this on cloth). The global step propagates across the whole body at once.
- **Energies beyond springs.** Strain limits on triangles and tetrahedra, volume preservation and bending all fit the projective form, so one solver handles skin, fat and muscle volume.

## Attaching flesh to a skeleton

A PD flesh layer is driven by the skeleton through **attachment constraints**: selected particles (those on the bone side of the flesh) are pulled toward positions computed from skinning, with a weight that sets how firmly they follow. The listing pins its top layer exactly, which is the stiffest form. Softer attachments give the classic "fat over muscle" slide. A common production layout:

1. Skin a low-resolution tetrahedral or particle flesh mesh with LBS to get attachment targets.
2. Simulate it with PD at a fixed step (for example 60 or 120 steps per second).
3. Drive the render mesh from the flesh mesh with a cage-style binding (Chapter 7) or by baking to bones (Chapter 4) for games.

## In production

- Choose stiffness in physical units and keep the time step fixed; changing h changes the matrix and the behaviour.
- Damping comes for free from implicit Euler and grows with the time step; add explicit damping only if the material still rings.
- Expose two controls to animators: overall stiffness (or "jiggle") and a scale on the attachment strength. Keep everything else in the rig.
- Simulate in the character's local space with the root motion removed, then put it back; otherwise a running character's flesh lags metres behind.

## Exercises

1. **The spring projection.** For a spring between particles a and b with rest length r, show that the closest point to the current edge vector d in the set \{|d| = r\} is r d/|d|.
2. **Why a constant matrix?** For which of these changes must the PD matrix be refactored: a new time step, a new spring stiffness on one spring, a different gravity, pinning one more particle, the bone moving?
3. **Stiffness and frequency.** A mass of 0.02 kg on a spring of stiffness k oscillates at f = √(k/m)/(2π). Compute f for k = 50 N/m and k = 500 N/m and compare with the settling times in the listing. (The block is many springs in parallel and series, so expect only the trend to match.)
4. **Local space.** Write the change of variables that simulates the flesh in a frame moving with the root, and say which extra force appears when the root accelerates.
