# Chapter 20: Capstone: building Scrapyard Outpost end to end


Nineteen chapters each solved one part of the job: a pinned production setup, Geometry Nodes that behave like tools, bakes that survive the engine, rigs that animators trust, a validator that catches broken assets, a library that a team can share. A game needs all of them at once, in the right order, with numbers that add up. This chapter assembles a compact, playable tile of Scrapyard Outpost from an empty scene: a terrain tile, a small outpost from the modular kit, a Geometry Nodes scrap scatter, the Scavenger with a deform rig and a looping idle, and a sun and sky. Then it ships the tile the way a studio would: validate against a written policy, export one `.glb` for the engine, read the file back to measure the budget, export the character as FBX for the engines that prefer it, and render a hero image for the review.

Everything is scripted, so the whole tile rebuilds in about two seconds and ships in about two more. That is the real lesson of the capstone. A level that can be rebuilt and re-measured at any moment is a level whose budget never surprises anyone, and whose fixes land in one place rather than in forty copies.

## 20.1 The brief and the budget

A budget is written before anything is built. It turns "keep it light" into numbers that a script can check, and it tells every artist how much of the tile is theirs. This tile is one 24 by 24 m piece of a larger level, seen from a third-person camera, on a mid-range PC or a handheld. The numbers below are this project's choices, in the same spirit as the character budgets of chapter 6: an art director's numbers, not engine limits.

| Item | Budget | What it covers and why |
| --- | --- | --- |
| Triangles, whole tile | 50,000 | Everything in view at once. Leaves room for the Walker (book one), gameplay props and VFX on top |
| Materials | 6 | Each material is at least one draw call per mesh that uses it, and one shader variant to compile |
| Textures | 6 | One texture set per material family; the kit shares one trim texture, as book one's trim sheet crate did |
| Texture memory, BC7 with mips | 8 MB | BC7 stores 1 byte per pixel; a full mip chain adds one third |
| Draw calls, before engine batching | 40 | One per mesh per material. Engines batch or instance repeats, but the budget assumes they do not |
| Bones per character | 75 | Chapter 6 gives 40 to 70 deform bones for a third-person player character; 75 is the hard cap |
| `.glb` file size | 10 MB | Download and patch size, and a quick signal that something heavy slipped in |

Two rules make the table work. **Measure what the engine receives**, not what Blender shows: the budget report in section 20.6 reads the exported file. **Keep the budget in one place**: the shipping script holds it as a dictionary, and the same numbers could feed the Outpost Tools panel (chapter 17) and the validator's per-asset budgets (chapter 18).

## 20.2 The build order, and where each step comes from

The capstone touches every part of the book. The order matters: each step needs the one before it, and the checks come last only because they check everything.

| Step | What happens here | Where it was taught |
| --- | --- | --- |
| Project and scene | Metric units, 24 fps, relative paths, textures next to the `.blend` | Chapter 1 (production setup), chapter 19 (paths) |
| Textures and materials | Tileable value-noise textures, one Principled BSDF per material | Chapter 8 (advanced materials) |
| Kit | Wall, door wall, floor and corner pillar on the 2 m grid, box-projected UVs | The modular kit chapter; book one's trim sheets |
| Door | A boolean cut cleaned for export: no n-gons, no empty material slot | Chapter 4 (procedural assets), chapter 18 (rules) |
| Terrain | A 48 by 48 quad grid with a flat pad under the outpost | The terrain and scatter chapter |
| Scrap scatter | Distribute on flat ground outside a radius, pick one of three pieces, realize | Chapters 2 and 3 (fields, selections), chapter 4 (realize or instance) |
| The Scavenger | Base mesh and deform skeleton, automatic weights | The character topology chapter, chapter 11 (deform layer), chapter 12 (weights) |
| One action | A 48-frame idle loop keyed on the deform bones | Chapter 13 (actions, slots, loops) |
| Light | Sun and sky for the level, a fill for the hero shot | Chapter 16 (rendering) |
| Validation | Chapter 18's rules, with a project policy for terrain | Chapter 18 |
| Export and read-back | `.glb` for Godot and the web, FBX for Unity and Unreal | Chapters 13 and 18 |
| Review package | Budget report as JSON, a hero render | Chapters 16 and 19 |

Not everything from the book is in the tile, on purpose. The sculpted and baked high-poly detail of chapters 6 and 7, the face rig of chapter 12, the destructible wall and banner of chapter 14 and the flipbooks of the VFX chapter would each add an asset with its own export path. Section 20.12 shows where they plug in.

## 20.3 The parts, as functions

The capstone code is split in two. `ch20_parts.py` makes things: textures, materials, kit pieces, scrap pieces and the scatter node tree. `ch20_build.py` places things. The split mirrors how a team works: the parts belong to the kit and props owners, the placement belongs to the level designer, and either can change without touching the other.

