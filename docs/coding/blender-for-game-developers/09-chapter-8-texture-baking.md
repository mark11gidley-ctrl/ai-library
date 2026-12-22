# Chapter 8: Texture baking


**Baking** renders information from the scene into an image through the model's UVs. You bake to turn procedural materials into textures, to capture ambient occlusion, and to transfer the fine detail of a high-poly model onto a low-poly game mesh as a normal map. Blender bakes with the Cycles render engine, from the **Render Properties > Bake** panel or from Python.

## 8.1 How baking works

For each pixel of the target image, Cycles finds where that pixel lands on the model through the UVs, evaluates the chosen information there, and writes it into the pixel. Three things must be set up first:

1. Render engine **Cycles**.
2. The mesh has a UV map with no overlapping islands, unless you mean them to overlap.
3. Every material on the mesh contains an **Image Texture node with the target image, and that node is active** (clicked last, outlined in white). The node does not need to be connected to anything. Cycles writes into the active image node of each material, which is the part beginners miss most often.

Baked images live in memory until you save them. **Image > Save As** in the Image Editor, or `image.save()` in Python. An unsaved bake is lost when you close Blender.

## 8.2 Bake types

| Type | What is written | Colour space | Use |
| --- | --- | --- | --- |
| Diffuse (Color only) | The base colour, no lighting | sRGB | Base colour texture from procedural nodes |
| Roughness | The roughness input | Non-Color | Roughness texture |
| Emit | The emission output | either | Any value you route into an Emission shader, such as metallic |
| Normal | Surface normal, tangent space | Non-Color | Normal maps, usually from a high-poly source |
| AO | Ambient occlusion | Non-Color | Contact shadows in creases |
| Combined | Full lit render | sRGB | Baked lighting for unlit or mobile games |

There is no Metallic bake type. The standard trick, which the project uses, is to plug whatever feeds Metallic into an Emission shader connected to the output, bake **Emit**, and put the material back.

## 8.3 High to low: normal maps

A **normal map** stores, in each pixel's red, green and blue, a direction that bends the low-poly surface's normal. The engine lights the flat low-poly face as if it had the bumps and bevels of the high-poly model. To bake one:

1. Make a **high-poly** version: subdivided, sculpted or with extra bevels, in the same place as the low-poly mesh.
2. Select the high-poly object, then Shift+click the low-poly to make it active.
3. In the Bake panel turn on **Selected to Active** and set **Extrusion** (or use a **Cage** object), which pushes the ray start points outward so they enclose the high-poly surface.
4. Bake type Normal, space Tangent.

Blender writes normal maps in the **OpenGL** convention, with green meaning up (+Y). glTF, Godot, Unity and three.js use the same convention. Unreal and some other tools use **DirectX** (−Y), and need the green channel inverted, which their importers can usually do for you.

The baked low-poly mesh should have the same triangulation in the engine as it had when baked, or the normals shift slightly along the triangle edges. Either triangulate before baking, or trust that your engine and Blender split quads the same way, which is usually but not always true.

## 8.4 Margins, padding and resolution

Set **Margin** to a few pixels. Cycles then smears the edge pixels of each island outward into the empty space around it, so that when the engine shrinks the texture for distance (mipmapping) the background colour does not bleed into the edges of the model. 8 pixels at 512 and 16 at 2,048 are sensible values.

Bake at the resolution you ship, or at double and downscale, which gives a cleaner result. Use powers of two: 512, 1,024, 2,048. GPUs compress and mipmap them most efficiently.

## 8.5 Running project: bake the Walker

The script bakes five maps at 512 × 512: base colour, roughness, metallic (through Emit), ambient occlusion, and a tangent-space normal map from a subdivided copy of the Walker. It then multiplies the AO into the base colour with NumPy, saves all five as PNG files, and rewires Walker_Paint to use them.

