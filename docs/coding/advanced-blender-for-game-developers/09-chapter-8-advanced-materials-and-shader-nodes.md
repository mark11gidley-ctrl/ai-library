# Chapter 8: Advanced materials and shader nodes


Book one's chapter 7 built two materials for the Walker by hand: scuffed paint and glowing glass. A real level needs dozens of surfaces that look related without looking identical: painted barrels in three faction colors, bare rusted plates, grimy pipes, clean coolant tanks. Building each from scratch is slow and makes them drift apart. Studios solve this with a **material library**: a small set of node groups with clean interfaces (a metal layer, a paint layer, a rust layer, a mask from edge wear) that every material is assembled from. Change the rust group once and every rusty surface in the game updates.

This chapter builds that library for the Scrapyard Outpost and then deals with the hard part: getting it into an engine. Procedural nodes do not export. The glTF exporter understands one Principled BSDF fed by image textures and a handful of extensions, and each engine has its own material model. So the chapter ends with baking the procedural layers into a texture set, measuring what changes, and a concept table that maps Blender's inputs to Unity URP, Unreal Engine and Godot.

## 8.1 Layers are data, not shaders

There are two ways to stack paint over metal in Blender. One mixes two complete shaders with a **Mix Shader** node. The other mixes the *inputs* (color, roughness, metallic) and feeds one Principled BSDF. For games the second is the only one worth learning:

| | Mix Shader (two BSDFs) | Mixed inputs (one BSDF) |
| --- | --- | --- |
| Render cost in Cycles | Both BSDFs are evaluated where the mask is between 0 and 1 | One BSDF everywhere |
| Bakes to a texture set | Only approximately: there is no single roughness where two lobes blend | Exactly: each channel is one number per texel |
| Exports to glTF | No; the exporter looks for one Principled BSDF | Yes, once baked |
| Matches an engine shader | No; game shaders have one lighting model per pixel | Yes, it is how layered game materials work |

A layer in this chapter is therefore a node group that outputs three sockets, **Color**, **Roughness** and **Metallic**, and a mix group blends two such triples by a mask. This is the same idea as layer stacks in texturing tools: every layer contributes channels, masks decide where, and one shading model lights the result.

## 8.2 Running project: the scrap-metal library

The library has eight groups, all prefixed `SCR` so they sort together and are easy to find in **Add > Group**:

| Group | Inputs | Outputs | Role |
| --- | --- | --- | --- |
| SCR Grain | Scale | Value | A tileable grayscale texture, box-projected in object space; the shared breakup for every mask |
| SCR Layer Metal | Tint, Roughness, Grain | Color, Roughness, Metallic | Bare steel with streaky roughness |
| SCR Layer Paint | Color, Roughness, Grain | Color, Roughness, Metallic | Paint; also reused as the dirt layer with a dark color |
| SCR Layer Rust | Scale, Grain | Color, Roughness, Metallic | Two-tone rust from noise, rough, non-metallic |
| SCR Mix Layer | Mask, Base ×3, Top ×3 | Color, Roughness, Metallic | Top over base, channel by channel |
| SCR Mask Edge | Wear, Grain, Amount, Contrast | Mask | Worn edges from a `wear` attribute |
| SCR Mask Height | Bottom, Top, Grain | Mask | Dirt rising from the ground, in meters of object Z |
| SCR Mask Cavity | Grain, Amount | Mask | Rust in occluded areas, from an Ambient Occlusion node |

A material is then a short chain: metal, paint over it (masked by one minus edge wear), rust over that (masked by cavities), dirt over everything (masked by height times a painted `Grime` color attribute), and one Principled BSDF. Four variants differ only in four numbers: paint color, wear amount, rust amount and dirt amount.

