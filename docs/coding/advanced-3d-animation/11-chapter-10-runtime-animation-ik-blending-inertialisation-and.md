# Chapter 10. Runtime animation: IK, blending, inertialisation and motion matching


In a film, every frame is finished before anyone sees it. In a game, the animation system builds each frame live from clips, player input and the world, many times a second, under a budget of fractions of a millisecond per character. The first book introduced state machines, blend spaces, additive layers and the idea of motion matching. This chapter writes out the algorithms underneath, in plain Python you can port to any engine: analytic IK with soft reach, additive mathematics, inertialisation and a working motion-matching search.

## Analytic two-bone IK

Foot placement, hand placement on weapons and ledges, and look-at all rest on IK solved every frame. For two bones (thigh and shin, upper arm and forearm) there is an exact answer from the law of cosines, so engines never iterate for limbs. Given the root, the target, the two lengths and a pole vector that sets the bend plane:

1. Measure the distance d from root to target, clamped to the full reach l₁ + l₂.
2. The angle at the root between the target line and the first bone is a = arccos((l₁² + d² − l₂²) / (2 l₁ d)).
3. The bend direction is the part of (pole − root) perpendicular to the target line.
4. The knee is at root + l₁ (cos a · target direction + sin a · bend direction).

The weakness every animator has seen is the **knee snap**: as the target approaches full reach, the knee angle changes very fast, so a leg straightening over a few centimetres pops. **Soft IK** fixes it by letting the effective distance approach full reach exponentially instead of linearly, so the limb never quite locks.

```python
# two_bone_ik.py
import numpy as np

def two_bone_ik(root, target, pole, l1, l2, soft=0.0):
    root, target, pole = map(lambda v: np.asarray(v, float), (root, target, pole))
    to_t = target - root
    d = np.linalg.norm(to_t)
    reach = l1 + l2
    if soft > 0:
        ds = soft * reach                      # start softening here
        if d > ds:                             # exponential approach to full reach
            d = ds + (reach - ds) * (1 - np.exp(-(d - ds) / (reach - ds)))
    d = min(d, reach - 1e-6)
    dir_t = to_t / np.linalg.norm(to_t)
    cos_a = (l1**2 + d**2 - l2**2) / (2 * l1 * d)
    a = np.arccos(np.clip(cos_a, -1, 1))
    p = pole - root
    bend = p - np.dot(p, dir_t) * dir_t
    bend /= np.linalg.norm(bend)
    knee = root + l1 * (np.cos(a) * dir_t + np.sin(a) * bend)
    end = root + d * dir_t
    return knee, end
```

Output (run; a leg of two 0.5 m bones reaching straight down; knee angle 0 means straight):

```text
target dist  knee angle(hard)  end error(hard)  knee angle(soft 0.95)
      0.60            106.3           0.0 cm              106.3
      0.80             73.7           0.0 cm               73.7
      0.95             36.4           0.0 cm               36.4
      1.00              0.2           0.0 cm               22.0
      1.05              0.2           5.0 cm               13.3
```

With hard IK the knee goes from 36 degrees bent to straight over the last 5 cm, which on screen is a snap. Soft IK still has 22 degrees of bend at full reach and eases toward straight as the target goes beyond it, at the cost of the foot falling a little short of the target, which is invisible in practice. Engines expose this as a “soft IK” or “stretch limit” setting on their two-bone IK nodes.

For chains of more than two bones (spines, tails, tentacles, a reaching arm with a clavicle), engines use iterative solvers. **FABRIK** (forward and backward reaching IK, Andreas Aristidou and Joan Lasenby, 2011) is the most popular: drag the end to the target and pull each joint toward its child at the right length, then pin the root and push back out, and repeat a few times. It is fast, handles any chain length and accepts joint limits.

## Foot placement on uneven ground

A walk animated on flat ground meets stairs and slopes in the game. The standard runtime fix, run every frame for each foot:

1. Cast a ray down from above each foot’s animated position to find the ground height and normal.
2. Find each foot’s offset from the animated height (positive on a step up, negative on a step down).
3. Lower the **pelvis** by the most negative offset, so the lower foot can reach without straightening the leg.
4. Solve each leg with two-bone IK to its ground point, and tilt the foot to the ground normal, within limits.
5. Smooth all offsets over time (Chapter 7’s followers work well) so the hips do not jitter on noisy collision.

