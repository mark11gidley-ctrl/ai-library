# Master 3D Animation: Deformation, Simulation and Motion Editing from First Principles

The fourth book after *3D Animation: From First Keyframe to Demo Reel*, *Advanced 3D Animation* and *Expert 3D Animation* · Dec 25, 2026

## Preface

The first three books in this series took you from a bouncing ball to the technology underneath a modern animation pipeline: runtime pose graphs, motion matching, compression, procedural locomotion, physics characters, crowds, facial solving, learned motion and USD. This book goes one layer deeper. It is about the mathematics that every rig, every deformer, every simulation and every motion editor in your tools is built on, and about turning that mathematics into tools of your own.

Most animators and technical directors use these methods every day without seeing them. The IK solver in a rig is a Jacobian method. Automatic weights are a heat equation. Delta Mush is two smoothing passes and a change of coordinates. A cloth solver is an optimisation that runs sixty times a second. An animation layer is a displacement map. Once you can see the method, you can predict where it will fail, set its controls deliberately instead of by trial, and build the variant your production needs when the stock tool does not fit. That is the step from expert user to master.

### Who it is for

1. **Readers of the first three books** who want to understand the algorithms inside the tools they already use well.
2. **Technical directors and character TDs** who build rigs and deformation systems and want to reason about them from first principles.
3. **Tools and pipeline programmers** who need the animator's view of why a method matters, not only its equations.
4. **Supervisors and leads** who judge proposals for automatic rigging, learned deformers, simulation-driven characters or motion-editing tools and want to ask the right questions.

### What this book assumes

Everything in *Advanced 3D Animation* and *Expert 3D Animation*, in particular rotation mathematics and quaternions, linear and dual-quaternion skinning with their artefacts (*Advanced*, Chapter 5), the spring follower and secondary motion (*Advanced*, Chapter 7), analytic two-bone IK (*Advanced*, Chapter 10), position-based dynamics and XPBD (*Expert*, Chapter 6), motion-matching search (*Expert*, Chapter 3) and training small networks in NumPy (*Expert*, Chapter 12). When this book builds on one of those, it names the chapter instead of teaching it again. You should be comfortable with Python, NumPy and basic linear algebra: matrices, least squares and the singular value decomposition (SVD). Appendix B collects every formula the book uses.

| You want | Where it is |
| --- | --- |
| Keys, curves, rigs, cycles, acting, export | *3D Animation*, Chapters 1 to 17 |
| Rotation mathematics, skinning artefacts, springs, runtime IK, physics and ML overviews, pipelines | *Advanced 3D Animation*, Chapters 1 to 16 |
| Runtimes, motion matching, procedural and physical motion, crowds, data, learning, USD, pipeline engineering | *Expert 3D Animation*, Chapters 1 to 16 |
| The algorithms inside rigs, deformers, simulations and motion editors, and how to build them | This book |

### How the book is organised

| Part | Chapters | What you build and learn |
| --- | --- | --- |
| I. Posing mathematics | 1 to 2 | Full-body inverse kinematics with Jacobians, damping, null spaces and strict priorities; rigs as dataflow graphs and what makes them slow |
| II. Deformation from first principles | 3 to 8 | Automatic skin weights from heat and biharmonic energy; recovering bones and weights from any mesh animation; Delta Mush; as-rigid-as-possible deformation; cage coordinates; learned deformers |
| III. Simulation for characters | 9 to 11 | Projective dynamics for flesh and jiggle; cloth on a moving body with long range attachments; hair and fur strands with follow-the-leader |
| IV. Motion editing and synthesis | 12 to 15 | Motion warping and frequency-band editing; time alignment with dynamic time warping; spacetime optimisation; motion graphs |
| V. From paper to production tool | 16 | Reading a paper, reproducing it, measuring it, and shipping it as a tested Blender extension |

Each chapter follows the same pattern: the problem as an animator meets it, the method, a working implementation you can run, a measurement that shows where the method succeeds and where it fails, and what this means in production. Each chapter ends with four exercises, and Appendix A has worked solutions.

### Tools and versions

The main tool is **Blender 5.3**, as in the earlier books, used through its Python module. The algorithms are written in **Python 3.13** with **NumPy 2.5** and **SciPy 1.18**, because sparse matrices, sparse factorisations and small optimisers are what most of these methods need. Where a method has a Blender equivalent (the IK constraint, automatic weights, the Smooth Corrective and Mesh Deform modifiers, cloth, NLA layers), the chapter builds the same scene in Blender and measures both, so you can see how close a from-scratch version comes to the production tool and why they differ.

### How the code was tested

Every listing in this book was run for this edition: the NumPy and SciPy listings on Python 3.13.18 with NumPy 2.5.5 and SciPy 1.18.1, and the Blender listings with the `bpy` 5.3.1 module from the Python Package Index on the same Python. The output printed under each listing comes from that run. Timings were measured on the machine that ran them and are there to compare methods with each other, not to predict your hardware.

Several listings import a small shared module, `mcommon.py`, which builds the test tube mesh, chains bones, applies linear blend skinning and builds the cotangent Laplacian. It is printed in full in Appendix C, together with the files of the Chapter 16 extension. Run the listings from the folder that holds `mcommon.py`. Two listings in Chapter 12 share data files through an `out` folder next to the scripts; create it before running them.

Things that need Blender's interface, a GPU, a game engine or a capture stage could not be run here and are marked where they appear. The book reports what the runs actually showed, including the places where a first attempt was wrong; those are often the most useful lessons.

### A note on judgement

Every method here is a trade between quality, speed and how much control it leaves the animator. A solver that is mathematically better but takes control away from the person posing the character is a worse tool. As you read, keep asking two questions: what will the audience see that they could not see before, and what will this cost the people who have to use it every day?

# Part I. Posing mathematics

## Chapter 1. Full-body inverse kinematics: Jacobians, damping and priorities

*Advanced 3D Animation* solved a two-bone limb analytically: given a shoulder, a target and two bone lengths, the law of cosines gives the elbow. That is exact and fast, and it is what every limb IK in a game should use. It stops working the moment a chain has more joints than the target has numbers to satisfy. A spine and arm reaching for a shelf, a tentacle, a tail curling around a post, a full body keeping its hands on a ladder while its feet stay planted: these are **redundant** problems. Infinitely many poses reach the target, and the solver has to choose one.

This chapter builds the family of numerical solvers that every animation package uses for these chains, measures how they behave on a reachable and an unreachable target, and then adds the two ideas that make full-body IK usable by an animator: a **null-space goal** that shapes the pose without disturbing the reach, and **strict priorities** that decide which constraint wins when they cannot all be met.

### The Jacobian

Write the pose as a vector θ of joint angles. Forward kinematics gives the end effector position x = f(θ). For a small change in the angles, the end effector moves by approximately

```latex
\Delta x \approx J \, \Delta\theta, \qquad J_{ij} = \frac{\partial x_i}{\partial \theta_j}
```

J is the **Jacobian**: a 3 × n matrix for a position target and n joint degrees of freedom. For a revolute joint with world axis a, located at p, the column is simply the cross product a × (x − p): rotating about that axis moves the end effector at right angles to both the axis and the lever arm. There is no need for finite differences. An IK solver repeats three steps: compute the error e = target − x, choose a Δθ that reduces it, apply it.

The methods differ only in how they choose Δθ.

1. **Jacobian transpose**: Δθ = α Jᵀe. Cheap, never inverts anything, and always moves downhill, but it needs a step size α and converges slowly. Buss's survey gives the step that is optimal along that direction, α = (e · JJᵀe) / |JJᵀe|², which the listing uses.
2. **Pseudoinverse**: Δθ = J⁺e, the smallest joint change that produces exactly e in the linearised model. Fast when the chain is well conditioned and violent near a **singularity**, where the chain is straight or the target is out of reach and J loses rank: J⁺ divides by near-zero singular values.
3. **Damped least squares (DLS)**: Δθ = Jᵀ(JJᵀ + λ²I)⁻¹e. It minimises |JΔθ − e|² + λ²|Δθ|²: reach the target, but pay for large joint motion. Away from singularities it behaves like the pseudoinverse; near them the λ² term caps the step. λ is the one control you tune.

All three also clamp e to a maximum length per iteration (here 10 cm), because the linear model is only good for small steps.

### Measuring the three methods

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

### Shaping the pose in the null space

A redundant chain has directions in joint space that do not move the end effector at all. They form the **null space** of J, and the projector N = I − J⁺J maps any joint change into it. Adding a projected secondary motion changes the pose without changing the reach:

```latex
\Delta\theta = J^{+} e + (I - J^{+} J)\, z
```

The listing uses z = −0.1 θ, a gentle pull of every joint back toward its rest angle. The hand still reaches the target (error 0.12 mm, within the iteration budget) while the total squared joint angle drops from 2.11 to 1.42 rad²: the same reach with a less contorted spine. In a production rig, z encodes the animator's taste: keep the elbow down, keep the spine upright, stay near the last pose to avoid popping, stay away from joint limits.

### Strict priorities

Real full-body problems have several targets that compete: both hands on a rifle, both feet planted, the head looking at a point, the centre of mass over the feet. Stacking every target into one tall Jacobian and solving it with DLS treats them as equally important, so when they conflict, all of them miss a little. That is rarely what an animator wants. A planted foot that slides by 2 cm is a visible error; a chest that is 2 cm off its ideal lean is not.

**Prioritised IK** solves the most important task first, then solves the next task only inside the null space of the first, so it can never disturb it:

```latex
\Delta\theta = J_1^{+} e_1 + (J_2 N_1)^{+}\,(e_2 - J_2 J_1^{+} e_1), \qquad N_1 = I - J_1^{+} J_1
```

The recursion extends to any number of levels; Baerlocher and Boulic's architecture for an arbitrary number of strict priority levels is the standard reference. In the listing's last test the hand target and the chest target are 0.86 m apart while the arm is only 0.68 m long, so they cannot both be met. Stacked, the hand misses by 21 cm and the chest by 1 cm: the solver has given the conflict to the hand. Prioritised, the hand is exact and the chest absorbs the whole conflict, missing by 18 cm. That is the behaviour a rig needs: contacts first, style second.

A note on what happened while writing this chapter. The first version of the prioritised solver built N₁ from the *damped* inverse of J₁. The damped inverse is not an exact projector: a damped "null space" leaks motion back into the first task. With small damping in the second task the leak was large enough to invert the priorities, and the hand missed by 20 cm while the chest was exact. Building N₁ from the exact pseudoinverse and damping only the task solutions fixed it. If a prioritised rig ever lets a low-priority goal win, check how the projector is built before anything else.

### Blender's solver, measured headless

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

### In production

- Use analytic two-bone IK for limbs whenever the chain is a limb. Use a numerical solver for spines, tails, tentacles, fingers on props and whole bodies.
- Damp. Expose λ to the rigger, not the animator, and test with targets past full reach.
- Put contacts (feet, hands on props) at the top priority, look-ats and balance below them, and rest-pose or comfort goals in the null space.
- A solver that iterates from the previous frame's pose is temporally coherent but can drift; one that starts from the rest pose every frame is repeatable but can flip between solutions. Animators usually prefer repeatable.
- Joint limits are inequality constraints. The simplest correct approach clamps after each iteration and removes clamped joints from the Jacobian for the next one.

### Exercises

1. **Step size.** For the Jacobian transpose method, show that α = (e · JJᵀe) / |JJᵀe|² minimises |e − αJJᵀe|², the remaining error of the linearised step.
2. **Damping from singular values.** Write J = UΣVᵀ. Show that DLS scales each singular direction by σ/(σ² + λ²) instead of 1/σ. For λ = 0.08, at what σ is the DLS gain largest, and what is it?
3. **Null space check.** In the listing, after the null-space solve, how would you verify numerically that the secondary term changed the pose but not the end effector, independent of the iteration count?
4. **Three priorities.** Extend the prioritised update to three tasks (feet, hand, head look-at). Write the formula for the third level and say which projector it must use.

## Chapter 2. Rigs as dataflow graphs: evaluation, caching and rig performance

An animator judges a rig first by whether it poses well and second, and almost as much, by whether it plays back in real time. A rig that runs at 8 frames per second with the character's face on cannot be animated well, because timing is judged by watching. Rig speed is a design property, not an accident, and it follows from one fact: every rig in every package is a **dataflow graph**. Controls feed constraints, constraints feed bones, bones feed deformers, deformers feed the mesh. Blender calls it the dependency graph (depsgraph); Maya calls it the dependency graph and can evaluate it in parallel; Houdini makes it the user interface.

This chapter builds a small graph evaluator to show the three ideas that decide a rig's cost: **dirty propagation**, which decides how much is recomputed when one control moves; the **critical path**, which decides how much parallel hardware can help; and the cost of individual nodes, measured on Blender's drivers.

### Dirty propagation and pull evaluation

Each node caches its last output. When an animator changes a control, the graph marks that node and everything downstream of it **dirty**. When the viewport needs the mesh, it **pulls**: a node recomputes only if it is dirty, after pulling its own inputs. Nothing upstream of the change and nothing off its path is touched.

```python
"""c02_graph.py: a rig as a dataflow graph with dirty propagation and levels."""
import random
from collections import defaultdict


class Graph:
    def __init__(self):
        self.inputs = defaultdict(list)    # node -> nodes it reads
        self.outputs = defaultdict(list)   # node -> nodes that read it
        self.cache, self.dirty, self.evals = {}, set(), 0

    def add(self, node, *ins):
        self.inputs[node] = list(ins)
        for i in ins:
            self.outputs[i].append(node)
        self.dirty.add(node)

    def touch(self, node):
        """An animator changed `node`: mark it and everything downstream dirty."""
        stack = [node]
        while stack:
            n = stack.pop()
            if n not in self.dirty:
                self.dirty.add(n); stack.extend(self.outputs[n])
        self.dirty.add(node)

    def pull(self, node):
        if node in self.dirty or node not in self.cache:
            vals = [self.pull(i) for i in self.inputs[node]]
            self.cache[node] = hash((node, *vals)) & 0xFFFF
            self.dirty.discard(node); self.evals += 1
        return self.cache[node]

    def levels(self):
        depth = {}
        def d(n):
            if n not in depth:
                depth[n] = 1 + max((d(i) for i in self.inputs[n]), default=-1)
            return depth[n]
        for n in list(self.inputs):
            d(n)
        return depth


# A body rig: root -> spine chain -> neck/head and two arms, two legs, a face.
g = Graph()
g.add("root")
prev = "root"
for i in range(4):
    g.add(f"spine{i}", prev); prev = f"spine{i}"
g.add("neck", "spine3"); g.add("head", "neck")
for side in "LR":
    g.add(f"clav{side}", "spine3"); g.add(f"arm_ctl{side}")
    g.add(f"armIK{side}", f"clav{side}", f"arm_ctl{side}")
    for f in range(5):
        g.add(f"finger{f}{side}", f"armIK{side}")
    g.add(f"leg_ctl{side}")
    g.add(f"legIK{side}", "root", f"leg_ctl{side}")
for k in range(60):                                  # 60 face controls feed shapes
    g.add(f"face{k}", "head")
deformers = ["skin_body", "skin_face", "corrective"]
g.add("skin_body", *[n for n in list(g.inputs) if not n.startswith("face")])
g.add("skin_face", *[f"face{k}" for k in range(60)])
g.add("corrective", "armIKL", "armIKR", "spine3")
g.add("mesh", *deformers)

g.pull("mesh"); full = g.evals
print(f"nodes: {len(g.inputs)}, full evaluation: {full} node evaluations")
for ctl in ("arm_ctlL", "face7", "root"):
    g.evals = 0; g.touch(ctl); g.pull("mesh")
    print(f"drag {ctl:9s}: {g.evals:3d} evaluations ({100 * g.evals / full:4.1f}% of full)")

depth = g.levels()
width = defaultdict(int)
for n, dlev in depth.items():
    width[dlev] += 1
crit = max(depth.values()) + 1
print(f"critical path: {crit} levels; widest level: {max(width.values())} nodes")
for threads in (1, 4, 8):
    steps = sum(-(-w // threads) for w in width.values())
    print(f"{threads} threads: {steps} steps, ideal speed-up {full / steps:.2f}x")
```
```text
nodes: 91, full evaluation: 91 node evaluations
drag arm_ctlL :  10 evaluations (11.0% of full)
drag face7    :   3 evaluations ( 3.3% of full)
drag root     :  87 evaluations (95.6% of full)
critical path: 10 levels; widest level: 71 nodes
1 threads: 91 steps, ideal speed-up 1.00x
4 threads: 28 steps, ideal speed-up 3.25x
8 threads: 18 steps, ideal speed-up 5.06x
```

The toy body rig has 91 nodes. Dragging the left arm control recomputes 10 of them, 11% of the rig: the arm's IK, five fingers, the corrective node, the body skin and the mesh. Dragging a face control recomputes three. Dragging the root recomputes almost everything, because everything hangs from the root. Three practical rules follow.

1. **Keep the face off the body's path.** In the toy rig the 60 face controls depend only on the head, and the face skin is a separate deformer, so posing the face never re-skins the body. Rigs that route face controls through a body-wide deformer, or that put a whole-body corrective after a face blend, throw this away.
2. **Avoid wide fan-in nodes.** The body skin reads 28 inputs, so almost any change dirties it. That is unavoidable for skinning, but a custom node that reads "all controls" for convenience makes every edit a full evaluation.
3. **Animators feel the edit path, not the playback path.** During playback every animated control changes every frame, so caching helps little; during posing, caching is everything. Profile both.

### The critical path and parallel evaluation

Nodes whose inputs are all ready can run at the same time. The graph's **levels** (depth from the roots) give an upper bound on what parallel hardware can do: no evaluation can finish in fewer steps than the longest chain of dependencies, the **critical path**. The toy rig's critical path is 10 levels and its widest level 71 nodes, so four threads could give at most 3.25× and eight threads 5.06×. A rig built as one long chain (a spine of 20 constraint-driven bones, each depending on the last) has a critical path as long as the chain and gains nothing from more cores, however many the machine has. When a rig feels slow on a fast machine, look for long serial chains first: a spline-IK spine followed by a twist chain followed by a stretch chain is three serial chains in a row.

### What a driver costs

Drivers are the glue of rigs: a jaw control that opens a shape key, a forearm twist bone that follows the wrist. Blender's manual describes a **Simple Expressions** subset of Python that Blender evaluates directly, without the Python interpreter: arithmetic, comparisons, the ternary operator, `min`, `max`, trigonometric and exponential functions, `lerp`, `clamp`, `smoothstep` and the `frame` global. Anything else runs through Python, and Blender shows a "Slow Python expression" warning. The listing measures the difference on 200 drivers that compute the same thing.

```python
"""c02_blender_drivers.py: what a driver costs per frame in Blender.

200 empties each get a Z-location driver reading one control. The same
maths is written three ways: a simple expression Blender evaluates without
Python, the same expression forced through Python by a function call, and
a Copy Location constraint plus nothing to compute.
"""
import time
import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
ctl = bpy.data.objects.new("Ctl", None)
scene.collection.objects.link(ctl)
ctl.animation_data_create()
act = bpy.data.actions.new("CtlAction")
ctl.animation_data.action = act
ctl.location = (0, 0, 0); ctl.keyframe_insert("location", index=2, frame=1)
ctl.location = (0, 0, 2); ctl.keyframe_insert("location", index=2, frame=100)
bpy.app.driver_namespace["lerp_scale"] = lambda v, k: v * k


def build(kind, n=200):
    objs = []
    for i in range(n):
        o = bpy.data.objects.new(f"{kind}{i}", None)
        scene.collection.objects.link(o)
        if kind == "constraint":
            c = o.constraints.new('COPY_LOCATION'); c.target = ctl
        else:
            fc = o.driver_add("location", 2)
            d = fc.driver
            d.type = 'SCRIPTED'
            v = d.variables.new(); v.name = "z"
            v.targets[0].id = ctl; v.targets[0].data_path = "location.z"
            d.expression = "z * 0.5 + 0.1" if kind == "simple" else "lerp_scale(z, 0.5) + 0.1"
        objs.append(o)
    return objs


def time_frames(frames=100):
    t0 = time.perf_counter()
    for f in range(1, frames + 1):
        scene.frame_set(f)
    return (time.perf_counter() - t0) / frames * 1000


base = time_frames()
print(f"empty scene: {base:.3f} ms per frame")
for kind in ("simple", "python", "constraint"):
    objs = build(kind)
    ms = time_frames()
    o = objs[0]
    simple = getattr(o.animation_data.drivers[0].driver, "is_simple_expression", None) if kind != "constraint" else None
    print(f"{kind:10s}: {ms:.3f} ms per frame, last value z={o.matrix_world.translation.z:.3f}"
          + (f", simple expression: {simple}" if simple is not None else ""))
    for o in objs:
        bpy.data.objects.remove(o)
```
```text
empty scene: 0.014 ms per frame
simple    : 0.770 ms per frame, last value z=1.100, simple expression: True
python    : 11.183 ms per frame, last value z=1.100, simple expression: False
constraint: 0.530 ms per frame, last value z=2.000
```

All three versions produce the same value. The simple expression costs 0.77 ms per frame for 200 drivers. The same maths routed through a one-line Python function costs 11.2 ms, about 14.5 times as much; that alone would drop a 30 frames per second rig to below 25. A Copy Location constraint doing comparable work costs 0.53 ms. The `is_simple_expression` property on the driver tells you which path Blender chose, so a rig validation script can list every slow driver in a file. The manual also notes that simple expressions run even when Python script execution is disabled, which matters when you open rigs from someone you do not know.

### Measuring a real rig

