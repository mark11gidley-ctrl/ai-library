# Advanced 3D Animation: Mechanics, Rigs, Dynamics and Real-Time Systems

The sequel to *3D Animation: From First Keyframe to Demo Reel* · Dec 24, 2026

## Preface

This book is the sequel to *3D Animation: From First Keyframe to Demo Reel*. That book taught the whole path from a first bouncing ball to a reel. This one takes each part of that path to the level a senior animator, a technical animator or an animation lead works at: the mathematics under the curves, creatures with four legs or six, scenes where two characters have to listen to each other, rigs that deform like flesh, physics you can direct, and the systems that play animation inside a game at sixty frames a second.

### Who it is for

1. **Readers of the first book** who have finished its exercises and want the next step.
2. **Working animators** who want the technical depth to talk to riggers, engineers and supervisors as equals.
3. **Technical animators and rigging artists** who want the performance side as much as the tools.
4. **Game developers** building animation systems: IK, blending, motion matching and physics-based characters.

### What this book assumes

You should be comfortable with everything in the first book: the twelve principles, the Graph Editor, timing and spacing, blocking and splining, a basic IK/FK rig, walk and run cycles, lip sync, cameras, motion capture cleanup and exporting to an engine. You should also be able to read short Python programs. When this book uses an idea from the first book, it names the chapter instead of teaching it again.

| You want | Where it is |
| --- | --- |
| The basics of keys, curves, rigs and cycles | *3D Animation*, chapters 1 to 9 |
| Building a production control rig, IK/FK snapping, stretchy limbs, the 52 face-capture shapes, correctives driven by bone angle | *Advanced Blender for Game Developers*, chapters 11 to 13 |
| The mathematics, mechanics, systems and leadership on top of all that | This book |

### How the book is organised

| Part | Chapters | What you learn |
| --- | --- | --- |
| I. Craft | 1 to 3 | Rotation mathematics and curve analysis, creature locomotion, advanced acting |
| II. Rigs and deformation | 4 to 6 | Space switching, spline spines and twist, skinning mathematics, correctives, facial performance systems |
| III. Physics and interaction | 7 to 8 | Springs and dynamic chains you can direct, props, contact and fights |
| IV. Capture and real time | 9 to 12 | Retargeting mathematics, runtime IK, inertialisation, motion matching, animator tools, physics-based and machine-learning animation |
| V. Style, pipeline and leadership | 13 to 16 | Stylised animation, studio pipelines, previs and supervision, and choosing a specialism |

Each chapter ends with exercises, and Appendix A has worked solutions. Appendix B collects the mathematics in one place: quaternions, Bezier curves, springs, IK and skinning.

### Tools and versions

The main tool is **Blender 5.3**, as in the first book. The ideas carry straight over to Maya, Houdini, MotionBuilder and the game engines, and each chapter names the equivalent tools where they differ. Game-side material targets **Unity 6**, **Godot 4** and **Unreal Engine 5**, with the algorithms written out in plain Python so you can port them to any engine.

### How the code was tested

Every Python listing marked as run was run for this edition: the plain-Python and NumPy listings on Python 3.13 with NumPy 2.5, and the Blender listings with the `bpy` 5.3.1 module from the Python Package Index. The outputs printed under each listing come from those runs. Anything that needs Blender’s interface, a GPU or a game engine could not be run here and is marked where it appears.

To keep chapters readable, some listings are abridged to the lines that matter. Where lines are left out, a comment in the listing says what they do (scene setup, printing, or helper functions such as the quaternion code in Appendix B), and the printed output is still from the full program.

### A note on practice

None of the mathematics in this book replaces looking. The tools here measure arcs, spacing, foot slide and volume, and they catch mistakes you would otherwise miss at the end of a long day. But the final judge of every shot is a person watching it at full speed. Act the motion out, film yourself, study the reference, and use the numbers to check what your eyes already suspect.

## Chapter 1. Curve craft: rotation mathematics and motion analysis

Senior animators fix curves faster than juniors because they know why a curve misbehaves. Most mysterious flips, wobbles and broken arcs come from three facts: rotations are not vectors, each channel is interpolated on its own, and Bezier handles have rules of their own. This chapter turns those facts into tools you can use every day.

### Three ways to store a rotation

| Representation | Numbers | Strengths | Weaknesses |
| --- | --- | --- | --- |
| Euler angles | 3 angles in a fixed order | Easy to read and key one axis at a time; can store more than one full turn | Gimbal lock; the same orientation has many spellings; interpolation depends on the order |
| Axis-angle | An axis and an angle | Natural for a single hinge or a spin | Awkward to combine or blend |
| Quaternion | 4 numbers (w, x, y, z) of length 1 | No gimbal lock; smooth shortest-path blending (slerp); cheap to combine | Four curves that are hard to read; cannot store more than half a turn between keys; q and minus q are the same orientation |

Animation software keys the numbers, not the orientation. When Blender interpolates an Euler rotation, it interpolates X, Y and Z separately, then builds a rotation from the three results. Two keys that look similar in the viewport can be far apart in the numbers, and the in-between frames take the long way round. This is the root of most rotation problems.

### Gimbal lock, precisely

An XYZ Euler rotation means: rotate about X, then about Y, then about Z, each about the parent’s axes. Written as matrices, R = Rz · Ry · Rx. The middle angle (Y here) decides how far apart the first and last axes sit. At Y = 90 degrees the X axis has been turned onto the Z axis, so turning X and turning Z do the same thing: one degree of freedom is gone. Near that point small changes in orientation need large, fast changes in X and Z, and that is what you see as a flip or a spinning curve.

You cannot remove gimbal lock from Euler angles, but you can keep the controls away from it. Choose a **rotation order** that puts the axis which turns least in the middle. Which of the other two goes first and which last also changes the result, depending on how the motion was performed, so measure rather than rely on a rule. For a head on a Z-up rig that looks left and right a lot (Z), nods less (X) and tilts least (Y), the measurement below picks XYZ: Y in the middle, Z applied last.

The listing below measures this instead of guessing. It builds a head performance (yaw swinging 80 degrees each way, a 30 degree nod and an 8 degree tilt) and, for all six orders, finds the worst middle angle. The closer that gets to 90, the closer the control comes to locking.

```python
# euler_filter.py (part 2): which rotation order keeps the middle angle furthest from 90?
ORDERS = ['XYZ', 'XZY', 'YXZ', 'YZX', 'ZXY', 'ZYX']
def middle_angle(m_world, order):
    """Middle angle (degrees) when the matrix is written as R = R[order[2]] R[order[1]] R[order[0]]."""
    a = {'X': 0, 'Y': 1, 'Z': 2}
    i, j, k = a[order[0]], a[order[1]], a[order[2]]
    sign = 1 if (j - i) % 3 == 1 else -1     # even or odd permutation
    return abs(deg(math.asin(max(-1, min(1, -sign * m_world[k][i])))))

poses = []
for t in range(0, 100):
    yaw = 80*math.sin(t*0.07); pitch = 30*math.sin(t*0.13); roll = 8*math.sin(t*0.05)
    m = mul(rot('Z', math.radians(yaw)), mul(rot('X', math.radians(pitch)), rot('Y', math.radians(roll))))
    poses.append(m)
for o in ORDERS:
    print(o, round(max(middle_angle(m, o) for m in poses), 1))
```

Output (run):

```text
order  worst middle angle (deg)
XYZ      8.0
XZY     80.4
YXZ     30.0
YZX     79.5
ZXY     30.1
ZYX     28.7
```

XYZ never brings the middle axis past 8 degrees. XZY and YZX put the big yaw in the middle and come within 10 degrees of lock. Run the same test on any control that keeps flipping: sample its world orientation over the shot and pick the order with the smallest worst case. Then change the order on the rig, not in the middle of a shot, because changing the order changes the meaning of every existing key. Blender 5.3 can convert existing keys when you change a bone’s rotation mode (Pose ▸ Animation ▸ Convert Rotation Mode).

### The Euler filter, from the inside

An orientation has many Euler spellings. Adding 360 degrees to any angle gives the same orientation, and every triple (x, y, z) has a twin (x + 180, 180 minus y, z + 180) that also gives the same orientation. Motion capture, baking and constraint results often switch between spellings from one frame to the next, which shows up as vertical jumps in the Graph Editor. The **Discontinuity (Euler) Filter** in Blender and the Euler filter in Maya repair this by choosing, for each frame, the spelling closest to the previous frame.

```python
# euler_filter.py (part 1)
def wrap_near(angle, ref):
    """Add whole turns to angle so it lies within half a turn of ref."""
    return angle + 2*math.pi*round((ref - angle) / (2*math.pi))

def euler_filter(frames):
    out = [list(frames[0])]
    for e in frames[1:]:
        prev = out[-1]
        twin = [e[0] + math.pi, math.pi - e[1], e[2] + math.pi]
        best = None
        for cand in (e, twin):
            c = [wrap_near(cand[i], prev[i]) for i in range(3)]
            d = sum((c[i] - prev[i])**2 for i in range(3))
            if best is None or d < best[0]:
                best = (d, c)
        out.append(best[1])
    return out

# An object spins 40 degrees a frame about Z while tilted 20 degrees in X.
raw = []
for f in range(10):
    m = mul(rot('Z', math.radians(40*f)), rot('X', math.radians(20)))
    raw.append(euler_xyz_from_matrix(m))
fixed = euler_filter(raw)
```

Output (run):

```text
frame   raw Z   filtered Z
    0     0.0        0.0
    1    40.0       40.0
    2    80.0       80.0
    3   120.0      120.0
    4   160.0      160.0
    5  -160.0      200.0
    6  -120.0      240.0
    7   -80.0      280.0
    8   -40.0      320.0
    9    -0.0      360.0
```

The raw values come from a matrix-to-Euler conversion, which always answers in the range minus 180 to 180, so the spin appears to jump backwards at frame 5. The filtered curve climbs steadily to 360. The helpers it uses (building rotation matrices about each axis, multiplying them and reading XYZ angles back) are standard matrix code and are left out to save space.

Two cautions. First, the filter only knows about the previous frame, so a genuine fast spin of more than 180 degrees between two samples will be read as a slow turn the other way. Bake at a higher sample rate before filtering fast motion. Second, filtering changes the numbers on a curve you may have tuned by hand, so filter imported or baked data, not your own polished keys.

### Quaternion curves

Deform bones and most game engines store quaternions, and you will need to read them when debugging exports and capture. Three facts cover most problems:

1. **The sign flip.** A quaternion q and its negative describe the same orientation. If an export flips sign between two keys, the four curves jump across zero and the engine interpolates the long way round, a full spin in one frame. The fix is the quaternion version of the Euler filter: if the dot product with the previous key is negative, negate the key. glTF exporters do this; hand-written tools often forget.
2. **Half a turn per key.** Slerp takes the shortest path, so a quaternion curve cannot describe a turn of more than 180 degrees between two keys. A propeller keyed once per revolution does not spin at all. Key it every 90 degrees or use Euler for spinning parts.
3. **Normalisation.** Blender interpolates each quaternion channel separately, which gives slightly short quaternions between keys; it normalises them before use. Your own tools should too.

A sensible split, used by most production rigs: Euler on animator controls, where people edit curves; quaternions on deform bones and in exported data, where nobody edits by hand.

### Handles and tangent types

The first book introduced Bezier handles. At this level you need to know exactly what each automatic type does, because they behave differently when you move a neighbouring key.

| Blender handle | Maya tangent | Behaviour | Use for |
| --- | --- | --- | --- |
| Automatic | Spline | Smooth through the key, slope set from both neighbours; can overshoot past the key’s value | Rough splining; never for contacts or holds |
| Auto Clamped | Clamped / Auto | Like Automatic, but flat on a peak or valley, so no overshoot | The default for most character work |
| Vector | Linear | Points straight at the neighbouring key | Mechanical motion, hard stops, the impact frame of a bounce |
| Aligned | Smooth (unlocked weight) | Both handles stay on one line, lengths free | Hand-tuned smooth curves |
| Free | Broken / unified off | Each handle independent | Impacts, direction changes, deliberate sharp turns |

Maya also has **weighted tangents**, where handle length changes the curve’s shape. Blender handles are always weighted in that sense: a longer handle holds the slope for longer. If you move between the programs, remember that a Maya scene with unweighted tangents will not look the same when the keys are copied into Blender with default handles.

### Channels do not make arcs

The Graph Editor shows each channel as a smooth curve, and it is natural to assume that smooth curves give a smooth path in space. They do not. X and Z are interpolated separately, each easing in and out at its own keys, so the path between keys can bulge, flatten or kink even when every curve looks clean. This is why studios check arcs on the path in the viewport, with **motion paths** in Blender (Object or Pose ▸ Motion Paths) or editable motion trails in Maya, and why polishing arcs is a separate pass from polishing curves.

You can measure arcs and spacing instead of squinting. The next listing animates a hand control along an arc with one pose accidentally pulled off it at frame 13, then prints the spacing per frame and the angle the path turns between frames.

```python
# arc_check.py: an arc and spacing report, run with Blender's bpy module
import bpy, math

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
hand = bpy.data.objects.new("hand_ctrl", None)
scene.collection.objects.link(hand)
keys = {1: (0.0, 0.0, 1.6), 5: (0.25, 0.0, 1.45), 9: (0.45, 0.0, 1.2),
        13: (0.30, 0.0, 0.85),   # a pose pulled off the arc by mistake
        17: (0.65, 0.0, 0.7), 21: (0.75, 0.0, 0.55), 25: (0.8, 0.0, 0.5)}
for f, loc in keys.items():
    hand.location = loc
    hand.keyframe_insert("location", frame=f)

def report(obj, start, end, turn_limit=35.0):
    pts = []
    for f in range(start, end + 1):
        scene.frame_set(f)
        pts.append(obj.matrix_world.translation.copy())
    flags = []
    for i in range(1, len(pts)):
        step = pts[i] - pts[i - 1]
        turn = ""
        if i >= 2:
            prev = pts[i - 1] - pts[i - 2]
            if prev.length > 1e-6 and step.length > 1e-6:
                a = math.degrees(prev.angle(step))
                turn = f"{a:6.1f}"
                if a > turn_limit:
                    flags.append(start + i)
        print(f"{start + i:5d} {step.length*100:10.1f}  {turn}")
    return flags

print("Frames where the path turns sharply:", report(hand, 1, 25))
```

Output (run, abridged):

```text
frame  spacing(cm)  turn(deg)
    2        2.7
    3        6.9     0.4
    ...
    9        7.7    22.0
   10        9.2    26.3
   11       10.8    13.8
   12       10.4     1.2
   13        7.9    12.5
   14        6.7    54.3
   15       10.4    31.9
   16       11.9     6.9
   ...
   24        1.6    13.4
   25        0.6     8.5
Frames where the path turns sharply: [14]
```

The report flags frame 14, where the path turns 54 degrees in one frame: the mistake at frame 13. It also shows two subtler problems that a viewer feels without naming. The spacing dips at every key (7.7 cm around frame 9, 7.9 cm at 13, 4.1 cm near 21) because each channel eases into each key, a symptom of curves splined straight from blocking. And between frames 18 and 24 the path keeps turning 15 to 20 degrees a frame back and forth, a small wobble on what should be a single smooth curve. The fixes are the standard polish moves: remove keys that only exist because of the blocking, let the spacing run through the passing positions, and adjust the arc on the motion path rather than on one channel.

### A curve review routine

Use this order on every shot before showing it:

1. **Euler filter** any baked, constrained or captured rotation.
2. **Motion paths on** the hips, head, hands and feet. Look for kinks, bumps and paths that cross back on themselves.
3. **Spacing** on the same controls. Even spacing where the motion should ease, or eases at every key, are both red flags.
4. **Contacts.** Feet and hands that should be still really are still (Chapter 9 measures foot slide).
5. **Holds.** Every hold still has a little drift, so it never looks frozen.
6. **Full-speed review**, in a separate player, at least five times without stopping.

### Exercises

1. **Shoulder order.** A shoulder control swings forward and back 70 degrees (X), raises 50 degrees out to the side (Y) and twists about 20 degrees (Z). Using the method above, which rotation order would you choose, and why?
2. **Spin.** A wheel turns 200 degrees between two samples. What does the Euler filter do with it, and how do you avoid the problem?
3. **Fix the arc.** Change the frame 13 key in `arc_check.py` so the report flags nothing, and say what that change does to the spacing around it.

## Chapter 2. Creature and quadruped locomotion

A biped walk has one rhythm: left, right. A horse has four feet that can strike in at least five useful patterns, a spine that flexes, and a head that nods in time with the front legs. Get the pattern wrong and audiences who have never studied horses still know something is off. This chapter gives you the patterns as data, a way to scale timing to any size of animal, and the body mechanics that sit on top.

### Footfall patterns

Biomechanists describe a gait with two numbers per foot: the **phase**, when in the cycle the foot strikes the ground, as a fraction from 0 to 1; and the **duty factor**, the fraction of the cycle the foot stays on the ground. Milton Hildebrand’s studies of gaits in the 1960s and 1970s established this way of describing them, and it maps directly onto animation: the phase is where you put the contact key in the cycle, and the duty factor is how long the foot stays planted.

| Gait | Footfall order (LH = left hind, LF = left fore) | Duty factor | Beats | Flight |
| --- | --- | --- | --- | --- |
| Walk | LH, LF, RH, RF, a quarter cycle apart (lateral sequence) | Above 0.5 | 4 | Never |
| Trot | Diagonal pairs together: LH with RF, then RH with LF | About 0.5 or less | 2 | Brief, twice per cycle at speed |
| Pace | Same-side pairs together: LH with LF, then RH with RF | About 0.5 or less | 2 | Brief, twice per cycle |
| Canter | One hind, then the other hind with the opposite fore together, then the last fore | Below 0.5 | 3 | Once per cycle |
| Transverse gallop (horses) | LH, RH, LF, RF: the fronts land in the same left-right order as the hinds | Low | 4 | Once, after the fronts push off |
| Rotary gallop (dogs, cats, cheetahs) | LH, RH, RF, LF: the order goes round the body | Low | 4 | Twice: gathered and extended |

The listing turns each gait into a footfall diagram, the same chart that animators sketch on paper before blocking a cycle. Each row is a foot, each column a slice of the cycle, and `#` means the foot is on the ground.

```python
# gaits.py (part 1): footfall diagrams from phase and duty factor
GAITS = {
    "walk (lateral sequence)": ({"LH": 0.00, "LF": 0.25, "RH": 0.50, "RF": 0.75}, 0.65),
    "trot":                    ({"LH": 0.00, "RF": 0.00, "RH": 0.50, "LF": 0.50}, 0.45),
    "pace":                    ({"LH": 0.00, "LF": 0.00, "RH": 0.50, "RF": 0.50}, 0.45),
    "transverse gallop":       ({"LH": 0.00, "RH": 0.10, "LF": 0.45, "RF": 0.55}, 0.30),
    "rotary gallop":           ({"LH": 0.00, "RH": 0.10, "RF": 0.45, "LF": 0.55}, 0.25),
}

def diagram(phases, duty, cols=24):
    rows = []
    for foot in ("LF", "RF", "LH", "RH"):
        line = ""
        for c in range(cols):
            on = ((c / cols - phases[foot]) % 1.0) < duty
            line += "#" if on else "."
        rows.append(f"  {foot} {line}")
    flight = [c for c in range(cols)
              if not any(((c/cols - phases[f]) % 1.0) < duty for f in phases)]
    return "\n".join(rows), flight
```

Output (run, three of the five gaits):

```text
walk (lateral sequence), duty factor 0.65
  LF ......################..
  RF ##########........######
  LH ################........
  RH ####........############
  airborne columns: none

trot, duty factor 0.45
  LF ............###########.
  RF ###########.............
  LH ###########.............
  RH ............###########.
  airborne columns: [11, 23]

rotary gallop, duty factor 0.25
  LF ..............######....
  RF ...........######.......
  LH ######..................
  RH ...######...............
  airborne columns: [9, 10, 20, 21, 22, 23]
```

Read the walk diagram column by column and you see the rule animators memorise: in a walk the animal is always supported by two or three feet, and a hind foot lands just before the fore foot on the same side, which is why a horse’s hind hoof often lands in or near the print of the front hoof. The trot shows the two moments of flight at columns 11 and 23. The rotary gallop shows two flights: one with the legs gathered under the body (columns 9 and 10), one stretched out (columns 20 to 23).

