# Chapter 7: Materials and shader nodes


A **material** describes how a surface reacts to light. Blender builds materials from **shader nodes** wired together in the Shader Editor, and for game assets almost every material is one **Principled BSDF** node fed by textures. The Principled BSDF follows the same physically based rendering (PBR) model as glTF, Unity, Unreal and Godot, so a material that looks right in Blender looks close to right in the engine, as long as you stay inside what the engine understands.

## 7.1 PBR in one table

Physically based materials describe a surface with a few measurable quantities:

| Input | Range | Meaning | Typical values |
| --- | --- | --- | --- |
| Base Color | colour | The colour of diffuse reflection, or of the reflection itself for metals | Painted metal orange; steel mid-grey |
| Metallic | 0 or 1 | Metal or not. Values in between are only for transitions such as worn paint | Paint 0, bare steel 1 |
| Roughness | 0 to 1 | How blurred reflections are | Polished 0.1, worn paint 0.6, rubber 0.9 |
| Normal | vector | Fake small bumps from a normal map | From a baked map, chapter 8 |
| Emission | colour and strength | Light the surface gives off | Screens, lamps, glowing eyes |
| Alpha | 0 to 1 | Transparency | Glass, decals, foliage cards |

Two rules keep materials believable. Base colours of real non-metal surfaces are never pure black or pure white; stay roughly between 0.02 and 0.9. And metallic is a yes-or-no choice per pixel: a surface is metal or it is not, and grey metallic values belong only to the boundary between, such as a scratch through paint.

## 7.2 The Shader Editor

Open the **Shading** workspace. The lower half is the Shader Editor showing the active material's node tree. A new material starts with two nodes: Principled BSDF connected to **Material Output**. **Shift+A** adds nodes; drag from a socket to another to connect them. Socket colours tell you what flows: yellow for colours, grey for single numbers, blue-purple for vectors, green for shaders.

The node types you will use most:

| Node | Category | Use |
| --- | --- | --- |
| Image Texture | Texture | Read a texture; set colour space to Non-Color for data maps |
| Texture Coordinate | Input | UV, Object or Generated coordinates for procedural textures |
| Noise, Voronoi, Wave | Texture | Procedural patterns for wear, dirt, variation |
| Color Ramp | Converter | Remap a value to colours, or to a sharp mask |
| Mix (Color mode) | Utilities | Blend two colours by a factor |
| Map Range, Math | Converter | Remap and combine numbers |
| Normal Map | Vector | Turn a normal-map image into a normal for the BSDF |

The **Node Wrangler** add-on, bundled with Blender, adds shortcuts that save time: **Ctrl+T** on a BSDF adds texture coordinate, mapping and image nodes; **Ctrl+Shift+T** loads a whole set of PBR textures and wires them by their file names.

## 7.3 Colour spaces

Every image has a colour space. Images that hold colours, base colour and emission, are stored in **sRGB**. Images that hold data, roughness, metallic, ambient occlusion and normal maps, must be set to **Non-Color**, or Blender will apply a gamma curve to numbers that are not colours, and roughness 0.5 will behave like about 0.21. This is the most common texturing mistake, in Blender and in engines alike.

## 7.4 Procedural versus image textures

**Procedural textures** such as Noise are calculated from coordinates at render time. They have infinite resolution and no UVs, and you can change them with a slider, which makes them ideal for designing a look. But game engines and glTF do not run Blender's node trees. The glTF exporter understands Image Texture nodes plugged into the Principled BSDF, plus a few helper nodes, and nothing else.

The workflow most artists use, and this book's project follows, is:

1. Design the material procedurally in Blender (this chapter).
2. **Bake** it to image textures through the UVs (chapter 8).
3. Rewire the material to the baked images, which is what exports.

Dedicated texturing programs such as Substance 3D Painter, or free alternatives such as ArmorPaint, do the same job with painting and smart materials. Blender's Texture Paint workspace can paint directly on the model too.

## 7.5 Running project: scuffed paint and a glowing window

The Walker gets two materials. **Walker_Paint** is orange paint worn through to bare steel in patches: a Noise texture, sharpened by a Color Ramp into a mask, chooses between paint and steel for the colour, turns metallic on where the steel shows, and makes the steel smoother than the paint. **Walker_Glass** is a dark, smooth, slightly glowing glass for the cockpit window and the sensor lens.

