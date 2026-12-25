# Expert 3D Animation: Procedural Motion, Runtime Systems and Animation Technology

The third book after *3D Animation: From First Keyframe to Demo Reel* and *Advanced 3D Animation* · Dec 25, 2026

## Preface

The first book in this series taught the craft of animation from a bouncing ball to a demo reel. The second took each part of that craft to a senior level: rotation mathematics, creatures, acting, deformation, directable dynamics, runtime IK, inertialisation, a first motion-matching search, physics-based characters and studio pipelines. This book is about the systems that sit underneath all of that, and about the people who design and build them.

An expert in animation today is rarely only a performer of motion. The senior animators, technical animators, animation programmers and animation directors who shape a game or a film also decide how a character’s motion is evaluated, compressed, synchronised, simulated, captured, cleaned, learned from and delivered. This book teaches those decisions by building working versions of each system, measuring them, and explaining the trade-offs a production team weighs when it chooses one.

### Who it is for

1. **Readers of the first two books** who want the step from senior animator to animation technology lead.
2. **Technical animators** who want to understand the engine side as well as the rig side.
3. **Animation and gameplay programmers** who want the animator’s view of the systems they build.
4. **Animation directors and supervisors** who need to judge proposals for motion matching, procedural systems, machine-learned motion, crowds, USD pipelines or virtual production, and ask the right questions about them.

### What this book assumes

Everything in *Advanced 3D Animation*: quaternions and the Euler filter, gait diagrams, space switching, linear and dual-quaternion skinning, pose-space correctives, FACS rigs, the f, ζ, r spring follower, analytic two-bone IK, additive layers, inertialisation, the basic motion-matching search, PD-controlled ragdolls and caches. When this book builds on one of those, it names the chapter instead of teaching it again. You should also be comfortable reading Python and NumPy.

| You want | Where it is |
| --- | --- |
| Keys, curves, rigs, cycles, acting, export | *3D Animation*, chapters 1 to 17 |
| Rotation mathematics, deformation, springs, runtime IK, inertialisation, a first motion-matching search, physics and ML overviews, pipelines and supervision | *Advanced 3D Animation*, chapters 1 to 16 |
| The engines, procedural systems, data, learning and production technology underneath | This book |

### How the book is organised

| Part | Chapters | What you build and learn |
| --- | --- | --- |
| I. The animation runtime | 1 to 4 | How an engine evaluates a pose graph, synchronised blending and 2D blend spaces, a production motion-matching system, and animation compression measured where errors show |
| II. Procedural and physical motion | 5 to 8 | Procedural locomotion from scratch, position-based dynamics for secondary motion, stable physics characters and balance, and full-body avatars from a headset and two controllers |
| III. Scale and faces | 9 to 10 | Crowds and vertex animation textures, and solving facial capture into rig controls |
| IV. Data and learning | 11 to 12 | Motion data engineering and automatic quality checks, and training small motion models yourself |
| V. Production technology and leadership | 13 to 16 | USD for animation, pipeline engineering and rig regression tests, real-time cinematics and timecode, and leading animation technology |

Each chapter ends with exercises, and Appendix A has worked solutions. Appendix B collects the new mathematics in one place: spring prediction, bounding-box search, quaternion quantisation, XPBD, stable PD control, FABRIK, bounded least squares and drop-frame timecode.

### Tools and versions

The main tool is **Blender 5.3**, as in the earlier books, with **Python 3.13** and **NumPy 2.5** for the algorithms and **OpenUSD 26.11** (the `usd-core` package) for Chapter 13. Game-side material targets **Unreal Engine 5**, **Unity 6** and **Godot 4**, and every runtime algorithm is written out in plain Python so you can port it to any engine.

### How the code was tested

Every listing marked as run was run for this edition: the plain-Python and NumPy listings on Python 3.13 with NumPy 2.5.3, the Blender listings with the `bpy` 5.3.1 module from the Python Package Index, and the USD listings with `usd-core` 26.11. The outputs printed under each listing come from those runs. Timings were measured on the machine that ran them and are there to compare methods with each other, not to predict your hardware. Anything that needs Blender’s interface, a GPU, a game engine, a headset or a capture stage could not be run here and is marked where it appears.

Some listings are abridged to the lines that matter. Where lines are left out, a comment says what they do, and the printed output still comes from the full program.

### A note on judgement

Every system in this book exists to put better motion on screen with less effort. Each one is easy to over-build. Before you build any of them, ask what the audience will see that they cannot see now, and what it will cost the animators who have to work with it. The best animation technology is the kind animators stop noticing because it simply does what they meant.

## Chapter 1. Inside an animation runtime: poses, graphs and update order

Every game engine that plays character animation contains the same few parts, whatever names they go by: a way to store a pose, a graph of nodes that produce and combine poses, a schedule that decides which characters update when, and a final pass that turns local bone transforms into the matrices the skinning shader needs. Animators meet these parts as Unreal Engine’s Animation Blueprints, Unity’s Animator Controller and Playables, or Godot’s AnimationTree. This chapter opens them up, builds a small one, and shows the three ideas that decide its cost: pruning, update order and level of detail.

### What a pose is

A **pose** is one transform per bone. Runtimes almost always store it in **local space**, relative to the bone’s parent, because blending happens there: blending two local rotations of an elbow gives a sensible elbow, while blending two world-space elbow orientations drags in whatever the shoulders were doing. A local transform is usually a rotation quaternion, a translation and a scale, stored in separate arrays (structure of arrays) so the blending code can run over all bones at once with vector instructions.

Three other spaces matter:

| Space | Relative to | Used for |
| --- | --- | --- |
| Local (parent) space | The bone’s parent | Sampling clips, blending, additive layers |
| Component (model, mesh) space | The character’s root | IK, look-at, foot placement, physics hand-off, mesh-space additives |
| World space | The scene | Collision queries, attachments to other objects, camera work |

Converting local to component space means walking the hierarchy from the root down and multiplying each bone’s local transform by its parent’s component transform. Engines store bones in **parent-first order** (every parent before its children), so this is one linear pass over an array with no recursion, and nodes that need component space (IK, for example) convert, work and convert back.

### The pose graph

A **pose graph** (also called an animation graph or blend tree) is a tree of nodes, each of which outputs a pose. Leaves sample clips. Interior nodes blend, layer, add, mask or modify. The root’s output is the final local pose. Most engines also wrap this tree in **state machines**, whose states each contain a sub-graph and whose transitions blend between them.

The listing builds a 13-bone character’s graph out of four kinds of node: a clip, a two-way blend driven by a parameter, a layered blend that applies a second pose only to a bone mask (the upper body), and the hierarchy pass. Each clip counts how many times it is sampled, because sampling compressed clip data is usually the most expensive step in the whole graph.

```python
# c01_pose_graph.py (abridged: clip functions and the timing loop are omitted)
class Blend:                                      # weight parameter read from ctx
    def __init__(self, a, b, param): self.a, self.b, self.param = a, b, param
    def eval(self, t, ctx):
        w = ctx[self.param]
        if w <= 0.0: return self.a.eval(t, ctx)     # prune: never evaluate a dead branch
        if w >= 1.0: return self.b.eval(t, ctx)
        return (1 - w) * self.a.eval(t, ctx) + w * self.b.eval(t, ctx)

class LayeredBlend:                               # layer b over a on masked bones only
    def __init__(self, a, b, mask, param): self.a, self.b, self.mask, self.param = a, b, mask, param
    def eval(self, t, ctx):
        base = self.a.eval(t, ctx)
        w = ctx[self.param]
        if w <= 0.0: return base
        layer = self.b.eval(t, ctx)
        m = np.array([w if i in self.mask else 0.0 for i in range(N)])
        return base * (1 - m) + layer * m

def model_space(local):
    """Accumulate local angles down the hierarchy (parents before children)."""
    out = np.zeros(N)
    for i, p in enumerate(PARENT):               # bones are stored in parent-first order
        out[i] = local[i] + (out[p] if p >= 0 else 0.0)
    return out

graph = LayeredBlend(Blend(idle, Blend(walk, run, "run"), "moving"), wave, UPPER, "wave")
```

To keep the listing short, each bone has one rotation angle instead of a quaternion, so “accumulating” is addition; a real runtime multiplies transforms at the same place. The output shows how many clip samples one frame costs for four sets of parameters, then what update-rate level of detail does to the cost per character.

Output (run):

```text
ctx (moving, run, wave)        samples per frame
  0.0, 0.0, 0.0                       1
  1.0, 0.0, 0.0                       1
  1.0, 0.5, 0.0                       2
  0.5, 0.5, 1.0                       4

LOD  distance  evaluate every  graph evals/s  cost per char (us)
  0   < 10 m    1 frame(s)         60.0           16.2
  1   10-30 m   2 frame(s)         30.0            8.1
  2   30-60 m   4 frame(s)         15.0            4.0
  3   > 60 m    8 frame(s)          7.5            2.0
```

### Pruning: the first optimisation

The first table is the most important result in this chapter. Standing idle costs one clip sample, because the blend nodes see weights of exactly 0 or 1 and evaluate only one branch. Walking blended halfway into a run costs two. Moving halfway between idle and the locomotion blend while waving costs four. A graph with fifty clips in it may sample only two or three on a typical frame, and that is only true if every blend node prunes.

This has a direct consequence for animators and technical animators who build graphs: **weights that hover near zero are expensive**. A blend weight of 0.001, left over from a smoothing filter that never quite reaches zero, keeps a whole branch alive at full cost and contributes nothing visible. Good graphs snap weights to 0 and 1 below a small threshold, and good profiling tools show which branches were evaluated on each frame. Unreal Engine’s Animation Insights and Unity’s Profiler with the animation modules both show this; Godot’s AnimationTree debugger shows the active state and the blend amounts.

### Update and evaluate

Production runtimes split each character’s frame into two phases:

1. **Update**, on the game thread: read gameplay state (speed, aim direction, whether the character is crouching), advance clip times, decide state-machine transitions, fire events and notifies, and compute the blend weights. This phase touches game objects, so it is hard to run in parallel.
2. **Evaluate**, which can run on worker threads: sample the clips, blend the poses, run IK and other pose modifiers, compute component-space transforms and skinning matrices. This phase only reads the decisions update made, so many characters can evaluate at once.

The split explains several rules that seem arbitrary until you know it. Graph logic that reads gameplay objects belongs in update, not in pose nodes. Notifies (footstep sounds, hand-off events) are fired during update from clip time, so they arrive before the pose that shows them is evaluated. And **thread-safe** graph functions, which Unreal Engine asks for explicitly, are ones that can run in the evaluate phase because they do not touch the game world.

### Update order and dependencies

Characters do not move alone. A rider is attached to a horse; a weapon is held by a hand; a camera follows a head; a second character’s hand is placed on the first character’s shoulder. Each attachment is a dependency: the child cannot be evaluated until the parent’s pose for this frame exists. Engines handle this with **tick groups** or explicit prerequisites. Get the order wrong and the attached object lags one frame behind, which shows as a rider who wobbles on the saddle or a sword that trails the hand at speed, a bug that is invisible in slow motion and obvious at full speed.

The rule of thumb: physics and movement first, then the characters others depend on, then the characters and objects that depend on them, then cameras, then anything that reads final bone positions (effects, sound emitters, decals).

### Level of detail for animation

The second table shows **update-rate level of detail** (URO in Unreal Engine terms; Unity and Godot have equivalent settings). A character far from the camera evaluates its graph every second, fourth or eighth frame and interpolates in between. The cost per character falls in proportion. Other animation LOD tools stack on top:

| Technique | What it saves | What to watch |
| --- | --- | --- |
| Update rate (evaluate every n frames) | Graph evaluation | Fast actions look stepped; keep it off for anything the player is fighting |
| Bone LOD (drop fingers, face, twist bones) | Sampling, blending, skinning | Hands that suddenly stop gripping when the LOD changes |
| Skip IK and physics at distance | Pose modifiers, often the most expensive nodes | Feet sinking into slopes far away, which is usually acceptable |
| Simplified graph (a separate cheap graph for crowds) | Everything | Pops when switching; switch only off screen or across a distance band |
| Pre-baked animation on the GPU | All CPU animation work | Covered in Chapter 9 |

The budgets these trade against are tight. A game running at 60 frames per second has about 16.7 ms per frame for everything; animation for all characters might get one or two milliseconds of that across several threads. That is why a single character’s full graph is measured in microseconds.

### Determinism

Multiplayer games and replay systems often need animation to be **deterministic**: the same inputs give the same pose on every machine. Floating-point differences between processors, unordered parallel reductions and random variations seeded differently all break it. Where gameplay depends on animation (a hitbox on a sword swing, a root-motion attack that moves the character), teams either make that part deterministic or make gameplay depend on simpler data, such as the clip’s root curve and named events, rather than on the evaluated pose.

### Exercises

1. **Hidden cost.** Change the context to moving = 1, run = 0.001, wave = 0.002 and count the samples. Propose a rule for snapping weights and show the count it gives.
2. **A fourth layer.** Add an additive “breathing” clip on the chest and head only. Where in the graph does it go, and does it change the pruning behaviour?
3. **Order.** A character carries a lantern whose light flickers with the hand’s motion, and a camera frames the character’s face. List the update order for the character, the lantern, the light and the camera, and explain what the player sees if the camera updates before the character.

## Chapter 2. Synchronised blending: phase, sync markers and blend spaces

The first book blended a walk into a run with a blend space, and the second added inertialised transitions. Both quietly assumed something that is only true if the engine is set up for it: that the two clips are doing the same thing at the same moment. A walk takes 1.1 seconds per cycle and a run 0.7. Blend them by clock time and, a few steps in, the walk’s left foot is planting while the run’s left foot is in the air. This chapter shows exactly what that does to the feet, how engines keep blended clips in step, and how 2D blend spaces choose their weights.

### Measuring the problem

The listing models only the left foot’s height in each clip: planted for the first 60% of the cycle, then one smooth lift. It blends the walk and the run two ways. **Clock** blending samples each clip at the same absolute time. **Synced** blending gives both clips one shared normalised phase (0 to 1 through the cycle) and blends the cycle length instead, so a 50/50 blend has a 0.9 s cycle and both clips plant on the same beat.

```python
# c02_sync.py (core)
def blended_foot(t, w, synced):
    if synced:
        # Sync group: one shared phase; the cycle length is blended, not the clock.
        dur = (1 - w) * WALK["duration"] + w * RUN["duration"]
        pw = pr = t / dur
    else:
        pw, pr = t / WALK["duration"], t / RUN["duration"]
    return (1 - w) * foot_height(pw, WALK["lift"]) + w * foot_height(pr, RUN["lift"])
```

The report measures, over six seconds at 60 frames per second, the share of frames on which the blended foot is planted, the number of lifts per second, and the number of height peaks per complete lift. A clean step has exactly one peak.

Output (run):

```text
blend  mode      foot planted  lifts/s  peaks per lift
 0.0   clock       63.9 %      0.83     1.00
 0.0   synced      63.9 %      0.83     1.00
 0.5   clock       41.9 %      1.33     1.38
 0.5   synced      64.2 %      1.17     1.00
 1.0   clock       64.4 %      1.33     1.00
 1.0   synced      64.4 %      1.33     1.00
```

The pure clips (weights 0 and 1) behave whichever way they are sampled. The halfway blend is where it matters. Blended by clock time, the foot is planted on only 42% of frames instead of about 64%, because one clip is often lifting while the other is planted, and each lift has on average 1.38 peaks: the foot rises, dips and rises again in the air. On screen that is a shuffle, and since the feet are rarely planted the character appears to skate. Synced, the halfway blend keeps the same planted share as the pure clips and one clean peak per lift, at a cadence between the walk’s and the run’s.

### Sync groups and sync markers

Engines solve this in two steps.

1. **Sync groups.** Clips in the same group share one phase. A **leader** (usually the clip with the highest blend weight) advances its own time normally, and **followers** are scaled to stay at the same normalised position. When the weights cross over, leadership passes to the other clip.
2. **Sync markers.** Normalised phase is only right if every clip starts on the same event and has the same rhythm inside the cycle. Real clips do not: a captured run may start on the right foot, or spend proportionally longer in the air. **Markers** placed on named events (left foot down, right foot down) let the engine align clips event by event instead of by percentage. Between two markers, time is mapped linearly; at each marker, the clips are made to agree.

Unreal Engine has both sync groups and sync markers built in; Unity’s blend trees offer 1D and 2D modes (Simple Directional, Freeform Directional and Freeform Cartesian) and keep their children’s normalised time together, and its animation events or curves can carry foot-contact markers for your own systems; Godot’s blend nodes have a sync option that keeps inactive inputs advancing. The animator’s part is consistent clips: cycles that loop cleanly, that start on an agreed event, and that have contact markers placed where the foot actually plants. A marker two frames late becomes a foot that slides for two frames in every blend that uses it.

### Speed: play rate versus stride warping

A blend space covers speeds between its clips by blending. Two further tools cover the speeds in between and beyond:

| Tool | How it changes speed | Looks wrong when |
| --- | --- | --- |
| Play rate | Plays the clip faster or slower, so cadence (steps per second) changes | Pushed beyond about ±20%: legs pedal or move in slow motion |
| Stride warping | Scales the stride length procedurally (moves the feet along the direction of travel and lets IK fix the legs), so cadence stays the same | Pushed too far: the legs straighten or overreach, the hips stop following |
| Both, split | Covers part of the change with each | Rarely; this is what most shipped games do |

A character whose clip moves at 1.4 m/s and needs 1.8 m/s has to cover a 29% speed increase. Play rate alone means 29% faster steps, which reads as hurrying; stride warping alone means 29% longer steps, which reads as lunging. Splitting it (about 13% each, since 1.13 × 1.13 ≈ 1.28) is hard to notice. Unreal Engine ships **Stride Warping** and **Orientation Warping** nodes, the latter of which twists the lower body toward the direction of travel so one forward clip can cover small strafing angles. Rune Skovbo Johansen’s 2009 master’s thesis at Aarhus University, *Automated Semi-Procedural Animation for Character Locomotion*, which this chapter returns to below, is one of the earliest thorough treatments of adapting captured steps to arbitrary speeds and directions with IK.

### Choosing weights in a 2D blend space

A **2D blend space** places clips at points in a parameter space, typically sideways and forward velocity, and blends them according to where the current velocity falls. There are two common ways to turn a position into weights.

**Triangulated barycentric** weights split the space into triangles whose corners are clips (often with a Delaunay triangulation) and take the barycentric coordinates inside whichever triangle contains the point. At most three clips are blended, which is cheap. Unreal Engine’s blend spaces work this way over a triangulation of the sample points.

**Gradient band interpolation**, described by Johansen in the same thesis (section 6.3), gives each clip an influence that falls off linearly toward every other clip, takes the minimum over all of them, and normalises. It does not depend on how the space happens to be triangulated.

```python
# c02_blendspace.py (core)
names = ["idle", "walk_f", "walk_b", "strafe_l", "strafe_r", "run_f"]
P = np.array([[0, 0], [0, 1.4], [0, -1.2], [-1.2, 0], [1.2, 0], [0, 4.0]])  # (x=strafe, y=forward) m/s
TRIS = [(0, 1, 4), (0, 1, 3), (0, 2, 4), (0, 2, 3), (1, 5, 4), (1, 5, 3)]

def gradient_band(p):
    """Johansen (2009), Cartesian form: each sample's influence falls off linearly
    toward every other sample; take the minimum, clamp at 0, normalise."""
    h = np.ones(len(P))
    for i in range(len(P)):
        for j in range(len(P)):
            if i == j: continue
            d = P[j] - P[i]
            h[i] = min(h[i], 1 - np.dot(p - P[i], d) / np.dot(d, d))
    h = np.clip(h, 0, None)
    return h / h.sum()
```

Output (run; weights for four velocities):

```text
query (x, y)     method          idle    walk_f    walk_b  strafe_l  strafe_r     run_f
( 0.0,  1.4)   barycentric      0.00      1.00      0.00      0.00      0.00      0.00
( 0.0,  1.4)   gradient_band    0.00      1.00      0.00      0.00      0.00      0.00
( 0.6,  0.7)   barycentric      0.00      0.50      0.00      0.00      0.50      0.00
( 0.6,  0.7)   gradient_band    0.33      0.33      0.00      0.00      0.33      0.00
( 0.3,  2.5)   barycentric      0.00      0.19      0.00      0.00      0.25      0.56
( 0.3,  2.5)   gradient_band    0.00      0.58      0.00      0.00      0.00      0.42
(-0.9, -0.3)   barycentric      0.00      0.00      0.25      0.75      0.00      0.00
(-0.9, -0.3)   gradient_band    0.20      0.00      0.20      0.60      0.00      0.00
```

