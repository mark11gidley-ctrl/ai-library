# Chapter 12: Production rigging II: faces, shape keys and correctives


A control rig moves bones. What players see is the skin, and the skin is where cheap characters give themselves away: an elbow that folds like a drinking straw, a shoulder that collapses when the arm lifts, a face that can only open its mouth. This chapter works on the layer between the skeleton and the pixels: weights, shape keys and the drivers that connect them.

It starts with weights at production level, measured the way an engine sees them, then builds a blendshape face for the Scavenger named after the 52 face-capture shapes that phones and capture apps produce, adds a corrective shape key that restores the elbow's volume and switches itself on by bone angle, and finishes with what shape keys cost in an exported file and how to keep them alive through a modifier stack that Blender will not apply.

## 12.1 What an engine wants from weights

Book one, chapter 9 painted weights by hand and finished with **Normalize All** and **Limit Total**. At production level the same rules become numbers that you check on every export, because each one corresponds to a failure in the engine.

| Rule | Why | What goes wrong if broken |
| --- | --- | --- |
| At most 4 influences per vertex | Skinning shaders read one vec4 of joint indices and one vec4 of weights (glTF `JOINTS_0`/`WEIGHTS_0`) | The exporter or engine drops the weakest; the mesh shifts slightly where it was dropped |
| Weights sum to 1 | Skinning is a weighted average of bone matrices | Vertices shrink toward or swell away from the origin when posed |
| Every vertex has a weight | A vertex with no bone does not move | Stretched triangles that stay behind in the rest pose |
| No tiny weights | A 0.003 weight uses a slot and does nothing visible | Wasted influences; noisy compression; slots taken from bones that matter |
| Symmetric weights | Mirrored animation must deform both sides alike | One shoulder collapses more than the other |
| Groups only for deform bones | The skin lists joints; extra groups become extra joints or are dropped | Joint count mismatches, retargeting surprises |

Blender is forgiving where engines are not. The Armature modifier divides by each vertex's weight sum, so an unnormalized mesh looks fine in the viewport, and it accepts any number of influences. The glTF exporter is a middle ground: by default (`export_influence_nb = 4`) it keeps the four strongest influences per vertex and renormalizes them, and it prints a warning when it has to. The warning in chapter 11's validator came from exactly that.

## 12.2 Running project: audit, clean and transfer the Scavenger's weights

This script binds the Scavenger with automatic weights, measures what an engine would care about, runs the cleanup recipe, checks symmetry, and then transfers the cleaned weights to a denser, bulkier suit mesh instead of weighting it again.

```python
# file: ch12_weights.py
"""Chapter 12: production weights. Audit, clean, mirror-check and transfer."""
import collections
import json
import struct
import time
import bpy
from mathutils import kdtree
import adv_common as C

def audit(ob, label, limit=4):
    """The numbers an engine cares about, per vertex."""
    names = {g.index: g.name for g in ob.vertex_groups}
    hist = collections.Counter()
    over = unnorm = zero = tiny = 0
    for v in ob.data.vertices:
        ws = [g.weight for g in v.groups if g.weight > 0.0]
        hist[len(ws)] += 1
        over += len(ws) > limit
        zero += not ws
        tiny += sum(w < 0.01 for w in ws)
        unnorm += bool(ws) and abs(sum(ws) - 1.0) > 1e-3
    print(f"{label}: {len(ob.data.vertices)} verts, influences {dict(sorted(hist.items()))}")
    print(f"    over {limit}: {over}   unnormalized: {unnorm}   no weight: {zero}   "
          f"weights under 0.01: {tiny}")
    return over, unnorm, zero

def mirror_error(ob):
    """Largest weight difference between a vertex and its X mirror (groups swapped)."""
    me = ob.data
    kd = kdtree.KDTree(len(me.vertices))
    for v in me.vertices:
        kd.insert(v.co, v.index)
    kd.balance()
    idx = {g.name: g.index for g in ob.vertex_groups}
    swap = {n: n[:-2] + (".R" if n.endswith(".L") else ".L") if n[-2:] in (".L", ".R") else n
            for n in idx}
    worst, unmatched = 0.0, 0
    for v in me.vertices:
        co, j, d = kd.find((-v.co.x, v.co.y, v.co.z))
        if d > 1e-4:
            unmatched += 1
            continue
        a = {ob.vertex_groups[g.group].name: g.weight for g in v.groups}
        b = {swap[ob.vertex_groups[g.group].name]: g.weight for g in me.vertices[j].groups}
        worst = max([worst] + [abs(a.get(k, 0) - b.get(k, 0)) for k in set(a) | set(b)])
    return worst, unmatched

def symmetrize(ob):
    """Copy the +X (left) side's weights onto the -X side, swapping .L and .R."""
    me = ob.data
    kd = kdtree.KDTree(len(me.vertices))
    for v in me.vertices:
        kd.insert(v.co, v.index)
    kd.balance()
    groups = ob.vertex_groups
    def flip(n):
        return n[:-2] + (".R" if n.endswith(".L") else ".L") if n[-2:] in (".L", ".R") else n
    copied = 0
    for v in me.vertices:
        if v.co.x >= -1e-5:
            continue                                  # keep the left side and the centre
        _, j, d = kd.find((-v.co.x, v.co.y, v.co.z))
        if d > 1e-4:
            continue
        src = {flip(groups[g.group].name): g.weight for g in me.vertices[j].groups}
        for g in groups:
            g.remove([v.index])
        for n, w in src.items():
            groups[n].add([v.index], w, 'REPLACE')
        copied += 1
    return copied

def cleanup(ob, limit=4):
    """Smoothing spreads weights to new bones, so clean, limit and normalize last."""
    select_only(ob)
    bpy.ops.object.mode_set(mode='WEIGHT_PAINT')
    bpy.ops.object.vertex_group_smooth(group_select_mode='ALL', factor=0.5, repeat=2)
    bpy.ops.object.vertex_group_clean(group_select_mode='ALL', limit=0.01)
    bpy.ops.object.vertex_group_limit_total(group_select_mode='ALL', limit=limit)
    bpy.ops.object.vertex_group_normalize_all(group_select_mode='ALL', lock_active=False)
    bpy.ops.object.mode_set(mode='OBJECT')

def select_only(ob):
    for o in bpy.context.view_layer.objects:
        o.select_set(o == ob)
    bpy.context.view_layer.objects.active = ob

C.reset()
body = C.make_scavenger_base("Template", subdiv=1)
rig = C.make_scavenger_armature(body)               # automatic (heat) weights
audit(body, "automatic weights")
print(f"    mirror error {mirror_error(body)[0]:.3f}")

cleanup(body)
audit(body, "after smooth, clean, limit 4, normalize")
err, unmatched = mirror_error(body)
print(f"    mirror error {err:.3f} (vertices without an exact mirror: {unmatched})")
print(f"symmetrized {symmetrize(body)} right-side vertices from the left")
print(f"    mirror error {mirror_error(body)[0]:.3f}")

# Transfer to a denser, bulkier suit from the template instead of re-weighting.
suit = C.make_scavenger_base("Suit", subdiv=2)
suit.scale = (1.04, 1.04, 1.0)
bpy.ops.object.select_all(action='DESELECT')
suit.select_set(True)
bpy.context.view_layer.objects.active = suit
bpy.ops.object.transform_apply(scale=True)
t = time.perf_counter()
dt = suit.modifiers.new("WeightsFromTemplate", 'DATA_TRANSFER')
dt.object = body
dt.use_vert_data = True
dt.data_types_verts = {'VGROUP_WEIGHTS'}
dt.vert_mapping = 'POLYINTERP_NEAREST'      # interpolate over the nearest face
dt.layers_vgroup_select_src = 'ALL'
dt.layers_vgroup_select_dst = 'NAME'
select_only(suit)
bpy.ops.object.datalayout_transfer(modifier=dt.name)   # create the empty groups
bpy.ops.object.modifier_apply(modifier=dt.name)
arm_mod = suit.modifiers.new("Armature", 'ARMATURE')
arm_mod.object = rig
suit.parent = rig
print(f"transfer took {(time.perf_counter() - t) * 1000:.0f} ms")
audit(suit, "suit after transfer")
cleanup(suit)
audit(suit, "suit after cleanup")

# What the glTF exporter writes: JOINTS_0 holds four influences per vertex;
# a fifth or more needs JOINTS_1 (eight slots), which many runtimes ignore.
def glb_attributes(path):
    with open(path, "rb") as f:
        f.read(12)
        n, _ = struct.unpack("<II", f.read(8))
        g = json.loads(f.read(n))
    return sorted(k for p in g["meshes"][0]["primitives"] for k in p["attributes"] if k[:6] in ("JOINTS", "WEIGHT"))

raw = C.make_scavenger_base("Raw", subdiv=1)
C.bind_auto(raw, rig)
for label, ob, kw in (("cleaned, default", body, {}),
                      ("raw auto weights, default", raw, {}),
                      ("raw auto weights, all influences", raw, {"export_all_influences": True})):
    select_only(ob)
    rig.select_set(True)
    path = C.work("ch12_influences.glb")
    bpy.ops.export_scene.gltf(filepath=path, use_selection=True, export_animations=False, **kw)
    print(f"glTF {label:34s}: {', '.join(glb_attributes(path))}")
bpy.ops.wm.save_as_mainfile(filepath=C.work("ch12_weights.blend"))
```

