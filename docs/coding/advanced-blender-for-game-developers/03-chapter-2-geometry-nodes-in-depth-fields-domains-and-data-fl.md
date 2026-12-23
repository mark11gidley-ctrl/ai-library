# Chapter 2: Geometry Nodes in depth: fields, domains and data flow


Book one's chapter 16 used Geometry Nodes the way most people start: wire a few nodes until the rivets appear. That works until a tree misbehaves, and then the questions are always the same. Why does this value look blurred? Why does the attribute I stored vanish before export? Why does my script break when a node gets a new socket? The answers come from the evaluation model: how geometry flows, how fields are evaluated, which **domain** a value lives on, and what Blender does when a value has to move from one domain to another.

This chapter builds that model with measurements instead of diagrams. You will mark a cube's top face and watch the value blur as it moves between domains, count the bytes of ten thousand instances against the same scene realized, and see why `node.inputs["Value"]` is a bug waiting to happen. Then you will build the first production node group of the Scrapyard Outpost: **ScrapWear**, which tags scrap metal with wear and grime attributes that a material reads in Blender and the glTF exporter carries to the engine. Chapters 3 and 4 build on the helper kit introduced here.

## 2.1 The evaluation model

A Geometry Nodes tree carries two kinds of data along its links, and they flow in opposite directions.

**Geometry** flows left to right. The **Group Input** provides the modifier's input geometry; each geometry node takes a geometry, changes it, and passes a new geometry on; the **Group Output** returns the result. A geometry is a container that can hold several components at once: a mesh, a point cloud, curves, instances, a volume and Grease Pencil layers. A node that only knows meshes passes the other components through untouched, which is why a Join Geometry can feed points and meshes into one Transform.

**Fields** are not data. A field is a recipe ("the Z component of the normal, compared with 0.9") that has no value until a geometry node evaluates it. The node that evaluates it supplies the **context**: which geometry and which domain. That is why fields are drawn with diamond sockets (a field) or diamond sockets with a dot (a field or a single value), and geometry with round ones; links that carry fields are drawn dashed. Conceptually, evaluation pulls from right to left: a Store Named Attribute node that needs its Value input asks the Compare node, which asks the Separate XYZ node, which asks the Normal node, and each answers "for every element of this geometry on this domain".

Three consequences matter in practice:

1. **The same field gives different answers in different places.** Position before and after a Set Position node are different values, because the field is evaluated against different geometry. Section 2.4 shows how Capture Attribute freezes a value at one point in the flow.
2. **The domain comes from the node that evaluates, not from the field.** Normal evaluated by a node working on faces gives face normals; evaluated on points it gives point normals. The same Normal node, two answers.
3. **Nothing is computed until something needs it.** A field that no geometry node consumes costs nothing, and Blender skips nodes whose results do not reach the output.

## 2.2 Domains and implicit interpolation

Every attribute lives on a domain: one value per element of that kind.

| Domain | Elements in a cube | Typical attributes |
| --- | --- | --- |
| Point | 8 | `position`, weights, per-vertex masks |
| Edge | 12 | crease, edge angle, sharp edges |
| Face | 6 | material index, face normal, `sharp_face` |
| Face corner | 24 | UV maps, split normals, color attributes |
| Spline (Curve) | per curve | resolution, cyclic |
| Instance | per instance | transforms, per-instance color |
| Layer | per Grease Pencil layer | layer opacity |

When a field evaluated on one domain reads an attribute stored on another, Blender converts it silently. That **implicit domain interpolation** averages: a point takes the mean of its adjacent faces, a face the mean of its corners' points, an edge the mean of its two faces, and so on. Converting toward a finer domain that is contained in the coarser one (face to corner) copies exactly; everything else averages. Booleans cannot average, so the manual's attributes page gives them their own rules: a face read on points is selected if any connected face was, a point read on faces only if all of its vertices were, and so on. Selections can therefore grow or shrink by one ring when they cross domains.

The script stores `1` on the top face of a cube and `0` on the others, then reads that face value on the other domains, and finally reads the point version back on faces.

```python
# file: ch02_domains.py
"""Chapter 2: domains, implicit interpolation and Capture Attribute, measured.

A cube has 8 points, 12 edges, 6 faces and 24 face corners. We mark its top
face, then read that face value on other domains and watch it blur.
"""
import bpy
import numpy as np
import adv_common as C
import ch02_gnkit as G

C.reset()
bpy.ops.mesh.primitive_cube_add(size=2.0)
cube = bpy.context.active_object

t = G.new_tree("DomainLab", inputs=[("Geometry", "GEOMETRY")])
IN, OUT = t.nodes["IN"], t.nodes["OUT"]

def store(geo_node, geo_key, name, domain, value_node, value_key):
    s = G.node(t, "GeometryNodeStoreNamedAttribute", data_type='FLOAT', domain=domain, Name=name)
    G.link(t, geo_node, geo_key, s, "Geometry")
    G.link(t, value_node, value_key, s, "Value", b_kind='VALUE')
    return s

def named(name):
    return G.node(t, "GeometryNodeInputNamedAttribute", data_type='FLOAT', Name=name)

# 1. top_face: evaluated on FACE, so Normal is each face's normal. 1 on the top face.
normal = G.node(t, "GeometryNodeInputNormal")
xyz = G.node(t, "ShaderNodeSeparateXYZ")
G.link(t, normal, "Normal", xyz, "Vector")
up = G.node(t, "FunctionNodeCompare", data_type='FLOAT', operation='GREATER_THAN')
G.link(t, xyz, "Z", up, "A", b_kind='VALUE')
sock_b = G.sock(up, "B", kind='VALUE'); sock_b.default_value = 0.9
s1 = store(IN, "Geometry", "top_face", 'FACE', up, "Result")
# 2. The same face value read on the POINT, CORNER and EDGE domains.
s2 = store(s1, "Geometry", "top_point", 'POINT', named("top_face"), "Attribute")
s3 = store(s2, "Geometry", "top_corner", 'CORNER', named("top_face"), "Attribute")
s4 = store(s3, "Geometry", "top_edge", 'EDGE', named("top_face"), "Attribute")
# 3. Round trip: the point value read back on faces. Each trip blurs again.
s5 = store(s4, "Geometry", "face_from_point", 'FACE', named("top_point"), "Attribute")

# 4. Capture Attribute: freeze height before moving the geometry up 1 m.
cap = G.node(t, "GeometryNodeCaptureAttribute", domain='POINT')
cap.capture_items.new('FLOAT', "Height")
pos = G.node(t, "GeometryNodeInputPosition")
pz = G.node(t, "ShaderNodeSeparateXYZ")
G.link(t, pos, "Position", pz, "Vector")
G.link(t, s5, "Geometry", cap, "Geometry")
G.link(t, pz, "Z", cap, "Height")
move = G.node(t, "GeometryNodeTransform")
G.sock(move, "Translation").default_value = (0, 0, 1)
G.link(t, cap, "Geometry", move, "Geometry")
pos2 = G.node(t, "GeometryNodeInputPosition")
pz2 = G.node(t, "ShaderNodeSeparateXYZ")
G.link(t, pos2, "Position", pz2, "Vector")
s6 = store(move, "Geometry", "height_captured", 'POINT', cap, "Height")
s7 = store(s6, "Geometry", "height_live", 'POINT', pz2, "Z")
G.link(t, s7, "Geometry", OUT, "Geometry")
G.arrange(t)
G.add_modifier(cube, t)

me = G.evaluated_mesh(cube)
print(f"cube: {len(me.vertices)} points, {len(me.edges)} edges, {len(me.polygons)} faces, "
      f"{len(me.loops)} corners")
print(f"{'attribute':16s} {'domain':7s} {'count':>5s}  distinct values (count)")
for name in ("top_face", "top_point", "top_corner", "top_edge", "face_from_point",
             "height_captured", "height_live"):
    a = me.attributes[name]
    vals, counts = np.unique(np.round(G.attr_array(me, name), 3), return_counts=True)
    pairs = ", ".join(f"{v:g} ({c})" for v, c in zip(vals, counts))
    print(f"{name:16s} {a.domain:7s} {len(a.data):5d}  {pairs}")
# Anonymous attributes (Capture's output) never reach the mesh by name.
hidden = [a.name for a in me.attributes if a.name.startswith(".")]
user = [a.name for a in me.attributes if not a.name.startswith(".") and a.name not in
        ("position", "sharp_face")]
print("Named attributes on the result:", ", ".join(user))
print("Internal attributes (dot prefix):", ", ".join(hidden))
G.clear(cube)
```
```text
cube: 8 points, 12 edges, 6 faces, 24 corners
attribute        domain  count  distinct values (count)
top_face         FACE        6  0 (5), 1 (1)
top_point        POINT       8  0 (4), 0.333 (4)
top_corner       CORNER     24  0 (20), 1 (4)
top_edge         EDGE       12  0 (8), 0.5 (4)
face_from_point  FACE        6  0 (1), 0.167 (4), 0.333 (1)
height_captured  POINT       8  -1 (4), 1 (4)
height_live      POINT       8  0 (4), 2 (4)
Named attributes on the result: UVMap, top_face, top_point, top_corner, top_edge, face_from_point, height_captured, height_live
Internal attributes (dot prefix): .select_vert, .select_edge, .select_poly, .uv_select_vert, .uv_select_edge, .uv_select_face, .edge_verts, .corner_vert, .corner_edge
```