Only apply it while the foot is planted, using contact curves baked into the clip (Chapter 9’s detector can generate them). Applied during the swing, it drags the foot along the ground.

## Additive mathematics

An additive clip stores how much a pose differs from a **reference pose**, so it can be laid on top of anything. For each bone, the additive rotation is Δ = q\_clip · q\_ref⁻¹, and at runtime the result is q = Δʷ · q\_base, where Δʷ is Δ scaled toward identity by the layer weight w (a slerp from identity). Translations simply add: t = t\_base + w (t\_clip − t\_ref).

Two things go wrong. The reference must be chosen carefully: an aim offset built relative to an idle reference adds the idle’s posture to a run. And the order of multiplication matters: applying Δ in the bone’s local space (q\_base · Δ) or in its parent’s space (Δ · q\_base) gives different results, so export and engine must agree. Engines usually call these “local space” and “mesh space” additives; mesh space keeps an aim pointing at the same place regardless of how the spine leans.

## Transitions: crossfade versus inertialisation

A **crossfade** blends the old clip into the new one over a blend time, evaluating both clips the whole time. It is simple, but it costs two evaluations during every blend, and the result can feel floaty because the old clip’s motion keeps playing.

**Inertialisation**, presented by David Bollo at GDC 2018 for *Gears of War*, switches to the new clip at once and decays the difference between the old pose and the new pose to zero, continuing the old pose’s velocity at the start so there is no visible pop. Only one clip is evaluated after the switch. The decay is a fifth-order polynomial that starts at the offset x₀ with velocity v₀ and reaches zero with zero velocity and acceleration at the blend time.

```python
# inertialize.py
def inertial_offset(x0, v0, t1):
    """Quintic from offset x0, velocity v0 to rest at t1."""
    a0 = (-8 * v0 * t1 - 20 * x0) / t1**2
    A = -(a0 * t1**2 + 6 * v0 * t1 + 12 * x0) / (2 * t1**5)
    B = (3 * a0 * t1**2 + 16 * v0 * t1 + 30 * x0) / (2 * t1**4)
    C = -(3 * a0 * t1**2 + 12 * v0 * t1 + 20 * x0) / (2 * t1**3)
    def f(t):
        if t >= t1: return 0.0
        return A*t**5 + B*t**4 + C*t**3 + a0/2*t**2 + v0*t + x0
    return f

# Clip A swings an arm 40 degrees each way at 0.8 Hz; clip B holds it at 10 degrees.
# Switch at 0.25 s with a 0.3 s blend, at 30 fps.
x0 = clip_a(T_SWITCH) - clip_b(T_SWITCH)         # offset from the new clip
v0 = (clip_a(T_SWITCH) - clip_a(T_SWITCH - dt)) / dt
off = inertial_offset(x0, v0, BLEND)
def inertialized(t):
    return clip_a(t) if t < T_SWITCH else clip_b(t) + off(t - T_SWITCH)
```

Output (run):

```text
 frame   crossfade  inertialized   (clips evaluated)
    7      36.87        36.87      A   / A
    8      37.34        38.30      A+B / B
    9      34.93        34.42      A+B / B
   10      31.51        27.87      A+B / B
   11      27.43        21.26      A+B / B
   12      23.10        15.99      A+B / B
   13      18.88        12.54      A+B / B
   14      15.16        10.75      A+B / B
   15      12.25        10.11      A+B / B
   16      10.43        10.00      A+B / B
   17      10.00        10.00      B   / B
```

The inertialised arm carries its upward momentum for one frame (38.3 degrees at frame 8), then settles into the new pose faster and more decisively than the crossfade, which is still dragging halfway between the two clips at frame 12. Over the blend the crossfade evaluated both clips on nine frames; inertialisation evaluated only clip B. That saving, multiplied by many characters and many layers, is why inertialisation became standard in modern engines; Unreal Engine has an Inertialization node, for example. Production implementations work per bone on rotations as well as positions and add clamps that stop the decay overshooting when the velocity is large.

## Motion matching

Motion matching replaces hand-built locomotion state machines with a search. Instead of authoring transitions between walk, run and turn clips, you capture long, unstructured takes of an actor moving in every way the game needs, and at runtime, several times a second, the system searches the whole database for the frame whose **features** best match what is happening now and what the player is asking for. Simon Clavet’s GDC 2016 talk on *For Honor* made the technique widely known, and it now drives locomotion in many large games.