```python
# file: ch20_parts.py
"""Chapter 20: the parts of Scrapyard Outpost, as functions. Imported by ch20_build.py.

Texture recipes, materials, kit pieces on the 2 m grid, three scrap pieces and the
Geometry Nodes scatter. Every function builds data; none places anything in the level.
"""
import math
import os
import bpy
import bmesh
import numpy as np
from mathutils import Matrix
import adv_common as C

rng = np.random.default_rng(20)          # one seed for every texture: same files every run


# ---------------------------------------------------------------- textures (chapters 8, 19)
def texture(root, name, size, rgb_fn):
    """Write a PNG into root/textures and use it by a // relative path (chapter 19)."""
    y, x = np.mgrid[0:size, 0:size] / size
    rgb = np.clip(rgb_fn(x, y), 0, 1)
    px = np.concatenate([rgb, np.ones((size, size, 1))], axis=2).astype(np.float32)
    img = bpy.data.images.new(name, size, size)
    img.pixels.foreach_set(px.ravel())
    img.filepath_raw = os.path.join(root, "textures", name + ".png")
    img.file_format = 'PNG'
    img.save()
    img.source, img.filepath = 'FILE', "//textures/" + name + ".png"
    return img


def value_noise(size, cells_x, cells_y=None):
    """Smooth random values on a grid that wraps, so the texture tiles without seams."""
    cells_y = cells_y or cells_x
    grid = rng.random((cells_y, cells_x))
    u = np.arange(size) * cells_x / size
    v = np.arange(size) * cells_y / size
    i, j = u.astype(int), v.astype(int)
    fu, fv = (u - i) ** 2 * (3 - 2 * (u - i)), (v - j) ** 2 * (3 - 2 * (v - j))
    a = grid[j][:, i] * (1 - fu) + grid[j][:, (i + 1) % cells_x] * fu
    b = grid[(j + 1) % cells_y][:, i] * (1 - fu) + grid[(j + 1) % cells_y][:, (i + 1) % cells_x] * fu
    return a * (1 - fv[:, None]) + b * fv[:, None]


def fbm(size, base=4, octaves=5):
    n = sum(value_noise(size, base * 2 ** k) * 0.5 ** k for k in range(octaves))
    return (n / sum(0.5 ** k for k in range(octaves)))[..., None]


def mix(c0, c1, t):
    return np.array(c0) * (1 - t) + np.array(c1) * t


def trim(x, y):
    """Corrugated painted panels, 1 m tall at the kit's 0.5 UV/m, with rust and streaks."""
    rust = np.clip((fbm(1024, 4) - 0.48) * 6, 0, 1)
    streak = value_noise(1024, 48, 3)[..., None]                    # long vertical runs
    rib = 0.88 + 0.12 * np.cos(x * 2 * np.pi * 32)[..., None]       # 32 ribs per 2 m
    seam = np.where((np.abs(y * 2 - np.round(y * 2)) < 0.006)[..., None], 0.35, 1.0)
    paint = mix((0.30, 0.33, 0.29), (0.36, 0.38, 0.33), fbm(1024, 2))
    col = mix(paint, (0.42, 0.22, 0.10), np.maximum(rust, 0.6 * (streak > 0.72)))
    return col * rib * seam


def dirt(x, y):
    n, grit = fbm(1024, 6), value_noise(1024, 256)[..., None]
    return mix((0.24, 0.20, 0.15), (0.40, 0.33, 0.24), n) * (0.85 + 0.25 * grit)


def scrap(x, y):
    return mix((0.50, 0.24, 0.09), (0.16, 0.12, 0.10), np.clip((fbm(512, 8) - 0.4) * 3, 0, 1))


# ---------------------------------------------------------------- materials (chapter 8)
def material(name, img=None, rgb=(1, 1, 1), rough=0.6, metal=0.0):
    m = C.bsdf_color(bpy.data.materials.new(name), rgb, rough, metal)
    m.use_backface_culling = True                     # engines cull backfaces (chapter 18)
    if img:
        t = m.node_tree.nodes.new("ShaderNodeTexImage")
        t.image = img
        m.node_tree.links.new(t.outputs["Color"], m.node_tree.nodes["Principled BSDF"].inputs[0])
    return m


# ---------------------------------------------------------------- kit (modular kit chapter)
def box_uv(bm, scale):
    uv = bm.loops.layers.uv.verify()
    for f in bm.faces:
        ax = max(range(3), key=lambda i: abs(f.normal[i]))
        a, b = [i for i in range(3) if i != ax]
        for l in f.loops:
            l[uv].uv = (l.vert.co[a] * scale, l.vert.co[b] * scale)


def block(bm, size, center):
    geom = bmesh.ops.create_cube(bm, size=1.0)["verts"]
    bmesh.ops.scale(bm, vec=size, verts=geom)
    bmesh.ops.translate(bm, vec=center, verts=geom)


def kit_piece(name, parts, mat, coll, uv=0.5):
    bm = bmesh.new()
    for size, center in parts:
        block(bm, size, center)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    box_uv(bm, uv)
    ob = C.mesh_object(name, bm, coll)
    ob.data.materials.append(mat)
    return ob

def door_piece(name, mat, coll, width=1.2, height=2.2):
    """A 2 m wall with an opening, cut by a boolean and cleaned for export."""
    door = kit_piece(name, [((2, 0.2, 3), (0, 0, 1.5))], mat, coll)
    bm = bmesh.new()                                       # the cutter is one closed box,
    block(bm, (width, 1.0, height), (0, 0, height / 2 - 0.01))   # so the cut is clean
    cutter = C.mesh_object("cutter", bm)
    cut = door.modifiers.new("Door", 'BOOLEAN')
    cut.operation, cut.object = 'DIFFERENCE', cutter
    C.apply_all_modifiers(door)
    bpy.data.objects.remove(cutter)
    bm = bmesh.new()
    bm.from_mesh(door.data)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])  # the cut
    box_uv(bm, 0.5)                                        # left two n-gons; re-project UVs
    bm.to_mesh(door.data)
    bm.free()
    while None in list(door.data.materials):               # the boolean added an empty slot
        door.data.materials.pop(index=list(door.data.materials).index(None))
    door.data.name = name                                  # applying made a new ".001" mesh
    return door


# ---------------------------------------------------------------- scrap pieces (chapter 4)
def scrap_plate(bm):
    block(bm, (0.6, 0.4, 0.03), (0, 0, 0.015))


def scrap_pipe(bm):
    v = bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.06, radius2=0.06,
                              depth=0.8)["verts"]
    bmesh.ops.rotate(bm, verts=v, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 2, 3, 'Y'))
    bmesh.ops.translate(bm, vec=(0, 0, 0.06), verts=v)          # lying on the ground


def scrap_gear(bm):
    v = bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.25, radius2=0.25,
                              depth=0.05)["verts"]
    bmesh.ops.translate(bm, vec=(0, 0, 0.025), verts=v)

def scrap_pieces(mat, coll):
    out = []
    for name, maker in (("SM_Scrap_Plate", scrap_plate), ("SM_Scrap_Pipe", scrap_pipe),
                        ("SM_Scrap_Gear", scrap_gear)):
        bm = bmesh.new()
        maker(bm)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])  # no n-gons
        box_uv(bm, 1.0)
        ob = C.mesh_object(name, bm, coll)
        ob.data.materials.append(mat)
        out.append(ob)
    return out


# ---------------------------------------------------------------- GN scatter (chapters 2 and 3)
def sock(node, name, out=False, kind=None):
    pool = node.outputs if out else node.inputs
    return next(s for s in pool if s.name == name and s.enabled and (kind is None or s.type == kind))


def gn_scatter(scrap_coll, density=0.8, clear_radius=5.0):
    t = bpy.data.node_groups.new("GN_ScrapScatter", "GeometryNodeTree")
    t.is_modifier = True
    t.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    for nm, val in (("Density", density), ("Clear Radius", clear_radius)):
        t.interface.new_socket(nm, in_out="INPUT", socket_type="NodeSocketFloat").default_value = val
    t.interface.new_socket("Seed", in_out="INPUT", socket_type="NodeSocketInt").default_value = 7
    t.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N, L = t.nodes.new, t.links.new
    gin, gout = N("NodeGroupInput"), N("NodeGroupOutput")
    # Selection: flat enough (normal z > 0.9) and outside the outpost's clear radius.
    normal, sep = N("GeometryNodeInputNormal"), N("ShaderNodeSeparateXYZ")
    flat = N("FunctionNodeCompare"); flat.operation = 'GREATER_THAN'
    sock(flat, "B", kind='VALUE').default_value = 0.9
    pos, length = N("GeometryNodeInputPosition"), N("ShaderNodeVectorMath")
    length.operation = 'LENGTH'
    far = N("FunctionNodeCompare"); far.operation = 'GREATER_THAN'
    both = N("FunctionNodeBooleanMath"); both.operation = 'AND'
    L(normal.outputs["Normal"], sep.inputs["Vector"])
    L(sep.outputs["Z"], sock(flat, "A", kind='VALUE'))
    L(pos.outputs["Position"], length.inputs[0])
    L(length.outputs["Value"], sock(far, "A", kind='VALUE'))
    L(gin.outputs["Clear Radius"], sock(far, "B", kind='VALUE'))
    L(flat.outputs["Result"], both.inputs[0])
    L(far.outputs["Result"], both.inputs[1])
    dist = N("GeometryNodeDistributePointsOnFaces")
    L(gin.outputs["Geometry"], dist.inputs["Mesh"])
    L(both.outputs[0], dist.inputs["Selection"])
    L(gin.outputs["Density"], sock(dist, "Density"))
    L(gin.outputs["Seed"], dist.inputs["Seed"])
    # Instances: pick one of the three scrap pieces at random, random yaw and size.
    info = N("GeometryNodeCollectionInfo")
    info.inputs["Collection"].default_value = scrap_coll
    info.inputs["Separate Children"].default_value = True
    info.inputs["Reset Children"].default_value = True
    pick = N("FunctionNodeRandomValue"); pick.data_type = 'INT'
    sock(pick, "Max", kind='INT').default_value = 2
    yaw = N("FunctionNodeRandomValue"); yaw.data_type = 'FLOAT'
    sock(yaw, "Max", kind='VALUE').default_value = 2 * math.pi
    sock(yaw, "Seed", kind='INT').default_value = 3
    size = N("FunctionNodeRandomValue"); size.data_type = 'FLOAT'
    sock(size, "Min", kind='VALUE').default_value = 0.7
    sock(size, "Max", kind='VALUE').default_value = 1.4
    sock(size, "Seed", kind='INT').default_value = 5
    euler, rot = N("ShaderNodeCombineXYZ"), N("FunctionNodeEulerToRotation")
    L(sock(yaw, "Value", out=True, kind='VALUE'), euler.inputs["Z"])
    L(euler.outputs["Vector"], rot.inputs["Euler"])
    inst = N("GeometryNodeInstanceOnPoints")
    L(dist.outputs["Points"], inst.inputs["Points"])
    L(info.outputs["Instances"], inst.inputs["Instance"])
    inst.inputs["Pick Instance"].default_value = True
    L(sock(pick, "Value", out=True, kind='INT'), inst.inputs["Instance Index"])
    L(rot.outputs["Rotation"], inst.inputs["Rotation"])
    L(sock(size, "Value", out=True, kind='VALUE'), inst.inputs["Scale"])
    # Realize: one mesh, one material, one draw call for the whole scatter.
    real = N("GeometryNodeRealizeInstances")
    L(inst.outputs["Instances"], real.inputs["Geometry"])
    L(real.outputs["Geometry"], gout.inputs["Geometry"])
    return t
```

