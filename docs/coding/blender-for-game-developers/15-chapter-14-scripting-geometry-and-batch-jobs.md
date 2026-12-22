# Chapter 14: Scripting geometry and batch jobs


Scripts pay off most when they make many things, or do the same thing to many files. This chapter builds a seeded generator of armour plates with `bmesh`, the kind of procedural kit-bashing tool that fills a game's world with variety, and exports each variant to its own `.glb`. It then covers the patterns for batch-processing folders of assets.

## 14.1 bmesh in depth

Chapter 3 used `bmesh` to build boxes. Here are the parts you need for real generators:

| Need | bmesh |
| --- | --- |
| Start empty, or from a mesh | `bm = bmesh.new()`, `bm.from_mesh(mesh)` |
| In Edit Mode | `bmesh.from_edit_mesh(mesh)`, then `bmesh.update_edit_mesh(mesh)` |
| Primitives | `bmesh.ops.create_grid`, `create_cube`, `create_cone`, `create_circle`, `create_uvsphere` |
| Edit operations | `extrude_face_region`, `inset_individual`, `inset_region`, `bevel`, `subdivide_edges`, `bridge_loops` |
| Transform | `bmesh.ops.translate`, `rotate`, `scale`, or set `v.co` directly |
| Clean up | `remove_doubles`, `recalc_face_normals`, `triangulate`, `dissolve_limit` |
| Connectivity | `v.link_edges`, `v.link_faces`, `e.link_faces`, `f.verts`, `e.is_manifold`, `v.is_boundary` |
| Finish | `bm.to_mesh(mesh)`, then `bm.free()` |

Operators in `bmesh.ops` return dictionaries of the geometry they made, such as `result["faces"]` or `result["geom"]`, a mixed list of vertices, edges and faces. Filter it by type with `isinstance(g, bmesh.types.BMFace)`. Read each operator's return keys in the API documentation, because they differ.

One pitfall cost this chapter's script a rewrite. `extrude_face_region` replaces the faces you give it unless you pass `use_keep_orig=True`. The first version extruded a grid downward and then insetted the original top faces, which no longer existed, so no panels appeared. Keeping the originals as the bottom and extruding the copies upward fixed it.

## 14.2 Seeds and determinism

A procedural generator must be **deterministic**: the same seed always gives the same result. Then a level can store just the seed and rebuild the asset, a bug report can name the seed that broke, and your version control does not fill with near-identical meshes. In Python, give each generator its own `random.Random(seed)` instead of using the global `random` functions, which any other code can disturb.

## 14.3 Running project: a scrap armour kit

The generator makes a slab from a grid, raises random panels with insets, adds hexagonal bolts on the rim, triangulates any n-gons and returns an object. The main block exports five plates to `kit/` and checks determinism.

```python
# file: scrap_kit.py
"""Chapter 14: a seeded procedural generator for armour plates, batch-exported to .glb."""
import os
import random
import bmesh
import bpy
from mathutils import Vector

def reset():
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob)
    for me in list(bpy.data.meshes):
        bpy.data.meshes.remove(me)

def make_plate(seed, width=1.0, height=0.6, thickness=0.04):
    """A bolted armour plate with random raised panels. Same seed, same plate."""
    rng = random.Random(seed)
    bm = bmesh.new()
    # Base slab: a grid extruded upward; keep_orig keeps the grid as the bottom.
    cols, rows = rng.randint(3, 5), rng.randint(2, 3)
    bmesh.ops.create_grid(bm, x_segments=cols, y_segments=rows, size=0.5)
    bmesh.ops.scale(bm, vec=(width, height, 1), verts=bm.verts)
    ext = bmesh.ops.extrude_face_region(bm, geom=list(bm.faces), use_keep_orig=True)
    top = [g for g in ext["geom"] if isinstance(g, bmesh.types.BMFace)]
    up = [g for g in ext["geom"] if isinstance(g, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, vec=(0, 0, thickness), verts=up)
    # Raised panels: inset some top cells and lift them.
    for face in top:
        if rng.random() < 0.55:
            bmesh.ops.inset_individual(bm, faces=[face], thickness=rng.uniform(0.02, 0.05))
            bmesh.ops.translate(bm, vec=(0, 0, rng.uniform(0.01, 0.03)), verts=face.verts)
    # Bolts: tiny hexagonal cylinders near random points on the top rim.
    rim = [v.co.copy() for v in up
           if abs(abs(v.co.x) - width / 2) < 1e-6 or abs(abs(v.co.y) - height / 2) < 1e-6]
    for co in rng.sample(rim, k=min(6, len(rim))):
        bolt = bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=0.015,
                                     radius2=0.015, depth=0.02)
        target = Vector((co.x * 0.9, co.y * 0.85, thickness + 0.01))
        bmesh.ops.translate(bm, vec=target, verts=bolt["verts"])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    mesh = bpy.data.meshes.new(f"Plate_{seed:03d}")
    bm.to_mesh(mesh)
    bm.free()
    ob = bpy.data.objects.new(mesh.name, mesh)
    bpy.context.scene.collection.objects.link(ob)
    return ob

if __name__ == "__main__":
    reset()
    os.makedirs("kit", exist_ok=True)
    for seed in (1, 2, 3, 42, 99):
        plate = make_plate(seed)
        bpy.ops.object.select_all(action="DESELECT")
        plate.select_set(True)
        path = f"kit/{plate.name}.glb"
        bpy.ops.export_scene.gltf(filepath=path, export_format="GLB",
                                  use_selection=True, export_materials="NONE")
        tris = sum(len(p.vertices) - 2 for p in plate.data.polygons)
        print(f"{plate.name}: {len(plate.data.vertices):4d} verts, {tris:4d} tris, "
              f"{os.path.getsize(path) / 1024:5.1f} KB")

    # Determinism check: the same seed must give the same geometry.
    a, b = make_plate(42), make_plate(42)
    same = [v.co[:] for v in a.data.vertices] == [v.co[:] for v in b.data.vertices]
    print("Seed 42 twice gives identical plates:", same)
```