Use the diagram as your blocking plan. With a 24-frame cycle, each column is a frame. Key every foot’s contact on its first `#`, its passing position halfway through its `.` run, and its lift on its last `#`.

### Timing any animal: the Froude number

How long should a cat’s walk cycle be compared with a horse’s? Big animals move their legs more slowly, but by how much? R. McNeill Alexander showed in the 1970s that animals of very different sizes move in similar ways when they travel at the same **Froude number**, Fr = v² / (g · h), where v is speed, g is gravity and h is hip height. Most animals, people included, change from walking to running or trotting near Fr = 0.5, and Alexander’s fit for stride length is roughly stride / h = 2.3 · Fr^0.3.

That is enough to set the cycle length for any creature from one measurement, its hip height.

```python
# gaits.py (part 2): cycle length from hip height
g = 9.81
for animal, h in [("mouse", 0.03), ("cat", 0.25), ("dog", 0.55), ("horse", 1.4), ("elephant", 1.6)]:
    for gait, fr in [("walk", 0.25), ("trot", 1.0)]:
        v = math.sqrt(fr * g * h)
        stride = 2.3 * fr**0.3 * h
        cycle = stride / v
        print(animal, gait, round(v, 2), round(stride, 2), round(cycle, 2), round(cycle * 24, 1))
```

Output (run):

```text
animal     hip h(m)  gait   Fr    speed(m/s)  stride(m)  cycle(s)  frames@24
mouse         0.03  walk  0.25       0.27       0.05      0.17       4.0
cat           0.25  walk  0.25       0.78       0.38      0.48      11.6
dog           0.55  walk  0.25       1.16       0.83      0.72      17.2
dog           0.55  trot  1.00       2.32       1.26      0.54      13.1
horse         1.40  walk  0.25       1.85       2.12      1.15      27.5
horse         1.40  trot  1.00       3.71       3.22      0.87      20.9
elephant      1.60  walk  0.25       1.98       2.43      1.23      29.4
```

The horse’s walk comes out at about 1.15 seconds per cycle, which matches what you will count on reference footage, and the dog’s at 17 frames. Treat the numbers as a starting point, not a law. Elephants never trot or leave the ground; at speed they keep a walking footfall and simply move faster, so the elephant’s trot row from the full run is left out above. Small animals often move in short bursts with pauses rather than steady cycles. And a stylised creature should move at the size the audience believes, not its real size: a giant shot to feel huge gets the timing of something huge.

### Legs with three segments

Most four-legged animals stand on their toes. A dog or cat is **digitigrade** (on its toes, heel high in the air), a horse or deer is **unguligrade** (on the tip of one or two toes, the hoof), and bears and people are **plantigrade** (flat-footed). The “backwards knee” on a dog’s hind leg is its ankle. That matters for rigging, because a digitigrade leg has three long segments above the toes, and a standard two-bone IK chain cannot decide how to bend three.

Common solutions:

- **Spring IK** (Maya’s ikSpringSolver) keeps the three segments in proportion as the leg compresses.
- **Two-bone IK plus a driven ankle**: IK drives the thigh and shin, and the metatarsal (the long foot bone) follows a control or a driver from the shin angle. Rigify’s paw limb types build this kind of chain in Blender.
- **A reverse foot** with pivots at the toe tips, the ball and the heel, as in the first book, but with an extra roll stage for the pad and the toe tips.

Give animators a **leg compression** attribute on the foot control that folds all three segments together, because that is the motion they key constantly.

### The body on top of the legs

The legs make the pattern; the body sells the weight.

1. **Shoulders and hips go up and down out of step.** In a walk each girdle rises as its leg passes under it and drops at contact, so shoulders and pelvis alternate and the spine twists a little between them.
2. **The head nods with the front legs.** A walking horse dips its head as a front hoof lands and lifts it as the hoof leaves. The nod is a counterweight, and a lame horse nods harder on the sound leg, which is how vets spot lameness. An animated horse without the nod looks like a toy.
3. **The spine flexes at speed.** In a rotary gallop the back curls up during the gathered flight and stretches out during the extended flight. A cheetah gets much of its stride from this. In a trot the back stays fairly stiff.
4. **The tail and ears overlap.** They follow the hips and head with delay, which Chapter 7 automates with springs.
5. **Weight shifts to three legs.** When one foot lifts, the body moves slightly toward the triangle of support under the other three. A walking dog’s chest sways toward the planted front foot.

### More legs, fewer legs, no legs

**Six legs.** Insects usually walk with an **alternating tripod**: front and back legs on one side move together with the middle leg on the other side (L1, R2, L3, then R1, L2, R3). The body stays balanced on a triangle at every moment. **Eight legs.** Spiders typically use alternating groups of four in a similar way, with each leg slightly out of step with its neighbour, which gives a rippling, wave-like look. In both cases, animate by phase: set each leg’s cycle with an offset, then break the pattern for turns, stops and hesitations, which is where a creature’s personality shows.

**Wings.** The downstroke is the power stroke: the wing pushes air down and back, the body lifts slightly, and the feathers stay closed. On the upstroke the wing folds or twists to slip through the air, and the primary feathers spread and trail. Large birds flap slowly and glide often; small birds flap fast with short gaps. Body bob is opposite to the wing: down as the wings rise, up on the downstroke.

**No legs.** A snake in lateral undulation sends a wave backwards along its body while the head moves forward along the path. Each point on the body follows the head’s path with a delay, which is why a curve-following rig works well: the spine bones slide along a curve that the head draws. Chapter 4 builds a spline spine you can use for this.

### Reference and study

Eadweard Muybridge’s photographic sequences, *Animals in Motion* (1899), are still the classic gait reference and are in the public domain. The animal sections of Richard Williams’s *The Animator’s Survival Kit* cover the drawn version. For live reference, slow-motion footage of the actual breed matters: a greyhound, a bulldog and a horse gallop very differently.

### Exercises

1. **Canter diagram.** Add a canter to `GAITS` with phases RH 0.0, LH 0.3, RF 0.3, LF 0.6 and a duty factor of 0.35, and print its diagram. How many beats do you see, and where is the flight?
2. **Pony and giant.** A pony has a hip height of 0.9 m and a giant robot dog of 4 m. Using Fr = 0.25, how many frames at 24 fps should each walk cycle take?
3. **Tripod.** Write the phases for an insect’s alternating tripod walk (six feet, duty factor 0.55) and print its diagram.

## Chapter 3. Advanced acting and two-character scenes

The first book taught the thought before the action, gestures and lip sync. At the next level the question changes from “what is the character doing?” to “what does the character want, what stops them, and what are they hiding?” Audiences read the answers in tiny choices: when the eyes move, how long a pause lasts, who looks away first. This chapter gives you working vocabulary from the theatre, a method for scenes with two characters, and the mechanics of eyes and thinking.

### Objective, obstacle, action

Every approach to acting that animators borrow, from Stanislavski through Ed Hooks’s *Acting for Animators*, comes down to three questions per shot:

1. **Objective.** What does the character want from the other person, right now? Phrase it as a verb aimed at someone: *to make her laugh*, *to get him to leave*, *to be forgiven*. “To be sad” is not an objective; it is a result.
2. **Obstacle.** What is in the way? The other character, a rule, their own fear or pride.
3. **Action.** What tactic do they try to get past it? Charm, threaten, plead, ignore. When a tactic fails, they change tactic, and **that change is a beat**. Beats are where the performance turns, and they are where you put your strongest poses and your clearest thought changes.

Write the beats on your exposure sheet or in the timeline as markers before you block. A ten-second dialogue shot usually has two to four beats. If you cannot find any, the shot has no change in it and will feel flat however well it moves.

### Subtext: what they are not saying

In good writing the words and the want differ. “I’m fine” can mean *leave me alone*, *ask me again*, or *I’m not ready to tell you*. Animation shows subtext the same way stage actors do: through the body contradicting the words. The hand that keeps gripping the cup, the smile that drops a frame too early when the other character looks away, the eyes that go to the door during “of course I’ll stay”. Decide the subtext before you animate, write it under the dialogue line, and choose one or two places where it leaks. More than that and it stops being hidden.

### Status

Keith Johnstone’s *Impro* (1979) describes most human exchanges as small trades in **status**: who is higher, who is lower, and who is trying to change it. Status is played physically, which makes it ideal for animation:

| High status | Low status |
| --- | --- |
| Holds still; moves when ready | Fidgets, adjusts, touches face or hair |
| Holds eye contact, breaks it calmly | Breaks eye contact quickly, looks back to check |
| Takes up space; head steady | Makes self smaller; head tilts and bobs |
| Pauses before answering | Answers fast, talks over silence |

The interesting shots are the ones where status shifts: the boss who loses control of the meeting, the shy character who finally holds a gaze. Plan where in the shot the shift happens and make it a beat.

### Laban efforts: a vocabulary for movement quality

Rudolf Laban’s movement analysis, used in dance and actor training, describes the quality of a movement with four factors: **weight** (strong or light), **time** (sudden or sustained), **space** (direct or indirect) and **flow** (bound or free). Three of them combine into eight basic efforts that make useful shorthand in notes:

| Effort | Weight | Time | Space | Example |
| --- | --- | --- | --- | --- |
| Punch | Strong | Sudden | Direct | Slamming a fist on a table |
| Press | Strong | Sustained | Direct | Pushing a heavy door |
| Slash | Strong | Sudden | Indirect | Sweeping papers off a desk |
| Wring | Strong | Sustained | Indirect | Twisting a towel; anxious hands |
| Dab | Light | Sudden | Direct | Tapping a key; a quick point |
| Glide | Light | Sustained | Direct | Smoothing a tablecloth |
| Flick | Light | Sudden | Indirect | Brushing off crumbs; a dismissive wave |
| Float | Light | Sustained | Indirect | Drifting, daydreaming |

In timing terms, sudden means few frames with strong ease into a sharp stop; sustained means even spacing over many frames. Direct means a straight path to a target; indirect means arcs and changes of direction. Giving a character a home effort (a nervous character who *dabs*, a weary one who *presses*) and breaking it at a beat is a quick way to give a performance shape.

### Phrasing gestures over speech

The most common acting note at review is “too busy”: a gesture for every word. Real speakers phrase gestures over whole ideas. A gesture has a **preparation** (the hand gets into position), a **stroke** (the meaningful part) and a **retraction** or hold, and the stroke lands on or just before the stressed word, the **operative word** of the line. Between ideas, hands settle.

Work through the line like this: underline the one or two operative words, plan one gesture phrase per idea with its stroke on the operative word, and let the rest of the line ride on holds and small head moves. Then delete one gesture. It almost always gets better.

### Two-character scenes

A scene with two characters is two performances that must listen to each other. Practical rules from feature animation:

1. **Decide who drives each beat.** At any moment one character pushes the scene and the other reacts. Give the driving character the larger moves and let the reacting character’s stillness frame them.
2. **Listening is acting.** The listener’s thoughts should be visible: a reaction that starts *before* the speaker finishes (we anticipate where a sentence is going), small nods placed on the speaker’s stresses, eyes that move between the speaker’s eyes and mouth.
3. **Reactions lead or lag on purpose.** A reaction three or four frames before the line ends reads as quick and engaged; one that lands a second after reads as shock, hurt or slow thinking.
4. **Eye lines must hit.** Check from the camera that each character is looking at the other’s eyes, not their chin or through their head. Use an eye-aim target constrained to the other character’s head so it survives changes to staging.
5. **Contact needs both sides.** A hand on a shoulder needs the shoulder to give a little and the receiver to respond. Chapter 8 covers the rigging and constraints for contact.
6. **Stage for the camera, not the room.** Cheat positions so both faces read. Animators routinely turn a character 20 degrees further toward the lens than they would really stand.

If the shot is a shot-reverse-shot sequence, animate the listener in both shots, even when they are only a shoulder at the edge of the frame. Editors cut on reactions, and an off-screen shoulder that stays frozen breaks the scene.

### Eyes and thinking

The eyes are where audiences look first, and they reveal thinking more than any other part of the body. A few measured facts help:

- **Saccades** (the quick jumps between fixation points) are fast: the larger ones take tens of milliseconds, so in animation an eye dart takes one or two frames, never an ease over six.
- **Eyes lead the head, the head leads the body.** When a character turns to look, the eyes dart first, the head follows a few frames later, and the chest follows the head. Reversing the order makes the character look pulled by a string.
- **Blinks** at rest come every few seconds, and more often under stress or during conversation. A blink often accompanies a large head turn and a change of thought. An animated blink is fast to close (about 2 frames), may hold closed for a frame, and is slower to open (3 to 5 frames). The lids also follow the eyes up and down.
- **Thinking darts.** When someone forms a thought, their eyes make small darts, often looking away from the listener, then come back when the thought is ready.

The listing below turns a list of beats into a plan for eye and lid keys. It is not meant to animate for you; it is a checklist generator that stops you from leaving a character staring for ten seconds or turning the head before the eyes.

```python
# eyes.py: plan blinks and eye darts from a list of thought changes
import random

FPS = 24
def plan_eyes(beats, length, seed=7):
    rng = random.Random(seed)
    events = []
    for frame, kind in beats:
        if kind == "look":
            events.append((frame, "eyes: dart to new target (2 frames)"))
            events.append((frame + rng.randint(2, 4), "head: start turn"))
            events.append((frame + 1, "lids: blink (close 2, hold 1, open 4)"))
        elif kind == "thought":
            events.append((frame, "lids: blink (close 2, hold 1, open 4)"))
            t = frame + 8
            for _ in range(rng.randint(2, 3)):
                events.append((t, "eyes: small dart (1-2 frames)"))
                t += rng.randint(6, 14)
        elif kind == "listen":
            t = frame
            while t < frame + 2*FPS:
                events.append((t, "eyes: micro dart between speaker's eyes"))
                t += rng.randint(10, 20)
    # Fill long gaps: at rest people blink roughly every 2 to 6 seconds.
    lid_frames = sorted(f for f, e in events if e.startswith("lids"))
    last = 0
    for f in lid_frames + [length]:
        while f - last > 5*FPS:
            last += rng.randint(3*FPS, 5*FPS)
            events.append((last, "lids: idle blink (close 2, open 3)"))
        last = f
    return sorted(events)

beats = [(12, "look"), (40, "listen"), (110, "thought"), (150, "look")]
for f, e in plan_eyes(beats, 300):
    print(f"{f:4d}  {e}")
```

Output (run):

```text
  12  eyes: dart to new target (2 frames)
  13  lids: blink (close 2, hold 1, open 4)
  15  head: start turn
  40  eyes: micro dart between speaker's eyes
  52  eyes: micro dart between speaker's eyes
  68  eyes: micro dart between speaker's eyes
 110  lids: blink (close 2, hold 1, open 4)
 118  eyes: small dart (1-2 frames)
 125  eyes: small dart (1-2 frames)
 150  eyes: dart to new target (2 frames)
 151  lids: blink (close 2, hold 1, open 4)
 152  head: start turn
 246  lids: idle blink (close 2, open 3)
```

Notice the gap between frames 152 and 246: almost four seconds with no event, filled by one idle blink. Whether that is right depends on the scene. A character listening calmly can hold that long; one who is anxious should blink and dart more. Change the rules in the planner to match the character, and treat its output as markers, not keys.

### Working from a voice recording

1. **Listen until you can mouth it.** Dozens of times, with eyes closed. Note breaths, hesitations and where the voice actor smiled or tightened.
2. **Mark the waveform.** Place markers on the beats, the operative words and the breaths.
3. **Film reference of yourself.** Do ten takes, then do ten more that are deliberately different. The first idea is usually the obvious one. Pick moments from several takes.
4. **Thumbnail the key poses** for each beat before touching the rig.
5. **Block acting first, lip sync last.** The body and eyes carry the performance; mouth shapes go on top once the acting is approved.

### Exercises

1. **Beats.** Take the line “I said I’d be there, didn’t I?” Write two different objectives for it, the beat changes for each, and the operative word for each.
2. **Status swap.** Plan a ten-second, two-character shot in which status flips. List the frame of the flip and three physical changes that show it, one from each character and one in the staging.
3. **Anxious planner.** Change `plan_eyes` so that a character marked as anxious blinks every 1.5 to 3 seconds and adds a thinking dart before each look. Print the new plan for the same beats.

## Chapter 4. Advanced rigging: spaces, spines and twist

A beginner’s rig makes a character pose. A production rig makes a character easy to animate for months: controls that stay where you put them, a spine that bends like a spine, forearms that twist without collapsing, and playback fast enough to judge timing. *Advanced Blender for Game Developers* (chapter 11) builds a full control rig, including IK/FK snapping and stretchy limbs. This chapter covers the next layer: space switching, twist distribution, spline spines, volume-preserving squash and rig speed, with the mathematics behind each.

### Rig layers

Professional rigs separate three layers of bones, and every technique in this chapter lives in one of them:

| Layer | What it holds | Who touches it |
| --- | --- | --- |
| Controls | Shapes the animator grabs and keys | Animators |
| Mechanism | IK chains, twist calculators, spline curves, helper bones, constraints | Riggers only; hidden |
| Deform | The bones the mesh is skinned to; the only layer exported to engines | Nobody directly; follows the mechanism |

Keeping them apart means a rigger can rebuild the mechanism without breaking animation keyed on the controls, and the export skeleton stays clean.

### Space switching

A control’s **space** is what it moves with. A hand in chest space travels with the torso; in world space it stays put while the body moves; in head space it can hold a phone to the ear. Characters need different spaces in different parts of a shot: a hand on a railing should be in world space while the character walks along it, then in chest space when they let go and swing their arms.

Rigs implement this with several parent constraints (Child Of in Blender, parent constraints in Maya) and an enum or a set of influence attributes that choose between them. The difficulty is the moment of the switch. A control’s keyed values are local to its current space, so the same numbers mean a different place in a different space, and the control pops.

The fix is **compensation**: on the switch frame, key new local values that put the control exactly where it was. The mathematics is one line. If W is the world matrix you want to keep and P is the new space’s world matrix, the new local matrix is L = P⁻¹ · W. For world space, P is the identity and L = W.

```python
# space_switch.py: a hand that follows the chest, then switches to world space
import bpy
from mathutils import Matrix
from bpy_extras import anim_utils

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

def empty(name):
    o = bpy.data.objects.new(name, None); scene.collection.objects.link(o); return o

chest = empty("chest"); hand = empty("hand_ctrl")
chest.location = (0, 0, 1.3); chest.keyframe_insert("location", frame=1)
chest.location = (1.0, 0, 1.1); chest.keyframe_insert("location", frame=40)
chest.rotation_euler = (0, 0, 0); chest.keyframe_insert("rotation_euler", frame=1)
chest.rotation_euler = (0, 0, 0.8); chest.keyframe_insert("rotation_euler", frame=40)

con = hand.constraints.new("CHILD_OF")
con.target = chest
con.inverse_matrix = Matrix.Identity(4)     # local values are in chest space
hand.location = (0.4, -0.2, 0.0)
hand.keyframe_insert("location", frame=1)

SWITCH = 20
con.influence = 1.0; con.keyframe_insert("influence", frame=SWITCH - 1)
con.influence = 0.0; con.keyframe_insert("influence", frame=SWITCH)
# (influence keys set to CONSTANT interpolation)

def world_pos(f):
    scene.frame_set(f); return hand.matrix_world.translation.copy()

print(f"naive switch: hand jumps {(world_pos(SWITCH) - world_pos(SWITCH - 1)).length*100:.1f} cm")

# Compensated: key local values on the switch frame that keep the world position.
scene.frame_set(SWITCH - 1)
target_world = hand.matrix_world.copy()
hand.location = target_world.translation    # world space: L = W
hand.keyframe_insert("location", frame=SWITCH)
# (location keys set to CONSTANT so the values change on the switch frame)
print(f"compensated switch: hand moves {(world_pos(SWITCH) - world_pos(SWITCH - 1)).length*100:.2f} cm")
for f in (SWITCH - 1, SWITCH, 40):
    print(f"frame {f}: hand at {tuple(round(v, 3) for v in world_pos(f))}")
```

Output (run):

```text
naive switch: hand jumps 131.4 cm
compensated switch: hand moves 0.00 cm
frame 19: hand at (0.887, -0.049, 1.212)
frame 20: hand at (0.887, -0.049, 1.212)
frame 40: hand at (0.887, -0.049, 1.212)
```

