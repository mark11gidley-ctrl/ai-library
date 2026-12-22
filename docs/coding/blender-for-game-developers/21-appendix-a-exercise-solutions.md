# Appendix A: Exercise solutions


Solutions that include an output block were run with the `bpy` module 5.3.1, from the project folder after the chapter scripts, like every listing in the book. Code without an output block was not run and is marked so.

## Chapter 1

**1.1 Custom workspace.** Duplicate the Layout workspace (double-click its tab to rename it, right-click for Duplicate), then split areas by dragging from corners and set each area's editor type. In the small viewport press Numpad 0 and, in its sidebar's View tab, tick **Lock Camera to View** only if you want navigation to move the camera; otherwise just leave it in camera view. **File > Defaults > Save Startup File** saves the whole current file as the startup file: every workspace and area, but also the scene contents, render settings and units. Clear the scene first if you do not want its objects to appear in every new file.

**1.2 Find it with F3.** Search "shade smooth" (Object > Shade Smooth, no default shortcut), "apply scale" (Ctrl+A shows the Apply menu with Scale in it) and "wireframe" (toggling wireframe shading, which the Z shading pie also offers). The exact shortcut F3 displays depends on your keymap, which is why the exercise asks you to read it from F3 rather than memorise a list.

**1.3 Read the Info log.** Operators that do not depend on the mouse replay exactly: adding the sphere and setting the scale with typed values. Steps that depend on interactive state may not: a scale done by dragging logs the final value, so it replays, but creating a material logs `bpy.ops.material.new()`, which acts on the *active* object at the time you run it; if the sphere is not active the material goes elsewhere. Setting the colour logs a direct property assignment through `bpy.data.materials["Material.001"]`, which fails if the new material gets a different name. This is why scripts should use the data API with explicit names rather than replayed operators.

**1.4 Statistics and overlays.** The monkey has 968 triangles (500 faces, mostly quads). At Subdivision level 2 each quad becomes 16 quads, so the count grows about sixteen times, not four: each level multiplies faces by four, and two levels multiply by sixteen. It is not exactly sixteen because the monkey's triangles subdivide into three quads at the first level, not four, so a mesh with triangles grows by a slightly different factor.

**1.5 Quick Favorites.** There is nothing to check beyond the habit. The point is that the four commands you will use dozens of times an hour sit behind one key wherever the mouse is, with no menus.

## Chapter 2

**2.1 A row of instances.** By hand: Alt+D, then type the offset (G X 1.5), and repeat. In code, every object references one mesh, so the file holds one mesh with nine users:

```python
# file: sol_grid.py
"""Solution 2.1: a 3 x 3 grid of crates that all share one mesh."""
import bpy

mesh = bpy.data.meshes.new("Crate")
v = [(x, y, z) for x in (-0.5, 0.5) for y in (-0.5, 0.5) for z in (0, 1)]
mesh.from_pydata(v, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1),
                         (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
for i in range(3):
    for j in range(3):
        ob = bpy.data.objects.new(f"Crate_{i}{j}", mesh)
        ob.location = (i * 1.5, j * 1.5, 0)
        bpy.context.scene.collection.objects.link(ob)
print("objects:", len(bpy.data.objects), "| meshes:", len(bpy.data.meshes),
      "| users of the mesh:", mesh.users)
```

Output:

```text
objects: 9 | meshes: 1 | users of the mesh: 9
```

**2.2 Origins for gameplay.** Model the door, then in Edit Mode select the bottom edge on the hinge side, **Shift+S > Cursor to Selected**, return to Object Mode and **Object > Set Origin > Origin to 3D Cursor**. Rotating on Z now swings it on the hinge. For the lever, put the cursor at the centre of its base face the same way. Apply rotation and scale afterward so the engine receives clean transforms.

**2.3 Orphans.** `bpy.data.orphans_purge(do_recursive=True)` removes unused data-blocks, repeatedly, until none are left (recursive because deleting one orphan can orphan the things it used):

```python
# file: sol_orphans.py
"""Solution 2.3: find data-blocks nobody uses, then purge them."""
import bpy

bpy.ops.wm.open_mainfile(filepath="walker_game.blend")
bpy.data.meshes.new("Forgotten")                         # an orphan on purpose
bpy.data.materials.new("Unused")

def orphans():
    found = []
    for attr in ("meshes", "materials", "images", "actions", "armatures", "node_groups"):
        for block in getattr(bpy.data, attr):
            if block.users == 0:
                found.append(f"{attr}:{block.name}")
    return found

print("Orphans before:", orphans())
removed = bpy.data.orphans_purge(do_recursive=True)
print("Purged", removed, "data-blocks; orphans after:", orphans())
```

Output:

```text
Orphans before: ['meshes:Forgotten', 'materials:Unused']
Purged 2 data-blocks; orphans after: []
```

**2.4 Snap a socket.** With vertex snapping, the median of the cap's selected vertices is the cap centre. For the Walker as built, the left gun's barrel is 0.55 m long centred at y = −0.10, so its front cap centre is at (0.45, −0.375, 1.32). Parent the Empty to the gun with Ctrl+P > Object (Keep Transform) so it stays there.

**2.5 Batch rename.** In Batch Rename choose Data Type Objects, Type Set Name, Method Prefix, Text `WLK_`. Prefixes help when assets from many sources share one level and names collide, or when engine tools filter by prefix (`UCX_`, `SM_`, `SK_`). They get in the way when scripts or engine code look objects up by exact name, and when the asset's own collection or file already makes its ownership clear.

## Chapter 3

**3.1 Recessed vents.** Add two vertical loop cuts (Ctrl+R, scroll to 2) and three horizontal cuts across one face so that three thin bands are isolated, select those three face bands, inset them individually (**I** twice toggles individual mode) by about 1 cm, then extrude them inward 3 cm (**E**, then move along the normal). The result stays well under 60 faces. Working order matters: cut first, then inset, then extrude, so each slot gets a clean rim.

**3.2 A bmesh barrel.** Split the side into equal rows with `subdivide_edges`, then push alternate rows outward with `inset_region` and a positive depth, which moves faces along their normals:

```python
# file: sol_barrel.py
"""Solution 3.2: a barrel with raised hoops, built with bmesh."""
import bmesh
import bpy

def barrel(radius=0.3, height=0.9, segments=12, bands=2):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segments,
                          radius1=radius, radius2=radius, depth=height)
    # Split the side into 2 * bands + 1 equal rows of quads.
    rows = 2 * bands + 1
    vertical = [e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) > 1e-6]
    bmesh.ops.subdivide_edges(bm, edges=vertical, cuts=rows - 1)
    # The odd rows (1, 3, ...) become hoops: pushed outward along their normals.
    row_height = height / rows
    def row_of(face):
        centre_z = sum(v.co.z for v in face.verts) / len(face.verts)
        return int((centre_z + height / 2) // row_height)
    side = [f for f in bm.faces if abs(f.normal.z) < 0.5]
    hoops = [f for f in side if row_of(f) % 2 == 1]
    bmesh.ops.inset_region(bm, faces=hoops, thickness=0.0, depth=0.015)
    mesh = bpy.data.meshes.new("Barrel")
    bm.to_mesh(mesh)
    bm.free()
    ob = bpy.data.objects.new("Barrel", mesh)
    bpy.context.scene.collection.objects.link(ob)
    return ob

ob = barrel(segments=12, bands=2)
print("faces:", len(ob.data.polygons), "| height:", round(ob.dimensions.z, 3),
      "| widest radius:", round(ob.dimensions.x / 2, 3))
```