Points worth noticing:

1. **Tileable textures from code.** `value_noise()` interpolates random values on a grid whose last column wraps to the first (`(i + 1) % cells_x`), so the texture tiles without a seam. `fbm()` sums five octaves at halving strength, the usual fractal noise. One seeded generator (`default_rng(20)`) makes every run write identical PNG files, which matters for Git LFS (chapter 19): a texture that changes bytes on every build is committed again on every build.
2. **Texel density is designed, not measured afterwards.** The kit's box projection maps 2 m to one UV unit, so the 1024 px trim gives 512 px/m. The trim's corrugation has 32 ribs per texture, one every 6.25 cm, and the panel seams fall every 1 m. The terrain tiles every 3 m, which gives 341 px/m: lower, because the ground is seen at a grazing angle.
3. **`use_backface_culling` is on** for every material, so the viewport shows what the engine will draw: a face pointing the wrong way disappears here instead of in the game.
4. **The door is cleaned after the boolean.** The cut leaves two n-gons and an empty material slot, and applying the modifier replaces the mesh with a new one called `SM_Wall_Door_2m.001`. The function triangulates the n-gons, re-projects the UVs, removes the empty slot and restores the mesh name, because the glTF exporter writes mesh names into the file and engines show them.
5. **The scatter is a contract, as chapter 4 defined it.** Its inputs are density, clear radius and seed, with safe defaults. The selection is a field built from two comparisons: flat ground (normal Z above 0.9) and outside the clear radius (chapter 2). The output is **realized**: the three scrap pieces share one material, so a realized scatter is one mesh and one draw call, while instances would be exported as many separate nodes (chapter 4, section 4.10).

## 20.4 Assembling the level

