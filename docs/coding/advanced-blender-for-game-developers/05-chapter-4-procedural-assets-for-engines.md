# Chapter 4: Procedural assets for engines


A Geometry Nodes tree that looks good in the viewport is a sketch. A generator that ships assets to an engine is a contract: the same inputs always give the same mesh, every input has a range that cannot break the result, the output fits a triangle budget at every level of detail, it comes with a collision mesh, its UVs work with the project's materials, and the exported file carries what the engine needs and nothing else. Writing to that contract is what separates a procedural toy from a tool that a level designer can use for the whole project.

This chapter builds three generators for the Scrapyard Outpost to that standard: **ScrapPile**, a mound of scrap pieces with LODs and collision from one tree; **PipeRun**, which turns a poly curve into a pipe with bends, flanges, supports and correct UVs; and **OutpostShell**, a hut on the modular 2 m grid with a door and seeded windows. Then it runs them in batch: several seeds, budget checks and one `.glb` per variant, and it probes what the glTF exporter does with instances. The helper kit from chapter 2 is imported as `G`; the three generators are modules (`ch04_pile.py`, `ch04_pipe.py`, `ch04_outpost.py`) that the export and figure scripts import, and each runs a demo when executed directly.

## 4.1 The generator contract

| Promise | What it means | How the chapter's generators keep it |
| --- | --- | --- |
| Deterministic | Same inputs, same vertices, same file bytes | Random values keyed by Index or by a semantic key, plus a Seed input; hashes and file digests compared in scripts |
| Bounded inputs | No input value produces broken geometry | `min_value` and `max_value` on every interface item; Limit Radius on fillets; warnings for impossible combinations |
| Budgeted | Triangles per LOD within the project's limits | A Tri Budget input with a Warning node; a batch check that fails the export |
| LODs in step | LOD1 and LOD2 are the same object, simplified | One tree, a Detail menu; culling keyed like everything else |
| Collision | A cheap physics shape that matches the render mesh | An Output menu that swaps pieces for boxes with the same transforms |
| Engine-ready data | UVs, one material, no scratch attributes | UV maps stored as corner FLOAT2 attributes, Set Material, Remove Named Attribute |
| Named for import | The engine knows what each object is | `_LOD0` suffixes, `-colonly` for Godot collision, `UCX_` for Unreal |

Book one's chapter 5 introduced budgets, LODs and collision for a hand-made mech, and its chapter 19 built a decimated LOD chain. A generator changes the economics: the LODs, the collision and the UVs come from the same rules as the render mesh, so they cannot drift apart when someone edits the asset, and making a hundred variants costs the same effort as making one.

## 4.2 Determinism: what to key random values on

Every Random Value node has an **ID** and a **Seed**. The ID defaults to the element's `id` attribute if it has one and its index otherwise; the Seed is a single integer. Two rules make a generator deterministic in the way artists expect:

- **Expose one Seed and derive the rest.** Each Random Value in ScrapPile takes the group's Seed plus a fixed salt (11, 12, 13 and so on), so the radius, angle, height, piece choice, rotation and scale draws are independent of each other but all change together when the artist changes the Seed.
- **Key on what the value belongs to.** Keying on the point index is right when the points themselves are the identity of the thing (piece number 17 of the pile). It is wrong when the index shifts for reasons that have nothing to do with the element: OutpostShell's windows were first keyed on the panel's index in the joined point cloud, so widening the hut renumbered every panel on the back and side walls and moved all the windows. Keying on `side * 64 + slot` instead means a panel's draw depends only on which wall it is on and where. The demo shows it: with seed 4, the width-3 hut has a window at side 3, slot 1; widening to 4 keeps that window and adds one on the new front slot.

Determinism has to be tested, not assumed. The scripts hash the evaluated vertex positions (rounded to 0.1 mm to ignore floating-point noise) and compare. The export script goes one step further: it builds seed 0 a second time from scratch, exports it again and compares the `.glb` bytes. They are identical in 5.3.1, which means a build server can tell whether an asset changed by comparing digests, and version control only stores a new file when the generator or its inputs really changed. These tests ran on one machine; if your farm mixes operating systems or CPU types, run the same comparison across them before you rely on byte equality.

## 4.3 ScrapPile: one tree, many assets

ScrapPile places up to 400 pieces from a five-piece kit (plate, beam, crate, pipe, drum) in a mound. The points come from a closed formula, not a distribution node: radius r = R√u for a uniform u gives uniform density over the disc, and height H(1 − u)v puts pieces higher in the middle, where the mound is tall. Each point picks a piece, a full random rotation and a scale between 0.8 and 1.2.

