# Chapter 16: Lighting and rendering portfolio shots


A game artist is hired on the strength of a few images. A lead or recruiter looks at a portfolio for under a minute per piece, and in that minute they want to answer three questions: does it look good, is the topology clean, and does the artist understand game constraints. One beauty render answers the first. A clay render with the wireframe on top answers the second. Texture flats, a triangle count and a turntable answer the third. This chapter builds all of those for the Scavenger and a few props, from scripts, so the whole set can be re-rendered in a minute whenever the model changes.

Book one, chapter 11, covered three-point lighting, the two engines, an HDRI walkthrough and sprite sheets. Here we go further: the Cycles settings that change quality and time, light linking for a rim that touches only the hero, AgX looks, a wireframe-over-clay render that shows real topology, a turntable assembled with numpy, the 5.3 compositor effects stack, passes and Cryptomatte, and rendering on a farm.

## 16.1 What a portfolio needs

Every asset in a game art portfolio gets the same small set of images. Consistency matters: the same lighting, backdrop and camera height across assets makes a portfolio read as the work of a professional.

| Shot | What it proves | Typical settings |
| --- | --- | --- |
| Beauty | The asset looks good lit and shaded | Final materials, three-point or HDRI, shallow depth of field, color graded |
| Clay | Form and silhouette, without textures hiding anything | One gray material on everything, neutral look |
| Wireframe over clay | Topology: edge flow, density, where triangles went | Clay plus lines; only visible edges |
| Texture flats | The maps are real and well laid out | Base color, normal, ORM shown as flat squares with UVs over them |
| In-engine shot | It works in a game, at game cost | Screenshot from Godot, Unity or Unreal, with the triangle count |
| Turntable | The back and sides hold up too | 8 to 12 stills or a 6 to 10 second loop at 24 or 30 fps |
| Stats card | Constraints were respected | Triangles, texture sizes, materials, bones |

Two rules matter more than any setting. First, show the asset at the size it will be seen: a pebble rendered full screen invites criticism of detail nobody will ever see. Second, never let the beauty shot be the only one. A beauty render can hide bad topology; recruiters know that, which is why they ask for the wire.

## 16.2 The presentation scene

The scene script builds a cyclorama (a floor that curves up into a back wall, so there is no horizon line), the Scavenger with a backpack, visor and belt, and three props: a crate with an emissive lamp, a barrel and a pile of scrap. The Scavenger gets its deform rig and is posed into a relaxed A-pose, because a T-pose reads as unfinished work. Objects go into collections by role, which the later scripts use for light linking, Freestyle line sets and hiding the props for the turntable.

```python
# file: ch16_scene.py
"""Chapter 16: the portfolio scene. The Scavenger, three props and a cyclorama backdrop.

Saves work/ch16_scene.blend for the chapter's later scripts. No lights or camera yet:
each render script adds its own, so lighting experiments never fight over one file.
"""
import math
import random
import bpy
import bmesh
from mathutils import Quaternion
import adv_common as C

s = C.reset()
rng = random.Random(16)


def mat(name, rgb, rough=0.5, metal=0.0, emit=None):
    m = bpy.data.materials.new(name)
    C.bsdf_color(m, rgb, rough, metal)
    if emit:
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = 30.0
    return m


def bevelled(ob, width=0.02, segments=3):
    mod = ob.modifiers.new("Bevel", 'BEVEL')
    mod.width, mod.segments, mod.limit_method = width, segments, 'ANGLE'
    ob.modifiers.new("WN", 'WEIGHTED_NORMAL').keep_sharp = True
    return ob


# 1. Cyclorama: floor and back wall as one L-shaped mesh. A bevel on the corner
#    edge gives the seamless curve photographers use, so no horizon line shows.
bm = bmesh.new()
v = [bm.verts.new(p) for p in [(-6, -4, 0), (6, -4, 0), (6, 3, 0), (-6, 3, 0),
                                (6, 3, 6), (-6, 3, 6)]]
bm.faces.new((v[0], v[1], v[2], v[3]))
bm.faces.new((v[3], v[2], v[4], v[5]))
corner = [e for e in bm.edges if set(e.verts) == {v[2], v[3]}]
bmesh.ops.bevel(bm, geom=corner, offset=2.0, segments=16, affect='EDGES', profile=0.5)
cyc = C.mesh_object("Cyclorama", bm)
cyc.data.shade_smooth()
cyc.data.materials.append(mat("Backdrop", (0.14, 0.145, 0.155), 0.9))

# 2. The Scavenger with a backpack and a visor, so the silhouette reads as a pilot.
hero = C.make_scavenger_base()
hero.data.materials.append(mat("Suit", (0.09, 0.12, 0.07), 0.8))
# Nobody poses a portfolio character in a T-pose: bind the deform rig and drop
# the arms 55 degrees into a relaxed A-pose. The rotation is built in world
# space (about the front axis) and converted into each bone's local space.
rig = C.make_scavenger_armature(hero)
for side, sign in (("L", 1), ("R", -1)):
    pb = rig.pose.bones[f"upper_arm.{side}"]
    rest = pb.bone.matrix_local.to_quaternion()
    world = Quaternion((0, 1, 0), math.radians(55) * sign)
    pb.rotation_mode = 'QUATERNION'
    pb.rotation_quaternion = rest.inverted() @ world @ rest
bpy.ops.mesh.primitive_torus_add(major_radius=0.17, minor_radius=0.025,
                                 location=(0, 0, 0.98))
belt = bpy.context.active_object
belt.name = "Belt"
belt.scale = (1.0, 0.8, 1.0)
bm = bmesh.new()
bmesh.ops.create_cube(bm, size=1.0)
bmesh.ops.scale(bm, vec=(0.30, 0.16, 0.38), verts=bm.verts)
pack = bevelled(C.mesh_object("Backpack", bm))
pack.location = (0, 0.20, 1.28)
pack.data.materials.append(mat("Gunmetal", (0.12, 0.13, 0.14), 0.35, 1.0))
bm = bmesh.new()
bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=12, radius=0.09)
visor = C.mesh_object("Visor", bm)
visor.data.shade_smooth()
visor.scale = (1.25, 0.6, 0.55)
visor.location = (0, -0.10, 1.64)
visor.data.materials.append(mat("Visor", (0.02, 0.03, 0.04), 0.08, 1.0))
belt.data.materials.append(pack.data.materials[0])   # share, do not duplicate
for ob in (pack, visor, belt):
    ob.parent = hero

# 3. Props: a crate, a barrel and a small scrap pile, all bevelled so edges catch light.
bm = bmesh.new()
bmesh.ops.create_cube(bm, size=0.8)
crate = bevelled(C.mesh_object("Crate", bm))
crate.location, crate.rotation_euler.z = (1.15, 0.35, 0.4), math.radians(18)
crate.data.materials.append(mat("CratePaint", (0.05, 0.11, 0.20), 0.55))
bm = bmesh.new()
bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=0.3, radius2=0.3, depth=0.9)
barrel = bevelled(C.mesh_object("Barrel", bm), 0.015)
barrel.data.shade_smooth()
barrel.location = (-1.0, 0.45, 0.45)
barrel.data.materials.append(mat("RustRed", (0.45, 0.09, 0.05), 0.45, 0.6))
bm = bmesh.new()
bmesh.ops.create_cube(bm, size=0.12)
lamp = C.mesh_object("Lamp", bm)
lamp.location = (1.15, 0.35, 0.86)
lamp.data.materials.append(mat("LampGlow", (1, 0.6, 0.2), 0.3, emit=(1.0, 0.55, 0.15)))

scrap_mat = mat("Scrap", (0.30, 0.29, 0.27), 0.6, 0.9)
for i in range(18):
    bm = bmesh.new()
    if i % 3:
        bmesh.ops.create_cube(bm, size=1.0)
    else:
        bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=0.5, radius2=0.5, depth=1.0)
    ob = bevelled(C.mesh_object(f"Scrap_{i:02d}", bm), 0.01, 2)
    ob.scale = (rng.uniform(0.08, 0.35), rng.uniform(0.05, 0.2), rng.uniform(0.03, 0.12))
    a, r = rng.uniform(0, math.tau), rng.uniform(0, 0.45)
    ob.location = (-0.9 + r * math.cos(a), -0.5 + r * math.sin(a), rng.uniform(0.03, 0.25 - r * 0.4))
    ob.rotation_euler = [rng.uniform(-0.6, 0.6) for _ in range(3)]
    ob.data.materials.append(scrap_mat)

# A collection per role makes light linking and render layers simple later.
roles = {"Hero": [hero, rig, pack, visor, belt], "Props": [crate, barrel, lamp] +
         [o for o in bpy.data.objects if o.name.startswith("Scrap_")], "Set": [cyc]}
for name, obs in roles.items():
    coll = bpy.data.collections.new(name)
    s.collection.children.link(coll)
    for ob in obs:
        s.collection.objects.unlink(ob)
        coll.objects.link(ob)

bpy.context.view_layer.update()
total = sum(C.tri_count(o) for o in bpy.data.objects if o.type == 'MESH')
print(f"Objects: {len(bpy.data.objects)} | materials: {len(bpy.data.materials)} | triangles: {total:,}")
for name in roles:
    coll = bpy.data.collections[name]
    print(f"  {name:6s} {len(coll.objects):2d} objects, "
          f"{sum(C.tri_count(o) for o in coll.objects if o.type == 'MESH'):6,d} triangles")
print("Scavenger height: %.2f m, rig bones: %d, left hand at z=%.2f m (A-pose)"
      % (hero.dimensions.z, len(rig.data.bones), rig.pose.bones["hand.L"].tail.z))
bpy.ops.wm.save_as_mainfile(filepath=C.work("ch16_scene.blend"))
print("Saved work/ch16_scene.blend")
```
```text
Objects: 27 | materials: 8 | triangles: 6,152
  Hero    5 objects,  3,272 triangles
  Props  21 objects,  2,844 triangles
  Set     1 objects,     36 triangles
Scavenger height: 1.74 m, rig bones: 17, left hand at z=0.89 m (A-pose)
Saved work/ch16_scene.blend
```