Output:

```text
faces: 110 | height: 0.9 | widest radius: 0.315
```

**3.3 Find by normal.** After the toe bevel, the top of the foot is the original flat top face plus the bevel's first segment, which tilts slightly forward. `face_facing` returns only the one face with the best match. A tolerance version returns all faces whose normal is within an angle of the direction (not run):

```python
import math
from mathutils import Vector

def faces_facing(bm, direction, tolerance_degrees=30):
    d = Vector(direction).normalized()
    limit = math.cos(math.radians(tolerance_degrees))
    return [f for f in bm.faces if f.normal.dot(d) >= limit]
```

With a tolerance around 30 degrees it picks up the flat top and the gently sloped first bevel segment, but not the steeper second segment.

**3.4 Torso by hand.** Typed values put the vertices exactly at ±0.35, ±0.30 and 1.07 to 1.57 m. A dragged move snaps to whatever the mouse lands on and is usually a few millimetres off; that error carries into every part snapped to the torso, and bevels and symmetry then show small mismatches at the joins.

**3.5 Spin a wheel hub.** With 8 profile vertices there are 7 profile edges, so 16 steps give 7 × 16 = 112 faces once the doubled seam vertices are merged (Merge by Distance). If the profile ends on the axis, the end faces become triangles, which is fine for a hub.

## Chapter 4

**4.1 Order matters.** With the bevel above the mirror, only the original half is bevelled and then mirrored, so the centre seam stays a sharp, unbevelled join. With the bevel below the mirror, the mirrored whole is bevelled, including the edges along the seam if they form an angle, and any overlapping faces at the seam can create bevel artefacts unless Merge is on. Most hard-surface stacks put Mirror first, with Merge, then Bevel, then Weighted Normal.

**4.2 A chain from one link.** Add an Empty at the link's origin, rotate it 90 degrees around the chain's axis and move it one link-pitch along that axis. In the Array modifier turn off Relative Offset, turn on Object Offset and pick the Empty. Each copy applies the Empty's transform again, so links alternate in rotation. In Python (not run):

```python
arr = link.modifiers.new("Chain", "ARRAY")
arr.count = 20
arr.use_relative_offset = False
arr.use_object_offset = True
arr.offset_object = bpy.data.objects["ChainStep"]
```

**4.3 Measure the cost.** Bevel segments multiply the faces along every bevelled edge, so the total roughly scales with the segment count. One segment gives a plain chamfer that already catches light on a low-poly asset; two give a visibly round highlight; three cost noticeably more for little difference at game distances. Ship one or two segments, and let the baked normal map (chapter 8) supply the smoothness.

**4.4 A vent with booleans.** One boolean with a five-part cutter gives five slots, but leaves an n-gon around each; after triangulating and Tris to Quads the panel ends up with roughly as many faces as the Array version, but with no separate objects. The Array version stays editable (count, spacing), which is why the Walker uses it.

**4.5 Bevel weights in Python.** The `bevel_weight_edge` attribute is an edge-domain float; set it per edge and switch the modifier to Weight. Only the four outer vertical corners are marked; the window recess's vertical edges are excluded by their Y position:

```python
# file: sol_bevel_weights.py
"""Solution 4.5: bevel only the torso's vertical corner edges, using bevel weights."""
import bpy

bpy.ops.wm.open_mainfile(filepath="walker.blend")          # the chapter 3 blockout
torso = bpy.data.objects["Torso"]
me = torso.data
attr = me.attributes.get("bevel_weight_edge") or me.attributes.new(
    "bevel_weight_edge", "FLOAT", "EDGE")
marked = 0
for edge in me.edges:
    a, b = (me.vertices[i].co for i in edge.vertices)
    direction = (b - a).normalized()
    vertical = abs(direction.z) > 0.99 and abs(a.y) > 0.29    # outer corners, not the window
    attr.data[edge.index].value = 1.0 if vertical else 0.0
    marked += vertical
bev = torso.modifiers.new("Bevel", "BEVEL")
bev.limit_method = "WEIGHT"
bev.width, bev.segments = 0.03, 3
deps = bpy.context.evaluated_depsgraph_get()
ev = torso.evaluated_get(deps); m = ev.to_mesh()
print(f"edges weighted: {marked} of {len(me.edges)} | faces before {len(me.polygons)}, "
      f"after bevel {len(m.polygons)}")
ev.to_mesh_clear()
```

Output:

```text
edges weighted: 4 of 20 | faces before 10, after bevel 34
```

## Chapter 5

**5.1 Your own audit.** Both checks are simple sums over `mesh.polygons`. The Walker has no material yet at this stage of the project, because materials arrive in chapter 7, which is exactly the kind of thing a pipeline check should notice:

```python
# file: sol_audit_extra.py
"""Solution 5.1: two extra audit checks, run on the Walker and on a UV sphere."""
import bpy

def extra_checks(ob):
    me = ob.data
    return {"degenerate faces (< 1 mm2)": sum(1 for p in me.polygons if p.area < 1e-6),
            "materials": len(me.materials)}

bpy.ops.wm.open_mainfile(filepath="walker_game.blend")
print("Walker:", extra_checks(bpy.data.objects["Walker"]))
bpy.ops.mesh.primitive_uv_sphere_add()
print("UV sphere:", extra_checks(bpy.context.active_object))
```

Output:

```text
Walker: {'degenerate faces (< 1 mm2)': 0, 'materials': 0}
UV sphere: {'degenerate faces (< 1 mm2)': 0, 'materials': 0}
```

**5.2 Triangulate the caps.** The triangle count does not change because an n-gon with *n* sides already counts as *n* − 2 triangles; triangulating only fixes *how* it is split, which matters for baking consistency and for curved surfaces:

```python
# file: sol_triangulate.py
"""Solution 5.2: triangulate only the n-gons (the cylinder caps) and re-check."""
import bmesh
import bpy

bpy.ops.wm.open_mainfile(filepath="walker_game.blend")
walker = bpy.data.objects["Walker"]
bm = bmesh.new()
bm.from_mesh(walker.data)
ngons = [f for f in bm.faces if len(f.verts) > 4]
print("n-gons before:", len(ngons))
# BEAUTY fills the cap with well-shaped triangles instead of a thin fan.
bmesh.ops.triangulate(bm, faces=ngons, quad_method="BEAUTY", ngon_method="BEAUTY")
bm.to_mesh(walker.data)
bm.free()
me = walker.data
print("n-gons after:", sum(1 for p in me.polygons if len(p.vertices) > 4),
      "| triangles:", sum(len(p.vertices) - 2 for p in me.polygons))
```

