# Chapter 11. Hair and fur: strands, follow-the-leader and guide hairs


A head of hair has around a hundred thousand strands, and a furry creature millions. No production simulates them all. It simulates a few hundred to a few thousand **guide hairs** and generates the rest, the **children**, from the guides at render time. The simulation problem is therefore a strand problem: chains of short segments that must not stretch (real hair is almost inextensible), must bend and swing, and must stay stable when the head they grow from snaps around in a single frame.

This chapter compares three ways to keep strands inextensible on a head that turns 70° in a fifth of a second, then builds guide-hair interpolation.

## Why inextensibility is hard for iterative solvers

A strand of 20 points pinned at its root is a chain of 19 distance constraints. A position-based solver (*Expert*, Chapter 6) corrects each constraint in turn. A correction at the root reaches the tip only after it has passed through every constraint between them, and every iteration lets gravity and inertia stretch the chain a little again. With few iterations, long strands stretch; with many, they cost too much. Stiffer elastic models such as **discrete elastic rods** (Bergou, Wardetzky, Robinson, Audoly and Grinspun, SIGGRAPH 2008), which add proper bending and twisting, are what film hair systems are built on; they are also more expensive than games and interactive tools can afford for every strand.

## Follow-the-leader

Müller, Kim and Chentanez (*Fast Simulation of Inextensible Hair and Fur*, VRIPHYS 2012) observed that a strand has an easy exact solution to inextensibility: walk from the root to the tip and place each point at exactly the segment length from the previous one, along the direction it wants to go. This **follow-the-leader** (FTL) pass is one sweep, costs almost nothing and leaves every segment exactly its rest length.

Plain FTL has a flaw: it moves each point but never pushes back on the point before it, as if the root had infinite mass and each following point less. The strand does not conserve momentum, and it gains energy and whips. The paper's **dynamic FTL** (DFTL) fixes this with a velocity correction. If dᵢ is the displacement FTL applied to point i, the velocity update is

$$
v_i \leftarrow \frac{p_i - x_i}{\Delta t} + s_{\text{damping}}\,\frac{-d_{i+1}}{\Delta t}
$$


so each point feels the correction its follower needed, as a reaction. The paper notes that s_damping between 0 and 1 trades exact compensation (1) against extra numerical damping, and that values somewhat below 1 look right with less damping. The listing uses 0.9.

## Measuring three strand solvers

Sixty-four strands of 20 points (segment 12 mm, so 23 cm long) grow from a 10 cm head that is still, then turns 70° about the vertical in 0.2 s and holds. Each method runs for 1.5 s; the listing reports the worst stretch of any segment at any time, the peak kinetic energy per point and the average kinetic energy after the head has stopped for half a second, which shows whether the hair settles.

```python
"""c11_strands.py: hair strands on a head that turns sharply. Position-based
distance constraints versus follow-the-leader (FTL) and dynamic FTL, then
guide-hair interpolation for the strands nobody simulates."""
import time
import numpy as np

rng = np.random.default_rng(5)
S, N, seg, dt = 64, 20, 0.012, 1 / 60          # strands, points per strand, segment length
phi = rng.uniform(0, 2 * np.pi, S); cth = rng.uniform(0.2, 1.0, S)
roots0 = np.c_[np.sqrt(1 - cth ** 2) * np.cos(phi), np.sqrt(1 - cth ** 2) * np.sin(phi), cth] * 0.1
dirs0 = roots0 / np.linalg.norm(roots0, axis=1, keepdims=True)
g = np.array([0, 0, -9.81])


def head_rot(t):
    """Head turns 70 degrees about Z in 0.2 s at t = 0.3 s, then holds."""
    u = np.clip((t - 0.3) / 0.2, 0, 1); a = np.radians(70) * (3 * u ** 2 - 2 * u ** 3)
    c, s = np.cos(a), np.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def simulate(method, iters=4, damping=0.9, seconds=1.5):
    X = roots0[:, None] + dirs0[:, None] * seg * np.arange(N)[None, :, None]
    Vv = np.zeros_like(X); worst, energy = 0.0, []
    for s in range(int(seconds / dt)):
        Rm = head_rot((s + 1) * dt)
        P = X + dt * Vv + dt ** 2 * g; P[:, 0] = roots0 @ Rm.T
        if method == "pbd":
            for _ in range(iters):                     # Gauss-Seidel along each strand
                for i in range(N - 1):
                    d = P[:, i + 1] - P[:, i]; L = np.linalg.norm(d, axis=1, keepdims=True)
                    corr = (L - seg) * d / L
                    if i == 0:
                        P[:, 1] -= corr
                    else:
                        P[:, i] += 0.5 * corr; P[:, i + 1] -= 0.5 * corr
            Vn = (P - X) / dt
        else:                                          # follow the leader: one pass, exact length
            D = np.zeros_like(P)
            for i in range(1, N):
                d = P[:, i] - P[:, i - 1]
                newp = P[:, i - 1] + seg * d / np.linalg.norm(d, axis=1, keepdims=True)
                D[:, i] = newp - P[:, i]; P[:, i] = newp
            Vn = (P - X) / dt
            if method == "dftl":                       # Mueller et al. 2012 velocity correction
                Vn[:, :-1] += damping * (-D[:, 1:]) / dt
        X, Vv = P, Vn
        L = np.linalg.norm(X[:, 1:] - X[:, :-1], axis=2)
        worst = max(worst, (L / seg - 1).max())
        energy.append(0.5 * (Vv[:, 1:] ** 2).sum(2).mean())
    e = np.array(energy); late = e[int(1.0 / dt):].mean() if len(e) > 60 else None
    return worst * 100, e.max(), late, X


print(f"{S} strands x {N} points, head turns 70 deg in 0.2 s")
print(f"{'method':14s} {'worst stretch %':>16s} {'peak KE':>9s} {'KE after 1 s':>13s}")
res = {}
for name, kw in (("pbd, 4 iters", dict(method="pbd", iters=4)), ("pbd, 20 iters", dict(method="pbd", iters=20)),
                 ("ftl", dict(method="ftl")), ("dftl", dict(method="dftl"))):
    st, pk, late, X = simulate(**kw); res[name] = X
    print(f"{name:14s} {st:16.2f} {pk:9.4f} {late:13.5f}")

# Guide hairs: simulate 64, draw 4,000. Each child follows its 3 nearest guides.
X = simulate("dftl", seconds=0.45)[3]                  # mid-turn, strands spread apart
kids = rng.normal(size=(4000, 3)); kids[:, 2] = np.abs(kids[:, 2]) + 0.2
kids /= np.linalg.norm(kids, axis=1, keepdims=True); kids *= 0.1
t0 = time.perf_counter()
d = np.linalg.norm(kids[:, None] - roots0[None], axis=2)
near = np.argsort(d, 1)[:, :3]
w = 1 / (np.take_along_axis(d, near, 1) + 1e-4); w /= w.sum(1, keepdims=True)
offsets = X - X[:, :1]                                   # each guide's shape relative to its root
children = kids[:, None] @ np.eye(3) + np.einsum('ck,ckpj->cpj', w, offsets[near])
ms = (time.perf_counter() - t0) * 1000
cl = np.linalg.norm(children[:, 1:] - children[:, :-1], axis=2) / seg - 1
print(f"4,000 children from 64 guides in {ms:.1f} ms; child segment length error "
      f"mean {100 * np.abs(cl).mean():.2f}%, worst {100 * np.abs(cl).max():.1f}%")
```
```text
64 strands x 20 points, head turns 70 deg in 0.2 s
method          worst stretch %   peak KE  KE after 1 s
pbd, 4 iters             255.47    1.4800       0.28142
pbd, 20 iters             54.53    1.1419       0.07193
ftl                        0.00    6.0560       2.36254
dftl                       0.00    1.4882       0.39474
4,000 children from 64 guides in 19.9 ms; child segment length error mean 0.22%, worst 5.6%
```