```python
# file: walker_materials.py
"""Chapter 7: build PBR materials with shader nodes and assign them by face."""
import bpy

bpy.ops.wm.open_mainfile(filepath="walker_uv.blend")
walker = bpy.data.objects["Walker"]

def principled_material(name, base_color, metallic, roughness):
    mat = bpy.data.materials.new(name)
    bsdf = mat.node_tree.nodes["Principled BSDF"]       # created with the material
    bsdf.inputs["Base Color"].default_value = (*base_color, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    return mat, bsdf

# 1. Scuffed paint: noise decides where orange paint has worn to bare metal.
paint, bsdf = principled_material("Walker_Paint", (0.80, 0.30, 0.05), 0.0, 0.5)
nodes, links = paint.node_tree.nodes, paint.node_tree.links
coords = nodes.new("ShaderNodeTexCoord")
noise = nodes.new("ShaderNodeTexNoise")
noise.inputs["Scale"].default_value = 10.0
noise.inputs["Detail"].default_value = 8.0
wear = nodes.new("ShaderNodeValToRGB")                  # the Color Ramp node
wear.color_ramp.elements[0].position = 0.30             # below: bare metal
wear.color_ramp.elements[1].position = 0.36             # above: paint
color_mix = nodes.new("ShaderNodeMix")
color_mix.data_type = "RGBA"
color_mix.inputs["A"].default_value = (0.35, 0.35, 0.37, 1.0)    # steel
color_mix.inputs["B"].default_value = (0.80, 0.30, 0.05, 1.0)    # paint
metal = nodes.new("ShaderNodeMath"); metal.operation = "SUBTRACT"
metal.inputs[0].default_value = 1.0                     # metallic = 1 - mask
links.new(coords.outputs["Object"], noise.inputs["Vector"])
links.new(noise.outputs["Fac"], wear.inputs["Fac"])
links.new(wear.outputs["Color"], color_mix.inputs["Factor"])
links.new(color_mix.outputs["Result"], bsdf.inputs["Base Color"])
links.new(wear.outputs["Color"], metal.inputs[1])
links.new(metal.outputs["Value"], bsdf.inputs["Metallic"])
rough = nodes.new("ShaderNodeMapRange")                 # metal 0.3, paint 0.65
rough.inputs["To Min"].default_value = 0.30
rough.inputs["To Max"].default_value = 0.65
links.new(wear.outputs["Color"], rough.inputs["Value"])
links.new(rough.outputs["Result"], bsdf.inputs["Roughness"])
for i, n in enumerate((coords, noise, wear, color_mix, metal, rough)):
    n.location = (-900 + i * 180, 300 - (i % 2) * 220)   # tidy layout

# 2. Glowing glass for the cockpit window and the sensor lens.
glass, gbsdf = principled_material("Walker_Glass", (0.02, 0.05, 0.08), 0.0, 0.05)
gbsdf.inputs["Emission Color"].default_value = (0.1, 0.8, 1.0, 1.0)
gbsdf.inputs["Emission Strength"].default_value = 0.6

walker.data.materials.clear()
walker.data.materials.append(paint)                     # slot 0
walker.data.materials.append(glass)                     # slot 1

# 3. Assign glass to front-facing faces of the window recess and the lens.
groups = {g.index: g.name for g in walker.vertex_groups}
for poly in walker.data.polygons:
    part = groups[walker.data.vertices[poly.vertices[0]].groups[0].group]
    facing_front = poly.normal.y < -0.99
    window = part == "torso" and -0.27 < poly.center.y < -0.25 and abs(poly.center.x) < 0.25
    lens = part == "head" and poly.center.y < -0.31
    poly.material_index = 1 if facing_front and (window or lens) else 0

for slot_index, slot in enumerate(walker.material_slots):
    n = sum(1 for p in walker.data.polygons if p.material_index == slot_index)
    print(f"slot {slot_index}: {slot.material.name:13s} {n:4d} faces")
print("Paint nodes:", ", ".join(sorted(n.bl_idname for n in nodes)))
bpy.ops.wm.save_as_mainfile(filepath="walker_mat.blend")
```

Output:

```text
slot 0: Walker_Paint   930 faces
slot 1: Walker_Glass     2 faces
Paint nodes: ShaderNodeBsdfPrincipled, ShaderNodeMapRange, ShaderNodeMath, ShaderNodeMix, ShaderNodeOutputMaterial, ShaderNodeTexCoord, ShaderNodeTexNoise, ShaderNodeValToRGB
```

Points to notice in the script:

1. A material created with `bpy.data.materials.new` already has a node tree with a Principled BSDF and a Material Output, so the script looks the BSDF up by name. Before Blender 5.0 you had to set `material.use_nodes = True` first; that property now always reads True and setting it does nothing.
2. Inputs are found by name, such as `bsdf.inputs["Base Color"]`, which survives Blender versions better than numeric indices.
3. The Color Ramp's two stops are close together (0.30 and 0.36), which makes a sharp-edged mask: paint is either there or chipped away, not faded.
4. Faces are assigned to material slots by `polygon.material_index`. The script finds the window and lens faces by their normal and position, which is the same idea as `face_facing` in chapter 3. In the interface you would select those faces in Edit Mode, choose the slot and click **Assign**.

Two materials means two draw calls in most engines. For a hero asset that is fine. For a crowd of fifty mechs you would put the glass on the same material and drive the glow with an emission texture, so each mech costs one draw call.

## 7.6 Materials and glTF

The glTF exporter reads these parts of a material:

| Blender | glTF |
| --- | --- |
| Base Color input, constant or Image Texture | `baseColorFactor`, `baseColorTexture` |
| Metallic and Roughness, constants or Image Textures | `metallicFactor`, `roughnessFactor`, one packed `metallicRoughnessTexture` |
| Normal Map node with an Image Texture | `normalTexture`, with the node's strength as its scale |
| Emission colour and strength | `emissiveFactor`, `emissiveTexture`, and the `KHR_materials_emissive_strength` extension above 1.0 |
| Alpha | alpha mode Blend or Mask |
| Ambient occlusion via the **glTF Material Output** node group | `occlusionTexture` |