```python
# file: ch20_build.py
"""Chapter 20: assemble a compact Scrapyard Outpost level from nothing.

Terrain tile, modular kit on the 2 m grid, a Geometry Nodes scrap scatter, the
Scavenger with a deform rig and one looping action, a sun and a sky.
Saves work/ch20/outpost.blend with its textures in work/ch20/textures/.
"""
import math
import os
import bpy
import bmesh
from mathutils import Quaternion
import adv_common as C
import ch20_parts as K

ROOT = C.work("ch20")
os.makedirs(os.path.join(ROOT, "textures"), exist_ok=True)
scene = C.reset()
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "outpost.blend"))  # for // paths


def collection(name):
    c = bpy.data.collections.new(name)
    scene.collection.children.link(c)
    return c


# Sources (kit and scrap) live in their own collections; LEVEL holds only placements.
KIT, SCRAP, LEVEL = collection("KIT"), collection("SCRAP_SRC"), collection("LEVEL")

# ---------------------------------------------------------------- textures and materials
T_TRIM = K.texture(ROOT, "T_Trim_BaseColor", 1024, K.trim)       # 512 px/m on the kit
T_TERR = K.texture(ROOT, "T_Terrain_BaseColor", 1024, K.dirt)    # 341 px/m, tiles every 3 m
T_SCRAP = K.texture(ROOT, "T_Scrap_BaseColor", 512, K.scrap)
M_TRIM = K.material("M_Trim", T_TRIM, metal=0.5)
M_TERR = K.material("M_Terrain", T_TERR, rough=0.9)
M_SCRAP = K.material("M_Scrap", T_SCRAP, rough=0.7, metal=0.6)
M_SUIT = K.material("M_Suit", None, (0.45, 0.26, 0.04), 0.7)   # flight orange reads on gray

# ---------------------------------------------------------------- kit (modular kit chapter)
wall = K.kit_piece("SM_Wall_2m", [((2, 0.2, 3), (0, 0, 1.5))], M_TRIM, KIT)
door = K.door_piece("SM_Wall_Door_2m", M_TRIM, KIT)
floor = K.kit_piece("SM_Floor_2m", [((2, 2, 0.2), (0, 0, 0.1))], M_TRIM, KIT)
pillar = K.kit_piece("SM_Pillar_Corner", [((0.2, 0.2, 3.2), (0, 0, 1.6))], M_TRIM, KIT)


# The outpost: a 3 x 3 floor, 12 walls and 4 corner pillars on the 2 m grid, sharing
# four meshes. Walls stand on the ground outside the 0.2 m slab, so nothing floats.
def place(src, loc, rot_z=0.0):
    ob = C.link(bpy.data.objects.new(src.name.replace("SM_", "LV_") + f"_{len(LEVEL.objects):02d}",
                                     src.data), LEVEL)
    ob.location, ob.rotation_euler.z = loc, math.radians(rot_z)
    return ob


for i in (-2, 0, 2):
    for j in (-2, 0, 2):
        place(floor, (i, j, 0))
    place(wall, (i, 3.1, 0))                             # north
    place(door if i == 0 else wall, (i, -3.1, 0))         # south, door in the middle
    place(wall, (-3.1, i, 0), 90)                         # west
    place(wall, (3.1, i, 0), 90)                          # east
for x in (-3.1, 3.1):                                     # pillars close the corner gaps
    for y in (-3.1, 3.1):
        place(pillar, (x, y, 0))

# ---------------------------------------------------------------- terrain (terrain chapter)
bm = bmesh.new()
bmesh.ops.create_grid(bm, x_segments=48, y_segments=48, size=12.0)    # a 24 m tile
for v in bm.verts:
    x, y = v.co.x, v.co.y
    r = math.hypot(x, y)
    hills = 0.6 * math.sin(x * 0.45) * math.cos(y * 0.38) + 0.25 * math.sin(x * 1.3 + y * 0.9)
    pad = min(1.0, max(0.0, (r - 5.0) / 3.0))                       # flat under the outpost
    v.co.z = hills * pad * pad * (3 - 2 * pad) - 0.02
K.box_uv(bm, 1 / 3)                                                   # 1 UV unit = 3 m
terrain = C.mesh_object("TR_Terrain_Tile", bm, LEVEL)
terrain.data.materials.append(M_TERR)
terrain.data.shade_smooth()

# ---------------------------------------------------------------- scrap scatter (chapters 2 to 4)
K.scrap_pieces(M_SCRAP, SCRAP)
# Level dressing, generated per level: LV_ like the placements, checked by the budget
# report on the exported file rather than by the per-asset rules.
scatter = C.mesh_object("LV_Scrap_Scatter", terrain.data.copy(), LEVEL)
scatter.data.materials.clear()
scatter.modifiers.new("Scatter", "NODES").node_group = K.gn_scatter(SCRAP)   # realized output

# ---------------------------------------------------------------- the Scavenger (chapters 11 and 13)
body = C.make_scavenger_base("SK_Scavenger")
rig = C.make_scavenger_armature(body, "SK_Scavenger_Rig")
body.data.materials.append(M_SUIT)
bpy.ops.object.select_all(action='DESELECT')         # placeholder UVs; a real character is
body.select_set(True)                                # unwrapped by hand (chapter 6)
bpy.context.view_layer.objects.active = body
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.uv.smart_project(island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')
for ob in (body, rig):
    scene.collection.objects.unlink(ob)
    LEVEL.objects.link(ob)
rig.location, rig.rotation_euler.z = (0.9, -4.6, 0.0), math.radians(25)  # facing the yard
# One looping action: arms down from the bind T-pose, breathing chest, a slow look around.
# An arm rotation is built in armature space and moved into the bone's local space
# (the same conversion chapter 16 used for the A-pose).
act = bpy.data.actions.new("Idle_Loop")              # "Loop" in the name: Godot loops it
rig.animation_data_create().action = act


def local_rot(pb, axis, angle):
    rest = pb.bone.matrix_local.to_quaternion()
    return rest.inverted() @ Quaternion(axis, angle) @ rest


for f in range(1, 50, 4):                            # 48-frame loop: key 49 equals key 1
    t = 2 * math.pi * (f - 1) / 48
    for side, sign in (("L", 1), ("R", -1)):
        pb = rig.pose.bones[f"upper_arm.{side}"]
        pb.rotation_quaternion = local_rot(pb, (0, 1, 0), sign * math.radians(62 + 3 * math.sin(t)))
        pb.keyframe_insert("rotation_quaternion", frame=f)
    for bone, axis, amp, phase in (("chest", (1, 0, 0), 2.5, 0.0), ("head", (0, 0, 1), 14.0, 1.2)):
        pb = rig.pose.bones[bone]
        pb.rotation_quaternion = local_rot(pb, axis, math.radians(amp) * math.sin(t + phase))
        pb.keyframe_insert("rotation_quaternion", frame=f)
scene.frame_start, scene.frame_end = 1, 48

# ---------------------------------------------------------------- light (chapter 16)
sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", 'SUN'))
scene.collection.objects.link(sun)
sun.data.energy, sun.data.angle = 3.5, math.radians(3)
sun.data.color = (1.0, 0.93, 0.82)
sun.rotation_euler = (math.radians(50), 0, math.radians(35))
world = bpy.data.worlds.new("Sky")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.42, 0.52, 0.65, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.8
scene.world = world

# Exclude the sources from the view layer last: an excluded collection is not evaluated,
# so a modifier applied on an object inside it would silently do nothing.
for name in ("KIT", "SCRAP_SRC"):
    bpy.context.view_layer.layer_collection.children[name].exclude = True
bpy.ops.wm.save_mainfile()
deps = bpy.context.evaluated_depsgraph_get()
print(f"Level objects: {len(LEVEL.objects)} | kit meshes: {len(KIT.objects)} | "
      f"scrap sources: {len(SCRAP.objects)} | textures: {[i.name for i in bpy.data.images]}")
print(f"Scatter: {C.tri_count(scatter):,} triangles from "
      f"{len(scatter.evaluated_get(deps).data.polygons):,} faces | terrain {C.tri_count(terrain):,}")
print(f"Kit: {', '.join(f'{o.name} {len(o.data.polygons)} faces' for o in KIT.objects)}")
print(f"Scavenger: {C.tri_count(body):,} triangles, {len(rig.data.bones)} bones, action "
      f"{act.name} {int(act.frame_range[0])}-{int(act.frame_range[1])}")
print("Saved work/ch20/outpost.blend; image paths:", sorted({i.filepath for i in bpy.data.images}))
```
```text
Level objects: 29 | kit meshes: 4 | scrap sources: 3 | textures: ['T_Scrap_BaseColor', 'T_Terrain_BaseColor', 'T_Trim_BaseColor']
Scatter: 11,188 triangles from 7,698 faces | terrain 4,608
Kit: SM_Wall_2m 6 faces, SM_Wall_Door_2m 20 faces, SM_Floor_2m 6 faces, SM_Pillar_Corner 6 faces
Scavenger: 1,404 triangles, 17 bones, action Idle_Loop 1-49
Saved work/ch20/outpost.blend; image paths: ['//textures/T_Scrap_BaseColor.png', '//textures/T_Terrain_BaseColor.png', '//textures/T_Trim_BaseColor.png']
```

What the output shows, and the decisions behind it:

- **29 level objects, 4 kit meshes.** Nine floors, eleven walls, one door wall and four pillars are 25 objects that share 4 meshes. Placements are prefixed `LV_` and live in the `LEVEL` collection; sources live in `KIT` and `SCRAP_SRC`. The export selects `LEVEL` only, so the sources never ship twice.
- **Excluded source collections are still usable.** `KIT` and `SCRAP_SRC` are excluded from the view layer at the end, so they do not render or export. Collection Info still reads `SCRAP_SRC`, so the scatter works. The exclusion comes last for a reason given in the code: an object in an excluded collection is not evaluated, and applying a modifier on it silently does nothing.
- **Nothing floats.** The first version stood the walls on the 0.2 m floor slab, but they sit outside its edge, which left a 22 cm gap under every wall. They now stand on the ground, and corner pillars fill the 20 by 20 cm gaps where two wall runs meet. Look at the level from a low angle before you trust a grid.
- **The scatter is the heaviest object**: 11,188 triangles from 7,698 faces (gears and pipe caps are triangulated fans). It is named `LV_Scrap_Scatter` because it is level dressing, generated per level, not a reusable asset. Its budget is checked by the report on the exported file (section 20.6), not by the per-asset rules.
- **The terrain is 4,608 triangles** for 24 m: 0.5 m quads. That is enough for gentle hills; a playable terrain needs denser sampling or an engine heightmap (the terrain and scatter chapter).
- **The Scavenger is 1,404 triangles and 17 bones**, chapter 6's crowd-level stand-in. Its UVs come from Smart UV Project, a placeholder that chapter 6 replaces with a hand layout.
- **The idle is a true loop.** Keys sit every 4 frames from 1 to 49, and frame 49 equals frame 1, so the clip covers 48 frames (2.0 s at 24 fps). The arm rotation is built in armature space and moved into each bone's local space, the conversion chapter 16 used for its A-pose; that way, "62 degrees down" means down whatever the bone's roll. The action's name ends in `Loop` for a reason explained in section 20.7.

## 20.5 Shipping: validate, export, read back

The shipping script is the one a build server runs. It opens the saved level, validates, exports, measures and writes a report, and its exit code tells CI whether the tile shipped (chapter 18, section 18.7).