Read the table row by row:

- `top_corner` is exact: the four corners of the top face get 1, all others 0. Face to corner is a copy.
- `top_point` is 0.333 on the four top vertices, because each vertex of a cube touches three faces and only one of them is the top.
- `top_edge` is 0.5 on the four top edges, because each edge separates the top face from one side face.
- `face_from_point` shows the round trip: the top face now reads 0.333 (the mean of four 0.333 points), and the side faces read 0.167 (two 0.333 points and two zeros). One trip through the point domain turned a crisp face mask into a gradient on every face that touches it.

That is the "why does my mask look blurred" problem in its purest form. It is also exactly what you want for some jobs (Section 2.7 uses edge-to-point averaging deliberately), so the skill is not avoiding interpolation but deciding where it happens. Two nodes give you control:

- **Evaluate on Domain** (`GeometryNodeFieldOnDomain` in Python) evaluates its input on a domain you choose and hands the result to the current context through interpolation. Use it to say "compute this per edge, then bring it to points".
- **Evaluate at Index** and **Sample Index** read values from specific elements instead of averaging, for when you need one element's value rather than a mean.

The last two rows show **Capture Attribute** at work: `height_captured` holds each point's Z before the Transform node moved the cube up 1 m, while `height_live` is the Position field evaluated after the move. The same Position node gives -1 and 1 at one point in the flow and 0 and 2 at another.

## 2.3 Named attributes, anonymous attributes and what survives

There are two ways to keep a value attached to geometry.

A **named attribute** is created by **Store Named Attribute** with a name and a domain. It is real data on the geometry: it shows in the Spreadsheet, it survives to the evaluated mesh, a material's **Attribute** node can read it by name, Python can read it from the evaluated mesh, and exporters can write it.

An **anonymous attribute** is created by Capture Attribute (and by outputs such as the Top or Side selections of an Extrude Mesh node). It has no name you can type; the link from the node's output to its consumers is its name. Blender propagates it through nodes that change topology (it interpolates or copies it to new elements, like any attribute) and deletes it as soon as nothing downstream needs it. That is why captured values never clutter the result: in the domain lab, the attribute list ends with the stored names and internal ones (those starting with a dot, such as `.edge_verts` and `.corner_vert`, which hold the mesh's topology), and nothing for the captured height.

Named attributes need discipline because they persist:

- **Prefix what the engine should receive with an underscore.** The glTF exporter's **Attributes** option exports only attributes whose names start with `_`, which makes the underscore a contract: `_wear` ships, `wear_debug` does not.
- **Choose the domain for the consumer.** Engines receive per-vertex data, so attributes for export belong on the point domain, or on the corner domain for color attributes. A face attribute exports only after interpolation.
- **Choose the type for the consumer.** A float mask (`FLOAT`) exports as a 32-bit scalar per vertex. A `BYTE_COLOR` stores four 8-bit channels and exports as a normalized color, a quarter of the memory of `FLOAT_COLOR`.
- **Remove scratch attributes** before the output with **Remove Named Attribute**, or never name them in the first place: capture them instead.

## 2.4 Capture Attribute

**Capture Attribute** evaluates a field on its input geometry and returns an anonymous attribute that rides along with the geometry. Wherever you later use its output, you get the captured values, even after the geometry has been moved, subdivided or extruded. In Blender 4.2 and later one Capture Attribute node can capture several fields at once; each one is an item on the node. From Python the items are on `node.capture_items`, and `capture_items.new('FLOAT', "Height")` adds a float item called Height, which also creates matching input and output sockets.

Use it whenever a value must be "as it was then":

- Capture the original Normal before a Set Position displaces the surface, then offset along the captured normal; otherwise every iteration reads the new, already-displaced normal.
- Capture an Index before Realize Instances or Mesh to Points, so you can still tell which source element a point came from.
- Capture an edge-angle mask before a Subdivide Mesh, because the subdivided surface has much smaller edge angles than the original.

Its **Domain** setting matters as much as the field. Capturing on Face and then using the value in a point context interpolates exactly as in section 2.2.

## 2.5 Instances versus realized geometry

Book one used instances for rivets and realized them before export. The difference in cost is large enough to drive design decisions, so measure it. The script places 10,000 bolts (an icosphere of 162 vertices) on a grid, then switches between leaving them as instances and realizing them, and reads the evaluated result through `evaluated_geometry()`, which returns the full geometry set including the instance component.