```python
# file: ch08_library.py
"""Chapter 8: a procedural scrap-metal material library built from node groups.

Layers (metal, paint, rust, dirt) are data, not shaders: each group outputs
Color, Roughness and Metallic, layers are mixed by masks, and one Principled
BSDF sits at the end. Masks come from a 'wear' point attribute, a 'Grime'
color attribute, object height and ambient occlusion. Four variants are
applied to a barrel and a crate, rendered, and saved to work/ch08_library.blend.
"""
import math
import os
import time
import numpy as np
import bpy
import bmesh
from mathutils import Matrix, Vector, noise
import adv_common as C

C.reset()
os.makedirs(C.work("textures"), exist_ok=True)

# ---- a tileable grain texture: filtered white noise, periodic by construction (FFT)
rng = np.random.default_rng(8)
f = np.fft.fftfreq(512)
k = np.sqrt(f[:, None] ** 2 + f[None, :] ** 2); k[0, 0] = 1
grain = np.real(np.fft.ifft2(np.fft.fft2(rng.standard_normal((512, 512))) / k ** 1.1))
grain = (grain - grain.min()) / np.ptp(grain)
img = bpy.data.images.new("SCR_grain", 512, 512)
img.pixels.foreach_set(np.dstack([grain] * 3 + [np.ones_like(grain)]).astype(np.float32).ravel())
img.filepath_raw = C.work("textures/SCR_grain.png"); img.file_format = 'PNG'; img.save()
img.colorspace_settings.name = "Non-Color"
print(f"Grain texture: 512 px, tiles seamlessly (edge diff {abs(grain[0] - grain[-1]).mean():.3f} "
      f"vs interior {abs(grain[100] - grain[101]).mean():.3f})")


# ---- node group helpers
def group(name, inputs, outputs):
    g = bpy.data.node_groups.new(name, "ShaderNodeTree")
    for nm, kind, default, lo, hi in inputs:
        s = g.interface.new_socket(nm, in_out='INPUT', socket_type=kind)
        if default is not None:
            s.default_value = default
        if lo is not None:
            s.min_value, s.max_value = lo, hi
    for nm, kind in outputs:
        g.interface.new_socket(nm, in_out='OUTPUT', socket_type=kind)
    gi, go = g.nodes.new("NodeGroupInput"), g.nodes.new("NodeGroupOutput")
    return g, gi, go


F, COL = "NodeSocketFloat", "NodeSocketColor"
LAYER_OUT = [("Color", COL), ("Roughness", F), ("Metallic", F)]


def math_node(nt, op, *args, clamp=False):
    """A Math node; each argument is a socket or a constant."""
    m = nt.nodes.new("ShaderNodeMath"); m.operation = op; m.use_clamp = clamp
    for i, v in enumerate(args):
        if isinstance(v, (int, float)):
            m.inputs[i].default_value = v
        else:
            nt.links.new(v, m.inputs[i])
    return m.outputs[0]


def mix(nt, kind, fac, a, b):
    m = nt.nodes.new("ShaderNodeMix"); m.data_type = kind
    s = {"RGBA": "Color", "FLOAT": "Float"}[kind]
    nt.links.new(fac, m.inputs["Factor"])
    for nm, v in (("A", a), ("B", b)):
        sock = next(i for i in m.inputs if i.name == nm and i.identifier.endswith(s))
        if isinstance(v, (int, float, tuple)):
            sock.default_value = v
        else:
            nt.links.new(v, sock)
    return next(o for o in m.outputs if o.identifier.endswith(s))


# SCR Grain: box (triplanar) projection of the tileable texture in object space.
g, gi, go = group("SCR Grain", [("Scale", F, 4.0, 0.01, 100.0)], [("Value", F)])
tc = g.nodes.new("ShaderNodeTexCoord")
sc = g.nodes.new("ShaderNodeVectorMath"); sc.operation = 'SCALE'
g.links.new(tc.outputs["Object"], sc.inputs[0]); g.links.new(gi.outputs["Scale"], sc.inputs["Scale"])
tex = g.nodes.new("ShaderNodeTexImage"); tex.image = img
tex.projection, tex.projection_blend = 'BOX', 0.3          # blend 30% across the seams between axes
g.links.new(sc.outputs[0], tex.inputs["Vector"])
bw = g.nodes.new("ShaderNodeRGBToBW"); g.links.new(tex.outputs["Color"], bw.inputs[0])
g.links.new(bw.outputs[0], go.inputs["Value"])

# SCR Layer Metal / Paint / Rust: each returns Color, Roughness, Metallic.
g, gi, go = group("SCR Layer Metal", [("Tint", COL, (0.55, 0.55, 0.57, 1), None, None),
                                      ("Roughness", F, 0.45, 0.0, 1.0), ("Grain", F, 0.5, 0.0, 1.0)], LAYER_OUT)
sc = g.nodes.new("ShaderNodeVectorMath"); sc.operation = 'SCALE'           # tint x (0.75 .. 1.1)
g.links.new(gi.outputs["Tint"], sc.inputs[0])
g.links.new(math_node(g, 'MULTIPLY_ADD', gi.outputs["Grain"], 0.35, 0.75), sc.inputs["Scale"])
g.links.new(sc.outputs[0], go.inputs["Color"])
r = math_node(g, 'MULTIPLY_ADD', gi.outputs["Grain"], 0.3, -0.15)              # +/- 0.15 streaks
g.links.new(math_node(g, 'ADD', r, gi.outputs["Roughness"], clamp=True), go.inputs["Roughness"])
g.links.new(math_node(g, 'ADD', 1.0, 0.0), go.inputs["Metallic"])

g, gi, go = group("SCR Layer Paint", [("Color", COL, (0.8, 0.33, 0.05, 1), None, None),
                                      ("Roughness", F, 0.55, 0.0, 1.0), ("Grain", F, 0.5, 0.0, 1.0)], LAYER_OUT)
g.links.new(gi.outputs["Color"], go.inputs["Color"])
r = math_node(g, 'MULTIPLY_ADD', gi.outputs["Grain"], 0.15, -0.075)
g.links.new(math_node(g, 'ADD', r, gi.outputs["Roughness"], clamp=True), go.inputs["Roughness"])
g.links.new(math_node(g, 'ADD', 0.0, 0.0), go.inputs["Metallic"])

g, gi, go = group("SCR Layer Rust", [("Scale", F, 9.0, 0.1, 100.0), ("Grain", F, 0.5, 0.0, 1.0)], LAYER_OUT)
tc = g.nodes.new("ShaderNodeTexCoord"); nz = g.nodes.new("ShaderNodeTexNoise")
nz.inputs["Detail"].default_value, nz.inputs["Roughness"].default_value = 6.0, 0.6
g.links.new(tc.outputs["Object"], nz.inputs["Vector"]); g.links.new(gi.outputs["Scale"], nz.inputs["Scale"])
g.links.new(mix(g, "RGBA", nz.outputs["Fac"], (0.09, 0.03, 0.012, 1), (0.32, 0.11, 0.035, 1)), go.inputs["Color"])
g.links.new(math_node(g, 'MULTIPLY_ADD', gi.outputs["Grain"], 0.15, 0.78), go.inputs["Roughness"])
g.links.new(math_node(g, 'ADD', 0.0, 0.0), go.inputs["Metallic"])

# SCR Mix Layer: top over base by a mask, channel by channel.
g, gi, go = group("SCR Mix Layer", [("Mask", F, 0.0, 0.0, 1.0)] +
                  [(f"{w} {c}", k, None, None, None) for w in ("Base", "Top") for c, k in LAYER_OUT], LAYER_OUT)
for c, k in LAYER_OUT:
    kind = "RGBA" if k == COL else "FLOAT"
    g.links.new(mix(g, kind, gi.outputs["Mask"], gi.outputs[f"Base {c}"], gi.outputs[f"Top {c}"]), go.inputs[c])

# SCR Mask Edge: worn edges = wear attribute, broken up by grain, pushed by Amount.
g, gi, go = group("SCR Mask Edge", [("Wear", F, 0.0, 0.0, 1.0), ("Grain", F, 0.5, 0.0, 1.0),
                                    ("Amount", F, 0.4, 0.0, 1.0), ("Contrast", F, 6.0, 1.0, 50.0)], [("Mask", F)])
# s = wear + 0.6 (grain - 0.5) + 2 amount - 1.5; Amount 1 bares everything, 0.2 almost nothing.
s = math_node(g, 'MULTIPLY_ADD', gi.outputs["Grain"], 0.6, gi.outputs["Wear"])
s = math_node(g, 'ADD', s, -1.8)
s = math_node(g, 'MULTIPLY_ADD', gi.outputs["Amount"], 2.0, s)
g.links.new(math_node(g, 'MULTIPLY', s, gi.outputs["Contrast"], clamp=True), go.inputs["Mask"])

# SCR Mask Height: dirt rising from the ground, Bottom..Top in metres of object Z.
g, gi, go = group("SCR Mask Height", [("Bottom", F, 0.0, -10.0, 10.0), ("Top", F, 0.4, -10.0, 10.0),
                                      ("Grain", F, 0.5, 0.0, 1.0)], [("Mask", F)])
tc = g.nodes.new("ShaderNodeTexCoord"); sep = g.nodes.new("ShaderNodeSeparateXYZ")
g.links.new(tc.outputs["Object"], sep.inputs[0])
z = math_node(g, 'MULTIPLY_ADD', gi.outputs["Grain"], 0.25, sep.outputs["Z"])          # ragged boundary
mr = g.nodes.new("ShaderNodeMapRange"); g.links.new(z, mr.inputs["Value"])
g.links.new(gi.outputs["Top"], mr.inputs["From Min"]); g.links.new(gi.outputs["Bottom"], mr.inputs["From Max"])
g.links.new(mr.outputs["Result"], go.inputs["Mask"])

# SCR Mask Cavity: rust gathers where ambient light cannot reach (AO node: Cycles and EEVEE).
g, gi, go = group("SCR Mask Cavity", [("Grain", F, 0.5, 0.0, 1.0), ("Amount", F, 0.3, 0.0, 1.0)], [("Mask", F)])
ao = g.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.inputs["Distance"].default_value = 0.15
# rust = ((1 - AO) 1.5 + 1.2 (grain - 0.5) + 1.4 amount - 0.7) x 4: cavities first, then open areas.
s = math_node(g, 'MULTIPLY_ADD', ao.outputs["AO"], -1.5, 1.5)
s = math_node(g, 'ADD', s, math_node(g, 'MULTIPLY_ADD', gi.outputs["Grain"], 1.2, -1.3))
s = math_node(g, 'ADD', s, math_node(g, 'MULTIPLY', gi.outputs["Amount"], 1.4))
g.links.new(math_node(g, 'MULTIPLY', s, 4.0, clamp=True), go.inputs["Mask"])


# ---- a material is a short chain of group nodes
def use(nt, name, **vals):
    n = nt.nodes.new("ShaderNodeGroup"); n.node_tree = bpy.data.node_groups[name]; n.label = name
    for k, v in vals.items():
        if isinstance(v, bpy.types.NodeSocket):
            nt.links.new(v, n.inputs[k])
        else:
            n.inputs[k].default_value = v
    return n


def mix_layer(nt, base, top, mask):
    kw = {"Mask": mask}
    for c, _ in LAYER_OUT:
        kw[f"Base {c}"], kw[f"Top {c}"] = base.outputs[c], top.outputs[c]
    return use(nt, "SCR Mix Layer", **kw)


def scrap_material(name, paint, wear, rust, dirt):
    mat = bpy.data.materials.new(name); nt = mat.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    gr = use(nt, "SCR Grain").outputs["Value"]
    wear_attr = nt.nodes.new("ShaderNodeAttribute"); wear_attr.attribute_name = "wear"
    grime = nt.nodes.new("ShaderNodeAttribute"); grime.attribute_name = "Grime"
    metal = use(nt, "SCR Layer Metal", Grain=gr)
    coat = use(nt, "SCR Layer Paint", Color=(*paint, 1), Grain=gr)
    rusty = use(nt, "SCR Layer Rust", Grain=gr)
    dirt_layer = use(nt, "SCR Layer Paint", Color=(0.09, 0.07, 0.05, 1), Roughness=0.95, Grain=gr)
    edge = use(nt, "SCR Mask Edge", Wear=wear_attr.outputs["Fac"], Grain=gr, Amount=wear)
    paint_mask = math_node(nt, 'SUBTRACT', 1.0, edge.outputs["Mask"])
    s1 = mix_layer(nt, metal, coat, paint_mask)                                    # paint over metal
    s2 = mix_layer(nt, s1, rusty, use(nt, "SCR Mask Cavity", Grain=gr, Amount=rust).outputs["Mask"])
    h = use(nt, "SCR Mask Height", Grain=gr).outputs["Mask"]
    dmask = math_node(nt, 'MULTIPLY', h, grime.outputs["Fac"])
    dmask = math_node(nt, 'MULTIPLY', dmask, dirt * 2.0, clamp=True)
    s3 = mix_layer(nt, s2, dirt_layer, dmask)
    for c in ("Roughness", "Metallic"):
        nt.links.new(s3.outputs[c], bsdf.inputs[c])
    nt.links.new(s3.outputs["Color"], bsdf.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.25
    bump.inputs["Distance"].default_value = 0.002
    nt.links.new(gr, bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


VARIANTS = {"M_Scrap_Hazard": ((0.80, 0.33, 0.05), 0.35, 0.25, 0.35),
            "M_Scrap_Militia": ((0.16, 0.22, 0.10), 0.50, 0.45, 0.60),
            "M_Scrap_Bare": ((0.50, 0.50, 0.50), 1.00, 0.70, 0.40),
            "M_Scrap_Coolant": ((0.06, 0.22, 0.50), 0.20, 0.10, 0.15)}
mats = [scrap_material(n, *v) for n, v in VARIANTS.items()]


# ---- props with masks stored as attributes
def barrel(bm):
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=True, segments=32, radius1=0.3, radius2=0.3, depth=0.9,
                          matrix=Matrix.Translation((0, 0, 0.45)))
    for z in (0.22, 0.68):                               # two raised rims
        bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=0.312, radius2=0.312, depth=0.04,
                              matrix=Matrix.Translation((0, 0, z)))


def crate(bm):
    bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation((0, 0, 0.25)) @ Matrix.Diagonal((0.6, 0.5, 0.5, 1)))


def prop(name, build, seed):
    bm = bmesh.new(); build(bm)
    # Dense enough for per-vertex masks: long faces would smear them (as Pointiness did in 7.7).
    bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if e.calc_length() > 0.08],
                              cuts=6, use_grid_fill=True)
    bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if e.calc_length() > 0.06],
                              cuts=1, use_grid_fill=True)
    bm.normal_update()
    wear = bm.verts.layers.float.new("wear")
    for v in bm.verts:                                   # convex edges from the design, before smoothing
        ang = [e.calc_face_angle_signed(0.0) for e in v.link_edges if e.is_manifold]
        v[wear] = min(1.0, max([a for a in ang if a > 0] + [0.0]) / math.radians(60))
    for _ in range(2):                                   # spread the edge a little onto the faces
        vals = {v: max(v[wear], 0.7 * max(o.other_vert(v)[wear] for o in v.link_edges)) for v in bm.verts}
        for v, val in vals.items():
            v[wear] = val
    ob = C.mesh_object(name, bm)
    col = ob.data.color_attributes.new("Grime", 'FLOAT_COLOR', 'POINT')
    co = np.empty(len(ob.data.vertices) * 3); ob.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    n = np.array([noise.noise(Vector(p) * 4 + Vector((seed, 0, 0))) for p in co])
    g = np.clip(0.6 - co[:, 2] * 0.8 + n * 0.6, 0, 1)    # more grime low down, patchy
    col.data.foreach_set("color", np.repeat(g, 4).astype(np.float32))
    bv = ob.modifiers.new("Bevel", 'BEVEL'); bv.width, bv.segments, bv.limit_method = 0.006, 2, 'ANGLE'
    ob.data.shade_smooth()
    return ob


props = []
for i, mat in enumerate(mats):
    x = (i - 1.5) * 1.05
    for build, y, rot in ((barrel, 0.15, 0.0), (crate, -0.6, 0.35)):
        ob = prop(f"{build.__name__.title()}_{i}", build, i * 7 + (y > 0))
        ob.location, ob.rotation_euler.z = (x, y, 0), rot + i * 0.4
        ob.data.materials.append(mat); props.append(ob)
ob = props[0]
w = np.empty(len(ob.data.vertices)); ob.data.attributes["wear"].data.foreach_get("value", w)
print(f"Barrel: {len(ob.data.vertices):,} vertices, {C.tri_count(ob):,} triangles after bevel; "
      f"wear > 0.5 on {(w > 0.5).mean():.1%} of vertices")

print(f"{'node group':17s} {'users':>5s}  interface")
for g in bpy.data.node_groups:
    ins = [i.name for i in g.interface.items_tree if i.item_type == 'SOCKET' and i.in_out == 'INPUT']
    outs = [i.name for i in g.interface.items_tree if i.item_type == 'SOCKET' and i.in_out == 'OUTPUT']
    print(f"{g.name:17s} {g.users:5d}  ({', '.join(ins)}) -> ({', '.join(outs)})")
inner = sum(len(g.nodes) for g in bpy.data.node_groups)
for m in mats:
    print(f"{m.name:16s} {len(m.node_tree.nodes):3d} nodes in the material, {inner} shared inside groups")

C.studio(target=(0, -0.2, 0.35), distance=4.6, height=1.9, lens=40, angle_deg=-12)
bpy.context.scene.view_settings.exposure = -1.0          # keep the paint colors from washing out
t = time.perf_counter()
C.render(C.image("fig_ch08_variants.png"), res=(960, 560), samples=48)
print(f"Rendered fig_ch08_variants.png in {time.perf_counter() - t:.0f} s")
bpy.ops.wm.save_as_mainfile(filepath=C.work("ch08_library.blend"))
```