Two details in that script are worth stealing. The cyclorama is a bmesh L-shape with a 16-segment bevel on the corner edge: a 2 m radius is large enough that the backdrop shading changes smoothly from floor to wall. The A-pose builds the rotation in world space (55 degrees about the front axis) and converts it into each bone's local space with `rest.inverted() @ world @ rest`, which is the general way to pose a bone "by eye" from code without caring about its roll.

## 16.3 Cycles settings that matter

Most Cycles settings can be left alone. The ones below decide whether a still takes 20 seconds or 20 minutes, and whether it has fireflies.

| Setting | Python (`scene.cycles.`) | What it does | Portfolio value |
| --- | --- | --- | --- |
| Max samples | `samples` | Upper limit of samples per pixel | 128 to 512 for stills with denoising |
| Noise threshold | `use_adaptive_sampling`, `adaptive_threshold` | Stops sampling pixels whose noise is below the threshold | 0.01 to 0.03; 0 lets Cycles pick from the sample count |
| Min samples | `adaptive_min_samples` | Samples before adaptive sampling may stop a pixel | 0 (automatic) |
| Denoiser | `use_denoising`, `denoiser` | Removes remaining noise after rendering | OpenImageDenoise, passes Albedo + Normal |
| Denoise prefilter | `denoising_prefilter` | Cleans the albedo and normal passes first | Accurate (the default) |
| Total bounces | `max_bounces` | Cap on light bounces of all kinds | 8 is plenty for opaque props |
| Glossy, transmission bounces | `glossy_bounces`, `transmission_bounces` | Per-type caps | 4 glossy; raise transmission only for glass |
| Clamp indirect | `sample_clamp_indirect` | Caps the brightness of one indirect sample | 3 to 10; kills fireflies from small bright reflections |
| Clamp direct | `sample_clamp_direct` | Same for direct light | 0 (off); clamping direct light dulls highlights |
| Caustics | `caustics_reflective`, `caustics_refractive` | Light focused through glass or off mirrors | Off unless the shot is about glass |
| Filter glossy | `blur_glossy` | Blurs sharp reflections seen indirectly | 1.0 (default) |
| Light tree | `use_light_tree` | Smarter sampling of many lights, needed by light linking | On (default) |
| Path guiding | `use_guiding` | Learns where light comes from; helps interiors | Off for a studio set; it is a CPU feature |
| Time limit | `time_limit` | Stops each frame after this many seconds | Useful on a farm to cap runaway frames |

The denoiser list on the machine that tested this book contained only `OPENIMAGEDENOISE`; trying to set `OPTIX` failed with *enum "OPTIX" not found*. The Blender 5.3 manual explains why: OptiX is available only on NVIDIA GPUs configured as Cycles devices, and DLSS ray reconstruction is a viewport-only option on supported NVIDIA cards. OpenImageDenoise typically gives the best quality and runs on the CPU anywhere, so it is the right default for a render that must work on every machine of a farm.

