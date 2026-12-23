# Chapter 10: Terrain, scattering and foliage


The Scrapyard Outpost sits on ground, and ground is where open levels spend most of their triangles, texture memory and draw calls. A 64 m tile looks simple, but it raises every production question at once: should the engine's terrain system own it or should it ship as mesh tiles, how many vertices per meter, how a heightmap survives the trip out of Blender, which texture layer goes where, how to put 2,500 weeds and 200 pieces of scrap on it without any of them floating, sinking into a cliff or blocking the path, and what all of that costs when the camera is 50 m away.

This chapter builds one terrain tile for the Outpost and takes it all the way: a Geometry Nodes generator with noise, a thermal erosion pass in a repeat zone, terraces and a path cut; heightmap export at the right bit depth and size for Godot, Unity and Unreal; a splatmap generated from height and slope; rule-based scattering of scrap and weed cards; a small weed card atlas; an eight-direction impostor rendered by script; and the numbers for LOD and culling. Book one, chapter 14 built a heightmap terrain with `foreach_set`, and chapters 2 to 4 of this book built the Geometry Nodes skills used here. This chapter assumes both.

## 10.1 Engine terrain systems or mesh tiles

There are two ways to ship ground. A **heightfield terrain system** takes a grid of heights (a heightmap) plus painted layer weights and builds its own mesh, LODs, collision and layered material at runtime. **Mesh tiles** are ordinary static meshes, exported from Blender like any prop.

| | Godot 4 | Unity 6 | Unreal Engine 5 |
| --- | --- | --- | --- |
| Built-in heightfield system | None for rendering (HeightMapShape3D exists for physics collision); add-ons such as Terrain3D fill the gap | Terrain | Landscape |
| Heightmap input | Terrain3D: EXR or 16-bit `.r16`; 8-bit data is not recommended | RAW, 8- or 16-bit, with a byte-order option | 16-bit grayscale PNG, 8-bit or 16-bit raw (`.r8`, `.r16`) |
| Allowed sizes | Terrain3D regions of 64 to 2,048 vertices per side, default 256; up to 32 × 32 regions | Heightmap resolution clamped to 33, 65, 129, 257, 513, 1,025, 2,049 or 4,097 | Sections of 63 or 127 quads; recommended sizes from 127 × 127 to 8,129 × 8,129 |
| Spacing | Terrain3D `vertex_spacing`, default 1.0 m | Terrain Width and Length over the resolution | X/Y scale in centimeters per quad |
| Layer weights | Terrain3D control maps are its own format; paint or script them in the engine | Splatmap (control texture); four layers per pass in URP and Built-in, up to eight in one pass in HDRP | One 8-bit grayscale weightmap per paint layer, at the landscape's resolution |

Two numbers decide the rest. **Vertex spacing** sets how much shape the ground can hold: a 0.5 m grid can carry a path edge or a terrace riser, a 2 m grid cannot. **Tile size** sets how often the engine can cull and stream. Here is what spacing costs on one 64 m tile and per square kilometer, before any LOD:

| Spacing | Vertices per 64 m tile | Triangles per tile | Triangles per km² |
| --- | --- | --- | --- |
| 0.25 m | 257 × 257 | 131,072 | 32 million |
| 0.5 m | 129 × 129 | 32,768 | 8 million |
| 1 m | 65 × 65 | 8,192 | 2 million |
| 2 m | 33 × 33 | 2,048 | 0.5 million |

