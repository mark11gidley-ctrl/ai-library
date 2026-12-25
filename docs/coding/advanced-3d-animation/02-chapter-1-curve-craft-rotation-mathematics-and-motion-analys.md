# Chapter 1. Curve craft: rotation mathematics and motion analysis


Senior animators fix curves faster than juniors because they know why a curve misbehaves. Most mysterious flips, wobbles and broken arcs come from three facts: rotations are not vectors, each channel is interpolated on its own, and Bezier handles have rules of their own. This chapter turns those facts into tools you can use every day.

## Three ways to store a rotation

| Representation | Numbers | Strengths | Weaknesses |
| --- | --- | --- | --- |
| Euler angles | 3 angles in a fixed order | Easy to read and key one axis at a time; can store more than one full turn | Gimbal lock; the same orientation has many spellings; interpolation depends on the order |
| Axis-angle | An axis and an angle | Natural for a single hinge or a spin | Awkward to combine or blend |
| Quaternion | 4 numbers (w, x, y, z) of length 1 | No gimbal lock; smooth shortest-path blending (slerp); cheap to combine | Four curves that are hard to read; cannot store more than half a turn between keys; q and minus q are the same orientation |

Animation software keys the numbers, not the orientation. When Blender interpolates an Euler rotation, it interpolates X, Y and Z separately, then builds a rotation from the three results. Two keys that look similar in the viewport can be far apart in the numbers, and the in-between frames take the long way round. This is the root of most rotation problems.

## Gimbal lock, precisely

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

## The Euler filter, from the inside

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

## Quaternion curves

Deform bones and most game engines store quaternions, and you will need to read them when debugging exports and capture. Three facts cover most problems:

1. **The sign flip.** A quaternion q and its negative describe the same orientation. If an export flips sign between two keys, the four curves jump across zero and the engine interpolates the long way round, a full spin in one frame. The fix is the quaternion version of the Euler filter: if the dot product with the previous key is negative, negate the key. glTF exporters do this; hand-written tools often forget.
2. **Half a turn per key.** Slerp takes the shortest path, so a quaternion curve cannot describe a turn of more than 180 degrees between two keys. A propeller keyed once per revolution does not spin at all. Key it every 90 degrees or use Euler for spinning parts.
3. **Normalisation.** Blender interpolates each quaternion channel separately, which gives slightly short quaternions between keys; it normalises them before use. Your own tools should too.

A sensible split, used by most production rigs: Euler on animator controls, where people edit curves; quaternions on deform bones and in exported data, where nobody edits by hand.

## Handles and tangent types

The first book introduced Bezier handles. At this level you need to know exactly what each automatic type does, because they behave differently when you move a neighbouring key.

| Blender handle | Maya tangent | Behaviour | Use for |
| --- | --- | --- | --- |
| Automatic | Spline | Smooth through the key, slope set from both neighbours; can overshoot past the key’s value | Rough splining; never for contacts or holds |
| Auto Clamped | Clamped / Auto | Like Automatic, but flat on a peak or valley, so no overshoot | The default for most character work |
| Vector | Linear | Points straight at the neighbouring key | Mechanical motion, hard stops, the impact frame of a bounce |
| Aligned | Smooth (unlocked weight) | Both handles stay on one line, lengths free | Hand-tuned smooth curves |
| Free | Broken / unified off | Each handle independent | Impacts, direction changes, deliberate sharp turns |

Maya also has **weighted tangents**, where handle length changes the curve’s shape. Blender handles are always weighted in that sense: a longer handle holds the slope for longer. If you move between the programs, remember that a Maya scene with unweighted tangents will not look the same when the keys are copied into Blender with default handles.

## Channels do not make arcs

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

## A curve review routine

Use this order on every shot before showing it:

1. **Euler filter** any baked, constrained or captured rotation.
2. **Motion paths on** the hips, head, hands and feet. Look for kinks, bumps and paths that cross back on themselves.
3. **Spacing** on the same controls. Even spacing where the motion should ease, or eases at every key, are both red flags.
4. **Contacts.** Feet and hands that should be still really are still (Chapter 9 measures foot slide).
5. **Holds.** Every hold still has a little drift, so it never looks frozen.
6. **Full-speed review**, in a separate player, at least five times without stopping.

## Exercises

1. **Shoulder order.** A shoulder control swings forward and back 70 degrees (X), raises 50 degrees out to the side (Y) and twists about 20 degrees (Z). Using the method above, which rotation order would you choose, and why?
2. **Spin.** A wheel turns 200 degrees between two samples. What does the Euler filter do with it, and how do you avoid the problem?
3. **Fix the arc.** Change the frame 13 key in `arc_check.py` so the report flags nothing, and say what that change does to the spacing around it.
