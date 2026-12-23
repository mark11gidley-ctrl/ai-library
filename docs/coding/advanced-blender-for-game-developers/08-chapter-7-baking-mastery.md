# Chapter 7: Baking mastery


Book one's chapter 8 baked a normal map, ambient occlusion and a few material channels from one high-poly copy onto the Walker. That covers the happy path. Production bakes fail in more interesting ways: a tank bakes its neighbor's surface into its own normal map, bolts come out lopsided, a seam glows in the engine but not in Blender, a 2 k map shimmers at distance because its padding ran out, and the texture artist asks for curvature, thickness and ID maps you have never made. This chapter takes the Scavenger's air-tank backpack, a three-part prop, through a complete production bake: multi-object and exploded bakes, cages, skewing and its fixes, tangent space and the engines' conventions, utility maps, ORM channel packing, and the numbers for resolution and padding. Every problem is measured, not described.

The rule behind all of it: a bake is a measurement. Rays leave the low poly, hit the high poly, and record what they find. Every artifact is a ray that started in the wrong place, went in the wrong direction, hit the wrong surface, or wrote into a texel that the engine then reads differently. Once you think in rays, every fix in this chapter is obvious.

## 7.1 Where bakes go wrong

| Failure | Which rays are wrong | What it looks like | Fix (section) |
| --- | --- | --- | --- |
| Contamination | Rays from one part hit a neighboring part | Ghost shapes of the tank on the frame's back | Exploded bake (7.3) |
| Missed texels | Rays start inside the high poly, or never reach it | Black or flat holes | More extrusion, a cage (7.4) |
| Skewing | Rays leave at a slant because low-poly normals are averaged | Round bolts bake as ovals, slots lean | Support loops, split faces or a custom cage (7.5) |
| Hard-edge seams | Rays fan apart at a hard edge | A visible line along every hard edge in the engine | UV seam on every hard edge (7.5) |
| Tangent mismatch | Baker and engine disagree on the tangent basis | Smooth-shaded areas look dented; mirror seams | MikkTSpace in both, same triangulation (7.6) |
| Wrong green channel | Engine reads Y as down, baker wrote it as up | Light seems to come from below | Flip green on export or import (7.6) |
| Padding runs out | Mipmaps blend island pixels with background | Dark or colored seams at distance | Enough margin for the mip chain (7.9) |
| Vertical walls | Rays parallel to a wall never hit it | Bolt sides and slot walls missing | Taper or bevel walls on the high poly (7.5) |

## 7.2 Running project: the Scavenger's backpack

The backpack has three parts, each a pair of meshes in the same place:

| Part | Low poly | High poly detail |
| --- | --- | --- |
| Frame | 12-triangle box | Grid-subdivided, five vent slots cut with an Exact boolean, 4 mm bevels with hardened normals, four domed rivets |
| Tank | 16-sided cylinder, 60 triangles | 48-sided, 8 mm bevels, two rubber bands, a brass valve |
| Canister | 12-sided cylinder, 44 triangles | 32-sided, 4 mm bevels, five rubber ribs |

The low parts are joined into one game mesh, `Pack_low`, with an integer point attribute named `part` (0, 1, 2) so later scripts can pull the parts apart again. The high parts carry four materials (Paint, Steel, Rubber, Brass), which become the material ID map.

```python
# file: ch07_gear_prop.py
"""Chapter 7: the Scavenger's air-tank backpack as high- and low-poly pairs.

Three parts (frame, tank, canister), each with a low-poly game mesh and a
high-poly source carrying bevels, vents, bands, a valve and rivets. The high
parts use four materials, which become the material ID map. The low parts are
joined into one UV-mapped mesh with a 'part' attribute so later scripts can
explode it. Saves work/ch07_pack.blend.
"""
import math
import bpy
import bmesh
from mathutils import Matrix, Vector
import adv_common as C

C.reset()
MATS = {n: C.bsdf_color(bpy.data.materials.new(n), rgb, r, m) for n, rgb, r, m in [
    ("Paint", (0.75, 0.32, 0.08), 0.55, 0.0), ("Steel", (0.6, 0.6, 0.62), 0.35, 1.0),
    ("Rubber", (0.05, 0.05, 0.05), 0.85, 0.0), ("Brass", (0.8, 0.6, 0.25), 0.3, 1.0)]}


def cylinder(bm, r, depth, segs, loc, axis='Z', mat=0):
    rot = {'Z': Matrix(), 'X': Matrix.Rotation(math.pi / 2, 4, 'Y')}[axis]
    g = bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r, radius2=r, depth=depth,
                              matrix=Matrix.Translation(loc) @ rot)
    for f in {f for v in g["verts"] for f in v.link_faces}:
        f.material_index = mat
    return g


def box(bm, size, loc, mat=0):
    g = bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(loc) @ Matrix.Diagonal((*size, 1)))
    for f in {f for v in g["verts"] for f in v.link_faces}:
        f.material_index = mat
    return g


def finish(name, bm, mats, bevel=0.0, sharp_deg=35):
    for e in bm.edges:                                  # hard edges above the angle, smooth below
        e.smooth = not (e.is_manifold and e.calc_face_angle(0) > math.radians(sharp_deg))
    for f in bm.faces:
        f.smooth = True
    ob = C.mesh_object(name, bm)
    for m in mats:
        ob.data.materials.append(MATS[m])
    if bevel:
        b = ob.modifiers.new("Bevel", 'BEVEL')
        b.width, b.segments, b.limit_method, b.harden_normals = bevel, 3, 'ANGLE', True
        C.apply_all_modifiers(ob)
    return ob


TANK, CAN = Vector((-0.06, 0.13, 0.24)), Vector((0.13, 0.10, 0.16))
# ---- low poly: the game meshes
lows = []
bm = bmesh.new(); box(bm, (0.36, 0.06, 0.48), (0, 0, 0.24)); lows.append(finish("Frame_low", bm, ["Paint"]))
bm = bmesh.new(); cylinder(bm, 0.09, 0.42, 16, TANK); lows.append(finish("Tank_low", bm, ["Paint"]))
bm = bmesh.new(); cylinder(bm, 0.05, 0.22, 12, CAN); lows.append(finish("Canister_low", bm, ["Paint"]))

# ---- high poly: bevels, vents, bands, a valve, rivets
bm = bmesh.new(); box(bm, (0.36, 0.06, 0.48), (0, 0, 0.24))
# An even grid first: Pointiness (the curvature bake) is per vertex, so long thin
# triangles across a big n-gon would smear it. Then cut the vents, then bevel.
bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=11, use_grid_fill=True)
frame = finish("Frame_high", bm, ["Paint", "Steel"])
cut = bmesh.new()
for i in range(5):                                       # five vent slots in the front face
    box(cut, (0.2, 0.03, 0.016), (0, -0.03, 0.30 + i * 0.03))
cutter = finish("VentCutter", cut, ["Paint"])
bo = frame.modifiers.new("Vents", 'BOOLEAN'); bo.object, bo.operation, bo.solver = cutter, 'DIFFERENCE', 'EXACT'
bv = frame.modifiers.new("Bevel", 'BEVEL')
bv.width, bv.segments, bv.limit_method, bv.harden_normals = 0.004, 3, 'ANGLE', True
C.apply_all_modifiers(frame); bpy.data.objects.remove(cutter)
bm = bmesh.new(); bm.from_mesh(frame.data)
for x in (-0.15, 0.15):
    for z in (0.03, 0.45):                               # rivets on the front corners
        g = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.008,
                                       matrix=Matrix.Translation((x, -0.032, z)))
        for f in {f for v in g["verts"] for f in v.link_faces}:
            f.material_index, f.smooth = 1, True
bm.to_mesh(frame.data); bm.free()

bm = bmesh.new()
cylinder(bm, 0.09, 0.42, 48, TANK, mat=0)
for dz in (-0.12, 0.12):                                 # two rubber bands around the tank
    cylinder(bm, 0.096, 0.03, 48, TANK + Vector((0, 0, dz)), mat=1)
cylinder(bm, 0.02, 0.05, 24, TANK + Vector((0, 0, 0.235)), mat=2)     # valve
tank = finish("Tank_high", bm, ["Paint", "Rubber", "Brass"], bevel=0.008)

bm = bmesh.new()
cylinder(bm, 0.05, 0.22, 32, CAN, mat=0)
for k in range(5):                                       # ribs
    cylinder(bm, 0.054, 0.012, 32, CAN + Vector((0, 0, -0.08 + k * 0.04)), mat=1)
can = finish("Canister_high", bm, ["Steel", "Rubber"], bevel=0.004)
highs = [frame, tank, can]

# ---- join the lows into one game mesh with a 'part' attribute, then UVs
for i, ob in enumerate(lows):
    a = ob.data.attributes.new("part", 'INT', 'POINT')
    a.data.foreach_set("value", [i] * len(ob.data.vertices))
bpy.ops.object.select_all(action='DESELECT')
for ob in lows:
    ob.select_set(True)
bpy.context.view_layer.objects.active = lows[0]
bpy.ops.object.join()
low = bpy.context.active_object; low.name = "Pack_low"
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=math.radians(35), island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')
for ob in highs:
    ob.data.name = ob.name
part = low.data.attributes["part"].data
print(f"{'part':10s} {'low tris':>8s} {'high tris':>9s}")
for i, (name, h) in enumerate(zip(("frame", "tank", "canister"), highs)):
    n = sum(len(p.vertices) - 2 for p in low.data.polygons if part[p.vertices[0]].value == i)
    print(f"{name:10s} {n:8d} {C.tri_count(h):9,d}")
print(f"Pack_low: {C.tri_count(low)} triangles, UV map {low.data.uv_layers[0].name!r}; "
      f"high total {sum(C.tri_count(h) for h in highs):,} triangles")
bpy.ops.wm.save_as_mainfile(filepath=C.work("ch07_pack.blend"))
```