The same headless pattern measures any production rig:

1. Open the file with the `bpy` module or `blender --background`.
2. Time `scene.frame_set()` over the shot's frame range, several times, discarding the first pass (it fills caches).
3. Turn off one deformer or one group of constraints at a time and time again. The difference is that part's cost.
4. Keep the numbers in the rig's test suite (*Expert*, Chapter 14) so a change that makes the rig 20% slower fails review.

Interactive profilers, such as Maya's Profiler, show the same information node by node. The headless measurement is still the one to trust for regression tests, because it runs on every change.

### In production

- Prefer constraints and simple-expression drivers. Keep Python drivers for the few places that need them.
- Split deformers so independent regions (face, hands, body) are separate nodes with separate inputs.
- Shorten serial chains; where a chain is long by nature (a spline spine), make sure nothing else waits on it unnecessarily.
- Cache heavy deformers that do not need to be interactive (cloth, muscles) and let animators work on a proxy (*Advanced*, Chapter 14).
- Measure before optimising. A rig's cost is usually concentrated in two or three nodes.

### Exercises

1. **Dirty sets.** In the toy rig, which nodes are recomputed when `arm_ctlL` and `face7` are both changed before one pull? Is the count the sum of the two separate counts? Why or why not?
2. **Critical path of a chain.** A rig has a 12-bone spine where each bone's constraint reads the bone before it, plus 40 independent face nodes hanging from the last spine bone. What is the best possible speed-up on 8 threads, using the level argument in this chapter?
3. **Simple or not.** Which of these driver expressions are in Blender's simple subset: `clamp(var * 2, 0, 1)`, `var ** 2`, `sin(frame / 10) * 0.2`, `max(a, b) if c > 0 else 0`, `math.sin(var)`?
4. **A budget.** A character must evaluate in 8 ms for 120 frames per second playback of a two-character scene on one machine. Using the driver timings above, how many Python drivers could the rig afford if nothing else cost anything? What does that tell you?

# Part II. Deformation from first principles

## Chapter 3. Automatic skin weights: heat, harmonic and bounded biharmonic weights

Weight painting is the slowest part of rigging and the part most often redone. Every package offers an automatic first pass: Blender's **With Automatic Weights**, Maya's geodesic voxel binding, and the automatic rigging of services that rig an uploaded character in seconds. This chapter builds the two classic methods from the equations up. **Bone heat** treats each bone as a heat source on the surface and lets the heat diffuse. **Bounded biharmonic weights** choose the smoothest weights that stay between 0 and 1. Both rest on one operator, the **cotangent Laplacian**, so the chapter starts there.

### The operator underneath: the cotangent Laplacian

For a function w defined at the vertices of a triangle mesh, the discrete Laplacian at vertex i is a weighted sum of differences to its neighbours:

```latex
(Lw)_i = \sum_{j \in N(i)} \tfrac{1}{2}\,(\cot\alpha_{ij} + \cot\beta_{ij})\,(w_j - w_i)
```

where α and β are the two angles opposite the edge ij. These **cotangent weights** make the operator respect the geometry: a long thin triangle does not count the same as a fat one, and refining the mesh does not change the answer much. Divide by the vertex area A (a third of the area of the triangles around it) and you get the Laplace–Beltrami operator Δ = A⁻¹L, the surface version of the second derivative. `cotan_laplacian` in `mcommon.py` (Appendix C) builds L as a sparse matrix and returns the areas; this chapter and Chapters 5, 6 and 7 all use it.

Two properties matter for weights. A function with Δw = 0 is **harmonic**: each value is a weighted average of its neighbours, so it has no bumps and no maxima inside the region. And minimising the energy ∫|Δw|² gives a **biharmonic** function, which is smoother still: its slope as well as its value varies gently.

### Bone heat

Baran and Popović's 2007 paper on automatic rigging introduced the method most packages still use. Treat the character's surface as a thin conductor; put each bone at a fixed temperature; let heat flow until it settles. The weight of bone i is the temperature it produces. At equilibrium:

```latex
-\Delta w^{i} + H w^{i} = H p^{i}
```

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

### Harmonic and biharmonic weights, and why bounds matter

Heat diffusion is one way to get smooth weights. A more general idea: give each **handle** (a bone, a point, a cage vertex) a weight of 1 at itself and 0 at the other handles, and fill in everything else as smoothly as possible. "As smoothly as possible" can mean harmonic (minimise ∫|∇w|²) or biharmonic (minimise ∫|Δw|²). With the discrete operators:

```latex
\min_w \; w^{\top} L\, w \quad\text{(harmonic)} \qquad\qquad \min_w \; w^{\top} L A^{-1} L\, w \quad\text{(biharmonic)}
```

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

### What automatic weights cannot know

All of these methods see only geometry. They do not know that the shoulder needs more influence from the chest than the geometry suggests, that a belt should move with the hips, or that the rigger wants a sharper elbow than the smoothest solution. Use them as a start:

1. Bind automatically.
2. Pose the character through a range-of-motion animation (*Advanced*, Chapter 5).
3. Fix weights only where a pose looks wrong, in that pose.
4. Add correctives (Chapter 8 and *Advanced*, Chapter 5) for what weights alone cannot do.

### In production

- Clean mesh topology matters more than the algorithm: non-manifold edges, disconnected pieces and intersecting parts break heat diffusion. Blender reports a "Bone Heat Weighting: failed to find solution" warning for exactly these meshes.
- Separate meshes (eyes, teeth, buttons) should not be heat-weighted on their own; bind them rigidly to one bone or transfer weights from the body.
- For game rigs, limit influences per vertex (usually 4 or 8) and renormalise after the automatic pass.

### Exercises

1. **Rows sum to one.** Show that if every bone's heat equation uses the same matrix (−Δ + H) and the right-hand sides Hp^i sum to H·1 over all bones, then the weights sum to 1 at every vertex, so the explicit normalisation in the listing is only a safeguard.
2. **The constant c.** The Pinocchio paper uses c = 1 and notes that c ≈ 0.22 gives transitions similar to a volumetric solution. Predict the effect on the weight of B1 at z = 0.15 m if c is lowered from 1 to 0.22, and explain why.
3. **Negative weights.** A vertex has biharmonic weights (−0.1, 1.1) on two bones with skinning matrices S₀ = identity and S₁ = a translation of 10 cm along x. Where does the vertex move, compared with a vertex with weights (0, 1)?
4. **Cost.** A 50,000-vertex character has 70 bones. Bone heat factors one sparse matrix and does one solve per bone. Bounded biharmonic weights solve a constrained problem per bone. Which part of each method grows with the number of bones, and why is bone heat usually faster?

## Chapter 4. Learning a rig from animation: skinning decomposition

Some of the best-looking deformation in a production has no rig behind it at all: a cloth simulation, a muscle and fat simulation, a sculpted blend-shape sequence, a scanned performance. Film can play these back as vertex caches. A game usually cannot, because a vertex cache for a 20,000-vertex character costs 60,000 numbers per frame, and engines are built to play skeletons. **Skinning decomposition** bridges the gap. Given any mesh animation, it finds a small set of bones, their transforms on every frame and a set of skin weights, such that linear blend skinning (LBS) reproduces the animation as closely as possible. The output is an ordinary skinned mesh that any engine can play.

The method this chapter builds is Le and Deng's **Smooth Skinning Decomposition with Rigid Bones** (SSDR, SIGGRAPH Asia 2012), the basis of several production tools, including Dem Bones, an open-source (BSD 3-Clause) library from Electronic Arts' SEED team written by the paper's first author. It recovers bones that are rigid (rotation plus translation, no scale or shear, so they behave like a real skeleton) and weights that are sparse and convex (non-negative, summing to one, few influences per vertex), which is what an engine expects.

### The problem

The input is a rest mesh with vertices pᵢ and its positions vᵢᵗ on frames t = 1…T. The unknowns are K bone transforms (Rₖᵗ, tₖᵗ) per frame and weights wᵢₖ. We want

```latex
\min \sum_{t}\sum_{i} \Big\| v_i^{t} - \sum_{k} w_{ik}\,(R_k^{t} p_i + t_k^{t}) \Big\|^2
\quad\text{s.t. } w_{ik} \ge 0,\; \sum_k w_{ik} = 1,\; |\{k : w_{ik} > 0\}| \le 4,\; R_k^{t} \text{ a rotation}
```

That is a hard, non-convex problem as a whole, but it splits into two easy ones, so SSDR alternates between them.

**Weights with bones fixed.** For one vertex, the unknowns are its K weights, and the residual is linear in them: stack the K candidate positions Rₖᵗpᵢ + tₖᵗ over all frames as the columns of a 3T × K matrix. Non-negative least squares (NNLS) handles w ≥ 0; a heavily weighted extra row handles the sum. If more than four weights come out non-zero, keep the four largest and solve again. Each vertex is independent, so this step is embarrassingly parallel.

**Bones with weights fixed.** For one bone on one frame, hold all other bones fixed and subtract their contribution from each vertex. What remains is a weighted rigid fitting problem: find the rotation and translation that best map the rest points to the residual targets, with each point weighted by its skin weight. The solution is the classic **Kabsch** (orthogonal Procrustes) method: centre both point sets, take the SVD of their cross-covariance, and the rotation is VUᵀ with a sign fix that rules out reflections. Appendix B gives the weighted version used here.

**Initialisation.** Alternation finds a local minimum, so where it starts matters. The listing clusters vertices by their whole trajectories with a few rounds of k-means (vertices that move together belong to the same bone), fits one rigid transform per cluster and frame, and starts with every vertex fully weighted to its cluster.

### A test the method has to work for

The test animation is a three-bone tube bending through 40 frames, with one addition that LBS cannot represent: a muscle bulge on the middle bone that swells as it bends, up to 60% wider. A perfect three-bone decomposition is impossible, so the question is what extra bones buy.

```python
"""c04_ssdr.py: skinning decomposition. Fit bones and weights to a mesh
animation that has no skeleton (here: a bending tube with a muscle bulge)."""
import numpy as np
from scipy.optimize import nnls
from mcommon import tube, chain_fk, lbs, smooth_weights

rng = np.random.default_rng(7)
P, Fc = tube(radius=0.08, length=0.9, rings=25, segs=12)
NV, T = len(P), 40
W0 = smooth_weights(P, 3, 0.3)

# Ground truth: 3-bone LBS plus a bulge on the middle bone that grows with the bend.
frames = []
for t in range(T):
    ang = np.radians([25 * np.sin(0.2 * t), 70 * max(0, np.sin(0.15 * t)), 30 * np.sin(0.27 * t + 1)])
    world, rest = chain_fk(ang, 0.3)
    bulge = 1 + 0.6 * (ang[1] / np.radians(70)) * np.exp(-((P[:, 2] - 0.45) / 0.07) ** 2)
    Q = P.copy(); Q[:, :2] *= bulge[:, None]
    frames.append(lbs(Q, W0, world, rest))
X = np.stack(frames)                               # T x NV x 3


def kabsch(Pw, Qw):
    U, _, Vt = np.linalg.svd(Qw.T @ Pw)
    D = np.diag([1, 1, np.sign(np.linalg.det(U @ Vt))])
    return U @ D @ Vt


def fit(K, iters=12, max_inf=4):
    # Initialise: cluster vertices by their trajectories (a few k-means steps).
    traj = X.transpose(1, 0, 2).reshape(NV, -1)
    C = traj[rng.choice(NV, K, replace=False)]
    for _ in range(20):
        lab = ((traj[:, None] - C[None]) ** 2).sum(-1).argmin(1)
        C = np.stack([traj[lab == k].mean(0) if np.any(lab == k) else C[k] for k in range(K)])
    W = np.eye(K)[lab]
    R = np.tile(np.eye(3), (T, K, 1, 1)); t = np.zeros((T, K, 3))
    hist = []
    for it in range(iters):
        # Bone update: weighted Procrustes for each bone, others held fixed.
        for f in range(T):
            for k in range(K):
                w = W[:, k]
                if w.sum() < 1e-6: continue
                others = sum(W[:, j:j + 1] * (P @ R[f, j].T + t[f, j]) for j in range(K) if j != k)
                q = X[f] - others
                ps = (w[:, None] ** 2 * P).sum(0) / (w ** 2).sum()
                qs = (w[:, None] * q).sum(0) / (w ** 2).sum()
                R[f, k] = kabsch(w[:, None] * (P - ps), q - w[:, None] * qs)
                t[f, k] = qs - R[f, k] @ ps
        # Weight update: non-negative least squares per vertex, sum-to-one as a stiff row.
        for i in range(NV):
            A = np.stack([(R[:, k] @ P[i]) + t[:, k] for k in range(K)], -1).reshape(-1, K)
            b = X[:, i].reshape(-1)
            A2 = np.vstack([A, 1000 * np.ones(K)]); b2 = np.r_[b, 1000]
            w, _ = nnls(A2, b2)
            if (w > 0).sum() > max_inf:            # keep the largest influences, refit
                keep = np.argsort(w)[-max_inf:]
                w = np.zeros(K); w[keep], _ = nnls(A2[:, keep], b2)
            W[i] = w / w.sum()
        Y = np.einsum('vk,fkvj->fvj', W, np.einsum('fkij,vj->fkvi', R, P) + t[:, :, None])
        hist.append(np.sqrt(((Y - X) ** 2).sum(-1).mean()) * 1000)
    return hist, W


print(f"mesh: {NV} vertices, {T} frames; storing every vertex costs {NV * 3 * T} floats")
for K in (3, 6, 10):
    hist, W = fit(K)
    print(f"K={K:2d}: RMS error mm by iteration " + " ".join(f"{h:.2f}" for h in hist[::3])
          + f" -> {hist[-1]:.2f}; storage {K * 12 * T + NV * 8} floats "
          f"(max {int((W > 1e-6).sum(1).max())} influences per vertex)")
```
```text
mesh: 302 vertices, 40 frames; storing every vertex costs 36240 floats
K= 3: RMS error mm by iteration 7.23 6.25 6.16 6.13 -> 6.12; storage 3856 floats (max 3 influences per vertex)
K= 6: RMS error mm by iteration 6.49 2.83 0.80 0.53 -> 0.44; storage 5296 floats (max 4 influences per vertex)
K=10: RMS error mm by iteration 4.50 1.63 1.10 1.04 -> 1.03; storage 7216 floats (max 4 influences per vertex)
```

With three bones the error stops at 6.1 mm RMS: the skeleton is recovered, but the bulge is not, because three rigid bones cannot make a cross-section grow. With six bones the error falls to 0.44 mm. The decomposition has invented bones whose only job is the bulge: bones that slide outward as the elbow bends, with weights concentrated on the muscle. Nobody told it where the muscle was. Storage falls from 36,240 numbers for the raw cache to 5,296 (ten 3 × 4 matrices per frame plus four weight/index pairs per vertex), and the saving grows with the length of the animation, because the per-frame cost is per bone, not per vertex.

With ten bones the result is *worse* than with six: 1.03 mm. More bones can never make the best possible fit worse, so this is not the method's limit; it is the alternation stopping in a poorer local minimum from a worse start. In practice you run the decomposition from several initialisations and keep the best, or grow the bone count gradually, splitting the bone with the largest error, as the SSDR paper does. Exercise 2 asks you to try it.

### Where it is used

- **Simulation to game.** Bake cloth, flesh or hair simulation into a few dozen extra bones so an engine plays it with ordinary skinning. Skirts, capes, long coats and jiggle on large creatures are common cases.
- **Blend shapes to bones.** Facial animation from a blend-shape rig can be decomposed into face bones for platforms with a tight morph-target budget.
- **Rigging from scans.** A captured performance (a 4D scan) can be decomposed into a first-pass rig and weights for a technical artist to clean up.

Three cautions apply. The bones are not anatomical: they move only where the data moved, and they cannot be posed beyond the training animation. The decomposition fits only the frames it saw, so include extreme poses. And because the bones are rigid and the weights convex, sharp folds in cloth will be smoothed; for that, keep more bones near the folds or pair the decomposition with a learned corrective (Chapter 8).

### In production

- Fix the bone count from the engine budget, then measure the error, not the other way round.
- Decompose against a hierarchy if the engine needs one: give each helper bone a parent in the real skeleton and solve for its local transform.
- Measure error where it shows: silhouette and contact regions matter more than the RMS over the whole mesh.

### Exercises

1. **Why rigid?** If bone transforms were allowed to be any affine map (12 numbers instead of 6), the fit would be better. Give two reasons why game pipelines still prefer rigid bones.
2. **Restarts.** Modify `fit` to run five different random seeds for K = 10 and keep the lowest final error. What do you expect the best error to be compared with K = 6, and why?
3. **The sum-to-one row.** The listing enforces Σw = 1 with a row weighted by 1,000. What goes wrong if that weight is 1? What goes wrong if it is 10⁹?
4. **Storage.** A 20,000-vertex cape is simulated for 3,000 frames. Compare the storage of a full vertex cache (floats) with a decomposition into 40 bones with four influences per vertex.

## Chapter 5. Delta Mush: smoothing a deformation while keeping its detail

*Advanced 3D Animation* (Chapter 5) introduced Delta Mush as a deformer that hides weight-painting noise and skinning artefacts with little work. This chapter builds it, because the method is short, because it shows a pattern you will meet again (do the cheap thing, then repair it in a coordinate system that travels with the surface), and because the measurement shows the one setting that decides whether it works: how far the smoothing reaches.

Delta Mush was presented by Mancewicz, Derksen and Wilson at SIGGRAPH 2014 and quickly became standard on film characters. Maya ships it as the Delta Mush deformer. Blender's equivalent is the **Smooth Corrective** modifier (`CORRECTIVE_SMOOTH` in Python, still listed as Corrective Smooth in older versions), which the manual describes as reducing highly distorted areas by smoothing, typically after an Armature modifier.

### The method

Delta Mush needs only the rest mesh and the deformed mesh (usually the output of LBS):

1. **Smooth the rest mesh.** Apply n passes of Laplacian smoothing: move each vertex halfway toward the average of its neighbours. The smoothed rest mesh Rₛ has lost its detail.
2. **Record the detail as deltas in local frames.** At each vertex, the detail is δᵢ = pᵢ − Rₛ,ᵢ. Express it in a frame attached to the smoothed surface at that vertex: the normal, a tangent toward a fixed neighbour, and their cross product. In local coordinates the delta no longer depends on where the surface is or how it is oriented.
3. **Smooth the deformed mesh** with the same n passes. This removes the deformation's artefacts, along with the detail.
4. **Add the detail back.** Build the same local frame on the smoothed deformed surface and rotate each stored delta into it.

```latex
x_i = D_{s,i} + F_i(D_s)\, F_i(R_s)^{\top} (p_i - R_{s,i})
```

where F(·) is the 3 × 3 frame matrix. At rest, D = R, so Dₛ = Rₛ and the formula returns the rest mesh exactly: the listing measures a reconstruction error of 3 × 10⁻¹⁷ m. Away from rest, the smoothing averages away creases and collapses, and the deltas bring back wrinkles, edges and surface detail, carried along by the local frames.

### What it fixes, and the setting that matters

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

### Costs and the game problem

Delta Mush is local, simple and stable, but it is expensive: each pass touches every vertex and its neighbours, and a dense character needs tens of passes. On film that is acceptable. A game engine usually cannot afford it at runtime, and there are two standard answers:

1. **Bake it.** Store what Delta Mush adds at key poses as corrective shapes driven by the pose, or fit them with a learned model (Chapter 8). Chapter 16 builds exactly this baker as a Blender extension.
2. **Make it direct.** Le and Lewis's **Direct Delta Mush** (SIGGRAPH 2019) replaces the iterative smoothing with a direct, skinning-like computation whose cost is in the range of earlier weight-blending methods, and its variants trade a little quality for less computation and storage. It was designed for exactly the real-time case.

### In production

- Put Delta Mush after the skinning and before any detail deformers such as wrinkle maps.
- Paint its strength: full on joints, off on areas that must stay crisp, such as the edges of armour or fingernails.
- Recheck the pass count after any change in mesh density.
- Test on twist and bend separately; they want different amounts of smoothing.

### Exercises

1. **Exact at rest.** Show from the formula that Delta Mush reproduces the rest mesh exactly whatever the pass count, provided the frame construction is the same function on both meshes.
2. **Reach of smoothing.** Smoothing by moving halfway to the neighbour average n times is similar to diffusing for a time proportional to n. If the smoothing distance grows like √n times the edge length h, roughly how many passes reach 10 cm on a mesh with 2.5 cm edges? Compare with the listing's results.
3. **Frame choice.** The listing builds each tangent toward the vertex's first neighbour. What would go wrong if the tangent were built from a fixed world axis instead, for example the cross product of the normal with world X?
4. **Volume.** Blender's modifier has a Scale setting described as compensating for volume loss. When does Delta Mush lose volume, and why is a single scale only a partial fix?

## Chapter 6. As-rigid-as-possible deformation

Skinning moves vertices with bones. Sometimes there is no bone to move: a sculptor wants to drag the tip of a tail and have the whole tail follow naturally, a layout artist wants to bend a prop to fit a set, a rigger wants to pose a character quickly before it has a skeleton, or a pipeline needs to transfer a sculpted correction from one pose to another. What everyone wants in those cases is for the surface to behave like a material: parts that are not asked to change should keep their shape, and only bend and twist, never stretch or shrink unless they must.

**As-rigid-as-possible** (ARAP) deformation, published by Sorkine and Alexa in 2007, turns that wish into an energy and gives a fast way to minimise it. It is the basis of shape-manipulation tools in modelling and posing software, of 2D puppet tools, and of many solvers in later chapters, which use its "local step, global step" structure.