Both methods agree exactly on the sample points, and both give sensible weights near the middle of a triangle. The third query is the one to study. Running forward at 2.5 m/s and drifting right at 0.3 m/s falls in the long, thin triangle between walk forward, run forward and strafe right, so the barycentric blend gives the sideways strafe a quarter of the weight. On screen, a little of a sideways stepping walk leaks into a forward run, which shows as crossed feet. Gradient band interpolation blends only the walk and the run, which is what an animator would choose. The fix with a triangulated blend space is to add samples (a run-right clip, or a run-forward-slightly-right clip) so no triangle is long and thin, and to check the triangulation the editor drew rather than trusting it.

The general lessons hold whichever engine you use:

- **Place samples where motion changes character,** not on a uniform grid. A walk changes into a jog quite suddenly around 2 m/s for most people, so a sample there earns its place.
- **Keep the axes in the same units and similar scales,** or the falloffs and triangles will be distorted. Velocity in metres per second on both axes is the usual choice.
- **Direction is an angle, not a position.** For velocities that turn all the way round, Johansen’s polar variant of gradient band interpolation (his section 6.3.1) measures differences in angle and speed separately, which avoids blending a forward and a backward clip into a standstill.
- **Sync everything in the space.** Every clip in a locomotion blend space belongs in one sync group with consistent foot markers.

### Exercises

1. **Late marker.** In `c02_sync.py`, make the run’s foot plant 10% later in its cycle than the walk’s (stance from 0.1 to 0.7 instead of 0 to 0.6) and rerun the synced 50/50 blend. What happens to the planted share and the peaks, and how would sync markers fix it?
2. **Mend the triangle.** Add a run-right clip at (1.2, 4.0) to the blend space, re-triangulate by hand, and recompute the barycentric weights for the query (0.3, 2.5).
3. **Split the speed.** A run clip moves at 3.8 m/s and the game needs 4.6 m/s. Compute the play-rate and stride-warp factors if each covers an equal share of the change, and say which you would bias toward for a heavy armoured character and why.

## Chapter 3. Motion matching in production

*Advanced 3D Animation* (Chapter 10) built the core of motion matching: features for the current velocity and the future root positions, normalised and weighted, and a search for the frame with the lowest cost. That search found the right take for requests the database covered and returned a high cost for requests it did not. This chapter covers what turns that core into a system a game can ship: predicting the trajectory the query asks for, adding pose features, searching fast enough, controlling what the search may choose, and planning the capture that feeds it.

### The parts of a shipping system

| Part | Job |
| --- | --- |
| Database | Every frame of every take, with features precomputed, normalised and stored contiguously |
| Trajectory prediction | Turns player input into the future positions and facings the query asks for |
| Query | Current pose features plus predicted trajectory, built every frame |
| Search | Finds the lowest-cost frame, usually every few frames or when the input changes sharply |
| Transition | Jumps to the chosen frame with inertialisation (Chapter 10 of the second book) |
| Tags and channels | Restrict the search to allowed motions (crouched, injured, carrying, in combat) |
| Correction | Small procedural fixes after the search: orientation and stride warping, foot locking, root adjustments |
| Tooling | Debug drawing of trajectories and costs, logging of poorly matched queries, capture planning |

### Predicting the trajectory

The query’s future positions are a prediction of where the character will be if the player keeps holding the stick as they are now. The prediction has to behave the way a person accelerates: smoothly, without overshooting, faster for small changes and settling exactly on the target speed. A **critically damped spring on velocity** has exactly those properties, and Daniel Holden’s March 2021 article “Spring-It-On: The Game Developer’s Spring-Roll-Call” gives an exact closed form for it, parameterised by a **half-life**: the time it takes to close half of the gap between the current and the desired velocity.

```python
# c03_spring_traj.py
import math

def halflife_to_damping(halflife, eps=1e-5):
    return (4.0 * math.log(2)) / (halflife + eps)

def spring_character_update(x, v, a, v_goal, halflife, dt):
    """Exact critically damped spring on velocity (after Daniel Holden, 'Spring-It-On', 2021).
    Returns position, velocity and acceleration after dt."""
    y = halflife_to_damping(halflife) / 2.0
    j0 = v - v_goal
    j1 = a + j0 * y
    e = math.exp(-y * dt)
    x = e * ((-j1) / (y*y) + (-j0 - j1*dt) / y) + j1 / (y*y) + j0 / y + v_goal * dt + x
    v = e * (j0 + j1 * dt) + v_goal
    a = e * (a - j1 * y * dt)
    return x, v, a

# Check the closed form against tiny explicit steps of the same spring:
# a' = -2y a - y^2 (v - v_goal), v' = a, x' = v
```

The first part of the output checks the closed form against 200,000 tiny explicit integration steps of the same differential equation. The second part predicts where a character walking at 1.4 m/s will be when the player pushes to a 4.0 m/s run, for three half-lives.

Output (run):

```text
check (x, v, a after 0.5 s):
  closed form (0.6389, 2.6862, 4.2371)
  tiny steps  (0.6389, 2.6862, 4.2371)

halflife  future 0.33 s   0.67 s   1.00 s  (metres ahead)   speed at 1 s
  0.1 s      0.97           2.29     3.62                    4.00
  0.2 s      0.74           1.94     3.25                    3.98
  0.4 s      0.58           1.49     2.63                    3.64
```

The closed form agrees with brute-force integration to four decimal places, and because it is exact it gives the same answer at any frame rate and for any prediction horizon, which explicit integration does not. The half-life is the designer’s and animator’s control over how heavy the character feels. At 0.1 s the prediction says the character will be at full speed almost at once, so the search will pick run frames immediately; at 0.4 s the character is still accelerating after a second. The prediction has to match what the capture can deliver. If the actor took half a second to reach a run, a 0.1 s half-life asks the database for an acceleration it does not contain, and the search returns whatever is least wrong.

This raises the central design choice of every motion-matched game, which Holden discusses in his September 2021 article “Code vs Data Driven Displacement”. Either the **simulation** (the spring) moves the character’s capsule and animation follows it, which gives responsive control but can make the feet slide when the two disagree; or the **animation** moves the character through its root motion and the simulation follows, which gives perfect feet and a heavier feel. Most games combine them: the capsule follows the simulation, the visual character follows the animation, and the gap between them is clamped and corrected a little every frame.

Facing is predicted the same way, with a spring on angle (wrapped to the shortest direction) or on a quaternion, often with its own half-life so characters can turn their heads and bodies at a different rate from their travel.

### Pose features

The trajectory says where the character should go; the **pose features** say what the body is doing right now, so the chosen frame continues smoothly from the current one. A common set, in the character’s local frame:

| Feature | Dimensions | Why |
| --- | --- | --- |
| Left and right foot positions | 6 | Choose a frame with the feet in the same place |
| Left and right foot velocities | 6 | Choose a frame with the feet moving the same way (which foot is swinging) |
| Hip velocity | 3 | Match momentum |
| Future root positions at three times (ground plane) | 6 | Where the player wants to go |
| Future facing directions at three times (ground plane) | 6 | Which way the player wants to face |

That is 27 numbers per frame, which is the size used in the next listing. Each group gets a weight that the team tunes by watching: raise the trajectory weights for responsiveness, raise the pose weights for continuity.

### Searching fast

A large database has hundreds of thousands of frames. Comparing every one every frame for many characters is too slow, so systems precompute an **acceleration structure**. A k-d tree works but behaves poorly in many dimensions. A simpler approach, used in Holden’s open-source motion-matching example code, is to store an **axis-aligned bounding box** (the minimum and maximum of every feature) for each block of 16 consecutive frames and for each block of 64; the listing follows that two-level arrangement. Consecutive frames of capture are similar, so the boxes are tight. For any query, the lowest possible cost of anything inside a box can be computed from the box alone; if that bound is already worse than the best frame found so far, the whole block is skipped.

```python
# c03_mm_aabb.py (core: synthetic 60,000-frame database, 27 features)
def box_bound(q, lo, hi):
    """Lowest possible cost of any frame inside the box."""
    d = np.maximum(0, np.maximum(lo - q, q - hi))
    return ((d * W) ** 2).sum(-1)

def pruned(q):
    best, best_i, evaluated = np.inf, -1, 0
    lb_large = box_bound(q, large_lo, large_hi)
    for L in np.argsort(lb_large):                    # most promising boxes first
        if lb_large[L] >= best: break
        for s in range(L * 4, L * 4 + 4):
            if box_bound(q, small_lo[s], small_hi[s]) >= best: continue
            blk = F[s * SMALL:(s + 1) * SMALL]
            c = (((blk - q) * W) ** 2).sum(1)
            evaluated += SMALL
            i = int(np.argmin(c))
            if c[i] < best: best, best_i = c[i], s * SMALL + i
    return best_i, evaluated
```

The database is synthetic: 60,000 frames (about 33 minutes at 30 fps) of 27 features that drift smoothly over time, with a new take every minute, which mimics the way captured features behave. The 200 queries are database frames with noise added, standing in for a live character that is close to, but never exactly on, a captured frame.

Output (run):

```text
brute force:    60000 frames compared per query (100.0 %),   7.50 ms
box pruned :      133 frames compared per query (  0.2 %),   0.28 ms
same answer for all 200 queries: True
```

The pruned search compares about 0.2% of the frames and returns exactly the same answer as the brute-force search for every query, because the bound can never skip the true best frame. The timing ratio here is smaller than the frame-count ratio because Python’s loop overhead dominates the pruned search; in compiled engine code the saving is closer to the frame ratio. Real feature data is less tidy than this synthetic set, so expect to compare more frames in practice, but the method stays exact.

Three more savings are standard:

- **Search less often.** Search every few frames (every 0.1 s is common) and immediately when the input changes sharply, and let the current clip play in between.
- **Skip the current neighbourhood.** If the best frame is within a few frames of where the character already is, keep playing instead of jumping, which avoids tiny, constant transitions.
- **Learned motion matching.** As the second book described, Holden and colleagues’ 2020 method replaces the database with small neural networks for memory-limited platforms.

### Tags, channels and rules

Unconstrained, the search will happily choose a crouched frame for a standing character if its features happen to match. Production systems attach **tags** to frame ranges (standing, crouched, injured, carrying a box, combat-ready, not-for-locomotion) and give each query a set of allowed tags. Frames outside it are excluded before the search, either by splitting the database into separate indexes per tag set or by adding an infinite cost. Tags also mark ranges that should never be entered mid-way (the first frames of a take while the actor was still standing still, the end where they walk out of the volume).

Engines ship this as part of their motion-matching tools. Unreal Engine 5’s **Pose Search** plugin (with its Motion Matching node and pose search databases and schemas) and the free Game Animation Sample project that Epic Games released in June 2024, with more than 500 animations, show a complete setup with predicted trajectories, databases, schemas of weighted channels and debug tools. Unity does not ship a built-in motion-matching system; teams use their own systems or third-party packages.

### Planning the capture

The cost is a coverage report, as the second book showed, and production teams act on it with a **dance card**: a list of moves for the actor to perform that covers every speed, turn angle, start, stop and pivot the game needs. A typical locomotion dance card covers:

1. Starts from idle into walk, jog and run, in eight directions.
2. Stops from each speed, with both feet leading.
3. Plants and pivots: 45, 90, 135 and 180 degree direction changes at each speed.
4. Circles and figure-eights of several radii at each speed (they fill the gentle-turn space that straight lines miss).
5. Strafing in all directions with the facing held, and transitions between facings while moving.
6. Long, varied, unstructured movement, which fills the gaps between the planned moves.

Log every search whose cost is above a threshold during play-testing, together with the requested velocity and turn rate. Plotted, those logs show exactly which parts of the dance card need another take.

### What animators do on a motion-matching team

Motion matching does not remove animators; it moves their work. They direct the capture (performance, style, character), clean takes so that every frame is usable (a single bad frame will be found by the search and used), tag ranges, tune weights by eye, author the non-locomotion actions that sit on top, and hand-key the moves an actor cannot perform. The quality bar for raw data rises, because the search uses everything.

### Exercises

1. **Match the actor.** A captured start reaches 90% of run speed 0.6 s after leaving idle. What half-life gives the same, if the spring starts from rest? (The spring’s velocity gap after time t is (1 + yt)e^(−yt) times the initial gap, with y as in the listing.)
2. **Tags.** Add a column of tags to the synthetic database (standing for most frames, crouched for one take in four) and make the pruned search respect them by skipping excluded blocks. How should the bounding boxes change so tagged blocks are still pruned efficiently?
3. **Dance card.** Write a dance card for a character who also walks while carrying a heavy box, listing what can be shared with the normal locomotion set and what has to be captured again.

## Chapter 4. Animation compression, measured where it shows

Animation data is one of the largest parts of a game. A 70-bone character sampled at 30 frames per second, storing a rotation, a translation and a scale for every bone, needs about 2,100 transforms a second of animation, and a game may have thousands of clips for dozens of characters. Engines compress it, and the compression decides what animators see: a slow, invisible drift of a hand off a weapon grip, a foot that slides on a planted step, fingers that tremble. The second book named the three standard tools in a paragraph. This chapter measures them, and shows why the error has to be measured at the ends of the chain, in object space, not bone by bone.

### Where the bytes go

Uncompressed, a rotation is four 32-bit floats (16 bytes), a translation three (12 bytes) and a scale three (12 bytes). Compression attacks four things:

1. **Channels that never change.** Scale is constant on almost every bone, and translation is constant on every bone that only rotates. Storing one value instead of a track removes most of the data before anything clever happens.
2. **Range.** A track that only moves a little can be stored relative to its own minimum and range (**range reduction**), so every bit of precision is spent where the values actually are.
3. **Precision per value**: quantisation.
4. **Number of samples**: key reduction, or curve fitting.

### Quantising rotations: smallest three

A unit quaternion has four components, but they satisfy w² + x² + y² + z² = 1, so one of them can be recomputed from the other three. The **smallest-three** encoding stores the index of the largest component in two bits and drops it, flips signs so the dropped component is positive (q and −q are the same rotation), and quantises the remaining three. Because the dropped one is the largest, the others always lie between −1/√2 and +1/√2, so the quantisation range is small and fixed.

The listing animates a seven-bone arm chain (clavicle, upper arm, forearm, hand and three finger segments, 0.92 m in total) for two seconds, compresses every key at several bit depths and measures the error at the fingertip.

```python
# c04_compress.py (quantisation part)
def smallest_three(q, bits):
    q = q * np.where(q[np.arange(len(q)), np.abs(q).argmax(1)] < 0, -1, 1)[:, None]
    big = np.abs(q).argmax(1)
    lim, levels = 1/np.sqrt(2), 2**bits - 1
    out = np.empty_like(q)
    for i, (qi, k) in enumerate(zip(q, big)):
        rest = np.delete(qi, k)
        rest = np.round((rest + lim) / (2*lim) * levels) / levels * 2*lim - lim
        full = np.insert(rest, k, np.sqrt(max(0.0, 1 - (rest**2).sum())))
        out[i] = full
    return out
```

Output (run, first part):

```text
smallest-three   bytes/key   fingertip error (max)
  16 bits/comp     6.25         0.04 mm
  12 bits/comp     4.75         0.74 mm
  10 bits/comp     4.00         2.83 mm
   8 bits/comp     3.25        12.21 mm
   6 bits/comp     2.50        47.43 mm
```

Every two bits removed from each component multiplies the error by about four, as you would expect from halving the step size twice. Twelve bits per component (4.75 bytes a key, against 16 uncompressed) keeps the fingertip within a millimetre; eight bits puts it more than a centimetre off, which is visible on a hand resting on a table. Errors are largest at the fingertip because every bone’s small rotation error is carried to the end of the chain by the bones after it.

### Key reduction: judge the error where it shows

The obvious way to reduce keys is bone by bone: for each track, delete every key that can be recovered by interpolating its neighbours within some angle tolerance. The problem is that an angle means different things on different bones. Half a degree at the clavicle can move the fingertip 8 mm, because the fingertip can be up to 0.92 m from the clavicle joint; half a degree on the last finger segment moves it a fraction of a millimetre.

The listing compares that per-bone rule with one that judges every deletion by what it does to the fingertip in object space, processing bones from the root outward so later decisions see the errors earlier ones left.

```python
# c04_compress.py (key reduction part, abridged: quaternion helpers and FK omitted)
def reduce_track(track, ok):
    """Greedy: try deleting each interior key; keep the deletion if ok() still holds."""
    keep = list(range(len(track)))
    for f in range(1, len(track) - 1):
        trial = [k for k in keep if k != f]
        if ok(rebuild(track, trial)): keep = trial
    return keep

for tol_mm in (1.0, 5.0):       # judged at the fingertip, in object space, root first
    Qc = Q.copy(); kept = 0
    for b in range(NB):
        def ok(tr, b=b):
            trial = Qc.copy(); trial[:, b] = tr
            return err_mm(trial) < tol_mm
        k = reduce_track(Q[:, b], ok)
        Qc[:, b] = rebuild(Q[:, b], k); kept += len(k)
```

Output (run, second part):

```text
key reduction rule                       keys kept   fingertip error (max)
  per bone, 0.5 deg local tolerance          305         8.75 mm
  per bone, 2.0 deg local tolerance          177        33.97 mm
  object space, 1.0 mm at the fingertip      305         0.98 mm
  object space, 5.0 mm at the fingertip      153         4.97 mm
  (uncompressed: 427 keys)
```

With the per-bone 0.5 degree rule, the clip keeps 305 of its 427 keys and the fingertip ends up nearly 9 mm off. The object-space rule keeps exactly the same number of keys and holds the fingertip under 1 mm: same size, nine times more accurate, because it spends keys on the bones near the root, where small errors grow large, and removes them from the fingers, where they do not matter. At a looser setting the gap is even wider: the per-bone 2 degree rule keeps 177 keys for a 34 mm error, while the 5 mm object-space rule keeps fewer keys (153) for a seventh of the error.

This is the central idea behind modern compression libraries. Nicholas Frechette’s open-source **Animation Compression Library** (ACL), which Unreal Engine has used as its default animation codec since version 5.3 after years as a plugin, measures error on **virtual vertices**: as Frechette described in a 2016 article on measuring accuracy, two points placed at a fixed distance from each bone, at right angles to each other, transformed through the full object-space hierarchy, standing in for the skin the bone moves. A clip is compressed as far as possible while no virtual vertex moves more than the error threshold. ACL also chooses a bit rate per track automatically (a search he described in a 2017 article on advanced quantisation), so a slowly drifting clavicle can use few bits and a fast wrist many.

### Practical rules for animators and technical animators

- **Set error thresholds in distance, not degrees,** and set them per skeleton or per clip type. Hands holding props, feet on the ground and faces need tighter thresholds than a body flailing in a ragdoll.
- **Mark contacts as special.** Feet, hands on weapons and anything that touches something else should be checked at the contact point. Some engines let you raise the precision of named bones.
- **Watch long chains.** Tails, tentacles and long spines amplify root error the same way arms do.
- **Keep bind poses and scale sane.** Huge or tiny scales and translations push values outside the range the codec expects. A character modelled 100 times too large compresses badly.
- **Don’t compress twice.** Reducing keys in the DCC (Blender, Maya) and then compressing in the engine stacks two sets of errors. Export dense, baked keys and let the engine’s codec, which knows its own error metric, do the work.
- **Check on the character, in context.** Play compressed clips on the final mesh with props attached, slowly and at full speed, and look at contacts. Engines show the compressed result next to the source and report the measured error.

### Curves instead of keys

Some codecs fit curves (splines or polynomials) to each track or remove samples; others keep every sample and rely on quantisation and range reduction, because simply laid-out samples make decompression fast and predictable: the runtime knows exactly where the two samples it needs live. ACL keeps every sample; Frechette’s 2019 series “Pitfalls of linear sample reduction” argues that this gives little metadata, consistently fast decompression and fewer cache misses than sample-removal codecs. Fitted curves compress more for smooth motion but cost more to decode and can ring around sharp changes such as contacts. Which wins depends on whether memory or CPU time is the tighter budget on the platform.

### Root motion and precision