Output:

```text
n-gons before: 10
n-gons after: 0 | triangles: 1920
```

**5.3 Planar LOD.** Collapse halves the triangles anywhere, including on the silhouette. Planar only dissolves edges between nearly coplanar faces, and the Walker is already efficient, with bevels breaking every flat area into separate faces, so it removes almost nothing:

```python
# file: sol_planar_lod.py
"""Solution 5.3: Collapse versus Planar decimation for the Walker's LOD1."""
import math
import bpy

bpy.ops.wm.open_mainfile(filepath="walker_game.blend")
walker = bpy.data.objects["Walker"]

def lod(kind, **settings):
    ob = walker.copy(); ob.data = walker.data.copy()
    bpy.context.scene.collection.objects.link(ob)
    mod = ob.modifiers.new("Decimate", "DECIMATE")
    mod.decimate_type = kind
    for key, value in settings.items():
        setattr(mod, key, value)
    deps = bpy.context.evaluated_depsgraph_get()
    me = ob.evaluated_get(deps).to_mesh()
    tris = sum(len(p.vertices) - 2 for p in me.polygons)
    ob.evaluated_get(deps).to_mesh_clear()
    return tris

print("LOD0 triangles:", sum(len(p.vertices) - 2 for p in walker.data.polygons))
print("Collapse 0.5:  ", lod("COLLAPSE", ratio=0.5))
print("Planar 5 deg:  ", lod("DISSOLVE", angle_limit=math.radians(5)))
```

Output:

```text
LOD0 triangles: 1920
Collapse 0.5:   960
Planar 5 deg:   1912
```

Planar decimation shines on meshes with dense, flat areas such as boolean results or scanned walls. On an already optimised low-poly model, reducing the bevel segments or removing the bevels for the LOD is the better route.

**5.4 Count GPU vertices.** A flat-shaded sphere splits every vertex once per face around it, so its GPU count approaches its corner count. Smooth shading shares normals, so the GPU count drops to the Blender vertex count plus the vertices split by UV seams. Smart UV Project cuts a sphere into many islands, so seams add a large share. The lesson matches 5.6: smooth shading and few seams keep vertex counts close to Blender's.

**5.5 Box colliders.** A box per part has 12 triangles, half of the simplified hull's 24, and is the cheapest shape for physics. It fits the torso, pelvis and feet well. It fits the cylindrical guns and sensor poorly: a box around a cylinder adds empty corners where shots would hit air, and for a rolling or rotating part a box behaves wrongly. Use capsules or cylinders, or keep the hull, for round parts.

## Chapter 6

**6.1 Manual seams.** One seam along the side and a seam loop around each cap gives three islands: a long rectangle and two discs. Smart UV Project works differently: it groups faces whose normals lie within the angle limit of a shared projection direction, regardless of how gently neighbouring faces meet. On a 16-sided cylinder, tested with the `bpy` module, an angle limit of 66 degrees produced 6 islands (the two caps and four strips of the side) and a limit of 15 degrees produced 18 (the caps and every side face separately). Hand-placed seams give fewer, larger islands, which means fewer visible texture breaks; Smart UV Project gives more islands but needs no thought, which suits hard-surface parts with flat panels.

**6.2 Pick a texture size.** Invert the density formula: size = density × √(surface ÷ UV used), then round up to a power of two:

```python
# file: sol_texture_size.py
"""Solution 6.2: the smallest power-of-two texture that reaches a target density."""
import math

def texture_size_for(target_px_per_m, surface_m2, uv_used):
    """Density = sqrt(uv_used / surface) * size  ->  size = density * sqrt(surface / uv_used)."""
    needed = target_px_per_m * math.sqrt(surface_m2 / uv_used)
    return needed, 2 ** math.ceil(math.log2(needed))

# The Walker: 5.477 m2 of surface, 64.8% of UV space used (chapter 6 output).
for target in (256, 512, 1024):
    needed, size = texture_size_for(target, 5.477, 0.648)
    print(f"{target:5d} px/m needs {needed:6.0f} px -> use a {size} x {size} texture")
```

Output:

```text
  256 px/m needs    744 px -> use a 1024 x 1024 texture
  512 px/m needs   1489 px -> use a 2048 x 2048 texture
 1024 px/m needs   2977 px -> use a 4096 x 4096 texture
```

**6.3 Mirrored UVs.** With Mirror U off, the mirrored half's UVs land exactly on top of the original half's. The texture covers half as much surface, so each half gets double the texel density, or you can halve the texture size for the same density. The drawback for baking is that both halves write to the same pixels: an AO bake would mix the left leg's occlusion with the right leg's, giving wrong shadows on both. The usual workaround is to move one half's islands one full UV tile over (an offset of 1.0 in U) while baking, then move them back.

**6.4 Checker inspection.** With one seam and Angle Based Unwrap, the side's checker is even and the caps are discs with slightly stretched squares near their edges. Smart UV Project at 66 degrees cuts the side into four strips: the squares stay square, but tint changes appear at three extra places down the side where islands meet.

**6.5 Follow Active Quads.** Select one quad of the pipe, unwrap it with Unwrap first so it is square, make it active, select all, then U > Follow Active Quads. The pipe becomes one straight strip. A 2 m pipe should cover four repeats of the texture, so scale the strip along U until it spans 4 UV units; the image repeats because the texture's extension is set to Repeat.

## Chapter 7

**7.1 Rust instead of paint.** Duplicate the material, replace the Noise with a Voronoi texture (Distance to Edge or F1) or keep the Noise at a smaller scale, and change the Mix colours to rust (0.25, 0.08, 0.03) and iron (0.45, 0.45, 0.47). Wire the mask to Metallic directly (iron is metal, rust is not) and to a Map Range that outputs 0.9 for rust and 0.45 for iron. Add a second, larger-scale noise multiplied into the mask to break up the regular pattern.

**7.2 Read a node tree.** A sorted list of links makes two materials easy to compare with a text diff, and makes a material's structure reviewable in version control:

```python
# file: sol_link_printer.py
"""Solution 7.2: print a material's node tree as a sorted list of links."""
import bpy

def links_of(material):
    return sorted(f"{l.from_node.name}.{l.from_socket.name} -> {l.to_node.name}.{l.to_socket.name}"
                  for l in material.node_tree.links)

bpy.ops.wm.open_mainfile(filepath="walker_mat.blend")
for line in links_of(bpy.data.materials["Walker_Paint"]):
    print(line)
```

Output:

```text
Color Ramp.Color -> Map Range.Value
Color Ramp.Color -> Math.Value
Color Ramp.Color -> Mix.Factor
Map Range.Result -> Principled BSDF.Roughness
Math.Value -> Principled BSDF.Metallic
Mix.Result -> Principled BSDF.Base Color
Noise Texture.Factor -> Color Ramp.Factor
Principled BSDF.BSDF -> Material Output.Surface
Texture Coordinate.Object -> Noise Texture.Vector
```