```text
Grain texture: 512 px, tiles seamlessly (edge diff 0.042 vs interior 0.041)
Barrel: 1,122 vertices, 3,512 triangles after bevel; wear > 0.5 on 39.9% of vertices
node group        users  interface
SCR Grain             4  (Scale) -> (Value)
SCR Layer Metal       4  (Tint, Roughness, Grain) -> (Color, Roughness, Metallic)
SCR Layer Paint       8  (Color, Roughness, Grain) -> (Color, Roughness, Metallic)
SCR Layer Rust        4  (Scale, Grain) -> (Color, Roughness, Metallic)
SCR Mask Cavity       4  (Grain, Amount) -> (Mask)
SCR Mask Edge         4  (Wear, Grain, Amount, Contrast) -> (Mask)
SCR Mask Height       4  (Bottom, Top, Grain) -> (Mask)
SCR Mix Layer        12  (Mask, Base Color, Base Roughness, Base Metallic, Top Color, Top Roughness, Top Metallic) -> (Color, Roughness, Metallic)
M_Scrap_Hazard    19 nodes in the material, 51 shared inside groups
M_Scrap_Militia   19 nodes in the material, 51 shared inside groups
M_Scrap_Bare      19 nodes in the material, 51 shared inside groups
M_Scrap_Coolant   19 nodes in the material, 51 shared inside groups
Rendered fig_ch08_variants.png in 27 s
```

<figure markdown="span">
  ![Four variants of one layered material on a barrel and a crate: hazard orange with light edge wear, militia green with worn edges, rust spots and dirt at the base, bare scrap with rust over steel, and a nearly clean coolant blue. Every material is 19 nodes that call the same eight shared groups.](images/blender-advanced/fig_ch08_variants.png){ loading=lazy }
  <figcaption>Four variants of one layered material on a barrel and a crate: hazard orange with light edge wear, militia green with worn edges, rust spots and dirt at the base, bare scrap with rust over steel, and a nearly clean coolant blue. Every material is 19 nodes that call the same eight shared groups.</figcaption>
</figure>

Points from the run:

1. **The groups carry the complexity.** Each material has 19 nodes; the 51 nodes inside the groups exist once. `SCR Mix Layer` has 12 users, three per material. When an art director asks for "less saturated rust everywhere", that is one edit.
2. **The grain texture tiles.** It is white noise filtered in the frequency domain with NumPy's FFT, which makes it periodic by construction: the difference across the wrap-around edge (0.042) is the same as between any two neighboring rows (0.041). A non-tiling texture would show a seam every time box projection repeats it.
3. **Vertex masks need vertices.** The barrel was subdivided to 1,122 vertices (3,512 triangles after the bevel) so that the per-vertex `wear` value has somewhere to live. A first version used plain n-gon caps: every cap vertex sat on the rim, so wear was 1.0 on all of them and the whole lid rendered as bare metal. The fix was a triangle-fan cap (`cap_tris=True`) subdivided like the sides. This is the same lesson as Pointiness in chapter 7: anything stored per vertex is only as detailed as the mesh.
4. **Interfaces have ranges.** Every float socket has a minimum and maximum (`min_value`, `max_value`), so a slider cannot push Amount to 3 or Roughness below 0. Ranges are documentation that the UI enforces.

