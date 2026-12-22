# Chapter 19: Optimization and performance budgets


An asset can be correct and still be too expensive. Frame time is shared by everything on screen, and memory by everything loaded, so every asset has to fit a budget. This chapter measures the four costs a Blender asset carries into a game, geometry, draw calls, textures and animation, and shows how to cut each without visible loss.

## 19.1 What things cost

| Cost | Driven by | Measure in Blender | Typical fix |
| --- | --- | --- | --- |
| Vertex processing | GPU vertex count, bone influences | The 5.6 script; Statistics overlay | LODs, fewer seams and hard edges, fewer influences |
| Pixel processing | Screen coverage, shader complexity, overdraw | Not directly; engine profilers | Opaque over transparent; simpler materials |
| Draw calls | Objects × materials | Count material slots per object | Merge meshes and materials; atlases; instancing |
| Texture memory | Resolution, format, mipmaps | Image sizes; the 19.3 script | Smaller textures, GPU compression, sharing |
| Animation memory | Channels × keys | The 19.5 script | Optimise animation size, lower sampling |
| Download size (web) | All of the above in the file | File size | Draco or meshopt, KTX2 or WebP textures |

The engine's profiler is the final judge: Unity's Frame Debugger and Profiler, Unreal's `stat unit` and Insights, Godot's Monitors and Visual Profiler, and the browser's performance tools for three.js. Blender's job is to deliver assets that start within budget.

## 19.2 Levels of detail, properly

Chapter 5 made one LOD. A full chain, named the way engines expect:

```python
# file: lod_chain.py
"""Chapter 19: build an LOD chain, name it for engines, and measure each level."""
import os
import bpy

bpy.ops.wm.open_mainfile(filepath="walker_anim.blend")
walker = bpy.data.objects["Walker"]
rig = bpy.data.objects["WalkerRig"]
walker.name = "Walker_LOD0"                        # Unity groups _LOD0, _LOD1, ...

def tris(ob):
    deps = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(deps)
    me = ev.to_mesh()
    n = sum(len(p.vertices) - 2 for p in me.polygons)
    ev.to_mesh_clear()
    return n

levels = [walker]
for level, ratio in ((1, 0.5), (2, 0.25), (3, 0.1)):
    lod = walker.copy()
    lod.data = walker.data.copy()                  # keeps UVs, materials, vertex groups
    lod.name = f"Walker_LOD{level}"
    bpy.context.scene.collection.objects.link(lod)
    dec = lod.modifiers.new("Decimate", "DECIMATE")
    dec.ratio = ratio
    dec.use_collapse_triangulate = True
    # Decimate must run before the Armature modifier, or it would decimate the pose.
    lod.modifiers.move(len(lod.modifiers) - 1, 0)
    bpy.context.view_layer.objects.active = lod
    bpy.ops.object.modifier_apply(modifier="Decimate")
    levels.append(lod)

# Screen-size thresholds: switch when the object fills less than this share of the screen.
SCREEN = {0: 0.40, 1: 0.18, 2: 0.08, 3: 0.02}
os.makedirs("export", exist_ok=True)
for ob in levels:
    lv = int(ob.name[-1])
    print(f"{ob.name}: {tris(ob):5d} triangles, {len(ob.data.vertices):4d} vertices, "
          f"use above {SCREEN[lv]:.0%} of screen height")

bpy.ops.object.select_all(action="DESELECT")
for ob in levels + [rig]:
    ob.select_set(True)
bpy.ops.export_scene.fbx(filepath="export/walker_lods.fbx", use_selection=True,
                         apply_scale_options="FBX_SCALE_ALL", add_leaf_bones=False,
                         use_armature_deform_only=True, bake_anim=False)
print(f"walker_lods.fbx: {os.path.getsize('export/walker_lods.fbx') // 1024} KB, "
      f"{len(levels)} meshes sharing one skeleton")
```

Output:

```text
Walker_LOD0:  1920 triangles,  996 vertices, use above 40% of screen height
Walker_LOD1:   960 triangles,  516 vertices, use above 18% of screen height
Walker_LOD2:   480 triangles,  276 vertices, use above 8% of screen height
Walker_LOD3:   192 triangles,  132 vertices, use above 2% of screen height
walker_lods.fbx: 204 KB, 4 meshes sharing one skeleton
```

<figure markdown="span">
  ![The LOD chain side by side: LOD0 at 1,920 triangles, then 960, 480 and 192. At the distances each is used, the differences are invisible; up close, LOD3 has lost its rounded edges and its sensor has become a block.](images/blender/fig_lods.png){ loading=lazy }
  <figcaption>The LOD chain side by side: LOD0 at 1,920 triangles, then 960, 480 and 192. At the distances each is used, the differences are invisible; up close, LOD3 has lost its rounded edges and its sensor has become a block.</figcaption>
</figure>

Points to notice:

1. **Decimate before the Armature modifier.** The script moves the Decimate modifier to the top of each LOD's stack before applying it, so it reduces the rest mesh, not a posed one.
2. **Copies keep UVs, materials and vertex groups**, so every LOD shares the same textures and skeleton. The FBX contains four meshes and one skeleton.
3. **Screen-size thresholds** are a starting point: switch from LOD0 to LOD1 when the character fills less than about 40% of the screen's height, and so on. Unity's LOD Group, Unreal's LOD settings and Godot's automatic LOD all use screen size this way.
4. **Godot and Unreal can generate LODs on import** from LOD0 alone, often well enough for props. Hand-made or hand-checked LODs remain worth it for hero characters.

## 19.3 Texture memory

Texture memory surprises people because the file size on disk says little about the cost on the GPU:

```python
# file: texture_budget.py
"""Chapter 19: what textures really cost in GPU memory."""

def texture_mb(size, bytes_per_pixel, mipmaps=True):
    base = size * size * bytes_per_pixel
    return base * (4 / 3 if mipmaps else 1) / (1024 * 1024)   # a mip chain adds a third

FORMATS = {            # bytes per pixel on the GPU
    "RGBA8 (uncompressed)": 4.0,
    "BC7 / ASTC 4x4": 1.0,          # 16 bytes per 4x4 block
    "BC1 / ETC2 RGB": 0.5,          # 8 bytes per 4x4 block, no alpha
}
print(f"{'size':>5s} " + " ".join(f"{name:>22s}" for name in FORMATS))
for size in (512, 1024, 2048, 4096):
    print(f"{size:5d} " + " ".join(f"{texture_mb(size, bpp):19.2f} MB" for bpp in FORMATS.values()))

# The Walker ships three 512 px maps (base colour, packed metal-rough, normal).
walker = 3 * texture_mb(512, 4.0)
print(f"\nWalker, 3 maps at 512 px, uncompressed: {walker:.2f} MB; "
      f"BC7: {3 * texture_mb(512, 1.0):.2f} MB")
print(f"A crowd of 40 Walkers shares those textures: still {walker:.2f} MB, "
      f"not {40 * walker:.0f} MB")
```

Output:

```text
 size   RGBA8 (uncompressed)         BC7 / ASTC 4x4         BC1 / ETC2 RGB
  512                1.33 MB                0.33 MB                0.17 MB
 1024                5.33 MB                1.33 MB                0.67 MB
 2048               21.33 MB                5.33 MB                2.67 MB
 4096               85.33 MB               21.33 MB               10.67 MB
Walker, 3 maps at 512 px, uncompressed: 4.00 MB; BC7: 1.00 MB
A crowd of 40 Walkers shares those textures: still 4.00 MB, not 160 MB
```

A 4,096 px texture uncompressed costs 85 MB of GPU memory with mipmaps, more than a whole mobile game's texture budget. GPU compression formats cut that by four to eight times: **BC7** (desktop and consoles) and **ASTC** (mobile) keep good quality at one byte per pixel; **BC1** and **ETC2** halve that again for maps without alpha. Engines compress on import, so in Blender you choose the resolution and the engine chooses the format; for the web, KTX2 with Basis Universal carries GPU-compressed textures in the file.

Sharing matters most: forty Walkers on screen use the same three textures, so the texture memory does not grow with the crowd, only the per-instance data does.

## 19.4 Draw calls: merging and atlases

Every object-and-material combination is usually one draw call, and draw calls cost CPU time in most engines. Static props that are always seen together can be merged:

```python
# file: atlas_merge.py
"""Chapter 19: merge five kit plates into one object and one material: fewer draw calls."""
import os
import runpy
import bpy

kit = runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "scrap_kit.py"),
                     run_name="scrap_kit")
kit["reset"]()
plates = []
for i, seed in enumerate((1, 2, 3, 42, 99)):
    plate = kit["make_plate"](seed)
    plate.location.x = i * 1.2
    mat = bpy.data.materials.new(f"Plate_{seed}_Mat")          # one material each
    plate.data.materials.append(mat)
    plates.append(plate)

def draw_calls(objects):
    """Roughly one draw call per object per material slot that has faces."""
    return sum(len({p.material_index for p in ob.data.polygons}) for ob in objects)

print("before:", len(plates), "objects,", len(bpy.data.materials), "materials,",
      draw_calls(plates), "draw calls")

# Merge: one shared material (in a real kit, its texture is an atlas of all five).
shared = bpy.data.materials.new("Kit_Atlas")
for plate in plates:
    plate.data.materials.clear()
    plate.data.materials.append(shared)
bpy.ops.object.select_all(action="DESELECT")
for plate in plates:
    plate.select_set(True)
bpy.context.view_layer.objects.active = plates[0]
bpy.ops.object.join()
merged = bpy.context.active_object
merged.name = "Kit_Merged"
for mat in [m for m in bpy.data.materials if m.users == 0]:
    bpy.data.materials.remove(mat)
print("after: ", 1, "object, ", len(bpy.data.materials), "material, ",
      draw_calls([merged]), "draw call,", sum(len(p.vertices) - 2 for p in merged.data.polygons),
      "triangles")
```

