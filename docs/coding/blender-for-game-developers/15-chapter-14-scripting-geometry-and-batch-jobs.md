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

## 14.6 Fast meshes with foreach_set

`from_pydata` is convenient, but for large generated meshes you can allocate the arrays and fill them directly with NumPy. This builds a 129 × 129 terrain from a height function both ways:

```python
# file: heightmap_terrain.py
"""Chapter 14: build a 129 x 129 terrain from a height function, two ways."""
import time
import numpy as np
import bpy

N, SIZE = 129, 40.0                                   # vertices per side, metres
xs = np.linspace(-SIZE / 2, SIZE / 2, N, dtype=np.float32)
X, Y = np.meshgrid(xs, xs)
Z = (2.0 * np.sin(X / 6) * np.cos(Y / 7) + 0.6 * np.sin(X / 1.7 + Y / 2.3)).astype(np.float32)
# Quads: each cell (i, j) uses four neighbouring vertex indices.
idx = np.arange(N * N).reshape(N, N)
quads = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], axis=-1).reshape(-1, 4)

# Way 1: Python lists and from_pydata.
t = time.perf_counter()
verts = list(zip(X.ravel().tolist(), Y.ravel().tolist(), Z.ravel().tolist()))
me1 = bpy.data.meshes.new("Terrain_pydata")
me1.from_pydata(verts, [], quads.tolist())
t1 = time.perf_counter() - t

# Way 2: allocate, then fill every array with foreach_set.
t = time.perf_counter()
me2 = bpy.data.meshes.new("Terrain_foreach")
me2.vertices.add(N * N)
me2.loops.add(quads.size)
me2.polygons.add(len(quads))
me2.vertices.foreach_set("co", np.stack([X, Y, Z], axis=-1).ravel())
me2.loops.foreach_set("vertex_index", quads.ravel().astype(np.int32))
me2.polygons.foreach_set("loop_start", np.arange(0, quads.size, 4, dtype=np.int32))
me2.update(calc_edges=True)
me2.validate()
t2 = time.perf_counter() - t

for me, secs in ((me1, t1), (me2, t2)):
    ob = bpy.data.objects.new(me.name, me)
    bpy.context.scene.collection.objects.link(ob)
    print(f"{me.name:16s} {len(me.vertices)} verts, {len(me.polygons)} faces in {secs * 1000:6.1f} ms")
z = np.empty(N * N * 3, dtype=np.float32)
me2.vertices.foreach_get("co", z)
print("height range:", round(float(z[2::3].min()), 2), "to", round(float(z[2::3].max()), 2), "m")
```

Output:

```text
Terrain_pydata   16641 verts, 16384 faces in   39.7 ms
Terrain_foreach  16641 verts, 16384 faces in   16.2 ms
height range: -2.39 to 2.39 m
```

The `foreach_set` version is faster even at this size and the gap grows with the mesh, because it never builds Python tuples for each vertex. It needs care: you allocate vertices, loops and polygons, set each polygon's `loop_start` (its first corner), then call `update(calc_edges=True)` to build the edges and `validate()` to catch mistakes. In Blender 4.x and 5.x, polygon sizes are derived from the `loop_start` offsets, so you no longer set `loop_total`.

## 14.7 Building scenes from asset files

Section 14.4 showed `bpy.data.libraries.load` in brief. This script appends the Walker and its actions from `walker_anim.blend` into an empty scene without opening that file, then makes a squad of four that all share one mesh and one armature:

```python
# file: append_assets.py
"""Chapter 14: build a scene from another file's assets without opening it."""
import bpy

for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob)

# Peek at what the library file holds, then append the rig and mesh.
with bpy.data.libraries.load("walker_anim.blend", link=False) as (src, dst):
    print("library objects:", sorted(src.objects))
    print("library actions:", sorted(src.actions))
    dst.objects = ["WalkerRig", "Walker"]
    dst.actions = list(src.actions)                     # bring the clips along

squad = bpy.data.collections.new("Squad")
bpy.context.scene.collection.children.link(squad)
for ob in dst.objects:
    squad.objects.link(ob)
# Three more Walkers that share the first one's mesh and armature data.
rig, body = bpy.data.objects["WalkerRig"], bpy.data.objects["Walker"]
for i in range(1, 4):
    r2 = rig.copy(); b2 = body.copy()                  # copies share data by default
    r2.location.x = i * 1.5
    b2.parent = r2
    b2.modifiers["Armature"].object = r2
    squad.objects.link(r2); squad.objects.link(b2)
print("objects:", len(bpy.data.objects), "| meshes:", len(bpy.data.meshes),
      "| armatures:", len(bpy.data.armatures), "| actions:", sorted(a.name for a in bpy.data.actions))
bpy.ops.wm.save_as_mainfile(filepath="walker_squad.blend")
```

Output:

```text
library objects: ['Walker', 'WalkerRig']
library actions: ['Idle', 'Walk']
objects: 8 | meshes: 1 | armatures: 1 | actions: ['Idle', 'Walk']
```

Eight objects, one mesh, one armature: the copies share data, so the squad costs almost nothing extra in the file or in memory. The same pattern builds levels from a library of props, and with `link=True` instead of appending, edits to the library file flow into every level that uses it.

## Exercises

1. **More variety.** Add an optional `damage` parameter from 0 to 1 to `make_plate` that randomly removes some bolts and pushes some top vertices down by up to 1 cm. Keep it deterministic.
2. **A wall of plates.** Write a script that places 30 plates from seeds 1 to 30 on a 6 by 5 grid, each a linked duplicate where seeds repeat, and reports how many unique meshes the scene holds.
3. **A kit manifest.** Generate eight plates with seeds 100 to 107 and write `kit_manifest.json` listing each plate's name, seed, triangle count and width and height in metres. Load `make_plate` from `scrap_kit.py` with `runpy` instead of copying it.
4. **Terrain normals.** After building the terrain with `foreach_set`, shade it smooth and compute the steepest slope in degrees from the face normals with `foreach_get("normal", ...)`. Colour faces steeper than 30 degrees with a second material.
5. **Linked library.** Change the append script to link instead of append (`link=True`) and save the squad file. Then change the Walker's colour in the library file and reopen the squad file. What updated, and what can you no longer edit in the squad file?