```python
# file: ch20_ship.py
"""Chapter 20: validate the outpost's assets, export the level as .glb, report the budget.

Uses the chapter 18 rule set and export profiles. Needs ch20_build.py first.
Exit codes follow chapter 18: 0 shipped, 1 validation failed or over budget.
"""
import contextlib
import io
import json
import os
import struct
import bpy
import re
import adv_common as C
import ch18_rules as R
import ch18_pipeline as P

ROOT = C.work("ch20")
GLB = os.path.join(ROOT, "build", "godot", "scrapyard_outpost.glb")
BUDGET = {"triangles": 50_000, "materials": 6, "textures": 6, "texture_mb_bc7": 8.0,
          "draw_calls": 40, "bones": 75, "glb_mb": 10.0}

bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT, "outpost.blend"))
level = bpy.data.collections["LEVEL"]

# 1. Asset validation: every unique asset, at its source, with the chapter 18 rules.
assets = (list(bpy.data.collections["KIT"].objects) + list(bpy.data.collections["SCRAP_SRC"].objects)
          + [bpy.data.objects["TR_Terrain_Tile"], bpy.data.objects["SK_Scavenger"]])


def run_validation(label, rules):
    rep = R.validate(assets, R.used_images(assets), rules=rules)
    print(f"{label}: {len(assets)} assets, {rep['summary']} -> {'PASS' if rep['passed'] else 'FAIL'}")
    for f in rep["findings"]:
        print(f"  {f['severity']:7s} {f['item']:18s} {f['rule']:15s} {f['message']}")
    return rep


run_validation("Studio defaults", R.ALL_RULES)


# The outpost's policy: terrain tiles are a category of their own. They get the TR_
# prefix, a 12,000-triangle budget, and their open border is not a fault.
class ManifoldExceptTerrain(R.Manifold):
    def check(self, ob):
        return () if ob.name.startswith("TR_") else super().check(ob)


R.NAME = re.compile(r"^(SM|SK|TR|UCX|COL)_[A-Z][A-Za-z0-9]*(_[A-Za-z0-9]+)*$")
R.BUDGETS["TR"] = 12_000
rules = [ManifoldExceptTerrain() if r.id == "non_manifold" else r for r in R.ALL_RULES]
report = run_validation("Outpost policy", rules)
R.save_report(report, os.path.join(ROOT, "validation.json"))
if not report["passed"]:
    sys.exit(1)                                       # never ship over a failed validation

# 2. Export the level: everything visible in LEVEL, modifiers applied, the idle loop.
os.makedirs(os.path.dirname(GLB), exist_ok=True)
bpy.ops.object.select_all(action='DESELECT')
for ob in level.objects:
    ob.select_set(True)
bpy.context.view_layer.objects.active = bpy.data.objects["SK_Scavenger_Rig"]
with contextlib.redirect_stdout(io.StringIO()):
    # The action starts on frame 1. Without slide-to-zero its keys start at 1/24 s, and
    # an engine that loops from 0 holds the first pose for an extra frame (section 20.6).
    bpy.ops.export_scene.gltf(filepath=GLB, export_format='GLB', use_selection=True,
                              export_apply=True, export_yup=True, export_animations=True,
                              export_anim_slide_to_zero=True, export_skins=True,
                              export_tangents=True, export_lights=False)

# 3. Read the file back: the budget is what the engine receives, not what Blender shows.
with open(GLB, "rb") as f:
    f.read(12)
    n, _ = struct.unpack("<II", f.read(8))
    gl = json.loads(f.read(n))
used_meshes = [nd["mesh"] for nd in gl["nodes"] if "mesh" in nd]
tris = 0
for m in used_meshes:
    for prim in gl["meshes"][m]["primitives"]:
        tris += gl["accessors"][prim["indices"]]["count"] // 3
draw_calls = sum(len(gl["meshes"][m]["primitives"]) for m in used_meshes)
batched = len({(m, p.get("material")) for m in used_meshes for p in gl["meshes"][m]["primitives"]})
images = [bpy.data.images[i["name"]] for i in gl.get("images", [])]
px = sum(i.size[0] * i.size[1] for i in images)
mb = lambda bytes_per_px: px * bytes_per_px * 4 / 3 / 2**20      # 4/3 for the mip chain
bones = max(len(s["joints"]) for s in gl.get("skins", [{"joints": []}]))
times = lambda a: [gl["accessors"][smp["input"]] for smp in a["samplers"]]
anims = [(a["name"], len(a["channels"]), min(t["min"][0] for t in times(a)),
          round(max(t["max"][0] for t in times(a)), 3)) for a in gl.get("animations", [])]
glb_mb = os.path.getsize(GLB) / 2**20

rows = [("Triangles (whole tile)", tris, BUDGET["triangles"]),
        ("Materials", len(gl.get("materials", [])), BUDGET["materials"]),
        ("Textures", len(images), BUDGET["textures"]),
        ("Texture memory, BC7 + mips (MB)", round(mb(1), 1), BUDGET["texture_mb_bc7"]),
        ("Draw calls before batching", draw_calls, BUDGET["draw_calls"]),
        ("Bones per character", bones, BUDGET["bones"]),
        ("GLB file size (MB)", round(glb_mb, 2), BUDGET["glb_mb"])]
print(f"Wrote build/godot/{os.path.basename(GLB)}: {len(gl['nodes'])} nodes, "
      f"{len(gl['meshes'])} meshes, animations (name, channels, start s, end s) {anims}")
print(f"{'Budget item':34s} {'actual':>9s} {'budget':>9s}")
for label, actual, budget in rows:
    print(f"{label:34s} {actual:>9} {budget:>9}  {'ok' if actual <= budget else 'OVER'}")
print(f"Texture memory uncompressed RGBA8 + mips: {mb(4):.1f} MB | draw calls if the engine "
      f"batches identical mesh+material pairs: {batched}")
by_obj = sorted(((C.tri_count(o), o.name) for o in level.objects if o.type == 'MESH'), reverse=True)
print("Heaviest objects:", ", ".join(f"{n} {t:,}" for t, n in by_obj[:4]))

# 4. The character again as FBX for Unity and Unreal, with chapter 18's profiles: both
#    engines' animation systems are fed from FBX more often than from glTF (section 20.7).
bpy.ops.object.select_all(action='DESELECT')
for name in ("SK_Scavenger", "SK_Scavenger_Rig"):
    bpy.data.objects[name].select_set(True)
for prof in ("unity", "unreal"):
    out = os.path.join(ROOT, "build", prof, "SK_Scavenger.fbx")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with contextlib.redirect_stdout(io.StringIO()):
        # One take per action, named after it. The default "Scene" take came back
        # shifted to frames 2-49 when this script was first written (section 20.6).
        bpy.ops.export_scene.fbx(filepath=out, use_selection=True, bake_anim=True,
                                 bake_anim_use_all_actions=True, bake_anim_use_nla_strips=False,
                                 **P.PROFILES[prof]["fbx"])
    print(f"Wrote build/{prof}/SK_Scavenger.fbx: {os.path.getsize(out) / 1024:.0f} KB")

# Read one back in an empty scene: a file that does not round-trip will not import elsewhere.
bpy.ops.wm.read_factory_settings(use_empty=True)
with contextlib.redirect_stdout(io.StringIO()):
    bpy.ops.import_scene.fbx(filepath=os.path.join(ROOT, "build", "unity", "SK_Scavenger.fbx"))
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
acts = [(a.name, tuple(int(v) for v in a.frame_range)) for a in bpy.data.actions]
print(f"FBX round trip: {len(arm.data.bones)} bones, actions {acts}, "
      f"height {max(o.dimensions.z for o in bpy.data.objects if o.type == 'MESH'):.2f} m")

# 5. The budget report as data, for CI and the review package (chapter 19).
over = [label for label, actual, budget in rows if actual > budget]
with open(os.path.join(ROOT, "budget_report.json"), "w") as f:
    json.dump({"level": "scrapyard_outpost", "blender": bpy.app.version_string,
               "rows": [{"item": l, "actual": a, "budget": b} for l, a, b in rows],
               "over": over, "validation": report["summary"]}, f, indent=2)
print("Wrote budget_report.json:", "PASS" if not over else f"OVER on {over}")
sys.exit(1 if over else 0)
```
```text
Studio defaults: 9 assets, {'ERROR': 1, 'WARNING': 1, 'INFO': 0, 'fixed': 0} -> FAIL
  ERROR   TR_Terrain_Tile    naming          'TR_Terrain_Tile' does not match PREFIX_PascalName
  WARNING TR_Terrain_Tile    non_manifold    192 non-manifold edge(s): holes or shared edges
Outpost policy: 9 assets, {'ERROR': 0, 'WARNING': 0, 'INFO': 0, 'fixed': 0} -> PASS
Wrote build/godot/scrapyard_outpost.glb: 46 nodes, 7 meshes, animations (name, channels, start s, end s) [('Idle_Loop', 51, 0, 2)]
Budget item                           actual    budget
Triangles (whole tile)                 17516     50000  ok
Materials                                  4         6  ok
Textures                                   3         6  ok
Texture memory, BC7 + mips (MB)          3.0       8.0  ok
Draw calls before batching                28        40  ok
Bones per character                       17        75  ok
GLB file size (MB)                      2.61      10.0  ok
Texture memory uncompressed RGBA8 + mips: 12.0 MB | draw calls if the engine batches identical mesh+material pairs: 7
Heaviest objects: LV_Scrap_Scatter 11,188, TR_Terrain_Tile 4,608, SK_Scavenger 1,404, LV_Wall_Door_2m_11 28
Wrote build/unity/SK_Scavenger.fbx: 193 KB
Wrote build/unreal/SK_Scavenger.fbx: 193 KB
FBX round trip: 17 bones, actions [('SK_Scavenger_Rig|SK_Scavenger_Rig|Idle_Loop', (1, 49))], height 1.74 m
Wrote budget_report.json: PASS
```