```python
# file: walker_bake.py
"""Chapter 8: bake the procedural paint, AO and a high-to-low normal map to images."""
import os
import numpy as np
import bpy

SIZE = 512
bpy.ops.wm.open_mainfile(filepath="walker_mat.blend")
scene = bpy.context.scene
scene.render.engine = "CYCLES"                  # baking is a Cycles feature
scene.cycles.device = "CPU"
scene.cycles.samples = 32
walker = bpy.data.objects["Walker"]
bpy.data.objects.remove(bpy.data.objects["Walker_LOD1"])
os.makedirs("textures", exist_ok=True)

def new_image(name, non_color):
    img = bpy.data.images.new(name, SIZE, SIZE, alpha=False, float_buffer=False)
    img.colorspace_settings.name = "Non-Color" if non_color else "sRGB"
    return img

def set_bake_target(img):
    """Cycles bakes into the *active* Image Texture node of every material."""
    for mat in walker.data.materials:
        nodes = mat.node_tree.nodes
        node = nodes.get("BakeTarget") or nodes.new("ShaderNodeTexImage")
        node.name = "BakeTarget"
        node.image = img
        nodes.active = node

def select_only(*objects):
    bpy.ops.object.select_all(action="DESELECT")
    for ob in objects:
        ob.select_set(True)
    bpy.context.view_layer.objects.active = objects[-1]

def save(img):
    img.filepath_raw = f"textures/{img.name}.png"
    img.file_format = "PNG"
    img.save()

def mean(img):
    px = np.empty(SIZE * SIZE * 4, dtype=np.float32)
    img.pixels.foreach_get(px)                  # fast bulk read
    return px.reshape(-1, 4)[:, :3].mean(axis=0)

select_only(walker)
bake = scene.render.bake
bake.margin = 8                                 # pixels of padding past each island

# 1. Base colour: the Diffuse pass with only its Color contribution.
base = new_image("Walker_BaseColor", non_color=False)
set_bake_target(base)
bpy.ops.object.bake(type="DIFFUSE", pass_filter={"COLOR"})

# 2. Roughness has its own bake type.
rough = new_image("Walker_Roughness", non_color=True)
set_bake_target(rough)
bpy.ops.object.bake(type="ROUGHNESS")

# 3. Metallic has none: wire it to Emission for a moment and bake EMIT.
metal = new_image("Walker_Metallic", non_color=True)
set_bake_target(metal)
paint = bpy.data.materials["Walker_Paint"]
bsdf = paint.node_tree.nodes["Principled BSDF"]
out = paint.node_tree.nodes["Material Output"]
emit = paint.node_tree.nodes.new("ShaderNodeEmission")
paint.node_tree.links.new(bsdf.inputs["Metallic"].links[0].from_socket, emit.inputs["Color"])
paint.node_tree.links.new(emit.outputs["Emission"], out.inputs["Surface"])
bpy.ops.object.bake(type="EMIT")
paint.node_tree.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
paint.node_tree.nodes.remove(emit)

# 4. Ambient occlusion, multiplied into the base colour with NumPy.
ao = new_image("Walker_AO", non_color=True)
set_bake_target(ao)
bpy.ops.object.bake(type="AO")
px_base = np.empty(SIZE * SIZE * 4, dtype=np.float32); base.pixels.foreach_get(px_base)
px_ao = np.empty_like(px_base); ao.pixels.foreach_get(px_ao)
px_base[0::4] *= px_ao[0::4]; px_base[1::4] *= px_ao[0::4]; px_base[2::4] *= px_ao[0::4]
base.pixels.foreach_set(px_base)

# 5. Normal map: a smoother high-poly copy projected onto the low-poly mesh.
high = walker.copy(); high.data = walker.data.copy(); high.name = "Walker_High"
scene.collection.objects.link(high)
sub = high.modifiers.new("Subdivision", "SUBSURF"); sub.levels = 2
normal = new_image("Walker_Normal", non_color=True)
set_bake_target(normal)
select_only(high, walker)                       # selected -> active (walker last)
bake.use_selected_to_active = True
bake.cage_extrusion = 0.02
bpy.ops.object.bake(type="NORMAL", normal_space="TANGENT")
bake.use_selected_to_active = False
bpy.data.objects.remove(high)

for img in (base, rough, metal, ao, normal):
    save(img)
    r, g, b = mean(img)
    size_kb = os.path.getsize(img.filepath_raw) / 1024
    print(f"{img.name:17s} mean RGB ({r:.2f}, {g:.2f}, {b:.2f})  {size_kb:6.1f} KB")

# 6. Rewire the paint material to the baked images (glTF exports these).
nt = paint.node_tree
for node in list(nt.nodes):
    if node.bl_idname not in {"ShaderNodeBsdfPrincipled", "ShaderNodeOutputMaterial"}:
        nt.nodes.remove(node)
def tex(img, x, y):
    node = nt.nodes.new("ShaderNodeTexImage"); node.image = img
    node.location = (x, y); return node
nt.links.new(tex(base, -500, 300).outputs["Color"], bsdf.inputs["Base Color"])
nt.links.new(tex(metal, -500, 0).outputs["Color"], bsdf.inputs["Metallic"])
nt.links.new(tex(rough, -500, -300).outputs["Color"], bsdf.inputs["Roughness"])
nmap = nt.nodes.new("ShaderNodeNormalMap"); nmap.location = (-200, -600)
nt.links.new(tex(normal, -500, -600).outputs["Color"], nmap.inputs["Color"])
nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
glass_nodes = bpy.data.materials["Walker_Glass"].node_tree.nodes
glass_nodes.remove(glass_nodes["BakeTarget"])
print("Paint inputs now textured:",
      sorted(s.name for s in bsdf.inputs if s.is_linked))
bpy.ops.wm.save_as_mainfile(filepath="walker_baked.blend")
```