```python
# file: ch04_pile.py
"""Chapter 4: the ScrapPile generator (module; run it for a demo).

Every random value is keyed by (Index, Seed), so the same inputs always give
the same pile. One tree serves three LODs (Detail menu) and two outputs
(Output menu: Render or Collision), so all of them stay in step.
"""
import bpy
import adv_common as C
import ch02_gnkit as G

# Kit: (name, size xyz in metres, kind). Cylinders use size x as diameter, z as length.
KIT = [("plate", (0.8, 0.5, 0.03), "box"), ("beam", (1.2, 0.12, 0.12), "box"),
       ("crate", (0.5, 0.5, 0.5), "box"), ("pipe", (0.2, 0.2, 1.0), "cyl"),
       ("drum", (0.6, 0.6, 0.85), "cyl")]
LOD_SIDES = (16, 8, 6)            # cylinder sides at LOD0, LOD1, LOD2
LOD_KEEP = (1.0, 0.7, 0.45)       # share of small pieces kept per LOD


def build_scrap_pile(material=None):
    t = G.new_tree("ScrapPile", inputs=[
        ("Geometry", "GEOMETRY"), ("Seed", "INT", 0, 0, 100000), ("Count", "INT", 40, 1, 400),
        ("Radius", "FLOAT", 1.5, 0.2, 10.0), ("Height", "FLOAT", 1.0, 0.1, 5.0),
        ("Tri Budget", "INT", 2000, 100, 100000)])
    for nm in ("Detail", "Output"):
        t.interface.new_socket(nm, in_out="INPUT", socket_type="NodeSocketMenu")
    mat_item = t.interface.new_socket("Material", in_out="INPUT", socket_type="NodeSocketMaterial")
    if material:
        mat_item.default_value = material
    IN, OUT = t.nodes["IN"], t.nodes["OUT"]
    N = lambda idname, **kw: G.node(t, idname, **kw)

    def rand(kind, lo, hi, salt):
        """Random value keyed by Index and Seed + salt: stable per piece."""
        r = N("FunctionNodeRandomValue", data_type=kind)
        vk = 'VECTOR' if kind == 'FLOAT_VECTOR' else ('INT' if kind == 'INT' else 'VALUE')
        G.sock(r, "Min", kind=vk).default_value = lo
        G.sock(r, "Max", kind=vk).default_value = hi
        s = N("ShaderNodeMath", operation='ADD')
        G.link(t, IN, "Seed", s, "Value")
        G.sock(s, "Value_001").default_value = salt
        G.link(t, s, "Value", r, "Seed")
        return G.sock(r, "Value", out=True, kind=vk)

    # One Menu Switch turns Detail into an LOD index; Index Switches read it.
    # (Two Menu Switches on one menu input would conflict.)
    lod = N("GeometryNodeMenuSwitch", data_type='INT')
    lod.enum_items.clear()
    for i, nm in enumerate(("LOD0", "LOD1", "LOD2")):
        lod.enum_items.new(nm)
        G.sock(lod, nm, kind='INT').default_value = i
    t.links.new(G.sock(IN, "Detail", out=True), G.sock(lod, "Menu"))

    def per_lod(values, kind='INT'):
        sw = N("GeometryNodeIndexSwitch", data_type=kind)
        sw.index_switch_items.new()
        G.link(t, lod, "Output", sw, "Index")
        for i, v in enumerate(values):
            G.sock(sw, f"Item_{i}").default_value = v
        return G.sock(sw, "Output", out=True)

    sides = per_lod(LOD_SIDES)
    keep = per_lod(LOD_KEEP, 'FLOAT')

    # Kit pieces, each with its UV map stored as a FLOAT2 corner attribute and a
    # point attribute "piece" so the realized mesh still knows what it was.
    render_kit, coll_kit = N("GeometryNodeGeometryToInstance"), N("GeometryNodeGeometryToInstance")
    for k, (name, size, shape) in enumerate(KIT):
        if shape == "box":
            prim = N("GeometryNodeMeshCube", Size=size)
            geo_key = "Mesh"
        else:
            prim = N("GeometryNodeMeshCylinder", Radius=size[0] / 2, Depth=size[2])
            t.links.new(sides, G.sock(prim, "Vertices"))
            geo_key = "Mesh"
        uv = N("GeometryNodeStoreNamedAttribute", data_type='FLOAT2', domain='CORNER', Name="UVMap")
        G.link(t, prim, geo_key, uv, "Geometry")
        G.link(t, prim, "UV Map", uv, "Value", b_kind='VECTOR')
        tag = N("GeometryNodeStoreNamedAttribute", data_type='INT', domain='POINT', Name="piece")
        G.link(t, uv, "Geometry", tag, "Geometry")
        G.sock(tag, "Value", kind='INT').default_value = k
        G.link(t, tag, "Geometry", render_kit, "Geometry")
        # Collision proxy: an oriented box of the same size (12 triangles).
        G.link(t, N("GeometryNodeMeshCube", Size=size), "Mesh", coll_kit, "Geometry")

    # Points in a mound: r = R * sqrt(u), z = H * (1 - (r/R)^2) * v.
    pts = N("GeometryNodePoints")
    G.link(t, IN, "Count", pts, "Count")
    u, ang, v = rand('FLOAT', 0.0, 1.0, 11), rand('FLOAT', 0.0, 6.2832, 12), rand('FLOAT', 0.25, 1.0, 13)
    sq = N("ShaderNodeMath", operation='SQRT')
    t.links.new(u, sq.inputs[0])
    r = N("ShaderNodeMath", operation='MULTIPLY')
    G.link(t, sq, "Value", r, "Value")
    G.link(t, IN, "Radius", r, "Value_001")
    cos_, sin_ = N("ShaderNodeMath", operation='COSINE'), N("ShaderNodeMath", operation='SINE')
    t.links.new(ang, cos_.inputs[0])
    t.links.new(ang, sin_.inputs[0])
    x, y = N("ShaderNodeMath", operation='MULTIPLY'), N("ShaderNodeMath", operation='MULTIPLY')
    G.link(t, r, "Value", x, "Value")
    G.link(t, cos_, "Value", x, "Value_001")
    G.link(t, r, "Value", y, "Value")
    G.link(t, sin_, "Value", y, "Value_001")
    one_minus = N("ShaderNodeMath", operation='SUBTRACT')
    G.sock(one_minus, "Value").default_value = 1.0
    t.links.new(u, one_minus.inputs[1])                      # (r/R)^2 is u itself
    z = N("ShaderNodeMath", operation='MULTIPLY')
    G.link(t, one_minus, "Value", z, "Value")
    G.link(t, IN, "Height", z, "Value_001")
    z2 = N("ShaderNodeMath", operation='MULTIPLY')
    G.link(t, z, "Value", z2, "Value")
    t.links.new(v, z2.inputs[1])
    xyz = N("ShaderNodeCombineXYZ")
    G.link(t, x, "Value", xyz, "X")
    G.link(t, y, "Value", xyz, "Y")
    G.link(t, z2, "Value", xyz, "Z")
    G.link(t, xyz, "Vector", pts, "Position")

    # LOD culling: drop a share of the small pieces (plates and pipes), always the
    # same ones because the test value is keyed by Index and Seed.
    pick = rand('INT', 0, len(KIT) - 1, 14)
    small = N("FunctionNodeCompare", data_type='INT', operation='EQUAL')
    t.links.new(pick, G.sock(small, "A", kind='INT'))
    G.sock(small, "B", kind='INT').default_value = 0                     # plate
    small2 = N("FunctionNodeCompare", data_type='INT', operation='EQUAL')
    t.links.new(pick, G.sock(small2, "A", kind='INT'))
    G.sock(small2, "B", kind='INT').default_value = 3                    # pipe
    is_small = N("FunctionNodeBooleanMath", operation='OR')
    G.link(t, small, "Result", is_small, "Boolean")
    G.link(t, small2, "Result", is_small, "Boolean_001")
    over = N("FunctionNodeCompare", data_type='FLOAT', operation='GREATER_THAN')
    t.links.new(rand('FLOAT', 0.0, 1.0, 15), G.sock(over, "A", kind='VALUE'))
    t.links.new(keep, G.sock(over, "B", kind='VALUE'))
    cull = N("FunctionNodeBooleanMath", operation='AND')
    G.link(t, is_small, "Boolean", cull, "Boolean")
    G.link(t, over, "Result", cull, "Boolean_001")
    kept = N("GeometryNodeDeleteGeometry", domain='POINT')
    G.link(t, pts, "Points", kept, "Geometry")
    G.link(t, cull, "Boolean", kept, "Selection")

    # Same transforms for render pieces and collision proxies.
    rot = N("FunctionNodeEulerToRotation")
    t.links.new(rand('FLOAT_VECTOR', (0, 0, 0), (6.2832, 6.2832, 6.2832), 16), rot.inputs["Euler"])
    scl = rand('FLOAT_VECTOR', (0.8, 0.8, 0.8), (1.2, 1.2, 1.2), 17)
    outs = []
    for kit in (render_kit, coll_kit):
        inst = N("GeometryNodeInstanceOnPoints")
        G.link(t, kept, "Geometry", inst, "Points")
        G.link(t, kit, "Instances", inst, "Instance")
        G.sock(inst, "Pick Instance").default_value = True
        t.links.new(pick, G.sock(inst, "Instance Index"))
        G.link(t, rot, "Rotation", inst, "Rotation")
        t.links.new(scl, G.sock(inst, "Scale"))
        real = N("GeometryNodeRealizeInstances")
        G.link(t, inst, "Instances", real, "Geometry")
        outs.append(real)
    setmat = N("GeometryNodeSetMaterial")
    G.link(t, outs[0], "Geometry", setmat, "Geometry")
    G.link(t, IN, "Material", setmat, "Material")
    smooth = N("GeometryNodeSetShadeSmooth", domain='FACE')
    G.link(t, setmat, "Geometry", smooth, "Mesh")
    G.sock(smooth, "Shade Smooth").default_value = False                # hard-surface scrap

    which = N("GeometryNodeMenuSwitch", data_type='GEOMETRY')
    which.enum_items.clear()
    for nm in ("Render", "Collision"):
        which.enum_items.new(nm)
    t.links.new(G.sock(IN, "Output", out=True), G.sock(which, "Menu"))
    G.link(t, smooth, "Mesh", which, "Render")
    G.link(t, outs[1], "Geometry", which, "Collision")

    # Budget: triangles = corners - 2 * faces (true for any polygon mix).
    size = N("GeometryNodeAttributeDomainSize", component='MESH')
    G.link(t, smooth, "Mesh", size, "Geometry")
    twice = N("ShaderNodeMath", operation='MULTIPLY')
    G.link(t, size, "Face Count", twice, "Value")
    G.sock(twice, "Value_001").default_value = 2
    tris = N("ShaderNodeMath", operation='SUBTRACT')
    G.link(t, size, "Face Corner Count", tris, "Value")
    G.link(t, twice, "Value", tris, "Value_001")
    big = N("FunctionNodeCompare", data_type='FLOAT', operation='GREATER_THAN')
    G.link(t, tris, "Value", big, "A", b_kind='VALUE')
    G.link(t, IN, "Tri Budget", big, "B", b_kind='VALUE')
    warn = N("GeometryNodeWarning", warning_type='WARNING')
    G.sock(warn, "Message").default_value = "ScrapPile is over its triangle budget"
    G.link(t, big, "Result", warn, "Show")
    G.link(t, which, "Output", OUT, "Geometry")
    G.arrange(t)
    return t


def scrap_material():
    return C.bsdf_color(bpy.data.materials.new("M_Scrap"), (0.38, 0.22, 0.12), 0.75, 0.4)


if __name__ == "__main__":
    import hashlib
    import numpy as np
    C.reset()
    tree = build_scrap_pile(scrap_material())
    ob = C.mesh_object("SM_ScrapPile", bpy.data.meshes.new("empty"))
    mod = G.add_modifier(ob, tree)

    def measure():
        me = G.evaluated_mesh(ob)
        co = np.zeros(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", co)
        me.calc_loop_triangles()
        out = (len(me.vertices), len(me.loop_triangles),
               hashlib.sha1(np.round(co, 4).tobytes()).hexdigest()[:8],
               [a.name for a in me.attributes if not a.name.startswith(".")],
               len(me.uv_layers))
        G.clear(ob)
        return out

    print(f"{'seed':>4s} {'detail':>6s} {'output':>9s} {'verts':>6s} {'tris':>5s} {'hash':>8s}  warnings")
    for seed, detail, output in ((0, "LOD0", "Render"), (0, "LOD0", "Render"), (1, "LOD0", "Render"),
                                 (0, "LOD1", "Render"), (0, "LOD2", "Render"), (0, "LOD0", "Collision")):
        G.set_input(mod, "Seed", seed)
        G.set_input(mod, "Detail", detail)
        G.set_input(mod, "Output", output)
        nv, nt, h, attrs, uvs = measure()
        warns = "; ".join(w.message for w in mod.node_warnings) or "-"
        print(f"{seed:4d} {detail:>6s} {output:>9s} {nv:6d} {nt:5d} {h:>8s}  {warns}")
    G.set_input(mod, "Output", "Render")
    G.set_input(mod, "Detail", "LOD0")
    G.set_input(mod, "Count", 120)
    nv, nt, h, attrs, uvs = measure()
    print(f"Count 120: {nt} tris | {'; '.join(w.message for w in mod.node_warnings) or '-'}")
    print(f"attributes on the result: {sorted(attrs)}; UV layers: {uvs}")
```
```text
seed detail    output  verts  tris     hash  warnings
   0   LOD0    Render    752  1344 35655b9d  -
   0   LOD0    Render    752  1344 35655b9d  -
   1   LOD0    Render    632  1104 0fff310f  -
   0   LOD1    Render    384   632 923577a2  -
   0   LOD2    Render    312   496 0aeee42a  -
   0   LOD0 Collision    320   480 cd9bf232  -
Count 120: 3696 tris | ScrapPile is over its triangle budget
attributes on the result: ['UVMap', 'material_index', 'piece', 'position', 'sharp_face']; UV layers: 1
```

The output shows the contract at work:

- The two `0 / LOD0` rows have the same hash: same inputs, same mesh. Seed 1 is a different pile with a different count of pieces of each kind, so it has a different triangle count (1,104 instead of 1,344).
- **LODs come from the same points.** LOD1 has 632 triangles, LOD2 has 496, both from the same 40 points with fewer cylinder sides (16, 8, 6) and with part of the small pieces dropped (section 4.5).
- **Collision** has 480 triangles: 40 boxes of 12 triangles, in the same places as the render pieces.
- **Budget warning**: at Count 120 the pile has 3,696 triangles and the modifier shows "ScrapPile is over its triangle budget".
- The result carries `UVMap` (one UV layer), `material_index`, `sharp_face` and `piece`. The last one is a plain integer per vertex recording which kit piece it came from; it does not start with `_`, so the exporter ignores it, but a debugging view or a later node can use it.

Two implementation details matter beyond this tree. The Detail menu goes into **one** Menu Switch that outputs an integer LOD index, and plain Index Switches read that index for each per-LOD value (sides, keep share). Chapter 3 noted why: two Menu Switch nodes on one group input conflict. And the kit is a **Geometry to Instance** node whose instance order turned out to be the reverse of the order the links were created (chapter 3, exercise 3), so the tree stores each piece's identity as an attribute instead of trusting the instance index.

## 4.4 Exposing parameters

A generator's interface is its user interface. Every input in this chapter follows the same rules:

- **A range on every number.** Count is limited to 1 to 400, Radius to 0.2 to 10 m. The range is a promise that any value in it gives a valid asset; test the extremes once (exercise 2 does it for PipeRun).
- **Units that match the kit.** Lengths in meters, OutpostShell sizes in 2 m modules (Width 3 means 6 m), so nobody types 6.000001.
- **Menus for modes, not integers.** Detail and Output are menus with readable entries.
- **A Material socket instead of a material inside the tree.** The tree applies whatever material the caller passes with Set Material, so the same generator serves the clean outpost and the burnt one.
- **A budget input with a warning.** The tree measures its own triangles with **Domain Size** (triangles = face corners − 2 × faces, true for any polygon mix) and warns when it exceeds Tri Budget.
- **Errors for impossible combinations.** OutpostShell's Door slot must be on the front wall. A door past the end does not crash, it silently produces a hut without a door, which is worse, so the tree raises an **Error** that a validation script can catch: the last row of its demo shows it.

## 4.5 LODs from the same tree

Decimating the finished LOD0 (book one, sections 5.4 and 19.2) works on any mesh, but it treats a generated pile as an anonymous soup of triangles. The generator knows more: which pieces are small, how many sides a cylinder needs at a given distance, where a bend can lose segments. Using that knowledge gives better LODs for less effort.

| Level | Cylinder sides | Small pieces kept | ScrapPile seed 0 | Share of LOD0 |
| --- | --- | --- | --- | --- |
| LOD0 | 16 | 100% | 1,344 tris | 100% |
| LOD1 | 8 | 70% | 632 tris | 47% |
| LOD2 | 6 | 45% | 496 tris | 37% |

Two choices keep the LODs stable when the engine switches between them. Culling uses a random value keyed by Index and Seed, so LOD2 drops the same plates and pipes every time and never drops a piece that LOD1 kept. And only small pieces (plates and pipes) are culled: the big drums and crates carry the silhouette, which is what a player notices at distance.

The LOD2 share is the weak spot: boxes cannot lose triangles by reducing sides, so a box-heavy pile bottoms out near 35 to 40 percent of LOD0. For the far LOD of a large pile, a different representation is better: a single convex shell around the pile, a few dozen triangles with a baked texture, or an impostor card (book one, section 5.4). The generator could add that as a fourth Detail entry.

## 4.6 Collision from the generator

The Output menu switches between the render pieces and their collision proxies. The proxies are an oriented box per piece, built from the same kit sizes and placed with the same Instance on Points inputs (points, piece index, rotation, scale), so they cannot drift from the render mesh. At 12 triangles per piece the whole pile's collision is 480 triangles, about a third of LOD0, and each box is convex.

Chapter 3 built convex hulls per piece with a for-each zone. Boxes are cheaper to build and simulate; hulls are tighter on rings and bent plates. For a static dressing prop the player walks over, boxes are enough; for pieces the mech can pick up, use hulls or a primitive per piece.

How the engine recognizes the collision mesh depends on the engine. Godot's importer reads name suffixes: per its documentation, `-col` adds a triangle-mesh collision using the mesh itself, `-colonly` removes the mesh and creates a static body with its triangle-mesh shape, and `-convcol` and `-convcolonly` create convex shapes instead (the latter through convex decomposition). The export uses `SM_ScrapPile-colonly`: a static trimesh made of 40 boxes is cheap and accurate for level dressing. Book one's section 5.5 covered Unreal's `UCX_` prefix for FBX. Check the importer documentation of the engine version you ship with; the names are conventions, not standards.

## 4.7 UVs from Geometry Nodes and how they export

A UV map in Blender 5.x is a two-component float attribute on the face-corner domain. Geometry Nodes can write one directly: **Store Named Attribute** with type **2D Vector** (`FLOAT2`), domain **Face Corner**, and the name of the UV map (`UVMap`). The evaluated mesh then reports it as a UV layer, and the glTF exporter writes it as `TEXCOORD_0`, as the export output confirms. Mesh primitives (Cube, Cylinder, Grid and others) have a **UV Map** output, so the kit pieces only need that one Store node each; the generated pieces then share the material's texture space the same way hand-made ones would.

Curves need more work, because Curve to Mesh produces no UVs. PipeRun builds them from two captured values:

- **V along the pipe**: the **Spline Parameter** node's Length, captured on the path before the sweep. Dividing by the circumference (2πr) makes V and U use the same units, so a square texture tile stays square at any radius: texel density in UV space is constant along the run.
- **U around the pipe**: the Spline Parameter Factor of the profile circle, captured on the profile. On a cyclic profile the factor runs from 0 to (n − 1)/n, and the faces that close the circle would interpolate from 0.94 back to 0 across one face. The tree detects those faces (their mean U is near 0.5, while every other face's mean is below 0.25 or well above it) and sets U to 1 on their corners where U is 0. That splits the seam on the corner domain only; the vertices stay welded, so smooth shading stays smooth.

The pipe demo checks the result numerically: U runs from 0 to 1, V from 0 to 16.5 (one tile per circumference over 12.4 m of pipe), and the ratio of each body quad's UV aspect to its 3D aspect has a median of 1.01. The spread (0.76 to 1.25 between the 10th and 90th percentiles) comes from the bends, where the inside of the bend is shorter than the outside but shares the same V. That is the same compromise a hand unwrap makes on a bent pipe.

Expect the engine's vertex count to grow. LOD0 of the pile has 752 vertices in Blender and 2,256 in the `.glb`: the pieces are flat-shaded and every UV seam and hard edge splits vertices, exactly as book one's section 5.6 measured on the Walker. Budget glTF vertices, not Blender vertices, when memory matters.

## 4.8 PipeRun: a curve becomes a pipe

PipeRun takes a **Path** object input, so a level designer draws a poly curve in the level and points the generator at it. **Fillet Curve** in Poly mode rounds every corner with the Bend Radius and a number of segments per bend that depends on Detail; **Limit Radius** stops the fillet from overshooting on short segments, which is the difference between a tool that cannot break and one that makes loops when a segment is shorter than two radii. **Curve to Mesh** sweeps the profile; flanges are cylinders instanced every Flange Every meters along the run with **Curve to Points** in Length mode, aligned to the tangent with **Align Rotation to Vector**; supports are boxes scaled from the ground up to each flange higher than 0.3 m.

```python
# file: ch04_pipe.py
"""Chapter 4: the PipeRun generator (module; run it for a demo).

A level designer draws a poly curve; the tree rounds the corners into bends,
sweeps a pipe with real UVs, adds flanges at a fixed spacing and supports down
to the ground. Detail (LOD0-2) changes sides and bend segments only.
"""
import math
import bpy
import adv_common as C
import ch02_gnkit as G

LOD_SIDES = (16, 10, 6)
LOD_BEND = (8, 4, 2)          # segments per 90 degree bend


def build_pipe_run(material=None):
    t = G.new_tree("PipeRun", inputs=[
        ("Geometry", "GEOMETRY"), ("Path", "OBJECT"), ("Radius", "FLOAT", 0.12, 0.02, 1.0),
        ("Bend Radius", "FLOAT", 0.45, 0.05, 5.0), ("Flange Every", "FLOAT", 2.0, 0.5, 20.0),
        ("Supports", "BOOL", True)])
    t.interface.new_socket("Detail", in_out="INPUT", socket_type="NodeSocketMenu")
    m = t.interface.new_socket("Material", in_out="INPUT", socket_type="NodeSocketMaterial")
    if material:
        m.default_value = material
    IN, OUT = t.nodes["IN"], t.nodes["OUT"]
    N = lambda idname, **kw: G.node(t, idname, **kw)

    lod = N("GeometryNodeMenuSwitch", data_type='INT')
    lod.enum_items.clear()
    for i, nm in enumerate(("LOD0", "LOD1", "LOD2")):
        lod.enum_items.new(nm)
        G.sock(lod, nm, kind='INT').default_value = i
    t.links.new(G.sock(IN, "Detail", out=True), G.sock(lod, "Menu"))

    def per_lod(values):
        sw = N("GeometryNodeIndexSwitch", data_type='INT')
        sw.index_switch_items.new()
        G.link(t, lod, "Output", sw, "Index")
        for i, v in enumerate(values):
            G.sock(sw, f"Item_{i}").default_value = v
        return G.sock(sw, "Output", out=True)

    info = N("GeometryNodeObjectInfo", transform_space='RELATIVE')
    G.link(t, IN, "Path", info, "Object")
    fillet = N("GeometryNodeFilletCurve")
    G.link(t, info, "Geometry", fillet, "Curve")
    G.sock(fillet, "Mode").default_value = 'Poly'           # menu socket: entry name
    G.link(t, IN, "Bend Radius", fillet, "Radius")
    G.sock(fillet, "Limit Radius").default_value = True     # never overshoot short segments
    t.links.new(per_lod(LOD_BEND), G.sock(fillet, "Count"))

    # V coordinate: distance along the run, captured on the curve before sweeping.
    cap_v = N("GeometryNodeCaptureAttribute", domain='POINT')
    cap_v.capture_items.new('FLOAT', "Along")
    G.link(t, fillet, "Curve", cap_v, "Geometry")
    G.link(t, N("GeometryNodeSplineParameter"), "Length", cap_v, "Along")
    # U coordinate: position around the profile (0 .. (n-1)/n on a cyclic circle).
    prof = N("GeometryNodeCurvePrimitiveCircle")
    t.links.new(per_lod(LOD_SIDES), G.sock(prof, "Resolution"))
    G.link(t, IN, "Radius", prof, "Radius")
    cap_u = N("GeometryNodeCaptureAttribute", domain='POINT')
    cap_u.capture_items.new('FLOAT', "Around")
    G.link(t, prof, "Curve", cap_u, "Geometry")
    G.link(t, N("GeometryNodeSplineParameter"), "Factor", cap_u, "Around")
    sweep = N("GeometryNodeCurveToMesh")
    G.link(t, cap_v, "Geometry", sweep, "Curve")
    G.link(t, cap_u, "Geometry", sweep, "Profile Curve")

    # Seam fix: on the face that wraps from the last profile point back to the
    # first, corners with U = 0 must read U = 1. Those faces have a mean U near 0.5.
    face_mean = N("GeometryNodeFieldOnDomain", domain='FACE', data_type='FLOAT')
    G.link(t, cap_u, "Around", face_mean, "Value")
    is_zero = N("FunctionNodeCompare", data_type='FLOAT', operation='LESS_THAN')
    G.link(t, cap_u, "Around", is_zero, "A", b_kind='VALUE')
    G.sock(is_zero, "B", kind='VALUE').default_value = 1e-4
    wraps = N("FunctionNodeCompare", data_type='FLOAT', operation='GREATER_THAN')
    G.link(t, face_mean, "Value", wraps, "A", b_kind='VALUE')
    G.sock(wraps, "B", kind='VALUE').default_value = 0.25
    fix = N("FunctionNodeBooleanMath", operation='AND')
    G.link(t, is_zero, "Result", fix, "Boolean")
    G.link(t, wraps, "Result", fix, "Boolean_001")
    u = N("GeometryNodeSwitch", input_type='FLOAT')
    G.link(t, fix, "Boolean", u, "Switch")
    G.link(t, cap_u, "Around", u, "False")
    G.sock(u, "True").default_value = 1.0
    # V in the same units as U: one texture repeat per circumference (square texels).
    circ = N("ShaderNodeMath", operation='MULTIPLY')
    G.link(t, IN, "Radius", circ, "Value")
    G.sock(circ, "Value_001").default_value = 2 * math.pi
    v = N("ShaderNodeMath", operation='DIVIDE')
    G.link(t, cap_v, "Along", v, "Value")
    G.link(t, circ, "Value", v, "Value_001")
    uv_vec = N("ShaderNodeCombineXYZ")
    G.link(t, u, "Output", uv_vec, "X")
    G.link(t, v, "Value", uv_vec, "Y")
    uv = N("GeometryNodeStoreNamedAttribute", data_type='FLOAT2', domain='CORNER', Name="UVMap")
    G.link(t, sweep, "Mesh", uv, "Geometry")
    G.link(t, uv_vec, "Vector", uv, "Value", b_kind='VECTOR')
    smooth = N("GeometryNodeSetShadeSmooth", domain='FACE')
    G.link(t, uv, "Geometry", smooth, "Mesh")

    # Flanges every N metres along the run, aligned to the tangent.
    spots = N("GeometryNodeCurveToPoints", mode='LENGTH')
    G.link(t, fillet, "Curve", spots, "Curve")
    G.link(t, IN, "Flange Every", spots, "Length")
    align = N("FunctionNodeAlignRotationToVector", axis='Z')
    G.link(t, spots, "Tangent", align, "Vector")
    fr = N("ShaderNodeMath", operation='MULTIPLY')
    G.link(t, IN, "Radius", fr, "Value")
    G.sock(fr, "Value_001").default_value = 1.45
    flange = N("GeometryNodeMeshCylinder", Depth=0.06)
    t.links.new(per_lod(LOD_SIDES), G.sock(flange, "Vertices"))
    G.link(t, fr, "Value", flange, "Radius")
    fl_uv = N("GeometryNodeStoreNamedAttribute", data_type='FLOAT2', domain='CORNER', Name="UVMap")
    G.link(t, flange, "Mesh", fl_uv, "Geometry")
    G.link(t, flange, "UV Map", fl_uv, "Value", b_kind='VECTOR')
    fl_inst = N("GeometryNodeInstanceOnPoints")
    G.link(t, spots, "Points", fl_inst, "Points")
    G.link(t, fl_uv, "Geometry", fl_inst, "Instance")
    G.link(t, align, "Rotation", fl_inst, "Rotation")

    # Supports: a post from the ground to each flange that is more than 0.3 m up.
    pz = N("ShaderNodeSeparateXYZ")
    G.link(t, N("GeometryNodeInputPosition"), "Position", pz, "Vector")
    high = N("FunctionNodeCompare", data_type='FLOAT', operation='GREATER_THAN')
    G.link(t, pz, "Z", high, "A", b_kind='VALUE')
    G.sock(high, "B", kind='VALUE').default_value = 0.3
    want = N("FunctionNodeBooleanMath", operation='AND')
    G.link(t, high, "Result", want, "Boolean")
    G.link(t, IN, "Supports", want, "Boolean_001")
    post = N("GeometryNodeMeshCube", Size=(0.08, 0.08, 1.0))
    lift = N("GeometryNodeTransform")
    G.link(t, post, "Mesh", lift, "Geometry")
    G.sock(lift, "Translation").default_value = (0, 0, -0.5)          # top at the origin
    post_uv = N("GeometryNodeStoreNamedAttribute", data_type='FLOAT2', domain='CORNER', Name="UVMap")
    G.link(t, lift, "Geometry", post_uv, "Geometry")
    G.link(t, post, "UV Map", post_uv, "Value", b_kind='VECTOR')
    sc = N("ShaderNodeCombineXYZ")
    G.sock(sc, "X").default_value = G.sock(sc, "Y").default_value = 1.0
    G.link(t, pz, "Z", sc, "Z")
    posts = N("GeometryNodeInstanceOnPoints")
    G.link(t, spots, "Points", posts, "Points")
    G.link(t, want, "Boolean", posts, "Selection")
    G.link(t, post_uv, "Geometry", posts, "Instance")
    G.link(t, sc, "Vector", posts, "Scale")

    join = N("GeometryNodeJoinGeometry")
    for src, key in ((smooth, "Mesh"), (fl_inst, "Instances"), (posts, "Instances")):
        G.link(t, src, key, join, "Geometry")
    real = N("GeometryNodeRealizeInstances")
    G.link(t, join, "Geometry", real, "Geometry")
    setmat = N("GeometryNodeSetMaterial")
    G.link(t, real, "Geometry", setmat, "Geometry")
    G.link(t, IN, "Material", setmat, "Material")
    G.link(t, setmat, "Geometry", OUT, "Geometry")
    G.arrange(t)
    return t


def make_path(name="PipePath", points=((0, 0, 0.2), (4, 0, 0.2), (4, 3, 0.2), (4, 3, 2.2), (8, 3, 2.2))):
    """A poly curve such as a level designer would draw (corners, no handles)."""
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '3D'
    sp = cu.splines.new('POLY')
    sp.points.add(len(points) - 1)
    for p, co in zip(sp.points, points):
        p.co = (*co, 1.0)
    return C.link(bpy.data.objects.new(name, cu))


def pipe_material():
    return C.bsdf_color(bpy.data.materials.new("M_Pipe"), (0.25, 0.32, 0.28), 0.45, 0.8)


if __name__ == "__main__":
    import numpy as np
    C.reset()
    path = make_path()
    tree = build_pipe_run(pipe_material())
    ob = C.mesh_object("SM_PipeRun", bpy.data.meshes.new("empty"))
    mod = G.add_modifier(ob, tree)
    G.set_input(mod, "Path", path)
    length = sum((path.data.splines[0].points[i + 1].co - path.data.splines[0].points[i].co).length
                 for i in range(4))
    print(f"path: 5 points, 3 corners, {length:.1f} m of straight segments")
    for detail in ("LOD0", "LOD1", "LOD2"):
        G.set_input(mod, "Detail", detail)
        me = G.evaluated_mesh(ob)
        me.calc_loop_triangles()
        uvs = np.zeros(len(me.loops) * 2, np.float32)
        me.uv_layers["UVMap"].data.foreach_get("uv", uvs)
        uvs = uvs.reshape(-1, 2)
        print(f"{detail}: {len(me.vertices):5d} verts {len(me.loop_triangles):5d} tris, "
              f"U {uvs[:, 0].min():.2f}..{uvs[:, 0].max():.2f}, V 0..{uvs[:, 1].max():.2f}")
        G.clear(ob)
    # UV stretch check: on the pipe body, a quad's UV aspect should match its 3D aspect.
    G.set_input(mod, "Detail", "LOD0")
    G.set_input(mod, "Supports", False)
    me = G.evaluated_mesh(ob)
    ratios = []
    for poly in me.polygons[:400]:                       # the sweep comes first in the join
        if poly.loop_total != 4:
            continue
        lo = [me.loops[i] for i in poly.loop_indices]
        p = [me.vertices[l.vertex_index].co for l in lo]
        q = [me.uv_layers["UVMap"].data[i].uv for i in poly.loop_indices]
        a3 = (p[1] - p[0]).length / max((p[2] - p[1]).length, 1e-9)
        a2 = (q[1] - q[0]).length / max((q[2] - q[1]).length, 1e-9)
        ratios.append(a2 / a3)
    G.clear(ob)
    r = np.array(ratios)
    print(f"UV/3D aspect on {len(r)} body quads: median {np.median(r):.2f}, "
          f"10th-90th percentile {np.percentile(r, 10):.2f}-{np.percentile(r, 90):.2f}")
```
```text
path: 5 points, 3 corners, 13.0 m of straight segments
LOD0:   712 verts  1352 tris, U 0.00..1.00, V 0..16.47
LOD1:   334 verts   608 tris, U 0.00..1.00, V 0..16.46
LOD2:   174 verts   296 tris, U 0.00..1.00, V 0..16.40
UV/3D aspect on 400 body quads: median 1.01, 10th-90th percentile 0.76-1.25
```

The path has 13 m of straight segments; the fillets shorten the run to about 12.4 m. LOD0 has 1,352 triangles, LOD1 608 and LOD2 296, a 4.6 to 1 range, because cylinders lose triangles linearly with their sides and bends with their segments. For a pipe that runs along a whole level, budget per meter instead of per object: LOD0 here is about 110 triangles per meter including flanges and supports.

## 4.9 OutpostShell: a hut on the kit grid

OutpostShell builds a hut from three wall panels (solid, door and window, each 2 m wide, 3 m tall and 0.2 m thick, made of boxes), corner posts, a floor slab and a roof with a 0.4 m overhang. Every panel center sits on an odd meter, every size is a multiple of 0.5 m, and the hut is centered on the origin, so huts snap to the modular kit that later chapters build. Points for the four walls come from four **Mesh Line** nodes; each point stores its side (0 front, 1 back, 2 left, 3 right), its slot along that wall and the wall's yaw. A Switch chain picks the panel: door where side 0 and slot equals Door, window where a random value keyed by side and slot is below the Windows share, solid wall otherwise.

```python
# file: ch04_outpost.py
"""Chapter 4: the OutpostShell generator (module; run it for a demo).

A rectangular outpost hut on the kit grid: walls in 2 m modules, 3 m tall, a
door on the front, windows chosen by seed, corner posts, floor and roof.
Every placement is a multiple of 0.5 m, so shells snap to the modular kit.
"""
import math
import bpy
import adv_common as C
import ch02_gnkit as G

MOD, H, T = 2.0, 3.0, 0.2          # module width, wall height, wall thickness (m)


def boxes(t, parts):
    """Join several boxes (size, centre) into one panel mesh with cube UVs."""
    join = G.node(t, "GeometryNodeJoinGeometry")
    for size, centre in parts:
        cube = G.node(t, "GeometryNodeMeshCube", Size=size)
        uv = G.node(t, "GeometryNodeStoreNamedAttribute", data_type='FLOAT2', domain='CORNER',
                    Name="UVMap")
        G.link(t, cube, "Mesh", uv, "Geometry")
        G.link(t, cube, "UV Map", uv, "Value", b_kind='VECTOR')
        mv = G.node(t, "GeometryNodeTransform")
        G.link(t, uv, "Geometry", mv, "Geometry")
        G.sock(mv, "Translation").default_value = centre
        G.link(t, mv, "Geometry", join, "Geometry")
    return join


def build_outpost_shell(material=None):
    t = G.new_tree("OutpostShell", inputs=[
        ("Geometry", "GEOMETRY"), ("Width", "INT", 3, 1, 8), ("Depth", "INT", 2, 1, 8),
        ("Door", "INT", 1, 0, 7), ("Windows", "FLOAT", 0.35, 0.0, 1.0), ("Seed", "INT", 0, 0, 100000)])
    m = t.interface.new_socket("Material", in_out="INPUT", socket_type="NodeSocketMaterial")
    if material:
        m.default_value = material
    IN, OUT = t.nodes["IN"], t.nodes["OUT"]
    N = lambda idname, **kw: G.node(t, idname, **kw)
    hz = H / 2
    # Panels, all 2.0 m wide and centred on their slot (local X along the wall).
    wall = boxes(t, [((MOD, T, H), (0, 0, hz))])
    door = boxes(t, [((0.5, T, H), (-0.75, 0, hz)), ((0.5, T, H), (0.75, 0, hz)),
                     ((1.0, T, 0.75), (0, 0, H - 0.375))])               # 1.0 x 2.25 m opening
    window = boxes(t, [((MOD, T, 1.0), (0, 0, 0.5)), ((MOD, T, 1.0), (0, 0, H - 0.5)),
                       ((0.5, T, 1.0), (-0.75, 0, 1.5)), ((0.5, T, 1.0), (0.75, 0, 1.5))])
    kit = N("GeometryNodeGeometryToInstance")
    for g in (window, door, wall):        # linked in reverse: instance 0 = wall, 1 = door, 2 = window
        G.link(t, g, "Geometry", kit, "Geometry")

    def half(sock_name):                 # count * MOD / 2: half the hut's size in metres
        h = N("ShaderNodeMath", operation='MULTIPLY')
        G.link(t, IN, sock_name, h, "Value")
        G.sock(h, "Value_001").default_value = MOD / 2
        return h

    hw, hd = half("Width"), half("Depth")

    def side(count_sock, start, step, yaw, side_id):
        """Points at slot centres along one side; start/step are (node, sign) recipes."""
        line = N("GeometryNodeMeshLine")
        G.link(t, IN, count_sock, line, "Count")
        G.sock(line, "Offset").default_value = step
        st = N("ShaderNodeCombineXYZ")
        for axis, (src, sign, add) in start.items():
            mm = N("ShaderNodeMath", operation='MULTIPLY_ADD')
            G.link(t, src, "Value", mm, "Value")
            G.sock(mm, "Value_001").default_value = sign
            G.sock(mm, "Value_002").default_value = add
            G.link(t, mm, "Value", st, axis)
        G.link(t, st, "Vector", line, "Start Location")
        pts = N("GeometryNodeMeshToPoints")
        G.link(t, line, "Mesh", pts, "Mesh")
        out = pts
        for name, kind, val in (("side", 'INT', side_id), ("yaw", 'FLOAT', yaw)):
            s = N("GeometryNodeStoreNamedAttribute", data_type=kind, domain='POINT', Name=name)
            G.link(t, out, "Points" if out is pts else "Geometry", s, "Geometry")
            G.sock(s, "Value", kind='INT' if kind == 'INT' else 'VALUE').default_value = val
            out = s
        slot = N("GeometryNodeStoreNamedAttribute", data_type='INT', domain='POINT', Name="slot")
        G.link(t, out, "Geometry", slot, "Geometry")
        G.link(t, N("GeometryNodeInputIndex"), "Index", slot, "Value", b_kind='INT')
        return slot

    # Front (-Y), back (+Y), left (-X), right (+X). Slot centres sit at odd metres.
    front = side("Width", {"X": (hw, -1, MOD / 2), "Y": (hd, -1, 0)}, (MOD, 0, 0), 0.0, 0)
    back = side("Width", {"X": (hw, -1, MOD / 2), "Y": (hd, 1, 0)}, (MOD, 0, 0), math.pi, 1)
    left = side("Depth", {"X": (hw, -1, 0), "Y": (hd, -1, MOD / 2)}, (0, MOD, 0), math.pi / 2, 2)
    right = side("Depth", {"X": (hw, 1, 0), "Y": (hd, -1, MOD / 2)}, (0, MOD, 0), -math.pi / 2, 3)
    ring = N("GeometryNodeJoinGeometry")
    for s in (front, back, left, right):
        G.link(t, s, "Geometry", ring, "Geometry")

    def attr(name, kind):
        a = N("GeometryNodeInputNamedAttribute", data_type=kind, Name=name)
        return G.sock(a, "Attribute", out=True, kind='INT' if kind == 'INT' else 'VALUE')

    # Panel choice: door where side 0 and slot == Door; else window if random < Windows.
    is_front = N("FunctionNodeCompare", data_type='INT', operation='EQUAL')
    t.links.new(attr("side", 'INT'), G.sock(is_front, "A", kind='INT'))
    is_slot = N("FunctionNodeCompare", data_type='INT', operation='EQUAL')
    t.links.new(attr("slot", 'INT'), G.sock(is_slot, "A", kind='INT'))
    G.link(t, IN, "Door", is_slot, "B", b_kind='INT')
    is_door = N("FunctionNodeBooleanMath", operation='AND')
    G.link(t, is_front, "Result", is_door, "Boolean")
    G.link(t, is_slot, "Result", is_door, "Boolean_001")
    # Key the window draw by (side, slot), not by point index: widening the hut then
    # adds panels without reshuffling the windows that were already there.
    key = N("ShaderNodeMath", operation='MULTIPLY_ADD')
    t.links.new(attr("side", 'INT'), key.inputs[0])
    key.inputs[1].default_value = 64
    t.links.new(attr("slot", 'INT'), key.inputs[2])
    rnd = N("FunctionNodeRandomValue", data_type='FLOAT')
    G.link(t, key, "Value", rnd, "ID", b_kind='INT')
    G.link(t, IN, "Seed", rnd, "Seed")
    is_win = N("FunctionNodeCompare", data_type='FLOAT', operation='LESS_THAN')
    G.link(t, rnd, "Value", is_win, "A", a_kind='VALUE', b_kind='VALUE')
    G.link(t, IN, "Windows", is_win, "B", b_kind='VALUE')
    win_i = N("GeometryNodeSwitch", input_type='INT')
    G.link(t, is_win, "Result", win_i, "Switch")
    G.sock(win_i, "True").default_value = 2
    pick = N("GeometryNodeSwitch", input_type='INT')
    G.link(t, is_door, "Boolean", pick, "Switch")
    G.link(t, win_i, "Output", pick, "False")
    G.sock(pick, "True").default_value = 1
    yaw = N("ShaderNodeCombineXYZ")
    t.links.new(attr("yaw", 'FLOAT'), G.sock(yaw, "Z"))
    rot = N("FunctionNodeEulerToRotation")
    G.link(t, yaw, "Vector", rot, "Euler")
    panels = N("GeometryNodeInstanceOnPoints")
    G.link(t, ring, "Geometry", panels, "Points")
    G.link(t, kit, "Instances", panels, "Instance")
    G.sock(panels, "Pick Instance").default_value = True
    G.link(t, pick, "Output", panels, "Instance Index")
    G.link(t, rot, "Rotation", panels, "Rotation")

    # Corner posts, floor and roof sized from Width and Depth.
    corners = N("GeometryNodeMeshCube")
    sz = N("ShaderNodeCombineXYZ")
    for axis, src in (("X", hw), ("Y", hd)):
        d = N("ShaderNodeMath", operation='MULTIPLY')
        G.link(t, src, "Value", d, "Value")
        G.sock(d, "Value_001").default_value = 2.0
        G.link(t, d, "Value", sz, axis)
    G.link(t, sz, "Vector", corners, "Size")
    corner_pts = N("GeometryNodeMeshToPoints")
    G.link(t, corners, "Mesh", corner_pts, "Mesh")       # 8 box corners; keep the bottom 4
    cz = N("ShaderNodeSeparateXYZ")
    G.link(t, N("GeometryNodeInputPosition"), "Position", cz, "Vector")
    top = N("FunctionNodeCompare", data_type='FLOAT', operation='GREATER_THAN')
    G.link(t, cz, "Z", top, "A", b_kind='VALUE')
    bottom4 = N("GeometryNodeDeleteGeometry", domain='POINT')
    G.link(t, corner_pts, "Points", bottom4, "Geometry")
    G.link(t, top, "Result", bottom4, "Selection")
    post = boxes(t, [((0.3, 0.3, H + 0.2), (0, 0, hz))])
    posts = N("GeometryNodeInstanceOnPoints")
    G.link(t, bottom4, "Geometry", posts, "Points")
    G.link(t, post, "Geometry", posts, "Instance")
    slab_pts = []
    for z, extra in ((-0.1, 0.0), (H + 0.1, 0.8)):          # floor, roof with 0.4 m overhang
        s3 = N("ShaderNodeVectorMath", operation='ADD')
        G.link(t, sz, "Vector", s3, "Vector")
        G.sock(s3, "Vector_001").default_value = (extra, extra, 0.2)
        slab = N("GeometryNodeMeshCube")
        G.link(t, s3, "Vector", slab, "Size")
        uv = N("GeometryNodeStoreNamedAttribute", data_type='FLOAT2', domain='CORNER', Name="UVMap")
        G.link(t, slab, "Mesh", uv, "Geometry")
        G.link(t, slab, "UV Map", uv, "Value", b_kind='VECTOR')
        mv = N("GeometryNodeTransform")
        G.link(t, uv, "Geometry", mv, "Geometry")
        G.sock(mv, "Translation").default_value = (0, 0, z)
        slab_pts.append(mv)

    join = N("GeometryNodeJoinGeometry")
    for src, key in ((panels, "Instances"), (posts, "Instances"), (slab_pts[0], "Geometry"),
                     (slab_pts[1], "Geometry")):
        G.link(t, src, key, join, "Geometry")
    real = N("GeometryNodeRealizeInstances")
    G.link(t, join, "Geometry", real, "Geometry")
    clean = real
    for scratch in ("side", "yaw", "slot"):              # scratch attributes stay out of the export
        rm = N("GeometryNodeRemoveAttribute")
        G.link(t, clean, "Geometry", rm, "Geometry")
        G.sock(rm, "Name").default_value = scratch
        clean = rm
    setmat = N("GeometryNodeSetMaterial")
    G.link(t, clean, "Geometry", setmat, "Geometry")
    G.link(t, IN, "Material", setmat, "Material")
    # Warning: the door slot must exist on the front wall.
    bad = N("FunctionNodeCompare", data_type='INT', operation='GREATER_EQUAL')
    G.link(t, IN, "Door", bad, "A", b_kind='INT')
    G.link(t, IN, "Width", bad, "B", b_kind='INT')
    warn = N("GeometryNodeWarning", warning_type='ERROR')
    G.sock(warn, "Message").default_value = "Door slot is past the front wall: the hut has no door"
    G.link(t, bad, "Result", warn, "Show")
    G.link(t, setmat, "Geometry", OUT, "Geometry")
    G.arrange(t)
    return t


def outpost_material():
    return C.bsdf_color(bpy.data.materials.new("M_Outpost"), (0.42, 0.40, 0.33), 0.8, 0.2)


if __name__ == "__main__":
    import numpy as np
    C.reset()
    ob = C.mesh_object("SM_OutpostShell", bpy.data.meshes.new("empty"))
    mod = G.add_modifier(ob, build_outpost_shell(outpost_material()))
    print(f"{'W x D':>6s} {'door':>4s} {'seed':>4s} {'tris':>5s} {'floor m':>9s} {'windows':>7s}  messages")
    for w, d, door, seed in ((3, 2, 1, 0), (3, 2, 1, 4), (5, 3, 2, 0), (2, 2, 3, 0)):
        for k, v in (("Width", w), ("Depth", d), ("Door", door), ("Seed", seed)):
            G.set_input(mod, k, v)
        me = G.evaluated_mesh(ob)
        me.calc_loop_triangles()
        ntris = len(me.loop_triangles)
        co = np.zeros(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)
        floor = co[co[:, 2] < -0.15]                     # the floor slab's underside
        # A window panel has 12 vertices at exactly z = 1.0 m: the sill's top, the jambs' bottoms.
        sills = int(np.sum(np.isclose(co[:, 2], 1.0)) // 12)
        names = sorted(a.name for a in me.attributes if not a.name.startswith("."))
        G.clear(ob)
        foot = f"{np.ptp(floor[:, 0]):.1f} x {np.ptp(floor[:, 1]):.1f}"
        msgs = "; ".join(f"{w_.type}: {w_.message}" for w_ in mod.node_warnings) or "-"
        print(f"{w:>2d} x {d:<2d} {door:4d} {seed:4d} {ntris:5d} {foot:>9s} "
              f"{sills:7d}  {msgs}")
    print("attributes:", names)
    # Widen 3 -> 4 with the same seed: the windows already there must stay put.
    def windows(w, d=2):
        """(side, slot) of every window, read from the inner jamb edges at z = 1 m."""
        for k, v in (("Width", w), ("Depth", d), ("Door", 1), ("Seed", 4)):
            G.set_input(mod, k, v)
        me = G.evaluated_mesh(ob)
        co = np.array([v.co[:] for v in me.vertices])
        G.clear(ob)
        hw, hd, found = w * MOD / 2, d * MOD / 2, set()
        for x, y, z in co[np.isclose(co[:, 2], 1.0)]:
            if abs(abs(y) - hd) < 0.11:                  # front (-Y) or back (+Y) wall
                side, along = (0 if y < 0 else 1), x + hw
            else:                                        # left (-X) or right (+X) wall
                side, along = (2 if x < 0 else 3), y + hd
            f = (along - 1) / 2                           # slot index, inner jambs at +-0.25
            if abs(abs(f - round(f)) - 0.25) < 1e-3:
                found.add((side, int(round(f))))
        return sorted(found)
    print("seed 4 windows (side, slot), width 3:", windows(3))
    print("seed 4 windows (side, slot), width 4:", windows(4))
```
```text
 W x D door seed  tris   floor m windows  messages
 3 x 2     1    0   336 6.0 x 4.0       2  -
 3 x 2     1    4   300 6.0 x 4.0       1  -
 5 x 3     2    0   444 10.0 x 6.0       3  -
 2 x 2     3    0   288 4.0 x 4.0       2  ERROR: Door slot is past the front wall: the hut has no door
attributes: ['UVMap', 'material_index', 'position', 'sharp_face']
seed 4 windows (side, slot), width 3: [(3, 1)]
seed 4 windows (side, slot), width 4: [(0, 3), (3, 1)]
```

The floor footprints are exact multiples of the 2 m module (6 x 4 m, 10 x 6 m), so the hut lines up with floor tiles and walls from the modular kit. Triangle counts are tiny (288 to 444), because the shell is boxes; the detail comes from a trim sheet material (book one's chapter 18), which the cube UVs from the primitives are compatible with only for flat, untiled use. For a production hut, replace the box UVs with box-projected UVs computed from position (U = X or Y, V = Z, in meters times the trim sheet's density), which is two more nodes per panel. The scratch attributes `side`, `yaw` and `slot` are removed before the output, so the result carries only `UVMap`, `material_index`, `position` and `sharp_face`.

<figure markdown="span">
  ![Three generators in one scene: an OutpostShell hut (3 x 2 modules, door in slot 1), a PipeRun following a poly curve with two bends, a vertical rise, flanges and supports, and ScrapPile with seeds 0, 1 and 2. Every object is a Geometry Nodes modifier on an empty mesh.](images/blender-advanced/fig_ch04_generators.png){ loading=lazy }
  <figcaption>Three generators in one scene: an OutpostShell hut (3 x 2 modules, door in slot 1), a PipeRun following a poly curve with two bends, a vertical rise, flanges and supports, and ScrapPile with seeds 0, 1 and 2. Every object is a Geometry Nodes modifier on an empty mesh.</figcaption>
</figure>

## 4.10 Realize or keep instances: what the exporter does

Chapter 2 measured the cost of realizing instances inside Blender: 80 bytes per instance against the full mesh per copy. The question for export is whether the engine can receive instances at all. glTF has an extension for it, **EXT_mesh_gpu_instancing**, which stores per-instance TRANSLATION, ROTATION and SCALE arrays on a node that has a mesh. Its specification adds caveats worth knowing: it has no non-instanced fallback, per-instance materials are not supported, and batching many instances into one node can hurt frustum culling, so large scenes should group instances into cells.

Blender's exporter has two related options, and the export script probes both:

- `export_gpu_instances` (**GPU Instances** in the exporter UI). The manual's rules: instances must be meshes with no children of their own, must all be children of the same object, are detected as objects sharing the same mesh data, and material variation is not managed.
- `export_gn_mesh` (**Geometry Nodes Instances**, marked experimental in the manual): exports instances made by Geometry Nodes instead of dropping them.

The last five lines of the export output show what happened with 100 crates:

| Source | Options | glTF nodes | Meshes | Extension | Size |
| --- | --- | --- | --- | --- | --- |
| 100 linked duplicates under an Empty | defaults | 101 | 1 | none | 6.8 KiB |
| same | `export_gpu_instances` | 1 | 1 | EXT_mesh_gpu_instancing | 5.8 KiB |
| 100 Geometry Nodes instances | defaults | 1 | 0 | none | 0.2 KiB |
| same | `export_gn_mesh` | 101 | 1 | none | 7.4 KiB |
| same | `export_gn_mesh` + `export_gpu_instances` | 1 | 1 | EXT_mesh_gpu_instancing | 5.8 KiB |

The third row is the trap: with default settings, Geometry Nodes instances that are not realized are **silently dropped**, and the file contains an empty node. Either realize them in the tree, or turn on Geometry Nodes Instances. With both options on, the 100 instances arrive as one node with one mesh and 100 transforms. One detail from inspecting the files: Blender lists the extension in `extensionsUsed` but not in `extensionsRequired`, although the specification says files that use it should list it as required. An importer that does not support the extension will then load the file and show a single crate instead of a hundred, with no error.

So the decision is per engine and per asset:

| Situation | Choice |
| --- | --- |
| The engine's importer supports EXT_mesh_gpu_instancing, many identical rigid pieces (bolts, fence posts, debris chunks) | Keep instances, export with both options, test the import |
| Pieces need per-instance materials or will be edited in the engine | Export instances as separate nodes (`export_gn_mesh` only) or realize |
| A single static prop made of many pieces (a scrap pile) | Realize: one mesh, one draw call, LODs and collision per prop |
| Unknown or mixed importers | Realize; instancing is an optimization you add once an import is tested |

ScrapPile realizes, because a pile is one prop with one material: realizing gives the engine one mesh and one draw call, and the engine's own instancing can still repeat the whole pile across the level.

## 4.11 Batch variants and budgets

The export script turns the generator into files. For each seed it applies the tree four times (Detail LOD0, LOD1, LOD2 and Output Collision), names the results `SM_ScrapPile_LOD0`, `_LOD1`, `_LOD2` and `SM_ScrapPile-colonly`, checks them against a budget and writes one `.glb` per seed.

```python
# file: ch04_export.py
"""Chapter 4: from generator to engine files.

For each seed: LOD0-2 and a collision mesh from the one ScrapPile tree, checked
against a budget and written to one .glb. Then the same exporter is probed for
EXT_mesh_gpu_instancing, with linked duplicates and with Geometry Nodes instances.
"""
import hashlib
import json
import os
import struct
import bpy
import adv_common as C
import ch02_gnkit as G
import ch04_pile as P

OUT_DIR = C.work("piles")
os.makedirs(OUT_DIR, exist_ok=True)
# Budget per prop: LOD0 triangles, and each LOD's maximum share of LOD0.
BUDGET = {"LOD0": 2000, "LOD1": 0.55, "LOD2": 0.40, "collision": 600}


def read_glb(path):
    with open(path, "rb") as f:
        f.read(12)
        n, _ = struct.unpack("<II", f.read(8))
        return json.loads(f.read(n))


def bake_variant(tree, mat, seed):
    """Apply the tree at each Detail and Output; return the new objects."""
    made = []
    for suffix, detail, output in (("_LOD0", "LOD0", "Render"), ("_LOD1", "LOD1", "Render"),
                                   ("_LOD2", "LOD2", "Render"), ("-colonly", "LOD0", "Collision")):
        ob = C.mesh_object(f"SM_ScrapPile{suffix}", bpy.data.meshes.new("tmp"))
        mod = G.add_modifier(ob, tree)
        for k, v in (("Seed", seed), ("Detail", detail), ("Output", output), ("Material", mat)):
            G.set_input(mod, k, v)
        C.apply_all_modifiers(ob)
        made.append(ob)
    return made


def export(objs, path, **extra):
    bpy.ops.object.select_all(action='DESELECT')
    for ob in objs:
        ob.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, **extra)
    return os.path.getsize(path)


C.reset()
mat = P.scrap_material()
tree = P.build_scrap_pile(mat)
print(f"{'seed':>4s} {'LOD0':>5s} {'LOD1':>5s} {'LOD2':>5s} {'coll':>5s} {'KiB':>5s}  budget")
digests = {}
for seed in range(5):
    objs = bake_variant(tree, mat, seed)
    tris = [C.tri_count(o) for o in objs]
    path = os.path.join(OUT_DIR, f"SM_ScrapPile_s{seed:02d}.glb")
    kib = export(objs, path) / 1024
    fails = []
    if tris[0] > BUDGET["LOD0"]:
        fails.append("LOD0")
    for i, key in ((1, "LOD1"), (2, "LOD2")):
        if tris[i] > BUDGET[key] * tris[0]:
            fails.append(f"{key} {tris[i] / tris[0]:.0%}")
    if tris[3] > BUDGET["collision"]:
        fails.append("collision")
    print(f"{seed:4d} {tris[0]:5d} {tris[1]:5d} {tris[2]:5d} {tris[3]:5d} {kib:5.0f}  "
          f"{'pass' if not fails else 'FAIL: ' + ', '.join(fails)}")
    digests[seed] = hashlib.sha1(open(path, "rb").read()).hexdigest()[:10]
    for o in objs:
        bpy.data.meshes.remove(o.data)

gltf = read_glb(os.path.join(OUT_DIR, "SM_ScrapPile_s00.glb"))
for node in gltf["nodes"]:                         # what the engine will receive
    prim = gltf["meshes"][node["mesh"]]["primitives"][0]
    verts = gltf["accessors"][prim["attributes"]["POSITION"]]["count"]
    tris = gltf["accessors"][prim["indices"]]["count"] // 3
    print(f"  {node['name']:22s} {tris:5d} tris {verts:5d} glTF verts  "
          f"{', '.join(sorted(prim['attributes']))}")
# Determinism: rebuild seed 0 from scratch and compare the file bytes.
objs = bake_variant(tree, mat, 0)
again = os.path.join(OUT_DIR, "check.glb")
export(objs, again)
same = hashlib.sha1(open(again, "rb").read()).hexdigest()[:10] == digests[0]
print(f"seed 0 exported twice: identical bytes = {same}")
os.remove(again)

# ---- GPU instancing probe 1: 100 linked duplicates under an Empty.
C.reset()
crate = bpy.data.meshes.new("SM_Crate")
import bmesh
bm = bmesh.new()
bmesh.ops.create_cube(bm, size=0.5)
bm.to_mesh(crate)
bm.free()
root = C.link(bpy.data.objects.new("DebrisField", None))
kids = []
for i in range(100):
    ob = C.link(bpy.data.objects.new(f"Crate.{i:03d}", crate))     # one mesh, 100 users
    ob.location = (i % 10, i // 10, 0)
    ob.parent = root
    kids.append(ob)
for flag in (False, True):
    path = C.work(f"field_gpu_{int(flag)}.glb")
    size = export([root] + kids, path, export_gpu_instances=flag)
    g = read_glb(path)
    print(f"linked duplicates, export_gpu_instances={flag!s:5s}: {len(g['nodes']):3d} nodes, "
          f"{len(g['meshes'])} mesh, extensions {g.get('extensionsUsed', [])}, {size / 1024:.1f} KiB")

# ---- Probe 2: the same 100 crates as Geometry Nodes instances (not realized).
t = G.new_tree("CrateField", inputs=[("Geometry", "GEOMETRY")])
grid = G.node(t, "GeometryNodeMeshGrid", Size_X=9.0, Size_Y=9.0, Vertices_X=10, Vertices_Y=10)
cube = G.node(t, "GeometryNodeMeshCube", Size=(0.5, 0.5, 0.5))
inst = G.node(t, "GeometryNodeInstanceOnPoints")
G.link(t, grid, "Mesh", inst, "Points")
G.link(t, cube, "Mesh", inst, "Instance")
G.link(t, inst, "Instances", t.nodes["OUT"], "Geometry")
holder = C.mesh_object("GN_Field", bpy.data.meshes.new("empty"))
G.add_modifier(holder, t)
for gn_mesh, gpu in ((False, False), (True, False), (True, True)):
    path = C.work(f"gn_field_{int(gn_mesh)}{int(gpu)}.glb")
    size = export([holder], path, export_gn_mesh=gn_mesh, export_gpu_instances=gpu)
    g = read_glb(path)
    print(f"GN instances, export_gn_mesh={gn_mesh!s:5s} gpu={gpu!s:5s}: {len(g['nodes']):3d} nodes, "
          f"{len(g.get('meshes', []))} mesh, extensions {g.get('extensionsUsed', [])}, {size / 1024:.1f} KiB")
```
```text
seed  LOD0  LOD1  LOD2  coll   KiB  budget
   0  1344   632   496   480   179  pass
   1  1104   612   444   480   163  FAIL: LOD1 55%, LOD2 40%
   2  1344   668   500   480   181  pass
   3  1440   732   500   480   190  pass
   4  1632   796   484   480   202  pass
  SM_ScrapPile-colonly     480 tris   960 glTF verts  NORMAL, POSITION
  SM_ScrapPile_LOD0       1344 tris  2256 glTF verts  NORMAL, POSITION, TEXCOORD_0
  SM_ScrapPile_LOD1        632 tris  1152 glTF verts  NORMAL, POSITION, TEXCOORD_0
  SM_ScrapPile_LOD2        496 tris   936 glTF verts  NORMAL, POSITION, TEXCOORD_0
seed 0 exported twice: identical bytes = True
linked duplicates, export_gpu_instances=False: 101 nodes, 1 mesh, extensions [], 6.8 KiB
linked duplicates, export_gpu_instances=True :   1 nodes, 1 mesh, extensions ['EXT_mesh_gpu_instancing'], 5.8 KiB
GN instances, export_gn_mesh=False gpu=False:   1 nodes, 0 mesh, extensions [], 0.2 KiB
GN instances, export_gn_mesh=True  gpu=False: 101 nodes, 1 mesh, extensions [], 7.4 KiB
GN instances, export_gn_mesh=True  gpu=True :   1 nodes, 1 mesh, extensions ['EXT_mesh_gpu_instancing'], 5.8 KiB
```

The budget is a table in the script, not a vague guideline: LOD0 at most 2,000 triangles, LOD1 at most 55 percent of LOD0, LOD2 at most 40 percent, collision at most 600. Seed 1 fails: it happens to roll fewer big pieces, so its LOD0 is small (1,104) and the LODs cannot shrink proportionally (55.4 and 40.2 percent). That is a real finding, not a script bug: the right fixes are to cull more aggressively when LOD0 is small, or to accept absolute LOD budgets for small piles. The point is that the batch tells you, for every variant, before an artist does.

Budgets for the outpost's procedural props, as a project decision based on book one's chapter 5 table (console and PC targets; halve them for mobile):

| Prop | LOD0 | LOD1 | LOD2 | Collision |
| --- | --- | --- | --- | --- |
| Scrap pile (2 to 3 m) | 2,000 | 55% | 40% | 600, boxes |
| Pipe run | 120 per meter | 50% | 25% | capsules or boxes per straight segment |
| Outpost shell | 600 | not needed | not needed | the wall boxes themselves |
| Debris scatter | 50 per piece | instance cards | none | none, or one box per cluster |

## 4.12 Walkthrough: exposing a generator in the modifier panel

1. Add an empty mesh object (**Shift+A > Mesh > Plane**, then in Edit Mode select all and press **X > Vertices**), and add a Geometry Nodes modifier with **New**.
2. Open the sidebar in the node editor (**N**), **Group** tab. Add inputs with **+ > Input**: Seed (Integer), Count (Integer), Radius (Float, Subtype Distance). Select each and set **Min** and **Max** in the item's properties: Count 1 to 400, Radius 0.2 to 10. In the modifier panel, typing 1000 for Count now clamps to 400.
3. Add a Menu input called Detail. Add **Shift+A > Utilities > Menu Switch**, set its type to Integer, and rename its entries LOD0, LOD1, LOD2 in the node's sidebar panel (entries can be renamed with **Ctrl+click** on the socket name). Give them the values 0, 1 and 2, and connect the Group Input's Detail to the switch's Menu socket. The modifier panel shows a dropdown.
4. Add a Material input and a **Set Material** node just before the Group Output; connect the input to its Material socket. The modifier panel shows a material picker.
5. Add an **Attribute Domain Size** node on the final geometry, compute Face Corner Count minus 2 × Face Count with two Math nodes, compare it with a Tri Budget input, and connect the result to a **Warning** node's Show input. Type a message. Raise Count until the message appears in the modifier's **Warnings** panel.
6. In the modifier panel, check that every input reads in plain words and has a sensible default. Collapse the node editor: if you can make a good variant from the panel alone, the interface is finished.

## 4.13 Common mistakes

| Mistake | Symptom | Fix |
| --- | --- | --- |
| Random values keyed by an index that changes with an unrelated input | Changing the width reshuffles every window | Key on a semantic ID (side and slot, piece number) |
| One random value shared by several properties | Big pieces are always rotated the same way | Give each Random Value its own salt on the Seed |
| Two Menu Switch nodes on the same group input | A menu conflict | One Menu Switch to an index, Index Switches downstream |
| Decimating generated LOD0 for LODs | LODs drop different pieces each rebuild and pop | Generate LODs in the tree with keyed culling |
| GN instances exported with default settings | Empty nodes in the `.glb`, nothing renders | Realize, or turn on Geometry Nodes Instances |
| Expecting GPU instances to fall back | One instance visible in importers without the extension | Test each engine's import; realize when unsure |
| Curve to Mesh without UVs | Textures smear along pipes | Capture Spline Parameter Length and Factor, store a FLOAT2 corner attribute |
| Fixing the UV seam by splitting vertices | A visible shading seam on smooth pipes | Fix U on the corner domain; leave vertices welded |
| Scratch attributes left on the output | Odd attributes in the engine import, bigger files | Remove Named Attribute before the output; prefix exports with `_` |
| Budgeting Blender vertices | Memory estimates 2 to 3 times too low | Measure the glTF vertex count after export |

## 4.14 Pro tips

- Build the batch export script on day one. Budget failures found at seed 37 of 50 are cheap; found in the engine a month later, they are not.
- Store each variant's seed in its file name (`SM_ScrapPile_s07.glb`) so anyone can rebuild it.
- Compare export digests in CI. Identical bytes for unchanged inputs means a changed digest is always worth a look.
- Keep collision proxies in the same tree as the render mesh, fed by the same transforms.
- Put the kit (pieces, sizes, LOD counts) in a table at the top of the script, so changing a size is not a node-editing job.
- When a generator grows past a hundred nodes, split it: a points stage, a kit stage and an output stage as separate groups, each testable on its own.

## Exercises

1. **Seeds that pass.** Extend the export script to try seeds 0 to 29, export only the variants that pass every budget, and print how many passed and the triangle range of LOD0 among them. Then change LOD_KEEP for LOD2 to 0.3 and report how the pass count changes.
2. **Pipe limits.** Build a straight 10 m PipeRun and report triangles per meter at each LOD and the number of flanges. Then test the extremes of every exposed range: Radius 0.02 and 1.0, Bend Radius 5.0 on the chapter's path, Flange Every 0.5 and 20. Report any combination that produces bad geometry (for example a bend larger than a segment) and whether Limit Radius prevents it.
3. **A back door.** Add a Back Door input to OutpostShell (an integer where -1 means none) that places a door panel on the back wall. Verify with a script that a 3 x 2 hut with Back Door 0 has two doors and that Back Door -1 gives the original hut, vertex for vertex.
4. **Instanced debris.** Make a copy of the ScrapPile tree without its Realize Instances nodes and export seed 0 with Geometry Nodes Instances and GPU Instances on. Report the number of glTF nodes and meshes, the file size against the realized export, and explain why the pieces now arrive as five meshes. Would you ship this for a pile? For a field of 2,000 bolts?
5. **LODs by hand.** In the UI, add ScrapPile to three empty objects with the same Seed and Detail set to LOD0, LOD1 and LOD2, turn on **Overlays > Statistics**, and read the triangle count of each object. Apply the modifiers (**Ctrl+A > Visual Geometry to Mesh** or **Apply** in the modifier menu), rename the objects with `_LOD0` to `_LOD2` suffixes, and export them to one `.glb`. Check that your counts match the script's table for that seed.