Clamping deserves a word. A **firefly** is a single pixel that found a rare, very bright light path: a glint off a curved metal scrap piece seen through one bounce. With a few hundred samples the denoiser cannot average it away and smears it into a blob. Clamping indirect samples at 5 trades a little energy in the brightest indirect highlights for a clean image. Leave direct clamping off: it caps the light that makes highlights read as highlights.

## 16.4 Lighting for a portfolio

Book one's three-point rig is the right start for props: a key at 30 to 45 degrees to the side and above, a fill at about a quarter of the key's power on the other side, and a rim behind. Characters need more care, because the silhouette is the first thing a viewer reads.

| Setup | Strengths | Weaknesses | Use for |
| --- | --- | --- | --- |
| Three-point area lights | Full control, consistent across assets, crisp shadows | Metals look dull with nothing to reflect | Characters, hero props |
| HDRI environment only | Realistic reflections, fast to set up | Flat, little shape, depends on the image | Look-development, metal-heavy props |
| HDRI plus key and rim | Reflections plus shape | Two things to balance | Most final beauty shots |
| One large soft key, black fill | Moody, cinematic | Hides detail in shadow | Mood pieces, not technical shots |

The **rim** light does the most work for a character. It sits behind the subject and slightly above, small and strong (in the beauty script 900 W at 0.5 m size, twice the key), and draws a thin bright line along the shoulders and head that separates the figure from the background. The problem is that a strong light behind the character also hits the backdrop and floor, painting a bright patch exactly where you want a calm dark background.

**Light linking** solves that. Each light object has a receiver collection; when set, the light illuminates only what the collection includes. The Blender 5.3 manual describes the rules: if only included objects are listed, the light affects only those; if only excluded ones are listed, it affects everything else; with both, it affects the included minus the excluded. **Shadow linking** is the same idea for which objects block a light. Light linking works in Cycles and EEVEE for lights; emissive meshes can be linked only in Cycles. In Python:

```python
receivers = bpy.data.collections.new("Rim.receivers")   # a dedicated linking collection
receivers.children.link(bpy.data.collections["Hero"])
rim.light_linking.receiver_collection = receivers
rim.light_linking.blocker_collection = None              # shadow linking, if needed
```

Each entry in a linking collection carries its own state, read and set through `collection.collection_children[i].light_linking.link_state` (or `collection_objects[i]` for objects) with the values `INCLUDE` and `EXCLUDE`. Use a dedicated linking collection rather than pointing the light at a scene collection, so reorganizing the scene does not silently change the lighting. The manual also notes that light linking samples most efficiently with the light tree enabled, and that shadow linking can slow renders because it traces extra rays.

## 16.5 Color management: AgX, looks and exposure

Cycles renders linear light; the view transform maps it to the screen. In Blender 5.3 the scene's `view_settings.view_transform` accepts `Standard`, `ACES 1.3`, `ACES 2.0`, `Khronos PBR Neutral`, `AgX`, `Filmic`, `Filmic Log`, `False Color` and `Raw`. With AgX selected, `look` accepts `None` and nine AgX looks: `AgX - Punchy`, `AgX - Greyscale`, and seven contrast levels from `AgX - Very Low Contrast` to `AgX - Very High Contrast`. The display device list is `sRGB`, `Display P3`, `Rec.1886`, `Rec.2020`, `Rec.2100-PQ` and `Rec.2100-HLG`. Those lists were read from the error message Blender gives for an invalid value, which is a reliable way to probe any enum whose items are computed at run time.

Practical choices:

1. **Beauty**: AgX with `AgX - Medium High Contrast`, exposure tuned in stops (`exposure = 0.3` is about 23% brighter). Grade with lights first and exposure second; never fix a dark render by pushing exposure 3 stops, because noise rises with it.
2. **Clay and wire**: AgX with no look and zero exposure. The point is honest form.
3. **Matching an engine**: if the game uses ACES tone mapping, preview with `ACES 1.3` or `ACES 2.0`; for a PBR viewer or a web glTF viewer, `Khronos PBR Neutral` is designed to keep base colors close to their authored values.
4. **False Color** shows exposure as a heat map. Use it to check that the hero sits in the mid-range and the background is a stop or two darker.

## 16.6 Camera craft

| Choice | Effect | Portfolio guideline |
| --- | --- | --- |
| Focal length | Perspective compression | 50 to 85 mm for characters, 35 to 50 mm for environments, orthographic for flats |
| Camera height | Power and scale | Chest height for characters; a low camera makes a mech feel big |
| Distance | Framing and perspective together | Move the camera, then adjust focal length; not the other way round |
| Depth of field | Focus attention | f/2.8 to f/5.6 with the focus object set to the hero |
| Aspect ratio | Where the image will appear | 3:2 or 16:9 for portfolio sites, 2:3 for turntable tiles |
| Composition | Where the eye goes | Hero slightly off center; leave room in the direction the character faces |

Two practical points. `dof.focus_object` keeps focus on the character even if it moves or the camera animates, which a fixed focus distance does not. And a long lens from further away (85 mm at 6.6 m in the turntable script) keeps a character's proportions natural, while a 24 mm lens close up makes hands and feet look huge.

## 16.7 The beauty shot

The beauty script adds the camera, three lights with the rim linked to the Hero collection, the AgX look, Cycles settings from section 16.3 and a compositor effect. It then proves the effect works by rendering two tiny versions, with the effect disabled and enabled, and comparing corner brightness.