Output:

```text
Plate_001:  112 verts,  196 tris,  10.0 KB
Plate_002:  108 verts,  188 tris,   9.6 KB
Plate_003:  116 verts,  204 tris,  10.4 KB
Plate_042:  136 verts,  244 tris,  12.0 KB
Plate_099:  148 verts,  268 tris,  13.2 KB
Seed 42 twice gives identical plates: True
```

Each plate is a few hundred triangles and about 10 KB as a `.glb`. The grid size, the panels and the bolt positions all vary with the seed, and seed 42 built twice produced identical vertex lists, so the generator is deterministic.

The `if __name__ == "__main__":` guard means another script can load `make_plate` without running the export, which exercise 3 uses. Blender runs a script from the Text Editor or with `-P` with `__name__` set to `"__main__"`, so the guard does not get in the way.

## 14.4 Batch processing patterns

Three patterns cover most pipeline jobs:

1. **One Blender process per file.** A small shell or Python loop runs `blender -b file.blend -P job.py` for each file. Each run starts clean, a crash in one file does not stop the others, and the jobs parallelise across CPU cores. This is the most robust choice.
2. **One process, many files.** A script opens each file in turn with `bpy.ops.wm.open_mainfile` and processes it. Faster to start, but state can leak between files and one crash ends the run. Chapter 16's batch exporter uses this, with error handling per file.
3. **Libraries without opening files.** `bpy.data.libraries.load` reads data-blocks such as objects, materials or node groups out of another `.blend` file into the current one, without opening it. Use it to build a scene from a library of assets.

```python
with bpy.data.libraries.load("kit_library.blend", link=False) as (src, dst):
    dst.objects = [name for name in src.objects if name.startswith("Plate_")]
for ob in dst.objects:
    bpy.context.scene.collection.objects.link(ob)
```

`link=False` appends copies; `link=True` links them, so the library file stays the single source of truth and updates flow through.

## 14.5 Making it fast

| Slow | Fast |
| --- | --- |
| Operators in a loop | Data API and `bmesh.ops` |
| `for v in mesh.vertices: v.co = ...` on large meshes | `foreach_get` and `foreach_set` with NumPy arrays |
| Building a mesh face by face | `mesh.from_pydata(verts, edges, faces)` once |
| Linking thousands of single-user meshes | Sharing one mesh between objects, or Geometry Nodes instances |
| Updating the view layer after every change | One `view_layer.update()` at the end |

## Exercises

1. **More variety.** Add an optional `damage` parameter from 0 to 1 to `make_plate` that randomly removes some bolts and pushes some top vertices down by up to 1 cm. Keep it deterministic.
2. **A wall of plates.** Write a script that places 30 plates from seeds 1 to 30 on a 6 by 5 grid, each a linked duplicate where seeds repeat, and reports how many unique meshes the scene holds.
3. **A kit manifest.** Generate eight plates with seeds 100 to 107 and write `kit_manifest.json` listing each plate's name, seed, triangle count and width and height in metres. Load `make_plate` from `scrap_kit.py` with `runpy` instead of copying it.