Root motion tracks deserve their own care: an error of a millimetre a frame in a root translation becomes a character who drifts tens of centimetres over a long clip. Store root motion at high precision, or as a separate, lightly compressed curve, and check that a long walk ends where the uncompressed one does.

### Exercises

1. **Mixed precision.** Change the quantisation so the clavicle and upper arm use 14 bits and the finger segments 8. What is the fingertip error, and how many bytes per frame does it save against 12 bits everywhere?
2. **Leaf first.** Run the object-space key reduction from the fingertip inward instead of from the root outward. Does it keep more or fewer keys for the same tolerance, and why?
3. **Contact check.** Write a function that takes a compressed and an uncompressed clip and a list of frames on which the hand holds a cup, and reports the largest hand displacement on those frames only. Why is that a better acceptance test for a cup-drinking clip than the maximum over the whole clip?

## Chapter 5. Procedural locomotion from first principles

Some characters cannot be captured and are too varied to key: a spider robot that has to walk over any rock in an open world, a creature with a different number of legs in every level, a mech whose legs the player builds. For these, games generate locomotion procedurally. The feet are planned and placed by code, and the body follows the feet. The second book showed gait diagrams (Chapter 2) and runtime foot placement for clips (Chapter 10). This chapter builds a complete procedural walker from nothing: gait timing, step planning, swing arcs, a body that rides on its feet, and an IK rig baked in Blender.

### The four parts of a procedural walker

1. **A gait clock** gives each leg a phase. Its **duty factor** says what fraction of the cycle the foot is on the ground, and **phase offsets** between legs give the gait (Chapter 2 of the second book).
2. **A step planner** decides where each foot will land when it lifts off. The usual target is where the foot’s rest position under the hip will be when the foot lands, plus half a stance of travel, so the foot lands ahead of the hip and finishes its stance behind it, exactly like a real step.
3. **A swing trajectory** moves the foot from lift-off to landing along an arc, with an eased start and end.
4. **A body solver** places the body from where the feet are, not the other way round: height from the planted feet, pitch and roll from the plane they define, and small extra motions (bob, sway, lean into turns) on top.

Most procedural locomotion bugs come from breaking that order: a body that follows a script while the feet try to keep up looks like a puppet dragged across the ground.

### A walking hexapod

The listing walks a six-legged robot along a curving path over bumpy ground for eight seconds. It uses an alternating tripod gait (three legs swing while the other three stand) with a duty factor of 0.5, a one-second cycle and a speed of 0.5 m/s, so each stride is 0.5 m.

```python
# c05_proc_gait.py (core of generate(); path, terrain and setup omitted)
for f in range(n):
    t = f / FPS
    for leg in REST:
        ph = (t / PERIOD + OFFSET[leg]) % 1.0
        if ph < DUTY:                              # stance: the foot does not move
            feet[leg][f] = swing_to[leg]; planted[leg][f] = True
            swinging[leg] = False
            continue
        u = (ph - DUTY) / (1 - DUTY)               # 0..1 through the swing
        if not swinging[leg]:
            # Lift-off: plan the landing. Aim at where the rest position will be when
            # the foot lands, plus half a stance of travel, so it lands ahead of the hip.
            t_land = t + (1 - u) * PERIOD * (1 - DUTY)
            _, _, vel = body_path(t_land)
            tgt = rest_world(leg, t_land) + vel * PERIOD * DUTY / 2
            swing_from[leg] = swing_to[leg].copy()
            swing_to[leg] = np.array([*tgt, ground(*tgt)])
            swinging[leg] = True
        a, b, s = swing_from[leg], swing_to[leg], smoothstep(u)
        pos = a + (b - a) * s
        pos[2] += LIFT * math.sin(math.pi * u)     # arc over the straight line
        feet[leg][f] = pos
# Body: height, pitch and roll from a plane through the planted feet.
```

Output (run):

```text
frames 241, landings 48, fewest feet planted at once 3
largest frame-to-frame slide of a planted foot: 0.0 mm
largest distance of a foot from its rest point: 0.276 m
first two seconds:
  t (s)   body z   pitch  roll   L1 z    L1 planted
  0.00   0.220   11.2   -0.7   0.056   True
  0.17   0.238   11.2   -0.7   0.056   True
  0.33   0.255   11.2   -0.7   0.056   True
  0.50   0.272    9.8   -0.1   0.056   False
  0.67   0.287    9.8   -0.0   0.153   False
  0.83   0.303    9.8    0.0   0.205   False
  1.00   0.318    8.9   -0.5   0.163   True
  1.17   0.332    8.9   -0.4   0.163   True
  1.33   0.345    8.9   -0.4   0.163   True
  1.50   0.359    5.4    1.4   0.163   False
  1.67   0.367    5.3    1.5   0.240   False
  1.83   0.375    5.3    1.5   0.254   False
  2.00   0.383    3.5    0.5   0.192   True
```

The statistics are the acceptance tests every procedural walker should print. A planted foot never moves (0.0 mm of slide), which is the whole point: the feet are fixed in the world and the body travels over them. At least three feet are always down, so the robot is statically stable throughout. No foot strays more than 0.276 m from its rest point under the hip; the largest values come from the very first steps, which start from feet placed at rest rather than ahead, and that maximum is what sets how long the legs must be. The table shows left front foot L1 standing for half a second, then swinging up 8 cm above the line between its old and new footholds and landing 0.1 m higher, because the ground rises ahead.

The body climbs smoothly as the ground rises, but its pitch and roll change in small jumps (11.2 to 9.8 degrees at 0.5 s, 8.9 to 5.4 at 1.5 s), because the plane is fitted to a different tripod after each swap. On a robot that reads as a mechanical shudder, which can be the right character; on a creature it should be smoothed with the second book’s f, ζ, r follower, which is the first exercise.

### Putting it on a rig

The generator produces only points: foot positions and a body transform. The Blender listing builds a six-legged armature with a thigh and a shin per leg, puts an IK constraint on each shin aimed at an empty, keys the body and the six empties for all 241 frames, then evaluates every frame and measures how far each foot bone ends from its target.

```python
# c05_blender_hexapod.py (abridged: armature building omitted)
for leg in REST:
    e = bpy.data.objects.new("foot_" + leg, None)
    scene.collection.objects.link(e)
    c = rig.pose.bones["shin_" + leg].constraints.new("IK")
    c.target, c.chain_count = e, 2

rig.rotation_mode = "XYZ"
for f in range(len(body)):
    _, h, _ = body_path(f / FPS)
    rig.location = body[f]
    rig.rotation_euler = (tilt[f, 1], -tilt[f, 0], h)          # roll, -pitch, heading
    rig.keyframe_insert("location", frame=f + 1)
    rig.keyframe_insert("rotation_euler", frame=f + 1)
    for leg, e in targets.items():
        e.location = feet[leg][f]
        e.keyframe_insert("location", frame=f + 1)
```

Output (run in `bpy` 5.3.1):

```text
keyed 241 frames on the body and six foot targets
leg lengths (thigh, shin): (0.205, 0.349) m
frames x legs where a target was out of reach: 0
largest foot-to-target error after IK: 0.01 mm at frame 18, leg L3
saved hexapod.blend
```

Every target was within reach of its leg on every frame and the IK solver put every foot within a hundredth of a millimetre of it. The saved file plays in Blender like a keyed animation, so an animator can now refine it: add anticipation before a swing, an overshoot at landing, a hesitation before a big step. This is the most productive way to use procedural motion in film and cinematics: generate the hard part (hundreds of correct footfalls on uneven ground) and keep the animator in charge of the performance. In a game, the same generator runs every frame instead of being baked, with the engine’s IK nodes (Unreal Engine’s Control Rig, Unity’s Animation Rigging two-bone IK constraint, Godot’s skeleton modifiers) doing the last step.

### Making it alive

A walker that only satisfies these constraints looks like a machine, which is right for a machine. For a creature, layer these on top:

| Layer | How | Effect |
| --- | --- | --- |
| Body bob and sway | Add a small vertical and sideways offset in phase with the steps | Weight transfer; the body visibly rides on each push |
| Lean | Tilt the body toward the acceleration and into turns | Momentum and intent |
| Step timing variation | Jitter each leg’s phase and stride slightly; never let two legs move identically | Organic irregularity |
| Swing shape per leg | Higher lifts on front legs, a forward flick at the end of the swing | Character; insects and crabs move very differently |
| Reactions | Shorten the stride and lower the body on steep or unstable ground; stop and probe before a gap | Intelligence |
| Head and antennae | Look ahead along the path, then at points of interest | The creature appears to think about where it is going |

### Step planning that copes with the world

The planner above assumes the ground is everywhere walkable. Real levels have gaps, walls and edges. Production planners add:

- **Foothold search.** Cast rays down around the ideal target and pick the nearest acceptable point (flat enough, not a moving object, not too far below), scoring candidates by distance from the ideal and by surface quality.
- **Reach and overstretch limits.** If no foothold is within reach, take a shorter step, hold the foot until the body is closer, or change gait.
- **Emergency steps.** If the body has moved so far that a planted foot is about to exceed its reach (the character was pushed, or the path turned sharply), let that foot step immediately, out of turn. This one rule fixes most of the broken poses that procedural walkers produce when gameplay moves them unexpectedly.
- **Gait switching.** Switch from a tripod to a wave gait (one leg at a time) on dangerous ground or at low speed, because it keeps five feet down instead of three.

David Rosen’s GDC 2014 Animation Bootcamp talk “An Indie Approach to Procedural Animation”, about the game *Overgrowth*, is a widely watched demonstration of how far a small number of hand-made key poses combined with procedural interpolation and physics can go; it complements the purely generated approach here.

### When procedural is the wrong choice

Procedural locomotion is excellent at being correct and poor at being specific. A captured or hand-keyed human walk carries personality that a generator cannot invent. The best results usually come from hybrids: authored cycles for the body’s rhythm and character, with procedural foot planting, terrain adaptation and step planning applied on top, which is exactly what the semi-procedural locomotion work cited in Chapter 2 did with captured human steps.

### Exercises

1. **Smooth the shudder.** Pass the body’s pitch and roll through the second book’s `SecondOrder` follower (f = 2 Hz, ζ = 1, r = 0) and report the largest frame-to-frame change in pitch before and after.
2. **Wave gait.** Change the phase offsets to a wave gait (L3, L2, L1, R3, R2, R1 at sixths of the cycle) with a duty factor of 5/6, and report the fewest feet planted at once and the largest distance of a foot from its rest point at the same speed. What has to change in the legs?
3. **Emergency step.** Add a sideways shove at t = 4 s (the path jumps 0.2 m to the left over two frames) and an emergency-step rule: any planted foot more than 0.3 m from its rest point lifts at once. Count how many emergency steps happen.

## Chapter 6. Position-based dynamics for secondary motion

Tails, ears, antennae, cables, hair strands, capes and loose straps are the secondary motion that makes a character feel physical. The second book (Chapter 7) built a directable spring follower and showed how to blend simulation with keys. Springs are perfect for one value or a short chain. For longer chains, anything that collides, and anything that has to stay a fixed length, games and real-time tools now mostly use **position-based dynamics** (PBD) and its successor **XPBD**. This chapter explains why, builds both, and shows the two techniques that make a simulation obey an animator: a soft pull toward the animated pose and collision with the body.

### The idea

A conventional simulation computes forces, turns them into accelerations, and integrates them into velocities and positions. Stiff springs need tiny time steps or they explode. Position-based dynamics turns this round:

1. Predict where each particle would go under its velocity and gravity alone.
2. Move the predicted positions directly until they satisfy every **constraint**: this segment must be 9 cm long, this point must stay outside the leg, this point should be near the animated pose.
3. Set the new velocity to the distance actually moved divided by the time step.

Because the solver only ever moves positions toward valid states, it cannot explode, and constraints such as fixed lengths and collisions are exact by construction. Matthias Müller, Bruno Heidelberger, Marcus Hennix and John Ratcliff introduced the method (presented in 2006, published in the *Journal of Visual Communication and Image Representation* in 2007), and it spread quickly through games because it is fast, stable and easy to control.

### The flaw in plain PBD, and the fix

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

### Making the simulation obey the animation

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

### Baking to bones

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

### Beyond chains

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

### Exercises

1. **Your own compliance.** Find the PBD stiffness k that makes the hanging chain match XPBD’s 1.270 m at 30 Hz with 5 iterations, then report what that k gives at 60 Hz. What does this mean for a game that runs at 30 fps on one platform and 60 on another?
2. **Paint the goal.** Make the goal compliance vary along the tail, from 0.01 at the root to 1.0 at the tip, and report how far the tip strays from the animation compared with a uniform 0.2.
3. **Stiffer bake.** Raise the length passes from 4 to 16 and report the segment length range and the baked bone-tip error. What does it cost?

## Chapter 7. Physics characters: stable control, balance and recovery

The second book (Chapter 12) built an active ragdoll arm: a PD motor at the shoulder following keyed animation, with inverse dynamics added so soft gains could still track the keys. Two problems stop that approach from scaling to a whole body in a game. The first is numerical: stiff gains at a game’s time step make an explicit PD controller explode. The second is physical: a body that follows a standing animation with soft motors falls over, because nothing in a joint-by-joint controller knows about balance. This chapter fixes both, then shows how production systems blend physics and animation.

### Why stiff motors explode

A PD motor computes torque from the error now and applies it over the coming time step. If the gains are high and the step is long, the correction overshoots the target by more than the original error, the next correction overshoots by more again, and the joint spins away. The limit is roughly that the step must be shorter than about two divided by the joint’s natural frequency √(kₚ / I). A game stepping physics at 60 Hz hits that limit at quite modest gains for light parts such as hands and fingers.

**Stable PD**, by Jie Tan, Karen Liu and Greg Turk (2011), evaluates the PD terms at the *end* of the step instead of the start, using the position and velocity the joint will have after it. That turns the controller into a small implicit equation, which for one joint can be solved in closed form. The paper’s own formulation predicts the next position from the current velocity and is stable whenever k_d ≥ kₚΔt; the listing uses the fully implicit form, which evaluates position and velocity together at the end of the step and needs no such condition.

```python
# c07_spd.py (one step)
kd = 2 * math.sqrt(kp * I)            # critical damping for these gains
...
if stable:
    # Evaluate the PD terms at the END of the step (position and velocity after
    # it), the idea of Tan, Liu and Turk's stable PD, and solve for the new
    # velocity in closed form: (I + dt*kd + dt^2*kp) v' = I v + dt*(kp*(qt - q) + tg)
    qd = (I * qd + DT * (kp * (qt - q) + tg)) / (I + DT * kd + DT * DT * kp)
else:
    qdd = (kp * (target(t) - q) - kd * qd + tg) / I
    qd += DT * qdd
q += DT * qd                      # semi-implicit Euler position update
```

The arm is the second book’s 3 kg, 0.6 m rod following the same keyed swing from hanging to horizontal and back, but now at 60 steps per second instead of 240, with critically damped gains.

Output (run; largest tracking error over the swing):

```text
   kp      kd     explicit PD error    stable PD error
    50     8.5        40.67 deg           40.56 deg 
   300    20.8        19.13 deg           19.18 deg 
  1000    37.9      4428.69 deg           10.74 deg 
  3000    65.7       unstable             6.23 deg 
 10000   120.0       unstable             3.41 deg 
100000   379.5       unstable             1.07 deg 
```

At low gains both controllers behave the same: soft and laggy. At kₚ = 1,000 the explicit controller has already lost control and spun thousands of degrees, and above that it diverges. The stable controller stays well behaved at any gain and tracks better and better as the gains rise, down to about 1 degree. This is why physics engines commonly solve joint drives implicitly, inside the constraint solver, rather than applying them as explicit forces, and why the gains an animator sees in an engine are rarely the raw numbers in a textbook.

Stable control removes the explosion but not the trade-off from the second book: high gains still make a character react to impacts like a statue. The usual answer remains the one shown there: soft gains plus a feed-forward torque from the animation (inverse dynamics or the engine’s equivalent), with gains raised only on the joints that must hold a pose firmly.

### Balance: the capture point

Standing is not a joint-level problem. A standing human is an inverted pendulum: the centre of mass sits about 0.9 m above the feet, and the only way to keep it there is to move the **centre of pressure** (the point under the feet where the ground pushes back) by shifting weight between heel and toe. The centre of pressure can only be inside the **support polygon**, the area of the feet on the ground.

Robotics research gave animation a compact tool for this, the **capture point** (Jerry Pratt and colleagues, 2006): for a linear inverted pendulum with centre-of-mass position x, velocity v and height z, the point ξ = x + v / ω, where ω = √(g / z). If the capture point is inside the support polygon, the body can come to rest by shifting weight alone. If it is outside, it cannot: the character must step, and stepping onto the capture point stops it.

The listing pushes a simulated standing character forward with increasing force (as an instant change in velocity) and lets an ankle controller try to recover by moving the centre of pressure within a foot that reaches 5 cm behind and 15 cm in front of the ankle.

```python
# c07_balance.py (core)
def push_test(dv, seconds=3.0):
    x, v = CENTRE, dv                   # standing over mid-foot, then shoved forward
    for _ in range(int(seconds / DT)):
        xi = x + v / W
        p = min(TOE, max(HEEL, xi + K * (xi - CENTRE)))   # ideal COP, clamped to the foot
        v += DT * W * W * (x - p); x += DT * v
        if abs(x - CENTRE) > 0.5: return False, None       # leaned too far: a fall
    return True, x
```

Output (run):

```text
pendulum frequency 3.30 rad/s; ankle alone can absorb up to 0.33 m/s (capture point reaches the toe)
 push (m/s)  capture point (m)   ankle only     step that centres it (m)
   0.15          0.095           recovers       none
   0.30          0.141           recovers       none
   0.32          0.147           recovers       none
   0.34          0.153           falls          0.10
   0.50          0.201           falls          0.15
   0.80          0.292           falls          0.24
```

The simulation agrees with the formula to within the size of a push: every push up to 0.32 m/s is recovered by weight shift alone, and every push from 0.34 m/s up falls, exactly where the capture point crosses the toe at 0.15 m. Beyond that, the table says how big a step is needed to stop: 10 cm for a light shove, 24 cm for a hard one. That single number is what a recovery system needs to choose between a **stagger** (a small step), a **lunge** (a big step), a **stumble** (several steps, each re-planned with the new capture point) and a **fall** (no step is long enough, so play the fall and hand over to the ragdoll).

For animators this gives a principled answer to a question usually settled by feel: how hard must a hit be before the character steps? It also explains why wide stances look stable and why characters bracing for a hit shift their weight toward it: both move the support polygon to contain more possible capture points.

### Walking controllers

Walking under physics needs more than balance in place. **SIMBICON** (KangKang Yin, Kevin Loken and Michiel van de Panne, 2007) showed that a simple controller can produce robust physics-based walking: a pose-tracking state machine for each phase of the step, plus a feedback rule that sets the swing hip’s target angle from the centre of mass’s horizontal distance from the stance ankle and its velocity (θ_d = θ_d0 + c_d·d + c_v·v), which moves the landing foot further ahead when the body leans or moves faster. That rule is the capture point idea in another form: step further when moving faster or leaning more. Later work, and the reinforcement-learning methods the second book described, replaced hand-tuned rules with learned policies, but the same principle sits underneath them.

### Blending physics and animation in production

Games rarely run characters under full physics. The production pattern is a **blend weight per body region**, animated over time:

| Situation | Physics weight | Motors |
| --- | --- | --- |
| Normal locomotion and acting | 0 (pure animation) | Off |
| Light hit reaction | 0.2 to 0.5 on the hit limb and spine for a fraction of a second | Strong, following the animation |
| Stagger | 0.5 to 0.8 on the upper body; procedural or authored steps below | Medium, with the capture point choosing the steps |
| Knockdown and fall | Rising to 1 over a few frames | Weakening, so the body goes limp naturally |
| Getting up | Blending back to 0 | Off; play a get-up clip chosen to match the ragdoll’s final pose (face up or face down) |

Two details make or break it. **Matching the get-up**: measure which way the ragdoll ended up (pelvis facing up or down, which side) and choose and align the get-up clip to that pose, then blend back to animation over a few frames. And **energy**: a character switched to physics at a moment of large velocity keeps that velocity, which is right; one switched with velocities that were never physically consistent (a teleporting root, a hand moving impossibly fast between two keys) flings itself. Clean root motion and physically plausible keys matter.

Unreal Engine’s physical animation component and Physics Control, Unity’s articulation bodies with drives, and middleware such as NaturalMotion’s Euphoria have implemented these patterns in different ways; the principles carry across.