### Why plain Laplacian editing is not enough

A simpler idea came first. Every vertex has a **Laplacian coordinate**, δᵢ = Σⱼ wᵢⱼ(pᵢ − pⱼ), the vector from a weighted average of its neighbours to the vertex itself. It encodes local shape: how the surface bulges at that point. **Laplacian editing** pins a few handle vertices and solves for the positions that keep every δ as close as possible to its rest value. It is one linear solve, and it does carry detail along. Its flaw is that the δ vectors keep their rest *orientation*. Bend a tube by 90° and every Laplacian coordinate still points the way it did in the straight tube, so the surface can only satisfy them by distorting: it shrinks, shears and flattens.

### The ARAP energy

ARAP allows every vertex its own rotation Rᵢ and asks each one-ring of edges to be a rotated copy of its rest shape:

```latex
E(p', R) = \sum_i \sum_{j \in N(i)} w_{ij}\,\big\| (p'_i - p'_j) - R_i\,(p_i - p_j) \big\|^2
```

with cotangent weights wᵢⱼ. If the rotations were known, the best positions would come from one linear solve. If the positions were known, the best rotation for each vertex would come from a 3 × 3 SVD. So the method alternates:

1. **Local step.** For each vertex, form Sᵢ = Σⱼ wᵢⱼ (pᵢ − pⱼ)(p′ᵢ − p′ⱼ)ᵀ, take its SVD Sᵢ = UΣVᵀ and set Rᵢ = VUᵀ, flipping the sign of the column for the smallest singular value if the determinant is negative (a reflection is not a rotation).
2. **Global step.** Solve L p′ = b with bᵢ = Σⱼ (wᵢⱼ / 2)(Rᵢ + Rⱼ)(pᵢ − pⱼ), keeping the handle vertices fixed.

Each step can only lower the energy, so the energy decreases monotonically. The matrix L in the global step depends only on the rest mesh and the set of handles, never on the current pose, so it is factored once and every iteration costs one back-substitution per coordinate. That property is the reason ARAP is fast, and Chapter 9 uses the same idea for simulation.

### Measuring it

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

### Uses in animation

- **Posing without a rig.** Drag points on a character to rough out a pose or a layout, and ARAP keeps the limbs from collapsing. Combined with a skeleton, ARAP can take LBS as its start and repair it.
- **Sculpt transfer.** A modeller sculpts a correction in one pose. To reuse it in a neighbouring pose, deform the sculpt with ARAP from the rest shape toward the new pose, so the correction bends with the surface instead of sliding.
- **Shape-aware handles.** Combined with the bounded biharmonic weights of Chapter 3, ARAP can drive smooth, local deformations from a handful of points, which is how many 2D puppet tools work.
- **Simulation.** The ARAP energy, applied to tetrahedra instead of one-rings, is an elastic material energy. Chapter 9 shows how projective dynamics uses it.

### In production

- Pin enough vertices: a handle that is a single vertex lets the region around it spin freely, because rotating a single point costs nothing.
- Use the area-aware cotangent weights. Uniform weights make the result depend on the mesh's triangulation.
- If the cotangent weights go negative (very obtuse triangles), clamp them to zero or remesh, or the global matrix can lose definiteness.
- Factor once, iterate many times. Refactor only when the set of pinned vertices changes.

### Exercises

1. **The rotation step.** Show that for fixed positions, minimising one vertex's term of the energy over rotations Rᵢ is the same as maximising trace(Rᵢ Sᵢᵀ), and that Rᵢ = VUᵀ achieves it, with Sᵢ = UΣVᵀ.
2. **Why monotone?** Explain in two sentences why neither the local step nor the global step can increase the energy.
3. **Stretch you cannot avoid.** A tube of radius r is bent into an arc of centre-line radius ρ. Show that the outer surface is stretched by r/ρ and the inner surface compressed by the same amount. Evaluate for the listing's r = 0.1 m and ρ = 2/π m.
4. **Interactive budget.** An interactive posing tool must respond within 16 ms. If one iteration on a 20,000-vertex mesh takes 4 ms after factorisation, how would you schedule iterations across frames while the user drags a handle?

## Chapter 7. Cage deformers: mean value and harmonic coordinates

A **cage** is a coarse closed mesh around a detailed one. Move the cage's few vertices and the detailed mesh inside follows smoothly. Riggers use cages for broad, soft deformations that bones do badly: the squash and stretch of a cartoon body, the bulge of a belly, the fleshy shape of a cheek, a layer between a simple skeleton rig and a dense character so that the dense mesh never needs weights at all. Blender offers the **Mesh Deform** modifier, whose manual links Joshi, Meyer, DeRose, Green and Sanocki's *Harmonic Coordinates for Character Articulation* (Pixar, SIGGRAPH 2007) as its original paper, and the **Surface Deform** modifier for binding to a surface rather than a closed volume.

Everything about a cage deformer comes down to one choice: the **coordinates** that express each interior point as a weighted combination of cage vertices,

```latex
x = \sum_k w_k(x)\, c_k , \qquad \sum_k w_k(x) = 1
```

computed once at bind time. When the cage vertices move to c′ₖ, the point moves to Σ wₖ c′ₖ. Good coordinates need three properties: **linear precision** (Σ wₖcₖ = x exactly, so an unmoved cage leaves the mesh alone), **smoothness**, and, for characters above all, **interior locality**: moving one part of the cage should move only the parts of the mesh that are near it *through the inside of the cage*, not parts that happen to be close in a straight line across empty space.

### Mean value coordinates

Floater's **mean value coordinates** (MVC, *Computer Aided Geometric Design*, 2003) have a closed form. For a point x inside a polygon with vertices cₖ, let αₖ be the angle at x between cₖ and cₖ₊₁ and rₖ = |cₖ − x|:

```latex
w_k \propto \frac{\tan(\alpha_{k-1}/2) + \tan(\alpha_k/2)}{r_k}
```

