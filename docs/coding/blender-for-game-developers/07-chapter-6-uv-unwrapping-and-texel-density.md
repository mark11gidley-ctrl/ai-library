# Chapter 6: UV unwrapping and texel density


A texture is a flat image; a model is a 3D surface. **UV mapping** is the flat layout that says which part of the image goes on which face, named after the U and V axes of the image. Good UVs have few seams in visible places, little stretching, efficient use of the texture's space and an even **texel density**, meaning every part of the model gets roughly the same number of pixels per metre. This chapter unwraps the Walker and measures exactly that.

## 6.1 Seams and unwrapping

Imagine cutting a cardboard box along some of its edges so it unfolds flat. The cuts are **seams**. In Blender:

1. Tab into Edit Mode, edge select (2).
2. Select the edges to cut and press **Ctrl+E > Mark Seam**. Seams show in red.
3. Select all and press **U > Unwrap**. Each region bounded by seams becomes an **island** in the UV Editor.

The **UV Editing** workspace shows the 3D Viewport and the UV Editor side by side. In the UV Editor, G, R and S move, rotate and scale UVs, and **L** selects a whole island.

Where to put seams:

1. **Where the player will not look**: under arms, inside legs, on the back, along hard edges.
2. **Along hard edges** of hard-surface models, because the shading already changes there, so a texture discontinuity is hidden.
3. **Enough to avoid stretching**: a cylinder needs one seam along its length plus seams around both caps.

## 6.2 Other unwrap methods

| Method | Shortcut | Good for |
| --- | --- | --- |
| Unwrap (Angle Based or Conformal) | U > Unwrap | Organic shapes with hand-placed seams |
| Smart UV Project | U > Smart UV Project | Hard-surface models; cuts by angle automatically |
| Cube, Cylinder, Sphere Projection | U | Simple primitives |
| Project from View | U | Decals and flat panels seen from one side |
| Lightmap Pack | U | Unique, non-overlapping UVs for baked lighting |

**Smart UV Project** splits the mesh wherever the angle between faces exceeds a limit, then lays the islands out. For a hard-surface mech it gives clean results in one click, and its seams naturally fall on hard edges.

## 6.3 Stretching, scale and packing

Turn on **Overlays > Display Stretch** in the UV Editor. Blue means little distortion; red and yellow mean the texture will look smeared there. Fix stretching with more seams, or by relaxing the island (**UV > Minimize Stretch**).

Then make the islands the same scale with **UV > Average Islands Scale**, so a bolt on the foot gets as many pixels as a bolt on the torso, and pack them into the square with **UV > Pack Islands**. Packing has a **margin**: the gap between islands. Textures are filtered and mipmapped, so islands that touch bleed into each other at a distance. A margin of about 1% of the texture, plus the bake margin of chapter 8, prevents that.

Two packing tricks save space:

1. **Overlapping mirrored UVs**: if the left and right halves of a model can share texture, stack their islands on top of each other. Each half gets twice the pixels. The cost is that both halves show the same scratches, and baking needs care because two faces write to the same pixels.
2. **Scaling up what the player sees**: the face of a character or the cockpit of a mech can take more than its fair share, and the soles of the feet less.

## 6.4 Texel density

**Texel density** is texture pixels per metre of surface. It is what makes an asset look consistent next to its neighbours: a crate at 512 px/m beside a wall at 128 px/m looks sharp against blurry. Teams pick a target per platform and camera distance, such as 256 px/m for a top-down mobile game or 1,024 px/m for a first-person PC game.

For a set of faces, the density is:

$$
\text{density} = \sqrt{\frac{\text{UV area}}{\text{surface area}}} \times \text{texture size}
$$


UV area is a fraction of the unit square, surface area is in square metres, and texture size is in pixels. The square root is there because density is a length ratio and areas are squared lengths.

## 6.5 Running project: unwrap the Walker

By hand: select the Walker, Tab into Edit Mode, select all, **U > Smart UV Project** with an angle limit of 66 degrees, then **Average Islands Scale** and **Pack Islands** with a margin of 0.01. The script does the same and then measures the result per bone group:

```python
# file: walker_uv.py
"""Chapter 6: unwrap the Walker and measure texel density."""
import math
import bpy

TEXTURE_SIZE = 1024                      # the texture we plan to bake into

bpy.ops.wm.open_mainfile(filepath="walker_game.blend")
walker = bpy.data.objects["Walker"]
bpy.ops.object.select_all(action="DESELECT")
walker.select_set(True)
bpy.context.view_layer.objects.active = walker

# 1. Unwrap: Smart UV Project, equalise island scale, then pack.
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.0)
bpy.ops.uv.average_islands_scale()
bpy.ops.uv.pack_islands(margin=0.01, rotate=True)
bpy.ops.object.mode_set(mode="OBJECT")

# 2. Texel density = texture pixels per metre of surface.
def polygon_uv_area(poly, uv_layer):
    """Shoelace formula over the polygon's UV corners."""
    pts = [uv_layer.data[i].uv for i in poly.loop_indices]
    return abs(sum(pts[i].x * pts[i - 1].y - pts[i - 1].x * pts[i].y
                   for i in range(len(pts)))) / 2

me = walker.data
uv = me.uv_layers.active
group_names = {g.index: g.name for g in walker.vertex_groups}
per_part = {}                                     # part -> [3D area, UV area]
for poly in me.polygons:
    first_vertex = me.vertices[poly.vertices[0]]
    part = group_names[first_vertex.groups[0].group]
    acc = per_part.setdefault(part, [0.0, 0.0])
    acc[0] += poly.area
    acc[1] += polygon_uv_area(poly, uv)

def density(area3d, area_uv):
    return math.sqrt(area_uv / area3d) * TEXTURE_SIZE

total3d = sum(a for a, _ in per_part.values())
total_uv = sum(u for _, u in per_part.values())
for part, (a3, auv) in sorted(per_part.items()):
    print(f"{part:8s} {a3:6.3f} m2  {density(a3, auv):6.1f} px/m")
print(f"Surface {total3d:.3f} m2, UV space used {total_uv:.1%}, "
      f"average {density(total3d, total_uv):.1f} px/m at {TEXTURE_SIZE} px")
bpy.ops.wm.save_as_mainfile(filepath="walker_uv.blend")
```

Output:

```text
foot.L    0.231 m2   352.1 px/m
foot.R    0.231 m2   352.1 px/m
gun.L     0.362 m2   352.1 px/m
gun.R     0.362 m2   352.1 px/m
head      0.120 m2   352.1 px/m
pelvis    0.666 m2   352.1 px/m
shin.L    0.295 m2   352.1 px/m
shin.R    0.295 m2   352.1 px/m
thigh.L   0.352 m2   352.1 px/m
thigh.R   0.352 m2   352.1 px/m
torso     2.210 m2   352.1 px/m
Surface 5.477 m2, UV space used 64.8%, average 352.1 px/m at 1024 px
```

Every part has the same density, 352 px/m at 1,024 pixels, because Average Islands Scale equalised them. The islands fill about 65% of the square; the rest is margin and the gaps that packing irregular shapes always leaves. Exercise 2 asks what texture size a higher target density would need.

Three API details from the script are worth knowing:

1. UV coordinates are stored per **loop**, meaning per corner of each face, not per vertex. A vertex on a seam has several UV positions, one for each face around it. That is also why an engine's vertex count is higher than Blender's: each seam splits vertices.
2. `poly.loop_indices` gives the indices of a face's corners into `uv_layer.data`.
3. UV operators such as `smart_project` need Edit Mode and work on the selected faces, so the script switches mode with `mode_set` and selects all first.

## Exercises

1. **Manual seams.** Make a cylinder with 16 sides, mark seams by hand, and unwrap it so that the side is one rectangular island and each cap is a circle. Check the stretch display. Then unwrap the same cylinder with Smart UV Project and compare the number of islands.
2. **Pick a texture size.** The Walker has 5.477 m² of surface and its UVs use 64.8% of the square. Write a function that returns the smallest power-of-two texture size giving at least a target density, and print the answer for 256, 512 and 1,024 px/m.
3. **Mirrored UVs.** Change the chapter 5 script so the UVs are unwrapped before the Mirror modifier is applied, with the modifier's **Mirror U** option off. What happens to the right side's islands, what does that do to the texel density, and what would go wrong if you then baked ambient occlusion?