The features are typically the current velocity, the positions (and facing) of the character’s root at a few times in the future, and the positions and velocities of the feet. Everything is expressed in the character’s local frame, so a turn captured in one corner of the stage matches a turn anywhere in the game world, and each feature is normalised so that metres and metres per second count fairly.

```python
# motion_matching.py (core)
def features(frames, i):
    """Velocity now + positions 10, 20 and 30 frames ahead, in the character's frame."""
    p0, h0 = frames[i][0], frames[i][1]
    R = np.array([[np.cos(h0), -np.sin(h0)], [np.sin(h0), np.cos(h0)]])
    def local(p): return R @ (p - p0)
    j = min(i + 1, len(frames) - 1)
    vel = local(frames[j][0]) * FPS
    fut = [local(frames[min(i + k, len(frames) - 1)][0]) for k in (10, 20, 30)]
    return np.concatenate([vel, *fut])

cand = [i for i in range(len(db)) if db[i][3] < 60]   # frames with 30 frames of future
F = np.array([features(db, i) for i in cand])
mu, sd = F.mean(0), F.std(0) + 1e-6
Fn = (F - mu) / sd
weights = np.array([1, 1, 1, 1, 1.5, 1.5, 2, 2])   # care most about the far future

def query(speed, turn_rate):
    t = take(speed, turn_rate, 31, "query")          # trajectory the gamepad asks for
    q = (features(t, 0) - mu) / sd
    cost = (((Fn - q) * weights) ** 2).sum(1)
    best = int(np.argmin(cost))
    return labels[cand[best]], db[cand[best]][3], cost[best]
```

The database holds three 3-second takes: a 1.4 m/s walk, a 4.0 m/s run and a 1.4 m/s walking left turn.

Output (run):

```text
ask speed 1.4 m/s, turn 0.0 rad/s -> walk      frame  0  cost   0.00
ask speed 3.8 m/s, turn 0.0 rad/s -> run       frame 58  cost   0.20
ask speed 1.4 m/s, turn 1.0 rad/s -> turn_left frame 59  cost   0.82
ask speed 2.5 m/s, turn 0.0 rad/s -> walk      frame 42  cost   6.12
ask speed 1.2 m/s, turn 0.6 rad/s -> walk      frame  6  cost   8.00
```

The first three requests find the right take at low cost. The last two are the instructive ones: a 2.5 m/s jog and a gentle turn have nothing close in the database, so the search returns a walk at high cost, and the character would move at the wrong speed or fail to turn. **The cost is a coverage report.** Logging high-cost queries during play tells you exactly what to capture next, which is how motion-matching teams plan their capture sessions (“dance cards” of moves to perform).

A real system adds pose features (feet and hip positions and velocities) so the chosen frame continues smoothly from the current pose, searches only every few frames unless the input changes sharply, blends each jump with inertialisation, and uses an acceleration structure (a k-d tree or a bounding-volume hierarchy) instead of comparing every frame. **Learned motion matching** (Daniel Holden and colleagues at Ubisoft La Forge, SIGGRAPH 2020) replaces the large database with small neural networks that reproduce the same search with far less memory; Chapter 12 returns to it.

## Compression and budgets

Animation data is large: a 100-bone character at 30 fps stores 300 rotations and positions per second per clip. Engines compress it with three tools: **key reduction** (the first book’s curve simplification, with an error tolerance measured at the end of each bone chain so small errors at the hips do not become large errors at the fingertips), **quantisation** (storing rotations in fewer bits, often with the smallest-three quaternion encoding that drops the largest component and stores the other three), and **removing constant channels** (scale that never changes, translations on bones that only rotate). Always check compressed clips on the character: the classic artefact is a foot that slides or a hand that drifts off a weapon, because the error accumulated down the chain.

## Exercises

1. **Arm IK.** Use `two_bone_ik` for an arm with a 0.30 m upper arm and a 0.27 m forearm, shoulder at the origin, target at (0.45, 0, 0) and the elbow pointing down. Print the elbow position and check both bone lengths.
2. **Blend time.** Rerun `inertialize.py` with a 0.15 s blend. At which frame does the arm reach 10.0 degrees, and what does the curve look like over the first two frames after the switch?
3. **Fill the gap.** Add a 2.5 m/s jog take and a gentle 0.6 rad/s turn take to the motion-matching database, and report the new costs for the last two queries.