**Designing an interface.** Expose what a material artist varies between assets (colors, amounts, scales) and hide what makes the layer look right (the noise detail, the color pair inside rust, the remapping constants). Keep socket names stable: scripts and other materials connect by name, and renaming `Amount` to `Strength` breaks them silently. Pass shared inputs such as Grain in from outside rather than computing them inside each group, so every layer breaks up in the same places: paint chips where the grain says rust starts.

## 8.3 Masks and where they come from

A mask is a number from 0 to 1 per shading point. The question for games is not only how it looks but whether it survives the trip to the engine:

| Mask source | Blender node | Engine-friendly as is? | Production route |
| --- | --- | --- | --- |
| Edge wear from the design | Attribute (`wear`, point float) | Only through a custom shader | Bake into the texture set, or store in a vertex color channel |
| Painted grime | Attribute or Color Attribute (`Grime`) | Yes, as glTF `COLOR_0` | Keep as vertex color for tiling materials, bake for unique ones |
| Height above ground | Texture Coordinate > Object, Z | Yes in any shader graph | Rebuild in the engine (object or world position), or bake |
| Ambient occlusion | Ambient Occlusion node | No, it traces rays | Bake (7.7), pack into ORM red |
| Curvature | Geometry > Pointiness | No, Cycles only | Bake (7.7) |
| Noise breakup | Noise, Voronoi, or a tiling image | Images yes, procedural noise no | Use a small tiling image from the start |

The library uses each kind once so you can see the trade-offs. The `wear` attribute is computed in Python from the *design* mesh, before the bevel, from the signed angle between faces: convex edges above 60 degrees count as fully worn, and two passes of spreading (70% per step) widen the band onto the faces. Computing it before the bevel matters for the reason chapter 2's exercise 3 found: a bevel turns one 90 degree edge into two gentler ones, and an angle test on the bevelled mesh sees less wear than the design intended. The Bevel modifier then interpolates the attribute onto its new vertices.

**Contrast and amount.** Every mask group takes the same shape: a base value (wear, occlusion, height), plus grain to break up the boundary, plus an Amount offset, times a Contrast, clamped. Amount slides the boundary; Contrast sets how sharp it is. Written out for edge wear: `mask = clamp((wear + 0.6 (grain - 0.5) + 2 amount - 1.5) × contrast)`. At Amount 1 everything is bare metal; at 0.35 only the sharpest edges are. Learn this one formula and every mask in every texturing tool makes sense.

## 8.4 Box projection and triplanar mapping

`SCR Grain` does not use UVs. Its Image Texture node has **Projection** set to **Box** with a **Blend** of 0.3: the image is projected along the object's X, Y and Z axes, and each point takes the projection most facing it, cross-fading over 30% of the angle range between axes. This is **triplanar mapping** under another name.

| | UV mapping | Box (triplanar) projection |
| --- | --- | --- |
| Needs UVs | Yes | No |
| Seams | At UV seams | None, but blending zones at 45 degrees |
| Texel density | Whatever the unwrap gives | Constant, set by Scale |
| Texture reads per sample | 1 | 3 in the blend zones, 1 elsewhere |
| Bakes to UVs | Trivially | Yes, which is the usual way to ship it |
| Engine support | Universal | Godot's StandardMaterial3D has it built in; elsewhere a shader graph |

Godot's material documentation describes its version exactly: "Textures are sampled in X, Y and Z and blended by the normal", in world or object space, for UV1 and UV2. In Unity URP's Lit shader and Unreal's default material inputs there is no triplanar switch on the pages cited for this chapter, so there it is built in a shader graph, or baked away as here.

Two rules make box projection work. First, use **object** coordinates for props that move, so the texture travels with them, and **world** coordinates for static scenery that should line up across separate pieces (a wall kit, chapter 9). Second, choose the Scale so the texture's features have the right physical size: `SCR Grain` at 4 repeats its 512 px image every 25 cm, about 2,000 texels per meter, which is finer than the 512 px per meter the baked texture will have. That is fine for a mask (the bake averages it) but would alias if shipped as a tiling texture at that scale.

## 8.5 Geometry Nodes attributes in shaders

Any attribute that Geometry Nodes stores can drive a shader. The **Attribute** node reads it by name, and its **Type** says where to look: **Geometry** for attributes on the mesh being shaded, **Instancer** for attributes on the instance (from a Geometry Nodes instance domain or the instancing object), plus Object, View Layer and Light. The script builds a pipe run, stores `_rust` per point (more rust near the floor) and a random `_variant` on six flange instances, then checks three things: that the shader reads `_variant` correctly from instances, that it reads the same values after **Realize Instances**, and that both attributes reach a glTF file.

