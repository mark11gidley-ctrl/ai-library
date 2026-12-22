# Chapter 17: Sculpting and retopology


Sculpting shapes a dense mesh like clay with brushes instead of moving vertices one at a time. It is how artists make organic shapes: rocks, creatures, faces, fabric folds and worn edges. A sculpt has hundreds of thousands or millions of polygons, far too many for a game, so the sculpt becomes the **high-poly source**: you build a light **game mesh** over it (retopology) and bake the sculpt's detail into normal maps. This chapter covers the brushes, the three ways Blender manages sculpt resolution, retopology, and a complete scripted boulder from sculpt to baked game mesh.

## 17.1 Sculpt Mode

Select a mesh and switch to **Sculpt Mode** (the mode menu, or the **Sculpting** workspace). The mouse or a pen tablet now paints changes onto the surface. The essential controls:

| Control | Shortcut | Notes |
| --- | --- | --- |
| Brush radius | F, then move the mouse | Or the header field |
| Brush strength | Shift+F | |
| Invert the brush | Hold Ctrl | Draw becomes carve, Inflate becomes deflate |
| Smooth | Hold Shift | Any brush becomes Smooth while held |
| Symmetry | X, Y, Z buttons in the header | Sculpt both sides at once |
| Mask | The Mask brush; Alt+M clears the mask | Protect areas from change |
| Face sets | Ctrl+W, then pick from the pie | Colour regions to hide, mask or isolate |
| Hide | H, Alt+H | Work on part of a dense mesh |

A pen tablet with pressure makes sculpting far easier: radius and strength can follow pressure (the pen icon beside each setting).

## 17.2 The brushes you need first

| Brush | What it does | Typical use |
| --- | --- | --- |
| Draw | Pushes the surface out along its normal | General building up |
| Clay Strips | Adds flat strips like layers of clay | Blocking forms, muscles, rock strata |
| Grab | Drags a whole region | Big shape changes |
| Smooth | Averages the surface | Removing lumps (also Shift with any brush) |
| Inflate | Swells along normals | Puffy shapes, rounding |
| Crease | Sharp valleys or ridges | Cracks, folds, wrinkles |
| Scrape and Flatten | Planes off bumps | Hard-surface planes on organic shapes, chipped stone |
| Pinch | Pulls vertices together | Sharpening an edge |
| Snake Hook | Pulls out long forms | Horns, tentacles, spikes |
| Mask | Paints a protective mask | Isolating areas |

Brushes are assets in Blender 4.3 and later: the brush menu shows the bundled **Essentials** library, and you can save your own brushes to an asset library and share them.

## 17.3 Resolution: Dyntopo, Multires and Remesh

A sculpt needs enough polygons where detail goes. Blender gives three ways to manage that:

| Method | How it works | Good for | Drawback |
| --- | --- | --- | --- |
| **Voxel remesh** (Ctrl+R in Sculpt Mode) | Rebuilds the whole mesh as even quads at a chosen voxel size | Blocking out freely, then refining | Loses UVs and detail smaller than the voxel |
| **Dynamic topology** (Dyntopo, Ctrl+D) | Adds and removes triangles under the brush as you sculpt | Free-form concept sculpting | Messy triangle topology; no UVs or multires |
| **Multiresolution** modifier | Subdivides a clean base mesh into levels; sculpt at any level | Detailing a mesh that already has good topology and UVs | You cannot change the base topology while detailing |

A common workflow combines them: block out with voxel remesh at a coarse size, refine forms at finer voxel sizes, then retopologise to a clean base, add a Multires modifier and sculpt the fine detail at the highest levels. The highest Multires level is the baking source; the base level, or a lower level, is the game mesh.

## 17.4 Retopology

**Retopology** means building a new, clean, low-poly mesh over the sculpt. Its goals are the game-mesh goals of chapter 5: the right triangle budget, polygons on the silhouette, clean loops where it deforms, and topology that unwraps well. The tools:

1. **Snapping to the surface.** Turn on snapping to **Face Project** with **Project Individual Elements**, then extrude and move vertices on a new mesh; every vertex lands on the sculpt's surface. The **Poly Build** tool in Edit Mode adds and connects faces with clicks.
2. **The Shrinkwrap modifier** pulls a mesh onto a target's surface. Model a rough cage, such as a low-subdivision sphere for a rock, add Shrinkwrap targeting the sculpt, and apply. Quick and robust for simple, closed shapes.
3. **QuadriFlow** (**Object Data > Remesh > QuadriFlow Remesh**) builds an all-quad mesh with a target face count automatically. It is excellent for organic props when it works, but it requires a manifold mesh with consistent normals, and it refuses some inputs with that error.
4. **Decimate** gives a quick triangle mesh at any ratio, good for distant LODs and background rocks.
5. Third-party retopology add-ons speed up manual work for characters.

## 17.5 Running project side quest: a scrap-field boulder

The Walker needs somewhere to walk. This script makes a boulder the way a sculptor would, then turns it into a game asset:

1. **Sculpt.** A dense icosphere is shaped by three layered displacements standing in for brushes: big lumps, Voronoi cracks pressed in, and fine grain. A real sculpt would use Clay Strips, Crease and a grain texture brush; the displacement makes the result reproducible.
2. **Voxel remesh** to even, watertight topology, as sculptors do between passes.
3. **Retopology** with a shrink-wrapped low-poly cage.
4. **UV unwrap and bake** the sculpt's detail into a normal map on the low poly, with a check for missed rays.

```python
# file: scrap_rock_sculpt.py
"""Chapter 17: a sculpt-style high-poly boulder, retopologised and baked to a game mesh."""
import os
import bpy

for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob)
scene = bpy.context.scene

def tris(ob):
    return sum(len(p.vertices) - 2 for p in ob.data.polygons)

def apply_all(ob):
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.convert(target="MESH")

# 1. "Sculpt" by layered displacement: big lumps, then cracks, then grain.
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=6, radius=0.6)
high = bpy.context.active_object
high.name = "Boulder_High"
high.scale = (1.3, 1.0, 0.8)
bpy.ops.object.transform_apply(scale=True)
for name, kind, size, strength in (("Lumps", "CLOUDS", 0.6, 0.25),
                                   ("Cracks", "VORONOI", 0.25, -0.06),
                                   ("Grain", "CLOUDS", 0.05, 0.015)):
    tex = bpy.data.textures.new(name, kind)
    if kind == "CLOUDS":
        tex.noise_scale = size
    else:
        tex.noise_scale = size
        tex.distance_metric = "DISTANCE"
    disp = high.modifiers.new(name, "DISPLACE")
    disp.texture = tex
    disp.strength = strength
    disp.texture_coords = "OBJECT"
apply_all(high)

# 2. Voxel remesh: even, watertight topology, as sculptors do between passes.
high.data.remesh_voxel_size = 0.02
bpy.ops.object.voxel_remesh()
print(f"High poly after voxel remesh:   {tris(high):5d} triangles")

# 3. Retopology: a simple low-poly cage, shrink-wrapped onto the sculpt.
#    (QuadriFlow, Object > Remesh > QuadriFlow, is the automatic alternative,
#    but it refused this displaced sculpt as "not manifold"; see the text.)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=0.6)
low = bpy.context.active_object
low.name = "Boulder_Low"
low.scale = (1.3, 1.0, 0.8)
bpy.ops.object.transform_apply(scale=True)
wrap = low.modifiers.new("Fit", "SHRINKWRAP")
wrap.target = high
wrap.wrap_method = "NEAREST_SURFACEPOINT"
wrap.offset = 0.004                       # sit just outside the sculpt
apply_all(low)
low.data.shade_smooth()
print(f"Low poly (shrink-wrapped cage): {tris(low):5d} triangles")
# 4. UVs, then bake the sculpt's detail into a normal map on the low poly.
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=0.02)
bpy.ops.object.mode_set(mode="OBJECT")
mat = bpy.data.materials.new("Boulder")
img = bpy.data.images.new("Boulder_Normal", 512, 512)
img.colorspace_settings.name = "Non-Color"
node = mat.node_tree.nodes.new("ShaderNodeTexImage")
node.image = img
mat.node_tree.nodes.active = node
low.data.materials.append(mat)
scene.render.engine = "CYCLES"
scene.cycles.samples = 1
scene.render.bake.use_selected_to_active = True
scene.render.bake.cage_extrusion = 0.12     # must reach past the deepest cracks
scene.render.bake.margin = 8
bpy.ops.object.select_all(action="DESELECT")
high.select_set(True); low.select_set(True)
bpy.context.view_layer.objects.active = low
bpy.ops.object.bake(type="NORMAL")
os.makedirs("textures", exist_ok=True)
# Texels a ray missed stay black (0, 0, 0); a good bake has almost none.
import numpy as np
px = np.empty(512 * 512 * 4, dtype=np.float32)
img.pixels.foreach_get(px)
rgb = px.reshape(-1, 4)[:, :3]
print(f"Black (missed) texels: {np.mean(rgb.sum(axis=1) < 0.05):.2%}")
img.filepath_raw = "textures/Boulder_Normal.png"
img.file_format = "PNG"
img.save()

# Use the map, so the low poly looks like the sculpt.
nmap = mat.node_tree.nodes.new("ShaderNodeNormalMap")
mat.node_tree.links.new(node.outputs["Color"], nmap.inputs["Color"])
mat.node_tree.links.new(nmap.outputs["Normal"], mat.node_tree.nodes["Principled BSDF"].inputs["Normal"])
mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.32, 0.30, 0.28, 1)
print(f"The game mesh has {tris(high) / tris(low):.0f} times fewer triangles; the map keeps the detail")
bpy.ops.wm.save_as_mainfile(filepath="boulder.blend")
```