Heightfield systems never draw those full counts: they keep detail near the camera and coarsen with distance (Terrain3D uses clipmaps, Unity's Pixel Error setting trades accuracy for speed). Mesh tiles need you to do that work: LODs per tile, and tiles small enough to cull.

Choose mesh tiles when the ground has overhangs, caves or hard edges a heightfield cannot express, when the level is small (a few tiles), when you target the web or Godot without an add-on, or when the ground is part of an art kit. Choose the engine's system for large open areas, painted layers, runtime sculpting, and grass and detail systems that read the layer weights. The Outpost uses a 64 m tile at 0.5 m spacing: small enough to ship as a mesh, and a standard size for all three engines' heightfield importers.

## 10.2 Two ways to build a heightfield in Blender

**Displace on a grid.** Subdivide a plane to the target vertex count, add a **Displace** modifier with an image texture, set **Coordinates** to **UV**, **Strength** to the height range and **Midlevel** to 0. This is the route for heightmaps made elsewhere (in a terrain tool, from survey data, or painted), and the image stays the source of truth. Section 10.4 shows the three settings that make it exact.

**Geometry Nodes.** A **Grid** node makes the vertices, a **Noise Texture** or any field sets their height, and further nodes erode, terrace and cut. Everything is a parameter, the tree can store attributes (height, slope, a path mask) for later steps, and a different seed is a different tile. This is the route for generated ground, and the one the Outpost uses.

Both produce the same thing: a regular grid of heights. Keep it regular. Splatmaps, heightmap export, engine import and the erosion pass below all rely on vertex *i* sitting at a known row and column.

## 10.3 Running project: the TerrainTile generator

`TerrainTile` builds the tile in five stages, each controlled by modifier inputs:

1. **Shape.** A 64 m **Grid** with 129 vertices per side, its UV map stored as a `UVMap` corner attribute. A 3D **Noise Texture** in Multifractal mode gives rough peaks and calmer lowland. Multifractal noise has no fixed output range, so **Field Min & Max** measures the tile's own minimum and maximum and a **Map Range** stretches them to 0..1. A power of 1.8 flattens the valleys, which gives room to build, and the result is scaled to Height (9 m).
2. **Path cut.** The path is a Bezier curve read through **Object Info** and **Curve to Mesh**. **Geometry Proximity** to its edges, measured in the ground plane, gives a mask that is 1 within 2.5 m and fades out by 6.25 m. The road's height is a 60-iteration **Blur Attribute** of the terrain, read at the nearest point *on* the path, so the road is level across its width and gentle along it. It is sunk 15 cm to read as a worn track.
3. **Thermal erosion** in a repeat zone (below).
4. **Terraces.** Height snaps towards 1.5 m steps with a smoothstep riser, mixed in at 35% and faded out on the path.
5. **Attributes and material.** `height` (meters), `slope` (degrees, from the vertex normal) and `path` (the mask) are stored on points for the splatmap and the scatter. **Set Material** assigns the terrain material, because geometry made by nodes carries none of its own: without it the tile renders with the default material whatever slot the object has.

```python
# file: ch10_terrain.py
"""Chapter 10: the TerrainTile generator (module; run it for a demo).

A 64 m tile on a 129 x 129 vertex grid (0.5 m spacing), shaped by noise,
relaxed where it is too steep by a repeat zone, terraced, and cut by a path.
It stores three point attributes the rest of the chapter reads:
height (metres), slope (degrees) and path (1 on the path, 0 away from it).
"""
import math
import time
import bpy
import numpy as np
import adv_common as C
import ch02_gnkit as G

SIZE = 64.0          # metres per side
RES = 129            # vertices per side: 2^7 + 1, a size Unity accepts directly
PATH_POINTS = ((-34, -10, 0), (-14, -4, 0), (2, -9, 0), (16, 2, 0), (34, 6, 0))


def make_path(name="OutpostPath"):
    """A Bezier curve across the tile; the tree reads it through Object Info."""
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '3D'
    sp = cu.splines.new('BEZIER')
    sp.bezier_points.add(len(PATH_POINTS) - 1)
    for bp, co in zip(sp.bezier_points, PATH_POINTS):
        bp.co = co
        bp.handle_left_type = bp.handle_right_type = 'AUTO'
    cu.resolution_u = 8
    return C.link(bpy.data.objects.new(name, cu))


def build_terrain_tile():
    t = G.new_tree("TerrainTile", inputs=[
        ("Geometry", "GEOMETRY"), ("Seed", "INT", 3, 0, 10000),
        ("Height", "FLOAT", 9.0, 0.0, 100.0), ("Feature Size", "FLOAT", 40.0, 2.0, 500.0),
        ("Relax Steps", "INT", 30, 0, 500), ("Talus", "FLOAT", 32.0, 5.0, 80.0),
        ("Terrace Step", "FLOAT", 1.5, 0.1, 20.0), ("Terrace", "FLOAT", 0.35, 0.0, 1.0),
        ("Path", "OBJECT"), ("Path Width", "FLOAT", 2.5, 0.0, 20.0), ("Material", "MATERIAL")])
    IN, OUT = t.nodes["IN"], t.nodes["OUT"]
    N = lambda idname, **kw: G.node(t, idname, **kw)

    def math_node(op, a=None, b=None, c=None):
        m = N("ShaderNodeMath", operation=op)
        for i, v in enumerate((a, b, c)):
            if v is None:
                continue
            s = m.inputs[i]
            if isinstance(v, (int, float)):
                s.default_value = v
            else:
                t.links.new(v, s)
        return m.outputs[0]

    grid = N("GeometryNodeMeshGrid", Size_X=SIZE, Size_Y=SIZE)
    G.sock(grid, "Vertices X").default_value = RES
    G.sock(grid, "Vertices Y").default_value = RES
    uv = N("GeometryNodeStoreNamedAttribute", data_type='FLOAT2', domain='CORNER', Name="UVMap")
    G.link(t, grid, "Mesh", uv, "Geometry")
    G.link(t, grid, "UV Map", uv, "Value", b_kind='VECTOR')

    # 1. Noise. Multifractal makes rough peaks and calmer lowlands; the seed
    #    shifts the sample position so each seed is a different tile.
    pos = N("GeometryNodeInputPosition")
    seedv = N("ShaderNodeCombineXYZ")
    sx = math_node('MULTIPLY', G.sock(IN, "Seed", out=True), 17.31)
    t.links.new(sx, seedv.inputs["X"]); t.links.new(sx, seedv.inputs["Y"])
    p = N("ShaderNodeVectorMath", operation='ADD')
    G.link(t, pos, "Position", p, "Vector")
    G.link(t, seedv, "Vector", p, "Vector_001")
    noise = N("ShaderNodeTexNoise", noise_dimensions='3D', noise_type='MULTIFRACTAL')
    G.sock(noise, "Detail").default_value = 6.0
    G.sock(noise, "Roughness").default_value = 0.45
    G.link(t, p, "Vector", noise, "Vector")
    t.links.new(math_node('DIVIDE', 1.0, G.sock(IN, "Feature Size", out=True)), G.sock(noise, "Scale"))
    # Multifractal noise has no fixed range, so measure it: Field Min & Max
    # gives the tile's own extremes and Map Range stretches them to 0..1.
    # A power curve then flattens the valleys (room to build) and sharpens peaks.
    mm = N("GeometryNodeFieldMinAndMax", data_type='FLOAT', domain='POINT')
    G.link(t, noise, "Fac", mm, "Value")
    h01 = N("ShaderNodeMapRange", clamp=True)
    G.link(t, noise, "Fac", h01, "Value")
    G.link(t, mm, "Min", h01, "From Min")
    G.link(t, mm, "Max", h01, "From Max")
    z0 = math_node('MULTIPLY', math_node('POWER', G.sock(h01, "Result", out=True), 1.8),
                   G.sock(IN, "Height", out=True))
    lift = N("ShaderNodeCombineXYZ")
    t.links.new(z0, lift.inputs["Z"])
    shaped = N("GeometryNodeSetPosition")
    G.link(t, uv, "Geometry", shaped, "Geometry")
    G.link(t, lift, "Vector", shaped, "Offset")

    # 2. The path: distance in the ground plane to the curve gives a mask. The
    #    road's height comes from a heavily blurred copy of the terrain, read at
    #    the nearest point ON the path, so it is level across and gentle along.
    #    The regular grid turns that point into a vertex index directly.
    #    It runs before erosion, so erosion softens the cut banks.
    info = N("GeometryNodeObjectInfo", transform_space='RELATIVE')
    G.link(t, IN, "Path", info, "Object")
    c2m = N("GeometryNodeCurveToMesh")
    G.link(t, info, "Geometry", c2m, "Curve")
    pp = N("ShaderNodeSeparateXYZ")
    G.link(t, N("GeometryNodeInputPosition"), "Position", pp, "Vector")
    flat = N("ShaderNodeCombineXYZ")
    G.link(t, pp, "X", flat, "X"); G.link(t, pp, "Y", flat, "Y")
    prox = N("GeometryNodeProximity", target_element='EDGES')
    G.link(t, c2m, "Mesh", prox, "Target")
    G.link(t, flat, "Vector", prox, "Source Position")
    pmask = N("ShaderNodeMapRange", clamp=True, interpolation_type='SMOOTHSTEP')
    G.link(t, prox, "Distance", pmask, "Value")
    G.link(t, IN, "Path Width", pmask, "From Min")
    t.links.new(math_node('MULTIPLY', G.sock(IN, "Path Width", out=True), 2.5), G.sock(pmask, "From Max"))
    G.sock(pmask, "To Min").default_value = 1.0
    G.sock(pmask, "To Max").default_value = 0.0
    wide = N("GeometryNodeBlurAttribute", data_type='FLOAT')
    G.link(t, pp, "Z", wide, "Value")
    G.sock(wide, "Iterations").default_value = 60
    near = N("ShaderNodeSeparateXYZ")
    G.link(t, prox, "Position", near, "Vector")
    cell = lambda c: math_node('ROUND', math_node('MULTIPLY_ADD', c, (RES - 1) / SIZE, (RES - 1) / 2))
    near_idx = math_node('MULTIPLY_ADD', cell(G.sock(near, "X", out=True)), RES, cell(G.sock(near, "Y", out=True)))
    road = N("GeometryNodeFieldAtIndex", data_type='FLOAT', domain='POINT')
    t.links.new(G.sock(wide, "Value", out=True), G.sock(road, "Value", kind='VALUE'))
    t.links.new(near_idx, G.sock(road, "Index"))
    cut = N("ShaderNodeMix", data_type='FLOAT')
    t.links.new(G.sock(pmask, "Result", out=True), G.sock(cut, "Factor", kind='VALUE'))
    G.link(t, pp, "Z", cut, "A", b_kind='VALUE')
    t.links.new(math_node('SUBTRACT', G.sock(road, "Value", out=True, kind='VALUE'), 0.15),
                G.sock(cut, "B", kind='VALUE'))   # sunk 15 cm: a worn track
    cutpos = N("ShaderNodeCombineXYZ")
    G.link(t, pp, "X", cutpos, "X"); G.link(t, pp, "Y", cutpos, "Y")
    t.links.new(G.sock(cut, "Result", out=True, kind='VALUE'), cutpos.inputs["Z"])
    carved = N("GeometryNodeSetPosition")
    G.link(t, shaped, "Geometry", carved, "Geometry")
    G.link(t, cutpos, "Vector", carved, "Position")

    # 3. Thermal erosion in a repeat zone. Wherever the drop to a neighbor is
    #    steeper than the talus angle, part of the excess slides down to that
    #    neighbor. The grid is regular (index = column * RES + row), so the four
    #    neighbors are index +-1 and +-RES, read with Evaluate at Index. Every step
    #    needs the heights the previous step produced: a repeat zone.
    rin, rout = N("GeometryNodeRepeatInput"), N("GeometryNodeRepeatOutput")
    rin.pair_with_output(rout)
    G.link(t, IN, "Relax Steps", rin, "Iterations")
    G.link(t, carved, "Geometry", rin, "Item_0")
    idx = G.sock(N("GeometryNodeInputIndex"), "Index", out=True)
    row = math_node('MODULO', idx, RES)
    pz = N("ShaderNodeSeparateXYZ")
    G.link(t, N("GeometryNodeInputPosition"), "Position", pz, "Vector")
    z = G.sock(pz, "Z", out=True)
    spacing = SIZE / (RES - 1)
    talus = math_node('MULTIPLY', math_node('TANGENT', math_node('RADIANS', G.sock(IN, "Talus", out=True))),
                      spacing)                     # largest allowed drop between neighbors, metres
    total = None
    for offset, valid in ((1, math_node('LESS_THAN', row, RES - 1.5)), (-1, math_node('GREATER_THAN', row, 0.5)),
                          (RES, math_node('LESS_THAN', idx, RES * RES - RES - 0.5)),
                          (-RES, math_node('GREATER_THAN', idx, RES - 0.5))):
        nidx = math_node('MULTIPLY_ADD', valid, float(offset), idx)    # stay put at the border
        fat = N("GeometryNodeFieldAtIndex", data_type='FLOAT', domain='POINT')
        t.links.new(z, G.sock(fat, "Value", kind='VALUE'))
        t.links.new(nidx, G.sock(fat, "Index"))
        d = math_node('SUBTRACT', z, G.sock(fat, "Value", out=True, kind='VALUE'))
        give = math_node('MAXIMUM', math_node('SUBTRACT', d, talus), 0.0)
        take = math_node('MAXIMUM', math_node('SUBTRACT', math_node('MULTIPLY', d, -1.0), talus), 0.0)
        flow = math_node('SUBTRACT', take, give)
        total = flow if total is None else math_node('ADD', total, flow)
    off = N("ShaderNodeCombineXYZ")
    t.links.new(math_node('MULTIPLY', total, 0.25), off.inputs["Z"])  # 1/4: one share per neighbor
    relax = N("GeometryNodeSetPosition")
    G.link(t, rin, "Item_0", relax, "Geometry")
    G.link(t, off, "Vector", relax, "Offset")
    G.link(t, relax, "Geometry", rout, "Item_0")

    # 4. Terraces: snap height towards steps with a smooth riser, mixed by
    #    Terrace and faded out on the path so the road stays smooth.
    tz = N("ShaderNodeSeparateXYZ")
    G.link(t, N("GeometryNodeInputPosition"), "Position", tz, "Vector")
    q = math_node('DIVIDE', G.sock(tz, "Z", out=True), G.sock(IN, "Terrace Step", out=True))
    riser = N("ShaderNodeMapRange", clamp=True, interpolation_type='SMOOTHSTEP')
    t.links.new(math_node('FRACT', q), G.sock(riser, "Value"))
    G.sock(riser, "From Min").default_value = 0.4
    G.sock(riser, "From Max").default_value = 0.6
    stepped = math_node('MULTIPLY', math_node('ADD', math_node('FLOOR', q), G.sock(riser, "Result", out=True)),
                        G.sock(IN, "Terrace Step", out=True))
    tfac = math_node('MULTIPLY', G.sock(IN, "Terrace", out=True),
                     math_node('SUBTRACT', 1.0, G.sock(pmask, "Result", out=True)))
    mixz = N("ShaderNodeMix", data_type='FLOAT')
    t.links.new(tfac, G.sock(mixz, "Factor", kind='VALUE'))
    G.link(t, tz, "Z", mixz, "A", b_kind='VALUE')
    t.links.new(stepped, G.sock(mixz, "B", kind='VALUE'))
    newpos = N("ShaderNodeCombineXYZ")
    G.link(t, tz, "X", newpos, "X"); G.link(t, tz, "Y", newpos, "Y")
    t.links.new(G.sock(mixz, "Result", out=True, kind='VALUE'), newpos.inputs["Z"])
    final = N("GeometryNodeSetPosition")
    G.link(t, rout, "Item_0", final, "Geometry")
    G.link(t, newpos, "Vector", final, "Position")

    # 5. Attributes for splatmaps and scattering (point domain, metres/degrees).
    geo = G.sock(final, "Geometry", out=True)
    fz = N("ShaderNodeSeparateXYZ")
    G.link(t, N("GeometryNodeInputPosition"), "Position", fz, "Vector")
    fn = N("ShaderNodeSeparateXYZ")
    G.link(t, N("GeometryNodeInputNormal"), "Normal", fn, "Vector")
    fslope = math_node('DEGREES', math_node('ARCCOSINE', G.sock(fn, "Z", out=True)))
    for name, value in (("height", G.sock(fz, "Z", out=True)), ("slope", fslope),
                        ("path", G.sock(pmask, "Result", out=True))):
        st = N("GeometryNodeStoreNamedAttribute", data_type='FLOAT', domain='POINT', Name=name)
        t.links.new(geo, G.sock(st, "Geometry"))
        t.links.new(value, G.sock(st, "Value", kind='VALUE'))
        geo = G.sock(st, "Geometry", out=True)
    # Geometry made by nodes carries no material of its own: set it here.
    setmat = N("GeometryNodeSetMaterial")
    t.links.new(geo, G.sock(setmat, "Geometry"))
    G.link(t, IN, "Material", setmat, "Material")
    smooth = N("GeometryNodeSetShadeSmooth")
    G.link(t, setmat, "Geometry", smooth, "Geometry")
    G.link(t, smooth, "Geometry", OUT, "Geometry")
    G.arrange(t)
    return t


def terrain_object(name="Terrain", path=None, **inputs):
    ob = C.mesh_object(name, bpy.data.meshes.new(name))
    mod = G.add_modifier(ob, bpy.data.node_groups.get("TerrainTile") or build_terrain_tile())
    if path is not None:
        G.set_input(mod, "Path", path)
    for k, v in inputs.items():
        G.set_input(mod, k, v)
    return ob, mod


def grid_arrays(ob):
    """Evaluated attributes as RES x RES arrays, row 0 = south (-Y), col 0 = west (-X)."""
    me = G.evaluated_mesh(ob)
    co = np.zeros(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    order = np.lexsort((co[:, 0], co[:, 1]))          # sort by Y, then X
    out = {"z": co[order, 2].reshape(RES, RES)}
    for nm in ("height", "slope", "path"):
        out[nm] = G.attr_array(me, nm)[order].reshape(RES, RES)
    out["tris"] = len(me.polygons) * 2
    G.clear(ob)
    return out


def save_heightmap_png(z, path, lo, hi, bits=16):
    """Grayscale PNG, 0 = lo metres, 1 = hi metres. Non-Color data: no view transform."""
    n = z.shape[0]
    img = bpy.data.images.new("Height_export", n, n, float_buffer=True, is_data=True)
    v = np.clip((z - lo) / (hi - lo), 0, 1).astype(np.float32)
    px = np.ones((n, n, 4), np.float32)
    px[..., 0] = px[..., 1] = px[..., 2] = v           # Blender rows run bottom to top
    img.pixels.foreach_set(px.ravel())
    st = bpy.context.scene.render.image_settings
    st.file_format, st.color_mode, st.color_depth = 'PNG', 'BW', str(bits)
    img.save_render(path, scene=bpy.context.scene)
    bpy.data.images.remove(img)
    return path


if __name__ == "__main__":
    C.reset()
    path = make_path()
    ob, mod = terrain_object(path=path, Terrace=0.0)
    print(f"{'erosion':>7s} {'eval ms':>7s} {'max m':>6s} {'mean m':>7s} {'mean slope':>10s} "
          f"{'>40 deg %':>9s} {'max slope':>9s}")
    for steps in (0, 10, 30, 100):
        G.set_input(mod, "Relax Steps", steps)
        t0 = time.perf_counter()
        a = grid_arrays(ob)
        ms = (time.perf_counter() - t0) * 1000
        s = a["slope"]
        print(f"{steps:7d} {ms:7.0f} {a['z'].max():6.2f} {a['z'].mean():7.3f} {s.mean():10.1f} "
              f"{(s > 40).mean() * 100:9.2f} {s.max():9.1f}")
    G.set_input(mod, "Relax Steps", 30)
    G.set_input(mod, "Terrace", 0.35)
    a = grid_arrays(ob)
    on = a["path"] > 0.99
    gy, gx = np.gradient(a["z"], SIZE / (RES - 1))
    grade = np.degrees(np.arctan(np.hypot(gx, gy)))
    print(f"final tile: {RES}x{RES} verts, {SIZE / (RES - 1):.2f} m spacing, {a['tris']} triangles, "
          f"height {a['z'].min():.2f} to {a['z'].max():.2f} m")
    print(f"path: {on.mean() * 100:.1f}% of vertices, mean grade on path {grade[on].mean():.1f} deg "
          f"vs {grade[~on].mean():.1f} deg elsewhere")
    flat = a["slope"] < 5
    print(f"flat (<5 deg): {flat.mean() * 100:.1f}% of vertices; terraces add "
          f"{(a['slope'] > 40).mean() * 100:.2f}% steeper than 40 deg (rock faces)")
    bpy.ops.wm.save_as_mainfile(filepath=C.work("ch10_terrain.blend"))
```

```text
erosion eval ms  max m  mean m mean slope >40 deg % max slope
      0      30   9.00   1.889       13.8      4.45      85.0
     10      34   8.91   1.889       13.8      3.79      54.5
     30      50   8.87   1.889       13.8      2.34      45.3
    100      89   8.76   1.889       13.7      0.96      42.2
final tile: 129x129 verts, 0.50 m spacing, 32768 triangles, height 0.00 to 8.91 m
path: 9.3% of vertices, mean grade on path 9.8 deg vs 14.3 deg elsewhere
flat (<5 deg): 30.7% of vertices; terraces add 4.09% steeper than 40 deg (rock faces)
```

**Why erosion needs a repeat zone, and why blur is not erosion.** Thermal erosion moves material downhill wherever the drop between neighbors exceeds the **talus angle**, the steepest slope loose material can hold. The first version of this tree used Blur Attribute on height, gated by slope. It changed nothing measurable: the share of ground steeper than 35 degrees stayed the same after 40 steps. Blurring averages each vertex with its neighbors, and on a straight slope that average is the vertex's own height, so blur only rounds ridges and creases; it never makes a steep plane less steep.

The version here does what erosion does. Because the grid is regular (index = column × 129 + row), the four neighbors of vertex *i* are *i* ± 1 and *i* ± 129, read with **Evaluate at Index**. For each neighbor, the excess drop beyond `tan(talus) × spacing` is computed; a vertex gives a quarter of its excess to each lower neighbor and receives from each higher one. Each step needs the heights the previous step produced, which is exactly what a repeat zone is for.

Reading the output:

1. **The share of slopes over 40 degrees falls from 4.45% to 2.34% in 30 steps** and to 0.96% in 100. The maximum falls from 85 degrees (the vertical banks of the path cut) to 45. Running erosion after the cut is deliberate: it turns the cut walls into banks a character could climb.
2. **The mean height does not change** (1.889 m in every row). Every transfer is symmetric, so material moves but is never created or destroyed. That is a cheap correctness test for any erosion code you write.
3. **Cost is small.** 30 steps add about 20 ms to the evaluation of a 16,641-vertex tile on this machine. A 513 × 513 tile has 16 times the vertices; expect the cost to scale with vertices × steps.
4. **The path is gentler than its surroundings** (9.8 degrees mean grade against 14.3), and the terraces put 4.09% of the tile above 40 degrees: cliffs that the splatmap will paint as rock.

## 10.4 Heightmaps out: bit depth, orientation and the half-texel trap

A heightmap is a contract: pixel (*x*, *y*) holds the height of vertex (*x*, *y*), scaled from a known minimum to a known maximum. Three things break it silently. The script exports the tile three ways and reads each one back through a Displace modifier on a fresh grid, comparing heights vertex by vertex.

```python
# file: ch10_heightmap.py
"""Chapter 10: export the tile as heightmaps and read them back with Displace.

Round-tripping through an image is the honest test of a heightmap pipeline:
bit depth, orientation and texel alignment all show up as metres of error.
"""
import os
import bpy
import bmesh
import numpy as np
from mathutils import Vector
import adv_common as C
import ch02_gnkit as G
import ch10_terrain as T

C.reset()
terrain, mod = T.terrain_object(path=T.make_path())
z = T.grid_arrays(terrain)["z"]
lo, hi = float(z.min()), float(z.max())
span = hi - lo

# 1. Files: 16-bit and 8-bit grayscale PNG, and raw little-endian 16-bit (.r16).
files = {"16-bit PNG": T.save_heightmap_png(z, C.work("ch10_height16.png"), lo, hi, 16),
         "8-bit PNG": T.save_heightmap_png(z, C.work("ch10_height8.png"), lo, hi, 8)}
r16 = np.round((z - lo) / span * 65535).astype("<u2")
r16.tofile(C.work("ch10_height.r16"))                # row 0 = south edge, as in Blender
files["raw .r16"] = C.work("ch10_height.r16")
print(f"tile {T.SIZE:.0f} m, {T.RES}x{T.RES} samples, heights {lo:.2f} to {hi:.2f} m (span {span:.2f} m)")
for name, path in files.items():
    step = span / (65535 if "16" in name else 255) * 1000
    print(f"  {name:11s} {os.path.getsize(path) / 1024:6.1f} KiB   one step = {step:7.3f} mm")


def displaced(img, half_texel_fix, interpolate, extension):
    """A plain grid with the same vertex count, raised by a Displace modifier."""
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    bmesh.ops.create_grid(bm, x_segments=T.RES - 1, y_segments=T.RES - 1, size=T.SIZE / 2, calc_uvs=True)
    if half_texel_fix:          # UV 0..1 spans pixel edges; vertices need pixel centres
        for f in bm.faces:
            for loop in f.loops:
                loop[uv].uv = (loop[uv].uv * (T.RES - 1) + Vector((0.5, 0.5))) / T.RES
    ob = C.mesh_object("Displaced", bm)
    tex = bpy.data.textures.new("Height", 'IMAGE')
    tex.image, tex.use_interpolation, tex.extension = img, interpolate, extension
    d = ob.modifiers.new("Displace", 'DISPLACE')
    d.texture, d.texture_coords, d.direction = tex, 'UV', 'Z'
    d.strength, d.mid_level = span, 0.0          # 0 -> lo, 1 -> hi
    me = G.evaluated_mesh(ob)
    co = np.zeros(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    out = co[np.lexsort((co[:, 0], co[:, 1])), 2].reshape(T.RES, T.RES) + lo
    G.clear(ob)
    bpy.data.objects.remove(ob)
    return out


def slope_deg(h):
    gy, gx = np.gradient(h, T.SIZE / (T.RES - 1))
    return np.degrees(np.arctan(np.hypot(gx, gy)))


print(f"\n{'file':11s} {'UVs':9s} {'filter':8s} {'edges':7s} {'max err m':>9s} {'mean err m':>10s} {'slope err':>9s}")
for name, png in (("16-bit PNG", "ch10_height16.png"), ("8-bit PNG", "ch10_height8.png")):
    img = bpy.data.images.load(C.work(png))
    img.colorspace_settings.name = 'Non-Color'      # heights are data, not color
    cases = [(False, True, 'REPEAT'), (False, True, 'EXTEND'), (True, True, 'EXTEND')]
    if name.startswith("8"):
        cases = cases[2:]
    for fix, interp, ext in cases:
        h = displaced(img, fix, interp, ext)
        err = np.abs(h - z)
        serr = np.abs(slope_deg(h) - slope_deg(z)).mean()
        print(f"{name:11s} {'centred' if fix else 'raw 0..1':9s} {'linear' if interp else 'nearest':8s} "
              f"{ext.lower():7s} {err.max():9.4f} {err.mean():10.4f} {serr:8.2f}d")

# 2. Engine sizes. Unity wants 2^n + 1 samples, Unreal (k * quads + 1), e.g. 127.
def resample(h, n):
    x = np.linspace(0, h.shape[0] - 1, n)
    i0 = np.clip(np.floor(x).astype(int), 0, h.shape[0] - 2)
    f = x - i0
    rows = h[i0] * (1 - f)[:, None] + h[i0 + 1] * f[:, None]
    return rows[:, i0] * (1 - f)[None, :] + rows[:, i0 + 1] * f[None, :]


h127 = resample(z, 127)
back = resample(h127, T.RES)
print(f"\nUnity:  {T.RES} samples as is; Terrain Width/Length {T.SIZE:.0f} m, Terrain Height {span:.2f} m")
print(f"Unreal: 127x127 (1 component, 2x2 sections of 63 quads); spacing {T.SIZE / 126 * 100:.2f} cm "
      f"(X/Y scale), Z scale {span * 100 / 512:.4f}; resample error {np.abs(back - z).max() * 1000:.0f} mm max")
print(f"Godot (Terrain3D): vertex_spacing {T.SIZE / (T.RES - 1):.2f}, region size 128 covers the tile "
      f"({128 * T.SIZE / (T.RES - 1):.0f} m); import the 16-bit data as .r16 or EXR")
print(f"orientation check: SW corner {z[0, 0]:.2f} m, NE corner {z[-1, -1]:.2f} m, "
      f"r16 first value {r16[0, 0]} last {r16[-1, -1]}")
```

```text
tile 64 m, 129x129 samples, heights 0.00 to 8.91 m (span 8.91 m)
  16-bit PNG    26.8 KiB   one step =   0.136 mm
  8-bit PNG      8.0 KiB   one step =  34.958 mm
  raw .r16      32.5 KiB   one step =   0.136 mm
file        UVs       filter   edges   max err m mean err m slope err
16-bit PNG  raw 0..1  linear   repeat     2.8725     0.0540     3.01d
16-bit PNG  raw 0..1  linear   extend     0.4324     0.0347     1.69d
16-bit PNG  centred   linear   extend     0.0001     0.0000     0.00d
8-bit PNG   centred   linear   extend     0.0175     0.0088     0.64d
Unity:  129 samples as is; Terrain Width/Length 64 m, Terrain Height 8.91 m
Unreal: 127x127 (1 component, 2x2 sections of 63 quads); spacing 50.79 cm (X/Y scale), Z scale 1.7411; resample error 328 mm max
Godot (Terrain3D): vertex_spacing 0.50, region size 128 covers the tile (64 m); import the 16-bit data as .r16 or EXR
orientation check: SW corner 1.42 m, NE corner 2.43 m, r16 first value 10430 last 17844
```

1. **Bit depth.** An 8-bit image has 255 steps; over this tile's 8.91 m span each step is 35 mm, and the round trip is off by up to 17.5 mm. That sounds harmless, but slopes are differences between neighbors, and the average slope error is 0.64 degrees: lighting shows it as fine terracing on every gentle hill. A 16-bit image has 65,535 steps of 0.14 mm. Always export heights at 16 bits (or as floats in EXR); every engine page cited in this chapter says the same.
2. **The half-texel offset.** A UV of 0 is the left *edge* of pixel 0, not its center. With the grid's own 0..1 UVs, vertex 0 samples halfway between pixel 0 and whatever lies beyond it. With **Extension** set to **Repeat** (the default), that is the opposite edge of the image, and the round trip is off by 2.87 m along the borders. With **Extend** the border clamps, but every interior vertex still samples half a pixel away from its own value: up to 0.43 m of error where the ground is steepest. The fix is to remap UVs to pixel centers, `u' = (u × (N − 1) + 0.5) / N`; then the error is zero to within 16-bit precision. Engines import heightmaps sample for sample, so the trap only bites inside Blender, but it bites every time you displace by an image there.
3. **Orientation.** Blender stores image rows bottom to top, so row 0 of the PNG is the south (−Y) edge of the tile here. Most image tools and some engines put row 0 at the top, and axis conventions differ (Unity's importer has a **Flip Vertically** option for exactly this). Print a pair of corner heights as the script does, and check them in the engine after the first import. A terrain imported mirrored still looks like terrain, which is why this mistake survives for weeks.

The script writes the 16-bit PNG with `save_render()` on a **Non-Color** float image: Blender skips the view transform for data images, and the output is a single-channel 16-bit grayscale PNG (color type 0 in the PNG header), the format Unreal's page asks for. The raw `.r16` file is the same numbers as little-endian 16-bit integers with no header, so its width, height and height range must travel separately; put them in the file name or a sidecar JSON.

**Sizes and scales per engine.** The tile has 129 samples per side, which is 2⁷ + 1 and fits Unity directly: Terrain Width and Length 64 m, Terrain Height 8.91 m. Unreal's sizes are built from sections of 63 or 127 quads, so the nearest is 127 × 127, and resampling 129 to 127 smears terrace edges by up to 33 cm. The better fix is to generate at 127 in the first place (exercise 1). Unreal's Z scale maps the 16-bit range to ±256 cm at a scale of 1, so a span of *S* centimeters needs a Z scale of *S*/512: 1.7411 here. Terrain3D expects one pixel per vertex at its `vertex_spacing`; set it to 0.5 for this tile.

## 10.5 Splatmaps from height and slope

A **splatmap** (Unity calls it the control texture) stores one weight per terrain layer per texel. The terrain shader blends the layers' texture sets by those weights. With four layers, one RGBA texture holds them all:

| Channel | Layer | Rule |
| --- | --- | --- |
| R | Dirt | The base: whatever no other rule claims |
| G | Weeds | Slope under 14 to 22 degrees and height under 5 to 6.5 m, broken into patches by noise |
| B | Rock | Slope above 30 to 40 degrees |
| A | Gravel | The path mask |

Each rule is a mask painted *over* the layers below it: multiply all existing weights by (1 − mask) and add the mask to its own channel. The weights then sum to exactly 1 everywhere without a separate normalization, and the priority is explicit: the path wins over rock, rock over weeds.

```python
# file: ch10_splatmap.py
"""Chapter 10: a splatmap from height, slope and the path, saved as RGBA.

Channels: R dirt (the base), G weeds, B rock, A path gravel. Each rule is a
mask painted over the layers below it, so the four weights always sum to 1.
"""
import os
import bpy
import numpy as np
import adv_common as C
import ch10_terrain as T

LAYERS = ("dirt", "weeds", "rock", "gravel")
SPLAT = 256                     # splat texels per side: 4 per metre on a 64 m tile


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def resample(h, n):
    """Bilinear resize of a square array to n x n samples (corners kept)."""
    x = np.linspace(0, h.shape[0] - 1, n)
    i0 = np.clip(np.floor(x).astype(int), 0, h.shape[0] - 2)
    f = x - i0
    rows = h[i0] * (1 - f)[:, None] + h[i0 + 1] * f[:, None]
    return rows[:, i0] * (1 - f)[None, :] + rows[:, i0 + 1] * f[None, :]


def breakup(n, seed=7, passes=6):
    """Cheap tileable-enough noise: blurred white noise, 0..1."""
    r = np.random.default_rng(seed).random((n, n))
    for _ in range(passes):
        r = (r + np.roll(r, 1, 0) + np.roll(r, -1, 0) + np.roll(r, 1, 1) + np.roll(r, -1, 1)) / 5
    return (r - r.min()) / (r.max() - r.min())


def splat_weights(a, n=SPLAT):
    h, s, p = (resample(a[k], n) for k in ("height", "slope", "path"))
    w = np.zeros((n, n, 4))
    w[..., 0] = 1.0                                            # dirt everywhere first
    rules = (
        (1, smoothstep(22, 14, s) * smoothstep(6.5, 5.0, h)    # weeds: flat, not on hilltops
            * smoothstep(0.35, 0.6, breakup(n))),               # ... in patches
        (2, smoothstep(30, 40, s)),                             # rock: steep faces
        (3, smoothstep(0.2, 0.8, p)),                           # gravel: the path wins
    )
    for ch, m in rules:
        w *= (1 - m)[..., None]
        w[..., ch] += m
    return w


def to_bytes(w):
    """Quantise to 8 bits, then give the rounding error to the largest channel
    so every texel sums to exactly 255."""
    q = np.round(w * 255).astype(np.int32)
    err = 255 - q.sum(-1)
    big = w.argmax(-1)
    np.put_along_axis(q, big[..., None], np.take_along_axis(q, big[..., None], -1) + err[..., None], -1)
    return q.astype(np.uint8), err


def save_rgba(q, path, alpha_mode):
    n = q.shape[0]
    img = bpy.data.images.new("Splat", n, n, alpha=True)
    img.colorspace_settings.name = 'Non-Color'
    img.alpha_mode = alpha_mode
    img.pixels.foreach_set((q.astype(np.float32) / 255).ravel())
    img.filepath_raw, img.file_format = path, 'PNG'
    img.save()
    bpy.data.images.remove(img)
    back = bpy.data.images.load(path)
    back.colorspace_settings.name = 'Non-Color'
    back.alpha_mode = alpha_mode
    px = np.zeros(n * n * 4, np.float32)
    back.pixels.foreach_get(px)
    bpy.data.images.remove(back)
    return np.round(px.reshape(n, n, 4) * 255).astype(np.int32)


if __name__ == "__main__":
    C.reset()
    terrain, _ = T.terrain_object(path=T.make_path())
    a = T.grid_arrays(terrain)
    w = splat_weights(a)
    q, err = to_bytes(w)
    print(f"splatmap {SPLAT}x{SPLAT} for a {T.SIZE:.0f} m tile: {SPLAT / T.SIZE:.0f} texels per metre")
    print(f"float sums {w.sum(-1).min():.4f}..{w.sum(-1).max():.4f}; 8-bit rounding error "
          f"{err.min():+d}..{err.max():+d} before the fix, sums after fix {q.sum(-1, dtype=int).min()}"
          f"..{q.sum(-1, dtype=int).max()}")
    for i, name in enumerate(LAYERS):
        cov = q[..., i] / 255
        print(f"  {'RGBA'[i]} {name:7s} average weight {cov.mean() * 100:5.1f}%   dominant on "
              f"{(q.argmax(-1) == i).mean() * 100:5.1f}% of texels")
    # Channel Packed tells Blender the alpha is data, never to be premultiplied.
    back = save_rgba(q, C.work("ch10_splat.png"), 'CHANNEL_PACKED')
    print(f"ch10_splat.png: {os.path.getsize(C.work('ch10_splat.png')) / 1024:.1f} KiB, read back with "
          f"{(np.abs(back - q).max(-1) > 0).sum()} changed texels")
    # Unreal imports one 8-bit grayscale weightmap per layer at the landscape's resolution.
    st = bpy.context.scene.render.image_settings
    st.file_format, st.color_mode, st.color_depth = 'PNG', 'BW', '8'
    for i, name in enumerate(LAYERS):
        g = resample(w[..., i], 127)
        img = bpy.data.images.new(name, 127, 127, is_data=True)
        px = np.ones((127, 127, 4), np.float32)
        px[..., :3] = g[..., None]
        img.pixels.foreach_set(px.ravel())
        img.save_render(C.work(f"ch10_layer_{name}.png"), scene=bpy.context.scene)
    sizes = [os.path.getsize(C.work(f"ch10_layer_{n}.png")) for n in LAYERS]
    print(f"Unreal layers: 4 grayscale PNGs at 127x127, {sum(sizes) / 1024:.1f} KiB in total")
    np.save(C.work("ch10_splat.npy"), q)
```

```text
splatmap 256x256 for a 64 m tile: 4 texels per metre
float sums 1.0000..1.0000; 8-bit rounding error -1..+1 before the fix, sums after fix 255..255
  R dirt    average weight  42.4%   dominant on  42.3% of texels
  G weeds   average weight  36.2%   dominant on  36.3% of texels
  B rock    average weight   6.3%   dominant on   6.2% of texels
  A gravel  average weight  15.0%   dominant on  15.1% of texels
ch10_splat.png: 90.4 KiB, read back with 0 changed texels
Unreal layers: 4 grayscale PNGs at 127x127, 29.4 KiB in total
```

<figure markdown="span">
  ![Left to right: the tile's 16-bit heightmap (brighter is higher, shown with a square-root curve so the lowlands are visible), the splatmap shown in its layer colors (brown dirt, green weeds, gray rock on the terrace risers, pale gravel along the path), and the 2 × 2 weed card atlas on gray.](images/blender-advanced/fig_ch10_maps.png){ loading=lazy }
  <figcaption>Left to right: the tile's 16-bit heightmap (brighter is higher, shown with a square-root curve so the lowlands are visible), the splatmap shown in its layer colors (brown dirt, green weeds, gray rock on the terrace risers, pale gravel along the path), and the 2 × 2 weed card atlas on gray.</figcaption>
</figure>

Points from the run:

1. **Rounding to 8 bits breaks the sum.** Four weights that sum to 1.0 round to four bytes that sum to 254, 255 or 256. Shaders that assume the sum is 1 then darken or brighten those texels. The fix costs one line: give the rounding error to the largest channel. Every texel then sums to exactly 255.
2. **Alpha is data here, not transparency.** The image is saved with **Alpha Mode** set to **Channel Packed**, which Blender describes as "Different images are packed in the RGB and alpha channels, and they should not affect each other". The round trip changed no texels. Do the same on import: no sRGB, and no import option that treats alpha as transparency, premultiplies it or bleeds color into "transparent" texels.
3. **Resolution.** 256 × 256 over 64 m is 4 texels per meter. That is enough for layer *boundaries*, because the layers themselves tile their own textures at full detail. Twice the heightmap resolution is a common starting point.
4. **Unreal wants one 8-bit grayscale file per layer** at the landscape's resolution (127 × 127 here), not an RGBA image. The script writes those too.

Generating the splatmap from the same attributes the scatter uses (next section) keeps ground and objects in agreement: weeds grow where the ground is painted with weeds, and no scrap lies on the gravel.

## 10.6 Scattering with rules

`ScatterRules` runs on its own object, reads the terrain through **Object Info**, and places two layers: scrap pieces (a Poisson minimum distance of 1.5 m, up to 0.08 per square meter) and weed cards (0.3 m, up to 2 per square meter). Each layer is **Distribute Points on Faces** in **Poisson Disk** mode, then **Instance on Points** picking a random member of a kit collection, a random yaw, a random scale and a small sink into the ground with **Translate Instances** in local space.

The rules split into two kinds, and they belong in different sockets:

| | Hard rules | Soft weights |
| --- | --- | --- |
| Examples | Slope under 28 degrees, below 5 m, 4 m from the path | The splatmap's weed weight, a painted density mask |
| Socket | **Selection** | **Density Factor** |
| Evaluated on | Faces: all or nothing per face | Points, interpolated across faces |
| Use the face's | **Normal > True Normal**, Position (its center) | UVs to sample an image, point attributes |

The **avoid area** is the path curve again: Geometry Proximity in the ground plane, compared with Clearance. Any other area to keep clear (a building pad, a spawn point, a road) works the same way, one Proximity per avoid object or one joined mesh for all of them.

```python
# file: ch10_scatter.py
"""Chapter 10: rule-based scattering of scrap and weeds over the terrain tile.

Module plus demo. ScatterRules reads the terrain's height and slope attributes,
the path curve (an avoid area) and the splatmap image, so weeds grow exactly
where the ground texture shows weeds. Every rule can be switched off, which
is how the demo measures what each one removes.
"""
import functools
import json
import math
import os
import bpy
import bmesh
import numpy as np
from mathutils import Matrix, Vector, kdtree
from mathutils.bvhtree import BVHTree
import adv_common as C
import ch02_gnkit as G
import ch10_terrain as T
import ch10_splatmap as S
import ch10_cards as K


def scrap_kit(coll):
    """Three low pieces of scrap: a bent plate, a beam and a drum."""
    mats = {"plate": ((0.42, 0.16, 0.05), 0.75, 0.3), "beam": ((0.13, 0.13, 0.14), 0.5, 0.9),
            "drum": ((0.55, 0.38, 0.06), 0.6, 0.2)}             # rust, steel, faded paint
    pieces = []
    for name, maker in (("plate", lambda bm: bmesh.ops.create_cube(bm, size=1.0)),
                        ("beam", lambda bm: bmesh.ops.create_cube(bm, size=1.0)),
                        ("drum", lambda bm: bmesh.ops.create_cone(bm, segments=10, radius1=0.3,
                                                                  radius2=0.3, depth=0.85, cap_ends=True))):
        bm = bmesh.new()
        maker(bm)
        if name == "plate":
            bmesh.ops.scale(bm, vec=(1.0, 0.7, 0.04), verts=bm.verts)
            bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0),
                             matrix=Matrix.Rotation(0.35, 3, 'Y'))
        elif name == "beam":
            bmesh.ops.scale(bm, vec=(1.6, 0.14, 0.14), verts=bm.verts)
        else:
            bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0),
                             matrix=Matrix.Rotation(math.pi / 2, 3, 'X'))
        bmesh.ops.translate(bm, vec=(0, 0, 0.1), verts=bm.verts)
        ob = C.mesh_object(f"SM_Scrap_{name}", bm, coll)
        ob.data.materials.append(C.bsdf_color(bpy.data.materials.new(f"MI_Scrap_{name}"), *mats[name]))
        pieces.append(ob)
    return pieces