Output:

```text
Walker_BaseColor  mean RGB (0.54, 0.35, 0.16)   246.1 KB
Walker_Roughness  mean RGB (0.59, 0.59, 0.59)    37.5 KB
Walker_Metallic   mean RGB (0.01, 0.02, 0.03)    38.1 KB
Walker_AO         mean RGB (0.63, 0.63, 0.63)   173.9 KB
Walker_Normal     mean RGB (0.50, 0.50, 0.95)   118.8 KB
Paint inputs now textured: ['Base Color', 'Metallic', 'Normal', 'Roughness']
```

<figure markdown="span">
  ![The baked base colour texture of the Walker (shown at 384 px). Each island is a face group from Smart UV Project; the dark areas are ambient occlusion where parts meet, multiplied in by the script.](images/blender/fig_basecolor.png){ loading=lazy }
  <figcaption>The baked base colour texture of the Walker (shown at 384 px). Each island is a face group from Smart UV Project; the dark areas are ambient occlusion where parts meet, multiplied in by the script.</figcaption>
</figure>

What to take from the script:

1. **`set_bake_target`** adds one Image Texture node named `BakeTarget` to every material and makes it active, which satisfies the rule in 8.1 for both materials at once.
2. **`pass_filter={"COLOR"}`** keeps only the colour contribution of the Diffuse pass, so no lighting is baked into the base colour.
3. **The Emit trick** wires whatever feeds Metallic into an Emission node, bakes, and restores the BSDF link.
4. **NumPy and `foreach_get`** read all 262,144 pixels of an image in one call. A Python loop over `image.pixels` would take hundreds of times longer. Pixels are stored as a flat list of floats in RGBA order, so `px[0::4]` is every red value.
5. **Selected to active** with a cage extrusion of 2 cm bakes the subdivided copy's rounded normals onto the game mesh. The mean of the normal map, (0.50, 0.50, 0.95), is the expected light blue of a tangent-space normal map: mostly straight out, with small deviations at the edges.
6. **The material is rewired** to the baked images, with metallic and roughness as Non-Color. The glTF exporter will pack metallic and roughness into one texture on export, as chapter 12 shows.

Multiplying AO into the base colour is a common mobile and web shortcut, because it costs no extra texture. For PC and console games, keep AO separate and export it through the glTF Material Output node or the engine's own AO slot, so that the engine's real-time lighting can combine it properly.

## 8.6 Troubleshooting bakes

| Problem | Cause | Fix |
| --- | --- | --- |
| "No active image found in material" | A material lacks an active Image Texture node | Add one to every material on the object |
| Black or empty bake | UVs missing, or object hidden from render | Check the UV map; enable the object for renders |
| Seams visible in the engine | Margin too small | Raise the bake margin; add UV island margin |
| Streaks or holes in a normal bake | Extrusion too small or too large | Adjust extrusion, or model a cage |
| Baked colours look washed out | Base colour image set to Non-Color, or data map set to sRGB | Fix the colour spaces |

## Exercises

1. **A packed ORM texture.** Many engines want ambient occlusion, roughness and metallic packed into one image's red, green and blue channels (an ORM map). Write NumPy code that reads `Walker_AO`, `Walker_Roughness` and `Walker_Metallic` and writes `Walker_ORM.png`. Which glTF texture would you plug it into, and which channels would glTF read?
2. **Bake lighting.** Bake a Combined pass of the Walker lit by the chapter 11 lights into a new image, then display it on an emission-only material. When is baked lighting worth doing for a game, and what does it cost?
3. **Resolution test.** Rerun the bake at 256, 512 and 1,024 pixels. Record the bake time and file sizes, and look at the base colour at each size in the viewport from 3 m away. Which would you ship for a web game, and why?