### Exercises

1. **Critical step.** For the arm in `c07_spd.py`, find the largest kₚ for which explicit PD stays stable at 60 Hz, and compare it with the estimate from the step-size limit Δt < 2 / √(kₚ / I).
2. **A child and a giant.** Rerun `c07_balance.py` for a centre of mass at 0.55 m (a child) and 1.6 m (a large creature) with the foot scaled in proportion to height. Who can absorb a bigger push without stepping, and why does that match what you see in reference?
3. **Bracing.** A character expecting a push from the front leans back so its centre of mass sits 2 cm behind mid-foot before the push. How much more push can it absorb without stepping?

## Chapter 8. Full-body avatars from sparse tracking

Virtual reality, augmented reality and many motion-capture setups know only a few points of the body precisely. A headset with two controllers gives the head and both hands: three points, often called **three-point tracking**. Glasses-style AR devices may know only the head and whatever hands their cameras can see. Yet users expect to see a whole body: their own when they look down, and other people’s in a shared space. Producing a convincing body from three points, in real time, with no visible lag, is one of the newest specialisms in animation. This chapter builds the core of such a system: estimating the hidden joints, solving the arms with FABRIK, calibrating to the user, and generating legs.

### What is known and what is guessed

| Body part | Source | Confidence |
| --- | --- | --- |
| Head position and orientation | Headset tracking | Exact, at high rate |
| Hand positions and orientations | Controllers or optical hand tracking | Exact while tracked; lost when out of view (hand tracking) |
| Fingers | Controller buttons and capacitive sensors, or hand tracking | Approximate with controllers; good with hand tracking |
| Neck, chest, pelvis | Estimated from head and hands | Guessed |
| Elbows | IK, with a guessed bend direction | Guessed |
| Legs and feet | Procedurally generated or learned | Invented |

The first rule follows from that table: **never move what the user can verify.** The user knows exactly where their head and hands are. If the rendered hand is a centimetre off the controller or lags it by a frame, they notice at once. Everything else is a plausible guess, and the guesses must bend to keep the known points exact.

### Estimating the torso

The torso is estimated from the head down. A common approach:

1. **Neck** sits a fixed offset below and behind the eyes, rotated with the head’s yaw and part of its pitch.
2. **Body yaw** is not the head’s yaw (people look around without turning their bodies). Estimate it from a blend of the head’s yaw, the direction between the hands when they are in front of the body, and the direction of travel, with a dead zone so small head turns do not swivel the hips, and a spring so the body follows lazily.
3. **Pelvis** hangs below the neck along the spine; when the head drops (the user crouches or bends), decide between bending the spine and bending the knees from how far the head moved forward as well as down.
4. **Spine** is a curve from pelvis to neck, solved with a short FABRIK chain or a spline.

### Arms with FABRIK

The second book described **FABRIK** (Aristidou and Lasenby, 2011) for long chains. It suits avatars well: it handles any number of joints, converges in a few iterations and is easy to constrain. The listing implements it with one addition for arms: after each pass, the elbow is turned about the shoulder-to-wrist axis into the plane of a **pole** point, because three-point tracking says nothing about where the elbow is, and elbows that flip outward look broken.

```python
# c08_fabrik.py (core)
def fabrik(joints, lengths, target, pole=None, tol=1e-3, max_iter=20):
    """Aristidou and Lasenby's FABRIK. joints: (n,3) positions, root first."""
    p = np.array(joints, float); target = np.asarray(target, float)
    root = p[0].copy(); total = sum(lengths)
    if np.linalg.norm(target - root) >= total:          # out of reach: point straight at it
        d = (target - root) / np.linalg.norm(target - root)
        for i, L in enumerate(lengths): p[i + 1] = p[i] + d * L
        return p, 0
    for it in range(1, max_iter + 1):
        p[-1] = target                                  # backward pass: from the end
        for i in range(len(p) - 2, -1, -1):
            d = p[i] - p[i + 1]; p[i] = p[i + 1] + d / np.linalg.norm(d) * lengths[i]
        p[0] = root                                     # forward pass: from the root
        for i in range(len(p) - 1):
            d = p[i + 1] - p[i]; p[i + 1] = p[i] + d / np.linalg.norm(d) * lengths[i]
        if pole is not None and len(p) == 3:            # keep the elbow in the pole's plane
            ...                                         # rotate p[1] about the shoulder-wrist axis
        if np.linalg.norm(p[-1] - target) < tol: return p, it
    return p, max_iter
```

The second half of the listing calibrates an avatar built for a 1.75 m person to a shorter user who holds a T-pose, then has the user reach straight forward with a fully extended arm.

Output (run):

```text
target                      iterations  end error   bone lengths      elbow
[0.55, 0.25, 1.3]                2         0.1 mm   0.300 0.270   [0.412 0.026 1.239]
[0.35, 0.3, 1.75]                2         0.1 mm   0.300 0.270   [0.44  0.155 1.541]
[0.95, 0.0, 1.45]                0       180.0 mm   0.300 0.270   [0.5  0.   1.45]

calibration: body scale 0.927, arm scale 0.904
uncalibrated: hand error   0.8 mm, elbow bent 45.1 deg (user's arm is straight)
calibrated  : hand error   0.0 mm, elbow bent  0.0 deg (user's arm is straight)
```

The first two targets are solved to a tenth of a millimetre in two iterations with both bone lengths intact and the elbow down and back where the pole puts it. The third is out of reach: the arm points straight at it and the hand falls 18 cm short. In an avatar that is the worst possible outcome, because the user sees the virtual hand leave their real hand. Systems handle it by letting the arm stretch slightly, moving the shoulder (the clavicle can travel several centimetres forward), and above all by **calibrating**, so it rarely happens.

The calibration rows show the most common avatar bug in its simplest form. The user’s arm is straight, but the uncalibrated avatar’s arm is longer than the user’s, so to put the hand on the controller it has to bend the elbow 45 degrees. That is the familiar “chicken wing” of VR avatars, and it gets worse the more the user’s proportions differ from the avatar’s. Scaling the arm by the ratio of the measured hand span to the avatar’s span removes it entirely. Production systems calibrate height and arm span separately (people’s arm spans differ from their heights by several centimetres either way), often from a T-pose or by asking the user to reach forward, and recalibrate quietly over time from the furthest reaches they observe.

### Legs

The legs are pure invention: three-point tracking knows nothing about them. There are three common approaches, often combined:

1. **Procedural stepping**, as in Chapter 5: feet stay planted until the pelvis estimate moves too far from them (or turns too far), then step to a new spot under the body. Step timing is driven by how fast the head is moving.
2. **Animation driven by head velocity**: a locomotion blend space (Chapter 2) driven by the headset’s horizontal velocity, with foot locking while standing.
3. **Learned estimation**: networks trained on full-body capture predict the whole pose from the history of the three tracked points. Research such as AvatarPoser (Jiaxi Jiang and colleagues, ECCV 2022), which predicts full-body poses from the head and hands alone, and QuestSim (Alexander Winkler, Jungdam Won and Yuting Ye, 2022), which drives a physically simulated body from a headset and two controllers, showed what full-body estimation can do, and headset makers have since shipped estimation in their own tools; Meta, for example, added inside-out body tracking and “Generative Legs” to its Movement SDK for Quest 3 in 2023.

Seated users break all three, so many products detect sitting (the head stays low and still for several seconds) and switch to a sitting pose, or show the legs only to other people and not to the user looking down. Showing the user legs that do not match their own body is often more disturbing than showing none, which is why many applications render only the upper body for the first-person view.

### Latency and prediction

Tracking data is a few milliseconds old when it arrives and the frame is shown some milliseconds later. Headset runtimes already **predict** the head and controller poses forward to the moment the frame will be displayed, and the avatar system must use the predicted poses for anything the user sees in first person, or the hands will trail the controllers. For other people’s avatars over a network, the delays are tens of milliseconds and the usual answer is to show them slightly in the past, interpolating between received states, and to smooth estimated joints more heavily than tracked ones.

### Hands

Hands deserve their own attention because people look at them. With controllers, buttons and capacitive sensors tell you which fingers are touching which surfaces, and the hand blends between a handful of authored poses (open, point, thumbs-up, fist, grip). With optical hand tracking, finger joints come from the device but drop out when the hand is turned away or hidden, so the system needs a graceful fallback: hold the last pose, relax toward a neutral one, and fade the hand rather than let it freeze in an unnatural position. When a hand grabs an object, adjust the fingers to the object’s surface (a short IK or a pose-matching search over authored grips), because fingers passing through a cup read immediately as wrong.

### What good looks like

The tests for an avatar system are perceptual, so they need users, not just numbers. Watch for these:

- Hands exactly on the controllers or tracked hands, at every reach, with no lag.
- Elbows in natural positions through the whole range of motion, including overhead and behind the back.
- A body that turns with the user but not with every glance.
- Crouching, bending and sitting read correctly.
- Other users’ avatars look relaxed and human from across a room, even when individual joints are guesses.

### Exercises

1. **Stretch budget.** Modify `fabrik` so that when the target is out of reach it lets each bone stretch by up to 4% before falling short. How far short does the hand fall for the third target now?
2. **Height and span.** A user has a head height of 1.81 m and a hand span in T-pose of 1.92 m. Compute both scales for the avatar in the listing and the elbow bend if you scale the arm by the body scale only.
3. **Body yaw.** Write a function that returns a body yaw from the head yaw and the two hand positions, with a 30 degree dead zone, and describe what it does when the user looks over their shoulder with their hands at their sides.

## Chapter 9. Crowds: from agents to thousands of animated characters

A stadium, a battlefield, a city street: crowds turn a scene from a set into a world. They are also the place where every per-character cost in the earlier chapters is multiplied by a thousand. Film crowds can spend hours of render time; game crowds have the same one or two milliseconds of animation budget as a single hero character. This chapter covers how crowd animation is driven, how clip libraries for crowds are planned, how variety is created cheaply, and how animation is moved onto the GPU with vertex animation textures, baked and checked in Blender.

### Layers of a crowd system

| Layer | Job | Typical tools |
| --- | --- | --- |
| Simulation | Where each agent goes: navigation, avoidance, flocking, behaviour | Navigation meshes, steering behaviours, reciprocal velocity obstacles; Houdini crowds and Golaem in film; Unreal Engine’s Mass framework in games |
| Animation selection | Which clip each agent plays, at what rate and phase, from its speed, turn rate and state | Small state machines, nearest-clip lookup, motion matching for nearby agents |
| Animation playback | Turning the chosen clip into a pose and a skinned mesh | Full skeletal evaluation near the camera; GPU playback further away |
| Variety | Making a thousand copies of a few characters look like individuals | Mesh and texture variants, colour tints, scale, clip offsets and rates, props |
| Level of detail | Spending effort where the camera is | Several representations, from full characters to impostors |

The relationship between simulation and animation is the first design decision. Either the **simulation leads** (agents move as the crowd solver says and animation is chosen to match, with some foot sliding accepted at distance) or the **animation leads** (agents follow their clips’ root motion and the solver only steers). Most systems let the simulation lead for the mass and switch the nearest agents to animation-led movement with foot locking, because foot sliding is only visible close up.

### Planning the clip library

A crowd needs enough clips that every agent’s speed is close to one of them, so play-rate adjustments stay invisible. The listing gives 5,000 pedestrians a normal spread of walking speeds (mean 1.35 m/s) and measures how many can be covered with a play-rate change of at most 20% for libraries of one to six walk clips.

```python
# c09_crowd_clips.py (core)
def coverage(clip_speeds):
    clip_speeds = np.array(clip_speeds)
    nearest = clip_speeds[np.abs(speeds[:, None] - clip_speeds[None]).argmin(1)]
    rate = speeds / nearest
    ok = np.abs(rate - 1) <= LIMIT
    return ok.mean(), np.abs(rate - 1).max()
```

Output (run):

```text
clips (m/s)                         agents within +-20% play rate   worst play-rate change
[1.35]                                     71.8 %                      63.0 %
[1.1, 1.6]                                 91.1 %                      45.5 %
[0.9, 1.25, 1.6, 2.0]                      99.2 %                      33.3 %
[0.8, 1.05, 1.3, 1.55, 1.8, 2.1]           99.8 %                      25.0 %
random start offsets False: largest group in the same pose = 5000 agents
random start offsets True : largest group in the same pose = 195 agents
```

One clip covers under three-quarters of the crowd; two clips cover 91%; four clips spaced about 0.35 m/s apart cover 99%. Beyond that, extra clips buy little. The same arithmetic works for any parameter (turn rate, slope, carrying weight) and gives a capture or keying list with a reason behind every entry.

The last two lines show the cheapest variety trick of all. If every agent starts its walk loop on frame 0, all 5,000 share the same pose on every frame, and the eye catches the synchronised march at once. Random start offsets spread them across the 30 frames of the loop so that the largest group in the same pose falls to under 200, scattered across the whole crowd. Small random play-rate changes (±5%) make sure they never drift back into step.

### Variety

Audiences notice repetition in three ways: identical silhouettes, identical colours and identical timing. Each has cheap fixes.

- **Silhouette:** several body meshes, interchangeable heads, hair and hats; scale variation of a few percent (more makes some agents look like children or giants); props such as bags, phones and umbrellas, each with its own arm layer.
- **Colour:** per-instance tints of clothing and skin from palettes chosen by an art director, not random RGB; texture variants.
- **Timing and motion:** start offsets and rate jitter as above; several clips per action (three idles, four walks); additive layers (looking around, gesturing) triggered at random intervals; and small per-agent differences in stride and posture applied through the same additive mechanism.

### Vertex animation textures

For distant agents, even an optimised skeletal pipeline is too expensive. The standard game technique is the **vertex animation texture** (VAT): bake the animated mesh’s vertex positions for every frame of a clip into a texture, one column per vertex and one row per frame, and let the vertex shader look up each vertex’s position for the current frame. The CPU does nothing per agent except set a time; thousands of instances are drawn in a single instanced call. Houdini’s game tools popularised the workflow, and the same files work in any engine whose shaders can read a texture in the vertex stage.

The listing builds a stand-in crowd character in Blender (a 1.8 m tube with 156 vertices skinned to a three-bone spine), animates a 24-frame sway loop, bakes the evaluated mesh on every frame into a half-float OpenEXR texture of offsets from the rest positions, then reads the file back as an engine would and rebuilds every frame.

```python
# c09_vat.py (bake and check; scene setup omitted)
rest = np.array([v.co[:] for v in body.data.vertices])
nv = len(rest)
pos = np.zeros((FRAMES, nv, 3), np.float32)
for f in range(1, FRAMES + 1):
    scene.frame_set(f)
    ev = body.evaluated_get(bpy.context.evaluated_depsgraph_get())
    m = ev.to_mesh()
    pos[f - 1] = [v.co[:] for v in m.vertices]
    ev.to_mesh_clear()
offsets = pos - rest[None]

img = bpy.data.images.new("vat", width=nv, height=FRAMES, alpha=True, float_buffer=True)
pixels = np.ones((FRAMES, nv, 4), np.float32); pixels[..., :3] = offsets
img.pixels.foreach_set(pixels.ravel())
settings = scene.render.image_settings
settings.file_format, settings.color_depth = "OPEN_EXR", "16"      # half floats
settings.exr_codec = "ZIP"
img.save_render(path, scene=scene)
```

Output (run in `bpy` 5.3.1):

```text
mesh: 156 vertices, 24 frames -> texture 156 x 24
largest offset 0.987 m; largest error after the EXR round trip 0.266 mm
file size 9.4 KB; raw half-float RGBA would be 29.2 KB
```

Every vertex of every frame comes back within 0.27 mm of the original, which is the precision of a half float at offsets of about a metre, far below what anyone can see on a distant agent. The file is small because neighbouring vertices and frames are similar and the EXR is compressed.

The practical rules for VATs:

| Decision | Options and trade-offs |
| --- | --- |
| What to store | Positions as offsets from rest (smaller numbers, better precision) or absolute positions; normals in a second texture or packed, or recomputed approximately |
| Precision | Half floats suit most crowds; for 8-bit textures, normalise each texture to the bounding box of its offsets and store the box in the material |
| Size | One column per vertex limits resolution: textures are usually capped at 4,096 or 8,192 pixels a side, so wrap long vertex lists into several rows per frame |
| Many clips | Stack clips vertically in one atlas and pass each agent’s clip start row and length to the shader |
| Blending | VATs do not blend well; switch clips on a shared beat, or crossfade two lookups for a few frames at double cost |
| Alternative | **Bone animation textures**: store bone matrices per frame instead of vertex positions and skin on the GPU; much smaller for detailed meshes, supports blending and attachments, slightly more shader work |

### Levels of detail for crowds

A typical game crowd uses several representations at once, chosen per agent each frame by distance and screen size:

1. **Near:** full skeletal characters with the normal pose graph, IK and cloth, perhaps a few dozen.
2. **Middle:** skeletal characters with a cheap graph, reduced bones and no IK, or bone-texture GPU skinning.
3. **Far:** vertex animation textures on simplified meshes.
4. **Very far:** impostors (camera-facing cards with pre-rendered animated sprites) or simply particles.

Switching between them is where crowds most often break. Switch at distances where the change is smaller than a pixel or two, keep the clip and phase continuous across the switch (the far representation must play the same clip at the same time as the near one), and add hysteresis so an agent at the boundary does not flicker between levels.

### Exercises

1. **Clip spacing.** Find the smallest set of clips that covers 99% of the pedestrians with a play-rate limit of 10% instead of 20%. What does halving the tolerance cost?
2. **Rows per frame.** A 12,000-vertex character must fit in textures no wider than 4,096 pixels. How many rows does each frame need, and how tall is the texture for a 60-frame loop? How much memory does it use in half-float RGBA?
3. **Turning crowds.** Add turn rate as a second parameter, with agents turning at up to ±60 degrees per second, and design the smallest library of walk-and-turn clips that keeps both speed and turn-rate adjustments under 20%.

## Chapter 10. Facial solving: from tracked points to rig controls

The second book (Chapter 6) built FACS-based facial rigs and described the capture pipeline in outline: a head-mounted camera tracks the face, a **solver** turns the tracking into rig control values, and animators polish the result. This chapter opens the solver. It is the step where most of the quality of facial capture is won or lost, and its failures (jittering lips, eyes that never quite close, a jaw that opens when the actor only stretched their mouth) are the ones animators spend weeks fixing by hand.

### The problem in one line

A linear blendshape face moves each tracked point by a weighted sum of shape offsets: **y = B w**, where y holds the tracked offsets of every landmark from the neutral face, each column of B is one shape’s offsets for those landmarks, and w holds the shape weights. The solver’s job is the inverse: given y from the camera, find w. Real systems also solve head motion first (to remove it before solving the face), use more expressive rig models than plain blendshapes, and increasingly use machine learning, but the linear problem contains every difficulty that matters.

### Four solvers compared

The listing builds a synthetic face with 60 tracked landmarks and 12 shapes. Two pairs of shapes are deliberately nearly dependent, as they are on real faces: **mouthStretch** moves the landmarks almost exactly as **jawOpen** does, and **funnel** almost exactly as **pucker**. An actor’s true weights over 120 frames are turned into landmark positions with 0.7 mm of tracking noise, and four solvers try to recover the weights.

1. **Least squares**: minimise |Bw − y|² with no limits.
2. **Bounded**: the same, with every weight kept between 0 and 1, solved by projected gradient descent.
3. **Regularised**: adds a small penalty on the size of the weights, which prefers simple explanations.
4. **Temporal**: adds a penalty on change from the previous frame’s weights, which suppresses jitter without a separate filter.

```python
# c10_face_solve.py (the bounded solver)
def solve_bounded(y, prev=None, reg=0.0, smooth=0.0, iters=300):
    """min |Bw - y|^2 + reg |w|^2 + smooth |w - prev|^2, with 0 <= w <= 1,
    by projected gradient descent with a safe fixed step."""
    H = B.T @ B + np.diag(np.broadcast_to(reg, K)) + smooth * np.eye(K)
    g0 = B.T @ y + (smooth * prev if prev is not None else 0)
    step = 1.0 / np.linalg.eigvalsh(H).max()
    w = np.clip(prev if prev is not None else np.full(K, 0.5), 0, 1)
    for _ in range(iters):
        w = np.clip(w - step * (H @ w - g0), 0, 1)
    return w
```

Output (run):

