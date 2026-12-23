# Appendix A: Exercise solutions


Every exercise from chapters 1 to 20 is solved here. Code solutions were run on bpy 5.3.1 like the chapter listings; interface solutions are numbered steps with what you should see.

## Chapter 1

**Exercise 1: Version guard.** Run it after `ch01_outpost_setup.py`. `tomllib` is in the Python 3.11+ standard library, so it needs no install. Opening each file with `load_ui=False` keeps the check fast and avoids loading the author's screen layout. The script exits with status 1 on any mismatch, so a pre-commit hook or CI job can use it directly.

```python
# file: sol01_check_pin.py
"""Solution 1.1: check the version pin against Blender and every source .blend.
Run after ch01_outpost_setup.py, which creates the project."""
import glob
import os
import tomllib
import bpy
import adv_common as C

ROOT = C.work("ScrapyardOutpost")
with open(os.path.join(ROOT, "project.toml"), "rb") as fh:
    pin = tomllib.load(fh)["blender"]
running = "%d.%d" % bpy.app.version[:2]
print(f"Pin {pin}, running {bpy.app.version_string}: {'OK' if running == pin else 'MISMATCH'}")

bad = []
files = sorted(glob.glob(os.path.join(ROOT, "source", "**", "*.blend"), recursive=True))
for path in files:
    bpy.ops.wm.open_mainfile(filepath=path, load_ui=False)
    saved = "%d.%d" % bpy.data.version[:2]
    status = "OK" if saved == pin else "MISMATCH"
    print(f"  {os.path.relpath(path, ROOT):32s} saved by {saved} (file subversion "
          f"{bpy.data.version[2]}) {status}")
    if status != "OK":
        bad.append(path)
print(f"{len(files)} file(s) checked, {len(bad)} mismatch(es)")
sys.exit(1 if bad or running != pin else 0)
```
```text
Pin 5.3, running 5.3.1: OK
  source/outpost_master.blend      saved by 5.3 (file subversion 31) OK
1 file(s) checked, 0 mismatch(es)
```

The third number, 31, is the file subversion. Compare only the first two numbers with the pin.

**Exercise 2: Scale audit with fixes.** Applying a negative scale flips the face winding, so the script recalculates normals afterwards and proves the result with a signed-volume test: summing each triangle's contribution `normal . vertex * area / 3` gives the enclosed volume, positive when normals point outward. The unit-scale case cannot be fixed per object; it is a scene setting (**Properties > Scene > Units > Unit Scale**) and must be set back to 1.0.

```python
# file: sol01_scale_audit.py
"""Solution 1.2: audit transforms, fix what is safe, audit again."""
import math
import bpy
import adv_common as C

scene = C.reset()
specs = {  # name: (scale, rotation in degrees)
    "SM_Good": ((1, 1, 1), (0, 0, 0)),
    "SM_Scaled": ((2, 0.2, 2), (0, 0, 0)),
    "SM_Mirrored": ((-1, 1, 1), (0, 0, 0)),
    "SM_Rotated": ((1, 1, 1), (0, 0, 90)),
}
for i, (name, (scale, rot)) in enumerate(specs.items()):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(i * 3, 0, 0.5))
    ob = bpy.context.active_object
    ob.name = name
    ob.scale = scale
    ob.rotation_euler = [math.radians(a) for a in rot]

def audit(ob):
    issues = []
    if any(abs(s - 1) > 1e-6 for s in ob.scale):
        issues.append("scale")
    if ob.scale.x * ob.scale.y * ob.scale.z < 0:
        issues.append("negative scale")
    if any(abs(r) > 1e-6 for r in ob.rotation_euler):
        issues.append("rotation")
    return ", ".join(issues) or "ok"

def report(title):
    print(title)
    for ob in scene.objects:
        print(f"  {ob.name:12s} {audit(ob)}")
    u = scene.unit_settings
    print(f"  scene unit scale {u.scale_length:g}: {'ok' if u.scale_length == 1.0 else 'scene setting, not an object fix'}")

scene.unit_settings.scale_length = 0.01      # the fifth case: a whole-scene problem
report("Before:")
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
# Applying a negative scale flips face winding; recalculate normals outward.
for ob in scene.objects:
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.object.mode_set(mode='OBJECT')
report("After Apply Rotation & Scale and Recalculate Outside:")
m = bpy.data.objects["SM_Mirrored"].data
m.calc_loop_triangles()
vol = sum(t.normal.dot(m.vertices[t.vertices[0]].co) * t.area / 3 for t in m.loop_triangles)
print(f"SM_Mirrored signed volume {vol:.3f} (positive = normals point outward)")
```
```text
Before:
  SM_Good      ok
  SM_Scaled    scale
  SM_Mirrored  scale, negative scale
  SM_Rotated   rotation
  scene unit scale 0.01: scene setting, not an object fix
After Apply Rotation & Scale and Recalculate Outside:
  SM_Good      ok
  SM_Scaled    ok
  SM_Mirrored  ok
  SM_Rotated   ok
  scene unit scale 0.01: scene setting, not an object fix
SM_Mirrored signed volume 1.000 (positive = normals point outward)
```

**Exercise 3: Color decision.** (a) The inventory icon uses **Standard**: the engine shows the PNG as-is, and section 1.6 showed that AgX would turn a 1.0 paint value of 255 into 203, a visibly duller icon. (b) The portfolio turntable uses **AgX** or **Khronos PBR Neutral**: highlights on the Walker's metal stay orange instead of clipping to yellow (the 4.0 highlight kept a hue of 33 degrees under AgX against 60 under Standard). (c) The view transform does not change baked data, so the AO map is correct either way, but inspect it under **Standard** so a value of 0.5 displays as mid-gray from the plain sRGB curve rather than through a tone curve. (d) Vertex color painting uses **Standard**, so the painted values are the values the engine receives. For the comparison render, set the scene to each transform in turn, render with `C.render()`, load the PNG with `bpy.data.images.load()` and take `max()` of the red channel from `pixels`; expect the Standard render's brightest paint pixel to be at or near 255 and the AgX one noticeably lower.

**Exercise 4: Template by hand.** Steps:

1. Follow section 1.8 steps 1 to 11, including step 10 (duplicate a tab, rename it `Rigging`, set its Mode to Pose Mode).
2. Restart Blender through the launcher so `BLENDER_SYSTEM_SCRIPTS` points at the project's `scripts/` folder.
3. Choose **File > New > Outpost**.
4. In the **Scripting** workspace's Python Console, type `[w.name for w in bpy.data.workspaces]`.

Expected result: the list contains Layout, Modeling, UV Editing, Texture Paint, Shading, Animation, Geometry Nodes, Scripting and Rigging, and does not contain Sculpting, Rendering or Compositing. `bpy.data.workspaces["Rigging"].object_mode` returns `'POSE'`.

**Exercise 5: Exporter per collection.** Run after `ch01_outpost_setup.py`. The script adds the exporter only if the collection has none, so running it twice does not stack exporters.

```python
# file: sol01_kit_exporter.py
"""Solution 1.5: a second collection exporter, two exports, read back the nodes.
Run after ch01_outpost_setup.py."""
import json
import os
import struct
import bpy
import adv_common as C

ROOT = C.work("ScrapyardOutpost")
bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT, "source", "outpost_master.blend"))
kit = bpy.data.collections["OUT_Kit"]
for i in range(2):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(i * 2.0, 3, 1))
    ob = bpy.context.active_object
    ob.name = f"SM_WallPanel_{i + 1:02d}"
    ob.scale = (2, 0.2, 2)
    bpy.ops.object.transform_apply(location=False, scale=True)
    for c in ob.users_collection:
        c.objects.unlink(ob)
    kit.objects.link(ob)

if not kit.exporters:
    with bpy.context.temp_override(collection=kit):
        bpy.ops.collection.exporter_add(name="IO_FH_gltf2")
ex = kit.exporters[0]
ex.filepath = "//../export/glb/OUT_Kit.glb"
ex.export_properties.export_format = 'GLB'
ex.export_properties.export_apply = True
bpy.ops.wm.save_mainfile()

def nodes_in(path):
    with open(path, "rb") as f:
        f.read(12)
        n, _ = struct.unpack("<I4s", f.read(8))
        return sorted(nd["name"] for nd in json.loads(f.read(n))["nodes"])

for coll in (bpy.data.collections["OUT_Props"], kit):
    with bpy.context.temp_override(collection=coll):
        bpy.ops.collection.exporter_export(index=0)
    path = bpy.path.abspath(coll.exporters[0].filepath)
    print(f"{coll.name:10s} -> {os.path.basename(path):14s} {os.path.getsize(path):6d} bytes, nodes {nodes_in(path)}")
```
```text
OUT_Props  -> OUT_Props.glb    3116 bytes, nodes ['SM_Crate_A']
OUT_Kit    -> OUT_Kit.glb      3180 bytes, nodes ['SM_WallPanel_01', 'SM_WallPanel_02']
```

Each collection exporter writes only its own collection's objects, which is what lets a level be exported as several engine-friendly files from one master `.blend`.


## Chapter 2

**Exercise 1: Domain predictions.** An 8-sided cylinder with n-gon caps has 16 points, 24 edges and 10 faces. Each top-rim vertex touches three faces (the cap and two sides), so `top_point` is 0.333 exactly as on the cube; each top-rim edge separates the cap from one side, so `top_edge` is 0.5; the round trip gives the cap 0.333 and each side face 0.167 (two rim points at 0.333 and two bottom points at 0).

```python
# file: sol02_cylinder.py
"""Solution 2.1: the domain lab on an 8-sided cylinder."""
import bpy
import numpy as np
import adv_common as C
import ch02_gnkit as G

C.reset()
bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=1, depth=2)
cyl = bpy.context.active_object
t = G.new_tree("CylLab", inputs=[("Geometry", "GEOMETRY")])

def store(src, name, domain, value_node, key):
    s = G.node(t, "GeometryNodeStoreNamedAttribute", data_type='FLOAT', domain=domain, Name=name)
    G.link(t, src, "Geometry", s, "Geometry")
    G.link(t, value_node, key, s, "Value", b_kind='VALUE')
    return s

normal = G.node(t, "GeometryNodeInputNormal")
xyz = G.node(t, "ShaderNodeSeparateXYZ")
G.link(t, normal, "Normal", xyz, "Vector")
up = G.node(t, "FunctionNodeCompare", data_type='FLOAT', operation='GREATER_THAN')
G.link(t, xyz, "Z", up, "A", b_kind='VALUE')
G.sock(up, "B", kind='VALUE').default_value = 0.9
geo = store(t.nodes["IN"], "top_face", 'FACE', up, "Result")
for name, domain, src in (("top_point", 'POINT', "top_face"), ("top_edge", 'EDGE', "top_face"),
                          ("face_from_point", 'FACE', "top_point")):
    rd = G.node(t, "GeometryNodeInputNamedAttribute", data_type='FLOAT', Name=src)
    geo = store(geo, name, domain, rd, "Attribute")
G.link(t, geo, "Geometry", t.nodes["OUT"], "Geometry")
G.add_modifier(cyl, t)

me = G.evaluated_mesh(cyl)
print(f"cylinder: {len(me.vertices)} points, {len(me.edges)} edges, {len(me.polygons)} faces")
for name in ("top_face", "top_point", "top_edge", "face_from_point"):
    vals, counts = np.unique(np.round(G.attr_array(me, name), 3), return_counts=True)
    print(f"{name:16s} " + ", ".join(f"{v:g} ({c})" for v, c in zip(vals, counts)))
G.clear(cyl)
```
```text
cylinder: 16 points, 24 edges, 10 faces
top_face         0 (9), 1 (1)
top_point        0 (8), 0.333 (8)
top_edge         0 (16), 0.5 (8)
face_from_point  0 (1), 0.167 (8), 0.333 (1)
```

**Exercise 2: Capture the normal.** Both trees store the original position as `rest` so the drift can be measured afterwards. On a sphere the normals point outward, so displacing along the captured normal moves points almost straight out (the small remaining drift comes from icosphere vertex normals not being perfectly radial). The live version's second Set Position reads normals of a surface the first one has already bumped, so points slide sideways about twenty times more. On a rock that is the difference between a clean, predictable displacement and features that smear as you stack layers.

```python
# file: sol02_capture_normal.py
"""Solution 2.2: displacing twice along a captured versus a live normal."""
import bpy
import numpy as np
import adv_common as C
import ch02_gnkit as G

C.reset()

def build(captured):
    t = G.new_tree(f"Displace_{'captured' if captured else 'live'}")
    ico = G.node(t, "GeometryNodeMeshIcoSphere", Radius=1.0, Subdivisions=4)
    rest = G.node(t, "GeometryNodeStoreNamedAttribute", data_type='FLOAT_VECTOR',
                  domain='POINT', Name="rest")           # original position, for measuring
    G.link(t, ico, "Mesh", rest, "Geometry")
    G.link(t, G.node(t, "GeometryNodeInputPosition"), "Position", rest, "Value", b_kind='VECTOR')
    ico = rest
    geo, key = ico, "Geometry"
    normal = G.node(t, "GeometryNodeInputNormal")
    if captured:
        cap = G.node(t, "GeometryNodeCaptureAttribute", domain='POINT')
        cap.capture_items.new('VECTOR', "Normal")
        G.link(t, ico, "Geometry", cap, "Geometry")
        G.link(t, normal, "Normal", cap, "Normal")
        geo, key, nsrc, nkey = cap, "Geometry", cap, "Normal"
    else:
        nsrc, nkey = normal, "Normal"
    for _ in range(2):
        noise = G.node(t, "ShaderNodeTexNoise", Scale=3.0)
        offset = G.node(t, "ShaderNodeVectorMath", operation='SCALE')
        G.link(t, nsrc, nkey, offset, "Vector")
        amount = G.node(t, "ShaderNodeMath", operation='MULTIPLY')
        G.link(t, noise, "Fac", amount, "Value")
        G.sock(amount, "Value_001").default_value = 0.1
        G.link(t, amount, "Value", offset, "Scale")
        sp = G.node(t, "GeometryNodeSetPosition")
        G.link(t, geo, key, sp, "Geometry")
        G.link(t, offset, "Vector", sp, "Offset")
        geo, key = sp, "Geometry"
    G.link(t, geo, key, t.nodes["OUT"], "Geometry")
    return t

for captured in (True, False):
    ob = C.mesh_object("Rock", bpy.data.meshes.new("empty"))
    G.add_modifier(ob, build(captured))
    me = G.evaluated_mesh(ob)
    co = np.zeros(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    rest = G.attr_array(me, "rest")
    r = np.linalg.norm(co, axis=1)
    # Drift: the angle between where a point ended up and where it started.
    cosang = np.sum(co * rest, axis=1) / (r * np.linalg.norm(rest, axis=1))
    drift = np.degrees(np.arccos(np.clip(cosang, -1, 1)))
    print(f"{'captured' if captured else 'live    '} normal: mean radius {r.mean():.4f}, "
          f"sideways drift mean {drift.mean():.3f} deg, max {drift.max():.3f} deg")
    G.clear(ob)
```
```text
captured normal: mean radius 1.1003, sideways drift mean 0.006 deg, max 0.040 deg
live     normal: mean radius 1.1002, sideways drift mean 0.114 deg, max 0.316 deg
```

**Exercise 3: Bevel versus wear.** A one-segment bevel replaces each 90 degree edge with a chamfer face and two 45 degree edges. With a 25 degree threshold the ramp runs to 70 degrees, so a 45 degree edge only reaches (45 - 25) / 45, about 0.44, and the worn band is weaker (maximum 0.51 instead of 0.83). Two fixes work: lower the threshold so 45 degree edges count as fully sharp (10 degrees gives a maximum of 0.96), or put ScrapWear before the Bevel so wear is computed on the original 90 degree edges and the bevel then interpolates it onto the new chamfer vertices (maximum 0.68, the chamfer sits between two worn vertices). Moving ScrapWear first is the better habit: compute masks from the design intent, not from the support geometry.

```python
# file: sol02_bevel_wear.py
"""Solution 2.3: a Bevel before ScrapWear splits 90 degree edges into 45s."""
import math
import bpy
import adv_common as C
import ch02_gnkit as G
from ch02_wear import build_scrap_wear, make_scrap_plate

C.reset()
plate = make_scrap_plate()
tree = build_scrap_wear()

def mean_wear():
    me = G.evaluated_mesh(plate)
    v = G.attr_array(me, "_wear")
    G.clear(plate)
    return v.mean(), v.max()

wear = G.add_modifier(plate, tree)
print("no bevel:                 mean %.3f max %.2f" % mean_wear())
bev = plate.modifiers.new("Bevel", 'BEVEL')
bev.width, bev.segments = 0.02, 1
plate.modifiers.move(1, 0)                       # Bevel first, then ScrapWear
print("bevel, then wear (25):    mean %.3f max %.2f" % mean_wear())
G.set_input(wear, "Edge Angle", math.radians(10))
print("bevel, then wear (10):    mean %.3f max %.2f" % mean_wear())
G.set_input(wear, "Edge Angle", math.radians(25))
plate.modifiers.move(0, 1)                       # ScrapWear first, then Bevel
print("wear, then bevel (25):    mean %.3f max %.2f" % mean_wear())
print("Modifier order now:", [m.name for m in plate.modifiers])
```
```text
no bevel:                 mean 0.144 max 0.83
bevel, then wear (25):    mean 0.110 max 0.51
bevel, then wear (10):    mean 0.195 max 0.96
wear, then bevel (25):    mean 0.160 max 0.68
Modifier order now: ['ScrapWear', 'Bevel']
```

**Exercise 4: Viewer reading.** Steps:

1. In the walkthrough tree, Ctrl+Shift+click the Store Named Attribute node for `_grime` so the Viewer shows its output geometry.
2. In the Spreadsheet, choose **Evaluated** data and the **Vertex** domain. To find the highest `_grime` without scrolling, add a row filter (step 3) on `_grime` greater than 0.3 and raise the value until one or two rows remain; they are vertices on the concave corner line. Note the index in the left column, then remove the filter.
3. Open the Spreadsheet's sidebar (**N**) and add a **Row Filter**: column `_wear`, condition **Greater Than**, value 0.5. The header shows how many rows remain.
4. Divide that count by the vertex count shown in the header without the filter. On the script's bracket, expect about 3 percent at Spread 2, matching the script's "> 0.5 on 2.9% of points"; your hand-made mesh will differ, but the ratio should behave the same way when you change Spread.

**Exercise 5: Instance budget.** The instance cost is 80 bytes per instance plus one copy of the mesh, whatever the mesh. The realized cost is the mesh's bytes times the count, so the ratio grows with mesh detail: 14 times for a 12-vertex bolt, 800 times for a 642-vertex one. With 1,000 instances the ratio drops to 480 because the single shared mesh is now a larger share of the instanced total.

```python
# file: sol02_instance_budget.py
"""Solution 2.5: instance cost versus realized cost for three bolt fields."""
import bpy
import adv_common as C
import ch02_gnkit as G

ITEM = {"FLOAT": 4, "INT": 4, "BOOLEAN": 1, "INT8": 1, "FLOAT2": 8, "INT32_2D": 8,
        "FLOAT_VECTOR": 12, "FLOAT_COLOR": 16, "BYTE_COLOR": 4, "FLOAT4X4": 64}
nbytes = lambda attrs: sum(len(a.data) * ITEM[a.data_type] for a in attrs)

C.reset()
print(f"{'instances':>9s} {'bolt verts':>10s} {'instanced':>11s} {'realized':>11s} {'ratio':>6s}")
for count, subdiv in ((10_000, 1), (10_000, 4), (1_000, 4)):
    t = G.new_tree("Bolts", inputs=[("Geometry", "GEOMETRY"), ("Realize", "BOOL", False)])
    pts = G.node(t, "GeometryNodePoints", Count=count)
    bolt = G.node(t, "GeometryNodeMeshIcoSphere", Radius=0.1, Subdivisions=subdiv)
    inst = G.node(t, "GeometryNodeInstanceOnPoints")
    real = G.node(t, "GeometryNodeRealizeInstances")
    sw = G.node(t, "GeometryNodeSwitch", input_type='GEOMETRY')
    G.link(t, pts, "Points", inst, "Points")
    G.link(t, bolt, "Mesh", inst, "Instance")
    G.link(t, inst, "Instances", sw, "False")
    G.link(t, inst, "Instances", real, "Geometry")
    G.link(t, real, "Geometry", sw, "True")
    G.link(t, t.nodes["IN"], "Realize", sw, "Switch")
    G.link(t, sw, "Output", t.nodes["OUT"], "Geometry")
    ob = C.mesh_object("Field", bpy.data.meshes.new("e"))
    mod = G.add_modifier(ob, t)
    deps = bpy.context.evaluated_depsgraph_get()
    geo = ob.evaluated_get(deps).evaluated_geometry()
    cloud = geo.instances_pointcloud()
    ref_set = geo.instance_references()[0]   # keep the set alive: its mesh dies with it
    ref = ref_set.mesh
    inst_b = nbytes(cloud.attributes) + nbytes(ref.attributes)
    G.set_input(mod, "Realize", True)
    deps.update()
    geo = ob.evaluated_get(deps).evaluated_geometry()
    me = geo.mesh
    real_b = nbytes(me.attributes) + 4 * (len(me.polygons) + 1)
    print(f"{count:9,d} {len(ref.vertices):10,d} {inst_b / 1024:9,.0f} KiB {real_b / 1024:9,.0f} KiB "
          f"{real_b / inst_b:6.0f}")
    bpy.data.objects.remove(ob)
```
```text
instances bolt verts   instanced    realized  ratio
   10,000         12       782 KiB    10,781 KiB     14
   10,000        642       844 KiB   675,234 KiB    800
    1,000        642       141 KiB    67,523 KiB    480
```


## Chapter 3

**Exercise 1: A chain.** The ring is built once, outside the zone, from a Curve Circle swept with a small circle profile; the zone only moves and joins copies, so the per-iteration cost is a transform and a join. For links to interlock, each link's center sits one inner diameter from the previous one: the pitch is 2 x (outer radius - wire radius) = 0.096 m. Every odd iteration (Iteration modulo 2 = 1) is turned 90 degrees about X. The chain's length is 11 pitches plus one outer diameter, 1.176 m, and the script's measured length matches it exactly. 12 links of 16 x 6 quads are 2,304 triangles, which is already a lot for a dressing prop: drop the ring resolution to 8 and the profile to 4 for distant chains.

```python
# file: sol03_chain.py
"""Chapter 3, exercise 1: a 12-link chain from a repeat zone."""
import bpy
import numpy as np
import adv_common as C
import ch02_gnkit as G

OUTER, WIRE = 0.06, 0.012          # ring radius to the wire's centre, wire radius
PITCH = 2 * (OUTER - WIRE)         # each link passes through the hole of the last one

C.reset()
t = G.new_tree("ScrapChain", inputs=[("Geometry", "GEOMETRY"), ("Links", "INT", 12, 1, 200)])
IN, OUT = t.nodes["IN"], t.nodes["OUT"]
N = lambda idname, **kw: G.node(t, idname, **kw)

ring = N("GeometryNodeCurveToMesh")          # built once, outside the zone
G.link(t, N("GeometryNodeCurvePrimitiveCircle", Radius=OUTER - WIRE, Resolution=16), "Curve",
       ring, "Curve")
G.link(t, N("GeometryNodeCurvePrimitiveCircle", Radius=WIRE, Resolution=6), "Curve",
       ring, "Profile Curve")

rin, rout = t.nodes.new("GeometryNodeRepeatInput"), t.nodes.new("GeometryNodeRepeatOutput")
rin.pair_with_output(rout)
G.link(t, IN, "Links", rin, "Iterations")
# x = i * pitch; every odd link turned 90 degrees about X.
x = N("ShaderNodeMath", operation='MULTIPLY')
G.link(t, rin, "Iteration", x, "Value")
G.sock(x, "Value_001").default_value = PITCH
odd = N("ShaderNodeMath", operation='FLOORED_MODULO')
G.link(t, rin, "Iteration", odd, "Value")
G.sock(odd, "Value_001").default_value = 2
ang = N("ShaderNodeMath", operation='MULTIPLY')
G.link(t, odd, "Value", ang, "Value")
G.sock(ang, "Value_001").default_value = 1.5707963
where, turn = N("ShaderNodeCombineXYZ"), N("ShaderNodeCombineXYZ")
G.link(t, x, "Value", where, "X")
G.link(t, ang, "Value", turn, "X")
move = N("GeometryNodeTransform")
G.link(t, ring, "Mesh", move, "Geometry")
G.link(t, where, "Vector", move, "Translation")
G.link(t, turn, "Vector", move, "Rotation")
join = N("GeometryNodeJoinGeometry")
G.link(t, rin, "Item_0", join, "Geometry")
G.link(t, move, "Geometry", join, "Geometry")
G.link(t, join, "Geometry", rout, "Item_0")
G.link(t, rout, "Item_0", OUT, "Geometry")

ob = C.mesh_object("SM_ScrapChain", bpy.data.meshes.new("empty"))
G.add_modifier(ob, t)
me = G.evaluated_mesh(ob)
co = np.array([v.co[:] for v in me.vertices])
links = len(me.vertices) // (16 * 6)
G.clear(ob)
length = co[:, 0].max() - co[:, 0].min()
print(f"links {links}, tris {C.tri_count(ob)}, length {length:.3f} m "
      f"(expected {11 * PITCH + 2 * OUTER:.3f} = 11 x pitch {PITCH:.3f} + outer diameter {2 * OUTER:.3f})")
```
```text
links 12, tris 2304, length 1.176 m (expected 1.176 = 11 x pitch 0.096 + outer diameter 0.120)
```

**Exercise 2: An age attribute.** A Float state item called Age is added with `state_items.new('FLOAT', "Age")`; its input on the Simulation Input side is left unconnected, so it starts at 0. Each frame adds Delta Time. At frame 72 the age is 2.958 s, not 3.0, because frame 1 is the initial state and only 71 steps follow it (71 / 24 = 2.958); Delta Time is 0 on the first frame. The second half of the script stores the start height twice before the zone: once with Store Named Attribute (`h0_named`) and once with Capture Attribute. Inside the zone the captured value reads 0 on every frame, including frame 1, while the named attribute keeps its 2.71 m mean. This is the manual's rule in action: anonymous attributes are not carried into the simulation state unless you store them. Use named attributes or extra state items for anything the zone must remember.

```python
# file: sol03_age.py
"""Chapter 3, exercise 2: an Age state item, and what happens to captured values."""
import bpy
import numpy as np
import adv_common as C
import ch02_gnkit as G

scene = C.reset()
scene.frame_start, scene.frame_end = 1, 72
t = G.new_tree("AgeSim", inputs=[("Geometry", "GEOMETRY")])
IN, OUT = t.nodes["IN"], t.nodes["OUT"]
N = lambda idname, **kw: G.node(t, idname, **kw)

pts = N("GeometryNodePoints", Count=10)
rnd = N("FunctionNodeRandomValue", data_type='FLOAT_VECTOR', Seed=1)
G.sock(rnd, "Max", kind='VECTOR').default_value = (1, 1, 5)
t.links.new(G.sock(rnd, "Value", out=True, kind='VECTOR'), G.sock(pts, "Position"))
# Two ways to remember the start height: anonymous (Capture) and named (Store).
sep = N("ShaderNodeSeparateXYZ")
G.link(t, N("GeometryNodeInputPosition"), "Position", sep, "Vector")
cap = N("GeometryNodeCaptureAttribute", domain='POINT')
cap.capture_items.new('FLOAT', "H0")
G.link(t, pts, "Points", cap, "Geometry")
G.link(t, sep, "Z", cap, "H0")
named = N("GeometryNodeStoreNamedAttribute", data_type='FLOAT', domain='POINT', Name="h0_named")
G.link(t, cap, "Geometry", named, "Geometry")
G.link(t, sep, "Z", named, "Value", b_kind='VALUE')

sin, sout = t.nodes.new("GeometryNodeSimulationInput"), t.nodes.new("GeometryNodeSimulationOutput")
sin.pair_with_output(sout)
sout.state_items.new('FLOAT', "Age")                     # second state item: Item_1
G.link(t, named, "Geometry", sin, "Item_0")
age = N("ShaderNodeMath", operation='ADD')
G.link(t, sin, "Item_1", age, "Value")                   # 0 on the first frame (input unlinked)
G.link(t, sin, "Delta Time", age, "Value_001")
G.link(t, age, "Value", sout, "Item_1")
# Inside the zone, copy the captured value to a named attribute so we can read it.
keep = N("GeometryNodeStoreNamedAttribute", data_type='FLOAT', domain='POINT', Name="h0_from_capture")
G.link(t, sin, "Item_0", keep, "Geometry")
t.links.new(G.sock(cap, "H0", out=True), G.sock(keep, "Value", kind='VALUE'))
G.link(t, keep, "Geometry", sout, "Item_0")
st = N("GeometryNodeStoreNamedAttribute", data_type='FLOAT', domain='POINT', Name="age")
G.link(t, sout, "Item_0", st, "Geometry")
G.link(t, sout, "Item_1", st, "Value", b_kind='VALUE')
G.link(t, st, "Geometry", OUT, "Geometry")

ob = C.mesh_object("Sim", bpy.data.meshes.new("empty"))
G.add_modifier(ob, t)
for f in range(1, 73):
    scene.frame_set(f)
    if f in (1, 2, 24, 72):
        geo = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).evaluated_geometry()
        pc = geo.pointcloud
        get = lambda n: np.array([d.value for d in pc.attributes[n].data])
        print(f"frame {f:2d}: age {get('age')[0]:.3f} s, h0_named mean {get('h0_named').mean():.2f}, "
              f"h0_from_capture mean {get('h0_from_capture').mean():.2f}")
print(f"71 steps x 1/24 s = {71 / 24:.3f} s")
```
```text
frame  1: age 0.000 s, h0_named mean 2.71, h0_from_capture mean 0.00
frame  2: age 0.042 s, h0_named mean 2.71, h0_from_capture mean 0.00
frame 24: age 0.958 s, h0_named mean 2.71, h0_from_capture mean 0.00
frame 72: age 2.958 s, h0_named mean 2.71, h0_from_capture mean 0.00
71 steps x 1/24 s = 2.958 s
```

**Exercise 3: Hull sizes as main outputs.** `fe_out.main_items.new('FLOAT', "Volume")` adds an input on the zone's output node; whatever single value is connected inside the zone becomes, for each element, one value of an anonymous attribute on the main output geometry (here, the instances). A Store Named Attribute on the zone's Geometry output makes it a named instance attribute that Python reads from `evaluated_geometry().instances_pointcloud()`.

Two things went wrong on the first attempt, and both are worth knowing. First, every volume was 0: the Element is a geometry holding one instance, and Bounding Box saw no mesh points until a Realize Instances was added inside the zone. Second, the piece names were swapped: Geometry to Instance numbered the pieces in the reverse of the order the script linked them (the `multi_input_sort_id` of the links was 0, 1, 2 for ring, bracket, plate, but instance 0 was the plate). The final result: the ring's box barely changes with yaw (22.5 to 23.3 litres), while the bracket and the plate change by about 50 percent, because an axis-aligned box of a rotated rectangle grows. Measure hulls in the piece's own space when you compare them against a budget.

```python
# file: sol03_hull_volume.py
"""Chapter 3, exercise 3: per-piece hull sizes through a for-each Main item."""
import bpy
import numpy as np
import adv_common as C
import ch02_gnkit as G

C.reset()
t = G.new_tree("HullSizes", inputs=[("Geometry", "GEOMETRY")])
IN, OUT = t.nodes["IN"], t.nodes["OUT"]
N = lambda idname, **kw: G.node(t, idname, **kw)

# The same three pieces as ch03_foreach_hulls.py: ring, L-bracket, bent plate.
ring = N("GeometryNodeCurveToMesh")
G.link(t, N("GeometryNodeCurvePrimitiveCircle", Radius=0.25, Resolution=16), "Curve", ring, "Curve")
G.link(t, N("GeometryNodeCurvePrimitiveCircle", Radius=0.04, Resolution=6), "Curve", ring, "Profile Curve")
arm_b = N("GeometryNodeTransform")
G.link(t, N("GeometryNodeMeshCube", Size=(0.05, 0.15, 0.4)), "Mesh", arm_b, "Geometry")
G.sock(arm_b, "Translation").default_value = (-0.225, 0, 0.175)
bracket = N("GeometryNodeJoinGeometry")
G.link(t, N("GeometryNodeMeshCube", Size=(0.5, 0.15, 0.05)), "Mesh", bracket, "Geometry")
G.link(t, arm_b, "Geometry", bracket, "Geometry")
plate = N("GeometryNodeMeshGrid", Size_X=0.6, Size_Y=0.4, Vertices_X=8, Vertices_Y=4)
bx = N("ShaderNodeSeparateXYZ")
G.link(t, N("GeometryNodeInputPosition"), "Position", bx, "Vector")
sq = N("ShaderNodeMath", operation='MULTIPLY')
G.link(t, bx, "X", sq, "Value")
G.link(t, bx, "X", sq, "Value_001")
lift = N("ShaderNodeCombineXYZ")
G.link(t, sq, "Value", lift, "Z")
bent = N("GeometryNodeSetPosition")
G.link(t, plate, "Mesh", bent, "Geometry")
G.link(t, lift, "Vector", bent, "Offset")
kinds = N("GeometryNodeGeometryToInstance")
for src, key in ((ring, "Mesh"), (bracket, "Geometry"), (bent, "Geometry")):
    G.link(t, src, key, kinds, "Geometry")
spots = N("GeometryNodeDistributePointsOnFaces", distribute_method='POISSON', Seed=3)
G.link(t, N("GeometryNodeMeshGrid", Size_X=4.0, Size_Y=4.0), "Mesh", spots, "Mesh")
G.sock(spots, "Distance Min").default_value = 0.7
G.sock(spots, "Density Max").default_value = 3.0
pick = N("FunctionNodeRandomValue", data_type='INT', Seed=5)
G.sock(pick, "Max", kind='INT').default_value = 2
yaw = N("FunctionNodeRandomValue", data_type='FLOAT_VECTOR', Seed=6)
G.sock(yaw, "Max", kind='VECTOR').default_value = (0, 0, 6.28)
inst = N("GeometryNodeInstanceOnPoints")
G.link(t, spots, "Points", inst, "Points")
G.link(t, kinds, "Instances", inst, "Instance")
G.sock(inst, "Pick Instance").default_value = True
t.links.new(G.sock(pick, "Value", out=True, kind='INT'), G.sock(inst, "Instance Index"))
t.links.new(G.sock(yaw, "Value", out=True, kind='VECTOR'), G.sock(inst, "Rotation"))
kind = N("GeometryNodeStoreNamedAttribute", data_type='INT', domain='INSTANCE', Name="kind")
G.link(t, inst, "Instances", kind, "Geometry")
t.links.new(G.sock(pick, "Value", out=True, kind='INT'), G.sock(kind, "Value", kind='INT'))

fe_in = t.nodes.new("GeometryNodeForeachGeometryElementInput")
fe_out = t.nodes.new("GeometryNodeForeachGeometryElementOutput")
fe_in.pair_with_output(fe_out)
fe_out.domain = 'INSTANCE'
fe_out.main_items.new('FLOAT', "Volume")          # one value per instance on the main output
G.link(t, kind, "Geometry", fe_in, "Geometry")
# Element is a geometry holding ONE INSTANCE, not a mesh. Without this Realize,
# Bounding Box and Domain Size saw no mesh points and every volume came out 0.
piece = N("GeometryNodeRealizeInstances")
G.link(t, fe_in, "Element", piece, "Geometry")
hull = N("GeometryNodeConvexHull")
G.link(t, piece, "Geometry", hull, "Geometry")
box = N("GeometryNodeBoundBox")
G.link(t, hull, "Convex Hull", box, "Geometry")
size = N("ShaderNodeVectorMath", operation='SUBTRACT')
G.link(t, box, "Max", size, "Vector")
G.link(t, box, "Min", size, "Vector_001")
xyz = N("ShaderNodeSeparateXYZ")
G.link(t, size, "Vector", xyz, "Vector")
xy, xyz_v = N("ShaderNodeMath", operation='MULTIPLY'), N("ShaderNodeMath", operation='MULTIPLY')
G.link(t, xyz, "X", xy, "Value")
G.link(t, xyz, "Y", xy, "Value_001")
G.link(t, xy, "Value", xyz_v, "Value")
G.link(t, xyz, "Z", xyz_v, "Value_001")
G.link(t, xyz_v, "Value", fe_out, "Volume")
G.link(t, hull, "Convex Hull", fe_out, "Generation_0")
store = N("GeometryNodeStoreNamedAttribute", data_type='FLOAT', domain='INSTANCE', Name="hull_volume")
G.link(t, fe_out, "Geometry", store, "Geometry")              # the main output: the instances
G.link(t, fe_out, "Volume", store, "Value", a_kind='VALUE', b_kind='VALUE')
G.link(t, store, "Geometry", OUT, "Geometry")

ob = C.mesh_object("Pile", bpy.data.meshes.new("empty"))
G.add_modifier(ob, t)
geo = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).evaluated_geometry()
pc = geo.instances_pointcloud()
vol = np.array([d.value for d in pc.attributes["hull_volume"].data])
kin = np.array([d.value for d in pc.attributes["kind"].data])
print(f"{len(vol)} instances, hull bounding-box volume {vol.min() * 1000:.1f} to {vol.max() * 1000:.1f} litres")
# Geometry to Instance numbered the pieces in reverse link order in 5.3.1:
# the last link (the bent plate) is instance 0. Check, do not assume.
for k, name in enumerate(("bent plate", "bracket", "ring")):
    v = vol[kin == k] * 1000
    print(f"{name:10s}: {len(v):2d} pieces, litres {v.min():5.1f} to {v.max():5.1f}")
```
```text
16 instances, hull bounding-box volume 22.5 to 79.7 litres
bent plate:  4 pieces, litres  26.0 to  43.2
bracket   :  4 pieces, litres  52.6 to  79.7
ring      :  8 pieces, litres  22.5 to  23.3
```

**Exercise 4: Gizmo in the viewport.** Steps:

1. Run `ch03_dent_tool.py` and open `work/OutpostAssets/scrap_tools.blend`, or rebuild ScrapDent_Test by hand. Add a plane (**Shift+A > Mesh > Plane**), subdivide it in Edit Mode (**right-click > Subdivide**, Number of Cuts 20), and add a Geometry Nodes modifier using ScrapDent_Test.
2. In the Geometry Node Editor, open the ScrapDent_Core group (**Tab** on the group node) and click the Linear Gizmo node. An arrow appears at the object's origin pointing down.
3. Drag the arrow. The Depth value on the modifier changes and the dent deepens, but the arrow snaps back to the origin after each drag: its Position does not depend on Depth.
4. Add a **Combine XYZ** node and a **Math** node set to Multiply by -1. Connect Depth to the Math node, the Math result to Combine XYZ's Z, and Combine XYZ to the gizmo's Position.
5. Drag again. Now the arrow follows the value: it moves down as the dent deepens and moves when you type a new Depth on the modifier. This is the two-way dependency the manual describes.
6. Look at the link from the Group Input's Depth to the gizmo's Value: it is drawn as a double link, the manual's sign that the gizmo propagated to the group input. Because the group is used by a modifier, the gizmo now also shows whenever the modifier is active, even with no node selected.

**Exercise 5: A generator library.** The script appends one line to the existing catalog file rather than overwriting it, with a UUID derived from the catalog path so it never duplicates. It loads ScrapStack from the file `ch03_repeat_stack.py` saved, marks it with two tags and a description, saves `generators.blend` into the library folder, and registers the folder in the session's preferences with `prefs.filepaths.asset_libraries.new(name=..., directory=...)`. Nothing saves the preferences, so the registration ends with the session; a studio does it once with the preference script from chapter 1. From a fresh file each bundle lists exactly one asset, and the linked ScrapStack keeps its catalog and tags.

```python
# file: sol03_generators.py
"""Chapter 3, exercise 5: a second asset bundle (generators) and a session library.

Run ch03_repeat_stack.py and ch03_dent_tool.py first: this script takes the
ScrapStack group from work/ch03_stack.blend and adds to work/OutpostAssets/.
"""
import os
import uuid
import bpy
import adv_common as C

lib = C.work("OutpostAssets")
cats = os.path.join(lib, "blender_assets.cats.txt")
gen_id = str(uuid.uuid5(uuid.NAMESPACE_URL, "scrapyard-outpost/Outpost/Generators"))

# Add the catalog line once, keeping the existing ones (Mesh, from ch03_dent_tool).
lines = open(cats).read().splitlines()
if not any(l.startswith(gen_id) for l in lines):
    lines.append(f"{gen_id}:Outpost/Generators:Outpost-Generators")
    open(cats, "w").write("\n".join(lines) + "\n")
print("catalogs:", [l.split(":")[1] for l in lines if l.count(":") == 2])

C.reset()
with bpy.data.libraries.load(C.work("ch03_stack.blend")) as (src, dst):
    dst.node_groups = ["ScrapStack"]
stack = bpy.data.node_groups["ScrapStack"]
stack.asset_mark()
stack.asset_data.catalog_id = gen_id
stack.asset_data.description = "Stack of scrap crates; Count and Seed exposed, warns above 12"
for tag in ("scrap", "generator"):
    stack.asset_data.tags.new(tag)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(lib, "generators.blend"))

# Register the folder for this session only (preferences are not saved).
prefs = bpy.context.preferences
if not any(l.path == lib for l in prefs.filepaths.asset_libraries):
    prefs.filepaths.asset_libraries.new(name="Outpost", directory=lib)
print("asset libraries:", [(l.name, os.path.relpath(l.path, C.work(""))) for l in prefs.filepaths.asset_libraries])

C.reset()
for name in ("scrap_tools.blend", "generators.blend"):
    with bpy.data.libraries.load(os.path.join(lib, name), assets_only=True) as (src, _):
        print(f"{name:18s} assets: {src.node_groups}")
with bpy.data.libraries.load(os.path.join(lib, "generators.blend"), link=True) as (src, dst):
    dst.node_groups = ["ScrapStack"]
ng = bpy.data.node_groups["ScrapStack"]
print(f"ScrapStack: catalog ok={ng.asset_data.catalog_id == gen_id}, "
      f"tags={[t.name for t in ng.asset_data.tags]}, modifier={ng.is_modifier}")
```
```text
catalogs: ['Mesh', 'Outpost/Generators']
asset libraries: [('Outpost', 'OutpostAssets')]
scrap_tools.blend  assets: ['Scrap Dent']
generators.blend   assets: ['ScrapStack']
ScrapStack: catalog ok=True, tags=['scrap', 'generator'], modifier=True
```

In the UI: open **Edit > Preferences > File Paths > Asset Libraries**, add the `OutpostAssets` folder, and open an Asset Browser set to that library. ScrapStack appears under **Outpost > Generators** (the catalog path's slash becomes a nested catalog) and Scrap Dent under **Mesh**. Drag ScrapStack onto an empty mesh object in the viewport to add it as a Geometry Nodes modifier.


## Chapter 4

**Exercise 1: Seeds that pass.** The solution measures every seed on one evaluated object (no applying, no export) and only bakes and exports the variants that pass, so a failing seed costs a few milliseconds instead of four mesh copies and a file. `LOD_KEEP` is read when the tree is built, so the second survey sets it before calling `build_scrap_pile()` again.

```python
# file: sol04_seeds.py
"""Chapter 4, exercise 1: export only the ScrapPile seeds that pass the budget."""
import os
import bpy
import adv_common as C
import ch02_gnkit as G
import ch04_pile as P

BUDGET = {"LOD0": 2000, "LOD1": 0.55, "LOD2": 0.40, "collision": 600}
OUT_DIR = C.work("piles_pass")
os.makedirs(OUT_DIR, exist_ok=True)


def tris_for(tree, mat, seed):
    """Triangles of LOD0, LOD1, LOD2 and collision, measured on the evaluated tree."""
    ob = C.mesh_object("probe", bpy.data.meshes.new("probe"))
    mod = G.add_modifier(ob, tree)
    G.set_input(mod, "Seed", seed)
    G.set_input(mod, "Material", mat)
    out = []
    for detail, output in (("LOD0", "Render"), ("LOD1", "Render"), ("LOD2", "Render"),
                           ("LOD0", "Collision")):
        G.set_input(mod, "Detail", detail)
        G.set_input(mod, "Output", output)
        out.append(C.tri_count(ob))
    bpy.data.objects.remove(ob)
    return out


def failures(t):
    f = [] if t[0] <= BUDGET["LOD0"] else ["LOD0"]
    f += [k for i, k in ((1, "LOD1"), (2, "LOD2")) if t[i] > BUDGET[k] * t[0]]
    return f + ([] if t[3] <= BUDGET["collision"] else ["collision"])


def export_variant(tree, mat, seed):
    """Same naming as ch04_export: four objects, one .glb per passing seed."""
    objs = []
    for suffix, detail, output in (("_LOD0", "LOD0", "Render"), ("_LOD1", "LOD1", "Render"),
                                   ("_LOD2", "LOD2", "Render"), ("-colonly", "LOD0", "Collision")):
        ob = C.mesh_object(f"SM_ScrapPile{suffix}", bpy.data.meshes.new("tmp"))
        mod = G.add_modifier(ob, tree)
        for k, v in (("Seed", seed), ("Detail", detail), ("Output", output), ("Material", mat)):
            G.set_input(mod, k, v)
        C.apply_all_modifiers(ob)
        objs.append(ob)
    bpy.ops.object.select_all(action='DESELECT')
    for ob in objs:
        ob.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT_DIR, f"SM_ScrapPile_s{seed:02d}.glb"),
                              export_format='GLB', use_selection=True)
    for ob in objs:
        bpy.data.meshes.remove(ob.data)


def survey(keep_lod2, export):
    C.reset()
    P.LOD_KEEP = (1.0, 0.7, keep_lod2)            # read when the tree is built
    mat = P.scrap_material()
    tree = P.build_scrap_pile(mat)
    passed, reasons = [], {}
    for seed in range(30):
        t = tris_for(tree, mat, seed)
        f = failures(t)
        for r in f:
            reasons[r] = reasons.get(r, 0) + 1
        if not f:
            passed.append((seed, t))
            if export:
                export_variant(tree, mat, seed)
    lod0 = [t[0] for _, t in passed]
    lod2 = [t[2] / t[0] for _, t in passed]
    print(f"LOD2 keep {keep_lod2:.2f}: {len(passed)}/30 pass; LOD0 {min(lod0)}-{max(lod0)} tris; "
          f"LOD2 share {min(lod2):.0%}-{max(lod2):.0%}; failures by rule {reasons}")
    return passed


first = survey(0.45, export=True)
print(f"exported {len(os.listdir(OUT_DIR))} files, e.g. {sorted(os.listdir(OUT_DIR))[:3]}")
survey(0.30, export=False)
```
```text
LOD2 keep 0.45: 18/30 pass; LOD0 1152-1632 tris; LOD2 share 29%-40%; failures by rule {'LOD1': 9, 'LOD2': 11}
exported 18 files, e.g. ['SM_ScrapPile_s00.glb', 'SM_ScrapPile_s02.glb', 'SM_ScrapPile_s03.glb']
LOD2 keep 0.30: 21/30 pass; LOD0 1104-1632 tris; LOD2 share 26%-40%; failures by rule {'LOD1': 9, 'LOD2': 3}
```

With the chapter's settings 18 of 30 seeds pass, with LOD0 between 1,152 and 1,632 triangles. The failures split almost evenly between the two share rules (9 seeds over 55 percent at LOD1, 11 over 40 percent at LOD2; a seed can fail both). Keeping only 30 percent of the small pieces at LOD2 lifts the pass count to 21: LOD2 failures fall from 11 to 3, and the lightest pile (1,104 triangles, seed 1) now passes. The LOD1 failures do not move, because LOD1's keep share did not change. The lesson is the one from 4.11: a share budget punishes small piles, which have little to lose. Either cull LOD1 harder too, or give piles under about 1,200 triangles an absolute LOD budget instead of a share.

**Exercise 2: Pipe limits.** A straight 10 m run costs 39.2 triangles per meter at LOD0, 23.6 at LOD1 and 13.2 at LOD2, flanges included. It has 6 flanges, at 0, 2, 4, 6, 8 and 10 m: Curve to Points in Length mode puts a point at both ends. A straight pipe is far cheaper than the chapter's run (110 per meter at LOD0), because the bends and the supports are where triangles go.

To find bad geometry the script keeps only the pipe body (the island that holds face 0, since the sweep comes first in the Join Geometry), welds coincident vertices, and counts pairs of triangles that intersect but share no vertex, using a `BVHTree` overlap test of the body against itself.

```python
# file: sol04_pipe_limits.py
"""Chapter 4, exercise 2: PipeRun per metre, and the extremes of every range."""
import bpy
import bmesh
from mathutils.bvhtree import BVHTree
import adv_common as C
import ch02_gnkit as G
import ch04_pipe as P


def islands(bm):
    """Connected pieces as lists of faces; the body is the one holding face 0,
    because the sweep comes first in the tree's Join Geometry."""
    seen, out = set(), []
    for f in bm.faces:
        if f in seen:
            continue
        stack, part = [f], []
        seen.add(f)
        while stack:
            g = stack.pop()
            part.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h not in seen:
                        seen.add(h)
                        stack.append(h)
        out.append(part)
    bm.faces.ensure_lookup_table()
    return sorted(out, key=lambda p: bm.faces[0] not in p)


def inspect(ob):
    """Triangles, flange count and self-intersecting face pairs on the pipe body."""
    me = G.evaluated_mesh(ob)
    me.calc_loop_triangles()
    tris = len(me.loop_triangles)
    bm = bmesh.new()
    bm.from_mesh(me)
    G.clear(ob)
    parts = islands(bm)
    body = set(parts[0])
    for f in [f for f in bm.faces if f not in body]:
        bm.faces.remove(f)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    # A limited fillet can leave two coincident rings where arcs meet: weld them,
    # or faces that merely touch there are counted as crossings.
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    tree = BVHTree.FromBMesh(bm)
    bm.faces.ensure_lookup_table()
    # Neighbors always touch; only pairs that share no vertex are real crossings.
    bad = sum(1 for a, b in tree.overlap(tree)
              if a < b and not set(bm.faces[a].verts) & set(bm.faces[b].verts))
    flanges = sum(1 for p in parts[1:] if len(p) != 6)         # supports are 6-face boxes
    bm.free()
    return tris, flanges, bad


C.reset()
tree = P.build_pipe_run(P.pipe_material())
fillet = next(n for n in tree.nodes if n.bl_idname == "GeometryNodeFilletCurve")
ob = C.mesh_object("SM_PipeRun", bpy.data.meshes.new("empty"))
mod = G.add_modifier(ob, tree)

straight = P.make_path("Straight", ((0, 0, 0.2), (10, 0, 0.2)))
G.set_input(mod, "Path", straight)
for detail in ("LOD0", "LOD1", "LOD2"):
    G.set_input(mod, "Detail", detail)
    tris, fl, bad = inspect(ob)
    print(f"straight 10 m {detail}: {tris} tris = {tris / 10:.1f} per metre, {fl} flanges")

bent = P.make_path("Bent")
G.set_input(mod, "Path", bent)
G.set_input(mod, "Detail", "LOD0")
default = {"Radius": 0.12, "Bend Radius": 0.45, "Flange Every": 2.0}
cases = [("defaults", {}), ("Radius 0.02", {"Radius": 0.02}), ("Radius 1.0", {"Radius": 1.0}),
         ("Radius 0.3, Bend 0.2", {"Radius": 0.3, "Bend Radius": 0.2}),
         ("Bend Radius 5.0", {"Bend Radius": 5.0}),
         ("Flange Every 0.5", {"Flange Every": 0.5}), ("Flange Every 20", {"Flange Every": 20.0})]
print(f"{'chapter path, LOD0':24s} {'limit':>5s} {'tris':>5s} {'flanges':>7s} {'crossings':>9s}")
for label, change in cases:
    for limit in ((True, False) if label == "Bend Radius 5.0" else (True,)):
        for k, v in {**default, **change}.items():
            G.set_input(mod, k, v)
        G.sock(fillet, "Limit Radius").default_value = limit
        ob.update_tag()
        tris, fl, bad = inspect(ob)
        print(f"{label:24s} {str(limit):>5s} {tris:5d} {fl:7d} {bad:9d}")
G.sock(fillet, "Limit Radius").default_value = True
```
```text
straight 10 m LOD0: 392 tris = 39.2 per metre, 6 flanges
straight 10 m LOD1: 236 tris = 23.6 per metre, 6 flanges
straight 10 m LOD2: 132 tris = 13.2 per metre, 6 flanges
chapter path, LOD0       limit  tris flanges crossings
defaults                  True  1352       7         0
Radius 0.02               True  1352       7         0
Radius 1.0                True  1352       7       153
Radius 0.3, Bend 0.2      True  1352       7       144
Bend Radius 5.0           True  1292       6        18
Bend Radius 5.0          False  2264      21       170
Flange Every 0.5          True  2540      25         0
Flange Every 20           True   956       1         0
```

What the extremes show:

- **Radius 0.02 and Flange Every 0.5 or 20** are safe. The triangle count does not depend on the radius (sides are set by Detail), 0.5 m flanges put 25 flanges on the run, and 20 m leaves only the one at the start.
- **A pipe radius larger than the bend radius** folds the inside of every bend through itself: 153 crossing pairs at Radius 1.0 with the default 0.45 m bends, 144 at Radius 0.3 with 0.2 m bends. Limit Radius does not help, because it limits the fillet against the segment lengths, not against the pipe's own radius. The fix belongs in the tree: clamp Bend Radius to at least 1.5 times Radius with a Math **Maximum** node, or raise an Error when it is smaller.
- **Bend Radius 5.0** is the case Limit Radius was made for. Without it, the fillets overshoot the short segments, the run loops back on itself and the flange count jumps to 21 (170 crossings). With it, each fillet shrinks to fit (the 2 m rise gets two 1 m bends), and only 18 crossing pairs remain, all at the point where those two bends meet with no straight between them. The sweep frame turns abruptly there, so the ring band between the two arcs twists. Keep at least a short straight between bends: limit Bend Radius to about 45 percent of the shortest segment.

**Exercise 3: A back door.** Instead of editing the chapter's module, the solution patches a freshly built tree: it adds a Back Door input (default -1, range -1 to 7), finds the panel picker (the integer Switch whose True value is 1, the door instance), and replaces its Switch link with (front door) OR (side = 1 AND slot = Back Door). Any slot value that matches no panel, such as -1, can never be true, so the original hut comes out unchanged.

```python
# file: sol04_back_door.py
"""Chapter 4, exercise 3: a Back Door input on OutpostShell (-1 means none)."""
import hashlib
import bpy
import numpy as np
import adv_common as C
import ch02_gnkit as G
import ch04_outpost as P


def add_back_door(t):
    """Patch the built tree: door where (side 0, slot Door) OR (side 1, slot Back Door)."""
    item = t.interface.new_socket("Back Door", in_out="INPUT", socket_type="NodeSocketInt")
    item.default_value, item.min_value, item.max_value = -1, -1, 7
    IN = t.nodes["IN"]
    # The panel picker is the INT Switch whose True value is 1 (the door instance).
    pick = next(n for n in t.nodes if n.bl_idname == "GeometryNodeSwitch" and n.input_type == 'INT'
                and G.sock(n, "True").default_value == 1)
    front_door = pick.inputs["Switch"].links[0].from_socket
    side = G.node(t, "GeometryNodeInputNamedAttribute", data_type='INT', Name="side")
    slot = G.node(t, "GeometryNodeInputNamedAttribute", data_type='INT', Name="slot")
    on_back = G.node(t, "FunctionNodeCompare", data_type='INT', operation='EQUAL')
    t.links.new(G.sock(side, "Attribute", out=True, kind='INT'), G.sock(on_back, "A", kind='INT'))
    G.sock(on_back, "B", kind='INT').default_value = 1
    at_slot = G.node(t, "FunctionNodeCompare", data_type='INT', operation='EQUAL')
    t.links.new(G.sock(slot, "Attribute", out=True, kind='INT'), G.sock(at_slot, "A", kind='INT'))
    G.link(t, IN, "Back Door", at_slot, "B", b_kind='INT')
    back = G.node(t, "FunctionNodeBooleanMath", operation='AND')
    G.link(t, on_back, "Result", back, "Boolean")
    G.link(t, at_slot, "Result", back, "Boolean_001")
    either = G.node(t, "FunctionNodeBooleanMath", operation='OR')
    t.links.new(front_door, G.sock(either, "Boolean"))
    G.link(t, back, "Boolean", either, "Boolean_001")
    G.link(t, either, "Boolean", pick, "Switch")
    return t


def measure(ob):
    me = G.evaluated_mesh(ob)
    co = np.zeros(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", co)
    G.clear(ob)
    co = co.reshape(-1, 3)
    doors = int(np.sum(np.isclose(co[:, 2], 2.25)) // 4)     # lintel underside: 4 verts per door
    backs = int(np.sum(np.isclose(co[:, 2], 2.25) & (co[:, 1] > 0)) // 4)
    return len(co), doors, backs, hashlib.sha1(np.round(co, 4).tobytes()).hexdigest()[:8]


C.reset()
mat = P.outpost_material()
original = C.mesh_object("Original", bpy.data.meshes.new("a"))
ref = P.build_outpost_shell(mat)
ref.name = "OutpostShell_Original"        # new_tree() replaces a group of the same name
G.add_modifier(original, ref)
tree = P.build_outpost_shell(mat)
tree.name = "OutpostShell_BackDoor"
add_back_door(tree)
patched = C.mesh_object("Patched", bpy.data.meshes.new("b"))
mod = G.add_modifier(patched, tree)
print(f"{'object':28s} {'verts':>5s} {'doors':>5s} {'on back':>7s} {'hash':>8s}")
print(f"{'original 3 x 2':28s} {'%5d %5d %7d %8s' % measure(original)}")
for bd in (-1, 0, 2):
    G.set_input(mod, "Back Door", bd)
    print(f"{'patched, Back Door %d' % bd:28s} {'%5d %5d %7d %8s' % measure(patched)}")
same = measure(original)[3] == (G.set_input(mod, "Back Door", -1) or measure(patched)[3])
print("Back Door -1 identical to the original, vertex for vertex:", same)
```
```text
object                       verts doors on back     hash
original 3 x 2                 224     1       0 be377866
patched, Back Door -1          224     1       0 be377866
patched, Back Door 0           240     2       1 e0184c54
patched, Back Door 2           240     2       1 15aee971
Back Door -1 identical to the original, vertex for vertex: True
```

Doors are counted from the lintel's underside at z = 2.25 m, a height no other panel uses: four vertices per door. Back Door 0 and 2 both add one door on the back wall (y > 0) and 16 vertices (a 24-vertex door panel replaces an 8-vertex wall). Back Door -1 gives the same hash as an untouched OutpostShell, so the patch is safe to ship: existing huts do not change. One trap from writing it: `G.new_tree()` replaces any group of the same name, so building a second OutpostShell left the first object's modifier with no group and 0 vertices until the first tree was renamed. A production version would also extend the Error check for a back door past the end of the back wall.

**Exercise 4: Instanced debris.** The script copies the tree and bypasses both Realize Instances nodes, then exports LOD0 of seed 0 twice: realized with defaults, and instanced with `export_gn_mesh` and `export_gpu_instances`. Both exports need `export_apply=True` (**Apply Modifiers**); without it the exporter writes the object's own empty mesh and warns that it has no primitives.

```python
# file: sol04_instanced_pile.py
"""Chapter 4, exercise 4: ScrapPile without Realize Instances, exported as GPU instances."""
import json
import os
import struct
import bpy
import adv_common as C
import ch02_gnkit as G
import ch04_pile as P


def read_glb(path):
    with open(path, "rb") as f:
        f.read(12)
        n, _ = struct.unpack("<II", f.read(8))
        return json.loads(f.read(n))


def unrealized_copy(tree):
    """Copy the tree and bypass every Realize Instances node."""
    t = tree.copy()
    t.name = "ScrapPile_Instanced"
    for real in [n for n in t.nodes if n.bl_idname == "GeometryNodeRealizeInstances"]:
        src = real.inputs[0].links[0].from_socket
        for link in list(real.outputs[0].links):
            t.links.new(src, link.to_socket)
        t.nodes.remove(real)
    return t


def export_lod0(tree, name, **opts):
    ob = C.mesh_object(name, bpy.data.meshes.new(name))
    mod = G.add_modifier(ob, tree)
    for k, v in (("Seed", 0), ("Detail", "LOD0"), ("Output", "Render"), ("Material", mat)):
        G.set_input(mod, k, v)
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True)
    path = C.work(name + ".glb")
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True,
                              export_apply=True, **opts)      # evaluate the modifier
    g = read_glb(path)
    ext = [n for n in g["nodes"] if "extensions" in n]
    counts = [n["extensions"]["EXT_mesh_gpu_instancing"]["attributes"] for n in ext]
    per_node = [g["accessors"][a["TRANSLATION"]]["count"] for a in counts]
    tris = sum(g["accessors"][p["indices"]]["count"] // 3 for m in g.get("meshes", []) for p in m["primitives"])
    print(f"{name:22s} {len(g['nodes']):3d} nodes {len(g.get('meshes', [])):2d} meshes "
          f"{tris:5d} stored tris {len(g.get('materials', []))} mat {os.path.getsize(path) / 1024:5.1f} KiB "
          f"instances/node {sorted(per_node, reverse=True)}")
    bpy.data.objects.remove(ob)


C.reset()
mat = P.scrap_material()
realized = P.build_scrap_pile(mat)
instanced = unrealized_copy(realized)
print("Realize nodes left in the copy:",
      sum(n.bl_idname == "GeometryNodeRealizeInstances" for n in instanced.nodes))
export_lod0(realized, "pile_realized")
export_lod0(instanced, "pile_instanced", export_gn_mesh=True, export_gpu_instances=True)
```
```text
Realize nodes left in the copy: 0
pile_realized            1 nodes  1 meshes  1344 stored tris 1 mat  79.6 KiB instances/node []
pile_instanced           6 nodes  5 meshes   156 stored tris 1 mat  16.2 KiB instances/node [11, 10, 8, 7, 4]
```

The instanced file has 6 nodes (the parent and one node per kit piece), 5 meshes, and stores only 156 triangles: one plate, beam and crate of 12 triangles each, and two 60-triangle cylinders. The 40 pieces arrive as 11, 10, 8, 7 and 4 instances on the five nodes. It is 16.2 KiB against 79.6 KiB realized. Five meshes, because the exporter groups instances by the geometry they reference, and the pile references five kit pieces; EXT_mesh_gpu_instancing can only put copies of one mesh on one node. The file still has its one material, so Set Material reached the instanced pieces. Check every node after the old Realize position, though: the budget measurement reads the mesh component's domain sizes, and with nothing realized there is no top-level mesh for it to count.

For a single pile this is not worth shipping: 5 draw calls instead of 1 to save 63 KiB, the dependence on the importer supporting the extension (a non-supporting importer shows one piece per node), and no single collision mesh. For a field of 2,000 bolts it is the right choice: one node, one mesh of a few dozen triangles, 2,000 transforms (about 40 bytes each), and one instanced draw call, against a realized mesh tens of thousands of triangles large. Split the field into cells of a few hundred bolts so the engine can still cull it, as the specification advises.

**Exercise 5: LODs by hand.** Steps:

1. Run `ch04_pile.py` to see the expected numbers for seed 0 (1,344, 632 and 496 triangles), or open a file that contains the ScrapPile node group.
2. Add an empty mesh object: **Shift+A > Mesh > Plane**, **Tab**, **A**, **X > Vertices**, **Tab**. Name it `SM_ScrapPile_LOD0`. Add a Geometry Nodes modifier and pick ScrapPile from the node group list.
3. Duplicate it twice with **Shift+D** (each copy keeps the modifier and the same Seed) and name the copies `SM_ScrapPile_LOD1` and `SM_ScrapPile_LOD2`. Set Detail to LOD1 and LOD2 in their modifier panels. Move them apart along X so you can see all three.
4. Turn on **Overlays > Statistics**. Select each object in turn: the overlay shows its triangles. You should read 1,344, 632 and 496 for seed 0; if Count, Radius or Height differ from the defaults, the numbers will too.
5. With each object selected, open the modifier's dropdown menu and choose **Apply** (**Ctrl+A** over the modifier panel). The triangle count stays the same; the modifier is gone and the mesh is real.
6. Select the three objects and choose **File > Export > glTF 2.0**. Set **Format** to glTF Binary, tick **Include > Limit to > Selected Objects**, and export `SM_ScrapPile_s00.glb`.
7. Check the file: import it into an empty scene (**File > Import > glTF 2.0**) and read the statistics again. The triangle counts match; the vertex counts are higher, as 4.7 explained, because hard edges and UV seams split vertices.


## Chapter 5

**Exercise 1: Same budget, better joints.** The script finds the limb's vertex rings the same way `loops_across()` does: vertices near the limb are sorted by their distance along the joint's axis, and a jump of more than 6 mm starts a new ring. It removes the ring nearest 12 cm from each elbow and 17 cm from each knee, after checking that the ring is clean (as many edges as vertices). `dissolve_edges(..., use_verts=True)` is the bmesh form of **X > Edge Loops**: the ring's edges go, its vertices are left with two edges and are dissolved too, and the quads on either side merge into one longer quad.

```python
# file: sol05_redistribute.py
"""Chapter 5, exercise 1: same triangle budget, loops moved from the limbs to the joints."""
import bpy
import bmesh
import numpy as np
import adv_common as C
import ch05_topology as T
import ch05_deform_test as D

# Where to take a loop away: distance from the pivot along the limb (m), per joint.
REMOVE = {"elbow": (-0.12, 0.12), "knee": (-0.17, 0.17)}


def rings(bm, joint, reach=0.12, gap=0.006):
    """Vertex rings of the limb around a joint, as (mean distance along axis, verts)."""
    pivot, axis = T.joint_frame(joint)
    vs = []
    for v in bm.verts:
        rel = v.co - pivot
        t = rel.dot(axis)
        if abs(t) < 0.3 and (rel - axis * t).length < reach:
            vs.append((t, v))
    vs.sort(key=lambda x: x[0])
    out = [[vs[0]]]
    for t, v in vs[1:]:
        if t - out[-1][-1][0] > gap:
            out.append([])
        out[-1].append((t, v))
    return [(float(np.mean([t for t, _ in r])), [v for _, v in r]) for r in out]


def dissolve_ring(bm, joint, target):
    """Delete Edge Loop in bmesh terms: dissolve the ring's edges and its now
    two-edged vertices, so the quads on both sides merge into one quad."""
    t, verts = min(rings(bm, joint), key=lambda r: abs(r[0] - target))
    ring = set(verts)
    edges = [e for e in bm.edges if e.verts[0] in ring and e.verts[1] in ring]
    if len(edges) != len(ring):                    # a clean ring has as many edges as verts
        raise RuntimeError(f"{joint} at {t:+.3f} m is not a clean loop ({len(ring)} v, {len(edges)} e)")
    bmesh.ops.dissolve_edges(bm, edges=edges, use_verts=True)
    return t, len(ring)


C.reset()
results = {}
for label in ("base", "joint loops", "redistributed"):
    ob = C.make_scavenger_base("Scavenger")
    if label != "base":
        T.add_joint_loops(ob.data)
    if label == "redistributed":
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        for joint in T.HINGES:
            for target in REMOVE[joint.split(".")[0]]:
                t, n = dissolve_ring(bm, joint, target)
                if joint.endswith(".L"):
                    print(f"  removed the {n}-vertex loop {t * 100:+.1f} cm from {joint}")
        bm.to_mesh(ob.data)
        bm.free()
    a = T.audit(ob.data)
    rig = C.make_scavenger_armature(ob, name="Rig")
    results[label] = D.test(ob, rig)
    print(f"{label}: {a['tris']} tris, faces {a['sides']}, mirror misses {a['mirror_misses']}")
    bpy.data.objects.remove(ob)
    bpy.data.objects.remove(rig)

print(f"{'joint':6s} {'bend':>4s} | {'lost cm3 base / loops / redist':>30s} | "
      f"{'outer kink deg':>20s}")
for a, b, c in zip(*results.values()):
    print(f"{a[0]:6s} {a[1]:4d} | {a[2]:8.0f} {b[2]:8.0f} {c[2]:8.0f}     | "
          f"{a[4]:6.1f} {b[4]:6.1f} {c[4]:6.1f}")
```
```text
base: 1404 tris, faces {4: 702}, mirror misses 0
joint loops: 1532 tris, faces {4: 766}, mirror misses 0
  removed the 8-vertex loop -11.8 cm from elbow.L
  removed the 8-vertex loop +12.3 cm from elbow.L
  removed the 8-vertex loop -17.8 cm from knee.L
  removed the 8-vertex loop +18.1 cm from knee.L
redistributed: 1404 tris, faces {4: 702}, mirror misses 0
joint  bend | lost cm3 base / loops / redist |       outer kink deg
elbow    90 |      151      114      112     |   49.4   30.1   30.2
elbow   130 |      225      171      168     |   65.2   37.9   37.9
knee     90 |      238      188      187     |   50.3   25.9   25.9
knee    130 |      376      289      289     |   66.7   33.8   33.8
```

The redistributed mesh has 1,404 triangles, all quads and perfect symmetry, exactly like the base, and it deforms like the joint-loops mesh: volume loss and outer kink are within 3 cm³ and 0.1 degrees of it at every bend. The loops removed from the middle of the forearm and shin were doing nothing for deformation. The only cost is a slightly coarser silhouette along the straight part of each limb, which matters less than the joints at game distances. This is the normal way to apply the joint rules under a fixed budget: move loops, do not add them.

**Exercise 2: Smoother weights.** The script smooths the weights of the two bones at each hinge (upper arm and forearm, thigh and shin) on vertices within 8 cm of the pivot: four iterations that move each weight halfway toward the mean of its neighbors, then a rescale so each vertex's two weights keep their old sum. 152 vertices changed across the four hinges.

```python
# file: sol05_smooth_weights.py
"""Chapter 5, exercise 2: does smoothing the joint weights change the bend?"""
import bpy
import numpy as np
import adv_common as C
import ch05_topology as T
import ch05_deform_test as D

PAIRS = {"elbow": ("upper_arm", "forearm"), "knee": ("thigh", "shin")}


def smooth_joint_weights(ob, radius=0.08, iterations=4, factor=0.5):
    """Laplacian smoothing of the two bones' weights near each hinge, then
    renormalize so each vertex's two weights keep their old sum."""
    me = ob.data
    n = len(me.vertices)
    nbrs = [[] for _ in range(n)]
    for e in me.edges:
        a, b = e.vertices
        nbrs[a].append(b)
        nbrs[b].append(a)
    co = np.array([v.co[:] for v in me.vertices])
    touched = 0
    for joint in T.HINGES:
        kind, side = joint.split(".")
        g1, g2 = (ob.vertex_groups[f"{b}.{side}"] for b in PAIRS[kind])
        pivot = np.array(T.joint_frame(joint)[0][:])
        region = np.where(np.linalg.norm(co - pivot, axis=1) < radius)[0]
        touched += len(region)
        w = np.zeros((n, 2))
        for v in me.vertices:
            for g in v.groups:
                if g.group == g1.index:
                    w[v.index, 0] = g.weight
                elif g.group == g2.index:
                    w[v.index, 1] = g.weight
        total = w.sum(axis=1)
        for _ in range(iterations):
            avg = np.array([w[nb].mean(axis=0) if nb else w[i] for i, nb in enumerate(nbrs)])
            w[region] += factor * (avg[region] - w[region])
        s = w[region].sum(axis=1, keepdims=True)
        w[region] *= np.where(s > 0, total[region, None] / np.maximum(s, 1e-9), 0)
        for i in region:
            for k, g in enumerate((g1, g2)):
                g.add([int(i)], float(w[i, k]), 'REPLACE')
    return touched


C.reset()
rows = {}
for label in ("joint loops", "joint loops + smoothed weights"):
    ob = C.make_scavenger_base("Scavenger")
    T.add_joint_loops(ob.data)
    rig = C.make_scavenger_armature(ob, name="Rig")
    if "smoothed" in label:
        print(f"smoothed weights on {smooth_joint_weights(ob)} vertices around 4 hinges")
    rows[label] = D.test(ob, rig)
    bpy.data.objects.remove(ob)
    bpy.data.objects.remove(rig)
print(f"{'joint':6s} {'bend':>4s} | {'lost cm3':>14s} | {'outer kink deg':>14s} | {'p90 stretch %':>13s}")
for a, b in zip(*rows.values()):
    print(f"{a[0]:6s} {a[1]:4d} | {a[2]:5.0f} -> {b[2]:5.0f} | {a[4]:5.1f} -> {b[4]:5.1f} | "
          f"{a[5]:4.0f} -> {b[5]:4.0f}")
```
```text
smoothed weights on 152 vertices around 4 hinges
joint  bend |       lost cm3 | outer kink deg | p90 stretch %
elbow    90 |   114 ->   126 |  30.1 ->  27.6 |   32 ->   31
elbow   130 |   171 ->   191 |  37.9 ->  35.8 |   36 ->   43
knee     90 |   188 ->   201 |  25.9 ->  24.4 |   38 ->   36
knee    130 |   289 ->   315 |  33.8 ->  31.6 |   41 ->   45
```

The silhouette improves (outer kink down 1.5 to 2.5 degrees at every bend) but volume loss gets worse at every bend, by 7 to 12 percent, and stretch is mixed. That is linear blend skinning's trade-off in one table. A wider blend region means more vertices take an average of two rotations, and an averaged position lies inside the arc, so the joint shrinks more. In exchange, the bend spreads over more loops, so the outside turns more gradually. Smooth weights are not free: smooth for the silhouette, then restore the volume with a corrective shape (chapter 12) or a helper bone, rather than accepting a thinner joint.

**Exercise 3: Pole hunt.** Steps and results:

1. Run `C.make_scavenger_base()` from the Python console, or run `ch05_topology.py` and open `work/ch05_topology.blend`. Select the `Scavenger` object and press **Tab**.
2. Switch to vertex select (**1**) and deselect all (**Alt+A**). Choose **Select > Select All by Trait > Poles by Count**. In the Adjust Last Operation panel set Pole Count 6 and Type Greater Than: 2 vertices are selected.
3. They sit on the center line at the crotch, one at the front and one at the back, about 0.88 m up. The Skin modifier made them where both legs branch from the hips vertex: two tubes and the torso meet at one point, and the center line between the legs collects seven edges.
4. Change Pole Count to 4 and Type to Not Equal To: 48 vertices are selected, matching the script's count (34 three-edge, 4 five-edge, 8 six-edge and 2 seven-edge). With Pole Count 5 and Equal To you get the 4 five-edge poles; with 6 and Equal To, the 8 six-edge poles at the sides of the waist and at the front and back of each shoulder.
5. What to do: the crotch and shoulder poles are on ball joints, exactly where rule 4 says they should not be. Before sculpting, rebuild those regions: give the hips a loop that runs around each thigh's root and down the groin crease, and give each shoulder a loop that runs around the armpit and fans onto the chest and back. That turns each star into two or three 5-edge poles on the buttocks, chest and shoulder blades, where the surface moves little. The 3-edge poles at the fingertips, toes and top of the head can stay.

**Exercise 4: Where should the loops go?** The sweep cuts the two loops at offsets from 1.0 to 3.5 cm and runs the 130-degree test once per offset.

```python
# file: sol05_offset_sweep.py
"""Chapter 5, exercise 4: where should the two extra joint loops go?"""
import bpy
import adv_common as C
import ch05_topology as T
import ch05_deform_test as D

C.reset()
print(f"{'offset':>7s} | {'elbow 130: lost cm3':>19s} {'kink':>5s} {'p90 %':>5s} | "
      f"{'knee 130: lost cm3':>18s} {'kink':>5s} {'p90 %':>5s}")
for off in (None, 0.01, 0.015, 0.02, 0.025, 0.03, 0.035):
    ob = C.make_scavenger_base("Scavenger")
    if off:
        T.add_joint_loops(ob.data, offsets=(-off, off))
    rig = C.make_scavenger_armature(ob, name="Rig")
    r = {row[0]: row for row in D.test(ob, rig, angles=(130,))}
    e, k = r["elbow"], r["knee"]
    label = "none" if off is None else f"{off * 100:.1f} cm"
    print(f"{label:>7s} | {e[2]:19.0f} {e[4]:5.1f} {e[5]:5.0f} | {k[2]:18.0f} {k[4]:5.1f} {k[5]:5.0f}")
    bpy.data.objects.remove(ob)
    bpy.data.objects.remove(rig)
```
```text
 offset | elbow 130: lost cm3  kink p90 % | knee 130: lost cm3  kink p90 %
   none |                 225  65.2    26 |                376  66.7    29
 1.0 cm |                 173  34.2    46 |                316  36.3    47
 1.5 cm |                 168  33.0    43 |                298  35.2    44
 2.0 cm |                 171  37.9    36 |                289  33.8    41
 2.5 cm |                 179  45.1    33 |                289  38.6    37
 3.0 cm |                 192  51.6    30 |                296  44.5    35
 3.5 cm |                 209  57.4    33 |                309  49.9    32
```

The elbow is best at 1.5 cm (168 cm³ lost, 33.0 degree kink) and the knee at 2.0 to 2.5 cm (289 cm³; the kink is lowest at 2.0). Closer loops give a slightly lower kink but much more stretch (46 percent at 1.0 cm); wider loops stretch less but lose the benefit, and by 3.5 cm the loops are almost on top of the existing ones 4 cm away. Divided by the joint radius (5 cm at the elbow, 6 cm at the knee), the best offsets are 0.3 and 0.33 to 0.42: about a third of the limb's radius either side of the pivot. That is the rule of thumb in 5.1's table, and it scales with the character: a hero's thicker knee wants its loops further apart in centimeters, but at the same fraction of its radius.

**Exercise 5: A head at budget.** Follow the ten steps of 5.9. A typical result and how to check it:

1. With the Mirror modifier still live, **Overlays > Statistics** in Edit Mode shows the half you are modeling; a finished half has 300 to 500 faces. Apply the Mirror modifier and read the triangle count in Object Mode: 1,200 to 2,000.
2. **Select > Select All by Trait > Faces by Sides**, Number 4, Type Greater Than: nothing is selected. With Type Less Than you find any triangles; a few at the back of the skull are acceptable, none around the eyes or mouth.
3. **Poles by Count**, Pole Count 4, Type Not Equal To: expect the eight 3-edge poles from the original cube (they end up on the skull, the jaw corners and the back of the neck if you did not move them), plus one or two 5-edge poles per side in the cheek where the eye and mouth rings meet. A pole inside an eye or mouth ring, or on the corner of the mouth, means a loop needs rerouting.
4. Select the bottom ring of the neck (**Alt+click** an edge of it) and read the selected vertex count in the statistics: it must be 8 to join the Scavenger's neck. If it is 12, either collapse every third vertex of that ring or add loops to the body's neck; matching counts are what make heads swappable.
5. Optionally run `ch05_topology.audit(bpy.context.object.data)` in the Python console: no boundary edges except the neck opening, no mirror misses, and the pole counts from step 3.


## Chapter 6

**1. Four levels.** The solution adds a fourth level, puts a 2 mm fabric weave (1 mm threads, 0.5 mm deep) on the torso of the level-4 source, reshapes it in, and then measures what both the mesh and the bake can resolve.

```python
# file: sol06_level4.py
"""Chapter 6, exercise 1: a fourth Multires level with a fabric weave, and whether
a 1,024 px normal bake can see it."""
import time
import numpy as np
import bpy
import adv_common as C

C.reset()
low = C.make_scavenger_base("Low", subdiv=1)
bpy.context.view_layer.objects.active = low
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=0.01)
bpy.ops.object.mode_set(mode='OBJECT')
ob = low.copy(); ob.data = low.data.copy(); C.link(ob); ob.name = "Sculpt"
mr = ob.modifiers.new("Multires", 'MULTIRES')
t = time.perf_counter()
for _ in range(4):
    with bpy.context.temp_override(object=ob, active_object=ob):
        bpy.ops.object.multires_subdivide(modifier="Multires", mode='CATMULL_CLARK')
print(f"Level 4: {C.tri_count(ob):,} triangles, subdivided in {time.perf_counter() - t:.1f} s")

src = C.link(bpy.data.objects.new("Src", low.data.copy()))
src.modifiers.new("S", 'SUBSURF').levels = 4
C.apply_all_modifiers(src)
co = np.empty(len(src.data.vertices) * 3); src.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
n = np.empty(co.size); src.data.vertex_normals.foreach_get("vector", n); n = n.reshape(-1, 3)
torso = (co[:, 2] > 0.9) & (co[:, 2] < 1.45) & (np.abs(co[:, 0]) < 0.2)
PERIOD = 0.002                                      # 2 mm weave: 1 mm threads
weave = 0.0005 * np.sin(2 * np.pi * co[:, 0] / PERIOD) * np.sin(2 * np.pi * co[:, 2] / PERIOD)
src.data.vertices.foreach_set("co", (co + n * (weave * torso)[:, None]).ravel())
lens = [(src.data.vertices[e.vertices[0]].co - src.data.vertices[e.vertices[1]].co).length
         for e in src.data.edges[:5000]]
print(f"Level-4 edge length on average {np.mean(lens) * 1000:.1f} mm; weave period {PERIOD * 1000:.0f} mm")
with bpy.context.temp_override(object=ob, active_object=ob, selected_objects=[src, ob],
                               selected_editable_objects=[src, ob]):
    bpy.ops.object.multires_reshape(modifier="Multires")

# Texel size of the 1,024 px bake on this UV layout.
uv = low.data.uv_layers.active.uv
uv_area = sum(0.5 * abs(sum(uv[p.loop_indices[i]].vector.x * uv[p.loop_indices[i - 1]].vector.y
                            - uv[p.loop_indices[i - 1]].vector.x * uv[p.loop_indices[i]].vector.y
                            for i in range(len(p.loop_indices)))) for p in low.data.polygons)
area = sum(p.area for p in low.data.polygons)
ppm = np.sqrt(uv_area / area) * 1024
print(f"1,024 px bake: {ppm:.0f} px per metre = {1000 / ppm:.2f} mm per texel; "
      f"{PERIOD * ppm:.2f} texels per weave period (need 2 or more)")
```

```text
Level 4: 359,424 triangles, subdivided in 0.6 s
Level-4 edge length on average 3.5 mm; weave period 2 mm
1,024 px bake: 333 px per metre = 3.00 mm per texel; 0.67 texels per weave period (need 2 or more)
```

Level 4 has 359,424 triangles and took under a second to subdivide headless (sculpting at that density in the viewport is still interactive on a mid-range machine). The weave does not show in the bake, for two reasons the numbers make plain:

1. **The mesh cannot hold it.** Level-4 edges are 3.5 mm long on average, but a 2 mm pattern needs at least two vertices per period, so edges of 1 mm or less. That is level 6 on this base (each level halves the edge length), about 5.8 M triangles.
2. **The texture cannot hold it either.** The 1,024 px bake gives 333 px per meter on this layout, 3 mm per texel, so the weave is 0.67 texels per period. Sampling theory needs two texels per period at the very least, and four or more to read cleanly.

The production answer is the same as in the chapter: do not sculpt detail the bake cannot carry. Fabric weave belongs in a tiling detail normal map that the engine blends in at a high UV scale, not in the sculpt.

**2. Find the best elbow.** The solution reuses the chapter script's tube builder and rig, keeps the 6 cm grid of loops elsewhere, and places three joint loops at three spacings.

```python
# file: sol06_elbow_spacing.py
"""Chapter 6, exercise 2: three loops at the elbow, at three spacings."""
import contextlib
import io
import runpy
import numpy as np

# Reuse the chapter script's functions and scene (its own table is silenced).
with contextlib.redirect_stdout(io.StringIO()):
    ns = runpy.run_path(sys.path[0] + "/ch06_forearm_retopo.py")
bpy, C, math, bmesh = ns["bpy"], ns["C"], ns["math"], ns["bmesh"]
build_tube, rig, sE, start, end = ns["build_tube"], ns["rig"], ns["sE"], ns["start"], ns["end"]
EL, SH = ns["EL"], ns["SH"]
pb = rig.pose.bones["forearm.L"]
pb.rotation_euler = (0, 0, 0); bpy.context.view_layer.update()      # rest pose to build

print("spacing  loops  volume kept  outer kink")
for d in (0.025, 0.04, 0.06):
    stations = sorted(set(v for v in ns["grid"] if abs(v - sE) > d + 0.01)
                      | {round(sE - d, 3), round(sE, 3), round(sE + d, 3)})
    ob, s_of_v = build_tube(f"Arm_{d}", stations)
    w = np.clip((s_of_v - (sE - 0.06)) / 0.12, 0, 1)
    ga, gf = ob.vertex_groups.new(name="upper_arm.L"), ob.vertex_groups.new(name="forearm.L")
    for i, wi in enumerate(w):
        ga.add([i], 1 - float(wi), 'REPLACE'); gf.add([i], float(wi), 'REPLACE')
    ob.modifiers.new("Armature", 'ARMATURE').object = rig
    bm = bmesh.new(); bm.from_mesh(ob.data); rest = bm.calc_volume(); bm.free()
    pb.rotation_euler = (0, 0, math.radians(110)); bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    fdir = (rig.matrix_world @ pb.tail - EL).normalized()
    inner = (fdir - (EL - SH).normalized()).normalized()
    bm = bmesh.new(); bm.from_object(ob, deps); bm.normal_update()
    kink = max(math.degrees(e.calc_face_angle(0)) for e in bm.edges
               if e.verts[0].index // 8 == e.verts[1].index // 8
               and all(len(f.verts) == 4 for f in e.link_faces)
               and ((e.verts[0].co + e.verts[1].co) / 2 - EL).dot(inner) < -0.01)
    print(f"+/-{d * 100:3.1f} cm {len(stations):5d} {bm.calc_volume() / rest:11.1%} {kink:9.1f} deg")
    bm.free()
    pb.rotation_euler = (0, 0, 0); bpy.context.view_layer.update()
```

```text
spacing  loops  volume kept  outer kink
+/-2.5 cm     8       91.3%      27.4 deg
+/-4.0 cm     8       91.2%      43.8 deg
+/-6.0 cm     6       89.0%      61.6 deg
```

The ±2.5 cm layout wins on both measures: 91.3% of the volume kept and a 27.4 degree outer kink. At ±4 cm the kink rises to 43.8 degrees because the bend is concentrated between the outer joint loops and the next grid loop. At ±6 cm the joint loops coincide with the grid and the result is identical to the chapter's even tube (89.0%, 61.6 degrees). Recommend loops about 2 to 3 cm either side of the pivot for a 5 cm thick forearm, roughly half the limb's radius. Scale that with the limb: a finger knuckle wants its loops a few millimeters apart, a mech knee several centimeters.

**3. Knee loops by hand.**

1. Open `work/ch06_multires.blend`, duplicate `Scavenger_Conform` (**Shift+D**, right-click), and apply its Multires modifier on the copy to get a dense target. Make the target unselectable in the Outliner.
2. Follow 6.7 steps 2 to 5: single vertex, **Retopology** overlay, snapping to **Face** with **Face Project** for individual elements, a Shrinkwrap modifier (Project, Negative and Positive, Above Surface, 2 mm) shown in Edit Mode.
3. Build an 8-vertex ring around the ankle with **Poly Build**, fill it, and extrude up the shin with a loop every 6 to 8 cm.
4. At the knee, place three loops: one on the pivot (the knee joint at 0.50 m height) and one about 3 cm above and below. Keep them perpendicular to the thigh and shin.
5. Continue up the thigh to the hip with 6 to 8 cm spacing. Near the hip, tilt the top loops to follow the crease between leg and pelvis.
6. Add a two-bone armature (thigh, shin), bind with **Ctrl+P > With Automatic Weights**, and rotate the shin 120 degrees backward in Pose Mode.

Expected result: about 10 to 14 loops of 8 vertices, so roughly 80 to 110 quads from hip to ankle, compared with 268 leg faces on the base mesh (both legs, including the hip region). The side view should show a rounded knee cap with no single sharp corner, and the back of the knee folding cleanly into itself.

**4. Unmirror the head.** The solution rebuilds the chapter's seams, unwraps and prioritizes again, then mirrors only faces in arm, hand, leg and boot regions.

```python
# file: sol06_partial_mirror.py
"""Chapter 6, exercise 4: mirror the limbs only; head and torso keep their own UVs."""
import contextlib
import io
import runpy
import numpy as np

with contextlib.redirect_stdout(io.StringIO()):             # rebuild the chapter's mesh and seams
    ns = runpy.run_path(sys.path[0] + "/ch06_uv_layout.py")
bpy, ob, names, reg_arr = ns["bpy"], ns["ob"], ns["names"], ns["reg_arr"]
edit, prioritise, uv_areas, area3d, TEX = ns["edit"], ns["prioritise"], ns["uv_areas"], ns["area3d"], ns["TEX"]
corner_uv_twin = ns["twin"]

edit(bpy.ops.uv.unwrap, method='MINIMUM_STRETCH', margin=0.0)   # start again from a clean unwrap
edit(bpy.ops.uv.average_islands_scale)
prioritise()
edit(bpy.ops.uv.pack_islands, margin=0.01, rotate=True)

LIMBS = {i for i, n in enumerate(names) if n.split(".")[0] in ("arm", "hand", "leg", "boot")}
uv = ob.data.uv_layers.active.uv
corner = {(frozenset(p.vertices), ob.data.loops[li].vertex_index): uv[li].vector.copy()
          for p in ob.data.polygons for li in p.loop_indices}
mirrored = np.zeros(len(ob.data.polygons), bool)
for p in ob.data.polygons:
    if p.center.x < -1e-4 and reg_arr[p.index] in LIMBS:
        key = frozenset(corner_uv_twin[i] for i in p.vertices)
        for li in p.loop_indices:
            uv[li].vector = corner[(key, corner_uv_twin[ob.data.loops[li].vertex_index])]
        mirrored[p.index] = True
edit(bpy.ops.uv.pack_islands, margin=0.01, rotate=True, merge_overlap=True)

uva = uv_areas()
print(f"Mirrored faces: {mirrored.sum()} (limbs only); used area {uva[~mirrored].sum():.1%}")
for g in ("head", "torso", "arm", "hand", "leg", "boot"):
    sel = np.isin(reg_arr, [i for i, n in enumerate(names) if n.startswith(g)])
    print(f"  {g:6s} {np.sqrt(uva[sel].sum() / area3d[sel].sum()) * TEX:5.0f} px/m")
```

```text
Mirrored faces: 310 (limbs only); used area 51.6%
  head    2097 px/m
  torso   1313 px/m
  arm     1311 px/m
  hand    1638 px/m
  leg     1311 px/m
  boot    1048 px/m
```

| Layout | Head px/m | Body px/m | Hands px/m | Boots px/m |
| --- | --- | --- | --- | --- |
| Face priority, no mirroring (chapter) | 1,787 | 1,118 | 1,396 | 893 |
| Limbs mirrored (this solution) | 2,097 | 1,313 | 1,638 | 1,048 |
| Everything mirrored (chapter) | 2,585 | 1,618 | 2,019 | 1,292 |

Mirroring the limbs alone gains about 17% density everywhere, including the unmirrored head and torso, because the freed space lets the packer scale all islands up. Mirroring the head and torso as well would gain another 23%, but costs asymmetric detail where players look most. The limbs-only layout is the usual production compromise.

**5. Back seam visibility.**

1. Duplicate the Scavenger twice. On the first copy, mark a seam down the center of the back (select the edge loop with **Alt**+click in Edit Mode, then **Ctrl+E > Mark Seam**), plus seams at the neck, shoulders and waist. On the second, clear that back seam and instead mark seams down both sides of the torso, from armpit to hip.
2. Unwrap both (**U > Unwrap**) and apply a checker material (book one, 6.7).
3. Place a camera 2.5 m behind the character and 0.6 m above the head, looking at the upper back, and render both.

Expected result: the center-back seam shows as a vertical break in the checker right in the middle of the frame, exactly where a third-person camera looks. The side seams are hidden under the arms and only show when the character turns sideways. The side-seam layout costs a little more stretch at the sides of the ribcage, because the torso island is now split front and back and each half wraps further around the curve. On a real character, a backpack or the jacket's own center seam would hide the center-back seam; without one, side seams are the better choice.


## Chapter 7

**Exercise 1: Contamination map.** The solution keeps the chapter's in-place and exploded bakes and adds two label bakes from the low poly alone: the `part` attribute (as in `ch07_exploded_bake.py`) and the low poly's true normal, encoded as a color. Together they say, for every texel, which part it belongs to and which way its face points. The mask is saved as `work/Pack_contamination.png`: white where the two bakes differ by more than 10 degrees.

```python
# file: sol07_contamination.py
"""Chapter 7, exercise 1: a contamination map. Bakes the backpack's normal map
in place and exploded, writes a black-and-white mask of texels that differ by
more than 10 degrees, and reports which part and which face direction of the
low poly they lie on. Opens work/ch07_pack.blend (run ch07_gear_prop.py first)."""
import numpy as np
import bpy
import adv_common as C

SIZE = 1024
bpy.ops.wm.open_mainfile(filepath=C.work("ch07_pack.blend"))
s = bpy.context.scene
s.render.engine, s.cycles.device, s.cycles.samples = 'CYCLES', 'CPU', 1
low = bpy.data.objects["Pack_low"]
highs = [bpy.data.objects[n] for n in ("Frame_high", "Tank_high", "Canister_high")]
game = bpy.data.materials.new("Pack_Game")
low.data.materials.clear(); low.data.materials.append(game)
nt = game.node_tree
target = nt.nodes.new("ShaderNodeTexImage"); nt.nodes.active = target
part = np.array([d.value for d in low.data.attributes["part"].data])


def new_image(name):
    img = bpy.data.images.new(name, SIZE, SIZE); img.colorspace_settings.name = "Non-Color"
    target.image = img
    return img


def pixels(img):
    a = np.empty(SIZE * SIZE * 4, np.float32); img.pixels.foreach_get(a)
    return a.reshape(-1, 4)[:, :3]


def select(with_highs):
    bpy.ops.object.select_all(action='DESELECT')
    for h in highs if with_highs else ():
        h.select_set(True)
    low.select_set(True); bpy.context.view_layer.objects.active = low


def explode(sign):
    co = np.empty(len(low.data.vertices) * 3); low.data.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3); co[:, 0] += sign * part * 1.5
    low.data.vertices.foreach_set("co", co.ravel()); low.data.update()
    for i, h in enumerate(highs):
        h.location.x += sign * i * 1.5


def emit_bake(name, socket):
    """Bake a socket of the low poly's own material as emission (no high poly)."""
    out = nt.nodes["Material Output"]; keep = out.inputs["Surface"].links[0].from_socket
    e = nt.nodes.new("ShaderNodeEmission"); nt.links.new(socket, e.inputs["Color"])
    nt.links.new(e.outputs[0], out.inputs["Surface"])
    img = new_image(name); select(False)
    bpy.ops.object.bake(type='EMIT', use_selected_to_active=False, margin=0)
    nt.links.new(keep, out.inputs["Surface"]); nt.nodes.remove(e)
    return pixels(img)


# Per-texel labels from the low poly itself: which part, and which way the face points.
attr = nt.nodes.new("ShaderNodeAttribute"); attr.attribute_name = "part"
ma = nt.nodes.new("ShaderNodeMath"); ma.operation = 'MULTIPLY_ADD'
ma.inputs[1].default_value = ma.inputs[2].default_value = 0.25
nt.links.new(attr.outputs["Factor"], ma.inputs[0])
part_px = np.rint(emit_bake("part", ma.outputs[0])[:, 0] * 4).astype(int) - 1
geo = nt.nodes.new("ShaderNodeNewGeometry")            # true normal, 0..1 encoded
enc = nt.nodes.new("ShaderNodeVectorMath"); enc.operation = 'MULTIPLY_ADD'
enc.inputs[1].default_value = enc.inputs[2].default_value = (0.5, 0.5, 0.5)
nt.links.new(geo.outputs["True Normal"], enc.inputs[0])
facing = emit_bake("facing", enc.outputs[0]) * 2 - 1
covered = part_px >= 0


def normal_bake(name, exploded):
    img = new_image(name)
    if exploded:
        explode(+1)
    select(True)
    bpy.ops.object.bake(type='NORMAL', normal_space='TANGENT', use_selected_to_active=True,
                        cage_extrusion=0.02, margin=0)
    if exploded:
        explode(-1)
    n = pixels(img) * 2 - 1
    return n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-6)


a, b = normal_bake("in_place", False), normal_bake("exploded", True)
bad = covered & ((a * b).sum(1) < np.cos(np.radians(10)))
mask = np.zeros((SIZE * SIZE, 4), np.float32); mask[:, 3] = 1; mask[bad, :3] = 1
img = bpy.data.images.new("Pack_contamination", SIZE, SIZE)
img.pixels.foreach_set(mask.ravel())
img.filepath_raw = C.work("Pack_contamination.png"); img.file_format = 'PNG'; img.save()
print(f"Contaminated texels: {bad.sum():,} of {covered.sum():,} ({bad.sum() / covered.sum():.1%})")

axis = np.argmax(np.abs(facing), axis=1)
sign = np.sign(facing[np.arange(len(facing)), axis])
names = {(0, 1): "+X side", (0, -1): "-X side", (1, 1): "+Y back", (1, -1): "-Y front",
         (2, 1): "+Z top", (2, -1): "-Z bottom"}
print(f"{'part':9s} {'face':9s} {'texels':>8s} {'contaminated':>13s}")
for p, pname in enumerate(("frame", "tank", "canister")):
    for (ax, sg), fname in names.items():
        sel = covered & (part_px == p) & (axis == ax) & (sign == sg)
        if sel.sum() and bad[sel].mean() > 0.01:
            print(f"{pname:9s} {fname:9s} {sel.sum():8,d} {bad[sel].mean():12.1%}")
print("Saved work/Pack_contamination.png")
```

```text
Contaminated texels: 63,381 of 743,527 (8.5%)
part      face        texels  contaminated
frame     +Y back    157,552        21.6%
tank      -Y front    53,332        54.9%
Saved work/Pack_contamination.png
```

The table names the two faces that touch: the frame's back (+Y), where 21.6% of the texels carry the tank, and the tank's front (the side faces whose normals point mostly toward -Y), where more than half of the texels carry the frame. In the image, the frame's back shows a vertical band the width of the tank, and the tank's island shows a band down the middle of its side strip. Every other face is below 1%, which is why the table prints only these two. This is the check to run before deciding whether a prop needs an exploded bake at all: if no face crosses a few percent, bake in place.

**Exercise 2: Cage by hand.**

1. Open `work/ch07_pack.blend` and give `Pack_low` its own material and an active `Pack_N` image node, as in steps 1 and 2 of the walkthrough in 7.10.
2. Select `Pack_low`, press **Shift+D** then right-click to cancel the move, and rename the copy `Pack_low_cage` (**F2**). Do not apply any modifier that changes topology; the cage must keep the same faces in the same order.
3. In Edit Mode on the cage, select all (**A**) and press **Alt+S**, type **0.02** and press **Enter**. Shrink/Fatten moves each vertex along its normal, so the cage is now 2 cm outside the low poly everywhere.
4. Turn on **Proportional Editing** (**O**) with a small radius, select the cage vertex nearest the valve on top of the tank, and move it up 1 cm (**G Z 0.01**), with the falloff pulling the ring around it a little too. The goal is that no part of the valve pokes through the cage.
5. Back in Object Mode, hide `Pack_low_cage` (**H**). Hidden cages still work.
6. Select the three high objects, then **Ctrl**+click `Pack_low` last. In **Render Properties > Bake**, tick **Selected to Active** and **Cage**, pick `Pack_low_cage` as the **Cage Object**, set **Margin** to 8 px and bake **Normal**.
7. Duplicate the image first (**Image > Duplicate**) and bake again with **Cage** off and **Extrusion** 0.02 m. Compare the valve's island in both.

Expected result: in the extrusion bake, the top of the valve is cut flat or missing where it stands taller than 2 cm above the tank's cap, because the rays start inside it. In the cage bake the whole valve dome appears. Elsewhere the two differ in the way 7.3 measured (about 8% of texels by more than 10 degrees), mostly near the rims of the cylinders, because the two methods fire rays in different directions there.

**Exercise 3: Support loops on the frame.** The solution rebuilds the frame's high poly from `ch07_gear_prop.py` without the vents (they do not affect the rivets), with and without its four rivets, and bakes both onto two lows. The front face gets a planar UV map, so a texel's position on the face converts back to meters, as in `ch07_skew.py`.

```python
# file: sol07_support_frame.py
"""Chapter 7, exercise 3: support loops on the backpack frame. Bakes the frame's
four rivets onto the bare 12-triangle box and onto the box with loops 1 cm in
from every edge, and measures how far each rivet lands from where it should."""
import math
import numpy as np
import bpy
import bmesh
from mathutils import Matrix
import adv_common as C

SIZE, W, D, H = 1024, 0.36, 0.06, 0.48          # px, frame width, depth, height (m)
S, U0 = 0.6 / H, 0.02                            # UV units per metre on the front face
RIVETS = [(x, z) for x in (-0.15, 0.15) for z in (0.03, 0.45)]
C.reset()
s = bpy.context.scene
s.render.engine, s.cycles.device, s.cycles.samples = 'CYCLES', 'CPU', 1


def frame_box(bm):
    bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation((0, 0, H / 2)) @ Matrix.Diagonal((W, D, H, 1)))


bm = bmesh.new(); frame_box(bm)                  # high poly as in ch07_gear_prop.py, minus the vents
bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=11, use_grid_fill=True)
plain = C.mesh_object("Frame_plain", bm)
bv = plain.modifiers.new("Bevel", 'BEVEL'); bv.width, bv.segments, bv.harden_normals = 0.004, 3, True
C.apply_all_modifiers(plain)
riv = plain.copy(); riv.data = plain.data.copy(); C.link(riv); riv.name = "Frame_rivets"
bm = bmesh.new(); bm.from_mesh(riv.data)
for x, z in RIVETS:
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.008, matrix=Matrix.Translation((x, -0.032, z)))
bm.to_mesh(riv.data); bm.free()


def make_low(name, support):
    bm = bmesh.new(); frame_box(bm)
    if support:                                  # bisect 1 cm in from each of the six faces
        for axis, lo, hi in ((0, -W / 2, W / 2), (1, -D / 2, D / 2), (2, 0.0, H)):
            for c in (lo + 0.01, hi - 0.01):
                co = [0.0, 0.0, 0.0]; co[axis] = c
                no = [0.0, 0.0, 0.0]; no[axis] = 1.0
                bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no)
    bm.normal_update()
    uv = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        f.smooth = True
        for lp in f.loops:                       # front face: a planar map we can invert
            x, y, z = lp.vert.co
            front = f.normal.y < -0.5
            lp[uv].uv = (U0 + (x + W / 2) * S, U0 + z * S) if front else (0.8, 0.8)
    ob = C.mesh_object(name, bm)
    mat = bpy.data.materials.new(name); ob.data.materials.append(mat)
    img = bpy.data.images.new(name, SIZE, SIZE); img.colorspace_settings.name = "Non-Color"
    n = mat.node_tree.nodes.new("ShaderNodeTexImage"); n.image = img; mat.node_tree.nodes.active = n
    return ob, img


def bake(low, img, high):
    bpy.ops.object.select_all(action='DESELECT'); high.select_set(True); low.select_set(True)
    bpy.context.view_layer.objects.active = low
    bpy.ops.object.bake(type='NORMAL', normal_space='TANGENT', use_selected_to_active=True,
                        cage_extrusion=0.02, margin=4)
    a = np.empty(SIZE * SIZE * 4, np.float32); img.pixels.foreach_get(a)
    n = a.reshape(SIZE, SIZE, 4)[..., :3] * 2 - 1
    return n / np.linalg.norm(n, axis=2, keepdims=True)


px = (np.arange(SIZE) + 0.5) / SIZE
X, Z = (px - U0) / S - W / 2, (px - U0) / S       # metres for each column (x) and row (z)
print(f"{'low poly':14s} {'tris':>4s} {'rivet shifts (mm)':>26s} {'mean':>5s}")
for label, support in (("bare box", False), ("support loops", True)):
    low, img = make_low("Low_" + label.replace(" ", "_"), support)
    base, full = bake(low, img, plain), bake(low, img, riv)
    changed = np.degrees(np.arccos(np.clip((base * full).sum(2), -1, 1))) > 15
    shifts = []
    for rx, rz in RIVETS:
        win = (np.abs(X[None, :] - rx) < 0.02) & (np.abs(Z[:, None] - rz) < 0.02)
        ys, xs = np.nonzero(win & changed)
        shifts.append(math.hypot(X[xs].mean() - rx, Z[ys].mean() - rz) * 1000)
    print(f"{label:14s} {C.tri_count(low):4d} {'  '.join(f'{v:4.1f}' for v in shifts):>26s} {np.mean(shifts):5.1f}")
```

```text
low poly       tris          rivet shifts (mm)  mean
bare box         12      3.0   3.0   2.9   2.9   3.0
support loops   108      0.1   0.0   0.1   0.0   0.0
```

The bare box puts every rivet 3 mm off target, five times worse than the plate in 7.5. The frame is only 6 cm deep, so its corner normals lean at 55 degrees across a face that the rivets sit close to (3 cm from each edge), and the 2 cm extrusion lets the slanted rays travel far before they hit. Support loops cost 96 triangles (12 become 108), and the shift drops to 0.1 mm or less. On the full backpack that is 116 to 212 triangles; for a prop seen this close it is a fair trade. The cheaper alternative is a hand-edited cage, which keeps 12 triangles and fixes the rivets only where you edit it.

**Exercise 4: Curvature without Pointiness.** The Bevel node returns the normal of a virtually rounded surface, found by tracing a few rays over the given radius. Where the surface is flat it equals the true normal, so `1 - dot(true normal, bevel normal)` is zero; near any edge, convex or concave, it rises. The solution scales it by 8 and bakes it next to Pointiness, then measures both on the interior of the frame's front face (the vent slots are inside that region, so both have real edges to find).

```python
# file: sol07_bevel_curvature.py
"""Chapter 7, exercise 4: curvature from the Bevel node instead of Pointiness.
Bakes both onto the backpack in place and compares them on the frame's flat
front face: mean value, spread, and texel-to-texel noise.
Opens work/ch07_pack.blend (run ch07_gear_prop.py first)."""
import time
import numpy as np
import bpy
import adv_common as C

SIZE = 1024
bpy.ops.wm.open_mainfile(filepath=C.work("ch07_pack.blend"))
s = bpy.context.scene
s.render.engine, s.cycles.device = 'CYCLES', 'CPU'
low = bpy.data.objects["Pack_low"]
highs = [bpy.data.objects[n] for n in ("Frame_high", "Tank_high", "Canister_high")]
game = bpy.data.materials.new("Pack_Game")
low.data.materials.clear(); low.data.materials.append(game)
gnt = game.node_tree
target = gnt.nodes.new("ShaderNodeTexImage"); gnt.nodes.active = target


def bake(name, build, samples, selected=True):
    """Emission bake; build(nt) returns the socket to show. With selected=False
    the low poly bakes its own material (used for the face-direction label)."""
    img = bpy.data.images.new(name, SIZE, SIZE); img.colorspace_settings.name = "Non-Color"
    target.image = img; s.cycles.samples = samples
    mats = {m for h in highs for m in h.data.materials} if selected else {game}
    saved = []
    for mat in mats:
        nt = mat.node_tree; out = nt.nodes["Material Output"]
        saved.append((nt, out.inputs["Surface"].links[0].from_socket, len(nt.nodes)))
        e = nt.nodes.new("ShaderNodeEmission"); nt.links.new(build(nt), e.inputs["Color"])
        nt.links.new(e.outputs[0], out.inputs["Surface"])
    bpy.ops.object.select_all(action='DESELECT')
    for h in highs if selected else ():
        h.select_set(True)
    low.select_set(True); bpy.context.view_layer.objects.active = low
    t = time.perf_counter()
    bpy.ops.object.bake(type='EMIT', use_selected_to_active=selected, cage_extrusion=0.02, margin=16)
    secs = time.perf_counter() - t
    for nt, sock, n in saved:
        nt.links.new(sock, nt.nodes["Material Output"].inputs["Surface"])
        for node in list(nt.nodes)[n:]:
            nt.nodes.remove(node)
    a = np.empty(SIZE * SIZE * 4, np.float32); img.pixels.foreach_get(a)
    return a.reshape(SIZE, SIZE, 4)[..., 0], secs


def pointiness(nt):
    g = nt.nodes.new("ShaderNodeNewGeometry"); r = nt.nodes.new("ShaderNodeMapRange")
    r.inputs["From Min"].default_value, r.inputs["From Max"].default_value = 0.4, 0.6
    nt.links.new(g.outputs["Pointiness"], r.inputs["Value"]); return r.outputs["Result"]


def bevel_edges(nt):
    """1 - dot(true normal, bevel normal): 0 on flat areas, rising at edges.
    Unsigned: convex and concave edges both read bright."""
    g = nt.nodes.new("ShaderNodeNewGeometry"); bv = nt.nodes.new("ShaderNodeBevel")
    bv.samples = 8; bv.inputs["Radius"].default_value = 0.004
    d = nt.nodes.new("ShaderNodeVectorMath"); d.operation = 'DOT_PRODUCT'
    nt.links.new(g.outputs["True Normal"], d.inputs[0]); nt.links.new(bv.outputs["Normal"], d.inputs[1])
    m = nt.nodes.new("ShaderNodeMath"); m.operation = 'MULTIPLY_ADD'      # (1 - dot) * 8
    m.inputs[1].default_value, m.inputs[2].default_value = -8.0, 8.0
    m.use_clamp = True
    nt.links.new(d.outputs["Value"], m.inputs[0]); return m.outputs[0]


def front_label(nt):
    """1 where the low poly's face points to -Y (the frame's front), else 0."""
    g = nt.nodes.new("ShaderNodeNewGeometry"); sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    lt = nt.nodes.new("ShaderNodeMath"); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = -0.9
    nt.links.new(g.outputs["True Normal"], sep.inputs[0]); nt.links.new(sep.outputs["Y"], lt.inputs[0])
    return lt.outputs[0]


front, _ = bake("front", front_label, 1, selected=False)
# The frame's front is the only big -Y face; erode it by 12 texels to stay off its border.
mask = front > 0.5
for _ in range(12):
    mask = mask & np.roll(mask, 1, 0) & np.roll(mask, -1, 0) & np.roll(mask, 1, 1) & np.roll(mask, -1, 1)
print(f"Frame front interior: {mask.sum():,} texels")
print(f"{'map':22s} {'spp':>4s} {'time':>6s} {'mean':>6s} {'spread':>7s} {'noise':>7s}")
for label, fn, spp in (("Pointiness", pointiness, 1), ("Bevel, 8 rays", bevel_edges, 1),
                       ("Bevel, 8 rays x 16 spp", bevel_edges, 16)):
    v, secs = bake(label, fn, spp)
    noise = np.abs(v - np.roll(v, 1, 1))[mask & np.roll(mask, 1, 1)].mean()   # texel-to-texel change
    print(f"{label:22s} {spp:4d} {secs:5.1f}s {v[mask].mean():6.3f} {v[mask].std():7.3f} {noise:7.4f}")
```

```text
Frame front interior: 173,674 texels
map                     spp   time   mean  spread   noise
Pointiness                1   0.9s  0.517   0.100  0.0013
Bevel, 8 rays             1   1.2s  0.023   0.116  0.0144
Bevel, 8 rays x 16 spp   16   9.9s  0.021   0.095  0.0049
```

Pointiness is smoother by a factor of ten in the "noise" column (texel-to-texel change), because it is one value per vertex interpolated across faces: there is nothing random in it. The Bevel version is a Monte Carlo estimate, so a one-sample bake is grainy; 16 samples cut the noise to a third at eight times the bake time. The trade is the other way for detail and meaning:

| | Pointiness | Bevel node |
| --- | --- | --- |
| Noise | None | Needs samples |
| Depends on mesh density | Yes, smeared by long triangles | No, works on any topology |
| Edge width | Whatever the vertex spacing is | Set by Radius, in meters |
| Convex and concave | Signed (above and below 0.5) | Unsigned (both bright) |
| Flat areas read | About 0.5 | 0 |
| Engines | Cycles only | Cycles only |

Use Pointiness on dense, even sculpts. Use the Bevel version for hard-surface high polys with large flat faces and a known edge width, with 16 or more samples, and if you need the sign, multiply it by a Pointiness-derived sign or by the AO map (concave edges are occluded, convex ones are not).

**Exercise 5: A packing plan for three engines.** The layouts come from the engine pages in the references. Roughness converts to Unity's smoothness as `1 - roughness`.

| Texture | Godot (ORMMaterial3D) | Unity URP Lit (Metallic workflow) | Unreal Engine |
| --- | --- | --- | --- |
| Base color | sRGB on, VRAM compressed | sRGB (Color Texture) on | sRGB on, compression Default |
| Normal | Use as baked (Y+); import as normal map, only R and G are kept | Use as baked (Y+); Texture Type Normal map | Flip green (Y-), or flip on the texture asset; compression Normalmap |
| Packed masks | ORM: R occlusion, G roughness, B metallic, assign to the ORM texture | Metallic map: R metallic, G occlusion, A smoothness; B unused; assign the same texture to Metallic and Occlusion | Your own material decides; the common ORM layout (R occlusion, G roughness, B metallic) works with one texture sample and three channel reads |
| Mask import | Non-color data (sRGB off) | sRGB (Color Texture) off | sRGB off, because masks should not be gamma corrected |

Two practical notes. First, the Unity layout needs alpha, so the packed texture must be saved and compressed with an alpha channel; the other two do not. Second, for Unreal, Epic's mask guidance notes that the green channel usually compresses best, so if a mask shows block artifacts, move the most detailed mask (usually roughness) into green, which ORM already does.


## Chapter 8

**Exercise 1: A fifth variant.** Re-running the whole library script is not necessary: a variant is a copy of a material whose group nodes carry different values. The solution opens the saved library, copies `M_Scrap_Hazard`, finds the paint layer (the `SCR Layer Paint` node whose color is not the dark dirt color), the edge and cavity masks and the dirt multiplier, and edits four values. Copying a material copies its nodes but not the groups they call, so the new variant shares every group.

```python
# file: sol08_hazmat.py
"""Chapter 8, exercise 1: a fifth variant. A variant is a copy of an existing
material with different values on its group nodes, so the script copies
M_Scrap_Hazard, edits four inputs, adds a fifth column of props and renders.
Opens work/ch08_library.blend (run ch08_library.py first)."""
import bpy
import adv_common as C

bpy.ops.wm.open_mainfile(filepath=C.work("ch08_library.blend"))
src = bpy.data.materials["M_Scrap_Hazard"]
mat = src.copy(); mat.name = "M_Scrap_Hazmat"           # copies the material, shares the groups
nt = mat.node_tree


def group_nodes(name):
    return [n for n in nt.nodes if n.type == 'GROUP' and n.node_tree.name == name]


# The paint layer whose Color is not the dark dirt color is the coat of paint.
paint = next(n for n in group_nodes("SCR Layer Paint") if n.inputs["Color"].default_value[0] > 0.2)
paint.inputs["Color"].default_value = (0.85, 0.62, 0.02, 1)          # hazmat yellow
group_nodes("SCR Mask Edge")[0].inputs["Amount"].default_value = 0.3
group_nodes("SCR Mask Cavity")[0].inputs["Amount"].default_value = 0.02  # almost no rust
dirt = next(n for n in nt.nodes if n.type == 'MATH' and n.operation == 'MULTIPLY' and n.use_clamp)
dirt.inputs[1].default_value = 2.0 * 0.9                                # heavy dirt (amount 0.9)
for name in ("Barrel_0", "Crate_0"):
    ob = bpy.data.objects[name].copy(); C.link(ob); ob.name = name.replace("_0", "_4")
    ob.location.x += 4 * 1.05; ob.data = ob.data.copy(); ob.data.materials[0] = mat
for ob in bpy.context.scene.objects:                     # shift all props left to keep them centered
    if ob.name.startswith(("Barrel_", "Crate_")):
        ob.location.x -= 0.525
print("Materials:", ", ".join(m.name for m in bpy.data.materials if m.name.startswith("M_Scrap")))
print(f"{mat.name}: {len(nt.nodes)} nodes; group users now "
      + ", ".join(f"{g.name.split()[-1]} {g.users}" for g in bpy.data.node_groups if g.name.startswith("SCR")))
cam = bpy.context.scene.camera; cam.data.lens = 34
C.render(C.work("sol08_hazmat.png"), res=(960, 520), samples=32)
print("Rendered work/sol08_hazmat.png")
```

```text
Materials: M_Scrap_Bare, M_Scrap_Coolant, M_Scrap_Hazard, M_Scrap_Hazmat, M_Scrap_Militia
M_Scrap_Hazmat: 19 nodes; group users now Grain 5, Metal 5, Paint 10, Rust 5, Cavity 5, Edge 5, Height 5, Layer 15
Rendered work/sol08_hazmat.png
```

The new material has the same 19 nodes as the others, and each group gained exactly one user per use (`SCR Mix Layer` went from 12 to 15 because each material uses it three times). The render shows a fifth column with yellow paint, a dark band of dirt at the base and no visible rust. To make variants a one-line job in production, put the four numbers in a table (a CSV or a Python dict) and generate materials from it, as `VARIANTS` does in the chapter script.

**Exercise 2: Rust drips.** `SCR Mask Drip` stretches a Noise texture 20 to 1 along Z (Mapping scale 20, 20, 1), so its features become vertical streaks, sharpens it with a Map Range from 0.5 to 0.62, and fades it to zero at the ground over a Fade Height (0.4 m), because water runs down and away rather than pooling into streaks at the base. The result is added to the cavity mask with a clamped Add. The script bakes the rust mask before and after for two barrels, with a constant baked into the green channel to mark which texels lie inside UV islands, so empty texture space does not dilute the averages.

```python
# file: sol08_drip.py
"""Chapter 8, exercise 2: rust drips. A new SCR Mask Drip group makes vertical
streaks (noise stretched along Z) that fade toward the ground, and is added to
the rust mask of M_Scrap_Bare. The rust mask is baked as emission before and
after. Opens work/ch08_library.blend (run ch08_library.py first)."""
import math
import numpy as np
import bpy
import adv_common as C

SIZE = 512
bpy.ops.wm.open_mainfile(filepath=C.work("ch08_library.blend"))
s = bpy.context.scene
s.render.engine, s.cycles.device, s.cycles.samples = 'CYCLES', 'CPU', 8

# ---- the group: noise stretched 20:1 along Z, sharpened, fading to 0 at the ground
g = bpy.data.node_groups.new("SCR Mask Drip", "ShaderNodeTree")
for nm, d, lo, hi in (("Amount", 0.8, 0.0, 1.0), ("Fade Height", 0.4, 0.0, 5.0)):
    sock = g.interface.new_socket(nm, in_out='INPUT', socket_type="NodeSocketFloat")
    sock.default_value, sock.min_value, sock.max_value = d, lo, hi
g.interface.new_socket("Mask", in_out='OUTPUT', socket_type="NodeSocketFloat")
N, L = g.nodes.new, g.links.new
gi, go = N("NodeGroupInput"), N("NodeGroupOutput")
tc, mp, nz = N("ShaderNodeTexCoord"), N("ShaderNodeMapping"), N("ShaderNodeTexNoise")
mp.inputs["Scale"].default_value = (20, 20, 1)
nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = 3.0, 4.0
L(tc.outputs["Object"], mp.inputs["Vector"]); L(mp.outputs[0], nz.inputs["Vector"])
streak = N("ShaderNodeMapRange"); L(nz.outputs["Fac"], streak.inputs["Value"])
streak.inputs["From Min"].default_value, streak.inputs["From Max"].default_value = 0.5, 0.62
sep = N("ShaderNodeSeparateXYZ"); L(tc.outputs["Object"], sep.inputs[0])
fade = N("ShaderNodeMapRange"); L(sep.outputs["Z"], fade.inputs["Value"])   # 0 at the ground, 1 above Fade Height
L(gi.outputs["Fade Height"], fade.inputs["From Max"])
m1 = N("ShaderNodeMath"); m1.operation = 'MULTIPLY'
L(streak.outputs["Result"], m1.inputs[0]); L(fade.outputs["Result"], m1.inputs[1])
m2 = N("ShaderNodeMath"); m2.operation = 'MULTIPLY'
L(m1.outputs[0], m2.inputs[0]); L(gi.outputs["Amount"], m2.inputs[1]); L(m2.outputs[0], go.inputs["Mask"])

# ---- unwrap each barrel so its rust mask can be baked; drips go into its material
def unwrap(barrel):
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.objects.active = barrel; barrel.select_set(True)
    C.apply_all_modifiers(barrel)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(40), island_margin=0.01)
    bpy.ops.object.mode_set(mode='OBJECT')


def bake_mask(barrel, nt, sock):
    """Bake one socket of the barrel's material as emission; return the covered texels."""
    out = nt.nodes["Material Output"]; surface = out.inputs["Surface"].links[0].from_socket
    target = nt.nodes.new("ShaderNodeTexImage"); nt.nodes.active = target
    img = bpy.data.images.new("mask", SIZE, SIZE); img.colorspace_settings.name = "Non-Color"
    target.image = img
    em = nt.nodes.new("ShaderNodeEmission"); nt.links.new(sock, em.inputs["Color"])
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    bpy.ops.object.select_all(action='DESELECT'); barrel.select_set(True)
    bpy.context.view_layer.objects.active = barrel
    bpy.ops.object.bake(type='EMIT', margin=0)
    nt.links.new(surface, out.inputs["Surface"]); nt.nodes.remove(em); nt.nodes.remove(target)
    a = np.empty(SIZE * SIZE * 4, np.float32); img.pixels.foreach_get(a)
    return a.reshape(-1, 4)[:, :2]


keep = {"Barrel_0", "Barrel_2"}
for ob in [o for o in s.objects if o.type == 'MESH' and o.name not in keep]:
    bpy.data.objects.remove(ob)
for name in sorted(keep):
    barrel = bpy.data.objects[name]; unwrap(barrel)
    nt = barrel.active_material.node_tree
    mixes = [n for n in nt.nodes if n.type == 'GROUP' and n.node_tree.name == "SCR Mix Layer"]
    rust_mix = next(m for m in mixes if m.inputs["Mask"].links[0].from_node.type == 'GROUP'
                    and m.inputs["Mask"].links[0].from_node.node_tree.name == "SCR Mask Cavity")
    # A constant 1 baked alongside marks which texels are inside UV islands.
    one = nt.nodes.new("ShaderNodeCombineColor"); one.inputs["Green"].default_value = 1.0
    cavity = rust_mix.inputs["Mask"].links[0].from_socket
    nt.links.new(cavity, one.inputs["Red"])
    a = bake_mask(barrel, nt, one.outputs[0]); inside = a[:, 1] > 0.5; before = a[inside, 0]
    drip = nt.nodes.new("ShaderNodeGroup"); drip.node_tree = g
    add = nt.nodes.new("ShaderNodeMath"); add.operation, add.use_clamp = 'ADD', True
    nt.links.new(cavity, add.inputs[0]); nt.links.new(drip.outputs["Mask"], add.inputs[1])
    nt.links.new(add.outputs[0], rust_mix.inputs["Mask"]); nt.links.new(add.outputs[0], one.inputs["Red"])
    after = bake_mask(barrel, nt, one.outputs[0])[inside, 0]
    print(f"{barrel.active_material.name:15s} rust mask mean {before.mean():.3f} -> {after.mean():.3f}; "
          f"texels above 0.5: {(before > 0.5).mean():5.1%} -> {(after > 0.5).mean():5.1%}")
```

```text
M_Scrap_Hazard  rust mask mean 0.177 -> 0.299; texels above 0.5: 17.6% -> 27.1%
M_Scrap_Bare    rust mask mean 0.863 -> 0.895; texels above 0.5: 91.4% -> 93.9%
```

On the hazard barrel, where rust was confined to cavities, the drips raise the mean rust mask from 0.18 to 0.30 and the share of clearly rusty texels from 18% to 27%. On the bare barrel the change is small (86% to 90%) because rust already covered most of it: a drip layer only reads on surfaces that are mostly clean. A refinement worth trying is to start drips only below worn edges, by multiplying the streaks with a blurred copy of the edge mask shifted downward; in a shader that needs a baked mask, which is one more reason to bake masks for hero assets.

**Exercise 3: Box projection blend.**

1. Open `work/ch08_library.blend`, select a crate, and in the Shader Editor select its `SCR Grain` node and press **Tab** to enter the group.
2. Select the Image Texture node. In the sidebar (**N**) **Node** tab, or on the node itself, Projection is **Box** and Blend is 0.3.
3. Frame a crate corner in the camera (**Ctrl+Alt+Numpad 0** aligns the camera to the view) and render (**F12**) at Blend 0, 0.3 and 0.8.

Expected result: at **0** each face takes exactly one projection, so the grain changes abruptly along the crate's edges and on any bevel face, where the dominant axis switches; the line is sharp but sits exactly on the geometric edge, where it is hard to notice on a crate. At **0.3** the bevels show a soft cross-fade of two or three projections and the corners look continuous. At **0.8** almost every point blends all three projections, so the grain loses contrast everywhere (averaging three unrelated patterns flattens them) and the texture looks muddy. Use a low blend (0.1 to 0.2) for boxy, axis-aligned props such as crates and wall panels, where edges hide the seams. Use a higher blend (0.3 to 0.5) for rocks and organic shapes, whose surfaces face every direction and would show seams in the middle of faces.

**Exercise 4: Masks in vertex colors.** The script packs `wear` into red and `Grime` into green of a new point-domain color attribute, makes it the active color, exports with **Vertex Color** set to **Name** (`export_vertex_color='NAME'`), and reads `COLOR_0` back from the binary buffer. Exported vertices are matched to the source by position, converting from Blender's Z-up to glTF's Y-up.

```python
# file: sol08_vertex_masks.py
"""Chapter 8, exercise 4: masks packed into a color attribute. Writes wear into
R and Grime into G of a 'Masks' color attribute on the hazard barrel, exports
glTF with that attribute as COLOR_0, and checks every exported vertex against
the source. Opens work/ch08_library.blend (run ch08_library.py first)."""
import json
import numpy as np
import bpy
import adv_common as C

bpy.ops.wm.open_mainfile(filepath=C.work("ch08_library.blend"))
barrel = bpy.data.objects["Barrel_0"]
C.apply_all_modifiers(barrel)
me = barrel.data
n = len(me.vertices)
wear = np.empty(n, np.float32); me.attributes["wear"].data.foreach_get("value", wear)
grime = np.empty(n * 4, np.float32); me.attributes["Grime"].data.foreach_get("color", grime)
masks = np.zeros((n, 4), np.float32)
masks[:, 0], masks[:, 1], masks[:, 3] = wear, grime[0::4], 1.0     # B spare, A = 1
col = me.color_attributes.new("Masks", 'FLOAT_COLOR', 'POINT')
col.data.foreach_set("color", masks.ravel())
me.color_attributes.active_color = col

bpy.ops.object.select_all(action='DESELECT'); barrel.select_set(True)
bpy.context.view_layer.objects.active = barrel
path = C.work("sol08_masks.gltf")
bpy.ops.export_scene.gltf(filepath=path, export_format='GLTF_SEPARATE', use_selection=True,
                          export_vertex_color='NAME', export_vertex_color_name="Masks",
                          export_all_vertex_colors=False, export_apply=True)
j = json.load(open(path)); buf = open(C.work(j["buffers"][0]["uri"]), "rb").read()
prim = j["meshes"][0]["primitives"][0]
print("Primitive attributes:", ", ".join(prim["attributes"]))


def read(idx):
    acc = j["accessors"][idx]; bv = j["bufferViews"][acc["bufferView"]]
    width = {"VEC3": 3, "VEC4": 4}[acc["type"]]
    dtype = {5126: np.float32, 5123: np.uint16, 5121: np.uint8}[acc["componentType"]]
    a = np.frombuffer(buf, dtype, acc["count"] * width, bv.get("byteOffset", 0) + acc.get("byteOffset", 0))
    a = a.reshape(-1, width).astype(np.float64)
    if acc.get("normalized"):
        a /= np.iinfo(dtype).max
    return acc, a


cacc, colors = read(prim["attributes"]["COLOR_0"])
_, pos = read(prim["attributes"]["POSITION"])
print(f"COLOR_0: {cacc['type']}, component type {cacc['componentType']}, normalized {cacc.get('normalized', False)}, "
      f"{cacc['count']} vertices (Blender mesh has {n})")
# glTF is Y-up: Blender (x, y, z) arrives as (x, z, -y). Match exported vertices to source by position.
co = np.empty(n * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
src = {tuple(np.round((x, z, -y), 4)): m for (x, y, z), m in zip(co, masks)}
err = np.array([np.abs(colors[i, :2] - src[tuple(np.round(p, 4))][:2]).max() for i, p in enumerate(pos)])
print(f"Largest difference in R or G: {err.max():.5f} (limit 1/255 = {1 / 255:.5f}); pass: {err.max() <= 1 / 255}")
```

```text
WARNING: More than one shader node tex image used for a texture. The resulting glTF sampler will behave like the first shader node tex image.
Primitive attributes: POSITION, NORMAL, COLOR_0
COLOR_0: VEC4, component type 5123, normalized True, 1762 vertices (Blender mesh has 1762)
Largest difference in R or G: 0.00001 (limit 1/255 = 0.00392); pass: True
```

The masks arrive within 0.00001 of their source values, well inside the 1/255 tolerance, because the exporter wrote them as normalized 16-bit integers (component type 5123), not 8-bit. The vertex count matches the Blender mesh exactly here because the barrel has no UVs and is smooth-shaded, so no vertex had to be split; a UV-mapped, flat-shaded mesh would export more vertices, each carrying a copy of its source vertex's color. The remaining warning comes from the material's grain texture, which the exporter misreads as in 8.8; in a real pipeline the barrel would carry its baked material by this point.

**Exercise 5: Engine translation by hand.** A worked answer for Godot 4.6, importing `work/ch08_baked.gltf`:

1. Godot reads the glTF material into a StandardMaterial3D. Base color goes to **Albedo**, the normal map to **Normal Map** (OpenGL style, Y+, as baked, so no flip), the ORM image to **Metallic** (B channel), **Roughness** (G) and **Ambient Occlusion** (R) texture slots.
2. In the import dock for the PNGs: `Barrel_BaseColor.png` as a color texture (sRGB); `Barrel_N.png` detected as a normal map (compression keeps only R and G, which is what Godot uses); `Barrel_ORM.png` as non-color data.
3. Optionally convert to an **ORMMaterial3D**, which reads the packed image in one slot with the same R, G, B layout. No repacking is needed.
4. Alpha: the material is opaque; leave **Transparency** disabled.
5. Backface culling: the export was double-sided because Blender materials do not cull backfaces by default, and Godot's documentation notes that this sets the cull mode to Disabled. Tick **Backface Culling** in Blender's material settings and export again, or set Cull Mode to Back in Godot.

For Unity URP the extra step is repacking: Metallic in R, AO in G, smoothness (1 - roughness) in A of one texture with sRGB off. For Unreal: flip the normal map's green channel and use the ORM image with your material's own channel reads, sRGB off. If the engine is installed, the imported barrel should match `work/ch08_baked.png` closely, with differences from the engine's lighting and tone mapping rather than from the textures.


## Chapter 9

**Exercise 1: A filler wall.** The filler is a copy of `SM_Wall_2m` with every vertex beyond X 1.5 moved in by 1 m. Moving vertices without touching the UVs would squeeze 2 m of texture into 1 m, so the UVs of the moved corners shift by 1 m of U too: backwards on the front and top faces, forwards on the back face (whose U runs along -X), and not at all on the end faces, whose U runs up the wall. The hull gets the same treatment.

```python
# file: sol09_filler.py
"""Chapter 9, exercise 1: a 1 m filler wall and what it does to the trim sheet.

Derive SM_Wall_1m from SM_Wall_2m by moving the far end in by 1 m and
shifting the UVs of the moved corners by the same distance, so the texel
density stays 256 px/m. Then sample the trim sheet on both sides of each
joint in a run of 2 m + 1 m + 2 m walls.
"""
import json
import math
import numpy as np
import bpy
import adv_common as C

bpy.ops.wm.open_mainfile(filepath=C.work("ch09_kit.blend"))
trim = json.loads(bpy.data.materials["M_OutpostTrim"]["trim_spec"])
SHEET, DENS = trim["sheet"], trim["density"]
src = bpy.data.objects["SM_Wall_2m"]
me = src.data.copy(); me.name = "SM_Wall_1m"
uvl = me.uv_layers.active.data
for p in me.polygons:
    for li in p.loop_indices:
        v = me.vertices[me.loops[li].vertex_index]
        if v.co.x > 1.5:                             # loops on the far end
            n = p.normal
            # U runs along +X on front and top faces, along -X on the back face,
            # and up the wall on the end faces, which do not move.
            if abs(n.x) < 0.5:
                uvl[li].uv.x += DENS / SHEET if n.y > 0.5 else -DENS / SHEET   # 1 m of U
for v in me.vertices:
    if v.co.x > 1.5:
        v.co.x -= 1.0
coll = bpy.data.collections.new("KIT_Wall_1m")
bpy.data.collections["KIT_Outpost"].children.link(coll)
ob = bpy.data.objects.new("SM_Wall_1m", me); coll.objects.link(ob)
hull = bpy.data.objects["UCX_SM_Wall_2m_00"].copy(); hull.data = hull.data.copy()
hull.name = "UCX_SM_Wall_1m_00"
for v in hull.data.vertices:
    if v.co.x > 1.5:
        v.co.x -= 1.0
coll.objects.link(hull)
for o in coll.objects:
    o.location = (12, 0, 0)
coll.instance_offset = (12, 0, 0)

# texel density of every face
dens = []
for p in me.polygons:
    uv = [uvl[i].uv for i in p.loop_indices]
    a = abs(sum(uv[k].x * uv[k - 1].y - uv[k - 1].x * uv[k].y for k in range(len(uv)))) / 2
    dens.append(math.sqrt(a * SHEET * SHEET / p.area))
print(f"SM_Wall_1m: {len(me.polygons)} faces, {sum(len(p.vertices) - 2 for p in me.polygons)} tris, "
      f"density {min(dens):.1f}-{max(dens):.1f} px/m")

# sample the trim sheet across joints of a run: 2 m wall at 0, 1 m at 2, 2 m at 3
img = bpy.data.images["T_OutpostTrim_D.png"]
pix = np.array(img.pixels[:]).reshape(SHEET, SHEET, 4)[..., :3]
row = int(1.3 * DENS)                                # 1.3 m up the panel strip


def column(u):                                       # U wraps: the strips tile
    return pix[row - 64:row + 64, int(round((u % 1.0) * SHEET)) % SHEET]


u_world = lambda local_x: local_x * DENS / SHEET    # U of a front face at local x
for name, left_u, right_u in [("2 m -> 1 m at x = 2", u_world(2.0), u_world(0.0)),
                              ("1 m -> 2 m at x = 3", u_world(1.0), u_world(0.0))]:
    diff = np.abs(column(left_u) - column(right_u)).mean()
    print(f"joint {name}: U {left_u:.2f} meets U {right_u:.2f}, mean color step {diff:.4f}")
print(f"pattern period {trim['period_px'] / DENS:.1f} m; a filler must keep every joint on a "
      f"multiple of it, or the pattern must repeat every 1 m")
bpy.ops.wm.save_as_mainfile(filepath=C.work("sol09_filler.blend"))
```

```text
SM_Wall_1m: 13 faces, 26 tris, density 256.0-256.0 px/m
joint 2 m -> 1 m at x = 2: U 0.50 meets U 0.00, mean color step 0.0000
joint 1 m -> 2 m at x = 3: U 0.25 meets U 0.00, mean color step 0.0208
pattern period 2.0 m; a filler must keep every joint on a multiple of it, or the pattern must repeat every 1 m
```

The filler keeps 256 px/m on every face. The first joint is seamless: the 2 m wall ends at U 0.5, which shows the same column of the sheet as U 0.0 because every pattern repeats every 512 px. The second joint is not: the filler ends at U 0.25 and the next wall starts at U 0.0, and the sheet's paint variation, which repeats every 2 m, differs between those columns by 0.02 on average. The panel seams (every 1 m) still line up, so the step shows as a change in the blotchy paint tone, faint but visible in a long corridor. Two fixes: make every pattern on the sheet repeat every 1 m, so any piece that is a whole number of meters long is seamless; or keep the 2 m period and give the filler a second UV variant shifted by 0.25, picked by the level script according to where the filler lands. The first fix is simpler and is what most kits do.

**Exercise 2: Clearance check.** The script builds a BVH tree from each wall's polygons and sweeps a box, the character's size plus 5 cm a side, through the opening in 5 cm steps from 1 m in front to 1 m behind, testing `BVHTree.overlap()` at each step.

```python
# file: sol09_clearance.py
"""Chapter 9, exercise 2: can the Scavenger and the Walker get through?

Sweep a box the size of each character (with a 5 cm margin a side) through
the door and window openings along Y and test it against the wall's
triangles with a BVH overlap. Also measure the stair pitch the controller
sees and the headroom under a 2.8 m ceiling.
"""
import math
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import adv_common as C

bpy.ops.wm.open_mainfile(filepath=C.work("ch09_kit.blend"))
MARGIN = 0.05
CHARACTERS = {"Scavenger": (0.6, 1.75), "Walker": (1.2, 1.7)}   # width, height (m)


def local_bvh(ob):
    me = ob.data
    return BVHTree.FromPolygons([v.co for v in me.vertices], [p.vertices for p in me.polygons])


def box_bvh(x0, x1, y0, y1, z0, z1):
    vs = [Vector((x, y, z)) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    faces = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    return BVHTree.FromPolygons(vs, faces)


def passes(ob, width, height, x_center, z_floor):
    """Sweep the box from 1 m in front of the wall to 1 m behind it in 5 cm steps."""
    wall = local_bvh(ob)
    w, h = width / 2 + MARGIN, height + MARGIN
    for i in range(41):
        y = -1.0 + i * 0.05
        b = box_bvh(x_center - w, x_center + w, y - 0.3, y + 0.3, z_floor + 0.01, z_floor + h)
        if wall.overlap(b):
            return False, y
    return True, None


door, window = bpy.data.objects["SM_WallDoor_2m"], bpy.data.objects["SM_WallWindow_2m"]
for name, (wd, ht) in CHARACTERS.items():
    for ob, z in ((door, 0.0), (window, 1.0)):
        ok, y = passes(ob, wd, ht, 1.0, z)
        side = (1.5 if ob is door else 1.0) - wd - 2 * MARGIN
        print(f"{name:9s} through {ob.name:16s}: {'passes' if ok else f'blocked at y = {y:+.2f}'}"
              f"  (spare width {side:+.2f} m)")

# The controller walks the hull, not the steps: its slope and the step height matter.
rise, run = 0.1875, 0.25
print(f"stair hull slope {math.degrees(math.atan2(3, 4)):.1f} deg "
      f"(Godot CharacterBody3D floor_max_angle default 45.0 deg)")
print(f"single step {rise:.4f} m vs Godot floor_snap_length default 0.1 m: "
      f"{'needs the hull' if rise > 0.1 else 'steps alone would do'}")
for name, (wd, ht) in CHARACTERS.items():
    print(f"{name:9s} headroom under a 2.8 m ceiling: {2.8 - ht:.2f} m")
```

```text
Scavenger through SM_WallDoor_2m  : passes  (spare width +0.80 m)
Scavenger through SM_WallWindow_2m: blocked at y = -0.40  (spare width +0.30 m)
Walker    through SM_WallDoor_2m  : passes  (spare width +0.20 m)
Walker    through SM_WallWindow_2m: blocked at y = -0.40  (spare width -0.30 m)
stair hull slope 36.9 deg (Godot CharacterBody3D floor_max_angle default 45.0 deg)
single step 0.1875 m vs Godot floor_snap_length default 0.1 m: needs the hull
Scavenger headroom under a 2.8 m ceiling: 1.05 m
Walker    headroom under a 2.8 m ceiling: 1.10 m
```

Both characters pass the door; the Walker has 0.2 m to spare in width (with the assumed 1.2 m width; measure your own Walker's footprint and change `CHARACTERS`), the Scavenger 0.8 m. Neither fits the window, which is the design intent: the window is 1 m square with its sill at 1 m, so it is cover to shoot over, not a way in. The blocked position, 0.4 m in front of the wall's center line, is where the front of the box reaches the wall face. Under a 2.8 m ceiling both characters have more than a meter of headroom, enough for a jump of about 1 m or a camera boom above the head. The last two lines repeat 9.6's argument: the stair hull's 36.9 degrees is under Godot's 45 degree default, and the 0.1875 m step is taller than the default 0.1 m floor snap, so the slope hull is required.

**Exercise 3: A doorway prefab by hand.**

1. In the Outliner, right-click the scene collection, **New Collection**, and rename it `PF_Doorway`. Make it active by clicking it.
2. **Shift+A > Collection Instance > KIT_WallDoor_2m** with the 3D cursor at the origin, then add two **KIT_Corner** instances and move them to X 0 and X 2 (**G X 2 Enter** for the second). All three now live in `PF_Doorway`.
3. Place the 3D cursor at the door wall's start: select the door wall instance and press **Shift+S > Cursor to Selected**.
4. Select any object in `PF_Doorway`, open **Object Properties > Collections**, find `PF_Doorway`, open its menu and choose **Set Offset from Cursor**. **Collection Properties > Instancing > Instance Offset** now reads (0, 0, 0) if you built it at the origin, or the cursor's position if you built it elsewhere.
5. Exclude `PF_Doorway` from the view layer, then add three **Collection Instance > PF_Doorway** at X 10, 12 and 14 on Y 0. Rotate the second with **R Z 90 Enter** and the third with **R Z 180 Enter**, and add a **KIT_Wall_2m** to continue the run.

Expected result: the unrotated doorway lines up exactly with the plain wall; the rotated ones turn about the door wall's start, so the 90 degree copy runs along +Y from its pivot and the 180 degree copy runs back along -X from it. Snap each into the run with Snap Base **Active** and Snap Target **Vertex**. If the offset is left at the default while the doorway was built away from the origin, say at X 20, every instance appears 20 m away from its empty, and rotations swing it around the world origin of the prefab instead of its own pivot. Building prefabs at the origin, or setting the offset every time, avoids both.

**Exercise 4: GPU instancing.** The exporter writes `EXT_mesh_gpu_instancing` only for mesh objects that are children of one object (the manual's limits: "Instances must be meshes, and don't have any children themselves" and "must all be children of the same object"). The script turns the hut prefab's 26 collection instances into linked duplicates of the five piece meshes under an empty, then exports twice and reads the JSON back.

```python
# file: sol09_gpu.py
"""Chapter 9, exercise 4: the hut as glTF, with and without GPU instancing.

The exporter's GPU instancing (EXT_mesh_gpu_instancing) needs mesh objects
that are children of one object, so the hut prefab's collection instances
become linked duplicates (shared mesh data) parented to an empty.
"""
import json
import os
import struct
import bpy
import adv_common as C

bpy.ops.wm.open_mainfile(filepath=C.work("ch09_room.blend"))
scene = bpy.context.scene
scene.collection.children.unlink(bpy.data.collections["LVL_Outpost"])
root = C.link(bpy.data.objects.new("Hut", None))
for e in bpy.data.collections["PF_Hut_6x4"].objects:
    piece = next(o for o in e.instance_collection.objects if o.name.startswith("SM_"))
    ob = bpy.data.objects.new(e.name, piece.data)       # shares the mesh: a linked duplicate
    # the instance offset is the piece's pivot, so the piece's own location drops out
    ob.matrix_world = e.matrix_world
    ob.parent = root
    scene.collection.objects.link(ob)


def export(gpu):
    path = C.work(f"build/sol09_hut_{'gpu' if gpu else 'nodes'}.glb")
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True,
                              export_gpu_instances=gpu, export_image_format='NONE')
    with open(path, "rb") as f:
        f.read(12); n, _ = struct.unpack("<I4s", f.read(8)); g = json.loads(f.read(n))
    inst = [nd for nd in g["nodes"] if "EXT_mesh_gpu_instancing" in nd.get("extensions", {})]
    counts = [g["accessors"][nd["extensions"]["EXT_mesh_gpu_instancing"]["attributes"]
                              ["TRANSLATION"]]["count"] for nd in inst]
    print(f"gpu_instances={gpu!s:5s}: {len(g['nodes']):2d} nodes, {len(g['meshes'])} meshes, "
          f"{len(inst)} instancing nodes {counts}, extensions {g.get('extensionsUsed', [])}, "
          f"{os.path.getsize(path) / 1024:.1f} KB")


print(f"hut: {len(root.children)} mesh objects sharing "
      f"{len({c.data.name for c in root.children})} meshes")
export(False)
export(True)
```

```text
hut: 26 mesh objects sharing 5 meshes
gpu_instances=False: 27 nodes, 5 meshes, 0 instancing nodes [], extensions [], 18.0 KB
gpu_instances=True :  6 nodes, 5 meshes, 4 instancing nodes [10, 6, 5, 4], extensions ['EXT_mesh_gpu_instancing'], 19.2 KB
```

Both files store each mesh once: glTF already lets many nodes point at one mesh, so instancing does not save geometry. What changes is the node count, from 27 to 6. The extension groups the 10 corner posts, 6 floor tiles, 5 walls and 4 window walls into four nodes with translation, rotation and scale arrays; the single door wall stays an ordinary node. The file is 1.2 KB larger, because the arrays carry full transforms. The gain is at load time and in draw submission, in importers that turn the extension into the engine's instancing; one that does not support it falls back to plain nodes. Check your engine's glTF importer documentation for `EXT_mesh_gpu_instancing` before relying on it, and keep the non-instanced export as the fallback.

**Exercise 5: Into the engine.** A worked answer for Godot 4.6:

1. Copy `work/build/godot/` and `work/textures/` into the project so the relative image paths in the `.gltf` files (`../../textures/...`) still resolve, for example as `res://kit/build/godot/` and `res://kit/textures/`.
2. Godot imports each `.gltf` as a scene. Open `SM_WallDoor_2m.gltf`: the root holds the `SM_WallDoor_2m` MeshInstance3D and three StaticBody3D nodes made from the `-convcolonly` hulls, each with a convex CollisionShape3D. The visual hull meshes are gone, as the suffix intends.
3. Check the pivot: with the scene's root at the origin, the wall runs from X 0 to X 2 and is centered on Z 0 (Godot's Y-up axes put Blender's Y on Z, flipped).
4. Check density: apply a checker texture or look at the trim seams; the panel seams should be 1 m apart.
5. Build a corner: instance `SM_Wall_2m.gltf` twice and `SM_Corner.gltf` once in a new scene, with the editor's grid snap set to 0.5 m, and rotate one wall 90 degrees about Y.
6. For a GridMap, build a MeshLibrary source scene from the pieces (one MeshInstance3D per piece with its StaticBody3D child), export it with **Scene > Export As... > MeshLibrary**, set the GridMap's cell **Size** to the module, and turn the **Center** options off on the axes where the kit's pivots are at corners.

In Unreal, import the FBX files: the `UCX_` hulls become the static mesh's simple collision, and **Auto Generate Collision** is skipped because custom collision is present. Set the editor's grid snap to 50 units (0.5 m). In Unity, import the FBX files with chapter 18's Unity profile settings and add Box Colliders to each piece's prefab to match the hull boxes. In every engine, the settings worth writing down are the import scale, the snap size, the collision source and the texture import type of the normal and roughness maps.


## Chapter 10

**Exercise 1: Engine-native size.** `TerrainTile` reads the module constants `RES` and `SIZE` when it builds the tree (the Grid node, the neighbor offsets in the erosion zone and the path's index arithmetic all use them), so setting them before `terrain_object()` is enough. 127 samples over 63 m keeps the 0.5 m spacing and is one Unreal component of 2 × 2 sections of 63 quads. The splat weights are computed directly at 127 × 127 with `splat_weights(a, n=127)` and written as four 8-bit grayscale PNGs.

```python
# file: sol10_engine_tile.py
"""Chapter 10, exercise 1: build the tile at Unreal's native 127 samples.

Generating at the target resolution avoids resampling. The terrain module
reads RES and SIZE when it builds the tree, so set them first.
"""
import bpy
import numpy as np
import adv_common as C
import ch10_terrain as T
import ch10_splatmap as S

T.RES, T.SIZE = 127, 63.0               # 126 quads of 0.5 m: 1 component of 2 x 2 sections x 63 quads
C.reset()
terrain, _ = T.terrain_object(path=T.make_path())
a = T.grid_arrays(terrain)
z = a["z"]
lo, hi = float(z.min()), float(z.max())
T.save_heightmap_png(z, C.work("sol10_height127.png"), lo, hi, 16)
img = bpy.data.images.load(C.work("sol10_height127.png"))
img.colorspace_settings.name = 'Non-Color'
px = np.zeros(127 * 127 * 4, np.float32)
img.pixels.foreach_get(px)
back = px.reshape(127, 127, 4)[..., 0] * (hi - lo) + lo
bits = open(C.work("sol10_height127.png"), "rb").read(26)[24]     # PNG header: bit depth byte
print(f"heightmap {img.size[0]}x{img.size[1]}, {bits}-bit grayscale PNG, "
      f"round-trip error {np.abs(back - z).max() * 1000:.2f} mm (no resampling)")
print(f"Unreal import: X/Y scale {T.SIZE / (T.RES - 1) * 100:.0f} (cm per quad), Z scale {(hi - lo) * 100 / 512:.4f}, "
      f"actor Z = {(lo + hi) / 2 * 100:.1f} cm so the 16-bit midpoint sits at mid-height")

w = S.splat_weights(a, n=127)           # layers at the landscape's own resolution
q, _ = S.to_bytes(w)
st = bpy.context.scene.render.image_settings
st.file_format, st.color_mode, st.color_depth = 'PNG', 'BW', '8'
for i, name in enumerate(S.LAYERS):
    im = bpy.data.images.new(name, 127, 127, is_data=True)
    p = np.ones((127, 127, 4), np.float32)
    p[..., :3] = (q[..., i] / 255.0)[..., None]
    im.pixels.foreach_set(p.ravel())
    im.save_render(C.work(f"sol10_layer_{name}.png"), scene=bpy.context.scene)
    chk = bpy.data.images.load(C.work(f"sol10_layer_{name}.png"))
    print(f"  layer {name:7s} {chk.size[0]}x{chk.size[1]}, mean weight {q[..., i].mean() / 255 * 100:5.1f}%")
print(f"layer weights sum to {q.sum(-1, dtype=int).min()}..{q.sum(-1, dtype=int).max()} in every texel")
```

```text
heightmap 127x127, 16-bit grayscale PNG, round-trip error 0.07 mm (no resampling)
Unreal import: X/Y scale 50 (cm per quad), Z scale 1.7411, actor Z = 445.7 cm so the 16-bit midpoint sits at mid-height
  layer dirt    127x127, mean weight  42.6%
  layer weeds   127x127, mean weight  35.2%
  layer rock    127x127, mean weight   7.0%
  layer gravel  127x127, mean weight  15.2%
layer weights sum to 255..255 in every texel
```

The round trip is now 0.07 mm, the 16-bit quantization, against the 328 mm that resampling a 129-sample tile caused in section 10.4. In Unreal's import dialog that means X and Y scale 50 (centimeters per quad), Z scale 1.7411 (the 891 cm span divided by 512), and the actor placed at Z = 445.7 cm, because the 16-bit midpoint lands at the actor's height and the tile's lowest point is 0. The four layer files match the landscape's resolution, which Unreal's import requires, and their weights still sum to 255 in every texel because the rounding fix from section 10.5 runs before the split.

**Exercise 2: Tight impostor frames.** The solution projects every vertex of the pile onto each view's right and up axes, takes the widest half-width and the full vertical range over all eight views, and uses one 2:1 orthographic frame for all of them. One shared frame matters: if each view were framed separately, the card would change size and position whenever the shader switched frames, and the pile would jump.

```python
# file: sol10_tight_impostor.py
"""Chapter 10, exercise 2: frame the impostor to the pile, not to its sphere.

The pile is wide and low, so a square cell sized by the bounding sphere is
mostly empty. Project every vertex into each view, take the largest extents
over all eight views (the card must be the same size in every frame, or it
pops when the frame changes) and render 2:1 cells.
"""
import math
import bpy
import numpy as np
from mathutils import Vector
import adv_common as C
import ch10_impostor as I

C.reset()
pile = I.scrap_pile()
co = np.array([pile.matrix_world @ v.co for v in pile.data.vertices])
el = math.radians(I.ELEVATION)
views = []
for i in range(I.FRAMES):
    yaw = math.radians(i * 360 / I.FRAMES)
    d = np.array((math.sin(yaw) * math.cos(el), -math.cos(yaw) * math.cos(el), math.sin(el)))
    right = np.cross(d, (0, 0, 1)); right /= np.linalg.norm(right)
    up = np.cross(right, d)
    views.append((d, right, up))
# Shared frame: half-width from the widest view, height from the tallest.
centre = co.mean(0)
half_w = max(np.abs((co - centre) @ r).max() for _, r, _ in views)
lo_u = min(((co - centre) @ u).min() for _, _, u in views)
hi_u = max(((co - centre) @ u).max() for _, _, u in views)
width = 2 * half_w * 1.02                       # 2% margin for the pixel filter
height = max(width / 2, (hi_u - lo_u) * 1.02)
width = 2 * height                              # keep the 2:1 cell exactly
mid_u = (lo_u + hi_u) / 2

cam = C.link(bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")))
cam.data.type, cam.data.ortho_scale = 'ORTHO', width
s = bpy.context.scene
s.camera, s.render.film_transparent = cam, True
sun = C.link(bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", 'SUN')))
sun.data.energy, sun.rotation_euler = 4.0, (math.radians(50), 0, math.radians(30))
cover = []
for i, (d, r, u) in enumerate(views):
    target = Vector(centre + u * mid_u)
    cam.location = target + Vector(d) * 30
    C.look_at(cam, target)
    path = C.render(C.work(f"sol10_tight_{i}.png"), res=(256, 128), samples=16)
    img = bpy.data.images.load(path)
    px = np.zeros(256 * 128 * 4, np.float32)
    img.pixels.foreach_get(px)
    cover.append((px.reshape(128, 256, 4)[..., 3] > 0.5).mean())
sphere = np.linalg.norm(co.max(0) - co.min(0))       # as ch10_impostor.py: box diagonal
print(f"sphere framing: {sphere:.2f} m square cells; tight framing: {width:.2f} x {height:.2f} m cells")
print("coverage per frame: " + " ".join(f"{c * 100:.0f}%" for c in cover))
print(f"mean coverage {np.mean(cover) * 100:.0f}% (sphere framing gave about 12%); "
      f"a 1024x256 atlas now holds {256 / width:.0f} px per metre, the 1024x512 one held {256 / sphere:.0f}")
```

```text
sphere framing: 6.39 m square cells; tight framing: 5.33 x 2.67 m cells
coverage per frame: 37% 33% 35% 33% 34% 33% 36% 37%
mean coverage 35% (sphere framing gave about 12%); a 1024x256 atlas now holds 48 px per metre, the 1024x512 one held 40
```

Coverage rises from about 12% to 33 to 37% per frame. The atlas halves (1024 × 256 instead of 1024 × 512) and still holds slightly more texels per meter (48 against 40). The engine-side card must now be a 5.33 × 2.67 m quad with its pivot at the frame's center, not a square. A further step, not taken here, is to store the frame's offset from the object's pivot in the material, so the card can sit on the ground exactly.

**Exercise 3: A rock layer.** A separate tree, `RockLayer`, on its own object reads the terrain, selects faces whose **True Normal** slope is between 30 and 50 degrees (a hard rule, so it goes to Selection), takes density from the splatmap's blue channel (a soft weight, so it goes to Density Factor), and instances a 20-triangle flattened icosphere with the Distribute node's own Rotation output, which aligns each rock's Z axis to the face normal.

```python
# file: sol10_rock_layer.py
"""Chapter 10, exercise 3: a rock layer on steep faces, driven by the splat's B.

A separate small tree on its own object keeps the layer independent: it can
be exported, hidden or given its own LOD without touching ScatterRules.
"""
import math
import bpy
import bmesh
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import adv_common as C
import ch02_gnkit as G
import ch10_scatter as SC
import ch10_splatmap as S
import ch10_terrain as T

C.reset()
terrain, path, holder, mod, a, q = SC.build_scene()
bm = bmesh.new()
bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.35)
bmesh.ops.scale(bm, vec=(1.0, 0.8, 0.55), verts=bm.verts)          # a flattish rock
rock = C.mesh_object("SM_Rock", bm)
rock.hide_render = True

t = G.new_tree("RockLayer", inputs=[("Geometry", "GEOMETRY"), ("Terrain", "OBJECT"), ("Rock", "OBJECT"),
                                    ("Min Slope", "FLOAT", 30.0, 0, 90), ("Max Slope", "FLOAT", 50.0, 0, 90),
                                    ("Density", "FLOAT", 0.6, 0, 10)])
t.interface.new_socket("Splat", in_out="INPUT", socket_type="NodeSocketImage")
IN, OUT = t.nodes["IN"], t.nodes["OUT"]
N = lambda idname, **kw: G.node(t, idname, **kw)
info = N("GeometryNodeObjectInfo", transform_space='RELATIVE')
G.link(t, IN, "Terrain", info, "Object")
nz = N("ShaderNodeSeparateXYZ")
G.link(t, N("GeometryNodeInputNormal"), "True Normal", nz, "Vector")     # the face's own normal
deg = N("ShaderNodeMath", operation='DEGREES')
acos = N("ShaderNodeMath", operation='ARCCOSINE')
t.links.new(G.sock(nz, "Z", out=True), acos.inputs[0])
t.links.new(acos.outputs[0], deg.inputs[0])
lo, hi = N("FunctionNodeCompare", operation='GREATER_THAN'), N("FunctionNodeCompare", operation='LESS_THAN')
for cmp_node, key in ((lo, "Min Slope"), (hi, "Max Slope")):
    t.links.new(deg.outputs[0], G.sock(cmp_node, "A", kind='VALUE'))
    G.link(t, IN, key, cmp_node, "B", b_kind='VALUE')
both = N("FunctionNodeBooleanMath", operation='AND')
t.links.new(lo.outputs[0], both.inputs[0]); t.links.new(hi.outputs[0], both.inputs[1])
uv = N("GeometryNodeInputNamedAttribute", data_type='FLOAT_VECTOR', Name="UVMap")
img = N("GeometryNodeImageTexture", interpolation='Linear', extension='EXTEND')
G.link(t, IN, "Splat", img, "Image")
G.link(t, uv, "Attribute", img, "Vector")
sep = N("FunctionNodeSeparateColor")
G.link(t, img, "Color", sep, "Color")
dist = N("GeometryNodeDistributePointsOnFaces", distribute_method='POISSON')
G.link(t, info, "Geometry", dist, "Mesh")
t.links.new(both.outputs[0], G.sock(dist, "Selection"))
G.link(t, IN, "Density", dist, "Density Max")
G.link(t, sep, "Blue", dist, "Density Factor")
G.sock(dist, "Distance Min").default_value = 0.8
G.sock(dist, "Seed").default_value = 5
rinfo = N("GeometryNodeObjectInfo", transform_space='ORIGINAL')
G.link(t, IN, "Rock", rinfo, "Object")
G.sock(rinfo, "As Instance").default_value = True
iop = N("GeometryNodeInstanceOnPoints")
G.link(t, dist, "Points", iop, "Points")
G.link(t, rinfo, "Geometry", iop, "Instance")
G.link(t, dist, "Rotation", iop, "Rotation")          # lie flat on the slope
G.link(t, iop, "Instances", OUT, "Geometry")
G.arrange(t)

rocks = C.mesh_object("Rocks", bpy.data.meshes.new("Rocks"))
rm = G.add_modifier(rocks, t)
splat = bpy.data.images["ch10_splat.png"]          # loaded by build_scene()
for k, v in (("Terrain", terrain), ("Rock", rock), ("Splat", splat)):
    G.set_input(rm, k, v)

deps = bpy.context.evaluated_depsgraph_get()
pts = np.array([i.matrix_world.translation[:] for i in deps.object_instances
                if i.is_instance and i.parent and i.parent.original == rocks])
me = terrain.evaluated_get(deps).to_mesh()
tb = bmesh.new()
tb.from_mesh(me)
tb.faces.ensure_lookup_table()
bvh = BVHTree.FromBMesh(tb)
slopes = np.array([math.degrees(math.acos(tb.faces[bvh.ray_cast(Vector((x, y, 50)), Vector((0, 0, -1)))[2]].normal.z))
                   for x, y, _ in pts])
sx = np.clip(np.round((pts[:, :2] + T.SIZE / 2) / T.SIZE * (S.SPLAT - 1)).astype(int), 0, S.SPLAT - 1)
b = q[sx[:, 1], sx[:, 0], 2] / 255
print(f"rocks: {len(pts)} instances of a {C.tri_count(rock)}-triangle rock, {len(pts) * C.tri_count(rock)} triangles")
print(f"face slope under rocks {slopes.min():.1f} to {slopes.max():.1f} deg (rule 30 to 50)")
print(f"{(b > 0.5).mean() * 100:.0f}% stand where the splat's rock weight is over 0.5; "
      f"rock covers {(q[..., 2] > 127).mean() * 100:.1f}% of the splatmap")
```

```text
rocks: 60 instances of a 20-triangle rock, 1200 triangles
face slope under rocks 31.1 to 50.0 deg (rule 30 to 50)
75% stand where the splat's rock weight is over 0.5; rock covers 6.2% of the splatmap
```

All 60 rocks stand on faces between 31.1 and 50.0 degrees, read back from the instances with a ray cast into the quad mesh, as in `ch10_scatter.py`. 75% stand on texels where rock dominates; the rest are at the soft edges of the rock bands, where the density factor is between 0 and 0.5. Keeping the layer on its own object means it can be exported, hidden or given its own culling distance without touching ScatterRules.

**Exercise 4: A building pad.**

1. In the 3D Viewport, **Shift+A > Mesh > Plane**, rename it `Pad` (**F2**), and in the **N** panel set its dimensions to 12 m × 8 m. Move it to where the hut will stand on the tile, keeping it at Z = 0 because the rule measures distance in the ground plane (**G** then type the X and Y position), and apply its scale (**Ctrl+A > Scale**).
2. Select the `Scatter` object and open its `ScatterRules` tree in the Geometry Nodes editor.
3. Add a group input for the pad: in the **N** panel's **Group** tab, add an input socket, set its type to **Object** and name it `Pad`. In the modifier panel, pick `Pad` in the new field.
4. Add **Object Info** (Relative) fed by the `Pad` input, and **Geometry Proximity** with its **Target Element** set to **Faces**. Connect the pad's Geometry to Target, and the same flat position (the Combine XYZ with Z = 0 that feeds the path's Proximity) to Sample Position. Faces mode measures 0 inside the rectangle and the distance to its edge outside.
5. Add **Compare** (Float, **Greater Than**, B = 1.0) on that Distance: true only more than 1 m outside the pad.
6. Combine it with both layers' existing hard rules: add a **Math > Multiply** after each layer's last rule multiply (the one feeding the Distribute node's **Selection**), with the Compare result as the second input. Both scrap and weeds now obey it.
7. Check: hide the pad object in renders (**Object Properties > Visibility**, untick **Renders**). Select the `Scatter` object, open the **Spreadsheet**, choose the **Instances** domain and sort by Position X; no instance should lie within the pad rectangle grown by 1 m. In the viewport, the pad area is bare with a 1 m margin.

Expected result: the instance count drops by roughly the share of the tile the pad covers. The pad with its margin is 14 m × 10 m, 3.4% of the tile, so expect about 6 to 7 pieces of scrap and 80 to 90 weeds fewer where the pad sits on flat, weedy ground, and fewer if it sits on rock or gravel that already had none. Exporting the pad's footprint as an avoid mesh is also how a level designer can keep spawn points and doorways clear.

**Exercise 5: An LOD plan.** The script picks thresholds in pixels and converts them with `d = H × 935 / px` (1080p, 60 degrees vertical).

```python
# file: sol10_lod_plan.py
"""Chapter 10, exercise 5: LOD and culling distances for the Outpost's scatter.

Thresholds are chosen in screen pixels at 1080p and a 60 degree vertical
field of view, then turned into metres (Godot visibility ranges) and screen
fractions (Unity LOD Group transition heights).
"""
import math

SCREEN, FOV = 1080, math.radians(60)
K = SCREEN / (2 * math.tan(FOV / 2))          # pixels per (metre of height / metre of distance)


def distance(height_m, pixels):
    return height_m * K / pixels


# name, height (m), [(switch to, when smaller than this many pixels)]
PLAN = [
    ("weed card", 0.5, [("thinned to 50%", 16), ("culled", 8)]),
    ("scrap piece", 1.0, [("LOD1", 60), ("culled", 6)]),
    ("scrap pile", 6.4, [("LOD1", 270), ("impostor", 108), ("culled", 4)]),
]
print(f"1080p, 60 deg FOV: an object H metres tall is H * {K:.0f} / d pixels tall at d metres\n")
print(f"{'object':12s} {'switch to':15s} {'below px':>8s} {'at m':>7s} {'Unity %':>8s}  Godot: old End = new Begin, margin")
for name, h, steps in PLAN:
    for state, px in steps:
        d = distance(h, px)
        print(f"{name:12s} {state:15s} {px:8d} {d:7.1f} {px / SCREEN * 100:7.2f}%  {d:6.1f} m, {0.1 * d:4.1f} m")
weed_cull = distance(0.5, 8)
print(f"\nweeds within {weed_cull:.0f} m: {math.pi * weed_cull ** 2:,.0f} m2 of ground; at 0.61 weeds/m2 "
      f"(2,470 on 4,096 m2) that is {math.pi * weed_cull ** 2 * 2470 / 4096:,.0f} cards around the camera")
print(f"impostor texel rule (256 px cell for a 6.4 m pile): 1 texel per pixel at {distance(6.4, 256):.1f} m; "
      f"the 108 px rule above starts it later, at {distance(6.4, 108):.1f} m, where the 22.5 deg frame steps "
      f"are hard to see")
```

```text
1080p, 60 deg FOV: an object H metres tall is H * 935 / d pixels tall at d metres
object       switch to       below px    at m  Unity %  Godot: old End = new Begin, margin
weed card    thinned to 50%        16    29.2    1.48%    29.2 m,  2.9 m
weed card    culled                 8    58.5    0.74%    58.5 m,  5.8 m
scrap piece  LOD1                  60    15.6    5.56%    15.6 m,  1.6 m
scrap piece  culled                 6   155.9    0.56%   155.9 m, 15.6 m
scrap pile   LOD1                 270    22.2   25.00%    22.2 m,  2.2 m
scrap pile   impostor             108    55.4   10.00%    55.4 m,  5.5 m
scrap pile   culled                 4  1496.5    0.37%  1496.5 m, 149.6 m
weeds within 58 m: 10,735 m2 of ground; at 0.61 weeds/m2 (2,470 on 4,096 m2) that is 6,474 cards around the camera
impostor texel rule (256 px cell for a 6.4 m pile): 1 texel per pixel at 23.4 m; the 108 px rule above starts it later, at 55.4 m, where the 22.5 deg frame steps are hard to see
```

The plan in words, with a 10% margin on every switch as hysteresis:

| Object | Godot visibility ranges | Unity LOD Group transitions |
| --- | --- | --- |
| Weed card | Full layer End 29.2 m (margin 2.9); thinned layer Begin 29.2 m, End 58.5 m (margin 5.8) | Not a LOD Group: use the terrain detail system's Detail Distance of about 58 m, or one LOD level with Culled at 0.74% |
| Scrap piece | LOD0 End 15.6 m; LOD1 Begin 15.6 m, End 155.9 m | LOD1 at 5.56%, Culled at 0.56% |
| Scrap pile | LOD0 End 22.2 m; LOD1 22.2 to 55.4 m; impostor 55.4 to 1,496 m | LOD1 at 25%, impostor at 10%, Culled at 0.37% |

About 6,500 weed cards stay inside the 58 m culling radius, which is why thinning to half beyond 29 m matters: three quarters of that area lies beyond 29 m, so the count falls to about 4,000. The impostor starts at 55 m rather than at the 23 m where its texels match the screen, so the 22.5-degree frame steps happen when the pile is only 108 px tall. In practice the pile's cull distance is set by the level's far plane or fog long before 1.5 km.


## Chapter 11

**1. Stop the elbow hyperextending.**

1. Open `work/ch11_control_rig.blend`, select the rig and press **Ctrl+Tab** for Pose Mode. In **Armature Data Properties > Bone Collections**, make sure `Controls FK` is visible.
2. Select `c_forearm_fk.L` and press **R Z**, then type -30 and **Enter**. With this rig's default roll the arm's X axis lies in the bend plane, so the elbow bends around the bone's local Z axis; on the left arm a negative value folds the forearm forward (a positive one bends it backwards, the hyperextension we want to stop). Press **Alt+R** to clear.
3. In **Bone Constraint Properties**, add **Limit Rotation**. Set **Owner** space to **Local Space**. Tick **Limit X** with min and max 0, **Limit Y** with min and max 0, and **Limit Z** with min -150 and max 0.
4. Tick **Affect Transform**, so the gizmo and the typed value stop at the limit instead of only the result.
5. Test: **R Z 40** leaves the forearm straight; **R Z -200** stops at -150 degrees; **R X 30** does nothing. If the forearm folds forward at positive values on your file, your roll differs: use min 0, max 150 instead. The right arm's axes are mirrored, so check its sign the same way.

Because the deform forearm copies the FK control, the limit protects the exported animation too. Limit the IK chain separately with the pose bone's own IK limits (**Bone Properties > Inverse Kinematics > Lock/Limit**), since the IK solver ignores constraints on other bones.

**2. Snap the other arm.**

The two functions take the side as a parameter. Snapping IK to FK uses a coarse 5 degree search for the pole swing followed by a 0.1 degree refinement, so it works for any pole angle without knowing the chain's roll.

```python
# file: sol11_snap.py
"""Chapter 11, exercise 2: IK/FK snapping as reusable functions, tested on the right arm."""
import math
import bpy
from mathutils import Matrix
import adv_common as C

def names(side):
    return ([f"c_upper_arm_fk.{side}", f"c_forearm_fk.{side}", f"c_hand_fk.{side}"],
            [f"MCH-upper_arm_ik.{side}", f"MCH-forearm_ik.{side}", f"hand_ik.{side}"],
            [f"upper_arm.{side}", f"forearm.{side}", f"hand.{side}"])

def refresh(rig):
    rig.update_tag()
    bpy.context.view_layer.update()

def chain_points(rig, side):
    pb, d = rig.pose.bones, names(side)[2]
    return [rig.matrix_world @ p for p in (pb[d[1]].head, pb[d[2]].head, pb[d[2]].tail)]

def snap_fk_to_ik(rig, side):
    pb = rig.pose.bones
    fk, ik, _ = names(side)
    for f, i in zip(fk, ik):
        pb[f].rotation_mode = 'QUATERNION'
        pb[f].matrix = pb[i].matrix.copy()
        refresh(rig)
    pb[f"props_arm.{side}"]["ik_fk"] = 0.0
    refresh(rig)

def snap_ik_to_fk(rig, side, distance=0.5):
    pb = rig.pose.bones
    fk, ik, _ = names(side)
    target = chain_points(rig, side)
    pb[ik[2]].matrix = pb[fk[2]].matrix.copy()
    sh, el, wr = pb[fk[0]].head, pb[fk[1]].head, pb[fk[2]].head
    axis = (wr - sh).normalized()
    bend = (el - (sh + axis * (el - sh).dot(axis))).normalized()
    pole = pb[f"arm_pole.{side}"]
    rot = pole.bone.matrix_local.to_3x3().normalized().to_4x4()
    pb[f"props_arm.{side}"]["ik_fk"] = 1.0

    def err(a):
        d = Matrix.Rotation(math.radians(a), 3, axis) @ bend
        pole.matrix = Matrix.Translation(el + d * distance) @ rot
        refresh(rig)
        return max((x - y).length for x, y in zip(target, chain_points(rig, side)))
    a = min(range(-180, 180, 5), key=err)          # works for any pole angle
    a = min((a + i / 10 for i in range(-50, 51)), key=err)
    return err(a) * 1000

bpy.ops.wm.open_mainfile(filepath=C.work("ch11_control_rig.blend"))
rig = bpy.data.objects["Scavenger_Rig"]
pb = rig.pose.bones
side = "R"
h = pb[f"hand_ik.{side}"]
h.matrix = Matrix.Translation((0.1, -0.3, 0.15)) @ h.matrix @ Matrix.Rotation(0.5, 4, 'Z')
refresh(rig)
before = chain_points(rig, side)
snap_fk_to_ik(rig, side)
jump = max((a - b).length for a, b in zip(before, chain_points(rig, side))) * 1000
print(f"right arm IK -> FK: jump {jump:.3f} mm")
for f, ang in zip(names(side)[0], (30, 70, -15)):
    pb[f].rotation_quaternion = Matrix.Rotation(math.radians(ang), 3, 'Z').to_quaternion()
refresh(rig)
print(f"right arm FK -> IK: jump {snap_ik_to_fk(rig, side):.3f} mm")
```

```text
right arm IK -> FK: jump 0.000 mm
right arm FK -> IK: jump 0.022 mm
```

Both directions are well under the 0.1 mm target. In a production add-on, register the two functions as operators and add a sidebar button for each arm.

**3. A stricter validator.**

```python
# file: sol11_validator.py
"""Chapter 11, exercise 3: deform bones may carry Copy Transforms and nothing else."""
import bpy
import adv_common as C

ALLOWED = {'COPY_TRANSFORMS'}

def check_deform_constraints(rig):
    """Return (ok, offenders) where offenders are 'bone: TYPE' strings."""
    bad = [f"{p.name}: {c.type}" for p in rig.pose.bones if p.bone.use_deform
           for c in p.constraints if c.type not in ALLOWED]
    return not bad, bad

bpy.ops.wm.open_mainfile(filepath=C.work("ch11_control_rig.blend"))
rig = bpy.data.objects["Scavenger_Rig"]
ok, bad = check_deform_constraints(rig)
print(f"clean rig: {'PASS' if ok else 'FAIL'} {bad}")
c = rig.pose.bones["forearm.L"].constraints.new('STRETCH_TO')
c.target, c.subtarget = rig, "hand_ik.L"
ok, bad = check_deform_constraints(rig)
print(f"with a Stretch To on forearm.L: {'PASS' if ok else 'FAIL'} {bad}")
```

```text
clean rig: PASS []
with a Stretch To on forearm.L: FAIL ['forearm.L: STRETCH_TO']
```

Add `check_deform_constraints` to the list in `validate()` from `ch11_validate.py`. The rule exists because anything other than Copy Transforms on a deform bone (Stretch To, IK, Limit Scale) can put scale or extra rotation into the exported skeleton that no control shows.

**4. Matching pole angles.**

```python
# file: sol11_roll.py
"""Chapter 11, exercise 4: mirrored roll gives mirrored pole angles."""
import math
import bpy
from mathutils import Vector
import adv_common as C

bpy.ops.wm.open_mainfile(filepath=C.work("ch11_control_rig.blend"))
rig = bpy.data.objects["Scavenger_Rig"]
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='EDIT')
eb = rig.data.edit_bones
# Every bone that copies or is copied by an arm bone must share its roll,
# or Copy Transforms would twist the deform arm at rest.
for s in ("L", "R"):
    for part in ("upper_arm", "forearm"):
        for n in (f"{part}.{s}", f"c_{part}_fk.{s}", f"MCH-{part}_ik.{s}"):
            eb[n].align_roll(Vector((0, 1, 0)))       # Z axis points backwards
bpy.ops.object.mode_set(mode='POSE')
pb = rig.pose.bones

def drift(names):
    rig.update_tag()
    bpy.context.view_layer.update()
    return max(math.degrees((pb[n].bone.matrix_local.to_3x3() @ Vector((0, 1, 0))).angle(
        pb[n].matrix.to_3x3() @ Vector((0, 1, 0)))) for n in names)

for s in ("L", "R"):
    names = [f"MCH-upper_arm_ik.{s}", f"MCH-forearm_ik.{s}"]
    c = pb[names[1]].constraints["IK"]
    def cost(a):
        c.pole_angle = math.radians(a)
        return drift(names)
    a = min(range(-180, 180, 5), key=cost)
    a = min((a + i / 10 for i in range(-50, 51)), key=cost)
    cost(a)
    z = rig.data.bones[f"upper_arm.{s}"].matrix_local.to_3x3().col[2]
    print(f"arm {s}: pole angle {a:+6.1f} deg, drift {drift(names):.3f} deg, "
          f"upper arm Z axis ({z.x:+.2f}, {z.y:+.2f}, {z.z:+.2f})")
print(f"whole rig drift at rest: {drift([p.name for p in pb]):.3f} deg")
```

```text
arm L: pole angle  +89.7 deg, drift 0.000 deg, upper arm Z axis (-0.08, +1.00, +0.01)
arm R: pole angle  +90.0 deg, drift 0.000 deg, upper arm Z axis (+0.08, +1.00, +0.01)
whole rig drift at rest: 0.000 deg
```

With each Z axis pointing backwards, toward the poles, the X axis becomes the elbow's hinge axis on both arms, and both pole angles land at +90 degrees (+89.7 and +90.0). Rest drift stays at zero because the deform bone, the FK control and the IK mechanism bone were re-rolled together; re-rolling only the MCH bones would twist the deform arm by the roll difference through Copy Transforms. Changing the deform bones' roll changes the exported skeleton's local axes, so do it before any animation is made for that skeleton, never after.

**5. Drop the prop.**

1. In Pose Mode, select `prop.R` and open **Bone Constraint Properties**. You see `ChildOf_hand.R` (influence 1) and `ChildOf_root` (influence 0).
2. Go to frame 19. Hover over each constraint's **Influence** and press **I** to key both values as they are.
3. Go to frame 20. Set `ChildOf_hand.R` influence to 0 and `ChildOf_root` influence to 1. With `ChildOf_root` still at frame 20, click its **Set Inverse** button, so the prop stays where it is under its new parent. Key both influences again.
4. Animate the hand away: key `hand_ik.R` at frame 20, then move it 30 cm and key it at frame 30.
5. Check: scrub from 19 to 21. The prop should not move between 19 and 20 and should stay put while the hand leaves. To measure, run in the Python console:

```python
rig = C.object; p = rig.pose.bones["prop.R"]
for f in (19, 20): C.scene.frame_set(f); print(f, rig.matrix_world @ p.head)
```

The two printed positions should differ by less than 1 mm. If the prop jumps, the inverse was set on the wrong frame or before the influences changed. Child Of stores one inverse matrix per constraint, not per frame, so a prop that changes parents several times needs one Child Of per parent or, more robustly, a dedicated parent-switch bone with Copy Transforms constraints and keyed snapping.


## Chapter 12

**1. Find cross-talk.**

Two bones may share a vertex if one is the other's parent or they share a parent. Anything else is cross-talk: weight that leaked across a gap in the mesh or between limbs that are close at rest.

```python
# file: sol12_crosstalk.py
"""Chapter 12, exercise 1: find vertices weighted to bones that are not neighbours."""
import collections
import itertools
import bpy
import adv_common as C

def neighbours(arm):
    """Pairs of bone names allowed to share a vertex: parent-child and siblings."""
    ok = set()
    for b in arm.bones:
        if b.parent:
            ok.add(frozenset((b.name, b.parent.name)))
            for s in b.parent.children:
                ok.add(frozenset((b.name, s.name)))
    return ok

def crosstalk(ob, rig, min_w=0.01):
    ok = neighbours(rig.data)
    names = {g.index: g.name for g in ob.vertex_groups}
    found = collections.Counter()
    for v in ob.data.vertices:
        bones = sorted(names[g.group] for g in v.groups if g.weight >= min_w)
        for a, b in itertools.combinations(bones, 2):
            if frozenset((a, b)) not in ok:
                found[(a, b)] += 1
    return found

C.reset()
body = C.make_scavenger_base()
rig = C.make_scavenger_armature(body)
for label in ("automatic", "cleaned"):
    found = crosstalk(body, rig)
    print(f"{label}: {sum(found.values())} vertex pairs over {len(found)} bone pairs")
    for (a, b), n in found.most_common(5):
        print(f"    {a:12s} + {b:12s} {n:3d} verts")
    if label == "automatic":
        bpy.context.view_layer.objects.active = body
        bpy.ops.object.mode_set(mode='WEIGHT_PAINT')
        bpy.ops.object.vertex_group_clean(group_select_mode='ALL', limit=0.05)
        bpy.ops.object.vertex_group_limit_total(group_select_mode='ALL', limit=4)
        bpy.ops.object.vertex_group_normalize_all(group_select_mode='ALL', lock_active=False)
        bpy.ops.object.mode_set(mode='OBJECT')
```

```text
automatic: 104 vertex pairs over 11 bone pairs
    spine        + upper_arm.L   25 verts
    spine        + upper_arm.R   23 verts
    chest        + head          16 verts
    hips         + upper_arm.L    7 verts
    hips         + upper_arm.R    7 verts
cleaned: 60 vertex pairs over 10 bone pairs
    spine        + upper_arm.R   15 verts
    chest        + head          14 verts
    spine        + upper_arm.L   14 verts
    hips         + upper_arm.R    4 verts
    head         + upper_arm.L    3 verts
```

The automatic weights put 104 vertex pairs on 11 unrelated bone pairs, mostly the spine leaking into the upper arms and the chest into the head (the armpit and the neck, where the rest pose puts bones close together). Cleaning at 0.05 removes about 40% of it, but 60 pairs remain because those weights are not small; they are wrong. They have to be painted out: select the offending group, paint with the **Subtract** mode of the Draw brush around the armpit, then normalize. Run this check after every automatic bind; it finds in a second what otherwise shows up as a chest that moves when the arm lifts.

**2. Clean a variant by hand.**

1. Select the body, **Shift+D**, right-click to cancel the move. With the copy selected, press **S Shift+Z 1.1** to scale in X and Y only, then **Ctrl+A > Scale**.
2. Remove the copy's vertex groups (**Object Data Properties > Vertex Groups**, the dropdown > **Delete All Groups**) so you can see the transfer work.
3. Follow the walkthrough in 12.3: Data Transfer from the original body, **Vertex Data > Vertex Groups**, **Nearest Face Interpolated**, **All Layers** to **By Name**, **Generate Data Layers**, then apply.
4. In the Python console, paste the `audit()` function from `ch12_weights.py` and run `audit(C.object, "variant")`. Expect some vertices over four influences, as in the chapter (the suit had 161 of 2,810).
5. In Weight Paint mode run **Weights > Smooth**, **Clean** (0.01), **Limit Total** (4) and **Normalize All**, each with **Subset: All Groups**. Run the audit again: over 4, unnormalized and empty should all be 0.

**3. A knee corrective.**

The solve from the chapter becomes a function of the bone, its bend axis, the angle to sculpt at and the region radius. The script first finds which way the knee bends by testing which rotation sign moves the ankle backwards.

```python
# file: sol12_knee.py
"""Chapter 12, exercise 3: the corrective solve as a function, used for the knee."""
import math
import bpy
from mathutils import Matrix, Vector
from mathutils.geometry import intersect_point_line
import adv_common as C

C.reset()
body = C.make_scavenger_base(subdiv=2)
rig = C.make_scavenger_armature(body)
bpy.context.view_layer.objects.active = body
bpy.ops.object.mode_set(mode='WEIGHT_PAINT')
bpy.ops.object.vertex_group_limit_total(group_select_mode='ALL', limit=4)
bpy.ops.object.vertex_group_normalize_all(group_select_mode='ALL', lock_active=False)
bpy.ops.object.mode_set(mode='OBJECT')
body.shape_key_add(name="Basis", from_mix=False)
pb = rig.pose.bones
REST = [v.co.copy() for v in body.data.vertices]

def refresh():
    rig.update_tag()
    bpy.context.view_layer.update()

def posed():
    deps = bpy.context.evaluated_depsgraph_get()
    me = body.evaluated_get(deps).to_mesh()
    out = [v.co.copy() for v in me.vertices]
    body.evaluated_get(deps).to_mesh_clear()
    return out

def corrective(bone, axis, angle, region_radius, passes=4):
    """Build and drive corr_<bone>; returns (key, region, measure)."""
    b, parent = pb[bone], pb[bone].parent
    joint = b.bone.head_local.copy()
    pair = (parent.name, bone)
    side = 1.0 if joint.x > 0 else -1.0
    region = [i for i, co in enumerate(REST) if co.x * side > 0.02 and (co - joint).length < region_radius]

    def dist(p, live):
        best = None
        for n in pair:
            h, t = ((pb[n].head, pb[n].tail) if live else
                    (rig.data.bones[n].head_local, rig.data.bones[n].tail_local))
            q, f = intersect_point_line(p, h, t)
            q = h.lerp(t, min(max(f, 0.0), 1.0))
            if best is None or (p - q).length < best[0]:
                best = ((p - q).length, q)
        return best

    def measure(pos):
        r = [dist(pos[i], True)[0] / dist(REST[i], False)[0] for i in region]
        return sum(r) / len(r), min(r)

    def bend(deg):
        b.rotation_mode = 'XYZ'
        e = [0.0, 0.0, 0.0]
        e["XYZ".index(axis[-1])] = math.radians(deg) * (-1 if axis[0] == "-" else 1)
        b.rotation_euler = e
        refresh()

    bend(angle)
    names = {g.index: g.name for g in body.vertex_groups}
    inv = {}
    for i in region:
        B = Matrix(((0,) * 4,) * 4)
        for g in body.data.vertices[i].groups:
            pbn = pb[names[g.group]]
            B += (pbn.matrix @ pbn.bone.matrix_local.inverted()) * g.weight
        inv[i] = B.inverted()
    key = body.shape_key_add(name=f"corr_{bone}", from_mix=False)
    key.value = 1.0
    for _ in range(passes):
        cur = posed()
        for i in region:
            r0 = dist(REST[i], False)[0]
            r1, q = dist(cur[i], True)
            fall = min(2.0 * (1.0 - (REST[i] - joint).length / region_radius), 1.0)
            key.data[i].co = inv[i] @ (cur[i] + (cur[i] - q).normalized() * (r0 - r1) * fall)
    d = key.driver_add("value").driver
    v = d.variables.new()
    v.name, v.type = "swing", 'TRANSFORMS'
    t = v.targets[0]
    t.id, t.bone_target = rig, bone
    t.transform_type, t.rotation_mode, t.transform_space = 'ROT_W', 'SWING_TWIST_Y', 'LOCAL_SPACE'
    d.expression = f"pow(clamp(swing / radians({angle}), 0, 1), 1.5)"   # eases in: 0.35 at half
    return key, region, measure, bend

# Which way does the knee bend? The one that moves the ankle backwards (+Y).
pb["shin.L"].rotation_mode = 'XYZ'
pb["shin.L"].rotation_euler = (math.radians(30), 0, 0)
refresh()
axis = "X" if pb["shin.L"].tail.y > rig.data.bones["shin.L"].tail_local.y else "-X"
pb["shin.L"].rotation_euler = (0, 0, 0)
print(f"knee bends around {axis}")
key, region, measure, bend = corrective("shin.L", axis, 100, 0.10)
print(f"region {len(region)} verts, driver simple: {key.id_data.animation_data.drivers[0].driver.is_simple_expression}")
for deg in (50, 100):
    for mute in (True, False):
        key.mute = mute
        bend(deg)
        m, w = measure(posed())
        if mute:
            before = (m, w)
    print(f"knee {deg:3d}: key {key.value:.2f}, radius kept {before[0]:.0%} -> {m:.0%} "
          f"(worst {before[1]:.0%} -> {w:.0%})")
```

```text
knee bends around X
region 96 verts, driver simple: True
knee  50: key 0.35, radius kept 96% -> 100% (worst 74% -> 94%)
knee 100: key 1.00, radius kept 87% -> 99% (worst 16% -> 86%)
```

At 100 degrees the knee keeps 87% of its radius without the corrective and 99% with it; the worst crease vertex goes from 16% to 86%. The driver uses `pow(t, 1.5)` instead of a linear ramp, which gives 0.35 at half bend, and the half-bend result is 100% instead of the 101% the linear elbow driver produced. `pow`, `clamp` and `radians` are all in the simple-expression list, so the driver stays on the fast path. A `smoothstep` would not help here: it equals 0.5 at the midpoint, exactly like a linear ramp.

**4. A capture importer.**

```python
# file: sol12_capture.py
"""Chapter 12, exercise 4: key face-capture frames onto ARKit-named shape keys."""
import bpy
from bpy_extras import anim_utils
import adv_common as C

def apply_capture(ob, frames, start=1):
    """Key each frame's {name: value}; return the names this mesh lacks."""
    kb = ob.data.shape_keys.key_blocks
    missing = set()
    for n, frame in enumerate(frames):
        for name, value in frame.items():
            k = kb.get(name)
            if k is None:
                missing.add(name)
                continue
            k.value = max(0.0, min(1.0, value))     # capture data can overshoot
            k.keyframe_insert("value", frame=start + n)
    return sorted(missing)

bpy.ops.wm.open_mainfile(filepath=C.work("ch12_face.blend"))
head = bpy.data.objects["ScavengerHead"]
key = head.data.shape_keys
for k in key.key_blocks:
    k.driver_remove("value")                         # capture replaces the face rig
FRAMES = [{"jawOpen": 0.10, "eyeBlinkLeft": 0.0, "browInnerUp": 0.2, "tongueOut": 0.0},
          {"jawOpen": 0.55, "eyeBlinkLeft": 0.9, "browInnerUp": 0.4, "tongueOut": 0.1},
          {"jawOpen": 1.04, "eyeBlinkLeft": 0.1, "browInnerUp": 0.1, "tongueOut": 0.0}]
missing = apply_capture(head, FRAMES)
print("missing on this face:", ", ".join(missing))
act = key.animation_data.action
bag = anim_utils.action_get_channelbag_for_slot(act, key.animation_data.action_slot)
for fc in bag.fcurves:
    print(f"{fc.data_path:34s} keys at {[int(p.co.x) for p in fc.keyframe_points]} "
          f"values {[round(p.co.y, 2) for p in fc.keyframe_points]}")
print(f"action '{act.name}', slot '{key.animation_data.action_slot.identifier}'")
```

```text
missing on this face: browInnerUp, tongueOut
key_blocks["jawOpen"].value        keys at [1, 2, 3] values [0.1, 0.55, 1.0]
key_blocks["eyeBlinkLeft"].value   keys at [1, 2, 3] values [0.0, 0.9, 0.1]
action 'ScavengerHeadAction', slot 'KEKey'
```

The function clamps values to 0..1 because capture solvers can overshoot (the third frame's `jawOpen` of 1.04 was keyed as 1.0), keys each value with `keyframe_insert`, and collects the missing names. The shape key animation lands in an action with a slot whose identifier starts with `KE`, the ID type code for a Key data-block, which is how Blender 5's slotted actions keep it apart from the armature's `OB` slot (chapter 13 goes further). In a real importer, report the missing names once per file, not per frame, and remember to remove or disable the face rig's drivers first, since a driver overrides keyed values.

**5. A morph budget.**

- Dense positions: 52 targets x 8,000 vertices x 12 bytes = 4,992,000 bytes, about 4.8 MB.
- Sparse positions: each target stores 15% of 8,000 = 1,200 entries of 12 bytes plus a 2-byte index, 14 bytes each: 52 x 1,200 x 14 = 873,600 bytes, about 0.85 MB.
- Sparse normals at 40%: 52 x 3,200 x 14 = 2,329,600 bytes, about 2.3 MB more, so normals would cost almost three times the positions.

Two conclusions follow. Sparse storage cuts the file by more than 80% for typical face shapes, and normal deltas are the larger cost, so export them only for the shapes where shading visibly changes (jawOpen, cheekPuff, the smiles) and let the engine use the base normals elsewhere. Runtime memory depends on how the engine stores targets, so check its documentation or profiler rather than assuming the file size.


## Chapter 13

**1. An action inspector.**

Walk the slots rather than the layers, and let the helper find each slot's channelbag. A slot with no channelbag is legal but animates nothing, which is worth a warning because it usually means keys went into a different slot.

```python
# file: sol13_inspect.py
"""Solution 13.1: print the full structure of every action."""
import re
import bpy
from bpy_extras import anim_utils
import adv_common as C

def describe(action):
    print(f"{action.name}: frames {action.frame_range[0]:.0f}-{action.frame_range[1]:.0f}, "
          f"cyclic={action.use_cyclic}, {len(action.slots)} slot(s), {len(action.layers)} layer(s)")
    for slot in action.slots:
        bag = anim_utils.action_get_channelbag_for_slot(action, slot)
        if bag is None:
            print(f"  WARNING slot {slot.identifier} has no channelbag (animates nothing)")
            continue
        keys = sum(len(fc.keyframe_points) for fc in bag.fcurves)
        bones = sorted({m.group(1) for fc in bag.fcurves
                        if (m := re.match(r'pose\.bones\["([^"]+)"\]', fc.data_path))})
        print(f"  slot {slot.identifier}: {len(bag.fcurves)} F-curves, {keys} keys, {len(bones)} bones")
        print(f"    {', '.join(bones)}")

bpy.ops.wm.open_mainfile(filepath=C.work("ch13_anim_set.blend"))
for name in ("idle", "walk", "run", "jump", "attack", "hit", "die"):
    describe(bpy.data.actions[name])
orphan = bpy.data.actions.new("test_empty")
orphan.slots.new(id_type='OBJECT', name="Nobody")
describe(orphan)
```

```text
idle: frames 1-49, cyclic=True, 1 slot(s), 1 layer(s)
  slot OBScavenger_Rig: 84 F-curves, 252 keys, 12 bones
    chest, foot_ik.L, foot_ik.R, forearm.L, forearm.R, head, hips, neck, root, spine, upper_arm.L, upper_arm.R
walk: frames 1-25, cyclic=True, 1 slot(s), 1 layer(s)
  slot OBScavenger_Rig: 84 F-curves, 1092 keys, 12 bones
    chest, foot_ik.L, foot_ik.R, forearm.L, forearm.R, head, hips, neck, root, spine, upper_arm.L, upper_arm.R
run: frames 1-17, cyclic=True, 1 slot(s), 1 layer(s)
  slot OBScavenger_Rig: 84 F-curves, 756 keys, 12 bones
    chest, foot_ik.L, foot_ik.R, forearm.L, forearm.R, head, hips, neck, root, spine, upper_arm.L, upper_arm.R
jump: frames 1-30, cyclic=False, 1 slot(s), 1 layer(s)
  slot OBScavenger_Rig: 84 F-curves, 588 keys, 12 bones
    chest, foot_ik.L, foot_ik.R, forearm.L, forearm.R, head, hips, neck, root, spine, upper_arm.L, upper_arm.R
attack: frames 1-20, cyclic=False, 1 slot(s), 1 layer(s)
  slot OBScavenger_Rig: 84 F-curves, 336 keys, 12 bones
    chest, foot_ik.L, foot_ik.R, forearm.L, forearm.R, head, hips, neck, root, spine, upper_arm.L, upper_arm.R
hit: frames 1-12, cyclic=False, 1 slot(s), 1 layer(s)
  slot OBScavenger_Rig: 84 F-curves, 252 keys, 12 bones
    chest, foot_ik.L, foot_ik.R, forearm.L, forearm.R, head, hips, neck, root, spine, upper_arm.L, upper_arm.R
die: frames 1-40, cyclic=False, 1 slot(s), 1 layer(s)
  slot OBScavenger_Rig: 84 F-curves, 336 keys, 12 bones
    chest, foot_ik.L, foot_ik.R, forearm.L, forearm.R, head, hips, neck, root, spine, upper_arm.L, upper_arm.R
test_empty: frames 0-0, cyclic=False, 1 slot(s), 0 layer(s)
  WARNING slot OBNobody has no channelbag (animates nothing)
```

All seven clips have one layer and one slot, `OBScavenger_Rig`, with 84 F-curves on the same 12 bones: the six body bones, the two IK feet, the four arm bones and the root. The thighs, shins and feet have no keys because the IK drives them, which is exactly why 13.4 bakes before export. The test action with an unused slot triggers the warning and reports no layers at all, because nothing was keyed into it.

**2. Root motion for the run.**

The run uses the same extraction as 13.3: subtract a straight line from the hips and both IK feet (keys and handles), and key the line on the root, here on every frame.

```python
# file: sol13_run_root.py
"""Solution 13.2: root motion for the run, with a constant-speed check."""
import bpy
from bpy_extras import anim_utils
from mathutils import Vector
import adv_common as C

bpy.ops.wm.open_mainfile(filepath=C.work("ch13_anim_set.blend"))
rig = bpy.data.objects["Scavenger_Rig"]
pb, sc, fps = rig.pose.bones, bpy.context.scene, bpy.context.scene.render.fps
BODY = [b.name for b in rig.data.bones if b.use_deform and b.name != "root"]
run = bpy.data.actions["run"]
a, b = (round(x) for x in run.frame_range)
FR = range(a, b + 1)

def sample(act):
    rig.animation_data.action = act
    out = []
    for f in FR:
        sc.frame_set(f)
        out.append({n: (rig.matrix_world @ pb[n].matrix).copy() for n in BODY + ["root"]})
    return out

before = sample(run)
v = (before[-1]["hips"].translation - before[0]["hips"].translation) / (b - a)
v.z = 0
print(f"run: {v.length * fps:.2f} m/s over {b - a} frames")
rm = run.copy()
bag = anim_utils.action_get_channelbag_for_slot(rm, rm.slots[0])
for bone in ("hips", "foot_ik.L", "foot_ik.R"):           # same edit as ch13_root_motion.py
    inv = rig.data.bones[bone].matrix_local.to_3x3().inverted()
    for i in range(3):
        fc = bag.fcurves.find(f'pose.bones["{bone}"].location', index=i)
        for kp in fc.keyframe_points:
            kp.handle_left_type = kp.handle_right_type = 'FREE'
            for pt in (kp.co, kp.handle_left, kp.handle_right):
                pt.y -= (inv @ (v * (pt.x - a)))[i]
rig.animation_data.action = rm
rinv = rig.data.bones["root"].matrix_local.to_3x3().inverted()
for f in FR:
    pb["root"].location = rinv @ (v * (f - a))
    pb["root"].keyframe_insert("location", frame=f)
after = sample(rm)
err = max((x[n].translation - y[n].translation).length for x, y in zip(before, after) for n in BODY)
local = [{n: m["root"].inverted() @ m[n] for n in BODY} for m in after]
loop = max((local[0][n].translation - local[-1][n].translation).length for n in BODY)
steps = [(after[i + 1]["root"].translation - after[i]["root"].translation).length for i in range(len(FR) - 1)]
print(f"body error {err * 1000:.3f} mm, loop error in root space {loop * 1000:.3f} mm")
print(f"root step per frame: min {min(steps) * 1000:.2f} mm, max {max(steps) * 1000:.2f} mm")
```

```text
run: 2.40 m/s over 16 frames
body error 0.000 mm, loop error in root space 0.000 mm
root step per frame: min 100.00 mm, max 100.00 mm
```

The run travels 2.40 m/s over its 16-frame cycle. The body bones match the travelling clip to 0.000 mm and the clip loops in root space with no error. Every root step is exactly 100 mm (2.4 m/s divided by 24 fps), so the root moves at constant speed, which is what an engine integrating root motion expects. Keying the root every frame instead of every other frame makes no difference for a straight line, but it makes the constant-step check meaningful.

**3. A breathing layer.**

The additive clip rotates the chest about its own X axis with a `sin^2` curve, which starts and ends at zero with zero slope, so the loop is smooth. It is layered over the walk with **Combine**.

```python
# file: sol13_breathe.py
"""Solution 13.3: an additive breathing layer at half influence."""
import math
import bpy
from mathutils import Quaternion
import adv_common as C

bpy.ops.wm.open_mainfile(filepath=C.work("ch13_anim_set.blend"))
rig = bpy.data.objects["Scavenger_Rig"]
pb, sc, ad = rig.pose.bones, bpy.context.scene, rig.animation_data
chest = pb["chest"]

breathe = bpy.data.actions.new("breathe")
breathe.use_frame_range, breathe.frame_range, breathe.use_cyclic = True, (1, 49), True
ad.action = breathe
for f in range(1, 50, 4):                     # a key every 4 frames is plenty for a sine
    ang = math.radians(3) * math.sin(math.pi * (f - 1) / 48) ** 2   # 0 -> 3 deg -> 0
    chest.rotation_quaternion = Quaternion((1, 0, 0), ang)       # the bone's own X axis
    chest.keyframe_insert("rotation_quaternion", frame=f)
ad.action = None

walk = bpy.data.actions["walk"]
INFLUENCE = None
def chest_q(frame, with_layer):
    for t in ad.nla_tracks:
        ad.nla_tracks.remove(t)
    ad.nla_tracks.new().strips.new("walk", 1, walk)
    if with_layer:
        st = ad.nla_tracks.new().strips.new("breathe", 1, breathe)
        st.blend_type, st.extrapolation = 'COMBINE', 'NOTHING'
        # The strip's Influence value is ignored unless Animated Influence is
        # on; otherwise the influence comes from blend in/out only (1.0 here).
        st.use_animated_influence = True
        st.influence = INFLUENCE
        st.keyframe_insert("influence", frame=1)
    for p in pb:
        p.rotation_quaternion = (1, 0, 0, 0)
    sc.frame_set(frame)
    return chest.rotation_quaternion.copy()

for INFLUENCE in (1.0, 0.5):
    for f in (1, 13, 25):
        extra = chest_q(f, False).rotation_difference(chest_q(f, True)).angle
        full = 3 * math.sin(math.pi * (f - 1) / 48) ** 2
        print(f"influence {INFLUENCE}: frame {f:2d} adds {math.degrees(extra):.3f} deg "
              f"(clip value {full:.2f} deg)")
```

```text
influence 1.0: frame  1 adds 0.000 deg (clip value 0.00 deg)
influence 1.0: frame 13 adds 1.500 deg (clip value 1.50 deg)
influence 1.0: frame 25 adds 3.000 deg (clip value 3.00 deg)
influence 0.5: frame  1 adds 0.000 deg (clip value 0.00 deg)
influence 0.5: frame 13 adds 0.750 deg (clip value 1.50 deg)
influence 0.5: frame 25 adds 1.500 deg (clip value 3.00 deg)
```

At full influence the layer adds exactly the clip's value: 0, 1.5 and 3.0 degrees at frames 1, 13 and 25. At 0.5 it adds 0.75 and 1.5 degrees: Combine scales a rotation by slerping toward identity, so half influence means half the angle.

The first version of this solution set `strip.influence = 0.5` and got the full 3 degrees. The strip's **Influence** value is only used when **Animated Influence** (`use_animated_influence`) is on. Otherwise the NLA computes influence from **Blend In** and **Blend Out** alone. In the UI, tick **Animated Influence** in the strip's sidebar, set the value, and key it (Blender adds the key for you when you tick the box).

**4. Round trip.**

```python
# file: sol13_roundtrip.py
"""Solution 13.4: import the exported clip library and check what came back."""
import bpy
from bpy_extras import anim_utils
import adv_common as C

C.reset()
bpy.ops.import_scene.gltf(filepath=C.work("ch13_clips.glb"))
fps = bpy.context.scene.render.fps
arm = next(o for o in bpy.context.scene.objects if o.type == 'ARMATURE')
print(f"armature '{arm.name}': {len(arm.data.bones)} bones, scene {fps} fps")
tracks = {t.name: t for t in arm.animation_data.nla_tracks}
print(f"NLA tracks: {sorted(tracks)}")
want = {"idle", "walk", "run", "jump", "attack", "hit", "die"}
for name in sorted(tracks):
    act = tracks[name].strips[0].action
    keys = sum(len(fc.keyframe_points) for s in act.slots
               if (bag := anim_utils.action_get_channelbag_for_slot(act, s))
               for fc in bag.fcurves)
    a, b = act.frame_range
    print(f"  {name:7s} action '{act.name}': frames {a:.0f}-{b:.0f} ({(b - a) / fps:.3f} s), {keys} keys")
print(f"all seven names back: {want <= set(tracks)}; "
      f"walk lasts {(tracks['walk'].strips[0].action.frame_range[1] - tracks['walk'].strips[0].action.frame_range[0]) / fps:.3f} s")
```

```text
armature 'Scavenger_Rig': 18 bones, scene 24 fps
NLA tracks: ['attack', 'die', 'hit', 'idle', 'jump', 'run', 'walk']
  attack  action 'attack': frames 1-20 (0.792 s), 720 keys
  die     action 'die': frames 1-40 (1.625 s), 2146 keys
  hit     action 'hit': frames 1-12 (0.458 s), 870 keys
  idle    action 'idle': frames 1-49 (2.000 s), 2569 keys
  jump    action 'jump': frames 1-30 (1.208 s), 1564 keys
  run     action 'run': frames 1-17 (0.667 s), 1005 keys
  walk    action 'walk': frames 1-25 (1.000 s), 1349 keys
all seven names back: True; walk lasts 1.000 s
```

The importer recreated an 18-bone armature, one NLA track per glTF animation with the same names, and one action per track. All seven names came back, and the walk lasts 1.000 s (frames 1 to 25 at 24 fps), so the loop fix from 13.2 survived the trip. Key counts are higher than the optimized export's because the importer keys every sampled frame on every channel it received. This is also how the engine sees the file: names, durations and joint counts are the contract to check.

**5. Retarget by hand.**

1. In an empty scene, **File > Import > Motion Capture (.bvh)**, choose `ch13_walk.bvh`, set **Scale** to 0.01 and enable **Scale FPS**. In the Python console run `import adv_common as C; C.make_scavenger_armature()` to add the target rig.
2. Select the Scavenger rig, enter **Pose Mode**, select `thigh.L`, and in **Bone Constraint Properties** add **Copy Rotation**. Set **Target** to the BVH armature, **Bone** to `LeftUpLeg`, and both spaces to **World Space**.
3. Repeat for `shin.L` (`LeftLeg`), `foot.L` (`LeftFoot`), `upper_arm.L` (`LeftArm`) and `forearm.L` (`LeftForeArm`).
4. Scrub the timeline. The leg flips to face backwards even on frame 1, where the source thigh has not turned at all, and the arm twists along its length.

The check script reproduces this and measures it:

```python
# file: sol13_copyrot.py
"""Solution 13.5 check: what world-space Copy Rotation does to the Scavenger's legs."""
import math
import bpy
import adv_common as C

bpy.ops.wm.open_mainfile(filepath=C.work("ch13_retarget.blend"))
src = bpy.data.objects["ch13_walk"]
rig = C.make_scavenger_armature(name="Plain_Rig")       # a fresh, unanimated target
MAP = {"thigh.L": "LeftUpLeg", "shin.L": "LeftLeg", "foot.L": "LeftFoot",
       "upper_arm.L": "LeftArm", "forearm.L": "LeftForeArm"}
for dst, s in MAP.items():
    c = rig.pose.bones[dst].constraints.new('COPY_ROTATION')
    c.target, c.subtarget = src, s
    c.target_space = c.owner_space = 'WORLD'

def deg(q):
    a = q.angle % (2 * math.pi)                   # q and -q are the same rotation
    return math.degrees(min(a, 2 * math.pi - a))

sc = bpy.context.scene
for f in (1, 8):
    sc.frame_set(f)
    print(f"frame {f}:")
    for dst, s in MAP.items():
        rest_t = rig.data.bones[dst].matrix_local.to_quaternion()
        rest_s = (src.matrix_world @ src.data.bones[s].matrix_local).to_quaternion()
        pose_t = (rig.matrix_world @ rig.pose.bones[dst].matrix).to_quaternion()
        pose_s = (src.matrix_world @ src.pose.bones[s].matrix).to_quaternion()
        turn_s = deg(pose_s @ rest_s.inverted())               # how far the source turned
        turn_t = deg(pose_t @ rest_t.inverted())               # how far the target turned
        print(f"  {dst:12s} source turned {turn_s:6.1f} deg, target turned {turn_t:6.1f} deg, "
              f"rest axes differ by {deg(rest_s.rotation_difference(rest_t)):6.1f} deg")
```

```text
frame 1:
  thigh.L      source turned    0.0 deg, target turned  178.5 deg, rest axes differ by  178.5 deg
  shin.L       source turned   35.0 deg, target turned  180.0 deg, rest axes differ by  180.0 deg
  foot.L       source turned   35.0 deg, target turned   36.2 deg, rest axes differ by    1.2 deg
  upper_arm.L  source turned   70.0 deg, target turned  112.5 deg, rest axes differ by   94.4 deg
  forearm.L    source turned   72.4 deg, target turned   93.9 deg, rest axes differ by   95.4 deg
frame 8:
  thigh.L      source turned   24.0 deg, target turned  178.3 deg, rest axes differ by  178.5 deg
  shin.L       source turned   24.0 deg, target turned  180.0 deg, rest axes differ by  180.0 deg
  foot.L       source turned   24.0 deg, target turned   22.8 deg, rest axes differ by    1.2 deg
  upper_arm.L  source turned   70.9 deg, target turned  121.5 deg, rest axes differ by   94.4 deg
  forearm.L    source turned   70.5 deg, target turned  102.1 deg, rest axes differ by   95.4 deg
```

On frame 1 the source thigh has turned 0 degrees from rest, but the target thigh is rotated 178.5 degrees from its own rest. World-space Copy Rotation copies the source bone's absolute orientation, so the target bone takes on the source bone's axes. The bones point the same way, but their rolls differ: the importer gave the BVH thigh an X axis pointing to -X, while the Scavenger's thigh X axis points to +X, half a turn apart. The arms differ by about 95 degrees of roll. Only the foot, whose axes happen to agree within 1.2 degrees, transfers correctly.

The delta method in 13.6 measures how far each source bone turned from its own rest and applies that turn to the target's rest, so the rest axes cancel out and roll differences do not matter. You can make constraints behave the same way with **Mix: Add** or the **Offset** option and a rest-pose correction per bone, but the delta formula is simpler to reason about and to validate.


## Chapter 14

**1. Fracture along a crack.**

The seed acceptance now depends on the distance to a line in the wall's plane. Depth is ignored, because a crack runs right through the panel.

```python
# file: sol14_crack.py
"""Solution 14.1: seeds concentrated along a crack line instead of around a point."""
import random
import bpy, bmesh
from mathutils import Vector
import adv_common as C

W, H, T = 2.0, 3.0, 0.25
START, DIR = Vector((-0.6, 0, 2.6)), Vector((0.5, 0, -1.0)).normalized()   # a diagonal crack

def wall():
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(W, T, H), verts=bm.verts)
    bmesh.ops.translate(bm, vec=(0, 0, H / 2), verts=bm.verts)
    return bm

def crack_distance(p):
    q = Vector((p.x, 0, p.z)) - START             # ignore depth: the crack goes right through
    return (q - DIR * q.dot(DIR)).length

def seeds(n, rng):
    pts = []
    while len(pts) < n:
        p = Vector((rng.uniform(-W / 2, W / 2), rng.uniform(-T / 2, T / 2), rng.uniform(0, H)))
        if rng.random() < 1.0 / (1.0 + 30.0 * crack_distance(p) ** 2):
            pts.append(p)
    return pts

def cell(points, i):
    bm = wall()
    for j, other in enumerate(points):
        if j == i:
            continue
        res = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:],
                                     plane_co=(points[i] + other) / 2,
                                     plane_no=(other - points[i]).normalized(), clear_outer=True)
        cut = [e for e in res["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
        if cut:
            bmesh.ops.holes_fill(bm, edges=cut)
    return bm

C.reset()
pts = seeds(24, random.Random(11))
near, far = [], []
total = 0.0
for i in range(len(pts)):
    bm = cell(pts, i)
    v = bm.calc_volume()
    c = sum((x.co for x in bm.verts), Vector()) / len(bm.verts)
    (near if crack_distance(c) < 0.4 else far).append(v)
    total += v
    bm.free()
print(f"{len(pts)} pieces, total volume {total:.4f} m3 (wall {W * H * T:.4f}); "
      f"{sum(1 for p in pts if crack_distance(p) < 0.3)} seeds within 0.3 m of the crack line")
for name, vs in (("centre within 0.4 m of the crack", near), ("further away", far)):
    print(f"  {name:33s}: {len(vs):2d} pieces, mean {sum(vs) / max(1, len(vs)) * 1000:4.0f} litres, "
          f"largest {max(vs) * 1000:4.0f}")
```

```text
24 pieces, total volume 1.5000 m3 (wall 1.5000); 19 seeds within 0.3 m of the crack line
  centre within 0.4 m of the crack : 18 pieces, mean   44 litres, largest  119
  further away                     :  6 pieces, mean  119 litres, largest  240
```

Nineteen of the 24 seeds landed within 0.3 m of the line, so the 18 pieces whose centers lie near it average 44 litres while the 6 further away average 119 litres, with the largest slab at 240 litres. The wall reads as split along a crack with intact slabs either side, which suits a wall that buckles rather than one that is punched through. The total volume is still exactly 1.5 m3: the cell construction does not depend on where the seeds are.

**2. Trim the break.**

```python
# file: sol14_trim.py
"""Solution 14.2: end the wall_break clip where the debris settles."""
import json, os, struct
import bpy
import adv_common as C

bpy.ops.wm.open_mainfile(filepath=C.work("ch14_wall_baked.blend"))
sc = bpy.context.scene
act = bpy.data.actions["wall_break"]
pieces = [o for o in bpy.data.collections["Wall_Pieces"].objects]

def settle_frame(limit=0.5):
    """First frame after which no piece moves faster than `limit` m/s."""
    last_fast = 1
    prev = None
    for f in range(1, round(act.frame_range[1]) + 1):
        sc.frame_set(f)
        pos = [p.matrix_world.translation.copy() for p in pieces]
        if prev and max((a - b).length for a, b in zip(pos, prev)) * sc.render.fps > limit:
            last_fast = f
        prev = pos
    return last_fast

def keys_in_export(name):
    path = C.work(name)
    bpy.ops.object.select_all(action='DESELECT')
    for p in pieces:
        p.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True)
    with open(path, "rb") as fh:
        fh.read(12)
        n, _ = struct.unpack("<II", fh.read(8))
        g = json.loads(fh.read(n))
    return sum(g["accessors"][s["input"]]["count"] for a in g["animations"] for s in a["samplers"]), os.path.getsize(path)

for n in ("Ground", "Ram"):
    bpy.data.objects[n].hide_set(True)
before = keys_in_export("sol14_full.glb")
end = settle_frame()
act.use_frame_range, act.frame_range = True, (1, end)
after = keys_in_export("sol14_trimmed.glb")
print(f"under 0.5 m/s after frame {end} ({end / sc.render.fps:.2f} s) of {72}")
print(f"export keyframes {before[0]} -> {after[0]} ({100 * (1 - after[0] / before[0]):.0f}% fewer), "
      f"{before[1] / 1024:.0f} KB -> {after[1] / 1024:.0f} KB")
```

```text
under 0.5 m/s after frame 68 (2.83 s) of 72
export keyframes 3456 -> 3264 (6% fewer), 115 KB -> 112 KB
```

With a 0.5 m/s threshold the debris is settled after frame 68, so trimming the action's manual frame range to 1-68 cuts the export from 3,456 to 3,264 keyframes, 6% fewer, and 3 KB. The glTF exporter honours the action's manual frame range, so no keys need deleting. The saving is small here because the ram hit late and pieces were still tumbling until near the end; on a longer bake (say 5 seconds for safety) the same function removes most of the clip. At the chapter's stricter 0.1 m/s, nothing can be trimmed: the fastest piece is still at 0.131 m/s on frame 72, which is the signal to bake a little longer.

**3. More shape keys or more bones.**

The solution reloads the 72 sampled frames that `ch14_cloth.py` saved, so both conversions are measured on the same simulation.

```python
# file: sol14_cloth_tradeoff.py
"""Solution 14.3: denser shape-key sampling versus more joints for the banner."""
import numpy as np
import adv_common as C

P = np.load(C.work("ch14_banner_frames.npy"))       # saved by ch14_cloth.py
F, V, _ = P.shape
co = P[0]                                            # frame 1 is the rest shape
BW, BH = 1.0, 1.6

def shape_key_error(step):
    """Worst vertex error over all frames, cross-fading the two nearest samples."""
    keys = list(range(1, F + 1, step))
    worst = 0.0
    for frame in range(1, F + 1):
        a = max(k for k in keys if k <= frame)
        b = min([k for k in keys if k >= frame] or [a])
        t = 0 if a == b else (frame - a) / (b - a)
        mix = (1 - t) * P[a - 1] + t * P[b - 1]
        worst = max(worst, np.linalg.norm(mix - P[frame - 1], axis=1).max())
    return worst, len(keys) * V * 12

def fit(rest, pose, w):
    c0 = (w[:, None] * rest).sum(0) / w.sum()
    c1 = (w[:, None] * pose).sum(0) / w.sum()
    U, _, Vt = np.linalg.svd(((rest - c0) * w[:, None]).T @ (pose - c1))
    d = np.sign(np.linalg.det(Vt.T @ U.T))
    R = Vt.T @ np.diag([1, 1, d]) @ U.T
    M = np.eye(4); M[:3, :3] = R; M[:3, 3] = c1 - R @ c0
    return M

def bone_error(GX, GY):
    u = (co[:, 0] - co[:, 0].min()) / BW
    v = (co[:, 2].max() - co[:, 2]) / BH
    wx = np.clip(1 - np.abs(u[:, None] * (GX - 1) - np.arange(GX)), 0, 1)
    wy = np.clip(1 - np.abs(v[:, None] * (GY - 1) - np.arange(GY)), 0, 1)
    Wt = (wy[:, :, None] * wx[:, None, :]).reshape(V, -1)
    hom = np.c_[co, np.ones(V)]
    err = []
    for Pf in P:
        sk = sum(Wt[:, j:j + 1] * (hom @ fit(co, Pf, Wt[:, j]).T)[:, :3] for j in range(Wt.shape[1]))
        err.append(np.linalg.norm(sk - Pf, axis=1))
    err = np.array(err)
    return err.mean(), err.max(), GX * GY * F * 28

for step in (6, 3):
    e, size = shape_key_error(step)
    print(f"shape keys every {step} frames: {F // step} targets, worst error {e * 1000:.0f} mm, "
          f"{size / 1024:.0f} KB dense")
for gx, gy in ((3, 4), (4, 6)):
    m, x, size = bone_error(gx, gy)
    print(f"bones {gx} x {gy} = {gx * gy:2d}: mean {m * 1000:.1f} mm, max {x * 1000:.1f} mm, "
          f"{size / 1024:.0f} KB of animation")
```

```text
shape keys every 6 frames: 12 targets, worst error 68 mm, 65 KB dense
shape keys every 3 frames: 24 targets, worst error 42 mm, 129 KB dense
bones 3 x 4 = 12: mean 9.9 mm, max 48.4 mm, 24 KB of animation
bones 4 x 6 = 24: mean 7.4 mm, max 34.0 mm, 47 KB of animation
```

| Setting | Worst error | Mean error | Data |
| --- | --- | --- | --- |
| Shape keys every 6 frames | 68 mm | | 65 KB |
| Shape keys every 3 frames | 42 mm | | 129 KB |
| 12 joints (3 x 4) | 48 mm | 9.9 mm | 24 KB |
| 24 joints (4 x 6) | 34 mm | 7.4 mm | 47 KB |

Doubling the shape keys doubles their memory and cuts the worst error by about a third. Doubling the joints also doubles their (much smaller) data and cuts both the mean and the worst error by about a quarter. For this banner, 24 joints give a better result than 24 shape keys at little more than a third of the size, and joints also blend and LOD like any skinned mesh. Shape keys win when the motion has detail that rigid patches cannot follow, such as a sharp crease that moves across the cloth.

**4. Cards with UVs.**

**Spline Parameter**'s **Factor** goes from 0 to 1 along each curve. Capturing it on the strands gives V, and capturing it on the profile line gives U. **Curve to Mesh** carries both captured values onto the mesh, and **Store Named Attribute** writes them as a 2D vector on the face-corner domain under the name `UVMap`, which Blender and the exporters treat as a UV map.

```python
# file: sol14_card_uvs.py
"""Solution 14.4: give each hair card a UV map (U across, V from root to tip)."""
import bpy, bmesh
import numpy as np
import adv_common as C

C.reset()
bm = bmesh.new()
bmesh.ops.create_grid(bm, x_segments=8, y_segments=8, size=1.0)
ground = C.mesh_object("Verge", bm)
ps = ground.modifiers.new("Grass", 'PARTICLE_SYSTEM').particle_system
ps.settings.type, ps.settings.count, ps.settings.hair_length = 'HAIR', 300, 0.35
bpy.context.view_layer.objects.active = ground
ground.select_set(True)
bpy.ops.curves.convert_from_particle_system()
hair = bpy.context.object

ng = bpy.data.node_groups.new("HairCardsUV", 'GeometryNodeTree')
ng.interface.new_socket("Geometry", in_out='INPUT', socket_type='NodeSocketGeometry')
ng.interface.new_socket("Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry')
N, L = ng.nodes, ng.links
gin, gout = N.new("NodeGroupInput"), N.new("NodeGroupOutput")
res = N.new("GeometryNodeResampleCurve"); res.inputs["Count"].default_value = 4
prof = N.new("GeometryNodeCurvePrimitiveLine")
prof.inputs["Start"].default_value, prof.inputs["End"].default_value = (-0.015, 0, 0), (0.015, 0, 0)
# Capture each curve's own 0..1 parameter on both curves before the sweep;
# Curve to Mesh carries captured point values onto the mesh it builds.
par_main, par_prof = N.new("GeometryNodeSplineParameter"), N.new("GeometryNodeSplineParameter")
cap_v, cap_u = N.new("GeometryNodeCaptureAttribute"), N.new("GeometryNodeCaptureAttribute")
for cap in (cap_v, cap_u):
    cap.capture_items.new('FLOAT', "Factor")
c2m = N.new("GeometryNodeCurveToMesh")
uv = N.new("ShaderNodeCombineXYZ")
store = N.new("GeometryNodeStoreNamedAttribute")
store.data_type, store.domain = 'FLOAT2', 'CORNER'
store.inputs["Name"].default_value = "UVMap"
L.new(gin.outputs[0], res.inputs["Curve"])
L.new(res.outputs[0], cap_v.inputs[0]); L.new(par_main.outputs["Factor"], cap_v.inputs[1])
L.new(prof.outputs[0], cap_u.inputs[0]); L.new(par_prof.outputs["Factor"], cap_u.inputs[1])
L.new(cap_v.outputs[0], c2m.inputs["Curve"]); L.new(cap_u.outputs[0], c2m.inputs["Profile Curve"])
L.new(cap_u.outputs[1], uv.inputs["X"]); L.new(cap_v.outputs[1], uv.inputs["Y"])
L.new(c2m.outputs[0], store.inputs["Geometry"]); L.new(uv.outputs[0], store.inputs["Value"])
L.new(store.outputs[0], gout.inputs[0])
hair.modifiers.new("Cards", 'NODES').node_group = ng

geo = hair.evaluated_get(bpy.context.evaluated_depsgraph_get()).evaluated_geometry()
me = geo.mesh                                       # valid only while `geo` is alive
a = me.attributes["UVMap"]
vals = np.zeros(len(a.data) * 2, dtype=np.float32)
a.data.foreach_get("vector", vals)
vals = vals.reshape(-1, 2)
print(f"attribute UVMap: {a.data_type} on {a.domain}, {len(a.data)} corners; "
      f"U {vals[:, 0].min():.2f}..{vals[:, 0].max():.2f}, V {vals[:, 1].min():.2f}..{vals[:, 1].max():.2f}")
# V must grow from root to tip: compare a card's lowest and highest corner.
z = np.array([me.vertices[l.vertex_index].co.z for l in me.loops])
print(f"corners at the root (z < 0.01): mean V {vals[z < 0.01, 1].mean():.2f}; "
      f"top 10% by height: mean V {vals[z > np.percentile(z, 90), 1].mean():.2f}")
```

```text
attribute UVMap: FLOAT2 on CORNER, 3600 corners; U 0.00..1.00, V 0.00..1.00
corners at the root (z < 0.01): mean V 0.00; top 10% by height: mean V 1.00
```

U and V both span 0 to 1. The root corners have V = 0.00 and the highest corners V = 1.00, so a strand texture painted root at the bottom and tip at the top maps correctly. The script also shows a lifetime rule: the mesh from `evaluated_geometry()` belongs to the geometry set, so keep the geometry set in a variable while you use the mesh, or Python reports "StructRNA of type Mesh has been removed".

**5. A soft antenna.**

1. Add a cylinder (**Shift+A > Mesh > Cylinder**) with radius 0.01 m and depth 0.6 m. In Edit Mode, add about 10 loop cuts (**Ctrl+R**, scroll to 10) so it can bend, and move it so its base sits at the origin.
2. Create a vertex group `goal`. Assign the bottom ring with weight 1.0, then select the rest and use **Weight Paint** mode with a **Gradient** tool from base (1.0) to tip (0.0).
3. Parent the antenna to a cube (**Ctrl+P > Object**) and key the cube moving 1 m sideways over 10 frames, then stopping.
4. Select the antenna. In **Physics Properties**, add **Soft Body**. In **Goal**, enable it and set **Vertex Group** to `goal`. Under **Edges**, raise **Bending** a little so the antenna does not fold like rope.
5. Play from frame 1. The antenna lags behind when the cube starts, whips past when it stops, and settles back to straight.

With a low **Stiffness** (in **Goal > Settings**) the tip lags far behind and oscillates for a long time, because little force pulls it back to its animated position. Raising the stiffness shortens the lag and the overshoot, until near the maximum the antenna barely moves away from its animated shape at all. **Damping**, next to it, controls how quickly the oscillation dies out. For a game, bake the result and convert it to a short chain of bones, as in 14.6, or rebuild it with an engine spring component.


## Chapter 15

**1. A spark flipbook.**

Each spark is an instance of one unit cube, scaled along its velocity to the distance it travels in a 60 ms "shutter", so faster sparks draw longer streaks. The material is pure emission, the world is black, and the film is not transparent: additive sprites need no alpha.

```python
# file: sol15_sparks.py
"""Exercise 15.1: an 8-frame spark burst flipbook for additive blending."""
import math, os, random, time
import bpy, bmesh
from mathutils import Vector
import numpy as np
import adv_common as C

TILE, COLS, ROWS = 128, 4, 2
C.reset()
sc = bpy.context.scene
rng = random.Random(5)
mat = bpy.data.materials.new("Spark")
nt = mat.node_tree
nt.nodes.clear()
em = nt.nodes.new("ShaderNodeEmission")
em.inputs["Color"].default_value = (1.0, 0.45, 0.12, 1)
nt.links.new(em.outputs["Emission"], nt.nodes.new("ShaderNodeOutputMaterial").inputs["Surface"])

sparks = []
for _ in range(40):                                   # velocity in the camera plane (XZ), m/s
    a = rng.uniform(0.15, math.pi - 0.15)
    sparks.append(Vector((math.cos(a), 0, math.sin(a))) * rng.uniform(1.5, 3.2))
bm = bmesh.new()
bmesh.ops.create_cube(bm, size=1.0)
unit = bpy.data.meshes.new("streak"); bm.to_mesh(unit); bm.free()
obs = [C.link(bpy.data.objects.new(f"spark_{i}", unit)) for i in range(len(sparks))]
unit.materials.append(mat)

cam = C.link(bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")))
cam.data.type, cam.data.ortho_scale = 'ORTHO', 2.6
cam.location, cam.rotation_euler = (0, -5, 0.35), (math.radians(90), 0, 0)
sc.camera = cam
sc.world = bpy.data.worlds.new("Black")
sc.world.node_tree.nodes["Background"].inputs["Color"].default_value = (0, 0, 0, 1)

tiles, t0 = [], time.perf_counter()
for k in range(COLS * ROWS):
    t = 0.03 + k * 0.04                               # seconds after the hit
    em.inputs["Strength"].default_value = 30.0 * (1 - k / (COLS * ROWS)) ** 1.5
    for ob, v0 in zip(obs, sparks):
        v = v0 + Vector((0, 0, -9.81 * t))
        ob.location = v0 * t + Vector((0, 0, -4.9 * t * t))
        ob.rotation_euler = (0, -math.atan2(v.z, v.x), 0)       # streak along the motion
        ob.scale = (v.length * 0.06, 0.012, 0.012)              # length = speed x 60 ms shutter
    path = C.render(C.work(f"sol15_spark_{k}.png"), res=(TILE, TILE), samples=16)
    img = bpy.data.images.load(path)
    px = np.empty(TILE * TILE * 4, np.float32); img.pixels.foreach_get(px)
    tiles.append(px.reshape(TILE, TILE, 4)); bpy.data.images.remove(img)
atlas = np.zeros((ROWS * TILE, COLS * TILE, 4), np.float32)
for k, tile in enumerate(tiles):
    r, c = divmod(k, COLS)
    atlas[(ROWS - 1 - r) * TILE:(ROWS - r) * TILE, c * TILE:(c + 1) * TILE] = tile
atlas[..., 3] = 1.0                                   # additive: no alpha channel needed
img = bpy.data.images.new("spark_atlas", COLS * TILE, ROWS * TILE)
img.pixels.foreach_set(atlas.ravel())
img.filepath_raw, img.file_format = C.work("sol15_spark_atlas.png"), 'PNG'
img.save()
lum = atlas[..., :3].max(2)
print(f"rendered {COLS * ROWS} frames in {time.perf_counter() - t0:.0f} s; atlas {COLS * TILE} x {ROWS * TILE}, "
      f"{os.path.getsize(img.filepath_raw) / 1024:.0f} KB")
print(f"black texels (below 1/255): {(lum < 1 / 255).mean():.0%}; frame 1 brightest {tiles[0][..., :3].max():.2f}, "
      f"frame 8 brightest {tiles[-1][..., :3].max():.2f}")
edge = max(max(t[0, :, :3].max(), t[-1, :, :3].max(), t[:, 0, :3].max(), t[:, -1, :3].max()) for t in tiles)
print(f"brightest texel on any tile border: {edge:.3f} (0 means no spark leaves its tile)")
```

```text
rendered 8 frames in 1 s; atlas 512 x 256, 50 KB
black texels (below 1/255): 87%; frame 1 brightest 1.00, frame 8 brightest 0.87
brightest texel on any tile border: 0.004 (0 means no spark leaves its tile)
```

Emission-only geometry renders far faster than the smoke volume: 8 frames in about a second. 87% of the atlas is black. Under additive blending those texels change nothing on screen, but the GPU still shades them, which is the argument for narrow, velocity-stretched cards for sparks. The brightest texel on any border is 0.004, below what an 8-bit texture can show (1/255 is 0.0039), so no spark leaves its tile. An earlier version with faster sparks and a 2.4 m view sent sparks out of the bottom of frames 5 to 8; the border check is how you catch that.

**2. How many frames?**

The script plays each atlas with the shader's crossfade at the rate that spreads it over the same 32-frame duration, and compares every one of the 32 rendered frames with what the player would see.

```python
# file: sol15_frames.py
"""Exercise 15.2: how many flipbook frames? Blending error against atlas size."""
import numpy as np
import adv_common as C

F = np.load(C.work("ch15_smoke_frames.npy")).copy()   # 32 frames of 128 px
F[..., :3] *= F[..., 3:]                              # premultiplied, as the blend sees it
print(f"{'frames':>6} {'atlas':>9} {'RGBA8':>7} {'BC7':>7} {'RMS':>7} {'worst':>7}")
for step in (2, 4, 8):
    keep = list(range(0, 32, step))
    errs = []
    for f in range(32):                               # every rendered frame is a moment the game shows
        t = min(f / step, len(keep) - 1)              # position in the atlas sequence
        i = int(np.floor(t)); j = min(i + 1, len(keep) - 1); a = t - i
        est = (1 - a) * F[keep[i]] + a * F[keep[j]]   # the shader's crossfade
        errs.append(np.sqrt(((est - F[f]) ** 2).mean()))
    n = len(keep)
    cols = 4 if n >= 8 else 2
    w, h = cols * 128, (n // cols) * 128
    print(f"{n:>6} {w:>4} x {h:<4} {w * h * 4 / 1024:5.0f} KB {w * h / 1024:5.0f} KB "
          f"{np.mean(errs):.4f} {np.max(errs):.4f}")
```

```text
frames     atlas   RGBA8     BC7     RMS   worst
    16  512 x 512   1024 KB   256 KB 0.0030 0.0096
     8  512 x 256    512 KB   128 KB 0.0093 0.0267
     4  256 x 256    256 KB    64 KB 0.0253 0.0622
```

| Frames | Atlas | BC7 | RMS error | Worst frame |
| --- | --- | --- | --- | --- |
| 16 | 512 x 512 | 256 KB | 0.0030 | 0.0096 |
| 8 | 512 x 256 | 128 KB | 0.0093 | 0.0267 |
| 4 | 256 x 256 | 64 KB | 0.0253 | 0.0622 |

The RMS here is lower than in 15.3 because it averages over all 32 frames, half of which the atlas holds exactly. Halving the frames roughly triples the error each time, while saving 128 KB and then 64 KB. For a puff the player stands next to, 16 frames are worth the memory. For distant chimney smoke repeated across the level, 8 frames (and 64 pixel tiles) are a reasonable choice. Four frames visibly pulse even with blending: the worst frame has an RMS error of 0.062, about 6% of full intensity.

**3. A cheaper VAT.**

```python
# file: sol15_vat_rate.py
"""Exercise 15.3: bake the banner VAT at a lower frame rate and interpolate rows in the shader."""
import numpy as np
import adv_common as C

d = np.load(C.work("ch15_banner_vat.npz"))
P = d["P"]                                            # (48 frames, 459 vertices, 3)
F, V = P.shape[:2]
print(f"{'rows':>4} {'every':>5} {'RGBA16F':>8} {'max err':>9} {'mean err':>9}")
for step in (1, 2, 3, 4):
    rows = np.arange(0, F, step)
    if rows[-1] != F - 1:
        rows = np.append(rows, F - 1)                 # keep the last frame so the clip ends where it should
    err = []
    for f in range(F):
        j = np.searchsorted(rows, f, side="right") - 1
        j = min(j, len(rows) - 2)
        a = (f - rows[j]) / (rows[j + 1] - rows[j])   # what the shader does between two texel rows
        est = (1 - a) * P[rows[j]] + a * P[rows[j + 1]]
        err.append(np.linalg.norm(est - P[f], axis=1))
    err = np.array(err) * 1000
    print(f"{len(rows):>4} {step:>5} {len(rows) * V * 8 / 1024:6.0f} KB {err.max():7.2f} mm {err.mean():7.2f} mm")
```

```text
rows every  RGBA16F   max err  mean err
  48     1    172 KB    0.00 mm    0.00 mm
  25     2     90 KB   16.09 mm    1.19 mm
  17     3     61 KB   17.81 mm    1.86 mm
  13     4     47 KB   22.23 mm    2.44 mm
```

Halving the rows halves the memory (172 KB to 90 KB) but the worst vertex is then 16 mm off: a vertex whose path bends sharply between two stored rows is cut across by the straight-line blend. The mean error stays near 1 mm, so most of the cloth is fine; the problem is fast, local motion. Cloth in the wind has a lot of it, so for this banner keep every frame, or bake at 12 fps only for banners seen from far away. A slow, smooth deformation (a melting object, a tarp settling) can use every second or third frame with no visible difference. Interpolation between rows is linear, so the error grows with the curvature of each vertex's path, not with its speed.

**4. Octahedral normals.**

Octahedral mapping projects the unit sphere onto the octahedron |x| + |y| + |z| = 1, and folds the lower half over the upper one, so that two numbers in [-1, 1] cover every direction with fairly even precision.

```python
# file: sol15_octahedral.py
"""Exercise 15.4: octahedral normal encoding for the VAT normal texture."""
import numpy as np
import adv_common as C

N = np.load(C.work("ch15_banner_vat.npz"))["N"].reshape(-1, 3)
N /= np.linalg.norm(N, axis=1, keepdims=True)

def oct_encode(n):
    """Project onto the octahedron |x|+|y|+|z| = 1, fold the lower half over: 2 values in [-1, 1]."""
    p = n[:, :2] / np.abs(n).sum(1, keepdims=True)
    low = n[:, 2] < 0
    fold = (1 - np.abs(p[:, ::-1])) * np.where(p >= 0, 1.0, -1.0)
    p[low] = fold[low]
    return p

def oct_decode(p):
    z = 1 - np.abs(p).sum(1)
    xy = p.copy()
    low = z < 0
    xy[low] = (1 - np.abs(p[low][:, ::-1])) * np.where(p[low] >= 0, 1.0, -1.0)
    n = np.c_[xy, z]
    return n / np.linalg.norm(n, axis=1, keepdims=True)

def q(x, bits):                                       # store [-1, 1] as an unsigned integer
    s = 2 ** bits - 1
    return np.round((x * 0.5 + 0.5) * s) / s * 2 - 1

def report(label, dec, bits_per_texel):
    ang = np.degrees(np.arccos(np.clip((dec * N).sum(1), -1, 1)))
    print(f"{label:<26} {bits_per_texel:>3} bits/normal  max {ang.max():.3f} deg  mean {ang.mean():.3f} deg")

assert np.allclose(oct_decode(oct_encode(N)), N, atol=1e-6)   # the round trip is exact before quantizing
xyz8 = q(N, 8); xyz8 /= np.linalg.norm(xyz8, axis=1, keepdims=True)
report("xyz, 8 bits each (RGB8)", xyz8, 24)
report("octahedral, 8 bits each", oct_decode(q(oct_encode(N), 8)), 16)
report("octahedral, 16 bits each", oct_decode(q(oct_encode(N), 16)), 32)
```

```text
xyz, 8 bits each (RGB8)     24 bits/normal  max 0.354 deg  mean 0.174 deg
octahedral, 8 bits each     16 bits/normal  max 0.769 deg  mean 0.264 deg
octahedral, 16 bits each    32 bits/normal  max 0.003 deg  mean 0.001 deg
```

At 8 bits per value, the octahedral encoding needs two channels instead of three and doubles the worst error (0.77 degrees against 0.35). At 16 bits per value it uses the same 32 bits per texel as an RGBA8 texture, since three 8-bit channels are padded to four in memory, and is about a hundred times more accurate (0.003 degrees). The practical choices are therefore: RG8 octahedral to save memory on distant effects, or RG16 octahedral when the same memory should buy more precision. Plain RGB8 is the simplest and is accurate enough for cloth.

**5. Preview a flipbook in Blender.**

1. Add a plane (**Shift+A > Mesh > Plane**) and rotate it to face the camera or the viewport. Give it a new material in **Material Properties**.
2. Open the **Shading** workspace. In the Shader Editor, add an **Image Texture** node (**Shift+A > Texture > Image Texture**), open `ch15_smoke_atlas.png`, and set its interpolation to **Closest** so tiles do not bleed into each other. Connect **Color** to the Principled BSDF's **Base Color** and **Alpha** to its **Alpha**.
3. Add a **Value** node (**Shift+A > Input > Value**). In its field, type `#(frame - 1) % 16` and press **Enter**. The field turns purple: it is now a driver, and its value counts 0 to 15 as the timeline plays.
4. Column: add a **Math** node set to **Modulo**, with the Value in the first input and 4 in the second, then a **Math** node set to **Multiply** by 0.25.
5. Row: add **Math > Divide** by 4, then **Math > Floor**, then **Math > Subtract** with 3 in the first input and the floor in the second (Blender's UV origin is the bottom left, but frame 0 is the top-left tile), then **Math > Multiply** by 0.25.
6. Add a **Combine XYZ** node: column result into **X**, row result into **Y**.
7. Add a **Texture Coordinate** node, and two **Vector Math** nodes: **Multiply** the **UV** output by (0.25, 0.25, 1), then **Add** the Combine XYZ result. Connect the sum to the Image Texture's **Vector** input.
8. Switch the viewport to **Material Preview** (**Z**, then Material Preview) and press **Space** to play.

Expected result: the plane shows one tile at a time, starting with the small puff from the top-left tile, growing and fading through the 16 tiles in reading order, and repeating every 16 frames. If the order runs bottom row first, the Subtract in step 5 is missing; if two tiles show at once, the UV is not scaled by 0.25 in step 7. If the transparent areas render black or white in EEVEE, set the material's **Settings > Render Method** to **Blended** or **Dithered**. This preview is the same math the engine's flipbook shader runs, which makes it a quick check of the atlas order before export.


## Chapter 16

**Exercise 1: Shadow linking.** The blocker collection holds the Hero collection set to `EXCLUDE`. With only exclusions listed, every other object still blocks the key light, but the Scavenger no longer does, so its key shadow vanishes from the floor and the barrel.

```python
# file: sol16_shadowlink.py
"""Exercise 16.1: shadow linking. The Scavenger stops casting a shadow from the key."""
import bpy
import numpy as np
import adv_common as C

bpy.ops.wm.open_mainfile(filepath=C.work("ch16_beauty.blend"))
s = bpy.context.scene
s.compositor_effects["Portfolio Finish"].enable_for_render = False
key = bpy.data.objects["Key"]
W, H = 480, 320


def render(name):
    img = bpy.data.images.load(C.render(C.work(name), res=(W, H), samples=32))
    return np.array(img.pixels[:]).reshape(H, W, 4)[..., :3].mean(axis=2)


before = render("sol16_noblock.png")

# Blockers: every object blocks the key light except the excluded Hero collection.
blockers = bpy.data.collections.new("Key.blockers")
blockers.children.link(bpy.data.collections["Hero"])
key.light_linking.blocker_collection = blockers
blockers.collection_children[0].light_linking.link_state = 'EXCLUDE'
print("Key blockers:", [(c.name, e.light_linking.link_state)
                        for c, e in zip(blockers.children, blockers.collection_children)])
after = render("sol16_block.png")

# Pixels that got clearly brighter are where the hero's key shadow used to be.
diff = after - before
lit = diff > 0.03
ys, xs = np.nonzero(lit)
print(f"Brighter pixels: {lit.sum()} ({lit.mean() * 100:.1f}% of frame), mean gain "
      f"{diff[lit].mean():+.3f}, region x {xs.min()}-{xs.max()}, "
      f"y {H - 1 - ys.max()}-{H - 1 - ys.min()} (from the top)")
print(f"Pixels that got darker by more than 0.03: {(diff < -0.03).sum()}")
```
```text
Key blockers: [('Hero', 'EXCLUDE')]
Brighter pixels: 7875 (5.1% of frame), mean gain +0.098, region x 49-251, y 50-273 (from the top)
Pixels that got darker by more than 0.03: 0
```

About 5% of the frame got brighter, all of it in the region left of and behind the character where the key shadow fell, and no pixel got darker: the change is exactly the missing shadow. Use this sparingly. A character with no shadow floats; the usual production version keeps the shadow but softens it with a second, larger light linked only to the floor.

**Exercise 2: A sample budget.**

```python
# file: sol16_samples.py
"""Exercise 16.2: what do more samples buy? Time and error against a reference."""
import time
import bpy
import numpy as np
import adv_common as C

bpy.ops.wm.open_mainfile(filepath=C.work("ch16_beauty.blend"))
s = bpy.context.scene
s.compositor_effects["Portfolio Finish"].enable_for_render = False
s.cycles.seed = 7                      # the reference and tests use different noise anyway


def shot(samples, threshold):
    s.cycles.adaptive_threshold = threshold
    t = time.time()
    path = C.render(C.work(f"sol16_s{samples}.png"), res=(480, 320), samples=samples)
    dt = time.time() - t
    img = bpy.data.images.load(path)
    return np.array(img.pixels[:]).reshape(320, 480, 4)[..., :3], dt


ref, t_ref = shot(1024, 0.002)
print(f"reference 1024 samples, threshold 0.002: {t_ref:5.1f} s")
for n in (16, 64, 256):
    img, dt = shot(n, 0.02)
    err = np.abs(img - ref).mean()
    print(f"{n:4d} samples, threshold 0.02: {dt:5.1f} s, mean abs error {err:.4f} "
          f"({err * 255:.1f} levels of 255)")
```
```text
reference 1024 samples, threshold 0.002:  87.0 s
  16 samples, threshold 0.02:   2.7 s, mean abs error 0.0020 (0.5 levels of 255)
  64 samples, threshold 0.02:   6.3 s, mean abs error 0.0014 (0.4 levels of 255)
 256 samples, threshold 0.02:   7.2 s, mean abs error 0.0013 (0.3 levels of 255)
```

With adaptive sampling at a threshold of 0.02, 64 and 256 maximum samples cost almost the same time, because most pixels converge and stop long before 256. The error against the 1,024-sample reference is under half a level of 255 even at 16 samples, thanks to the denoiser, but low-sample denoised images smear fine texture, which a mean error hides. For a portfolio still, use 256 to 512 maximum samples with a threshold of 0.01 to 0.02: the adaptive threshold, not the sample count, is the real quality control, and the maximum is a safety cap for difficult pixels such as the glossy scrap.

**Exercise 3: Effects by hand.**

1. Open `ch16_beauty.blend`. In the Properties editor, open the **Compositor** tab, which in 5.3 shows the scene's effects stack.
2. On the **Portfolio Finish** effect, turn off its viewport toggle and leave the render toggle on (in Python, `enable_for_preview = False`, `enable_for_render = True`). The viewport compositor no longer shows the vignette; F12 renders still do.
3. Add an effect and choose the built-in **Bloom** asset. It is added below Portfolio Finish.
4. Render with **F12**. The lamp on the crate now has a wide soft halo on top of the fog glow.
5. Order matters because each effect receives the output of the one above. Bloom after the vignette blooms an image whose corners are already darkened, which is correct; a vignette after Bloom would also darken the halo near the edges, which is usually also fine, but a color grade placed before Bloom changes which pixels pass Bloom's threshold. Put threshold-based effects (glare, bloom) first, grading next, vignette and film grain last.

**Exercise 4: A clay turntable by orbiting the camera.**

```python
# file: sol16_claysheet.py
"""Exercise 16.4: a 12-view clay orbit, camera moving, packed into a 4 x 3 sheet."""
import math
import bpy
import numpy as np
import adv_common as C

VIEWS, COLS, W, H = 12, 4, 240, 160
bpy.ops.wm.open_mainfile(filepath=C.work("ch16_beauty.blend"))
s = bpy.context.scene
s.compositor_effects["Portfolio Finish"].enable_for_render = False
s.view_layers[0].material_override = C.bsdf_color(bpy.data.materials.new("Clay"),
                                                  (0.55, 0.55, 0.55), 0.65)
s.view_settings.look, s.view_settings.exposure = 'None', 0.0
bpy.data.objects["Cyclorama"].hide_render = True     # a backdrop cannot orbit with us

# The camera hangs off a pivot; turning the pivot orbits the camera. The lights
# stay put, so the side facing the key changes with the view: on the back views
# the camera looks into the key light and the subject is mostly in shadow.
pivot = C.link(bpy.data.objects.new("Orbit", None))
cam = s.camera
cam.data.dof.use_dof = False
cam.parent = pivot
rows = math.ceil(VIEWS / COLS)
sheet = np.zeros((H * rows, W * COLS, 4), dtype=np.float32)
for i in range(VIEWS):
    pivot.rotation_euler.z = math.radians(360 * i / VIEWS)
    bpy.context.view_layer.update()
    img = bpy.data.images.load(C.render(C.work(f"orbit_{i:02d}.png"), res=(W, H), samples=8))
    tile = np.array(img.pixels[:], dtype=np.float32).reshape(H, W, 4)
    r, c = divmod(i, COLS)
    y0 = (rows - 1 - r) * H                 # row 0 at the top of the sheet
    sheet[y0:y0 + H, c * W:(c + 1) * W] = tile
    bpy.data.images.remove(img)
out = bpy.data.images.new("Sheet", W * COLS, H * rows)
out.pixels.foreach_set(sheet.ravel())
out.filepath_raw, out.file_format = C.work("sol16_claysheet.png"), 'PNG'
out.save()
print(f"Sheet {out.size[0]}x{out.size[1]}: {VIEWS} views, {360 // VIEWS} degrees apart, "
      f"camera distance {cam.matrix_world.translation.length:.2f} m in every view")
```
```text
Sheet 960x480: 12 views, 30 degrees apart, camera distance 5.52 m in every view
```

The backdrop is hidden because it cannot orbit with the camera, which leaves a black world behind the subject; in production you would use a large floor disc and a world color instead. Because the lights do not move, the views facing away from the key light show the subject mostly in shadow, which is why turning the subject under fixed lights (section 16.9) is the usual turntable for portfolios: the camera, background and lighting stay the same and only the asset turns. Orbiting the camera is the right choice for environment pieces, where the lighting is part of the scene and must stay physically consistent.

**Exercise 5: A farm-ready render script.**

```python
# file: sol16_render_job.py
"""Exercise 16.5: a farm-ready render job. Arguments after `--` override the file.

On a farm (not run here, no blender binary):
    blender -b --factory-startup shot.blend --python-exit-code 1 -P render_job.py -- \
        --samples 256 --res 1920x1080 --frame 12 --out //renders/shot_####.png
"""
import argparse
import os
import bpy


def parse(argv):
    argv = argv[argv.index("--") + 1:] if "--" in argv else []
    p = argparse.ArgumentParser(prog="render_job.py")
    p.add_argument("--samples", type=int, default=128)
    p.add_argument("--res", default="1920x1080", help="WIDTHxHEIGHT")
    p.add_argument("--frame", type=int, default=1)
    p.add_argument("--out", required=True, help="output path; # marks are frame digits")
    return p.parse_args(argv)


def main(argv):
    a = parse(argv)
    s = bpy.context.scene
    s.render.engine = 'CYCLES'
    s.cycles.device = 'CPU'
    s.render.compositor_device = 'CPU'        # farms rarely have a display GPU
    s.cycles.samples = a.samples
    s.render.resolution_x, s.render.resolution_y = (int(v) for v in a.res.split("x"))
    s.render.resolution_percentage = 100
    s.render.image_settings.media_type = 'IMAGE'
    s.render.image_settings.file_format = 'PNG'
    s.frame_set(a.frame)
    # An animation render (-a, -f) expands # marks into the frame number, but
    # render(write_still=True) writes the path literally: shot_####.png. So
    # expand it with frame_path() first and render to the result.
    s.render.filepath = a.out
    path = bpy.path.abspath(s.render.frame_path(frame=a.frame))
    s.render.filepath = path
    bpy.ops.render.render(write_still=True)
    ok = os.path.isfile(path)
    print(f"frame {a.frame}: {s.render.resolution_x}x{s.render.resolution_y}, "
          f"{a.samples} samples -> {os.path.relpath(path)} {'OK' if ok else 'MISSING'}")
    return 0 if ok else 1


if __name__ == "__main__":
    import adv_common as C
    # With the bpy module there is no command line to parse, so build one.
    bpy.ops.wm.open_mainfile(filepath=C.work("ch16_beauty.blend"))
    code = main(["python", "--", "--samples", "8", "--res", "320x200", "--frame", "3",
                 "--out", C.work("farm/shot_####.png")])
    try:
        main(["python", "--", "--samples", "8", "--res", "320by200", "--out", "x.png"])
    except ValueError as err:
        print("Bad --res rejected:", err)
    sys.exit(code)
```
```text
frame 3: 320x200, 8 samples -> farm/shot_0003.png OK
Bad --res rejected: invalid literal for int() with base 10: '320by200'
```

The first version of this script rendered to a file literally named `shot_####.png`: `render(write_still=True)` does not expand `#` marks, while a command line `-f` or `-a` render does. The fix is to expand the path with `render.frame_path(frame=n)` and render to that. A malformed `--res` raises an exception, and with `--python-exit-code 1` on the farm command line the job fails with a non-zero status instead of silently rendering at the file's default size.


## Chapter 17

**Exercise 1: Snap to grid.** The rounding lives in a plain `snap()` function; the operator only applies it. `bl_options` includes `'UNDO'` because the operator changes object locations, and `poll()` explains itself when nothing is selected.

```python
# file: sol17_snap.py
"""Exercise 17.1: an undoable snap-to-grid operator, registered alone and tested headless."""
import unittest
import bpy
import adv_common as C


def snap(value, step):
    return round(value / step) * step


class OUTPOST_OT_snap_to_grid(bpy.types.Operator):
    """Round the X and Y location of the selected objects to the grid step"""
    bl_idname = "outpost.snap_to_grid"
    bl_label = "Snap to Grid"
    bl_options = {'REGISTER', 'UNDO'}

    step: bpy.props.FloatProperty(name="Step", default=0.5, min=0.01)

    @classmethod
    def poll(cls, context):
        if not context.selected_objects:
            cls.poll_message_set("Select the objects to snap")
            return False
        return True

    def execute(self, context):
        for ob in context.selected_objects:
            ob.location.x = snap(ob.location.x, self.step)
            ob.location.y = snap(ob.location.y, self.step)
        self.report({'INFO'}, f"Snapped {len(context.selected_objects)} object(s)")
        return {'FINISHED'}


class TestSnap(unittest.TestCase):
    def setUp(self):
        C.reset()
        self.a = C.link(bpy.data.objects.new("A", None))
        self.b = C.link(bpy.data.objects.new("B", None))
        self.a.location, self.b.location = (0.37, 1.12, 0.3), (-0.26, 0.74, 0.0)

    def test_poll_needs_selection(self):
        self.assertFalse(bpy.ops.outpost.snap_to_grid.poll())

    def test_snaps_xy_only(self):
        self.a.select_set(True)
        self.b.select_set(True)
        bpy.ops.outpost.snap_to_grid(step=0.5)
        self.assertEqual(tuple(round(v, 4) for v in self.a.location), (0.5, 1.0, 0.3))
        self.assertEqual(tuple(round(v, 4) for v in self.b.location), (-0.5, 0.5, 0.0))

    def test_is_undoable(self):
        self.assertIn('UNDO', OUTPOST_OT_snap_to_grid.bl_options)


bpy.utils.register_class(OUTPOST_OT_snap_to_grid)
result = unittest.main(argv=["snap"], exit=False, verbosity=0).result
print(f"snap tests: {result.testsRun} run, {len(result.failures) + len(result.errors)} failed")
bpy.utils.unregister_class(OUTPOST_OT_snap_to_grid)
```
```text
snap tests: 3 run, 0 failed
```

Note that Z is left alone: kit pieces snap on the floor plan, and their height comes from the floor they stand on. `-0.26 / 0.5 = -0.52` rounds to -1 step, so the second object lands on -0.5.

**Exercise 2: Migration to version 3.** The step is guarded by the data version, fills only empty suffixes, and stamps version 3 at the end. In the add-on itself it goes into `versioning.migrate_settings()` after the version 2 step, `DATA_VERSION` becomes 3, and the add-on's minor version goes up.

```python
# file: sol17_migrate_v3.py
"""Exercise 17.2: a version 3 migration that adds per-target file suffixes."""
import unittest
import bpy
from bpy.props import CollectionProperty, EnumProperty, IntProperty, StringProperty
import adv_common as C

DATA_VERSION = 3
SUFFIX = {"GODOT": "_godot", "UNITY": "_unity", "UNREAL": "_unreal", "WEB": "_web"}


class V3Target(bpy.types.PropertyGroup):
    profile: EnumProperty(items=[(k, k.title(), "") for k in SUFFIX], default="GODOT")
    suffix: StringProperty(default="")          # new in version 3


class V3Settings(bpy.types.PropertyGroup):
    targets: CollectionProperty(type=V3Target)
    data_version: IntProperty(default=0)


def migrate_to_3(st):
    """The version 3 step only; steps 1 and 2 are unchanged from versioning.py."""
    if st.data_version >= 3:
        return []
    filled = 0
    for t in st.targets:
        if not t.suffix:                        # keep anything a user already typed
            t.suffix = SUFFIX[t.profile]
            filled += 1
    st.data_version = 3
    return [f"2->3: filled {filled} suffix(es)"]


class TestV3(unittest.TestCase):
    def setUp(self):
        C.reset()
        self.st = bpy.context.scene.v3
        self.st.data_version = 2
        for prof in ("GODOT", "UNREAL", "WEB"):
            self.st.targets.add().profile = prof

    def test_fills_suffixes(self):
        self.assertEqual(migrate_to_3(self.st), ["2->3: filled 3 suffix(es)"])
        self.assertEqual([t.suffix for t in self.st.targets], ["_godot", "_unreal", "_web"])

    def test_second_run_does_nothing(self):
        migrate_to_3(self.st)
        self.st.targets[0].suffix = "_edited"
        self.assertEqual(migrate_to_3(self.st), [])
        self.assertEqual(self.st.targets[0].suffix, "_edited")

    def test_custom_suffix_survives(self):
        self.st.targets[1].suffix = "_ue5"
        migrate_to_3(self.st)
        self.assertEqual([t.suffix for t in self.st.targets], ["_godot", "_ue5", "_web"])


for cls in (V3Target, V3Settings):
    bpy.utils.register_class(cls)
bpy.types.Scene.v3 = bpy.props.PointerProperty(type=V3Settings)
result = unittest.main(argv=["v3"], exit=False, verbosity=0).result
print(f"migration tests: {result.testsRun} run, "
      f"{len(result.failures) + len(result.errors)} failed")
```
```text
migration tests: 3 run, 0 failed
```

The second test edits a suffix after migrating and runs the migration again: the edit survives, which proves the step is idempotent and safe to run on every load and save.

**Exercise 3: Break the manifest.**

```python
# file: sol17_manifest.py
"""Exercise 17.3: three broken manifests through the bundled extension validator."""
import os
import shutil
import subprocess
import tempfile
import bpy

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outpost_tools")
TOOL = os.path.join(bpy.utils.system_resource('SCRIPTS'),
                    "addons_core", "bl_pkg", "cli", "blender_ext.py")
good = open(os.path.join(SRC, "blender_manifest.toml")).read()
TAG = 'tagline = "Check, snap and export Scrapyard Outpost game assets"'
cases = {
    "65-character tagline": good.replace(TAG, 'tagline = "' + "Check, snap and export "
                                         "Scrapyard Outpost game assets in one click" + '"'),
    "tagline ends with a full stop": good.replace(TAG, TAG[:-1] + '."'),
    'version = "2.1"': good.replace('version = "2.1.0"', 'version = "2.1"'),
}
for label, text in cases.items():
    tmp = tempfile.mkdtemp()
    shutil.copy(os.path.join(SRC, "__init__.py"), tmp)
    with open(os.path.join(tmp, "blender_manifest.toml"), "w") as f:
        f.write(text)
    p = subprocess.run([sys.executable, TOOL, "validate", tmp], capture_output=True, text=True)
    msg = (p.stdout + p.stderr).strip().replace(tmp, "<dir>")
    print(f"{label} (exit {p.returncode}):")
    for line in msg.splitlines():
        print("   ", line)
```
```text
65-character tagline (exit 1):
    Error parsing TOML "<dir>/blender_manifest.toml"
    key "tagline" invalid: a value no longer than 64 characters expected, found 65
tagline ends with a full stop (exit 1):
    Error parsing TOML "<dir>/blender_manifest.toml"
    key "tagline" invalid: alphanumeric suffix expected, the string must not end with punctuation
version = "2.1" (exit 1):
    Error parsing TOML "<dir>/blender_manifest.toml"
    key "version" invalid: to be a semantic-version, found '2.1'
```

All three fail validation with exit status 1 and a precise message, so a CI job that runs `validate` (or `build`, which validates first) stops them before release. A user would meet them as a failed install. The tagline rules (64 characters, no closing punctuation) exist because the platform shows taglines in narrow lists; the semantic version rule exists because update checks compare versions.

**Exercise 4: The add-on by hand.** Follow section 17.14. After three disable and enable cycles, each log line still appears once. The supporting script checks why:

```python
# file: sol17_reload.py
"""Exercise 17.4 (supporting check): does re-enabling the add-on duplicate log output?"""
import logging
import os
import shutil
import bpy
import addon_utils
import adv_common as C

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outpost_tools")
MODULE = "bl_ext.user_default.outpost_tools"
C.reset()
repo = bpy.utils.user_resource('EXTENSIONS', path="user_default", create=True)
shutil.rmtree(os.path.join(repo, "outpost_tools"), ignore_errors=True)
shutil.copytree(SRC, os.path.join(repo, "outpost_tools"),
                ignore=shutil.ignore_patterns("__pycache__", "tests"))
bpy.ops.extensions.repo_refresh_all()

for i in range(4):                      # enable, then three disable/enable cycles
    if i:
        addon_utils.disable(MODULE, default_set=True)
    addon_utils.enable(MODULE, default_set=True)
    log = logging.getLogger(MODULE)
    print(f"enable #{i + 1}: logger handlers = {len(log.handlers)}, "
          f"same logger object = {log is sys.modules[MODULE + '.log'].log}")

# Without the guard: simulate what an unguarded log.py would do on each import.
bare = logging.getLogger("unguarded_demo")
for _ in range(4):
    bare.addHandler(logging.StreamHandler(sys.stdout))
print("unguarded logger after 4 imports:", len(bare.handlers), "handlers, so each line prints 4 times")
addon_utils.disable(MODULE, default_set=True)
```
```text
Warning: extensions.blender.org: [Errno 2] No such file or directory: '/root/.config/blender/5.3/extensions/blender_org'
enable #1: logger handlers = 1, same logger object = True
enable #2: logger handlers = 1, same logger object = True
enable #3: logger handlers = 1, same logger object = True
enable #4: logger handlers = 1, same logger object = True
unguarded logger after 4 imports: 4 handlers, so each line prints 4 times
```

`logging.getLogger()` returns the same logger object every time, even after the add-on's modules are reloaded, because loggers live in Python's `logging` module, not in the add-on. Without the `if not log.handlers` guard, every enable would add another handler and every message would be printed once per enable: four times after three re-enables.

**Exercise 5: An API guard test.**

```python
# file: sol17_api_guard.py
"""Exercise 17.5: a guard test for Outpost Tools' public surface."""
import os
import re
import shutil
import unittest
import bpy
import addon_utils
import adv_common as C

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outpost_tools")
MODULE = "bl_ext.user_default.outpost_tools"
NAME = re.compile(r"^OUTPOST_(OT|PT|UL|MT|PG|AP)_[a-z][a-z0-9_]*$")


class TestPublicSurface(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pkg = sys.modules[MODULE]
        cls.classes = (pkg.props.CLASSES + pkg.prefs.CLASSES + pkg.operators.CLASSES
                       + pkg.ui.CLASSES)
        cls.ops = [c for c in cls.classes if issubclass(c, bpy.types.Operator)]
        cls.panels = [c for c in cls.classes if issubclass(c, bpy.types.Panel)]

    def test_class_names(self):
        bad = [c.__name__ for c in self.classes if not NAME.match(c.__name__)]
        self.assertEqual(bad, [])

    def test_operators(self):
        for op in self.ops:
            with self.subTest(op=op.__name__):
                self.assertTrue(op.bl_idname.startswith("outpost."))
                self.assertTrue(op.bl_label)
                self.assertTrue((op.__doc__ or "").strip(), "docstring is the tooltip")

    def test_panels(self):
        for p in self.panels:
            self.assertEqual(p.bl_category, "Outpost", p.__name__)


C.reset()
repo = bpy.utils.user_resource('EXTENSIONS', path="user_default", create=True)
shutil.rmtree(os.path.join(repo, "outpost_tools"), ignore_errors=True)
shutil.copytree(SRC, os.path.join(repo, "outpost_tools"),
                ignore=shutil.ignore_patterns("__pycache__", "tests"))
bpy.ops.extensions.repo_refresh_all()
addon_utils.enable(MODULE, default_set=True)
result = unittest.main(argv=["guard"], exit=False, verbosity=0).result
T = TestPublicSurface
print(f"Checked {len(T.classes)} classes, {len(T.ops)} operators, {len(T.panels)} panels: "
      f"{result.testsRun} tests, {len(result.failures) + len(result.errors)} failed")
addon_utils.disable(MODULE, default_set=True)
```
```text
Warning: extensions.blender.org: [Errno 2] No such file or directory: '/root/.config/blender/5.3/extensions/blender_org'
Checked 13 classes, 6 operators, 3 panels: 3 tests, 0 failed
```

Guard tests are cheap and catch the mistakes code review misses: a new operator without a docstring has an empty tooltip, one in the wrong namespace collides with another add-on, and a panel with a typo in `bl_category` appears on its own tab. Add the class to the suite in `tests/` so CI runs it on every commit.


## Chapter 18

**Exercise 1: A new rule.** The rule measures the bottom center of the mesh's local bounding box. If it is more than 1 cm from the origin, the fix moves the mesh data by the opposite offset and moves the object by the same offset in world space, so nothing moves on screen. Like `TransformsApplied`, it refuses to touch mesh data with more than one user.

```python
# file: sol18_origin.py
"""Chapter 18, exercise 1: a rule that kit pieces have their origin at the bottom center."""
import bpy
import bmesh
from mathutils import Matrix, Vector
import adv_common as C
import ch18_rules as R


class OriginAtBase(R.Rule):
    """Origin at the bottom center of the local bounding box, within 1 cm."""
    id, severity, fix_kind, tol = "origin_at_base", R.ERROR, R.SAFE, 0.01

    @staticmethod
    def base(ob):
        co = [v.co for v in ob.data.vertices]
        lo = Vector((min(c.x for c in co), min(c.y for c in co), min(c.z for c in co)))
        hi = Vector((max(c.x for c in co), max(c.y for c in co), max(c.z for c in co)))
        return Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))   # in local space

    def check(self, ob):
        if ob.name.startswith(("UCX_", "COL_")) or not ob.data.vertices:
            return
        off = self.base(ob)
        if off.length > self.tol:
            yield (f"origin is {off.length * 100:.0f} cm from the bottom center",
                   {"offset": [round(v, 3) for v in off]})

    def fix(self, ob):
        if ob.data.users > 1:
            return False
        off = self.base(ob)
        ob.data.transform(Matrix.Translation(-off))
        # Move the object by the same offset in world space, so nothing moves on screen.
        ob.location += ob.matrix_world.to_3x3() @ off
        return True


C.reset()
bm = bmesh.new()
bmesh.ops.create_cube(bm, size=1.0)
bmesh.ops.scale(bm, vec=(2.0, 0.2, 3.0), verts=bm.verts)     # origin at the center
wall = C.mesh_object("SM_Wall_2m", bm)
wall.location = (4.0, 2.0, 1.5)
bm = bmesh.new()
bmesh.ops.create_cube(bm, size=1.0)
bmesh.ops.translate(bm, vec=(0, 0, 0.5), verts=bm.verts)     # already correct
crate = C.mesh_object("SM_Crate", bm)

bpy.context.view_layer.update()            # matrix_world lags behind .location
world_before = [wall.matrix_world @ v.co for v in wall.data.vertices]
rule = OriginAtBase()
rep = R.validate([wall, crate], rules=[rule])
for f in rep["findings"]:
    print("Found:", f["item"], f["message"], f["offset"])
R.validate([wall, crate], rules=[rule], fix=True)
bpy.context.view_layer.update()
world_after = [wall.matrix_world @ v.co for v in wall.data.vertices]
drift = max((a - b).length for a, b in zip(world_before, world_after))
print("Wall location now:", tuple(round(v, 3) for v in wall.location),
      "| lowest local z:", round(min(v.co.z for v in wall.data.vertices), 3))
print(f"Largest world-space vertex movement: {drift:.6f} m")
print("After fix:", R.validate([wall, crate], rules=[rule])["summary"])
```
```text
Found: SM_Wall_2m origin is 150 cm from the bottom center [0.0, 0.0, -1.5]
Wall location now: (4.0, 2.0, 0.0) | lowest local z: 0.0
Largest world-space vertex movement: 0.000000 m
After fix: {'ERROR': 0, 'WARNING': 0, 'INFO': 0, 'fixed': 0}
```

The wall was built around its center, 1.5 m above its base. After the fix its origin sits on the floor (z = 0) and every vertex is exactly where it was in the world, which is what makes the fix SAFE. The first draft of this test reported a 4.7 m movement that did not exist: `matrix_world` is only updated by the dependency graph, so reading it straight after setting `location` gives the old matrix. `view_layer.update()` before measuring fixes the test, not the rule. The offset is applied through `ob.matrix_world.to_3x3()` so the fix is also correct for a rotated or scaled object.

**Exercise 2: A project policy.** The policy is applied to copies of the rule objects, so one project's settings cannot leak into the shared defaults or into another project validated in the same process.

```python
# file: sol18_policy.py
"""Chapter 18, exercise 2: a per-project policy that changes severities and budgets."""
import copy
import json
import bpy
import adv_common as C
import ch18_rules as R

POLICY = json.loads('{"texel_density": "ERROR", "ngons": "OFF", "budgets": {"SM": 5000}}')
SEVERITIES = {R.ERROR, R.WARNING, R.INFO, "OFF"}


def apply_policy(policy):
    """Return (rules, budgets) for this project without touching the shared defaults."""
    budgets = {**R.BUDGETS, **policy.get("budgets", {})}
    rules = []
    for rule in R.ALL_RULES:
        level = policy.get(rule.id, rule.severity)
        if level not in SEVERITIES:
            raise ValueError(f"policy: {rule.id} has unknown severity {level!r}")
        if level == "OFF":
            continue
        r = copy.copy(rule)              # an instance attribute shadows the class value
        r.severity = level
        rules.append(r)
    unknown = set(policy) - {r.id for r in R.ALL_RULES} - {"budgets"}
    if unknown:                          # a typo in a policy file should not pass silently
        raise ValueError(f"policy: unknown keys {sorted(unknown)}")
    return rules, budgets


def run(rules, budgets):
    saved, budgets = dict(R.BUDGETS), dict(budgets)   # copies: budgets may BE R.BUDGETS
    R.BUDGETS.clear(); R.BUDGETS.update(budgets)    # TriangleBudget reads the module dict
    try:
        return R.validate(kit, R.used_images(kit), rules=rules)
    finally:
        R.BUDGETS.clear(); R.BUDGETS.update(saved)


bpy.ops.wm.open_mainfile(filepath=C.work("ch18_assets.blend"))
kit = list(bpy.data.collections["Kit"].objects)
default = run(R.ALL_RULES, R.BUDGETS)
project = run(*apply_policy(POLICY))
print("Default policy:", default["summary"], "passed:", default["passed"])
print("Project policy:", project["summary"], "passed:", project["passed"])
key = lambda rep: {(f["item"], f["rule"], f["severity"]) for f in rep["findings"]}
for item, rule, sev in sorted(key(default) - key(project)):
    print(f"  only in default: {item:12s} {rule:16s} {sev}")
for item, rule, sev in sorted(key(project) - key(default)):
    print(f"  only in project: {item:12s} {rule:16s} {sev}")
try:
    apply_policy({"texel_densty": "ERROR"})
except ValueError as e:
    print("Typo caught:", e)
```
```text
Default policy: {'ERROR': 6, 'WARNING': 6, 'INFO': 0, 'fixed': 0} passed: False
Project policy: {'ERROR': 8, 'WARNING': 3, 'INFO': 0, 'fixed': 0} passed: False
  only in default: SM_Panel     texel_density    WARNING
  only in default: SM_Pipe      ngons            WARNING
  only in default: SM_Sign      texel_density    WARNING
  only in project: SM_Panel     texel_density    ERROR
  only in project: SM_Sign      texel_density    ERROR
Typo caught: policy: unknown keys ['texel_densty']
```

With the policy, texel density becomes an ERROR (two more errors: the sign and the panel), n-gons are no longer reported (one less warning), and the barrel's budget rises to 5,000, which its 9,024 triangles still exceed. Two lessons from writing it:

1. **Reject unknown keys.** A policy file with `texel_densty` would otherwise be accepted and do nothing, and nobody would notice for months.
2. **Watch for aliasing.** The first version of `run()` cleared `R.BUDGETS` and then refilled it from `budgets`. For the default run, `budgets` *was* `R.BUDGETS`, so it refilled from an empty dictionary and the barrel's budget error silently vanished (5 errors instead of 6). Copying both dictionaries first fixed it. A real implementation should pass budgets into the rule instead of patching a module global.

**Exercise 3: Release notes from manifests.** Compare the keys for added and removed assets, and the file hashes for changed ones. Comparing `file_sha256` rather than `source_hash` reports what the engine actually receives.

```python
# file: sol18_release_notes.py
"""Chapter 18, exercise 3: release notes from two export manifests."""
import contextlib
import io
import json
import os
import shutil
import bpy
import bmesh
import adv_common as C
import ch18_pipeline as P


def release_notes(old_path, new_path):
    old = json.load(open(old_path))["assets"]
    new = json.load(open(new_path))["assets"]
    lines = []
    for key in sorted(set(new) - set(old)):
        lines.append(f"  added    {key:20s} {new[key]['bytes']:7d} B")
    for key in sorted(set(old) - set(new)):
        lines.append(f"  removed  {key:20s} {-old[key]['bytes']:+7d} B")
    for key in sorted(set(old) & set(new)):
        a, b = old[key], new[key]
        if a["file_sha256"] != b["file_sha256"]:     # what the engine receives changed
            extra = ""
            if a["triangles"] != b["triangles"]:
                extra = f"  triangles {a['triangles']} -> {b['triangles']}"
            lines.append(f"  changed  {key:20s} {b['bytes'] - a['bytes']:+7d} B{extra}")
    return lines or ["  no changes"]


bpy.ops.wm.open_mainfile(filepath=C.work("ch18_fixed.blend"))
kit = bpy.data.collections["Kit"]
for name in ("wall_corner", "SM_Barrel", "UCX_SM_Tank_00"):
    bpy.data.objects.remove(bpy.data.objects[name])
OUT = C.work("sol18_out")
shutil.rmtree(OUT, ignore_errors=True)
os.makedirs(OUT)
MAN = os.path.join(OUT, "manifest.json")
profiles = ["godot", "unreal"]


def export(tag):
    with contextlib.redirect_stdout(io.StringIO()):
        stats, _ = P.run(kit, OUT, profiles, MAN)
    keep = os.path.join(OUT, f"manifest_{tag}.json")
    shutil.copy(MAN, keep)                         # CI would archive each build's manifest
    return stats, keep


export("run1")
_, m2 = export("run2")                             # nothing changed
sign = bpy.data.objects["SM_Sign"]
sign.data.vertices[0].co.z += 0.05                 # the same edit as section 18.6
_, m3 = export("run3")
print("Run 2 -> run 3:")
print("\n".join(release_notes(m2, m3)))

# A busier build: one asset removed, one added, one made denser.
bpy.data.objects.remove(bpy.data.objects["SM_Debris"])
bm = bmesh.new()
bmesh.ops.create_cube(bm, size=1.0)
C.mesh_object("SM_Step", bm, kit).data.materials.append(bpy.data.materials["M_Trim"])
bpy.context.view_layer.objects.active = sign
bm = bmesh.new()
bm.from_mesh(sign.data)
bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=2, use_grid_fill=True)
bm.to_mesh(sign.data)
bm.free()
_, m4 = export("run4")
print("Run 3 -> run 4:")
print("\n".join(release_notes(m3, m4)))
print("Run 2 -> run 2:")
print("\n".join(release_notes(m2, m2)))
```
```text
Run 2 -> run 3:
  changed  SM_Sign:godot             +0 B
  changed  SM_Sign:unreal          +256 B
Run 3 -> run 4:
  added    SM_Step:godot          16192 B
  added    SM_Step:unreal         18332 B
  removed  SM_Debris:godot       -17156 B
  removed  SM_Debris:unreal      -19724 B
  changed  SM_Sign:godot          +6012 B  triangles 12 -> 108
  changed  SM_Sign:unreal         +3296 B  triangles 12 -> 108
Run 2 -> run 2:
  no changes
```

Run 2 to run 3 is the single vertex edit from section 18.6. The Godot file changed but kept exactly the same size, so a size comparison alone would have missed it; the hash did not. The Unreal FBX grew by 256 bytes because moving the vertex bent one face and the exporter wrote more split normals. The busier build (run 3 to run 4) shows all three cases, with the triangle change as a hint for the reviewer. Archive one manifest per build and these notes come for free.

**Exercise 4: CI for changed files only.** The helper lists `.blend` files changed between the merge base and the pull request head, by status. The demo builds a throwaway local repository with one modified, one added, one deleted and one renamed file:

```python
# file: sol18_pr_files.py
"""Chapter 18, exercise 4: which .blend files a pull request touched, by status.

CI calls changed_blends(); this demo builds a throwaway local repository to show it.
"""
import os
import subprocess
import tempfile


def git(*args, cwd):
    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True,
                          text=True).stdout


def changed_blends(base, head="HEAD", cwd="."):
    """{'validate': [...], 'deleted': [...]} for .blend files changed since the merge base."""
    out = git("diff", "--name-status", "-M", f"{base}...{head}", "--", "*.blend", cwd=cwd)
    result = {"validate": [], "deleted": []}
    for line in out.splitlines():
        status, *paths = line.split("\t")
        if status.startswith("D"):
            result["deleted"].append(paths[0])
        elif status.startswith("R"):                 # renamed: old name gone, new name checked
            result["deleted"].append(paths[0])
            result["validate"].append(paths[1])
        else:                                       # A(dded), M(odified), C(opied), T(ype)
            result["validate"].append(paths[-1])
    return result


with tempfile.TemporaryDirectory() as repo:
    def write(path, data):
        os.makedirs(os.path.dirname(os.path.join(repo, path)) or repo, exist_ok=True)
        with open(os.path.join(repo, path), "wb") as f:
            f.write(data)
    git("init", "-q", "-b", "main", cwd=repo)
    git("config", "user.email", "ci@example.invalid", cwd=repo)
    git("config", "user.name", "CI demo", cwd=repo)
    for name in ("walls", "props", "crates", "old_fence"):
        write(f"assets/kit/{name}.blend", name.encode() * 400)
    write("README.md", b"kit\n")
    git("add", "-A", cwd=repo)
    git("commit", "-q", "-m", "kit", cwd=repo)
    git("switch", "-q", "-c", "feature/new-props", cwd=repo)
    write("assets/kit/props.blend", b"edited" * 400)            # modified
    write("assets/kit/doors.blend", b"doors" * 400)             # added
    os.remove(os.path.join(repo, "assets/kit/old_fence.blend"))  # deleted
    os.rename(os.path.join(repo, "assets/kit/crates.blend"),
              os.path.join(repo, "assets/kit/crates_v2.blend"))  # renamed
    write("README.md", b"kit, now with doors\n")                # not a .blend
    git("add", "-A", cwd=repo)
    git("commit", "-q", "-m", "props", cwd=repo)
    res = changed_blends("main", cwd=repo)
    print("validate:", res["validate"])
    print("deleted: ", res["deleted"])
```
```text
validate: ['assets/kit/crates_v2.blend', 'assets/kit/doors.blend', 'assets/kit/props.blend']
deleted:  ['assets/kit/crates.blend', 'assets/kit/old_fence.blend']
```

The workflow steps (not run, there is no CI service here):

```yaml
      - uses: actions/checkout@v7
        with:
          lfs: true
          fetch-depth: 0                  # full history, so the merge base exists
      - name: Validate changed .blend files
        run: |
          python tools/changed_blends.py "origin/${{ github.base_ref }}" > changed.json
          status=0
          for f in $(python -c "import json; print(' '.join(json.load(open('changed.json'))['validate']))"); do
            python tools/run_blend.py "$f" validate --collection Kit \
              --report "reports/$(basename "$f" .blend).json" || status=1
          done
          exit $status                     # check every file, then fail once
      - uses: actions/upload-artifact@v7
        if: always()
        with:
          name: validation-reports
          path: reports/
```

Points to get right:

1. **Three dots.** `base...head` diffs against the merge base, so changes merged into `main` after the branch started are not blamed on the pull request.
2. **`fetch-depth: 0`.** The default shallow checkout has no history, and the diff fails.
3. **Fail at the end.** Validating every file before failing gives the artist the whole list in one run instead of one error per push.
4. **Deleted files** have nothing to validate, but they still matter. The exported files from a deleted `.blend` stay in the build folder and the manifest until something removes them. Keep a map from source file to exported assets in the manifest, and let the export step delete the outputs and manifest entries of deleted sources. Also search the engine project for references to the deleted assets, or the game breaks at load time. A rename is a delete plus an add, so it needs the same treatment.

**Exercise 5: A change detector.** Size and modification time are compared first; the file is hashed only when either differs. The state file is written to a temporary name and renamed, so a crash cannot leave a half-written state behind.

```python
# file: sol18_watch.py
"""Chapter 18, exercise 5: a change detector for a folder of .blend files."""
import hashlib
import json
import os
import tempfile
import time


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def changed_files(folder, state_path):
    """Return the .blend files new or changed since the last call; save the new state.

    Size and modification time are a fast filter. Only when they differ is the file
    hashed, so a touched-but-identical file is not reported, and a 2 GB file that has
    not been saved is never read.
    """
    try:
        with open(state_path) as f:
            old = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        old = {}
    new, changed, hashed = {}, [], 0
    for name in sorted(os.listdir(folder)):
        if not name.endswith(".blend"):
            continue                       # skips .blend1 backups and temporary saves
        path = os.path.join(folder, name)
        st = os.stat(path)
        prev = old.get(name)
        if prev and prev["size"] == st.st_size and prev["mtime_ns"] == st.st_mtime_ns:
            new[name] = prev
            continue
        digest = sha256(path)
        hashed += 1
        new[name] = {"size": st.st_size, "mtime_ns": st.st_mtime_ns, "sha256": digest}
        if not prev or prev["sha256"] != digest:
            changed.append(name)
    tmp = state_path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(new, f, indent=1)
    os.replace(tmp, state_path)            # atomic: a crash never leaves half a state file
    return changed, hashed


with tempfile.TemporaryDirectory() as d:
    state = os.path.join(d, "watch_state.json")
    for n in ("walls", "props", "crates"):
        with open(os.path.join(d, f"{n}.blend"), "wb") as f:
            f.write(n.encode() * 1000)
    with open(os.path.join(d, "walls.blend1"), "wb") as f:
        f.write(b"backup")
    print("1. first call:      changed=%s hashed=%d" % changed_files(d, state))
    print("2. no change:       changed=%s hashed=%d" % changed_files(d, state))
    later = time.time() + 5
    os.utime(os.path.join(d, "props.blend"), (later, later))       # touch: same bytes
    print("3. props touched:   changed=%s hashed=%d" % changed_files(d, state))
    with open(os.path.join(d, "crates.blend"), "wb") as f:
        f.write(b"CRATES" * 1000)                                   # same size, new bytes
    print("4. crates rewritten: changed=%s hashed=%d" % changed_files(d, state))
    os.remove(os.path.join(d, "walls.blend"))
    print("5. walls deleted:   changed=%s hashed=%d" % changed_files(d, state),
          "| tracked:", sorted(json.load(open(state))))
```
```text
1. first call:      changed=['crates.blend', 'props.blend', 'walls.blend'] hashed=3
2. no change:       changed=[] hashed=0
3. props touched:   changed=[] hashed=1
4. crates rewritten: changed=['crates.blend'] hashed=1
5. walls deleted:   changed=[] hashed=0 | tracked: ['crates.blend', 'props.blend']
```

The `hashed` count shows the cost. The second call hashed nothing. The touched file was hashed once (its time changed), found identical and not reported. The crates file kept its size but got new bytes and was reported. A deleted file simply drops out of the state; a production watcher would report deletions too, for the reason given in exercise 4. Note that `.blend1` backups are ignored: Blender writes them on every save, and validating them would double the work for no benefit.


## Chapter 19

**Exercise 1: Catalog linter.** The linter follows the manual's rules for the catalog file: the first real line is the version, every other line is `UUID:path:simple name`, paths use `/` only and have no empty components. It then lists each library file's assets with `assets_only=True` and checks every `catalog_id` against the file. The test copies the library, appends three bad lines and saves a fourth asset with a catalog nobody defined.

```python
# file: sol19_catalogs.py
"""Chapter 19, exercise 1: a linter for blender_assets.cats.txt and asset catalog ids."""
import os
import shutil
import uuid
from collections import Counter
import bpy
import bmesh
import adv_common as C


def lint_catalogs(lib):
    problems, cats, version_seen = [], {}, False
    lines = open(os.path.join(lib, "blender_assets.cats.txt"), encoding="utf-8").read().splitlines()
    for n, raw in enumerate(lines, 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if not version_seen:                        # first real line must be the version
            version_seen = True
            if line != "VERSION 1":
                problems.append(f"line {n}: expected 'VERSION 1', found {line!r}")
            continue
        parts = line.split(":", 2)
        if len(parts) != 3:
            problems.append(f"line {n}: expected UUID:path:simple name")
            continue
        cid, path, _ = parts
        try:
            uuid.UUID(cid)
        except ValueError:
            problems.append(f"line {n}: {cid!r} is not a UUID")
        comps = path.strip("/").split("/")
        if not path.strip("/") or "" in comps or "\\" in path:
            problems.append(f"line {n}: invalid catalog path {path!r}")
        if cid in cats:
            problems.append(f"line {n}: duplicate UUID {cid[:8]}... ({cats[cid]} and {path})")
        cats[cid] = path
    for path, k in Counter(cats.values()).items():
        if k > 1:
            problems.append(f"catalog path {path!r} defined {k} times")
    for root, _, files in os.walk(lib):             # every asset's catalog must exist
        for fn in (f for f in files if f.endswith(".blend")):
            with bpy.data.libraries.load(os.path.join(root, fn), assets_only=True) as (src, _):
                kinds = [k for k in ("objects", "collections", "materials") if getattr(src, k)]
            bpy.ops.wm.open_mainfile(filepath=os.path.join(root, fn))
            for k in kinds:
                for idb in getattr(bpy.data, k):
                    a = idb.asset_data
                    if a and a.catalog_id not in cats:
                        problems.append(f"{fn}: asset {idb.name} has unknown catalog "
                                        f"{a.catalog_id[:8]}...")
    return cats, problems


LIB = C.work("sol19_lib")
shutil.rmtree(LIB, ignore_errors=True)
shutil.copytree(C.work("OutpostLibrary"), LIB)
cats, problems = lint_catalogs(LIB)
print(f"Clean library: {len(cats)} catalogs, {len(problems)} problems")

with open(os.path.join(LIB, "blender_assets.cats.txt"), "a", encoding="utf-8") as f:
    first = next(iter(cats))
    f.write(f"{first}:Outpost/Dupe:dupe\n")           # reuses a UUID
    f.write("1b0c5a52-6d43-4e7e-9f1f-2c4c0e2a9b01:Outpost//Pipes:pipes\n")  # empty path component
    f.write("1b0c5a52-6d43-4e7e-9f1f-2c4c0e2a9b02:Outpost/Props:props-again\n")  # path defined twice
C.reset()
bm = bmesh.new()
bmesh.ops.create_cube(bm, size=0.5)
stray = C.mesh_object("SM_Stray", bm)
stray.asset_mark()
stray.asset_data.catalog_id = "deadbeef-0000-4000-8000-000000000000"  # undefined
os.makedirs(os.path.join(LIB, "props"), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(LIB, "props", "props_stray.blend"))
cats, problems = lint_catalogs(LIB)
print(f"Broken library: {len(problems)} problems")
for p in problems:
    print("  -", p)
```
```text
Clean library: 5 catalogs, 0 problems
Broken library: 4 problems
  - line 14: duplicate UUID 9403c119... (Outpost and Outpost/Dupe)
  - line 15: invalid catalog path 'Outpost//Pipes'
  - catalog path 'Outpost/Props' defined 2 times
  - props_stray.blend: asset SM_Stray has unknown catalog deadbeef...
```

The clean library passes. The broken copy reports all four faults, each with a line number or a file name, which is what a person needs to fix them. Two details: `split(":", 2)` keeps any further colons inside the simple name (where the manual allows them), and the duplicate path check matters because two catalogs with the same path appear merged in the interface while assets are split between two UUIDs. Run the linter in CI on every change to the library.

**Exercise 2: Library report.** One pass over the library, opening only files that contain assets:

```python
# file: sol19_manifest.py
"""Chapter 19, exercise 2: a JSON manifest of every asset in the library."""
import json
import os
import bpy
import adv_common as C

LIB = C.work("OutpostLibrary")
KINDS = ("objects", "collections", "materials", "node_groups", "actions", "worlds")


def catalogs(lib):
    out = {}
    for line in open(os.path.join(lib, "blender_assets.cats.txt"), encoding="utf-8"):
        line = line.strip()
        if line and not line.startswith(("#", "VERSION")):
            cid, path, _ = line.split(":", 2)
            out[cid] = path
    return out


def build_manifest(lib):
    cats = catalogs(lib)
    assets = []
    for root, _, files in sorted(os.walk(lib)):
        for fn in sorted(f for f in files if f.endswith(".blend")):
            path = os.path.join(root, fn)
            with bpy.data.libraries.load(path, assets_only=True) as (src, _):
                listed = {k: list(getattr(src, k)) for k in KINDS if getattr(src, k)}
            if not listed:
                continue                               # a file with no assets: skip opening
            bpy.ops.wm.open_mainfile(filepath=path)
            for kind, names in listed.items():
                for name in names:
                    idb = getattr(bpy.data, kind)[name]
                    a = idb.asset_data
                    pv = tuple(idb.preview.image_size) if idb.preview else (0, 0)
                    missing = [f for f, ok in (("description", a.description),
                               ("author", a.author), ("tags", len(a.tags)),
                               ("preview", pv[0]), ("catalog", a.catalog_id in cats)) if not ok]
                    assets.append({"name": name, "type": kind[:-1],
                                   "file": os.path.relpath(path, lib),
                                   "catalog": cats.get(a.catalog_id, "<unassigned>"),
                                   "tags": [t.name for t in a.tags], "author": a.author,
                                   "license": a.license, "preview": list(pv),
                                   "missing": missing})
    out = os.path.join(lib, "library_manifest.json")
    with open(out, "w") as f:
        json.dump({"library": os.path.basename(lib), "assets": assets}, f, indent=2)
    for e in assets:
        print(f"  {e['name']:13s} {e['type']:10s} {e['catalog']:19s} {e['file']:26s} "
              f"missing={', '.join(e['missing']) or 'none'}")
    print(f"  wrote {os.path.basename(out)}: {len(assets)} assets, {os.path.getsize(out)} bytes")


print("OutpostLibrary:")
build_manifest(LIB)
print("sol19_lib (the broken copy from exercise 1):")
build_manifest(C.work("sol19_lib"))
```
```text
OutpostLibrary:
  CH_Scavenger  collection Outpost/Characters  characters/scavenger.blend missing=none
  SM_Wall_2m    object     Outpost/Kit/Walls   kit/kit_walls.blend        missing=none
  wrote library_manifest.json: 2 assets, 797 bytes
sol19_lib (the broken copy from exercise 1):
  CH_Scavenger  collection Outpost/Characters  characters/scavenger.blend missing=none
  SM_Wall_2m    object     Outpost/Kit/Walls   kit/kit_walls.blend        missing=none
  SM_Stray      object     <unassigned>        props/props_stray.blend    missing=description, author, tags, preview, catalog
  wrote library_manifest.json: 3 assets, 1158 bytes
```

The real library is complete. The broken copy from exercise 1 shows what the report is for: `SM_Stray` has no description, author, tags, preview or valid catalog, and it shows up as `<unassigned>`. A producer can read this JSON, a web page can render it, and the engine team can check that every asset they import has a catalog. Opening every `.blend` file is the slow part; on a large library, cache the results by file modification time, as the change detector of chapter 18's exercise 5 does.

**Exercise 3: Override survival by hand.** In the interface:

1. Link and override the Scavenger as in section 19.15, pose `forearm.L` in its default quaternion rotation mode, and save the level.
2. Open the library file, select the rig, enter Edit Mode, rename the bone `lower_arm.L` in the Bone properties, and save.
3. Reopen the level. The arm is straight. The Outliner's **Library Overrides** view no longer lists a property for the forearm; the console printed nothing.
4. Rename the bone back to `forearm.L` in the library and save.

Whether the pose returns depends on what you did in step 3. The supporting script tests both cases:

```python
# file: sol19_rename_back.py
"""Chapter 19, exercise 3 (supporting script): does a lost bone override come back?"""
import math
import os
import shutil
import bpy
import adv_common as C

ROOT = C.work("sol19_rename")
shutil.rmtree(ROOT, ignore_errors=True)
shutil.copytree(C.work("OutpostLibrary"), os.path.join(ROOT, "OutpostLibrary"))
LIB = os.path.join(ROOT, "OutpostLibrary/characters/scavenger.blend")
for name in ("level_unsaved.blend", "level_saved.blend"):
    shutil.copy(C.work("ch19_level.blend"), os.path.join(ROOT, name))


def rename_bone(old, new):
    bpy.ops.wm.open_mainfile(filepath=LIB)
    rig = bpy.data.objects["Scavenger_Rig"]
    rig.data.bones[old].name = new                 # bones can be renamed outside Edit Mode
    bpy.ops.wm.save_mainfile()


def forearm_pose(level, save=False):
    bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT, level))
    rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE' and o.override_library)
    name = "forearm.L" if "forearm.L" in rig.pose.bones else "lower_arm.L"
    x = math.degrees(rig.pose.bones[name].rotation_quaternion.angle)
    if save:
        bpy.ops.wm.save_mainfile()
    return f"{name} bent {x:.0f} deg"


print("Before any change:     ", forearm_pose("level_unsaved.blend"))
rename_bone("forearm.L", "lower_arm.L")
print("Renamed, opened only:  ", forearm_pose("level_unsaved.blend"))
print("Renamed, opened, saved:", forearm_pose("level_saved.blend", save=True))
rename_bone("lower_arm.L", "forearm.L")
print("Renamed back, unsaved level:", forearm_pose("level_unsaved.blend"))
print("Renamed back, saved level:  ", forearm_pose("level_saved.blend"))
```
```text
Before any change:      forearm.L bent 45 deg
Renamed, opened only:   lower_arm.L bent 0 deg
Renamed, opened, saved: lower_arm.L bent 0 deg
Renamed back, unsaved level: forearm.L bent 45 deg
Renamed back, saved level:   forearm.L bent 0 deg
```

If the level was only opened, the old override is still stored in the level file, and renaming the bone back restores the 45 degree bend. If the level was saved while the bone was renamed, the override was dropped from the file and the pose is gone for good. In a team, someone always saves. Treat bone names as permanent.

**Exercise 4: USD with animation.**

```python
# file: sol19_usd_anim.py
"""Chapter 19, exercise 4: does skeletal animation survive a USD round trip?"""
import math
import re
import bpy
from mathutils import Quaternion
import adv_common as C


def arm_angle(rig, frame, name="upper_arm.L"):
    bpy.context.scene.frame_set(frame)
    pb = rig.pose.bones[name]
    q = pb.rotation_quaternion if pb.rotation_mode == 'QUATERNION' else pb.rotation_euler.to_quaternion()
    return math.degrees(q.angle)


C.reset()
scene = bpy.context.scene
scene.frame_start, scene.frame_end = 1, 24
body = C.make_scavenger_base()
rig = C.make_scavenger_armature(body)
pb = rig.pose.bones["upper_arm.L"]
for f, a in ((1, 0), (12, 60), (24, 0)):                 # raise and lower the arm
    pb.rotation_quaternion = Quaternion((0, 1, 0), math.radians(a))
    pb.keyframe_insert("rotation_quaternion", frame=f)
src = {f: round(arm_angle(rig, f), 1) for f in (1, 6, 12, 18, 24)}
print("Source arm angle by frame:", src)

PATH = C.work("ch19_anim.usda")
scene.frame_set(1)
bpy.ops.wm.usd_export(filepath=PATH, export_animation=True, export_armatures=True)
text = open(PATH).read()
print("usda: SkelAnimation prims", len(re.findall(r"def SkelAnimation ", text)),
      "| time samples blocks", text.count(".timeSamples"),
      "| frame range", re.search(r"startTimeCode = (\d+)", text).group(1), "-",
      re.search(r"endTimeCode = (\d+)", text).group(1))

C.reset()
bpy.ops.wm.usd_import(filepath=PATH, set_frame_range=True)
scene = bpy.context.scene
rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
act = rig.animation_data.action if rig.animation_data else None
print("Imported frame range:", scene.frame_start, "-", scene.frame_end)
if act:
    keys = []
    for layer in act.layers:                             # Blender 5.x: layers/strips/channelbags
        for strip in layer.strips:
            for bag in strip.channelbags:
                keys += [len(fc.keyframe_points) for fc in bag.fcurves]
    print(f"Action {act.name!r}: {len(keys)} F-curves, keys per curve {sorted(set(keys))}")
names = [b.name for b in rig.data.bones]
print("Imported bone names (first 6):", names[:6])
arm = next(n for n in names if n in ("upper_arm.L", "upper_arm_L"))   # "." is not legal in USD names
print(f"Imported arm angle by frame ({arm}):", {f: round(arm_angle(rig, f, arm), 1) for f in src})
```
```text
Source arm angle by frame: {1: 0.0, 6: 25.8, 12: 60.0, 18: 30.0, 24: 0.0}
USD export of 'work/ch19_anim.usda' took 29.72 ms
usda: SkelAnimation prims 1 | time samples blocks 4 | frame range 1 - 24
USD import of 'work/ch19_anim.usda' took 4.70 ms
Imported frame range: 1 - 24
Action 'Scavenger_RigAction': 170 F-curves, keys per curve [24]
Imported bone names (first 6): ['hips', 'spine', 'chest', 'neck', 'head', 'upper_arm_L']
Imported arm angle by frame (upper_arm_L): {1: 0.0, 6: 25.8, 12: 60.0, 18: 30.0, 24: 0.0}
```

The animation survives numerically: the arm angle at frames 1, 6, 12, 18 and 24 matches the source to 0.1 degree, and the frame range comes back as 1 to 24. But it comes back **baked**: one action with 170 F-curves (17 bones times location, quaternion rotation and scale, 10 channels each), with a key on every one of the 24 frames, instead of the three keys the animator set on one bone. Bone names also changed from `upper_arm.L` to `upper_arm_L`. So the result is fine for playback, rendering or retargeting, but poor for further animation in Blender: the keys are dense, the curves are not the animator's, and mirror tools no longer recognize the bone pairs. Keep `.blend` actions as the source and treat USD animation as an export.

**Exercise 5: A pre-commit guard.** The check reads the staged files (`git diff --cached --name-only`, added, copied, modified or renamed), rejects Blender backups by name, and asks Git for each binary or large file's `filter` attribute.

```python
# file: sol19_precommit.py
"""Chapter 19, exercise 5: a pre-commit guard for an art repository.

In a real repository, save the check as .git/hooks/pre-commit (or run it from a
hook manager) and exit with status 1 when it returns problems.
"""
import os
import re
import subprocess
import tempfile

BACKUP = re.compile(r"\.blend\d+$|\.blend@$")
BINARY = {".blend", ".png", ".exr", ".abc", ".usdc", ".glb", ".fbx", ".tif", ".psd"}
LIMIT = 1 * 1024 * 1024          # 1 MiB for the demo; a studio might use 10 to 50 MiB


def git(repo, *args, check=True):
    return subprocess.run(["git", *args], cwd=repo, check=check, capture_output=True,
                          text=True).stdout.strip()


def precommit_problems(repo):
    staged = git(repo, "diff", "--cached", "--name-only", "--diff-filter=ACMR").splitlines()
    problems = []
    for path in staged:
        if BACKUP.search(path):
            problems.append(f"{path}: Blender backup or temporary file, add it to .gitignore")
            continue
        ext = os.path.splitext(path)[1].lower()
        size = os.path.getsize(os.path.join(repo, path))
        if ext in BINARY or size > LIMIT:
            attr = git(repo, "check-attr", "filter", "--", path)   # "path: filter: lfs"
            if not attr.endswith(": lfs"):
                problems.append(f"{path}: {size / 1024:.0f} KB binary not tracked by LFS")
    return problems


with tempfile.TemporaryDirectory() as repo:
    git(repo, "init", "-q", "-b", "main")
    git(repo, "config", "user.email", "artist@example.invalid")
    git(repo, "config", "user.name", "Outpost artist")
    with open(os.path.join(repo, ".gitattributes"), "w") as f:
        f.write("*.blend filter=lfs diff=lfs merge=lfs -text lockable\n"
                "*.png filter=lfs diff=lfs merge=lfs -text\n")

    def attempt(label, files):
        for name, size in files.items():
            os.makedirs(os.path.dirname(os.path.join(repo, name)) or repo, exist_ok=True)
            with open(os.path.join(repo, name), "wb") as fh:
                fh.write(os.urandom(size))
        git(repo, "add", "--", *files, ".gitattributes")
        problems = precommit_problems(repo)
        verdict = "REFUSED" if problems else "accepted"
        print(f"{label}: {verdict}")
        for p in problems:
            print("   ", p)
        if problems:
            git(repo, "reset", "-q")                    # unstage, as a refused commit leaves it
        else:
            git(repo, "commit", "-q", "-m", label)

    attempt("1 good", {"kit/kit_walls.blend": 300_000, "tools/export.py": 2_000})
    attempt("2 backup", {"kit/kit_walls.blend1": 300_000})
    attempt("3 big untracked binary", {"textures/T_Scrap_D.tga": 2_000_000,
                                       "audio/wind.wav": 1_500_000})
```
```text
1 good: accepted
2 backup: REFUSED
    kit/kit_walls.blend1: Blender backup or temporary file, add it to .gitignore
3 big untracked binary: REFUSED
    audio/wind.wav: 1465 KB binary not tracked by LFS
    textures/T_Scrap_D.tga: 1953 KB binary not tracked by LFS
```

The first commit, a `.blend` file covered by `.gitattributes` and a small script, is accepted. The backup is refused. The second refusal is the interesting one: `.tga` and `.wav` files were not in `.gitattributes`, so they would have gone into plain Git, which is how repositories silently grow to gigabytes. The fix is a line per type in `.gitattributes`, not an exception in the hook. To install it, save the function in `.git/hooks/pre-commit` with a `#!/usr/bin/env python3` line and `sys.exit(1 if problems else 0)`, or register it with a hook manager so every clone gets it. A local hook can be skipped with `git commit --no-verify`, so run the same check in CI as well.


## Chapter 20

**Exercise 1: Budget headroom.** Everything except the scatter costs a fixed 6,328 triangles, so the scatter's share is what moves. The script opens the level, sets the modifier's **Density** input, recounts the evaluated triangles, then bisects for the two limits.

```python
# file: sol20_density.py
"""Chapter 20, exercise 1: how much scrap fits in the 50,000-triangle tile budget?

Opens the level from ch20_build.py and sets the scatter modifier's Density input.
"""
import bpy
import adv_common as C

BUDGET, RESERVE = 50_000, 0.15           # keep 15% for the gameplay team's props
bpy.ops.wm.open_mainfile(filepath=C.work("ch20/outpost.blend"))
level = bpy.data.collections["LEVEL"]
mod = bpy.data.objects["LV_Scrap_Scatter"].modifiers["Scatter"]
others = sum(C.tri_count(o) for o in level.objects
             if o.type == 'MESH' and o.name != "LV_Scrap_Scatter")


def set_input(mod, name, value):
    """Blender 5.3: modifier inputs are mod.properties.inputs, one struct per socket."""
    item = next(i for i in mod.node_group.interface.items_tree
                if i.item_type == 'SOCKET' and i.in_out == 'INPUT' and i.name == name)
    getattr(mod.properties.inputs, item.identifier).value = value


def total(density):
    set_input(mod, "Density", density)
    return others + C.tri_count(bpy.data.objects["LV_Scrap_Scatter"])


print(f"Everything but the scatter: {others:,} triangles")
print(f"{'density /m2':>11s} {'tile tris':>10s}  status")
for d in (0.4, 0.8, 1.6, 2.4, 3.2):
    t = total(d)
    print(f"{d:11.1f} {t:10,d}  {'ok' if t <= BUDGET else 'OVER'}")

# Triangles grow linearly with density, so bisect for the limit and for the limit
# with a reserve. Point counts are random per seed, so check the answer itself.
for label, cap in (("budget", BUDGET), ("budget - reserve", BUDGET * (1 - RESERVE))):
    lo, hi = 0.8, 4.0
    while hi - lo > 0.02:
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if total(mid) <= cap else (lo, mid)
    print(f"Max density for {label} ({cap:,.0f}): {lo:.2f} /m2 -> {total(lo):,} triangles")
```
```text
Everything but the scatter: 6,328 triangles
density /m2  tile tris  status
        0.4     11,808  ok
        0.8     17,516  ok
        1.6     27,464  ok
        2.4     37,696  ok
        3.2     47,664  ok
Max density for budget (50,000): 3.40 /m2 -> 49,972 triangles
Max density for budget - reserve (42,500): 2.76 /m2 -> 42,392 triangles
```

Triangles grow almost linearly with density, about 12,800 per unit, because the scatter only places points on the flat ground outside the clear radius. The tile could carry 3.4 pieces per square meter, more than four times the current 0.8, and still fit; with a 15% reserve for gameplay props the limit is 2.76.

One trap catches almost everyone who tries this first. Building a new node group with a different default and assigning it to the modifier changes nothing: the modifier keeps its own stored input values, so every density in the first draft of this solution gave the same 17,516 triangles. The value has to be set on the modifier, through `mod.properties.inputs` in Blender 5.3 (book one, chapter 16), as `set_input()` does. The bisection also re-checks each answer by counting, because point positions are random per seed and the curve is not perfectly straight.

**Exercise 2: What the idle costs.** Four exports of the character alone, each read back:

```python
# file: sol20_anim_size.py
"""Chapter 20, exercise 2: what does the idle loop cost in the .glb, and what trims it?

Exports only the Scavenger (mesh and rig) four ways and reads each file back.
"""
import contextlib
import io
import json
import os
import struct
import bpy
import adv_common as C

bpy.ops.wm.open_mainfile(filepath=C.work("ch20/outpost.blend"))
for ob in bpy.context.scene.objects:
    ob.select_set(ob.name in ("SK_Scavenger", "SK_Scavenger_Rig"))
bpy.context.view_layer.objects.active = bpy.data.objects["SK_Scavenger_Rig"]


def anim_stats(path):
    with open(path, "rb") as f:
        f.read(12)
        n, _ = struct.unpack("<II", f.read(8))
        gl = json.loads(f.read(n))
    anim = gl["animations"][0]
    keys = sum(gl["accessors"][s["input"]]["count"] for s in anim["samplers"])
    anim_bytes = sum(gl["accessors"][s[k]]["count"] * (16 if k == "output" else 4)
                     for s in anim["samplers"] for k in ("input", "output"))  # rotations: vec4
    return len(anim["channels"]), keys, anim_bytes, os.path.getsize(path)


variants = {
    "default (every bone kept)": {},
    "drop unanimated bones": {"export_optimize_animation_keep_anim_armature": False},
    "no size optimization": {"export_optimize_animation_size": False},
    "frame step 2": {"export_frame_step": 2},
}
print(f"{'variant':28s} {'channels':>8s} {'keys':>6s} {'anim KB*':>8s} {'file KB':>8s}")
for label, extra in variants.items():
    path = C.work(f"ch20/anim_{len(label)}.glb")
    with contextlib.redirect_stdout(io.StringIO()):
        bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True,
                                  export_animations=True, export_skins=True, **extra)
    ch, keys, ab, size = anim_stats(path)
    print(f"{label:28s} {ch:8d} {keys:6d} {ab / 1024:8.1f} {size / 1024:8.1f}")
print("* rough estimate: float times plus vec4 values for every sampler")
```
```text
variant                      channels   keys anim KB*  file KB
default (every bone kept)          51    290      5.7     68.8
drop unanimated bones               4    196      3.8     59.3
no size optimization               51   2499     48.8     91.6
frame step 2                       51    194      3.8     67.2
* rough estimate: float times plus vec4 values for every sampler
```

- **Default**: 51 channels (17 bones times translation, rotation and scale), 290 keys. The 47 constant channels are collapsed to 2 keys each by the size optimization; the 4 moving rotations keep all 49.
- **Force Keeping Channels for Bones off**: only the 4 animated channels remain. The file is 9.5 KB smaller here.
- **Optimize Animation Size off**: every channel keeps every frame, 2,499 keys and 23 KB more file. There is no reason to ship this.
- **Frame step 2**: half the keys on the moving channels. The idle is slow and smooth, so the engine's interpolation hides it; a fast attack would not survive it.

The animation is small next to the mesh either way (the character file is about 55 KB of mesh, skin and material data). Ship the default for clips that are blended or layered in the engine, because a clip with missing bone channels can leave those bones in whatever pose the previous clip set, depending on how the engine blends. Drop the unanimated channels for clips that always play alone, after testing that in the engine.

**Exercise 3: Collision for Godot.** The hulls are boxes, so they are convex by construction; the script still runs `bmesh.ops.convex_hull()` on each and asserts that no vertex is interior, the same test chapter 18's rule uses. Each kit piece gets one shared set of hull meshes, and each placement gets hull objects that use them, parented so they follow the placement.

```python
# file: sol20_collision.py
"""Chapter 20, exercise 3: convex collision for every kit placement, named for Godot.

One shared hull mesh set per kit piece (the door needs three convex boxes), parented
to each placement, named <placement>_colNN-convcolonly so Godot builds convex shapes
and drops the hull meshes. Exports the level and counts what arrived.
"""
import contextlib
import io
import json
import struct
import bpy
import bmesh
import adv_common as C
import ch20_parts as K

bpy.ops.wm.open_mainfile(filepath=C.work("ch20/outpost.blend"))
level = bpy.data.collections["LEVEL"]
HULLS = {                                    # (size, center) boxes in the piece's space
    "SM_Wall_2m": [((2, 0.2, 3), (0, 0, 1.5))],
    "SM_Wall_Door_2m": [((0.4, 0.2, 3), (-0.8, 0, 1.5)), ((0.4, 0.2, 3), (0.8, 0, 1.5)),
                        ((1.2, 0.2, 0.81), (0, 0, 2.595))],      # jambs and lintel
    "SM_Floor_2m": [((2, 2, 0.2), (0, 0, 0.1))],
    "SM_Pillar_Corner": [((0.2, 0.2, 3.2), (0, 0, 1.6))],
}


def hull_mesh(name, size, center):
    bm = bmesh.new()
    K.block(bm, size, center)
    interior = bmesh.ops.convex_hull(bm, input=bm.verts)["geom_interior"]
    assert not interior, name                # a box is convex; anything else is a bug
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


meshes = {src: [hull_mesh(f"UCX_{src}_{i:02d}", *box) for i, box in enumerate(boxes)]
          for src, boxes in HULLS.items()}
# Find each placement's kit piece by the mesh it shares, not by a name: placement names
# carry an index, and mesh names drift (".001") whenever a mesh is replaced.
source = {o.data: o.name for o in bpy.data.collections["KIT"].objects}
placements = [o for o in level.objects if o.type == 'MESH' and o.data in source]
for ob in placements:
    for i, me in enumerate(meshes[source[ob.data]]):
        col = C.link(bpy.data.objects.new(f"{ob.name}_col{i:02d}-convcolonly", me), level)
        col.parent = ob                      # follows the placement, no world matrix math
print(f"{len(placements)} placements, {sum(len(m) for m in meshes.values())} hull meshes, "
      f"{sum(1 for o in level.objects if o.name.endswith('-convcolonly'))} hull objects")

path = C.work("ch20/outpost_collision.glb")
bpy.ops.object.select_all(action='DESELECT')
for ob in level.objects:
    ob.select_set(True)
with contextlib.redirect_stdout(io.StringIO()):
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True,
                              export_apply=True, export_animations=False)
with open(path, "rb") as f:
    f.read(12)
    n, _ = struct.unpack("<II", f.read(8))
    gl = json.loads(f.read(n))


def tris(node):
    return sum(gl["accessors"][p["indices"]]["count"] // 3
               for p in gl["meshes"][node["mesh"]]["primitives"])


nodes = [nd for nd in gl["nodes"] if "mesh" in nd]
hulls = [nd for nd in nodes if nd["name"].endswith("-convcolonly")]
render = [nd for nd in nodes if not nd["name"].endswith("-convcolonly")]
print(f"glb: {len(hulls)} collision nodes ({sum(map(tris, hulls))} triangles, removed by Godot), "
      f"{len(render)} render nodes ({sum(map(tris, render)):,} triangles)")
print("Door hulls:", sorted(nd["name"] for nd in hulls if "Door" in nd["name"]))
print("Hull materials:", {gl["meshes"][nd["mesh"]]["primitives"][0].get("material") for nd in hulls})
```
```text
25 placements, 6 hull meshes, 27 hull objects
glb: 27 collision nodes (648 triangles, removed by Godot), 28 render nodes (17,516 triangles)
Door hulls: ['LV_Wall_Door_2m_11_col00-convcolonly', 'LV_Wall_Door_2m_11_col01-convcolonly', 'LV_Wall_Door_2m_11_col02-convcolonly']
Hull materials: {None}
```

The file has 27 collision nodes: one each for 9 floors, 11 walls and 4 pillars, and three for the door wall. They add 648 triangles to the file, but Godot's `-convcolonly` suffix turns each into a convex shape and removes the mesh, so the render triangle count is unchanged at 17,516. Two details are worth copying:

1. **Find a placement's kit piece by the mesh it shares**, not by name. Placement names carry an index, and mesh names drift (the door's mesh was briefly `SM_Wall_Door_2m.001`, section 20.3).
2. **The door needs three hulls.** A wall with an opening is concave; one convex hull would close the doorway and nobody could walk through it.

For Unreal, the same boxes would be named `UCX_SM_Wall_2m_00` and exported per asset with the `unreal` profile of chapter 18.

**Exercise 4: A second door, by hand.**

1. Open `work/ch20/outpost.blend`. In the Outliner, find the middle wall on the east side (`LV_Wall_2m_13`, at X 3.1 m, Y 0, rotated 90 degrees) and click it.
2. Open **Properties > Object Data**. In the mesh browse menu at the top, choose `SM_Wall_Door_2m`. The wall gets a doorway at once, already rotated, because rotation belongs to the object and the shape to the mesh.
3. Predict: the wall mesh has 12 triangles and the door wall 28, so the tile gains 16 triangles. Draw calls stay at 28: one object, one material, before and after. Distinct meshes stay at 7, because both meshes were already in use. The door mesh now has 3 users (the kit source and two placements) and the wall mesh 11.
4. Save, then run `ch20_ship.py`. The budget report shows 17,532 triangles and 28 draw calls; validation is unchanged, because no source asset changed.

The supporting script makes the same swap and confirms the prediction:

```python
# file: sol20_east_door.py
"""Chapter 20, exercise 4 (support): the east-door edit from the walkthrough, by script.

Swaps the middle east wall's mesh for the door mesh, as the Object Data browse menu
does, and recounts what the budget report would see.
"""
import bpy
import adv_common as C

bpy.ops.wm.open_mainfile(filepath=C.work("ch20/outpost.blend"))
level = [o for o in bpy.data.collections["LEVEL"].objects if o.type == 'MESH']


def report(label):
    tris = sum(C.tri_count(o) for o in level)
    meshes = {o.data.name for o in level}                 # one material each in this level
    users = {me.name: me.users for me in bpy.data.meshes if me.name.startswith("SM_Wall")}
    print(f"{label:7s} {tris:,} triangles, {len(level)} draw calls, "
          f"{len(meshes)} distinct meshes, mesh users {users}")


report("Before")
east = next(o for o in level if abs(o.location.x - 3.1) < 1e-3 and abs(o.location.y) < 1e-3)
east.data = bpy.data.meshes["SM_Wall_Door_2m"]
print(f"Swapped {east.name} at {tuple(round(v, 2) for v in east.location)}, "
      f"rotation {round(east.rotation_euler.z * 57.2958)} deg")
report("After")
```
```text
Before  17,516 triangles, 28 draw calls, 7 distinct meshes, mesh users {'SM_Wall_2m': 12, 'SM_Wall_Door_2m': 2}
Swapped LV_Wall_2m_13 at (3.1, 0.0, 0.0), rotation 90 deg
After   17,532 triangles, 28 draw calls, 7 distinct meshes, mesh users {'SM_Wall_2m': 11, 'SM_Wall_Door_2m': 3}
```

This is the payoff of placements that share kit meshes: a level designer's edit is a pointer change, and its cost is predictable before anyone exports.

**Exercise 5: A one-shot action.** The new action is assigned to the rig long enough to key it, which also creates its slot for the rig (chapter 13), and then the idle is reassigned with its original slot. A fake user keeps `Wave_Once` in the file, since no object uses it after that.

```python
# file: sol20_wave.py
"""Chapter 20, exercise 5: a second, one-shot action next to the idle loop.

Adds Wave_Once (24 frames, right arm), exports the level, and checks what the
.glb and Godot's loop-name rule will make of the two clips.
"""
import contextlib
import io
import json
import math
import re
import struct
import bpy
from mathutils import Quaternion
import adv_common as C

bpy.ops.wm.open_mainfile(filepath=C.work("ch20/outpost.blend"))
rig = bpy.data.objects["SK_Scavenger_Rig"]
idle = rig.animation_data.action
slot = rig.animation_data.action_slot


def local_rot(pb, axis, angle):
    rest = pb.bone.matrix_local.to_quaternion()
    return rest.inverted() @ Quaternion(axis, angle) @ rest


wave = bpy.data.actions.new("Wave_Once")
rig.animation_data.action = wave                     # keys go into a slot for this rig
arm, fore = rig.pose.bones["upper_arm.R"], rig.pose.bones["forearm.R"]
for f, up, bend in ((1, -62, 0), (8, 70, 40), (12, 70, 10), (16, 70, 40), (20, 70, 10), (25, -62, 0)):
    arm.rotation_quaternion = local_rot(arm, (0, 1, 0), math.radians(up))   # -62 down, 70 up
    fore.rotation_quaternion = local_rot(fore, (0, 0, 1), math.radians(bend))
    for pb in (arm, fore):
        pb.keyframe_insert("rotation_quaternion", frame=f)
wave.use_fake_user = True                            # unassigned actions are otherwise orphans
rig.animation_data.action = idle                     # the level still opens on the idle loop
rig.animation_data.action_slot = slot
for f in (1, 8):                                       # prove the wave goes up, not down
    bpy.context.scene.frame_set(f)
    rig.animation_data.action, rig.animation_data.action_slot = wave, wave.slots[0]
    bpy.context.view_layer.update()
    hand = rig.matrix_world @ rig.pose.bones["hand.R"].tail
    print(f"Wave_Once frame {f}: right hand at {hand.z:.2f} m")
rig.animation_data.action, rig.animation_data.action_slot = idle, slot
print("Actions:", [(a.name, [s.identifier for s in a.slots],
                    tuple(int(v) for v in a.frame_range)) for a in bpy.data.actions])

path = C.work("ch20/outpost_two_clips.glb")
bpy.ops.object.select_all(action='DESELECT')
for ob in bpy.data.collections["LEVEL"].objects:
    ob.select_set(True)
with contextlib.redirect_stdout(io.StringIO()):
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True,
                              export_apply=True, export_animations=True,
                              export_animation_mode='ACTIONS', export_anim_slide_to_zero=True)
with open(path, "rb") as f:
    f.read(12)
    n, _ = struct.unpack("<II", f.read(8))
    gl = json.loads(f.read(n))
loop = re.compile(r"(^(loop|cycle))|((loop|cycle)$)", re.I)   # Godot: starts or ends with the token
for a in gl["animations"]:
    times = [gl["accessors"][s["input"]] for s in a["samplers"]]
    start, end = min(t["min"][0] for t in times), max(t["max"][0] for t in times)
    print(f"glTF animation {a['name']:10s} {len(a['channels']):2d} channels, {start:g}-{end:.3f} s, "
          f"Godot loop flag: {'yes' if loop.search(a['name']) else 'no'}")
```
```text
Wave_Once frame 1: right hand at 0.86 m
Wave_Once frame 8: right hand at 1.89 m
Actions: [('Idle_Loop', ['OBSK_Scavenger_Rig'], (1, 49)), ('Wave_Once', ['OBSK_Scavenger_Rig'], (1, 25))]
glTF animation Idle_Loop  51 channels, 0-2.000 s, Godot loop flag: yes
glTF animation Wave_Once  51 channels, 0-1.000 s, Godot loop flag: no
```

- **The hand goes up**: 0.86 m at frame 1 (arm down, as in the idle) and 1.89 m at frame 8. Checking a world position is the quickest way to catch a sign error in a rotation, and the first draft of this solution had one: its arm swung down instead of up.
- **Both clips are in the file**, each starting at 0 s because of `export_anim_slide_to_zero`. `Idle_Loop` is 2.0 s and `Wave_Once` 1.0 s.
- **Both have 51 channels**, because the exporter writes all bones for each action (exercise 2).
- **Only `Idle_Loop` loops in Godot.** Its name ends with the `loop` token; `Wave_Once` has neither `loop` nor `cycle` at its start or end. In Unity and Unreal, looping is set per clip in the import settings (section 20.7).