normalised to sum to one. Ju, Schaefer and Warren extended them to closed triangle meshes in 3D (SIGGRAPH 2005). MVC are cheap, need no solve, and have linear precision. Their weakness, which Ju and colleagues state plainly, is that for points that cannot see the whole cage (outside the cage's "kernel", which happens in any concave shape) the coordinates can be negative. A negative weight means the point moves away from a cage vertex that is pulled toward it, and in a concave cage it means influence leaks straight across gaps.

### Harmonic coordinates

Joshi and colleagues define each coordinate as the solution of Laplace's equation inside the cage, Δwₖ = 0, with wₖ on the cage boundary equal to the "hat" function of vertex k (1 at the vertex, falling linearly to 0 at its neighbours). The maximum principle guarantees that a harmonic function's extreme values are on the boundary, so harmonic coordinates are never negative, and because heat-like diffusion has to travel through the interior, influence does not cross gaps. There is no closed form: you solve Laplace's equation, usually on a voxel grid filling the cage, once per cage vertex, and store the weights. That bind is slow and memory-hungry, which is what Blender's manual warns about.

### Measuring both inside a concave cage

The listing builds a C-shaped cage with two arms 0.3 m apart joined on the left, computes MVC for every interior grid point, and computes harmonic coordinates by solving Laplace's equation on a 2.5 cm grid. It then pulls the outer corner of the top arm up by 0.5 m and measures how far points in the bottom arm move.

```python
"""c07_cages.py: mean value and harmonic coordinates inside a C-shaped cage."""
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla

# A "C": two arms 0.3 apart joined on the left, cage listed counter-clockwise.
cage = np.array([[0, 0], [3, 0], [3, 1], [1, 1], [1, 1.3], [3, 1.3], [3, 2.3], [0, 2.3]], float)
m = len(cage)


def cross2(a, b):
    return a[0] * b[1] - a[1] * b[0]


def contains(points, poly):
    """Even-odd ray casting: True for points strictly inside the polygon."""
    x, y = points[:, 0], points[:, 1]; res = np.zeros(len(points), bool)
    for i in range(len(poly)):
        (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % len(poly)]
        hit = ((y1 > y) != (y2 > y)) & (x < (x2 - x1) * (y - y1) / (y2 - y1 + 1e-300) + x1)
        res ^= hit
    return res


def mvc(x):
    """Floater's mean value coordinates of point x (2D)."""
    d = cage - x; r = np.linalg.norm(d, axis=1)
    ang = np.array([np.arctan2(cross2(d[i], d[(i + 1) % m]), d[i] @ d[(i + 1) % m]) for i in range(m)])
    t = np.tan(ang / 2)
    w = (np.roll(t, 1) + t) / r
    return w / w.sum()


# Harmonic coordinates: solve Laplace's equation on a grid inside the cage, once
# per cage vertex, with that vertex's hat function on the boundary.
h = 0.025
gx, gy = np.meshgrid(np.arange(-0.0375, 3.05, h), np.arange(-0.0375, 2.35, h))  # no node on the cage
pts = np.c_[gx.ravel(), gy.ravel()]
inside = contains(pts, cage)
ny, nx = gx.shape
idx = -np.ones(nx * ny, int); idx[inside] = np.arange(inside.sum())


def boundary_value(p, k):
    """Hat function of cage vertex k at boundary point p (nearest point on the cage)."""
    best, val = 1e9, 0.0
    for i in range(m):
        a, b = cage[i], cage[(i + 1) % m]
        t = np.clip((p - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1)
        dist = np.linalg.norm(p - (a + t * (b - a)))
        if dist < best:
            best = dist
            val = (1 - t) * (i == k) + t * ((i + 1) % m == k)
    return val


rows, cols, vals = [], [], []
rhs = np.zeros((inside.sum(), m))
for g in np.where(inside)[0]:
    r = idx[g]; rows.append(r); cols.append(r); vals.append(4.0)
    for nb in (g - 1, g + 1, g - nx, g + nx):
        if inside[nb]:
            rows.append(r); cols.append(idx[nb]); vals.append(-1.0)
        else:
            rhs[r] += [boundary_value(pts[nb], k) for k in range(m)]
A = sp.csc_matrix((vals, (rows, cols)), shape=(inside.sum(),) * 2)
H = spla.splu(A).solve(rhs)                                  # one column per cage vertex
P_in = pts[inside]
Mv = np.stack([mvc(p) for p in P_in])

for name, Wc in (("mean value", Mv), ("harmonic", H)):
    recon = Wc @ cage
    print(f"{name:10s}: min weight {Wc.min():+.3f}, sum-to-one error {abs(Wc.sum(1) - 1).max():.1e}, "
          f"reproduces points to {np.abs(recon - P_in).max():.3f}")

# Pull the top arm's outer corner (vertex 5) up by 0.5 and watch the bottom arm.
lower = P_in[:, 1] < 0.95
far = lower & (P_in[:, 0] > 2.0)
for name, Wc in (("mean value", Mv), ("harmonic", H)):
    move = 0.5 * np.abs(Wc[:, 5])
    print(f"{name:10s}: bottom arm moves up to {1000 * move[lower].max():5.1f} mm "
          f"(right half of bottom arm: up to {1000 * move[far].max():5.1f} mm)")
```
```text
mean value: min weight -0.267, sum-to-one error 4.4e-16, reproduces points to 0.000
harmonic  : min weight +0.000, sum-to-one error 1.6e-14, reproduces points to 0.012
mean value: bottom arm moves up to  83.9 mm (right half of bottom arm: up to  83.9 mm)
harmonic  : bottom arm moves up to   2.4 mm (right half of bottom arm: up to   0.0 mm)
```

Both sets of coordinates sum to one. MVC reproduce points exactly; harmonic coordinates reproduce them to 1.2 cm, the error of the 2.5 cm grid, which is why production implementations use fine grids or adaptive ones. The decisive numbers are the next ones. MVC go as low as −0.267, and pulling the top arm moves the bottom arm by up to 8.4 cm, all of it in the bottom arm's far right half, which is close to the moved corner across the gap but far from it through the cage. Harmonic coordinates are never negative and move the bottom arm by at most 2.4 mm, and its far right half not at all. On a character, the C is an arm resting against a body, two legs, or the lips of a mouth. With MVC, pulling the upper lip moves the lower lip; with harmonic coordinates it does not. That is the result the Pixar paper was written to achieve.

### The same cage in Blender

The listing extrudes the same C into a 3D cage, puts a dense sheet in the middle of each arm, binds it with Mesh Deform and repeats the test.

```python
"""c07_blender_meshdeform.py: the same C-shaped cage, extruded, driving a mesh
through Blender's Mesh Deform modifier (harmonic coordinates)."""
import numpy as np
import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
C2 = [(0, 0), (3, 0), (3, 1), (1, 1), (1, 1.3), (3, 1.3), (3, 2.3), (0, 2.3)]
m = len(C2)
verts = [(x, y, -0.5) for x, y in C2] + [(x, y, 0.5) for x, y in C2]
faces = [tuple(range(m - 1, -1, -1)), tuple(range(m, 2 * m))]
faces += [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)]
cm = bpy.data.meshes.new("Cage"); cm.from_pydata(verts, [], faces)
cage = bpy.data.objects.new("Cage", cm); bpy.context.collection.objects.link(cage)

# The deformed mesh: a dense sheet in the middle of each arm (z = 0).
bpy.ops.mesh.primitive_grid_add(x_subdivisions=40, y_subdivisions=10, size=1)
low = bpy.context.active_object; low.scale = (1.9, 0.8, 1); low.location = (1.95, 0.5, 0)
bpy.ops.mesh.primitive_grid_add(x_subdivisions=40, y_subdivisions=10, size=1)
up = bpy.context.active_object; up.scale = (1.9, 0.8, 1); up.location = (1.95, 1.8, 0)
for o in (low, up):
    o.select_set(True)
bpy.context.view_layer.objects.active = low
bpy.ops.object.transform_apply(location=True, scale=True)
bpy.ops.object.join()
body = bpy.context.active_object
md = body.modifiers.new("MeshDeform", 'MESH_DEFORM')
md.object = cage; md.precision = 6
with bpy.context.temp_override(object=body, active_object=body):
    bpy.ops.object.meshdeform_bind(modifier="MeshDeform")
print(f"bound: {md.is_bound}")

rest = np.array([v.co for v in body.data.vertices])
for i in (5, m + 5):                      # both copies of the top arm's outer corner
    cm.vertices[i].co.y += 0.5
dg = bpy.context.evaluated_depsgraph_get(); dg.update()
ev = body.evaluated_get(dg); em = ev.to_mesh()
X = np.array([v.co for v in em.vertices]); ev.to_mesh_clear()
move = np.linalg.norm(X - rest, axis=1)
lower = rest[:, 1] < 0.95
print(f"top arm moves up to {1000 * move[~lower].max():.1f} mm; "
      f"bottom arm up to {1000 * move[lower].max():.1f} mm "
      f"(right half of bottom arm: {1000 * move[lower & (rest[:, 0] > 2.0)].max():.1f} mm)")
```
```text
bound: True
top arm moves up to 425.7 mm; bottom arm up to 20.9 mm (right half of bottom arm: 20.9 mm)
```

Blender's bind succeeds headless (through a context override, because `meshdeform_bind` is an operator that expects an active object). The top arm moves by up to 43 cm, and the bottom arm by up to 21 mm: far less than MVC's leak, but more than the 2D solve. Raising Precision from 4 to 7 did not change the leak in the runs for this chapter (22.3, 21.0 and 20.9 mm at 4, 5 and 6, with 7 taking minutes), so it is not a grid-resolution effect, and the cause could not be traced from the outside within this chapter. Treat it as a measured property of the tool: harmonic binding in Blender keeps influence mostly where it belongs, and you should still test the regions that matter (lips, fingers, inner thighs) after binding.

### Using cages in a rig

- **Cage between skeleton and mesh.** Skin the cage, not the mesh, to the skeleton; the mesh follows the cage. Weights live on a few hundred cage vertices instead of fifty thousand mesh vertices, and the dense mesh can be remodelled and rebound without repainting.
- **Inner cages for detail.** Blender's manual notes that extra faces inside the main cage, loose or as smaller cages, add local control, for example small cages around the eyes.
- **Normals out.** The manual also says the cage's normals must point outward, because they decide inside from outside. A flipped cage binds wrongly without an error.
- **Bind at rest, animate the cage.** Binding is slow; never rebind per shot.

### In production

- Use MVC for quick, convex, low-stakes deformations and anywhere you need a closed form (in a shader, for example).
- Use harmonic coordinates for character cages with concavities.
- Bounded biharmonic weights (Chapter 3) can also bind to cages, and are smoother than harmonic coordinates at cage vertices.

### Exercises

1. **Linear precision.** Show that if the coordinates satisfy Σwₖcₖ = x and Σwₖ = 1 for every x, then translating every cage vertex by the same vector translates every interior point by that vector, and rotating the whole cage rotates every point rigidly.
2. **Convex cages.** Why are MVC non-negative everywhere inside a convex polygon? Use the formula.
3. **Grid cost.** A harmonic bind uses a 128³ voxel grid and a cage of 400 vertices. How many unknowns does each Laplace solve have, at most, and how many solves are there? Why does the bind take minutes while deforming afterwards takes microseconds per vertex?
4. **Inner cage.** Describe how you would add an inner cage around a character's mouth so that the lips can be shaped independently of the surrounding cheek cage, and what the coordinates of a lip vertex then depend on.

## Chapter 8. Learned deformers: predicting expensive deformation from the pose

Chapters 3 to 7 built deformers that range from cheap (LBS) to expensive (Delta Mush with a hundred passes, a cage bind, and beyond them muscle and flesh simulation). Film can afford the expensive ones. A game, a real-time cinematic or an interactive posing session usually cannot. *Advanced 3D Animation* (Chapter 12) described the idea that solves this: run the expensive deformer offline on many poses, and train a small model to predict, from the pose alone, the difference between it and cheap skinning. At runtime, skin with LBS and add the prediction. Unreal Engine's **ML Deformer** framework is built on this idea: its documentation lists a general-purpose Neural Morph Model for skin and muscle, an experimental Nearest Neighbor Model aimed at clothing, and a Vertex Delta Model provided as a reference, trained from a skeletal mesh, an animation of varied poses and a geometry cache (imported from Alembic) holding the target deformation.

This chapter builds a complete learned deformer in NumPy, so that each design decision is visible: what the model predicts, in which coordinate system, through what basis, from which input features, and how good it has to be.

### Four decisions

**1. Predict the residual, not the mesh.** LBS already gets the overall motion right. The model predicts only r = target − LBS, which is small and smooth, and much easier to learn than absolute positions.

**2. Predict it in a frame that travels with the bone.** A crease on the inside of the elbow looks the same whatever the whole arm is doing; in world space it points somewhere different in every pose. The listing rotates each vertex's residual into the frame of its most influential bone before learning, and rotates the prediction back at runtime. Without this, the model must also learn rotation, and it learns it badly.

**3. Predict through a small basis.** Residuals of neighbouring vertices are strongly correlated, so a mesh of thousands of vertices has a residual that lives in a space of a few dozen dimensions. Principal component analysis (PCA, the SVD of the centred training residuals) finds that space. The model outputs k coefficients; the runtime multiplies them by a k × 3n basis.

**4. Choose input features that make the mapping simple.** Joint angles wrap around and Euler angles have singularities, so the listing feeds sines and cosines of the joint angles. Production models usually feed rotation matrices or quaternions per joint, and sometimes only the joints near each region, which helps the model generalise.

### The experiment

The expensive target is Delta Mush (60 sparse smoothing passes) on a three-bone tube, plus a muscle bulge that grows with the first joint's bend, under random poses with two bend axes per joint (up to 100° and 50°). The training set is 400 random poses, the test set 100 different ones. The listing compares LBS alone with two predictors at four basis sizes: a linear regression from features to coefficients, and a one-hidden-layer network with 64 tanh units trained with Adam (*Expert*, Chapter 12, covers the training loop).

```python
"""c08_mldeform.py: a learned deformer. A small network predicts the
difference between cheap LBS and an expensive deformation (Delta Mush plus a
muscle bulge) from the pose, through a PCA basis, as engine ML deformers do."""
import time
import numpy as np
import scipy.sparse as sp
from mcommon import tube, smooth_weights, rot_x

rng = np.random.default_rng(3)
P, F = tube(radius=0.08, length=0.9, rings=31, segs=16)
n = len(P); W = smooth_weights(P, 3, 0.3, width=0.4)
dom = W.argmax(1)


def ry(a):
    c, s = np.cos(a), np.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def bones(q):
    """q = (bend X, bend Y) at joints 1 and 2. Returns 3 skinning matrices."""
    R = np.eye(3); p = np.zeros(3); S = []
    for k in range(3):
        if k > 0:
            R = R @ rot_x(q[2 * k - 2]) @ ry(q[2 * k - 1])
        M = np.eye(4); M[:3, :3] = R; M[:3, 3] = p - R @ [0, 0, 0.3 * k]
        S.append(M); p = p + R @ [0, 0, 0.3]
    return np.stack(S)


def lbs(S):
    ph = np.c_[P, np.ones(n)]
    return np.einsum('vk,kij,vj->vi', W, S[:, :3], ph)


# Expensive target: Delta Mush (60 sparse smoothing passes) plus a bulge on the middle bone.
nb = sp.lil_matrix((n, n))
for a, b, c in F:
    for i, j in ((a, b), (b, c), (c, a)):
        nb[i, j] = 1; nb[j, i] = 1
nb = sp.csr_matrix(nb); nb = sp.diags(1 / np.asarray(nb.sum(1)).ravel()) @ nb
Sm = (0.5 * sp.eye(n) + 0.5 * nb).tocsr()
first = nb.indices[nb.indptr[:-1]]              # one fixed neighbour per vertex


def smooth(X, it=60):
    for _ in range(it):
        X = Sm @ X
    return X


def frames(X):
    N = np.zeros_like(X)
    fn = np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]])
    for k in range(3):
        np.add.at(N, F[:, k], fn)
    N /= np.linalg.norm(N, axis=1, keepdims=True)
    T = X[first] - X; T -= (T * N).sum(1, keepdims=True) * N    # tangent toward a neighbour
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    return np.stack([T, np.cross(N, T), N], 2)


Rs = smooth(P); delta = np.einsum('vji,vj->vi', frames(Rs), P - Rs)


def expensive(q):
    D = lbs(bones(q)); Ds = smooth(D)
    X = Ds + np.einsum('vij,vj->vi', frames(Ds), delta)
    bulge = 0.5 * abs(np.sin(q[0])) * np.exp(-((P[:, 2] - 0.45) / 0.08) ** 2)
    return X + 0.02 * bulge[:, None] * frames(X)[:, :, 2]     # push out along the normal


def residual_local(q, X):
    """GT minus LBS, rotated into each vertex's dominant bone frame (pose-independent)."""
    S = bones(q)
    return np.einsum('vji,vj->vi', S[dom, :3, :3], X - lbs(S))


lim = np.radians([100, 50, 100, 50])
def sample(m):
    return rng.uniform(-lim, lim, size=(m, 4))


def feats(Q):
    return np.c_[np.sin(Q), np.cos(Q), np.sin(Q[:, :1] + Q[:, 2:3])]


Qtr, Qte = sample(400), sample(100)
t0 = time.perf_counter()
Ytr = np.stack([residual_local(q, expensive(q)).ravel() for q in Qtr])
GT_te = [expensive(q) for q in Qte]
t_exp = (time.perf_counter() - t0) / 500 * 1000
mu = Ytr.mean(0); U, s, Vt = np.linalg.svd(Ytr - mu, full_matrices=False)
var = np.cumsum(s ** 2) / np.sum(s ** 2)


def evaluate(pred_fn):
    err = []
    for q, X in zip(Qte, GT_te):
        S = bones(q); r = pred_fn(q).reshape(n, 3)
        Y = lbs(S) + np.einsum('vij,vj->vi', S[dom, :3, :3], r)
        err.append(np.linalg.norm(Y - X, axis=1))
    err = np.array(err) * 1000
    return np.sqrt((err ** 2).mean()), err.max()


def train_mlp(X, Y, hidden=64, epochs=3000, lr=3e-3):
    xm, xs = X.mean(0), X.std(0) + 1e-9; ym, ys = Y.mean(0), Y.std(0) + 1e-9
    Xn, Yn = (X - xm) / xs, (Y - ym) / ys
    p = [rng.normal(0, 1 / np.sqrt(X.shape[1]), (X.shape[1], hidden)), np.zeros(hidden),
         rng.normal(0, 1 / np.sqrt(hidden), (hidden, Y.shape[1])), np.zeros(Y.shape[1])]
    m = [np.zeros_like(a) for a in p]; v = [np.zeros_like(a) for a in p]
    for e in range(1, epochs + 1):                      # full-batch Adam
        h = np.tanh(Xn @ p[0] + p[1]); out = h @ p[2] + p[3]
        g_out = 2 * (out - Yn) / len(Xn)
        g_h = g_out @ p[2].T * (1 - h ** 2)
        grads = [Xn.T @ g_h, g_h.sum(0), h.T @ g_out, g_out.sum(0)]
        for i in range(4):
            m[i] = 0.9 * m[i] + 0.1 * grads[i]; v[i] = 0.999 * v[i] + 0.001 * grads[i] ** 2
            p[i] -= lr * (m[i] / (1 - 0.9 ** e)) / (np.sqrt(v[i] / (1 - 0.999 ** e)) + 1e-8)
    return lambda x: (np.tanh((x - xm) / xs @ p[0] + p[1]) @ p[2] + p[3]) * ys + ym


print(f"{n} vertices; expensive deformation {t_exp:.1f} ms per pose")
rms, mx = evaluate(lambda q: np.zeros(3 * n))
print(f"LBS alone                : RMS {rms:5.2f} mm, worst {mx:5.2f} mm")
for k in (4, 8, 16, 32):
    B = Vt[:k]; C = (Ytr - mu) @ B.T
    A = np.linalg.lstsq(np.c_[feats(Qtr), np.ones(len(Qtr))], C, rcond=None)[0]
    lin = lambda q, A=A, B=B: (np.r_[feats(q[None])[0], 1] @ A) @ B + mu
    mlp = train_mlp(feats(Qtr), C)
    net = lambda q, f=mlp, B=B: f(feats(q[None]))[0] @ B + mu
    r1, m1 = evaluate(lin); r2, m2 = evaluate(net)
    print(f"k={k:2d} ({100 * var[k - 1]:5.1f}% variance): linear RMS {r1:5.2f} worst {m1:5.2f} | "
          f"MLP RMS {r2:5.2f} worst {m2:5.2f} mm")
q = Qte[0]; t0 = time.perf_counter()
for _ in range(200):
    S = bones(q); Y = lbs(S) + np.einsum('vij,vj->vi', S[dom, :3, :3], net(q).reshape(n, 3))
print(f"LBS + MLP(k=32) correction: {(time.perf_counter() - t0) / 200 * 1000:.2f} ms per pose "
      f"(network has {feats(Qtr).shape[1] * 64 + 64 + 64 * 32 + 32} weights + a {32}x{3 * n} basis)")
```
```text
498 vertices; expensive deformation 2.0 ms per pose
LBS alone                : RMS 29.01 mm, worst 105.65 mm
k= 4 ( 83.3% variance): linear RMS 10.88 worst 53.23 | MLP RMS 10.68 worst 51.54 mm
k= 8 ( 98.0% variance): linear RMS  5.61 worst 39.10 | MLP RMS  3.91 worst 30.25 mm
k=16 ( 99.9% variance): linear RMS  5.50 worst 36.87 | MLP RMS  1.19 worst 10.35 mm
k=32 (100.0% variance): linear RMS  5.50 worst 36.19 | MLP RMS  1.13 worst 11.48 mm
LBS + MLP(k=32) correction: 0.28 ms per pose (network has 2720 weights + a 32x1494 basis)
```

LBS alone is 29 mm RMS from the target, with a worst vertex 106 mm off: on this deliberately strong target, the expensive deformer changes the shape a lot. A linear model removes most of the error but stalls at 5.5 mm RMS whatever the basis size, because the residual is not a linear function of the pose features. The network keeps improving with the basis: 3.9 mm at 8 components, 1.2 mm at 16 and 1.1 mm at 32, with the worst vertex near 10 mm. Sixteen components already hold 99.9% of the training variance. The runtime cost is 0.28 ms per pose for the network and basis multiply in NumPy against 2.0 ms for the target in this sparse implementation; in production the target is often a muscle simulation that takes seconds per frame, so the ratio is in the thousands.

### Reading the numbers like a supervisor

- **RMS is not what people see.** The worst vertex, 10 mm, is the number to watch, and where it is: on the silhouette or in a crease is worse than inside a fold. Production teams render turntables of the worst test poses rather than trust a single error.
- **The basis caps the quality.** No network can recover detail the basis discarded. Check the reconstruction error of the basis alone first; if it is not small, the model will not be either.
- **Test on poses that were not in training.** The listing's test poses come from the same random distribution as training, which is the easy case. Real animation has poses outside it, and a network outside its training range can produce wild shapes. Train on a range of motion wider than the animation needs, and clamp or fade the correction for poses far from the training data.
- **Linear is a strong baseline.** If a linear model in a good basis is within tolerance, ship it: it is predictable, tiny and cannot hallucinate.

### Building one for production

1. Generate training poses: a range-of-motion animation plus random poses per joint group, typically thousands.
2. Run the expensive deformer on all of them offline and export the meshes (Alembic is the usual container).
3. Compute residuals in bone-local frames and the PCA basis; check the basis error.
4. Train, then validate on held-out animation, not only held-out random poses.
5. Ship the network weights, the basis and the mean residual; at runtime skin, predict and add, usually on the GPU.

Chapter 16 builds the simplest form of this pipeline, a pose-space corrective baker, as a Blender extension.

### Exercises

1. **Why local frames?** A vertex on the elbow crease has residual (0, 0, −5 mm) in its bone's frame in every pose with the same bend. What does that residual look like in world space when the whole arm is raised 90° at the shoulder? What would a world-space model have to learn?
2. **Basis size.** From the listing's output, what is the smallest k you would ship if the requirement were "RMS under 2 mm and worst vertex under 15 mm"? Justify it.
3. **Linear plateau.** Explain why the linear model's error stops falling after k = 8 while the network's keeps falling.
4. **Out of range.** Propose a simple runtime safeguard that keeps the correction from misbehaving when a pose is far outside the training poses, using only quantities the runtime already has.

# Part III. Simulation for characters

## Chapter 9. Projective dynamics: flesh and jiggle you can afford

*Expert 3D Animation* (Chapter 6) built position-based dynamics and its stiffness-correct form, XPBD, for tails, antennae and secondary motion. Those methods solve constraints one at a time, locally. This chapter builds the other family that dominates character simulation, **projective dynamics** (PD), published by Bouaziz, Martin, Liu, Kavan and Pauly at SIGGRAPH 2014. PD solves the whole system globally on every iteration, but in a way that is almost as cheap as a local solver, because the large matrix it needs never changes. That makes it a natural fit for flesh: a belly, jowls, a creature's dewlap, all attached to a skeleton that moves.

### Simulation as optimisation

An implicit Euler step can be written as a minimisation. Given positions x and velocities v at the start of the step, the inertial prediction is y = x + h v + h² g (h is the time step). The new positions are

```latex
x_{n+1} = \arg\min_x \; \frac{1}{2h^2}\,\| M^{1/2}(x - y) \|^2 + \sum_c E_c(x)
```

The first term says "keep moving as you were going"; the second says "satisfy the material". Implicit Euler is very stable, which is why production cloth and flesh solvers use it, but minimising this in general needs Newton's method with a new matrix every iteration.

### The projective trick

PD restricts the material to energies of a special form: each constraint c has a set of shapes it is happy with (an edge of its rest length, a triangle that is a rotated copy of its rest shape, a tetrahedron with the right volume), and its energy is the squared distance to the nearest such shape:

```latex
E_c(x) = \frac{w_c}{2} \min_{p_c \in \mathcal{C}_c} \| A_c x - p_c \|^2
```

Then the optimisation alternates, exactly like ARAP in Chapter 6:

1. **Local step.** For every constraint, project its current shape onto its allowed set: for a spring, rescale the edge to its rest length along its current direction. Constraints are independent, so this runs in parallel.
2. **Global step.** With all projections pᶜ fixed, the energy is quadratic in x, and its minimum solves

```latex
\Big(\frac{M}{h^2} + \sum_c w_c A_c^{\top} A_c\Big)\, x = \frac{M}{h^2}\, y + \sum_c w_c A_c^{\top} p_c
```

The matrix on the left depends on masses, the time step, the constraint weights and the mesh topology, not on the current positions. It is factored once, at setup, and every iteration of every frame is a back-substitution. Bouaziz and colleagues describe the method as a bridge between finite element methods and position-based dynamics, and that is how it behaves: physically grounded energies with PBD-like speed and robustness.

### Measuring it against XPBD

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

### Attaching flesh to a skeleton

A PD flesh layer is driven by the skeleton through **attachment constraints**: selected particles (those on the bone side of the flesh) are pulled toward positions computed from skinning, with a weight that sets how firmly they follow. The listing pins its top layer exactly, which is the stiffest form. Softer attachments give the classic "fat over muscle" slide. A common production layout:

1. Skin a low-resolution tetrahedral or particle flesh mesh with LBS to get attachment targets.
2. Simulate it with PD at a fixed step (for example 60 or 120 steps per second).
3. Drive the render mesh from the flesh mesh with a cage-style binding (Chapter 7) or by baking to bones (Chapter 4) for games.

### In production

- Choose stiffness in physical units and keep the time step fixed; changing h changes the matrix and the behaviour.
- Damping comes for free from implicit Euler and grows with the time step; add explicit damping only if the material still rings.
- Expose two controls to animators: overall stiffness (or "jiggle") and a scale on the attachment strength. Keep everything else in the rig.
- Simulate in the character's local space with the root motion removed, then put it back; otherwise a running character's flesh lags metres behind.

### Exercises

1. **The spring projection.** For a spring between particles a and b with rest length r, show that the closest point to the current edge vector d in the set {|d| = r} is r d/|d|.
2. **Why a constant matrix?** For which of these changes must the PD matrix be refactored: a new time step, a new spring stiffness on one spring, a different gravity, pinning one more particle, the bone moving?
3. **Stiffness and frequency.** A mass of 0.02 kg on a spring of stiffness k oscillates at f = √(k/m)/(2π). Compute f for k = 50 N/m and k = 500 N/m and compare with the settling times in the listing. (The block is many springs in parallel and series, so expect only the trend to match.)
4. **Local space.** Write the change of variables that simulates the flesh in a frame moving with the root, and say which extra force appears when the root accelerates.

## Chapter 10. Cloth on a moving body: solvers, collisions and long range attachments

Cloth on a character fails in three characteristic ways. It **stretches** like rubber when the character moves fast, because the solver cannot propagate tension along the cloth quickly enough. It **sinks into the body**, because collisions with a moving body are resolved too late or too weakly. And it **jitters**, because collision and constraint corrections fight each other. This chapter builds a cape on a running torso with two kinds of solver and measures the first two failures directly, then measures Blender's cloth on the same setup.

### Two solver families, one constraint set

The cape is a 0.5 m × 0.8 m grid of 187 particles pinned at the shoulders, with stretch constraints along edges and diagonals and weaker bending constraints that skip one particle. The body is a capsule of radius 15 cm that accelerates to a 4 m/s run. Two solvers share this setup:

- A **local solver**: Jacobi-style position-based dynamics. Each iteration computes every constraint's correction independently, averages the corrections arriving at each particle and applies them with over-relaxation. It is easy to parallelise and simple, like most game cloth.
- A **global solver**: the projective dynamics of Chapter 9, with the matrix factored once.

Both resolve collisions by projecting any particle that ends up inside the capsule back to its surface after every iteration.

### Long range attachments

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

### Blender's cloth on the same setup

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

### Choosing and tuning in production

- **Games** mostly use local solvers for their flexibility and run them on the GPU. Use LRA or an equivalent tether constraint for every attached garment, and spend iterations on collisions rather than on stretch.
- **Film** mostly uses implicit global solvers with continuous collision handling, and pays for many substeps on fast shots.
- **Pin carefully.** Pins are the single strongest constraint; pinning a whole collar row against a body that deforms can fight the skinning and cause jitter. A few pins plus collision usually behaves better.
- **Collide against a proxy.** Simulate against capsules or a low-resolution collision body, not the render mesh.
- **Start from a settled state.** Pre-roll the simulation in the first pose for a second before the shot begins, or the cape falls at the start of every shot.

### Exercises

1. **Why LRA works.** Explain why the distance between a particle and a pin can never exceed the geodesic rest distance in an inextensible cloth, and why the straight-line rest distance would be wrong for a pre-sculpted sleeve that starts bent.
2. **Iterations for propagation.** A local solver corrects each constraint once per iteration, so a correction travels roughly one particle per iteration. The cape is 17 particles long. Relate this to the stretch numbers for 5, 20 and 80 iterations.
3. **When the global matrix changes.** Name three events in a character's cloth that would force the projective-dynamics solver to refactor its matrix.
4. **Pre-roll.** Write the steps to pre-roll a cloth simulation for 30 frames in the first pose of a shot in Blender headless, without the pre-roll frames appearing in the final cache.

## Chapter 11. Hair and fur: strands, follow-the-leader and guide hairs

A head of hair has around a hundred thousand strands, and a furry creature millions. No production simulates them all. It simulates a few hundred to a few thousand **guide hairs** and generates the rest, the **children**, from the guides at render time. The simulation problem is therefore a strand problem: chains of short segments that must not stretch (real hair is almost inextensible), must bend and swing, and must stay stable when the head they grow from snaps around in a single frame.

This chapter compares three ways to keep strands inextensible on a head that turns 70° in a fifth of a second, then builds guide-hair interpolation.

### Why inextensibility is hard for iterative solvers

A strand of 20 points pinned at its root is a chain of 19 distance constraints. A position-based solver (*Expert*, Chapter 6) corrects each constraint in turn. A correction at the root reaches the tip only after it has passed through every constraint between them, and every iteration lets gravity and inertia stretch the chain a little again. With few iterations, long strands stretch; with many, they cost too much. Stiffer elastic models such as **discrete elastic rods** (Bergou, Wardetzky, Robinson, Audoly and Grinspun, SIGGRAPH 2008), which add proper bending and twisting, are what film hair systems are built on; they are also more expensive than games and interactive tools can afford for every strand.

### Follow-the-leader

Müller, Kim and Chentanez (*Fast Simulation of Inextensible Hair and Fur*, VRIPHYS 2012) observed that a strand has an easy exact solution to inextensibility: walk from the root to the tip and place each point at exactly the segment length from the previous one, along the direction it wants to go. This **follow-the-leader** (FTL) pass is one sweep, costs almost nothing and leaves every segment exactly its rest length.

Plain FTL has a flaw: it moves each point but never pushes back on the point before it, as if the root had infinite mass and each following point less. The strand does not conserve momentum, and it gains energy and whips. The paper's **dynamic FTL** (DFTL) fixes this with a velocity correction. If dᵢ is the displacement FTL applied to point i, the velocity update is

```latex
v_i \leftarrow \frac{p_i - x_i}{\Delta t} + s_{\text{damping}}\,\frac{-d_{i+1}}{\Delta t}
```

so each point feels the correction its follower needed, as a reaction. The paper notes that s_damping between 0 and 1 trades exact compensation (1) against extra numerical damping, and that values somewhat below 1 look right with less damping. The listing uses 0.9.

### Measuring three strand solvers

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

### Guide hairs and children

The last part of the listing simulates 64 guides and generates 4,000 children at mid-turn, when the guides are spread apart and interpolation is hardest. Each child finds its three nearest guide roots, weights them by inverse distance and adds the weighted average of the guides' shapes (each guide's points relative to its root) to its own root. Generating all 4,000 children takes 19 ms in NumPy.

Interpolated children are only approximately inextensible: their segments are on average 0.22% shorter than rest and up to 5.6% shorter where neighbouring guides point in different directions, because a weighted average of non-parallel unit segments is shorter than one. That is usually invisible. Where it is not, renormalise each child segment to the rest length after interpolation, which costs one more pass. The bigger visual problem with interpolation is **clumping and penetration**: children between two guides that pass on opposite sides of the ear end up inside the ear. Production systems interpolate in the scalp's local frame, add per-child noise and curl, and choose guides per region so they never interpolate across a parting or an ear.

### In production

- Simulate guides at a fixed step with DFTL or a rod model, collide them against capsules or a signed distance field of the head and body, and drive children at render time.
- Put the head motion in the strands' frame of reference carefully: a head that turns 70° in one frame is common in action animation and is exactly where methods that need many iterations fail.
- Expose a few controls to animators and groom artists: stiffness (bending), damping, gravity scale and a "hold" weight that blends toward the groomed shape. Most hair shots are art-directed, not purely simulated.
- Current Blender versions represent hair as Curves objects groomed with Geometry Nodes, whose simulation zones can step strand dynamics frame by frame; the methods in this chapter are what such a node setup has to implement.

### Exercises

1. **One sweep is exact.** Show that after one FTL sweep every segment has exactly the rest length, whatever the predicted positions were.
2. **Momentum.** In plain FTL, point i is moved by dᵢ and point i − 1 is not moved at all in response. Explain in terms of Newton's third law why this adds energy, and why DFTL's −dᵢ₊₁ term removes most of it.
3. **Iterations needed.** Using the propagation argument from Chapter 10, roughly how many Gauss–Seidel iterations would a 20-point strand need to propagate a correction from root to tip and back? Compare with the 20-iteration result.
4. **Shorter children.** Two guides' first segments have length 1 and point 60° apart. A child is weighted 50/50 between them. What is the length of its interpolated first segment?

# Part IV. Motion editing and synthesis

## Chapter 12. Motion warping and motion signal processing

A motion-capture take arrives with thousands of keys per curve, and it is almost right. The actor stepped onto a box that is 5 cm taller in the game; the foot contact needs to land six frames later to match the music; the director wants the arm swing bigger and the sensor noise gone. Re-keying the take by hand would destroy what makes capture worth having, the small, irregular detail of a real body. The two classic papers that solved this were published at the same SIGGRAPH in 1995: Witkin and Popović's **Motion Warping**, in which the animator sets a few keyframe-like constraints and the system derives a smooth deformation of the curves that keeps their detail, and Bruderlin and Williams's **Motion Signal Processing**, which treats curves as signals and applies multiresolution filtering, dynamic time warping, waveshaping and displacement mapping to them. Animation layers in every modern package are their descendants.

This chapter builds the three most useful operations: the displacement warp, the time warp and band-pass editing, then shows that a Blender additive NLA layer is the same displacement warp.

### The displacement warp

Keep the captured curve c(t) untouched and add a smooth **displacement curve** d(t) defined by a few keys: d(t) = 0 where the motion is already right, and d(t) = the needed offset where it is not. The result c(t) + d(t) passes exactly through the constraints, and because d(t) is smooth and slow, every wiggle of c(t) survives. Witkin and Popović also allowed scaling (c(t) · a(t) + d(t)); the additive form is what animation layers use.

### The time warp