```python
# file: ch08_gn_attributes.py
"""Chapter 8: Geometry Nodes attributes driving a shader, and surviving export.

A pipe run is swept along a curve by Geometry Nodes, which stores '_rust'
(more rust low down) on its points, and instances flanges that carry a random
'_variant' on the instance domain. The material reads both with Attribute
nodes. The script renders a tiny emission-only check with the instances kept
and realized, then exports glTF with custom attributes and reads them back."""
import json
import numpy as np
import bpy
import adv_common as C

C.reset()
cu = bpy.data.curves.new("PipeRun", 'CURVE'); cu.dimensions = '3D'
sp = cu.splines.new('POLY'); pts = [(-2, 0, 0.3), (0, 0, 0.3), (0.6, 0, 1.2), (2, 0, 1.2)]
sp.points.add(len(pts) - 1)
for p, co in zip(sp.points, pts):
    p.co = (*co, 1)
pipe = C.link(bpy.data.objects.new("PipeRun", cu))

g = bpy.data.node_groups.new("Pipe Run", "GeometryNodeTree")
g.interface.new_socket("Geometry", in_out='INPUT', socket_type="NodeSocketGeometry")
realize_in = g.interface.new_socket("Realize", in_out='INPUT', socket_type="NodeSocketBool")
g.interface.new_socket("Geometry", in_out='OUTPUT', socket_type="NodeSocketGeometry")
N, L = g.nodes.new, g.links.new
gi, go = N("NodeGroupInput"), N("NodeGroupOutput")
res = N("GeometryNodeResampleCurve"); res.inputs["Count"].default_value = 48
L(gi.outputs["Geometry"], res.inputs["Curve"])
circ = N("GeometryNodeCurvePrimitiveCircle"); circ.inputs["Resolution"].default_value = 16
circ.inputs["Radius"].default_value = 0.08
tube = N("GeometryNodeCurveToMesh"); L(res.outputs[0], tube.inputs["Curve"]); L(circ.outputs["Curve"], tube.inputs["Profile Curve"])
# _rust on points: 1 at the floor, 0 above 1.2 m (Map Range clamps by default).
pos, sep = N("GeometryNodeInputPosition"), N("ShaderNodeSeparateXYZ"); L(pos.outputs[0], sep.inputs[0])
mr = N("ShaderNodeMapRange"); L(sep.outputs["Z"], mr.inputs["Value"])
mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.0, 1.2
mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 1.0, 0.0
rust = N("GeometryNodeStoreNamedAttribute"); rust.data_type, rust.domain = 'FLOAT', 'POINT'
rust.inputs["Name"].default_value = "_rust"
L(tube.outputs[0], rust.inputs["Geometry"]); L(mr.outputs["Result"], rust.inputs["Value"])
# Flanges: six cylinders along the curve, turned so their axis follows it. Take the
# points from the resampled curve: a poly spline's own tangents are averaged at its
# corners and blended between them, which would tilt flanges on the straight runs.
c2p = N("GeometryNodeCurveToPoints"); c2p.inputs["Count"].default_value = 6; L(res.outputs[0], c2p.inputs["Curve"])
cyl = N("GeometryNodeMeshCylinder"); cyl.inputs["Radius"].default_value = 0.12; cyl.inputs["Depth"].default_value = 0.04
inst = N("GeometryNodeInstanceOnPoints")
L(c2p.outputs["Points"], inst.inputs["Points"]); L(cyl.outputs["Mesh"], inst.inputs["Instance"])
align = N("FunctionNodeAlignRotationToVector"); align.axis = 'Z'          # cylinder axis along the pipe
L(c2p.outputs["Tangent"], align.inputs["Vector"]); L(align.outputs[0], inst.inputs["Rotation"])
rnd = N("FunctionNodeRandomValue"); rnd.data_type = 'FLOAT'; rnd.inputs["Seed"].default_value = 11
rnd.inputs["Min"].default_value = 0.2                    # Min: keep every flange visible in the check
var = N("GeometryNodeStoreNamedAttribute"); var.data_type, var.domain = 'FLOAT', 'INSTANCE'
var.inputs["Name"].default_value = "_variant"
L(inst.outputs[0], var.inputs["Geometry"]); L(rnd.outputs["Value"], var.inputs["Value"])
join = N("GeometryNodeJoinGeometry"); L(var.outputs[0], join.inputs[0]); L(rust.outputs[0], join.inputs[0])
real = N("GeometryNodeRealizeInstances"); L(join.outputs[0], real.inputs[0])
sw = N("GeometryNodeSwitch"); sw.input_type = 'GEOMETRY'
L(gi.outputs["Realize"], sw.inputs["Switch"]); L(join.outputs[0], sw.inputs["False"]); L(real.outputs[0], sw.inputs["True"])
mat = bpy.data.materials.new("M_PipeCheck")
sm = N("GeometryNodeSetMaterial"); sm.inputs["Material"].default_value = mat
L(sw.outputs[0], sm.inputs["Geometry"]); L(sm.outputs[0], go.inputs["Geometry"])
mod = pipe.modifiers.new("Pipe Run", 'NODES'); mod.node_group = g

# The check material: emission = (variant, rust, 0). '_variant' is read twice:
# as an instancer attribute (instances kept) and as a mesh attribute (realized).
nt = mat.node_tree; nt.nodes.remove(nt.nodes["Principled BSDF"])
a_rust = nt.nodes.new("ShaderNodeAttribute"); a_rust.attribute_name = "_rust"
a_vi = nt.nodes.new("ShaderNodeAttribute"); a_vi.attribute_name = "_variant"; a_vi.attribute_type = 'INSTANCER'
a_vg = nt.nodes.new("ShaderNodeAttribute"); a_vg.attribute_name = "_variant"
mx = nt.nodes.new("ShaderNodeMath"); mx.operation = 'MAXIMUM'
nt.links.new(a_vi.outputs["Fac"], mx.inputs[0]); nt.links.new(a_vg.outputs["Fac"], mx.inputs[1])
comb = nt.nodes.new("ShaderNodeCombineColor")
nt.links.new(mx.outputs[0], comb.inputs["Red"]); nt.links.new(a_rust.outputs["Fac"], comb.inputs["Green"])
em = nt.nodes.new("ShaderNodeEmission"); nt.links.new(comb.outputs[0], em.inputs["Color"])
nt.links.new(em.outputs[0], nt.nodes["Material Output"].inputs["Surface"])

s = bpy.context.scene
s.render.engine, s.cycles.device, s.cycles.samples, s.cycles.use_denoising = 'CYCLES', 'CPU', 4, False
s.render.resolution_x, s.render.resolution_y = 480, 240
s.render.image_settings.file_format = 'OPEN_EXR'          # float output: emitted values come back exactly
cam = C.link(bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")))
cam.data.type, cam.data.ortho_scale = 'ORTHO', 4.6
cam.location, cam.rotation_euler = (0, -6, 0.75), (1.5708, 0, 0)
s.camera = cam
inp = getattr(mod.properties.inputs, realize_in.identifier)
seen = {}
for realize in (False, True):
    inp.value = realize; pipe.update_tag()
    ev = pipe.evaluated_get(bpy.context.evaluated_depsgraph_get())
    me = ev.to_mesh()
    names = sorted(a.name for a in me.attributes if a.name.startswith("_"))
    ev.to_mesh_clear()
    s.render.filepath = C.work(f"ch08_attr_{int(realize)}.exr"); bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(s.render.filepath)
    px = np.empty(480 * 240 * 4, np.float32); im.pixels.foreach_get(px); px = px.reshape(240, 480, 4)
    red = px[..., 0].max(axis=0)                         # brightest red in each pixel column
    cols = np.flatnonzero(red > 0.01)
    runs = np.split(cols, np.flatnonzero(np.diff(cols) > 2) + 1)
    seen[realize] = [round(float(red[r].max()), 2) for r in runs if len(r)]
    print(f"Realize {realize!s:5s}: mesh attributes {names}; rust (green) {px[..., 1].min():.2f} to "
          f"{px[..., 1].max():.2f}; flanges read {seen[realize]}")
print("Instancer and mesh attribute reads agree:", seen[False] == seen[True])

# Export the realized result; '_'-prefixed attributes travel with export_attributes.
bpy.ops.object.select_all(action='DESELECT'); pipe.select_set(True)
bpy.context.view_layer.objects.active = pipe
path = C.work("ch08_pipe.gltf")
bpy.ops.export_scene.gltf(filepath=path, export_format='GLTF_SEPARATE', use_selection=True,
                          export_attributes=True, export_apply=True)
j = json.load(open(path))
buf = open(C.work(j["buffers"][0]["uri"]), "rb").read()
for prim in j["meshes"][0]["primitives"]:
    print("glTF primitive attributes:", ", ".join(prim["attributes"]))
    for name, idx in prim["attributes"].items():
        if name.startswith("_"):
            acc = j["accessors"][idx]; bv = j["bufferViews"][acc["bufferView"]]
            v = np.frombuffer(buf, np.float32, acc["count"], bv.get("byteOffset", 0) + acc.get("byteOffset", 0))
            print(f"  {name:9s} {acc['type']} x {acc['count']}, range {v.min():.2f} to {v.max():.2f}, "
                  f"{len(np.unique(v.round(3)))} distinct values")
```

```text
Realize False: mesh attributes ['_rust']; rust (green) 0.00 to 0.81; flanges read [0.69, 0.5, 0.85, 0.96, 0.83, 0.83]
Realize True : mesh attributes ['_rust', '_variant']; rust (green) 0.00 to 0.81; flanges read [0.69, 0.5, 0.85, 0.96, 0.83, 0.83]
Instancer and mesh attribute reads agree: True
glTF primitive attributes: _VARIANT, _RUST, POSITION, NORMAL
  _VARIANT  SCALAR x 1920, range 0.00 to 0.96, 7 distinct values
  _RUST     SCALAR x 1920, range 0.00 to 0.82, 121 distinct values
```

1. **Instance attributes move to the points when realized.** Before realizing, the evaluated mesh has only `_rust`; `_variant` lives on the instances and is read with Type **Instancer**. After realizing, `_variant` is a point attribute and Type **Geometry** reads it. The rendered values match exactly, flange by flange, so a material can read both (the script takes the maximum) and work either way.
2. **Underscore attributes export.** With **Attributes** ticked in the exporter (`export_attributes=True`), the glTF primitive carries `_RUST` and `_VARIANT`: one float per vertex, upper-cased. The glTF specification says that "application-specific attribute semantics MUST start with an underscore", which is why the exporter only writes attributes that have one.
3. **Engines may not read them.** A custom attribute arrives as vertex data that a stock material ignores. The portable route is a color attribute exported as `COLOR_0`, which every glTF importer maps to vertex color; pack up to four masks into its R, G, B and A. Reserve custom attributes for engines where you write the shader.

The render check uses an OpenEXR file rather than a PNG. A PNG goes through the view transform and 8-bit encoding, which bent 0.7 into 1.0 in a first attempt; the float EXR stores the emitted values exactly. When a render is a measurement, write floats.

A detail worth knowing from the same script: the flanges first came out tilted on the straight runs. A poly spline's tangents are averaged at its corners and blended between them, so points taken from the original three-segment curve had slanted tangents. Taking them from the 48-point resampled curve instead fixed it.

## 8.6 Height: displacement in Cycles, parallax in engines