```text
condition number of the shape basis: 43
jitter of the true weights: 0.0069
solver                             weight RMS  outside 0-1  jitter    landmark RMS
least squares                       0.151      13.0 %    0.1964       0.68 mm
bounded 0..1                        0.127       0.0 %    0.0462       0.69 mm
bounded + regularised               0.131       0.0 %    0.0370       0.69 mm
bounded + regularised + temporal    0.125       0.0 %    0.0228       0.69 mm
... + per-shape priors              0.096       0.0 %    0.0216       0.70 mm

RMS error per shape (temporal, then with priors):
  jawOpen       0.216   0.155
  mouthStretch  0.222   0.171
  pucker        0.205   0.159
  funnel        0.216   0.172
  smile_L       0.017   0.017
```

Read the last column first. Every solver fits the landmarks equally well, about 0.7 mm, which is the tracking noise. **Fitting the points says almost nothing about whether the weights are right.** That is the central fact of facial solving, and it is why a solve can look fine as dots on the video and wrong as a face.

Plain least squares is the worst on every other measure: 13% of its weights fall outside 0 to 1 (a negative smile is not a thing a rig can show sensibly), and its jitter is about 28 times that of the true weights. The bounds remove the impossible values and cut jitter by three quarters, because the solver can no longer cancel a large positive weight against a large negative one. The temporal term halves jitter again. Each step makes the curves more animatable.

None of them fixes the large weight errors, and the per-shape breakdown shows why. The smile is recovered to within 0.017 on every frame; the two dependent pairs are wrong by around 0.2 whatever the solver does, because the landmarks genuinely cannot tell jawOpen from mouthStretch. A per-shape prior (penalising the two secondary shapes more, which encodes the knowledge that actors open their jaws far more often than they stretch their mouths without opening them) improves them, at a small cost in fit, but cannot recover information the camera did not capture.

### What actually fixes ambiguity

- **Better shapes.** Shapes that move the tracked points in nearly the same way are a rig design problem. FACS-based rigs keep each shape anatomically distinct and use **combination shapes** (corrective shapes triggered by pairs of weights) for the interactions, so the solver sees a well-conditioned basis. A condition number (here 43) is a quick health check of any shape set against any landmark set.
- **Better observations.** Add landmarks where the ambiguous shapes differ: inner-lip contours, the corners of the mouth in depth, the chin. Depth cameras and multi-view head rigs separate jaw rotation from lip stretch far better than a single 2D view.
- **Better priors.** Per-shape penalties, mutually exclusive pairs (a full blink and a wide eye), and learned priors from many solved performances.
- **Actor-specific calibration.** Capture a **range-of-motion** session (the actor performs each FACS action in isolation) and build or fit the actor’s own shapes, so the basis matches the face being tracked.

### Retargeting to a different face

Usually the actor’s face and the character’s face differ: a human actor drives a creature, or an adult drives a stylised child. Weights can be transferred directly only if both rigs share the same shape definitions. Production pipelines therefore solve onto an **actor rig** first, which matches the performer, and transfer to the **character rig** by shape name, with per-shape gains and curves that an animator tunes (a creature’s smile may need to start later and go further). Unreal Engine’s MetaHuman Animator, for example, solves performances captured with an iPhone or Android phone, a calibrated stereo head-mounted camera pair or, for real-time tracking, an ordinary webcam onto a MetaHuman rig, and from there the performance can drive other characters through the shared control set.

### Machine-learned solvers

Modern pipelines increasingly train networks to map images directly to rig controls, skipping explicit landmarks. They are trained on large sets of solved, animator-approved frames, so they learn the studio’s priors and the actor’s face together. The lessons above still apply: they fail where their training data was thin (extreme expressions, unusual lighting, occlusion by a hand or a cup), and the fit-versus-correctness gap means they need to be judged on the character, by animators, not by image error.

### The animator’s part

However good the solver, the result is raw material. The professional workflow keeps the solve on a separate layer, adds animator layers on top for intent (an eyebrow raise the performance implied but the solve missed), and fixes the classic problems in this order: eye closures and eye direction (audiences look at the eyes first), lip contact on b, m and p sounds, jaw timing, then everything else. Lip contacts are the second book’s lip-sync rules applied as corrections: if the audio says “m” and the lips do not meet, the solve is wrong, whatever the landmark error.

### Exercises

1. **Condition and noise.** Rerun the listing with the dependent shapes mixed at 0.85 instead of 0.95. What happens to the condition number and to the weight errors of jawOpen and mouthStretch?
2. **One more landmark set.** Add 20 landmarks on which mouthStretch moves the points sideways and jawOpen does not move them at all. Report the condition number and the per-shape errors.
3. **Exclusive pair.** Add a penalty that discourages blink_L and a new eyeWide_L from both being above 0.3 at the same time. Write the penalty and explain why it is not a simple quadratic term like the others.

## Chapter 11. Motion data engineering and automatic quality checks

Motion matching (Chapter 3), crowds (Chapter 9) and learned models (Chapter 12) all have the same appetite: large amounts of clean, consistent, well-labelled motion. A studio that captures for these systems ends up running a data pipeline as much as an animation team. This chapter covers how that data is organised and prepared, then builds an automatic quality checker in Blender that catches the classic defects before a person has to.

### What a motion dataset needs

| Requirement | Why | How |
| --- | --- | --- |
| One skeleton definition | Every system downstream assumes the same joints, names, rest pose and axes | A reference skeleton file under version control; every take retargeted onto it |
| Consistent units and axes | Centimetres against metres, or Y-up against Z-up, silently ruin features and training | Convert on ingest, never later; store the convention in metadata |
| Consistent frame rate | Velocities and phase depend on it | Resample on ingest to the project rate |
| Metadata for every take | Search, tagging, coverage reports, rights | Performer, date, session, action, intended use, tags, quality grade, usage rights |
| Contacts and phases | Foot locking, sync markers, motion matching features | Detected automatically, checked by eye on a sample |
| Mirrors | Doubles coverage for symmetric moves | Mirror across the character’s sagittal plane, swapping left and right joints |
| Quality grades | Bad frames poison search and training | Automatic checks first, then human review of flagged takes |

Two of these deserve a warning. **Mirroring** doubles a locomotion dataset for free, but it also mirrors handedness (a right-handed actor’s gestures become left-handed) and asymmetric props and costumes, so tag mirrored takes and exclude them where handedness matters. **Rights** are part of the data: the second book’s section on data, consent and credit applies to every take that feeds a learned system, so record in each take’s metadata what it may be used for.

### File formats in practice

Capture arrives in many formats: **BVH** (simple text, one skeleton and its channels; easy to read and to write, which is why the listing below uses it), **FBX** (the industry’s exchange format for skeletons, meshes and animation), **C3D** (raw marker data from optical systems, before solving), and increasingly **USD** with its skeletal schema (Chapter 13). Whatever arrives, convert it once on ingest to the studio’s canonical form and run the checks there.

### A planted-defect test

The best way to build and trust a checker is to feed it data with known defects. The first listing writes a five-second walk (a hip, a spine and two legs solved with the sagittal two-bone IK from the second book) to a BVH file and plants four classic capture problems in it:

1. **Foot slide**: the left foot drifts 3 cm a frame for seven frames while it should be planted (a contact the solver lost).
2. **Hyperextension**: the right knee bends 8 degrees the wrong way on one frame (a marker swap).
3. **Jitter**: the spine shakes with random noise for 20 frames (a marker partly hidden).
4. **Teleport**: the hips jump 30 cm forward for a single frame and back (a dropped frame or a solver glitch).

```python
# c11_make_bvh.py (defects; walk generation and BVH writing omitted)
lz[40:47] += 0.03 * np.arange(1, 8)            # defect 1: left foot slides while planted
...
if f == 70: rk = -8.0                       # defect 2: knee bends the wrong way
spine = 4 * math.sin(2 * math.pi * 2 * t[f])
if 90 <= f < 110: spine += rng.normal(0, 3)  # defect 3: marker noise on the spine
z = hz[f] + (0.30 if f == 130 else 0.0)     # defect 4: one-frame hip teleport
```

The second listing imports the BVH with Blender’s built-in importer, evaluates the world position of every joint on every frame, and runs four checks, each a few lines of NumPy.

```python
# c11_qa_blender.py (checks, abridged; import, sampling and helpers omitted)
# 1. Foot slide: an ankle near the ground that moves sideways or forward.
low = a[:, 2] < a[:, 2].min() + 0.02
step = np.linalg.norm(np.diff(a[:, :2], axis=0), axis=1)
bad = [f0 + i + 1 for i in range(len(step)) if low[i] and low[i + 1] and step[i] > 0.01]
# 2. Knee bending the wrong way: signed knee angle about the hip-to-hip axis.
ang = np.degrees(np.arctan2(np.einsum("ij,ij->i", np.cross(a, b), lat_unit),
                            np.einsum("ij,ij->i", a, b)))
bad = [f0 + i for i in range(len(ang)) if ang[i] * np.sign(np.median(ang)) < -2.0]
# 3. Jitter: frame-to-frame acceleration of the spine's direction.
acc = np.degrees(np.linalg.norm(d[2:] - 2 * d[1:-1] + d[:-2], axis=1))
# 4. Teleports: the hips moving faster than any person can.
v = np.linalg.norm(np.diff(track["hips"][:, :2], axis=0), axis=1) * fps
```

Output (run in `bpy` 5.3.1; Blender numbers frames from 1, so the defects planted at indices 40, 70, 90 and 130 appear at frames 41, 71, 91 and 131):

```text
take: walk_take.bvh, frames 1-150 at 30 fps, bones 6
  Left foot slides (> 1 cm/frame while planted)  41-48, 131-132
  Right foot slides (> 1 cm/frame while planted) none
  Left knee hyperextends (> 2 deg backward)      none
  Right knee hyperextends (> 2 deg backward)     71
  Spine jitter (> 1 deg/frame^2)                 90, 92-98, 101-106, 109-111
  Hip teleport (> 3 m/s)                         131-132
```

All four defects are found, each within a frame of where it was planted, and nothing in the clean parts of the take is flagged. The details are instructive:

- The slide is flagged on frames 41 to 48: seven frames of drift, plus frame 48, where the foot snaps back to where it belongs. A real lost contact usually looks like this, drift then a pop.
- The teleport shows up twice: as a hip speed impossible for a person, and as a left foot slide on the same frames, because the planted foot travelled with the hips. One defect often trips several checks; a good report groups them by frame so the reviewer sees one problem, not two.
- The jitter is flagged in broken ranges, because random noise is sometimes small for a frame or two. Reviewers should treat close ranges as one event, and the checker can merge ranges separated by a frame or two.
- The knee check needs no knowledge of how the rig’s bone axes are set up, because it measures the angle between the thigh and the shin about the hip-to-hip axis in world space. Checks written in world or character space survive skeleton changes; checks written on local rotation channels break whenever someone changes a rig’s bone roll.

### More checks worth running

| Check | Catches |
| --- | --- |
| Bone length variation over the take | Solver stretching, wrong skeleton |
| Joint limits per joint (from the reference skeleton) | Elbows and knees bending backwards, impossible wrist twists |
| Self-penetration with a capsule body | Hands through the torso, legs crossing through each other |
| Floor penetration and floating | Wrong floor calibration, a feet-height offset across the whole take |
| Root and hip speed and acceleration | Teleports, dropped frames, a take recorded at the wrong rate |
| Duplicate frames | Dropped frames filled by repetition |
| Spectral energy above about 10 Hz on each joint | Marker jitter that the eye sees as buzz |
| Contact consistency with left-right alternation | Lost contacts and false contacts |
| Coverage against the dance card | Missing moves before the actor goes home |

Run the checks on ingest and again after every processing step (retargeting, mirroring, resampling, compression), and store the results with the take. A take that passes automatically is not yet good; a take that fails automatically saves a reviewer’s time.

### From takes to training sets

For learned systems, the dataset pipeline continues: split takes into training, validation and test sets by **session or performer**, not by random frames (random frames leak near-identical neighbours from the same take into both sets and make results look better than they are); normalise features with statistics from the training set only; and keep a manifest of exactly which takes, at which processing version, went into each trained model, so results can be reproduced and rights questions answered later.

### Exercises

1. **Merge ranges.** Change `ranges` so flagged frames separated by gaps of up to two frames are reported as one range, and rerun the checker.
2. **Bone lengths.** Add a check that flags any frame where the thigh or shin length differs from its median by more than 1%. Plant a defect that stretches the shin by 3 cm on one frame and confirm the check finds it.
3. **Floor offset.** The ankle-height threshold assumes the lowest ankle position in the take is on the floor. Describe a take for which that assumption fails, and design a more robust floor estimate.

## Chapter 12. Learning motion: training small models yourself

The second book surveyed machine learning for animation: phase-functioned networks, learned motion matching, DeepMimic, motion diffusion. Reading about these models is not the same as understanding why they are built the way they are. This chapter trains small motion models from scratch in about a hundred lines of NumPy and reproduces, at toy scale, the two lessons that shaped the field: motion lives in a small space, and a model that predicts each frame from the last one drifts unless something keeps it in time.

### The data

The listing generates walk takes at speeds between 0.6 and 1.8 m/s, each 20 seconds long at 30 fps, with capture noise. A pose is six numbers: thigh and knee angles for both legs, a hip bob and a forward lean. Cadence (steps per second) rises with speed, as it does in people. Takes between 1.15 and 1.35 m/s are left out of training, and the test take walks at 1.25 m/s, a speed the models have never seen. That split, by condition rather than by random frames, is the rule from Chapter 11: it tests whether a model generalises rather than whether it remembers.

### Motion lives in a small space

The first part of the listing runs **principal component analysis** (PCA) on all training poses: it finds the directions in pose space along which the data varies most.

Output (run, first line):

```text
PCA: variance explained by 1, 2, 3, 4 components: 48.0% 66.1% 82.8% 93.9%
```

Four directions carry 94% of the variation of six channels. On real full-body data the effect is far stronger: a 60-joint skeleton has over 180 rotation numbers, but a few dozen components describe almost any everyday motion, because joints move together (when the left thigh swings forward, the right swings back, the arms counter-swing, the spine twists). This is why compression by PCA works for crowds and why learned models can be small. It is also a warning: a model that only ever saw walks has learned a tiny corner of the space of human motion, and asked for anything outside that corner it will produce something from inside it.

### Predicting the next frame

The simplest generative motion model is **autoregressive**: given the current pose (and a control, here the speed), predict the change to the next pose, add it, and repeat. The listing trains three such models on the same data:

1. A **linear** model (least squares).
2. A small **neural network** (two hidden layers of 64 units, tanh activations, trained with the Adam optimiser).
3. The same network with two extra inputs: the sine and cosine of the **gait phase**, which the game advances at the cadence for the requested speed.

```python
# c12_learn_motion.py (the rollout; data, network and training omitted)
def rollout(model, use_phase, frames):
    p = (test_pose[0] - mu) / sd; out = [p]
    cadence = 0.75 + 0.45 * test_speed
    for f in range(1, frames):
        feats = [p, [test_speed]]
        if use_phase:
            ph = test_ph[0] + 2 * np.pi * cadence * (f - 1) / FPS     # phase advanced by the game
            feats += [[np.sin(ph)], [np.cos(ph)]]
        x = np.concatenate(feats)[None]
        p = p + (model(x)[0]); out.append(p)
    return np.array(out) * sd + mu
```

Each model is then started on the first frame of the unseen 1.25 m/s take and left to generate 12 seconds on its own, feeding its own output back in.

Output (run):

```text
model                     1-step error   thigh swing after 10 s (true 72 deg)   error at 10 s
linear, no phase            1.62 deg         26.1 deg                            33.6 deg
MLP, no phase               0.61 deg         68.0 deg                            47.0 deg
MLP + phase input           0.54 deg         71.8 deg                             0.7 deg
```

The one-step errors look good for all three, around the level of the capture noise, and that is exactly the trap. Judged frame by frame, every model works. Judged over ten seconds of feeding its own predictions back, they behave completely differently:

- The **linear** model’s walk shrinks: its thigh swings 26 degrees instead of 72. Small errors in each step damp the oscillation, and after a few seconds the character is shuffling toward a standstill. Autoregressive models that regress to the average pose are the most common failure in learned motion.
- The **network without phase** keeps a healthy swing (68 degrees) but drifts out of time: after ten seconds its legs are 47 degrees away from where the real walk’s are, because nothing tells it how far through the step it should be. It has learned how a walk looks but not when.
- The **network with phase** stays on the real walk, within 0.7 degrees after ten seconds, at a speed it never saw in training.

That last result is the idea behind the **phase-functioned neural network** (Holden, Komura and Saito, 2017), which went further and made the network’s weights themselves a function of phase, and behind later work such as **DeepPhase** (Sebastian Starke, Ian Mason and Taku Komura, SIGGRAPH 2022), which learns phase variables from unlabelled data with a periodic autoencoder instead of requiring hand-labelled foot contacts. An external clock that the game controls gives the model structure it cannot drift away from, and gives designers a dial they understand.

### Evaluating a motion model

Losses on held-out frames are necessary but not enough. Evaluate generated motion the way the earlier chapters evaluated everything else:

| Test | What it catches |
| --- | --- |
| Long rollouts (tens of seconds) | Drift, collapse to the mean, exploding motion |
| Unseen controls (speeds, directions, terrain held out of training) | Memorisation instead of generalisation |
| Foot skating and contact consistency (Chapter 11’s checks on generated output) | Physically implausible motion that looks fine in a loss curve |
| Transitions (sudden changes of control) | Models that only work in steady state |
| Diversity (does the same control always give the same motion?) | Over-smoothed, characterless output |
| Side-by-side review by animators | Everything the numbers miss |

### What scales and what does not

Production models are bigger than this one by orders of magnitude and use full skeletons, trajectories and environment features, but the lessons scale unchanged: give the model the structure it needs (phase, contacts, trajectory), test it on long rollouts and unseen conditions, and judge it on the character. Diffusion models and transformers trained on large datasets can produce strikingly varied motion from text or other conditions; they are still bounded by what the data contained, and they still need the curation, rights records and animator review described in Chapter 11 and in the second book.

### Exercises

1. **Without the noise.** Set the capture noise to zero and retrain. Do the one-step errors fall? Does the linear model still collapse, and why?
2. **Wrong clock.** Run the phase model with a cadence 15% too fast for the speed. What does the generated walk look like, and which value does the network follow, the phase or the speed?
3. **Unseen and outside.** Test all three models at 2.2 m/s, outside the training range entirely. Describe what each produces and what this means for a game that lets players sprint faster than anything that was captured.

## Chapter 13. USD for animation

The second book (Chapter 14) followed a shot through a studio pipeline: linked rigs, caches, versions and reviews. Increasingly, the format that holds that pipeline together is **Universal Scene Description** (USD), which Pixar released as open source in 2016 and which is now developed as **OpenUSD**, with the Alliance for OpenUSD (formed in 2023 by Pixar, Adobe, Apple, Autodesk and NVIDIA) working on its standardisation. Blender, Maya, Houdini, Unreal Engine, Unity and NVIDIA Omniverse all read and write it. This chapter explains the parts of USD an animation team uses every day, builds a layered shot with the OpenUSD Python API, and round-trips a skinned, animated rig from Blender through USD to check that nothing was lost.

### The ideas that matter to animation

| Idea | What it means | Why animators care |
| --- | --- | --- |
| Stage and prims | A scene is a tree of prims (objects) with attributes | Same as any scene graph |
| Time samples | An attribute can hold a value per time code | Animation is just time-sampled attributes |
| Layers | A file holding opinions about prims; layers stack | Each department writes its own layer and never edits anyone else’s |
| Strength order | When layers disagree, the stronger one wins | Animation overrides layout, effects override animation, without copying data |
| Overrides (`over`) | An opinion about a prim defined elsewhere | An animation layer contains only what animation changed |
| References and payloads | Bring an asset’s file into the shot; payloads can be left unloaded | Load only the characters you are animating |
| Variant sets | Switchable alternatives inside an asset | Outfits, LODs, rig versions, chosen per shot |
| Value clips | Time samples split across many files, stitched together | Long caches without one enormous file |
| UsdSkel | A schema for skeletons, skinning and joint animation | Rigs and skeletal animation that travel between tools and engines |

The most important row is **layers**. In a file-copying pipeline, animation takes layout’s scene, changes it and saves a new scene; when layout changes later, someone has to merge by hand. In a layered USD pipeline, animation’s file contains only animation’s changes, and the shot is assembled by stacking department layers. A layout change flows into the shot automatically, and every value can be traced to the department that authored it.

