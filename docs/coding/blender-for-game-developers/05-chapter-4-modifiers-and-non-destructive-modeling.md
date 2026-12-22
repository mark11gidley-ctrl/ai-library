# Chapter 4: Modifiers and non-destructive modeling


A **modifier** changes how a mesh looks without changing the mesh itself. Mirror, bevel, array and subdivision are calculated on the fly, in a stack, every time the object is drawn. You can reorder them, tweak them or switch them off at any time, and apply them only when you export. For game assets this means you can keep a simple, editable base mesh and still ship a detailed one.

## 4.1 The modifier stack

Modifiers live in the **Properties > Modifiers** tab, the blue wrench. **Add Modifier** offers four groups: Edit, Generate, Deform and Physics. Modifiers run from top to bottom, each taking the previous one's result. Order matters: bevelling before mirroring bevels both halves the same way, but mirroring before bevelling also bevels the seam down the middle.

Each modifier header has toggles for showing it in the viewport, in renders and in Edit Mode, and a menu with **Apply** (Ctrl+A over the header), **Duplicate** and **Copy to Selected**.

## 4.2 The modifiers game artists use most

| Modifier | What it does | Game use |
| --- | --- | --- |
| Mirror | Mirrors the mesh across an axis | Symmetric characters, vehicles and props; model half |
| Bevel | Rounds edges by angle, weight or vertex group | Edge highlights on hard-surface models |
| Weighted Normal | Points normals toward the largest faces | Flat faces look flat with smooth bevels; essential for low-poly hard surface |
| Array | Repeats the mesh with an offset | Fences, stairs, chains, vent slats, track links |
| Solidify | Gives a surface thickness | Armour plates, cloth, leaves |
| Subdivision Surface | Smooths by subdividing | High-poly sources for baking, never the shipped mesh |
| Boolean | Cuts or joins with another object | Hard-surface cut-outs; clean the result after applying |
| Decimate | Reduces the face count | Quick level-of-detail meshes |
| Triangulate | Converts to triangles | Lock the triangulation before export so it matches the bake |
| Armature | Deforms by bones | Skinned characters, chapter 9 |

The Boolean modifier's solvers are called **Exact**, **Manifold** and **Float**. Float was named Fast before Blender 5.0. Use Exact or Manifold for reliability and Float only when you need speed on simple shapes.

## 4.3 Mirror with vertex groups

The Mirror modifier mirrors across an axis of the object's origin, or of another object you choose as **Mirror Object**. Turning on **Clipping** stops vertices crossing the centre while you edit, and **Merge** welds vertices that land on the centre line. For a character it also mirrors **vertex group names**: a vertex in a group called `thigh.L` ends up, on the mirrored side, in a group called `thigh.R`, as long as that group exists on the object. Chapter 5 uses this to get both legs weighted for free.

## 4.4 Shading: smooth, flat and weighted normals

Every face has a **normal**, the direction it faces, and lighting is calculated from normals. **Shade Flat** gives each face one normal, so you see facets. **Shade Smooth** blends normals across shared vertices, so curves look curved, but a box shaded smooth looks like a blob. Hard-surface game models need both at once: flat panels and smooth, rounded edges.

The classic recipe is:

1. Shade the object smooth.
2. Add a **Bevel** modifier, limited by angle, so only real corners are rounded.
3. Add a **Weighted Normal** modifier last, with **Keep Sharp** on.

The bevel gives the corners real geometry to catch light. The Weighted Normal modifier then points each vertex's normal toward the biggest neighbouring face, so the big flat faces shade perfectly flat while the narrow bevel faces carry the smooth transition. The result looks like a high-poly model at a fraction of the cost, and the custom normals it creates export to glTF and FBX.

Since Blender 4.1, meshes have no "Auto Smooth" checkbox. Use **Shade Auto Smooth** from the Object menu, which adds a Smooth by Angle modifier, or the bevel and weighted normal stack above.

## 4.5 Running project: detail the Walker

By hand, for each of the Walker's parts:

1. **Object > Shade Smooth.**
2. Add **Bevel**: width 0.012 m, 2 segments, limit method Angle.
3. For the `.L` parts only, add **Mirror**: axis X, Mirror Object `Mirror_Origin`, Vertex Groups on.
4. Add **Weighted Normal** with Keep Sharp.
5. Add one vent slat (a cube of 0.03 × 0.02 × 0.18 m) on the back of the torso, give it an **Array** of 5 with a relative offset of 4 on X, and parent it to the torso.

