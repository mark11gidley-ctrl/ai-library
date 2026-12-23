# Appendix D: The adv_common helper module


This is the shared module every chapter imports as `C`. Save it next to your scripts, or anywhere on Python's path. The book's own copy adds one line at the top of each script that puts its folder on `sys.path`; that line is left out of the listings.

```python
# file: adv_common.py
"""Shared helpers for Advanced Blender for Game Developers.

Every chapter script imports this module so it can start from an empty scene
and rebuild what it needs. Nothing here depends on files from other chapters.
"""
import math
import os
import bpy
import bmesh
from mathutils import Vector

WORK = os.environ.get("BLADV_WORK", "work")
IMAGES = os.environ.get(
    "BLADV_IMAGES", "images")
os.makedirs(WORK, exist_ok=True)


def reset():
    """Empty scene, metric units, 1 unit = 1 metre, 24 fps."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.unit_settings.system = 'METRIC'
    s.unit_settings.scale_length = 1.0
    s.render.fps = 24
    return s


def work(name):
    return os.path.join(WORK, name)


def image(name):
    return os.path.join(IMAGES, name)


def link(ob, coll=None):
    (coll or bpy.context.scene.collection).objects.link(ob)
    return ob


def mesh_object(name, bm_or_data, coll=None):
    if isinstance(bm_or_data, bmesh.types.BMesh):
        me = bpy.data.meshes.new(name)
        bm_or_data.to_mesh(me)
        bm_or_data.free()
    else:
        me = bm_or_data
    return link(bpy.data.objects.new(name, me), coll)


def tri_count(ob):
    """Triangles after modifiers, as an engine would see them."""
    deps = bpy.context.evaluated_depsgraph_get()
    me = ob.evaluated_get(deps).to_mesh()
    me.calc_loop_triangles()
    n = len(me.loop_triangles)
    ob.evaluated_get(deps).to_mesh_clear()
    return n


def apply_all_modifiers(ob):
    deps = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(deps))
    old = ob.data
    ob.modifiers.clear()
    ob.data = me
    if old.users == 0:
        bpy.data.meshes.remove(old)
    return ob


# ---------------------------------------------------------------- the Scavenger
# Joint positions (metres) for the left half of a 1.75 m stylised pilot, the
# Walker's driver. X is the character's left, -Y is front, Z is up.
SKELETON = {
    "hips":      ((0.0, 0.0, 0.95), 0.16),
    "spine":     ((0.0, 0.0, 1.12), 0.15),
    "chest":     ((0.0, 0.0, 1.30), 0.18),
    "neck":      ((0.0, 0.0, 1.50), 0.06),
    "head":      ((0.0, -0.01, 1.62), 0.11),
    "head_top":  ((0.0, -0.01, 1.76), 0.07),
    "shoulder.L": ((0.19, 0.0, 1.42), 0.07),
    "elbow.L":   ((0.45, 0.02, 1.40), 0.05),
    "wrist.L":   ((0.68, 0.0, 1.38), 0.04),
    "hand_tip.L": ((0.80, 0.0, 1.37), 0.035),
    "hip.L":     ((0.10, 0.0, 0.90), 0.09),
    "knee.L":    ((0.11, -0.02, 0.50), 0.06),
    "ankle.L":   ((0.11, 0.02, 0.08), 0.05),
    "toe.L":     ((0.11, -0.13, 0.03), 0.045),
}
EDGES = [
    ("hips", "spine"), ("spine", "chest"), ("chest", "neck"), ("neck", "head"),
    ("head", "head_top"), ("chest", "shoulder.L"), ("shoulder.L", "elbow.L"),
    ("elbow.L", "wrist.L"), ("wrist.L", "hand_tip.L"), ("hips", "hip.L"),
    ("hip.L", "knee.L"), ("knee.L", "ankle.L"), ("ankle.L", "toe.L"),
]


def _mirror_name(n):
    return n[:-2] + ".R" if n.endswith(".L") else n


def full_skeleton():
    """Both halves: {name: (Vector, radius)}."""
    out = {}
    for n, (p, r) in SKELETON.items():
        out[n] = (Vector(p), r)
        if n.endswith(".L"):
            out[_mirror_name(n)] = (Vector((-p[0], p[1], p[2])), r)
    edges = list(EDGES) + [(_mirror_name(a), _mirror_name(b))
                           for a, b in EDGES if a.endswith(".L") or b.endswith(".L")]
    return out, edges


def make_scavenger_base(name="Scavenger", subdiv=1):
    """A clean, all-quad base mesh built with the Skin modifier.

    Returns the mesh object with modifiers applied (about 2-4 k triangles at
    subdiv=1). It is a stand-in good enough for rigging, shape keys and
    animation exercises; chapters 5 and 6 explain how a real one is made.
    """
    pts, edges = full_skeleton()
    names = list(pts)
    me = bpy.data.meshes.new(name + "_skel")
    me.from_pydata([pts[n][0] for n in names], [(names.index(a), names.index(b)) for a, b in edges], [])
    ob = link(bpy.data.objects.new(name, me))
    skin = ob.modifiers.new("Skin", 'SKIN')
    skin.use_smooth_shade = True
    for i, n in enumerate(names):
        sv = me.skin_vertices[0].data[i]
        r = pts[n][1]
        sv.radius = (r, r * 0.85)
    me.skin_vertices[0].data[names.index("hips")].use_root = True
    if subdiv:
        ss = ob.modifiers.new("Subdivision", 'SUBSURF')
        ss.levels = subdiv
        ss.render_levels = subdiv
    apply_all_modifiers(ob)
    ob.data.name = name
    ob.data.shade_smooth()
    return ob


DEFORM_BONES = [
    # name, head joint, tail joint, parent
    ("hips", "hips", "spine", None),
    ("spine", "spine", "chest", "hips"),
    ("chest", "chest", "neck", "spine"),
    ("neck", "neck", "head", "chest"),
    ("head", "head", "head_top", "neck"),
    ("upper_arm.L", "shoulder.L", "elbow.L", "chest"),
    ("forearm.L", "elbow.L", "wrist.L", "upper_arm.L"),
    ("hand.L", "wrist.L", "hand_tip.L", "forearm.L"),
    ("thigh.L", "hip.L", "knee.L", "hips"),
    ("shin.L", "knee.L", "ankle.L", "thigh.L"),
    ("foot.L", "ankle.L", "toe.L", "shin.L"),
]


def make_scavenger_armature(mesh_ob=None, name="Scavenger_Rig"):
    """A simple engine-friendly deform skeleton (17 bones, no control bones).

    If mesh_ob is given, it is bound with automatic (heat) weights.
    """
    pts, _ = full_skeleton()
    arm = bpy.data.armatures.new(name)
    rig = link(bpy.data.objects.new(name, arm))
    rig.show_in_front = True
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode='EDIT')
    bones = list(DEFORM_BONES) + [(_mirror_name(b), _mirror_name(h), _mirror_name(t),
                                   _mirror_name(p) if p else None)
                                  for b, h, t, p in DEFORM_BONES if b.endswith(".L")]
    for b, h, t, p in bones:
        eb = arm.edit_bones.new(b)
        eb.head = pts[h][0]
        eb.tail = pts[t][0]
    for b, h, t, p in bones:
        if p:
            eb = arm.edit_bones[b]
            eb.parent = arm.edit_bones[p]
            eb.use_connect = (eb.head - eb.parent.tail).length < 1e-4
    bpy.ops.object.mode_set(mode='OBJECT')
    if mesh_ob is not None:
        bind_auto(mesh_ob, rig)
    return rig


def bind_auto(mesh_ob, rig):
    bpy.ops.object.select_all(action='DESELECT')
    mesh_ob.select_set(True)
    rig.select_set(True)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.parent_set(type='ARMATURE_AUTO')
    return mesh_ob


# ------------------------------------------------------------------ rendering
def look_at(ob, target):
    d = Vector(target) - ob.location
    ob.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()


def studio(target=(0, 0, 0.9), distance=4.0, height=1.4, lens=50, floor=True,
           angle_deg=-35.0):
    """Camera, three-point lights and an optional floor aimed at target."""
    s = bpy.context.scene
    a = math.radians(angle_deg)
    cam = link(bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera")))
    cam.data.lens = lens
    cam.location = (Vector(target) + Vector((math.sin(-a) * distance,
                                             -math.cos(a) * distance, height)))
    look_at(cam, target)
    s.camera = cam
    for nm, typ, energy, loc, col in [
            ("Key", 'AREA', 600, (2.5, -2.5, 3.5), (1.0, 0.95, 0.9)),
            ("Fill", 'AREA', 150, (-3.0, -2.0, 2.0), (0.85, 0.9, 1.0)),
            ("Rim", 'AREA', 400, (0.0, 3.5, 3.0), (0.7, 0.8, 1.0))]:
        L = bpy.data.lights.new(nm, typ)
        L.energy = energy
        L.color = col
        L.size = 2.0
        lo = link(bpy.data.objects.new(nm, L))
        lo.location = Vector(target) + Vector(loc)
        look_at(lo, target)
    if floor:
        bm = bmesh.new()
        bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=20)
        fl = mesh_object("Floor", bm)
        m = bpy.data.materials.new("Floor")
        m.diffuse_color = (0.18, 0.18, 0.2, 1)
        bsdf_color(m, (0.18, 0.18, 0.2), 0.8)
        fl.data.materials.append(m)
    world = bpy.data.worlds.new("World")
    world.color = (0.05, 0.055, 0.065)
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.05, 0.055, 0.065, 1)
        bg.inputs["Strength"].default_value = 1.0
    s.world = world
    return cam


def bsdf_color(mat, rgb, rough=0.5, metal=0.0):
    mat.use_nodes = True
    b = mat.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    return mat


def render(path, res=(960, 640), samples=48):
    """Cycles on the CPU with denoising. Returns the output path."""
    s = bpy.context.scene
    s.render.engine = 'CYCLES'
    s.cycles.device = 'CPU'
    s.cycles.samples = samples
    s.cycles.use_denoising = True
    s.render.resolution_x, s.render.resolution_y = res
    s.render.resolution_percentage = 100
    s.render.image_settings.file_format = 'PNG'
    s.render.filepath = path
    bpy.ops.render.render(write_still=True)
    return path
```