Blender's material setting **Settings > Displacement** (`displacement_method`) offers **Bump Only**, **Displacement Only** and **Displacement and Bump** (`BUMP`, `DISPLACEMENT`, `BOTH`). Real displacement moves vertices at render time and needs a dense or adaptively subdivided mesh. It is right for cinematics and for baking (a displaced high poly is a fine bake source), and wrong for a game mesh, whose vertices are fixed when it ships.

Engines fake height with **parallax**: they offset the texture lookup along the view direction using a height map. Godot's StandardMaterial3D **Height** "produces a ray-marched search to emulate the proper displacement of cavities along the view direction. This only creates an illusion of depth, and does not add real geometry." Unity URP Lit has a **Height Map** input that "adds the appearance of large bumps and protrusions". Unreal's **Bump Offset** expression is "what is commonly known as parallax mapping", and Epic's guide warns that too large a height ratio makes textures appear to slide across the mesh.

| Technique | Where | Cost | Silhouette | Use for |
| --- | --- | --- | --- | --- |
| Normal map | Everywhere | One texture read | Flat | All fine detail |
| Simple parallax (Bump Offset) | Unreal, others | One extra read | Flat | Shallow relief, subtle depth |
| Ray-marched parallax (Godot Height, deep parallax) | Engines | Many reads per pixel | Flat | Floor grates, brick, close-up relief |
| Tessellation or real geometry | Engine or mesh | Vertices | Correct | Terrain, large relief seen at grazing angles |
| Displacement | Cycles | Render time | Correct | Cinematics and bake sources only |

glTF has no height map in its core material. Bake height detail into the normal map, ship the height map separately if your engine material uses it, and keep the relief shallow: parallax breaks down at grazing angles and at the edges of a mesh, where the illusion has no geometry to hide behind.

## 8.7 Emission and glass for games

**Emission.** Glowing panels, warning lights and screens use the Principled BSDF's **Emission Color** and **Emission Strength**. The core glTF material stores an emissive color (`emissiveFactor`); the exporter writes a strength above 1 separately, with the `KHR_materials_emissive_strength` extension (confirmed in 8.9). In engines, emission is added on top of lighting and, with bloom, values above 1 read as glowing. Unreal's material inputs say of Emissive Color: "Values greater than 1 are allowed as HDR lighting is supported." Bake emission masks into an 8-bit texture as a 0 to 1 mask and put the intensity in the material, because PNG clamps at 1.

Emission does not light the scene in a game unless the engine's global illumination picks it up: Godot's documentation notes it "does not include light surrounding geometry unless VoxelGI or SDFGI are used". Place a real light next to anything that should cast light.

**Glass and transparency.** Real glass is expensive in every engine: blended transparency is sorted per object, does not cast shadows in many renderers, and refraction needs a copy of the screen. Godot's documentation lists the costs plainly: alpha-blended materials "are significantly slower to render", "may exhibit sorting issues", "don't cast shadows", and enabling refraction forces alpha blending. So:

| Need | Blender setup | glTF result (tested) | Engine choice |
| --- | --- | --- | --- |
| Cutout (fences, leaves, holes) | Alpha through a Math node that rounds, or Greater Than 0.5 | `alphaMode: MASK` | Alpha scissor or clip; casts shadows, no sorting |
| See-through tinted glass | Alpha below 1 (Dithered render method) | `alphaMode: BLEND` | Alpha blend; keep it to one layer in front of opaque objects |
| Physically refracting glass | Transmission Weight 1, IOR | `KHR_materials_transmission` (+ `KHR_materials_ior` when IOR is not 1.5) | Engine refraction or a transparent shader; expensive |
| Cockpit glass from far away | Opaque, dark, low roughness, slight emission | Core material | Opaque; the cheapest convincing option |

The Blender manual's description of mask mode matches the test: "use a Math node to round the alpha value to either 0 or 1", or `1 - (alpha < cutoff)` for another threshold. A **Less Than** node on its own exported as BLEND in the same test, because it does not match the pattern the exporter looks for.

## 8.8 Baking the layers to a texture set

The procedural barrel cannot ship as is. The script exports it first, to see what the exporter does with it, then bakes five maps at 1,024 px, packs ORM, builds an image-based material and exports again.

```python
# file: ch08_bake_export.py
"""Chapter 8: baking a procedural layered material to textures for engines.

Opens work/ch08_library.blend (run ch08_library.py first), exports the hazard
barrel's procedural material to glTF to show what the exporter keeps, bakes
base color, roughness, metallic, normal and AO at 1024 px, packs ORM, rebuilds
an image-based game material, exports again, and compares renders of both."""
import json
import math
import os
import time
import numpy as np
import bpy
import adv_common as C
from mathutils import Vector

SIZE = 1024
bpy.ops.wm.open_mainfile(filepath=C.work("ch08_library.blend"))
s = bpy.context.scene
s.render.engine, s.cycles.device = 'CYCLES', 'CPU'
for ob in [o for o in s.objects if o.type == 'MESH' and o.name not in ("Barrel_0", "Floor")]:
    bpy.data.objects.remove(ob)
barrel = bpy.data.objects["Barrel_0"]
proc = barrel.active_material
bpy.ops.object.select_all(action='DESELECT'); barrel.select_set(True)
bpy.context.view_layer.objects.active = barrel
C.apply_all_modifiers(barrel)                            # bevel in, so the UVs cover the final mesh
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=math.radians(40), island_margin=0.01)
bpy.ops.object.mode_set(mode='OBJECT')


def export(name):
    path = C.work(f"{name}.gltf")
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLTF_SEPARATE', use_selection=True)
    j = json.load(open(path))
    m = j["materials"][0]; pbr = m.get("pbrMetallicRoughness", {})
    keys = [k for k in ("baseColorTexture", "metallicRoughnessTexture") if k in pbr]
    keys += [k for k in ("normalTexture", "occlusionTexture") if k in m]
    files = [os.path.getsize(C.work(i["uri"])) for i in j.get("images", [])]
    print(f"{name}: textures {keys or 'none'}; factors base {pbr.get('baseColorFactor', 'absent (white)')}, "
          f"rough {pbr.get('roughnessFactor', 1.0)}, metal {pbr.get('metallicFactor', 1.0)}; "
          f"{len(files)} images, {sum(files) / 2**20:.2f} MB")


export("ch08_procedural")

# ---- bake: wire each final socket to an Emission shader for a moment, or use a bake type
nt = proc.node_tree; bsdf = nt.nodes["Principled BSDF"]; out = nt.nodes["Material Output"]
surface = out.inputs["Surface"].links[0].from_socket
target = nt.nodes.new("ShaderNodeTexImage"); nt.nodes.active = target


def bake(name, kind, samples, socket=None, color=False):
    img = bpy.data.images.new(name, SIZE, SIZE)
    img.colorspace_settings.name = "sRGB" if color else "Non-Color"
    target.image = img; s.cycles.samples = samples
    if socket is not None:
        em = nt.nodes.new("ShaderNodeEmission"); nt.links.new(socket, em.inputs["Color"])
        nt.links.new(em.outputs[0], out.inputs["Surface"])
    t = time.perf_counter()
    bpy.ops.object.bake(type=kind, margin=16, **({"normal_space": 'TANGENT'} if kind == 'NORMAL' else {}))
    secs = time.perf_counter() - t
    if socket is not None:
        nt.nodes.remove(em); nt.links.new(surface, out.inputs["Surface"])
    a = np.empty(SIZE * SIZE * 4, np.float32); img.pixels.foreach_get(a)
    print(f"  baked {name:16s} {kind:9s} {samples:3d} spp {secs:5.1f} s")
    return img, a.reshape(SIZE, SIZE, 4)


src = {k: bsdf.inputs[k].links[0].from_socket for k in ("Base Color", "Metallic")}
maps = {"base": bake("Barrel_BaseColor", 'EMIT', 16, src["Base Color"], color=True),
        "rough": bake("Barrel_Roughness", 'ROUGHNESS', 16),
        "metal": bake("Barrel_Metallic", 'EMIT', 16, src["Metallic"]),
        "normal": bake("Barrel_N", 'NORMAL', 16),
        "ao": bake("Barrel_AO", 'AO', 64)}
orm = np.ones((SIZE, SIZE, 4), np.float32)
orm[..., 0], orm[..., 1], orm[..., 2] = (maps[k][1][..., 0] for k in ("ao", "rough", "metal"))
img = bpy.data.images.new("Barrel_ORM", SIZE, SIZE); img.colorspace_settings.name = "Non-Color"
img.pixels.foreach_set(orm.ravel()); maps["orm"] = (img, orm)
for k in ("base", "normal", "orm"):
    im = maps[k][0]; im.filepath_raw = C.work(f"textures/{im.name}.png"); im.file_format = 'PNG'; im.save()
nt.nodes.remove(target)

# ---- the game material: three textures, the layout every engine importer understands
game = bpy.data.materials.new("M_Scrap_Hazard_Baked"); g = game.node_tree
gb = g.nodes["Principled BSDF"]


def tex(name):
    n = g.nodes.new("ShaderNodeTexImage"); n.image = maps[name][0]; return n


base, nrm, ormn = tex("base"), tex("normal"), tex("orm")
g.links.new(base.outputs["Color"], gb.inputs["Base Color"])
nm = g.nodes.new("ShaderNodeNormalMap"); g.links.new(nrm.outputs["Color"], nm.inputs["Color"])
g.links.new(nm.outputs["Normal"], gb.inputs["Normal"])
sep = g.nodes.new("ShaderNodeSeparateColor"); g.links.new(ormn.outputs["Color"], sep.inputs[0])
g.links.new(sep.outputs["Green"], gb.inputs["Roughness"]); g.links.new(sep.outputs["Blue"], gb.inputs["Metallic"])
# The exporter reads occlusion from a group named exactly "glTF Material Output".
gout = bpy.data.node_groups.new("glTF Material Output", "ShaderNodeTree")
gout.interface.new_socket("Occlusion", in_out='INPUT', socket_type="NodeSocketFloat")
on = g.nodes.new("ShaderNodeGroup"); on.node_tree = gout; g.links.new(sep.outputs["Red"], on.inputs["Occlusion"])
barrel.data.materials[0] = game
export("ch08_baked")


# ---- does the baked version look like the procedural one? Same camera, same lights.
def shot(mat, name):
    barrel.data.materials[0] = mat
    s.camera.location = barrel.location + Vector((0.0, -1.9, 0.9)); C.look_at(s.camera, barrel.location + Vector((0, 0, 0.45)))
    C.render(C.work(name), res=(320, 320), samples=32)
    im = bpy.data.images.load(C.work(name)); a = np.empty(320 * 320 * 4, np.float32); im.pixels.foreach_get(a)
    return a.reshape(-1, 4)[:, :3]


a, b = shot(proc, "ch08_proc.png"), shot(game, "ch08_baked.png")
d = np.abs(a - b).mean(1)
print(f"Render difference, procedural vs baked: mean {d.mean():.3f}, 99th percentile {np.percentile(d, 99):.3f} "
      f"(0-1 per channel); pixels off by more than 0.1: {(d > 0.1).mean():.2%}")
```