```python
# file: ch02_instances.py
"""Chapter 2: instances versus realized geometry, in counts, bytes and time.

10,000 bolts on a grid, once as instances and once realized into one mesh.
"""
import time
import bpy
import adv_common as C
import ch02_gnkit as G

C.reset()
ITEM = {"FLOAT": 4, "INT": 4, "BOOLEAN": 1, "INT8": 1, "FLOAT2": 8, "INT32_2D": 8,
        "FLOAT_VECTOR": 12, "FLOAT_COLOR": 16, "BYTE_COLOR": 4, "FLOAT4X4": 64,
        "QUATERNION": 16}

def nbytes(attributes):
    return sum(len(a.data) * ITEM[a.data_type] for a in attributes)

def rss_mb():
    with open("/proc/self/status") as fh:
        for line in fh:
            if line.startswith("VmRSS"):
                return int(line.split()[1]) / 1024

t = G.new_tree("BoltField", inputs=[("Geometry", "GEOMETRY"), ("Realize", "BOOL", False)])
IN, OUT = t.nodes["IN"], t.nodes["OUT"]
grid = G.node(t, "GeometryNodeMeshGrid", Size_X=50.0, Size_Y=50.0, Vertices_X=100, Vertices_Y=100)
pts = G.node(t, "GeometryNodeMeshToPoints")
bolt = G.node(t, "GeometryNodeMeshIcoSphere", Radius=0.1, Subdivisions=3)
inst = G.node(t, "GeometryNodeInstanceOnPoints")
realize = G.node(t, "GeometryNodeRealizeInstances")
switch = G.node(t, "GeometryNodeSwitch", input_type='GEOMETRY')
G.link(t, grid, "Mesh", pts, "Mesh")
G.link(t, pts, "Points", inst, "Points")
G.link(t, bolt, "Mesh", inst, "Instance")
G.link(t, inst, "Instances", realize, "Geometry")
G.link(t, inst, "Instances", switch, "False")
G.link(t, realize, "Geometry", switch, "True")
G.link(t, IN, "Realize", switch, "Switch")
G.link(t, switch, "Output", OUT, "Geometry")
G.arrange(t)

holder = C.mesh_object("BoltField", bpy.data.meshes.new("empty"))
mod = G.add_modifier(holder, t)
deps = bpy.context.evaluated_depsgraph_get()

for realize_on in (False, True):
    G.set_input(mod, "Realize", realize_on)
    before = rss_mb()
    t0 = time.perf_counter()
    deps.update()
    geo = holder.evaluated_get(deps).evaluated_geometry()
    dt = time.perf_counter() - t0
    if not realize_on:
        cloud = geo.instances_pointcloud()
        ref = geo.instance_references()[0]
        per = nbytes(cloud.attributes) / len(cloud.points)
        total = nbytes(cloud.attributes) + nbytes(ref.mesh.attributes)
        print(f"Instances: {len(cloud.points):,} transforms + 1 bolt mesh of "
              f"{len(ref.mesh.vertices)} verts / {len(ref.mesh.polygons)} faces")
        print(f"  per-instance data {per:.0f} bytes ({', '.join(a.name for a in cloud.attributes)})")
    else:
        me = geo.mesh
        total = nbytes(me.attributes) + 4 * (len(me.polygons) + 1)   # + face offsets
        print(f"Realized:  {len(me.vertices):,} verts, {len(me.polygons):,} faces, "
              f"{len(me.loops):,} corners in one mesh")
    print(f"  geometry data ~{total / 2**20:,.1f} MiB, evaluated in {dt * 1000:,.0f} ms, "
          f"process memory +{rss_mb() - before:,.0f} MiB")
```
```text
Instances: 10,000 transforms + 1 bolt mesh of 162 verts / 320 faces
  per-instance data 80 bytes (position, .reference_index, instance_transform)
  geometry data ~0.8 MiB, evaluated in 1 ms, process memory +0 MiB
Realized:  1,620,000 verts, 3,200,000 faces, 9,600,000 corners in one mesh
  geometry data ~165.0 MiB, evaluated in 38 ms, process memory +143 MiB
```

As instances, each bolt costs 80 bytes: a position, a reference index into the list of instanced geometries and a 4 x 4 transform matrix. The whole field is about 0.8 MiB and evaluates in about a millisecond. Realized, the same field is 1.62 million vertices and 3.2 million faces, about 165 MiB of attribute data, and the process grew by 143 MiB. That is a factor of about 200, and it grows with the detail of the instanced mesh, not with the number of instances.

What this means for game work:

- **Keep instances as long as you can inside Blender.** A tree that realizes early makes every later node work on millions of elements.
- **Realize before nodes that need real topology.** Merge by Distance, booleans, Edge Angle and most mesh operations ignore instances or need them realized.
- **Decide at export time, per engine.** If the engine supports GPU instancing and the exporter can write instances (chapter 4 probes the glTF exporter's `export_gpu_instances` option), shipping one mesh plus transforms is far smaller. If not, realize and pay for it once.
- **Watch the status bar.** With the memory and statistics display on (chapter 1), a careless Realize Instances shows up immediately.

## 2.6 Debugging with the Viewer node and the Spreadsheet

Two tools turn guessing into reading. Neither can run headless, so this section describes them; the scripts in this chapter print the same information from Python.

The **Viewer** node shows any geometry or field in the viewport without wiring it to the output. In the Geometry Node Editor, **Ctrl+Shift+click** a node to connect its first output to a Viewer (repeat to cycle through outputs). For a field, the viewport colors the geometry by the field's value, and the Viewer's **Domain** setting (Auto, Point, Edge, Face, Face Corner and the others) decides where it is evaluated, which makes interpolation visible: view the domain lab's `top_face` on Point and the top corners turn gray.

The **Spreadsheet** (shown by default in the Geometry Nodes workspace) lists every element of the evaluated geometry with every attribute as a column. Pick the domain on the left (Mesh > Vertex, Edge, Face, Face Corner; Instances; Point Cloud), choose **Evaluated**, **Original** or **Viewer Node** data in the header, and enable **Selected Only** to see only what is selected in Edit Mode. When a Viewer node is active, its field appears as an extra column named **Viewer**, which is the fastest way to read exact values.

A debugging routine that works:

1. Ctrl+Shift+click the last node whose output looks right, then the first one that looks wrong.
2. In the Spreadsheet, set the domain to the one the downstream node evaluates on, and read the Viewer column.
3. If a value is a fraction where you expected 0 or 1, look for implicit interpolation between those nodes, and move or add a **Evaluate on Domain** or **Capture Attribute**.

One Python detail when you read instances this way: the meshes inside a `GeometrySet` live only as long as the set itself. `geo.instance_references()[0].mesh` stored in a variable can be freed before you use it (a `ReferenceError: StructRNA of type Mesh has been removed`); keep the set in a variable first (`ref = geo.instance_references()[0]`, then `ref.mesh`).

From Python, the same check is `ob.evaluated_get(depsgraph).to_mesh()` and reading `mesh.attributes[name]` with `foreach_get`, which the helper kit wraps as `G.evaluated_mesh()` and `G.attr_array()`.

## 2.7 Building node trees from Python robustly

Book one built its rivet tree with `node.inputs["Density"]` and plain names. That is fine for a demo; for a tool that must keep working across a team and a version upgrade, three rules help.

**Find sockets by identifier.** Every socket has a `name` (what the UI shows) and an `identifier` (stable and unique on the node). Several common nodes repeat names: the Math node has three inputs named Value, the Mix node four named A and four named B (one per data type), Map Range two of each range input. The survey below adds every node type a Geometry Nodes tree accepts in 5.3.1 and lists those with repeated input names.

```python
# file: ch02_sockets.py
"""Chapter 2: why scripts must find sockets by identifier, not by name.

Adds every node type that a Geometry Nodes tree accepts and counts the ones
whose inputs repeat a name. node.inputs["Name"] silently returns the first.
"""
from collections import Counter
import bpy
import adv_common as C
import ch02_gnkit as G

C.reset()
tree = bpy.data.node_groups.new("Probe", "GeometryNodeTree")
added, dupes = 0, {}
for name in dir(bpy.types):
    if not name.startswith(("GeometryNode", "FunctionNode", "ShaderNode", "Node")):
        continue
    try:
        n = tree.nodes.new(name)
    except RuntimeError:            # not allowed in this tree type (or abstract)
        continue
    added += 1
    names = Counter(s.name for s in n.inputs if s.name)
    rep = {k: c for k, c in names.items() if c > 1}
    if rep:
        dupes[name] = rep
    tree.nodes.remove(n)
print(f"Node types a Geometry Nodes tree accepts: {added}")
print(f"Types with repeated input names: {len(dupes)}")
for name, rep in sorted(dupes.items()):
    print(f"  {name:28s} {rep}")

# Trap 1: two visible inputs share a name. inputs["Value"] is always the first.
m = tree.nodes.new("ShaderNodeMath")
m.operation = 'POWER'
print("Math (Power): inputs['Value'] ->", m.inputs["Value"].identifier,
      "| exponent is", G.sock(m, "Value_001").identifier)
# Trap 2: same name, different type, only one shown. 5.3 returns the enabled one,
# but older builds and some nodes do not; ask for the type explicitly.
mr = tree.nodes.new("ShaderNodeMapRange")
mr.data_type = 'FLOAT_VECTOR'
print("Vector Map Range: inputs['From Min'] ->", mr.inputs["From Min"].identifier,
      "| G.sock(kind='VECTOR') ->", G.sock(mr, "From Min", kind='VECTOR').identifier)

# Interface identifiers survive renames; names do not.
t = G.new_tree("RenameTest", inputs=[("Geometry", "GEOMETRY"), ("Density", "FLOAT", 10.0)])
item = t.interface.items_tree["Density"]
ident = item.identifier
item.name = "Bolts per m2"
print(f"Renamed 'Density' to '{item.name}': identifier still {ident!r} -> "
      f"{t.interface.items_tree[item.name].identifier!r}")
```
```text
Node types a Geometry Nodes tree accepts: 380
Types with repeated input names: 9
  FunctionNodeBooleanMath      {'Boolean': 2}
  FunctionNodeIntegerMath      {'Value': 3}
  FunctionNodeMatrixMultiply   {'Matrix': 2}
  GeometryNodeTrimCurve        {'Start': 2, 'End': 2}
  ShaderNodeMapRange           {'From Min': 2, 'From Max': 2, 'To Min': 2, 'To Max': 2, 'Steps': 2}
  ShaderNodeMath               {'Value': 3}
  ShaderNodeMix                {'Factor': 2, 'A': 4, 'B': 4}
  ShaderNodeTexGabor           {'Orientation': 2}
  ShaderNodeVectorMath         {'Vector': 3}
Math (Power): inputs['Value'] -> Value | exponent is Value_001
Vector Map Range: inputs['From Min'] -> From_Min_FLOAT3 | G.sock(kind='VECTOR') -> From_Min_FLOAT3
Renamed 'Density' to 'Bolts per m2': identifier still 'Socket_1' -> 'Socket_1'
```

For the Math node, `inputs["Value"]` is always the first input; the second operand (the exponent of Power) is only reachable as `Value_001`. For type-switched nodes such as Map Range and Mix, 5.3.1 returns the enabled socket when you look up a repeated name, but that is easy to break by changing `data_type` after the lookup, so ask for the type explicitly.

**Create the interface through `tree.interface`.** `tree.interface.new_socket(name, in_out="INPUT", socket_type="NodeSocketFloat")` returns an interface item whose `identifier` (`Socket_1` and so on) stays fixed when an artist renames the input, as the last line of the output shows. Set `default_value`, `min_value`, `max_value` and `subtype` on the item; an angle input with `subtype = 'ANGLE'` shows degrees in the UI while storing radians.

**Set modifier inputs through `mod.properties.inputs` (5.3).** As book one's section 16.2 found, `mod["Socket_1"] = value` raises a TypeError in 5.3. Look the input up by the interface item's identifier: `getattr(mod.properties.inputs, item.identifier).value = 40.0`, then tag the object for update.

The helper kit used for the rest of Geometry Nodes in this book packages those rules in about a hundred lines:

```python
# file: ch02_gnkit.py
"""Chapter 2: a small kit for building Geometry Nodes trees from Python.

Chapters 2 to 4 import it. Three rules make generated trees survive Blender
updates: find sockets by identifier (names repeat and get renamed), create the
interface through tree.interface, and set modifier inputs through
mod.properties.inputs (Blender 5.3).
"""
import bpy
import numpy as np

SOCKET = {"GEOMETRY": "NodeSocketGeometry", "FLOAT": "NodeSocketFloat",
          "INT": "NodeSocketInt", "BOOL": "NodeSocketBool",
          "VECTOR": "NodeSocketVector", "COLOR": "NodeSocketColor",
          "MENU": "NodeSocketMenu", "OBJECT": "NodeSocketObject",
          "MATERIAL": "NodeSocketMaterial", "STRING": "NodeSocketString"}


def new_tree(name, inputs=(), outputs=(("Geometry", "GEOMETRY"),), modifier=True):
    """inputs: (name, kind, default, min, max) tuples; the first is usually Geometry."""
    old = bpy.data.node_groups.get(name)
    if old:
        bpy.data.node_groups.remove(old)
    tree = bpy.data.node_groups.new(name, "GeometryNodeTree")
    tree.is_modifier = modifier
    for spec in inputs:
        nm, kind, *rest = spec
        item = tree.interface.new_socket(nm, in_out="INPUT", socket_type=SOCKET[kind])
        if rest and rest[0] is not None:
            item.default_value = rest[0]
        if len(rest) > 2:
            item.min_value, item.max_value = rest[1], rest[2]
    for nm, kind in outputs:
        tree.interface.new_socket(nm, in_out="OUTPUT", socket_type=SOCKET[kind])
    tree.nodes.new("NodeGroupInput").name = "IN"
    tree.nodes.new("NodeGroupOutput").name = "OUT"
    return tree


def sock(node, key, out=False, kind=None):
    """A socket by identifier first, then by name; kind filters by socket type
    ('VALUE', 'VECTOR', ...) and skips sockets hidden by the node's mode."""
    pool = node.outputs if out else node.inputs
    for attr in ("identifier", "name"):
        hits = [s for s in pool if getattr(s, attr) == key and (kind is None or s.type == kind)]
        visible = [s for s in hits if s.enabled]
        if visible or hits:
            return (visible or hits)[0]
    have = [(s.name, s.identifier, s.type) for s in pool]
    raise KeyError(f"{node.bl_idname}: no {'output' if out else 'input'} {key!r} ({kind}); has {have}")


def node(tree, idname, **props):
    """Add a node; keyword props set node properties (data_type=...) or, when the
    key names an input socket (spaces as underscores), its default value."""
    n = tree.nodes.new(idname)
    for k, v in props.items():
        if k in n.bl_rna.properties:
            setattr(n, k, v)
        else:
            sock(n, k.replace("_", " ")).default_value = v
    return n


def link(tree, a, a_key, b, b_key, a_kind=None, b_kind=None):
    tree.links.new(sock(a, a_key, out=True, kind=a_kind), sock(b, b_key, kind=b_kind))


def arrange(tree, dx=220, dy=180):
    """Place nodes in columns by their distance from the Group Input."""
    depth = {n: 0 for n in tree.nodes}
    for _ in range(len(tree.nodes)):
        for l in tree.links:
            depth[l.to_node] = max(depth[l.to_node], depth[l.from_node] + 1)
    rows = {}
    for n, d in depth.items():
        n.location = (d * dx, -rows.setdefault(d, 0) * dy)
        rows[d] += 1


def add_modifier(ob, tree, name=None):
    mod = ob.modifiers.new(name or tree.name, "NODES")
    mod.node_group = tree
    return mod


def set_input(mod, name, value):
    """Set a modifier input by its interface name (5.3: mod.properties.inputs)."""
    for item in mod.node_group.interface.items_tree:
        if item.item_type == "SOCKET" and item.in_out == "INPUT" and item.name == name:
            getattr(mod.properties.inputs, item.identifier).value = value
            mod.id_data.update_tag()
            return
    raise KeyError(f"{mod.node_group.name} has no input {name!r}")


def evaluated_mesh(ob):
    """A temporary copy of the evaluated mesh. Call clear(ob) when done."""
    deps = bpy.context.evaluated_depsgraph_get()
    return ob.evaluated_get(deps).to_mesh()


def clear(ob):
    ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh_clear()


def attr_array(mesh, name):
    """Read a named float/int/vector/color attribute into a NumPy array."""
    a = mesh.attributes[name]
    width = {"FLOAT": 1, "INT": 1, "BOOLEAN": 1, "INT8": 1, "FLOAT2": 2,
             "FLOAT_VECTOR": 3, "FLOAT_COLOR": 4, "BYTE_COLOR": 4}[a.data_type]
    field = {"FLOAT_VECTOR": "vector", "FLOAT2": "vector", "FLOAT_COLOR": "color",
             "BYTE_COLOR": "color"}.get(a.data_type, "value")
    out = np.zeros(len(a.data) * width, dtype=np.float32)
    if a.data_type in ("INT", "BOOLEAN", "INT8"):
        out = np.zeros(len(a.data), dtype=np.int32 if a.data_type != "BOOLEAN" else bool)
    a.data.foreach_get(field, out)
    return out.reshape(-1, width) if width > 1 else out
```

`G.sock(node, key, out=False, kind=None)` tries the identifier first, then the name, filtered by socket type and preferring enabled sockets, and raises an error that lists every socket the node has when nothing matches, which is the error message you want when Blender adds or renames a socket. `G.node()` adds a node and sets properties or input defaults in one call. `G.set_input()` sets a modifier input by the name an artist sees. `G.arrange()` lays the tree out in columns so a generated tree is readable when someone opens it. It is deliberately small: anything bigger becomes a framework that has to be maintained alongside Blender's API.

## 2.8 Running project: the ScrapWear node group

Scrap metal in a game reads as scrap because of two cues: paint chipped off the convex edges, and dirt packed into the concave ones. Painting both by hand on hundreds of props is not an option, and baking them per asset (book one's chapter 8) needs a high-poly source. A node group can derive both from geometry, store them as attributes, and leave the look to the material and the engine.

The plan:

1. **Edge angle per edge.** The **Edge Angle** node's **Signed Angle** output is positive on convex edges and negative on concave ones (unsigned angle cannot tell them apart). On the test bracket, the edges come out at exactly +90, 0 and -90 degrees.
2. **Ramp per edge.** Map the angle from the **Edge Angle** threshold to threshold + 45 degrees onto 0..1, separately for convex (sign +1) and concave (sign -1).
3. **Move to points, deliberately.** A **Evaluate on Domain** set to Edge wraps the finished ramp, so the 0..1 value is computed per edge and only then averaged onto points. A vertex on a hard edge has two creased edges and two flat ones, so it averages to 0.5; multiplying by 2 restores 1.
4. **Spread.** **Blur Attribute** smooths the point values over neighboring vertices for a configurable number of iterations, widening the worn band.
5. **Break it up.** Object-space Noise multiplies the convex value so the chips are uneven.
6. **Store for every consumer.** `_wear` and `_grime` as point floats (exported as custom attributes) and `WearMask` as a corner byte color (red = wear, green = grime) for engines and shaders that only read vertex color `COLOR_0`.

Step 3 is where this chapter's theory pays off, because the first version of the tree got it wrong. It put Evaluate on Domain directly after Edge Angle and did the threshold math afterwards. The math then ran in the point context, on angles that had already been averaged: a vertex on a 90 degree edge saw 45 degrees. Wear came out weak (a maximum of 0.78 at a 25 degree threshold) and, worse, depended on the threshold in a way no artist would expect (the maximum fell to 0.39 at 45 degrees, although every edge on the bracket is 90). Moving Evaluate on Domain after the Map Range, so interpolation happens once on the final value, fixed both. When a mask depends on a threshold, threshold before you interpolate.

```python
# file: ch02_wear.py
"""Chapter 2 project: the ScrapWear node group.

Tags scrap metal with per-vertex wear (convex edges, where paint chips) and
grime (concave edges, where dirt collects). A material and the glTF exporter
both read the result. Prints attribute statistics from the evaluated mesh.
"""
import json
import math
import struct
import bpy
import bmesh
import numpy as np
import adv_common as C
import ch02_gnkit as G


def build_scrap_wear():
    t = G.new_tree("ScrapWear", inputs=[
        ("Geometry", "GEOMETRY"),
        ("Edge Angle", "FLOAT", math.radians(25), 0.0, math.pi),   # radians: shows as degrees
        ("Spread", "INT", 2, 0, 20),
        ("Breakup", "FLOAT", 0.6, 0.0, 1.0),
        ("Noise Scale", "FLOAT", 6.0, 0.1, 100.0),
    ])
    t.interface.items_tree["Edge Angle"].subtype = 'ANGLE'
    IN, OUT = t.nodes["IN"], t.nodes["OUT"]
    N = lambda idname, **kw: G.node(t, idname, **kw)

    # Signed edge angle: positive on convex edges, negative on concave ones.
    angle = N("GeometryNodeInputMeshEdgeAngle")

    def ramp(sign):
        # sign * angle mapped from [threshold, threshold + 45 deg] to [0, 1],
        # all evaluated per EDGE. Only the finished 0..1 value moves to points.
        mul = N("ShaderNodeMath", operation='MULTIPLY')
        G.link(t, angle, "Signed Angle", mul, "Value")
        G.sock(mul, "Value_001").default_value = sign
        rng = N("ShaderNodeMapRange", clamp=True)
        G.link(t, mul, "Value", rng, "Value")
        G.link(t, IN, "Edge Angle", rng, "From Min", b_kind='VALUE')
        add = N("ShaderNodeMath", operation='ADD')
        G.link(t, IN, "Edge Angle", add, "Value")
        G.sock(add, "Value_001").default_value = math.radians(45)
        G.link(t, add, "Value", rng, "From Max", b_kind='VALUE')
        on_edge = N("GeometryNodeFieldOnDomain", domain='EDGE', data_type='FLOAT')
        G.link(t, rng, "Result", on_edge, "Value")
        # Blur spreads the edge value over neighbouring points (POINT domain).
        blur = N("GeometryNodeBlurAttribute", data_type='FLOAT')
        G.link(t, on_edge, "Value", blur, "Value")
        G.link(t, IN, "Spread", blur, "Iterations")
        # A point on a hard edge averages 2 creased and 2 flat edges, so x2 restores 1.
        boost = N("ShaderNodeMath", operation='MULTIPLY', use_clamp=True)
        G.link(t, blur, "Value", boost, "Value")
        G.sock(boost, "Value_001").default_value = 2.0
        return boost

    convex, concave = ramp(1.0), ramp(-1.0)

    # Break up the wear with object-space noise so edges chip unevenly.
    noise = N("ShaderNodeTexNoise", noise_dimensions='3D')
    G.link(t, IN, "Noise Scale", noise, "Scale")
    breakup = N("ShaderNodeMapRange", clamp=True)
    G.link(t, noise, "Fac", breakup, "Value")
    G.sock(breakup, "From Min").default_value = 0.35
    G.sock(breakup, "From Max").default_value = 0.65
    mix = N("ShaderNodeMix", data_type='FLOAT')
    G.link(t, IN, "Breakup", mix, "Factor_Float")
    G.sock(mix, "A_Float").default_value = 1.0
    G.link(t, breakup, "Result", mix, "B_Float")
    wear2 = N("ShaderNodeMath", operation='MULTIPLY', use_clamp=True)
    G.link(t, convex, "Value", wear2, "Value")
    G.link(t, mix, "Result", wear2, "Value_001")

    # Store: two float attributes (exported as custom attributes because of the
    # underscore) and one byte color for engines that only read COLOR_0.
    s_wear = N("GeometryNodeStoreNamedAttribute", data_type='FLOAT', domain='POINT', Name="_wear")
    G.link(t, IN, "Geometry", s_wear, "Geometry")
    G.link(t, wear2, "Value", s_wear, "Value", b_kind='VALUE')
    s_grime = N("GeometryNodeStoreNamedAttribute", data_type='FLOAT', domain='POINT', Name="_grime")
    G.link(t, s_wear, "Geometry", s_grime, "Geometry")
    G.link(t, concave, "Value", s_grime, "Value", b_kind='VALUE')
    col = N("FunctionNodeCombineColor")
    G.link(t, wear2, "Value", col, "Red")
    G.link(t, concave, "Value", col, "Green")
    s_col = N("GeometryNodeStoreNamedAttribute", data_type='BYTE_COLOR', domain='CORNER', Name="WearMask")
    G.link(t, s_grime, "Geometry", s_col, "Geometry")
    G.link(t, col, "Color", s_col, "Value", b_kind='RGBA')
    G.link(t, s_col, "Geometry", OUT, "Geometry")
    G.arrange(t)
    return t


def make_scrap_plate(cell=0.04):
    """An L-shaped bracket of even quads: convex outer edges, one concave corner.

    The profile is a grid of square cells with the corner cut away, extruded
    along Y and sliced into rows, so every face is a near-square quad.
    """
    nx, nz, keep = 20, 12, 3          # 0.8 m x 0.48 m profile, 0.12 m thick arms
    bm = bmesh.new()
    vid = {}
    def v(i, k):
        if (i, k) not in vid:
            vid[i, k] = bm.verts.new((i * cell - 0.4, -0.25, k * cell))
        return vid[i, k]
    for i in range(nx):
        for k in range(nz):
            if i < keep or k < keep:                       # the two arms of the L
                bm.faces.new((v(i, k), v(i, k + 1), v(i + 1, k + 1), v(i + 1, k)))
    ext = bmesh.ops.extrude_face_region(bm, geom=bm.faces[:])
    bmesh.ops.translate(bm, vec=(0, 0.5, 0),
                        verts=[e for e in ext["geom"] if isinstance(e, bmesh.types.BMVert)])
    for row in range(1, 12):                               # rows along the extrusion
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, -0.25 + row * 0.5 / 12, 0),
                               plane_no=(0, 1, 0))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return C.mesh_object("SM_ScrapBracket", bm)


def main():
    C.reset()
    plate = make_scrap_plate()
    tree = build_scrap_wear()
    mod = G.add_modifier(plate, tree)

    me = G.evaluated_mesh(plate)
    print(f"Evaluated mesh: {len(me.vertices)} verts, {len(me.polygons)} faces")
    for name in ("_wear", "_grime"):
        v = G.attr_array(me, name)
        print(f"{name:7s} {me.attributes[name].domain:5s} min {v.min():.2f} max {v.max():.2f} "
              f"mean {v.mean():.3f}  >0.5 on {np.mean(v > 0.5) * 100:4.1f}% of points")
    c = G.attr_array(me, "WearMask")
    print(f"WearMask {me.attributes['WearMask'].domain} {me.attributes['WearMask'].data_type}: "
          f"{len(c)} corners, mean R {c[:, 0].mean():.3f} G {c[:, 1].mean():.3f}")
    G.clear(plate)

    # Spread is a modifier input: wider, softer wear as the blur iterates.
    for spread in (0, 2, 6):
        G.set_input(mod, "Spread", spread)
        me = G.evaluated_mesh(plate)
        w = G.attr_array(me, "_wear")
        print(f"Spread {spread}: max {w.max():.2f}, mean {w.mean():.3f}, "
              f"worn (>0.1) on {np.mean(w > 0.1) * 100:4.1f}% of points")
        G.clear(plate)
    G.set_input(mod, "Spread", 2)

    # A material that reads the attributes: chipped orange paint over bare steel.
    mat = bpy.data.materials.new("M_ScrapPaint")
    C.bsdf_color(mat, (0.8, 0.25, 0.05), 0.55)
    nt = mat.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    attr = nt.nodes.new("ShaderNodeAttribute"); attr.attribute_name = "_wear"
    grime = nt.nodes.new("ShaderNodeAttribute"); grime.attribute_name = "_grime"
    paint = nt.nodes.new("ShaderNodeMix"); paint.data_type = 'RGBA'
    G.sock(paint, "A_Color").default_value = (0.8, 0.25, 0.05, 1)
    G.sock(paint, "B_Color").default_value = (0.55, 0.55, 0.57, 1)
    # The vertex mask is soft; the shader sharpens it into chipped paint.
    sharpen = nt.nodes.new("ShaderNodeMapRange")
    G.sock(sharpen, "From Min").default_value, G.sock(sharpen, "From Max").default_value = 0.3, 0.45
    nt.links.new(attr.outputs["Fac"], G.sock(sharpen, "Value"))
    nt.links.new(G.sock(sharpen, "Result", out=True), G.sock(paint, "Factor_Float"))
    dirt = nt.nodes.new("ShaderNodeMix"); dirt.data_type = 'RGBA'
    nt.links.new(G.sock(paint, "Result", out=True, kind='RGBA'), G.sock(dirt, "A_Color"))
    G.sock(dirt, "B_Color").default_value = (0.06, 0.05, 0.04, 1)
    dirty = nt.nodes.new("ShaderNodeMapRange")
    G.sock(dirty, "From Min").default_value, G.sock(dirty, "From Max").default_value = 0.05, 0.2
    nt.links.new(grime.outputs["Fac"], G.sock(dirty, "Value"))
    nt.links.new(G.sock(dirty, "Result", out=True), G.sock(dirt, "Factor_Float"))
    nt.links.new(G.sock(dirt, "Result", out=True, kind='RGBA'), bsdf.inputs["Base Color"])
    nt.links.new(G.sock(sharpen, "Result", out=True), bsdf.inputs["Metallic"])
    plate.data.materials.append(mat)

    # Export: Apply Modifiers bakes the tree; Attributes exports names starting with "_".
    path = C.work("scrap_bracket.glb")
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', export_apply=True,
                              export_attributes=True, export_vertex_color='NAME',
                              export_vertex_color_name="WearMask")
    with open(path, "rb") as f:
        f.read(12)
        n, _ = struct.unpack("<I4s", f.read(8))
        gltf = json.loads(f.read(n))
    prim = gltf["meshes"][0]["primitives"][0]
    print("glTF primitive attributes:", ", ".join(sorted(prim["attributes"])))
    acc = gltf["accessors"][prim["attributes"]["COLOR_0"]]
    print(f"COLOR_0: {acc['count']} x {acc['type']}, component type {acc['componentType']}"
          f"{', normalized' if acc.get('normalized') else ''}")

    C.studio(target=(0, 0, 0.2), distance=2.0, height=0.9, lens=60)
    for light in bpy.data.lights:          # the studio rig is sized for a 1.7 m mech
        light.energy *= 0.3
    plate.rotation_euler = (0, 0, math.radians(-120))
    C.render(C.image("fig_ch02_scrap_wear.png"), res=(960, 640), samples=48)
    print("Rendered fig_ch02_scrap_wear.png")


if __name__ == "__main__":     # other scripts import the two builders above
    main()
```
```text
Evaluated mesh: 944 verts, 942 faces
_wear   POINT min 0.00 max 0.83 mean 0.144  >0.5 on  2.9% of points
_grime  POINT min 0.00 max 0.44 mean 0.013  >0.5 on  0.0% of points
WearMask CORNER BYTE_COLOR: 3768 corners, mean R 0.139 G 0.013
Spread 0: max 1.00, mean 0.136, worn (>0.1) on 19.4% of points
Spread 2: max 0.83, mean 0.144, worn (>0.1) on 52.2% of points
Spread 6: max 0.59, mean 0.144, worn (>0.1) on 58.4% of points
glTF primitive attributes: COLOR_0, NORMAL, POSITION, _GRIME, _WEAR
COLOR_0: 1600 x VEC4, component type 5123, normalized
Rendered fig_ch02_scrap_wear.png
```

What the output tells you:

- The bracket's evaluated mesh has 944 vertices. About 3 percent of them are fully worn (above 0.5) at the default Spread of 2, concentrated on the outer edges; grime peaks at 0.44 along the single concave corner.
- **Spread** trades sharpness for coverage: at 0 the hard edges reach exactly 1.0 and 19 percent of points are touched; at 6 more than half the points carry some wear but nothing exceeds 0.59. The material, not the attribute, should decide the final edge, so keep the attribute soft and sharpen in the shader.
- The glTF primitive carries `_WEAR` and `_GRIME` (the exporter upper-cases custom attribute names) plus `COLOR_0`, which came from `WearMask` because the export used `export_vertex_color='NAME'` with that name. The exporter wrote the color as normalized 16-bit unsigned integers (component type 5123).
- `COLOR_0` has 1,600 entries for a 944-vertex mesh. As book one's section 5.6 explained, glTF splits vertices wherever corner data differs; here the flat-shaded hard edges split normals, and every split vertex carries its own color.

The material shows the consuming side. Two **Attribute** nodes read `_wear` and `_grime` by name; Map Range nodes sharpen the soft masks into crisp chips (wear from 0.3 to 0.45) and a grime band (0.05 to 0.2); the wear mask also drives Metallic, so chipped areas read as bare steel.

<figure markdown="span">
  ![The ScrapWear group on the L-shaped test bracket: paint chipped from the convex edges, grime in the concave corner. All of it comes from vertex attributes the node group computed from edge angles.](images/blender-advanced/fig_ch02_scrap_wear.png){ loading=lazy }
  <figcaption>The ScrapWear group on the L-shaped test bracket: paint chipped from the convex edges, grime in the concave corner. All of it comes from vertex attributes the node group computed from edge angles.</figcaption>
</figure>

In the engine, the same split applies. The exported mesh carries the masks; the engine's material decides how they look, which lets one scrap material serve every prop in the outpost. Vertex masks are resolution-dependent: on a bracket with 4 cm quads they look soft, which is why the bracket was built from even quads. On a sparse game mesh, bake the masks to a texture instead (book one's chapter 8), or use them only for broad effects such as dirt gradients.

## 2.9 Walkthrough: building ScrapWear by hand

Building the group once in the UI makes the script easy to read and shows the Viewer node in action.

1. Add a cube, enter Edit Mode, and give it some convex and concave edges: select the top face, **E** to extrude up 0.5, then **I** to inset and **E** to extrude down 0.3 into a recess. Tab back to Object Mode.
2. Switch to the **Geometry Nodes** workspace and click **New** in the node editor header. The editor shows Group Input and Group Output linked by Geometry.
3. Open the sidebar (**N**), **Group** tab. Add inputs with the **+** button: Edge Angle (Float, set its Subtype to Angle, default 25), Spread (Integer, default 2, minimum 0). They appear on the modifier in the Properties editor.
4. **Shift+A > Mesh > Read > Edge Angle**. Add **Shift+A > Utilities > Math > Map Range**, enable **Clamp**, and connect Signed Angle to Value, the Edge Angle input to From Min, and a Math Add node (Edge Angle + 45 degrees, typed as `0.785398` radians) to From Max.
5. **Shift+A > Utilities > Field > Evaluate on Domain**, set Domain to **Edge**, and connect Map Range's Result into it.
6. Ctrl+Shift+click the Evaluate on Domain node. A Viewer appears and the viewport colors the mesh: convex edges bright, everything else dark. In the Spreadsheet, set the domain to **Edge**: the Viewer column reads 1 on convex edges and 0 elsewhere.
7. Set the Viewer node's Domain to **Point** and read the Spreadsheet's Vertex domain: vertices on hard edges read 0.5. That is the interpolation from section 2.2, happening exactly where you chose.
8. Add **Shift+A > Attribute > Blur Attribute**, connect Evaluate on Domain to Value and the Spread input to Iterations, then a Math Multiply by 2 with **Clamp** on.
9. Add **Shift+A > Attribute > Store Named Attribute**, set it to Float and Point, name it `_wear`, connect the Group Input's Geometry to its Geometry, the Multiply result to Value, and its Geometry output to the Group Output.
10. In the Spreadsheet, choose **Evaluated** data and the Vertex domain: a `_wear` column appears. Change Spread on the modifier and watch the column and the Viewer coloring update.
11. Repeat steps 4 to 9 with the Math node set to multiply the angle by -1 for the concave `_grime` attribute, or duplicate the nodes with **Shift+D** and add the multiply.

## 2.10 Common mistakes

| Mistake | Symptom | Fix |
| --- | --- | --- |
| Thresholding after implicit interpolation | Masks are weak, never reach 1, and react oddly to the threshold | Compute and threshold on the source domain, then move the final value with Evaluate on Domain |
| Reading a face attribute on points without thinking | Crisp masks turn into soft gradients that spread to neighboring faces | Store on the domain the consumer needs; use the corner domain for crisp per-face colors |
| Expecting a captured value to update | Values look frozen after the geometry changes | That is the point of Capture Attribute; read the live field where you need the current value |
| Naming every intermediate value | The exported file carries dozens of debug attributes | Capture instead of storing, remove scratch names, export only `_`-prefixed attributes |
| `node.inputs["Value"]` on Math, Mix or Vector Math | The wrong operand is set or linked, with no error | Use identifiers (`Value_001`) or the kit's `G.sock(..., kind=...)` |
| `mod["Socket_1"] = value` in 5.3 | TypeError about id properties | `getattr(mod.properties.inputs, identifier).value = value` |
| Realizing instances early in a tree | Slow evaluation and memory spikes | Keep instances until a node needs real topology |
| Exporting without Apply Modifiers | The engine gets the input mesh without attributes | `export_apply=True`; check the glTF for `_` attributes |
| Unsigned Edge Angle for wear | Inside corners chip like outside edges | Use Signed Angle: positive is convex, negative concave |

## 2.11 Pro tips

- Keep a "domain lab" file like the first script: a cube and a few Store nodes. When a tree misbehaves, rebuild the suspect part there with eight points instead of eight thousand.
- Name stored attributes for their consumer: `_wear` for the engine, `WearMask` for a color channel, `dbg_` for anything you plan to delete.
- When a value must travel through a topology change, capture it first; when it must travel between domains, decide where with Evaluate on Domain. Those two nodes fix most data-flow bugs.
- Sharpen masks in the shader, not in the attribute. Soft attributes survive decimation and LODs; crisp ones alias.
- From Python, read evaluated results with `evaluated_geometry()` when instances are involved; `to_mesh()` only sees realized meshes.
- Print the full socket list (`[(s.name, s.identifier, s.type) for s in node.inputs]`) the first time you script a node type. It takes ten seconds and prevents an afternoon of debugging.

## Exercises

1. **Domain predictions.** Before running anything, predict the values of `top_point`, `top_edge` and `face_from_point` for a cylinder with 8 sides whose top cap is marked instead of a cube's top face. Then change the domain lab script to use `primitive_cylinder_add(vertices=8)` and compare. Expected: top-rim vertices touch three faces (cap and two sides), so they read 0.333 as on the cube.
2. **Capture the normal.** Write a tree that makes an icosphere (radius 1, 4 subdivisions), stores its original positions as a `rest` attribute, then displaces each point along its normal by noise times 0.1 using Set Position, twice in a row. Build it once with the normal captured before the first displacement and once with the live Normal field. For both, print the mean radius and the mean angle between each point's final position and its `rest` position. Expected: the radii are almost the same, but the live-normal version slides points sideways many times more, because the second displacement follows normals the first one has already bent.
3. **Bevel versus wear.** Add a Bevel modifier (1 segment, width 0.02) to the bracket before ScrapWear and print the mean `_wear`. Explain the result using the signed edge angles of a 90 degree corner after a one-segment bevel, then fix it without removing the bevel. Expected: the 90 degree edges become pairs of 45 degree edges, so a 25 degree threshold ramps them only to about 0.44; lowering the threshold or moving ScrapWear before the Bevel restores full wear.
4. **Viewer reading.** In the walkthrough tree, use the Viewer node and the Spreadsheet to find the vertex with the highest `_grime` and report its index and value; then report how many vertices have `_wear` above 0.5 by enabling a row filter in the Spreadsheet. Check the count against the script's percentage.
5. **Instance budget.** Extend the instances script to time and size three variants: 10,000 instances of a 12-vertex icosphere, 10,000 of a 642-vertex icosphere, and 1,000 of the 642-vertex one. Print a table of instance bytes, realized bytes and the ratio. Expected: the instance cost stays at 80 bytes each regardless of the mesh, while the realized cost scales with vertices times instances.