Without compensation the hand jumps 1.3 m, because the local value (0.4, −0.2, 0) suddenly means a spot near the world origin. With it, the hand stays exactly where it was and then holds in world space while the chest keeps moving. A production version also compensates rotation (decompose L into location, rotation and scale and key all three), works on pose bones (where `bone.matrix` is in armature space and the rest pose enters the sum), and is wrapped in an operator with a menu of spaces. Chapter 11 builds that tool.

Two practical rules: switch on a held or slow frame, never mid-swing, because even a perfect switch changes how the curves interpolate on each side; and give animators a visible indicator of the current space on the control, because the most common space bug is an animator who does not know which space they are in.

### Twist distribution

When the hand turns palm-up, the radius rolls over the ulna along the whole forearm. If the forearm is one deform bone, all the twist happens at the wrist and the skin collapses into the familiar **candy-wrapper** pinch. Rigs fix this with **twist bones**: two to four deform bones along the forearm, each taking a share of the wrist’s twist.

To share the twist you first have to separate it from the rest of the wrist rotation. That is the **swing-twist decomposition**: any rotation q can be written as q = swing · twist, where twist is the rotation about the bone’s own axis and swing is what remains. The twist quaternion is found by projecting q’s vector part onto the bone axis and normalising.

```python
# swing_twist.py
import numpy as np

def swing_twist(q, axis):
    """Return (swing, twist) with q = swing * twist and twist about `axis`."""
    axis = np.asarray(axis, float) / np.linalg.norm(axis)
    proj = np.dot(q[1:], axis) * axis           # vector part projected on the axis
    twist = np.array([q[0], *proj])
    n = np.linalg.norm(twist)
    twist = np.array([1.0, 0, 0, 0]) if n < 1e-9 else twist / n
    swing = qmul(q, qconj(twist))
    return swing, twist

# The wrist bends 40 degrees (about X) and turns 90 degrees about the bone axis (Y).
bone_axis = [0, 1, 0]
q = qmul(quat_from_axis_angle([1, 0, 0], 40), quat_from_axis_angle(bone_axis, 90))
swing, twist = swing_twist(q, bone_axis)
t = signed_twist_deg(twist, bone_axis)
for i, share in enumerate((0.25, 0.5, 0.75), 1):
    print(f"twist bone {i}: {share*t:5.1f} deg")
```

Output (run):

```text
total rotation     96.7 deg
swing              40.0 deg
twist              90.0 deg
swing * twist == q: True
twist bone 1:  22.5 deg
twist bone 2:  45.0 deg
twist bone 3:  67.5 deg
```

The 96.7 degree wrist rotation splits cleanly into a 40 degree bend and a 90 degree twist, and three twist bones take 22.5, 45 and 67.5 degrees of it. (The helper functions `qmul`, `qconj` and `quat_from_axis_angle` are standard and are in Appendix B.) This is exactly what Blender’s **Damped Track** plus **Copy Rotation** twist setups and Maya’s twist extraction nodes compute; knowing the decomposition lets you build it in an engine too, where runtime twist correction is common for characters whose forearms are driven by IK.

One warning: swing-twist is undefined when the swing is 180 degrees, and twist values flip as they pass 180. Forearms rarely twist that far, but shoulders can, which is why upper-arm twist setups often extract twist relative to a reference that moves with the clavicle instead of the rest pose.

### Spline spines

A chain of FK spine bones bends as a series of joints. A real spine, a tail, a tentacle or a snake bends as a smooth curve. Three tools give that curve:

1. **Spline IK** (Blender’s Spline IK constraint, Maya’s IK spline handle) fits a bone chain to a curve whose control points are driven by a few controls, usually hips, mid-spine and chest. The chain can stretch to the curve’s length or keep its length. Twist comes from the controls at each end and is blended along the chain.
2. **Bendy bones** (B-Bones in Blender) split one bone into segments that follow a Bezier curve defined by the bone’s ends and handles. They are ideal for cartoony limbs and for the in-between bones of a ribbon setup, and they export to engines only after baking to real bones.
3. **Ribbons** (common in Maya rigs): a NURBS surface driven by a few controls, with follicles riding on it to drive deform bones. The surface gives each bone a stable twist frame, which is why ribbons are popular for long, twisting limbs.

Animator-facing rules matter more than the technique: give the spine an **FK option** for broad posing and an **IK or spline option** for hips-driven motion, keep the chest control’s position independent of hip rotation if animators ask for it (many do), and make the mid-spine control optional so it does not add work in simple shots.

### Squash and stretch with volume

A cartoon rig needs limbs and heads that squash and stretch. Real flesh keeps its volume, so when a part stretches by a factor s along its length, it should thin by 1/√s in the other two directions: s · (1/√s)² = 1. Blender’s **Stretch To** constraint has volume preservation built in (its Volume Variation setting sets how strongly the bone thins), and B-Bones have ease and scale-in/out settings for the same job. A useful extra is a **volume multiplier** on the control, so animators can push past physical volume for a punchy stretch and get it back on the next frame.

As *Advanced Blender for Game Developers* explains in its section on stretchy limbs, engines often dislike scale on bones: some ignore it, some compress it poorly, and non-uniform scale can skew children. Keep stretch on the controls and mechanism layers for film work, and for games, bake it or limit it to bones the engine is known to handle.

### Rig speed

An animator who cannot see real-time playback cannot judge timing. Treat speed as a feature:

- **Measure.** Play a 100-frame range with the viewport set to show frame rate. Blender’s playback shows the achieved FPS; test with only the rig visible, then with the mesh.
- **Drivers.** Simple expressions (arithmetic and common functions) are evaluated without full Python in Blender and are fast; expressions that need Python, or many scripted drivers, slow playback. Prefer driving with constraints or Single Property and Transform Channel drivers.
- **Proxy meshes.** Give animators a low-resolution or cut-up mesh parented to bones (no skinning) for blocking, and the full skinned mesh for review.
- **Modifier order.** Heavy modifiers after the Armature modifier (subdivision, corrective smooth, cloth) should be disabled in the viewport during animation.
- **Evaluation.** Use Blender’s simplify settings and disable unneeded collections; Maya rigs use parallel evaluation and its profiler. In both, constraints that create cycles force slow re-evaluation and should be removed.

### Exercises

1. **Head space.** Extend `space_switch.py` with a third space, the head, and switch the hand from chest to head at frame 30 with compensation. Print the jump with and without compensation.
2. **Two twist bones.** A forearm has only two twist bones. Which shares of the twist would you give them, and why might a rigger choose 1/3 and 2/3 rather than 0.5 and 1.0?
3. **Volume.** A head control stretches to 1.6 times its height. By how much should its width and depth scale to keep volume? What if the animator sets the volume multiplier so only half the thinning applies?

## Chapter 5. Deformation: skinning mathematics, correctives and volume

Animators judge a rig by how the mesh looks in extreme poses, and most deformation problems come from the skinning method itself, not from bad weights. This chapter explains the two skinning methods every package and engine offers, measures where each fails, and covers the tools studios layer on top: pose-space correctives, smoothing deformers, muscles and machine-learned deformers.

### Linear blend skinning

Linear blend skinning (LBS), also called smooth skinning, is the default in Blender, Maya and every game engine. Each vertex v has weights wᵢ for a few bones, each bone has a transform Mᵢ from rest pose to current pose, and the deformed vertex is the weighted average of where each bone would put it:

v′ = Σ wᵢ · Mᵢ · v

It is fast, simple and runs on any GPU. Its flaw is that averaging positions is not the same as averaging rotations. When two bones rotate apart, the average of the two positions lies inside the arc, closer to the joint centre. Twist the bones 180 degrees apart and a vertex weighted 50/50 lands on the axis: the candy-wrapper collapse. Bend them and the elbow thins.

### Dual quaternion skinning

Dual quaternion skinning (DQS), published by Ladislav Kavan and colleagues in 2007 and 2008, blends the bone transforms instead of the positions. Each rigid transform (rotation plus translation) is written as a **dual quaternion**; the weighted sum is normalised, which gives a valid rigid transform that rotates rather than shrinks; then that one transform is applied to the vertex. In Blender it is the Armature modifier’s **Preserve Volume** option; in Maya it is the skin cluster’s Dual Quaternion method. Game engines mostly skin with LBS, and DQS there often needs a custom shader, a plugin or engine changes.

The listing compares both on a tube of radius 5 cm with a vertex weighted 50/50 at the joint.

```python
# skinning.py
def lbs(v, bones, weights):
    # blend the transformed positions: sum_i w_i (R_i v + t_i)
    return sum(w * (qrot(q, v) + t) for (q, t), w in zip(bones, weights))

def dqs(v, bones, weights):
    # blend dual quaternions, normalise, then apply
    real = np.zeros(4); dual = np.zeros(4)
    q0 = bones[0][0]
    for (q, t), w in zip(bones, weights):
        if np.dot(q, q0) < 0: q = -q                 # keep all in one hemisphere
        d = 0.5 * qmul(np.array([0, *t]), q)
        real += w * q; dual += w * d
    n = np.linalg.norm(real); real /= n; dual /= n
    t = 2 * qmul(dual, qconj(real))[1:]
    return qrot(real, v) + t

r = 0.05
for twist in (0, 45, 90, 135, 170):
    bones = [bone_transform(quat([0, 1, 0], 0), [0, 1, 0]),
             bone_transform(quat([0, 1, 0], twist), [0, 1, 0])]
    v = np.array([r, 1.0, 0.0])
    a = lbs(v, bones, [0.5, 0.5]); b = dqs(v, bones, [0.5, 0.5])
    print(twist, np.hypot(a[0], a[2]), np.hypot(b[0], b[2]))
```

Output (run):

```text
twist   LBS radius  DQS radius   (rest radius 5.0 cm, vertex at the joint)
    0       5.00 cm      5.00 cm
   45       4.62 cm      5.00 cm
   90       3.54 cm      5.00 cm
  135       1.91 cm      5.00 cm
  170       0.44 cm      5.00 cm

90 degree bend, distance of the joint's surface from the joint centre:
  outside  LBS  3.54 cm   DQS  5.00 cm
  inside   LBS  3.54 cm   DQS  5.00 cm
```

With LBS the radius at the joint shrinks by cos(θ/2): to 71 percent at 90 degrees of twist and almost nothing at 170. DQS keeps the full 5 cm. The bend shows the same pattern: LBS pulls the joint’s surface in to 3.54 cm from the centre, DQS keeps it at 5 cm.

DQS is not free of faults. Because it preserves the distance from the joint, the inside of a sharp bend bulges outward where flesh should compress, and it handles scale poorly, so stretchy rigs need care. Many studios therefore **blend** the two per vertex: DQS on twisting areas such as forearms and the upper arm, LBS where bulging would show, using a weight map to mix (Maya supports this directly; in Blender you can split the mesh deformation with two Armature modifiers and a vertex group). Engines vary in support, so check before relying on DQS for a game.

### Pose-space correctives

Whatever the skinning method, extreme poses need sculpted fixes. The first book introduced corrective shape keys driven by one bone angle, and *Advanced Blender for Game Developers* (chapter 12) builds them for a game character. The production version is **pose-space deformation** (PSD), from J. P. Lewis, Matt Cordner and Nickson Fong’s 2000 paper of that name: the rigger sculpts fixes at several sample poses, and the rig interpolates between them for any pose in between, across several joints at once.

The interpolation is usually done with **radial basis functions** (RBF): each sample pose contributes according to its distance from the current pose, and the contributions are solved so that each sample gets exactly the weights the rigger chose. The listing drives two correctives, an elbow fix and a forearm twist fix, from a two-dimensional pose: elbow bend and forearm twist.

```python
# rbf_corrective.py
import numpy as np

# Pose = (elbow bend, forearm twist), degrees. Weights chosen at each sculpted pose.
samples = [((0,   0),    (0.0, 0.0)),
           ((90,  0),    (0.5, 0.0)),
           ((140, 0),    (1.0, 0.0)),
           ((0,   90),   (0.0, 1.0)),
           ((140, 90),   (1.0, 0.6))]   # both at once needs less twist fix

P = np.array([p for p, _ in samples], float)
Y = np.array([w for _, w in samples], float)
scale = np.array([140.0, 90.0])          # normalise each axis to about 0..1
Pn = P / scale

def kernel(d, eps=1.5):
    return np.exp(-(eps * d) ** 2)        # Gaussian radial basis

D = np.linalg.norm(Pn[:, None, :] - Pn[None, :, :], axis=2)
W = np.linalg.solve(kernel(D), Y)

def weights(pose):
    d = np.linalg.norm(Pn - np.asarray(pose, float) / scale, axis=1)
    return np.clip(kernel(d) @ W, 0.0, 1.0)
```

Output (run):

```text
elbow  twist   elbow_fix  twist_fix
    0      0       0.00       0.00
   45      0       0.09       0.00
   90      0       0.50       0.00
  120      0       0.84       0.00
  140      0       1.00       0.00
    0     45       0.00       0.52
  140     45       1.00       0.31
   70     45       0.40       0.43
  140     90       1.00       0.60
```

Every sculpted pose gets exactly its weights back, and poses in between get smooth blends. Two things to notice. At 45 degrees of bend the elbow fix is only 0.09, not the 0.25 a straight line would give, because a Gaussian RBF eases in from the rest pose. If the elbow needs fixing earlier, add a sample at 45 degrees rather than fighting the kernel. And the combined pose (140, 90) uses only 0.6 of the twist fix, which is the point of solving in more than one dimension: the fix for two joints at once is not the sum of the two fixes.

Practical rules for correctives:

1. **Normalise the pose axes**, as `scale` does above. Without it, an axis measured in degrees swamps one measured in fractions.
2. **Sculpt in pose space.** Blender’s Corrective Smooth and the “sculpt on the posed mesh, then convert back to rest” workflow (Blender stores shape keys before the Armature modifier, so the tool must invert the skinning) matter here; Maya’s pose editor and Blender add-ons for correctives handle the inversion for you.
3. **Keep the count low.** Each corrective costs memory and blend-shape evaluation in a game. Fix the worst poses first: shoulders raised, elbows and knees fully bent, wrists bent back, the hip in a deep squat.

### Smoothing and collision deformers

- **Delta Mush** (Maya; Blender’s **Corrective Smooth** modifier is the same idea) smooths the deformed mesh, then adds back the rest pose’s fine detail. It hides weight-painting noise and LBS pinching with very little work, and is now standard on film characters. For games it must be baked into weights or correctives, because engines do not run it.
- **Collision and contact**: fingers pressing a cheek, a belly against a table. Blender’s Shrinkwrap and Maya’s tension and collision deformers handle simple cases; film work often adds simulation.

### Muscles, fat and skin

Feature films and high-end games layer simulated anatomy under the skin: muscles that bulge and slide, fat that jiggles, and skin that slides over them. Ziva VFX (acquired by Unity in 2022) popularised finite-element muscle and fat simulation; many studios have in-house systems. For most productions the cheaper path is a **jiggle** layer (Chapter 7’s springs applied to helper bones in the belly, chest and thighs) plus correctives for the extremes.

### Machine-learned deformers

A newer approach trains a neural network to reproduce a slow, high-quality deformation (simulated muscles or a dense corrective set) from the skeleton’s pose, so the result can run in real time. Maya’s ML Deformer and Unreal Engine’s ML Deformer framework both follow this pattern: you generate many training poses offline, run the expensive deformer on each, and the network learns the difference from plain skinning. Chapter 12 covers how these are trained and where they fit.

### Testing deformation

Build a **range-of-motion** (ROM) animation for every character: each joint through its full range, then common combinations (arm raised and twisted, squat with a torso twist, a fist with the wrist bent back). Play it after every change to weights, correctives or the skinning method. A scripted check helps too: measure the volume of the mesh, or of a body part, at each ROM frame and flag frames where it drops by more than a few percent.

### Exercises

1. **Half and half.** Using the LBS formula, at what twist angle does a 50/50 vertex lose a quarter of its radius? Check your answer with `skinning.py`.
2. **Earlier fix.** Add a sample at (45, 0) with elbow fix 0.25 to `rbf_corrective.py`. What does the elbow fix become at 30 and 60 degrees?
3. **Blend map.** For a game character with LBS-only skinning in the engine, list the areas where you would add twist bones and where you would add correctives, and explain the choice for each.

## Chapter 6. Facial systems: FACS rigs, capture and lip sync

The first book introduced facial rigs, FACS and lip sync, and *Advanced Blender for Game Developers* (chapter 12) builds the 52 face-capture shapes for a game character. This chapter is about the systems around a face: how FACS rigs combine shapes without breaking, how captured faces become animation, how eyes are built to look alive, and how a lip-sync pass is planned with the rules animators apply by hand.

### How a FACS rig is built

A FACS-based face is built from **action units** (AUs), each one muscle movement: AU1 inner brow raiser, AU4 brow lowerer, AU6 cheek raiser, AU12 lip corner puller, AU26 jaw drop, and so on. A typical film face has 50 to 150 base shapes, split left and right where the face is asymmetric. Three layers sit on top:

1. **Base shapes**, one per AU (and side), sculpted from scans or reference of the actor or from the character designer’s model sheets.
2. **Combination shapes**. Some AUs look wrong when added together. A smile (AU12) on an open jaw (AU26) needs the corners to stretch differently than either shape alone gives. A combination shape stores the fix, and its weight is the **product** of the two base weights: w = w₁₂ · w₂₆. At half smile and half open, the fix is at a quarter; it only reaches full strength when both are full. Triple combinations use the product of three.
3. **Controls**. Animators rarely key AUs directly. On-face controls and sliders drive groups of AUs through drivers or a mapping layer, so one “smile” control may raise AU6 and AU12 together, with the AU sliders still available for fine work.

The product rule is why FACS rigs scale well: you only sculpt fixes for the pairs that need them, and the rig never double-applies a fix when only one shape is active. The cost is count. Film faces can carry hundreds of combination shapes, which is acceptable offline but not on a phone. Game faces usually stop at the 52 ARKit-style shapes plus a handful of correctives.

### From captured face to animation

Face capture has three stages, and each one is a place where quality is won or lost:

1. **Tracking.** A head-mounted camera, a phone’s depth camera or several studio cameras follow points or the whole surface of the actor’s face.
2. **Solving.** Software turns the tracking into weights for the rig’s shapes, frame by frame. Phone tracking outputs ARKit’s 52 coefficients directly; film systems solve to the character’s own FACS shapes using a calibration session in which the actor performs each AU.
3. **Retargeting and cleanup.** The actor’s face is not the character’s face. A stylised character with a huge mouth needs the jaw and lip values remapped, often with curves rather than a straight multiply. Animators then clean up: lips that do not quite close on M, B and P; eyelids that do not meet in blinks; jitter on small shapes; eye lines that miss because the actor was looking at a camera, not the other character.

A well-known rule from performance-capture productions: capture gives you the actor’s timing and the subtle movement between expressions, but animators still own the eyes, the lip contacts and anything the character’s design changes. Budget cleanup time for every second of face capture.

Unreal Engine’s MetaHuman tools and similar systems package these stages for real-time characters, solving video or depth capture onto a standard face rig. They raise the floor a great deal, but the same three problems (closures, eye lines and retargeting to a different face) still need an animator.

### Building eyes that look alive

Most “dead” eyes are a rigging problem as much as an animation one:

- **Pivot.** Each eyeball rotates around its own centre. Place the bone exactly at the centre of the sphere, or the eye will slide in its socket.
- **Lid follow.** When the eye looks up, the upper lid rises with it; when it looks down, the lid drops and the lower lid rises slightly. Drive the lids from the eye’s rotation, with an animator-facing multiplier.
- **Corneal bulge.** The cornea sticks out from the eyeball, so the lid surface rides over a bump that moves with the gaze. High-end rigs move a small bulge in the lid with the eye; it reads subconsciously as a real eye.
- **Convergence.** Both eyes aim at one target. As the target comes close, the eyes turn in. An aim target with a separate control for each eye’s offset lets animators fix the cross-eyed look that cameras often exaggerate.
- **Wetness and highlights.** Even in stylised work, a specular highlight that moves with the eye and a little shine on the lower lid line sell life. Check eye highlights in the final lighting, not just in the animation preview.

### Lip sync with the rules written down

Automatic tools (Rhubarb Lip Sync, the auto lip sync in many game engines, and audio-to-face neural systems) produce a first pass. Animators then apply a set of rules that are easy to state and easy to forget. The listing below encodes them so you can see the effect of each:

1. **Lead the sound.** The mouth reaches a shape slightly before the sound is heard, because we see the lips form the sound before it reaches us. Two frames at 24 fps is the usual starting point.
2. **Hit every closure.** M, B and P must close the lips fully, and F and V must bring the lower lip to the teeth. These are the shapes audiences notice when missed.
3. **Drop flutter.** Shapes shorter than two frames are absorbed into their neighbours, unless they are closures.
4. **Hold repeats.** Two closures in a row, as in “Bob moves”, are one held closure, not a pop open between them.
5. **Coarticulate.** Lips start rounding for an upcoming rounded vowel (OO, OH, W) during the consonants before it: in “soon”, the lips are already pushed forward on the S.
6. **Separate jaw and lips.** The jaw carries loudness and openness; the lips carry the shape. Research such as the JALI model (Pif Edwards, Chris Landreth, Eugene Fiume and Karan Singh, SIGGRAPH 2016) treats them as two independent channels, which matches how animators work: animate the jaw first, then shape the lips on top.

```python
# lipsync.py: timed phonemes to jaw and lip keys
FPS = 24
LEAD = 2           # mouth shapes start 2 frames before the sound
MIN_FRAMES = 2     # shorter shapes are absorbed, except closures

# ARPAbet phoneme -> (viseme, jaw open 0-1, lip pucker 0-1, lip closure rule)
SHAPES = {
    "M": ("MBP", 0.0, 0.0, "closed"), "B": ("MBP", 0.0, 0.0, "closed"),
    "P": ("MBP", 0.0, 0.0, "closed"),
    "F": ("FV", 0.1, 0.0, "lip_to_teeth"), "V": ("FV", 0.1, 0.0, "lip_to_teeth"),
    "AA": ("AH", 0.8, 0.0, None), "AE": ("AH", 0.6, 0.0, None),
    "AH": ("AH", 0.5, 0.0, None), "IY": ("EE", 0.2, 0.0, None),
    "EH": ("EH", 0.4, 0.0, None), "UW": ("OO", 0.2, 0.9, None),
    "OW": ("OH", 0.5, 0.7, None), "W": ("OO", 0.1, 0.9, None),
    "S": ("S", 0.1, 0.0, None), "Z": ("S", 0.1, 0.0, None),
    "N": ("N", 0.2, 0.0, None), "L": ("L", 0.3, 0.0, None),
    "D": ("N", 0.2, 0.0, None), "T": ("N", 0.2, 0.0, None),
    "SIL": ("REST", 0.0, 0.0, None),
}
ROUNDED = {"UW", "OW", "W"}

def lipsync(phonemes):
    """phonemes: list of (phoneme, start_seconds, end_seconds)."""
    keys = []
    for i, (ph, start, end) in enumerate(phonemes):
        vis, jaw, pucker, rule = SHAPES[ph]
        f0 = round(start * FPS) - LEAD
        dur = round(end * FPS) - round(start * FPS)
        if dur < MIN_FRAMES and rule is None and ph != "SIL":
            continue                       # too short to read
        # Anticipatory rounding: consonants before a rounded vowel take its pucker.
        if rule is None and ph not in ROUNDED:
            for nxt, ns, ne in phonemes[i + 1:i + 3]:
                if nxt in ROUNDED and ns - end < 0.25:
                    pucker = max(pucker, 0.6 * SHAPES[nxt][2]); break
                if SHAPES[nxt][3] == "closed" or nxt == "SIL":
                    break
        if keys and keys[-1][1] == vis:
            continue                       # same shape again: hold it, e.g. "b m"
        keys.append((max(f0, 0), vis, jaw, pucker, rule))
    return keys

# "Bob moves soon." Phoneme timings as a forced aligner would give them.
phonemes = [("SIL", 0.00, 0.20), ("B", 0.20, 0.27), ("AA", 0.27, 0.42),
            ("B", 0.42, 0.50), ("M", 0.55, 0.62), ("UW", 0.62, 0.80),
            ("V", 0.80, 0.86), ("Z", 0.86, 0.95), ("S", 1.02, 1.14),
            ("UW", 1.14, 1.30), ("N", 1.30, 1.40), ("SIL", 1.40, 1.80)]
```

Output (run):

```text
frame  viseme  jaw   pucker  rule
    0  REST    0.0    0.00
    3  MBP     0.0    0.00  closed
    4  AH      0.8    0.00
    8  MBP     0.0    0.00  closed
   13  OO      0.2    0.90
   17  FV      0.1    0.00  lip_to_teeth
   19  S       0.1    0.54
   25  OO      0.2    0.90
   29  N       0.2    0.00
   32  REST    0.0    0.00
```

Read the result as an animator would. The “b m” in “Bob moves” became one closure held from frame 8 to 13. The Z of “moves” and the S of “soon” merged into one S shape that already carries 0.54 pucker, because the lips anticipate the OO. And the first B lasts only one frame (frame 3) before the jaw opens for the AH. That closure is real but will flash past on screen; most animators would hold it for two frames and start the AH a frame later, stealing the time from the vowel, which is the kind of judgement no rule table makes for you. Exercise 2 adds that rule.

The phoneme timings would come from a **forced aligner**, a tool that takes the audio and its transcript and returns each phoneme’s start and end. Open-source aligners such as the Montreal Forced Aligner do this well for clear studio dialogue.

### Acting on top of the mouth

Lip sync is the least important part of a talking shot, which is why it is done last. Once the mouth hits its shapes, go back to the acting layer from Chapter 3: the emotion changes the whole face, including the mouth corners and the cheeks, and the strongest moments in dialogue are often between words. A sad line keeps the corners down through every viseme; an angry one keeps the upper lip and the brows tight. If the mouth shapes fight the expression, the expression wins.

### Exercises

1. **Combination weight.** A rig has a combination shape for AU12 and AU26. The smile is at 0.8 and the jaw at 0.5. What is the combination weight? What happens to it if the jaw closes?
2. **Hold closures.** Change `lipsync` so every closure is held for at least two frames, pushing the next shape later if needed. Print the new keys for the same line.
3. **Different character.** A cartoon character with a very wide mouth should open its jaw 1.5 times more on open vowels but keep closures and F/V exactly as they are. Where in the code would you add this, and why not simply multiply every jaw value?

## Chapter 7. Secondary motion and dynamics you can direct

Overlapping action is the principle that separates good animation from stiff animation, and it is also the most tedious to key: every ear, tail, strap, belly and antenna needs the same drag, overshoot and settle. The first book baked a simple spring in Blender. This chapter gives you the mathematics to make secondary motion predictable, directable and independent of frame rate, and the rules for when to simulate, when to key and how to blend the two.

### Keyframe, procedural or simulation?

| Approach | Best for | Weakness |
| --- | --- | --- |
| Hand keys | Hero moments, anything the audience watches; cartoony overlap that breaks physics on purpose | Slow; hard to keep consistent across many shots |
| Procedural followers (springs on bones) | Ears, tails, antennas, straps, belly and chest jiggle, props hanging from belts | Can look generic; needs tuning per character |
| Full simulation (cloth, hair, rigid bodies, soft bodies) | Clothing, long hair, capes, debris, anything with many collisions | Slow to compute; hard to art-direct; unpredictable shot to shot |

The usual production mix: procedural followers for small appendages on every shot, simulation for clothing and hair through a dedicated team or pass, and hand keys or hand corrections on top wherever the shot’s story needs them.

### A follower you can direct

A spring follower is a second-order system: it chases an input (the parent’s motion) with some delay, overshoot and settle. The problem with the usual stiffness-and-damping form is that the numbers mean nothing to an animator. A clearer form, shared widely by game developers after a 2022 video tutorial by the developer t3ssel8r, uses three parameters that map onto animation language:

- **f**, the natural frequency in hertz: how quickly it responds and wobbles.
- **ζ (zeta)**, the damping: below 1 it overshoots and rings, at 1 it arrives without overshoot (critical damping), above 1 it is sluggish.
- **r**, the initial response: 0 eases in, 1 responds immediately, above 1 overshoots at the start (snappy), below 0 moves the wrong way first, which is anticipation for free.

The system is y + k₁y′ + k₂y″ = x + k₃x′, with k₁ = ζ/(πf), k₂ = 1/(2πf)² and k₃ = rζ/(2πf). The update below uses semi-implicit Euler integration with a clamp on k₂ that keeps it stable at low frame rates.

```python
# second_order.py
import math

class SecondOrder:
    def __init__(self, f, zeta, r, x0=0.0):
        self.k1 = zeta / (math.pi * f)
        self.k2 = 1 / (2 * math.pi * f) ** 2
        self.k3 = r * zeta / (2 * math.pi * f)
        self.xp = x0; self.y = x0; self.yd = 0.0
    def update(self, T, x):
        xd = (x - self.xp) / T
        self.xp = x
        k2 = max(self.k2, T*T/2 + T*self.k1/2, T*self.k1)   # keeps large steps stable
        self.y += T * self.yd
        self.yd += T * (x + self.k3*xd - self.y - self.k1*self.yd) / k2
        return self.y

def run(f, zeta, r, fps, seconds=1.0):
    s = SecondOrder(f, zeta, r)
    out = {}
    for i in range(1, int(seconds * fps) + 1):
        t = i / fps
        out[round(t, 4)] = s.update(1 / fps, 1.0)    # the input jumps from 0 to 1
    return out
```

Output (run):

```text
Same settings at three frame rates (f=2 Hz, zeta=0.4, r=0):
  time   24 fps   30 fps   60 fps
  0.167    0.941    0.942    0.951
  0.333    1.136    1.151    1.176
  0.500    0.955    0.953    0.950
  0.667    1.001    0.997    0.988
  0.833    1.005    1.007    1.012
  1.000    0.998    0.998    0.998

Personality from three numbers (24 fps):
  setting                      peak   settles(+-2%) by
  stiff antenna   f4 z0.3 r0    1.40   0.33 s
  floppy ear      f1.5 z0.2 r0  1.52   1.75 s
  heavy pendant   f1 z0.7 r0    1.02   0.75 s
  snappy UI/prop  f3 z1.0 r2    1.39   0.29 s
  anticipating    f2 z0.6 r-1   1.03   0.42 s  dips to -0.04 first
```

Two results matter. First, the same settings give nearly the same motion at 24, 30 and 60 fps (within a few percent; the difference at 0.333 s is mostly where each frame rate happens to sample the peak). That is what lets you tune a follower in a 24 fps film shot and reuse it in a 60 fps game, and it is why followers should always be written in seconds, never in frames. Second, the parameters read like notes: a floppy ear rings for almost two seconds with a 52 percent overshoot; a heavy pendant barely overshoots; a snappy prop overshoots at the start because r = 2; and r = −1 gives a small anticipation dip before the move.

### Chains: overlap that travels

Overlap along a tail or a strap is a wave travelling from root to tip. A simple, directable way to build it is a **cascade**: each bone’s follower takes the bone before it as its input. Each link adds delay, so the tip lags the root and the wave travels outward. Lower the frequency toward the tip to make it looser, and raise damping at the root to keep the base solid.

For long, floppy chains that should fall and swing under gravity (a ponytail, a rope), use a **Verlet chain** instead: store each point’s current and previous position, move each point by its own velocity plus gravity, then repeatedly push neighbouring points back to their rest distance. Verlet chains collide easily (push points out of spheres placed on the body) and are the basis of many game hair and rope systems.

### Rotation, not just position

A follower on a bone usually drives rotation, not position. Two safe ways:

1. Run the follower on a **point** (the tip position the bone should aim at), then aim the bone at the smoothed point with a Damped Track. Positions blend safely.
2. Run the follower on the bone’s **angles** only for small motions, where Euler channels behave. For large ones, use a quaternion version that works on the rotation’s angular velocity.

The first is easier and is what most procedural tail and ear setups do.

### Directing a simulation

Cloth and hair simulations obey physics, not the director. The tools for making them obey both:

- **Pre-roll.** Start the simulation 30 to 50 frames before the shot, from the character’s rest pose, blending into the first pose of the shot. A sim started on frame 1 in a dynamic pose explodes.
- **Pins and goals.** Pin vertex groups (cloth stuck to the body at the waistband) and give the rest a goal strength that pulls them toward the skinned shape, so a skirt can be mostly simulated but never far from the model sheet.
- **Guide animation.** Animate a simple version (a few bones in the cape) by hand, then let the simulation follow it with soft goals. The animator controls the big shapes, the sim adds detail.
- **Collision proxies.** Collide against simplified bodies, not the render mesh: faster and more stable.
- **Wind and forces as animated controls**, keyed like any other channel, so gusts happen on the beats the director asked for.
- **Cache everything.** Bake to a point cache or Alembic (Chapter 14) and treat the cache as the shot’s data. Then animators can fix individual frames with corrective sculpts or by blending back to the skinned mesh where the sim misbehaves.

Newer curves-based hair in Blender is simulated with Geometry Nodes simulation zones rather than the old particle hair system, and game engines offer their own spring-bone, jiggle and cloth components. The art-direction tools are the same everywhere: pins, goals, guide animation and caches.

### Blending simulation with keys

The last step on a hero shot is often a blend: the simulated result most of the time, a hand-keyed version where the story needs control. Build the rig so a **sim blend** attribute mixes the two per control or per region. A cape can follow the sim during the run and switch to keys for the dramatic swirl when the character turns to camera, with the blend eased over six to ten frames so the switch cannot be seen.

### Exercises

1. **Critical.** With f = 2 Hz, find by trying values in `run` the smallest ζ whose peak stays under 1.01. How close is it to the theoretical critical damping of 1, and why might it differ?
2. **Cascade.** Build a three-link cascade of followers (f = 3, 2 and 1.5 Hz, ζ = 0.4) where each link’s input is the previous link’s output, and print the time of each link’s peak after a step input. How much delay does each link add?
3. **Cape plan.** A character runs, stops and turns to camera in an eight-second shot. Write the simulation plan: pre-roll, pins, guide animation, collision proxies, wind and where you would blend to keys.

## Chapter 8. Interaction, props and contact

Characters become believable when they touch the world: a cup passed between hands, a palm pressed on a table, a punch that lands, a hug that both people feel. Interaction is also where rigs and animation most often break, with props that pop, hands that slide and impacts that look like near misses. This chapter covers the constraint setups and the timing rules that make contact convincing.

### Props and dynamic parenting

A prop needs to belong to different things at different times: the table, then the right hand, then both hands, then the left hand, then the table again. The standard setup is the one from Chapter 4’s space switching, applied to the prop: one Child Of (or parent) constraint per possible owner, with keyed influences and a compensation at each switch.

In Blender, the compensation for a Child Of constraint lives in its **inverse matrix** (the Set Inverse button). If W is the prop’s world matrix just before the switch, T is the new owner’s world matrix on the switch frame and B is the prop’s own local (basis) matrix, the inverse that keeps the prop still is T⁻¹ · W · B⁻¹.

```python
# handoff.py: a cup passed from hand A to hand B at frame 24
ca = prop.constraints.new("CHILD_OF"); ca.name = "in_A"; ca.target = hand_a
cb = prop.constraints.new("CHILD_OF"); cb.name = "in_B"; cb.target = hand_b
prop.location = (0.08, 0, 0)           # the cup sits 8 cm from hand A's pivot
SWITCH = 24
ca.inverse_matrix = Matrix.Identity(4)
for c, before, after in ((ca, 1.0, 0.0), (cb, 0.0, 1.0)):
    c.influence = before; c.keyframe_insert("influence", frame=1)
    c.keyframe_insert("influence", frame=SWITCH - 1)
    c.influence = after; c.keyframe_insert("influence", frame=SWITCH)
# (influence keys set to CONSTANT interpolation)

cb.inverse_matrix = Matrix.Identity(4)
print(f"no inverse on B: cup jumps {(pos(SWITCH) - pos(SWITCH - 1)).length*100:.1f} cm")

# Set Inverse for B at the switch frame: inverse = T^-1 @ W @ B^-1
scene.frame_set(SWITCH - 1); W = prop.matrix_world.copy()
scene.frame_set(SWITCH); T = hand_b.matrix_world.copy()
cb.inverse_matrix = T.inverted() @ W @ prop.matrix_basis.inverted()
print(f"with inverse set at frame {SWITCH}: cup moves {(pos(SWITCH) - pos(SWITCH - 1)).length*100:.2f} cm")

# After the hand-off the cup must ride rigidly with hand B.
d = []
for f in range(SWITCH, 49, 6):
    scene.frame_set(f)
    local = hand_b.matrix_world.inverted() @ prop.matrix_world.translation
    d.append(tuple(round(v, 4) for v in local))
print("cup in hand B's space, frames 24-48:", sorted(set(d)))
```

Output (run):

```text
no inverse on B: cup jumps 5.3 cm at the hand-off
with inverse set at frame 24: cup moves 0.00 cm
cup in hand B's space, frames 24-48: [(0.0267, 0.0, -0.0011)]
```

The hands were animated to meet at frame 24, so even the uncompensated switch only jumps 5.3 cm, but 5 cm is a visible pop on a cup. With the inverse set, the cup does not move at the switch, and the last line proves it then rides rigidly with hand B: its position in the hand’s space is identical on every sampled frame from 24 to 48, even though hand B moves and rotates.

One limitation of the single inverse matrix: a Child Of constraint has one inverse, so a prop that returns to the same hand later needs either a second constraint for that hand or a keyed local offset instead. Many rigs avoid inverse matrices altogether by keying the prop’s local transform at each switch, which is what Chapter 4’s tool does and what Chapter 11 turns into an operator. Maya animators get the same result from parent constraints with keyed weights and the “maintain offset” option, or from dedicated dynamic-parent tools.

### Hands and feet that do not slide

A planted hand on a table or a foot on the ground should stay exactly still until it lifts. Sliding contacts are the most common technical note in reviews, and the usual cause is an IK control in a space that moves (the hips, the chest) when it should be in world space during the contact. The routine:

1. Switch the hand or foot to world space (or table space) for the duration of the contact, with compensation.
2. Key the contact frame and the lift frame; hold every channel flat between them.
3. Let the body move freely; the IK chain absorbs it. If the chain straightens fully (the arm cannot reach), the hand will pull away. Either move the body or allow a small soft-IK stretch so the limb does not snap.
4. Measure: Chapter 9’s foot-slide check works for hands too.

Weight goes through contacts. A hand pressing on a table pushes the shoulder up and takes weight off the legs; when it lifts, the body settles. Without those reactions a contact looks like the hand is merely resting on the surface, or glued to it.

### Two characters touching

Handshakes, hugs, a hand on a shoulder, carrying someone: every contact between two characters needs a **leader** (whose motion drives the contact) and a **follower** (who reacts). Animate the leader first, constrain the contact point on the follower to the leader during the contact, then animate the follower’s body reacting: the shoulder that gives under the hand, the weight shift when the hug lands, the small delay as the receiver registers the touch. For a lift or a carry, animate the carried character’s centre of mass first and let the carrier’s legs and back show the load, as the first book’s chapter on lifting describes for objects.

### Fights

Fight choreography is a conversation in which each move has to read at full speed. Rules that hold across film and games:

- **One action at a time.** Audiences follow one idea per beat. Overlapping attacks read as noise.
- **Anticipation sells the hit, the reaction sells the damage.** A big wind-up tells the audience a strike is coming. The impact frame shows contact. The reaction, travelling from the point of impact through the body (head snaps, then shoulders, then hips, then a stagger step), sells the force.
- **Impact frames are short.** Contact is usually one to three frames. Hold the extreme of the reaction, not the contact.
- **Cheat for camera.** Punches that miss by 30 cm in the room land in the lens if the camera sits on the line of the punch. Stage the fight for the shot, as Chapter 3 said of acting.
- **Hit stop (hit pause) in games.** Many action games freeze the attacker and target for a few frames on a hit (a short pause, often in the range of a few frames to a tenth of a second or so) and add camera shake. It gives the player’s eye time to register the contact and makes hits feel heavy. Tune it per attack: light hits get the shortest pause.
- **Reaction timing in games.** The defender’s hit reaction must start on the frame of contact. A reaction that starts late reads as lag, not as a dramatic delay.

### Crowds and repeats

