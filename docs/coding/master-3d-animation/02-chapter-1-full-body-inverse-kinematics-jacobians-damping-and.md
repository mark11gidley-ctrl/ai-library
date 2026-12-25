# Chapter 1. Full-body inverse kinematics: Jacobians, damping and priorities


*Advanced 3D Animation* solved a two-bone limb analytically: given a shoulder, a target and two bone lengths, the law of cosines gives the elbow. That is exact and fast, and it is what every limb IK in a game should use. It stops working the moment a chain has more joints than the target has numbers to satisfy. A spine and arm reaching for a shelf, a tentacle, a tail curling around a post, a full body keeping its hands on a ladder while its feet stay planted: these are **redundant** problems. Infinitely many poses reach the target, and the solver has to choose one.

This chapter builds the family of numerical solvers that every animation package uses for these chains, measures how they behave on a reachable and an unreachable target, and then adds the two ideas that make full-body IK usable by an animator: a **null-space goal** that shapes the pose without disturbing the reach, and **strict priorities** that decide which constraint wins when they cannot all be met.

## The Jacobian

Write the pose as a vector θ of joint angles. Forward kinematics gives the end effector position x = f(θ). For a small change in the angles, the end effector moves by approximately

$$
\Delta x \approx J \, \Delta\theta, \qquad J_{ij} = \frac{\partial x_i}{\partial \theta_j}
$$


J is the **Jacobian**: a 3 × n matrix for a position target and n joint degrees of freedom. For a revolute joint with world axis a, located at p, the column is simply the cross product a × (x − p): rotating about that axis moves the end effector at right angles to both the axis and the lever arm. There is no need for finite differences. An IK solver repeats three steps: compute the error e = target − x, choose a Δθ that reduces it, apply it.

The methods differ only in how they choose Δθ.

1. **Jacobian transpose**: Δθ = α Jᵀe. Cheap, never inverts anything, and always moves downhill, but it needs a step size α and converges slowly. Buss's survey gives the step that is optimal along that direction, α = (e · JJᵀe) / |JJᵀe|², which the listing uses.
2. **Pseudoinverse**: Δθ = J⁺e, the smallest joint change that produces exactly e in the linearised model. Fast when the chain is well conditioned and violent near a **singularity**, where the chain is straight or the target is out of reach and J loses rank: J⁺ divides by near-zero singular values.
3. **Damped least squares (DLS)**: Δθ = Jᵀ(JJᵀ + λ²I)⁻¹e. It minimises |JΔθ − e|² + λ²|Δθ|²: reach the target, but pay for large joint motion. Away from singularities it behaves like the pseudoinverse; near them the λ² term caps the step. λ is the one control you tune.

All three also clamp e to a maximum length per iteration (here 10 cm), because the linear model is only good for small steps.

## Measuring the three methods

The listing builds an 18-degree-of-freedom chain, three spine segments, an upper arm, a forearm and a hand, each joint with three revolute axes, and solves for a reachable target and for one 1.2 m beyond the chain's 1.13 m reach.