Anything else, including Noise, Color Ramp and Math nodes, is ignored or exported as a constant. That is why the next chapter bakes.

## 7.7 Reference values for common materials

These approximate values give believable starting points. Colours are linear base colour as you would type them into the Principled BSDF; roughness and metallic are what you would bake or paint.

| Material | Base colour (linear RGB) | Metallic | Roughness |
| --- | --- | --- | --- |
| Charcoal, very dark rubber | 0.02 to 0.04 | 0 | 0.8 to 0.95 |
| Concrete | 0.2 to 0.35 | 0 | 0.8 to 0.95 |
| Painted metal, satin | Paint colour | 0 | 0.4 to 0.6 |
| Plastic, glossy | Plastic colour | 0 | 0.1 to 0.3 |
| Wood, unfinished | (0.25, 0.15, 0.08) | 0 | 0.6 to 0.8 |
| Snow, white paper | 0.8 to 0.9 | 0 | 0.7 to 0.9 |
| Steel, brushed | (0.56, 0.57, 0.58) | 1 | 0.3 to 0.5 |
| Aluminium | (0.91, 0.92, 0.92) | 1 | 0.2 to 0.4 |
| Copper | (0.95, 0.64, 0.54) | 1 | 0.2 to 0.4 |
| Gold | (1.0, 0.77, 0.34) | 1 | 0.1 to 0.3 |
| Rust | (0.25, 0.08, 0.03) | 0 | 0.85 to 0.95 |

For metals, the base colour *is* the reflection colour, which is why metals are bright. A dark grey metal reads as a dark, dirty metal, not as a dark non-metal. If you want a dark material that is not shiny, make it non-metallic with high roughness.

## 7.8 Transparency and glass in game engines

Transparent surfaces are expensive and fiddly in real time, so engines offer three modes, which glTF records as the material's alpha mode:

| Mode | How it works | Use | Cost |
| --- | --- | --- | --- |
| Opaque | Ignore alpha | Everything solid | Cheapest |
| Alpha clip (Mask) | Each pixel is fully visible or fully hidden at a threshold | Foliage cards, fences, chain-link, decals with hard edges | Cheap, sorts correctly |
| Alpha blend | Pixels mix with what is behind | Glass, smoke, holograms | Costly; sorting problems where transparent surfaces overlap |

In Blender, the glTF exporter decides the mode from how alpha reaches the Principled BSDF: a straight connection gives Blend, and a **Math > Round** or **Greater Than** node before the Alpha input gives Mask. The Walker's glass is opaque with a dark base colour, a low roughness and emission, which reads as glass at game distances at no transparency cost. Use real transparency only where the player must see through.

## 7.9 Reusing materials with node groups

When several materials share a setup, such as the paint-wear mask, put it in a **node group**: select the nodes and press **Ctrl+G**. The group appears as one node with the inputs and outputs you expose, and every material using it updates when you edit the group. **Tab** enters and leaves a group. Node groups can be appended from another file and marked as assets for the Asset Browser, so a studio can keep a library of standard surfaces.

## 7.10 Common material mistakes

| Mistake | Symptom | Fix |
| --- | --- | --- |
| Data maps left as sRGB | Roughness and normals look wrong | Set Non-Color |
| Normal map plugged straight into Normal | Strange lighting | Put a Normal Map node between |
| Metallic in between 0 and 1 everywhere | Plasticky, unrealistic metal | Use 0 or 1, with greys only at transitions |
| Pure black or white base colour | Dead, unrealistic surface | Stay within about 0.02 to 0.9 |
| Procedural nodes expected in the engine | Material exports as a flat colour | Bake to textures (chapter 8) |
| Many materials on one asset | Many draw calls | Merge materials; use one texture set |

## Exercises

1. **Rust instead of paint.** Copy Walker_Paint and change it to rusty iron: a Voronoi or Noise mask for rust patches, rust colour around (0.25, 0.08, 0.03), rust roughness 0.9 and non-metallic, iron roughness 0.45 and metallic.
2. **Read a node tree.** Write a function that prints a material's node tree as a list of links in the form `Noise Texture.Fac -> Color Ramp.Fac`. Run it on Walker_Paint. How would you use it to compare two materials in a code review?
3. **Colour-space bug hunt.** Load any image into an Image Texture node twice, once as sRGB and once as Non-Color, and plug each into Roughness on two spheres. Render both and explain the difference you see. Then write a script that warns about every image plugged into Roughness, Metallic or a Normal Map node whose colour space is not Non-Color.
4. **Real-world values.** Make three spheres with materials for gold, rubber and concrete using the reference table. Render them under one area light and check that the gold reflects coloured highlights while the rubber does not.
5. **A wear node group.** Turn the Noise, Color Ramp and Map Range part of Walker_Paint into a node group named `Wear Mask` with inputs Scale and Amount and outputs Mask and Roughness. Use it in a second material for a different colour of mech.