When many characters share animation, sameness shows quickly. Offset cycle start frames, vary playback speed by a few percent, mirror some clips, and mix a few versions of each action. Crowd tools in Houdini, Maya plug-ins and game engines automate this, but the art direction is the same: no two neighbours should move in step unless they are meant to march.

### Exercises

1. **Back to the table.** Extend `handoff.py` so hand B puts the cup down on a table (a static empty) at frame 48. Add the constraint, compute the inverse at the switch and confirm the cup does not move after frame 48.
2. **Return trip.** The cup goes back to hand A at frame 60. Explain why the existing `in_A` constraint’s inverse no longer works, and give two ways to fix it.
3. **A punch.** Plan a 36-frame punch and reaction at 24 fps: list the frames for wind-up, strike, contact, the reaction’s travel through the body and the recovery, with the hold you would use on each.

## Chapter 9. Advanced motion capture: solving, retargeting, contacts and layers

The first book covered capture technologies, the pipeline, smoothing and key reduction. This chapter goes into the parts that decide whether capture looks like a performance or like a puppet: how a solve turns data into a skeleton, why retargeting between differently built characters goes wrong and how to fix it, how to find and lock foot contacts automatically, and how animators layer their own work over capture without destroying it.

### From data to skeleton: the solve

Every capture system produces something other than bone rotations: optical systems give marker positions, inertial suits give sensor orientations and accelerations, markerless systems give estimated joint positions from video. The **solve** fits a skeleton to that data, frame by frame.

| System | What it measures | Typical problems the solve must handle |
| --- | --- | --- |
| Optical markers | 3D marker positions, very precise | Occluded markers (gaps), swapped labels, markers sliding on clothing |
| Inertial (IMU) suits | Orientation and acceleration of each body part | Drift over time, no true world position, magnetic interference |
| Markerless video | Joint positions estimated by a neural network | Depth errors, jitter, joints hidden behind the body, fast motion blur |

The step that most affects quality is **calibration**: measuring the actor’s bone lengths and the marker or sensor offsets from a range-of-motion take at the start of each session. A skeleton with the wrong bone lengths cannot match the data, so the solver compromises, and the compromise shows up as knees that never quite straighten or feet that slide. When capture looks wrong everywhere, check the calibration before touching a single curve.

### Retargeting: why it breaks

Retargeting moves motion from the captured skeleton to a character with different proportions, a different rest pose or different bone axes. Each difference breaks something different:

1. **Different rest pose.** Animation data is usually stored as rotations relative to the rest pose. If the actor’s skeleton rests in an A-pose (arms 45 degrees down) and the character rests in a T-pose, copying the local rotations offsets every arm by 45 degrees.
2. **Different bone axes.** One rig’s arm points along X, another’s along Y. Copied rotations turn the arm about the wrong axis.
3. **Different proportions.** A short-legged character given a tall actor’s hip motion travels too far per step and its feet slide or float.

The listing shows the first problem and its fix: match world directions instead of copying local values.

```python
# retarget.py
# Both upper-arm bones point along their local +X. Rest poses (world rotations):
src_rest = quat([0, 1, 0], 45)     # source captured in an A-pose: arm 45 deg down
tgt_rest = quat([0, 1, 0], 0)      # target character modelled in a T-pose

for src_down in (45, 0, -60, 80):            # the actor's arm: rest, horizontal, raised, down
    src_world = quat([0, 1, 0], src_down)
    src_local = qmul(qinv(src_rest), src_world)   # how the data is stored: relative to rest
    naive = qmul(tgt_rest, src_local)             # copy local values across
    matched = src_world                           # match world directions instead
    target_local = qmul(qinv(tgt_rest), matched)  # what gets keyed on the target
    print(elevation(src_world), elevation(naive), elevation(qmul(tgt_rest, target_local)))
```

Output (run):

```text
actor's arm   naive copy   direction-matched
       45.0        -0.0              45.0
       -0.0       -45.0              -0.0
      -60.0       -75.0             -60.0
       80.0        35.0              80.0
```

The naive copy is wrong by 45 degrees in every pose: the actor’s relaxed arm becomes a T-pose, a horizontal arm points 45 degrees up, and a raised arm goes past vertical (−75 here means 15 degrees beyond straight up, tipping backwards). Matching world directions puts the character’s arm exactly where the actor’s was.

In production this becomes the **retarget pose**: before retargeting, you pose both skeletons the same way (both in a T-pose, say) and record, per bone, the fixed rotation that maps one to the other. That offset handles different rest poses and different bone axes at once. Unreal Engine’s IK Retargeter, MotionBuilder’s HumanIK characterisation, Maya’s HumanIK and Blender add-ons for retargeting all work this way, with different names for the same idea.

**Proportions** need more than rotations. Scale the hips’ translation by the ratio of leg lengths so the stride fits the new legs. Then run **IK on the feet and hands** after the rotation copy, pinning them to the contacts found in the source (next section), so short legs do not float and long arms do not punch through the table the actor touched. Retargeters call this IK retargeting or goal-based retargeting; it is the difference between a stocky character that walks and one that skates.

### Finding and locking foot contacts

Even a good solve leaves feet creeping a centimetre or two while planted. Cleaning that by hand on every step of every take is the most tedious job in a capture pipeline, so studios automate it: detect contacts, lock them, then fix the legs with IK.

A foot is in contact when it is both **low** and **slow**. Height alone fails on a shuffle; speed alone fails at the top of a step. A minimum duration filters out flickers.

```python
# foot_contacts.py
import numpy as np

def detect_contacts(x, z, fps, h_on=0.10, v_on=0.25, min_frames=6):
    """Contact when the foot is low AND slow, kept only if it lasts long enough."""
    speed = np.abs(np.gradient(x)) * fps                    # m/s along the walk
    speed = np.convolve(speed, np.ones(5) / 5, mode="same")  # light smoothing
    raw = (z < h_on) & (speed < v_on)
    contacts, start = [], None
    for i, c in enumerate(np.append(raw, False)):
        if c and start is None: start = i
        if not c and start is not None:
            if i - start >= min_frames: contacts.append((start, i - 1))
            start = None
    return contacts

def lock(x, contacts, blend=4):
    """Hold the foot at its position at the start of each contact; ease out."""
    out = x.copy()
    for a, b in contacts:
        anchor = x[a:a + 3].mean()
        out[a:b + 1] = anchor
        for k in range(1, blend + 1):
            if b + k < len(x):
                w = 1 - k / (blend + 1)
                out[b + k] = w * anchor + (1 - w) * x[b + k]
    return out
```

The test data is a synthetic ankle marker at 60 fps: a step every second, planted for 0.6 s, with the planted foot creeping 1.5 cm forward and 2 mm of sensor noise, which is typical of what a solve hands you.

Output (run):

```text
contacts (frames @60 fps): [(0, 34), (61, 94)]
raw    worst slide during a contact: 1.98 cm
locked worst slide during a contact: 0.00 cm
```

The true stances run from frame 0 to 35 and 60 to 95; the detector finds them within a frame at each end, and locking removes the slide entirely. In a real pipeline you would run this on the heel and toe separately (the heel lifts before the toe), on all three axes, then solve the leg with IK so the knee absorbs the difference. Thresholds depend on the character’s scale and the capture’s noise, so tune them on one take and check the detected contacts on a timeline before running a whole session.

### Layering animation over capture

Directors always want changes after capture: the head turned more toward the other character, the arm higher on the wave, a reach that actually reaches the door handle. Re-keying the captured curves destroys the performance’s detail. Instead, animate on a **layer** above it:

- **Additive layers** store offsets: a 10 degree head turn added to whatever the capture does underneath, so the actor’s small motions survive.
- **Override layers** replace the capture for some controls over a range, with a blend in and out, for moments the capture cannot fix (a prop the actor did not have).
- **Masks** limit a layer to some bones.

Maya and MotionBuilder have animation layers built in. In Blender, stack actions on **NLA tracks** with the Add or Combine blend modes (Combine handles rotations correctly for quaternions and scale), or bake the capture to the control rig and key offsets on controls that sit above the capture in the hierarchy. Keep the capture untouched on its own layer or track, so you can always go back to it.

Work with sparse keys on the layer: block the change with a handful of keys, spline it, and blend it in over several frames. A layer keyed on every frame is just a second capture, with none of the first one’s life.

### Editing takes together

Long sequences are often built from several takes: the best start from take 3, the best ending from take 7. Join them where the poses match closely, usually during a moment of low speed (a plant, a pause), and blend over 5 to 15 frames. Match the root position and facing at the join first, then blend the rest. For game data, the same pose-matching idea drives automatic transition finding, and at its most general, motion matching (Chapter 10).

### Faces and fingers

Fingers and faces are where capture is weakest and where audiences look most. Finger capture from gloves or optical markers is noisy and often has crossing or merging fingers; many productions capture only a few finger poses or animate hands by hand. Faces follow Chapter 6’s pipeline. Budget extra cleanup time for both, and agree early with the director which shots get hand-animated hands.

### Exercises

1. **Thresholds.** Run `detect_contacts` with `h_on=0.082`. What happens to the detected contacts, and why does the height threshold need margin above the foot’s planted height?
2. **Short legs.** An actor’s leg (hip to ankle) is 0.92 m and the character’s is 0.55 m. The actor’s hips travel 2.8 m in a walk. How far should the character’s hips travel, and what else must change to stop the feet sliding?
3. **Heel and toe.** Explain why locking only the ankle can make a captured walk look worse at toe-off, and how you would detect heel and toe contacts separately.

## Chapter 10. Runtime animation: IK, blending, inertialisation and motion matching

In a film, every frame is finished before anyone sees it. In a game, the animation system builds each frame live from clips, player input and the world, many times a second, under a budget of fractions of a millisecond per character. The first book introduced state machines, blend spaces, additive layers and the idea of motion matching. This chapter writes out the algorithms underneath, in plain Python you can port to any engine: analytic IK with soft reach, additive mathematics, inertialisation and a working motion-matching search.

### Analytic two-bone IK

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

### Foot placement on uneven ground

A walk animated on flat ground meets stairs and slopes in the game. The standard runtime fix, run every frame for each foot:

1. Cast a ray down from above each foot’s animated position to find the ground height and normal.
2. Find each foot’s offset from the animated height (positive on a step up, negative on a step down).
3. Lower the **pelvis** by the most negative offset, so the lower foot can reach without straightening the leg.
4. Solve each leg with two-bone IK to its ground point, and tilt the foot to the ground normal, within limits.
5. Smooth all offsets over time (Chapter 7’s followers work well) so the hips do not jitter on noisy collision.

Only apply it while the foot is planted, using contact curves baked into the clip (Chapter 9’s detector can generate them). Applied during the swing, it drags the foot along the ground.

### Additive mathematics

An additive clip stores how much a pose differs from a **reference pose**, so it can be laid on top of anything. For each bone, the additive rotation is Δ = q\_clip · q\_ref⁻¹, and at runtime the result is q = Δʷ · q\_base, where Δʷ is Δ scaled toward identity by the layer weight w (a slerp from identity). Translations simply add: t = t\_base + w (t\_clip − t\_ref).

Two things go wrong. The reference must be chosen carefully: an aim offset built relative to an idle reference adds the idle’s posture to a run. And the order of multiplication matters: applying Δ in the bone’s local space (q\_base · Δ) or in its parent’s space (Δ · q\_base) gives different results, so export and engine must agree. Engines usually call these “local space” and “mesh space” additives; mesh space keeps an aim pointing at the same place regardless of how the spine leans.

### Transitions: crossfade versus inertialisation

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

### Motion matching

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

### Compression and budgets

Animation data is large: a 100-bone character at 30 fps stores 300 rotations and positions per second per clip. Engines compress it with three tools: **key reduction** (the first book’s curve simplification, with an error tolerance measured at the end of each bone chain so small errors at the hips do not become large errors at the fingertips), **quantisation** (storing rotations in fewer bits, often with the smallest-three quaternion encoding that drops the largest component and stores the other three), and **removing constant channels** (scale that never changes, translations on bones that only rotate). Always check compressed clips on the character: the classic artefact is a foot that slides or a hand that drifts off a weapon, because the error accumulated down the chain.

### Exercises

1. **Arm IK.** Use `two_bone_ik` for an arm with a 0.30 m upper arm and a 0.27 m forearm, shoulder at the origin, target at (0.45, 0, 0) and the elbow pointing down. Print the elbow position and check both bone lengths.
2. **Blend time.** Rerun `inertialize.py` with a 0.15 s blend. At which frame does the arm reach 10.0 degrees, and what does the curve look like over the first two frames after the switch?
3. **Fill the gap.** Add a 2.5 m/s jog take and a gentle 0.6 rad/s turn take to the motion-matching database, and report the new costs for the last two queries.

## Chapter 11. Building animator tools in Blender Python

Every studio animation team has a technical animator, or an animator who codes, whose small tools save hours a week: a pose mirror that works on their rig, a retime that keeps keys on whole frames, a one-click space switch. The first book used Python to generate animation. This chapter is about writing tools for other animators, which is a different job: tools must be fast, undoable, predictable on every rig and safe for keys that took days to make. *Advanced Blender for Game Developers* (chapter 17) covers packaging a production add-on in depth; here the focus is the animation logic and the rules that make animators trust a tool.

### What animators need from a tool

1. **Undo.** Every operation must be a single undo step. In Blender, that means an Operator with `bl_options = {'REGISTER', 'UNDO'}`.
2. **Selection-driven.** Act on the selected bones and the selected keys, not on everything. Animators select first and then act.
3. **Never destroy.** A tool that removes keys, bakes or overwrites should work on a copy of the action or warn first. Blender 5.3’s Replace with Duplicate Action is a quick safety net before experiments.
4. **Whole frames.** Keys that land on fractional frames cause flicker on renders and surprises in engines. Snap everything a tool moves.
5. **Hotkeys and menus**, not only panels. A tool used fifty times a day needs a key.
6. **Predictable on any rig.** Use the rig’s naming convention (Blender’s `.L`/`.R` suffixes and `bpy.utils.flip_name`) rather than hard-coded bone names.

### Tool 1: mirror a pose

Blender has Copy Pose and Paste Pose Flipped, and they cover most cases. Writing your own is worth it when the rig has controls Blender’s flip does not understand (custom properties, IK/FK switches, space enums), or to mirror only some controls, or across time (mirroring a walk’s left step onto the right step half a cycle later).

For a rig built symmetrically, as Blender’s Symmetrize creates it, mirroring a bone’s local values across the X axis is: location (−x, y, z), quaternion (w, x, −y, −z) and Euler (x, −y, −z).

```python
# anim_tools.py (part 1)
import bpy

def mirror_pose(ob, names):
    """Copy each bone's pose to its opposite-side bone, mirrored across X."""
    for name in names:
        src = ob.pose.bones[name]
        dst = ob.pose.bones.get(bpy.utils.flip_name(name))
        if dst is None or dst == src:
            continue
        loc = src.location; dst.location = (-loc.x, loc.y, loc.z)
        if src.rotation_mode == "QUATERNION":
            q = src.rotation_quaternion
            dst.rotation_mode = "QUATERNION"
            dst.rotation_quaternion = (q.w, q.x, -q.y, -q.z)
        else:
            e = src.rotation_euler
            dst.rotation_mode = src.rotation_mode
            dst.rotation_euler = (e.x, -e.y, -e.z)
        dst.scale = src.scale.copy()
```

The test builds an arm with a 0.3 rad bone roll on the left side, symmetrises it, poses the left arm with an arbitrary rotation, mirrors it, and compares the two fingertips in world space.

Output (run):

```text
forearm.L tip: (+0.6641, -0.2295, 1.4868)
forearm.R tip: (-0.6641, -0.2295, 1.4868)
mirror error: 0.000 mm
```

The right tip is the exact mirror of the left. That test is the important part: the formula is only correct if the rig is truly symmetrical, with the right side’s bone rolls mirrored from the left. On a rig built by hand where someone set rolls separately, the same code produces subtly wrong poses. A tool that ships to a team should run this check on load and warn if the rig fails it.

### Tool 2: retime a range

Retiming is the most common polish note (“the middle of this action is slow”). Scaling keys in the Dope Sheet works, but leaves keys on fractional frames and does not move the rest of the shot. This version scales a range around a pivot, snaps to whole frames and slides every later key by the change in length.

```python
# anim_tools.py (part 2)
def retime(ob, start, end, pivot, factor):
    from bpy_extras import anim_utils
    ad = ob.animation_data
    bag = anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot)
    shift = round((end - pivot) * factor) - (end - pivot)
    for fc in bag.fcurves:
        for k in fc.keyframe_points:
            f = k.co.x
            if start <= f <= end:
                new = pivot + round((f - pivot) * factor)
            elif f > end:
                new = f + shift
            else:
                continue
            d = new - f
            k.co.x += d; k.handle_left.x += d; k.handle_right.x += d
        fc.update()

# A 24-frame action keyed on 1, 7, 13, 19 and 24; speed up frames 7-19 by a quarter.
retime(ob, 7, 19, pivot=7, factor=0.75)
```

Output (run):

```text
keys after retime: [1, 7, 11, 16, 21]
```

The 12-frame section from 7 to 19 became 9 frames (7 to 16), and the last key moved from 24 to 21 so the ending keeps its timing. Note the key that was on 13: 6 × 0.75 = 4.5 frames, and Python’s `round` rounds halves to the nearest even number, so it lands on 11, not 12. For a tool, decide the rule on purpose (round halves up, or toward the pivot) and document it, because an animator who retimes twice will notice. Two more things a production version handles: the key handles (moving them with the key, as here, keeps their length but not their timing; for big factors, scale the handles too) and the scene’s frame range and markers, which should move with the keys.

In Blender 4.4 and later, animation lives in **slotted actions**: one action can hold channels for several objects in slots, and the F-curves for one object sit in a **channelbag** for its slot. `bpy_extras.anim_utils.action_get_channelbag_for_slot` is the supported way to reach them; older scripts that use `action.fcurves` directly need updating.

### From function to operator

Wrap each function in an Operator so it gets undo, a menu entry and a hotkey:

```python
class ANIM_OT_retime_range(bpy.types.Operator):
    """Scale the timing of keys in the preview range around its start"""
    bl_idname = "anim.retime_range"
    bl_label = "Retime Range"
    bl_options = {'REGISTER', 'UNDO'}

    factor: bpy.props.FloatProperty(name="Factor", default=0.8, min=0.1, max=4.0)

    @classmethod
    def poll(cls, context):
        ob = context.active_object
        return ob and ob.animation_data and ob.animation_data.action

    def execute(self, context):
        s = context.scene
        start, end = (s.frame_preview_start, s.frame_preview_end) if s.use_preview_range \
            else (s.frame_start, s.frame_end)
        retime(context.active_object, start, end, start, self.factor)
        return {'FINISHED'}
```

The `factor` property appears in the Adjust Last Operation panel, so animators can scrub the value and watch the result before committing, which is the single biggest usability win for any animation tool. (The operator was registered and called with the bpy module and no window, using the preview range 7 to 19: it returned FINISHED and moved the keys to the same frames as above. The Adjust Last Operation panel itself needs the interface and was not tested. The `retime` function it calls is the one shown earlier.)

### More tools worth building

- **World-space bake**: copy a control’s world transform to a temporary locator on every frame, so it can be moved to another space and baked back. The basis of space switching over a range, not just one frame.
- **Breakdown slider**: Blender has Pose ▸ In-Betweens ▸ Breakdowner built in; studios often add a version that favours the next or previous key by a set percentage on a hotkey, the way tools such as Maya’s Tween Machine do.
- **Smart key reduction**: the first book’s curve simplification with an error tolerance measured at the end of the chain (Chapter 10).
- **Contact checker**: Chapter 9’s detector run on the feet and hands of the animator’s own work, flagging slides before review.
- **Arc and spacing report**: Chapter 1’s checker as an operator that draws flags in the timeline as markers.

### Testing tools without the interface

Every listing in this chapter was tested by running the `bpy` module from the command line with no window, building a rig in code, running the tool and checking the result numerically. Do the same for your tools: a test that builds a symmetrical rig and checks the mirror error, a test that retimes and checks key positions. Run them before every release of the tool to the team. Tests catch the rig change that silently broke the mirror, which is otherwise found by an animator at 6 pm the day before a deadline.

### Exercises