```text
part       low tris high tris
frame            12     4,538
tank             60     2,672
canister         44     3,048
Pack_low: 116 triangles, UV map 'UVMap'; high total 10,258 triangles
```

A 116-triangle game mesh carries the detail of 10,258 triangles: 88 times fewer. Two modeling choices in the high poly matter for baking and are worth copying:

1. **The frame is grid-subdivided before the boolean.** The curvature bake (7.7) reads Cycles' Pointiness, which is computed per vertex. A large flat n-gon fanned into long, thin triangles smears it across the whole face. An even grid keeps it local.
2. **Bevels use Harden Normals.** Without it, the large flat faces next to a bevel shade with a slight gradient on the high poly itself, and the bake faithfully copies that gradient into the normal map. Section 7.5 shows the effect on a measured plate.

## 7.3 Multi-object and exploded bakes

**Selected to Active** bakes from every selected object onto the active one, so a multi-part prop can bake in one pass. The danger is that a ray leaving one part hits a different part's high poly. On the backpack, the frame's back face is one centimeter from the tank's front, and a 2 cm extrusion starts the frame's rays inside the tank.

The cure is an **exploded bake**: move each part's low and high pair apart (or bake each pair alone), bake, and move them back. The script does this with the `part` attribute, moving part *i* by 1.5 m along X in both meshes, which is far beyond any ray length. It bakes five variants at 1,024 px and compares them texel by texel. To know which texel belongs to which part, it first bakes the `part` attribute itself as emission through an **Attribute** node: a useful trick for any per-texel mask.