The script does the same, then prints each object's face count as stored and as the modifiers evaluate it:

```python
# file: walker_modifiers.py
"""Chapter 4: non-destructive detail with modifiers."""
import bpy

bpy.ops.wm.open_mainfile(filepath="walker.blend")
mirror_origin = bpy.data.objects["Mirror_Origin"]

def poly_count(ob, evaluated):
    """Faces in the mesh as stored, or as the depsgraph evaluates it."""
    if not evaluated:
        return len(ob.data.polygons)
    depsgraph = bpy.context.evaluated_depsgraph_get()
    ob_eval = ob.evaluated_get(depsgraph)
    mesh = ob_eval.to_mesh()
    n = len(mesh.polygons)
    ob_eval.to_mesh_clear()
    return n

for ob in [o for o in bpy.data.objects if o.type == "MESH"]:
    ob.data.shade_smooth()                   # smooth shading; normals fixed below

    # 1. Bevel: soften hard edges so they catch light (limited by angle).
    bev = ob.modifiers.new("Bevel", "BEVEL")
    bev.width = 0.012
    bev.segments = 2
    bev.limit_method = "ANGLE"
    bev.harden_normals = False

    # 2. Mirror the left-side parts across the world X axis.
    if ob.name.endswith(".L"):
        mir = ob.modifiers.new("Mirror", "MIRROR")
        mir.use_axis = (True, False, False)
        mir.mirror_object = mirror_origin
        mir.use_mirror_vertex_groups = True   # "thigh.L" group -> "thigh.R"

    # 3. Weighted Normal last: flat faces look flat, bevels stay smooth.
    wn = ob.modifiers.new("WeightedNormal", "WEIGHTED_NORMAL")
    wn.keep_sharp = True

# 4. An Array modifier turns one vent slat into a row of five.
bpy.ops.mesh.primitive_cube_add(size=1, location=(-0.24, 0.31, 1.40))
slat = bpy.context.active_object
slat.name = "Vents"
slat.scale = (0.03, 0.02, 0.18)
bpy.ops.object.transform_apply(scale=True)
arr = slat.modifiers.new("Array", "ARRAY")
arr.count = 5
arr.relative_offset_displace = (4.0, 0.0, 0.0)   # 4 slat-widths apart
slat.parent = bpy.data.objects["Torso"]
slat.matrix_parent_inverse = slat.parent.matrix_world.inverted()

print(f"{'object':14s} {'stored':>6s} {'evaluated':>9s}  modifier stack")
for ob in sorted((o for o in bpy.data.objects if o.type == "MESH"), key=lambda o: o.name):
    stack = " > ".join(m.name for m in ob.modifiers)
    print(f"{ob.name:14s} {poly_count(ob, False):6d} {poly_count(ob, True):9d}  {stack}")

bpy.ops.wm.save_as_mainfile(filepath="walker_mod.blend")
```

Output:

```text
object         stored evaluated  modifier stack
Foot.L              8       160  Bevel > Mirror > WeightedNormal
Gun.L              20       296  Bevel > Mirror > WeightedNormal
Head               14        62  Bevel > WeightedNormal
Pelvis              6        54  Bevel > WeightedNormal
Shin.L             10       132  Bevel > Mirror > WeightedNormal
Thigh.L             6       108  Bevel > Mirror > WeightedNormal
Torso              10        90  Bevel > WeightedNormal
Vents               6        30  Array
```

The function `poly_count` shows an important API idea. `ob.data` is the mesh as stored. To see the mesh after modifiers you ask the **dependency graph** (depsgraph) for the evaluated version of the object with `evaluated_get`, then make a temporary mesh from it with `to_mesh`. Always free it with `to_mesh_clear`. Exporters do exactly this when you tick **Apply Modifiers**.

The stored meshes have 80 faces in total; the evaluated ones have 932. The bevel multiplies faces on every edge it rounds, and the mirror doubles the leg and gun parts. Chapter 5 checks whether that is too many for our budget.

## 4.6 When to apply modifiers

Keep modifiers live as long as you can. Apply them:

1. **At export**, through the exporter's Apply Modifiers option, so the `.blend` stays editable.
2. **Before joining** parts into one object, because Join keeps only the active object's modifiers.
3. **Before rigging** when the modifier must come before the Armature modifier in the stack and you want the weights to see the final vertices, as in chapter 5.
4. **Never** for Subdivision Surface on the game mesh. Use it on a separate high-poly copy for baking.

## 4.7 Booleans for hard-surface cut-outs

A **Boolean** modifier cuts one mesh with another (Difference), merges them (Union) or keeps their overlap (Intersect). Hatches, vents, sockets and recesses are much faster to make this way than by hand, as long as you clean up afterward. The workflow:

1. Model the cutter: a cylinder for a round hatch, a box for a slot.
2. Set the cutter's **Display As** to Wire and turn off its render visibility, so it does not show or export.
3. Add a Boolean modifier to the target, operation **Difference**, object the cutter.
4. Move and scale the cutter until the cut is right; it updates live.
5. Apply the modifier, delete or hide the cutter, and clean the result.

The script below cuts a 24-sided round hatch into a panel, compares the three solvers, applies the result and cleans it:

```python
# file: boolean_hatch.py
"""Chapter 4: cut a round hatch into a panel with a Boolean, then clean the result."""
import bmesh
import bpy

for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob)

# A panel to cut into, with its scale applied, and a cylinder as the cutter.
bpy.ops.mesh.primitive_cube_add(size=1)
panel = bpy.context.active_object
panel.name = "Panel"
panel.scale = (0.7, 0.6, 0.1)
bpy.ops.object.transform_apply(scale=True)
bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.15, depth=0.06, location=(0, 0, 0.05))
cutter = bpy.context.active_object
cutter.name = "HatchCutter"
cutter.display_type = "WIRE"                 # how cutters are usually shown
cutter.hide_render = True

def faces(ob):
    deps = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(deps)
    me = ev.to_mesh()
    result = (len(me.polygons), sum(1 for p in me.polygons if len(p.vertices) > 4))
    ev.to_mesh_clear()
    return result

boolean = panel.modifiers.new("Hatch", "BOOLEAN")
boolean.operation = "DIFFERENCE"
boolean.object = cutter
for solver in ("FLOAT", "EXACT", "MANIFOLD"):
    boolean.solver = solver
    n, ngons = faces(panel)
    print(f"{solver:8s} solver: {n:3d} faces, {ngons} n-gons")

# Keep Exact, apply, then tidy: the cut leaves a big n-gon around the hole.
boolean.solver = "EXACT"
bpy.context.view_layer.objects.active = panel
bpy.ops.object.modifier_apply(modifier="Hatch")
bm = bmesh.new()
bm.from_mesh(panel.data)
ngons = [f for f in bm.faces if len(f.verts) > 4]
print("after apply:", len(bm.faces), "faces,", len(ngons), "n-gons, biggest has",
      max(len(f.verts) for f in ngons), "sides")
# Connect each n-gon's vertices into quads and triangles that follow the hole.
bmesh.ops.triangulate(bm, faces=ngons, quad_method="BEAUTY", ngon_method="BEAUTY")
bmesh.ops.join_triangles(bm, faces=bm.faces, angle_face_threshold=0.7,
                         angle_shape_threshold=0.7)
bm.to_mesh(panel.data)
quads = sum(1 for f in bm.faces if len(f.verts) == 4)
tris = sum(1 for f in bm.faces if len(f.verts) == 3)
print(f"after cleanup: {len(bm.faces)} faces ({quads} quads, {tris} triangles), "
      f"{sum(1 for f in bm.faces if len(f.verts) > 4)} n-gons")
bm.free()
bpy.data.objects.remove(cutter)
```

Output:

```text
FLOAT    solver:  32 faces, 3 n-gons
EXACT    solver:  32 faces, 3 n-gons
MANIFOLD solver:  32 faces, 3 n-gons
after apply: 32 faces, 3 n-gons, biggest has 24 sides
after cleanup: 78 faces (30 quads, 48 triangles), 0 n-gons
```

All three solvers agree on a simple cut like this. They differ on hard cases: **Exact** handles overlapping and coplanar faces correctly and is the safe default; **Manifold**, added in Blender 4.5, is much faster and robust but needs closed, manifold inputs; **Float** is the old fast solver, renamed from Fast in Blender 5.0, which can fail on coplanar faces.

