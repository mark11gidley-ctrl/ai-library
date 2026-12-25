# Chapter 10. Cloth on a moving body: solvers, collisions and long range attachments


Cloth on a character fails in three characteristic ways. It **stretches** like rubber when the character moves fast, because the solver cannot propagate tension along the cloth quickly enough. It **sinks into the body**, because collisions with a moving body are resolved too late or too weakly. And it **jitters**, because collision and constraint corrections fight each other. This chapter builds a cape on a running torso with two kinds of solver and measures the first two failures directly, then measures Blender's cloth on the same setup.

## Two solver families, one constraint set

The cape is a 0.5 m × 0.8 m grid of 187 particles pinned at the shoulders, with stretch constraints along edges and diagonals and weaker bending constraints that skip one particle. The body is a capsule of radius 15 cm that accelerates to a 4 m/s run. Two solvers share this setup:

- A **local solver**: Jacobi-style position-based dynamics. Each iteration computes every constraint's correction independently, averages the corrections arriving at each particle and applies them with over-relaxation. It is easy to parallelise and simple, like most game cloth.
- A **global solver**: the projective dynamics of Chapter 9, with the matrix factored once.

Both resolve collisions by projecting any particle that ends up inside the capsule back to its surface after every iteration.

## Long range attachments

Kim, Chentanez and Müller-Fischer's **long range attachments** (LRA, Symposium on Computer Animation 2012) attack the stretch problem of local solvers with a simple observation. A particle on a pinned cape can never be further from a pin than the distance along the cloth from that pin to the particle at rest. So add, for every particle and every pin, one **unilateral** constraint: if the particle is further than that distance, project it back onto the sphere of that radius around the pin; otherwise do nothing. In the paper's words, the constraints are activated only when the cloth is stretched, and they let tension propagate immediately from the attachment instead of one constraint per iteration, so only 3 to 5 iterations per frame are needed. For general meshes the paper uses the geodesic distance along the surface; for a flat starting cape, the straight-line distance used in the listing is the same thing.