To move events in time without changing their shape, define a **time map** u = τ(t) from new time to old time, and play c(τ(t)). Keys on τ say "new frame 36 shows old frame 30". The map must be **monotone** (always increasing), or the motion would run backwards. A piecewise-linear map is monotone and simple, but its slope jumps at each key, so playback speed jumps and velocity changes suddenly. A monotone cubic (PCHIP) interpolant keeps the speed continuous without overshooting into non-monotone territory.

### Band-pass editing

Bruderlin and Williams split a curve into frequency bands, like a graphic equaliser for motion. Repeatedly smooth the curve with a small kernel ([1, 4, 6, 4, 1]/16) to get progressively blurrier versions G₀ (original), G₁, G₂, G₃. The differences between successive levels are the bands, from finest (noise, tremor) to coarsest (overall shape), and they add back exactly to the original. Scale a band and rebuild: amplify a middle band to exaggerate the main swing, zero the finest band to remove noise. This is the "motion equaliser" idea, and its strength is that it treats the take as a whole instead of key by key.

```python
"""c12_warp.py: motion warping, time warping and multiresolution filtering on
captured curves, the edits an animator makes to mocap without re-keying it."""
import numpy as np
from scipy.interpolate import CubicSpline, PchipInterpolator

rng = np.random.default_rng(11)
fps, T = 30, 120
f = np.arange(T)
# Hip height of a captured walk: 2 Hz bob, a slow drift and sensor noise (metres).
hip = 0.95 + 0.025 * np.cos(2 * np.pi * 2 * f / fps) + 0.01 * np.sin(f / 40) + rng.normal(0, 0.002, T)
np.save("../out/c12_hip.npy", hip)


def highpass(x, width=5):
    k = np.ones(width) / width
    return x - np.convolve(np.pad(x, width // 2, mode="edge"), k, mode="valid")


# 1. Motion warp: the character must be 5 cm higher at frame 40 (a step up)
#    and back on the original curve from frame 80. Offsets go into a smooth
#    displacement curve; the capture's own detail rides on top unchanged.
keys = {0: 0.0, 20: 0.0, 40: 0.05, 60: 0.05, 80: 0.0, 119: 0.0}
disp = CubicSpline(list(keys), list(keys.values()), bc_type="clamped")(f)
np.save("../out/c12_disp.npy", disp)
warped = hip + disp
print("1. displacement warp")
for k, v in keys.items():
    print(f"   frame {k:3d}: wanted +{100 * v:.1f} cm, got +{100 * (warped[k] - hip[k]):.2f} cm")
print(f"   fine detail kept: correlation of high-pass before/after "
      f"{np.corrcoef(highpass(hip), highpass(warped))[0, 1]:.4f}")

# 2. Time warp: a foot contact on frame 30 must land on frame 36; frames 0
#    and 90 stay put. A monotone curve maps new time to old time.
new_k, old_k = [0, 36, 90, 119], [0, 30, 90, 119]
for name, tmap in (("piecewise linear", lambda t: np.interp(t, new_k, old_k)),
                   ("monotone cubic  ", PchipInterpolator(new_k, old_k))):
    src = tmap(f.astype(float))
    retimed = CubicSpline(f, hip)(src)
    speed = np.diff(src)
    jumps = np.abs(np.diff(speed)).max()
    print(f"2. time warp, {name}: frame 36 shows old frame {src[36]:.2f}; playback speed "
          f"{speed.min():.2f}x to {speed.max():.2f}x, largest speed jump {jumps:.3f} per frame")

# 3. Multiresolution filtering: split a joint angle into frequency bands,
#    then scale the bands, as an equaliser does for sound.
elbow = 40 + 25 * np.sin(2 * np.pi * 1.0 * f / fps) + 6 * np.sin(2 * np.pi * 4 * f / fps) \
        + rng.normal(0, 1.0, T)                                     # degrees
kernel = np.array([1, 4, 6, 4, 1]) / 16


def lowpass(x, level):
    for _ in range(4 ** level):                                     # wider each level
        x = np.convolve(np.pad(x, 2, mode="reflect"), kernel, mode="valid")
    return x


G = [elbow] + [lowpass(elbow, l) for l in (0, 1, 2)]
bands = [G[i] - G[i + 1] for i in range(3)] + [G[3]]                # fine ... coarse, residual
print(f"3. bands rebuild the curve to {np.abs(sum(bands) - elbow).max():.1e} degrees; "
      f"original range {elbow.min():.1f} to {elbow.max():.1f} deg")
for name, gains in (("exaggerate mid band x1.6", [1, 1.6, 1, 1]), ("clean: drop finest band", [0, 1, 1, 1])):
    out = sum(gn * b for gn, b in zip(gains, bands))
    rough = np.abs(np.diff(out, 2)).mean()
    print(f"   {name}: range {out.min():5.1f} to {out.max():5.1f} deg, "
          f"roughness {rough:.2f} (original {np.abs(np.diff(elbow, 2)).mean():.2f})")
```
```text
1. displacement warp
   frame   0: wanted +0.0 cm, got +0.00 cm
   frame  20: wanted +0.0 cm, got +0.00 cm
   frame  40: wanted +5.0 cm, got +5.00 cm
   frame  60: wanted +5.0 cm, got +5.00 cm
   frame  80: wanted +0.0 cm, got +0.00 cm
   frame 119: wanted +0.0 cm, got +0.00 cm
   fine detail kept: correlation of high-pass before/after 0.9993
2. time warp, piecewise linear: frame 36 shows old frame 30.00; playback speed 0.83x to 1.11x, largest speed jump 0.278 per frame
2. time warp, monotone cubic  : frame 36 shows old frame 30.00; playback speed 0.73x to 1.17x, largest speed jump 0.014 per frame
3. bands rebuild the curve to 0.0e+00 degrees; original range 9.1 to 70.2 deg
   exaggerate mid band x1.6: range   6.4 to  72.6 deg, roughness 3.37 (original 2.83)
   clean: drop finest band: range  12.1 to  67.7 deg, roughness 1.74 (original 2.83)
```

**Displacement warp.** Every constraint is met to within 0.01 cm, and the high-pass detail of the warped curve correlates with the original's at 0.9993: the capture's texture survived the 5 cm edit.

**Time warp.** Both maps put old frame 30 exactly on new frame 36. The piecewise-linear map plays between 0.83× and 1.11× speed, with a jump of 0.278 in speed at a single frame: a visible hitch at the key. The monotone cubic plays between 0.73× and 1.17× but changes speed by at most 0.014 per frame. It is the one to use.

**Bands.** The four bands rebuild the curve exactly. Amplifying the middle band by 1.6 widens the elbow's range from 9–70° to 6–73° and makes it rougher (2.83 to 3.37). Dropping the finest band cuts the frame-to-frame roughness from 2.83 to 1.74, and also narrows the range to 12–68°, because the finest band holds part of the 4 Hz secondary swing as well as the noise. The lesson is to look at what each band contains before choosing gains: in this curve the 1 Hz main swing lives almost entirely in the two coarsest bands, and the 4 Hz wobble is spread over the two finest, so a gain on the middle band amplified the wobble more than the swing, which is not always what a director means by "bigger".

### The same warp as a Blender layer

An additive layer in an animation package is exactly a displacement warp: the base layer holds the capture, the layer above holds keys for d(t), and the layer is set to add. The listing builds the captured hip curve as an action on one NLA track, the animator's six keys as an action on a second track with blend type Add, and evaluates the result. (Create the `out` folder beside the scripts first; this listing reads the curves saved by the previous one.)

```python
"""c12_blender_layer.py: the displacement warp as an additive NLA layer in
Blender: the capture stays untouched on one track, the animator's six keys
sit on a track above it set to Add."""
import numpy as np
import bpy

hip = np.load("../out/c12_hip.npy"); disp = np.load("../out/c12_disp.npy")
keys = {0: 0.0, 20: 0.0, 40: 0.05, 60: 0.05, 80: 0.0, 119: 0.0}
bpy.ops.wm.read_factory_settings(use_empty=True)
ob = bpy.data.objects.new("Hips", None); bpy.context.collection.objects.link(ob)
ad = ob.animation_data_create()


def keyed_action(name, values):
    act = bpy.data.actions.new(name); ad.action = act
    for frame, v in values.items():
        ob.location.z = v
        ob.keyframe_insert("location", index=2, frame=frame + 1)   # Blender frames start at 1
    ad.action = None
    return act


base = keyed_action("Capture", {i: float(v) for i, v in enumerate(hip)})
layer = keyed_action("StepUp", keys)
for act, blend in ((base, 'REPLACE'), (layer, 'ADD')):
    strip = ad.nla_tracks.new().strips.new(act.name, 1, act)
    strip.blend_type = blend
print(f"tracks: {[t.strips[0].name + ' (' + t.strips[0].blend_type + ')' for t in ad.nla_tracks]}")
out = []
for i in range(len(hip)):
    bpy.context.scene.frame_set(i + 1)
    out.append(ob.location.z)
out = np.array(out)
for k, v in keys.items():
    print(f"frame {k:3d}: layer adds {100 * (out[k] - hip[k]):+.2f} cm (wanted {100 * v:+.1f})")
print(f"Blender's auto-clamped keys vs the clamped cubic spline in c12_warp.py: "
      f"largest difference {1000 * np.abs((out - hip) - disp).max():.2f} mm")
```
```text
tracks: ['Capture (REPLACE)', 'StepUp (ADD)']
frame   0: layer adds +0.00 cm (wanted +0.0)
frame  20: layer adds -0.00 cm (wanted +0.0)
frame  40: layer adds +5.00 cm (wanted +5.0)
frame  60: layer adds +5.00 cm (wanted +5.0)
frame  80: layer adds +0.00 cm (wanted +0.0)
frame 119: layer adds +0.00 cm (wanted +0.0)
Blender's auto-clamped keys vs the clamped cubic spline in c12_warp.py: largest difference 10.66 mm
```

Every constraint frame is exact. Between keys, Blender's result differs from the NumPy displacement curve by up to 10.7 mm, and the difference is instructive: the NumPy version interpolates the six keys with a clamped cubic spline, which overshoots, peaking at 5.98 cm between the two 5 cm keys at frames 40 and 60 and dipping to −1.07 cm after returning to zero; Blender's default auto-clamped Bézier handles hold flat between equal keys and never overshoot. For a displacement layer, which should do exactly what the animator keyed and nothing else, auto-clamped handles are the better choice. If you write your own warp tools, use an interpolant that does not overshoot, such as PCHIP, for the same reason.

### In production

- Edit capture with layers, never by baking edits into the raw take. Keep the take, the time map and the displacement layers separate so any of them can be revised.
- Apply time warps before displacement warps, and set displacement keys in the warped timing.
- Put contacts back after any warp: a warped foot may slide, so follow warps with the foot-locking and IK passes from *Advanced* (Chapter 9) and *Expert* (Chapter 11).
- Filter rotations as quaternions or after an Euler filter (*Advanced*, Chapter 1), never raw Euler curves with flips in them.

### Exercises

1. **Detail survives.** Show that if d(t) is a cubic spline with keys 20 frames apart, its contribution to the high-pass filtered curve (5-frame moving-average high-pass) is small, and say why that explains the 0.9993 correlation.
2. **Monotone maps.** Give a set of time-map keys for which an ordinary (not monotone) cubic spline through them would make the motion run backwards for a few frames. Why does PCHIP not do this?
3. **Equaliser gains.** Which band and gain would you use to make a captured idle look calmer without making it stiff? Explain using the listing's bands.
4. **Layer interpolation.** You want a displacement layer that eases out of 0 at frame 20 and into 5 cm at frame 40, then holds exactly until frame 60. Which Blender interpolation and handle settings give that, and why would a clamped cubic spline not?

## Chapter 13. Time alignment: dynamic time warping for animators