Output:

```text
before: 5 objects, 5 materials, 5 draw calls
after:  1 object,  1 material,  1 draw call, 1100 triangles
```

Five plates with five materials were five draw calls; joined into one object with one material they are one. In a real kit, the shared material's texture is an **atlas**: the five plates' textures packed into one image, with each plate's UVs moved into its region. Bake each plate into its region of one image (chapter 8) or use the trim-sheet approach (chapter 18) from the start.

Merging has costs: a merged object is culled as a whole, so off-screen parts are still drawn, and it cannot be moved part by part. Merge things that are close together and static. For many copies of the same mesh, use **instancing** instead: linked duplicates in Blender export to glTF as one mesh referenced by many nodes, and the exporter's **GPU Instances** option writes the `EXT_mesh_gpu_instancing` extension for engines that support it.

## 19.5 Animation size

Sampled animation stores a key for every frame on every channel, including channels that never change, such as every bone's scale. The exporter can remove them:

```python
# file: anim_size.py
"""Chapter 19: how export settings change animation data size in a .glb."""
import json
import os
import struct
import bpy

bpy.ops.wm.open_mainfile(filepath="walker_anim.blend")
bpy.ops.object.select_all(action="DESELECT")
for name in ("Walker", "WalkerRig"):
    bpy.data.objects[name].select_set(True)

def animation_kb(path):
    """Bytes of the accessors that animation samplers read (times and values)."""
    with open(path, "rb") as f:
        f.read(12); n, _ = struct.unpack("<I4s", f.read(8)); g = json.loads(f.read(n))
    used = {a for anim in g["animations"] for s in anim["samplers"]
            for a in (s["input"], s["output"])}
    sizes = {"SCALAR": 1, "VEC3": 3, "VEC4": 4}
    total = sum(g["accessors"][a]["count"] * sizes[g["accessors"][a]["type"]] * 4 for a in used)
    channels = sum(len(anim["channels"]) for anim in g["animations"])
    return total / 1024, channels

CASES = {
    "every frame, all channels": dict(export_frame_step=1, export_optimize_animation_size=False),
    "every frame, optimised":    dict(export_frame_step=1, export_optimize_animation_size=True),
    "every 2nd frame, optimised": dict(export_frame_step=2, export_optimize_animation_size=True),
}
os.makedirs("export", exist_ok=True)
for label, opts in CASES.items():
    path = "export/anim_test.glb"
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True,
                              export_force_sampling=True, export_def_bones=True,
                              export_image_format="NONE", **opts)
    kb, channels = animation_kb(path)
    print(f"{label:28s} {channels:3d} channels, animation data {kb:5.1f} KB, "
          f"file {os.path.getsize(path) / 1024:6.1f} KB")
```

Output:

```text
every frame, all channels     66 channels, animation data  24.8 KB, file  140.5 KB
every frame, optimised        66 channels, animation data   8.5 KB, file  124.1 KB
every 2nd frame, optimised    66 channels, animation data   4.7 KB, file  120.6 KB
```

The **Optimize Animation Size** option (`export_optimize_animation_size`) removes keys that repeat the same value, cutting the Walker's animation data from 24.8 KB to 8.5 KB with no visible change. Exporting every second frame (`export_frame_step=2`) roughly halves it again; the engine interpolates between keys, so for a mechanical walk the loss is invisible, but fast motion such as a punch can lose its snap. The total file barely changes here because the textures dominate the Walker's file size, but for a character with fifty clips the animation can be most of the download.

## 19.6 An optimization checklist

1. Triangles and GPU vertices inside budget at LOD0; an LOD chain for anything seen at a distance.
2. One material per asset where possible; static clusters merged; repeated props instanced.
3. Texture resolution matched to texel density and screen size; data maps packed (ORM); textures shared across variants; tints by vertex colour.
4. No transparency where opaque or alpha clip will do.
5. Bone influences limited to four (two on low-end mobile); deforming bones only.
6. Animation optimised and sampled at the lowest rate that still reads well.
7. Web: mesh and texture compression applied after export, and the result tested.

## Exercises

1. **Per-LOD textures.** Distant LODs do not need full-resolution textures. Make a copy of the Walker's textures at 128 px for LOD3 and assign them to a duplicated material. Estimate the memory saved for a crowd of 100 Walkers if 80 of them are at LOD3 at any time, and explain why engines' mipmaps already give you most of this saving.
2. **Atlas bake.** Give each of the five merged plates its own UV region (a 2 × 3 grid of cells in UV space) and bake a different procedural colour into each region of one 1,024 px atlas. Check in Material Preview that each plate shows its own colour.
3. **Budget report.** Combine the audit, GPU-vertex, texture-memory and animation-size scripts into one report function that prints a one-page budget summary for any `.blend` file, and run it on the Walker.
