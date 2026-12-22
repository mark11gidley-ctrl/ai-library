# Chapter 5: Game-ready meshes


A mesh is game-ready when an engine can draw it fast, light it correctly and animate it without surprises. That comes down to a short list of checkable facts: a triangle count inside the budget, transforms applied, no holes or stray vertices, sensible normals, one object per skinned character, and lower-detail versions for distance. This chapter turns the Walker's detailed parts into one mesh that passes those checks, and writes the checks as a script you can run on any asset.

## 5.1 Budgets

A **triangle budget** is the number of triangles an asset may use. Budgets come from the platform and how many copies will be on screen. These are typical starting points in 2026, not rules:

| Asset | Mobile and web | Console and PC |
| --- | --- | --- |
| Small prop (crate, barrel) | 100 to 500 | 500 to 2,000 |
| Background character or enemy | 1,000 to 5,000 | 5,000 to 30,000 |
| Hero character | 5,000 to 15,000 | 30,000 to 100,000 or more |
| Vehicle | 2,000 to 10,000 | 20,000 to 100,000 |

Count triangles, not faces. A quad is two triangles and an n-gon with *n* sides is *n* − 2. Turn on **Overlays > Statistics** in the viewport to see the counts for the scene and the selection.

Triangles are only one cost. Each material on a mesh usually costs one **draw call**, a separate instruction to the GPU, so a character with one material is cheaper than the same triangles split across six. Texture memory, bone count and the number of vertices after splitting for UV seams and hard edges also count. The rest of this chapter keeps all of those low.

## 5.2 One object, rigid weights

The Walker is a mech made of rigid parts. A shin does not bend; it rotates at the knee. For that kind of model the simplest skinning is **rigid weighting**: every vertex of a part belongs entirely to one bone. It is cheap, it never smears, and it is exactly how many games skin robots, vehicles and armour.

We want one object in the end, because one skinned mesh with one armature is one draw call per material and one thing for the engine to manage. The steps:

1. In each part, make a **vertex group** named after the bone that will move it, holding all its vertices at weight 1.0. For `.L` parts also make an empty `.R` group so the Mirror modifier fills it.
2. Apply all modifiers (**Object > Convert > Mesh** does every object's whole stack at once).
3. Select all the parts, with the pelvis active, and **Ctrl+J** to join them.
4. Put the origin at the world origin, between the feet on the floor, and apply all transforms.

Vertex groups survive joining, so the single mesh still knows which vertices belong to which part. Chapter 9 adds bones with the same names and the armature deforms the mesh with no weight painting at all.

## 5.3 The audit

Before exporting anything, check it. These are the checks worth automating:

| Check | Why it matters |
| --- | --- |
| Triangle count | Against the budget |
| N-gons | They triangulate unpredictably in engines and on curves |
| Non-manifold edges | Holes or internal faces; break baking, physics and some engines' shadow volumes |
| Loose vertices | Invisible junk that still costs memory |
| Scale applied | Unapplied scale breaks skinning and physics in many engines |
| Dimensions | Catches a model built in centimetres by mistake |
| One group per vertex | For rigid skinning, every vertex must move with exactly one bone |

The script below does the joining and the audit, then makes a second, decimated level of detail:

```python
# file: walker_game_ready.py
"""Chapter 5: turn the modifier-rich parts into one game-ready mesh and audit it."""
import bmesh
import bpy

bpy.ops.wm.open_mainfile(filepath="walker_mod.blend")

# 1. Rigid skinning prep: every vertex of a part belongs 100% to one bone name.
BONE_FOR_PART = {"Pelvis": "pelvis", "Torso": "torso", "Vents": "torso", "Head": "head",
                 "Thigh.L": "thigh.L", "Shin.L": "shin.L", "Foot.L": "foot.L", "Gun.L": "gun.L"}
for part, bone in BONE_FOR_PART.items():
    ob = bpy.data.objects[part]
    group = ob.vertex_groups.new(name=bone)
    group.add(range(len(ob.data.vertices)), 1.0, "REPLACE")
    if bone.endswith(".L"):                      # the Mirror modifier needs the
        ob.vertex_groups.new(name=bone[:-2] + ".R")  # .R group to exist to fill it

# 2. Apply every modifier, then join all parts into one object.
parts = [bpy.data.objects[name] for name in BONE_FOR_PART]
bpy.ops.object.select_all(action="DESELECT")
for ob in parts:
    ob.select_set(True)
bpy.context.view_layer.objects.active = bpy.data.objects["Pelvis"]
bpy.ops.object.convert(target="MESH")            # bakes the modifier stacks
bpy.ops.object.join()
walker = bpy.context.active_object
walker.name = walker.data.name = "Walker"

# 3. Origin between the feet at floor level; transforms applied (scale 1).
bpy.context.scene.cursor.location = (0, 0, 0)
bpy.ops.object.origin_set(type="ORIGIN_CURSOR")
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
bpy.data.objects.remove(bpy.data.objects["Mirror_Origin"])

def audit(ob):
    me = ob.data
    bm = bmesh.new(); bm.from_mesh(me)
    report = {
        "vertices": len(me.vertices),
        "triangles": sum(len(p.vertices) - 2 for p in me.polygons),
        "ngons (>4 sides)": sum(1 for p in me.polygons if len(p.vertices) > 4),
        "non-manifold edges": sum(1 for e in bm.edges if not e.is_manifold),
        "loose vertices": sum(1 for v in bm.verts if not v.link_edges),
        "scale applied": tuple(ob.scale) == (1.0, 1.0, 1.0),
        "height (m)": round(ob.dimensions.z, 3),
    }
    bm.free()
    return report

for key, value in audit(walker).items():
    print(f"{key:20s} {value}")

# 4. Each vertex must sit in exactly one bone group (rigid weights).
counts = {g.name: 0 for g in walker.vertex_groups}
unweighted = 0
for v in walker.data.vertices:
    if len(v.groups) != 1:
        unweighted += 1
    for g in v.groups:
        counts[walker.vertex_groups[g.group].name] += 1
print("bone groups:", ", ".join(f"{k}={n}" for k, n in sorted(counts.items())))
print("vertices not in exactly one group:", unweighted)

# 5. LOD1: a decimated copy at roughly half the triangles.
lod1 = walker.copy(); lod1.data = walker.data.copy(); lod1.name = "Walker_LOD1"
bpy.context.scene.collection.objects.link(lod1)
dec = lod1.modifiers.new("Decimate", "DECIMATE")
dec.ratio = 0.5
bpy.ops.object.select_all(action="DESELECT")
lod1.select_set(True); bpy.context.view_layer.objects.active = lod1
bpy.ops.object.modifier_apply(modifier="Decimate")
lod1.location.x = 1.5                            # stand it beside LOD0
print("LOD1 triangles:", audit(lod1)["triangles"])

bpy.ops.wm.save_as_mainfile(filepath="walker_game.blend")
```

Output:

```text
vertices             996
triangles            1920
ngons (>4 sides)     10
non-manifold edges   0
loose vertices       0
scale applied        True
height (m)           1.71
bone groups: foot.L=84, foot.R=84, gun.L=160, gun.R=160, head=72, pelvis=56, shin.L=68, shin.R=68, thigh.L=56, thigh.R=56, torso=132
vertices not in exactly one group: 0
LOD1 triangles: 960
```

The Walker passes: 1,920 triangles, which is a fine budget for a game enemy on any platform, no holes, no loose vertices, scale 1, 1.71 m tall, and every vertex in exactly one bone group. The mirror filled the `.R` groups with the same counts as the `.L` ones. The 10 n-gons are the flat 12-sided caps of the cylinders. Flat caps triangulate safely, so we leave them; exercise 2 shows how to triangulate them yourself if your engine or baking workflow needs the triangulation fixed in advance.

The audit uses `bmesh` for the manifold check because `bmesh` knows how many faces meet at each edge. An edge is **manifold** when exactly two faces share it. One face means a hole's border; three or more means faces sticking through each other.

## 5.4 Levels of detail

A **level of detail** (LOD) is a simpler version of the mesh that the engine swaps in when the object is far away. A common chain is LOD0 at full detail, LOD1 at about 50%, LOD2 at 25%, and sometimes a flat card (an **impostor**) for the far distance.

The **Decimate** modifier is the fast way to make LODs. Its **Collapse** mode merges edges until the ratio is reached; **Un-Subdivide** reverses subdivision on grid-like meshes; **Planar** dissolves faces that are nearly flat, which is ideal for hard-surface objects because it removes detail where it shows least. Decimated meshes need checking: watch the silhouette, and keep the UVs and vertex groups intact by decimating after unwrapping and weighting.

Name LODs so the engine can find them. Unity's FBX importer groups children named `_LOD0`, `_LOD1` into an LOD Group, and Godot can generate LODs on import itself. If your engine generates LODs, you may not need to make them in Blender at all.

## 5.5 Collision meshes

Physics engines want simple convex shapes, not the render mesh. Model collision shapes as separate, very low-poly objects: boxes for the torso and feet, capsules for the legs. Engines recognise naming conventions: Unreal looks for meshes prefixed `UCX_` when importing FBX, and Godot turns objects whose names end in `-col` or `-convcolonly` into collision shapes on glTF import. Check your engine's documentation for its exact suffixes before you rely on them.

## 5.6 Why the engine counts more vertices

Blender's vertex count is not what the GPU draws. A GPU vertex carries a position, a normal and a UV coordinate together, so wherever the same position needs two different normals (a hard edge) or two different UVs (a seam), the engine must store two vertices. The script counts this exactly for the Walker:

```python
# file: engine_vertex_count.py
"""Chapter 5: why the engine's vertex count is higher than Blender's."""
import bpy

def gpu_vertex_count(me, use_normals=True, use_uvs=True):
    """A GPU vertex is a unique combination of position, normal and UV per corner."""
    uv = me.uv_layers.active.data if (use_uvs and me.uv_layers.active) else None
    normals = me.corner_normals                   # per-corner normals after smoothing
    seen = set()
    for loop in me.loops:
        key = (loop.vertex_index,
               tuple(round(c, 4) for c in normals[loop.index].vector) if use_normals else None,
               tuple(round(c, 5) for c in uv[loop.index].uv) if uv else None)
        seen.add(key)
    return len(seen)

bpy.ops.wm.open_mainfile(filepath="walker_uv.blend")
me = bpy.data.objects["Walker"].data
print("Blender vertices (positions only):", len(me.vertices))
print("+ split where normals differ:     ", gpu_vertex_count(me, use_uvs=False))
print("+ split where UVs differ:         ", gpu_vertex_count(me, use_normals=False))
print("GPU vertices (both splits):       ", gpu_vertex_count(me))
print("Corners (the upper limit):        ", len(me.loops))
```

Output:

```text
Blender vertices (positions only): 996
+ split where normals differ:      1076
+ split where UVs differ:          1680
GPU vertices (both splits):        1680
Corners (the upper limit):         3784
```

The 996 Blender vertices become 1,680 on the GPU. Hard edges alone add 80 vertices; UV seams add 684. The corner count, 3,784, is the worst case, reached when nothing is shared. Two practical lessons follow:

1. **Put seams on hard edges.** A seam on a hard edge costs nothing extra, because that edge is split for its normals anyway. Smart UV Project does this naturally, which is why the combined count equals the UV-split count here.
2. **Watch for flat shading.** A mesh whose GPU count equals its corner count is fully flat-shaded or has split normals everywhere. That is how this check caught the shading bug described in chapter 4.

When a budget says "5,000 vertices", ask whether it means Blender vertices or engine vertices. Engines report the second.

## 5.7 Collision shapes

Physics engines want convex shapes with few faces, never the render mesh. Unreal, Godot and Unity all accept convex hulls, and convex shapes are far faster to test against than arbitrary meshes. The script wraps each of the Walker's parts in a convex hull and simplifies each to about 24 triangles:

```python
# file: collision_hulls.py
"""Chapter 5: simple convex collision shapes, named for engine import."""
import bmesh
import bpy

bpy.ops.wm.open_mainfile(filepath="walker_game.blend")
walker = bpy.data.objects["Walker"]
groups = {g.index: g.name for g in walker.vertex_groups}

# Gather the vertex positions of each bone's part...
points = {}
for v in walker.data.vertices:
    points.setdefault(groups[v.groups[0].group], []).append(v.co.copy())

# ...and wrap each part in a convex hull: the cheapest shape physics engines accept.
total = 0
for part, cos in sorted(points.items()):
    bm = bmesh.new()
    verts = [bm.verts.new(co) for co in cos]
    hull = bmesh.ops.convex_hull(bm, input=verts)
    junk = {v for v in hull["geom_interior"] + hull["geom_unused"] if isinstance(v, bmesh.types.BMVert)}
    bmesh.ops.delete(bm, geom=list(junk), context="VERTS")      # points inside the hull
    bmesh.ops.triangulate(bm, faces=bm.faces)
    me = bpy.data.meshes.new(f"{part}-col")
    bm.to_mesh(me)
    bm.free()
    col = bpy.data.objects.new(f"{part}-col", me)   # Godot: "-col" suffix = collision
    col.display_type = "WIRE"
    bpy.context.scene.collection.objects.link(col)
    raw = len(me.polygons)
    # The bevels make the raw hull detailed; physics wants about 20-30 triangles.
    dec = col.modifiers.new("Simplify", "DECIMATE")
    dec.ratio = min(1.0, 24 / raw)
    bpy.context.view_layer.objects.active = col
    bpy.ops.object.modifier_apply(modifier="Simplify")
    total += len(col.data.polygons)
    print(f"{col.name:13s} hull {raw:3d} -> {len(col.data.polygons):3d} triangles")
print(f"All hulls: {total} triangles, against {sum(len(p.vertices) - 2 for p in walker.data.polygons)} "
      "in the render mesh")
bpy.ops.wm.save_as_mainfile(filepath="walker_collision.blend")
```

Output:

```text
foot.L-col    hull 120 ->  24 triangles
foot.R-col    hull 120 ->  24 triangles
gun.L-col     hull 248 ->  24 triangles
gun.R-col     hull 248 ->  24 triangles
head-col      hull 140 ->  24 triangles
pelvis-col    hull 108 ->  24 triangles
shin.L-col    hull 132 ->  24 triangles
shin.R-col    hull 132 ->  24 triangles
thigh.L-col   hull 108 ->  24 triangles
thigh.R-col   hull 108 ->  24 triangles
torso-col     hull 108 ->  24 triangles
All hulls: 264 triangles, against 1920 in the render mesh
```

Eleven hulls of 24 triangles cost 264 triangles in total, a seventh of the render mesh, and each is convex, which physics needs. The raw hulls had 108 to 248 triangles because they followed every bevel; physics does not need bevels. Name them for your engine: the `-col` suffix makes Godot create a collision shape on glTF import, and Unreal's FBX importer looks for meshes named `UCX_` plus the render mesh's name. Unity usually builds colliders in the editor instead, with Mesh Collider set to Convex.

For a moving, animated character, engines normally use a single capsule for movement and parent simple shapes (boxes, capsules) to bones for hit detection. The per-part hulls here suit a ragdoll or a mech whose parts can be shot off.

## 5.8 A game-ready checklist with reasons

| Check | Why | How |
| --- | --- | --- |
| Scale 1, rotation 0 | Engines and skinning expect clean transforms | Ctrl+A > All Transforms |
| Origin placed for gameplay | The engine pivots and places the asset there | Set Origin |
| Units in metres, real size | Physics, lighting and level design are in metres | Measure against a 1.8 m reference |
| Triangles within budget | Frame rate | Overlays > Statistics |
| GPU vertices reasonable | Memory and vertex shader cost | The script in 5.6 |
| No n-gons on curved or deforming faces | Unpredictable triangulation | Select > Select All by Trait > Faces by Sides |
| Manifold, no loose geometry | Baking, physics, shadows | Select All by Trait > Non Manifold, Loose Geometry |
| Normals outward and consistent | Back-face culling, lighting | Face Orientation overlay; Shift+N |
| One material where possible | Draw calls | Material slots |
| Collision shapes named | Physics | Engine naming rules |

## Exercises

1. **Your own audit.** Add two checks to `audit()`: the number of faces with an area below 1 square millimetre (degenerate faces), and the number of materials. Run it on the Walker and on a fresh UV sphere.
2. **Triangulate the caps.** Write a script that opens `walker_game.blend`, triangulates only faces with more than four vertices using `bmesh.ops.triangulate` with the BEAUTY method, and prints the n-gon and triangle counts before and after. Why does the triangle count not change?
3. **Planar LOD.** Replace the Collapse decimation in the script with the Planar mode (`decimate_type = "DISSOLVE"`) at an angle limit of 5 degrees. Compare the triangle counts and describe where each method removes geometry.
4. **Count GPU vertices.** Run the 5.6 script on a UV sphere with 32 segments, first flat-shaded and then smooth-shaded, both after a Smart UV Project. Explain each number.
5. **Box colliders.** Replace the convex hulls with oriented bounding boxes: for each part, the eight corners of its bounding box (`ob.bound_box` after separating the part, or the min and max of its vertex coordinates). Compare the triangle count and describe a case where a box is a worse fit than a hull.