Two takes of the same action are never performed at the same speed. One actor reaches slowly and returns fast; the next does the opposite. To compare them, blend them, average them, pick the best one against a reference, or transfer the timing of one onto the other, you first need to know which frame of one take corresponds to which frame of the other. **Dynamic time warping** (DTW) answers that. It was developed for speech recognition, where the same word is spoken at different speeds (Sakoe and Chiba's 1978 paper in the *IEEE Transactions on Acoustics, Speech, and Signal Processing* is the classic reference), and Bruderlin and Williams brought it to motion in 1995. Kovar and Gleicher's **registration curves** (Symposium on Computer Animation 2003) built on the same idea to blend many motions automatically, capturing how their timing, coordinate frames and constraints relate.

### The algorithm

Given take A with n frames and take B with m frames, build the cost of matching every frame of A with every frame of B, for example the distance between poses. DTW finds the monotone path from (0, 0) to (n−1, m−1) through that cost matrix with the smallest total cost, moving at each step right, down or diagonally. Dynamic programming fills a table of best costs:

```latex
D(i, j) = c(i, j) + \min\{D(i-1, j),\; D(i, j-1),\; D(i-1, j-1)\}
```

and the path is recovered by walking back from the corner along the cheapest predecessors. The cost is O(nm) time and memory. A **Sakoe–Chiba band** restricts the path to cells within a fixed distance of the diagonal, which cuts the work and stops the alignment from making absurd jumps, at the risk of excluding the true path if the band is too narrow.

The path gives, for each frame of A, the matching frames of B: a time map, like the one in Chapter 12, found automatically.

### Aligning two takes

The listing builds a reach-and-return with a small secondary wobble. Take A is 60 frames with even timing. Take B is 75 frames, slow out and fast back (its phase follows u^1.6), with a little sensor noise. Because the listing generated B from a known timing curve, it can measure how close the DTW time map comes to the truth. It runs DTW without a band and with bands of 20 and 8 frames, then blends the two takes twice: once after stretching B uniformly to 60 frames, once after aligning it with DTW.

```python
"""c13_dtw.py: dynamic time warping. Align two takes of the same reach that
were performed at different speeds, recover the time map, and blend them."""
import numpy as np

rng = np.random.default_rng(2)
fps = 30


def reach(T, timing):
    """Wrist (x, z) path of a reach and return, sampled through a timing curve."""
    u = timing(np.linspace(0, 1, T))
    s = np.sin(np.pi * u)                         # out and back
    return np.c_[0.2 + 0.4 * s, 1.0 + 0.25 * s ** 2 + 0.05 * np.sin(6 * np.pi * u)]


A = reach(60, lambda u: u)                                   # 2 s, even timing
true_map = lambda u: u ** 1.6                                # take B: slow start, fast finish
B = reach(75, true_map) + rng.normal(0, 0.003, (75, 2))      # 2.5 s, a little noise


def dtw(A, B, band=None):
    n, m = len(A), len(B)
    D = np.full((n + 1, m + 1), np.inf); D[0, 0] = 0
    cost = np.linalg.norm(A[:, None] - B[None], axis=2)
    cells = 0
    for i in range(1, n + 1):
        lo, hi = 1, m
        if band is not None:                     # Sakoe-Chiba band around the diagonal
            c = i * m / n; lo, hi = max(1, int(c - band)), min(m, int(c + band))
        for j in range(lo, hi + 1):
            D[i, j] = cost[i - 1, j - 1] + min(D[i - 1, j], D[i, j - 1], D[i - 1, j - 1])
            cells += 1
    i, j, path = n, m, []
    while i > 0 and j > 0:                       # walk back along the cheapest route
        path.append((i - 1, j - 1))
        k = np.argmin([D[i - 1, j - 1], D[i - 1, j], D[i, j - 1]])
        i, j = (i - 1, j - 1) if k == 0 else (i - 1, j) if k == 1 else (i, j - 1)
    return D[n, m], path[::-1], cells


for band in (None, 20, 8):
    dist, path, cells = dtw(A, B, band)
    # For each frame of A, the matching time in B (average of matched frames).
    match = np.array([np.mean([j for i, j in path if i == k]) for k in range(len(A))])
    u_a = np.arange(len(A)) / (len(A) - 1)
    # Ground truth: the B frame whose timing phase equals A's phase.
    truth = np.array([np.argmin(np.abs(true_map(np.linspace(0, 1, 75)) - ua)) for ua in u_a])
    err = np.abs(match - truth)
    label = "no band" if band is None else f"band {band}"
    print(f"{label:8s}: cost {dist:6.3f}, {cells:5d} cells filled, time map error mean "
          f"{err.mean():.2f} frames, worst {err.max():.1f}")

_, path, _ = dtw(A, B, 20)
match = np.array([np.mean([j for i, j in path if i == k]) for k in range(len(A))])
Bw = np.stack([np.interp(match, np.arange(75), B[:, c]) for c in range(2)], 1)   # B in A's time
naive = 0.5 * (A + np.stack([np.interp(np.linspace(0, 74, 60), np.arange(75), B[:, c])
                             for c in range(2)], 1))
aligned = 0.5 * (A + Bw)
peak = lambda X: X[:, 0].max()
print(f"peak reach: take A {peak(A):.3f} m, take B {peak(B):.3f} m, "
      f"blend after uniform stretch {peak(naive):.3f} m, blend after DTW {peak(aligned):.3f} m")
```
```text
no band : cost  0.497,  4500 cells filled, time map error mean 0.24 frames, worst 1.5
band 20 : cost  0.497,  2124 cells filled, time map error mean 0.24 frames, worst 1.5
band 8  : cost  2.528,   962 cells filled, time map error mean 2.07 frames, worst 5.0
peak reach: take A 0.600 m, take B 0.600 m, blend after uniform stretch 0.589 m, blend after DTW 0.599 m
```

Without a band, DTW recovers the time map to within 0.24 frames on average and 1.5 frames at worst, filling all 4,500 cells. A 20-frame band gives the identical answer with 2,124 cells, less than half the work. An 8-frame band is too narrow: B's timing drifts more than 8 frames from the diagonal, the true path is excluded, and the cost jumps from 0.50 to 2.53 with a mean error of 2 frames. The band is a safety rail, not a free speed-up; choose it from how different the takes can plausibly be.

The blend shows why alignment matters. Both takes reach 0.600 m. Blending after a uniform stretch averages poses that are not at the same moment of the action, and the averaged reach peaks at only 0.589 m: the peak of one take is averaged with a not-yet-peak of the other. Blending after DTW keeps the peak at 0.599 m. In animation terms, unaligned blending softens every accent; aligned blending keeps them.

### Uses

- **Take selection.** Rank takes by DTW cost against a reference performance or a previs animation. A low cost means "the same action, whatever its timing".
- **Timing transfer.** Take the time map from a reference and apply it to a captured take, so the capture hits the reference's beats. Smooth the map (a monotone fit, as in Chapter 12) before using it; raw DTW paths are staircases.
- **Blending and averaging.** Align all takes to one reference before blending, as registration curves do; blend in the aligned time, then warp the result back to the timing you want.
- **Comparing a student's animation with a reference** for feedback, or an animation before and after a retarget, to see where timing changed.

### Pitfalls

- **Features decide the answer.** Matching on world positions makes DTW sensitive to where the character stands; match on root-relative positions, joint angles or velocities, scaled so no feature dominates.
- **DTW can match one frame of A to many of B** (a horizontal or vertical run in the path). In motion, that is a hold. If a take has a hold the other does not, DTW will put it there; check that is what you want.
- **Cost grows with n·m.** For long takes, align on a downsampled version first, then refine within a band around the coarse path.

### Exercises

1. **Monotone by construction.** Explain why the DTW path can never map a later frame of A to an earlier frame of B than a previous frame of A was mapped to.
2. **Band width.** Take B's timing is u^1.6 against A's u. Estimate the largest frame offset between the diagonal and the true path for n = 60 and m = 75, and say whether a 20-frame band is enough.
3. **Uniform stretch.** Why does blending after a uniform stretch lower the peak reach rather than raise it?
4. **Smoothing the map.** The raw DTW path is a staircase. Describe how to turn it into a smooth, monotone time map suitable for retiming a take, using a method from Chapter 12.

## Chapter 14. Spacetime optimisation: when the principles of animation fall out of physics

Animators learn anticipation, squash and stretch, and follow-through as principles of the craft. In 1988 Witkin and Kass showed that, for physical motion, they are also consequences of physics plus economy. Their paper *Spacetime Constraints* treated an animation as an optimisation over every frame at once: say where a character must be at certain times, require that the motion obey Newton's laws with forces the character's muscles can make, and ask for the motion that spends the least effort. Their animated Luxo lamp jumped, and in their words "such basic attributes as anticipation, squash-and-stretch, follow-through, and timing emerge on their own" from the requirement that the constraints be met in a physically valid way.

This chapter rebuilds the idea on the smallest problem that shows it: the vertical jump of a character's centre of mass.

### The problem

The unknowns are the centre-of-mass heights z₀ … z₅₉ on 60 frames at 30 frames per second. Finite differences turn heights into accelerations, and Newton's law turns accelerations into the ground force the legs must supply, f = m(a + g). Measure f in body weights, so f = 1 means standing still. The constraints describe the shot, not the motion:

1. Start and end standing still at 1.00 m (two frames at each end fix both position and velocity).
2. Feet on the ground on frames 0–24 and 45–59, in the air on frames 25–44.
3. In the air, no force at all: the motion is pure gravity.
4. On the ground, the legs can push but never pull: f ≥ 0.
5. On the ground, the centre of mass stays between 0.60 m (a deep crouch) and 1.05 m (legs straight).

The objective is the sum of squared ground forces over the ground frames. Witkin and Kass used a squared-force objective for their introductory particle example; for Luxo they minimised muscle power, which needs a model of the lamp's joints. Squared force says the same thing in the simplest form: pushing hard is expensive.

Nothing in the constraints says "crouch first" or "bend the knees on landing".

```python
"""c14_spacetime.py: spacetime optimisation of a vertical jump. The solver
chooses every frame of the centre of mass so the motion obeys gravity, the
feet can only push, and the legs spend as little effort as possible."""
import numpy as np
from scipy.optimize import minimize
from scipy.interpolate import CubicSpline

g, dt, N = 9.81, 1 / 30, 60
stand, leg_max, crouch_min = 1.00, 1.05, 0.60
ground = np.r_[np.arange(0, 25), np.arange(45, N)]      # frames with feet down
flight = np.arange(25, 45)


def force(z):
    """Ground force each interior frame implies: f = m (a + g)."""
    a = (z[2:] - 2 * z[1:-1] + z[:-2]) / dt ** 2
    return (a + g) / g                                   # in body weights; index k is frame k + 1


ig = ground[(ground > 0) & (ground < N - 1)] - 1
ifl = flight - 1
cons = [{"type": "eq", "fun": lambda z: force(z)[ifl]},                 # ballistic in flight
        {"type": "ineq", "fun": lambda z: force(z)[ig]},                # feet push, never pull
        {"type": "eq", "fun": lambda z: z[[0, 1, N - 2, N - 1]] - stand}]  # start and end at rest
bounds = [(crouch_min, leg_max) if k in ground else (crouch_min, 3.0) for k in range(N)]
z0 = np.full(N, stand); z0[flight] = stand + 0.3 * np.sin(np.linspace(0, np.pi, len(flight)))
res = minimize(lambda z: np.sum(force(z)[ig] ** 2), z0, method="SLSQP",
               bounds=bounds, constraints=cons, options={"maxiter": 500, "ftol": 1e-12})
# SLSQP stops on a line-search message here, so confirm the optimum with a second solver.
import warnings; warnings.filterwarnings("ignore")
check = minimize(lambda z: np.sum(force(z)[ig] ** 2), res.x, method="trust-constr",
                 bounds=bounds, constraints=cons, options={"maxiter": 3000})
print(f"effort {res.fun:.4f}; second solver (trust-constr) {check.fun:.4f}, "
      f"largest height difference {1e6 * np.abs(check.x - res.x).max():.1f} micrometres")
z = res.x; f = force(z)
pre = z[:25]; post = z[45:]
print(f"solver: {res.message} ({res.nit} iterations)")
print(f"anticipation: lowest point before take-off {pre.min():.3f} m on frame {pre.argmin()} "
      f"(a {100 * (stand - pre.min()):.1f} cm crouch)")
print(f"take-off on frame 25 at {z[25]:.3f} m, apex {z.max():.3f} m on frame {z.argmax()}")
print(f"follow-through: lowest point after landing {post.min():.3f} m on frame {45 + post.argmin()}")
print(f"peak ground force {f[ig].max():.2f} x body weight; "
      f"flight acceleration error {g * np.abs(f[ifl]).max():.1e} m/s^2")

# The keyframer's version: a smooth spline through hand-placed poses.
keys_f = [0, 18, 25, 35, 45, 52, 59]
keys_z = [stand, stand, leg_max, z.max(), leg_max, stand, stand]
zs = CubicSpline(keys_f, keys_z, bc_type="clamped")(np.arange(N))
fs = force(zs)
print(f"keyframed spline: lowest point before take-off {zs[:25].min():.3f} m; "
      f"flight acceleration off gravity by up to {g * np.abs(fs[ifl]).max():.1f} m/s^2; "
      f"ground force from {fs[ig].min():.2f} to {fs[ig].max():.2f} x body weight")
print("frames 0-59, centre of mass height (cm), optimised:")
print("  " + " ".join(f"{100 * v:.0f}" for v in z[::3]))
```
```text
effort 115.9533; second solver (trust-constr) 115.9533, largest height difference 0.8 micrometres
solver: Positive directional derivative for linesearch (130 iterations)
anticipation: lowest point before take-off 0.687 m on frame 16 (a 31.3 cm crouch)
take-off on frame 25 at 1.159 m, apex 1.649 m on frame 34
follow-through: lowest point after landing 0.846 m on frame 50
peak ground force 3.44 x body weight; flight acceleration error 3.2e-13 m/s^2
keyframed spline: lowest point before take-off 0.977 m; flight acceleration off gravity by up to 24.6 m/s^2; ground force from 0.75 to 2.53 x body weight
frames 0-59, centre of mass height (cm), optimised:
  100 98 91 82 74 69 71 82 105 134 154 164 164 154 134 105 87 85 92 99
```

SLSQP stops with a line-search message, which can mean it is stuck rather than finished, so the listing starts SciPy's trust-region solver from its answer: both reach the same effort, 115.9533, and the heights agree to 0.8 micrometres. The optimum is real.

Read the height row from left to right. The character starts at 100 cm, sinks to 69 cm by frame 16, a 31 cm crouch, then drives up and leaves the ground on frame 25, rises to 165 cm, falls, lands and sinks to 85 cm on frame 50 before rising back to 100 cm. The crouch is **anticipation**: pushing over a longer distance lets the legs reach the same take-off speed with lower peak force, which the squared-force cost rewards. The sink after landing is **follow-through** (absorption): stopping the fall over a longer distance needs less force than stopping it at once. The peak ground force is 3.4 times body weight, concentrated in the drive out of the crouch. The flight is exact gravity, to 3 × 10⁻¹³ m/s².

Compare the keyframer's version: a smooth spline through standing, take-off, apex, landing and standing keys. It looks reasonable as a curve, and it needs no pulling from the ground (the ground force stays between 0.75 and 2.53 body weights), but its flight phase departs from gravity by up to 24.6 m/s², two and a half times gravity itself. On screen that reads as a character that floats up and is yanked down, the familiar "floaty jump" of animation that ignores the ballistic arc. Its crouch is only 2 cm deep, so it has almost no anticipation. Every animation principle the spline is missing is one the optimiser produced without being asked.

### What spacetime optimisation is good for today

Full-body spacetime optimisation never became an everyday animation tool: it is slow for complex characters, and animators want control over every pose, not only over constraints. Its ideas are everywhere, though.

- **Physics checks.** The force calculation in the listing, applied to any keyed or captured root curve, flags floaty arcs and impossible pushes. *Advanced 3D Animation* (Chapter 12) computed inverse dynamics the same way.
- **Trajectory optimisation** of the same form plans jumps, vaults and climbs for physics-based game characters, and generates reference motions for training controllers (*Expert*, Chapter 7).
- **Constraint-based editing.** Motion warping (Chapter 12) is the kinematic special case: meet the constraints, change the motion as little as possible.
- **Hybrid authoring.** Let the animator key the poses and timing that carry the performance, and let an optimiser solve the root's ballistic phases and the contact forces in between.

### In production

- Optimise the centre of mass or the root first, then fit the body to it with IK. Full-body optimisation is rarely worth the cost.
- Fix the contact schedule (which frames have which feet down) from the animator's blocking; optimising over contact timing as well is far harder.
- Use effort objectives that match the look you want: squared force gives smooth, efficient motion; adding a term for jerk or for staying near the animator's keys keeps more of the performance.

### Exercises

1. **Flight time and height.** With 20 frames of flight at 30 frames per second under 9.81 m/s², compute the take-off speed and the rise above the take-off height. Check against the listing's take-off and apex heights.
2. **Why crouch?** For a fixed take-off speed, show that pushing with constant force over a distance s needs force proportional to 1/s (plus body weight). Relate that to the squared-force objective.
3. **The floaty spline.** The spline's flight acceleration differs from gravity by up to 24.6 m/s². Which keys would you add or change so that the spline's flight becomes a parabola, without an optimiser?
4. **A landing on a box.** Change the constraints so that the character lands on a box 30 cm high and ends standing on it. Which lines of the listing change, and what do you expect to happen to the crouch?

## Chapter 15. Motion graphs: the structure of a motion database

*Expert 3D Animation* (Chapter 3) built production motion matching, which searches a whole motion database every few frames for the pose that best continues the current motion toward the player's request. Motion matching won because it needs no hand-made structure. To see what it replaced, and what it still shares with its predecessor, this chapter builds a **motion graph**, the structure introduced in 2002 by Kovar, Gleicher and Pighin's *Motion Graphs* (SIGGRAPH 2002) and, at the same conference, in related work by Lee and colleagues and by Arikan and Forsyth. A motion graph turns a set of clips into a graph whose edges are pieces of motion and whose nodes are choice points; walking the graph produces new, seamless motion.

### Building the graph

1. **Find where clips can join.** For every pair of frames (i, j), measure how different "continuing from frame i into whatever follows frame j" would look. Kovar and colleagues compare windows of frames as point clouds after aligning them on the floor; the listing compares five frames after i with five frames before j in a feature space of gait phase and turn rate, a stand-in for joint positions.
2. **Keep only good, distinct transitions.** Accept pairs whose distance is below a threshold *and* is a local minimum of the distance matrix. Without the local-minimum test, every good transition brings its neighbours with it, and the graph fills with near-duplicate edges.
3. **Remove dead ends.** Some frames, such as the end of a clip with no transition out, lead nowhere: a character that walks into them must stop. Keep only the largest **strongly connected component**, the set of frames from which every other frame can be reached and back. Then the character can walk forever.
4. **Search the graph** for a walk that meets the goal: follow a path, reach a point, avoid an obstacle. The original paper used branch-and-bound search over graph walks; interactive systems precompute a table of which edge to take for each request.

### The experiment

Three 5-second walking clips (straight, curving left, curving right; each turn ramps in and out) give 450 frames. The character must reach five goal points in turn. The search here is deliberately simple: at every frame, score each available successor by where two seconds of playing it without branching would leave the character, as a distance to the goal plus half the heading error, with a small penalty for taking a transition rather than continuing the clip.

```python
"""c15_motion_graph.py: build a motion graph from three walking clips, prune
it to its strongly connected core, and walk it to reach a list of goals."""
import numpy as np
import scipy.sparse as sp
from scipy.sparse.csgraph import connected_components

fps, dt, speed = 30, 1 / 30, 1.3


def clip(T, turn):
    """Per frame: gait phase and turn rate (rad/s); a turn ramps in and out."""
    t = np.arange(T) / fps
    ramp = np.clip(np.minimum(t, t[-1] - t) / 1.0, 0, 1)
    omega = turn * ramp + 0.03 * np.sin(2 * np.pi * t / 3)
    phase = 2 * np.pi * t / 1.0 + 0.4                         # one stride per second
    return phase, omega


clips = [clip(150, 0.0), clip(150, 0.9), clip(150, -0.9)]
phase = np.concatenate([c[0] for c in clips]); omega = np.concatenate([c[1] for c in clips])
clip_id = np.repeat(np.arange(3), 150); n = len(phase)
feat = np.c_[np.cos(phase), np.sin(phase), np.cos(2 * phase), np.sin(2 * phase),
             0.3 * omega * np.cos(phase), 0.3 * omega * np.sin(phase), omega]   # stand-in pose features

# Windowed distance: compare 5 frames after i with 5 frames before j.
win = 5
ok = np.array([i + win < n and clip_id[i] == clip_id[i + win] for i in range(n)])
okb = np.array([j - win >= 0 and clip_id[j] == clip_id[j - win] for j in range(n)])
D = np.full((n, n), np.inf)
for i in np.where(ok)[0]:
    for j in np.where(okb)[0]:
        if clip_id[i] == clip_id[j] and abs(i - j) < 30:
            continue                                          # skip trivial near-diagonal jumps
        D[i, j] = np.linalg.norm(feat[i:i + win] - feat[j - win:j])
thr = 0.25
cand = [(i, j) for i in range(1, n - 1) for j in range(1, n - 1)
        if D[i, j] < thr and D[i, j] <= D[i - 1:i + 2, j - 1:j + 2].min()]   # local minima only
print(f"{n} frames in 3 clips; {len(cand)} transitions (local minima below {thr})")

rows = [i for i in range(n - 1) if clip_id[i] == clip_id[i + 1]] + [i for i, _ in cand]
cols = [i + 1 for i in range(n - 1) if clip_id[i] == clip_id[i + 1]] + [j for _, j in cand]
G = sp.csr_matrix((np.ones(len(rows)), (rows, cols)), shape=(n, n))
ncomp, lab = connected_components(G, directed=True, connection="strong")
core = lab == np.bincount(lab).argmax()
print(f"strongly connected core keeps {core.sum()} of {n} frames "
      f"({100 * core.mean():.0f}%); the rest lead to dead ends")
succ = {i: [j for j in G[i].indices if core[j]] for i in range(n) if core[i]}


def rollout(i, pos, head, frames=60):
    """Play forward without branching (as far as two seconds) from frame i."""
    for _ in range(frames):
        nxt = [j for j in succ[i] if j == i + 1 and clip_id[j] == clip_id[i]]
        if not nxt: break
        i = nxt[0]; head += omega[i] * dt
        pos = pos + speed * dt * np.array([np.cos(head), np.sin(head)])
    return pos, head


goals = [np.array(p, float) for p in ((6, 0), (8, 5), (3, 8), (-2, 4), (0, 0))]
i = int(np.where(core & (clip_id == 0))[0][0]); pos, head = np.zeros(2), 0.0
reached, jumps, costs, t = 0, 0, [], 0
while reached < len(goals) and t < 60 * fps:
    goal = goals[reached]
    options = succ[i]
    # Score each option by where two seconds of it would leave us; a small
    # penalty on jumps keeps the walk from switching clips every frame.
    def score(j):
        p, h = rollout(j, pos, head)
        to_goal = goal - p
        miss = abs((np.arctan2(to_goal[1], to_goal[0]) - h + np.pi) % (2 * np.pi) - np.pi)
        return np.linalg.norm(to_goal) + 0.5 * miss + (0.15 if j != i + 1 else 0)
    best = min(options, key=score)
    if best != i + 1:
        jumps += 1; costs.append(D[i, best])
    i = best; head += omega[i] * dt
    pos = pos + speed * dt * np.array([np.cos(head), np.sin(head)]); t += 1
    if np.linalg.norm(pos - goal) < 0.6:
        print(f"  goal {reached + 1} at ({goal[0]:.0f}, {goal[1]:.0f}) m reached at {t / fps:5.1f} s")
        reached += 1
print(f"{reached}/{len(goals)} goals in {t / fps:.1f} s using {jumps} transitions, "
      f"mean transition distance {np.mean(costs):.3f}")
```
```text
450 frames in 3 clips; 86 transitions (local minima below 0.25)
strongly connected core keeps 420 of 450 frames (93%); the rest lead to dead ends
  goal 1 at (6, 0) m reached at   4.2 s
  goal 2 at (8, 5) m reached at  12.6 s
  goal 3 at (3, 8) m reached at  21.5 s
  goal 4 at (-2, 4) m reached at  28.5 s
4/5 goals in 60.0 s using 76 transitions, mean transition distance 0.164
```

The graph finds 86 transitions, all at matching gait phases because the features include the phase, and the strongly connected core keeps 420 of the 450 frames: the last 30 frames of the clips, whose windows run past the clip's end, are dead ends and are removed. The greedy walk reaches the first four goals in 28.5 s using 76 transitions with a mean transition distance of 0.164, then orbits the last goal for the remaining 31 s without reaching it.

That failure is the motion graph's central weakness in miniature. The goal at the origin is inside the turning circle the clips allow (radius about speed/turn rate = 1.3/0.9 ≈ 1.4 m), and a greedy two-second lookahead keeps choosing the turn that looks best now, which circles the goal. Reaching it needs a plan: walk away, then turn back. Branch-and-bound search over longer walks finds such plans, at a cost that grows quickly with the search depth. A motion graph can also only produce what its transitions allow: if the data has no tight turn, no search will make one.

### What motion matching changed, and what it kept

| | Motion graph | Motion matching |
| --- | --- | --- |
| Transitions | Found offline, a few per clip | Any frame to any frame, decided at runtime |
| Choice | Search over discrete edges | Nearest-neighbour search over features every few frames |
| Responsiveness | Waits for the next transition point | Can change course within a few frames |
| Data needs | Clips joined into a well-connected graph | Large unstructured database with good coverage |
| What it keeps | | The same distance-between-poses idea, trajectory features and the need for coverage |

Motion matching makes every frame a potential transition and replaces graph search with a short-horizon match against a predicted trajectory (*Expert*, Chapter 3). It inherits the motion graph's lesson that quality depends on data coverage: if the database has no tight turn, motion matching cannot produce one either. Motion graphs remain useful where control is coarse and quality is everything: offline path following for background characters, crowd systems (*Expert*, Chapter 9), and cut-scene tools that assemble a performance from a library of takes.

### In production

- Choose transition features that include contact state (which foot is down) as well as pose; a transition that swaps the planted foot looks wrong whatever the distance says.
- Blend across each transition over a few frames and fix foot contacts afterwards, as Kovar and colleagues did.
- Prune with strongly connected components after every change to the database.
- Plan, do not just react, when goals are tight: search deeper or precompute paths.

### Exercises

1. **Local minima.** Why does accepting every pair below the threshold, without the local-minimum test, give the graph many near-duplicate transitions? What does that cost at search time?
2. **Dead ends.** The windowed distance needs five frames after i and five before j within the same clip. Explain why that makes exactly the last frames of each clip unreachable or inescapable, and how many frames per clip you expect to lose.
3. **Turning circle.** Compute the smallest turning radius the clips allow at 1.3 m/s with a maximum turn rate of 0.9 rad/s, and explain why a goal 0.6 m to the side of the character's path cannot be reached by turning toward it.
4. **A better planner.** Sketch a depth-limited search that considers, at each decision, the transitions available in the next two seconds and then the transitions available after each of them, and say how its cost grows with the number of transitions per second.

# Part V. From paper to production tool

## Chapter 16. From paper to production tool: building and testing a Blender extension

Every method in this book started as a paper. The last skill this book teaches is the one that turns a paper into something an animation team uses on Monday: reading it for what matters, reproducing it, measuring it honestly, cutting it down to what production needs, and shipping it as a tool with tests. The chapter ends by building one such tool, a corrective baker that turns any slow deformer into something a game engine can play.

### Reading a paper as a production engineer

1. **Read the abstract and the figures first.** What does the method claim to do better, and on what? A method demonstrated on a 2,000-vertex armadillo may not survive a 60,000-vertex character with eyelashes.
2. **Find the one equation that is the method.** For bone heat it is −Δw + Hw = Hp; for ARAP the energy and its two steps; for LRA one inequality per particle. Everything else is setup, proof or variation.
3. **List the parameters and their defaults.** Pinocchio's c = 1, Delta Mush's pass count, DFTL's s_damping. These are where production tuning will happen, and where reproductions most often go wrong.
4. **Read the limitations section, and then look for the ones that are not in it.** The paper's examples rarely include what failed.
5. **Check what came after.** Direct Delta Mush followed Delta Mush; bounded biharmonic weights followed harmonic coordinates; motion matching followed motion graphs. Search for later papers that cite the one you are reading.

### Reproducing and measuring

Reproduce on the smallest case that shows the method's claim, exactly as this book's chapters did: a tube, a bar, a C-shaped cage, a cape. Then measure against two things: a baseline (LBS, plain Laplacian editing, a local solver without LRA, a spline) and, where one exists, the production tool's implementation (Blender's automatic weights, Smooth Corrective, Mesh Deform, cloth). The comparisons in this book found real things a reading of the papers would not: Delta Mush does nothing with a default pass count; a damped projector inverts IK priorities; a ten-bone decomposition fits worse than a six-bone one; harmonic binding in Blender still leaks a little across a gap. Write such findings down. They are the knowledge that makes a tool trustworthy.

### Cutting it down

Production rarely needs the whole paper. Decide what the tool must do for the people who will use it, and drop the rest: a game team needs the corrective at the poses its animations reach, not a general deformation framework. Prefer the variant that is predictable over the one that is best on average. Measure the cost on the production's real assets.

### The tool: a corrective baker