```python
"""c10_cloth.py: a cape on a running torso with a capsule collider. A local
(Jacobi position-based) solver with and without long range attachments (LRA),
and a global (projective dynamics) solver for comparison."""
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla

W_, H_, res = 0.5, 0.8, 0.05
nu, nv = int(W_ / res) + 1, int(H_ / res) + 1
U, Vg = np.meshgrid(np.linspace(-W_ / 2, W_ / 2, nu), np.linspace(0, H_, nv))
X0 = np.c_[U.ravel(), np.full(nu * nv, 0.16), 1.5 - Vg.ravel()]   # hangs behind the back
n = len(X0)
idx = lambda i, j: j * nu + i
pinned = np.array([idx(i, 0) for i in range(nu)])                 # top row on the shoulders
free = np.setdiff1d(np.arange(n), pinned)
cons = []
for j in range(nv):
    for i in range(nu):
        for di, dj, kind in ((1, 0, "s"), (0, 1, "s"), (1, 1, "s"), (-1, 1, "s"), (2, 0, "b"), (0, 2, "b")):
            if 0 <= i + di < nu and j + dj < nv:
                cons.append((idx(i, j), idx(i + di, j + dj), kind))
C = np.array([(a, b) for a, b, _ in cons]); rest = np.linalg.norm(X0[C[:, 0]] - X0[C[:, 1]], axis=1)
k = np.array([2000.0 if kd == "s" else 20.0 for *_, kd in cons])
# LRA: each particle may be no further from each shoulder pin than its rest
# distance along the cloth (here the straight rest distance: the cape starts flat).
lra_d = np.linalg.norm(X0[:, None] - X0[pinned][None], axis=2)
mass, dt, g, R = 0.005, 1 / 60, np.array([0, 0, -9.81]), 0.15


def body(t):
    """Capsule axis from hips to chest: accelerates to a 4 m/s run along -Y."""
    y = -4.0 * (t - 0.4 * (1 - np.exp(-t / 0.4)))
    return np.array([0, y, 0.9]), np.array([0, y, 1.45])


def collide(X, a, b):
    ab = b - a
    t = np.clip(((X - a) @ ab) / (ab @ ab), 0, 1)
    c = a + t[:, None] * ab; d = X - c; dist = np.linalg.norm(d, axis=1)
    inside = dist < R + 0.005
    X[inside] = c[inside] + d[inside] / dist[inside, None] * (R + 0.005)
    return inside.sum()


rows = np.r_[C[:, 0], C[:, 1], C[:, 0], C[:, 1]]; cols = np.r_[C[:, 0], C[:, 1], C[:, 1], C[:, 0]]
A = (sp.eye(n) * mass / dt ** 2 + sp.csr_matrix((np.r_[k, k, -k, -k], (rows, cols)), shape=(n, n))).tocsr()
lu = spla.splu(A[free][:, free].tocsc()); Afp = A[free][:, pinned]


inv_m = np.ones(n); inv_m[pinned] = 0
stiff = np.where(k > 100, 1.0, 0.1)                 # bending constraints only pull gently
count = np.bincount(C.ravel(), minlength=n).astype(float)


def jacobi(Xn, iters, a, b):
    hits = 0
    for _ in range(iters):
        d = Xn[C[:, 0]] - Xn[C[:, 1]]; L = np.linalg.norm(d, axis=1)
        wsum = inv_m[C[:, 0]] + inv_m[C[:, 1]]
        corr = (stiff * (L - rest) / np.maximum(wsum, 1e-9))[:, None] * d / L[:, None]
        dx = np.zeros_like(Xn)
        np.add.at(dx, C[:, 0], -inv_m[C[:, 0], None] * corr)
        np.add.at(dx, C[:, 1], inv_m[C[:, 1], None] * corr)
        Xn += 1.5 * dx / count[:, None]               # averaged, over-relaxed
        hits += collide(Xn, a, b)
    return hits


def run(iters, use_lra, solver="jacobi", seconds=2.0):
    X = X0.copy(); Vv = np.zeros_like(X); worst, hits = 0.0, 0
    for s in range(int(seconds / dt)):
        t = (s + 1) * dt; a, b = body(t)
        pin = X0[pinned] + [0, a[1], 0]
        Y = X + dt * Vv + dt ** 2 * g
        Y[pinned] = pin; Xn = Y.copy()
        if solver == "jacobi":
            hits += jacobi(Xn, iters, a, b)
        for _ in range(iters if solver == "pd" else 0):
            d = Xn[C[:, 0]] - Xn[C[:, 1]]
            p = d / np.linalg.norm(d, axis=1, keepdims=True) * rest[:, None]
            rhs = mass / dt ** 2 * Y
            np.add.at(rhs, C[:, 0], k[:, None] * p); np.add.at(rhs, C[:, 1], -k[:, None] * p)
            Xn[free] = lu.solve(rhs[free] - Afp @ pin); Xn[pinned] = pin
            hits += collide(Xn, a, b)
        if use_lra:
            for j, pi in enumerate(pin):
                d = Xn - pi; dist = np.linalg.norm(d, axis=1)
                over = dist > lra_d[:, j]
                Xn[over] = pi + d[over] / dist[over, None] * lra_d[over, j][:, None]
            collide(Xn, a, b)
        Vv = (Xn - X) / dt; X = Xn
        sl = np.linalg.norm(X[C[:, 0]] - X[C[:, 1]], axis=1) / rest - 1
        worst = max(worst, sl[k > 100].max())
    a, b = body(seconds)
    ab = b - a; tt = np.clip(((X - a) @ ab) / (ab @ ab), 0, 1)
    pen = (np.linalg.norm(X - (a + tt[:, None] * ab), axis=1) < R - 0.002).sum()
    rise = X[:, 2].min() - X0[:, 2].min()
    return worst * 100, pen, (X[:, 1].mean() - a[1]) * 100, rise * 100


print(f"{n} particles, {len(C)} constraints, run speed 4 m/s after 1 s, 2 s simulated")
print(f"{'solver':>6s} {'iters':>5s} {'LRA':>4s} {'worst stretch %':>16s} {'inside body at end':>19s} "
      f"{"cape behind body cm":>20s} {"hem lifted cm":>14s}")
for solver, iters, use in (("jacobi", 5, False), ("jacobi", 5, True), ("jacobi", 20, False),
                          ("jacobi", 20, True), ("jacobi", 80, False), ("pd", 5, False)):
        st, pen, trail, drop = run(iters, use, solver)
        print(f"{solver:>6s} {iters:5d} {'on' if use else 'off':>4s} {st:16.1f} {pen:19d} {trail:20.1f} {drop:14.1f}")
```
```text
187 particles, 984 constraints, run speed 4 m/s after 1 s, 2 s simulated
solver iters  LRA  worst stretch %  inside body at end  cape behind body cm  hem lifted cm
jacobi     5  off            168.8                   0                 35.4          -19.4
jacobi     5   on             76.8                   0                 23.4            1.1
jacobi    20  off             47.4                   0                 27.3           -8.6
jacobi    20   on             39.1                   0                 21.5            0.8
jacobi    80  off             11.5                   0                 22.7           -2.5
    pd     5  off              9.5                   0                 14.0            0.1
```