### A layered shot

The listing writes four files: a **layout** layer that places a ball at 2 m and sets the frame range; an **animation** layer that overrides only the ball’s translation with 24 time samples of a fall and bounce; an **effects** layer that overrides only the ball’s visibility, hiding it from frame 23 when a simulation takes over; and a **shot** layer that stacks the three, strongest first.

```python
# c13_usd_layers.py (abridged)
anim = Sdf.Layer.CreateNew(paths["anim"])
s = Usd.Stage.Open(anim)
over = s.OverridePrim("/World/Ball")
attr = over.CreateAttribute("xformOp:translate", Sdf.ValueTypeNames.Double3)
for f in range(1, 25):                                # fall from 2 m, bounce at frame 13
    ...
    attr.Set(Gf.Vec3d(0.1 * (f - 1), 0, max(z, 0.0) + 0.2), Usd.TimeCode(f))
anim.Save()

shot = Sdf.Layer.CreateNew(paths["shot"])
shot.subLayerPaths = ["fx.usda", "anim.usda", "layout.usda"]
shot.startTimeCode, shot.endTimeCode, shot.timeCodesPerSecond = 1, 24, 24   # read from the root layer
shot.Save()

stage = Usd.Stage.Open(paths["shot"])
...
stage.MuteLayer(anim.identifier)
```

Output (run with `usd-core` 26.11):

```text
frame   translate (x, y, z)      visibility   value from
   1    (0.00, 0.00, 2.20)       inherited    anim.usda
   7    (0.60, 0.00, 1.70)       inherited    anim.usda
  13    (1.20, 0.00, 0.20)       inherited    anim.usda
  18    (1.70, 0.00, 1.39)       inherited    anim.usda
  22    (2.10, 0.00, 0.91)       inherited    anim.usda
  23    (2.20, 0.00, 0.60)       invisible    anim.usda
layers contributing to translate, strongest first: ['anim.usda', 'layout.usda']
time samples authored: 24  frame range: 1.0 to 24.0
with anim.usda muted, frame 13 translate = (0.0, 0.0, 2.0)
```

The composed shot shows animation’s values (the property stack lists `anim.usda` as strongest for the translation, with `layout.usda`’s static value underneath it) and effects’ visibility switch at frame 23, though neither file knows the other exists. Muting the animation layer brings back layout’s static placement without deleting or editing anything, which is how supervisors compare versions and how a broken layer is isolated in seconds. Note the small trap the listing had to handle: the frame range is read from the **root** layer of the stage, so it has to be set on the shot layer, not only on layout’s.

### UsdSkel and moving rigs between tools

USD’s skeletal schema stores a **skeleton** (joint names as paths, so `upper/lower` is a child of `upper`, plus rest and bind transforms), a **SkelAnimation** (time-sampled joint translations, rotations as quaternions and scales), and **skinning** data on meshes (joint indices and weights). It deliberately does not store rig controls, constraints or deformers: USD carries the *result* of a rig, not the rig. Rigs stay in the tool that runs them; USD moves animation between tools and into engines and renderers.

The Blender listing builds a two-bone arm with a skinned mesh, animates a shoulder raise and elbow bend over 24 frames, records where the wrist is on frame 12, and exports to USD. The second listing, run in a separate process with OpenUSD (not Blender), opens the file, finds the skeleton, and recomputes the wrist position on frame 12 from the skeletal animation alone.

```python
# c13_read_usd.py (core)
cache = UsdSkel.Cache()
for prim in stage.Traverse():
    if prim.IsA(UsdSkel.Skeleton):
        skel = UsdSkel.Skeleton(prim)
        query = cache.GetSkelQuery(skel)
        anim = query.GetAnimQuery()
        joints = list(skel.GetJointsAttr().Get())
        world = query.ComputeJointWorldTransforms(UsdGeom.XformCache(Usd.TimeCode(12)))
        lower = world[[j.split("/")[-1] for j in joints].index("lower")]
        tip = lower.Transform(Gf.Vec3d(0, 0.27, 0))      # bone tail: 0.27 m along its local Y
```

Output (run; the first line from `bpy` 5.3.1, the rest from `usd-core` 26.11):

```text
exported arm.usda ; Blender wrist at frame 12: (0.0, -0.3959, -0.0824)
up axis: Z  metres per unit: 1.0  frames 1.0 to 24.0
skeleton /root/Arm/Arm joints ['upper', 'upper/lower']
animated joint transforms on frames: [1.0, 2.0, 3.0] ... 24 samples
wrist at frame 12 from USD: (0.0, -0.3959, -0.0824)  difference from Blender: 0.000 mm
```

The export carries the axis convention (Z up), the units (metres), the frame range, both joints with their hierarchy and all 24 animated samples, and the wrist recomputed by an independent implementation lands exactly where Blender put it. This kind of **round-trip test** is worth automating for every tool pair in a pipeline (Blender to engine, Maya to Houdini, capture solver to animation tool), because conventions break silently: a centimetre scene read as metres, a Y-up file read as Z-up, a joint order changed by one exporter version. Chapter 14 turns tests like this into a pipeline habit.

### Practical rules for an animation USD pipeline

- **One department, one layer.** Layout, animation, character effects, effects and lighting each write their own layers; nobody edits another department’s file.
- **Overrides, not copies.** Animation layers should contain only animated attributes. If an animation layer contains the whole character, someone exported it wrong.
- **Bake at the boundary.** What leaves the animation department is baked time samples (skeletal animation or point caches), not live rig evaluation, so downstream departments do not depend on the rigging tool.
- **Keep time explicit.** Set time codes per second and frame ranges on every shot’s root layer, and agree whether animation is authored on whole frames or with subframe samples (motion blur needs subframes).
- **Check composition, not just files.** Tools such as `usdview` and the command-line `usdcat`, `usdtree` and `usdchecker` show what the composed stage contains and where each opinion comes from.

### Exercises

1. **A stronger opinion.** Add a fourth layer, `fix.usda`, above effects that nudges the ball’s translation on frame 13 only. What does the composed translation do on frames 12, 13 and 14, and why? (Hint: time samples in a stronger layer replace the whole set of samples, not just the frames they name.)
2. **Variants.** Give the ball a variant set `size` with variants `small` (radius 0.1) and `large` (radius 0.3) in the layout layer, select `large` in the shot layer, and print the composed radius.
3. **Round trip at 30 fps.** Change the Blender scene to 30 fps and export again. What time codes per second does the USD file declare, and what happens if a tool assumes 24?

## Chapter 14. Pipeline engineering: headless tools, validation and rig regression tests

Every studio eventually learns the same lesson: the most expensive animation bugs are not in the animation. They are in a rig that changed under hundreds of finished shots, an export setting that differs on one machine, a scale left unapplied on a mesh, or a cache written at the wrong frame rate. They are found late, by someone looking at a render, and fixed by hand in every affected shot. Pipeline engineering is the discipline of finding them early and automatically. This chapter shows the three tools that do most of that work: running the animation software without its interface, validating assets against rules before they are published, and regression-testing rigs so a change to deformation is caught before it reaches a shot.

### Running Blender headless

Everything in this book’s Blender listings ran without Blender’s interface, through the `bpy` module, which packages Blender as an ordinary Python module. The other common way is the Blender executable in background mode:

```text
blender --background --factory-startup --python validate_rig.py -- path/to/rig.blend
```

`--background` runs without a window, `--factory-startup` ignores the user’s preferences and add-ons so results do not depend on whose machine runs it, and everything after `--` is passed to the script in `sys.argv`. The same pattern exists for Maya (`mayapy` and standalone mode), Houdini (`hython`) and the game engines’ command-line modes. Once a tool runs headless it can run on a build farm, in continuous integration (CI) on every commit, or on a schedule overnight.

### Validation before publishing

A **validator** checks an asset against the studio’s rules at the moment someone publishes it, and refuses or warns if it breaks them. Typical rig and animation rules:

| Rule | Why |
| --- | --- |
| Naming conventions (DEF-, CTRL-, MCH- prefixes; left and right suffixes) | Tools find bones by name; mirroring depends on consistent suffixes |
| Only deform bones deform | A control bone with deform switched on adds an unweighted influence and changes exports |
| No unapplied scale or rotation on meshes and armatures | Deformation, physics and exports all go subtly wrong |
| Weights normalised, no unweighted vertices, influences per vertex within the engine’s limit | Engines often allow only four or eight influences per vertex |
| Keys only on controls, never on deform or mechanism bones | Animation on the wrong bones is lost when the rig updates |
| Frame range, frame rate and units match the shot | The most common cause of caches that do not line up |
| No missing linked files, textures or references | Shots that render on one machine and not another |

Open-source frameworks such as **Pyblish** organise this pattern into stages (in Pyblish’s terms, selection, validation, extraction and conform, the last of which integrates the result into the pipeline), and many studios build their own on the same lines. Whatever the framework, the rules should be code, versioned with the pipeline, with a clear message for each failure that says what to fix.

### Regression-testing a rig

Validation checks rules; it cannot tell you whether the rig still deforms the way the approved version did. A **rig regression test** can. It poses the rig in a fixed set of test poses, records every deformed vertex position for the approved version as a baseline, and compares each new version against it. Any vertex that moves more than a tolerance in any pose is a change someone has to approve.

The listing builds a two-bone arm rig with a control bone and a skinned mesh, records a baseline for four poses (rest, elbow at 90 degrees, reaching up and fully folded), then tests three new versions: one with no change, one where a rigger repaints the elbow weights slightly, and one where a 2% scale was accidentally left on the mesh.

```python
# c14_rig_regression.py (abridged: rig building omitted)
POSES = {"rest": (0, 0), "elbow_90": (0, 90), "reach_up": (150, 20), "fold": (40, 140)}

def deformed(rig, skin):
    out = {}
    for name, (sh, el) in POSES.items():
        for bone, ang in (("DEF-upper", sh), ("DEF-lower", el)):
            pb = rig.pose.bones[bone]; pb.rotation_mode = "XYZ"
            pb.rotation_euler = (math.radians(ang), 0, 0)
        bpy.context.view_layer.update()
        ev = skin.evaluated_get(bpy.context.evaluated_depsgraph_get())
        m = ev.to_mesh(); out[name] = np.array([skin.matrix_world @ v.co for v in m.vertices]); ev.to_mesh_clear()
    return out

def validate(rig, skin):
    issues = []
    for b in rig.data.bones:
        if not (b.name.startswith("DEF-") or b.name.startswith("CTRL-")):
            issues.append(f"bone {b.name}: name has no DEF- or CTRL- prefix")
        if b.name.startswith("CTRL-") and b.use_deform:
            issues.append(f"bone {b.name}: control bone set to deform")
    if any(abs(s - 1) > 1e-6 for s in skin.scale):
        issues.append(f"mesh {skin.name}: unapplied scale {tuple(round(s, 3) for s in skin.scale)}")
    ...                                              # weight normalisation check
    return issues

baseline = deformed(*build_rig())                    # version 1, approved
```

Output (run in `bpy` 5.3.1):

```text
v2 (no change): largest change 0.00 mm (pose rest)
    validation: no issues
v3 (elbow repaint): largest change 12.67 mm (pose fold)
    mesh arm_skin: vertex weights not normalised (first at vertex 61, sum 1.15)
v4 (scale left on): largest change 5.70 mm (pose reach_up)
    mesh arm_skin: unapplied scale (1.0, 1.0, 1.02)
```

The unchanged version passes both tests with zero deformation difference, which is the first thing to confirm: a regression test that reports noise on an unchanged asset is useless, and Blender’s deformation is deterministic enough to compare exactly here. The repainted elbow passes nothing quietly: the deformation test shows vertices moving up to 12.7 mm in the folded pose (and much less in the others, because the change only matters when the elbow bends a lot), and the validator adds that the repaint left weights unnormalised. The scale mistake is the most dangerous kind of change, because it is invisible in the rest pose: the validator catches the unapplied scale directly, and the deformation test shows its effect only when the arm reaches up (5.7 mm).

In production, the comparison is the start of a conversation, not the end. A change of 12 mm in the fold pose might be exactly the improvement the rigger intended, in which case a supervisor approves it and the baseline is updated; or it might break 300 shots where the character’s hand rests on a table. Good regression tools make that judgement easy: they render before-and-after images of the worst poses, list which shots use the poses that changed most, and store each approved baseline with the rig version it belongs to.

### Choosing test poses

Test poses should cover where deformation is hardest and where shots depend on it:

1. **Range of motion extremes** for every joint: full flexion, extension and twist.
2. **Combination poses** that trigger correctives: arm raised and twisted, elbow bent with forearm turned.
3. **Production poses** taken from real approved shots, especially contact poses (hands on hips, sitting, holding props).
4. **Face poses** for facial rigs: each FACS shape alone at full weight, plus the common combinations.

### What else to automate

| Check | When it runs |
| --- | --- |
| Rig validation and regression | Every rig publish, in CI |
| Animation export round trip (Chapter 13) | Every exporter or tool update, and nightly on a sample of shots |
| Motion data QA (Chapter 11) | Every capture ingest |
| Compression error on contacts (Chapter 4) | Every engine build that changes animation import or codec settings |
| Shot consistency (frame range, frame rate, units, cache versions) | Every shot publish |
| Performance budgets (rig evaluation time, bone counts, vertex influences) | Every rig and character publish |

Rig evaluation speed deserves its own test. The second book (Chapter 4) listed what makes rigs slow; an automated timing test (evaluate a fixed animation, report frames per second, compare against the previous version) catches a rigger’s new constraint that halves interactive playback before animators feel it.

### Exercises

1. **Tolerance.** What tolerance would you set for the rig regression test, and should it be the same for every pose and every part of the mesh? Propose a rule for a character whose face is seen in close-up and whose feet rarely are.
2. **A fourth rule.** Add a validator rule that reports any vertex influenced by more than two bones in this rig (an engine limit), and test it by adding a third deform bone.
3. **Which shots?** Sketch how you would find every shot affected by the elbow repaint, given that each shot’s animation is stored as baked bone rotations. What would you measure?

## Chapter 15. Real-time cinematics, virtual production and timecode

Game engines now render final pixels for game cinematics, television, commercials and parts of feature films, and they sit at the centre of **virtual production**, where actors perform in front of LED walls showing an engine-rendered world, or a director frames a scene through a virtual camera while performers are captured live. The second book (Chapter 15) placed virtual production in the family of previs techniques. This chapter covers what animators and technical animators need to know to work in it: how engine cinematics are structured, what changes about animation when the engine is the renderer, and how everything on a stage stays in sync, which comes down to timecode.

### Engine cinematics

| Concept | Unreal Engine | Unity | What it is |
| --- | --- | --- | --- |
| Sequence editor | Sequencer | Timeline | A multi-track timeline of animation, cameras, audio and events |
| Shots | Level sequences nested as shots and takes | Timeline assets nested with control tracks | Each shot is its own asset, so artists work in parallel |
| Recording | Take Recorder | Recorder package | Capture live performance or gameplay into editable tracks |
| Live data | Live Link | Live capture and third-party plugins | Stream capture, cameras and face data into the engine in real time |
| Rigging in engine | Control Rig | Animation Rigging package | Rigs that can be animated directly in the engine |

The animation work changes in three ways when the engine renders the final image. First, **the character is the game character** (or close to it), so rig, skeleton and LOD constraints come from the game: animators may get fewer controls than a film rig and must work within bone counts and deformation methods the engine supports. Second, **everything simulates**: cloth, hair and physics run in the engine and must give the same result on every render, so cinematics either bake simulations to caches or lock their random seeds and time steps. Third, **quality settings are per shot**: cinematics force the highest LOD on characters near the camera, raise animation update rates to every frame, and render motion blur with sub-frame samples, which means animation is evaluated between frames and must be smooth there too (a key that pops between frames 10 and 11 shows as a streak in the blur).

### Virtual production on a stage

On an LED volume, the engine renders the background from the physical camera’s tracked position, so the parallax on the wall matches the lens. On a performance capture stage, actors’ bodies and faces stream into the engine as they perform, retargeted live onto the characters, and a director or camera operator frames shots with a tracked virtual camera. Industrial Light & Magic’s StageCraft volume, used on *The Mandalorian* (2019), made LED volumes widely known; many stages and productions have used the technique since.

For animation teams the stage produces three things: **live previews** for the director, **recorded takes** (body, face, camera, props, all with the same timecode) that become the starting point for animation, and **decisions** made on the day that the animation must honour. The engineering problem underneath all three is synchronisation.

### Why everything needs the same clock

A stage has dozens of devices: the optical capture system, inertial suits, head-mounted face cameras, the camera tracking system, the film or video camera, audio recorders, the engine and the LED processors. Each has its own clock and its own latency. Two mechanisms keep them together:

- **Genlock** makes every device capture or display its frames at exactly the same instant, locked to a reference signal. Without it, a 24 fps camera and a 24 fps capture system drift apart by fractions of a frame and the recorded data never quite lines up, which shows up later as feet sliding against a filmed floor.
- **Timecode** stamps every frame from every device with the same label, so recordings can be lined up afterwards. Timecode is an address, not a clock rate: it says which frame this is, not when it was captured to the microsecond.

### Drop-frame timecode

Timecode is written HH:MM:SS:FF. At whole-number frame rates (24, 25, 30), it counts real time exactly. North American broadcast video, however, runs at 30000/1001 (about 29.97) frames per second, a legacy of colour television, and the rate called 23.976 used by many cameras is 24000/1001. If timecode counted 30 frames per labelled second at 29.97 fps, it would fall behind the real clock by 3.6 seconds an hour. **Drop-frame timecode** fixes this by skipping two frame *labels* (not frames of picture) at the start of every minute except every tenth minute. It is written with a semicolon before the frame number.

```python
# c15_timecode.py
def frames_to_df(frame):
    """Frame count -> 'HH:MM:SS;FF' drop-frame timecode (30000/1001 fps)."""
    d, m = divmod(frame, 17982)            # 17,982 frames in every ten minutes
    frame += 18 * d + (2 * ((m - 2) // 1798) if m > 1 else 0)
    ff = frame % 30; ss = frame // 30 % 60; mm = frame // 1800 % 60; hh = frame // 108000
    return f"{hh:02d}:{mm:02d}:{ss:02d};{ff:02d}"

def df_to_frames(tc):
    hh, mm, ss, ff = int(tc[0:2]), int(tc[3:5]), int(tc[6:8]), int(tc[9:11])
    minutes = 60 * hh + mm
    return (3600 * hh + 60 * mm + ss) * 30 + ff - 2 * (minutes - minutes // 10)
```

Output (run):

```text
round trip for every frame of 24 hours (2,589,410 frames): True
minutes that start on ;02 (00 and 01 skipped): 01, 02, 03, 04, 05, 06, 07, 08, 09, 11, 12, 13 ...
  frame   1799 -> 00:00:59;29
  frame   1800 -> 00:01:00;02
  frame  17981 -> 00:09:59;29
  frame  17982 -> 00:10:00;00
after one real hour: drop-frame reads 01:00:00;00, non-drop would read 00:59:56.40 (3.6 s behind the clock)
```

The conversion round-trips for every one of the 2,589,410 frames in a day. Frame 1,799 is labelled 00:00:59;29 and the next frame is 00:01:00;02: the labels ;00 and ;01 do not exist in that minute. At ten minutes no labels are skipped, and after one real hour of picture, drop-frame timecode reads exactly one hour while a non-drop count would read 3.6 seconds short.

Why should animators care? Because a take that was recorded with drop-frame timecode and read as non-drop (or the reverse), or a 23.976 camera conformed as if it were 24, produces animation that drifts against picture and audio by a little more every minute: lip sync that is perfect at the start of a long take and visibly late at the end. When data from a stage does not line up, check the frame rate and the timecode mode of every device before touching a single key.

### Practical rules for a cinematic or stage pipeline

- **Agree on one project frame rate** and write it, with the timecode mode, into every shot’s metadata (Chapter 13’s time codes per second).
- **Record everything with timecode** from one master clock, and genlock everything that can be genlocked.
- **Measure latency** of each live stream (capture to screen) and compensate in the engine so the live preview of body, face and camera agree; most streaming systems let you add a per-source delay.
- **Treat recorded takes as capture data**: run Chapter 11’s checks on them and clean them like any other capture.
- **Bake before final.** Live retargeting and live simulation are for the stage; final renders use baked, checked animation and caches.

### Exercises