Output:

```text
High poly after voxel remesh:   38288 triangles
Low poly (shrink-wrapped cage):   320 triangles
Black (missed) texels: 0.00%
The game mesh has 120 times fewer triangles; the map keeps the detail
```

<figure markdown="span">
  ![Left: the 38,288-triangle sculpt. Right: the 320-triangle game mesh wearing the baked normal map. The silhouette is simpler, but the lumps and cracks read almost the same under light.](images/blender/fig_boulder.png){ loading=lazy }
  <figcaption>Left: the 38,288-triangle sculpt. Right: the 320-triangle game mesh wearing the baked normal map. The silhouette is simpler, but the lumps and cracks read almost the same under light.</figcaption>
</figure>

Three points from this run:

1. **QuadriFlow refused the sculpt.** An earlier version used QuadriFlow for the retopology. It rejected the displaced, voxel-remeshed boulder with *"The mesh needs to be manifold and have face normals that point in a consistent direction"*, even after recalculating normals and although a check found no non-manifold edges and one connected piece. It works on many meshes, but it is fussy; the shrink-wrapped cage is the dependable fallback.
2. **Extrusion had to reach the cracks.** The cracks go deep below the low poly's surface. With a small cage extrusion, rays would start inside the sculpt and miss. At 0.12 m no texel was missed, which the script checks by counting black texels.
3. **The ratio.** The game mesh has 120 times fewer triangles. That is typical: sculpts are 100 to 1,000 times denser than the meshes that ship.

## 17.6 Common sculpting and retopology mistakes

| Mistake | Symptom | Fix |
| --- | --- | --- |
| Sculpting on unapplied scale | Brushes stretch or behave unevenly | Apply scale before sculpting |
| Detail smaller than the polygons | Brush strokes look jagged | Remesh finer, or add Multires levels |
| Retopo mesh floating off the surface | Bake shows waviness | Snap to faces; Shrinkwrap with a small offset |
| Retopo too dense where it does not show | Wasted budget | Spend polygons on the silhouette only |
| Baking with a cage that misses deep areas | Black spots or holes in the normal map | More extrusion, a cage object, or max ray distance |

## Exercises

1. **Brush practice.** Voxel-remesh a cube at 0.02 m and sculpt a stone with Clay Strips, Scrape and Crease in ten minutes. Then voxel-remesh it at 0.01 m and add grain with the Draw brush and a noise texture. Note the triangle count at each stage.
2. **Multires workflow.** Take the 320-triangle boulder, add a Multiresolution modifier, subdivide three times, and sculpt extra cracks at the highest level. Bake a normal map from the highest level to the base level using **Bake from Multires** in the Bake panel (Cycles).
3. **LODs for scenery.** Decimate the high-poly boulder to 1,000, 320 and 80 triangles and bake each from the sculpt. At what screen size does each still look right, and which would you use for a field of a hundred rocks?
