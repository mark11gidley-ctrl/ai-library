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
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.shade_smooth()            # smooth shading; normals fixed below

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

## Exercises

1. **Order matters.** Make a cube with a Mirror modifier (X axis) and a Bevel modifier. Render or screenshot it with the bevel above the mirror, then below it, with the cube's origin on one face so the mirror seam is visible. Explain the difference.
2. **A chain from one link.** Model one chain link as a torus scaled flat. Use one Array modifier with an object offset (an Empty rotated 90 degrees on the chain's axis) to make a 20-link chain in which alternate links are rotated. Then do it from Python by adding the modifier with `ob.modifiers.new`.
3. **Measure the cost.** Change the Walker's bevel segments from 2 to 1 and to 3 in `walker_modifiers.py`. Record the total evaluated face count for each. At which setting would you ship it, and why?