```python
"""c01_ik.py: Jacobian IK on an 18-DOF spine-and-arm chain.

Compares the Jacobian transpose, the pseudoinverse and damped least squares
(DLS) on a reachable and an unreachable target, then adds a null-space goal
and a second, lower-priority task.
"""
import numpy as np

LENGTHS = [0.15, 0.15, 0.15, 0.30, 0.28, 0.10]   # 3 spine, upper arm, forearm, hand
N = 3 * len(LENGTHS)                              # three revolute DOFs per joint


def rx(a): c, s = np.cos(a), np.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def ry(a): c, s = np.cos(a), np.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def rz(a): c, s = np.cos(a), np.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def fk(theta):
    """Joint positions, world axes of all DOFs, and the end effector."""
    R = np.eye(3); p = np.zeros(3)
    joints, axes, owners = [], [], []
    for j, L in enumerate(LENGTHS):
        joints.append(p.copy())
        for k, (rot, e) in enumerate(((rx, 0), (ry, 1), (rz, 2))):
            axes.append(R[:, e].copy()); owners.append(j)
            R = R @ rot(theta[3 * j + k])
        p = p + R @ np.array([0, 0, L])
    joints.append(p.copy())
    return np.array(joints), np.array(axes), owners


def jacobian(theta, upto=None):
    """3xN position Jacobian of the point at the end of segment `upto`."""
    joints, axes, owners = fk(theta)
    upto = len(LENGTHS) if upto is None else upto
    end = joints[upto]
    J = np.zeros((3, N))
    for i, (a, o) in enumerate(zip(axes, owners)):
        if o < upto:
            J[:, i] = np.cross(a, end - joints[o])
    return J, end


def damped_pinv(J, lam):
    return J.T @ np.linalg.inv(J @ J.T + lam ** 2 * np.eye(J.shape[0]))


def clamp(e, m=0.1):
    n = np.linalg.norm(e)
    return e if n <= m else e * (m / n)


def solve(target, method, theta0, iters=300, lam=0.08, tol=1e-4):
    th = theta0.copy(); steps = []
    for it in range(iters):
        J, end = jacobian(th)
        e = clamp(target - end)
        if np.linalg.norm(target - end) < tol:
            break
        if method == "transpose":
            g = J @ J.T @ e
            d = J.T @ e * (e @ g) / (g @ g + 1e-12)
        elif method == "pinv":
            d = np.linalg.pinv(J) @ e
        else:
            d = damped_pinv(J, lam) @ e
        th += d; steps.append(np.abs(d).max())
    return th, it + 1, np.linalg.norm(target - fk(th)[0][-1]), max(steps)


theta0 = np.radians(np.tile([10.0, 5.0, 0.0], len(LENGTHS)))
reach = sum(LENGTHS)
print(f"chain reach {reach:.2f} m, {N} degrees of freedom")
for name, target in (("reachable  (0.45, 0.30, 0.60)", np.array([0.45, 0.30, 0.60])),
                     ("unreachable (1.20, 0.40, 0.80)", np.array([1.20, 0.40, 0.80]))):
    print(f"\ntarget {name}")
    print(f"  {'method':10s} {'iters':>5s} {'error m':>9s} {'largest step deg':>17s}")
    for m in ("transpose", "pinv", "dls"):
        _, it, err, big = solve(target, m, theta0)
        print(f"  {m:10s} {it:5d} {err:9.4f} {np.degrees(big):17.1f}")

print()
# Null space: reach the same point while pulling every joint back toward zero.
target = np.array([0.45, 0.30, 0.60])
for use_null in (False, True):
    th = theta0.copy()
    for it in range(300):
        J, end = jacobian(th)
        Jp = damped_pinv(J, 0.02)
        d = Jp @ clamp(target - end)
        if use_null:
            d += (np.eye(N) - Jp @ J) @ (-0.1 * th)
        th += d
    err = np.linalg.norm(target - fk(th)[0][-1])
    print(f"null-space goal {'on ' if use_null else 'off'}: error {err:.5f} m, "
          f"sum of squared angles {np.sum(th ** 2):.3f} rad^2")

# Two tasks: hand to a target (priority 1), top of spine to a target (priority 2).
hand_t = np.array([0.55, 0.20, 0.55]); chest_t = np.array([-0.25, 0.0, 0.30])
print("\nconflicting tasks (hand and chest targets 0.86 m apart, arm 0.68 m):")
for mode in ("stacked", "prioritised"):
    th = theta0.copy()
    for it in range(400):
        J1, e1p = jacobian(th); e1 = clamp(hand_t - e1p)
        J2, e2p = jacobian(th, upto=3); e2 = clamp(chest_t - e2p)
        if mode == "stacked":
            d = damped_pinv(np.vstack([J1, J2]), 0.02) @ np.r_[e1, e2]
        else:
            J1p = damped_pinv(J1, 0.02)
            P1 = np.eye(N) - np.linalg.pinv(J1) @ J1       # exact null-space projector
            d = J1p @ e1 + damped_pinv(J2 @ P1, 0.1) @ (e2 - J2 @ J1p @ e1)
        th += d
    j = fk(th)[0]
    print(f"{mode:12s}: hand error {np.linalg.norm(hand_t - j[-1]):.4f} m, "
          f"chest error {np.linalg.norm(chest_t - j[3]):.4f} m")
```
```text
chain reach 1.13 m, 18 degrees of freedom

target reachable  (0.45, 0.30, 0.60)
  method     iters   error m  largest step deg
  transpose     41    0.0001               7.5
  pinv          12    0.0000              15.2
  dls           12    0.0001              12.4

target unreachable (1.20, 0.40, 0.80)
  method     iters   error m  largest step deg
  transpose    300    0.3667               7.4
  pinv         300    1.3473            1069.1
  dls          300    0.3713              21.4

null-space goal off: error 0.00000 m, sum of squared angles 2.105 rad^2
null-space goal on : error 0.00012 m, sum of squared angles 1.422 rad^2

conflicting tasks (hand and chest targets 0.86 m apart, arm 0.68 m):
stacked     : hand error 0.2118 m, chest error 0.0096 m
prioritised : hand error 0.0000 m, chest error 0.1817 m
```

