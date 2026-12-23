# Chapter 6: Character sculpting and retopology at production quality


Book one's chapter 17 sculpted a boulder, voxel-remeshed it, shrink-wrapped a cage over it and baked a normal map. That pipeline works for rocks because a rock never moves. A character does. Its game mesh must bend at the elbows and knees without collapsing, its UVs must spend texture where the camera looks, and its sculpt must stay editable for weeks while art direction changes. This chapter takes the Scavenger, the Walker's pilot, through that production pipeline: a Multires sculpt organized with face sets and masks, clothing folds and hard-surface gear, a retopology built for deformation, a UV layout with hidden seams and deliberate texel-density priorities, and the high-poly and low-poly pair that chapter 7 bakes.

Two habits run through the chapter. First, every stage keeps the previous stage alive: the base mesh survives under the sculpt, the sculpt survives next to the game mesh, and nothing is applied until it has to be. Second, every claim about quality gets a number: millimeters between surfaces, percentage of volume kept in a bend, pixels per meter per body region. A lead artist can argue with a number. They cannot argue with "looks fine to me".

## 6.1 The character pipeline and its budgets

A production character goes through six stages. Each has an owner, an output and a check that tells you the stage is done.

| Stage | Output | Typical size | Done when |
| --- | --- | --- | --- |
| Blockout | Voxel or Skin-modifier volume | 5 to 50 k triangles | Silhouette and proportions approved from the game camera |
| Base mesh | Clean all-quad mesh with even density | 1 to 5 k quads | Loops follow the forms; no triangles or n-gons on deforming areas |
| Sculpt | Multires levels 3 to 6 on the base | 0.5 to 10 M triangles | Folds, seams, gear and surface detail read at the target texel density |
| Game mesh | Retopology, or the base mesh conformed to the sculpt | Budget, see below | Deforms in the test poses; silhouette matches the sculpt |
| UVs | One or more UV sets, packed | n/a | Texel density by priority; seams hidden; no stretch above the agreed limit |
| Bake | Normal, AO, curvature and ID maps (chapter 7) | 1 to 4 maps at 1 to 4 k | No missed texels, no skewing, engine tangent basis matches |

Triangle budgets depend on the camera and the platform more than on taste. For the Scavenger, a third-person character seen mostly at 3 to 10 m and rarely in close-up, this book uses the budgets below. They are the kind of numbers a technical art director writes into a project's art bible, not engine limits; your project will set its own.

| Character role | LOD0 triangles | Bones | Texture set |
| --- | --- | --- | --- |
| Player character, third person (the Scavenger) | 15 to 30 k | 40 to 70 deform | 2 k body, 1 k head, 1 k gear |
| Main non-player character | 8 to 20 k | 30 to 60 | 2 k shared |
| Crowd or background character | 2 to 6 k | 20 to 30 | 1 k, often atlased |
| Mobile hero | 5 to 12 k | 30 to 40 | 1 k to 2 k |

The `make_scavenger_base()` helper from `adv_common` produces a 1,404-triangle, all-quad stand-in (it is the Skin modifier output from chapter 5, subdivided once). That is a crowd-level budget, which keeps the scripts in this chapter fast. Everything shown scales to a 20 k hero mesh unchanged; only the run times grow.

## 6.2 Multires in depth

The **Multiresolution** modifier stores the base mesh plus a displacement for every subdivision level. You sculpt at a high level, and Blender keeps the lower levels consistent. Book one introduced it in one paragraph. In production you use every button on its panel, so here they are with what each is for:

| Control | What it does | When to use it |
| --- | --- | --- |
| **Subdivide** | Adds a Catmull-Clark level | The normal way to add resolution |
| **Simple** | Adds a level without smoothing the base shape | Hard-surface bases you do not want rounded |
| **Linear** | Adds a level that interpolates the current displacement linearly | Rarely; keeps sculpted detail sharp when adding a level |
| **Unsubdivide** | Rebuilds a lower level below the current base | A base that was itself made by subdividing |
| **Delete Higher** | Removes all levels above the current one | Throwing away failed detail passes |
| **Rebuild Subdivisions** | Reconstructs all possible levels from a dense mesh | Turning an imported, already-subdivided sculpt into a Multires stack |
| **Reshape** | Copies vertex positions from another object with the same topology | Bringing in a sculpt made elsewhere, or a scripted stand-in |
| **Apply Base** | Moves the base so that a Subdivision modifier on it would match the sculpt | When the base will be subdivided again (film, cinematics) |
| **Conform Base** | Moves the base vertices onto the sculpted surface | When the base is the game mesh and ships without subdivision |
| **Sculpt Base Mesh** | Brushes move the base while the chosen level is displayed | Big proportion changes late in the sculpt |
| **Levels Viewport / Sculpt / Render** | Which level each context shows | Low viewport level for speed, high render level for baking |

In Sculpt Mode, **Alt+1** and **Alt+2** step the sculpt level down and up. The Blender 5.3 manual describes Apply Base as applying "a heuristic to the base mesh vertices that assumes that a Subdivision Surface modifier will be added", while Conform Base makes the base vertices match "their subdivided positions". For game work that difference matters, and the script below measures it.

Multires must sit first in the modifier stack, before any modifier that changes topology. Deform modifiers placed after it act on the subdivided result, which the manual suggests for re-projecting detail with a Shrinkwrap modifier set to **Project**, **Above Surface** and **Negative**.

## 6.3 Face sets and masks: organizing the sculpt

A character sculpt is a long job on one dense mesh. Two tools keep it manageable:

1. **Face sets** split the mesh into named, colored regions: head, torso, arms, hands, legs, boots. You hide, isolate, mask and smooth by region instead of by painting. **Alt+W** opens the face set pie; **H** hides the face set under the cursor, **Shift+H** isolates it, **Alt+H** reveals everything. **Ctrl+W** grows the active face set and **Ctrl+Alt+W** shrinks it. **Shift+W** expands a face set from the cursor by geodesic distance. The **Face Sets > Initialize Face Sets** menu builds sets from loose parts, materials, normals, UV seams, creases, bevel weights or sharp edges.
2. **Masks** protect vertices from brushes. **Alt** plus a left-drag paints mask, **Ctrl+Alt** plus a drag erases it, **Alt+M** clears it, **Ctrl+I** inverts it, **B** draws a box mask, **Shift+A** expands a mask from the cursor, and **A** opens the mask pie.

The production pattern is: face sets first, from the base mesh, so they are clean along edge loops; then masks derived from face sets (**Shift+W** or the mask pie) when a brush must not cross a border. For example, sculpt sleeve folds with the hands and head masked, and the cuff edge stays exactly where the retopology expects it.