1. **Opposite-frame mirror.** Extend `mirror_pose` so it can copy the left arm’s pose from frame f to the right arm at frame f + n (half a walk cycle later). Test it on a 24-frame cycle with n = 12.
2. **Rounding rule.** Change `retime` to round halves away from the pivot. Where does the key on 13 land now?
3. **Symmetry check.** Write a function that tests whether a rig is symmetrical enough for `mirror_pose`: for each `.L` bone, compare its rest head, tail and roll with its `.R` partner and report any that differ by more than 0.1 mm or 0.01 radians.

## Chapter 12. Physics-based and machine-learning animation

Two technologies are changing how characters move: physics simulation of the whole body, so characters react to the world instead of replaying clips, and machine learning, which turns large amounts of motion data into controllers, generators and deformers. Both are tools for animators, not replacements: every successful system so far learns from or follows animation that people made or performed. This chapter explains how they work, where they are used and what they demand of animators.

### From ragdoll to active ragdoll

A **ragdoll** is a character whose bones are rigid bodies joined by limited joints, simulated by a physics engine. Pure ragdolls look right for one thing: a body with no muscle tone falling. For anything else they need muscles.

An **active ragdoll** adds a motor at every joint that tries to follow an animation. The standard motor is a **PD controller** (proportional-derivative): the torque is kₚ × (target angle − current angle) + k\_d × (target velocity − current velocity). The proportional gain kₚ is the stiffness, the derivative gain k\_d is the damping. Stiff gains follow the animation closely but react to hits like a statue; soft gains react naturally but sag and lag. NaturalMotion’s Euphoria, which drove characters in *Grand Theft Auto IV* (2008) and later games, made this kind of behaviour famous: characters who stagger, grab for balance and brace for a fall.

The listing simulates one arm, a 3 kg, 0.6 m rod pivoting at the shoulder, following a keyed swing from hanging to horizontal and back, at 240 physics steps per second.

```python
# pd_arm.py
import math
G, M, L = 9.81, 3.0, 0.6
I = M * L * L / 3                  # moment of inertia of a rod about one end

def target(t):
    return math.radians(90) * math.sin(math.pi * min(t, 1.0)) ** 2

def simulate(kp, kd, dt=1/240, hit_at=None, seconds=1.5, gravity_comp=False, inverse_dynamics=False):
    theta, omega = 0.0, 0.0
    for i in range(int(seconds / dt)):
        t = i * dt
        tgt = target(t)
        tgt_v = (target(t + dt) - tgt) / dt
        torque = kp * (tgt - theta) + kd * (tgt_v - omega)
        if gravity_comp or inverse_dynamics:
            torque += M * G * (L / 2) * math.sin(theta)       # feed-forward: hold up the arm's weight
        if inverse_dynamics:
            tgt_a = (target(t + dt) - 2 * tgt + target(t - dt)) / dt**2
            torque += I * tgt_a                                # feed-forward: the torque the keys need
        torque -= M * G * (L / 2) * math.sin(theta)           # gravity on the rod
        if hit_at is not None and abs(t - hit_at) < dt / 2:
            omega += -8.0                                      # an impulse: something hits the arm
        omega += torque / I * dt                               # semi-implicit Euler
        theta += omega * dt
        # (worst error and a log every 0.1 s are recorded)
```

Output (run):

```text
gains (kp, kd)        worst tracking error over the move
  kp   20 kd   2                      25.1 deg
  kp   80 kd   6                       6.8 deg
  kp  300 kd  15                       2.3 deg
  kp   80 kd   6  gravity              7.4 deg
  kp   20 kd   2  inverse dynamics     2.1 deg

hit at 0.5 s (kp 20, kd 2, inverse dynamics): angle every 0.1 s
  t=0.4  keyed  81.4  unhit  82.3  hit  82.3
  t=0.5  keyed  90.0  unhit  89.7  hit  87.7
  t=0.6  keyed  81.4  unhit  79.9  hit  46.9
  t=0.7  keyed  58.9  unhit  56.8  hit  19.6
  t=0.8  keyed  31.1  unhit  29.2  hit   4.9
  t=0.9  keyed   8.6  unhit   7.7  hit   0.7
  t=1.0  keyed   0.0  unhit   0.4  hit   6.2
  t=1.2  keyed   0.0  unhit   0.6  hit   9.7
```

The table shows the central trade-off and the standard way out of it. With PD alone, soft gains (20, 2) miss the animation by 25 degrees, and it takes stiff gains (300, 15) to get within 2.3 degrees. Gravity compensation alone barely helps, because most of the error comes from the arm’s inertia, not its weight. Adding **inverse dynamics**, a feed-forward torque computed from the animation’s own acceleration (plus gravity), lets the soft gains track within 2.1 degrees. The arm follows the keys accurately *and* stays soft. When it is hit at 0.5 s it is knocked 35 degrees off course, swings through, and is still recovering at 1.2 s, which is exactly the loose, physical reaction active ragdolls are for. Engines expose the same ideas as physical animation profiles, physics blend weights and motor strengths (Unreal Engine’s Physics Control and physical animation components; Unity’s articulation bodies with drives).

Two practical lessons for animators working with these systems. First, physics needs plausible animation: a keyed move that requires impossible torques (a hand teleporting, a hold at full extension with no strain) will be smoothed or refused by the simulation, so physically clean keys matter more than ever. Second, the blend between animation and physics is itself animated: full physics for a fall, a little physics for a stagger, none for a cinematic moment.

### Learning to imitate: physics controllers trained on animation

Hand-tuning gains and balance logic for a whole body is hard. Since the late 2010s, researchers have trained controllers with **reinforcement learning** instead: a simulated character tries to match a reference clip and is rewarded for matching it while staying upright. **DeepMimic** (Xue Bin Peng, Pieter Abbeel, Sergey Levine and Michiel van de Panne, SIGGRAPH 2018) showed simulated characters learning cartwheels, flips and martial-arts moves from single motion-capture clips, then recovering when pushed. **Adversarial Motion Priors** (Peng and colleagues, 2021) replaced the per-clip matching with a learned judgement of whether motion looks like the reference data, so characters could perform tasks in the style of a whole dataset. Results like these now appear in research and in a growing number of game and robotics projects.

What this means for animators: the reference motion is the specification. The quality of the dataset (variety, cleanliness, style consistency) sets the ceiling of what the controller can do, and the animator’s job shifts toward curating and creating that data and judging the results.

### Learning to generate motion

A second family of models does not simulate physics at all. It learns to output poses directly.

| Method | Year | What it does |
| --- | --- | --- |
| Phase-functioned neural network (Daniel Holden, Taku Komura, Jun Saito) | 2017 | Locomotion controller whose network weights change with the walk phase; navigates uneven terrain from a large capture set |
| Mode-adaptive neural networks (He Zhang, Sebastian Starke, Taku Komura, Jun Saito) | 2018 | The same idea for quadrupeds, which switch between gaits |
| Learned motion matching (Daniel Holden and colleagues, Ubisoft La Forge) | 2020 | Reproduces Chapter 10’s motion-matching search with small networks, cutting memory greatly |
| Skeleton-aware networks for retargeting (Kfir Aberman and colleagues) | 2020 | Retargets between skeletons with different structures, not just proportions |
| Motion diffusion models (for example, Guy Tevet and colleagues’ MDM) | 2022 | Generate motion from a text description or other conditions, the motion equivalent of image generators |

Alongside these, video-based capture uses neural networks to estimate 3D poses from ordinary video (Chapter 9’s markerless systems), and audio-driven face systems generate lip sync and expression from speech.

Used well, generative motion tools are fast blocking and variation tools: a first pass of a crowd’s idle variations, a library of background reactions, a rough of a stunt for previs. Used badly, they produce motion that is plausible on average and specific to nothing: the acting choices from Chapter 3 are exactly what an average of many performances lacks. Treat their output the way you would treat raw capture: as material to select from, edit and direct.

### Machine-learned deformers

Chapter 5 mentioned ML deformers. The workflow is the same in Maya’s ML Deformer and Unreal Engine’s ML Deformer framework:

1. Build or keep the expensive, high-quality deformation (muscle simulation, dense correctives, cloth).
2. Generate thousands of training poses, often random combinations within the joints’ range of motion plus poses from real animation.
3. Compute the expensive result for every pose offline.
4. Train a network to predict the difference between plain skinning and that result from the joint rotations.
5. At runtime, run skinning plus the network, which is far cheaper than the original.

The usual failures are poses outside the training range (a network that never saw an arm raised above the head will guess badly there) and temporal jitter, so include real animation in the training set and test on full shots, not single poses.

### Data, consent and credit

Every learned system depends on motion someone performed or animated. Professional practice is settling around a few principles worth following on any project: use data you have the right to use for that purpose, which for performance capture means contracts that say whether recordings may train models; keep records of where every dataset came from; and credit the performers and animators whose work trained a system. Unions and studios have negotiated terms for digital replicas and training on performances in recent years, and the details differ by country and contract. Check the terms that apply to your project rather than assuming.

### Exercises

1. **Statue or noodle.** Run `simulate` with the hit at 0.5 s for gains (300, 15) without feed-forward and for (20, 2) with inverse dynamics. Compare how far the arm is knocked off course and how quickly it returns. Which would you use for a character bracing behind a shield, and which for a character who is stunned?
2. **Physics-ready keys.** List three things in a keyed animation that make it hard for an active ragdoll to follow, and how you would fix each in the keys.
3. **Dataset plan.** A team wants a learned locomotion controller for a limping character. Write a capture plan: what moves, speeds, turns and transitions would the dataset need, and how would you check its coverage (Chapter 10’s cost report is one way)?

## Chapter 13. Stylised 3D animation

For most of its history, 3D animation chased smooth, physically plausible motion. Since *Spider-Man: Into the Spider-Verse* (Sony Pictures Animation, 2018), studios have embraced the opposite as well: stepped timing, smears, held drawings, painterly rendering and graphic shapes taken from 2D. Films such as *The Mitchells vs. the Machines* (2021), *Puss in Boots: The Last Wish* (2022) and *Teenage Mutant Ninja Turtles: Mutant Mayhem* (2023) each built their own look on these ideas, and games have followed. This chapter covers the techniques and the judgement behind them.

### Ones, twos and mixing them

The first book explained animating on ones (a new pose every frame) and twos (every second frame held). In 2D, twos were partly an economy. In stylised 3D they are a choice: twos make motion feel graphic and handmade, and they sharpen poses because each one is held long enough to read. *Into the Spider-Verse* animated its main character on twos for much of the film and moved him onto ones as he grew in confidence, so the frame rate itself became part of the story.

The practical difficulty is that smooth 3D curves stepped mechanically look like a low frame rate, not like 2D. Two rules make the difference:

1. **Keep the extremes.** Every key pose must land on a held frame. Stepping blindly every second frame can skip the frame where the pose is strongest.
2. **Use ones where motion is fast**, twos (or threes) where it is slow. Fast actions on twos strobe; slow actions on ones lose the graphic feel.

The listing turns a smooth throw (a slow wind-up from frames 1 to 14, a fast throw from 14 to 20, a slow settle to 36) into stepped keys, choosing ones or twos by speed, always keeping the original keys, and flagging frames fast enough to need a smear.

```python
# stepped.py
def step_keys(obj, start, end, fast=0.12, smear=0.3, keep=()):
    """Rebuild obj's keys as held poses: on ones where it moves faster than `fast`
    metres per frame, on twos elsewhere. Frames in `keep` (the extremes) are always keyed."""
    pos = sample(obj, start, end)
    keyed, smears, f = [], [], start
    while f <= end:
        speed = (pos[min(f + 1, end)] - pos[f]).length
        keyed.append(f)
        if speed > smear:
            smears.append(f)
        step = 1 if speed > fast else 2
        if any(f < k < f + step for k in keep):
            step = 1                      # never step over an extreme
        f += step
    # ...remove the old F-curves, key each chosen frame, set CONSTANT interpolation
    return keyed, smears

keyed, smears = step_keys(ball, 1, 36, keep=original)
```

Output (run):

```text
original keys: [1, 14, 20, 36]
keyed frames: [1, 3, 5, 7, 9, 11, 13, 14, 15, 16, 17, 18, 19, 20, 22, 24, 26, 28, 30, 32, 34, 36]
smear candidates: [15, 16, 17, 18]
frame 9 x=-0.268, frame 10 x=-0.268 (held: True)
```

The wind-up and the settle are on twos, the throw is on ones, and frame 14, the extreme of the wind-up, is keyed even though the twos pattern would have skipped from 13 to 15. In the first version of this script, without the `keep` rule, it did exactly that and lost the pose the whole throw depends on. Frames 15 to 18 move more than 30 cm per frame and are flagged for smears.

In production, stepping is usually done on the rig’s controls in the final pass, with each control’s held frames chosen by hand from the script’s suggestion. Cameras usually stay on ones even when characters are on twos; a camera on twos makes the whole frame judder, though some stylised films step the camera deliberately for impact. Effects, crowds and background characters may run at their own rates.

### Smears, multiples and breaking the model

In 2D, very fast motion is drawn as a **smear** (the shape stretched along its path for one frame) or as **multiples** (several copies of a limb in one frame). Both read as speed and avoid strobing. In 3D they are built with rig and modelling tricks:

- **Stretch controls** that pull a limb or the whole body along the path for one or two frames, using the rig’s squash and stretch (Chapter 4).
- **Duplicated geometry** for multiples: copies of the arm, keyed visible for one frame, each at a different position along the arc.
- **Shape keys or lattice deformers** sculpted for a specific frame, often called “breaking the model”: a face pulled into a shape no rig control would make, held for a single frame.
- **Speed lines and painted effects** added in compositing or with Grease Pencil.

Smears are seen for a single frame at full speed, so judge them only in playback. A smear that looks grotesque on a paused frame is usually right.

### Posing for a graphic look

Stylised 3D borrows the 2D animator’s concern with **silhouette** and **line of action** even more strongly than realistic work does. Poses are pushed further, held longer and designed for the camera, with limbs cheated, scaled or bent in ways that would look broken from another angle. Rigs for this style give animators per-shot freedom: bendy limbs, scalable body parts, and controls that deform the character in camera space, so that a hand can be made bigger toward the lens without moving it.

### 2D in 3D: Grease Pencil and line work

Blender’s **Grease Pencil** draws 2D strokes in the 3D scene, with onion skinning, and can be layered over 3D characters or used for whole productions. Uses in stylised 3D include hand-drawn effects (smoke, impact stars, speed lines), drawn facial details and line art, and animated 2D elements that track 3D objects. Blender’s **Line Art** modifier generates stroke outlines from 3D geometry, which can then be drawn over or animated. Other packages and studio pipelines have equivalents; the important idea is that 2D elements are animated with 2D timing (often on twos or threes) even when the 3D under them is on ones.

### Rendering for style

Timing and rendering have to agree. Painterly or comic-book rendering with perfectly smooth motion looks like a filter; stepped motion with photoreal lighting looks like a dropped frame rate. Stylised productions develop the look and the timing together, with test shots that are judged as finished frames: non-photoreal shading (Blender’s EEVEE with shader-to-RGB setups, custom toon shaders), halftone or hatching textures, outlines, and deliberate choices about motion blur (usually none on twos, because blur on held frames looks like a mistake).

### Stylised animation in games

Games that adopt stepped timing must solve a problem films do not have: the game runs at 60 frames per second or more and the player controls the camera. Common solutions are stepping only the character’s animation (the engine samples the clip at 12 or 24 poses per second and holds), keeping the camera and the world smooth, and keeping input response on ones so control does not feel laggy even when the animation is on twos.

### Exercises

1. **Threes.** Add a third rate to `step_keys`: threes where the speed is below 0.03 m per frame. Print the new keyed frames for the same throw.
2. **Smear frames.** For the throw, plan the smear: which frame or frames get it, what shape each takes, and which rig controls or tricks you would use.
3. **A style bible.** Write a one-page style guide for a stylised short: default rate, when to go to ones, camera rate, smear rules, motion blur, and what animators may break on the model.

## Chapter 14. Pipelines: linking, caches, versions and reviews

On a solo short you can keep everything in one file. On a team, animation moves between departments: layout hands shots to animation, animation hands caches to effects, lighting and rendering, and every change upstream has to reach everyone downstream without breaking their work. *Advanced Blender for Game Developers* (chapter 19) covers asset libraries, linking, USD and version control from the asset side. This chapter covers the same machinery from the animator’s chair: how shots are structured, what an animation department delivers, and the habits that keep work from being lost or overwritten.

### How a shot is organised

| Level | Example | What lives there |
| --- | --- | --- |
| Project | the film or game | Global settings, frame rate, colour management, naming rules |
| Sequence | sq010 | Shots that belong to one scene or location |
| Shot | sq010\_sh0040 | One camera cut, with its frame range and handles |
| Task | anim, layout, fx, lighting | One department’s work file and publishes for the shot |
| Asset | the hero character, the cup | Model, rig, materials; linked into many shots, never copied |

Two rules follow. **Assets are linked, not appended**: a shot file references the character’s published rig, so a rig fix reaches every shot. **Frame ranges have handles**: a shot that cuts from frame 1001 to 1096 is animated from about 993 to 1104, so editors can trim and motion blur and simulations have frames on either side. Starting shots at frame 1001 is a common convention because it leaves room for pre-roll without negative frame numbers.

### Linking rigs and animating on overrides

In Blender, a shot links the character collection from the published asset file and creates a **library override** of the rig, which makes the rig’s pose and animation editable in the shot while the mesh, the rig’s construction and the materials stay linked to the asset. When the rigger publishes a fix, the next time the shot opens the override picks it up and the animation stays. Maya’s equivalent is file referencing, with animation stored in the shot as edits on the reference.

What breaks overrides and references is renaming. If the rigger renames a control, every shot keyed on it loses that control’s animation. Studios therefore freeze control names once animation starts, and treat any rename as a migration with a script that moves keys from the old name to the new.

### What animation delivers: caches

Downstream departments do not want your rig. Lighting would have to evaluate it, effects would have to understand it, and a rig change after approval would silently change the approved shot. Animation therefore delivers **caches**: the evaluated result, baked per frame.

- **Alembic** stores baked geometry: every vertex position on every frame (or transforms for rigid objects). It is simple, universal, and large.
- **USD** (Universal Scene Description, open-sourced by Pixar in 2016) is a scene format and a system for layering edits from many departments. It can store baked points like Alembic, but it can also store skeletons, skinning and blend-shape animation compactly (the UsdSkel schema) and combine layers from layout, animation and effects without anyone overwriting anyone else’s work.

The listing exports a squashing, moving sphere (deformation from an animated shape key, plus a transform) to both formats, reads each back and compares it with the original scene.

```python
# caches.py
import bpy, os
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.5, location=(0, 0, 1))
ball = bpy.context.active_object
ball.shape_key_add(name="Basis"); sq = ball.shape_key_add(name="squash")
for v in sq.data:
    v.co.z = 1 + (v.co.z - 1) * 0.6; v.co.x *= 1.25; v.co.y *= 1.25
for f, val in ((1, 0.0), (12, 1.0), (24, 0.0)):
    sq.value = val; sq.keyframe_insert("value", frame=f)
ball.location = (0, 0, 1); ball.keyframe_insert("location", frame=1)
ball.location = (2, 0, 1); ball.keyframe_insert("location", frame=24)

ref = scene_verts(ball, 12)                     # evaluated vertices in world space
bpy.ops.wm.alembic_export(filepath=abc, start=1, end=24, selected=False)
bpy.ops.wm.usd_export(filepath=usd, export_animation=True)
# ...import each file back, evaluate the imported mesh at frame 12, compare with ref
```

Output (run):

```text
ball.abc: 702 KB
ball.usdc: 28 KB
Alembic: 482 vertices, max difference at frame 12: 0.000 mm
USD: 482 vertices, max difference at frame 12: 0.000 mm
```

Both caches reproduce the scene exactly, but they did it differently, which the file sizes give away. The Alembic file baked all 482 vertex positions on all 24 frames. The USD exporter wrote the shape key as a blend shape with an animated weight, plus the transform; reading it back into Blender produced a mesh with the squash shape key, driven through an armature object the importer creates for UsdSkel data. The USD file is 25 times smaller and still editable, but it also needs the reading program to understand UsdSkel. Choose per destination: baked points for effects and renderers that want plain geometry, skeletal USD for engines and pipelines that will keep evaluating it.

Cache checklist before delivering a shot:

1. Bake with the handles (the full frame range plus margin).
2. Include only what downstream needs: the render mesh, not the rig’s control shapes or proxy meshes.
3. Keep names and hierarchy stable between versions so lighting’s material assignments survive.
4. Check the cache, not the rig: open it in a clean file, play it, and compare a few frames with the playblast.

### Versions and publishes

Two habits prevent almost all lost work. **Never overwrite: always save a new version.** And **separate work files from publishes**: a work file is yours and changes constantly; a publish is a frozen version that other departments may use, which nobody ever changes again.

```python
# versions.py (core)
PATTERN = re.compile(r"^(?P<shot>sq\d{3}_sh\d{4})_(?P<task>anim|layout|fx)_v(?P<ver>\d{3})\.blend$")

def next_version(folder, shot, task):
    vers = [int(m["ver"]) for p in folder.iterdir()
            if (m := PATTERN.match(p.name)) and m["shot"] == shot and m["task"] == task]
    return max(vers, default=0) + 1

def publish(work_file, publish_root, note):
    """Copy a work version to an immutable publish and record it in a manifest."""
    m = PATTERN.match(work_file.name)
    pub_dir = publish_root / m["shot"] / m["task"]; pub_dir.mkdir(parents=True, exist_ok=True)
    target = pub_dir / work_file.name
    if target.exists():
        raise FileExistsError(f"{target.name} is already published; publishes are never overwritten")
    data = work_file.read_bytes(); target.write_bytes(data)
    # ...append file name, version, a hash of the contents, the note and the time to manifest.json
```

Output (run, in a temporary folder):

```text
saved sq010_sh0040_anim_v001.blend
saved sq010_sh0040_anim_v002.blend
saved sq010_sh0040_anim_v003.blend
published sq010_sh0040/anim/sq010_sh0040_anim_v003.blend 8657511f7f0c blocking approved by director
refused: sq010_sh0040_anim_v003.blend is already published; publishes are never overwritten
next work version: 4
```

The manifest’s content hash lets anyone confirm later that the file lighting rendered is the file the director approved. In a real pipeline these functions are part of the production tracker’s tools rather than hand-written scripts, but the rules are the same everywhere.

For version control of the files themselves, film studios mostly rely on these versioned folders and a tracker; game studios usually put animation in the same version control as the game (Perforce Helix Core is common for large binary files; Git with Git LFS is common for smaller teams). Either way, binary scene files cannot be merged, so the tool must support **locking**: one animator checks a shot out, everyone else sees it is taken.

### Reviews and notes

Animation is reviewed in **dailies**: the supervisor and director watch the day’s playblasts together, and each shot gets notes. The tools around this vary (Autodesk Flow Production Tracking, formerly ShotGrid; ftrack; the open-source Kitsu, which Blender Studio uses with a Blender add-on; SyncSketch for drawn-over notes), but good practice does not:

- **Playblast with a slate**: shot name, version, frame number, date and the artist burned into the frame, so a note always refers to a specific version and frame.
- **Review at full speed with sound first**, then step through for specifics.
- **Notes as tasks**: each note is a checkbox on the shot, so nothing is lost between dailies.
- **Show the reference** alongside the shot when the note is about mechanics.

Chapter 15 covers giving notes as a lead.

### Rendering farms and frame budgets

Animation rarely renders its own frames, but animators should know the budget their shots imply. A 4-second shot at 24 fps is 96 frames; at 20 minutes per frame on one machine that is 32 hours, which is why studios render on farms. Blender’s open-source **Flamenco** manages renders across many machines; commercial farm managers do the same for other packages. For animation, the useful habit is to request test renders of a few frames (first, last, and the fastest motion for motion blur) before a full render.

### Exercises

1. **Handles.** A shot is cut from 1001 to 1072 with 8-frame handles. What range do you animate and cache, and how many frames is that?
2. **Format choice.** For each destination, choose Alembic or skeletal USD and give the reason: an effects artist adding dust to footsteps; a game engine importing a cinematic; a renderer that only reads geometry; a lighting team that may receive animation updates for a week.
3. **Rename migration.** A rigger renames the control `hand_ik.L` to `IK_hand.L` after 40 shots are animated. Outline a script that moves the animation in every shot file, and the checks it should run before saving.

## Chapter 15. Previs, layout and animation supervision

Senior animators spend more and more of their time on decisions before and around the animation: what the shot should be, how it is staged and cut, who animates it, how long it will take, and whether it is working. This chapter covers previsualisation and layout, then the craft of leading: casting shots, estimating, giving notes and running reviews.

### The visualisation family

| Stage | When | What it answers |
| --- | --- | --- |
| Pitchvis | Before a project is approved | Can this idea sell? A short, polished sequence to win funding |
| Previs | Pre-production | How is the sequence staged and cut? Rough 3D animation with real lenses and timing |
| Techvis | Before shooting or building | Can it be done? Exact camera positions, crane moves, set sizes and speeds taken from the previs |
| Stuntvis | Before action shoots | How does the stunt or fight play, and is it safe? Often built from capture of the stunt team |
| Postvis | After shooting live action | Rough effects and characters added to the footage so the editor can cut |
| Layout | Production, before animation | Final cameras, set dressing and character blocking positions for each shot |

Previs is animation for the edit, not for the audience. Characters may slide, cameras may pass through walls, and nobody polishes anything, because previs exists to find the best version of the sequence quickly and cheaply. The animator’s skills that matter most here are staging, timing for the cut, and knowing lenses (the first book’s chapter on cameras). Speed matters more than finish: a previs artist who delivers five versions of a sequence in a day is more useful than one who delivers one beautiful version.

### Layout

Layout turns approved story reels or previs into the starting file for every shot: the final camera, its lens and its moves; the set dressed as it will be rendered; and the characters placed in their starting positions, often with rough blocking for their path through the shot. Layout also owns **continuity**: screen direction across cuts, eye lines that match between shot and reverse shot, and props that stay where they were left.

For animators, the layout file is a contract. Changing the camera after layout ripples into lighting and effects, so if the camera needs to change for the performance to work, raise it with layout and the supervisor rather than moving it yourself. Many pipelines lock the layout camera and give animators a separate camera for working views.

### Virtual production and virtual cameras

A **virtual camera** is a tracked device (a tablet, a rig with handles, sometimes a phone) whose position drives the 3D camera, so a director or camera operator can film inside the 3D scene with real handheld motion. It is used in previs, in layout and on stages with LED walls where the 3D environment is rendered in real time behind live actors. For animators, virtual cameras change the order of work: the performance may be captured first and the camera found afterward by filming the captured scene, which means animation must work from many angles until the camera is chosen.

### The approval gates

Productions approve animation in stages so that expensive work is never done on an unapproved idea. Names vary, but the gates look like this:

1. **Reference and thumbnails**: the plan for the performance. The cheapest stage to change the idea.
2. **Blocking**: key poses with stepped timing. Approves the acting choices, staging and timing.
3. **Blocking plus** (or splined blocking): breakdowns added, still stepped or roughly splined. Approves the rhythm.
4. **Spline / first pass**: full motion. Approves the mechanics.
5. **Polish / final**: overlap, arcs, contacts, faces, fingers. Approved for lighting.

The lead’s job is to make sure that big notes are given at the early gates. A note at polish that changes the acting choice throws away most of the shot’s cost.

### Casting shots

Supervisors cast shots to animators as a director casts actors. The considerations:

- **Strengths**: one animator is superb at subtle facial acting, another at action and creatures.
- **Continuity of character**: one animator handling a character across a sequence keeps the performance consistent.
- **Growth**: give developing animators one shot slightly beyond their comfort zone, with support, rather than only shots they can already do.
- **Load**: spread the hardest shots so no one person holds the schedule’s critical path.

### Estimating

Animation is scheduled in finished seconds per animator per week. The rate depends enormously on the medium, the style and the shot’s difficulty, so every studio sets its own from past projects; treat any number you hear as specific to the place that quoted it. The structure of an estimate, though, is the same everywhere: shots with lengths and a difficulty grade, a rate per grade, and contingency for notes and changes.

```python
# estimate.py
FPS = 24
# shot, frames, difficulty (1 = simple, 2 = acting, 3 = complex multi-character or creature)
shots = [("sq010_sh0010", 96, 1), ("sq010_sh0020", 168, 2), ("sq010_sh0030", 72, 3),
         ("sq020_sh0010", 240, 2), ("sq020_sh0020", 120, 3), ("sq020_sh0030", 48, 1)]
RATE = {1: 6.0, 2: 3.5, 3: 2.0}     # finished seconds per animator-week (set per project)
CONTINGENCY = 0.2                    # notes, retakes and changes

total_s = sum(f for _, f, _ in shots) / FPS
weeks = sum(f / FPS / RATE[d] for _, f, d in shots) * (1 + CONTINGENCY)
print(f"{len(shots)} shots, {total_s:.1f} s of animation")
print(f"estimate: {weeks:.1f} animator-weeks including {CONTINGENCY:.0%} contingency")
for team in (2, 3, 4):
    print(f"  {team} animators: about {weeks / team:.1f} weeks")
```

Output (run):

```text
6 shots, 31.0 s of animation
estimate: 11.8 animator-weeks including 20% contingency
  2 animators: about 5.9 weeks
  3 animators: about 3.9 weeks
  4 animators: about 3.0 weeks
```

The rates in the listing are placeholders to show the method, not industry figures. Two cautions apply to any estimate. Adding animators does not divide time perfectly: each extra person adds reviews, handovers and consistency work, so four animators rarely finish in exactly a quarter of the time. And the last 10 percent of a show (final notes, fixes after lighting, retakes after an edit change) consistently takes longer than planned, which is what contingency is for.

### Giving notes

A lead’s notes decide whether a team improves or burns out. Notes that work:

1. **Story first.** Start with whether the shot does its job in the sequence. Mechanics come after.
2. **What and why, not how.** “The hesitation before she answers is getting lost; it’s the most important beat” lets the animator solve it. “Add 6 frames at 40” teaches nothing and may not be the best fix.
3. **Prioritise.** Mark the one or two notes that must be addressed for the next review. A list of twenty equal notes paralyses.
4. **Be specific.** Frame numbers, which control, which body part. Draw over the frame when you can.
5. **Say what works.** Animators need to know what to protect while they change the rest.
6. **Match the gate.** Do not give polish notes on blocking. They waste the animator’s time and hide the notes that matter now.

When notes come from a director, translate them before passing them on. A director’s “it feels weird” is a symptom; the lead’s job is to diagnose it (“the weight shift arrives before the push, so the push has no effort”) and give the animator something actionable.

### Running dailies

- Start on time, keep a running order, and give each shot a time budget.
- Play each shot at full speed with sound twice before anyone speaks.
- One person gives the notes; others add only what is new.
- Record notes against the shot and version immediately (Chapter 14).
- Protect the room: critique the work, not the person. Developing animators learn more from good dailies than from anything else in a studio.

### Exercises

1. **Your own rates.** Time yourself on three short shots of different difficulty, from reference to polish. Work out your own seconds per week per difficulty grade and run the estimate above with your numbers.
2. **Rewrite the notes.** Rewrite these notes so they follow the rules above: “Make it better”; “Move the hand up 10 cm on frame 52”; “It looks robotic”; “I don’t like the ending”.
3. **Previs sprint.** In two hours, previs a 20-second chase through a room with three camera setups. Then do a second version with a different cut. Which version tells the story better, and why?

## Chapter 16. Specialising: careers in feature, games and technical animation

The first book’s last chapter covered reels and getting a first job. A few years in, most animators specialise, and the specialism shapes what to learn next, what goes on a reel and which studios to approach. This chapter maps the main paths, what each one values, and how to show it.

### The main paths

| Path | Day-to-day work | What studios look for |
| --- | --- | --- |
| Feature and series character animator | Acting shots for film and television, usually from approved layout, often stylised | Acting and subtle performance, appeal, polish, taking notes well |
| Game animator | Locomotion sets, combat moves, interactions, cinematics; working in the engine | Readable, responsive motion; loops and transitions that hold up from any angle; engine skills |
| Cinematic animator (games) | Story scenes, often from performance capture | Capture editing, acting, cameras, facial cleanup |
| Technical animator | The bridge between animation and engineering: rigs for the engine, animation systems, tools, retargeting, pipelines | Rigging, Python, engine animation systems (Chapter 10), problem solving, communication |
| Rigging artist (character TD) | Building rigs, deformation, facial systems | Clean deformation in range-of-motion tests, rigs animators like, scripting |
| Motion capture specialist | Running sessions, solving, cleanup, retargeting | Capture pipeline knowledge, fast and careful data editing, working with performers |
| Previs and layout artist | Staging and cutting sequences quickly | Cinematography, fast blocking, editorial sense |
| Creature and VFX animator | Animals, monsters and characters integrated with live action | Body mechanics of real animals, weight, matching live-action plates |

The lines blur in small studios, where one person may animate, rig and script. In large studios the roles are distinct and the hiring is specialised, so a reel aimed at everyone usually lands with no one.

### What goes on a specialised reel

- **Feature and series**: two or three acting shots with dialogue, at least one with two characters, plus one strong body-mechanics shot. Quality over quantity: one minute is plenty.
- **Games**: a locomotion set (idle, start, loop, turns, stop) shown in an engine or in a turntable view so loops and transitions are visible; a combat set showing anticipation and readable hits; one cinematic or interaction. Show the player view as well as the polished angle.
- **Technical animation**: short videos of systems working (a foot-placement setup on stairs, a retargeting tool, an IK rig in an engine), each with a one-line explanation of the problem and your solution, plus links to code or a breakdown. Chapters 9 to 11 of this book are a starting list.
- **Rigging**: range-of-motion videos of your rigs with the mesh, especially shoulders, hips and faces; the control layout; and a short animation by you or a collaborator showing the rig in use.
- **Creature**: real-animal locomotion (Chapter 2) and weight, ideally integrated into filmed footage.

For every path: put the best work first, label what you did on any shared shot, keep the reel short, and include a shot breakdown page with reference, blocking and final for at least one piece.

### Animation tests

Many studios set a test: a short shot with a given rig and audio, or a technical task. Treat it as a real shot at the earliest gates. Spend the first part of the time on reference and planning, send the blocking if the studio allows questions, and finish fewer things to a higher standard rather than everything roughly. For technical tests, explain your reasoning in the submission; the explanation is often what is being assessed.

### Keeping up

The field changes quickly at the technical end (Chapters 10 and 12 describe techniques that were research a decade ago) and slowly at the artistic end (the principles in the first book’s Chapter 1 are nearly a century old). A balanced habit:

- **Weekly**: animate something small for yourself, from reference. A five-second exercise keeps skills sharp in a way production work does not always do.
- **Monthly**: study one great shot frame by frame and write down what the animator chose. Monthly competitions such as the 11 Second Club give a deadline and feedback.
- **Yearly**: learn one technical skill properly (a new engine’s animation system, a rigging technique, a scripting library) and one artistic one (a style, a creature type, acting training).
- **Conference talks**: the GDC Vault and SIGGRAPH courses publish many talks on animation systems and production; studios’ technical papers and blogs explain how specific films and games were made.

### Working well with other departments

The animators who become leads are rarely only the most skilled. They are the ones other departments like working with: they file clear bug reports on rigs (what, where, which frame, which version, expected versus actual), they deliver caches that work the first time, they respect locked layout and naming, and they raise problems early instead of fixing them silently downstream. Those habits cost nothing and are noticed quickly.

### Exercises

1. **Choose a path.** Pick the path that interests you most and list, from this book and the first one, the five chapters most relevant to it. Plan one reel piece for each.
2. **Bug report.** Write a rig bug report for this problem: when the IK arm is switched to FK on frame 40, the hand jumps 3 cm. Include everything a rigger needs to reproduce it.
3. **Breakdown page.** For one of your shots, make a breakdown page with reference, thumbnails, blocking and final, and a three-sentence description of the main choice you made.

## Appendix A. Exercise solutions

Numbers marked (run) come from running the book’s listings with the change described. Open-ended exercises have model answers; yours may differ and still be right.

### Chapter 1

1. **Shoulder order.** Sampling a shoulder that swings 70 degrees in X, raises 50 in Y and twists 20 in Z, and testing all six orders (run): XYZ 50.0, XZY 19.5, YXZ 68.8, YZX 51.0, ZXY 74.5, ZYX 50.5 degrees worst middle angle. Choose **XZY**: the twist, the smallest motion, sits in the middle and never comes within 70 degrees of lock. Note that YZX also has Z in the middle but measures 51 degrees, because the outer axes interact with how the motion was performed; this is why the chapter says to measure.
2. **Spin.** A 200 degree turn between samples is closer to −160 degrees than to +200, so the filter reads it as a 160 degree turn the other way and the wheel appears to spin backwards. Bake or key more often (any interval under 180 degrees of rotation, and well under it for safety), or key spinning parts with Euler curves that are allowed to exceed 360.
3. **Fix the arc.** Moving the frame 13 key to (0.57, 0, 0.93) puts it back on the arc (run): no frame is flagged, the largest turn falls below 7 degrees, and the spacing now decreases smoothly from 7.7 cm per frame around frame 8 to 5.2 cm at frame 18, instead of dipping and jumping around the bad key.

### Chapter 2

1. **Canter** (run): three beats, RH first, then LH and RF together, then LF, with one column of flight (column 23) after the leading fore leaves the ground.
2. **Pony and giant** (run, Fr = 0.25): the pony’s cycle is 0.92 s, about 22 frames; the 4 m robot dog’s is 1.94 s, about 46 to 47 frames.
3. **Tripod**: L1, R2 and L3 at phase 0; R1, L2 and R3 at phase 0.5; duty factor 0.55 (run). Each half of the cycle has a short overlap where all six feet are down, so the insect is never unsupported.

### Chapter 3

1. **Beats.** Model answer. Objective A, *to make him feel guilty*: beat 1 is wounded (“I said I’d be there”), beat 2 turns to accusation (“didn’t I?”); operative word **said**. Objective B, *to reassure her*: one warm beat with a small smile; operative word **there**.
2. **Status swap.** Model answer: at frame 140 of 240 the junior colleague stops fidgeting and holds eye contact; the manager breaks the gaze first and touches their collar; the staging shifts as the junior steps forward into the light.
3. **Anxious planner** (run): the anxious version adds thinking darts 6 frames before each look (frames 6 and 144) and idle blinks at frames 72, 190 and 258, so no gap without a lid or eye event exceeds 3 seconds.

### Chapter 4

1. **Head space** (run, head 0.45 m above the chest and nodding forward): without compensation the hand jumps 52.6 cm at frame 30; with L = P⁻¹ · W computed from the head’s matrix at frame 30 it moves 0.00 cm.
2. **Two twist bones.** If the hand or wrist bone itself carries the full twist, shares of 1/3 and 2/3 give even steps along the forearm (0, 1/3, 2/3, 1). Shares of 0.5 and 1.0 put two bones at the wrist end with the same twist and leave the elbow half untwisted.
3. **Volume.** Width and depth scale by 1/√1.6 = 0.79. With half the thinning, scale by 1.6^−0.25 = 0.89 (or 0.895 if the rig blends the scale linearly between 1 and 0.79).

### Chapter 5

1. **Quarter loss.** cos(θ/2) = 0.75 gives θ = 82.8 degrees.
2. **Earlier fix** (run, with a sample at (45, 0) set to 0.25): the elbow fix is 0.18 at 30 degrees, 0.25 at 45 and 0.32 at 60, close to a straight line.
3. **Blend map.** Model answer: twist bones in the forearm and upper arm (and the thigh if the legs twist), where the problem is twist; correctives at the shoulder raised, elbow and knee fully bent, wrist bent back and hip in a deep squat, where the problem is volume at a bend and twist bones cannot help.

### Chapter 6

1. **Combination weight.** 0.8 × 0.5 = 0.4. If the jaw closes, the combination falls to 0 even though the smile stays at 0.8.
2. **Hold closures** (run): the first B now holds for two frames, so the AH moves from frame 4 to 5; every other key is unchanged because the other closures were already long enough.
3. **Different character.** Apply the extra opening to the jaw values of open vowels only, through a remapping curve in the SHAPES table or a step after `lipsync`, not as a global multiply. Multiplying every jaw value would also open the F and V shape (0.1 to 0.15) and the N and S shapes, which must stay nearly closed to read.

### Chapter 7

