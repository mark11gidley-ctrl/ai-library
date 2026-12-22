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

## 6.6 Walkthrough: seams by hand on the torso

Smart UV Project is fine for the Walker, but you should be able to place seams yourself, because hand-placed seams give fewer, larger islands, which means fewer visible texture breaks and better packing.

1. Select the torso alone and **Tab** into Edit Mode, **2** for edge select.
2. **Alt+click** an edge of the loop that runs around the back of the torso, where the player rarely looks. Mark it: **Ctrl+E > Mark Seam**.
3. Mark the four edges around the window recess so the recess becomes its own island; it may get a different texture treatment.
4. Mark one vertical edge at a back corner so the sides can unfold into one strip.
5. Select all (**A**) and **U > Unwrap** with method **Angle Based**.
6. In the UV Editor, press **L** over each island to select it and arrange them; **Ctrl+P** packs them automatically.

Turn on **UV Sync Selection** (the arrows icon in the UV Editor header) when you want selecting in the UV Editor and the viewport to be the same selection.

## 6.7 Checking UVs with a checker texture

A **checker texture** shows distortion and density at a glance: squares should look square, all the same size, across the whole model. Blender can generate one (**Image > New**, Generated Type **UV Grid** or **Color Grid**), and the script below makes one in code, puts it on the Walker, and computes how big each square should look:

```python
# file: uv_checker.py
"""Chapter 6: generate a UV checker texture and put it on the Walker."""
import numpy as np
import bpy

SIZE, CELLS = 1024, 16
bpy.ops.wm.open_mainfile(filepath="walker_uv.blend")
walker = bpy.data.objects["Walker"]
bpy.data.objects.remove(bpy.data.objects["Walker_LOD1"])     # only LOD0 here

# A checker of light and dark squares, tinted by quadrant so rotation shows too.
y, x = np.mgrid[0:SIZE, 0:SIZE]
check = ((x // (SIZE // CELLS)) + (y // (SIZE // CELLS))) % 2
tint = np.zeros((SIZE, SIZE, 3), dtype=np.float32)
tint[(x < SIZE // 2) & (y < SIZE // 2)] = (0.9, 0.3, 0.3)     # bottom left: red
tint[(x >= SIZE // 2) & (y < SIZE // 2)] = (0.3, 0.8, 0.3)    # bottom right: green
tint[(x < SIZE // 2) & (y >= SIZE // 2)] = (0.3, 0.4, 0.9)    # top left: blue
tint[(x >= SIZE // 2) & (y >= SIZE // 2)] = (0.9, 0.8, 0.3)   # top right: yellow
rgb = tint * (0.45 + 0.55 * check[..., None])
pixels = np.concatenate([rgb, np.ones((SIZE, SIZE, 1), np.float32)], axis=2)
img = bpy.data.images.new("UV_Checker", SIZE, SIZE)
img.pixels.foreach_set(pixels.astype(np.float32).ravel())   # float32, not float64
img.filepath_raw = "textures/UV_Checker.png"
img.file_format = "PNG"
img.save()

mat = bpy.data.materials.new("Checker")
nodes, links = mat.node_tree.nodes, mat.node_tree.links
tex = nodes.new("ShaderNodeTexImage")
tex.image = img
tex.interpolation = "Closest"                    # crisp squares, no blur
links.new(tex.outputs["Color"], nodes["Principled BSDF"].inputs["Base Color"])
walker.data.materials.clear()
walker.data.materials.append(mat)
cell_cm = 100 * (SIZE / CELLS) / 352.1             # chapter 6 density: 352.1 px/m
print(f"UV_Checker.png {SIZE}x{SIZE}, {CELLS}x{CELLS} squares of {SIZE // CELLS} px")
print(f"At 352.1 px/m each square should look {cell_cm:.1f} cm wide everywhere on the Walker")
bpy.ops.wm.save_as_mainfile(filepath="walker_checker.blend")
```

Output:

```text
UV_Checker.png 1024x1024, 16x16 squares of 64 px
At 352.1 px/m each square should look 18.2 cm wide everywhere on the Walker
```

<figure markdown="span">
  ![The Walker with the generated checker texture. The squares are the same size on the torso, legs and guns because Average Islands Scale equalised the texel density. Each quarter of the texture has its own tint, so rotated or flipped islands are easy to spot.](images/blender/fig_uv_checker.png){ loading=lazy }
  <figcaption>The Walker with the generated checker texture. The squares are the same size on the torso, legs and guns because Average Islands Scale equalised the texel density. Each quarter of the texture has its own tint, so rotated or flipped islands are easy to spot.</figcaption>
</figure>

Read a checker render like this:

1. **Squares of different sizes** on different parts mean uneven texel density.
2. **Rectangles or diamonds** mean stretching.
3. **A sudden change of tint across a face** means an island boundary in a visible place.
4. **Mirror-image checker patterns** on the two legs here are expected: the legs were mirrored, so their islands are mirror images too.

The Image Texture node's **Interpolation** is set to Closest, which shows crisp squares instead of blurring them, so seams and stretching are easy to see.

## 6.8 More UV tools

| Tool | Where | Use |
| --- | --- | --- |
| Pin (P) and Live Unwrap | UV Editor; UV menu | Pin some UVs, then re-unwrap the rest around them |
| Straighten, Align (Shift+W) | UV menu | Line up a strip of UVs for tiling textures |
| Follow Active Quads | U menu | Unwrap a grid-like strip so it follows the active quad's shape; good for belts, pipes and trim |
| Rip (V) | UV Editor | Split UVs without marking a seam in 3D |
| Island margin and rotation | Pack Islands options | Tighter packing; rotation off for textures with a direction |
| UV Squares, UVPackmaster | Third-party add-ons | Faster or tighter packing for large projects |

## 6.9 Common UV mistakes

| Mistake | Symptom in the engine | Fix |
| --- | --- | --- |
| Overlapping islands not meant to overlap | Baked shadows appear in two places | Select > Select Overlap in the UV Editor; repack |
| Islands touching the edge of the square | Bleeding at a distance | Pack with a margin |
| Different texel density | Some parts blurry, some sharp | Average Islands Scale, or scale important parts up on purpose |
| Seams across a visible flat area | A line through the texture | Move seams to hard edges or hidden areas |
| Two UV maps, wrong one active | Textures scrambled | Object Data > UV Maps: check which is active for render (the camera icon) |

## Exercises

1. **Manual seams.** Make a cylinder with 16 sides, mark seams by hand, and unwrap it so that the side is one rectangular island and each cap is a circle. Check the stretch display. Then unwrap the same cylinder with Smart UV Project and compare the number of islands.
2. **Pick a texture size.** The Walker has 5.477 m² of surface and its UVs use 64.8% of the square. Write a function that returns the smallest power-of-two texture size giving at least a target density, and print the answer for 256, 512 and 1,024 px/m.
3. **Mirrored UVs.** Change the chapter 5 script so the UVs are unwrapped before the Mirror modifier is applied, with the modifier's **Mirror U** option off. What happens to the right side's islands, what does that do to the texel density, and what would go wrong if you then baked ambient occlusion?
4. **Checker inspection.** Apply the checker to a cylinder unwrapped with a single seam and Angle Based Unwrap, and to the same cylinder after Smart UV Project. Render both and list every difference you see on the checker.
5. **Follow Active Quads.** Model a 2 m long, 8-sided pipe with 20 segments along its length. Unwrap it with one seam and Follow Active Quads so it becomes one straight strip, and scale it so a tiling texture repeats every 0.5 m along the pipe.