**7.3 Colour-space bug hunt.** The sRGB version looks much glossier, because the 0.5 grey becomes about 0.21 after the sRGB-to-linear conversion. The check follows links from Image Texture nodes to data inputs and Normal Map nodes:

```python
# file: sol_colorspace_check.py
"""Solution 7.3: warn about data maps that are not set to Non-Color."""
import bpy

DATA_INPUTS = {"Roughness", "Metallic", "Alpha", "Specular IOR Level"}

def colour_space_problems():
    problems = []
    for mat in bpy.data.materials:
        if not mat.node_tree:
            continue
        for link in mat.node_tree.links:
            node, target = link.from_node, link.to_node
            if node.bl_idname != "ShaderNodeTexImage" or not node.image:
                continue
            is_data = (target.bl_idname == "ShaderNodeNormalMap"
                       or link.to_socket.name in DATA_INPUTS)
            if is_data and node.image.colorspace_settings.name != "Non-Color":
                problems.append(f"{mat.name}: {node.image.name} -> {target.name}.{link.to_socket.name} "
                                f"is {node.image.colorspace_settings.name}")
    return problems

bpy.ops.wm.open_mainfile(filepath="walker_baked.blend")
print("Baked Walker:", colour_space_problems() or "no problems")
bpy.data.images["Walker_Roughness"].colorspace_settings.name = "sRGB"   # break it
print("After breaking it:", colour_space_problems())
```

Output:

```text
Baked Walker: no problems
After breaking it: ['Walker_Paint: Walker_Roughness -> Principled BSDF.Roughness is sRGB']
```

**7.4 Real-world values.** Gold uses base colour (1.0, 0.77, 0.34), metallic 1, roughness 0.2, and its highlights take the gold colour. Rubber (0.03, metallic 0, roughness 0.9) shows a broad, faint, uncoloured highlight. Concrete (0.3, metallic 0, roughness 0.9) is lighter and matte. Under one light these three cover most of the range of real surfaces.