**Validation with a project policy.** The first run uses chapter 18's rules exactly as written, and fails: `TR_Terrain_Tile` breaks the naming rule, because the studio rules only know `SM`, `SK`, `UCX` and `COL`, and the terrain's open border shows up as 192 non-manifold edges (48 segments on each of 4 sides). Neither is a fault in the terrain. Both are gaps in a rule set written for props.

The fix is a **policy**, not an edit to the rules: the project adds the `TR` prefix with its own 12,000-triangle budget, and a subclass of the manifold rule skips terrain tiles. The policy lives in the project's shipping script, next to the budget, where a lead can review it. The studio's rule file stays the same for every project. Exercise 2 of chapter 18 loaded such a policy from JSON; that is the next step when several projects share the rules.

Note what is validated: the nine **source** assets, not the 29 placements. Validating each placement of a wall would report the same wall eleven times, and validating the scatter's base mesh would check a copy of the terrain, not the 11,188 triangles that ship. Per-asset rules check sources; the budget report checks the assembled, exported result.

## 20.6 The budget report, and what reading the file back caught

| Item | Budget | Measured in the `.glb` | Headroom |
| --- | --- | --- | --- |
| Triangles, whole tile | 50,000 | 17,516 | 65% |
| Materials | 6 | 4 | 2 |
| Textures | 6 | 3 | 3 |
| Texture memory, BC7 with mips | 8 MB | 3.0 MB (12.0 MB as uncompressed RGBA8) | 5 MB |
| Draw calls before batching | 40 | 28 (7 if the engine batches repeats) | 12 |
| Bones per character | 75 | 17 | 58 |
| `.glb` size | 10 MB | 2.61 MB | 7.4 MB |

The tile is well inside every line, which is where a blockout-stage tile should be: the headroom belongs to the art passes that follow. Exercise 1 measures how much scrap the triangle budget would allow (a density of 3.4 per square meter, four times the current one). The numbers also show where the money goes. The scatter is 64% of the triangles. The three PNG textures are 1.4 MB, just over half of the file, and the noisy 1024 px terrain texture alone is 1.0 MB: noise is the worst case for PNG's lossless compression, one more reason engines recompress textures on import. Draw calls, not triangles, are the line that fills first in a real level: 25 of the 28 come from kit placements of 12 to 28 triangles each, which is why engines batch and instance kit pieces, and why kits are built on one shared trim material.

Three things in the run are worth a closer look.

