# Chapter 6. Position-based dynamics for secondary motion


Tails, ears, antennae, cables, hair strands, capes and loose straps are the secondary motion that makes a character feel physical. The second book (Chapter 7) built a directable spring follower and showed how to blend simulation with keys. Springs are perfect for one value or a short chain. For longer chains, anything that collides, and anything that has to stay a fixed length, games and real-time tools now mostly use **position-based dynamics** (PBD) and its successor **XPBD**. This chapter explains why, builds both, and shows the two techniques that make a simulation obey an animator: a soft pull toward the animated pose and collision with the body.

## The idea

A conventional simulation computes forces, turns them into accelerations, and integrates them into velocities and positions. Stiff springs need tiny time steps or they explode. Position-based dynamics turns this round:

1. Predict where each particle would go under its velocity and gravity alone.
2. Move the predicted positions directly until they satisfy every **constraint**: this segment must be 9 cm long, this point must stay outside the leg, this point should be near the animated pose.
3. Set the new velocity to the distance actually moved divided by the time step.

Because the solver only ever moves positions toward valid states, it cannot explode, and constraints such as fixed lengths and collisions are exact by construction. Matthias Müller, Bruno Heidelberger, Marcus Hennix and John Ratcliff introduced the method (presented in 2006, published in the *Journal of Visual Communication and Image Representation* in 2007), and it spread quickly through games because it is fast, stable and easy to control.

## The flaw in plain PBD, and the fix

Plain PBD has a stiffness parameter between 0 and 1 that scales each correction. The catch is that how stiff the result looks depends on the time step and the number of solver iterations. An animator who tunes a tail at 30 frames per second sees it go stiffer at 60.

**XPBD** (extended PBD), by Miles Macklin, Matthias Müller and Nuttapong Chentanez (2016), replaces the stiffness with a **compliance** α, the inverse of a physical stiffness in metres per newton, and adds one accumulated value per constraint (a Lagrange multiplier) that makes the result converge to the physically correct stretch regardless of time step. The test below hangs a 1 m chain of ten 50 g particles from a pinned point. With compliance 0.01 m/N, the exact answer is that it stretches to 1.270 m.

```python
# c06_xpbd.py (the two corrections)
if method == "PBD":
    # stiffness k in 0..1, applied per iteration (Mueller et al. 2007)
    kk = 1 - (1 - k) ** (1 / iters)
    dl = -kk * C / wsum
else:
    at = ALPHA / dt**2                       # XPBD (Macklin et al. 2016)
    dl = (-C - at * lam[i]) / (wsum + at)
    lam[i] += dl
p[i] -= w[i] * dl * n
p[i + 1] += w[i + 1] * dl * n
```

Output (run; PBD with k = 0.5):

```text
hanging chain, rest length 1.000 m; physical answer for compliance 0.01: 1.270 m
method  rate    iterations x substeps   final length
 PBD    30 Hz    5 x  1                2.411 m
 PBD    60 Hz    5 x  1                1.371 m
 PBD    30 Hz   20 x  1                2.416 m
 PBD    60 Hz   20 x  1                1.372 m
 PBD    30 Hz    1 x 20                1.004 m
 XPBD   30 Hz    5 x  1                1.274 m
 XPBD   60 Hz    5 x  1                1.257 m
 XPBD   30 Hz   20 x  1                1.244 m
 XPBD   60 Hz   20 x  1                1.257 m
 XPBD   30 Hz    1 x 20                1.270 m
```

The PBD rows show the problem plainly. The per-iteration correction (raising 1 − k to the power 1/iterations, from the original paper) removes the dependence on iteration count, so 5 and 20 iterations agree, but the result still depends on the frame rate: the same chain hangs at 2.41 m at 30 Hz and 1.37 m at 60 Hz, and goes almost rigid with 20 substeps. Nothing an animator tunes in one setting survives a change of platform or frame rate.

XPBD lands within 3 cm of the exact 1.270 m in every configuration, and exactly on it with substeps. The last row shows the second lesson, from Miles Macklin, Matthias Müller and colleagues’ 2019 paper “Small Steps in Physics Simulation”: **one iteration in each of many small substeps beats many iterations in one big step.** Substeps also make collisions far more reliable, because nothing moves far in one substep. Modern real-time solvers default to this arrangement.

## Making the simulation obey the animation

A free tail ignores the animator. The listing simulates an eight-segment tail on a trotting animal and adds two constraints after the usual length constraints:

- A **soft goal**: each particle is pulled toward its position in the animator’s keyed tail, with its own compliance. Low compliance means the tail follows the keys closely; high compliance means it is mostly simulated. This is how “animation-driven” or “pose-matching” simulation works in most engines.
- A **collision sphere** around the back of the legs, solved inside the same loop, so the tail never passes through them.