- **PBD with 4 Gauss–Seidel iterations** stretches by 255% at its worst: some segments became three and a half times their length. The trace (not printed) shows the stretch growing even before the head moves, as the strands fall under gravity faster than 4 iterations can pull them back. 20 iterations still stretch by 55%.
- **Plain FTL** never stretches, by construction, but its peak energy is four times the others' and after 1 s it still has 2.36 units of kinetic energy per point, against 0.39 for DFTL: the strands keep whipping after the head has stopped. That is the momentum error.
- **DFTL** never stretches, peaks at the same energy as PBD and settles. One sweep and one velocity correction per frame do what 20 PBD iterations cannot.

DFTL's limits are worth knowing: it handles stretch only, so bending stiffness, collisions with the head and strand-to-strand interaction must be added as further constraints, and the correction is applied root to tip, so a strand pinned at both ends (a braid tied back) needs a different treatment.

## Guide hairs and children

The last part of the listing simulates 64 guides and generates 4,000 children at mid-turn, when the guides are spread apart and interpolation is hardest. Each child finds its three nearest guide roots, weights them by inverse distance and adds the weighted average of the guides' shapes (each guide's points relative to its root) to its own root. Generating all 4,000 children takes 19 ms in NumPy.

Interpolated children are only approximately inextensible: their segments are on average 0.22% shorter than rest and up to 5.6% shorter where neighbouring guides point in different directions, because a weighted average of non-parallel unit segments is shorter than one. That is usually invisible. Where it is not, renormalise each child segment to the rest length after interpolation, which costs one more pass. The bigger visual problem with interpolation is **clumping and penetration**: children between two guides that pass on opposite sides of the ear end up inside the ear. Production systems interpolate in the scalp's local frame, add per-child noise and curl, and choose guides per region so they never interpolate across a parting or an ear.

## In production

- Simulate guides at a fixed step with DFTL or a rod model, collide them against capsules or a signed distance field of the head and body, and drive children at render time.
- Put the head motion in the strands' frame of reference carefully: a head that turns 70° in one frame is common in action animation and is exactly where methods that need many iterations fail.
- Expose a few controls to animators and groom artists: stiffness (bending), damping, gravity scale and a "hold" weight that blends toward the groomed shape. Most hair shots are art-directed, not purely simulated.
- Current Blender versions represent hair as Curves objects groomed with Geometry Nodes, whose simulation zones can step strand dynamics frame by frame; the methods in this chapter are what such a node setup has to implement.

## Exercises

1. **One sweep is exact.** Show that after one FTL sweep every segment has exactly the rest length, whatever the predicted positions were.
2. **Momentum.** In plain FTL, point i is moved by dᵢ and point i − 1 is not moved at all in response. Explain in terms of Newton's third law why this adds energy, and why DFTL's −dᵢ₊₁ term removes most of it.
3. **Iterations needed.** Using the propagation argument from Chapter 10, roughly how many Gauss–Seidel iterations would a 20-point strand need to propagate a correction from root to tip and back? Compare with the 20-iteration result.
4. **Shorter children.** Two guides' first segments have length 1 and point 60° apart. A child is weighted 50/50 between them. What is the length of its interpolated first segment?

# Part IV. Motion editing and synthesis