The numbers show each method's character.

**Local solver, few iterations.** With 5 iterations and no LRA, the cape stretches by 169% at its worst moment, trails 35 cm behind the body and its hem sags 19 cm below where it started: rubber. Turning LRA on cuts the worst stretch to 77%, pulls the hem back to its rest height (+1 cm) and the cape back to 23 cm behind. The worst stretch is still high because LRA limits the distance to the pins, not every local edge; local stretch near the shoulders remains. With 20 iterations the same pattern holds at lower values. With 80 iterations and no LRA the local solver finally gets close to inextensible (11.5% worst stretch), at 16 times the cost of 5 iterations.

**Global solver.** Projective dynamics with only 5 iterations stretches by 9.5% and keeps the hem at its rest height, without LRA. A global solve propagates tension through the whole cape in one step; the long-range problem that LRA solves mostly does not exist for it. The price is the factorisation and its inflexibility: tearing, attaching and detaching cloth all change the matrix.

No run left particles inside the body at the end. The capsule projection after every iteration is enough for a smooth convex body; the problems in production come from thin parts (fingers), fast parts (a sword arm passing through a cloak) and the cloth's own layers, which need continuous collision detection and self-collision that these listings do not attempt.

## Blender's cloth on the same setup

Blender's cloth is a mass-spring solver with implicit time integration, the approach that Baraff and Witkin's *Large Steps in Cloth Simulation* (SIGGRAPH 98) made standard for cloth. The listing builds a cape of the same size and resolution, pins its top row with a vertex group, parents it to an empty that runs with the torso and steps the simulation headless frame by frame.