On the reachable target the pseudoinverse and DLS both converge in 12 iterations; the transpose needs 41. On the unreachable target the difference is the whole story. The pseudoinverse never settles: its largest single step is over a thousand degrees, which on screen is a chain thrashing every frame, and it ends 1.35 m from the target, further than where it started. DLS stretches toward the target, ends 0.37 m short, which is the distance the chain cannot cover, and never takes a step above 22 degrees. The transpose also behaves, but slowly. This is why production solvers damp: an animator drags a control past the reach of the arm all the time, and the rig must respond by straightening calmly, not by exploding.

Choosing λ is a trade. A large λ is stable but sluggish and leaves the end effector short even of reachable targets; a small λ is accurate but less calm near singularities. Common practice is a λ around a few percent of the chain length, or a λ that grows as the smallest singular value of J shrinks. Buss and Kim's selectively damped least squares damps each singular direction separately for the same reason.

## Shaping the pose in the null space

A redundant chain has directions in joint space that do not move the end effector at all. They form the **null space** of J, and the projector N = I − J⁺J maps any joint change into it. Adding a projected secondary motion changes the pose without changing the reach:

$$
\Delta\theta = J^{+} e + (I - J^{+} J)\, z
$$


The listing uses z = −0.1 θ, a gentle pull of every joint back toward its rest angle. The hand still reaches the target (error 0.12 mm, within the iteration budget) while the total squared joint angle drops from 2.11 to 1.42 rad²: the same reach with a less contorted spine. In a production rig, z encodes the animator's taste: keep the elbow down, keep the spine upright, stay near the last pose to avoid popping, stay away from joint limits.

## Strict priorities

Real full-body problems have several targets that compete: both hands on a rifle, both feet planted, the head looking at a point, the centre of mass over the feet. Stacking every target into one tall Jacobian and solving it with DLS treats them as equally important, so when they conflict, all of them miss a little. That is rarely what an animator wants. A planted foot that slides by 2 cm is a visible error; a chest that is 2 cm off its ideal lean is not.

**Prioritised IK** solves the most important task first, then solves the next task only inside the null space of the first, so it can never disturb it:

$$
\Delta\theta = J_1^{+} e_1 + (J_2 N_1)^{+}\,(e_2 - J_2 J_1^{+} e_1), \qquad N_1 = I - J_1^{+} J_1
$$


The recursion extends to any number of levels; Baerlocher and Boulic's architecture for an arbitrary number of strict priority levels is the standard reference. In the listing's last test the hand target and the chest target are 0.86 m apart while the arm is only 0.68 m long, so they cannot both be met. Stacked, the hand misses by 21 cm and the chest by 1 cm: the solver has given the conflict to the hand. Prioritised, the hand is exact and the chest absorbs the whole conflict, missing by 18 cm. That is the behaviour a rig needs: contacts first, style second.

A note on what happened while writing this chapter. The first version of the prioritised solver built N₁ from the *damped* inverse of J₁. The damped inverse is not an exact projector: a damped "null space" leaks motion back into the first task. With small damping in the second task the leak was large enough to invert the priorities, and the hand missed by 20 cm while the chest was exact. Building N₁ from the exact pseudoinverse and damping only the task solutions fixed it. If a prioritised rig ever lets a low-priority goal win, check how the projector is built before anything else.