```python
# file: ch07_exploded_bake.py
"""Chapter 7: multi-object normal bakes in place, with a ray limit, exploded, and
with a generated cage. Counts missed texels and texels contaminated by a
neighboring part. Opens work/ch07_pack.blend; saves the exploded normal map."""
import time
import numpy as np
import bpy
from mathutils import Vector
import adv_common as C

SIZE = 1024
bpy.ops.wm.open_mainfile(filepath=C.work("ch07_pack.blend"))
s = bpy.context.scene
s.render.engine, s.cycles.device, s.cycles.samples = 'CYCLES', 'CPU', 1
low = bpy.data.objects["Pack_low"]
highs = [bpy.data.objects[n] for n in ("Frame_high", "Tank_high", "Canister_high")]
game = bpy.data.materials.new("Pack_Game")
low.data.materials.clear(); low.data.materials.append(game)
target = game.node_tree.nodes.new("ShaderNodeTexImage"); game.node_tree.nodes.active = target
part = np.array([d.value for d in low.data.attributes["part"].data])
OFFSET = Vector((1.5, 0, 0))                     # 1.5 m between parts: far beyond any ray


def pixels(img):
    a = np.empty(SIZE * SIZE * 4, np.float32); img.pixels.foreach_get(a)
    return a.reshape(-1, 4)[:, :3]


def explode(sign):
    co = np.empty(len(low.data.vertices) * 3); low.data.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3); co[:, 0] += sign * part * OFFSET.x
    low.data.vertices.foreach_set("co", co.ravel()); low.data.update()
    for i, h in enumerate(highs):
        h.location += sign * i * OFFSET


def make_cage(dist):
    """A copy of the low poly pushed out along its (smooth) vertex normals."""
    cage = low.copy(); cage.data = low.data.copy(); C.link(cage); cage.name = "Pack_cage"
    co = np.empty(len(cage.data.vertices) * 3); cage.data.vertices.foreach_get("co", co)
    n = np.empty_like(co); cage.data.vertex_normals.foreach_get("vector", n)
    cage.data.vertices.foreach_set("co", co + n * dist); cage.data.update()
    return cage


def bake(name, exploded=False, ray=0.0, cage_dist=0.0):
    img = bpy.data.images.new(name, SIZE, SIZE); img.colorspace_settings.name = "Non-Color"
    target.image = img
    if exploded:
        explode(+1)
    cage = make_cage(cage_dist) if cage_dist else None
    bpy.ops.object.select_all(action='DESELECT')
    for h in highs:
        h.select_set(True)
    low.select_set(True); bpy.context.view_layer.objects.active = low
    t = time.perf_counter()
    bpy.ops.object.bake(type='NORMAL', normal_space='TANGENT', use_selected_to_active=True,
                        cage_extrusion=0.02, max_ray_distance=ray, margin=0,
                        use_cage=cage is not None, cage_object=cage.name if cage else "")
    secs = time.perf_counter() - t
    if cage:
        bpy.data.objects.remove(cage)
    if exploded:
        explode(-1)
    return img, secs


# Island coverage and part id per texel: bake the 'part' attribute as emission
# from the low poly alone, as (part + 1) / 4 so that empty texels stay 0 and the
# values fit an 8-bit, Non-Color image.
cover_img = bpy.data.images.new("cover", SIZE, SIZE); target.image = cover_img
cover_img.colorspace_settings.name = "Non-Color"
nt = game.node_tree
attr = nt.nodes.new("ShaderNodeAttribute"); attr.attribute_name = "part"
add = nt.nodes.new("ShaderNodeMath"); add.operation = 'MULTIPLY_ADD'
add.inputs[1].default_value, add.inputs[2].default_value = 0.25, 0.25
emit = nt.nodes.new("ShaderNodeEmission")
nt.links.new(attr.outputs["Factor"], add.inputs[0]); nt.links.new(add.outputs[0], emit.inputs["Color"])
out = nt.nodes["Material Output"]; keep = out.inputs["Surface"].links[0].from_socket
nt.links.new(emit.outputs[0], out.inputs["Surface"])
bpy.ops.object.select_all(action='DESELECT'); low.select_set(True); bpy.context.view_layer.objects.active = low
bpy.ops.object.bake(type='EMIT', use_selected_to_active=False, margin=0)
nt.links.new(keep, out.inputs["Surface"])
part_px = np.rint(pixels(cover_img)[:, 0] * 4).astype(int) - 1      # -1 = empty
covered = part_px >= 0
print(f"Island coverage: {covered.mean():.1%} of {SIZE} x {SIZE} texels")

runs = {"in place": {}, "in place, ray limit 3 cm": {"ray": 0.03}, "exploded": {"exploded": True},
        "in place, cage 2 cm": {"cage_dist": 0.02}, "exploded, cage 2 cm": {"exploded": True, "cage_dist": 0.02}}
maps, times = {}, {}
for label, kw in runs.items():
    img, times[label] = bake(label, **kw)
    maps[label] = pixels(img)


def differs(a, b):
    """Texels whose normals differ by more than 10 degrees, as a share of covered texels."""
    na, nb = maps[a] * 2 - 1, maps[b] * 2 - 1
    cos = (na * nb).sum(1) / (np.linalg.norm(na, axis=1) * np.linalg.norm(nb, axis=1) + 1e-6)
    bad = covered & (cos < np.cos(np.radians(10)))
    return bad.sum() / covered.sum(), [bad[part_px == i].sum() / (part_px == i).sum() for i in range(3)]


missed = {k: (covered & (v.sum(1) < 0.05)).sum() / covered.sum() for k, v in maps.items()}
print("Missed texels:", ", ".join(f"{k} {v:.2%}" for k, v in missed.items()))
print(f"{'comparison':44s} {'all':>6s} {'frame':>6s} {'tank':>6s} {'can':>6s}")
for a, b, why in (("in place", "exploded", "neighbors leaking in (extrusion)"),
                  ("in place, ray limit 3 cm", "exploded", "neighbors leaking in (ray limit)"),
                  ("in place, cage 2 cm", "exploded, cage 2 cm", "neighbors leaking in (cage)"),
                  ("exploded", "exploded, cage 2 cm", "extrusion vs cage, no neighbors")):
    tot, per = differs(a, b)
    print(f"{why:44s} {tot:6.1%} " + " ".join(f"{p:6.1%}" for p in per))
print(f"Bake times: {min(times.values()):.1f} to {max(times.values()):.1f} s at {SIZE} px, 1 sample")
img = bpy.data.images["exploded"]
img.filepath_raw = C.work("Pack_normal.png"); img.file_format = 'PNG'; img.save()
print("Parts back in place:", all(h.location.length < 1e-6 for h in highs),
      "| low max x", round(max(v.co.x for v in low.data.vertices), 3))
```

```text
Island coverage: 70.9% of 1024 x 1024 texels
Missed texels: in place 0.00%, in place, ray limit 3 cm 0.00%, exploded 0.00%, in place, cage 2 cm 0.00%, exploded, cage 2 cm 0.00%
comparison                                      all  frame   tank    can
neighbors leaking in (extrusion)               8.5%   8.3%  11.3%   0.0%
neighbors leaking in (ray limit)               8.6%   8.3%  11.5%   0.0%
neighbors leaking in (cage)                    3.9%   3.0%   6.5%   0.0%
extrusion vs cage, no neighbors                8.4%   6.3%   8.9%  17.6%
Bake times: 0.6 to 0.6 s at 1024 px, 1 sample
Parts back in place: True | low max x 0.18
```

What the comparison shows:

1. **In place, 8.5% of all texels changed by more than 10 degrees** compared with the exploded bake, and 11.3% of the tank's texels. That is the tank's front picking up the frame and the frame's back picking up the tank: wrong detail that a texture artist would have to paint out.
2. **A ray limit does not help here** (8.6%). Max Ray Distance caps how far a ray travels, but contamination at a contact happens because the ray *starts* inside the neighbor. Ray limits help with parts that are close but not touching, such as a strap floating 4 cm off a body.
3. **A cage reduces but does not remove it** (3.9%), because the cage's rays converge toward the low surface from a smoother shell.
4. **Extrusion and cage disagree by 8.4% even with no neighbors.** They are two different ray patterns: extrusion pushes start points out along vertex normals and shoots back along them; a cage shoots from each cage point to the matching point on the low poly. Neither is "right" in general. The canister, with its five ribs close to the low surface, differs most (17.6%).
5. **The canister has no contamination** (0.0%), because it does not touch anything. Explode only what touches, if you prefer: it is the contacts that matter.

**Ambient occlusion is the exception.** Contact shadows between parts that never move relative to each other are real and wanted: the tank should darken the frame where they meet. Bake AO **in place** for rigid assemblies and **exploded** for parts that move or detach, such as a hatch or a removable canister. The utility-map script in 7.7 bakes AO in place for that reason. Production bakers often go further and bake AO "by mesh name", letting each part occlude only itself plus a chosen list.

## 7.4 Extrusion, cages and ray distance

Blender offers three controls over where rays start and how far they go. The operator descriptions in 5.3 are precise:

| Setting | What it does | Use it when |
| --- | --- | --- |
| **Extrusion** (`cage_extrusion`) | "Inflate the active object by the specified distance for baking" | Always; start at the largest distance between low and high, plus a few millimeters |
| **Max Ray Distance** (`max_ray_distance`) | "The maximum ray distance for matching points between the active and selected objects. If zero, there is no limit" | Nearby but separate surfaces that should not be reached |
| **Cage** (`use_cage`, `cage_object`) | "Cast rays to active object from a cage" | Hard-edged or complex lows where extrusion leaves gaps or skews |

The manual adds two warnings. First, the cage must have the same topology (face count and order) as the low poly. Second, without a cage "the rays will conform to the mesh normals", which "produces glitches on the edges, but it is a preferable method when baking into planes to avoid the need of adding extra loops around the edges."

A generated cage is easy to make: copy the low poly and push each vertex along its averaged vertex normal by a fixed distance, as `make_cage()` does in the script. Push by more than the deepest high-poly detail above the low surface (bands, valves), and less than half the gap to the nearest neighbor. For the backpack, 2 cm. In a production file, keep the cage as an object named after the low poly (`Pack_low_cage`), hide it, and edit it by hand where it pokes through the high poly: pull vertices out around the valve, push them in where two parts meet.

Missed texels were 0.00% in every variant above because the extrusion reached past every detail. Book one's boulder needed 12 cm of extrusion because its cracks went deep below the low surface. The script's black-texel test (`raw.sum() < 0.05` inside the islands) is worth keeping in every bake script: a single percentage tells you whether the extrusion is long enough.

## 7.5 Skewed details and hard edges

**Skewing** happens when rays leave the low poly at a slant. A box whose eight vertices are shared by three faces each has vertex normals pointing diagonally outward at 55 degrees. Rays near the edges of each face lean outward, so a round bolt near an edge is seen from an angle and bakes as an oval displaced toward the edge.

The test script bakes five domed bolts (10 mm radius, 6 mm tall) on a bevelled 30 cm plate onto five versions of the same box and measures two things: how far each bolt's baked footprint is from where it should be, and how much of the flat top carries a compensating gradient in the normal map.

```python
# file: ch07_skew.py
"""Chapter 7: skewed details. Bolts on a bevelled plate baked onto four low polys:
all smooth, hard edges, smooth with support loops, and smooth with weighted
normals. Measures how far each bolt lands from where it should, in millimetres,
and how much of the flat top carries a compensating gradient."""
import math
import numpy as np
import bpy
import bmesh
from mathutils import Matrix
import adv_common as C

SIZE, W, H = 512, 0.30, 0.10                       # texture px, plate width and height (m)
U0, US = 0.02, 0.60                                # top face occupies u, v in [0.02, 0.62]
C.reset()
s = bpy.context.scene
s.render.engine, s.cycles.device, s.cycles.samples = 'CYCLES', 'CPU', 1
BOLTS = [(0.0, 0.0), (0.12, 0.0), (0.0, 0.12), (-0.12, -0.12), (0.12, 0.12)]

bm = bmesh.new()                                   # high: bevelled plate, flat top
bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Diagonal((W, W, H, 1)))
plain = C.mesh_object("Plate_plain", bm)
bv = plain.modifiers.new("Bevel", 'BEVEL')
bv.width, bv.segments, bv.harden_normals = 0.01, 4, True          # keeps the top's normals flat
C.apply_all_modifiers(plain)
bolts = plain.copy(); bolts.data = plain.data.copy(); C.link(bolts); bolts.name = "Plate_bolts"
bm = bmesh.new(); bm.from_mesh(bolts.data)
for x, y in BOLTS:                                 # five domed bolt heads, 10 mm radius, 6 mm tall
    bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=12, radius=1.0,
                              matrix=Matrix.Translation((x, y, H / 2)) @ Matrix.Diagonal((0.01, 0.01, 0.006, 1)))
bm.to_mesh(bolts.data); bm.free()


def make_low(name, support=False, hard=False, weighted=False, split=False):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Diagonal((W, W, H, 1)))
    if support:                                    # loops 1 cm in from every edge
        for axis, half in ((0, W / 2), (1, W / 2), (2, H / 2)):
            for sgn in (-1, 1):
                geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
                bmesh.ops.bisect_plane(bm, geom=geom, plane_co=[sgn * (half - 0.01) if i == axis else 0 for i in range(3)],
                                       plane_no=[1.0 if i == axis else 0.0 for i in range(3)])
    if split:                                      # every face its own island of geometry
        bmesh.ops.split_edges(bm, edges=bm.edges[:])
    bm.normal_update()
    for f in bm.faces:
        f.smooth = True
    for e in bm.edges:
        e.smooth = not hard
    uv = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:                             # top: planar map we can invert; others: tucked away
        for lp in f.loops:
            x, y, z = lp.vert.co
            if f.normal.z > 0.5:
                lp[uv].uv = (U0 + (x / W + 0.5) * US, U0 + (y / W + 0.5) * US)
            else:
                lp[uv].uv = (0.7 + 0.25 * (x / W + 0.5), 0.7 + 0.25 * (z / H + 0.5))
    ob = C.mesh_object(name, bm)
    if weighted:
        wn = ob.modifiers.new("WeightedNormal", 'WEIGHTED_NORMAL'); wn.mode = 'FACE_AREA'
    mat = bpy.data.materials.new(name); ob.data.materials.append(mat)
    img = bpy.data.images.new(name, SIZE, SIZE); img.colorspace_settings.name = "Non-Color"
    n = mat.node_tree.nodes.new("ShaderNodeTexImage"); n.image = img; mat.node_tree.nodes.active = n
    return ob, img


lows = {"all smooth": make_low("Low_smooth"), "hard edges": make_low("Low_hard", hard=True),
        "split faces": make_low("Low_split", split=True),
        "support loops": make_low("Low_support", support=True),
        "weighted normals": make_low("Low_weighted", weighted=True)}
uu = (np.arange(SIZE) + 0.5) / SIZE
X = ((uu - U0) / US - 0.5) * W                     # metres along x for each pixel column
print(f"{'low poly':17s} {'verts':>5s} {'mean bolt shift':>15s} {'worst':>6s} {'top with gradient':>17s}")


def bake(low, img, high):
    bpy.ops.object.select_all(action='DESELECT'); high.select_set(True); low.select_set(True)
    bpy.context.view_layer.objects.active = low
    bpy.ops.object.bake(type='NORMAL', normal_space='TANGENT', use_selected_to_active=True,
                        cage_extrusion=0.015, margin=4)
    a = np.empty(SIZE * SIZE * 4, np.float32); img.pixels.foreach_get(a)
    n = a.reshape(SIZE, SIZE, 4)[..., :3] * 2 - 1
    return n / np.linalg.norm(n, axis=2, keepdims=True)


for label, (low, img) in lows.items():
    base, full = bake(low, img, plain), bake(low, img, bolts)
    tilt = np.degrees(np.arccos(np.clip(base[..., 2], -1, 1)))      # the plate alone
    bolt = np.degrees(np.arccos(np.clip((base * full).sum(2), -1, 1))) > 15   # what the bolts changed
    shifts, near = [], np.zeros((SIZE, SIZE), bool)
    for bx, by in BOLTS:
        win = (np.abs(X[None, :] - bx) < 0.025) & (np.abs(X[:, None] - by) < 0.025)
        near |= win
        ys, xs = np.nonzero(win & bolt)
        shifts.append(math.hypot(X[xs].mean() - bx, X[ys].mean() - by) * 1000)
    top = (np.abs(X[None, :]) < W / 2 - 0.012) & (np.abs(X[:, None]) < W / 2 - 0.012) & ~near
    print(f"{label:17s} {len(low.data.vertices):5d} {np.mean(shifts):12.1f} mm {max(shifts):4.1f} mm "
          f"{(tilt[top] > 3).mean():16.1%}")
```