```text
automatic weights: 704 verts, influences {1: 333, 2: 273, 3: 60, 4: 32, 5: 6}
    over 4: 6   unnormalized: 509   no weight: 0   weights under 0.01: 46
    mirror error 0.446
after smooth, clean, limit 4, normalize: 704 verts, influences {1: 253, 2: 319, 3: 54, 4: 78}
    over 4: 0   unnormalized: 0   no weight: 0   weights under 0.01: 0
    mirror error 0.214 (vertices without an exact mirror: 0)
symmetrized 340 right-side vertices from the left
    mirror error 0.025
transfer took 9 ms
suit after transfer: 2810 verts, influences {1: 733, 2: 1440, 3: 235, 4: 241, 5: 122, 6: 29, 7: 10}
    over 4: 161   unnormalized: 0   no weight: 0   weights under 0.01: 507
suit after cleanup: 2810 verts, influences {1: 874, 2: 1387, 3: 189, 4: 360}
    over 4: 0   unnormalized: 0   no weight: 0   weights under 0.01: 0
glTF cleaned, default                  : JOINTS_0, WEIGHTS_0
glTF raw auto weights, default         : JOINTS_0, WEIGHTS_0
glTF raw auto weights, all influences  : JOINTS_0, JOINTS_1, WEIGHTS_0, WEIGHTS_1
```

What the numbers say:

- **Automatic weights are a draft.** Six vertices had five influences, 509 of 704 were not normalized, 46 weights were under 0.01, and the largest left-right difference was 0.446. Heat weighting is not guaranteed symmetric even on a perfectly mirrored mesh.
- **Order matters in the cleanup.** Smoothing spreads weight to neighboring bones, which creates new small influences, so it runs first. Then **Clean** removes weights under 0.01, **Limit Total** keeps the strongest four, and **Normalize All** makes the sums 1. Done in any other order, the last step undoes an earlier one. After the recipe: no vertex over four, none unnormalized, none empty.
- **Symmetry needs its own step.** Smoothing halved the mirror error but left 0.214. `symmetrize()` copies the left side's weights onto the right with `.L` and `.R` swapped, using a KD-tree to find each vertex's mirror. What remains (0.025) is on the center line, where a vertex is its own mirror and slightly favors one thigh. The UI equivalent is **Weights > Mirror** with **Mirror Weights** and **Flip Group Names** on, applied to the selected half.
- **Transfer, then clean again.** The **Data Transfer** modifier copied 17 groups to a 2,810-vertex suit in 9 ms with **Nearest Face Interpolated** mapping (`POLYINTERP_NEAREST`), which blends the weights of the nearest template face. Interpolation creates new mixes: 161 vertices now had five to seven influences. Always run the cleanup recipe after a transfer.

The export lines show what the glTF file contains. A cleaned mesh writes one set of joints and weights. The raw mesh, exported with defaults, also writes one set, silently cut to four. With `export_all_influences=True` the exporter writes `JOINTS_1` and `WEIGHTS_1` as well, for eight slots. The glTF specification allows that, but many runtimes read only the first set, so the safe game setting is: clean to four in Blender, export four, and treat the warning as an error.

The template workflow pays off over a production. Weight one base body carefully, then transfer to every outfit, LOD and variant, clean, and fix only the places where the variant's shape differs (shoulder pads, a long coat). For LODs, transfer from the LOD0 mesh, not from the template, so that every LOD deforms like the one the animators approved.

## 12.3 Walkthrough: transfer and clean weights by hand