## Blender's solver, measured headless

Blender's IK constraint uses an iterative numerical solver as well. The listing builds a four-bone chain with an IK constraint, moves the goal and reads where the tip lands.

```python
"""c01_blender_ik.py: read Blender's IK result headless and measure it."""
import bpy
from mathutils import Vector

bpy.ops.wm.read_factory_settings(use_empty=True)
arm = bpy.data.armatures.new("Arm")
rig = bpy.data.objects.new("Rig", arm)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='EDIT')
prev = None
for i in range(4):                       # four 0.25 m bones up +Z, slightly bent
    b = arm.edit_bones.new(f"B{i}")
    b.head = (0, 0.02 * i, 0.25 * i)
    b.tail = (0, 0.02 * (i + 1), 0.25 * (i + 1))
    if prev:
        b.parent = prev; b.use_connect = True
    prev = b
bpy.ops.object.mode_set(mode='OBJECT')

goal = bpy.data.objects.new("Goal", None)
bpy.context.collection.objects.link(goal)
ik = rig.pose.bones["B3"].constraints.new('IK')
ik.target = goal
ik.chain_count = 4


def tip():
    bpy.context.view_layer.update()
    return rig.matrix_world @ rig.pose.bones["B3"].tail


print(f"solver: {rig.pose.ik_solver}, iterations {ik.iterations}")
for p in ((0.45, 0.30, 0.55), (0.10, 0.60, 0.40), (1.50, 0.50, 0.50)):
    goal.location = p
    t = tip()
    err = (Vector(p) - t).length
    print(f"goal {p}: tip ({t.x:.3f}, {t.y:.3f}, {t.z:.3f}), error {err:.4f} m")
direction = (goal.location - rig.pose.bones["B0"].head).normalized()
chain = (tip() - rig.pose.bones["B0"].head).normalized()
print(f"unreachable goal: chain points {direction.angle(chain) * 57.2958:.2f} deg off the goal direction")
```
```text
solver: LEGACY, iterations 500
goal (0.45, 0.3, 0.55): tip (0.450, 0.300, 0.550), error 0.0000 m
goal (0.1, 0.6, 0.4): tip (0.100, 0.600, 0.400), error 0.0001 m
goal (1.5, 0.5, 0.5): tip (0.907, 0.302, 0.303), error 0.6552 m
unreachable goal: chain points 0.03 deg off the goal direction
```

The Python API calls the default solver `LEGACY`; the interface calls it Standard. It reaches both reachable goals to within 0.1 mm. For the unreachable goal it straightens the chain and points it within 0.03° of the goal direction, which is the calm damped behaviour measured above. Reading a constraint's result through `matrix_world` after `view_layer.update()` is how you test any rig headless: set the controls, update, measure. Chapter 2 and Chapter 16 build on that.

## In production

- Use analytic two-bone IK for limbs whenever the chain is a limb. Use a numerical solver for spines, tails, tentacles, fingers on props and whole bodies.
- Damp. Expose λ to the rigger, not the animator, and test with targets past full reach.
- Put contacts (feet, hands on props) at the top priority, look-ats and balance below them, and rest-pose or comfort goals in the null space.
- A solver that iterates from the previous frame's pose is temporally coherent but can drift; one that starts from the rest pose every frame is repeatable but can flip between solutions. Animators usually prefer repeatable.
- Joint limits are inequality constraints. The simplest correct approach clamps after each iteration and removes clamped joints from the Jacobian for the next one.

## Exercises

1. **Step size.** For the Jacobian transpose method, show that α = (e · JJᵀe) / |JJᵀe|² minimises |e − αJJᵀe|², the remaining error of the linearised step.
2. **Damping from singular values.** Write J = UΣVᵀ. Show that DLS scales each singular direction by σ/(σ² + λ²) instead of 1/σ. For λ = 0.08, at what σ is the DLS gain largest, and what is it?
3. **Null space check.** In the listing, after the null-space solve, how would you verify numerically that the secondary term changed the pose but not the end effector, independent of the iteration count?
4. **Three priorities.** Extend the prioritised update to three tasks (feet, hand, head look-at). Write the formula for the third level and say which projector it must use.