```text
WARNING: More than one shader node tex image used for a texture. The resulting glTF sampler will behave like the first shader node tex image.
WARNING: The active Vertex Color will not be exported, as it is not used in the node tree of the material
ch08_procedural: textures ['baseColorTexture', 'metallicRoughnessTexture', 'normalTexture']; factors base absent (white), rough 1.0, metal 1.0; 1 images, 0.29 MB
  baked Barrel_BaseColor EMIT       16 spp   9.9 s
  baked Barrel_Roughness ROUGHNESS  16 spp  17.3 s
  baked Barrel_Metallic  EMIT       16 spp   8.3 s
  baked Barrel_N         NORMAL     16 spp  18.0 s
  baked Barrel_AO        AO         64 spp  66.5 s
WARNING: More than one shader node tex image used for a texture. The resulting glTF sampler will behave like the first shader node tex image.
WARNING: The active Vertex Color will not be exported, as it is not used in the node tree of the material
ch08_baked: textures ['baseColorTexture', 'metallicRoughnessTexture', 'normalTexture', 'occlusionTexture']; factors base absent (white), rough 1.0, metal 1.0; 3 images, 3.53 MB
Render difference, procedural vs baked: mean 0.001, 99th percentile 0.008 (0-1 per channel); pixels off by more than 0.1: 0.00%
```

1. **The procedural export is worse than empty.** The exporter followed the links back from the Principled BSDF, found the only image in the tree (the grain texture inside `SCR Grain`) and wrote it as the base color, the metallic-roughness texture and the normal map. In a viewer the barrel shows a gray noise pattern. The warning about "more than one shader node tex image" is the only hint. Never export a procedural material and assume the exporter will drop what it does not understand: it may misread it.
2. **Five bakes, 2 minutes on four CPU cores.** Emission bakes of the final color and metallic sockets take under 10 s each at 16 samples (the AO node inside the cavity mask needs samples). The AO bake at 64 samples takes 66 s, more than all the others together, so it is the one to bake at a lower resolution or on a build machine.
3. **The baked material matches.** Rendered from the same camera, the procedural and baked barrels differ by 0.001 on average and less than 0.01 at the 99th percentile, with no pixel off by more than 0.1. At this distance a 1,024 px texture on a 0.9 m barrel loses nothing visible.
4. **The game material exports cleanly.** Base color, normal, and the packed ORM image used twice: as the metallic-roughness texture (G and B) and, through the **glTF Material Output** group, as the occlusion texture (R). Three PNGs, 3.5 MB on disk; compressed in the engine, much less (book one, chapter 19).

The occlusion route is documented in the Blender manual: "if the exporter finds a custom node group by the name of glTF Material Output, and finds an input named Occlusion on that node group, it will look for an Image Texture attached there to use as the occlusion map". The group does nothing in Blender's renderers; it only marks the image for export.

**What does not survive baking.** A bake freezes one evaluation of the material onto one set of UVs. Anything that depends on something else is lost or frozen:

| In the procedural material | After baking | What to do instead |
| --- | --- | --- |
| View-dependent nodes (Layer Weight, Fresnel, Light Path) | Frozen from the bake direction, or meaningless | Leave view effects to the engine shader |
| Per-instance variation (Object Info > Random, Instancer attributes) | One value for every copy | Vertex color, a material parameter, or several texture sets |
| Object-space patterns on objects scaled per instance | Baked at one scale | Bake once per scale, or use world-space projection in the engine |
| Detail finer than two texels | Averaged to gray | Tiling detail textures blended in the engine |
| Emission above 1 | Clamped in 8-bit images | Bake a mask, set intensity as a factor |
| Animated inputs (time, drivers) | One frame | Animate parameters in the engine |
| Masks the engine should edit later (rust amount) | Fixed | Ship the masks (ORM alpha, vertex color) and blend layers in the engine shader |

The last row is the real decision. **Bake everything** for unique hero props: cheapest at runtime, exactly what you saw in Blender. **Ship layers and masks** for materials that repeat across a level: a tiling metal texture, a tiling rust texture and a per-asset mask texture let one shader make every barrel different and keep texture memory flat. Many studios do both: baked masks plus tiling layers in the engine.

## 8.9 glTF material extensions the exporter writes

A test scene with one sphere per feature, exported and read back as JSON, gave this list on Blender 5.3.1:

| Blender setup | glTF output | Notes |
| --- | --- | --- |
| Emission Strength 5 | `KHR_materials_emissive_strength` | Color in `emissiveFactor`, strength in the extension |
| Transmission Weight 1 | `KHR_materials_transmission` | |
| IOR 1.33 | `KHR_materials_ior` | Not written for 1.5, the glTF default |
| Coat Weight 1 | `KHR_materials_clearcoat` | |
| Sheen Weight 1 | `KHR_materials_sheen` | |
| Specular IOR Level, Specular Tint | `KHR_materials_specular` | |
| Anisotropic 0.8 | `KHR_materials_anisotropy` | |
| Background shader as the surface | `KHR_materials_unlit` | The manual's "Shadeless" material |
| Mapping node before an Image Texture | `KHR_texture_transform` | Scale 4 gave `scale [4, 4]` |
| Images saved as WebP | `EXT_texture_webp` | Export option Images: WebP |
| Thin Film Thickness 500 nm | Nothing | The manual routes `KHR_materials_iridescence` through the glTF Material Output group; the Principled input alone is not enough |