Both are ordinary mesh attributes with reserved names: face sets are the integer face attribute `.sculpt_face_set`, and the mask is the float point attribute `.sculpt_mask`. That means a script can author them, which a pipeline does when it rebuilds a character from a base mesh and wants every artist to start with the same regions. In headless Blender the sculpt operators themselves crashed when run outside a window in testing, so the script writes the attributes directly.

## 6.4 Running project: the Scavenger's Multires sculpt

The script does the whole Multires workflow headless:

1. Builds the Scavenger base and assigns six face sets by nearest bone segment, plus a mask on the head and hands.
2. Adds three Catmull-Clark levels.
3. Makes a **stand-in sculpt** on a copy subdivided to the same level: zigzag compression folds at the elbows, diagonal drag folds under a chest strap, a flat-topped belt with sharp edges, and knee pads. The displacement is multiplied by the mask, as a brush would be. A real artist would do this with the Cloth, Crease and Clay Strips brushes; the scripted version keeps the book reproducible.
4. Uses **Reshape** to copy the sculpt into the Multires levels.
5. Compares **Apply Base** and **Conform Base** by measuring how far the base vertices sit from the sculpted surface.

```python
# file: ch06_multires.py
"""Chapter 6: the multires workflow on the Scavenger.

Face sets and a mask by body region, three Multires levels, a stand-in sculpt
(clothing folds, a belt, a chest strap and knee pads) brought in with Reshape,
then Apply Base versus Conform Base. Saves work/ch06_multires.blend.
"""
import numpy as np
import bpy
from mathutils.bvhtree import BVHTree
import adv_common as C

C.reset()
ob = C.make_scavenger_base("Scavenger", subdiv=1)
pts, _ = C.full_skeleton()
P = {k: np.array(v[0]) for k, v in pts.items()}

# Body regions: each bone segment belongs to one face set id.
SEGS = [("neck", "head", 1), ("head", "head_top", 1), ("hips", "spine", 2),
        ("spine", "chest", 2), ("chest", "neck", 2)]
for s in ("L", "R"):
    SEGS += [("chest", f"shoulder.{s}", 2), (f"shoulder.{s}", f"elbow.{s}", 3),
             (f"elbow.{s}", f"wrist.{s}", 3), (f"wrist.{s}", f"hand_tip.{s}", 4),
             ("hips", f"hip.{s}", 5), (f"hip.{s}", f"knee.{s}", 5),
             (f"knee.{s}", f"ankle.{s}", 5), (f"ankle.{s}", f"toe.{s}", 6)]
NAMES = {1: "head", 2: "torso", 3: "arms", 4: "hands", 5: "legs", 6: "boots"}


def nearest_segment(xyz):
    """Region id, segment index and parameter t (0..1) for each point."""
    best = np.full(len(xyz), np.inf); seg = np.zeros(len(xyz), int); tt = np.zeros(len(xyz))
    for i, (a, b, _) in enumerate(SEGS):
        ab = P[b] - P[a]
        t = np.clip(((xyz - P[a]) @ ab) / (ab @ ab), 0, 1)
        d = np.linalg.norm(xyz - (P[a] + t[:, None] * ab), axis=1)
        m = d < best
        best[m], seg[m], tt[m] = d[m], i, t[m]
    return np.array([SEGS[i][2] for i in seg]), seg, tt


def coords(me):
    a = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", a)
    return a.reshape(-1, 3)


# 1. Face sets and mask are ordinary attributes with reserved names.
me = ob.data
centers = np.empty(len(me.polygons) * 3); me.polygons.foreach_get("center", centers)
fs_ids, _, _ = nearest_segment(centers.reshape(-1, 3))
me.attributes.new(".sculpt_face_set", 'INT', 'FACE').data.foreach_set("value", fs_ids)
v_ids, _, _ = nearest_segment(coords(me))
mask = np.isin(v_ids, (1, 4)).astype(np.float32)        # protect head and hands
me.attributes.new(".sculpt_mask", 'FLOAT', 'POINT').data.foreach_set("value", mask)
print("Face sets:", {NAMES[k]: int((fs_ids == k).sum()) for k in NAMES},
      f"| masked vertices {int(mask.sum())}/{len(mask)}")

# 2. Three Catmull-Clark levels.
bpy.context.view_layer.objects.active = ob
mr = ob.modifiers.new("Multires", 'MULTIRES')
for _ in range(3):
    with bpy.context.temp_override(object=ob, active_object=ob):
        bpy.ops.object.multires_subdivide(modifier="Multires", mode='CATMULL_CLARK')
counts = []
for lv in range(4):
    mr.levels = lv
    counts.append(f"L{lv}={C.tri_count(ob):,}")
print("Triangles per level:", " ".join(counts))

# 3. Stand-in sculpt on a level-3 copy (same vertex order as Multires level 3).
src = C.link(bpy.data.objects.new("SculptSource", ob.data.copy()))
src.modifiers.new("S", 'SUBSURF').levels = 3
C.apply_all_modifiers(src)
co = coords(src.data)
nrm = np.empty(co.size); src.data.vertex_normals.foreach_get("vector", nrm); nrm = nrm.reshape(-1, 3)
reg, seg, t = nearest_segment(co)
x, y, z = co.T
disp = np.zeros(len(co))
arm = reg == 3
elbow_t = np.where(np.isin(seg, [i for i, s in enumerate(SEGS) if "elbow" in s[0]]), t, 1 - t)
theta = np.arctan2(y, z - 1.4)                           # angle around the arm
disp[arm] += 0.004 * np.sin(55 * elbow_t[arm] + 2.5 * np.sin(theta[arm])) * np.exp(-(elbow_t[arm] / 0.3) ** 2)
torso = reg == 2                                         # diagonal drag folds under the strap
disp[torso] += 0.005 * np.sin(32 * (z[torso] - 0.7 * x[torso])) * np.clip((1.3 - z[torso]) * 3, 0, 1)
body = np.isin(reg, (2, 5)) & (np.abs(x) < 0.3)
belt = body & (np.abs(z - 0.95) < 0.03)                  # hard-surface band: flat top, sharp edges
disp[belt] = 0.012
strap = (reg == 2) & (np.abs((z - 1.15) - 0.9 * x) < 0.02) & (y < 0)
disp[strap] = 0.008
pad = (reg == 5) & (np.abs(z - 0.5) < 0.06) & (y < -0.02)
disp[pad] = 0.015 * np.cos(np.abs(z[pad] - 0.5) / 0.06 * np.pi / 2) ** 0.3
disp *= 1.0 - np.isin(reg, (1, 4))                       # the mask: head and hands untouched
src.data.vertices.foreach_set("co", (co + nrm * disp[:, None]).ravel())
src.data.update()

with bpy.context.temp_override(object=ob, active_object=ob, selected_objects=[src, ob],
                               selected_editable_objects=[src, ob]):
    bpy.ops.object.multires_reshape(modifier="Multires")
mr.levels = mr.sculpt_levels = mr.render_levels = 3
print("Sculpt depth (mm) by region:", {NAMES[k]: round(float(np.abs(disp[reg == k]).max()) * 1000, 1)
                                       for k in NAMES})


def eval_coords(o):
    deps = bpy.context.evaluated_depsgraph_get()
    e = o.evaluated_get(deps); m = e.to_mesh(); c = coords(m); e.to_mesh_clear(); return c


high = eval_coords(ob)
tree = BVHTree.FromObject(src, bpy.context.evaluated_depsgraph_get())


def base_gap(o):
    """Mean and max distance (mm) from base vertices to the sculpted surface."""
    d = np.array([tree.find_nearest(v.co)[3] for v in o.data.vertices])
    return f"mean {d.mean() * 1000:.2f}, max {d.max() * 1000:.2f}"


print("Base to sculpt before:      ", base_gap(ob))
twin = ob.copy(); twin.data = ob.data.copy(); C.link(twin); twin.name = "Scavenger_Conform"
for o, heur, label in ((ob, True, "Apply Base:  "), (twin, False, "Conform Base:")):
    with bpy.context.temp_override(object=o, active_object=o):
        bpy.ops.object.multires_base_apply(modifier="Multires", apply_heuristic=heur)
    drift = np.abs(eval_coords(o) - high).max() * 1000
    print(f"{label} base to sculpt {base_gap(o)}; level-3 drift {drift:.3f} mm")
bpy.data.objects.remove(src)
bpy.ops.wm.save_as_mainfile(filepath=C.work("ch06_multires.blend"))
```