1. **The other direction.** Convert 01:23:45;10 to a frame count and back, and check that 00:02:00;00 is not a valid drop-frame timecode.
2. **23.976.** A 23.976 fps camera and a capture system running at true 24 fps are started together without genlock. After how many minutes are they a whole frame apart?
3. **A 50 fps stage.** A European stage runs at 50 fps with non-drop timecode. Does it need drop-frame timecode? Explain using the frame rate.

## Chapter 16. Leading animation technology

The earlier chapters each built a system. This one is about the decisions above the systems: which to build, when to adopt research, how to measure whether animation technology is working, and how to lead the mixed team of animators, technical animators and engineers who make it. It draws on the patterns that recur across studios rather than on any one studio’s practice.

### The animation technology lead

Studios give the role different names (animation technical director, lead technical animator, animation programming lead, animation director with a technical brief), but the job is the same: own the path from performance to pixels. That means three responsibilities at once.

1. **Quality.** The motion on screen meets the direction. Every technical decision is judged by what the audience sees.
2. **Throughput.** Animators spend their time on performance, not on fighting tools, waiting for builds or fixing the same pipeline bug for the tenth time.
3. **Future capability.** The team can do next year what it cannot do now: a new locomotion system, a crowd technique, a learned deformer.

The tension between the three is the substance of the job. A new motion-matching system improves future capability and may eventually improve quality, but it will cost throughput for months while the team learns it and the data is captured.

### Deciding what to build

For any proposed system (motion matching, procedural locomotion, a learned model, a USD pipeline), work through the same questions before anyone writes code:

| Question | Why it matters |
| --- | --- |
| What will the audience see that they cannot see now? | If nobody can name it, the system is for the team’s interest, not the audience’s |
| What does it replace, and what happens to the work and people around that? | Motion matching replaces state-machine authoring and adds capture, cleaning and tagging |
| What data does it need, and do we have the rights, budget and stage time for it? | Data is the hidden cost of every modern animation system (Chapters 3, 11, 12) |
| What will animators control, and how? | A system animators cannot direct gets worked around |
| How will we know it works? | Decide the measures (Chapter 4’s error at contacts, Chapter 11’s checks, play-test reports) before building |
| What is the smallest version that proves it? | A vertical slice on one character in one level beats a framework built for everything |
| What happens if it fails halfway? | Keep the old path alive until the new one has shipped once |

A useful discipline is to write the answers in a one-page proposal and have an animator, an engineer and a producer each sign off that the answers are honest. Many failed animation technology projects had no answer to the third or fourth question.

### Adopting research

SIGGRAPH, SIGGRAPH Asia, the Symposium on Computer Animation, Eurographics and the Game Developers Conference produce a steady stream of new animation methods, and every method in this book started in one of those venues or in a studio talk. Reading research well is a skill:

- **Read the video first, then the limitations section, then the method.** The video shows what works; the limitations say where it breaks; only then is the method worth the time.
- **Ask what data it needs.** Many results depend on datasets, capture setups or compute budgets a production cannot match.
- **Look for the production version.** Methods that matter usually reappear a few years later in a GDC talk or a studio paper about shipping them, with the compromises that made them practical. Inertialisation, motion matching and learned motion matching all followed this path.
- **Reproduce before you plan.** A small reimplementation, as this book did for each system, tells you more about a method’s behaviour than any number of readings.
- **Respect licences.** Published code and datasets often carry non-commercial licences. Check before anything from a paper goes near a shipping product.

### Measuring animation technology

Animation quality is judged by eye, but the systems underneath it can be measured, and leads who measure make better decisions. Useful measures, most of them already built in this book:

| Measure | Source |
| --- | --- |
| Animation CPU and GPU time per character and per frame | Engine profilers (Chapter 1) |
| Foot sliding and contact error in gameplay and cinematics | Contact checks on recorded play (Chapters 4 and 11) |
| Search cost distribution for motion matching | Logged queries (Chapter 3) |
| Rig evaluation speed and deformation regressions | CI tests (Chapter 14) |
| Capture-to-usable turnaround | Data pipeline timestamps (Chapter 11) |
| Time animators spend on fixes versus performance | Task tracking, and asking them |

The last measure matters most and is the easiest to forget. Ask animators regularly which tool or step wastes most of their week, and treat the answer as the team’s highest-priority bug.

### Structuring the team

Animation technology teams work best when the people who build tools sit with the people who use them. Common patterns:

- **Embedded technical animators** in each animation team, with a central group that owns shared rigs, tools and standards.
- **Paired development**: every animation system has an animator owner and an engineer owner, who review each other’s work and present it together.
- **Office hours and a visible request queue**, so animators know where to bring problems and can see what happens to them.
- **Shared reviews**: technical work is reviewed in the same dailies as animation, on the character and in context, not in isolation.

### Style and the animation bible

Technology scales a style; it does not create one. Before building systems that generate or modify motion procedurally, write down the project’s animation style in an **animation bible**: reference clips of the motion the team wants, the principles that matter most for this project (how weighty, how snappy, how stylised), the rules for contacts, timing and posing, and what is never acceptable. Every procedural or learned system can then be judged against it, and new team members learn the style from the same document the systems were tuned against.

### Ethics and the people behind the data

Every learned system in this book, and every motion-matching database, is built from performances. The second book set out the principles of consent, rights and credit, and Chapter 11 showed how to record them with each take. A technology lead is responsible for making those principles real: contracts that state how recordings may be used, records that follow the data into every model, credits that name performers and animators, and honesty with the team about what new tools are for. Animators and performers are far more willing to help build systems that make their work go further when they can see how those systems treat them.

### Closing

This book began by saying that the best animation technology is the kind animators stop noticing. The systems in its chapters (synchronised blends, motion matching, compression measured at the fingertips, procedural walkers, directable simulation, stable physics, tracked avatars, crowds, facial solvers, data pipelines, learned models, USD layers, regression tests and timecode) are each a way of putting more of a performer’s or an animator’s intent on screen, more reliably, at more scale. Build them that way, measure them honestly, and keep animators in charge of the motion.

### Exercises

1. **A proposal.** Write the one-page proposal for adopting motion matching on a game that currently uses hand-built locomotion state machines, answering every question in the table above.
2. **Read a paper.** Choose one recent animation paper from SIGGRAPH or the Symposium on Computer Animation. Summarise what it needs (data, compute, setup), what its limitations section admits, and what the smallest production experiment to test it would be.
3. **The wasted week.** Interview three animators (or, if you work alone, keep a log of your own week) and list the three biggest time sinks that are not animation. For each, propose a tool or a pipeline change and how you would measure its effect.

## Appendix A. Exercise solutions

Numbers marked (run) come from running the book’s listings with the change described. Open-ended exercises have model answers; yours may differ and still be right.

### Chapter 1

1. **Hidden cost** (run): with moving = 1, run = 0.001 and wave = 0.002, one frame takes 3 clip samples (walk, run and wave) instead of 1, for a contribution nobody can see. Snapping weights below 0.01 to 0 and above 0.99 to 1 brings it back to 1 sample. Snap after any smoothing filter, and keep a little hysteresis so a weight hovering at the threshold does not flicker between 0 and 0.01.
2. **A fourth layer.** Put the additive breathing node after the layered blend, so it applies on top of whatever the body is doing, with a chest-and-head mask. An additive node with weight above 0 always evaluates its clip, so it adds one sample per frame; prune it at weight 0 like any other branch, and drop it at distance with bone LOD.
3. **Order.** Character, then lantern (attached to the hand), then light (reads the lantern), then camera (frames the face). If the camera updates before the character, it frames last frame’s face: the face appears to jitter inside the frame at speed, and fast head turns lead the camera by a frame.

### Chapter 2

1. **Late marker** (run): with the run planting 10% later in its cycle, the synced 50/50 blend has the foot planted on 52.5% of frames instead of 64.2%: the two clips agree on the cycle length but not on where the stance is, so the blended foot is lifted on frames where one clip is planted. Peaks per lift stay at 1.0 here because both lifts are smooth, but the blended foot spends more time off the ground than either clip, which reads as skating. Sync markers on left-foot-down align the two stances event by event and remove the offset.
2. **Mend the triangle** (run): with run-right at (1.2, 4.0), the query (0.3, 2.5) falls in the triangle walk forward, run forward, run right, with weights 0.58, 0.17 and 0.25. The sideways component now comes from a run drifting right rather than from a sideways walking strafe, which matches the motion asked for.
3. **Split the speed.** The total factor is 4.6 / 3.8 = 1.21, so equal shares are √1.21 = 1.10 each: 10% faster cadence and 10% longer stride. For a heavy armoured character, bias toward stride warping: heavy characters read as heavy partly through slow, deliberate cadence, and speeding up their step rate makes them look frantic.

### Chapter 3

1. **Match the actor** (run): solving (1 + yt)e^(−yt) = 0.1 gives yt = 3.89; with t = 0.6 s, y = 6.48 and the half-life is 2 ln 2 / y = 0.21 s.
2. **Tags.** Skip a block if any of its frames has a disallowed tag, or better, sort the database so each block contains frames of one tag set only (split takes at tag boundaries when building blocks) and store the tag set per block. Then a whole block can be rejected before its bounding box is even tested, and the boxes stay tight because frames of different tag sets are never mixed in one box.
3. **Dance card.** Share starts, stops and idle-to-walk transitions only if the carry pose can be layered on top (it usually cannot for a heavy box, because the weight changes the whole body). Capture again: carry idle, walk and turn at the slower speeds the weight allows, pick-up and put-down at several heights, plants and pivots with the box, and stepping over obstacles. Do not capture running with a heavy box unless the design needs it.

### Chapter 4

1. **Mixed precision** (run): 14 bits on the clavicle and upper arm, 12 on the forearm and hand, 8 on the three finger segments gives a fingertip error of 0.91 mm in 30.25 bytes a frame, against 0.74 mm in 33.25 bytes with 12 bits everywhere: 9% smaller for a barely larger error. This is the reasoning behind per-track bit rates in modern codecs.
2. **Leaf first** (run): processing from the fingertip inward keeps 302 keys for the same 1 mm limit (305 root-first), with the error at 1.0 mm. The order makes only a small difference here because the error check is always measured at the fingertip; the bigger win came from measuring in object space at all. Production codecs search more globally than a single greedy pass.
3. **Contact check.** Compute the hand position in object space for both clips on the listed frames only and report the largest difference. It is the better acceptance test because the audience judges contact (is the hand on the cup?), not the whole motion: a 5 mm error during a wave is invisible, while 5 mm between a hand and a cup is a visible gap.

### Chapter 5

1. **Smooth the shudder** (run): the largest frame-to-frame pitch change falls from 4.04 degrees to 0.72 with the f = 2 Hz, ζ = 1, r = 0 follower.
2. **Wave gait** (run): at least 5 feet are planted at all times instead of 3. Each stance lasts 0.83 s instead of 0.5 s, so the feet travel further relative to the body: after the first steps, feet reach 0.24 m from their rest points instead of 0.16 m (the 0.45 m peak at the start comes from the feet beginning at rest). The legs need about 50% more reach, or the robot must walk more slowly in a wave gait, which is what insects do.
3. **Emergency step.** (Model answer, not run.) The shove carries every rest point 0.2 m sideways in two frames, so the feet planted at that moment end up far from their rest points; those already near the back of their stance cross 0.3 m and lift at once, out of turn, and the gait clock then pulls them back into rhythm over the next cycle (reset each early-lifted leg’s phase to the start of its swing). Without the rule those feet stay planted and the legs overstretch, which the IK shows as straight legs dragging. Log each out-of-turn lift to count them; the count depends on which tripod is in stance when the shove arrives.

### Chapter 6

1. **Your own compliance** (run): k = 0.973 makes PBD hang at 1.270 m at 30 Hz with 5 iterations, but the same k gives 1.071 m at 60 Hz. A tail tuned on the 30 fps platform is visibly stiffer at 60 fps unless the solver uses XPBD or a fixed simulation rate.
2. **Paint the goal** (run): with compliance rising from 0.01 at the root to 1.0 at the tip, the tip strays up to 34.6 cm from the animation, against 28.8 cm for a uniform 0.2: the root follows the keys tightly while the tip is freer than before. Painting lets the animator keep the tail’s base on the keys and the tip expressive.
3. **Stiffer bake** (run): with 16 length passes, segments stay between 9.00 and 9.13 cm and the baked bone tips are within 3.2 mm of the simulation (9.3 mm with 4 passes). The cost is four times the constraint work per substep.

### Chapter 7

1. **Critical step** (run): explicit PD stays stable up to about kₚ = 970 at 60 Hz. The estimate Δt < 2 / √(kₚ / I) alone allows about 5,200; the tighter real limit comes from the damping term, which also has to satisfy Δt · k_d / I < 2, and with critical damping (k_d = 2√(kₚ I)) that gives kₚ < I / Δt² ≈ 1,300. Stiffness and damping limits combine to the observed value.
2. **A child and a giant** (run): the push absorbed without stepping is the foot margin times √(g / z). Scaling the foot with height, the child (0.55 m) absorbs 0.26 m/s, the adult 0.33 m/s and the large creature (1.6 m) 0.44 m/s. The absolute push scales with the square root of size, so large creatures look steady and children stumble easily, as reference shows.
3. **Bracing** (run): leaning 2 cm back increases the margin to the toe from 10 cm to 12 cm, so the absorbable push rises from 0.33 to 0.40 m/s, about 20% more.

### Chapter 8

1. **Stretch budget** (run): the target is 0.75 m from the shoulder; with 4% stretch the arm reaches 0.593 m, so the hand still falls 15.7 cm short. Stretch hides small calibration errors, not large ones; for big misses move the clavicle or the body.
2. **Height and span** (run): body scale 1.81 / 1.64 = 1.104, arm scale 1.92 / 1.66 = 1.157. Scaled by the body scale only, the avatar’s arm is too short for this long-armed user’s straight reach, and the hand falls 30.2 mm short of the controller: the opposite failure to the chapter’s example.
3. **Body yaw.** Compute the hands’ forward direction (perpendicular to the line between the hands, pointing away from the head) when both hands are in front of the body; blend it with the head’s yaw; keep the body yaw unless the target differs by more than 30 degrees, then follow with a spring. Looking over the shoulder with hands at the sides, the hand term is unreliable, so ignore it (hands behind or beside the body), the head yaw exceeds the dead zone, and the body slowly turns toward the look, which is what people do if they keep looking; a short glance stays inside the dead zone and the body does not move.

### Chapter 9

1. **Clip spacing** (run): with a 10% play-rate limit, 4 clips cover 94%, 6 cover 98.3% and 8 (0.75 to 2.0 m/s) cover 99.4%. Halving the tolerance roughly doubles the library.
2. **Rows per frame**: 12,000 vertices need ⌈12,000 / 4,096⌉ = 3 rows per frame, so a 60-frame loop is 4,096 × 180 pixels, 5.6 MB in half-float RGBA (8 bytes a pixel).
3. **Turning crowds.** Treat speed and turn rate as a 2D grid: with ±20% on speed you need about three speeds (for example 1.0, 1.35, 1.75 m/s), and turn rate can be covered with straight, ±30 and ±60 degrees per second, so 3 × 5 = 15 clips, fewer if turns are mirrored (3 × 3 = 9 authored). Blend or switch between neighbouring turn clips on the shared beat.

### Chapter 10

1. **Condition and noise** (run): at a 0.85 mix the condition number falls from 43 to 13, and the temporal solver’s errors on jawOpen and mouthStretch fall from about 0.22 to 0.09. Here the per-shape prior makes them worse (0.13 and 0.17), because the data can now tell the shapes apart and the prior only biases the answer: priors help only where the data is ambiguous.
2. **One more landmark set** (run): with 20 landmarks that only mouthStretch moves, jawOpen and mouthStretch errors fall to 0.025 and 0.022. The condition number stays at 44 because the pucker and funnel pair is still ambiguous, and their errors stay near 0.2. The overall condition number hides which pair is the problem; inspect the smallest singular vectors to see which shapes they mix.
3. **Exclusive pair.** A penalty such as c · max(0, w_blink − 0.3) · max(0, w_wide − 0.3) is zero unless both shapes are above 0.3 at once. It is not quadratic or convex (it couples the two weights through a product of hinges), so it does not fit the simple projected-gradient form. Solve it with an iterative method that handles non-convex terms, or alternate: fix one weight, solve for the other, and repeat.

### Chapter 11

1. **Merge ranges**: merging gaps of up to two frames turns the spine report into one range, 90 to 111, while the foot report stays 41 to 48 and 131 to 132.
2. **Bone lengths.** In a rotation-only BVH, as in the listing, bones cannot change length, so the check can only fire on formats that store a translation per joint (many solvers export these) or on world positions computed from markers. The check itself: compute |knee − hip| and |ankle − knee| per frame, take the median of each, and flag frames that differ from it by more than 1%. A 3 cm stretch on a 0.45 m shin is 6.7%, far over the limit.
3. **Floor offset.** A take where the actor never stands on the floor (jumping between boxes, climbing, sitting on a stool) or where one foot is always raised breaks the assumption. Estimate the floor from the stage calibration or a separate standing take, or from the most common height of low ankle positions across many takes of the session (a histogram peak), not from one take’s minimum.

### Chapter 12

1. **Without the noise** (run): the one-step errors fall to 0.08 degrees for the network, the linear model still collapses (23 degrees of swing against 71), and the phase-conditioned network **explodes** (its legs swing through hundreds of degrees). Trained only on perfect data, it never saw a slightly wrong pose, so its own small errors take it somewhere it has no idea how to return from. Noise in the training data works as augmentation that teaches recovery; production systems add noise deliberately, or train on their own rollouts.
2. **Wrong clock** (run): with the phase advanced 15% too fast, the generated walk steps at about 1.5 cycles a second instead of 1.3, while the thigh swing stays at the speed-appropriate 69 degrees. The network follows the phase for timing and the speed for the shape of the step, so the character hurries with normal-length steps. The phase is a strong control, which is why games must drive it at the cadence their capture really has.
3. **Unseen and outside** (run): at 2.2 m/s the linear model collapses again (38 degrees of swing against 98), the network without phase keeps the swing but drifts out of time, and the phase network tracks within 4 degrees, because the extrapolation in this toy data is smooth. On real capture, extrapolation is far less reliable: a sprint is not a faster walk. A game that lets players outrun the data should clamp the model’s inputs to the trained range and get extra speed from procedural stride warping (Chapter 2), or capture the sprint.

### Chapter 13

1. **A stronger opinion** (run): with one time sample on frame 13 in `fix.usda`, the ball sits at the fixed position on frames 12, 13 and 14, and on every other frame. USD takes all of an attribute’s time samples from the strongest layer that has any; it does not merge samples frame by frame across layers. A fix layer must contain the whole curve (or use a different attribute, such as an extra translate op), which is a common surprise for animators coming from layered animation in DCC tools.
2. **Variants** (run): if the radius is still authored directly on the prim in the layout layer, the composed radius stays at 0.2 whatever variant is selected, because in USD’s strength order local opinions beat variant opinions in the same layer. After clearing the local radius, the layout layer alone shows 0.1 (small is the default selection) and the shot, selecting large, shows 0.3.
3. **Round trip at 30 fps** (run): Blender writes `timeCodesPerSecond = 30` and `framesPerSecond = 30`. A tool that assumes 24 plays the 24 time codes over one second instead of 0.8 seconds, 25% too slow, and anything synchronised by seconds (audio, other assets) drifts against it. Always read time codes per second from the file.

### Chapter 14

1. **Tolerance.** Use per-region tolerances: tight on the face and hands (0.5 mm or less, close-ups magnify), looser on the body (1 to 2 mm), loosest on parts covered by clothing or rarely seen (feet in boots, 3 to 5 mm). Weight production poses from close-up shots more heavily than range-of-motion extremes that never appear on screen.
2. **A fourth rule.** Count the vertex groups with non-zero weight for each vertex that belong to deform bones and report vertices above the limit. Adding a third deform bone and parenting with automatic weights makes some vertices near the joints take three influences, which the rule reports.
3. **Which shots?** For each shot, sample the elbow’s bend angle (and any other joint the change affects) over the shot’s frames, and find shots that reach the region of motion where the regression test showed the change (here, elbows bent beyond about 90 degrees). Rank them by how far into that region they go and how close the camera is to the arm, and review the top of the list first.

### Chapter 15