```python
# file: ch16_beauty.py
"""Chapter 16: the beauty shot. Linked rim light, AgX look, depth of field, a compositor effect.

Needs work/ch16_scene.blend from ch16_scene.py.
"""
import math
import time
import bpy
import numpy as np
from mathutils import Vector
import adv_common as C

bpy.ops.wm.open_mainfile(filepath=C.work("ch16_scene.blend"))
s = bpy.context.scene
hero = bpy.data.objects["Scavenger"]


def add_light(name, kind, watts, loc, aim=(0, 0, 1.1), size=1.0, color=(1, 1, 1)):
    L = bpy.data.lights.new(name, kind)
    L.energy, L.color = watts, color
    if kind == 'AREA':
        L.size = size
    ob = C.link(bpy.data.objects.new(name, L))
    ob.location = loc
    C.look_at(ob, aim)
    return ob


# 1. Camera: 55 mm from about 5.3 m frames hero and props with gentle perspective.
cam = C.link(bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera")))
cam.data.lens = 55
cam.location = (1.5, -5.1, 1.5)
C.look_at(cam, (0.1, 0.0, 0.82))
cam.data.dof.use_dof = True
cam.data.dof.focus_object = hero            # focus follows the character if it moves
cam.data.dof.aperture_fstop = 2.8           # full-frame f/2.8: props just soften
s.camera = cam

# 2. Lights: warm key, cool fill, and a hard rim that should touch only the hero.
add_light("Key", 'AREA', 450, (2.6, -2.8, 3.2), size=1.5, color=(1.0, 0.93, 0.85))
add_light("Fill", 'AREA', 90, (-3.2, -2.5, 1.8), size=3.0, color=(0.80, 0.88, 1.0))
rim = add_light("Rim", 'AREA', 900, (-0.6, 2.2, 2.4), size=0.5, color=(0.70, 0.85, 1.0))

# 3. Light linking: the rim lights receivers in its own collection, nothing else.
#    Without it, the strong rim washes a bright patch onto the backdrop behind the character.
receivers = bpy.data.collections.new("Rim.receivers")
receivers.children.link(bpy.data.collections["Hero"])
rim.light_linking.receiver_collection = receivers
print("Rim receivers:", [c.name for c in receivers.children],
      "| state:", receivers.collection_children[0].light_linking.link_state)

# 4. Color management: AgX with a slightly punchier look, exposure in stops.
vs = s.view_settings
vs.view_transform, vs.look, vs.exposure = 'AgX', 'AgX - Medium High Contrast', 0.3

# 5. Cycles: adaptive sampling stops converged pixels early; clamp indirect
#    to kill fireflies from the metal scrap; caustics off (no glass here).
cy = s.cycles
cy.use_adaptive_sampling, cy.adaptive_threshold = True, 0.02
cy.sample_clamp_indirect = 5.0
cy.caustics_reflective = cy.caustics_refractive = False
cy.max_bounces, cy.glossy_bounces = 8, 4

# 6. Compositor effect (5.3): the compositor is a stack of effects, each a node
#    group whose Group Input receives the image from the effect above it (the
#    render, for the first one). Glare on the lamp, then a soft vignette.
ng = bpy.data.node_groups.new("Portfolio Finish", 'CompositorNodeTree')
ng.interface.new_socket("Image", in_out='INPUT', socket_type='NodeSocketColor')
ng.interface.new_socket("Image", in_out='OUTPUT', socket_type='NodeSocketColor')
N = ng.nodes
gin, glare = N.new("NodeGroupInput"), N.new("CompositorNodeGlare")
glare.inputs["Type"].default_value = 'Fog Glow'
glare.inputs["Threshold"].default_value = 1.5     # only the emissive lamp is this bright
glare.inputs["Strength"].default_value = 0.6
mask, blur = N.new("CompositorNodeEllipseMask"), N.new("CompositorNodeBlur")
mask.inputs["Size"].default_value = (0.85, 0.75)
blur.inputs["Size"].default_value = (120, 120)
remap = N.new("ShaderNodeMapRange")
remap.inputs["To Min"].default_value = 0.62     # corners keep 62% of their light
mul = N.new("ShaderNodeMix")
mul.data_type, mul.blend_type = 'RGBA', 'MULTIPLY'
mul.inputs["Factor"].default_value = 1.0
out = N.new("NodeGroupOutput")
L = ng.links.new
L(gin.outputs["Image"], glare.inputs["Image"])
L(mask.outputs["Mask"], blur.inputs["Image"])
L(blur.outputs["Image"], remap.inputs["Value"])
L(glare.outputs["Image"], mul.inputs[6])          # A (color)
L(remap.outputs["Result"], mul.inputs[7])         # B (color, from the float)
L(mul.outputs[2], out.inputs["Image"])
effect = s.compositor_effects.new(name="Portfolio Finish")
effect.node_group = ng
s.render.compositor_device = 'CPU'   # the default here is GPU, which needs a graphics context
print("Compositor effects:", [(e.name, e.node_group.name, e.enable_for_render)
                              for e in s.compositor_effects])

t = time.time()
path = C.render(C.image("fig_ch16_beauty.png"), res=(960, 640), samples=64)
print(f"Beauty: 960x640, 64 samples max, {time.time() - t:.0f} s")


def corner_ratio(img_path):
    """Mean brightness of the four corner patches divided by the frame mean."""
    px = np.array(bpy.data.images.load(img_path).pixels[:])
    h, w = s.render.resolution_y, s.render.resolution_x
    px = px.reshape(h, w, 4)[..., :3]
    k = h // 8
    corners = np.concatenate([px[:k, :k], px[:k, -k:], px[-k:, :k], px[-k:, -k:]])
    return corners.mean() / px.mean()


# Prove the effect does something: two quick 240x160 renders, effect off and on.
effect.enable_for_render = False
off = corner_ratio(C.render(C.work("ch16_fx_off.png"), res=(240, 160), samples=8))
effect.enable_for_render = True
on = corner_ratio(C.render(C.work("ch16_fx_on.png"), res=(240, 160), samples=8))
print(f"Corner/frame brightness: effect off {off:.2f}, on {on:.2f}")
bpy.ops.wm.save_as_mainfile(filepath=C.work("ch16_beauty.blend"))
```
```text
Rim receivers: ['Hero'] | state: INCLUDE
Compositor effects: [('Portfolio Finish', 'Portfolio Finish', True)]
Beauty: 960x640, 64 samples max, 21 s
Corner/frame brightness: effect off 1.06, on 0.94
```

<figure markdown="span">
  ![The beauty shot: 55 mm, f/2.8 focused on the Scavenger, warm key, cool fill, a linked rim light that edges the shoulders without lighting the backdrop, AgX Medium High Contrast, glare on the lamp and a soft vignette from the compositor effect. 960x640, 64 samples with adaptive sampling and OpenImageDenoise, 21 seconds on 4 CPU cores.](images/blender-advanced/fig_ch16_beauty.png){ loading=lazy }
  <figcaption>The beauty shot: 55 mm, f/2.8 focused on the Scavenger, warm key, cool fill, a linked rim light that edges the shoulders without lighting the backdrop, AgX Medium High Contrast, glare on the lamp and a soft vignette from the compositor effect. 960x640, 64 samples with adaptive sampling and OpenImageDenoise, 21 seconds on 4 CPU cores.</figcaption>
</figure>

The corner brightness falls from 1.06 to 0.94 of the frame average when the effect is enabled: the vignette is doing its job without being obvious. That is the right strength. A vignette you notice is too strong.

## 16.8 Clay and wireframe over clay

The clay render does not touch the scene's materials. A **view layer material override** (`view_layer.material_override`) replaces every material on that view layer at render time, so one file can render the beauty on one view layer and the clay on another.

For the wire there are two approaches:

1. **Freestyle**, Blender's line renderer, draws edges as strokes after the render. With the crease angle at 179 degrees nearly every edge counts as a crease, so the line set draws the topology, and its visibility test hides edges behind surfaces. It runs on the CPU, works with Cycles, and in the test environment it rendered headless without a GPU.
2. **The Wireframe modifier** turns each edge into a thin strip of real geometry. It works in any renderer, including EEVEE and game engines, but it multiplies the triangle count and shows hidden edges only if the strips are not occluded.

```python
# file: ch16_claywire.py
"""Chapter 16: clay and wireframe-over-clay renders from the beauty file.

Needs work/ch16_beauty.blend from ch16_beauty.py. Nothing in the scene is edited:
a view-layer material override supplies the clay, Freestyle draws the wire.
"""
import math
import time
import bpy
import numpy as np
import adv_common as C

bpy.ops.wm.open_mainfile(filepath=C.work("ch16_beauty.blend"))
s = bpy.context.scene
vl = s.view_layers[0]
s.compositor_effects["Portfolio Finish"].enable_for_render = False  # flat, honest image

# 1. Clay: one light-grey, fairly rough material replaces every material on the
#    view layer. The scene's materials are untouched, so the beauty still works.
clay = C.bsdf_color(bpy.data.materials.new("Clay"), (0.55, 0.55, 0.55), 0.65)
vl.material_override = clay
# Emission would survive as a white blob; hide the lamp prop's glow by override too.
s.view_settings.look = 'None'                 # neutral AgX for a technical shot
s.view_settings.exposure = 0.0

# 2. Freestyle lines. Crease angle 179 degrees selects nearly every edge of the
#    evaluated mesh, so the line set draws the topology; visibility culling hides
#    edges behind surfaces, which a viewport wireframe overlay does not.
s.render.use_freestyle = True
s.render.line_thickness_mode = 'ABSOLUTE'
s.render.line_thickness = 1.0
vl.use_freestyle = True
fs = vl.freestyle_settings
fs.crease_angle = math.radians(179)
ls = fs.linesets[0] if fs.linesets else fs.linesets.new("Wire")
ls.select_by_visibility = True
ls.visibility = 'VISIBLE'
ls.select_by_edge_types = True
for flag in ("select_crease", "select_silhouette", "select_border"):
    setattr(ls, flag, True)
ls.select_by_collection = True                # draw wire on hero and props, not the set
ls.collection = bpy.data.collections["Hero"]
ls.linestyle = ls.linestyle or bpy.data.linestyles.new("Wire")
ls.linestyle.color = (0.05, 0.12, 0.25)
ls.linestyle.thickness = 0.9

wire_set = fs.linesets.new("PropsWire")       # a second line set for the props
for attr in ("select_by_visibility", "select_by_edge_types", "select_by_collection",
             "select_crease", "select_silhouette", "select_border"):
    setattr(wire_set, attr, True)
wire_set.collection = bpy.data.collections["Props"]
wire_set.linestyle = ls.linestyle

t = time.time()
path = C.render(C.image("fig_ch16_claywire.png"), res=(960, 640), samples=32)
print(f"Clay + wire: 960x640, 32 samples, {time.time() - t:.0f} s")
px = np.array(bpy.data.images.load(path).pixels[:]).reshape(640, 960, 4)[..., :3]
line = (px[..., 2] > px[..., 0] + 0.03)       # the blue-ish line colour
print(f"Line pixels: {line.mean() * 100:.1f}% of the frame | line sets: "
      f"{[l.name for l in fs.linesets]}")

# 3. The other way to get a wire: a Wireframe modifier turns every edge into a
#    thin strip of real geometry. It works in any engine (EEVEE too) but costs
#    triangles, which is why Freestyle is the better tool for a single still.
hero = bpy.data.objects["Scavenger"]
before = C.tri_count(hero)
wf = hero.modifiers.new("Wire", 'WIREFRAME')
wf.thickness, wf.use_replace = 0.004, False
bpy.context.view_layer.update()
print(f"Scavenger triangles: {before:,} -> {C.tri_count(hero):,} with a Wireframe modifier")
```
```text
Clay + wire: 960x640, 32 samples, 18 s
Line pixels: 2.9% of the frame | line sets: ['LineSet', 'PropsWire']
Scavenger triangles: 1,404 -> 12,636 with a Wireframe modifier
```

<figure markdown="span">
  ![Wireframe over clay: a view-layer material override supplies the clay, and two Freestyle line sets draw every visible edge of the hero and props. The wire shows the real topology, including the triangles the Skin modifier left where the chest meets the arms and neck, which is exactly what a reviewer wants to see.](images/blender-advanced/fig_ch16_claywire.png){ loading=lazy }
  <figcaption>Wireframe over clay: a view-layer material override supplies the clay, and two Freestyle line sets draw every visible edge of the hero and props. The wire shows the real topology, including the triangles the Skin modifier left where the chest meets the arms and neck, which is exactly what a reviewer wants to see.</figcaption>
</figure>

Note what the wire reveals: the Skin-modifier stand-in has triangle fans where limbs join the chest. Chapters 5 and 6 explain how a production character avoids them. A portfolio wire should show clean loops around joints and the face; if it shows something you would not defend in an interview, fix the mesh, not the render.