```text
Face sets: {'head': 44, 'torso': 54, 'arms': 192, 'hands': 72, 'legs': 268, 'boots': 72} | masked vertices 107/704
Triangles per level: L0=1,404 L1=5,616 L2=22,464 L3=89,856
Sculpt depth (mm) by region: {'head': 0.0, 'torso': 12.0, 'arms': 4.0, 'hands': 0.0, 'legs': 15.0, 'boots': 0.0}
Base to sculpt before:       mean 4.70, max 12.32
Apply Base:   base to sculpt mean 8.72, max 25.92; level-3 drift 0.000 mm
Conform Base: base to sculpt mean 0.00, max 0.00; level-3 drift 0.000 mm
```

What the numbers say:

1. **Each level multiplies the triangle count by four.** Level 3 has 89,856 triangles, enough for folds of a few millimeters on a 1.75 m character. Level 4 would be 360 k and level 5 1.4 M, which is where pores and fabric weave live. Stop at the level whose detail survives your bake resolution: at 1,200 px per meter (the Scavenger's body density in 6.7), one texel is 0.8 mm, so detail much finer than 2 mm will not show.
2. **The mask worked.** Head and hands moved 0.0 mm; the belt rose 12 mm and the knee pads 15 mm.
3. **Before either operation, the base sits 4.7 mm on average off the sculpt.** Catmull-Clark subdivision shrinks a cage toward its inside, so the unsculpted base already floats outside the smooth surface.
4. **Apply Base moved the base further away** (8.7 mm mean, 25.9 mm max), because it pre-compensates for a Subdivision modifier that will smooth the base again. That is correct for a film asset and wrong for a game mesh.
5. **Conform Base put every base vertex exactly on the sculpt** (0.00 mm). For a game character whose base mesh is its LOD0, Conform Base is the button you want. Both operations left level 3 untouched (0.000 mm drift): Multires recomputes the displacements so the sculpt does not move.

The script saved two objects: `Scavenger` (Apply Base) and `Scavenger_Conform`. The figure script in 6.8 uses the conformed one.

## 6.5 Sculpting clothing folds and hard-surface gear

The stand-in sculpt follows rules that apply equally with brushes.

**Folds come from forces.** Every fold has a cause, and the cause decides its shape:

| Fold type | Cause | Shape | Where on the Scavenger |
| --- | --- | --- | --- |
| Compression (zigzag) | Fabric pushed together along a tube | Alternating diamonds, sharp on the inside of the bend | Inner elbows, behind the knees, ankles above boots |
| Pipe | Fabric hanging from one or two points | Long tubes running down from the support | Below the belt pouches, jacket hem |
| Drag (diagonal) | Fabric pulled between two points | Diagonal ridges pointing at the anchors | Under the chest strap, across the back between shoulder blades |
| Spiral | Fabric twisted around a limb | Diagonal ridges wrapping the tube | Forearms when the wrist rotates |
| Inert | Fabric resting on the floor or a surface | Soft, wide, collapsed shapes | Rarely on a game character |

For games, sculpt folds at the character's **bind pose** only where they would exist in most poses, such as at the belt, the straps and the boot tops. Folds that only appear when a joint bends (inner elbow zigzags) are better as **wrinkle maps**: a second normal map blended in by the engine when the joint angle passes a threshold. If you sculpt them into the bind pose anyway, keep them shallow (2 to 4 mm on a 1.75 m character, as the script does), so the straight arm does not look crumpled.

**Hard-surface gear on a soft body** needs flat planes and sharp edges, which Multires fights because every level smooths. Three working approaches:

1. **Separate objects.** Model buckles, pads and armor as their own meshes with bevels (book one, chapter 4) and bake them into the body's normal map with Selected to Active. This is how most production characters handle hard gear. Chapter 7 shows multi-object bakes.
2. **Sculpt with planar brushes.** The Flatten, Scrape and Fill brushes with a mask that ends on a face set border give a crisp edge on a dense level. The belt in the script is the scripted version: a constant offset inside a band, which produces a flat top and a step at the border.
3. **Extract from the sculpt.** **Face Sets > Extract Face Set** (or **Mask > Mask Extract**) turns a region into a new mesh with optional thickness, ready for hard-surface work. Use it for a jacket collar or a shoulder pad that should become its own game mesh.

## 6.6 Retopology for deformation

The game mesh must deform, and deformation has rules that a static prop never meets. Chapter 5 introduced the joint rules for the Scavenger's base mesh; in summary:

1. **Three loops across every hinge joint** (elbow, knee, finger knuckles): one on the joint's pivot and one on each side. The outer loops hold volume; the middle one folds.
2. **Loops follow the bend direction.** Edge loops around a limb stay perpendicular to the bone, so a bend compresses whole loops rather than shearing them.
3. **Poles away from joints.** A pole (a vertex with three or five edges) on a joint pinches. Put poles on flat areas: chest, back, shoulder blades.
4. **More loops where the silhouette bends,** fewer on straight, rigid sections such as the forearm and shin.
5. **Shoulders and hips get extra loops and a diagonal flow,** because they rotate on several axes.

The next script tests rule 1 on the left arm. It builds two retopology tubes around the sculpt: one with a loop every 6 cm (one of them on the elbow pivot) and one with the same loops plus two more 2.5 cm either side of the pivot, giving three loops at the joint, shrink-wraps both onto the sculpt, skins them with one identical weight ramp across the joint, bends the forearm 110 degrees, and measures:

- **Gap**: the largest distance from a retopo vertex to the sculpt, in millimeters.
- **Volume kept**: the closed tube's volume after the bend, as a share of its rest volume. Linear blend skinning always loses some.
- **Outer elbow kink**: the largest angle between neighboring segments on the outside of the elbow, which is the silhouette the player sees.

```python
# file: ch06_forearm_retopo.py
"""Chapter 6: retopologize the Scavenger's left arm two ways and bend the elbow.

A plain tube with evenly spaced loops versus one built with the joint rules
(three loops at the elbow). Both are shrink-wrapped onto the sculpt, skinned
with the same weights and bent 110 degrees. Volume kept and crease sharpness
show why deformation topology matters.
"""
import math
import numpy as np
import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import adv_common as C

C.reset()
high = C.make_scavenger_base("Scavenger_High", subdiv=2)        # the sculpt stand-in
pts, _ = C.full_skeleton()
SH, EL, WR = (pts[n][0] for n in ("shoulder.L", "elbow.L", "wrist.L"))
L1, L2 = (EL - SH).length, (WR - EL).length


def axis_point(s):
    """Point and tangent at arc length s along shoulder -> elbow -> wrist."""
    if s <= L1:
        return SH.lerp(EL, s / L1), (EL - SH).normalized()
    return EL.lerp(WR, (s - L1) / L2), (WR - EL).normalized()


def build_tube(name, stations, sides=8):
    bm = bmesh.new()
    rings = []
    for s in stations:
        p, tan = axis_point(s)
        side = tan.cross(Vector((0, 0, 1))).normalized(); up = side.cross(tan)
        rings.append([bm.verts.new(p + 0.02 * (math.cos(a) * side + math.sin(a) * up))
                      for a in (2 * math.pi * i / sides for i in range(sides))])
    for r0, r1 in zip(rings, rings[1:]):
        for i in range(sides):
            bm.faces.new((r0[i], r0[i - 1], r1[i - 1], r1[i]))
    bm.faces.new(rings[0]); bm.faces.new(list(reversed(rings[-1])))   # caps for volume
    bm.normal_update()
    ob = C.mesh_object(name, bm)
    sw = ob.modifiers.new("Shrinkwrap", 'SHRINKWRAP')                  # "shrinkwrap as you go"
    sw.target, sw.wrap_method, sw.wrap_mode = high, 'PROJECT', 'ABOVE_SURFACE'
    sw.use_negative_direction, sw.offset = False, 0.002                # cast outward from inside
    C.apply_all_modifiers(ob)
    s_of_v = np.repeat(stations, sides)
    return ob, s_of_v


start, end, sE = 0.09, L1 + L2 - 0.02, L1
grid = [round(sE + 0.06 * k, 3) for k in range(-4, 8) if start <= sE + 0.06 * k <= end]
even = grid                                              # a loop every 6 cm, one on the elbow
rules = sorted(set(grid) | {round(sE - 0.025, 3), round(sE + 0.025, 3)})   # three at the joint

arm = bpy.data.armatures.new("ArmRig"); rig = C.link(bpy.data.objects.new("ArmRig", arm))
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='EDIT')
ua = arm.edit_bones.new("upper_arm.L"); ua.head, ua.tail = SH, EL
fa = arm.edit_bones.new("forearm.L"); fa.head, fa.tail = EL, WR; fa.parent = ua; fa.use_connect = True
bpy.ops.object.mode_set(mode='OBJECT')

tree = BVHTree.FromObject(high, bpy.context.evaluated_depsgraph_get())
results = {}
for label, stations in (("even", even), ("joint rules", rules)):
    ob, s_of_v = build_tube("Arm_" + label.replace(" ", "_"), stations)
    gap = max(tree.find_nearest(v.co)[3] for v in ob.data.vertices) * 1000
    w = np.clip((s_of_v - (sE - 0.06)) / 0.12, 0, 1)    # one weight ramp for both tubes
    g_ua, g_fa = ob.vertex_groups.new(name="upper_arm.L"), ob.vertex_groups.new(name="forearm.L")
    for i, wi in enumerate(w):
        g_ua.add([i], 1.0 - float(wi), 'REPLACE'); g_fa.add([i], float(wi), 'REPLACE')
    ob.modifiers.new("Armature", 'ARMATURE').object = rig
    bm = bmesh.new(); bm.from_mesh(ob.data); rest_vol = bm.calc_volume(); bm.free()
    results[label] = (ob, rest_vol, len(stations), gap)

pb = rig.pose.bones["forearm.L"]
pb.rotation_mode = 'XYZ'
pb.rotation_euler = (0, 0, math.radians(110))            # fold the forearm across the chest
bpy.context.view_layer.update()
deps = bpy.context.evaluated_depsgraph_get()
fdir = (rig.matrix_world @ pb.tail - EL).normalized()
inner = (fdir - (EL - SH).normalized()).normalized()   # points into the fold
print(f"{'tube':12s} {'loops':>5s} {'faces':>5s} {'gap mm':>6s} {'volume kept':>11s} {'outer elbow kink':>16s}")
for label, (ob, rest_vol, loops, gap) in results.items():
    bm = bmesh.new(); bm.from_object(ob, deps); bm.normal_update()
    vol = bm.calc_volume()
    # Bend between neighbouring segments, measured on loop edges on the outer side of
    # the elbow: the silhouette players see. Smaller kink = rounder elbow.
    kink = max(math.degrees(e.calc_face_angle(0)) for e in bm.edges
               if e.verts[0].index // 8 == e.verts[1].index // 8      # edges of a loop
               and all(len(f.verts) == 4 for f in e.link_faces)
               and ((e.verts[0].co + e.verts[1].co) / 2 - EL).dot(inner) < -0.01)
    print(f"{label:12s} {loops:5d} {len(ob.data.polygons):5d} {gap:6.2f} {vol / rest_vol:10.1%} {kink:15.1f} deg")
    bm.free()
```

```text
tube         loops faces gap mm volume kept outer elbow kink
even             6    42   2.00      89.0%            61.6 deg
joint rules      8    58   2.00      91.3%            27.4 deg
```

Two extra loops (16 more quads, 32 triangles) kept 2.3 percentage points more volume and cut the outer elbow kink from 61.6 to 27.4 degrees: the even tube folds over one sharp corner, the joint-rules tube over a rounded one. That is the whole argument for joint loops in one line: a few triangles placed where the mesh bends do more than hundreds placed on straight sections.

The test also shows the limit of topology. Even with good loops, linear blend skinning loses volume in a deep bend, because it averages positions rather than rotations. The production fixes are corrective shape keys driven by the joint angle (book one introduced shape keys; chapter 11 covers drivers) or helper bones that push the elbow out. Good loops make those fixes small; bad loops make them impossible.

The script uses the Shrinkwrap modifier in **Project** mode with **Above Surface**, a 2 mm offset and rays cast outward from inside the arm. That is the scripted form of "shrinkwrap as you go", which 6.7 does by hand. The offset keeps the game mesh just outside the sculpt so the bake rays start on the right side.

## 6.7 Walkthrough: retopologizing a forearm by hand

This is the manual version of the script's joint-rules tube, using the retopology tools in Blender 5.3. Open a file with a sculpted character (or run `ch06_multires.py` and open `work/ch06_multires.blend`, then apply the Multires on a copy so you have a dense target).

1. **Prepare the target.** Select the sculpt, give it a darker material, and in the Outliner click its arrow icon to make it unselectable. Snapping will still find it.
2. **Start the retopo object.** **Shift+A > Mesh > Plane**, name it `Arm_Retopo`, press **Tab** for Edit Mode, and merge all four vertices to one (**M > At Center**). You now have a single vertex to extrude from.
3. **Turn on the retopology overlay.** In the **Overlays** popover, tick **Retopology**. Faces of the active mesh now draw in front of the sculpt with a small offset, so you see your new mesh even where it is inside the target.
4. **Set up snapping.** Open the snapping popover (the magnet's arrow, or **Ctrl+Shift+Tab**). Set **Snap Target** to **Face**, **Snap Target for Individual Elements** to **Face Project**, and tick **Align Rotation to Target**. Turn snapping on with **Shift+Tab**. Every vertex you move now lands on the surface under the mouse.
5. **Add a Shrinkwrap modifier as a safety net.** Add **Shrinkwrap**, target the sculpt, **Wrap Method: Project**, tick **Negative** and **Positive**, **Snap Mode: Above Surface**, **Offset** 0.002 m, and enable **On Cage** and **Edit Mode** on the modifier header so you see the wrapped result while you edit. Vertices that snapping misses are pulled on anyway.
6. **Draw the first loop with Poly Build.** Pick the **Poly Build** tool from the toolbar. Left-drag from the vertex to extrude new vertices, **Ctrl**+left-click to make a face from the vertex under the cursor, **Shift**+click to delete. Build a ring of 8 vertices around the wrist: for a game forearm, 8 sides is enough; the hands and fingers attach later. Fill the ring's faces as you go.
7. **Extrude the tube.** Select the ring (**Alt**+click an edge), extrude (**E**) and move toward the elbow. Because of Face Project snapping, the new loop sticks to the arm. Place one loop every 6 to 8 cm along the forearm.
8. **Place the elbow loops.** Put a loop exactly on the elbow's pivot and one 2 to 3 cm either side. Rotate each so it is perpendicular to the bone (**R** then type the angle, or use **Align Rotation to Target**). Then continue to the shoulder with wider spacing.
9. **Check density.** Press **Tab** to see the result with the Shrinkwrap applied in the viewport. Faces should be roughly square. Use **Ctrl+R** for extra loops and **G G** (edge slide) to even them out; snapping keeps slid vertices on the surface.
10. **Test the bend before you move on.** Add two bones (upper arm, forearm), parent with **Ctrl+P > With Automatic Weights**, and rotate the forearm 110 degrees in Pose Mode. If the outer elbow shows a sharp kink or the inner elbow collapses into the upper arm, add a loop or move the outer two away from the pivot. Fixing it now costs a minute; fixing it after UVs and bakes costs a day.
11. **Apply the Shrinkwrap** when the topology is final, and check the gap from the sculpt (the script's number: 2 mm everywhere).

You should end with about 60 to 80 quads for the arm from shoulder to wrist, a smooth elbow in the test bend, and no vertex more than a few millimeters off the sculpt.

Two automatic tools are worth knowing even though they are not used here. **QuadriFlow Remesh** (book one, chapter 17) produces all-quad meshes at a target face count, but it does not know where joints are, so its loops rarely land on the elbow. **Voxel remesh** is for sculpting, never for a game mesh. For characters, hand retopology (or conforming a hand-made base mesh, as 6.4 did) is still the production norm.

## 6.8 UV layout for characters

A character's UVs decide where its texture resolution goes, where seams appear and whether the texture can be mirrored. Three priorities:

**Seams where the camera does not look.** Players see a third-person character from behind and slightly above, so the back seam is the most visible one on a character. Put it where something covers it (a backpack, a jacket's center seam, hair). For limbs, seams run along the inside of the legs and the underside of the arms. Region borders (neck, wrists, waist, boot tops) are natural seams because real clothing has seams there too.

**Texel density by priority.** Uniform density is the default for props. Characters break it on purpose:

| Region | Density relative to body | Why |
| --- | --- | --- |
| Face and head | 1.5 to 2x | The player looks at faces; expressions and eyes need pixels |
| Hands | 1.2 to 1.5x | Close to the camera in first-person and in cutscenes |
| Torso, arms, legs | 1x (reference) | The bulk of the surface |
| Boots, soles, inside of clothing | 0.5 to 0.8x | Rarely seen up close |

**Mirroring.** Overlapping the left and right halves in UV space doubles the density for free, and is standard for symmetric armor and limbs. It has costs: the texture is identical on both sides (no asymmetric dirt, decals or numbers), and a seam appears on the mirror line where the normal map's tangent basis flips. Mirror limbs and symmetric gear; keep the head and torso unmirrored so they can carry asymmetric detail, logos and wear. Never mirror anything with text.

The script marks seams on region borders, then finds a cheapest-path seam along each region's hidden side (Dijkstra's algorithm with a cost that grows as an edge turns toward the visible side), unwraps with the **Minimum Stretch** method, and compares three layouts on a 2,048 px texture: uniform, with face and hand priority, and with priority plus mirroring of the right side onto the left.

```python
# file: ch06_uv_layout.py
"""Chapter 6: a character UV layout with hidden seams and texel-density priorities.

Seams follow region borders plus one path per region along its hidden side
(under the arms, inside the legs, down the back). Then three layouts: uniform,
face-priority, and face-priority with mirrored halves sharing UV space.
"""
import heapq
import numpy as np
import bpy
import bmesh
from mathutils import Vector
import adv_common as C

TEX = 2048
C.reset()
ob = C.make_scavenger_base("Scavenger", subdiv=1)
pts, _ = C.full_skeleton()
J = {k: v[0] for k, v in pts.items()}
# region: (segment start, segment end, hidden direction, priority scale)
REGIONS = {"head": ("neck", "head_top", (0, 1, 0), 1.6), "torso": ("hips", "neck", (0, 1, 0), 1.0)}
for s, sx in (("L", 1), ("R", -1)):
    REGIONS |= {f"arm.{s}": (f"shoulder.{s}", f"wrist.{s}", (0, 0, -1), 1.0),
                f"hand.{s}": (f"wrist.{s}", f"hand_tip.{s}", (0, 0, -1), 1.25),
                f"leg.{s}": (f"hip.{s}", f"ankle.{s}", (-sx, 0, 0), 1.0),
                f"boot.{s}": (f"ankle.{s}", f"toe.{s}", (0, 0, -1), 0.8)}
names = list(REGIONS)


def seg_dist(p, a, b):
    ab = b - a; t = max(0.0, min(1.0, (p - a).dot(ab) / ab.dot(ab)))
    return (p - (a + t * ab)).length


bm = bmesh.new(); bm.from_mesh(ob.data)
face_reg = [min(names, key=lambda n: seg_dist(f.calc_center_median(), J[REGIONS[n][0]], J[REGIONS[n][1]]))
            for f in bm.faces]
for e in bm.edges:                                       # 1. seams on region borders
    e.seam = len({face_reg[f.index] for f in e.link_faces}) > 1


def hidden_path(name):
    """Cheapest edge path along the region's hidden side (Dijkstra)."""
    a, b, hid, _ = REGIONS[name]; A, B, H = J[a], J[b], Vector(hid)
    verts = {v for f in bm.faces if face_reg[f.index] == name for v in f.verts}
    def radial(p):
        ab = B - A; t = (p - A).dot(ab) / ab.dot(ab); return (p - (A + t * ab)).normalized()
    start = min(verts, key=lambda v: (v.co - (A + H * 0.3)).length)
    goal = min(verts, key=lambda v: (v.co - (B + H * 0.3)).length)
    dist, prev, heap = {start: 0.0}, {}, [(0.0, start.index, start)]
    while heap:
        d, _, v = heapq.heappop(heap)
        if v is goal: break
        for e in v.link_edges:
            w = e.other_vert(v)
            if w not in verts: continue
            mid = (v.co + w.co) / 2
            cost = d + e.calc_length() * (1 + 8 * (1 - radial(mid).dot(H)))   # stay hidden
            if cost < dist.get(w, 1e9):
                dist[w], prev[w] = cost, (v, e); heapq.heappush(heap, (cost, w.index, w))
    v = goal
    while v in prev:
        v, e = prev[v]; e.seam = True


for n in names:
    hidden_path(n)
bm.to_mesh(ob.data); bm.free()
print(f"Seams: {sum(e.use_seam for e in ob.data.edges)} of {len(ob.data.edges)} edges")

reg_arr = np.array([names.index(r) for r in face_reg])
area3d = np.array([p.area for p in ob.data.polygons])


def uv_areas():
    uv = ob.data.uv_layers.active.uv
    out = np.zeros(len(ob.data.polygons))
    for p in ob.data.polygons:
        c = [uv[i].vector for i in p.loop_indices]
        out[p.index] = 0.5 * abs(sum(c[i].x * c[i - 1].y - c[i - 1].x * c[i].y for i in range(len(c))))
    return out


def report(label, mirrored=False):
    uva = uv_areas()
    unique = np.array([not (mirrored and p.center.x < -1e-4) for p in ob.data.polygons])
    dens = {g: np.sqrt(uva[np.isin(reg_arr, [names.index(n) for n in names if n.startswith(g)])].sum()
                       / area3d[np.isin(reg_arr, [names.index(n) for n in names if n.startswith(g)])].sum()) * TEX
            for g in ("head", "torso", "arm", "hand", "leg", "boot")}
    ratio = uva / area3d                                 # stretch: compare with region average
    rel = ratio / np.array([ratio[reg_arr == r].mean() for r in reg_arr])
    print(f"{label:23s} used {uva[unique].sum():5.1%} | px/m " + " ".join(f"{g} {d:4.0f}" for g, d in dens.items())
          + f" | stretch p95 {np.percentile(np.abs(np.log2(rel)), 95):.2f}")


def edit(fn, **kw):
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    fn(**kw); bpy.ops.object.mode_set(mode='OBJECT')


bpy.context.view_layer.objects.active = ob
ob.data.uv_layers.new(name="UVMap")
edit(bpy.ops.uv.unwrap, method='MINIMUM_STRETCH', margin=0.0)
edit(bpy.ops.uv.average_islands_scale)
edit(bpy.ops.uv.pack_islands, margin=0.01, rotate=True)
report("uniform")


def prioritise():
    """Scale each island about its centre by the region's priority, then repack."""
    uv = ob.data.uv_layers.active.uv
    for i, n in enumerate(names):
        k = REGIONS[n][3]
        loops = [li for p in ob.data.polygons if reg_arr[p.index] == i for li in p.loop_indices]
        c = sum((uv[li].vector for li in loops), Vector((0, 0))) / len(loops)
        for li in loops:
            uv[li].vector = c + (uv[li].vector - c) * k


prioritise()
edit(bpy.ops.uv.pack_islands, margin=0.01, rotate=True)
report("face priority")

# 3. Mirror: each right-side face takes the UVs of its left-side twin, so the
#    pairs overlap and the packer treats each pair as one island (merge_overlap).
#    (uv.copy_mirrored_faces exists, but changed nothing on this mesh headless,
#    so the copy is done directly: vertex -> mirrored vertex -> same UV.)
from mathutils import kdtree
kd = kdtree.KDTree(len(ob.data.vertices))
for v in ob.data.vertices:
    kd.insert(v.co, v.index)
kd.balance()
twin = [kd.find((-v.co.x, v.co.y, v.co.z))[1] for v in ob.data.vertices]
uv = ob.data.uv_layers.active.uv
corner_uv = {}                                           # (face's vertex set, vertex) -> uv
for p in ob.data.polygons:
    for li in p.loop_indices:
        corner_uv[(frozenset(p.vertices), ob.data.loops[li].vertex_index)] = uv[li].vector.copy()
copied = 0
for p in ob.data.polygons:
    if p.center.x < -1e-4:
        key = frozenset(twin[i] for i in p.vertices)
        for li in p.loop_indices:
            uv[li].vector = corner_uv[(key, twin[ob.data.loops[li].vertex_index])]
        copied += 1
print(f"Mirrored faces: {copied} right-side faces reuse left-side UVs")
edit(bpy.ops.uv.pack_islands, margin=0.01, rotate=True, merge_overlap=True)
report("face priority, mirrored", mirrored=True)
```

```text
Seams: 159 of 1404 edges
uniform                 used 55.5% | px/m head 1197 torso 1199 arm 1198 hand 1197 leg 1197 boot 1197 | stretch p95 1.06
face priority           used 54.0% | px/m head 1787 torso 1118 arm 1117 hand 1396 leg 1117 boot  893 | stretch p95 1.06
Mirrored faces: 350 right-side faces reuse left-side UVs
face priority, mirrored used 56.8% | px/m head 2585 torso 1618 arm 1616 hand 2019 leg 1616 boot 1292 | stretch p95 1.06
```

Reading the result:

1. **Uniform** gives every region the same 1,197 px per meter, about 0.84 mm per texel. The packer fills 55.5% of the square, which is normal for organic islands with a 1% margin.
2. **Face priority** raised the head to 1,787 px per meter (1.5 times the body) and the hands to 1,396, paid for by a 7% drop on the body (1,118) and lower boots (893). There is no free lunch inside one texture.
3. **Mirrored**, the right half reuses the left half's pixels, so the packer has half as many islands to place. Every region gained about 45% in density: the head reached 2,585 px per meter and the body 1,177, back above the uniform layout. Here the head and torso were mirrored too, to show the full effect; a production layout would keep them unmirrored, as the table above recommends, and gain a little less.
4. **Stretch** (the 95th percentile of each face's area distortion against its region's average, in powers of two) stays at 1.06: almost all faces are within a factor of two of their island's average scale. For a 1,400-triangle character, that is acceptable; a 20 k mesh with more loops would unwrap flatter.

A note on the API: `uv.copy_mirrored_faces` exists in 5.3 and is **UV > Mirror > Copy Mirrored UV Coords** in the UV Editor, but in the headless test it changed nothing on this mesh, so the script copies UVs through a vertex-to-mirror-vertex map instead. In the UI, select all faces in Edit Mode, run the menu entry, and confirm in the UV Editor that the right-side islands now sit on top of the left-side ones before you pack with **Merge Overlapping** ticked.

## 6.9 From sculpt to game mesh: the high and low pair

For the Scavenger, the base mesh conformed to the sculpt is the game mesh. The final step is to compare the two and bake one from the other. The figure script opens the Multires file, realizes level 3 as the high poly, takes level 0 as the low poly, unwraps it, bakes a 1,024 px tangent-space normal map from high to low, and renders three panels: the sculpt, the game mesh with its quad wireframe, and the game mesh wearing the baked map.

```python
# file: ch06_highlow_figure.py
"""Chapter 6 figure: the multires sculpt, the game mesh, and the game mesh wearing
a normal map baked from the sculpt. Opens work/ch06_multires.blend."""
import time
import numpy as np
import bpy
import adv_common as C

bpy.ops.wm.open_mainfile(filepath=C.work("ch06_multires.blend"))
s = bpy.context.scene
bpy.data.objects.remove(bpy.data.objects["Scavenger"])          # keep the conformed copy
sculpt = bpy.data.objects["Scavenger_Conform"]
high = sculpt.copy(); high.data = sculpt.data.copy(); C.link(high); high.name = "High"
C.apply_all_modifiers(high)                                     # level 3, about 90 k triangles
low = sculpt.copy(); low.data = sculpt.data.copy(); C.link(low); low.name = "Low"
low.modifiers.clear()                                           # level 0: the game mesh
bpy.data.objects.remove(sculpt)
print(f"High {C.tri_count(high):,} tris, low {C.tri_count(low):,} tris")

bpy.context.view_layer.objects.active = low
bpy.ops.object.select_all(action='DESELECT'); low.select_set(True)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=0.01)
bpy.ops.object.mode_set(mode='OBJECT')

skin = bpy.data.materials.new("Clay"); C.bsdf_color(skin, (0.55, 0.42, 0.33), 0.55)
high.data.materials.clear(); high.data.materials.append(skin)
low_mat = bpy.data.materials.new("LowBaked"); C.bsdf_color(low_mat, (0.55, 0.42, 0.33), 0.55)
low.data.materials.append(low_mat)
nt = low_mat.node_tree
img = bpy.data.images.new("Scavenger_Normal", 1024, 1024); img.colorspace_settings.name = "Non-Color"
tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = img; nt.nodes.active = tex
s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = 1
b = s.render.bake
b.use_selected_to_active, b.cage_extrusion, b.max_ray_distance, b.margin = True, 0.02, 0.06, 8
high.select_set(True); low.select_set(True); bpy.context.view_layer.objects.active = low
t = time.perf_counter()
bpy.ops.object.bake(type='NORMAL', normal_space='TANGENT')
px = np.empty(1024 * 1024 * 4, np.float32); img.pixels.foreach_get(px)
rgb = px.reshape(-1, 4)[:, :3]
print(f"Normal bake 1024 px in {time.perf_counter() - t:.1f} s; "
      f"detail texels (off-flat by > 5 deg): {np.mean(rgb[:, 2] < np.cos(np.radians(5)) * 0.5 + 0.5):.1%}")
nm = nt.nodes.new("ShaderNodeNormalMap")
nt.links.new(tex.outputs["Color"], nm.inputs["Color"])
nt.links.new(nm.outputs["Normal"], nt.nodes["Principled BSDF"].inputs["Normal"])

wire = low.copy(); wire.data = low.data; C.link(wire); wire.name = "Wire"   # quad edges, not triangles
wm = wire.modifiers.new("Wire", 'WIREFRAME'); wm.thickness, wm.offset = 0.003, 1.0
dark = bpy.data.materials.new("Wire"); C.bsdf_color(dark, (0.03, 0.03, 0.035), 0.6)
wire.data = low.data.copy(); wire.data.materials.clear(); wire.data.materials.append(dark)
flat = low.copy(); flat.data = low.data.copy(); C.link(flat); flat.name = "LowFlat"
flat.data.materials.clear(); flat.data.materials.append(skin)

cam = C.studio(target=(0.15, 0, 1.1), floor=False)
cam.location = (0.15, -6, 1.1); cam.rotation_euler = (np.pi / 2, 0, 0)
cam.data.type, cam.data.ortho_scale = 'ORTHO', 1.35
key = bpy.data.objects["Key"]; key.location = (2.5, -1.2, 2.2); C.look_at(key, (0, 0, 1.1))
panels = []
for show in ((high,), (flat, wire), (low,)):
    for o in (high, low, wire, flat):
        o.hide_render = o not in show
    path = C.work(f"ch06_panel{len(panels)}.png")
    C.render(path, res=(420, 600), samples=32)
    im = bpy.data.images.load(path); a = np.empty(420 * 600 * 4, np.float32)
    im.pixels.foreach_get(a); panels.append(a.reshape(600, 420, 4))
out = np.concatenate(panels, axis=1)
fig = bpy.data.images.new("fig", out.shape[1], out.shape[0])
fig.pixels.foreach_set(out.ravel())
fig.filepath_raw = C.image("fig_ch06_high_low.png"); fig.file_format = 'PNG'; fig.save()
print("Figure:", fig.size[0], "x", fig.size[1])
```

```text
High 89,856 tris, low 1,404 tris
Normal bake 1024 px in 0.3 s; detail texels (off-flat by > 5 deg): 8.0%
Figure: 1260 x 600
```

<figure markdown="span">
  ![Left: the 89,856-triangle Multires sculpt with elbow folds, a chest strap, a belt and knee pads. Middle: the 1,404-triangle game mesh, conformed to the sculpt, with its quad topology. Right: the game mesh with a normal map baked from the sculpt. The belt, strap and folds read under light, although the silhouette stays the game mesh's.](images/blender-advanced/fig_ch06_high_low.png){ loading=lazy }
  <figcaption>Left: the 89,856-triangle Multires sculpt with elbow folds, a chest strap, a belt and knee pads. Middle: the 1,404-triangle game mesh, conformed to the sculpt, with its quad topology. Right: the game mesh with a normal map baked from the sculpt. The belt, strap and folds read under light, although the silhouette stays the game mesh's.</figcaption>
</figure>

Three observations:

1. **8% of texels carry detail** (their normal tilts more than 5 degrees from flat). The rest of the map is the neutral light blue, which is typical: detail is concentrated on gear and folds.
2. **The normal map cannot change the silhouette.** Look at the belt's outline against the background: it is straight on the game mesh. If a feature changes the silhouette at game distance, it needs geometry, not a texture. Belts, pouches and pads on a hero character usually get a few hundred triangles of their own for this reason.
3. **The bake took well under a second** at one sample, because normal bakes need only one ray per texel. Chapter 7 covers cages, exploded bakes and the utility maps that take longer.

## 6.10 Common mistakes

| Mistake | Symptom | Fix |
| --- | --- | --- |
| Using Apply Base on a game mesh | The low poly floats several millimeters off the sculpt; bakes show waviness and halos | Use Conform Base (or `apply_heuristic=False`) when the base ships without subdivision |
| Sculpting bend-only folds into the bind pose | The straight arm looks crumpled in game | Keep bind-pose folds shallow; move pose folds to wrinkle maps |
| One loop at the elbow | Outer elbow kinks and the joint collapses in a bend | Three loops across hinge joints; test with a bend before UVs |
| Poles on joints | Pinching and star-shaped artifacts when the joint moves | Move poles to flat, rigid areas such as the chest and back |
| Back seam down the middle of the back | Visible seam behind the character, where the third-person camera looks | Hide it under a backpack or along a clothing seam, or move it to the sides |
| Uniform texel density on a character | Blurry face next to a crisp boot | Weight the face and hands up and the soles and inner clothing down |
| Mirroring the head or anything with text | Identical scars on both cheeks, mirrored letters | Mirror limbs and symmetric gear only |
| Retopology with a Shrinkwrap but no offset | Low poly cuts through the sculpt; bake rays start inside | 1 to 3 mm offset, Above Surface mode |
| Changing the base topology after the sculpt | Multires levels are lost or scrambled | Freeze the base topology before sculpting detail; use Sculpt Base Mesh for proportion changes |

## 6.11 Pro tips

- Save a **bend-test action** (elbows and knees to 110 degrees, shoulders raised, a deep crouch) with the base mesh file. Run it after every topology change.
- Keep sculpting face sets and UV seams in step. **Face Sets > Initialize Face Sets > By UV Seams** turns an existing UV layout into sculpt regions; the script in 6.8 goes the other way and puts seams on face set borders.
- Sculpt at the lowest level that holds the detail. Big forms at level 1 or 2, folds at 3 or 4, surface noise last. Detail added at a high level cannot be moved cleanly at a low level.
- Name the Multires levels' purpose in the file: viewport level 1 for speed, sculpt level as needed, render level at the bake source.
- For bakes from Multires, the manual's **Bake from Multires** option needs viewport level 0 and render level at the detail level. Selected to Active from a realized copy, as in 6.9, works with every bake type and is easier to script.
- Agree the texel densities in the art bible before UVs start, in pixels per meter per region, so that every character on the project matches.

## Exercises

1. **Four levels.** Change `ch06_multires.py` to add a fourth Multires level and a 1 mm fabric-weave noise on the torso at that level only. Report the triangle count at level 4, the time taken, and whether the 1,024 px normal bake in `ch06_highlow_figure.py` shows the weave. Explain the result in terms of texels per millimeter.
2. **Find the best elbow.** Extend `ch06_forearm_retopo.py` to test three joint layouts: loops at ±2.5 cm, ±4 cm and ±6 cm around the elbow pivot (always three loops at the joint). Print volume kept and outer kink for each at 110 degrees, and recommend one.
3. **Knee loops by hand.** Following the walkthrough in 6.7, retopologize the Scavenger's left leg from hip to ankle with three loops at the knee. Bend the shin 120 degrees backward and screenshot the knee from the side. Count your faces and compare with the 268 leg faces of the base mesh.
4. **Unmirror the head.** Change `ch06_uv_layout.py` so that only arms, hands, legs and boots are mirrored, while the head and torso keep their own UVs. Print the new densities and the used area, and compare them with the fully mirrored layout.
5. **Back seam visibility.** In the UI, unwrap the Scavenger's torso twice: once with the seam down the center of the back, once with seams down both sides under the arms. Apply a checker texture (book one, chapter 6) and render each from a typical third-person camera (2.5 m behind, 0.6 m above the head). Which seam is less visible, and what does each cost in stretch?