def build_scatter_rules():
    t = G.new_tree("ScatterRules", inputs=[
        ("Geometry", "GEOMETRY"), ("Terrain", "OBJECT"), ("Avoid", "OBJECT"),
        ("Seed", "INT", 1, 0, 10000), ("Scrap Density", "FLOAT", 0.08, 0.0, 10.0),
        ("Weed Density", "FLOAT", 2.0, 0.0, 50.0), ("Max Slope", "FLOAT", 28.0, 0.0, 90.0),
        ("Max Height", "FLOAT", 5.0, -100.0, 1000.0), ("Clearance", "FLOAT", 4.0, 0.0, 50.0),
        ("Use Splat", "BOOL", True), ("Realize", "BOOL", False)])
    for nm, kind in (("Splat", "NodeSocketImage"), ("Scrap", "NodeSocketCollection"),
                     ("Weeds", "NodeSocketCollection")):
        t.interface.new_socket(nm, in_out="INPUT", socket_type=kind)
    IN, OUT = t.nodes["IN"], t.nodes["OUT"]
    N = lambda idname, **kw: G.node(t, idname, **kw)
    o = lambda node, key: G.sock(node, key, out=True)

    def math_node(op, a, b=None):
        m = N("ShaderNodeMath", operation=op)
        for i, v in enumerate((a, b)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                m.inputs[i].default_value = v
            else:
                t.links.new(v, m.inputs[i])
        return m.outputs[0]

    terrain = N("GeometryNodeObjectInfo", transform_space='RELATIVE')
    G.link(t, IN, "Terrain", terrain, "Object")
    attr = lambda name, kind='FLOAT': o(N("GeometryNodeInputNamedAttribute", data_type=kind, Name=name), "Attribute")

    # Hard rules go to Selection, which Distribute evaluates per FACE: the face
    # normal gives the face's own slope and Position gives its centre. A point
    # can then never land on a face that breaks a rule.
    fn = N("ShaderNodeSeparateXYZ")
    G.link(t, N("GeometryNodeInputNormal"), "True Normal", fn, "Vector")
    slope = math_node('DEGREES', math_node('ARCCOSINE', o(fn, "Z")))
    pos = N("ShaderNodeSeparateXYZ")
    G.link(t, N("GeometryNodeInputPosition"), "Position", pos, "Vector")
    height = o(pos, "Z")

    # Avoid area: distance to the path curve, measured flat in XY.
    avoid = N("GeometryNodeObjectInfo", transform_space='RELATIVE')
    G.link(t, IN, "Avoid", avoid, "Object")
    c2m = N("GeometryNodeCurveToMesh")
    G.link(t, avoid, "Geometry", c2m, "Curve")
    flat = N("ShaderNodeCombineXYZ")
    G.link(t, pos, "X", flat, "X"); G.link(t, pos, "Y", flat, "Y")
    prox = N("GeometryNodeProximity", target_element='EDGES')
    G.link(t, c2m, "Mesh", prox, "Target")
    G.link(t, flat, "Vector", prox, "Source Position")
    dist = o(prox, "Distance")

    # Soft weights go to Density Factor, evaluated per point and interpolated:
    # the splatmap, sampled at the terrain's own UVs (G = weeds, A = gravel).
    img = N("GeometryNodeImageTexture", interpolation='Linear', extension='EXTEND')
    G.link(t, IN, "Splat", img, "Image")
    t.links.new(attr("UVMap", 'FLOAT_VECTOR'), G.sock(img, "Vector"))
    rgb = N("FunctionNodeSeparateColor")
    G.link(t, img, "Color", rgb, "Color")
    use = G.sock(IN, "Use Splat", out=True)
    pick = lambda value: math_node('ADD', math_node('MULTIPLY', value, use), math_node('SUBTRACT', 1.0, use))

    # Each rule is a 0/1 value; multiplying them is a logical AND.
    allowed = lambda *rules: functools.reduce(lambda x, y: math_node('MULTIPLY', x, y), rules)
    scrap_sel = allowed(math_node('LESS_THAN', slope, o(IN, "Max Slope")),
                        math_node('LESS_THAN', height, o(IN, "Max Height")),
                        math_node('GREATER_THAN', dist, o(IN, "Clearance")))
    scrap_w = pick(math_node('SUBTRACT', 1.0, o(img, "Alpha")))
    weed_sel = allowed(math_node('LESS_THAN', slope, o(IN, "Max Slope")),
                       math_node('GREATER_THAN', dist, math_node('MULTIPLY', o(IN, "Clearance"), 0.4)))
    weed_w = pick(o(rgb, "Green"))

    def layer(sel, weight, density, min_dist, coll_key, seed_salt, upright, scale_lo, scale_hi, sink):
        d = N("GeometryNodeDistributePointsOnFaces", distribute_method='POISSON')
        G.link(t, terrain, "Geometry", d, "Mesh")
        t.links.new(sel, G.sock(d, "Selection"))
        G.sock(d, "Distance Min").default_value = min_dist
        G.link(t, IN, density, d, "Density Max")
        t.links.new(weight, G.sock(d, "Density Factor"))
        t.links.new(math_node('ADD', o(IN, "Seed"), seed_salt), G.sock(d, "Seed"))
        kit = N("GeometryNodeCollectionInfo", transform_space='ORIGINAL')
        G.link(t, IN, coll_key, kit, "Collection")
        G.sock(kit, "Separate Children").default_value = True
        G.sock(kit, "Reset Children").default_value = True
        rnd = lambda kind, lo, hi, salt: o(N("FunctionNodeRandomValue", data_type=kind, Min=lo, Max=hi,
                                             Seed=seed_salt * 10 + salt), "Value")
        yaw = N("FunctionNodeAxisAngleToRotation", Axis=(0, 0, 1))
        t.links.new(rnd('FLOAT', 0.0, 2 * math.pi, 1), G.sock(yaw, "Angle"))
        rot = o(yaw, "Rotation")
        if not upright:      # scrap lies on the slope: surface rotation, then a local yaw
            rr = N("FunctionNodeRotateRotation", rotation_space='LOCAL')
            G.link(t, d, "Rotation", rr, "Rotation")
            t.links.new(rot, G.sock(rr, "Rotate By"))
            rot = o(rr, "Rotation")
        iop = N("GeometryNodeInstanceOnPoints")
        G.link(t, d, "Points", iop, "Points")
        G.link(t, kit, "Instances", iop, "Instance")
        G.sock(iop, "Pick Instance").default_value = True
        t.links.new(o(N("FunctionNodeRandomValue", data_type='INT', Min=0, Max=3, Seed=seed_salt * 10 + 2), "Value"),
                    G.sock(iop, "Instance Index"))
        t.links.new(rot, G.sock(iop, "Rotation"))
        t.links.new(rnd('FLOAT', scale_lo, scale_hi, 3), G.sock(iop, "Scale"))
        tr = N("GeometryNodeTranslateInstances", Translation=(0, 0, -sink))
        G.sock(tr, "Local Space").default_value = True   # sink along the piece's own up
        G.link(t, iop, "Instances", tr, "Instances")
        return o(tr, "Instances")

    scrap = layer(scrap_sel, scrap_w, "Scrap Density", 1.5, "Scrap", 11, False, 0.6, 1.3, 0.06)
    weeds = layer(weed_sel, weed_w, "Weed Density", 0.3, "Weeds", 23, True, 0.7, 1.3, 0.02)
    join = N("GeometryNodeJoinGeometry")
    t.links.new(weeds, G.sock(join, "Geometry"))
    t.links.new(scrap, G.sock(join, "Geometry"))
    real = N("GeometryNodeRealizeInstances")
    G.link(t, join, "Geometry", real, "Geometry")
    sw = N("GeometryNodeSwitch", input_type='GEOMETRY')
    G.link(t, IN, "Realize", sw, "Switch")
    G.link(t, join, "Geometry", sw, "False")
    G.link(t, real, "Geometry", sw, "True")
    G.link(t, sw, "Output", OUT, "Geometry")
    G.arrange(t)
    return t


def build_scene(atlas=None):
    """Terrain, path, splat image, kit collections and the scatter object."""
    path = T.make_path()
    terrain, _ = T.terrain_object(path=path)
    a = T.grid_arrays(terrain)
    q, _ = S.to_bytes(S.splat_weights(a))
    S.save_rgba(q, C.work("ch10_splat.png"), 'CHANNEL_PACKED')
    splat = bpy.data.images.load(C.work("ch10_splat.png"))
    splat.colorspace_settings.name, splat.alpha_mode = 'Non-Color', 'CHANNEL_PACKED'
    kits = {}
    for name in ("Kit_Scrap", "Kit_Weeds"):
        kits[name] = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(kits[name])
    scrap_kit(kits["Kit_Scrap"])
    K.make_cards(atlas, kits["Kit_Weeds"])
    for coll in kits.values():           # the kits are sources, not scenery
        coll.hide_render = True
        bpy.context.view_layer.layer_collection.children[coll.name].hide_viewport = True
    holder = C.mesh_object("Scatter", bpy.data.meshes.new("Scatter"))
    mod = G.add_modifier(holder, build_scatter_rules())
    for k, v in (("Terrain", terrain), ("Avoid", path), ("Splat", splat),
                 ("Scrap", kits["Kit_Scrap"]), ("Weeds", kits["Kit_Weeds"])):
        G.set_input(mod, k, v)
    return terrain, path, holder, mod, a, q


def instances(holder):
    """(kind, matrix) for every instance the scatter object makes."""
    deps = bpy.context.evaluated_depsgraph_get()
    out = []
    for inst in deps.object_instances:
        if inst.is_instance and inst.parent and inst.parent.original == holder:
            out.append((inst.object.original.name, inst.matrix_world.copy()))
    return out


if __name__ == "__main__":
    C.reset()
    terrain, path, holder, mod, a, q = build_scene()
    off = {"Max Slope": 90.0, "Max Height": 1000.0, "Clearance": 0.0, "Use Splat": False}
    on = {"Max Slope": 28.0, "Max Height": 5.0, "Clearance": 4.0, "Use Splat": True}
    print(f"{'rules on':34s} {'scrap':>6s} {'weeds':>6s}")
    for k, v in off.items():
        G.set_input(mod, k, v)
    steps = [("none", None)] + [(k, k) for k in ("Max Slope", "Max Height", "Clearance", "Use Splat")]
    label = []
    for name, key in steps:
        if key:
            G.set_input(mod, key, on[key])
            label.append(key.lower().replace("max ", "").replace("use ", ""))
        inst = instances(holder)
        n_s = sum(1 for k, _ in inst if "Scrap" in k)
        print(f"{' + '.join(label) or 'none':34s} {n_s:6d} {len(inst) - n_s:6d}")

    # Check the result against the rules, from the instances themselves.
    inst = instances(holder)
    # m @ (0, 0, sink) undoes the local sink: the point Distribute placed.
    scrap = np.array([(m @ Vector((0, 0, 0.06)))[:] for k, m in inst if "Scrap" in k])
    weeds = np.array([(m @ Vector((0, 0, 0.02)))[:] for k, m in inst if "Weed" in k])
    pm = path.to_mesh()
    pts = np.array([v.co[:2] for v in pm.vertices])
    seg = np.array([(pts[e.vertices[0]], pts[e.vertices[1]]) for e in pm.edges])
    path.to_mesh_clear()

    def path_dist(p):
        a0, b0 = seg[:, 0][None], seg[:, 1][None]
        ab = b0 - a0
        tt = np.clip(((p[:, None, :2] - a0) * ab).sum(-1) / (ab * ab).sum(-1), 0, 1)
        return np.linalg.norm(p[:, None, :2] - (a0 + tt[..., None] * ab), axis=-1).min(1)

    tree = kdtree.KDTree(len(scrap))
    for i, p in enumerate(scrap):
        tree.insert(p, i)
    tree.balance()
    gap = min(tree.find_n(p, 2)[1][2] for p in scrap)
    me = terrain.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    bm = bmesh.new()
    bm.from_mesh(me)                    # quads, as the rule saw them
    bm.faces.ensure_lookup_table()
    bvh = BVHTree.FromBMesh(bm)
    under = [bm.faces[bvh.ray_cast(Vector((x, y, 50)), Vector((0, 0, -1)))[2]] for x, y, _ in scrap]
    steepest = max(math.degrees(math.acos(f.normal.z)) for f in under)
    centre = max(f.calc_center_median().z for f in under)
    print(f"scrap: steepest face under a piece {steepest:.1f} deg (rule 28), highest face centre "
          f"{centre:.2f} m (rule 5), nearest to path {path_dist(scrap).min():.2f} m (rule 4), "
          f"closest pair {gap:.2f} m (Poisson 1.5)")
    sx = np.clip(np.round((weeds[:, :2] + T.SIZE / 2) / T.SIZE * (S.SPLAT - 1)).astype(int), 0, S.SPLAT - 1)
    w_here = q[sx[:, 1], sx[:, 0], 1] / 255
    print(f"weeds: {(w_here > 0.5).mean() * 100:.0f}% stand where the splat's weed weight is over 0.5, "
          f"nearest to path {path_dist(weeds).min():.2f} m (rule 1.6)")

    # Export: instances kept (glTF EXT_mesh_gpu_instancing) or realized.
    bpy.ops.object.select_all(action='DESELECT')
    holder.select_set(True)
    for realize in (False, True):
        G.set_input(mod, "Realize", realize)
        f = C.work(f"ch10_scatter_{'real' if realize else 'inst'}.glb")
        bpy.ops.export_scene.gltf(filepath=f, export_format='GLB', use_selection=True,
                                  export_apply=True, export_gn_mesh=not realize,
                                  export_gpu_instances=not realize)
        blob = open(f, "rb").read()
        js = json.loads(blob[20:20 + int.from_bytes(blob[12:16], "little")])
        tris = C.tri_count(holder) if realize else sum(C.tri_count(bpy.data.objects[k]) for k, _ in inst)
        print(f"{'realized ' if realize else 'instanced'}: {os.path.getsize(f) / 1024:7.1f} KiB, "
              f"{len(js['nodes']):4d} nodes, {len(js['meshes'])} meshes, {tris} triangles drawn, "
              f"extensions {js.get('extensionsUsed', [])}")
```

```text
rules on                            scrap  weeds
none                                  285   7290
slope                                 233   5909
slope + height                        226   5909
slope + height + clearance            195   5552
slope + height + clearance + splat    192   2470
scrap: steepest face under a piece 27.7 deg (rule 28), highest face centre 4.39 m (rule 5), nearest to path 4.08 m (rule 4), closest pair 1.50 m (Poisson 1.5)
weeds: 79% stand where the splat's weed weight is over 0.5, nearest to path 4.00 m (rule 1.6)
instanced:   116.3 KiB,    8 nodes, 7 meshes, 13288 triangles drawn, extensions ['EXT_mesh_gpu_instancing']
realized :   894.9 KiB,    1 nodes, 1 meshes, 13288 triangles drawn, extensions []
```

<figure markdown="span">
  ![The Outpost's terrain tile rendered in Cycles: brown dirt and green weed patches from the splatmap, gray rock on the terrace risers, the gravel path cut through the hills, about 190 pieces of scrap (rust plates, steel beams, yellow drums) and 2,470 weed cards placed by ScatterRules.](images/blender-advanced/fig_ch10_terrain.png){ loading=lazy }
  <figcaption>The Outpost's terrain tile rendered in Cycles: brown dirt and green weed patches from the splatmap, gray rock on the terrace risers, the gravel path cut through the hills, about 190 pieces of scrap (rust plates, steel beams, yellow drums) and 2,470 weed cards placed by ScatterRules.</figcaption>
</figure>

Reading the run:

1. **Each rule earns its place.** Slope removes 18% of the scrap and 19% of the weeds; the height rule removes a few more pieces; the clearance removes 31 pieces of scrap; and the splatmap removes over half the weeds, because weeds now grow only in the painted patches. Printing a table like this is how you find a rule that does nothing or one that removes far more than intended.
2. **The checks read the result back from the instances.** The steepest face under any scrap piece is 27.7 degrees (rule: 28), the nearest is 4.08 m from the path (rule: 4), and the closest pair is 1.50 m apart (Poisson: 1.5). Write checks like these for every scatter tool. The first version failed two of them.
3. **Normal is not the face's slope on a smooth-shaded mesh.** The first version measured slope with the Normal node's **Normal** output. On this smooth-shaded terrain, scrap ended up on faces as steep as 38 degrees under a 28-degree rule. The **True Normal** output is the geometric face normal, and with it the rule held exactly. The same test also caught the instance sink: `Translate Instances` moves each piece 6 cm along its own up axis, so the check undoes that offset (`matrix @ (0, 0, 0.06)`) to recover the point that Distribute placed.
4. **Weeds follow the splatmap.** 79% stand where the weed weight is over 0.5, and the rest fade out at patch edges, as density factors should. The nearest weed is 4 m from the path: further than its own 1.6 m rule, because the gravel layer has already taken the ground there.

## 10.7 Instances or realized geometry on export

The last two lines of the run export the same scatter twice:

| Export | Size | glTF nodes | Meshes | Triangles drawn |
| --- | --- | --- | --- | --- |
| Instances kept (`export_gn_mesh`, `export_gpu_instances`) | 116 KiB | 8 | 7 | 13,288 |
| Realized | 895 KiB | 1 | 1 | 13,288 |

Chapter 4 explained the two options and their caveats (section 4.10). Instancing is 7.7 times smaller on disk, and an engine that supports `EXT_mesh_gpu_instancing` draws each kit piece in one instanced call. Two more points matter for terrain scatter:

- **Neither extreme culls well.** One node holding 2,470 weed instances across the whole tile is one bounding box; the engine draws all of it whenever any of it is visible. Realizing everything into one mesh has the same problem. Split the scatter into **cells** (16 m or 32 m squares), one instancer or one realized mesh per cell, so distant and off-screen cells drop out. In Geometry Nodes, a cell index from `floor(position / cell)` and one **Separate Geometry** or **Split to Instances** per cell does this; or run the tree once per cell from a script.
- **Engines have their own scatter systems.** Unity's terrain detail and tree systems, Unreal's foliage tools and Godot's MultiMeshInstance3D take positions rather than meshes. For those, export the *points* (positions, rotations, scales and a kit index) as data, and let the engine instance them. Chapter 18's export pipeline is the place for such a converter.

## 10.8 Foliage cards and a weed atlas

Weeds and grass in games are **cards**: a few quads carrying a texture with alpha, drawn with an **alpha test** (cutout) so each pixel is either fully opaque or not drawn at all. Alpha testing sorts correctly and casts shadows; alpha blending does neither well and is reserved for soft effects. Godot's manual calls Alpha Scissor "ideal for foliage and fences". Chapter 14 turned hair strands into ribbon cards; here the cards are authored from a texture atlas.

The script renders four plants, modelled as thin bent strips and leaf quads, into a 2 × 2 atlas of 256 px cells. It uses an orthographic camera, a transparent film, Emission shaders and the **Standard** view transform, so each pixel holds the plant's base color exactly, with alpha from coverage. Each cell then becomes a crossed card: two quads at 90 degrees, four triangles, UVs pointing at that cell. The material uses the glTF exporter's cutout pattern, which the manual states: "use a Math node to round the alpha value", or `1 - (alpha < cutoff)` for another cutoff.

```python
# file: ch10_cards.py
"""Chapter 10: a 2 x 2 weed atlas rendered from geometry, and alpha-tested cards.

Run it to render the atlas, build the cards, measure how much of each card is
empty (overdraw), how alpha coverage drops down the mip chain, and what the
glTF exporter writes for the cutout material. The scatter and figure scripts
import make_cards() from here.
"""
import json
import math
import os
import random
import bpy
import bmesh
import numpy as np
from mathutils import Vector, geometry
import adv_common as C

ATLAS_PX = 512                       # 2 x 2 cells of 256 px
CELLS = ("grass", "tall_weed", "dry_weed", "broadleaf")
CARD_SIZE = {"grass": (0.6, 0.5), "tall_weed": (0.7, 0.9), "dry_weed": (0.8, 0.7), "broadleaf": (0.5, 0.35)}
CUTOFF = 0.5


def _blade(bm, base, height, lean, width, segs=4):
    """A tapered, bending strip in the XZ plane: one plant blade or stem."""
    prev = None
    for i in range(segs + 1):
        t = i / segs
        x = base.x + lean * t * t
        z = base.z + height * t
        w = width * (1 - t) + 0.002
        a, b = bm.verts.new((x - w, 0, z)), bm.verts.new((x + w, 0, z))
        if prev:
            bm.faces.new((prev[0], prev[1], b, a))
        prev = (a, b)


def _leaf(bm, centre, length, angle, width):
    c = Vector(centre)
    d = Vector((math.cos(angle), 0, math.sin(angle)))
    n = Vector((-d.z, 0, d.x))
    pts = [c, c + d * length * 0.35 + n * width, c + d * length, c + d * length * 0.35 - n * width]
    bm.faces.new([bm.verts.new(p) for p in pts])


def _plant(kind, ox, oz, rng):
    """Geometry for one cell; the cell is 1 x 1 m with its bottom centre at (ox, oz)."""
    bm = bmesh.new()
    base = lambda dx: Vector((ox + dx, 0, oz))
    if kind == "grass":
        for _ in range(28):
            _blade(bm, base(rng.uniform(-0.18, 0.18)), rng.uniform(0.45, 0.9), rng.uniform(-0.3, 0.3), 0.012)
    elif kind == "tall_weed":
        for s in range(3):
            x0, h = rng.uniform(-0.12, 0.12), rng.uniform(0.75, 0.95)
            _blade(bm, base(x0), h, rng.uniform(-0.1, 0.1), 0.008)
            for k in range(5):
                z = oz + h * (0.25 + 0.14 * k)
                side = 1 if k % 2 else -1
                _leaf(bm, (ox + x0, 0, z), rng.uniform(0.15, 0.25), math.radians(90 - side * 55), 0.035)
    elif kind == "dry_weed":
        for s in range(6):
            x0 = rng.uniform(-0.2, 0.2)
            h = rng.uniform(0.4, 0.8)
            _blade(bm, base(x0), h, rng.uniform(-0.25, 0.25), 0.006)
            for k in range(3):
                z = oz + h * rng.uniform(0.4, 0.9)
                _leaf(bm, (ox + x0, 0, z), rng.uniform(0.1, 0.2), math.radians(rng.choice((30, 150))), 0.008)
    else:
        for k in range(9):
            ang = math.radians(20 + k * 140 / 8)
            _leaf(bm, (ox, 0, oz + 0.02), rng.uniform(0.25, 0.4), ang, 0.08)
    return bm


def build_atlas(path=None, samples=16):
    """Render the four plants, unlit, into one RGBA atlas. Returns its path."""
    path = path or C.work("ch10_weed_atlas.png")
    C.reset()
    rng = random.Random(4)
    colors = {"grass": (0.30, 0.42, 0.12), "tall_weed": (0.22, 0.36, 0.10),
              "dry_weed": (0.45, 0.36, 0.20), "broadleaf": (0.26, 0.40, 0.14)}
    for i, kind in enumerate(CELLS):
        cx, cz = (i % 2) - 0.5, (1 - i // 2) - 1.0          # cell 0 top-left, 3 bottom-right
        ob = C.mesh_object(kind, _plant(kind, cx, cz + 0.02, rng))
        m = bpy.data.materials.new(kind)
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs["Color"].default_value = (*colors[kind], 1)
        nt.links.new(em.outputs[0], nt.nodes.new("ShaderNodeOutputMaterial").inputs["Surface"])
        ob.data.materials.append(m)
    cam = C.link(bpy.data.objects.new("AtlasCam", bpy.data.cameras.new("AtlasCam")))
    cam.data.type, cam.data.ortho_scale = 'ORTHO', 2.0
    cam.location, cam.rotation_euler = (0, -5, 0), (math.radians(90), 0, 0)
    s = bpy.context.scene
    s.camera = cam
    s.render.film_transparent = True
    s.view_settings.view_transform = 'Standard'   # emission color in = pixel color out
    s.render.image_settings.color_mode = 'RGBA'
    s.cycles.use_denoising = False
    C.render(path, res=(ATLAS_PX, ATLAS_PX), samples=samples)
    return path


def atlas_alpha(path):
    img = bpy.data.images.load(path, check_existing=True)
    n = img.size[0]
    px = np.zeros(n * n * 4, np.float32)
    img.pixels.foreach_get(px)
    return px.reshape(n, n, 4)[..., 3]          # rows bottom to top


def cell_slice(i, n=ATLAS_PX):
    h = n // 2
    r0 = h if i < 2 else 0                       # cells 0, 1 are the top row
    c0 = (i % 2) * h
    return slice(r0, r0 + h), slice(c0, c0 + h)


def card_material(atlas_path, cutoff=CUTOFF):
    """Alpha clip in the form the glTF exporter recognises: 1 - (alpha < cutoff)."""
    m = bpy.data.materials.new("MI_Weeds")
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(atlas_path, check_existing=True)
    lt = nt.nodes.new("ShaderNodeMath"); lt.operation = 'LESS_THAN'
    lt.inputs[1].default_value = cutoff
    inv = nt.nodes.new("ShaderNodeMath"); inv.operation = 'SUBTRACT'
    inv.inputs[0].default_value = 1.0
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(tex.outputs["Alpha"], lt.inputs[0])
    nt.links.new(lt.outputs[0], inv.inputs[1])
    nt.links.new(inv.outputs[0], bsdf.inputs["Alpha"])
    bsdf.inputs["Roughness"].default_value = 0.8
    m.use_backface_culling = False               # cards are seen from both sides
    return m


def make_cards(atlas_path=None, coll=None):
    """One crossed card (two quads at 90 degrees, 4 triangles) per atlas cell."""
    mat = card_material(atlas_path) if atlas_path else None
    cards = []
    for i, kind in enumerate(CELLS):
        w, h = CARD_SIZE[kind]
        bm = bmesh.new()
        uv = bm.loops.layers.uv.new("UVMap")
        u0, v0 = (i % 2) * 0.5, 0.5 if i < 2 else 0.0
        for yaw in (0, 90):
            d = Vector((math.cos(math.radians(yaw)), math.sin(math.radians(yaw)), 0)) * (w / 2)
            vs = [bm.verts.new(p) for p in (-d, d, d + Vector((0, 0, h)), -d + Vector((0, 0, h)))]
            f = bm.faces.new(vs)
            for loop, (a, b) in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
                loop[uv].uv = (u0 + a * 0.5, v0 + b * 0.5)
        ob = C.mesh_object(f"SM_Weed_{kind}", bm, coll)
        if mat:
            ob.data.materials.append(mat)
        cards.append(ob)
    return cards


def hull_area(mask):
    """Area of the convex hull around opaque pixels, as a share of the cell."""
    ys, xs = np.nonzero(mask)
    pts = [Vector((x, y)) for x, y in zip(xs, ys)]
    idx = geometry.convex_hull_2d(pts)
    poly = [pts[k] for k in idx]
    area = 0.5 * abs(sum(a.x * b.y - b.x * a.y for a, b in zip(poly, poly[1:] + poly[:1])))
    return area / mask.size, len(poly)


if __name__ == "__main__":
    path = build_atlas()
    alpha = atlas_alpha(path)
    print(f"atlas {ATLAS_PX}x{ATLAS_PX}, {os.path.getsize(path) / 1024:.0f} KiB, cells of {ATLAS_PX // 2} px")
    print(f"{'cell':10s} {'opaque':>6s} {'bbox':>6s} {'hull':>6s} {'hull verts':>10s}  wasted on a full quad")
    for i, kind in enumerate(CELLS):
        m = alpha[cell_slice(i)] >= CUTOFF
        ys, xs = np.nonzero(m)
        bbox = (np.ptp(xs) + 1) * (np.ptp(ys) + 1) / m.size
        hull, nv = hull_area(m)
        print(f"{kind:10s} {m.mean() * 100:5.1f}% {bbox * 100:5.1f}% {hull * 100:5.1f}% {nv:10d}  "
              f"{(1 - m.mean()) * 100:.0f}%")

    # Mipmaps average alpha, so a cutout thins out with distance. Find the
    # alpha scale per mip that restores the coverage of mip 0.
    a = alpha[cell_slice(0)].astype(np.float64)
    target = (a >= CUTOFF).mean()
    print(f"\ngrass cell coverage at cutoff {CUTOFF}: mip 0 {target * 100:.1f}%")
    level = a
    for mip in range(1, 6):
        level = (level[0::2, 0::2] + level[1::2, 0::2] + level[0::2, 1::2] + level[1::2, 1::2]) / 4
        cov = (level >= CUTOFF).mean()
        lo_s, hi_s = 1.0, 8.0
        for _ in range(30):
            mid = (lo_s + hi_s) / 2
            lo_s, hi_s = (mid, hi_s) if (np.minimum(level * mid, 1) >= CUTOFF).mean() < target else (lo_s, mid)
        print(f"  mip {mip} ({level.shape[0]:3d} px): coverage {cov * 100:5.1f}%  -> alpha x {hi_s:.2f} "
              f"restores {(np.minimum(level * hi_s, 1) >= CUTOFF).mean() * 100:5.1f}%")

    C.reset()
    cards = make_cards(path)
    bpy.ops.export_scene.gltf(filepath=C.work("ch10_cards.glb"), export_format='GLB')
    with open(C.work("ch10_cards.glb"), "rb") as fh:
        blob = fh.read()
    js = json.loads(blob[20:20 + int.from_bytes(blob[12:16], "little")])
    mat = js["materials"][0]
    print(f"\nglTF material {mat['name']}: alphaMode {mat.get('alphaMode', 'OPAQUE')}, "
          f"alphaCutoff {mat.get('alphaCutoff', 0.5)}, doubleSided {mat.get('doubleSided', False)}")
    print(f"cards: {len(cards)} meshes, {sum(C.tri_count(c) for c in cards)} triangles in total")
```

```text
atlas 512x512, 185 KiB, cells of 256 px
cell       opaque   bbox   hull hull verts  wasted on a full quad
grass       19.0%  67.6%  51.7%          9  81%
tall_weed    8.8%  34.2%  23.4%         10  91%
dry_weed     5.2%  42.8%  29.2%          8  95%
broadleaf   12.0%  25.9%  16.9%         12  88%
grass cell coverage at cutoff 0.5: mip 0 19.0%
  mip 1 (128 px): coverage  18.8%  -> alpha x 1.03 restores  19.1%
  mip 2 ( 64 px): coverage  18.6%  -> alpha x 1.02 restores  19.0%
  mip 3 ( 32 px): coverage  17.1%  -> alpha x 1.19 restores  19.0%
  mip 4 ( 16 px): coverage  16.8%  -> alpha x 1.12 restores  19.1%
  mip 5 (  8 px): coverage  14.1%  -> alpha x 1.13 restores  20.3%
glTF material MI_Weeds: alphaMode MASK, alphaCutoff 0.5, doubleSided True
cards: 4 meshes, 16 triangles in total
```

Points from the run:

1. **Most of a card is empty.** The grass cell is 19% opaque, so 81% of every pixel the card covers is shaded and then discarded. That waste is **overdraw**, and for dense foliage it costs more than the triangles do; chapter 15 measures it. Two cheap reductions: crop the quad to the plant's bounding box (the grass needs 68% of the cell, the broadleaf 26%) or cut the card to the convex hull of its opaque pixels (52% and 17%, at the cost of 9 to 12 vertices instead of 4). Trading a few triangles for less overdraw is almost always right for foliage.
2. **Cutouts thin out with distance.** Mipmaps average alpha, so thin blades fade below the cutoff: the grass cell's coverage drops from 19.0% to 14.1% at the 8 px mip, and distant weeds look balder than near ones. Scaling each mip's alpha restores it (the factors are printed). Godot's texture importer has **Mipmaps > Preserve Alpha Test Coverage** for this, which its manual recommends with Alpha Scissor; look for the equivalent option in your engine's texture importer before writing your own.
3. **The exporter wrote** `alphaMode MASK`, `alphaCutoff 0.5`, `doubleSided True`. Double-sided comes from the material's backface culling being off, which cards need because they are seen from both sides.
4. **One atlas, one material.** All four weed types share one texture and one material, so the scatter draws them with one material instead of four. Keep the atlas cells the same pixel density, so that no plant looks sharper than its neighbor.

For better lighting, cards often get custom normals that point up or away from the card's center, so a tuft shades like a soft dome instead of a flat sheet, plus a vertex color or UV channel storing height for wind animation in the engine's shader.

## 10.9 Impostors: eight views on one card

An **impostor** replaces a distant 3D object with one camera-facing quad whose texture is a picture of the object from roughly the current direction. The script renders a scrap pile (852 triangles) from eight directions 45 degrees apart, at 10 degrees above the horizon, into a 4 × 2 atlas.

```python
# file: ch10_impostor.py
"""Chapter 10: an 8-direction impostor of a scrap pile, rendered by script.

Eight orthographic views around the pile go into a 4 x 2 atlas. The engine
draws one camera-facing quad and picks the frame nearest the view direction.
The script also works out where the impostor can take over.
"""
import math
import os
import random
import time
import bpy
import bmesh
import numpy as np
from mathutils import Matrix, Vector
import adv_common as C

FRAMES, COLS, CELL = 8, 4, 256
ELEVATION = 10.0                      # degrees above the horizon: a ground-level view


def scrap_pile(seed=5, count=45):
    """A heap of boxes and drums, one mesh, about 4 m across."""
    rng = random.Random(seed)
    bm = bmesh.new()
    mats = []
    for k in range(count):
        r = 1.8 * math.sqrt(rng.random())
        a = rng.uniform(0, 2 * math.pi)
        z = max(0.0, 2.2 * (1 - r / 1.9)) * rng.uniform(0.5, 1.0)
        piece = bmesh.new()
        if rng.random() < 0.6:
            bmesh.ops.create_cube(piece, size=1.0)
            bmesh.ops.scale(piece, vec=(rng.uniform(0.3, 1.4), rng.uniform(0.1, 0.6), rng.uniform(0.05, 0.5)),
                            verts=piece.verts)
        else:
            bmesh.ops.create_cone(piece, segments=10, radius1=0.25, radius2=0.25,
                                  depth=rng.uniform(0.5, 0.9), cap_ends=True)
        rot = Matrix.Rotation(rng.uniform(-0.6, 0.6), 4, 'X') @ Matrix.Rotation(rng.uniform(0, 6.3), 4, 'Z')
        bmesh.ops.transform(piece, matrix=Matrix.Translation((r * math.cos(a), r * math.sin(a), z + 0.15)) @ rot,
                            verts=piece.verts)
        tmp = bpy.data.meshes.new("tmp")
        piece.to_mesh(tmp)
        for p in tmp.polygons:
            p.material_index = k % 3
        bm.from_mesh(tmp)
        bpy.data.meshes.remove(tmp)
        piece.free()
    ob = C.mesh_object("SM_ScrapPile", bm)
    for rgb, metal in (((0.35, 0.2, 0.12), 0.6), ((0.25, 0.27, 0.28), 0.9), ((0.55, 0.35, 0.1), 0.3)):
        ob.data.materials.append(C.bsdf_color(bpy.data.materials.new("Scrap"), rgb, 0.6, metal))
    return ob


def render_frames(ob):
    """One orthographic render per direction, stitched into a 4 x 2 RGBA atlas."""
    s = bpy.context.scene
    lo = Vector(np.min([ob.matrix_world @ Vector(c) for c in ob.bound_box], 0))
    hi = Vector(np.max([ob.matrix_world @ Vector(c) for c in ob.bound_box], 0))
    centre, radius = (lo + hi) / 2, (hi - lo).length / 2
    cam = C.link(bpy.data.objects.new("ImpCam", bpy.data.cameras.new("ImpCam")))
    cam.data.type, cam.data.ortho_scale = 'ORTHO', 2 * radius   # the bounding sphere fits every view
    s.camera = cam
    sun = C.link(bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", 'SUN')))
    sun.data.energy, sun.rotation_euler = 4.0, (math.radians(50), 0, math.radians(30))  # fixed in the world
    world = bpy.data.worlds.new("W")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.6
    s.world = world
    s.render.film_transparent = True
    s.render.image_settings.color_mode = 'RGBA'
    atlas = np.zeros((2 * CELL, COLS * CELL, 4), np.float32)
    cover = []
    t0 = time.perf_counter()
    for i in range(FRAMES):
        yaw = math.radians(i * 360 / FRAMES)          # frame i looks from this direction
        el = math.radians(ELEVATION)
        d = Vector((math.sin(yaw) * math.cos(el), -math.cos(yaw) * math.cos(el), math.sin(el)))
        cam.location = centre + d * 30
        C.look_at(cam, centre)
        path = C.work(f"ch10_imp_{i}.png")
        C.render(path, res=(CELL, CELL), samples=24)
        img = bpy.data.images.load(path)
        px = np.zeros(CELL * CELL * 4, np.float32)
        img.pixels.foreach_get(px)
        bpy.data.images.remove(img)
        px = px.reshape(CELL, CELL, 4)
        row, col = i // COLS, i % COLS                 # row 0 = top of the atlas
        r0 = (1 - row) * CELL                          # Blender rows run bottom to top
        atlas[r0:r0 + CELL, col * CELL:(col + 1) * CELL] = px
        cover.append((px[..., 3] > 0.5).mean())
    secs = time.perf_counter() - t0
    img = bpy.data.images.new("Impostor", COLS * CELL, 2 * CELL, alpha=True)
    img.pixels.foreach_set(atlas.ravel())
    img.file_format = 'PNG'
    for out in (C.work("ch10_impostor_atlas.png"), C.image("fig_ch10_impostor.png")):
        img.filepath_raw = out
        img.save()
    return radius, cover, secs


def frame_for(view_dir_xy):
    """The frame an engine shader would pick: the yaw of the camera seen from the object."""
    yaw = math.atan2(view_dir_xy[0], -view_dir_xy[1]) % (2 * math.pi)
    return round(yaw / (2 * math.pi / FRAMES)) % FRAMES


if __name__ == "__main__":
    C.reset()
    pile = scrap_pile()
    tris = C.tri_count(pile)
    radius, cover, secs = render_frames(pile)
    print(f"pile: {tris} triangles, bounding sphere radius {radius:.2f} m; impostor: 2 triangles")
    print(f"atlas {COLS * CELL}x{2 * CELL} ({os.path.getsize(C.work('ch10_impostor_atlas.png')) / 1024:.0f} KiB), "
          f"{FRAMES} frames of {CELL} px rendered in {secs:.1f} s")
    print("frame coverage: " + " ".join(f"{c * 100:.0f}%" for c in cover))
    tests = [(0, -1), (1, -1), (1, 0), (-0.38, -0.92)]
    print("view from (x, y) -> frame: " + ", ".join(f"({x:+.2f}, {y:+.2f}) -> {frame_for((x, y))}"
                                                     for x, y in tests))
    print(f"largest yaw error between frames: {360 / FRAMES / 2:.1f} deg")
    # Screen size: height in pixels = H * screen_px / (2 d tan(fov / 2)).
    fov, screen = math.radians(60), 1080
    size = 2 * radius
    print(f"\n1080p, 60 deg vertical FOV, object {size:.1f} m tall (bounding sphere):")
    for frac in (0.5, 0.25, 0.10, 0.05, 0.02):
        d = size / (frac * 2 * math.tan(fov / 2))
        print(f"  {frac * 100:4.0f}% of screen height at {d:6.1f} m ({frac * screen:4.0f} px)")
    d1 = size * screen / (2 * math.tan(fov / 2) * CELL)
    print(f"  one atlas texel per screen pixel ({CELL} px cell) at {d1:.1f} m: switch to the impostor beyond this")
```

```text
pile: 852 triangles, bounding sphere radius 3.20 m; impostor: 2 triangles
atlas 1024x512 (277 KiB), 8 frames of 256 px rendered in 2.4 s
frame coverage: 13% 11% 12% 11% 12% 12% 13% 13%
view from (x, y) -> frame: (+0.00, -1.00) -> 0, (+1.00, -1.00) -> 1, (+1.00, +0.00) -> 2, (-0.38, -0.92) -> 0
largest yaw error between frames: 22.5 deg
1080p, 60 deg vertical FOV, object 6.4 m tall (bounding sphere):
    50% of screen height at   11.1 m ( 540 px)
    25% of screen height at   22.1 m ( 270 px)
    10% of screen height at   55.3 m ( 108 px)
     5% of screen height at  110.7 m (  54 px)
     2% of screen height at  276.7 m (  22 px)
  one atlas texel per screen pixel (256 px cell) at 23.3 m: switch to the impostor beyond this
```

<figure markdown="span">
  ![The eight impostor frames of a scrap pile, one every 45 degrees around it, lit by a sun fixed in the world so the lit side stays consistent as the camera circles.](images/blender-advanced/fig_ch10_impostor.png){ loading=lazy }
  <figcaption>The eight impostor frames of a scrap pile, one every 45 degrees around it, lit by a sun fixed in the world so the lit side stays consistent as the camera circles.</figcaption>
</figure>

Production details:

- **Lighting.** The sun is fixed in the world while the camera circles, so each frame shows the lighting the pile has in the level. That suits a static sun. For moving light, render base color and normals per frame instead and light the card in the engine.
- **Framing.** The orthographic size is the bounding sphere's diameter, so every view fits and the card is the same size in every frame. For this wide, low pile that leaves the frames 11 to 13% covered; exercise 2 frames them tighter.
- **Frame selection** happens in the engine's vertex or fragment shader: take the direction from the object to the camera in the object's space, compute its yaw, and pick the nearest of the eight frames. The script's `frame_for()` is the same arithmetic. In a shader it looks like this (GLSL-style, not run here, since it belongs to the engine):

```glsl
// view_os: camera position in the object's space, minus the pivot
float yaw = atan(view_os.x, -view_os.y);             // 0 = viewed from -Y, as frame 0
float f = mod(floor(yaw / (6.2831853 / 8.0) + 0.5), 8.0);
vec2 cell = vec2(mod(f, 4.0), floor(f / 4.0));        // 4 x 2 atlas, row 0 at the top
vec2 atlas_uv = (cell + vec2(uv.x, 1.0 - uv.y)) / vec2(4.0, 2.0);
atlas_uv.y = 1.0 - atlas_uv.y;
```

- **Error.** With eight frames, the picture can be up to 22.5 degrees off the true view, and it jumps when the frame changes. That is why impostors start where the object is small on screen. Blending the two nearest frames hides the jump at the cost of a second texture fetch. **Octahedral impostors** store views from the whole hemisphere for objects seen from above.

## 10.10 LOD and culling distances

Every switch in this chapter (card to nothing, mesh to impostor, full density to half) should be set by how big the object is on screen, then converted to a distance. At a vertical field of view θ and a screen height of *P* pixels, an object *H* meters tall at *d* meters is `H × P / (2 d tan(θ/2))` pixels tall. At 1080p and 60 degrees that is 935 × *H* / *d*.

The impostor script prints the distances for the 6.4 m pile:

| Pile on screen | Distance |
| --- | --- |
| 50% of the height (540 px) | 11 m |
| 25% (270 px) | 22 m |
| 10% (108 px) | 55 m |
| 2% (22 px) | 277 m |

Its 256 px frames give one texel per screen pixel at 23 m, so the impostor is sharp enough from there on. It still should not start there: at 24% of the screen, a 22.5-degree jump between frames is easy to see. Starting it at 10% of the screen height (55 m) is the safer choice, and that is the rule exercise 5 applies to the whole Outpost.

How the engines express the switches:

| Engine | Mechanism | Units |
| --- | --- | --- |
| Godot | **Visibility Range** on any GeometryInstance3D: Begin, End, Begin Margin, End Margin, Fade Mode (Disabled, Self, Dependencies) and Visibility Parent for hierarchical LOD | Meters from the camera to the center of the instance's AABB |
| Unity | **LOD Group**: one transition height per level, the last level is Culled; Fade Mode None, Cross Fade or Speed Tree | Percentage of the screen height |
| Unity Terrain | Detail Distance (grass and detail meshes), Tree Distance, Billboard Start, Fade Length | Meters |

Margins matter more than the distances. Without one, an object at exactly the switch distance flickers between levels as the camera bobs. Godot's margins act as hysteresis with Fade Mode Disabled (the fastest) or as an alpha fade with Self or Dependencies. Its manual suggests dithered fading through the material's Distance Fade as a cheaper alternative to alpha blending.

**Culling dense scatter** is a density problem as much as a distance problem. Weeds culled at 58 m (8 px tall) still leave about 10,700 m² of ground in range; at the tile's 0.6 weeds per square meter that is about 6,500 cards around the camera. Thinning them with distance (drop a random half beyond 30 m, which is a per-instance random value compared with a distance-based threshold in the shader) halves the far cost, and the terrain's own weed layer hides the thinning because the ground is already green there.

## 10.11 Walkthrough: scatter weeds by hand

This builds a weed layer like ScatterRules in the UI. Run `ch10_scatter.py`'s `build_scene()` first, or use any terrain object with a `UVMap` and a collection of weed cards; open the file and go to the **Geometry Nodes** workspace. To add each node, press **Shift+A** in the node editor and type its name.

1. **New object.** **Shift+A > Mesh > Plane** in the 3D Viewport, rename it `Weeds` (**F2**), and in Edit Mode delete all its vertices (**A**, **X > Vertices**). Its own geometry is not used.
2. **New tree.** With `Weeds` selected, click **New** in the Geometry Nodes editor header. Delete the link from Group Input to Group Output.
3. **Read the terrain.** Add **Object Info**, pick `Terrain` in its object field and set it to **Relative**. Its Geometry output carries the terrain's evaluated mesh and attributes.
4. **Distribute.** Add **Distribute Points on Faces**, set its mode to **Poisson Disk**, connect the terrain Geometry to Mesh, and set **Distance Min** to 0.3 m and **Density Max** to 2. Points cover the whole tile in the viewport.
5. **Slope rule.** Add **Normal**, **Separate XYZ** (from the **True Normal** output), **Math > Arccosine**, **Math > To Degrees** and **Compare** (Float, **Less Than**, B = 25). Connect the Compare result to the Distribute node's **Selection**. Points vanish from the terrace risers.
6. **Splat weight.** Add **Named Attribute** (Vector, name `UVMap`) and **Image Texture** with `ch10_splat.png` selected (Interpolation Linear, Extension Extend). Connect Attribute to Vector, then the Color through **Separate Color** and its **Green** output into **Density Factor**. Points gather into the weed patches of the splatmap.
7. **Instance.** Add **Collection Info** with `Kit_Weeds`, tick **Separate Children** and **Reset Children**. Add **Instance on Points**, connect the points and the collection's Instances, and tick **Pick Instance**. Feed **Instance Index** from a **Random Value** (Integer, 0 to 3). Four kinds of weed cards appear.
8. **Random yaw and scale.** Add **Axis Angle to Rotation** with Axis (0, 0, 1) and its Angle from a Random Value (Float, 0 to 6.283), into Rotation. Add a Random Value (Float, 0.7 to 1.3) into Scale. Connect Instances to the Group Output.
9. **Check.** Open the **Spreadsheet** with the Weeds object active and the **Instances** domain selected: the row count is the number of weeds. Change the Compare value from 25 to 15 and watch it drop.

## 10.12 Common mistakes

| Mistake | Symptom | Fix |
| --- | --- | --- |
| 8-bit heightmap | Fine stair-steps in the lighting on gentle slopes | Export 16-bit PNG, `.r16` or EXR |
| Displace with the grid's own 0..1 UVs | Heights shifted by half a texel; borders wrap to the opposite edge | Remap UVs to pixel centers and set Extension to Extend |
| Heightmap saved through the view transform | Heights bent by a tone curve | Non-Color data image; check the round trip |
| Terrain mirrored after import | Paths and buildings in the wrong places | Print corner heights; use the importer's flip option |
| Resampling to an engine's size | Terrace and path edges softened | Generate at the engine's native size (129 for Unity, 127 for Unreal) |
| Smoothing with Blur Attribute and calling it erosion | Steep slopes stay steep | Move material by talus excess, step by step in a repeat zone |
| Splat weights rounded to bytes without a fix | Texels whose weights sum to 254 or 256: speckles in the blend | Give the rounding error to the largest channel |
| Hard rules on Density Factor | Points on faces that break the rule | Hard rules on Selection, soft weights on Density Factor |
| Slope from **Normal** on a smooth-shaded mesh | Scatter on slopes steeper than the rule | Use **True Normal** for face slope |
| Generated terrain without Set Material | Renders and exports with no material | Set Material in the tree |
| Alpha-blended foliage | Sorting errors, no shadows, high cost | Alpha test (cutout) with a threshold |
| One instancer for the whole tile | Nothing culls; the full scatter draws all the time | Split into 16 to 32 m cells |

## 10.13 Pro tips

- Keep the terrain grid regular and its vertex order known. It turns neighbor lookups, heightmap export and splatmap sampling into index arithmetic, as the erosion and path stages show.
- Drive the splatmap and the scatter from the same attributes and the same image. When an artist repaints the weed layer, the weeds move with it.
- Print a rule table (count with each rule added) and read the rules back from the result. It is the scatter equivalent of a unit test.
- Sink rocks and scrap a few centimeters into the ground along their own up axis. Nothing reads as fake faster than a gap of light under a rock.
- Put the tile size, spacing, height range and orientation in the heightmap's file name (`outpost_A1_64m_129_0to891cm.png`). Raw formats have no header, and the numbers are needed at every import.
- Trim foliage cards to their opaque area. A hull with a few more vertices usually saves far more in overdraw than it costs in triangles.
- Choose LOD and culling distances in screen pixels and convert them to meters for each object size and camera; do not reuse one distance for everything.

## Exercises

1. **Engine-native size.** Build the tile at Unreal's native 127 samples over 63 m (0.5 m spacing) by setting `T.RES` and `T.SIZE` before building the tree. Export the 16-bit heightmap and four 8-bit layer weightmaps at 127 × 127, read the heightmap back and report the error, the X/Y scale and the Z scale for Unreal's importer.
2. **Tight impostor frames.** Change the impostor capture so that all eight frames share one 2:1 frame fitted to the pile's projected extents (the widest and tallest over all eight views) instead of the bounding sphere. Report the coverage per frame and the texels per meter.
3. **A rock layer.** Add a scatter layer that puts flattish rocks only on faces between 30 and 50 degrees, aligned to the slope, with density from the splatmap's rock (blue) channel. Check the face slope under every rock from the result, and report how many rocks stand on texels where the rock weight is over 0.5.
4. **A building pad.** By hand, add a second avoid area to ScatterRules: a 12 m × 8 m rectangle mesh where the outpost's hut will stand. No scrap or weeds may fall inside it or within 1 m of its edge. Verify it in the Spreadsheet.
5. **An LOD plan.** For weed cards (0.5 m tall), scrap pieces (1 m) and the scrap pile (6.4 m), choose switch thresholds in pixels at 1080p and a 60-degree field of view, convert them to distances, and give the values for Godot's visibility ranges (End and margin) and Unity's LOD Group (percent of screen height). Estimate how many weed cards are inside the weed culling distance.