**The animation starts at zero.** The action begins on frame 1. Without **Set All glTF Animation Starting at 0** (`export_anim_slide_to_zero`, in the exporter's **Animation > Rest & Ranges** panel), the keys in the file started at 1/24 s and ended at 2.042 s. An engine that loops the clip from 0 holds the first pose for one extra frame on every cycle, a hitch that is easy to see and hard to trace. With the option on, the clip reads 0 to 2.0 s, and frame 49 lands exactly on the loop point. The read-back prints the range, so a regression shows in the log.

**Fifty-one channels for four moving bones.** The exporter writes a channel for every bone, translation, rotation and scale, even when only four rotations move. The default **Force Keeping Channels for Bones** option keeps them, collapsed to two keys each. Exercise 2 measures the alternatives: dropping them leaves 4 channels and saves about 9 KB in this file. Keep the full set when clips are blended in the engine, and test before trimming.

**The FBX take moved by a frame.** The first version exported the character's FBX with the default single take named after the scene. Read back into Blender, the clip ran from frame 2 to 49 instead of 1 to 48. Whatever the cause, the fix is clear: **export one take per action** (`bake_anim_use_all_actions=True`), and the round trip returns `Idle_Loop` at frames 1 to 49, 17 bones, and a 1.74 m character. The take's name comes back as `SK_Scavenger_Rig|Idle_Loop` inside Blender's own `object|take` naming; rename the clip in the engine's import settings, or follow chapter 13's one-file-per-clip export.

## 20.7 Engine import checklist: Godot 4, Unity and Unreal

None of these imports was run for this book. The option names below come from each engine's current documentation (Godot's stable docs, the Unity 6.4 manual and the glTFast 6.x package docs, Unreal Engine 5.9's Interchange reference; see the references). Treat each list as the first pass of a test import, and write what you settle on into the export profiles (chapter 18).

**Godot 4: import the `.glb` as a scene.**

1. Copy `scrapyard_outpost.glb` into the project and select it in the **FileSystem** dock. The **Import** dock shows the scene options; double-click the file for the **Advanced Import Settings** dialog, with per-object options and an animation preview.
2. **Meshes > Ensure Tangents**: the file already carries tangents (`export_tangents`), which the docs recommend over generating them on import.
3. **Meshes > Generate LODs**: the docs note that not all meshes benefit. Leave it on for the scatter and terrain, and judge the 12-triangle kit pieces in the profiler.
4. **Meshes > Light Baking**: **Static Lightmaps** sets the GI mode to Static and generates UV2 on import, if the level uses baked lightmaps.
5. **Animation > FPS**: the docs recommend matching the source; set 24. **Trimming** and **Remove Immutable Tracks** remove the constant bone tracks the exporter kept (section 20.6).
6. **Looping**: clips whose names start or end with `loop` or `cycle` are imported with the loop flag set. `Idle_Loop` ends with the token, so it loops with no manual step; `Wave_Once` (exercise 5) does not.
7. **glTF > Embedded Texture Handling**: **Extract Textures** writes the embedded PNGs as separate images, so you control VRAM compression per texture.
8. **Collision**: name suffixes do the work. `-convcolonly` makes a convex shape and removes the mesh (exercise 3 builds them); `-colonly` removes the mesh and makes a static body with a triangle-mesh shape, which suits static level geometry.
9. To change the imported scene and keep the changes across re-imports, use **scene inheritance**, or an **Import Script** (`EditorScenePostImport`) that edits the scene at the end of every import.
10. Check: a wall is 2 m wide and 3 m tall, the Scavenger is 1.75 m, the idle loops without a hitch, and there are 4 materials.

**Unity: the level through glTFast, the character through FBX.**

1. Install the glTFast package (`com.unity.cloud.gltfast`) for editor import of `.glb` files. It supports URP, HDRP and the Built-in pipeline, skins and up to 4 joints per vertex.
2. Animation is the catch. glTFast's feature table lists import through the **legacy** Animation system only. Mecanim-compatible clips are partly supported: they "won't be assigned and cannot be played back without further work". For an Animator Controller, import the character from `build/unity/SK_Scavenger.fbx` instead.
3. FBX **Rig** tab: **Animation Type** **Generic** (Humanoid needs an Avatar mapping, which a 17-bone stand-in may not satisfy; check with **Configure**). **Skin Weights**: **Standard (4 Bones)**, so limit influences in Blender first (chapter 12). **Optimize Game Object** removes the transform hierarchy for speed.
4. FBX **Animation** tab: rename the clip to `Idle_Loop`, tick **Loop Time** and **Loop Pose**. An idle has no root motion, so tick **Bake into Pose** for the root transform rotation and positions (chapter 13 covers clips that do move).
5. Materials: glTFast uses its own glTF shader graphs; default Lit materials on import are marked not yet supported. For a URP project, plan the smoothness-in-alpha conversion of chapter 8.
6. Check scale against chapter 1's units table (the `unity` FBX profile uses `FBX_SCALE_ALL`), the character's forward direction, and the loop.

**Unreal Engine: Interchange for both.**

1. **File > Import Into Level** takes `.glb`, `.gltf` and FBX and places the scene in the open level. Importing into the Content Browser (drag the file in) makes assets without placing them.
2. **Common > Offset Uniform Scale**: leave it at 1 and check sizes, because Unreal measures in centimeters. The 3 m wall must read 300 units.
3. **Static Meshes > Combine Static Meshes**: off, so kit pieces stay separate assets that the engine can instance.
4. **Static Meshes > Collision > Import Collision According to Mesh Name** recognizes `UBX_`, `UCP_`, `USP_` and `UCX_` prefixes. The `unreal` FBX profile of chapter 18 keeps `UCX_<RenderMeshName>_##` hulls for exactly this.
5. **Static Meshes > Build**: decide **Build Nanite**, **Generate Lightmap UVs** and **Min Lightmap Resolution** per project.
6. **Skeletal Meshes**: **Create Physics Asset** if none exists; **Bone Influence Limit** follows the project setting when left at 0.
7. **Animations**: **Animation Length** **Animation Time**; leave **Use 30Hz to Bake Bone Animation** off for 24 fps clips, or set **Custom Bone Animation Sample Rate**.
8. **Materials > Material Import** **Import as Material Instance** keeps one parent material per family. **Textures > Flip Normal Map Green Channel** matters when normal maps arrive: Unreal expects the opposite green channel to Blender (chapter 7).
9. Check: sizes in centimeters, the skeleton has 17 bones, the idle loops, collision shows in the static mesh editor.

## 20.8 The hero render

A capstone ends with an image the team can put on a review page. The hero script renders the tile exactly as exported: same meshes, same materials, the Scavenger posed by frame 13 of the idle. It adds only a camera and a cool fill light, the chapter 16 recipe reduced to one shot.

```python
# file: ch20_hero.py
"""Chapter 20: the hero render of the finished outpost (chapter 16's craft, one shot).

Needs work/ch20/outpost.blend from ch20_build.py. Renders the level as exported:
same meshes, same materials, the Scavenger posed by its idle loop.
"""
import math
import time
import bpy
import numpy as np
import adv_common as C

bpy.ops.wm.open_mainfile(filepath=C.work("ch20/outpost.blend"))
s = bpy.context.scene
s.frame_set(13)                                    # a quarter into the loop: arms mid-sway

# Camera: low and wide-ish (35 mm), three-quarter view from the yard, so the
# terrain, the scatter, the door and the character all read in one frame.
cam = C.link(bpy.data.objects.new("CAM_Hero", bpy.data.cameras.new("CAM_Hero")))
cam.data.lens = 35
cam.location = (5.2, -10.8, 2.1)
C.look_at(cam, (0.2, -2.6, 1.15))
cam.data.dof.use_dof = True
cam.data.dof.focus_object = bpy.data.objects["SK_Scavenger"]
cam.data.dof.aperture_fstop = 5.6                  # the outpost softens only slightly
s.camera = cam

# A cool fill from the camera side lifts the shadow side of the character without
# flattening the sun's direction (chapter 16: key, fill, then rim).
fill = C.link(bpy.data.objects.new("Fill", bpy.data.lights.new("Fill", 'AREA')))
fill.data.energy, fill.data.size, fill.data.color = 250, 4.0, (0.75, 0.85, 1.0)
fill.location = (4.0, -9.0, 3.0)
C.look_at(fill, (0.9, -4.6, 1.0))

vs = s.view_settings
vs.view_transform, vs.look, vs.exposure = 'AgX', 'AgX - Medium High Contrast', 0.2
s.cycles.use_adaptive_sampling, s.cycles.adaptive_threshold = True, 0.03
s.cycles.sample_clamp_indirect = 5.0

t = time.time()
path = C.render(C.image("fig_ch20_hero.png"), res=(960, 640), samples=48)
px = np.array(bpy.data.images.load(path).pixels[:]).reshape(640, 960, 4)[..., :3]
print(f"Hero: 960x640, 48 samples max, {time.time() - t:.0f} s | mean {px.mean():.2f}, "
      f"clipped {(px >= 0.999).mean() * 100:.2f}% of channels")
print("Rendered objects:", sum(1 for o in s.objects if o.visible_get() and o.type == 'MESH'),
      "meshes | frame", s.frame_current)
```
```text
Hero: 960x640, 48 samples max, 17 s | mean 0.41, clipped 0.00% of channels
Rendered objects: 28 meshes | frame 13
```

<figure markdown="span">
  ![The finished tile: corrugated kit walls with corner pillars, the open door, the realized scrap scatter on the terrain, and the Scavenger in its idle pose. Cycles, 48 samples, 960 by 640, 17 to 36 seconds across runs on a shared four-core CPU.](images/blender-advanced/fig_ch20_hero.png){ loading=lazy }
  <figcaption>The finished tile: corrugated kit walls with corner pillars, the open door, the realized scrap scatter on the terrain, and the Scavenger in its idle pose. Cycles, 48 samples, 960 by 640, 17 to 36 seconds across runs on a shared four-core CPU.</figcaption>
</figure>

Two choices from chapter 16 earn their place here. A **35 mm lens from 2.1 m** keeps the camera near eye level, so the outpost reads at the size a player sees it, not as a miniature. **Depth of field at f/5.6** focused on the character softens the background slightly, enough to lead the eye without hiding the kit, which is what the review is about. The flight-orange suit is a production decision too: the first render used a gray-green suit that vanished against the walls.

## 20.9 Walkthrough: inspecting the shipped file by hand

The read-back in the script proves the numbers. Opening the file once by hand catches what numbers miss: a wrong forward axis, a stretched texture, a mesh where it should not be.

1. Start a new file with **File > New > General**. Select everything with **A** and delete it with **X**.
2. Choose **File > Import > glTF 2.0 (.glb/.gltf)** and open `work/ch20/build/godot/scrapyard_outpost.glb` with the default options.
3. Open the **Viewport Overlays** popover and tick **Statistics**. The count reads 17,596 triangles: the file's 17,516 plus an 80-triangle `Icosphere`, which the importer creates as a bone display shape in a collection named `glTF_not_exported`. Hide that collection and the count matches the budget report.
4. Select one `LV_Wall_2m` object and press **N**. **Dimensions** reads 2 m by 0.2 m by 3 m. Scale and units survived.
5. Switch the viewport to **Material Preview** (**Z**, then **Material Preview**). The walls show 1 m panels with vertical ribs; if the ribs run horizontally, a UV axis was swapped.
6. Select `SK_Scavenger_Rig`. Open a **Dope Sheet** and switch it to the **Action Editor**: the action is `Idle_Loop`, keyed from frame 0 to 48, because the export slid it to zero. The importer leaves the new file's frame range at 1 to 250, so set **Start** to 0 and **End** to 47 in the Timeline (frame 48 is the same pose as frame 0, as an engine treats it), then press **Spacebar**. The loop plays with no hitch.
7. Open the **Outliner** and expand a few objects. There are no `KIT` or `SCRAP_SRC` objects, and the scrap scatter is one object with one material.
8. Close the file without saving. The `.glb` is a build product and the source of truth is the script, as chapter 1's split between `source/` and `export/` intended: fixes go into the scripts, never into the exported file.

## 20.10 Final review checklist

A lead signs off a tile against a short list, in this order, because each line assumes the ones before it.

| Area | Check | How |
| --- | --- | --- |
| Rebuild | The tile rebuilds from an empty scene with no manual steps | Run the build script on a clean machine or in CI |
| Names | Every source asset matches the naming rules, with any project policy written down | Validation report, `naming` rule |
| Transforms | No unapplied rotation or scale on sources; placements only move and rotate | `transforms_applied` rule; spot-check placements |
| Geometry | No n-gons, loose parts or unintended holes | Validation report |
| Grid | Kit pieces meet without gaps or overlaps; nothing floats | Low-angle viewport check, or a script that tests contacts |
| UVs and texels | Densities match the design (512 px/m kit, 341 px/m terrain) | `texel_density` rule |
| Materials | Count within budget; no default names; backface culling on | Budget report, `materials_named` rule |
| Character | Bones within budget, 4 influences per vertex, the rig exports without control bones | Read-back of skins; chapter 11's rig validation |
| Animation | Clips start at 0, loops close, names carry the loop token where needed | Read-back of animation times |
| Collision | Every walkable or blocking piece has a hull named for its engine | Exercise 3 |
| Export | Files read back; extensions and counts are what was asked for | Read-back, as in chapter 18 |
| Budget | Every row within budget, with headroom for later passes | `budget_report.json` |
| Review | Hero render, budget report and validation report attached to the review | Chapter 19's review package |
| History | Sources and scripts committed; build products ignored or in LFS | Chapter 19 |

## 20.11 Common mistakes

| Mistake | Symptom | Fix |
| --- | --- | --- |
| Measuring the budget in Blender instead of the exported file | The engine reports more triangles or draw calls than the review said | Read the file back, as `ch20_ship.py` does |
| Validating placements, or the scatter's base mesh | The same wall reported eleven times; the real 11 k scatter never checked | Validate sources; check generated geometry in the budget report |
| Editing the studio rules for one project | Other projects start failing or passing for the wrong reason | Keep project exceptions in a policy next to the budget |
| Clips that start on frame 1 | A one-frame hold at every loop in the engine | **Set All glTF Animation Starting at 0**, or author from frame 0 |
| Last loop key different from the first | A pop at the loop point | Key the last frame from the first, as the idle does |
| Exporting the scene's FBX take | Clip named after the scene, frames shifted on the round trip | One take per action (`bake_anim_use_all_actions`) |
| Instanced scatter shipped as many nodes | Hundreds of tiny objects and draw calls in the engine | Realize when pieces share a material; instance when the engine needs per-piece control |
| Excluding a collection before applying a modifier in it | The apply silently does nothing | Exclude source collections last |
| Random textures without a seed | Every build changes the PNG bytes; LFS stores a new copy each time | Seed every random generator |
| Trusting one engine import as proof for all | Works in Godot, broken animation in Unity | Run the checklist for each target engine |

## 20.12 Where to go next

The tile is small on purpose. Each direction below grows it into production, and each starts from a chapter you have read.

- **More art on the same skeleton.** Replace the stand-in character with a sculpted, retopologized and baked one (chapters 6 and 7), keeping the bone names: chapter 19 showed why they are an API.
- **Levels of detail.** The scatter and terrain are the only meshes that need LODs here. Chapter 4 generated LODs from the same tree; book one built LOD chains by hand.
- **Set pieces.** Drop in the fractured wall and the cloth banner from chapter 14, and smoke and sparks from the VFX chapter, and watch which budget line moves first.
- **More tiles.** A second tile is a second build script that reuses `ch20_parts.py`. Shared parts are where an asset library (chapter 19) pays for itself.
- **The engine side.** Profile the tile on target hardware. Real numbers from the engine's profiler should replace the guesses in section 20.1, and then the budget dictionary changes in one place.
- **Automation.** Put `ch20_build.py` and `ch20_ship.py` in CI (chapter 18, section 18.8), with the hero render as a review artifact.

## Exercises

1. **Budget headroom.** Without changing the node tree, find the highest scatter **Density** that keeps the tile within 50,000 triangles, and the highest that keeps a 15% reserve. Set the value through the modifier's inputs (book one, chapter 16 shows the 5.3 pattern) and print a table of density against tile triangles.
2. **What the idle costs.** Export only the Scavenger and its rig four ways: default settings, **Force Keeping Channels for Bones** off, **Optimize Animation Size** off, and a frame step of 2. For each, read the `.glb` back and print the number of channels, keyframes and the file size. Which option would you ship, and when would you not?
3. **Collision for Godot.** Give every kit placement convex collision named for Godot's importer: one box for walls, floors and pillars, and three boxes for the door wall (two jambs and a lintel, because a wall with a hole is not convex). Share one hull mesh set per kit piece, parent each hull to its placement, export the level, and count the `-convcolonly` nodes and their triangles in the file.
4. **A second door, by hand.** In the interface, open `outpost.blend` and turn the middle east wall into a doorway by switching its mesh in **Object Data** properties to `SM_Wall_Door_2m`. Predict the change in triangles, draw calls and distinct meshes before you run `ch20_ship.py` again, then check your prediction.
5. **A one-shot action.** Add a 24-frame `Wave_Once` action that raises the right arm, keep `Idle_Loop` assigned to the rig, and export both clips to one `.glb`. Read the file back and report each clip's channels, start and end time, and whether Godot's name rule will loop it. Check numerically that the hand goes up, not down.