1. **The other direction** (run): 01:23:45;10 is frame 150,610, which converts back to 01:23:45;10. 00:02:00;00 is not a valid label: at minute 2 the labels ;00 and ;01 are skipped, so the frame after 00:01:59;29 is 00:02:00;02, and the conversion formula maps the invalid label onto a frame that already has another label.
2. **23.976.** The two rates differ by 24 − 24000/1001 = 0.024 frames a second, so they are a whole frame apart after about 41.7 seconds, well under a minute. This is why everything on a stage is genlocked.
3. **A 50 fps stage.** No. Drop-frame timecode exists only to make labels at the fractional NTSC rates (30000/1001 and multiples) match the clock. At exactly 50 fps, 50 labels a second count real time exactly.

### Chapter 16

The three exercises are open-ended. Good answers to the first name a measurable goal (for example, a specified reduction in locomotion foot sliding and authoring time), the capture budget and rights, the animator controls (tags, weights, overrides), the measures (Chapter 3’s cost logs, Chapter 11’s checks), a vertical slice on one character, and a fallback to the existing state machines until the new system has shipped once.

## Appendix B. Mathematics reference

This appendix collects the formulas used in the book, with the chapter where each appears. The second book’s Appendix B covers quaternions, Bezier curves, the f, ζ, r spring, two-bone IK, inertialisation and skinning, and is not repeated here.

### Phase and synchronised blending (Chapter 2)

For clips with cycle lengths T₁ and T₂ blended with weight w, a sync group uses one normalised phase φ ∈ [0, 1) and a blended cycle length T = (1 − w)T₁ + wT₂, advancing φ by Δt / T each frame. Each clip is sampled at φ times its own length. With sync markers, φ is defined piecewise: between consecutive markers mᵢ and mᵢ₊₁ in each clip, time is mapped linearly so the markers coincide.

### Gradient band interpolation (Chapter 2)

For sample points pᵢ and a query p, each sample’s raw influence is hᵢ(p) = min over j ≠ i of [1 − (p − pᵢ)·(pⱼ − pᵢ) / |pⱼ − pᵢ|²], clamped below at 0. Weights are wᵢ = hᵢ / Σⱼ hⱼ. The polar variant measures differences in angle and magnitude separately.

### Critically damped spring prediction (Chapter 3)

With half-life h, define y = 2 ln 2 / h. For a velocity v, acceleration a and goal velocity v_g, let j₀ = v − v_g and j₁ = a + j₀y. After time t:

- v(t) = e^(−yt)(j₀ + j₁t) + v_g
- a(t) = e^(−yt)(a − j₁yt)
- x(t) = x + e^(−yt)(−j₁/y² + (−j₀ − j₁t)/y) + j₁/y² + j₀/y + v_g t

From rest toward a goal, the remaining velocity gap after time t is (1 + yt)e^(−yt) of the initial gap.

### Bounding-box lower bound (Chapter 3)

For a box with per-feature minimum l and maximum u, a query q and weights w, no frame inside the box can cost less than Σₖ [wₖ · max(0, lₖ − qₖ, qₖ − uₖ)]². Any box whose bound is at least the best cost found so far can be skipped without changing the result.

### Smallest-three quaternion encoding (Chapter 4)

Find the component of largest magnitude, flip the quaternion’s sign if that component is negative, store its index in 2 bits, and quantise the other three, each of which lies in [−1/√2, 1/√2]. With b bits, a value c is stored as round((c + 1/√2) / √2 · (2ᵇ − 1)). Decode the three, then recover the fourth as √(1 − a² − b² − c²). The quantisation step is √2 / (2ᵇ − 1), so each extra bit halves the step and roughly halves the error.

### Object-space error of a chain (Chapter 4)

A rotation error δ (radians) at a joint moves a point at distance r beyond it by about rδ. The error at the end of a chain is bounded by the sum of each joint’s error times its distance to the end, which is why tolerances must be set at the end of the chain, not per joint.

### XPBD distance constraint (Chapter 6)

For particles i and j with inverse masses wᵢ, wⱼ, rest length L₀, compliance α and time step Δt: C = |pⱼ − pᵢ| − L₀, n = (pⱼ − pᵢ)/|pⱼ − pᵢ|, α̃ = α / Δt². Each iteration computes Δλ = (−C − α̃λ) / (wᵢ + wⱼ + α̃), adds it to λ (reset to 0 each step), and moves pᵢ by −wᵢΔλn and pⱼ by +wⱼΔλn. With α = 0 this is plain, rigid PBD. A hanging chain of N particles of mass m below a fixed point stretches by α g m N(N + 1)/2 in total.

### Stable (implicit) PD control (Chapter 7)

Evaluating the PD terms at the end of the step and solving for the new velocity gives, for one joint with inertia I, gains kₚ and k_d, target q_t and external torque τ:

v′ = (I v + Δt(kₚ(q_t − q) + τ)) / (I + Δt k_d + Δt² kₚ), then q′ = q + Δt v′.

The denominator grows with the gains, so the update stays bounded for any kₚ and k_d. The explicit form is stable only roughly while Δt√(kₚ/I) < 2 and Δt k_d / I < 2.

### Linear inverted pendulum and capture point (Chapter 7)

With centre-of-mass height z and ω = √(g / z), the horizontal dynamics are ẍ = ω²(x − p), where p is the centre of pressure, limited to the support polygon. The capture point is ξ = x + ẋ/ω, and ξ̇ = ω(ξ − p). The body can stop without stepping only if ξ can be kept inside the support polygon. The largest instantaneous push a standing body absorbs is Δv = (distance from the centre of mass to the edge of support) × ω.

### FABRIK (Chapter 8)

For joints p₀ … pₙ with lengths dᵢ = |pᵢ₊₁ − pᵢ| and target t: if |t − p₀| ≥ Σdᵢ, straighten the chain toward t. Otherwise repeat until the end is within tolerance: set pₙ = t and for i = n−1 down to 0 set pᵢ = pᵢ₊₁ + dᵢ (pᵢ − pᵢ₊₁)/|pᵢ − pᵢ₊₁|; then set p₀ to the root and for i = 0 to n−1 set pᵢ₊₁ = pᵢ + dᵢ (pᵢ₊₁ − pᵢ)/|pᵢ₊₁ − pᵢ|. A pole constraint rotates intermediate joints about the root-to-end axis toward the pole after each pass.

### Bounded, regularised least squares (Chapter 10)

To solve min |Bw − y|² + wᵀRw + s|w − w_prev|² subject to 0 ≤ w ≤ 1, set H = BᵀB + R + sI and g = Bᵀy + s w_prev, and iterate w ← clip(w − η(Hw − g), 0, 1) with step η = 1/λ_max(H). The condition number of B (largest over smallest singular value) measures how ambiguous the shape set is for the given landmarks.

### Principal components (Chapter 12)

Standardise the data (subtract the mean, divide by the standard deviation per channel), form the covariance matrix, and take its eigenvalues in decreasing order. The fraction of variance explained by the first k components is the sum of the first k eigenvalues over the sum of all.

### Drop-frame timecode (Chapter 15)

At 30000/1001 fps, labels ;00 and ;01 are skipped at the start of every minute not divisible by ten. A ten-minute block holds 17,982 frames and a non-tenth minute 1,798. From a frame count f: d = ⌊f / 17982⌋, m = f mod 17982, and f′ = f + 18d + 2⌊(m − 2) / 1798⌋ when m > 1 (otherwise f′ = f + 18d); then FF = f′ mod 30, SS = ⌊f′/30⌋ mod 60, MM = ⌊f′/1800⌋ mod 60, HH = ⌊f′/108000⌋. In reverse, with total minutes M = 60·HH + MM: f = 30(3600·HH + 60·MM + SS) + FF − 2(M − ⌊M/10⌋).

## Appendix C. Glossary

**Acceleration structure.** Precomputed data (bounding boxes, a k-d tree) that lets a search skip most of a database without changing its answer.

**Active ragdoll.** A physics-simulated body whose joints have motors that follow an animation.

**Animation bible.** A project document that defines the animation style with references, principles and rules.

**Bone animation texture.** A texture storing bone matrices per frame for GPU skinning, an alternative to vertex animation textures.

**Capture point.** The point on the ground where a falling inverted pendulum would have to step to come to rest; ξ = x + ẋ/ω.

**Centre of pressure.** The point under the feet through which the ground’s reaction acts; it can only move within the support polygon.

**Compliance.** The inverse of stiffness (metres per newton for a distance constraint); the XPBD parameter.

**Component space.** Bone transforms relative to the character’s root; also called model or mesh space.

**Condition number.** The ratio of a matrix’s largest to smallest singular value; large values mean small data errors produce large solution errors.

**Dance card.** A capture plan listing every move an actor must perform to cover a motion-matching database.

**Determinism.** The property that the same inputs always produce exactly the same output, on every machine.

**Drop-frame timecode.** A timecode labelling scheme for 29.97 fps video that skips two labels a minute (except every tenth minute) to stay in step with the clock.

**Duty factor.** The fraction of a gait cycle a foot spends on the ground.

**Evaluate phase.** The part of a runtime’s frame that samples clips, blends poses and runs IK, often on worker threads.

**FABRIK.** Forward And Backward Reaching Inverse Kinematics, an iterative IK solver for chains of any length.

**Feature (motion matching).** A number describing a frame (a future root position, a foot velocity) used to compare frames in a search.

**Genlock.** Locking devices to a common reference signal so they capture or display frames at the same instants.

**Gradient band interpolation.** A method of weighting blend-space samples by influences that fall off toward every other sample.

**Half-life.** The time for a critically damped spring to close half the gap to its goal; the control for trajectory prediction.

**Layer (USD).** A file containing opinions about prims; layers stack, and stronger layers win.

**Leader (sync group).** The clip in a sync group whose time advances normally and drives the others.

**Level of detail (animation).** Reducing animation work for characters that are small on screen: lower update rates, fewer bones, no IK, cheaper representations.

**Linear inverted pendulum.** A model of balance that treats the body as a point mass at constant height above a massless leg.

**Motion matching.** Selecting, several times a second, the frame of a motion database whose features best match the current state and request.

**Override (USD).** An opinion about a prim defined in another layer; animation layers consist of overrides.

**Phase.** A number from 0 to 1 (or an angle) saying how far through a cycle a motion is.

**Pose graph.** A tree of nodes that produce and combine poses; also called an animation graph or blend tree.

**Pose-matching constraint.** A soft constraint pulling a simulated particle or body toward its position in an animation.

**Position-based dynamics (PBD).** A simulation method that corrects predicted positions directly to satisfy constraints.

**Pruning.** Skipping the evaluation of graph branches whose weight is zero.

**Range-of-motion session.** A capture session in which an actor performs each joint movement or facial action in isolation, for calibration.

**Regression test.** An automated test that compares a new version against an approved baseline to catch unintended changes.

**Smallest three.** A quaternion compression that drops the largest component and quantises the other three.

**Solver (facial).** The step that converts tracked facial data into rig control values.

**Stable PD.** A PD controller evaluated at the end of the time step, which stays stable at high gains.

**Stride warping.** Changing locomotion speed by scaling stride length procedurally instead of changing play rate.

**Substep.** One of several smaller simulation steps taken within a frame.

**Support polygon.** The area enclosed by the parts of the feet in contact with the ground.

**Sync marker.** A named event in a clip (such as left foot down) used to align clips in a blend.

**Tag (motion matching).** A label on a range of database frames used to include or exclude them from a search.

**Three-point tracking.** Tracking only the head and two hands, as with a VR headset and controllers.

**Time code (USD).** The unit of time for time samples; time codes per second sets the playback rate.

**Timecode (SMPTE).** A label HH:MM:SS:FF identifying each frame, used to synchronise recordings.

**UsdSkel.** USD’s schema for skeletons, skeletal animation and skinning.

**Update phase.** The part of a runtime’s frame that reads game state, advances clip times and decides weights and transitions.

**Validator.** Code that checks an asset against pipeline rules before it is published.

**Variant set (USD).** A named set of alternatives within an asset, one of which is selected.

**Vertex animation texture (VAT).** A texture storing vertex positions or offsets per frame, played back in the vertex shader.

**Virtual vertex.** A point placed at a fixed distance from a bone and used to measure compression error in object space.

**XPBD.** Extended position-based dynamics, which uses compliance so stiffness does not depend on time step or iteration count.

## Appendix D. Sources and further reading

### Checked for this edition

Each source below was opened and checked in December 2026 for the facts the book uses from it.

- Daniel Holden, [“Spring-It-On: The Game Developer’s Spring-Roll-Call”](https://www.theorangeduck.com/page/spring-roll-call) (March 2021): the half-life parameterisation and the exact critically damped spring used for trajectory prediction in Chapter 3.
- Daniel Holden, [“Code vs Data Driven Displacement”](https://www.theorangeduck.com/page/code-vs-data-driven-displacement) (September 2021): simulation-led versus animation-led movement and the ways to reconcile them; it links the open-source [Motion-Matching example code](https://github.com/orangeduck/Motion-Matching).
- Rune Skovbo Johansen, [*Automated Semi-Procedural Animation for Character Locomotion*](https://runevision.com/thesis/) (master’s thesis, Aarhus University, 2009): section 6.3, gradient band interpolation, and 6.3.1, gradient bands in polar space.
- Unity Manual, [2D blending](https://docs.unity3d.com/Manual/BlendTree-2DBlending.html): the Simple Directional, Freeform Directional and Freeform Cartesian blend types.
- Unreal Engine API, [FBlendSpaceTriangle](https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Runtime/Engine/FBlendSpaceTriangle): blend spaces store triangles built from their sample points.
- Unreal Engine documentation, [Pose Warping](https://dev.epicgames.com/documentation/unreal-engine/pose-warping-in-unreal-engine): the Stride Warping and Orientation Warping nodes.
- Unreal Engine documentation, [Motion Matching](https://dev.epicgames.com/documentation/unreal-engine/motion-matching-in-unreal-engine): the Pose Search plugin, databases, schemas and the Motion Matching node; and Epic Games, [Game Animation Sample Project announcement](https://www.unrealengine.com/blog/game-animation-sample) (June 2024).
- Nicholas Frechette, [“The Animation Compression Library in Unreal Engine 5.3”](https://nfrechette.github.io/2023/09/17/acl_in_ue) (2023): ACL as the default codec in UE 5.3; [“Animation Compression: Measuring Accuracy”](https://nfrechette.github.io/2016/11/01/anim_compression_accuracy) (2016): virtual vertices in object space; [“Animation Compression: Advanced Quantization”](https://nfrechette.github.io/2017/03/12/anim_compression_advanced_quantization) (2017): per-track bit rates; [“Pitfalls of linear sample reduction: Part 4”](https://nfrechette.github.io/2019/07/31/pitfalls_linear_reduction_part4) (2019): why ACL keeps every sample.
- Position-based dynamics: bibliography of the [PositionBasedDynamics library](https://positionbaseddynamics.readthedocs.io/en/stable/bibliography.html), for the citations of Müller and colleagues (2007) and Macklin, Müller and Chentanez (2016); [“Small Steps in Physics Simulation”](https://diglib.eg.org/handle/10.1145/3309486-3340247) (Symposium on Computer Animation 2019); Matthias Müller’s [Ten Minute Physics](https://matthias-research.github.io/pages/tenMinutePhysics/index.html) tutorials.
- Jie Tan, Karen Liu and Greg Turk, [“Stable Proportional-Derivative Controllers”](https://faculty.cc.gatech.edu/~turk/my_papers/stable_pd.pdf) (IEEE Computer Graphics and Applications, 2011): evaluating PD control at the next time step, stable when k_d ≥ kₚΔt.
- Jerry Pratt, John Carff, Sergey Drakunov and Ambarish Goswami, [“Capture Point: A Step toward Humanoid Push Recovery”](https://cs.utexas.edu/~shivaram/readings/b2hd-PrattCDG2006.html) (IEEE-RAS Humanoids 2006, pages 200 to 207).
- KangKang Yin, Kevin Loken and Michiel van de Panne, [“SIMBICON: Simple Biped Locomotion Control”](https://www.cs.ubc.ca/~van/papers/2007-siggraph-simbicon.pdf) (ACM Transactions on Graphics, SIGGRAPH 2007): the swing-hip feedback law θ_d = θ_d0 + c_d·d + c_v·v.
- Jiaxi Jiang and colleagues, [“AvatarPoser: Articulated Full-Body Pose Tracking from Sparse Motion Sensing”](https://arxiv.org/abs/2207.13784) (ECCV 2022).
- Alexander Winkler, Jungdam Won and Yuting Ye, [“QuestSim: Human Motion Tracking from Sparse Sensors with Simulated Avatars”](https://arxiv.org/abs/2209.09391) (2022).
- Meta, [“Create More Natural Movements Using Inside-Out Body Tracking and Generative Legs”](https://developers.meta.com/horizon/blog/inside-out-body-tracking-and-generative-legs/) (2023).
- Sebastian Starke, Ian Mason and Taku Komura, [“DeepPhase: Periodic Autoencoders for Learning Motion Phase Manifolds”](https://i.cs.hku.hk/~taku/deepphase.pdf) (SIGGRAPH 2022).
- David Rosen, [“Animation Bootcamp: An Indie Approach to Procedural Animation”](https://gdcvault.com/play/1020049/Animation-Bootcamp-An-Indie-Approach) (GDC 2014).
- Epic Games, [MetaHuman Animator capture device requirements](https://dev.epicgames.com/documentation/en-us/metahuman/metahuman-animator-capture-device-requirements): iPhone, Android, stereo head-mounted cameras and webcams.
- Linux Foundation, [announcement of the Alliance for OpenUSD](https://www.linuxfoundation.org/press/announcing-alliance-for-open-usd-aousd) (August 2023): founded by Pixar, Adobe, Apple, Autodesk and NVIDIA.
- Pyblish, [“How it works”](https://github.com/pyblish/pyblish/wiki/End-User-How-it-works): selection, validation, extraction and conform.
- StarWars.com, [“The Mandalorian: StageCraft” feature](https://starwars.com/news/the-mandalorian-stagecraft-feature), on ILM’s LED volume.
- Every Blender listing was run with the `bpy` 5.3.1 module from the Python Package Index on Python 3.13; the plain-Python and NumPy listings with Python 3.13 and NumPy 2.5.3; the USD listings with `usd-core` 26.11. Engine code paths (Unreal Engine, Unity, Godot), headsets and capture stages are described from their documentation and were not run.

### Papers and talks cited from the second book

The following appear in *Advanced 3D Animation*’s Appendix D and are referred to here: Aristidou and Lasenby’s FABRIK (2011); Bollo’s inertialisation talk (GDC 2018); Clavet’s motion-matching talk (GDC 2016); Holden, Komura and Saito’s phase-functioned neural networks (SIGGRAPH 2017); and Holden, Kanoun, Perepichka and Popa’s learned motion matching (SIGGRAPH 2020).

### Further reading (books, not checked online for this edition)

- Jonathan Cooper, *Game Anim: Video Game Animation Explained* (second edition 2021).
- Jason Gregory, *Game Engine Architecture*, for the runtime side of animation systems (the animation chapters cover poses, blending and pipelines).
- Ian Millington, *Game Physics Engine Development*, for the physics background to Chapters 6 and 7.

### Tools named

- Blender (blender.org): the `bpy` module, BVH import, USD export, OpenEXR output, armatures and IK constraints.
- OpenUSD and the `usd-core` Python package; `usdview`, `usdcat`, `usdtree` and `usdchecker`.
- Unreal Engine: Animation Blueprints, Animation Insights, Pose Search and Motion Matching, Stride and Orientation Warping, ACL, Control Rig, Sequencer, Take Recorder, Live Link, the Mass framework, MetaHuman Animator.
- Unity: Animator Controller and blend trees, Playables, Timeline, Recorder, Animation Rigging, articulation bodies.
- Godot: AnimationTree and skeleton modifiers.
- Houdini crowds and its game tools for vertex animation textures; Golaem for film crowds.
- Pyblish, Kitsu, Flow Production Tracking and ftrack for pipelines.

### In this library

- *3D Animation: From First Keyframe to Demo Reel* and *Advanced 3D Animation*, the first two books in this series.
- *Advanced Blender for Game Developers*: add-ons (Chapter 17) and studio pipelines and USD (Chapter 19).
- *Game AI* and *Game Programming Fundamentals*, for crowds, steering and engine loops.
- *Reinforcement Learning*, *Computer Vision and Multimodal AI* and *Data for AI*, for the background to Chapters 10 to 12.