The manual's export list also includes `KHR_materials_volume`, `KHR_materials_dispersion` and `KHR_materials_variants`. A plain Volume Absorption node and the Principled dispersion inputs did not produce the first two in this test; each needs the node arrangement the manual describes for it (dispersion, for example, "can be exported only if the material also uses the `KHR_materials_volume` extension"), so check the written file, not the checkbox. The exporter also offers **compressed images** (`export_image_add_compressed_images`) with a KTX2 option; in the test environment it fell back to PNG without a KTX2 encoder present, another reason to read the output rather than trust the setting.

Two habits follow. Check `extensionsUsed` in the exported JSON as part of validation (chapter 18 builds this into the validation pipeline). And check what the target engine's importer supports before relying on an extension: an unsupported extension is ignored, and the material falls back to its core values.

## 8.10 From Blender to Unity URP, Unreal and Godot

The baked texture set maps onto every engine. The table pairs Blender's Principled BSDF inputs with the inputs named in each engine's documentation:

| Blender (Principled BSDF) | glTF | Unity URP Lit | Unreal Engine material | Godot StandardMaterial3D |
| --- | --- | --- | --- | --- |
| Base Color | baseColor | Base Map | Base Color | Albedo |
| Metallic | metallicRoughness B | Metallic Map (R) | Metallic | Metallic (ORM: B) |
| Roughness | metallicRoughness G | Smoothness = 1 - roughness, in Metallic Map alpha | Roughness | Roughness (ORM: G) |
| Baked AO | occlusion R | Occlusion Map (G of the packed map) | Ambient Occlusion (with static lighting) | Ambient Occlusion (ORM: R) |
| Normal (tangent, Y+) | normal | Normal Map (Y+) | Normal (flip green) | Normal Map (Y+) |
| Emission Color × Strength | emissive + strength | Emission, color Intensity above 1 | Emissive Color, above 1 allowed | Emission, Energy |
| Alpha, rounded | MASK | Alpha Clipping, Threshold 0.5 | Masked blend mode, Opacity Mask | Transparency: Alpha Scissor |
| Alpha, smooth | BLEND | Surface Type: Transparent | Translucent blend mode, Opacity | Transparency: Alpha |
| Specular IOR Level | specular | Specular workflow | Specular (default 0.5, about 4%) | Specular |
| Height (bump or displacement) | none | Height Map | Bump Offset | Height |
| Box projection | none | Shader Graph | Material graph | UV1 Triplanar |

Unity's roughness inversion is the one that bites: URP stores smoothness, and by default reads it from the Metallic Map's alpha, "Metallic Alpha ... This is the default option". Pack `1 - roughness` into alpha when exporting for Unity (chapter 7, exercise 5 gives the full packing plan). Unreal's Ambient Occlusion input "relies on light sources using Static or Stationary mobility", so a baked AO map does little under fully dynamic lighting; many Unreal teams multiply it into base color slightly instead, or let screen-space and global illumination handle it.

## 8.11 Walkthrough: a mask group by hand

This builds a simplified `SCR Mask Edge` in the UI and uses it on a new material. Use any object with a few hard edges, such as a bevelled cube.

1. **Make a wear attribute to read.** In Edit Mode select all edges with a sharp angle (**Select > Select Sharp Edges**, 30 degrees), then in Object Mode add a float point attribute: **Object Data Properties > Attributes > +**, Name `wear`, Domain **Vertex**, Type **Float**. Back in Edit Mode, with the sharp edges still selected, use **Mesh > Set Attribute** and enter 1.0. Unselected vertices keep 0.
2. **Build the nodes.** In the Shader Editor add **Input > Attribute** (Name `wear`), **Texture > Noise Texture**, and two **Converter > Math** nodes: **Multiply Add** (wear in the first socket, noise Fac × 0.6 added) and **Multiply** with **Clamp** ticked (× 6).
3. **Group them.** Box-select the two Math nodes and the Noise Texture (not the Attribute node) and press **Ctrl+G**. Blender wraps them in a group, opens it, and creates group inputs for every link that crossed the boundary.
4. **Tidy the interface.** Open the sidebar (**N**) and its **Group** tab. Rename the inputs to `Wear` and `Contrast` and the output to `Mask`. Select `Contrast` and set **Min** 1 and **Max** 50, **Default** 6. Drag `Wear` to the top of the list.
5. **Leave the group** with **Tab** (or **Ctrl+Tab**). Rename it in the node's header field to `SCR Mask Edge`.
6. **Use it.** Connect the group's Mask to the Factor of a **Color > Mix** node set to Color, with paint orange in A and steel gray in B, and the Mix result to Base Color. In Rendered view, edges turn gray with a noisy boundary; Contrast sharpens or softens it.
7. **Reuse it.** In another material, **Shift+A > Group > SCR Mask Edge**. Both materials now share the group: edit it once and both change. To keep it in an asset library for other files, right-click the group in the **Outliner** (Blender File view, **Node Groups**) and choose **Mark as Asset**.

## 8.12 Common mistakes

| Mistake | Symptom | Fix |
| --- | --- | --- |
| Layering with Mix Shader | Bakes and exports wrong; Cycles slower in blends | Mix Color, Roughness and Metallic; one Principled BSDF |
| Exporting a procedural material | A noise or mask texture shows up as base color in the engine | Bake to a texture set first; read the exported JSON |
| Per-vertex masks on sparse meshes | Masks smear across whole faces, or a whole cap goes bare | Subdivide where masks change, or bake masks to textures |
| Computing edge wear after bevelling | Weaker wear than designed | Compute masks on the design mesh, then bevel |
| Packed masks or baked data as sRGB | Masks too strong or too weak | Non-Color in Blender, sRGB off in the engine |
| Emission strength baked into PNG | Glow clamps at 1, no bloom | Bake a mask, set strength in the material |
| Measuring a render saved as PNG | Values bent by the view transform | Write OpenEXR for any render used as data |
| Renaming group sockets | Scripts and links silently disconnect | Treat socket names as an API; version the library |
| Non-tiling texture in box projection | A visible seam every repeat | Make tileable textures (FFT noise, offset and heal) |
| Relying on an extension the engine ignores | Glass turns opaque, emission dims | Check the importer's supported extensions; keep a core fallback |

## 8.13 Pro tips

- Keep the library in its own .blend marked as assets, and link (not append) it into level files so edits propagate (chapter 19 covers asset libraries).
- Give every group a version suffix in a custom property, not its name, and print the library's versions in your validation script.
- Build a "material ball" scene with the same five props, lights and camera, and render every variant there after each library change. Visual diffs catch what node reviews miss.
- Use one Grain input for every mask in a material so features line up: chips, rust and dirt start in the same places, which reads as history rather than noise.
- Store up to four masks in one color attribute (R wear, G grime, B rust bias, A spare). It exports as `COLOR_0` everywhere.
- When a bake looks different from the procedural render, bake each channel as emission and compare in the Image Editor; the faulty channel is usually obvious within a minute.

## Exercises

1. **A fifth variant.** Add a `M_Scrap_Hazmat` variant (yellow paint, heavy dirt, almost no rust) to `ch08_library.py` and a fifth column of props. Render the figure again and report the node counts.
2. **Rust drips.** Write an `SCR Mask Drip` group that creates vertical streaks below edges: stretch a Noise texture along Z (Mapping scale X 20, Y 20, Z 1), multiply by the height mask inverted, and add it to the rust mask. Show the change in rust coverage on the bare barrel by baking the rust mask before and after as emission and printing the mean.
3. **Box projection blend.** In the UI, set `SCR Grain`'s Blend to 0, 0.3 and 0.8 and render a close-up of a crate corner each time. Describe the seam at each setting and pick a value for rocks and one for crates.
4. **Masks in vertex colors.** Write a script that bakes nothing, but packs `wear` into R and `Grime` into G of a new `COLOR_0` color attribute on the barrel, exports glTF, and verifies from the JSON and binary buffer that the colors arrived unchanged (within 1/255).
5. **Engine translation by hand.** Using the table in 8.10, write down the import settings and material slots for the baked hazard barrel in one engine you use (texture types, sRGB, channel layout, alpha), including any channel you must repack. If you have the engine installed, import `work/ch08_baked.gltf` and compare it with `work/ch08_baked.png`.