1. **Critical** (run, f = 2 Hz at 24 fps): ζ = 0.66 gives a peak of 1.0076, the first value under 1.01 (0.64 gives 1.0142). In theory a continuous system at ζ = 0.66 overshoots by about 6 percent and only gets below 1 percent near ζ = 0.83; at 240 fps the simulation agrees (1.058 at ζ = 0.66). At 24 fps the integration step adds damping of its own. The practical lesson: tune followers at the frame rate they will run at, and expect a little more bounce at higher frame rates.
2. **Cascade** (run): link 1 peaks at 1.20 at 0.167 s, link 2 at 1.31 at 0.292 s, link 3 at 1.42 at 0.458 s. Each link adds about 0.13 to 0.17 s of delay, and the overshoot grows toward the tip, which is the travelling wave you want in a tail.
3. **Cape plan.** Model answer: 40-frame pre-roll from the rest pose; pins at the neck and shoulders; a three-bone guide rig in the cape keyed by the animator for the turn; collision capsules on the torso, arms and legs; a wind gust keyed on the stop; blend to the keyed guide over 8 frames for the turn to camera, back to sim afterward.

### Chapter 8

1. **Back to the table** (run): with a third Child Of targeting the table and its inverse set at frame 48 from T⁻¹ · W · B⁻¹, the cup moves 0.00 cm at the put-down and stays at the same world position on every frame from 48 to 60 while hand B moves away. (In a real shot, animate the hand down to the table surface first.)
2. **Return trip.** The `in_A` inverse was set for hand A’s pose at frame 1; at frame 60 hand A is elsewhere, so switching back makes the cup jump. Fix it by adding a second constraint for hand A with its own inverse, or by not using inverse matrices at all and keying the prop’s local transform at each switch instead (inverse matrices cannot be animated).
3. **A punch.** Model answer at 24 fps: wind-up 1 to 12 with a hold from 9 to 12; strike 13 to 15; contact on 16; reaction travels head 16 to 18, shoulders 17 to 20, hips 18 to 22; stagger steps 22 to 30; recovery 30 to 36 with a settle.

### Chapter 9

1. **Thresholds** (run, `h_on=0.082`): the contacts break into fragments, (15, 21), (23, 34), (62, 68) and (81, 88), and at 0.080 none are found. The planted foot sits at 0.08 m with 2 mm of noise, so a threshold that close to the planted height flickers. Leave a margin of several times the noise.
2. **Short legs.** 2.8 × 0.55 / 0.92 = 1.67 m. Also scale the hip height by the same ratio, keep the timing, and pin the feet with IK to the source’s contact frames so each step lands where the shorter stride puts it.
3. **Heel and toe.** In a walk the heel lifts before the toe. Locking only the ankle holds the heel down while the toe should be pivoting, so the foot rolls about the wrong point and the toe slides. Detect heel and toe contacts separately (each with its own low-and-slow test), lock the toe through toe-off and let the foot roll about it.

### Chapter 10

1. **Arm IK** (run): elbow at (0.244, 0, −0.175); bone lengths measure exactly 0.30 and 0.27 m; the hand reaches (0.45, 0, 0).
2. **Blend time** (run, 0.15 s): frames 7 to 12 read 36.87, 36.10, 23.69, 13.78, 10.30 and 10.00 degrees, so the arm settles at frame 12. The shorter blend removes the one-frame continuation seen with 0.3 s and drops faster, which reads as snappier but slightly harder.
3. **Fill the gap** (run, with a 2.5 m/s jog and a 0.6 rad/s gentle turn added): the jog query now finds the jog at cost 0.00 and the gentle turn finds the gentle-turn take at 0.14. The other costs move slightly (the run to 0.28, the left turn to 1.15) because adding data changes the normalisation.

### Chapter 11

1. **Opposite-frame mirror.** Read the left bones’ values at frame f (by evaluating their F-curves, or by setting the frame and reading the pose), mirror them with the chapter’s formulas and key the right bones at f + n, wrapping around the cycle length. Test by checking that the right foot’s world path at frames 13 to 24 mirrors the left foot’s path at frames 1 to 12.
2. **Rounding rule** (run): rounding halves away from the pivot moves the key on 13 to 12 instead of 11.
3. **Symmetry check** (run): comparing each `.L` bone’s head, tail and roll with its `.R` partner reports nothing on the symmetrised rig; after setting `upper_arm.R`’s roll to 0 it reports `upper_arm.L: roll 0.300 vs 0.000`.

### Chapter 12

1. **Statue or noodle** (run, difference between hit and unhit angles at 0.6, 0.7, 0.8, 1.0, 1.2 and 1.4 s): stiff gains (300, 15): −2.1, 0.2, 0, 0, 0, 0 degrees; soft gains with inverse dynamics: −33.0, −37.2, −24.3, 5.7, 9.1, 0 degrees. Use the stiff setting for a character bracing behind a shield and the soft one for a stunned character.
2. **Physics-ready keys.** Model answer: sudden velocity changes with no anticipation (add ease or anticipation); poses that are off balance with nothing to support them (move the centre of mass over the feet or add a contact); limbs held at full extension for long holds (bend them slightly, add strain).
3. **Dataset plan.** Model answer: limping walk at three speeds, starts and stops, turns of 45, 90 and 180 degrees each way, a limping jog, stairs up and down, transitions into and out of idle, and a long free-roaming take for motion-matching coverage. Check coverage by logging high-cost queries in a playtest.

### Chapter 13

1. **Threes** (run): keyed frames 1, 4, 6, 8, 10, 12, 13, 14, 15, 16, 17, 18, 19, 20, 22, 24, 26, 29, 32, 35, 36. The slowest parts at the very start and the end of the settle are now on threes.
2. **Smear frames.** Model answer: one smear at frame 16, the fastest frame, with the arm stretched along the arc from the frame 15 to the frame 17 position, built with the arm’s stretch control and a one-frame shape key on the hand; possibly a lighter one at 17.
3. **A style bible.** Open-ended: the key decisions are the default rate (twos), the speed at which characters go to ones, the camera rate (ones), when smears are used, no motion blur on held frames, and which parts of the model animators may break and for how many frames.

### Chapter 14

1. **Handles.** Animate and cache 993 to 1080: 88 frames.
2. **Format choice.** Dust from footsteps: Alembic (the effects artist needs the geometry and its contact with the ground). Game cinematic: skeletal USD, or the engine’s native skeletal format, because the engine evaluates skeletons. Geometry-only renderer: Alembic. Lighting with updates for a week: USD layers, so new animation versions replace the animation layer without disturbing lighting’s own work (Alembic with strictly stable names also works).
3. **Rename migration.** Model answer: for each shot file, open it, find every F-curve whose data path names `hand_ik.L`, rewrite the path to `IK_hand.L`, then check that the new path resolves on the rig, that the number of keyed channels before and after is equal, and that the control’s world position on a few frames matches a playblast or cache from before the change; save as a new version, never over the old one, and log the result.

### Chapters 15 and 16

These exercises are personal or open-ended. For Chapter 15’s second exercise, model rewrites: “The reaction in the middle reads as surprised, but the scene needs her to be hurt”; “The reach falls short of the shelf by a few centimetres on frame 52, so the grab doesn’t read”; “The head and chest start and stop together; offset the head a few frames so the turn leads with the eyes”; “The ending holds too long after the line; the scene wants to cut on her look”.

## Appendix B. Mathematics reference

The formulas used in this book, in one place, with the helper code the listings share.

### Quaternions

A unit quaternion q = (w, x, y, z) represents a rotation by angle θ about a unit axis a as w = cos(θ/2) and (x, y, z) = sin(θ/2) · a. q and −q are the same rotation. Rotations combine by multiplication (q₂ · q₁ applies q₁ first), the inverse of a unit quaternion is its conjugate (w, −x, −y, −z), and a vector v is rotated by q · (0, v) · q⁻¹.

```python
import numpy as np

def quat_from_axis_angle(axis, deg):
    axis = np.asarray(axis, float); axis /= np.linalg.norm(axis)
    h = np.radians(deg) / 2
    return np.array([np.cos(h), *(np.sin(h) * axis)])

def qmul(a, b):
    w1, x1, y1, z1 = a; w2, x2, y2, z2 = b
    return np.array([w1*w2 - x1*x2 - y1*y2 - z1*z2,
                     w1*x2 + x1*w2 + y1*z2 - z1*y2,
                     w1*y2 - x1*z2 + y1*w2 + z1*x2,
                     w1*z2 + x1*y2 - y1*x2 + z1*w2])

def qconj(q):
    return q * np.array([1, -1, -1, -1])

def qrot(q, v):
    return qmul(qmul(q, np.array([0, *v])), qconj(q))[1:]

def slerp(a, b, t):
    """Shortest-path spherical interpolation between unit quaternions."""
    d = np.dot(a, b)
    if d < 0: b, d = -b, -d                 # take the short way round
    if d > 0.9995:                          # nearly equal: normalised lerp
        q = a + t * (b - a); return q / np.linalg.norm(q)
    th = np.arccos(d)
    return (np.sin((1 - t) * th) * a + np.sin(t * th) * b) / np.sin(th)
```

**Swing-twist** (Chapter 4): with bone axis a, the twist is the normalised quaternion (w, (v · a) a), where v is q’s vector part, and swing = q · twist⁻¹.

### Euler angles

An XYZ Euler rotation is R = Rz · Ry · Rx (X applied first). Gimbal lock occurs when the middle angle reaches ±90 degrees. Each triple (x, y, z) has the equivalent twin (x + 180, 180 − y, z + 180), and any angle plus 360 degrees is equivalent, which is what the Euler filter exploits (Chapter 1).

### Cubic Bezier segments

A keyframe segment from key P₀ to key P₃ with handles P₁ and P₂ is the cubic Bezier curve:

```latex
B(s) = (1-s)^3 P_0 + 3(1-s)^2 s\, P_1 + 3(1-s) s^2 P_2 + s^3 P_3, \quad 0 \le s \le 1
```

Each point is (frame, value), so the software first solves for the s that gives the current frame, then reads the value. Handle length sets how long the curve keeps the handle’s slope.

### Springs and second-order followers

From Chapter 7, with input x, output y, frequency f, damping ζ and initial response r:

```latex
y + k_1 \dot{y} + k_2 \ddot{y} = x + k_3 \dot{x}, \qquad k_1 = \frac{\zeta}{\pi f},\; k_2 = \frac{1}{(2\pi f)^2},\; k_3 = \frac{r\,\zeta}{2\pi f}
```

For a step input with r = 0 and ζ < 1, the overshoot is exp(−πζ / √(1 − ζ²)) of the step: 25 percent at ζ = 0.4, about 5 percent at 0.7, and under 1 percent from about 0.83.

### Two-bone IK

From Chapter 10, with bone lengths l₁ and l₂ and root-to-target distance d (clamped to l₁ + l₂), the angle at the root between the target line and the first bone, and the interior angle at the middle joint, are:

```latex
\alpha = \arccos\frac{l_1^2 + d^2 - l_2^2}{2 l_1 d}, \qquad \beta = \arccos\frac{l_1^2 + l_2^2 - d^2}{2 l_1 l_2}
```

Soft IK replaces d near full reach R with dₛ + (R − dₛ)(1 − e^(−(d − dₛ)/(R − dₛ))), where dₛ is the distance at which softening starts.

### Skinning

Linear blend skinning: v′ = Σ wᵢ Mᵢ v. A 50/50 vertex at a joint twisted by θ keeps cos(θ/2) of its radius. Dual quaternion skinning blends dual quaternions q̂ᵢ = qᵢ + ε ½ tᵢ qᵢ (with all qᵢ in the same hemisphere), normalises by the real part’s length and applies the resulting rigid transform.

### Radial basis functions

For sample poses pⱼ with chosen outputs yⱼ and kernel φ (Chapter 5 uses a Gaussian, φ(r) = exp(−(εr)²)), solve A W = Y with Aⱼₖ = φ(‖pⱼ − pₖ‖); the output for any pose p is Σ Wⱼ φ(‖p − pⱼ‖). Normalise each pose axis first.

### Gait scaling

Froude number Fr = v² / (g h), with h the hip height. Alexander’s approximation for relative stride length is stride / h ≈ 2.3 Fr^0.3, and most walkers change gait near Fr = 0.5 (Chapter 2).

### Inertialisation

The offset x(t) decays from x₀ with velocity v₀ to zero at t₁ with zero velocity and acceleration, with a₀ = (−8v₀t₁ − 20x₀)/t₁² and the quintic coefficients given in Chapter 10’s listing.

### Space switching

To keep world matrix W when moving to a parent space whose world matrix is P, key the local matrix L = P⁻¹ · W. For a Blender Child Of constraint with target matrix T and the object’s own basis matrix B, the inverse matrix that keeps W is T⁻¹ · W · B⁻¹ (Chapters 4 and 8).

## Appendix C. Glossary

| Term | Meaning |
| --- | --- |
| Action unit (AU) | One facial muscle movement in FACS, such as AU12 lip corner puller |
| Active ragdoll | A physically simulated character whose joints are driven by motors toward an animation |
| Additive animation | A clip stored as a difference from a reference pose, added on top of other animation |
| Calibration (capture) | Measuring an actor’s proportions and marker or sensor offsets so the solve fits |
| Channelbag | In Blender 4.4 and later, the set of F-curves for one slot of a slotted action |
| Coarticulation | Neighbouring speech sounds changing each other’s mouth shapes, such as rounding before OO |
| Combination shape | A corrective shape key weighted by the product of two or more base shapes |
| Compensation | Keying new local values at a space switch so a control does not move in the world |
| Critical damping | The damping at which a spring reaches its target fastest without overshooting |
| Digitigrade / unguligrade / plantigrade | Walking on the toes / on hoof tips / flat-footed |
| Dual quaternion skinning | Skinning that blends rigid transforms instead of positions, preserving volume at twisting joints |
| Duty factor | The fraction of a gait cycle that a foot is on the ground |
| Euler filter | A pass that chooses, per frame, the Euler spelling closest to the previous frame to remove flips |
| FABRIK | Forward and backward reaching IK, an iterative solver for chains |
| Forced aligner | A tool that finds when each phoneme occurs in recorded speech |
| Froude number | v² / (g h); animals of different sizes move alike at equal values |
| Gimbal lock | Loss of one rotational degree of freedom when an Euler middle angle reaches 90 degrees |
| Inertialisation | A transition that switches clips at once and decays the pose difference to zero |
| Inverse dynamics | Computing the torques needed to produce a given motion; used as feed-forward for physics characters |
| Library override | In Blender, an editable local copy of parts of a linked asset, such as a rig’s pose and animation |
| Motion matching | Choosing animation at runtime by searching a motion database for the best-matching frame |
| PD controller | A motor whose torque is proportional to the angle error and the velocity error |
| Pose-space deformation | Correctives sculpted at sample poses and interpolated between them |
| Publish | A frozen version of a work file that other departments may use, never changed again |
| Retarget pose | A matching pose on two skeletons used to compute per-bone offsets for retargeting |
| Saccade | A rapid jump of the eyes between fixation points |
| Slotted action | Blender’s action format in which one action holds animation for several data blocks in slots |
| Soft IK | IK that eases toward full extension to avoid the knee or elbow snapping straight |
| Space switching | Changing what a control moves with (world, chest, head) during a shot |
| Spline IK | A bone chain fitted to a curve controlled by a few handles |
| Swing-twist decomposition | Splitting a rotation into the twist about a bone’s axis and the swing that remains |
| Twist bones | Extra deform bones that share a limb’s twist to prevent candy-wrapper collapse |
| UsdSkel | The part of USD that stores skeletons, skinning and blend-shape animation |

## Appendix D. Sources and further reading

### Checked for this edition

- [Blender 5.3 release notes: Animation and Rigging](https://developer.blender.org/docs/release_notes/5.3/animation_rigging/), checked December 2026: the rotation mode conversion operator (`anim.rotation_mode_convert`, in Object and Pose ▸ Animation, Ctrl R), Replace with Duplicate Action, and pose-mode Align to Transform Orientation.
- Every Blender listing was run with the `bpy` 5.3.1 module from the Python Package Index on Python 3.13; the plain Python and NumPy listings with Python 3.13 and NumPy 2.5. Engine code paths (Unity, Unreal, Godot) are described from their documentation and were not run.

### Papers and talks cited

- Milton Hildebrand’s papers on the symmetrical and asymmetrical gaits of vertebrates (1960s and 1970s), the origin of phase and duty-factor gait diagrams.
- R. McNeill Alexander, work on dynamic similarity and the Froude number in animal locomotion (1970s onward), and his book *Principles of Animal Locomotion* (2003).
- Ladislav Kavan, Steven Collins, Jiří Žára and Carol O’Sullivan, “Geometric Skinning with Approximate Dual Quaternion Blending” (ACM Transactions on Graphics, 2008).
- J. P. Lewis, Matt Cordner and Nickson Fong, “Pose Space Deformation: A Unified Approach to Shape Interpolation and Skeleton-Driven Deformation” (SIGGRAPH 2000).
- Pif Edwards, Chris Landreth, Eugene Fiume and Karan Singh, “JALI: An Animator-Centric Viseme Model for Expressive Lip Synchronization” (SIGGRAPH 2016).
- Andreas Aristidou and Joan Lasenby, “FABRIK: A Fast, Iterative Solver for the Inverse Kinematics Problem” (Graphical Models, 2011).
- David Bollo, “Inertialization: High-Performance Animation Transitions in Gears of War” (GDC 2018).
- Simon Clavet, “Motion Matching and The Road to Next-Gen Animation” (GDC 2016).
- Daniel Holden, Taku Komura and Jun Saito, “Phase-Functioned Neural Networks for Character Control” (SIGGRAPH 2017).
- He Zhang, Sebastian Starke, Taku Komura and Jun Saito, “Mode-Adaptive Neural Networks for Quadruped Motion Control” (SIGGRAPH 2018).
- Xue Bin Peng, Pieter Abbeel, Sergey Levine and Michiel van de Panne, “DeepMimic: Example-Guided Deep Reinforcement Learning of Physics-Based Character Skills” (SIGGRAPH 2018).
- Xue Bin Peng and colleagues, “AMP: Adversarial Motion Priors for Stylized Physics-Based Character Control” (SIGGRAPH 2021).
- Daniel Holden, Oussama Kanoun, Maksym Perepichka and Tiberiu Popa, “Learned Motion Matching” (SIGGRAPH 2020).
- Kfir Aberman and colleagues, “Skeleton-Aware Networks for Deep Motion Retargeting” (SIGGRAPH 2020).
- Guy Tevet and colleagues, “Human Motion Diffusion Model” (2022; ICLR 2023).
- t3ssel8r, “Giving Personality to Procedural Animations using Math” (video, 2022), the source of the f, ζ, r follower form in Chapter 7.

### Books

- Ed Hooks, *Acting for Animators*.
- Keith Johnstone, *Impro: Improvisation and the Theatre* (1979).
- Rudolf Laban, *The Mastery of Movement* (first published 1950 as *The Mastery of Movement on the Stage*).
- Eadweard Muybridge, *Animals in Motion* (1899) and *The Human Figure in Motion* (1901), both in the public domain.
- Richard Williams, *The Animator’s Survival Kit*.
- Jonathan Cooper, *Game Anim: Video Game Animation Explained* (second edition 2021).
- Paul Ekman, Wallace V. Friesen and Joseph C. Hager, *Facial Action Coding System* (2002 edition).

### Tools named

- Blender (blender.org): Spline IK, B-Bones, Corrective Smooth, Grease Pencil, Line Art, NLA, USD and Alembic I/O, Flamenco render manager.
- Rhubarb Lip Sync and the Montreal Forced Aligner (open source).
- Kitsu (open-source production tracking by CGWire), Autodesk Flow Production Tracking, ftrack, SyncSketch.
- Engine features: Unreal Engine’s IK Retargeter, Inertialization node, ML Deformer and Physics Control; Unity’s animation rigging and articulation bodies; Godot’s AnimationTree and skeleton modifiers.

### In this library

- *3D Animation: From First Keyframe to Demo Reel*, the first book in this pair.
- *Advanced Blender for Game Developers*: chapters 11 to 13 (production rigging, faces and correctives, animation pipelines), 14 (simulation), 17 (add-ons) and 19 (studio pipelines and USD).
- *Game AI* and *Game Programming Fundamentals*, for the systems that drive runtime animation.
- *Reinforcement Learning* and *Computer Vision and Multimodal AI* in the AI shelf, for the background to Chapter 12.