```python
"""c10_blender_cloth.py: the same cape in Blender's cloth solver, stepped
headless frame by frame, measured the same way."""
import numpy as np
import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene; scene.frame_start, scene.frame_end = 1, 120
bpy.ops.mesh.primitive_grid_add(x_subdivisions=11, y_subdivisions=17, size=1)
cape = bpy.context.active_object
cape.scale = (0.5, 0.8, 1); cape.rotation_euler = (np.pi / 2, 0, 0); cape.location = (0, 0.16, 1.1)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
co = np.array([v.co for v in cape.data.vertices])
top = np.where(np.isclose(co[:, 2], co[:, 2].max()))[0]
pin = cape.vertex_groups.new(name="pin"); pin.add(top.tolist(), 1.0, 'REPLACE')
bpy.ops.mesh.primitive_cylinder_add(radius=0.15, depth=0.55, location=(0, 0, 1.175))
torso = bpy.context.active_object
torso.modifiers.new("Collision", 'COLLISION')
hook = bpy.data.objects.new("Shoulders", None); scene.collection.objects.link(hook)
for f in range(1, 121, 2):                                # same run as the NumPy version
    t = (f - 1) / 60; y = -4.0 * (t - 0.4 * (1 - np.exp(-t / 0.4)))
    for o in (torso, hook):
        o.location.y = y; o.keyframe_insert("location", index=1, frame=f)
cape.parent = hook
cl = cape.modifiers.new("Cloth", 'CLOTH')
cl.settings.vertex_group_mass = "pin"; cl.settings.quality = 5
cl.point_cache.frame_end = 120
edges = np.array([e.vertices[:] for e in cape.data.edges])
rest = np.linalg.norm(co[edges[:, 0]] - co[edges[:, 1]], axis=1)
worst = 0.0
for f in range(1, 121):
    scene.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get(); ev = cape.evaluated_get(dg)
    X = np.array([ev.matrix_world @ v.co for v in ev.to_mesh().vertices]); ev.to_mesh_clear()
    worst = max(worst, (np.linalg.norm(X[edges[:, 0]] - X[edges[:, 1]], axis=1) / rest - 1).max())
cy = torso.matrix_world.translation.y
r = np.hypot(X[:, 0], X[:, 1] - cy)
inside = ((r < 0.148) & (X[:, 2] > 0.9) & (X[:, 2] < 1.45)).sum()
print(f"Blender cloth, quality 5: worst stretch {100 * worst:.1f}%, inside body at end {inside}, "
      f"cape behind body {100 * (X[:, 1].mean() - cy):.1f} cm, hem lifted {100 * (X[:, 2].min() - co[:, 2].min()):.1f} cm")
```
```text
Blender cloth, quality 5: worst stretch 5.0%, inside body at end 0, cape behind body 21.3 cm, hem lifted 1.8 cm
```

With quality 5 (Blender's default number of steps per frame) the worst stretch is 5%, nothing is inside the body, and the cape trails 21 cm behind the body with the hem lifted by 2 cm: close to the from-scratch global solver's behaviour and to the local solver's with 80 iterations, at interactive cost. Stepping `frame_set` through the frames in order is how the point cache fills headless, which is also how you would bake a shot on a farm without the interface.

## Choosing and tuning in production

- **Games** mostly use local solvers for their flexibility and run them on the GPU. Use LRA or an equivalent tether constraint for every attached garment, and spend iterations on collisions rather than on stretch.
- **Film** mostly uses implicit global solvers with continuous collision handling, and pays for many substeps on fast shots.
- **Pin carefully.** Pins are the single strongest constraint; pinning a whole collar row against a body that deforms can fight the skinning and cause jitter. A few pins plus collision usually behaves better.
- **Collide against a proxy.** Simulate against capsules or a low-resolution collision body, not the render mesh.
- **Start from a settled state.** Pre-roll the simulation in the first pose for a second before the shot begins, or the cape falls at the start of every shot.

## Exercises

1. **Why LRA works.** Explain why the distance between a particle and a pin can never exceed the geodesic rest distance in an inextensible cloth, and why the straight-line rest distance would be wrong for a pre-sculpted sleeve that starts bent.
2. **Iterations for propagation.** A local solver corrects each constraint once per iteration, so a correction travels roughly one particle per iteration. The cape is 17 particles long. Relate this to the stretch numbers for 5, 20 and 80 iterations.
3. **When the global matrix changes.** Name three events in a character's cloth that would force the projective-dynamics solver to refactor its matrix.
4. **Pre-roll.** Write the steps to pre-roll a cloth simulation for 30 frames in the first pose of a shot in Blender headless, without the pre-roll frames appearing in the final cache.