The problem: Chapter 5 showed that Delta Mush (Blender's Smooth Corrective) repairs twisting limbs beautifully, and that game engines cannot afford to run it. The standard production answer is a **pose-space corrective**: at a key pose, store the difference between the good deformation and plain skinning as a shape key, and drive the shape key by the pose (*Advanced*, Chapter 5, built the driving side with RBF interpolation). The engine then needs only skinning and morph targets.

There is one subtlety. A shape key is applied *before* the Armature modifier, in rest space, but the correction was measured *after* skinning, in posed space. So the baker must undo the skinning. For a vertex with skinning matrix M = Σₖ wₖ Sₖ (the blend of its bones' pose-times-inverse-rest matrices), LBS maps a rest-space offset δ to the posed offset Aδ, where A is the 3 × 3 linear part of M. To produce a posed correction c, the rest-space shape key must hold

```latex
\delta = A^{-1}\,\big(x_{\text{target}} - \mathrm{LBS}(p)\big)
```

The extension below implements exactly that as an operator, Bake Corrective Shape Key, which appears in the shape key menu. It is an add-on extension in Blender's current format: a folder with `__init__.py` and a `blender_manifest.toml` that gives the required fields (`schema_version`, `id`, `version`, `name`, `tagline`, `maintainer`, `type`, `blender_version_min` of at least 4.2.0, and `license`). Both files are printed in Appendix C. The core is the skinning-matrix function and the operator's `execute`:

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
```

### Testing it headless

A tool without a test is a rumour. The test builds a two-bone tube with an Armature modifier and a 100-pass Smooth Corrective modifier, twists the second bone by 150°, bakes, then switches Smooth Corrective off (the engine does not have it), turns the shape key on and checks that the Armature modifier alone now reproduces the smoothed result. It also checks that the rest pose is unchanged with the key off.

```python
"""c16_test.py: headless test of the Corrective Baker extension. Bake the
Corrective Smooth result at a twisted pose, switch Corrective Smooth off,
turn the shape key on, and check the Armature modifier alone reproduces it."""
import sys
import numpy as np
import bpy

sys.path.insert(0, "c16_ext")
import corrective_baker
from mcommon import tube, smooth_weights

bpy.ops.wm.read_factory_settings(use_empty=True)
corrective_baker.register()
V, F = tube(radius=0.1, length=0.9, rings=37, segs=16)
W = smooth_weights(V, 2, 0.45, width=0.35)
me = bpy.data.meshes.new("Arm"); me.from_pydata(V.tolist(), [], F.tolist())
ob = bpy.data.objects.new("Arm", me); bpy.context.collection.objects.link(ob)
arm = bpy.data.armatures.new("Rig"); rig = bpy.data.objects.new("Rig", arm)
bpy.context.collection.objects.link(rig); rig.location = (0.3, 0, 0); ob.location = (0.3, 0, 0)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='EDIT')
b0 = arm.edit_bones.new("B0"); b0.head = (0, 0, 0); b0.tail = (0, 0, 0.45)
b1 = arm.edit_bones.new("B1"); b1.head = (0, 0, 0.45); b1.tail = (0, 0, 0.9); b1.parent = b0
bpy.ops.object.mode_set(mode='OBJECT')
for k in range(2):
    g = ob.vertex_groups.new(name=f"B{k}")
    for i in range(len(V)):
        g.add([i], float(W[i, k]), 'REPLACE')
ob.modifiers.new("Armature", 'ARMATURE').object = rig
cs = ob.modifiers.new("Smooth", 'CORRECTIVE_SMOOTH'); cs.iterations = 100; cs.rest_source = 'ORCO'
pb = rig.pose.bones["B1"]; pb.rotation_mode = 'XYZ'; pb.rotation_euler = (0, np.radians(150), 0)


def evaluated():
    dg = bpy.context.evaluated_depsgraph_get(); dg.update()
    ev = ob.evaluated_get(dg); X = np.array([v.co for v in ev.to_mesh().vertices]); ev.to_mesh_clear()
    return X


target = evaluated()
bpy.context.view_layer.objects.active = ob
print("poll:", corrective_baker.CORRECTIVE_OT_bake.poll(bpy.context))
print("bake:", bpy.ops.corrective.bake(key_name="Twist150"))
cs.show_viewport = False                      # the engine has no Corrective Smooth
key = me.shape_keys.key_blocks["Twist150"]
key.value = 0.0; plain = evaluated()
key.value = 1.0; baked = evaluated()
print(f"Armature only, key off: differs from Corrective Smooth by up to "
      f"{1000 * np.linalg.norm(plain - target, axis=1).max():.1f} mm")
print(f"Armature only, key on : differs by up to {1000 * np.linalg.norm(baked - target, axis=1).max():.4f} mm")
pb.rotation_euler = (0, 0, 0); key.value = 0.0
print(f"rest pose with key off: largest change {1000 * np.abs(evaluated() - V).max():.4f} mm")
corrective_baker.unregister()
```
```text
poll: True
Info: Baked 594 vertices into 'Twist150' (largest correction 0.4717)
bake: {'FINISHED'}
Armature only, key off: differs from Corrective Smooth by up to 122.1 mm
Armature only, key on : differs by up to 0.0000 mm
rest pose with key off: largest change 0.0000 mm
```

Without the corrective, plain skinning is up to 122 mm from the smoothed result: the candy-wrapper collapse. With the baked key at full strength, the Armature modifier alone reproduces Smooth Corrective to within 0.0000 mm, as the algebra promises, and the rest pose is untouched.

The test also exposed something the algebra hides. The operator reported its largest rest-space correction as 0.47 m, on a limb of radius 0.1 m. At a 150° twist, the soft-weighted vertices at the joint are blended half and half between two bones rotated 150° apart, so A is close to singular, and undoing it multiplies the correction enormously. At the baked pose, at full strength, the key is exact. But a pose-space driver fades the key in on the way into the pose, at smaller twists where A is no longer near-singular, and there those vertices receive a large share of the 0.47 m offset and bulge far out of the limb. A production baker must handle this. Two standard answers, both left as exercises: bake at several intermediate poses so that no single key carries an extreme correction, and replace A⁻¹ with a damped inverse (Aᵀ(AAᵀ + λ²I)⁻¹, the same damping as Chapter 1) that limits the correction where skinning has collapsed, accepting a small error there.

### Validating and building the extension

Blender's manual documents `blender --command extension validate` and `blender --command extension build`. The same tool ships inside the `bpy` module as `blender_ext.py`, so the listing below ran it directly:

```text
Success parsing TOML in "corrective_baker"
building: corrective_baker-1.0.0.zip
complete
created: "../../out/ext/corrective_baker-1.0.0.zip", 1909
```

The result is a 1.9 KB zip containing the manifest and `__init__.py`, ready for Install from Disk or for upload to the Blender Extensions Platform, where the manual says it is reviewed before publication.

### What the tool still needs before a team uses it

- The damped inverse and multi-pose baking described above, with a test for each.
- A driver set-up step that creates the pose driver (RBF or a simple angle driver) for the baked key.
- A check that refuses modifier stacks that change vertex count before the Armature modifier, which the operator already does for the evaluated mesh.
- Documentation in the add-on's manifest `website` field, and a changelog.
- A version number that follows semantic versioning, which the manifest requires.

### Closing the series

The four books in this series have gone from the bouncing ball to the algorithms inside every tool an animator touches. The craft has not changed in that journey: timing, spacing, weight, appeal and acting are still what audiences see. What changes with mastery is how much of the craft you can put into the tools, so that the people who animate with them spend their time on performance rather than on fighting a rig, a deformer or a simulation. Build tools that do what animators mean, measure them honestly, and keep the animator in control.

### Exercises

1. **Undoing the skinning.** Show that if the shape key holds p + δ with δ = A⁻¹(x − LBS(p)), the Armature modifier produces exactly x. Which assumption about the Armature modifier does this rely on?
2. **The singular case.** A vertex has weights 0.5 and 0.5 on two bones whose rotations differ by 150° about the bone axis, with no translation. Compute the smallest singular value of A = 0.5 I + 0.5 R. How much does A⁻¹ amplify a correction in that direction?
3. **Damped inverse.** Write the damped version of the bake for one vertex. What happens to the baked key's accuracy at full strength, and to its behaviour at half strength, as λ grows?
4. **A test you would add.** Write, in words, a test that would have caught the 0.47 m correction automatically, and choose its threshold.

## Appendix A. Exercise solutions

### Chapter 1

**1.1** Let g = JJᵀe. The remaining error is r(α) = |e − αg|² = |e|² − 2α(e·g) + α²|g|². Setting dr/dα = 0 gives α = (e·g)/|g|², which is the formula. Because JJᵀ is positive semi-definite, e·g ≥ 0, so α ≥ 0 and the step never goes uphill.

**1.2** With J = UΣVᵀ, Jᵀ(JJᵀ + λ²I)⁻¹ = VΣᵀ(ΣΣᵀ + λ²I)⁻¹Uᵀ, which is diagonal in the singular basis with entries σ/(σ² + λ²). The pseudoinverse has 1/σ. The DLS gain is largest where its derivative is zero: (λ² − σ²)/(σ² + λ²)² = 0, so σ = λ = 0.08, and the gain there is 1/(2λ) = 6.25. Directions with σ much smaller than λ are damped toward zero instead of blowing up.

**1.3** Compute the end effector position before and after adding only the null-space term, at the same θ: x(θ + NΔz) − x(θ) should be zero to first order, so check |J N z| (it should be at machine precision when N uses the exact pseudoinverse) and, for a finite step, that the change shrinks quadratically as the step size is halved. Comparing final errors after a fixed number of iterations mixes the null-space test with convergence speed.

**1.4** With projectors N₁ = I − J₁⁺J₁ and N₁₂ = I − [J₁; J₂]⁺[J₁; J₂] (the null space of both higher tasks), the update is Δθ = Δθ₂ + (J₃N₁₂)⁺(e₃ − J₃Δθ₂), where Δθ₂ is the two-level solution from the chapter. The third task must use the projector onto the null space of the *stacked* first two tasks, not N₂ alone, or it could disturb task 1. As in the chapter, build the projectors from exact pseudoinverses and damp only the task solutions.

### Chapter 2

**2.1** Changing `arm_ctlL` dirties armIKL, its five fingers, corrective, skin_body and mesh; changing `face7` dirties face7, skin_face and mesh. The union is 3 + 10 − 1 = 12 nodes, not 13, because `mesh` is shared and is evaluated once per pull. Dirty sets combine as a union, which is why batching several control changes before one evaluation is cheaper than evaluating after each.

**2.2** Levels: the 12 spine bones form 12 serial levels, then all 40 face nodes sit on one level. Total work is 52 node evaluations. With 8 threads the spine still needs 12 steps and the face needs ⌈40/8⌉ = 5, so 17 steps, a best speed-up of 52/17 ≈ 3.1× on 8 threads, limited by the spine.

**2.3** Simple: `clamp(var * 2, 0, 1)`, `sin(frame / 10) * 0.2` and `max(a, b) if c > 0 else 0`. Not simple: `var ** 2` (the power operator is not in the list; write `pow(var, 2)` or `var * var`) and `math.sin(var)` (attribute access on a module is not allowed; write `sin(var)`).

**2.4** From the measurements, one Python driver costs (11.183 − 0.014)/200 ≈ 0.056 ms, so 8 ms affords about 143 of them and nothing else. One simple-expression driver costs about 0.0038 ms, so the same budget holds about 2,100. Real rigs have hundreds of drivers, so Python drivers must be the exception.

### Chapter 3

**3.1** Let W = Σᵢ wⁱ. Summing the equations gives (−Δ + H)W = HΣᵢpⁱ = H·1, because each vertex's p entries sum to 1. The constant vector 1 satisfies this, since Δ1 = 0 (the Laplacian of a constant is zero), and the solution is unique because −Δ + H is positive definite when H has at least one positive entry. So W = 1 exactly.

**3.2** Lowering c weakens the H term relative to the Laplacian, so heat spreads further from each bone before the pull toward the nearest bone dominates. B1's weight at z = 0.15 m (the middle of B0) would rise above 0.09: smoother, wider joints. Larger c makes weights more local and joints sharper.

**3.3** The vertex moves to −0.1·v + 1.1·(v + 0.1 x̂) = v + 0.11 x̂: 11 cm, 10% further than the bone moved. Negative and above-one weights overshoot the motion of the bones, which reads as the surface sliding beyond the skeleton.

**3.4** Bone heat factors one sparse matrix (cost grows with mesh size), then does one cheap back-substitution per bone: 70 bones cost 70 back-substitutions. Bounded biharmonic weights solve a constrained optimisation per bone (or one coupled problem for all bones), and each iteration of that solver costs about as much as a back-substitution, with many iterations needed. Both grow linearly with bones, but the constant is far larger for the constrained problem.

### Chapter 4

**4.1** Rigid bones are what engines, retargeting and compression expect (scale and shear in bone matrices break dual-quaternion skinning, many engines' animation compression and most tools that read skeletons), and rigid bones generalise better: an affine bone can absorb local deformation that should belong to the weights, so the fit is better on training frames and worse on anything else.

**4.2** Since a K = 10 solution can always copy the K = 6 solution and leave four bones unused, the best K = 10 error is at most 0.44 mm. With five restarts, expect the best run to reach roughly that or slightly better (a few tenths of a millimetre), while individual runs vary. If no run beats K = 6, the initialisation, not the model, is the limit; grow bones by splitting the worst one instead.

**4.3** With weight 1, the sum-to-one row counts no more than one coordinate of one frame, so the weights drift from summing to 1 and the result scales the vertex toward or away from the origin: LBS is no longer affine-invariant. With 10⁹, the least-squares problem becomes badly scaled; NNLS may lose precision in the fitting rows, giving noisy weights. A value that dominates the data rows by about three orders of magnitude, as in the listing, is the usual compromise; alternatively eliminate one weight using the constraint.

**4.4** The cache is 20,000 × 3 × 3,000 = 180,000,000 floats (about 720 MB at 4 bytes). The decomposition stores 40 × 12 × 3,000 = 1,440,000 numbers of bone matrices plus 20,000 × 8 = 160,000 for weights and indices, 1.6 million in all: about 112 times smaller, and the bone part compresses further with animation compression.

### Chapter 5

**5.1** At rest, D = R, so Dₛ = Rₛ and F(Dₛ) = F(Rₛ). The formula gives Rₛ + F(Rₛ)F(Rₛ)ᵀ(p − Rₛ) = Rₛ + (p − Rₛ) = p, because F is orthonormal. Nothing depends on the pass count.

**5.2** √n · 2.5 cm = 10 cm gives n = 16 passes. The listing needed about 100, six times more. Each half-step pass diffuses less than the idealised estimate (the step is 0.5, and averaging over six neighbours on a mesh spreads less per pass than the simple random-walk picture suggests), so treat √n·h as an order of magnitude and calibrate on the actual mesh, as the chapter recommends.

**5.3** A frame built from world X has an undefined or flipping tangent wherever the normal is parallel to X: on the sides of the limb facing ±X, the cross product vanishes and the frame spins. The stored deltas then rotate with the spin, and the detail is added back in the wrong direction. The first version of the Chapter 8 listing made exactly this mistake and produced 13 cm errors. A neighbour-based tangent moves with the surface.

**5.4** Laplacian smoothing shrinks any curved surface toward its centre; the deltas compensate at rest, but in a pose the smoothed deformed surface shrinks differently from the smoothed rest surface (more inside a bend, less outside), so the compensation does not match and volume is lost locally. A global scale grows the whole mesh uniformly, so it cannot fix a loss that is concentrated at the joint without inflating everything else.

### Chapter 6

**6.1** The term is Σⱼ wᵢⱼ|e′ⱼ − Rᵢeⱼ|² with eⱼ the rest edges and e′ⱼ the current edges. Expanding, |e′|² and |Re|² = |e|² do not depend on R, leaving −2Σⱼ wᵢⱼ e′ⱼᵀRᵢeⱼ = −2 trace(Rᵢ Σⱼ wᵢⱼ eⱼe′ⱼᵀ) = −2 trace(RᵢSᵢ). Minimising the energy maximises trace(RᵢSᵢ). With Sᵢ = UΣVᵀ, trace(RUΣVᵀ) = trace(VᵀRUΣ) is maximised when VᵀRU = I, that is R = VUᵀ (with the sign fix to stay a rotation).

**6.2** The local step chooses, for fixed positions, the rotations that minimise the energy, so the energy cannot rise; the global step chooses, for fixed rotations, the positions that minimise it, so again it cannot rise. Alternating minimisation of a function bounded below decreases monotonically.

**6.3** The centre line has length ρφ for an arc angle φ; a line on the outer surface at distance r has length (ρ + r)φ, a relative stretch of r/ρ, and the inner one (ρ − r)φ, a compression of r/ρ. With r = 0.1 m and ρ = 2/π ≈ 0.637 m, that is ±15.7%. ARAP's 6.3% RMS edge change averages edges all round the tube and along it, most of which see less than the extreme.

**6.4** Run as many iterations as fit in the frame budget (three or so at 4 ms each with room for drawing), always starting from the last result, and keep iterating while the user holds still, until the energy stops changing. The pose then refines visibly within a fraction of a second of each drag, which feels responsive. Refactor only when handles are added or removed.

### Chapter 7

**7.1** If every cage vertex moves to cₖ + t, the point moves to Σwₖ(cₖ + t) = Σwₖcₖ + tΣwₖ = x + t. If every cage vertex is rotated, c′ₖ = Rcₖ, the point moves to ΣwₖRcₖ = RΣwₖcₖ = Rx. Rigid motions of the cage are reproduced exactly.

**7.2** Inside a convex polygon, every edge subtends an angle αₖ between 0 and π as seen from x, so tan(αₖ/2) > 0, and the numerator of every weight is a sum of two positive terms divided by a positive distance. All weights are positive.

**7.3** At most 128³ = 2,097,152 unknowns per solve (only cells inside the cage are unknowns), and one solve per cage vertex: 400 solves of a two-million-unknown sparse system, plus storing 400 weights per mesh vertex, or more usually the few largest. That is minutes. Afterwards, deforming a vertex is a weighted sum of its stored cage weights: microseconds.

**7.4** Model a small closed cage around the lips and include it with the outer cage when binding (Blender's manual notes that faces inside the main cage, loose or forming smaller cages, add extra control). Harmonic coordinates are then solved in the region between all cage surfaces, so a lip vertex depends mostly on the inner cage's nearby vertices and only weakly on the outer cheek cage. Animate the inner cage with its own controls.

### Chapter 8

**8.1** In the bone's frame the residual is (0, 0, −5 mm) in every such pose. In world space, after a 90° shoulder raise, the same offset points along a different world axis, for example (0, 5 mm, 0). A world-space model must learn that the correction rotates with every joint above the elbow, a nonlinear function of all those joints, before it can learn the crease itself.

**8.2** k = 16: RMS 1.19 mm and worst 10.35 mm meet both limits; k = 8 (3.91 mm, 30.25 mm) does not. k = 32 is no better on the worst vertex (11.48 mm), so the extra size buys nothing.

**8.3** The linear model can only produce coefficients that are linear functions of the sine and cosine features, and the residual's dependence on the pose is nonlinear (smoothing and the bulge interact with both joints). After 8 components, the variance the linear model can explain is exhausted; the extra components hold nonlinear structure only the network can fit.

**8.4** Compute the distance from the current feature vector to the nearest training pose (or to the training mean in units of the training standard deviation, which needs no stored poses) and fade the correction toward zero as that distance grows past a threshold. Clamping each output coefficient to the range seen in training is a cheaper partial safeguard.

### Chapter 9

**9.1** Minimise |d′ − d| over |d′| = r. Writing d′ = r u with |u| = 1, |ru − d|² = r² + |d|² − 2r u·d is smallest when u·d is largest, that is u = d/|d|. So d′ = r d/|d|.

**9.2** Refactor for a new time step (M/h² changes), a new stiffness on any spring (the weights change), and pinning one more particle (the set of unknowns changes). Gravity changes only the right-hand side, and the bone moving only changes the pinned positions on the right-hand side: no refactorisation.

**9.3** For k = 50 N/m, f = √(2,500)/(2π) ≈ 8.0 Hz; for 500 N/m, ≈ 25.2 Hz. A tenfold stiffness raises the frequency by √10 ≈ 3.2. The listing's block settles in 2.02 s at 50 N/m and 0.13 s at 500 N/m: stiffer flesh rings faster and implicit Euler damps faster oscillations more strongly per step, so settling time falls faster than the frequency rises.

**9.4** With the root frame's position r(t) and rotation Q(t), write x = r + Q x̃. Simulating x̃ adds fictitious forces: −m Qᵀ r̈ (the root's linear acceleration, felt as a push the opposite way), plus centrifugal, Coriolis and Euler terms from Q's rotation. Production rigs often keep only a scaled fraction of these so that a running character's flesh reacts to starts and stops without lagging metres behind.

### Chapter 10

**10.1** In an inextensible cloth, any path along the surface keeps its length, so the straight-line distance between two points can never exceed the shortest path between them along the rest surface: the geodesic distance. For a sleeve sculpted bent, the straight-line rest distance from the shoulder to the cuff is shorter than the sleeve; straightening the arm would then violate a Euclidean LRA, pinning the cuff too close to the shoulder. The geodesic distance allows the straightened arm.

**10.2** A correction travels about one particle per iteration, so the 17-particle cape needs about 17 iterations for tension from the shoulders to reach the hem, and more to settle. With 5 iterations the hem never feels the shoulders within a frame (169% stretch); 20 is just enough to propagate (47%); 80 propagates several times (11.5%). LRA connects every particle to the pins directly, which is why it helps most at low iteration counts.

**10.3** Tearing (constraints removed), attaching or detaching cloth to the body or a hand (pins added or removed), and changing the time step or a material's stiffness. Adaptive refinement of the cloth mesh also changes the matrix.

**10.4** Before baking, set the scene start 30 frames earlier than the shot, keep the character in its first pose for those frames (or key the first pose on the earlier frame), bake the cloth over the extended range, then either offset the cache so the shot starts at the settled state or set the cloth's cache start to the pre-roll start and render only the shot's frames. Check that no other simulation in the shot depends on the original start frame.

### Chapter 11

**11.1** FTL sets each point pᵢ = pᵢ₋₁ + L dᵢ/|dᵢ|, a vector of length exactly L from the previous, already final, point. By induction from the root, every segment ends with length L.

**11.2** FTL applies a displacement to point i without the equal and opposite reaction on point i − 1, so the strand's total momentum changes every step with no external cause: energy is injected, and the strand whips. DFTL adds −dᵢ₊₁/Δt to point i's velocity, the velocity change its follower's correction implies, which restores an approximate reaction and removes most of the injected energy, at the price of some damping.

**11.3** A correction needs about 19 Gauss–Seidel steps to cross 19 constraints in one sweep direction, and the listing sweeps root to tip only, so information from the tip back to the root needs several iterations more. In practice tens of iterations are needed, more under fast motion; the measured 55% stretch at 20 iterations is consistent with that.

**11.4** The average of two unit vectors 60° apart has length cos(30°) ≈ 0.866, so the child's first segment is 13.4% short, which is why children should be renormalised where guides diverge.

### Chapter 12

**12.1** A cubic spline with keys 20 frames apart varies on a scale of about 20 frames. A 5-frame moving-average high-pass removes everything slower than a few frames, so it removes almost all of d(t); the high-pass of c + d is nearly the high-pass of c. The tiny remainder (the spline's curvature over a 5-frame window) explains why the correlation is 0.9993 rather than exactly 1.

**12.2** Keys (0, 0), (10, 10), (11, 30), (30, 31): an ordinary cubic through the steep jump between frames 10 and 11 overshoots and dips before it, so the old time decreases for a few frames and the motion runs backwards. PCHIP chooses slopes that preserve monotonicity of the data (setting them to zero where the data's direction changes and limiting them otherwise), so it never overshoots a monotone set of keys.

**12.3** Reduce the gain on the middle and finest bands (for example 0.5) to soften twitches and tremor while keeping the coarse breathing and weight shifts; zeroing them makes the idle stiff and synthetic, because some fine motion is what makes a person look alive. Check what each band holds first, as the chapter shows.

**12.4** Keys at frames 20 (0), 40 (5 cm) and 60 (5 cm) with Bézier interpolation and automatic clamped handles ease out of 0 and into 5 cm, and hold exactly flat between the two equal keys, because clamped handles become horizontal at keys whose neighbours are equal. A clamped cubic spline is smooth across the whole curve, so it cannot be flat between 40 and 60 and curved on either side; it overshoots to 5.98 cm instead.

### Chapter 13

**13.1** Every step of the path moves to (i + 1, j), (i, j + 1) or (i + 1, j + 1): j never decreases as i increases, so later frames of A always map to the same or later frames of B.

**13.2** The B frame matching A's phase u is 74u^(1/1.6), while the diagonal is at 74u. The gap 74(u^0.625 − u) peaks at u ≈ 0.29, where it is about 12.7 frames. A 20-frame band contains the true path; an 8-frame band does not, which matches the listing.

**13.3** Uniform stretching leaves the two takes' peaks at different frames, so at each frame at most one take is at its peak, and averaging combines one peak value with a smaller one. The blend's maximum is below both peaks whenever they do not coincide.

**13.4** Take the path's (i, j) pairs, average j for each i, then fit a monotone cubic (PCHIP) through a thinned set of those points, for example every fifth frame, and use it as the time map of Chapter 12. Optionally fit with a small smoothing penalty to remove staircase steps.

### Chapter 14

**14.1** Flight time T = 20/30 s; for a symmetric ballistic arc, take-off speed v = gT/2 = 3.27 m/s and rise v²/(2g) = 0.545 m. The listing's apex is 1.649 m; 0.545 m below it is 1.10 m, between the 1.05 m height of the last ground frame and the 1.159 m of the first airborne frame, as expected when take-off falls between two frames.

**14.2** Reaching take-off speed v with a constant net force F − mg over distance s needs (F − mg)s = ½mv², so F = mg + mv²/(2s): the extra force falls as 1/s. Squared force penalises large forces most, so the optimiser lengthens s by crouching, until the crouch limit or the extra cost of supporting body weight for longer balances it.

**14.3** Key the flight as a parabola: put keys at take-off and landing with the right vertical speed (± 3.27 m/s) and an apex key with zero slope at the midpoint, and use handles whose slopes match a constant acceleration of −g; or key only take-off and landing and set the curve between them to a quadratic. Then add an anticipation dip before take-off and an absorption dip after landing, which the optimiser shows are what make the jump read.

**14.4** Change the end constraint to 1.30 m (1.00 m plus the box), change the bounds on the landing frames to 0.90 to 1.35 m, and keep the flight constraint. Landing 30 cm higher needs less descent, so the take-off speed can be lower and the solution spends less effort; expect a smaller crouch and a shorter, smaller landing absorption.

### Chapter 15

**15.1** Near a good transition, neighbouring frame pairs are almost as good, so without the local-minimum test each good transition arrives as a cluster of near-duplicates. They multiply the branching factor at every choice point, so the search explores many walks that look the same and runs much slower.

**15.2** A frame i can only start a transition if five frames follow it in the same clip, and a frame j can only end one if five frames precede it. Frames near a clip's end therefore have no transition out, and continuing runs off the end of the clip, so they are dead ends and the strongly connected core drops them. The listing lost 30 of 450 frames in total, which you can break down per clip by printing which frames fall outside the core.

**15.3** r = v/ω = 1.3/0.9 ≈ 1.44 m. A goal 0.6 m to the side lies inside the circle the character traces when turning as hard as it can, so turning toward it passes around it. The character must first move away and then turn back, which a greedy two-second lookahead does not discover.

**15.4** At each decision, enumerate the transitions available in the next two seconds (say b of them, including continuing), simulate each for two seconds, then enumerate the b′ transitions available after each and simulate those, and choose the first move of the best two-step plan. The cost is about b·b′ rollouts per decision, growing as bᵈ with depth d, which is why branch-and-bound pruning or precomputed tables are needed for deeper plans.

### Chapter 16

**16.1** The Armature modifier computes LBS(p + δ) = M[p + δ; 1] = Mp + Aδ = LBS(p) + Aδ = LBS(p) + (x − LBS(p)) = x. This relies on the Armature modifier being exactly linear blend skinning with normalised weights, applied after the shape key; it is not true with Preserve Volume (dual-quaternion skinning) switched on, for which the bake would need the dual-quaternion blend instead.

**16.2** For R a rotation by θ = 150° about the bone axis, the eigenvalues of 0.5(I + R) in the plane at right angles to the axis are 0.5(1 + e^{±iθ}), with magnitude cos(θ/2) = cos 75° ≈ 0.259, and 1 along the axis. So A⁻¹ amplifies corrections across the limb by 1/0.259 ≈ 3.86. The test's largest posed correction was 122.1 mm; 122.1 × 3.86 ≈ 471 mm, exactly the 0.47 m the operator reported.

**16.3** δ = Aᵀ(AAᵀ + λ²I)⁻¹c. As λ grows, corrections in near-singular directions are limited, so the key at full strength no longer reproduces the target exactly in the collapsed region (the error there grows with λ), while at partial strength and other poses the key's offsets stay bounded and the limb no longer bulges. Choose λ from the largest offset you can accept, for example the limb radius.

**16.4** After baking, compute the largest rest-space offset of the new key and fail if it exceeds a multiple of the local limb thickness, for example one radius (0.1 m here), or more simply a fixed fraction of the mesh's bounding-box size. Also evaluate the mesh with the key at 0.5 at an intermediate pose and fail if any vertex moves further than that threshold from plain skinning.

## Appendix B. Mathematics reference

**Jacobian of a revolute joint.** For a joint at p with unit world axis a and end effector x: ∂x/∂θ = a × (x − p).

**Damped least squares.** Δθ = Jᵀ(JJᵀ + λ²I)⁻¹e minimises |JΔθ − e|² + λ²|Δθ|². Gain per singular value: σ/(σ² + λ²).

**Prioritised IK (two levels).** N₁ = I − J₁⁺J₁ (exact pseudoinverse); Δθ = J₁⁺e₁ + (J₂N₁)⁺(e₂ − J₂J₁⁺e₁).

**Cotangent Laplacian.** (Lw)ᵢ = Σⱼ ½(cot αᵢⱼ + cot βᵢⱼ)(wⱼ − wᵢ); lumped area Aᵢ = ⅓ Σ (areas of triangles at i); Laplace–Beltrami Δ = A⁻¹L.

**Bone heat.** (−Δ + H)wⁱ = Hpⁱ, Hⱼⱼ = c/d(j)² for visible nearest bones, c = 1 in the original paper.

**Biharmonic energy.** wᵀLA⁻¹Lw; bounded biharmonic weights add 0 ≤ w ≤ 1 (and, in the full method, Σw = 1).

**Weighted Kabsch.** Minimise Σᵢ|wᵢ(Rpᵢ + t) − qᵢ|². With p* = Σwᵢ²pᵢ/Σwᵢ², q* = Σwᵢqᵢ/Σwᵢ²: t = q* − Rp*; take the SVD UΣVᵀ = Σᵢ (qᵢ − wᵢq*)(wᵢ(pᵢ − p*))ᵀ and R = U diag(1, 1, det(UVᵀ)) Vᵀ.

**Delta Mush.** x = Dₛ + F(Dₛ)F(Rₛ)ᵀ(p − Rₛ), with Rₛ, Dₛ the smoothed rest and deformed meshes and F an orthonormal frame per vertex.

**ARAP.** E = Σᵢ Σⱼ wᵢⱼ|(p′ᵢ − p′ⱼ) − Rᵢ(pᵢ − pⱼ)|². Local: Sᵢ = Σⱼ wᵢⱼ(pᵢ − pⱼ)(p′ᵢ − p′ⱼ)ᵀ = UΣVᵀ, Rᵢ = VUᵀ (fix reflections). Global: Lp′ = b, bᵢ = Σⱼ (wᵢⱼ/2)(Rᵢ + Rⱼ)(pᵢ − pⱼ).

**Mean value coordinates (2D).** wₖ ∝ (tan(αₖ₋₁/2) + tan(αₖ/2))/|cₖ − x|, normalised.

**Harmonic coordinates.** Δwₖ = 0 inside the cage, wₖ = hat function of vertex k on the cage.

**Projective dynamics step.** (M/h² + Σc wcAcᵀAc)x = (M/h²)y + Σc wcAcᵀpc, y = x + hv + h²g; local step pc = projection of Acx onto its constraint set.

**Long range attachment.** If |xᵢ − aⱼ| > dᵢⱼ (geodesic rest distance), set xᵢ = aⱼ + dᵢⱼ(xᵢ − aⱼ)/|xᵢ − aⱼ|.

**Dynamic follow-the-leader.** pᵢ ← pᵢ₋₁ + L(pᵢ − pᵢ₋₁)/|pᵢ − pᵢ₋₁|, dᵢ = applied displacement; vᵢ = (pᵢ − xᵢ)/Δt + s_damping(−dᵢ₊₁/Δt).

**Displacement and time warps.** c′(t) = c(τ(t)) + d(t), τ monotone (PCHIP), d smooth through keyed offsets.

**Dynamic time warping.** D(i, j) = c(i, j) + min{D(i − 1, j), D(i, j − 1), D(i − 1, j − 1)}; Sakoe–Chiba band |j − im/n| ≤ b.

**Ground force from a height curve.** f/(mg) = (z̈ + g)/g, with z̈ ≈ (zₜ₊₁ − 2zₜ + zₜ₋₁)/h².

**Corrective bake.** δ = A⁻¹(x − LBS(p)), A = Σₖwₖ(linear part of SₖBₖ⁻¹); damped: δ = Aᵀ(AAᵀ + λ²I)⁻¹(x − LBS(p)).

## Appendix C. Shared code and the extension files

### mcommon.py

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

### The Corrective Baker extension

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

## Appendix D. Glossary

| Term | Meaning |
| --- | --- |
| ARAP (as-rigid-as-possible) | Deformation that keeps each vertex's neighbourhood a rotated copy of its rest shape as far as the constraints allow |
| Attachment constraint | A constraint pulling simulated particles toward positions given by the skeleton |
| Band (frequency band) | The part of a signal between two levels of smoothing; bands sum back to the signal |
| Biharmonic function | A function minimising the integral of its squared Laplacian; smoother than harmonic |
| Bone heat | Automatic skin weights from steady-state heat diffusion from bones over the surface |
| Bounded biharmonic weights | Biharmonic weights constrained to lie between 0 and 1 |
| Cage | A coarse closed mesh whose vertices deform a detailed mesh inside it |
| Child hair | A hair generated by interpolating simulated guide hairs |
| Cotangent Laplacian | The discrete Laplace operator on a triangle mesh with cotangent edge weights |
| Critical path | The longest chain of dependencies in a graph; a lower bound on parallel evaluation time |
| Damped least squares (DLS) | An IK step that trades reaching the target against small joint motion with a damping λ |
| Delta Mush | Smoothing a deformation, then adding back rest-pose detail stored in local frames |
| Dirty propagation | Marking a changed node and everything downstream for re-evaluation |
| Displacement warp | Adding a smooth offset curve to a motion so it meets new constraints while keeping its detail |
| Dynamic follow-the-leader (DFTL) | Strand simulation that enforces segment length in one sweep and corrects velocities for momentum |
| Dynamic time warping (DTW) | Dynamic programming that finds the best monotone alignment of two sequences |
| Guide hair | A simulated strand whose motion drives interpolated child hairs |
| Harmonic coordinates | Cage coordinates from Laplace's equation inside the cage; non-negative and interior-local |
| Jacobian | The matrix of partial derivatives of end effector position with respect to joint angles |
| Kabsch method | The SVD solution to the best rotation between two point sets |
| Laplacian coordinate | The vector from a vertex's weighted neighbour average to the vertex |
| Learned deformer | A model that predicts an expensive deformation's difference from skinning, from the pose |
| Linear precision | The property that cage or barycentric coordinates reproduce positions exactly |
| Local–global solver | Alternating independent per-element projections with one global linear solve |
| Long range attachment (LRA) | A unilateral constraint limiting each cloth particle's distance to an attachment point |
| Mean value coordinates (MVC) | Closed-form cage coordinates; can be negative in concave cages |
| Motion graph | A graph of motion clips joined at good transition points, walked to make new motion |
| Null space | Joint motions that do not move the end effector |
| Pose-space corrective | A shape applied as a function of the pose to correct skinning |
| Prioritised IK | IK where lower-priority tasks act only in the null space of higher ones |
| Projective dynamics (PD) | Implicit simulation with constraint projections and a constant, prefactored global matrix |
| Sakoe–Chiba band | A limit on how far a DTW path may stray from the diagonal |
| Simple expression | The subset of driver expressions Blender evaluates without Python |
| Singularity | A configuration where the Jacobian loses rank, such as a fully straight limb |
| Skinning decomposition | Fitting bones, their transforms and skin weights to a mesh animation |
| SSDR | Smooth Skinning Decomposition with Rigid Bones (Le and Deng, 2012) |
| Spacetime optimisation | Solving for a whole motion at once under physical laws and keyed constraints |
| Strongly connected component | A set of graph nodes each reachable from every other |
| Time warp | A monotone map from new time to old time that retimes a motion |
| Unilateral constraint | A constraint that acts only when violated in one direction |

## Appendix E. Sources and further reading

Every source below was opened and checked for this edition. Facts about software describe the versions named in the preface.

### Posing mathematics

- Samuel R. Buss, *Introduction to Inverse Kinematics with Jacobian Transpose, Pseudoinverse and Damped Least Squares methods*, unpublished survey. [Author's page](https://mathweb.ucsd.edu/~sbuss/ResearchWeb/ikmethods/index.html)
- Samuel R. Buss and Jin-Su Kim, "Selectively Damped Least Squares for Inverse Kinematics", *Journal of Graphics Tools* 10(3), 2005, pp. 37–49. [Author's page](https://mathweb.ucsd.edu/~sbuss/ResearchWeb/ikmethods/index.html)
- Paolo Baerlocher and Ronan Boulic, "An inverse kinematics architecture enforcing an arbitrary number of strict priority levels", *The Visual Computer* 20, 2004, pp. 402–417. [DOI record](https://unpaywall.org/10.1007%2FS00371-004-0244-4)
- Blender 5.3 Manual, Drivers Panel: Simple Expressions. [docs.blender.org](https://docs.blender.org/manual/en/latest/animation/drivers/drivers_panel.html)

### Deformation

- Ilya Baran and Jovan Popović, "Automatic Rigging and Animation of 3D Characters", SIGGRAPH 2007. [Paper](https://people.csail.mit.edu/ibaran/papers/2007-SIGGRAPH-Pinocchio.pdf)
- Alec Jacobson, Ilya Baran, Jovan Popović and Olga Sorkine, "Bounded Biharmonic Weights for Real-Time Deformation", SIGGRAPH 2011. [Project page](https://www.cs.toronto.edu/~jacobson/weblog/1784.html)
- Binh Huy Le and Zhigang Deng, "Smooth Skinning Decomposition with Rigid Bones", *ACM Transactions on Graphics* 31(6), SIGGRAPH Asia 2012. [Project page](https://graphics.cs.uh.edu/ble/papers/2012sa-ssdr/index.html)
- Dem Bones (Electronic Arts SEED), BSD 3-Clause. [Repository (fork of electronicarts/dem-bones)](https://github.com/sergeymakeev/dem-bones)
- Mancewicz, Derksen and Wilson, "Delta Mush: Smoothing Deformations While Preserving Detail", SIGGRAPH 2014 Talks. [SIGGRAPH History Archive](https://history.siggraph.org/?p=138877)
- Binh Huy Le and J. P. Lewis, "Direct Delta Mush Skinning and Variants", *ACM Transactions on Graphics* 38(4), SIGGRAPH 2019. [EA SEED](https://www.ea.com/seed/news/siggraph2019-direct-delta-mush)
- Blender 5.3 Manual, Smooth Corrective Modifier. [docs.blender.org](https://docs.blender.org/manual/en/latest/modeling/modifiers/deform/corrective_smooth.html)
- Olga Sorkine and Marc Alexa, "As-Rigid-As-Possible Surface Modeling", Symposium on Geometry Processing 2007, pp. 109–116. [Eurographics Digital Library](https://diglib.eg.org/handle/10.2312/SGP.SGP07.109-116)
- Michael S. Floater, "Mean value coordinates", *Computer Aided Geometric Design* 20(1), 2003, pp. 19–27, as cited in Tao Ju, Scott Schaefer and Joe Warren, "Mean Value Coordinates for Closed Triangular Meshes", SIGGRAPH 2005. [Ju et al. paper](https://people.engr.tamu.edu/schaefer/research/meanvalue.pdf)
- Pushkar Joshi, Mark Meyer, Tony DeRose, Brian Green and Tom Sanocki, "Harmonic Coordinates for Character Articulation", SIGGRAPH 2007, linked as the original paper from the Blender 5.3 Manual, Mesh Deform Modifier. [docs.blender.org](https://docs.blender.org/manual/en/latest/modeling/modifiers/deform/mesh_deform.html)
- Unreal Engine documentation, ML Deformer Framework. [dev.epicgames.com](https://dev.epicgames.com/documentation/unreal-engine/ml-deformer-framework-in-unreal-engine)

### Simulation

- Sofien Bouaziz, Sebastian Martin, Tiantian Liu, Ladislav Kavan and Mark Pauly, "Projective Dynamics: Fusing Constraint Projections for Fast Simulation", *ACM Transactions on Graphics* 33(4), SIGGRAPH 2014. [Project page](https://users.cs.utah.edu/~ladislav/bouaziz14projective/bouaziz14projective.html)
- David Baraff and Andrew Witkin, "Large Steps in Cloth Simulation", SIGGRAPH 98. [SIGGRAPH History Archive](https://history.siggraph.org/?p=116536)
- Tae-Yong Kim, Nuttapong Chentanez and Matthias Müller-Fischer, "Long Range Attachments: A Method to Simulate Inextensible Clothing in Computer Games", Symposium on Computer Animation 2012. [Paper](https://matthias-research.github.io/pages/publications/sca2012cloth.pdf)
- Matthias Müller, Tae-Yong Kim and Nuttapong Chentanez, "Fast Simulation of Inextensible Hair and Fur", VRIPHYS 2012. [Paper](https://matthias-research.github.io/pages/publications/FTLHairFur.pdf)
- Miklós Bergou, Max Wardetzky, Stephen Robinson, Basile Audoly and Eitan Grinspun, "Discrete Elastic Rods", *ACM Transactions on Graphics* 27(3), SIGGRAPH 2008. [Project page](https://www.cs.columbia.edu/cg/rods/index.html)

### Motion editing and synthesis

- Andrew Witkin and Zoran Popović, "Motion Warping", SIGGRAPH 95. [SIGGRAPH History Archive](https://history.siggraph.org/?p=118725)
- Armin Bruderlin and Lance Williams, "Motion Signal Processing", SIGGRAPH 95. [SIGGRAPH History Archive](https://history.siggraph.org/?p=118724)
- Hiroaki Sakoe and Seibi Chiba, "Dynamic programming algorithm optimization for spoken word recognition", *IEEE Transactions on Acoustics, Speech, and Signal Processing*, 1978, DOI 10.1109/TASSP.1978.1163055. [Summary page](https://bengravell.github.io/knowledge-base/papers/1978_sakoe_dynamic_programming_algorithm_optimization_for/)
- Lucas Kovar and Michael Gleicher, "Flexible Automatic Motion Blending with Registration Curves", Symposium on Computer Animation 2003, pp. 214–224. [Eurographics Digital Library](https://diglib.eg.org/handle/10.2312/SCA.SCA03.214-224)
- Andrew Witkin and Michael Kass, "Spacetime Constraints", SIGGRAPH 88. [Paper copy](https://www.cs.hmc.edu/courses/2006/spring/cs157/papers/spacetime.pdf)
- Lucas Kovar, Michael Gleicher and Frédéric Pighin, "Motion Graphs", SIGGRAPH 2002. [Paper copy](https://perso.liris.cnrs.fr/alexandre.meyer/teaching/master_charanim/papers_pdf/motion_graph.pdf) · [Project page](https://research.cs.wisc.edu/graphics/Gallery/kovar.vol/MoGraphs/)

### Tools

- Blender 5.3 Manual, How to Create Extensions. [docs.blender.org](https://docs.blender.org/manual/en/latest/advanced/extensions/getting_started.html)

### Further reading

The earlier books in this series cover the foundations this book assumes: *3D Animation: From First Keyframe to Demo Reel*, *Advanced 3D Animation* (rotation mathematics, skinning artefacts, springs, runtime IK) and *Expert 3D Animation* (runtimes, position-based dynamics, motion matching, learned motion, pipelines).