The important line is "biggest has 24 sides". Booleans leave large n-gons around the cut, which shade badly once the face is bevelled or deformed. The script triangulates them and then joins triangle pairs back into quads where the shape allows, leaving 78 faces with no n-gons. By hand, the same cleanup is **Face > Triangulate Faces** (Ctrl+T) followed by **Face > Tris to Quads** (Alt+J), or cutting the n-gon into quads with the Knife tool.

## 4.8 Bevel weights and harden normals

The Bevel modifier's **Limit Method** decides which edges get bevelled:

| Limit method | Bevels | Use |
| --- | --- | --- |
| None | Every edge | Simple shapes |
| Angle | Edges sharper than the angle | Most hard-surface models; the Walker uses it |
| Weight | Edges with a bevel weight | Full control: mark exactly which edges round |
| Vertex Group | Vertices in a group | Bevelling only one region |

To set **bevel weights** by hand, select edges in Edit Mode and use **Edge > Edge Bevel Weight**, or type a value in the sidebar's **Item > Edges Data > Bevel Weight** field. Since Blender 4.0, bevel weight is a mesh attribute named `bevel_weight_edge`, which you can also read and write from Python.

The Bevel modifier's own **Harden Normals** option does a similar job to the Weighted Normal modifier for the bevel faces it creates. Use one or the other: Harden Normals when only bevels need fixing, Weighted Normal when the whole mesh does.

## 4.9 Modifier stack recipes

| Asset | Stack, top to bottom |
| --- | --- |
| Symmetric hard-surface prop | Mirror (Merge, Clipping) > Bevel (Angle) > Weighted Normal |
| Panel with cut-outs | Boolean (one per cutter) > Bevel > Weighted Normal; apply booleans before export |
| Fence or railing | Array (Fit Curve) > Curve (deform along a path) |
| Armour plate | Solidify > Bevel > Weighted Normal |
| High-poly baking source | Mirror > Subdivision Surface (support loops in the base) |
| Skinned character | Mirror (applied before rigging) > Armature last |

## 4.10 Common modifier mistakes

| Mistake | Symptom | Fix |
| --- | --- | --- |
| Bevel on unapplied scale | Bevel width differs per axis | Apply scale |
| Weighted Normal not last | Shading breaks after later modifiers | Move it to the bottom |
| Mirror without Merge | Visible seam down the middle | Turn on Merge and Clipping |
| Calling an object operator with the object active but not selected | Nothing happens | Select the object too, or use the data API |
| Applying a modifier on a linked duplicate | Error: modifiers cannot be applied to multi-user data | Make the data single-user first |

That fourth row is a real bug this book's scripts had. The first version of `walker_modifiers.py` called `bpy.ops.object.shade_smooth()` with each part active but not selected. Object operators act on the *selection*, so it silently did nothing, every face stayed flat-shaded, and the Weighted Normal modifier had no smooth shading to work with. Nothing looked wrong in the output. The vertex-count check in chapter 5 caught it: the GPU vertex count equalled the corner count, which only happens when no two faces share a normal. The fix was `ob.data.shade_smooth()`, which acts on that mesh directly.

## Exercises

1. **Order matters.** Make a cube with a Mirror modifier (X axis) and a Bevel modifier. Render or screenshot it with the bevel above the mirror, then below it, with the cube's origin on one face so the mirror seam is visible. Explain the difference.
2. **A chain from one link.** Model one chain link as a torus scaled flat. Use one Array modifier with an object offset (an Empty rotated 90 degrees on the chain's axis) to make a 20-link chain in which alternate links are rotated. Then do it from Python by adding the modifier with `ob.modifiers.new`.
3. **Measure the cost.** Change the Walker's bevel segments from 2 to 1 and to 3 in `walker_modifiers.py`. Record the total evaluated face count for each. At which setting would you ship it, and why?
4. **A vent with booleans.** Cut five rectangular vent slots into a panel with one Boolean modifier, using a cutter made of five boxes joined into one object. Apply it and clean up the n-gons. Compare the face count with the Array-based vents on the Walker's torso.
5. **Bevel weights in Python.** Write a script that gives the torso's four vertical corner edges a bevel weight of 1 and every other edge 0, by finding edges whose direction is nearly vertical, then switches the Bevel modifier's limit method to Weight. Use the `bevel_weight_edge` attribute.
