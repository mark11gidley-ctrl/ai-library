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

## Exercises

1. **Your own audit.** Add two checks to `audit()`: the number of faces with an area below 1 square millimetre (degenerate faces), and the number of materials. Run it on the Walker and on a fresh UV sphere.
2. **Triangulate the caps.** Write a script that opens `walker_game.blend`, triangulates only faces with more than four vertices using `bmesh.ops.triangulate` with the BEAUTY method, and prints the n-gon and triangle counts before and after. Why does the triangle count not change?
3. **Planar LOD.** Replace the Collapse decimation in the script with the Planar mode (`decimate_type = "DISSOLVE"`) at an angle limit of 5 degrees. Compare the triangle counts and describe where each method removes geometry.
