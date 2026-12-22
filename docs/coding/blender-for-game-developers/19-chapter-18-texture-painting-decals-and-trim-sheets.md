# Chapter 18: Texture painting, decals and trim sheets


Baking turns procedural materials and sculpts into textures. Painting adds the hand-made story on top: a number on the hull, oil running from a joint, rust where rain collects. This chapter covers Blender's Texture Paint mode, the coordinate journey from a point on the model to a pixel in the texture, decals, vertex colours and **trim sheets**, the technique game environment artists use to texture large areas with one small texture.

## 18.1 Texture Paint mode

Open the **Texture Paint** workspace. The left is an Image Editor in Paint mode; the right a viewport in Texture Paint mode. Paint on either.

1. The object needs UVs and a material with an Image Texture node holding the image to paint, selected as the active node. If it has none, the **Texture Slots** panel in the Tool settings offers **+ > Base Color** to create one.
2. Choose a brush (**Draw**, **Soften**, **Smear**, **Clone**, **Fill**, **Mask**) and set colour, radius (F) and strength (Shift+F).
3. **Stroke** settings control spacing and smoothing; **Falloff** shapes the brush edge.
4. Turn on **Symmetry** in X for symmetric models.
5. Use a **Texture** in the brush to paint patterns, and set its mapping to **Stencil** to place an image over the view and paint through it: the way to put a logo or number on a model.
6. Save the image when you finish (**Image > Save**, or Alt+S in the Image Editor). Unsaved paint is lost when Blender closes, and the asterisk on the Image menu warns you.

**Projection painting** happens automatically in the viewport: you paint on the screen and Blender projects the paint onto the surface through the UVs. **Occlude** and **Backface Culling** in the brush's options stop paint going through to hidden faces.

## 18.2 From a point on the model to a pixel

Painting tools, decal systems and bullet-hole effects in engines all solve the same problem: given a point on the surface, which pixel of the texture is it? The answer takes three steps:

1. Find the **closest point on the mesh** and the face it lies on.
2. Find its **barycentric coordinates** in that face's triangle: how much of each corner it is made of.
3. Blend the corners' **UV coordinates** with the same weights, then multiply by the texture size.

The script does exactly that, then paints a white roundel with a red centre at the point on the Walker's torso side:

```python
# file: paint_decal.py
"""Chapter 18: find where a 3D point lands in the texture, then paint a decal there."""
import numpy as np
import bpy
from mathutils import Vector
from mathutils.geometry import barycentric_transform

bpy.ops.wm.open_mainfile(filepath="walker_baked.blend")
walker = bpy.data.objects["Walker"]
me = walker.data
uv = me.uv_layers.active.data

def uv_at(point):
    """Closest surface point -> its triangle -> barycentric blend of the corner UVs."""
    ok, loc, normal, index = walker.closest_point_on_mesh(point)
    poly = me.polygons[index]
    loops = list(poly.loop_indices)
    for i in range(1, len(loops) - 1):               # fan-split the face into triangles
        tri = (loops[0], loops[i], loops[i + 1])
        cos = [me.vertices[me.loops[l].vertex_index].co for l in tri]
        uvs = [uv[l].uv.to_3d() for l in tri]
        w = barycentric_transform(loc, *cos, *uvs)    # same weights, in UV space
        if all(-1e-4 <= c <= 1 + 1e-4 for c in (w.x, w.y)) or i == len(loops) - 2:
            return Vector((w.x, w.y)), loc
    return None, loc

# A target on the torso's left side panel, behind and above the gun mount.
target = Vector((0.36, 0.2, 1.48))
uv_point, surface = uv_at(target)
img = bpy.data.images["Walker_BaseColor"]
w, h = img.size
px = np.empty(w * h * 4, dtype=np.float32)
img.pixels.foreach_get(px)
px = px.reshape(h, w, 4)
cx, cy = uv_point.x * w, uv_point.y * h
yy, xx = np.mgrid[0:h, 0:w]
dist = np.hypot(xx - cx, yy - cy)
ring = (dist > 5) & (dist < 9)                       # a white roundel, 18 px across
dot = dist <= 3
px[ring, :3] = (0.95, 0.95, 0.95)
px[dot, :3] = (0.75, 0.05, 0.05)
img.pixels.foreach_set(px.ravel())
img.filepath_raw = "textures/Walker_BaseColor_decal.png"
img.save()
print("surface point", tuple(round(c, 3) for c in surface),
      "-> UV", tuple(round(c, 4) for c in uv_point), "-> pixel", (int(cx), int(cy)),
      f"| painted {int(ring.sum() + dot.sum())} pixels")
```