1. Select the suit mesh, then in **Modifier Properties** add **Data Transfer**. Set **Source** to the template body.
2. Tick **Vertex Data**, then pick **Vertex Groups** in the data type row. Set **Mapping** to **Nearest Face Interpolated**. Under the layer options, set the source to **All Layers** and the destination to **By Name**.
3. Click **Generate Data Layers**. This creates the empty vertex groups on the suit; without them, the modifier has nowhere to write and shows nothing.
4. Add an **Armature** modifier below Data Transfer and pose the rig. The suit should deform like the body. Check shoulders and hips, where the suit is furthest from the template.
5. Apply the Data Transfer modifier (**Ctrl+A** over it, or its dropdown menu > **Apply**).
6. Switch to **Weight Paint** mode. In the **Weights** menu run **Smooth** (all groups, factor 0.5, two iterations), then **Clean** (limit 0.01), then **Limit Total** (4), then **Normalize All** with **Lock Active** off. Each operator has an adjust-last-operation panel at the bottom left where you set **Subset** to **All Groups**.
7. Turn on **Viewport Overlays > Weight Paint > Zero Weights: Active** to show unweighted vertices in black. There should be none.

## 12.4 Facial rigs for games: bones or blendshapes

There are two ways to move a face, and most shipped games mix them.

| | Bone-based face | Blendshape face |
| --- | --- | --- |
| How | 20 to 100+ small bones in the face, weighted like the body | Sculpted target shapes, blended by weight |
| Engine cost | More joints in the skin; animation clips get many channels | A per-vertex delta per active target; memory per target |
| Retargeting | Bone poses must match each head's proportions | Same shape names on every head; weights transfer as numbers |
| Face capture | Needs a solver to map capture data to bones | Capture apps output blendshape weights directly |
| Shape quality | Limited by weights; lips and eyelids are hard | Anything a sculptor can make, including wrinkles and lip rolls |
| LOD | Drop face bones at distance | Drop targets at distance |

The usual combination is a jaw bone and eye bones (the eyeballs rotate, they do not deform) plus blendshapes for everything soft: lids, lips, brows, cheeks. Bones handle the large rigid rotations cheaply; shapes handle the detail.

## 12.5 The 52 face-capture shapes

Apple's ARKit face tracking reports 52 blendshape coefficients, each 0.0 (neutral) to 1.0 (maximum movement), and the names have become the de facto standard for face capture in general. If your character's shape keys use these names exactly, a capture stream can drive it with no mapping table. Apple's documentation groups them like this:

| Group | Names |
| --- | --- |
| Left eye (7) | eyeBlinkLeft, eyeLookDownLeft, eyeLookInLeft, eyeLookOutLeft, eyeLookUpLeft, eyeSquintLeft, eyeWideLeft |
| Right eye (7) | eyeBlinkRight, eyeLookDownRight, eyeLookInRight, eyeLookOutRight, eyeLookUpRight, eyeSquintRight, eyeWideRight |
| Jaw (4) | jawForward, jawLeft, jawRight, jawOpen |
| Mouth (23) | mouthClose, mouthFunnel, mouthPucker, mouthLeft, mouthRight, mouthSmileLeft, mouthSmileRight, mouthFrownLeft, mouthFrownRight, mouthDimpleLeft, mouthDimpleRight, mouthStretchLeft, mouthStretchRight, mouthRollLower, mouthRollUpper, mouthShrugLower, mouthShrugUpper, mouthPressLeft, mouthPressRight, mouthLowerDownLeft, mouthLowerDownRight, mouthUpperUpLeft, mouthUpperUpRight |
| Brows, cheeks, nose (10) | browDownLeft, browDownRight, browInnerUp, browOuterUpLeft, browOuterUpRight, cheekPuff, cheekSquintLeft, cheekSquintRight, noseSneerLeft, noseSneerRight |
| Tongue (1) | tongueOut |

Two details trip people up. Left and right are the face's own: `eyeBlinkLeft` closes the character's left eye, which in the Scavenger's coordinates is the +X side. And `mouthClose` closes the lips "independent of jaw position", so it is designed to be used together with `jawOpen`, not instead of it. Apple also notes you can use as few as you like; a cartoon character might use only `jawOpen` and the two blinks.

## 12.6 Running project: a blendshape face for the Scavenger

The Scavenger's body mesh has only 33 vertices in its head, far too few for a face. Game characters usually have a separate head mesh with its own density, so this script builds one: an ellipsoid head with a mouth slit, two upper eyelid shells and a lip ring, all in one mesh so that one set of shape keys covers them. It then sculpts five shape keys by script, using the face-capture names, and drives them from a small face rig.