The Wireframe modifier line in the output explains why Freestyle wins for stills: 1,404 triangles became 12,636. For an in-engine wire shot you need that modifier (or the engine's own wireframe view), because Freestyle exists only in Blender's renderer.

## 16.9 A turntable as an animation

A turntable is best built as a real animation, not as a loop of renders in Python, because then the same `.blend` file renders on a farm with `-a` and produces a video or numbered frames without any script. The script parents the rig to an empty, keys the empty from 0 to 360 degrees between frame 1 and frame 9, and renders frames 1 to 8. Frame 9 would be identical to frame 1, so leaving it out gives a seamless loop.

```python
# file: ch16_turntable.py
"""Chapter 16: a turntable of the Scavenger, rendered as frames and packed into a strip.

Needs work/ch16_beauty.blend. The turntable is a real animation (linear keys on an
empty), so the same file renders as a video on a farm with `blender -b file -a`.
"""
import math
import time
import bpy
import numpy as np
from bpy_extras import anim_utils
import adv_common as C

FRAMES, W, H = 8, 240, 360          # 8 views, 45 degrees apart, portrait tiles

bpy.ops.wm.open_mainfile(filepath=C.work("ch16_beauty.blend"))
s = bpy.context.scene
bpy.data.collections["Props"].hide_render = True    # the hero alone on the set
s.compositor_effects["Portfolio Finish"].enable_for_render = False

# 1. A pivot empty at the hero's feet; the rig hangs off it, so the whole
#    character (mesh, backpack, visor, belt) turns as one.
pivot = C.link(bpy.data.objects.new("Turntable", None))
rig = bpy.data.objects["Scavenger_Rig"]
rig.parent = pivot

# 2. Keys at 0 and 360 degrees. Frame FRAMES+1 equals frame 1, so the loop is
#    seamless when frames 1..FRAMES play on repeat. The keys must be linear: a
#    turntable that eases in and out looks wrong. keyframe_insert() from Python
#    gave Bezier keys here even with the "new interpolation" preference set to
#    Linear, so the script sets each key's interpolation itself.
s.frame_start, s.frame_end = 1, FRAMES
for frame, angle in ((1, 0.0), (FRAMES + 1, 360.0)):
    pivot.rotation_euler.z = math.radians(angle)
    pivot.keyframe_insert("rotation_euler", index=2, frame=frame)
act = pivot.animation_data.action
# Blender 5.x: F-curves live in a channelbag per action slot, not on action.fcurves.
bag = anim_utils.action_get_channelbag_for_slot(act, pivot.animation_data.action_slot)
fc = bag.fcurves.find("rotation_euler", index=2)
for k in fc.keyframe_points:
    k.interpolation = 'LINEAR'
fc.update()
print("Turntable keys:", [(int(k.co.x), round(math.degrees(k.co.y)), k.interpolation)
                          for k in fc.keyframe_points])

# 3. A portrait camera with a long lens, so the character keeps its proportions.
cam = bpy.data.objects["Camera"]
cam.data.lens = 85
cam.data.dof.use_dof = False
cam.location = (0.0, -6.6, 1.05)
C.look_at(cam, (0.0, 0.0, 0.88))

# 4. Render each frame and paste it into a strip. Blender stores pixels bottom
#    row first, which numpy keeps, so tiles go side by side with no flipping.
strip = np.zeros((H, W * FRAMES, 4), dtype=np.float32)
t0 = time.time()
for i in range(FRAMES):
    s.frame_set(i + 1)
    path = C.render(C.work(f"turn_{i:02d}.png"), res=(W, H), samples=16)
    img = bpy.data.images.load(path)
    strip[:, i * W:(i + 1) * W] = np.array(img.pixels[:], dtype=np.float32).reshape(H, W, 4)
    bpy.data.images.remove(img)
elapsed = time.time() - t0
print(f"Rendered {FRAMES} frames at {W}x{H}, 16 samples: {elapsed:.0f} s "
      f"({elapsed / FRAMES:.1f} s per frame)")

out = bpy.data.images.new("TurntableStrip", W * FRAMES, H, alpha=True)
out.pixels.foreach_set(strip.ravel())
out.filepath_raw = C.image("fig_ch16_turntable.png")
out.file_format = 'PNG'
out.save()
print(f"Strip: {out.size[0]}x{out.size[1]} px, pivot at frame {FRAMES} = "
      f"{math.degrees(pivot.rotation_euler.z):.0f} degrees")
bpy.ops.wm.save_as_mainfile(filepath=C.work("ch16_turntable.blend"))
```
```text
Turntable keys: [(1, 0, 'LINEAR'), (9, 360, 'LINEAR')]
Rendered 8 frames at 240x360, 16 samples: 6 s (0.7 s per frame)
Strip: 1920x360 px, pivot at frame 8 = 315 degrees
```

<figure markdown="span">
  ![An 8-frame turntable of the Scavenger, 240x360 per tile at 16 samples, assembled into one 1920x360 strip with numpy. The props collection is hidden from render, the camera uses an 85 mm lens, and the lights stay fixed while the character turns, so each view is lit differently, as on a real turntable.](images/blender-advanced/fig_ch16_turntable.png){ loading=lazy }
  <figcaption>An 8-frame turntable of the Scavenger, 240x360 per tile at 16 samples, assembled into one 1920x360 strip with numpy. The props collection is hidden from render, the camera uses an 85 mm lens, and the lights stay fixed while the character turns, so each view is lit differently, as on a real turntable.</figcaption>
</figure>

Three things in the script deserve attention:

1. **Linear keys.** In testing, `keyframe_insert()` from Python produced Bezier keys even with the preference `edit.keyframe_new_interpolation_type` set to `LINEAR`, so the script sets the interpolation on each key point. A Bezier turntable slows down at the start and end of the loop, which looks like a stutter on every repeat. The check `pivot at frame 8 = 315 degrees` confirms linear motion: 7 steps of 45 degrees.
2. **F-curves in Blender 5.** `action.fcurves` no longer exists; F-curves live in a channelbag for the action slot, reached with `bpy_extras.anim_utils.action_get_channelbag_for_slot(action, slot)`.
3. **Assembling with numpy.** `image.pixels` is a flat RGBA float array, bottom row first. Reshape each frame to `(H, W, 4)`, paste it into a wide array, and write the result back with `pixels.foreach_set()`, which is far faster than assigning to `pixels[:]` element by element.

For a store page or social post, render 120 to 240 frames (5 to 10 seconds at 24 fps) to PNG and encode with FFmpeg, or set the output's media type to video.

## 16.10 The compositor in Blender 5.x

The compositor changed twice in the 5.x series, and scripts from older tutorials fail on both changes.

In **5.0** the compositor's node tree stopped being `scene.node_tree` and became a node group of type `CompositorNodeTree` assigned to the scene. In **5.3** the compositor became an **effects stack**, like a modifier stack: `scene.compositor_effects` is a collection of `SceneCompositorEffect` items, each with a `node_group`, an `enable_for_render` and an `enable_for_preview` switch. According to the 5.3 release notes, each effect's output is passed to the next effect, the default tree is a Group Input wired to a Group Output (no Render Layers node), and the stack appears in a Compositor tab of the Properties editor. `scene.compositing_node_group` still exists; in 5.3 its documentation says it reads and sets the node group of the active effect, and creates an effect if none exists, so 5.0-era scripts keep working for a single effect.

The beauty script builds one effect group with an `Image` input and output:

| Node | Python type | Role |
| --- | --- | --- |
| Group Input | `NodeGroupInput` | The image from the render or the effect above |
| Glare | `CompositorNodeGlare` | `Type` input set to `Fog Glow`; threshold 1.5 so only the emissive lamp glows |
| Ellipse Mask | `CompositorNodeEllipseMask` | White ellipse, 85% by 75% of the frame |
| Blur | `CompositorNodeBlur` | Softens the mask edge by 120 pixels |
| Map Range | `ShaderNodeMapRange` | Maps mask 0..1 to 0.62..1, so corners keep 62% of their light |
| Mix (Multiply) | `ShaderNodeMix` | Multiplies the image by the remapped mask |

Notice that glare settings are **inputs** in 5.x, not node properties: `glare.inputs["Type"].default_value = 'Fog Glow'`. The menu offers `Bloom`, `Ghosts`, `Streaks`, `Fog Glow`, `Simple Star`, `Sun Beams` and `Kernel`. The release notes also mention a built-in Bloom asset that can be added as an effect in one click.

The script sets `render.compositor_device = 'CPU'`. In the `bpy` module the default was `GPU`, which needs a graphics context that a headless machine does not have. A render farm without GPUs needs the same line.

Be aware that mask and blur sizes are in pixels. A 120 pixel blur is soft at 960x640 and enormous at 240x160, so the small test renders in the script exaggerate the vignette. For a rig used at several resolutions, drive the size from `render.resolution_x`.

## 16.11 Render passes and Cryptomatte

A beauty render is one image. A compositing artist, or you a week later, wants its parts: the diffuse color alone for paint-overs, normals for relighting, a mist pass for atmospheric depth, and **Cryptomatte** IDs that give a clean anti-aliased mask for any object or material by picking it.

```python
# file: ch16_passes.py
"""Chapter 16: render passes and Cryptomatte into one multilayer EXR, then list them.

Needs work/ch16_beauty.blend. Reads the EXR header with plain Python, so the check
does not depend on any image library.
"""
import os
import struct
import bpy
import adv_common as C

bpy.ops.wm.open_mainfile(filepath=C.work("ch16_beauty.blend"))
s = bpy.context.scene
vl = s.view_layers[0]
s.compositor_effects["Portfolio Finish"].enable_for_render = False

# 1. Passes a compositor or a paint-over artist actually uses.
for p in ("use_pass_z", "use_pass_normal", "use_pass_diffuse_color", "use_pass_emit",
          "use_pass_ambient_occlusion", "use_pass_mist",
          "use_pass_cryptomatte_object", "use_pass_cryptomatte_material"):
    setattr(vl, p, True)
vl.pass_cryptomatte_depth = 4          # 4 IDs per pixel: enough for overlapping edges
vl.cycles.denoising_store_passes = True  # noisy image, albedo and normal for re-denoising
s.world = s.world or bpy.data.worlds.new("World")   # the beauty file has none: black
s.world.mist_settings.start, s.world.mist_settings.depth = 4.0, 6.0

# 2. Multilayer EXR keeps every pass in one file, in linear float. In 5.x the
#    output first picks a media type (image, multi-layer image or video), and
#    the file formats on offer depend on it.
fmt = s.render.image_settings
fmt.media_type = 'MULTI_LAYER_IMAGE'
fmt.file_format = 'OPEN_EXR_MULTILAYER'
fmt.color_depth = '16'                 # half float: plenty for beauty work
fmt.exr_codec = 'DWAA'                 # lossy but tiny; use ZIP for data you will re-grade
s.render.engine = 'CYCLES'
s.cycles.samples = 16
s.render.resolution_x, s.render.resolution_y = 480, 320
s.render.filepath = C.work("ch16_passes.exr")
bpy.ops.render.render(write_still=True)
path = s.render.filepath


def exr_channels(path):
    """Channel names from every header of an OpenEXR file.

    A multilayer EXR from Blender 5.x is a multi-part file: one header per
    part, each with its own 'channels' attribute, and an empty header at the end.
    """
    with open(path, "rb") as f:
        data = f.read(1 << 20)
    magic, version = struct.unpack("<II", data[:8])
    assert magic == 20000630, "not an EXR file"
    multipart = bool(version & 0x1000)
    names, pos = [], 8
    while data[pos] != 0:                       # one loop per header (part)
        while data[pos] != 0:                   # one loop per attribute
            end = data.index(b"\0", pos)
            attr, pos = data[pos:end].decode(), end + 1
            end = data.index(b"\0", pos)
            pos = end + 1                       # skip the attribute's type name
            size = struct.unpack("<i", data[pos:pos + 4])[0]
            body, pos = data[pos + 4:pos + 4 + size], pos + 4 + size
            if attr == "channels":
                i = 0
                while body[i] != 0:             # name\0 + 16 bytes of channel info
                    end = body.index(b"\0", i)
                    names.append(body[i:end].decode())
                    i = end + 1 + 16
        pos += 1                                # end of this header
        if not multipart:
            break
    return names, multipart


chans, multipart = exr_channels(path)
passes = {}
for c in chans:
    layer_pass, _, comp = c.rpartition(".")
    passes.setdefault(layer_pass, []).append(comp)
print(f"EXR: {os.path.getsize(path) // 1024} KB, multi-part: {multipart}, "
      f"{len(chans)} channels in {len(passes)} passes")
for name, comps in sorted(passes.items()):
    print(f"  {name:36s} {''.join(sorted(comps))}")
```
```text
EXR: 5221 KB, multi-part: True, 49 channels in 17 passes
  ViewLayer.Ambient Occlusion          BGR
  ViewLayer.Combined                   ABGR
  ViewLayer.CryptoMaterial00           abgr
  ViewLayer.CryptoMaterial01           abgr
  ViewLayer.CryptoObject00             abgr
  ViewLayer.CryptoObject01             abgr
  ViewLayer.Denoising Albedo           BGR
  ViewLayer.Denoising Depth            Z
  ViewLayer.Denoising Normal           XYZ
  ViewLayer.Denoising Roughness        X
  ViewLayer.Denoising Specular Albedo  BGR
  ViewLayer.Depth                      Z
  ViewLayer.Diffuse Color              BGR
  ViewLayer.Emission                   BGR
  ViewLayer.Mist                       Z
  ViewLayer.Noisy Image                ABGR
  ViewLayer.Normal                     XYZ
```

What the output shows:

1. **A multilayer EXR is a multi-part file in 5.x.** The first header lists only `Combined`; the other passes are in further parts. The script reads every header with plain `struct`, which is a useful skill when a pipeline tool must check a render without an image library.
2. **The media type comes first.** `image_settings.media_type` is `IMAGE`, `MULTI_LAYER_IMAGE` or `VIDEO`, and `OPEN_EXR_MULTILAYER` and `FFMPEG` appear in the format list only with the matching type. Setting the format first raised *enum "OPEN_EXR_MULTILAYER" not found*.
3. **Cryptomatte depth 4** gave two EXR layers per type (`CryptoObject00` and `01`), each holding two ID-coverage pairs. Depth 6 is the usual choice when hair or foliage overlaps many objects per pixel.
4. **Stored denoising data** (`Noisy Image`, `Denoising Albedo`, `Denoising Normal`) lets you denoise again in the compositor with the Denoise node, at a different strength, without re-rendering.

The file was 5.2 MB for 480x320 with 49 channels, half float and DWAA compression. At 1920x1080 that is about 70 MB a frame, so keep all passes for stills and choose a few for animation.

## 16.12 Rendering from the command line and on a farm

The `blender` program was not available in the environment that tested this book, so the commands in this section were not run; they follow the Blender 5.3 manual's command line pages. Arguments are executed in order, so `-f` and `-a` must come last:

```text
# One still, frame 1, using the file's settings
blender -b portfolio.blend -f 1

# The turntable: frames 1 to 8, PNG, numbered output, then render the animation
blender -b ch16_turntable.blend -o //turn/frame_#### -F PNG -s 1 -e 8 -a

# Pick the Cycles device and print memory and time statistics
blender -b portfolio.blend -f 1 -- --cycles-device CPU --cycles-print-stats

# Run a setup script first, and fail the job if the script raises
blender -b portfolio.blend --python-exit-code 1 -P farm_setup.py -f 1
```

`--cycles-device` accepts `CPU`, `CUDA`, `OPTIX`, `HIP`, `ONEAPI` and `METAL`, and `+CPU` appended to a GPU device uses both. Cycles options must follow the double dash.

A render farm, whether a commercial service, a few office machines running Flamenco, or a shell loop over SSH, needs the same things from your file:

1. **Every path relative** (`//textures/...`) or packed, so the file works on another machine. Chapter 19 covers external data tools.
2. **No dependence on add-ons or preferences**: test with `--factory-startup`.
3. **Settings in the file**, not in your head: samples, time limit, output path with `#` padding, file format.
4. **One frame per task.** Splitting by frame makes failures cheap: a crashed frame is re-queued, not a whole job.
5. **The device decided by the farm**, not the file: pass `--cycles-device` per machine.
6. **A seed per frame for animation** (`cycles.use_animated_seed`) so noise does not sit still on screen like dirt on a lens.

## 16.13 Walkthrough: a linked rim light by hand

Do this once in the interface, so the Python version makes sense.

1. Open the beauty file and select the **Rim** light.
2. In the **Object Properties** tab, expand the **Shading** panel and its **Light Linking** sub-panel.
3. Beside **Receiver Collection**, click **New**. Blender creates a dedicated linking collection that is not part of the scene layout; rename it `Rim.receivers`.
4. Drag the **Hero** collection from the Outliner onto the receiver list. Each row has a toggle that switches the entry between include and exclude; leave Hero included.
5. Switch the viewport to **Rendered** shading (**Z**, then **Rendered**) with Cycles. The bright patch on the backdrop behind the Scavenger disappears; the rim on the shoulders stays.
6. Alternative from the manual: select the receiver objects, then the light last, press **Ctrl+L** and choose **Link Receivers to Emitter**.
7. To stop the rim being blocked by the backpack, create `Rim.blockers` in the **Blocker Collection** field and set the backpack to **Exclude**. Expect slightly longer renders: shadow linking traces extra rays.

## 16.14 Common mistakes

| Mistake | Symptom | Fix |
| --- | --- | --- |
| Raising samples to fix fireflies | Render time triples, white dots remain | Clamp indirect at 3 to 10; check for tiny bright emitters and sharp glossy |
| Light linking to a scene collection | Lighting changes when someone reorganizes the Outliner | Use dedicated `Light.receivers` collections |
| Setting `scene.node_tree` or `glare.glare_type` | `AttributeError` on 5.x | `scene.compositor_effects` (5.3) or `compositing_node_group`; Glare settings are node inputs |
| GPU compositor on a headless farm | Compositor step fails or is skipped | `render.compositor_device = 'CPU'` |
| Setting `OPEN_EXR_MULTILAYER` directly | Enum not found error | Set `image_settings.media_type = 'MULTI_LAYER_IMAGE'` first |
| Bezier keys on a turntable | Visible hitch at each loop | Set key interpolation to `LINEAR`; render frames 1 to N, key N+1 |
| Clay render with emissive materials | Glowing white blobs in a clay shot | A material override replaces emission too; keep it on its own view layer |
| Wire that shows hidden edges | Busy, unreadable wireframe | Freestyle with visibility set to Visible, or occluding clay under modifier wire |
| Pushing exposure to fix a dark scene | Noisy, flat image | Add or move light; use exposure for the last half stop |
| `#` marks in a still's output path | A file literally named `shot_####.png` | `render(write_still=True)` does not expand them; set the path to `render.frame_path(frame=n)` first |
| Absolute texture paths | Pink textures on the farm | Make paths relative and test with `--factory-startup` on another machine |

## 16.15 Pro tips

- Keep one **portfolio template** file: cyclorama, camera rig, lights, linking collections, compositor effect and view layers for beauty and clay. Append the asset and render.
- Render clay and beauty from **two view layers** of the same scene; both come out of one render command, perfectly aligned.
- Match **camera height and focal length** across every asset in a portfolio. Consistency reads as professionalism.
- Put the **stats** (triangles, texture sizes, materials) on the image itself or right below it. Reviewers look for them.
- Use **False Color** once per shot to check exposure; it takes seconds and catches clipped highlights.
- Use `cycles.time_limit` on farm renders to cap a frame that has gone wrong, and check the log for frames that hit it.

## Exercises

1. **Shadow linking.** Using the beauty file, give the Key light a blocker collection that excludes the Hero collection, so the Scavenger no longer casts a key shadow on the floor and barrel (a common trick when a character shadow spoils a prop). Print the blocker entries and their link state, render a small image before and after, and report how many pixels got brighter and where.
2. **A sample budget.** Render the beauty at 480x320 with 16, 64 and 256 maximum samples (adaptive threshold 0.02, denoising on) and at 1,024 samples as a reference. Print the time and the mean absolute difference from the reference for each. Which count would you use for a portfolio still, and why?
3. **Effects by hand.** In the interface, open the Compositor tab of the Properties editor, disable the Portfolio Finish effect for the viewport only, and add the built-in Bloom effect below it. Describe what changes on the lamp and why the order of effects matters.
4. **A clay turntable.** Write a script that renders a 12-frame clay turntable (30 degrees per frame) of the Scavenger and props together by orbiting the camera instead of turning the character, and assembles it into a 4 by 3 contact sheet. Explain how the lighting differs from the strip in section 16.9.
5. **A farm-ready render script.** Write `render_job.py` that takes `--samples`, `--res WxH`, `--frame` and `--out` after `--`, applies them to the open file and renders one frame, exiting with status 1 if the output file is missing. Run it with the `bpy` module by setting `sys.argv` yourself, and show the blender command a farm would use.