```text
low poly          verts mean bolt shift  worst top with gradient
all smooth            8          0.6 mm  0.7 mm           100.0%
hard edges            8          0.6 mm  0.8 mm             0.0%
split faces          24          0.1 mm  0.1 mm             0.0%
support loops        56          0.1 mm  0.1 mm             0.0%
weighted normals      8          0.5 mm  0.6 mm           100.0%
```

Reading the table:

1. **All smooth**: bolts shifted 0.6 mm on average, and 100% of the top carries a gradient. The map is correcting the low poly's smooth shading back to flat. That works in Blender, and works in an engine only if its tangent basis matches exactly (7.6).
2. **Hard edges**: the shading is flat, so the gradient is gone (0%), but the bolts still shift 0.6 mm. Marking edges sharp changes the shading normals but not the extrusion, which still uses averaged vertex normals. This is easy to miss: hard edges alone do not stop skewing in Blender.
3. **Split faces**: every face has its own vertices, so extrusion goes straight out: no skew, no gradient. The cost is that rays from neighboring faces fan apart at each edge, leaving the bevel between them unsampled. That is the "glitches on the edges" the manual mentions. Use it for flat panels and planes, not for whole models.
4. **Support loops**: two loops 1 cm in from every edge keep the averaged normals near the edges and straight everywhere else. No skew, no gradient, at the cost of 48 extra vertices. This is the classic fix and the one that works in every baker.
5. **Weighted normals** (face area) on a bare box reduce the tilt but do not remove it: 0.5 mm shift and a gradient everywhere. Weighted normals work when the low poly has bevels or support loops for the weights to act on, which is how book one used them.

The practical rule for hard-surface game meshes: **every hard edge on the low poly is also a UV seam**, and every UV seam bounding a hard edge gets its own padding. Then the normal map does not need to bend shading across the edge, and the engine's tangents cannot disagree about it. For large flat panels, add support loops or bake with a hand-edited cage.

**Vertical walls do not bake.** A ray travelling straight down a wall never hits it. In a first version of the test, flat-topped cylindrical bolts with vertical sides were invisible to straight rays and showed only their rims to slanted ones. Give high-poly details a taper, a bevel or a dome (45 degrees is the usual guide), so their sides face the rays.

## 7.6 Tangent space, MikkTSpace and the engines

A tangent-space normal map stores directions relative to each surface point's tangent, bitangent and normal. The texture is only correct if the engine reconstructs **exactly the same tangent frame** that the baker used. Two things have to match:

1. **The tangent algorithm.** Blender bakes in **MikkTSpace**, the de facto standard by Morten Mikkelsen. The glTF 2.0 specification says that when tangents are not stored, "client implementations SHOULD calculate tangents using default MikkTSpace algorithms". The Polycount wiki's normal-map reference calls a matched ("synced") tangent basis between baker and engine the requirement for seam-free results. Most current engines use MikkTSpace by default or offer it; check the model importer's tangent setting. Alternatively, export Blender's own tangents (the glTF exporter's **Tangents** option, `export_tangents`) so the engine does not recompute them.
2. **The triangulation.** Tangents are computed per triangle. If Blender split a quad along one diagonal and the engine splits it along the other, shading changes slightly across that quad. Triangulate before the final bake (a **Triangulate** modifier at the bottom of the low poly's stack, kept for export), so both use the same triangles.

**The green channel.** Normal maps also differ in which way green points. OpenGL style (Y+) means green up; DirectX style (Y-) means green down. Unity's manual states that "Unity uses Y+ normal maps, sometimes known as OpenGL format", and Godot's says it "requires the normal map to use the X+, Y+ and Z+ coordinates, this is known as OpenGL style". The Polycount wiki lists Unreal Engine as Y- (DirectX style). Blender bakes Y+.

| Destination | Expects | From a Blender bake |
| --- | --- | --- |
| glTF viewers, three.js, Godot | Y+ (OpenGL) | Use as baked |
| Unity (Built-in, URP, HDRP) | Y+ | Use as baked; the importer's Flip Green Channel exists for other sources |
| Unreal Engine | Y- (DirectX) | Flip green, or tick **Flip Green Channel** on the texture asset |
| Blender itself | Y+ by default | 5.3's Normal Map node has a **Convention** option (OpenGL or DirectX) for maps from other tools |

Flipping green is one line of NumPy (`dx[..., 1] = 1 - dx[..., 1]`), which the next script does. The Normal Map node's `convention` property, new in the 5.x series, reads DirectX-style maps directly, which saves keeping two copies of downloaded textures.

**Mirrored UVs** (chapter 6) flip the tangent basis on one side. MikkTSpace handles that with a per-vertex bitangent sign, but the mirror line still needs a UV seam, and on very low-poly meshes a faint seam often remains. Offset mirrored islands by exactly 1.0 in U (into the next tile) if your engine needs them to be distinct for lightmaps, and keep them overlapping otherwise.

## 7.7 Utility maps

Texture artists build materials from masks. Bake these maps with the normal map and give them to whoever textures the asset:

| Map | What it encodes | How Blender bakes it | Used for |
| --- | --- | --- | --- |
| Ambient occlusion | Cavities and contacts | AO bake type, 32 to 128 samples, in place | ORM red channel; dirt masks |
| Curvature | Convex edges bright, concave dark | Emission of Geometry > **Pointiness** (Cycles only), remapped from 0.4 to 0.6 | Edge wear, chipped paint, dust in creases |
| Thickness | How thin the mesh is under each texel | Emission of an **Ambient Occlusion** node with **Inside** and **Only Local** on, inverted | Subsurface scattering, light through thin rubber, edge wear on thin plates |
| Height gradient | Bottom-to-top position | Emission of Geometry > Position Z, remapped over the prop's height | Dirt rising from the ground, rust running down |
| Position | Surface position in meters | **Position** bake type (world space, per the 5.3 manual), into a float image | Gradients in any direction, procedural effects in the engine |
| Material ID | One flat color per high-poly material | Emission of a constant color per material | Masks for each material layer in a texturing tool |

All emission-based maps use one pattern: temporarily wire a small node chain into an Emission shader on **every high-poly material**, bake **Emit** with Selected to Active, and restore the original links. The script's `bake()` function takes a callback that builds the chain, so each map is a few lines. It then packs **ORM**, flips a DirectX copy of the normal map, saves eleven PNGs and builds the figure.

```python
# file: ch07_utility_maps.py
"""Chapter 7: a full texture set for the backpack, baked from the high poly.

Normal (OpenGL and DirectX), ambient occlusion, curvature (Pointiness),
thickness (inside AO), height gradient, material ID, base color, and an ORM
map packed with NumPy. Saves PNGs to work/textures/ and a figure grid."""
import os
import time
import numpy as np
import bpy
from mathutils import Vector
import adv_common as C

SIZE = 1024
bpy.ops.wm.open_mainfile(filepath=C.work("ch07_pack.blend"))
s = bpy.context.scene
s.render.engine, s.cycles.device = 'CYCLES', 'CPU'
low = bpy.data.objects["Pack_low"]
highs = [bpy.data.objects[n] for n in ("Frame_high", "Tank_high", "Canister_high")]
game = bpy.data.materials.new("Pack_Game")
low.data.materials.clear(); low.data.materials.append(game)
target = game.node_tree.nodes.new("ShaderNodeTexImage"); game.node_tree.nodes.active = target
part = np.array([d.value for d in low.data.attributes["part"].data])
os.makedirs(C.work("textures"), exist_ok=True)
ID_COLORS = {"Paint": (1, 0, 0), "Steel": (0, 1, 0), "Rubber": (0, 0, 1), "Brass": (1, 1, 0)}


def explode(sign):
    co = np.empty(len(low.data.vertices) * 3); low.data.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3); co[:, 0] += sign * part * 1.5
    low.data.vertices.foreach_set("co", co.ravel()); low.data.update()
    for i, h in enumerate(highs):
        h.location.x += sign * i * 1.5


def bake(name, kind, samples=1, exploded=True, emit=None, color=False, **kw):
    """Selected-to-active bake into a new image. emit(nt, mat) returns a socket
    that is shown as emission on every high-poly material during the bake."""
    img = bpy.data.images.new(name, SIZE, SIZE)
    img.colorspace_settings.name = "sRGB" if color else "Non-Color"
    target.image = img; s.cycles.samples = samples
    saved = []
    if emit:
        for mat in {m for h in highs for m in h.data.materials}:
            nt = mat.node_tree; out = nt.nodes["Material Output"]
            saved.append((nt, out.inputs["Surface"].links[0].from_socket))
            e = nt.nodes.new("ShaderNodeEmission"); e.name = "TMP_EMIT"
            nt.links.new(emit(nt, mat), e.inputs["Color"]); nt.links.new(e.outputs[0], out.inputs["Surface"])
    if exploded:
        explode(+1)
    bpy.ops.object.select_all(action='DESELECT')
    for h in highs:
        h.select_set(True)
    low.select_set(True); bpy.context.view_layer.objects.active = low
    t = time.perf_counter()
    bpy.ops.object.bake(type=kind, use_selected_to_active=True, cage_extrusion=0.02, margin=16, **kw)
    secs = time.perf_counter() - t
    if exploded:
        explode(-1)
    for nt, sock in saved:
        nt.links.new(sock, nt.nodes["Material Output"].inputs["Surface"]); nt.nodes.remove(nt.nodes["TMP_EMIT"])
    a = np.empty(SIZE * SIZE * 4, np.float32); img.pixels.foreach_get(a)
    print(f"{name:14s} {kind:9s} {samples:3d} spp {secs:5.1f} s   mean {a.reshape(-1, 4)[:, :3].mean():.3f}")
    return img, a.reshape(SIZE, SIZE, 4)


def node(nt, kind, **props):
    n = nt.nodes.new(kind); n.name = "TMP_" + n.name
    for k, v in props.items():
        setattr(n, k, v)
    return n


def curvature(nt, mat):                   # Pointiness: convex > 0.5 > concave (Cycles only)
    g = node(nt, "ShaderNodeNewGeometry")
    r = node(nt, "ShaderNodeMapRange"); r.inputs["From Min"].default_value, r.inputs["From Max"].default_value = 0.4, 0.6
    nt.links.new(g.outputs["Pointiness"], r.inputs["Value"]); return r.outputs["Result"]


def thickness(nt, mat):                   # AO cast inward: thin walls read bright
    ao = node(nt, "ShaderNodeAmbientOcclusion", inside=True, only_local=True, samples=16)
    ao.inputs["Distance"].default_value = 0.1
    inv = node(nt, "ShaderNodeMath", operation='SUBTRACT'); inv.inputs[0].default_value = 1.0
    nt.links.new(ao.outputs["AO"], inv.inputs[1]); return inv.outputs[0]


def height(nt, mat):                      # 0 at the bottom of the pack, 1 at the top (0.5 m)
    g = node(nt, "ShaderNodeNewGeometry"); sep = node(nt, "ShaderNodeSeparateXYZ")
    r = node(nt, "ShaderNodeMapRange"); r.inputs["From Max"].default_value = 0.5
    nt.links.new(g.outputs["Position"], sep.inputs[0]); nt.links.new(sep.outputs["Z"], r.inputs["Value"])
    return r.outputs["Result"]


def material_id(nt, mat):
    rgb = node(nt, "ShaderNodeRGB"); rgb.outputs[0].default_value = (*ID_COLORS[mat.name], 1)
    return rgb.outputs[0]


def metallic(nt, mat):
    v = node(nt, "ShaderNodeValue"); v.outputs[0].default_value = nt.nodes["Principled BSDF"].inputs["Metallic"].default_value
    return v.outputs[0]


maps = {}
maps["normal"] = bake("Pack_N", 'NORMAL', normal_space='TANGENT')
maps["ao"] = bake("Pack_AO", 'AO', samples=64, exploded=False)      # in place: contact shadows wanted
maps["curvature"] = bake("Pack_Curvature", 'EMIT', emit=curvature)
maps["thickness"] = bake("Pack_Thickness", 'EMIT', samples=32, emit=thickness)
maps["height"] = bake("Pack_Height", 'EMIT', emit=height, exploded=False)   # world Z: bake in place
maps["id"] = bake("Pack_ID", 'EMIT', emit=material_id, color=True)
maps["base"] = bake("Pack_BaseColor", 'DIFFUSE', pass_filter={'COLOR'}, color=True)
maps["rough"] = bake("Pack_Roughness", 'ROUGHNESS')
maps["metal"] = bake("Pack_Metallic", 'EMIT', emit=metallic)

# ORM: occlusion in R, roughness in G, metallic in B (glTF reads G and B; R is for engines).
orm = np.ones((SIZE, SIZE, 4), np.float32)
orm[..., 0], orm[..., 1], orm[..., 2] = (maps[k][1][..., 0] for k in ("ao", "rough", "metal"))
dx = maps["normal"][1].copy(); dx[..., 1] = 1.0 - dx[..., 1]         # DirectX: flip green
for name, arr in (("Pack_ORM", orm), ("Pack_N_DX", dx)):
    img = bpy.data.images.new(name, SIZE, SIZE); img.colorspace_settings.name = "Non-Color"
    img.pixels.foreach_set(arr.ravel()); maps[name] = (img, arr)
for img, _ in maps.values():
    img.filepath_raw = C.work(f"textures/{img.name}.png"); img.file_format = 'PNG'; img.save()
total = sum(os.path.getsize(C.work(f"textures/{i.name}.png")) for i, _ in maps.values()) / 2**20
print(f"Saved {len(maps)} PNGs, {total:.1f} MB; ORM channel means R {orm[..., 0].mean():.2f} "
      f"G {orm[..., 1].mean():.2f} B {orm[..., 2].mean():.2f}; DX green mean {dx[..., 1].mean():.3f}")

# Figure: eight maps in a 4 x 2 grid, 256 px each.
order = ["normal", "Pack_N_DX", "ao", "curvature", "thickness", "height", "id", "Pack_ORM"]
tiles = [maps[k][1][::SIZE // 256, ::SIZE // 256] for k in order]
grid = np.concatenate([np.concatenate(tiles[4:], axis=1), np.concatenate(tiles[:4], axis=1)], axis=0)
fig = bpy.data.images.new("fig", grid.shape[1], grid.shape[0])
fig.colorspace_settings.name = "Non-Color"           # write the stored values as they are
fig.pixels.foreach_set(grid.ravel())
fig.filepath_raw = C.image("fig_ch07_baked_maps.png"); fig.file_format = 'PNG'; fig.save()
```

```text
Pack_N         NORMAL      1 spp   0.6 s   mean 0.656
Pack_AO        AO         64 spp  11.8 s   mean 0.617
Pack_Curvature EMIT        1 spp   0.8 s   mean 0.528
Pack_Thickness EMIT       32 spp  21.6 s   mean 0.613
Pack_Height    EMIT        1 spp   0.7 s   mean 0.397
Pack_ID        EMIT        1 spp   0.7 s   mean 0.290
Pack_BaseColor DIFFUSE     1 spp   0.7 s   mean 0.433
Pack_Roughness ROUGHNESS   1 spp   0.8 s   mean 0.473
Pack_Metallic  EMIT        1 spp   0.6 s   mean 0.094
Saved 11 PNGs, 2.2 MB; ORM channel means R 0.62 G 0.47 B 0.09; DX green mean 0.490
```

<figure markdown="span">
  ![The backpack's baked maps at 1,024 px (shown at 256 px each). Top row: tangent-space normal map (OpenGL, Y+), the same with green flipped (DirectX, Y-), ambient occlusion baked in place, and curvature from Pointiness. Bottom row: thickness, height gradient, material ID (red paint, green steel, blue rubber, yellow brass), and the packed ORM map (occlusion in red, roughness in green, metallic in blue).](images/blender-advanced/fig_ch07_baked_maps.png){ loading=lazy }
  <figcaption>The backpack's baked maps at 1,024 px (shown at 256 px each). Top row: tangent-space normal map (OpenGL, Y+), the same with green flipped (DirectX, Y-), ambient occlusion baked in place, and curvature from Pointiness. Bottom row: thickness, height gradient, material ID (red paint, green steel, blue rubber, yellow brass), and the packed ORM map (occlusion in red, roughness in green, metallic in blue).</figcaption>
</figure>

Points from the run:

1. **Bake times are dominated by sampled maps.** Normal, ID, height, roughness and metallic each took under a second at one sample; AO took 12 s at 64 samples and thickness 22 s at 32. In a batch pipeline, bake the one-sample maps first so failures show early.
2. **AO baked in place shows the contacts.** The dark vertical band on the frame's back (bottom-left of the AO tile) is where the tank sits. That is the contact shadow the exploded normal bake must not contain, and the AO should.
3. **Curvature from Pointiness depends on vertex density.** It is a per-vertex value interpolated across faces, so it is only as detailed as the high poly's mesh. For very fine edge masks, bake curvature from a higher-resolution remesh of the high poly, or derive it in an image editor from the normal map.
4. **The ID map uses pure primaries.** Pick ID colors as far apart as possible (red, green, blue, yellow, cyan, magenta), because filtering and compression blur boundaries and the texturing tool picks colors with a tolerance.

## 7.8 Channel packing and texture sets

A **texture set** is the group of maps that drives one material: base color, normal, and one or more packed masks. One material on the low poly means one texture set; each extra material slot costs another set and another draw call (book one, chapter 19). The backpack uses one.

Packing puts unrelated grayscale maps into the channels of one image, which saves memory, sampler slots and file handles. The common layout is **ORM**:

| Channel | Map | glTF reads it? | Notes |
| --- | --- | --- | --- |
| R | Ambient occlusion | Only if the same image is also set as the occlusion texture | glTF's occlusionTexture reads R |
| G | Roughness | Yes, as part of metallicRoughnessTexture | |
| B | Metallic | Yes, as part of metallicRoughnessTexture | |
| A | Free (height, or a custom mask) | No | Keep empty if you compress to a format without alpha |

Godot's **ORMMaterial3D** reads this layout directly (its name stands for Occlusion, Roughness, Metallic). In Unity URP and Unreal, packed masks are standard practice too, but each shader expects its own channel order, so check the material you target before packing; the NumPy code is the same, only the indices change.

Three rules for packed textures:

1. **Packed maps are data: Non-Color in Blender, sRGB off in every engine.** Epic's guide to texture masks says to "uncheck sRGB in the Texture Editor, as masks should not be gamma corrected", and the same holds for every channel of a packed map.
2. **Do not pack maps that need different resolutions.** AO is soft and survives at half resolution; roughness detail often does not. If they diverge, keep them separate.
3. **Normal maps are never packed with other data.** Engines compress them with two-channel formats and reconstruct blue (Godot's manual notes it uses only red and green), so anything in blue or alpha is lost.

For assets with several materials, the bake operator's **Split Materials** option (`use_split_materials`) writes one image per material when saving externally.

## 7.9 Resolution, padding and bake time

Pick the bake resolution from the texel density you agreed (chapter 6), not from habit. For the backpack, about 0.5 m on its longest side and seen at the same distance as the character, 512 px per meter of surface matches the Scavenger's body; its UV layout fills 71% of the square, so 1,024 px is right.

**Padding** (the bake **Margin**) extends island colors into the empty space around them so that mipmapping does not pull background into the islands. Each mip level halves the texture, so a margin of *M* pixels stays clean down to mip level log2(*M*):

| Texture size | Margin | Clean down to | Smallest clean mip |
| --- | --- | --- | --- |
| 512 | 4 px | mip 2 | 128 px |
| 1,024 | 8 px | mip 3 | 128 px |
| 2,048 | 16 px | mip 4 | 128 px |
| 4,096 | 32 px | mip 5 | 128 px |

Below 128 px the object is a few dozen pixels tall on screen and slight bleeding is invisible. The UV **island margin** must be at least the bake margin on each side, so islands should be about twice the margin apart. The margin **Type** offers **Extend** (smear the border pixels outward) and **Adjacent Faces** (fill the margin with pixels from the faces on the other side of the seam), which hides seams better on organic meshes.

Bake times scale with texels times samples. The measured times above, at 1,024 px on four CPU cores: about 0.6 s per one-sample map, 12 s for 64-sample AO, 22 s for 32-sample thickness (each sample of an inside-AO node casts more rays). At 4,096 px multiply by 16. For a character with five 4 k maps, that is minutes per bake, which is why studios bake on build machines (chapters 18 and 19) and only bake locally at 1 k for checks.

## 7.10 Walkthrough: an exploded bake by hand

This repeats the script's exploded normal bake in the UI. Open `work/ch07_pack.blend` (run `ch07_gear_prop.py` first).

1. **Give the game mesh its own material.** Select `Pack_low`, in the Material Properties click the material's user count to make it single-user, and rename it `Pack_Game`. Baking target nodes must not leak into the high poly's materials.
2. **Add the target image.** In the Shader Editor, **Shift+A > Texture > Image Texture**, click **New**, name it `Pack_N`, 1,024 × 1,024, untick **Alpha**, then set its color space to **Non-Color**. Leave the node selected so it is active.
3. **Explode.** In Edit Mode on `Pack_low`, select the tank's faces (hover and press **L**), move them 1.5 m along X (**G X 1.5 Enter**), then the canister 3 m. In Object Mode, move `Tank_high` by 1.5 m and `Canister_high` by 3 m the same way. Each pair must move by exactly the same amount; type the numbers rather than dragging.
4. **Select for baking.** In the Outliner click `Frame_high`, **Ctrl**+click `Tank_high` and `Canister_high`, then **Ctrl**+click `Pack_low` last so it is active.
5. **Bake settings.** **Render Properties**: Render Engine **Cycles**, Device CPU or GPU. **Sampling > Render > Max Samples** 1 for a normal bake. In **Bake**: Bake Type **Normal**, Space **Tangent**, tick **Selected to Active**, **Extrusion** 0.02 m, **Max Ray Distance** 0, **Margin** 8 px, Type **Adjacent Faces**.
6. **Bake** and wait about a second. Inspect `Pack_N` in the Image Editor: flat areas are the neutral light blue, edges and vents show color, and the frame's back face is clean.
7. **Implode.** Move the tank and canister faces of `Pack_low` back by **G X -1.5** and **G X -3**, and the two high objects back to X = 0. Check that `Pack_low`'s dimensions in the **N** panel are the same as before.
8. **Save the image** (**Image > Save As**, PNG, 16 bits per channel for normal maps if your engine accepts them).

A tidier production variant avoids steps 3 and 7: keep exploded copies of the lows and highs in a separate, hidden "Bake" collection, offset once, with the same mesh data as the originals (**Alt+D** linked duplicates for the highs). Any edit to the originals then shows up in the bake collection automatically.

## 7.11 Common mistakes

| Mistake | Symptom | Fix |
| --- | --- | --- |
| Baking touching parts in place | Neighbor's shapes ghosted into the normal map | Explode, or bake each pair alone |
| Exploding the AO bake of a rigid prop | No contact shadows where parts meet | Bake AO in place for parts that never separate |
| Relying on hard edges to stop skewing | Bolts near edges still lean | Support loops, split faces or a hand-made cage |
| Hard edge without a UV seam | A line along the edge in the engine | Seam every hard edge and give it padding |
| Baking before triangulating | Faint diagonal shading changes in the engine | Triangulate the low poly and keep that triangulation for export |
| Forgetting the green convention | Bumps look like dents in Unreal | Flip green for DirectX targets; keep Y+ for glTF, Unity, Godot |
| Packed maps imported as sRGB | Roughness and metallic look wrong, too glossy or too dull | Non-Color in Blender, sRGB off in the engine |
| Vertical walls on high-poly details | Missing bolt sides and slot walls in the map | Taper, bevel or dome details |
| Shared material between high and low | Bake target nodes appear on the high poly; wrong image active | Give the low poly its own material before baking |
| Margin too small for the mip chain | Seams appear when the asset is far away | Margin of 8 px at 1 k, 16 px at 2 k |

## 7.12 Pro tips

- Put the black-texel and contamination checks into every bake script. Two percentages printed at the end catch most problems before anyone opens the image.
- Keep the `part` (or similar) attribute on joined low polys. It costs nothing in the engine (unused attributes are not exported unless you ask) and makes exploding, masking and per-part bakes scriptable.
- Bake a 256 px preview of every map first. If the preview is wrong, the 4 k bake would be too, and the preview takes one-sixty-fourth of the time.
- Name maps with a suffix convention that your engine's import rules can match (`_N`, `_ORM`, `_BaseColor`, `_ID`), and decide it in the art bible.
- For AO, set the World's AO distance (or the AO node's Distance) to the scale of the prop. A 0.5 m prop with a 10 m AO distance is gray all over.
- Store the cage object in the file with the low poly, hidden. When someone changes the low poly, the cage is right next to it.

## Exercises

1. **Contamination map.** Extend `ch07_exploded_bake.py` to save an image that is white where the in-place and exploded bakes differ by more than 10 degrees and black elsewhere. Open it and identify which faces of the frame and tank are affected.
2. **Cage by hand.** In the UI, duplicate `Pack_low` as `Pack_low_cage`, inflate it with **Alt+S** (Shrink/Fatten) by 2 cm, and pull the vertices around the valve outward by another centimeter. Bake with **Cage** enabled and this object, and compare the valve area with the extrusion bake.
3. **Support loops on the frame.** Add support loops 1 cm in from every edge of the frame's low poly (as `make_low(support=True)` does in `ch07_skew.py`) and rebake the backpack. Report the change in triangles and the bolt shift for the frame's rivets.
4. **Curvature without Pointiness.** Write a curvature bake that uses the **Bevel** node instead of Pointiness: emit `1 - dot(true normal, bevel normal)` scaled up. Compare it with the Pointiness map on the frame's flat front: which one is smoother, and why?
5. **A packing plan for three engines.** Using the engine documentation linked in the references, write the channel layout for the backpack's masks in Godot (ORMMaterial3D), Unity URP Lit and Unreal Engine, and the import settings (sRGB, compression, green flip) for each texture. Present it as a table.