```python
# file: ch12_face.py
"""Chapter 12: a blendshape face for the Scavenger, named for face capture."""
import math
import bpy
import bmesh
from mathutils import Matrix, Vector
import adv_common as C

C.reset()
CEN, R = Vector((0, -0.01, 1.64)), Vector((0.1045, 0.11, 0.1265))   # head ellipsoid
EYE = {"L": Vector((0.040, -0.097, 1.668)), "R": Vector((-0.040, -0.097, 1.668))}
MOUTH_Z, LIP_W = 1.585, 0.030

def surface_y(x, z, lift=0.0):
    """Front surface of the head ellipsoid at (x, z), pushed out by `lift`."""
    t = 1 - ((x - CEN.x) / R.x) ** 2 - ((z - CEN.z) / R.z) ** 2
    return CEN.y - R.y * math.sqrt(max(t, 0.0)) - lift

bm = bmesh.new()
# Island 1: the head, an ellipsoid. Island 2: two upper eyelid shells.
# Island 3: a lip ring that follows the face. One mesh, so one set of keys.
bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=32, radius=1.0,
                          matrix=Matrix.Translation(CEN) @ Matrix.Diagonal((*R, 1)))
# Open the mouth: remove the faces behind the lip line, so the jaw can part them.
slit = [f for f in bm.faces if f.calc_center_median().y < -0.08 and
        (f.calc_center_median().x / (LIP_W * 0.9)) ** 2 +
        ((f.calc_center_median().z - MOUTH_Z) / 0.006) ** 2 < 1.0]
bmesh.ops.delete(bm, geom=slit, context='FACES')
lids = {}
for s, c in EYE.items():
    before = set(bm.verts)
    bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=12, radius=0.0225)
    new = [v for v in bm.verts if v not in before]
    bmesh.ops.delete(bm, geom=[v for v in new if v.co.z < -1e-6], context='VERTS')
    new = [v for v in bm.verts if v not in before]
    for v in new:                       # open lid: tilted back 45 degrees
        v.co = Matrix.Rotation(math.radians(-45), 3, 'X') @ v.co + c
    lids[s] = new
before = set(bm.verts)
bmesh.ops.create_circle(bm, segments=32, radius=1.0)       # ring in XY, flattened later
ring = [v for v in bm.verts if v not in before]
for v in ring:
    x, z = v.co.x * LIP_W, v.co.y * LIP_W * 0.15 + MOUTH_Z
    v.co = Vector((x, surface_y(x, z, 0.002), z))
lip_edges = [e for e in bm.edges if all(v in ring for v in e.verts)]
r = bmesh.ops.extrude_edge_only(bm, edges=lip_edges)
for v in (g for g in r["geom"] if isinstance(g, bmesh.types.BMVert)):
    v.co.x *= 1.1                                           # outer edge of the lips
    v.co.z = MOUTH_Z + (v.co.z - MOUTH_Z) * 2.8
    v.co.y = surface_y(v.co.x, v.co.z, 0.001)
ring += [g for g in r["geom"] if isinstance(g, bmesh.types.BMVert)]
bm.verts.index_update()
lid_idx = {s: [v.index for v in vs] for s, vs in lids.items()}
lip_idx = [v.index for v in ring]
head = C.mesh_object("ScavengerHead", bm)
head.data.shade_smooth()
me = head.data
print(f"face mesh: {len(me.vertices)} verts, {len(me.polygons)} faces")
for name, idx in (("lips", lip_idx), ("lid_L", lid_idx["L"]), ("lid_R", lid_idx["R"])):
    head.vertex_groups.new(name=name).add(idx, 1.0, 'REPLACE')   # for masks and materials

# ---------------------------------------------------------------- shape keys
basis = head.shape_key_add(name="Basis", from_mix=False)
rest = [v.co.copy() for v in me.vertices]

def smooth(a, b, x):
    t = min(max((x - a) / (b - a), 0.0), 1.0)
    return t * t * (3 - 2 * t)

def add_key(name, fn):
    k = head.shape_key_add(name=name, from_mix=False)
    moved = 0
    for i, co in enumerate(rest):
        new = fn(i, co)
        if new is not None and (new - co).length > 1e-6:
            k.data[i].co = new
            moved += 1
    return k, moved

HINGE = Vector((0, 0.0, 1.615))
upper_lip = {i for i in lip_idx if rest[i].z >= MOUTH_Z}
def jaw(i, co):
    if i in upper_lip or any(i in v for v in lid_idx.values()):
        return None
    w = 1.0 if i in lip_idx else smooth(1.605, 1.585, co.z) * smooth(0.03, -0.04, co.y)
    rot = Matrix.Rotation(math.radians(18 * w), 3, 'X')
    return HINGE + rot @ (co - HINGE)

def blink(side):
    idx, c = set(lid_idx[side]), EYE[side]
    rot = Matrix.Rotation(math.radians(105), 3, 'X')
    return lambda i, co: c + rot @ (co - c) if i in idx else None

def smile(sign):
    corner = Vector((sign * LIP_W, surface_y(sign * LIP_W, MOUTH_Z), MOUTH_Z))
    def fn(i, co):
        if any(i in v for v in lid_idx.values()):
            return None
        w = smooth(0.035, 0.0, (co - corner).length)        # corner and cheek
        if i in lip_idx and co.x * sign > 0:
            w = max(w, (co.x * sign / LIP_W) ** 2)
        return co + Vector((sign * 0.003, 0.004, 0.009)) * w if w > 0 else None
    return fn

made = {}
for name, fn in (("jawOpen", jaw), ("eyeBlinkLeft", blink("L")), ("eyeBlinkRight", blink("R")),
                 ("mouthSmileLeft", smile(+1)), ("mouthSmileRight", smile(-1))):
    k, n = add_key(name, fn)
    made[name] = k
    print(f"  shape key {name:15s} moves {n:4d} verts")

# ---------------------------------------------------------------- drive them
arm = bpy.data.armatures.new("FaceRig")
rig = C.link(bpy.data.objects.new("FaceRig", arm))
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='EDIT')
b = arm.edit_bones.new("c_jaw")
b.head, b.tail = HINGE, HINGE + Vector((0, -0.08, -0.04))
f = arm.edit_bones.new("c_face")
f.head, f.tail = Vector((0, -0.25, 1.64)), Vector((0, -0.25, 1.70))
bpy.ops.object.mode_set(mode='OBJECT')
pb = rig.pose.bones
for n in ("blink_L", "blink_R", "smile_L", "smile_R"):
    pb["c_face"][n] = 0.0
    pb["c_face"].id_properties_ui(n).update(min=0.0, max=1.0)

def drive(key, expr, var_setup):
    d = key.driver_add("value").driver
    d.type = 'SCRIPTED'
    v = d.variables.new()
    v.name = "v"
    var_setup(v)
    d.expression = expr
    return d

def jaw_var(v):
    v.type = 'TRANSFORMS'
    t = v.targets[0]
    t.id, t.bone_target = rig, "c_jaw"
    t.transform_type, t.transform_space, t.rotation_mode = 'ROT_X', 'LOCAL_SPACE', 'XYZ'

def prop_var(name):
    def setup(v):
        v.targets[0].id = rig
        v.targets[0].data_path = f'pose.bones["c_face"]["{name}"]'
    return setup

ds = [drive(made["jawOpen"], "clamp(v / radians(18), 0, 1)", jaw_var)]
for key, prop in (("eyeBlinkLeft", "blink_L"), ("eyeBlinkRight", "blink_R"),
                  ("mouthSmileLeft", "smile_L"), ("mouthSmileRight", "smile_R")):
    ds.append(drive(made[key], "v", prop_var(prop)))
print(f"drivers: {len(ds)}, all simple: {all(d.is_simple_expression for d in ds)}")

pb["c_jaw"].rotation_mode = 'XYZ'
for deg in (0, 9, 18, 30):
    pb["c_jaw"].rotation_euler.x = math.radians(deg)
    rig.update_tag()
    bpy.context.view_layer.update()
    print(f"jaw bone {deg:2d} deg -> jawOpen {made['jawOpen'].value:.2f}")
pb["c_jaw"].rotation_euler.x = 0.0

# ---------------------------------------------------------------- face capture
ARKIT = """eyeBlinkLeft eyeLookDownLeft eyeLookInLeft eyeLookOutLeft eyeLookUpLeft eyeSquintLeft
eyeWideLeft eyeBlinkRight eyeLookDownRight eyeLookInRight eyeLookOutRight eyeLookUpRight
eyeSquintRight eyeWideRight jawForward jawLeft jawRight jawOpen mouthClose mouthFunnel
mouthPucker mouthLeft mouthRight mouthSmileLeft mouthSmileRight mouthFrownLeft mouthFrownRight
mouthDimpleLeft mouthDimpleRight mouthStretchLeft mouthStretchRight mouthRollLower mouthRollUpper
mouthShrugLower mouthShrugUpper mouthPressLeft mouthPressRight mouthLowerDownLeft
mouthLowerDownRight mouthUpperUpLeft mouthUpperUpRight browDownLeft browDownRight browInnerUp
browOuterUpLeft browOuterUpRight cheekPuff cheekSquintLeft cheekSquintRight noseSneerLeft
noseSneerRight tongueOut""".split()
keys = set(me.shape_keys.key_blocks.keys()) - {"Basis"}
print(f"ARKit names: {len(ARKIT)}; this face has {len(keys & set(ARKIT))}, "
      f"missing {len(set(ARKIT) - keys)}; unknown names: {sorted(keys - set(ARKIT)) or 'none'}")
bpy.ops.wm.save_as_mainfile(filepath=C.work("ch12_face.blend"))
```