```python
# c06_tail.py (one substep; setup omitted)
p[0] = target[0]                             # root is kinematic
if goal:                                     # soft goal: C = |p - target|
    for i in range(1, N + 1):
        d = p[i] - target[i]; L = np.linalg.norm(d)
        if L < 1e-9: continue
        a = alpha_goal / dt**2
        p[i] -= (1 / MASS) * (L / (1 / MASS + a)) * d / L
for _ in range(ITERS):                       # lengths and collisions, after the goal
    for i in range(N):
        d = p[i + 1] - p[i]; L = np.linalg.norm(d); n = d / L
        wi, wj = (0.0 if i == 0 else 1 / MASS), 1 / MASS
        a = ALPHA_LEN / dt**2
        dl = -(L - SEG) / (wi + wj + a)
        p[i] -= wi * dl * n; p[i + 1] += wj * dl * n
    if collide:                                  # push out of the leg sphere
        c = hip(t) + LEG[0]
        for i in range(1, N + 1):
            d = p[i] - c; L = np.linalg.norm(d)
            if L < LEG[1]: p[i] = c + d / L * LEG[1]
v = (p - x) / dt; x = p
```

Output (run; 30 fps, 8 substeps, 4 seconds):

```text
goal compliance   collide   tip off the animation   deepest leg penetration
   none            False        126.9 cm               33.6 mm
   none            True         108.8 cm                0.0 mm
   2.0             True          60.6 cm                0.0 mm
   0.2             True          28.8 cm                0.0 mm
   0.02            True           1.9 cm                0.0 mm
   0.02            False          0.9 cm               47.7 mm
```

Read the table from top to bottom. A free tail hangs under gravity and trails behind the trotting body, more than a metre from where the animator put the tip, and it passes 34 mm into the legs. Collision alone stops the penetration but leaves the tail ignoring the animation. The goal compliance is then a single dial from “simulated” to “keyed”: at 2.0 m/N the tip strays up to 61 cm, at 0.2 up to 29 cm, and at 0.02 it stays within 2 cm, adding only a little lag and overlap on top of the keys. The last row is a warning: the animator’s own keyed tail passes 48 mm into the legs, and a goal that is followed closely copies the mistake unless collision is on.

Production tools expose this as a per-bone or per-chain weight, often painted along the chain (stiff at the root, loose at the tip) and keyable over time, so the animator can let the tail go loose on a big jump and pull it back for a close-up.

## Baking to bones

Simulated particles become animation by aiming each bone of a chain at the next particle and keying the rotations. The Blender listing does this for the 0.2 m/N tail, building an eight-bone armature, setting each pose bone’s matrix from the simulated head and tail positions, root first, and keying it.

```python
# c06_blender_tail.py (core)
def aim(pb, head, tail):
    """Armature-space matrix that puts the bone at head, pointing at tail, keeping its roll."""
    rest = pb.bone.matrix_local
    y_rest = (rest.to_3x3() @ Vector((0, 1, 0))).normalized()
    rot = y_rest.rotation_difference((tail - head).normalized()).to_matrix()
    m = (rot @ rest.to_3x3()).to_4x4(); m.translation = head
    return m

for f, pts in enumerate(frames):
    for i in range(N):
        pb = rig.pose.bones[f"tail_{i}"]
        pb.rotation_mode = "QUATERNION"
        pb.matrix = aim(pb, Vector(pts[i]), Vector(pts[i + 1]))
        bpy.context.view_layer.update()                # children need the parent's new pose
        if i == 0: pb.keyframe_insert("location", frame=f + 1)
        pb.keyframe_insert("rotation_quaternion", frame=f + 1)
```

Output (run in `bpy` 5.3.1):

```text
simulated 121 frames: tip within 28.8 cm of the animation, leg penetration 0.0 mm
baked to 8 bones; largest bone-tip error against the simulation: 9.31 mm
```

The baked bone tips are within 9.3 mm of the simulated particles. The residual is not a baking error: the simulation’s segments stretch by up to about 4% (9.0 to 9.4 cm against 9 cm) while the bones are rigid, and eight segments of small stretch add up at the tip. If that matters, give the length constraints more passes or lower compliance, or let the bones scale along their length when baking. Once baked, the tail is ordinary keys that an animator can polish, which is how many film pipelines use simulation: simulate for the physics, bake, then art-direct.

## Beyond chains

The same machinery covers most secondary motion:

| Constraint | Use |
| --- | --- |
| Distance | Chains, ropes, hair strands, the edges of cloth |
| Bending (distance across two segments, or an angle) | Stiffness of hair and cloth; a tail that curls rather than folds |
| Volume or shape matching | Soft bodies: bellies, cheeks, jelly |
| Collision against spheres and capsules | The body, the legs, a cape against the back |
| Soft goal (pose matching) | Following the animation by a chosen amount |
| Long-range attachment (maximum distance from the root) | Stops cloth and hair stretching under fast motion at almost no cost |

Many real-time cloth, hair and soft-body systems in engines and in-house tools use position-based or closely related solvers, and Müller’s free “Ten Minute Physics” tutorials walk through PBD and XPBD for cloth and soft bodies with short, readable code.

## Exercises

1. **Your own compliance.** Find the PBD stiffness k that makes the hanging chain match XPBD’s 1.270 m at 30 Hz with 5 iterations, then report what that k gives at 60 Hz. What does this mean for a game that runs at 30 fps on one platform and 60 on another?
2. **Paint the goal.** Make the goal compliance vary along the tail, from 0.01 at the root to 1.0 at the tip, and report how far the tip strays from the animation compared with a uniform 0.2.
3. **Stiffer bake.** Raise the length passes from 4 to 16 and report the segment length range and the baked bone-tip error. What does it cost?