**7.5 A wear node group.** Select the Noise, Color Ramp, Map Range and Math nodes and press Ctrl+G. In the group's interface (the N sidebar inside the group, Group tab), add inputs Scale (driving the Noise's Scale) and Amount (driving the Color Ramp's first stop position through a Map Range) and outputs Mask and Roughness. The second material uses the same group with a different paint colour in its Mix node.

## Chapter 8

**8.1 A packed ORM texture.** Read each map's red channel into one array and write it out. In glTF, plug the ORM image into the Principled BSDF through a Separate Color node (G to Roughness, B to Metallic) and into the glTF Material Output's Occlusion input; glTF reads occlusion from red, roughness from green and metallic from blue, so one image serves all three:

```python
# file: sol_orm.py
"""Solution 8.1: pack AO, roughness and metallic into one ORM texture with NumPy."""
import numpy as np
import bpy

maps = {}
for name in ("Walker_AO", "Walker_Roughness", "Walker_Metallic"):
    img = bpy.data.images.load(f"textures/{name}.png")
    img.colorspace_settings.name = "Non-Color"
    px = np.empty(img.size[0] * img.size[1] * 4, dtype=np.float32)
    img.pixels.foreach_get(px)
    maps[name] = px.reshape(-1, 4)
w, h = img.size
orm = np.ones((w * h, 4), dtype=np.float32)
orm[:, 0] = maps["Walker_AO"][:, 0]            # R = occlusion
orm[:, 1] = maps["Walker_Roughness"][:, 0]     # G = roughness
orm[:, 2] = maps["Walker_Metallic"][:, 0]      # B = metallic
out = bpy.data.images.new("Walker_ORM", w, h, alpha=False)
out.colorspace_settings.name = "Non-Color"
out.pixels.foreach_set(orm.ravel())
out.filepath_raw = "textures/Walker_ORM.png"
out.file_format = "PNG"
out.save()
print("Walker_ORM.png", f"{w}x{h}", "channel means R,G,B:", orm[:, :3].mean(axis=0).round(2))
```

Output:

```text
Walker_ORM.png 512x512 channel means R,G,B: [0.64 0.6  0.01]
```

The low blue mean reflects this version of the Walker's light wear: only small chips of bare metal show through the paint.

**8.2 Bake lighting.** Set up the chapter 11 lights, bake type **Combined** into a new image, then build a material with that image into an Emission shader (or use an unlit shader in the engine). Baked lighting is worth it for static objects on hardware that cannot afford real-time lights, such as mobile and web, and for soft global illumination that real-time lights cannot match. It costs texture memory, a unique non-overlapping UV layout, and the lighting can no longer change at run time.

**8.3 Resolution test.** Bake time grows with the pixel count, roughly four times per doubling of size, and PNG sizes grow similarly. From 3 m away on a typical screen, 512 and 1,024 look nearly identical for a 1.7 m character. For a web game, 512 or 1,024 is the sensible choice: smaller downloads and less GPU memory, with the difference visible only in close-ups.

**8.4 Exploded bake.** Exploding removes the dark contact shadows where the thighs enter the pelvis and the torso sits on the pelvis, and any light leaking between parts. For a mech whose parts really touch, the unexploded AO is more truthful at the joins; for parts that move apart in animation (a hatch that opens), the exploded bake avoids a baked-in shadow that would look wrong once they move. Many artists bake both and mix them.

**8.5 Missed texels.** Texels inside islands are those the AO bake wrote with a value above zero alpha or above the margin colour; compare the normal map against them. With extrusion 0 the Walker's high-poly copy pokes through the low poly at rounded corners and misses appear along edges; at 0.02 m almost none remain; at larger values, rays begin to hit neighbouring parts instead, which shows as wrong normals rather than black texels.

## Chapter 9

**9.1 Automatic weights on a soft mesh.** The cylinder bends smoothly at the middle joint because vertices near it get shared weights. On the Walker, automatic weights spread each bone's influence across neighbouring parts by distance: the torso would sag with the guns, the thigh would pull the pelvis and the feet would bend. A mech's parts are rigid, so every vertex must follow exactly one bone, which the rigid vertex groups from chapter 5 guarantee.

**9.2 Find the pole angle by script.** With the pole moved to the side, the drift changes with the angle and a search finds the value that leaves the rest pose unchanged:

```python
# file: sol_pole_search.py
"""Solution 9.2: search for the pole angle that leaves the rest pose untouched."""
import math
import bpy
from mathutils import Vector

bpy.ops.wm.open_mainfile(filepath="walker_rig.blend")
rig = bpy.data.objects["WalkerRig"]
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
pole = rig.data.edit_bones["knee_pole.L"]                 # move the pole sideways
pole.head, pole.tail = Vector((0.9, 0, 0.52)), Vector((1.0, 0, 0.52))
bpy.ops.object.mode_set(mode="OBJECT")

def drift(names):
    bpy.context.view_layer.update()
    worst = 0.0
    for name in names:
        pb = rig.pose.bones[name]
        rest = pb.bone.matrix_local.to_3x3() @ Vector((0, 1, 0))
        posed = pb.matrix.to_3x3() @ Vector((0, 1, 0))
        worst = max(worst, math.degrees(rest.angle(posed)))
    return worst

ik = rig.pose.bones["shin.L"].constraints["IK"]
results = []
for deg in range(-180, 181, 15):
    ik.pole_angle = math.radians(deg)
    results.append((drift(["thigh.L", "shin.L"]), deg))
best_drift, best = min(results)
print(f"Best pole angle {best} deg, drift {best_drift:.2f} deg")
print("Worst tried:", f"{max(results)[1]} deg, drift {max(results)[0]:.1f} deg")
```

Output:

```text
Best pole angle 0 deg, drift 0.00 deg
Worst tried: 180 deg, drift 5.5 deg
```

**9.3 A head that aims.** Add `look_target` as a non-deforming bone parented to `root`, and on the head pose bone add **Damped Track**, target the armature, subtarget `look_target`, track axis Y (the bone's length axis). Because `look_target` does not deform and the exporter uses deform bones only, the export still lists the same eleven joints; the head's rotation toward the target is baked into its keys.

**9.4 A soft hose.** Automatic weights give each segment a broad falloff, and a 90 degree bend pinches on the inside of the bend. A few strokes of the Blur brush spread the transition over more loops, so the bend becomes an even arc. Adding loops near the joints helps more than any weight painting.

**9.5 Bone collections in Python.** Since Blender 4.0 an armature has `collections`; each bone collection has `assign(bone)` and `is_visible`:

```python
# file: sol_bone_collections.py
"""Solution 9.5: sort the Walker's bones into Deform and Controls bone collections."""
import bpy

bpy.ops.wm.open_mainfile(filepath="walker_rig.blend")
arm = bpy.data.armatures["WalkerRig"]
deform = arm.collections.new("Deform")
controls = arm.collections.new("Controls")
for bone in arm.bones:
    (deform if bone.use_deform else controls).assign(bone)
controls.is_visible = False
visible = [b.name for b in arm.bones
           if any(c.is_visible for c in b.collections)]
print("Deform:", len(deform.bones), "| Controls:", len(controls.bones),
      "| visible now:", len(visible))
print("Controls:", sorted(b.name for b in controls.bones))
```

Output:

```text
Deform: 11 | Controls: 5 | visible now: 11
Controls: ['foot_ik.L', 'foot_ik.R', 'knee_pole.L', 'knee_pole.R', 'root']
```

## Chapter 10

**10.1 A run from the walk.** Scale every key and handle's frame around frame 1 by 16/24. The samples show the loop still closes, now in 16 frames:

```python
# file: sol_run_cycle.py
"""Solution 10.2: derive a faster 'Run' action from 'Walk' by retiming its keys."""
import bpy
from bpy_extras import anim_utils

bpy.ops.wm.open_mainfile(filepath="walker_anim.blend")
rig = bpy.data.objects["WalkerRig"]
walk = bpy.data.actions["Walk"]
run = walk.copy()
run.name = "Run"
SPEED = 24 / 16                                    # a 16-frame cycle instead of 24

slot = run.slots[0]
for fc in anim_utils.action_get_channelbag_for_slot(run, slot).fcurves:
    for kp in fc.keyframe_points:
        for point in (kp.co, kp.handle_left, kp.handle_right):
            point.x = 1 + (point.x - 1) / SPEED     # squeeze time around frame 1
    fc.update()
run.frame_range = (1, 16)
rig.animation_data.action = run                    # assigning picks the slot again

for action in (walk, run):
    print(f"{action.name}: frames {tuple(round(f) for f in action.frame_range)}, "
          f"cycle {(action.frame_range[1] - action.frame_range[0] + 1) / 24:.2f} s")
scene = bpy.context.scene
for frame in (1, 5, 9, 13, 17):
    scene.frame_set(frame)
    ankle = rig.matrix_world @ rig.pose.bones["foot.L"].head
    print(f"Run frame {frame:2d}: left ankle y={ankle.y:+.3f} z={ankle.z:.3f}")
```

Output:

```text
Walk: frames (1, 24), cycle 1.00 s
Run: frames (1, 16), cycle 0.67 s
Run frame  1: left ankle y=-0.200 z=0.100
Run frame  5: left ankle y=+0.000 z=0.100
Run frame  9: left ankle y=+0.200 z=0.100
Run frame 13: left ankle y=+0.000 z=0.220
Run frame 17: left ankle y=-0.200 z=0.100
```

To read as a run rather than a fast walk, add a **flight phase** where both feet are off the ground, a deeper pelvis drop at contact, a forward lean of the torso, and a longer stride, with the game's movement speed raised to match.

**10.2 Root motion.** Key the `root` bone moving 0.8 m forward over the cycle, and key the planted foot controls so they stay fixed in world space, which means they move backward relative to the root by the same amount. In the engine, an in-place clip needs the game code to move the character at the matching speed; a root-motion clip lets the engine extract the root's motion and apply it to the character, which keeps feet planted at any frame rate but gives gameplay code less direct control.

**10.3 Gun recoil layer.** Create `Fire` with keys at frames 1, 2 and 6 on `gun.L`'s location (0, then 5 cm back, then 0). In the NLA, push Walk down, add a track above it, add a strip with Fire and set its blending to **Add**. In engines, play Fire on an additive animation layer: an additive layer in an Animator Controller in Unity, an `AnimationNodeAdd2` in a Godot AnimationTree, or an additive clip with `AnimationUtils.makeClipAdditive` in three.js.

**10.4 Overlap on the guns.** The contact sheet shows the guns dipping just after each heavy step instead of moving rigidly with the torso, which makes the mech read as heavier and the guns as mounted on something with give. Two degrees is enough; more looks loose.

**10.5 Graph Editor drill.** On the swing key (the peak of Z), drag the left handle toward the previous key and the right handle away, so the curve rises steeply and lowers gently. In Python, set the key's `handle_left_type` and `handle_right_type` to `"FREE"`, then move `handle_left` closer in time and `handle_right` further out, and call `fcurve.update()`.

## Chapter 11

**11.1 Turntable.** Parent the camera to `CamTarget` (with the camera's Track To removed or kept, either works), key the Empty's Z rotation at frame 1 (0°) and frame 97 (360°), set both keys to Linear and the scene end to 96 so the loop does not repeat a frame. Render with **Render > Render Animation** (Ctrl+F12). Writing a sequence instead of one still comes from rendering the animation, with the output path containing the frame number placeholder (`#`) and a still-image file format such as PNG.

**11.2 Eight-direction sprites.** Parent an orthographic camera to a pivot Empty and rotate the pivot 45 degrees between renders:

```python
# file: sol_sprites.py
"""Solution 11.2: render the Walker from eight directions for a 2D game."""
import math
import os
import bpy

bpy.ops.wm.open_mainfile(filepath="walker_render.blend")
scene = bpy.context.scene
for name in ("Plane",):                              # no floor in sprites
    if name in bpy.data.objects:
        bpy.data.objects.remove(bpy.data.objects[name])
cam = scene.camera
cam.data.type = "ORTHO"
cam.data.ortho_scale = 2.2
pivot = bpy.data.objects.new("SpritePivot", None)
pivot.location = (0, 0, 0.85)
scene.collection.objects.link(pivot)
cam.constraints.clear()
cam.parent = pivot
cam.location = (0, -6, 0.6)                          # relative to the pivot
cam.rotation_euler = (math.radians(84), 0, 0)
scene.render.film_transparent = True
scene.render.resolution_x = scene.render.resolution_y = 128
scene.render.resolution_percentage = 100
scene.cycles.samples = 16
scene.frame_set(1)
os.makedirs("sprites", exist_ok=True)
for i in range(8):
    pivot.rotation_euler.z = math.radians(45 * i)
    scene.render.filepath = os.path.abspath(f"sprites/walker_dir{i}.png")
    bpy.ops.render.render(write_still=True)
print(sorted(os.listdir("sprites")))
```

Output:

```text
['walker_dir0.png', 'walker_dir1.png', 'walker_dir2.png', 'walker_dir3.png', 'walker_dir4.png', 'walker_dir5.png', 'walker_dir6.png', 'walker_dir7.png']
```

**11.3 Sample budget.** Time grows almost linearly with samples. Without denoising, 16 samples are visibly grainy and even 256 show some noise in soft shadows; with denoising, 64 samples are clean for a still like the Walker's, and 256 add little. Denoised 32 to 64 samples usually give the best quality per second for presentation stills; turntables need a few more samples so the denoiser does not flicker between frames.

**11.4 HDRI turntable.** The brightest area of an HDRI (usually the sun or a window) acts like a strong light; turning the Mapping node's Z rotation until it sits behind the key light makes the HDRI a rim and fill rather than a competing key.

**11.5 Icon renders.** Reuse the sprite solution's camera setup with `film_transparent = True`, an orthographic scale fitted to each plate's largest dimension, and a loop over the plates that hides all but one before each render.

## Chapter 12

**12.1 Custom properties.** Custom properties appear in the `extras` object of the node that carries the object, here the `Walker` mesh node:

```python
# file: sol_custom_props.py
"""Solution 12.1: custom properties travel to glTF as node extras."""
import json
import struct
import bpy

bpy.ops.wm.open_mainfile(filepath="walker_anim.blend")
walker = bpy.data.objects["Walker"]
walker["hit_points"] = 120
walker["faction"] = "scrap"
bpy.ops.object.select_all(action="DESELECT")
for name in ("Walker", "WalkerRig"):
    bpy.data.objects[name].select_set(True)
bpy.ops.export_scene.gltf(filepath="export/walker_props.glb", export_format="GLB",
                          use_selection=True, export_extras=True)
with open("export/walker_props.glb", "rb") as f:
    f.read(12)
    n, _ = struct.unpack("<I4s", f.read(8))
    gltf = json.loads(f.read(n))
for node in gltf["nodes"]:
    if "extras" in node:
        print(node["name"], "extras:", node["extras"])
```

Output:

```text
Walker extras: {'hit_points': 120, 'faction': 'scrap'}
```

**12.2 Smaller files.** WebP textures are usually several times smaller than PNG for the same visual quality. Choose them for the web: three.js and all current browsers support the `EXT_texture_webp` extension the exporter writes. Avoid them where the target engine lacks support for that extension, and for textures that need exact values, such as normal maps exported with lossy WebP, unless you have checked the quality.

**12.3 A pre-commit check.** The function returns a list of problems, empty when the file passes:

```python
# file: sol_glb_check.py
"""Solution 12.3: a pre-commit check that a .glb is fit to ship."""
import json
import struct
import sys

def load(path):
    with open(path, "rb") as f:
        _, _, _ = struct.unpack("<4sII", f.read(12))
        n, _ = struct.unpack("<I4s", f.read(8))
        return json.loads(f.read(n))

def check(path, max_tris=2500, expected=("Idle", "Walk")):
    g = load(path)
    problems = []
    tris = sum(g["accessors"][p["indices"]]["count"] // 3
               for m in g["meshes"] for p in m["primitives"])
    if tris > max_tris:
        problems.append(f"{tris} triangles > {max_tris}")
    names = sorted(a["name"] for a in g.get("animations", []))
    if names != sorted(expected):
        problems.append(f"animations {names}, expected {sorted(expected)}")
    leaked = [n["name"] for n in g["nodes"] if "_ik" in n.get("name", "") or "pole" in n.get("name", "")]
    if leaked:
        problems.append(f"control bones exported: {leaked}")
    return tris, problems

tris, problems = check("export/walker.glb")
print(f"walker.glb: {tris} triangles;", "OK" if not problems else problems)
tris, problems = check("export/walker.glb", max_tris=1500, expected=("Idle", "Run", "Walk"))
print(f"stricter rules: {tris} triangles;", problems)
```

Output:

```text
walker.glb: 1920 triangles; OK
stricter rules: 1920 triangles; ['1920 triangles > 1500', "animations ['Idle', 'Walk'], expected ['Idle', 'Run', 'Walk']"]
```

**12.4 Round trip in FBX.** The FBX import adds leaf bones unless that option is off, may show the armature rotated by 90 degrees on X depending on the axis settings, and stores animation as takes. Triangles and materials usually match. glTF's round trip is cleaner because its coordinate convention is fixed by the standard.

**12.5 gltf-transform.** Meshopt and WebP typically shrink a textured character's file to well under half its size. The animation still plays in three.js as long as the `MeshoptDecoder` is registered with the loader (`loader.setMeshoptDecoder(MeshoptDecoder)`). These commands were not run for this book.

## Chapter 13

**13.1 Explore RNA.** Loop over `bl_rna.properties`, skipping read-only ones. The listing prints the lines for the properties chapter 4 used and a count of the rest:

```python
# file: sol_describe.py
"""Solution 13.1: list a type's writable properties from its RNA description."""
import bpy

def describe(struct):
    lines = []
    for prop in struct.bl_rna.properties:
        if prop.is_readonly or prop.identifier == "rna_type":
            continue
        lines.append(f"{prop.identifier:20s} {prop.type:8s} {prop.subtype:9s} {prop.description[:40]}")
    return lines

lines = describe(bpy.types.BevelModifier)
wanted = ("width", "segments", "limit_method", "angle_limit", "harden_normals", "affect")
for line in lines:
    if line.split()[0] in wanted:
        print(line)
print(f"... {len(lines)} writable properties in total")
```

Output:

```text
width                FLOAT    DISTANCE  Bevel amount
segments             INT      NONE      Number of segments for round edges/verts
affect               ENUM     NONE      Affect edges or vertices
limit_method         ENUM     NONE
angle_limit          FLOAT    ANGLE     Angle above which to bevel edges
harden_normals       BOOLEAN  NONE      Match normals of new faces to adjacent f
... 33 writable properties in total
```

The full list gives every name you need, such as `width`, `segments` and `limit_method`, without opening the interface.

**13.2 Operator or data?** The data version is one assignment per object, `ob.location = (0, 0, 0)`, with `ob.select_set(False)` if selection matters at all. Over 200 iterations it is hundreds of times faster than deselecting and clearing through operators, for the same reason as the cube test in 13.5: every operator call does interface and scene bookkeeping (not run).

**13.3 A save guard.** Register a persistent handler (not run):

```python
import bpy

@bpy.app.handlers.persistent
def warn_unapplied_scale(*_):
    for ob in bpy.data.objects:
        if ob.type == "MESH" and tuple(ob.scale) != (1.0, 1.0, 1.0):
            print(f"Warning: {ob.name} has unapplied scale {tuple(ob.scale)}")

bpy.app.handlers.save_pre.append(warn_unapplied_scale)
```

Handlers print to the system console; to show a message in the interface, an add-on can set a flag the handler reads and draw it in a panel, or report from an operator.

**13.4 Local to world.** For each Empty whose parent chain reaches the rig, set the frame, call `view_layer.update()`, and read `ob.matrix_world.translation`. For an Empty parented to a bone (parent type Bone), `matrix_world` already includes the bone's pose, so no extra maths is needed.

**13.5 Drop to the ground.** Build `BVHTree.FromObject(terrain, depsgraph)`, cast a ray straight down from (x, y, 100) for each crate, set the crate's location to the hit point, and align it with `normal.to_track_quat("Z", "Y")` converted to Euler. Half the crate's height along the normal keeps it sitting on, not in, the surface.

## Chapter 14

**14.1 More variety.** Draw the damage decisions from the same `rng` after the base shape is built, so the base stays identical for a given seed and only damaged versions differ: skip each bolt with probability `damage * 0.5`, and translate a random sample of top vertices down by `rng.uniform(0, 0.01) * damage`. Because every random number comes from the one seeded generator in a fixed order, the result is still deterministic.

**14.2 A wall of plates.** Build a dictionary from seed to mesh; the first time a seed appears make the plate, afterwards create a new object that references the cached mesh. With seeds 1 to 30 all different, the scene holds 30 unique meshes; with `seed = 1 + i % 7`, it holds 7, which is the point of linked duplicates for repeated props.

**14.3 A kit manifest.** `runpy.run_path` with a `run_name` other than `"__main__"` loads the module's functions without running its export block:

```python
# file: sol_kit_manifest.py
"""Solution 14.3: generate a numbered kit and write a JSON manifest for the game."""
import json
import os
import runpy
import bpy

# Reuse make_plate() from the chapter's script without running its main part.
kit = runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "scrap_kit.py"),
                     run_name="scrap_kit")
make_plate = kit["make_plate"]

entries = []
for seed in range(100, 108):
    plate = make_plate(seed, width=0.8 + (seed % 3) * 0.2)
    xs = [v.co.x for v in plate.data.vertices]
    ys = [v.co.y for v in plate.data.vertices]
    entries.append({"name": plate.name, "seed": seed,
                    "triangles": sum(len(p.vertices) - 2 for p in plate.data.polygons),
                    "size_m": [round(max(xs) - min(xs), 3), round(max(ys) - min(ys), 3)]})
with open("kit_manifest.json", "w") as f:
    json.dump({"generator": "scrap_kit 1.0", "plates": entries}, f, indent=2)
print(len(entries), "plates; first two entries:")
for entry in entries[:2]:
    print(json.dumps(entry))
```

Output:

```text
8 plates; first two entries:
{"name": "Plate_100", "seed": 100, "triangles": 228, "size_m": [1.0, 0.6]}
{"name": "Plate_101", "seed": 101, "triangles": 244, "size_m": [1.2, 0.6]}
```

**14.4 Terrain normals.** Read face normals with `me.polygons.foreach_get("normal", arr)`; the slope is `degrees(arccos(nz))`. With this height function the steepest faces reach roughly 25 to 35 degrees, so a handful of faces get the second material. Assign it by setting `material_index` with `foreach_set`.

**14.5 Linked library.** With `link=True`, the squad file references the library's Walker. Changes to the library's mesh, material or actions appear when the squad file is reopened. The linked data is read-only in the squad file: you can move linked objects only through a library override (Object > Library Override), and you cannot edit the mesh at all there.

## Chapter 15

**15.1 A menu entry.** Define `def menu_func(self, context): self.layout.operator(WALKER_OT_export_game_asset.bl_idname, text="Walker Game Asset (.glb)")`, then `bpy.types.TOPBAR_MT_file_export.append(menu_func)` in `register()` and `bpy.types.TOPBAR_MT_file_export.remove(menu_func)` in `unregister()`, before unregistering the classes.

**15.2 A dialog.** Add `def invoke(self, context, event): return context.window_manager.invoke_props_dialog(self)` and a `draw(self, context)` that adds one `self.layout.label(text=...)` per output file. When the user clicks OK, Blender calls `execute()`. In background mode `invoke` is skipped when you call the operator from Python, so tests still work.

**15.3 Unit-test the check.** Load the add-on's module from its file without registering it, then build small meshes in each test:

```python
# file: sol_check_tests.py
"""Solution 15.3: unit tests for check_object, run through the bpy module."""
import importlib.util
import os
import unittest
import bpy

spec = importlib.util.spec_from_file_location(
    "walker_tools", os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                 "walker_tools", "__init__.py"))
tools = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tools)              # import without registering anything

def make_box(scale=1.0, uvs=True, material=True):
    bpy.ops.mesh.primitive_cube_add()       # 12 triangles, has a UV map
    ob = bpy.context.active_object
    ob.scale = (scale, scale, scale)
    if not uvs:
        ob.data.uv_layers.remove(ob.data.uv_layers[0])
    if material:
        ob.data.materials.append(bpy.data.materials.new("M"))
    return ob

class CheckObjectTests(unittest.TestCase):
    def test_clean_box_passes(self):
        self.assertEqual(tools.check_object(make_box(), 100), [])
    def test_scale(self):
        self.assertEqual(tools.check_object(make_box(scale=2), 100), ["scale not applied"])
    def test_no_uvs(self):
        self.assertEqual(tools.check_object(make_box(uvs=False), 100), ["no UV map"])
    def test_no_material(self):
        self.assertEqual(tools.check_object(make_box(material=False), 100), ["no material"])
    def test_budget(self):
        self.assertEqual(tools.check_object(make_box(), 10), ["12 triangles (budget 10)"])

result = unittest.TextTestRunner(verbosity=0, stream=open(os.devnull, "w")).run(
    unittest.defaultTestLoader.loadTestsFromTestCase(CheckObjectTests))
print(f"Ran {result.testsRun} tests: {len(result.failures)} failures, {len(result.errors)} errors")
```

Output:

```text
Ran 5 tests: 0 failures, 0 errors
```

**15.4 Presets.** Define a `PropertyGroup` with `folder` and `budget`, add `presets: CollectionProperty(type=ExportPreset)` and `preset_index: IntProperty()` to the scene settings, write a `UIList` subclass whose `draw_item` shows the folder, and draw it with `layout.template_list("WALKER_UL_presets", "", settings, "presets", settings, "preset_index")`. Two small operators add and remove entries.

**15.5 A second module.** Create `checks.py` beside `__init__.py`, move the function, and write `from .checks import check_object`. The import must be relative because the extension is installed as `bl_ext.<repository>.walker_tools`; an absolute `import checks` would look for a top-level module that does not exist, or worse, find another add-on's module of the same name.

## Chapter 16

**16.1 Expose more inputs.** Add a second interface socket, link it to the Ico Sphere's Radius and set both inputs through `modifier.properties.inputs`. The script reruns the chapter's script first, which prints its own three lines, then measures the height:

```python
# file: sol_radius_input.py
"""Solution 16.1: expose the rivet radius as a second modifier input."""
import os
import runpy
import bpy

ns = runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                 "rivets_geonodes.py"), run_name="rivets")
group, mod, plate = ns["group"], ns["mod"], ns["plate"]
radius = group.interface.new_socket("Rivet Radius", in_out="INPUT", socket_type="NodeSocketFloat")
radius.default_value = 0.012
g_in = next(n for n in group.nodes if n.bl_idname == "NodeGroupInput")
sphere = next(n for n in group.nodes if n.bl_idname == "GeometryNodeMeshIcoSphere")
group.links.new(g_in.outputs["Rivet Radius"], sphere.inputs["Radius"])
getattr(mod.properties.inputs, ns["density"].identifier).value = 40.0
radius_input = getattr(mod.properties.inputs, radius.identifier)
for r in (0.012, 0.03):
    radius_input.value = r
    plate.update_tag()
    deps = bpy.context.evaluated_depsgraph_get()
    zs = [v.co.z for v in plate.evaluated_get(deps).to_mesh().vertices]
    plate.evaluated_get(deps).to_mesh_clear()
    print(f"radius {r:.3f}: evaluated height {max(zs) - min(zs):.3f} m (plate is 0.050)")
```

Output:

```text
Density   0.0:     8 vertices,     6 faces (plate alone is 8 / 6) [input id 'Socket_1']
Density  40.0:   296 vertices,   486 faces (plate alone is 8 / 6) [input id 'Socket_1']
Density 120.0:   872 vertices,  1446 faces (plate alone is 8 / 6) [input id 'Socket_1']
radius 0.012: evaluated height 0.062 m (plate is 0.050)
radius 0.030: evaluated height 0.080 m (plate is 0.050)
```

The plate is 5 cm thick and the rivets sit centred on its top face, so the evaluated height is the plate plus one rivet radius: 0.062 m at 12 mm and 0.080 m at 30 mm.

**16.2 Rivets only on the edges.** Combine two fields with a Boolean Math AND: the existing "normal Z greater than 0.9" test, and a test that the point is near an edge. One way is to compare the absolute X and Y of the **Position** against the plate's half-width and half-depth minus 5 cm, with Math (Absolute) and Compare nodes, and OR the two results. Distributing points first, then deleting points that fail the test with **Delete Geometry**, gives the same result and is easier to tune.

**16.3 Parallel batch.** Use `concurrent.futures.ThreadPoolExecutor(max_workers=4)` to call `subprocess.run(["blender", "-b", "--factory-startup", "--python", "batch_export.py", "--", "--output", out, path])` for each file and collect the return codes (not run). Separate processes are more robust because each file starts from a clean Blender, a crash or memory leak affects only that file, and the four processes use four CPU cores instead of one.

**16.4 Cable slack.** Spline Parameter's Factor runs from 0 to 1 along the curve; `4 × f × (1 − f)` is 0 at the ends and 1 in the middle. Multiply it by the Slack input and by (0, 0, −1) and plug that into a Set Position node's Offset, placed after Resample Curve. The lowest point drops by the slack amount.

**16.5 Headless render farm.** Split 1 to 24 into four ranges (1 to 6, 7 to 12, and so on) and start one `blender -b walker_render.blend -s START -e END -a` process per range with `subprocess.Popen`, then wait for all four. Each process writes its own frames, so the results combine with no extra step. Not run here.

## Chapter 17

**17.1 Brush practice.** At 0.02 m a stone of about 1 m diameter has roughly 30,000 to 40,000 triangles after voxel remesh; at 0.01 m, about four times as many. The grain pass is where the count matters most, and Multires on a retopologised mesh handles it more efficiently.

**17.2 Multires workflow.** Bake from Multires bakes from the modifier's highest level to its viewport level without a separate high-poly object, so no cage or extrusion is needed. Set the modifier's viewport level to 0 before baking.

**17.3 LODs for scenery.** The 1,000-triangle version holds up close; 320 from mid-distance; 80 only far away or for small rocks. For a field of a hundred rocks, use instances of three or four rock meshes, each with a two- or three-level LOD chain, so the whole field draws from a handful of meshes.

## Chapter 18

**18.1 A painted number.** In Texture Paint mode, open the brush's Texture panel, add a new image texture with the number, set Mapping to Stencil, position it with the right mouse button (move), Shift+right mouse (scale) and Ctrl+right mouse (rotate), then paint over it. Save the image, then export: the `.glb` embeds the updated image.

**18.2 Bullet holes.** Cast rays with `scene.ray_cast` from random points on a sphere around the torso toward its centre, keep hits on torso faces (check the face's vertex group), convert each hit to a pixel with the `uv_at` function, and darken a disc of radius `r` while lightening a ring from `r` to `1.6 r`.

**18.3 A trim-sheet door.** Map the door face to the panel strip with the same metres-to-U scale as the crate (U = position in metres ÷ 2), the hinge-side edge faces to the bolt strip, and the frame's faces to the rubber strip. The door then matches the crate's texture scale and needs no texture of its own.

## Chapter 19

**19.1 Per-LOD textures.** Three 512 px maps cost 4 MB uncompressed; at 128 px they cost 0.25 MB. But textures are shared, so a crowd of 100 needs one set of each, about 4.25 MB in total, not per Walker. Mipmapping already lets the GPU read only small mip levels for distant Walkers, so separate low-resolution textures mainly save memory when the full-resolution set would not otherwise be loaded at all, such as on a level where only distant Walkers appear.

**19.2 Atlas bake.** Offset each plate's UVs into its own cell (scale by 1/3 and 1/2, then translate), join, give the merged object one material with one 1,024 px image, and bake an Emit pass from a temporary material whose emission colour differs per plate (a Mix chosen by an attribute or by the material before joining).

**19.3 Budget report.** Call the four functions in turn and print one table: triangles, GPU vertices, materials and draw calls, texture memory by resolution and format, and animation data size. Running it on the Walker gives 1,920 triangles, 1,680 GPU vertices, two draw calls, 4 MB of uncompressed texture memory and about 8.5 KB of optimised animation data.