```text
face mesh: 1844 verts, 1852 faces
  shape key jawOpen         moves  509 verts
  shape key eyeBlinkLeft    moves  143 verts
  shape key eyeBlinkRight   moves  143 verts
  shape key mouthSmileLeft  moves   61 verts
  shape key mouthSmileRight moves   61 verts
drivers: 5, all simple: True
jaw bone  0 deg -> jawOpen 0.00
jaw bone  9 deg -> jawOpen 0.50
jaw bone 18 deg -> jawOpen 1.00
jaw bone 30 deg -> jawOpen 1.00
ARKit names: 52; this face has 5, missing 47; unknown names: none
```

Each shape key is a function from rest position to target position:

- **jawOpen** rotates the chin and the lower lip 18 degrees around a hinge near the ear line. A smoothstep falloff blends the rotation from full at the chin to none above the mouth, which is what a sculptor would do with a soft brush. The upper lip and the lids are excluded.
- **eyeBlinkLeft** and **eyeBlinkRight** rotate their lid shell 105 degrees around the eye's center, sweeping it down over the eyeball.
- **mouthSmileLeft** and **mouthSmileRight** lift the lip corner up, back and out, with a 35 mm falloff that pushes the cheek too.

The jaw shows the bone-plus-shape combination. A `c_jaw` bone is the animator's control; a driver reads its local X rotation through a **Transform Channel** variable and sets `jawOpen` to `clamp(v / radians(18), 0, 1)`. The output shows 9 degrees giving 0.50 and 30 degrees clamping at 1.00. In a shipping rig the jaw bone would also deform the lower teeth and tongue, and `jawOpen` would become the corrective that fixes what the bone alone gets wrong (the lips and cheeks). Blinks and smiles read custom properties on a `c_face` bone, the same pattern as chapter 11's IK/FK switch.