Output:

```text
surface point (0.35, 0.2, 1.48) -> UV (0.5529, 0.0401) -> pixel (283, 20) | painted 204 pixels
```

<figure markdown="span">
  ![The roundel painted by the script, on the torso's left side behind the gun mount. The script found the pixel for a 3D point through the closest face, its barycentric weights and its corner UVs.](images/blender/fig_decal.png){ loading=lazy }
  <figcaption>The roundel painted by the script, on the torso's left side behind the gun mount. The script found the pixel for a 3D point through the closest face, its barycentric weights and its corner UVs.</figcaption>
</figure>

`mathutils.geometry.barycentric_transform` does the barycentric blending: given a point in one triangle, it returns the matching point in another, here the triangle's UVs as 3D points with zero Z. Faces with more than three corners are split into a fan of triangles first.

## 18.3 Decals

A **decal** is a separate piece of geometry or a projected image that adds detail on top of a surface, so the base texture can stay generic and reusable. Two kinds are common:

1. **Mesh decals**: small planes floating a millimetre above the surface, with an alpha-masked texture of a number, a warning label or a crack. Shrinkwrap them to the surface (offset 0.001 m) and use alpha clip in the material. They are cheap and work in every engine.
2. **Projected decals** in the engine itself (Unity URP and HDRP Decal Projectors, Unreal Decal Actors, Godot's Decal node) project a texture onto whatever is underneath at run time, including blood and bullet holes.

Decal sheets put many decals in one texture, so all of an asset's decals share one material and one draw call.

## 18.4 Trim sheets

A **trim sheet** is a texture divided into horizontal strips, each a seamless, tiling surface: a painted panel, a hazard stripe, a row of bolts, a rubber seal. Instead of unwrapping every asset onto its own texture, you place each face's UVs onto the strip that suits it, stretched along U as far as you like because the strips tile horizontally. One 512 or 1,024 px trim sheet can texture a whole level's crates, walls, doors and machines at high texel density, and they all share one material.

The script paints a four-strip trim sheet with NumPy, builds a crate whose sides map to the panel strip, whose lid rim maps to the hazard strip and whose lid maps to the rubber strip, and adds a vertex-colour tint:

```python
# file: trim_sheet_crate.py
"""Chapter 18: paint a trim sheet with NumPy, map a crate onto it, tint with vertex colour."""
import json
import os
import struct
import numpy as np
import bmesh
import bpy

for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob)
W = H = 512
os.makedirs("textures", exist_ok=True)

# 1. The trim sheet: horizontal strips, each a reusable surface (V ranges below).
STRIPS = {                      # name: (v_min, v_max)
    "plate":   (0.00, 0.50),    # big painted panel
    "hazard":  (0.50, 0.625),   # yellow and black stripes
    "bolts":   (0.625, 0.75),   # a row of bolt heads
    "rubber":  (0.75, 1.00),    # dark rubber seal
}
y, x = np.mgrid[0:H, 0:W].astype(np.float32)
v, u = y / H, x / W
rgb = np.zeros((H, W, 3), np.float32)
rng = np.random.default_rng(7)
grain = rng.normal(0, 0.02, (H, W, 1)).astype(np.float32)
def band(name):
    lo, hi = STRIPS[name]
    return (v >= lo) & (v < hi)
rgb[band("plate")] = (0.20, 0.33, 0.25)                            # olive paint
edge = band("plate") & ((v % 0.5 < 0.012) | (v % 0.5 > 0.488))     # panel lines
rgb[edge] = (0.08, 0.10, 0.09)
stripes = ((u * 8 + v * 8) % 1.0) < 0.5
rgb[band("hazard") & stripes] = (0.85, 0.65, 0.05)
rgb[band("hazard") & ~stripes] = (0.05, 0.05, 0.05)
rgb[band("bolts")] = (0.30, 0.30, 0.32)
cx = (u * 16) % 1.0 - 0.5
cy = ((v - 0.625) / 0.125) - 0.5
rgb[band("bolts") & (cx ** 2 + cy ** 2 < 0.09)] = (0.65, 0.65, 0.68)
rgb[band("rubber")] = (0.06, 0.06, 0.06)
rgb = np.clip(rgb + grain, 0, 1)
img = bpy.data.images.new("TrimSheet", W, H)
img.pixels.foreach_set(np.concatenate([rgb, np.ones((H, W, 1), np.float32)], 2).ravel())
img.filepath_raw = "textures/TrimSheet.png"; img.file_format = "PNG"; img.save()

# 2. A crate whose faces take their UVs from strips: sides on the plate,
#    the top rim on the hazard strip. Same texture, any size of crate.
bm = bmesh.new()
bmesh.ops.create_cube(bm, size=1.0)
bmesh.ops.scale(bm, vec=(1.2, 0.8, 0.8), verts=bm.verts)
bmesh.ops.translate(bm, vec=(0, 0, 0.4), verts=bm.verts)
top = [f for f in bm.faces if f.normal.z > 0.9]
bmesh.ops.inset_region(bm, faces=top, thickness=0.08)               # rim around the lid
uv_layer = bm.loops.layers.uv.new("UVMap")
for f in bm.faces:
    n = f.normal
    if n.z > 0.9 and f not in top:                                   # rim faces
        strip, scale = "hazard", 1.0
    elif n.z > 0.9:                                                  # the lid itself
        strip, scale = "rubber", 1.0
    else:
        strip, scale = "plate", 1.0
    lo, hi = STRIPS[strip]
    # Planar projection along the face's dominant axis, U in metres.
    axis = max(range(3), key=lambda i: abs(n[i]))
    a, b = [i for i in range(3) if i != axis]
    for loop in f.loops:
        co = loop.vert.co
        s_coord = (co[a] + 1.0) / 2.0 * scale                        # wraps on U
        t_coord = (co[b] - min(l.vert.co[b] for l in f.loops)) / max(
            1e-6, max(l.vert.co[b] for l in f.loops) - min(l.vert.co[b] for l in f.loops))
        loop[uv_layer].uv = (s_coord, lo + (hi - lo) * t_coord)
me = bpy.data.meshes.new("Crate"); bm.to_mesh(me); bm.free()
crate = bpy.data.objects.new("Crate", me)
bpy.context.scene.collection.objects.link(crate)

# 3. A colour attribute ("vertex colours") tints the paint per vertex,
#    so one material gives many crate variants. Corner domain = per face corner.
col = me.color_attributes.new("Tint", "BYTE_COLOR", "CORNER")
for i, loop in enumerate(me.loops):
    z = me.vertices[loop.vertex_index].co.z
    col.data[i].color = (1.0, 1.0, 1.0, 1.0) if z > 0.2 else (0.7, 0.7, 0.7, 1.0)  # darker base
mat = bpy.data.materials.new("Trim")
nt = mat.node_tree
tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = img
attr = nt.nodes.new("ShaderNodeVertexColor"); attr.layer_name = "Tint"
mul = nt.nodes.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"
mul.inputs["Factor"].default_value = 1.0
nt.links.new(tex.outputs["Color"], mul.inputs["A"])
nt.links.new(attr.outputs["Color"], mul.inputs["B"])
nt.links.new(mul.outputs["Result"], nt.nodes["Principled BSDF"].inputs["Base Color"])
me.materials.append(mat)

# 4. Export and confirm the glTF carries both UVs and vertex colours.
bpy.ops.object.select_all(action="DESELECT"); crate.select_set(True)
os.makedirs("export", exist_ok=True)
bpy.ops.export_scene.gltf(filepath="export/crate.glb", export_format="GLB",
                          use_selection=True, export_vertex_color="ACTIVE")
with open("export/crate.glb", "rb") as f:
    f.read(12); n, _ = struct.unpack("<I4s", f.read(8)); gltf = json.loads(f.read(n))
attrs = sorted(gltf["meshes"][0]["primitives"][0]["attributes"])
print("TrimSheet.png", f"{W}x{H}", "strips:", ", ".join(STRIPS))
print("Crate:", len(me.polygons), "faces | glTF attributes:", attrs)
bpy.ops.wm.save_as_mainfile(filepath="crate.blend")
```

Output:

```text
TrimSheet.png 512x512 strips: plate, hazard, bolts, rubber
Crate: 10 faces | glTF attributes: ['COLOR_0', 'NORMAL', 'POSITION', 'TEXCOORD_0']
```

<figure markdown="span">
  ![The 512 px trim sheet the script painted: from the bottom, the olive panel strip (half the sheet), hazard stripes, bolt heads, and rubber.](images/blender/fig_trimsheet.png){ loading=lazy }
  <figcaption>The 512 px trim sheet the script painted: from the bottom, the olive panel strip (half the sheet), hazard stripes, bolt heads, and rubber.</figcaption>
</figure>

<figure markdown="span">
  ![The crate textured only from the trim sheet: panel strip on the sides, hazard stripes on the lid's rim, rubber on the lid, and a darker vertex-colour tint on the lower half.](images/blender/fig_crate.png){ loading=lazy }
  <figcaption>The crate textured only from the trim sheet: panel strip on the sides, hazard stripes on the lid's rim, rubber on the lid, and a darker vertex-colour tint on the lower half.</figcaption>
</figure>

How the UVs were made: each face is projected along its dominant axis, U comes from the face's horizontal position in metres (so the panel texture keeps the same scale on any size of crate) and V is squeezed into the strip's range. In the interface you would select faces, unwrap them with **Follow Active Quads** or **Project from View**, then scale and move their UVs vertically into the strip, often with the help of a trim-sheet add-on.

## 18.5 Vertex colours

A **colour attribute** (vertex colours) stores a colour per vertex or per face corner. It is free texture-wise and exports to glTF as the `COLOR_0` attribute, as the crate's export shows. Games use vertex colours for:

1. **Tinting** one material differently per asset or per region, as the crate does.
2. **Masks** that blend materials, such as moss on the tops of rocks, read in the engine's shader.
3. **Baked ambient occlusion** on low-end platforms, without a texture.
4. **Wind and animation data** for foliage shaders.

Paint them in **Vertex Paint** mode or set them from Python as the script does. Choose the **Face Corner** domain when neighbouring faces need different colours at the same vertex, and **Vertex** when colours should blend smoothly. The glTF exporter writes the active colour attribute when **Use Vertex Color** is set to Active in its Data options, as the script's `export_vertex_color="ACTIVE"` does.

## 18.6 Common painting mistakes

| Mistake | Symptom | Fix |
| --- | --- | --- |
| Forgetting to save the image | Paint gone after reopening | Image > Save; Image > Save All Images |
| Painting on overlapping UVs | Paint appears in two places | Unique UVs for painted assets |
| Painting at low texel density | Blurry strokes | Paint on a larger image, then downscale |
| Stencil distorts on curved surfaces | Logos stretched | Paint from a view facing the surface |
| Vertex colour not exported | Engine shows no tint | Enable vertex colour export; check the engine's shader reads it |

## Exercises

1. **A painted number.** In Texture Paint mode, load an image of the number "07" as a stencil brush texture and paint it on the Walker's torso front. Save the base colour image and re-export the `.glb`.
2. **Bullet holes.** Extend the decal script into a function `paint_hit(point, radius_px)` that darkens a small disc and lightens a ring around it, and call it for ten random points on the torso surface found with ray casts from random directions.
3. **A trim-sheet door.** Model a 1 × 2 m door with a frame, using only the trim sheet: the panel strip for the door, the bolt strip for the hinge side and the rubber strip for the frame. Keep the panel's texture scale the same as on the crate.