<figure markdown="span">
  ![The Scavenger head's shape keys: neutral, jawOpen, eyeBlinkLeft, both mouthSmile keys, and a mix of jawOpen at 0.5 with both smiles and eyeBlinkRight. Shape keys add: the last face is just the sum of the deltas.](images/blender-advanced/fig_ch12_shape_keys.png){ loading=lazy }
  <figcaption>The Scavenger head's shape keys: neutral, jawOpen, eyeBlinkLeft, both mouthSmile keys, and a mix of jawOpen at 0.5 with both smiles and eyeBlinkRight. Shape keys add: the last face is just the sum of the deltas.</figcaption>
</figure>

The last line of the output is the useful check for a capture pipeline: of the 52 names, the face has 5, is missing 47, and has no names outside the list. A name like `Blink_L` or `jaw_open` would show up as unknown and would never receive capture data.

Shape keys are **additive** by default: each key stores a delta from its **relative key** (Basis), and the result is the basis plus the sum of `value * delta` for every key. That is why the last face in the figure works without any extra sculpting, and also why two keys that move the same vertices can combine badly. When a combination looks wrong (a smile plus jaw open stretches the lip corners too far), the fix is a **combination corrective**: a sixth key driven by the product of the two values, `smile * jaw`, that only appears when both are on.

## 12.7 Corrective shape keys driven by bone angle

Linear blend skinning, the method every engine uses for real-time characters, averages bone matrices. At a joint that bends far, the averaged matrix shrinks the mesh toward the joint, so elbows and knees lose volume and collapse into a crease. A **corrective shape key** stores the missing volume and is switched on by the joint's angle.

Sculpting a corrective has one subtle step. You see the problem in the bent pose, but shape keys are applied **before** the Armature modifier, in rest space. If you sculpt the fix in rest space, the skinning then rotates and averages your sculpt, and it lands somewhere else. The correct offset is the posed fix pushed back through the skinning:

```text
posed = B @ (rest + delta),   B = sum over bones of weight * (pose_matrix @ rest_matrix^-1)
rest + delta = B^-1 @ wanted_posed_position
```

`B` is different for every vertex because the weights are. This script measures the elbow's volume loss, builds the corrective with exactly this inversion, and drives it:

```python
# file: ch12_corrective.py
"""Chapter 12: an elbow corrective shape key, solved in rest space and driven by swing."""
import math
import bpy
from mathutils import Matrix, Vector
from mathutils.geometry import intersect_point_line
import adv_common as C

C.reset()
body = C.make_scavenger_base(subdiv=2)
rig = C.make_scavenger_armature(body)
for o in bpy.context.view_layer.objects:
    o.select_set(o == body)
bpy.context.view_layer.objects.active = body
bpy.ops.object.mode_set(mode='WEIGHT_PAINT')
bpy.ops.object.vertex_group_limit_total(group_select_mode='ALL', limit=4)
bpy.ops.object.vertex_group_normalize_all(group_select_mode='ALL', lock_active=False)
bpy.ops.object.mode_set(mode='OBJECT')
basis = body.shape_key_add(name="Basis", from_mix=False)
pb = rig.pose.bones
fore = pb["forearm.L"]
fore.rotation_mode = 'XYZ'
ARM = ("upper_arm.L", "forearm.L")
ELBOW = rig.data.bones["forearm.L"].head_local.copy()
rest = [v.co.copy() for v in body.data.vertices]
region = [i for i, co in enumerate(rest) if co.x > 0.2 and (co - ELBOW).length < 0.09]

def seg_dist(p, bones, posed):
    """Distance from p to the nearer of the two arm bones' axes, and that closest point."""
    best = None
    for n in bones:
        h, t = ((pb[n].head, pb[n].tail) if posed else
                (rig.data.bones[n].head_local, rig.data.bones[n].tail_local))
        q, f = intersect_point_line(p, h, t)
        q = h.lerp(t, min(max(f, 0.0), 1.0))
        if best is None or (p - q).length < best[0]:
            best = ((p - q).length, q)
    return best

def set_bend(deg, twist=0.0):
    fore.rotation_euler = (0.0, math.radians(twist), math.radians(-deg))
    rig.update_tag()
    bpy.context.view_layer.update()

def posed_positions():
    deps = bpy.context.evaluated_depsgraph_get()
    ev = body.evaluated_get(deps)
    me = ev.to_mesh()
    out = [v.co.copy() for v in me.vertices]
    ev.to_mesh_clear()
    return out

def thickness(pos):
    """Mean posed radius / rest radius over the elbow region (1.0 = no loss)."""
    r = [seg_dist(pos[i], ARM, True)[0] / seg_dist(rest[i], ARM, False)[0] for i in region]
    return sum(r) / len(r), min(r)

TARGET = 110.0
set_bend(TARGET)
posed = posed_positions()
mean, worst = thickness(posed)
print(f"elbow region: {len(region)} verts; at {TARGET:.0f} deg bend the arm keeps "
      f"{mean:.0%} of its radius on average, {worst:.0%} at the worst vertex")

# Sculpt in posed space: push each vertex back out to its rest radius. A crease
# vertex can change which bone is nearest once it moves, so repeat a few times.
groups = {g.index: g.name for g in body.vertex_groups}
key = body.shape_key_add(name="corr_elbow_L", from_mix=False)
key.value = 1.0
inv = {}
for i in region:
    # Skinning: posed = B @ rest, B = sum of w * (pose @ rest_bone^-1). Undo it.
    B = Matrix(((0,) * 4,) * 4)
    for g in body.data.vertices[i].groups:
        b = pb[groups[g.group]]
        B += (b.matrix @ b.bone.matrix_local.inverted()) * g.weight
    inv[i] = B.inverted()
for it in range(4):
    cur = posed_positions()
    for i in region:
        r0 = seg_dist(rest[i], ARM, False)[0]
        r1, q = seg_dist(cur[i], ARM, True)
        fall = min(2.0 * (1.0 - (rest[i] - ELBOW).length / 0.09), 1.0)   # fade at the edge
        want = cur[i] + (cur[i] - q).normalized() * (r0 - r1) * fall
        key.data[i].co = inv[i] @ want
    m, w = thickness(posed_positions())
    print(f"  pass {it + 1}: radius kept {m:.0%} average, {w:.0%} worst")

# Drive it by the swing angle, which ignores twist around the forearm.
d = key.driver_add("value").driver
d.type = 'SCRIPTED'
v = d.variables.new()
v.name, v.type = "swing", 'TRANSFORMS'
t = v.targets[0]
t.id, t.bone_target = rig, "forearm.L"
t.transform_type, t.rotation_mode, t.transform_space = 'ROT_W', 'SWING_TWIST_Y', 'LOCAL_SPACE'
d.expression = f"clamp(swing / radians({TARGET}), 0, 1)"
print(f"driver simple: {d.is_simple_expression}")

for deg, tw in ((0, 0), (0, 60), (55, 0), (110, 0), (130, 0)):
    for mute in (True, False):
        key.mute = mute
        set_bend(deg, tw)
        m, w = thickness(posed_positions())
        if mute:
            before = (m, w)
    print(f"bend {deg:3d} twist {tw:2d}: key {key.value:.2f}  radius kept "
          f"{before[0]:.0%} -> {m:.0%} (worst {before[1]:.0%} -> {w:.0%})")
set_bend(0)
bpy.ops.wm.save_as_mainfile(filepath=C.work("ch12_corrective.blend"))
```

```text
elbow region: 116 verts; at 110 deg bend the arm keeps 85% of its radius on average, 7% at the worst vertex
  pass 1: radius kept 95% average, 28% worst
  pass 2: radius kept 98% average, 64% worst
  pass 3: radius kept 99% average, 74% worst
  pass 4: radius kept 99% average, 79% worst
driver simple: True
bend   0 twist  0: key 0.00  radius kept 100% -> 100% (worst 100% -> 100%)
bend   0 twist 60: key 0.00  radius kept 95% -> 95% (worst 87% -> 87%)
bend  55 twist  0: key 0.50  radius kept 96% -> 101% (worst 69% -> 88%)
bend 110 twist  0: key 1.00  radius kept 85% -> 99% (worst 7% -> 79%)
bend 130 twist  0: key 1.00  radius kept 78% -> 91% (worst 4% -> 25%)
```

Bent 110 degrees, the elbow region keeps 85% of its radius on average, and the worst vertex on the inside of the crease is crushed to 7%. The solve pushes each vertex back out to its rest distance from the nearest bone axis, inverts the skinning to get a rest-space offset, and repeats: a crease vertex that moves can become nearer to the other bone, so each pass re-measures. Four passes bring the average to 99% and the worst vertex to 79%. Sculpting by hand you would do the same thing with an Inflate brush in the posed state; Blender's Armature modifier has **On Cage** and **Edit Mode** buttons that let you edit a shape key while seeing the posed result, and it maps your edits back to rest space for you in much the same way.

The driver uses the **Swing and Y Twist** rotation mode of a Transform Channel variable. Blender's manual describes it as decomposing a rotation into a swing that aims the bone and a twist around it, and notes it "is often necessary for driving corrective Shape Keys". Its **W Rotation** channel is the true swing angle whatever its direction. The test lines prove why that matters: twisting the forearm 60 degrees with no bend leaves the key at 0.00, so turning the wrist does not inflate the elbow. Reading plain Euler Z would have mixed twist into the value.

Two numbers point to the next refinements. At 55 degrees the key is 0.50 and the arm keeps 101% of its radius: a linear ramp overshoots slightly at half bend because volume loss is not linear in angle. Use `smoothstep(0, radians(110), swing)` or add an in-between key sculpted at 55 degrees. At 130 degrees, past the sculpted pose, the key is clamped at 1 and the arm keeps 91%: correctives only fix the range they were sculpted for. The twist line also shows the other classic artefact: 60 degrees of twist alone loses 5% of the radius (the "candy wrapper"). Twist is fixed with twist bones that share the rotation along the forearm, not with a shape key.

## 12.8 Bones, shape keys and drivers in the engine

Shape keys always evaluate before the modifier stack, so the order on a character is fixed: shape keys (expressions and correctives) in rest space, then the Armature modifier. That order is also what glTF and FBX describe and what engines implement.

Drivers do not export. The engine receives bones and morph targets and, per clip, whatever keyframes the exporter writes. You have three ways to get a driven corrective into a game:

| Approach | How | Trade-off |
| --- | --- | --- |
| Bake the weights | Key the corrective's value per frame in every clip and export the morph weight curves | Simple and exact for authored clips; nothing for procedural motion (IK, ragdoll, blends) |
| Rebuild the driver in the engine | Read the joint angle at runtime and set the morph weight (often called a pose-space driver) | Works for any motion; engine code per corrective |
| Replace with helper bones | A non-deform-looking bone that slides out as the elbow bends, weighted to the crease | No morph targets; costs a joint and only fixes volume, not shape |

Many teams use helper bones for elbows, knees and shoulders on most characters, and corrective morph targets for hero characters and faces, where shape matters more than cost.

## 12.9 Exporting shape keys and what they cost

glTF calls shape keys **morph targets** and FBX calls them **blend shapes**. The exporter writes one target per key with a position delta for each vertex, and optionally normal and tangent deltas. This script exports the face three ways and then tackles the modifier problem:

```python
# file: ch12_export_shapes.py
"""Chapter 12: what shape keys cost in a glTF, and keeping them through modifiers."""
import json
import os
import struct
import bpy
import adv_common as C

def glb(path):
    with open(path, "rb") as f:
        f.read(12)
        n, _ = struct.unpack("<II", f.read(8))
        return json.loads(f.read(n))

def export(ob, name, **kw):
    for o in bpy.context.view_layer.objects:
        o.select_set(o == ob)
    bpy.context.view_layer.objects.active = ob
    path = C.work(name)
    bpy.ops.export_scene.gltf(filepath=path, use_selection=True, export_animations=False, **kw)
    g = glb(path)
    prim = g["meshes"][0]["primitives"][0]
    targets = prim.get("targets", [])
    accs = [g["accessors"][a] for t in targets for a in t.values()]
    stored = moved = 0
    for a in accs:                     # sparse: only changed vertices, plus their indices
        if "sparse" in a:
            sz = {5121: 1, 5123: 2, 5125: 4}[a["sparse"]["indices"]["componentType"]]
            stored += a["sparse"]["count"] * (12 + sz)
            moved += a["sparse"]["count"]
        else:
            stored += a["count"] * 12
            moved += a["count"]
    return os.path.getsize(path), len(targets), sorted(targets[0]) if targets else [], stored, moved

bpy.ops.wm.open_mainfile(filepath=C.work("ch12_face.blend"))
head = bpy.data.objects["ScavengerHead"]
for k in head.data.shape_keys.key_blocks:
    k.driver_remove("value")                     # export the keys, not the face rig
nverts = len(head.data.vertices)
for label, kw in (("no shape keys", {"export_morph": False}),
                  ("positions + normals", {}),
                  ("positions only", {"export_morph_normal": False})):
    size, n, attrs, tb, moved = export(head, "ch12_shapes.glb", **kw)
    print(f"{label:20s}: {size / 1024:6.1f} KB, {n} targets {attrs}, "
          f"{moved} stored entries, {tb / 1024:5.1f} KB of target data")
print(f"one dense position target = {nverts} verts x 12 bytes = {nverts * 12 / 1024:.1f} KB")

# The modifier problem: a Subdivision modifier on a mesh with shape keys.
sub = head.modifiers.new("Subdivision", 'SUBSURF')
sub.levels = 1
try:
    bpy.ops.object.modifier_apply(modifier=sub.name)
except RuntimeError as e:
    print("modifier_apply refused:", str(e).strip().splitlines()[-1].replace("Error: ", ""))
size, n, attrs, tb, sp = export(head, "ch12_shapes_apply.glb", export_apply=True)
print(f"glTF with Apply Modifiers: {n} morph targets survive")
for o in bpy.context.view_layer.objects:
    o.select_set(o == head)
path = C.work("ch12_shapes.fbx")
bpy.ops.export_scene.fbx(filepath=path, use_selection=True, use_mesh_modifiers=True, bake_anim=False)
old = set(bpy.data.objects)
bpy.ops.import_scene.fbx(filepath=path)
back = next(o for o in bpy.data.objects if o not in old and o.type == 'MESH')
sk = back.data.shape_keys
print(f"FBX with Apply Modifiers, read back: {len(back.data.vertices)} verts, "
      f"{len(sk.key_blocks) - 1 if sk else 0} shape keys")
bpy.data.objects.remove(back)

def apply_keep_shapes(ob):
    """Evaluate the stack once per shape key and rebuild the keys on the result."""
    keys = ob.data.shape_keys.key_blocks
    saved = [(k.value, k.mute) for k in keys]
    shapes = {}
    for k in keys:
        for o in keys:
            o.value = 1.0 if o.name == k.name else 0.0   # not "is": wrappers are new each time
        ob.data.update()
        deps = bpy.context.evaluated_depsgraph_get()    # re-fetch: flushes the edits
        ev = ob.evaluated_get(deps)
        me = ev.to_mesh()
        shapes[k.name] = [v.co.copy() for v in me.vertices]
        ev.to_mesh_clear()
    counts = {len(v) for v in shapes.values()}
    assert len(counts) == 1, "a modifier changed topology between keys; cannot rebuild"
    for o in keys:
        o.value = 0.0
    ob.data.update()
    deps = bpy.context.evaluated_depsgraph_get()
    new = bpy.data.meshes.new_from_object(ob.evaluated_get(deps))   # the basis
    old = ob.data
    ob.modifiers.clear()
    ob.data = new
    ob.shape_key_clear()
    for name, cos in shapes.items():
        sk = ob.shape_key_add(name=name, from_mix=False)
        for d, co in zip(sk.data, cos):
            d.co = co
    for k, (v, m) in zip(ob.data.shape_keys.key_blocks, saved):
        k.value, k.mute = v, m
    return counts.pop()

def evaluated(ob, key):
    for k in ob.data.shape_keys.key_blocks:
        k.value = 1.0 if k.name == key else 0.0
    ob.data.update()
    deps = bpy.context.evaluated_depsgraph_get()
    me = ob.evaluated_get(deps).to_mesh()
    out = [v.co.copy() for v in me.vertices]
    ob.evaluated_get(deps).to_mesh_clear()
    return out

ref = evaluated(head, "jawOpen")                 # modifier live, jaw open
before = len(head.data.vertices)
after = apply_keep_shapes(head)
err = max((a - b).length for a, b in zip(ref, evaluated(head, "jawOpen")))
print(f"jawOpen after rebuild matches the live modifier result to {err * 1000:.4f} mm")
print(f"applied with keys kept: {before} -> {after} verts, "
      f"{len(head.data.shape_keys.key_blocks) - 1} shape keys")
size, n, attrs, tb, sp = export(head, "ch12_shapes_sub.glb")
print(f"subdivided head exports {n} targets, {size / 1024:.1f} KB")
```

```text
no shape keys       :   64.9 KB, 0 targets [], 0 stored entries,   0.0 KB of target data
positions + normals :  188.1 KB, 5 targets ['NORMAL', 'POSITION'], 10137 stored entries, 120.6 KB of target data
positions only      :   79.4 KB, 5 targets ['POSITION'], 917 stored entries,  12.5 KB of target data
one dense position target = 1844 verts x 12 bytes = 21.6 KB
modifier_apply refused: Modifier cannot be applied to a mesh with shape keys
glTF with Apply Modifiers: 0 morph targets survive
FBX with Apply Modifiers, read back: 7389 verts, 0 shape keys
jawOpen after rebuild matches the live modifier result to 0.0000 mm
applied with keys kept: 1844 -> 7389 verts, 5 shape keys
subdivided head exports 5 targets, 753.2 KB
```

Reading the sizes:

- A dense position target is vertices x 12 bytes: 21.6 KB for this 1,844-vertex head. The glTF exporter writes **sparse accessors**, storing only the vertices a key moves plus their indices, so five targets that move 917 vertex entries cost 12.5 KB.
- Normal deltas (`export_morph_normal`, on by default) touch far more vertices, because a moved vertex changes the shading normals of its neighbors. Here they added 10,137 entries and grew the file from 79 KB to 188 KB. Turn them off for small expression shapes where the engine can recompute normals or the lighting change is invisible, and keep them for large shapes like jawOpen and correctives, whose shading changes visibly.
- File size is not runtime cost. Many engines expand targets to dense GPU buffers at load and evaluate only targets with a non-zero weight each frame, but the details vary by engine and platform. Budget by the number of targets that can be active at once as well as by the total.

The modifier problem is the classic shape-key trap. `modifier_apply` refuses outright on a mesh with shape keys. Both exporters, asked to apply modifiers, keep the modifiers and drop the shape keys: the glTF file had 0 morph targets and the FBX file read back with 7,389 vertices and no shape keys. Neither warns loudly. The fix is `apply_keep_shapes()`: evaluate the modifier stack once per shape key with only that key at 1, store each result, build the new mesh from the basis evaluation and re-add the keys from the stored positions. It works for any modifier that keeps topology identical between evaluations (Subdivision, Mirror, Bevel with fixed settings, Weighted Normal), and the assertion stops it for modifiers that do not (a Decimate or a Boolean whose result depends on vertex positions). The rebuilt jawOpen matches the live modifier result to 0.0000 mm.

Writing this function surfaced a Python trap worth knowing. The first version compared shape keys with `is` (`1.0 if o is k else 0.0`) and quietly set every value to 0. `bpy` makes a new Python wrapper each time you access a non-ID struct such as a shape key, so two wrappers for the same key are equal (`==`) but not identical (`is`). Compare bpy structs with `==` or by name.

## 12.10 Common mistakes

| Mistake | Symptom | Fix |
| --- | --- | --- |
| Trusting automatic weights | Five-plus influences, unnormalized sums, asymmetric shoulders | Run smooth, clean, limit 4, normalize, then symmetrize; audit numbers on export |
| Limiting before smoothing | Influence counts creep back over 4 | Smooth first; clean, limit and normalize last |
| Transferring weights and stopping | Interpolated mixes with 5 to 7 influences | Clean again after every Data Transfer |
| Shape key names that do not match capture names | Capture data drives nothing | Use the exact ARKit spelling and the face's own left and right |
| Corrective sculpted in rest space by eye | Fix lands in the wrong place once skinned | Sculpt in the posed state (On Cage) or invert the skinning as in 12.7 |
| Corrective driven by Euler rotation | Twisting the wrist inflates the elbow | Drive by Swing and Twist W rotation, or by Rotational Difference |
| Applying modifiers on a mesh with shape keys | `modifier_apply` refuses; exporters silently drop all keys | Rebuild keys per evaluation, or keep modifiers that the engine does not need |
| Exporting morph normals for every key | Files two to three times larger | Export normals only for shapes whose shading visibly changes |
| Expecting drivers in the engine | Correctives never switch on in game | Bake weights into clips, rebuild the driver in the engine, or use helper bones |

## 12.11 Pro tips

- Keep a weight audit in the export pipeline, next to chapter 11's rig validator. "Over 4: 0, unnormalized: 0, empty: 0" is a one-line test.
- Weight one template body per skeleton and transfer to everything else. Fix the template, not the copies.
- Name face shapes with the capture standard from the first day, even if you only make five. Renaming later breaks every clip and every capture preset.
- Build correctives at the pose where the problem is worst, then check a half-way pose for overshoot.
- Use vertex groups (`lips`, `lid_L`) to mask shape keys and materials. A shape key's **Vertex Group** field limits it to that group, which keeps sculpts from leaking.
- When combining two shapes looks wrong, add a combination corrective driven by the product of the two values rather than re-sculpting both.

## Exercises

1. **Find cross-talk.** Extend the weight audit to list vertices that are weighted to two bones that are not parent and child or siblings (for example `hand.L` and `thigh.L`). Run it on the raw automatic weights and on the cleaned ones.
2. **Clean a variant by hand.** Duplicate the Scavenger body, scale it to 1.1 in X and Y, and transfer weights to it in the UI as in 12.3. Report the influence histogram before and after the cleanup operators, using the audit function.
3. **A knee corrective.** Generalise `ch12_corrective.py` into a function `corrective(bone, angle, region_radius)` and build `corr_knee_L` for a 100 degree knee bend. Report the radius kept before and after, at 50 and 100 degrees.
4. **A capture importer.** Write a function that takes a list of frames, each a dictionary of ARKit names to values, keys the matching shape keys on consecutive frames, and returns the names it could not find. Test it with three frames that include `jawOpen`, `eyeBlinkLeft`, `browInnerUp` and `tongueOut`.
5. **A morph budget.** A hero head has 8,000 vertices and all 52 capture shapes. Each shape moves on average 15% of the vertices. Work out the dense and sparse sizes of the position data (sparse indices as 16-bit), and the extra size if normal deltas touch on average 40% of the vertices.
