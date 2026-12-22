# Chapter 12: Exporting to game engines and the web


Everything so far ends here: getting the Walker out of Blender and into a game. The best format for that is **glTF 2.0**, an open standard from the Khronos Group designed to be the "JPEG of 3D": compact, fast to load and read directly by web and game engines. **FBX** is the older, proprietary format that Unity and Unreal pipelines still use widely. Blender exports both, and this chapter exports the Walker to both and checks the result.

## 12.1 glTF in brief

A glTF asset is a JSON description of a scene, nodes, meshes, materials, skins and animations, plus binary buffers of vertex data and images. It comes in two packagings:

| Form | Files | Use |
| --- | --- | --- |
| `.glb` (binary) | One file with everything inside | Shipping to engines and the web; the usual choice |
| `.gltf` + `.bin` + textures | Separate files | When you want to edit the JSON or share textures between assets |

glTF uses **Y up**, **metres**, **right-handed** coordinates and PBR metallic-roughness materials, the same model as Blender's Principled BSDF. The exporter converts Blender's Z up to Y up for you; with that option on, a model whose front faces Blender's −Y faces glTF's +Z, which is the direction three.js and Godot treat as the model's front.

| Engine or library | How it reads glTF |
| --- | --- |
| three.js | `GLTFLoader` |
| Godot 4 | Native import of `.glb` and `.gltf`; can also import `.blend` files directly by calling a local Blender in the background |
| Unreal Engine 5 | Built-in glTF importer through the Interchange framework |
| Unity | The glTFast package (`com.unity.cloud.gltfast`); FBX remains Unity's default |
| Babylon.js, PlayCanvas | Native loaders |

## 12.2 Exporter settings that matter

In **File > Export > glTF 2.0** the settings that matter most for games, and their Python names:

| Setting | Python | What to choose |
| --- | --- | --- |
| Format | `export_format` | `GLB` for one file |
| Limit to Selected | `use_selection` | On, with the mesh and its armature selected |
| +Y Up | `export_yup` | On |
| Apply Modifiers | `export_apply` | On (the Armature modifier is never applied) |
| Animation mode | `export_animation_mode` | `ACTIONS`: one glTF animation per action |
| Always Sample Animations | `export_force_sampling` | On, so IK and constraints are baked into keys |
| Export Deformation Bones Only | `export_def_bones` | On, so control bones stay out |
| Images | `export_image_format` | `AUTO` keeps PNG or JPEG as they are; `WEBP` makes smaller files |
| Compression | `export_draco_mesh_compression_enable` | Draco compression, for large web assets |
| Custom Properties | `export_extras` | On to pass game data through `extras` |

Custom properties are a simple way to send gameplay data with an asset. Add a property such as `hit_points = 120` to an object in **Object Properties > Custom Properties**, export with Custom Properties on, and it appears in that node's `extras` in the glTF, where your engine's import script can read it.

## 12.3 Running project: export the Walker

```python
# file: walker_export.py
"""Chapter 12: export the Walker as glTF binary (.glb) and FBX, then inspect the .glb."""
import json
import os
import struct
import bpy

bpy.ops.wm.open_mainfile(filepath="walker_anim.blend")
os.makedirs("export", exist_ok=True)

# Select only what ships: the rig and the mesh skinned to it.
bpy.ops.object.select_all(action="DESELECT")
for name in ("WalkerRig", "Walker"):
    bpy.data.objects[name].select_set(True)

# 1. glTF 2.0 binary: one file holding mesh, skin, materials, textures, clips.
bpy.ops.export_scene.gltf(
    filepath="export/walker.glb",
    export_format="GLB",
    use_selection=True,
    export_yup=True,                     # glTF is Y-up; Blender is Z-up
    export_apply=True,                   # apply modifiers (except Armature)
    export_animations=True,
    export_animation_mode="ACTIONS",     # one glTF animation per action
    export_force_sampling=True,          # bake IK and constraints into keys
    export_def_bones=True,               # deforming bones only, no IK controls
    export_image_format="AUTO",
)

# 2. FBX for engines that prefer it (Unity, Unreal).
bpy.ops.export_scene.fbx(
    filepath="export/walker.fbx",
    use_selection=True,
    apply_scale_options="FBX_SCALE_ALL", # 1 Blender metre = 1 engine unit
    object_types={"ARMATURE", "MESH"},
    use_armature_deform_only=True,
    add_leaf_bones=False,                # no extra "_end" bones
    bake_anim=True,
    bake_anim_use_all_actions=True,
    path_mode="COPY", embed_textures=True,
)

def read_glb(path):
    """A .glb is a 12-byte header, a JSON chunk, then a binary chunk."""
    with open(path, "rb") as f:
        magic, version, length = struct.unpack("<4sII", f.read(12))
        chunk_len, chunk_type = struct.unpack("<I4s", f.read(8))
        doc = json.loads(f.read(chunk_len))
    assert magic == b"glTF" and chunk_type == b"JSON"
    return version, length, doc

version, length, gltf = read_glb("export/walker.glb")
mesh = gltf["meshes"][0]
tris = sum(gltf["accessors"][p["indices"]]["count"] // 3 for p in mesh["primitives"])
print(f"walker.glb: glTF {version}, {length / 1024:.0f} KB")
print(f"  meshes {len(gltf['meshes'])}, primitives {len(mesh['primitives'])}, triangles {tris}")
print(f"  joints {len(gltf['skins'][0]['joints'])}:",
      ", ".join(gltf["nodes"][j]["name"] for j in gltf["skins"][0]["joints"]))
print("  materials:", [m["name"] for m in gltf["materials"]])
print("  images:", [i.get("name") for i in gltf.get("images", [])])
for anim in gltf["animations"]:
    times = gltf["accessors"][anim["samplers"][0]["input"]]
    print(f"  animation {anim['name']!r}: {len(anim['channels'])} channels, "
          f"{times['max'][0]:.2f} s")
print(f"walker.fbx: {os.path.getsize('export/walker.fbx') / 1024:.0f} KB")
```

Output:

```text
walker.glb: glTF 2, 618 KB
  meshes 1, primitives 2, triangles 1920
  joints 11: pelvis, thigh.L, shin.L, foot.L, thigh.R, shin.R, foot.R, torso, gun.L, gun.R, head
  materials: ['Walker_Paint', 'Walker_Glass']
  images: ['Walker_Normal', 'Walker_BaseColor', 'Walker_Metallic-Walker_Roughness']
  animation 'Idle': 33 channels, 2.00 s
  animation 'Walk': 33 channels, 1.00 s
walker.fbx: 756 KB
```

The output confirms everything the engine needs:

1. **1,920 triangles in two primitives**: one per material, paint and glass.
2. **Eleven joints** and no control bones: `root`, `foot_ik` and `knee_pole` stayed out because they do not deform.
3. **Both animations**, Walk at 1.00 s and Idle at 2.00 s, each with 33 channels: a translation, rotation and scale channel for each of the eleven joints. Sampling turned the IK-driven leg motion into plain joint rotations.
4. **Three images**: the exporter combined the separate metallic and roughness textures into one image named `Walker_Metallic-Walker_Roughness`, with roughness in green and metallic in blue as glTF requires.

The exporter also printed warnings: that one texture is used by more than one image node, which is harmless here, and that it baked the animation because some channels mix interpolation types, which is exactly what we want. In the test environment it also reported that the Draco and meshoptimizer compression libraries were missing, because the `bpy` module from PyPI does not include them. The full Blender download does include Draco.

The function `read_glb` shows how simple the binary format is: a 12-byte header (`glTF`, version, total length), then a chunk holding the JSON, then a chunk of binary data. Reading the JSON alone is enough for checks like these, which makes a good automated test for an asset pipeline.

## 12.4 FBX for Unity and Unreal

FBX export has more settings and more ways to go wrong. The ones that matter:

| Setting | Python | Why |
| --- | --- | --- |
| Apply Scalings: FBX All | `apply_scale_options="FBX_SCALE_ALL"` | Gives a unit scale of 1 so Unity does not show a scale of 100 |
| Forward −Z, Up Y | `axis_forward`, `axis_up` | Defaults; match most engines |
| Armature: Only Deform Bones | `use_armature_deform_only=True` | Leaves control bones out |
| Add Leaf Bones | `add_leaf_bones=False` | Stops an extra `_end` bone being added to every chain |
| Bake Animation, All Actions | `bake_anim`, `bake_anim_use_all_actions` | One take per action |
| Path Mode Copy, Embed Textures | `path_mode="COPY"`, `embed_textures=True` | Puts the textures inside the FBX |

Unity converts FBX's axes on import, and its **Bake Axis Conversion** import option can remove the −90 degree X rotation that Blender exports sometimes show on the root object. For Unreal, export at unit scale 1 and import with the default settings; Unreal converts metres to its centimetres.

## 12.5 In the engine

**three.js.** Load the `.glb`, add it to the scene and play a clip by name. This snippet is for three.js r160 or later and was not run in the book's test environment; the *Browser 3D Games with three.js* book covers loading and animation in depth.

```javascript
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";

const loader = new GLTFLoader();
const clock = new THREE.Clock();
let mixer;

loader.load("walker.glb", (gltf) => {
  scene.add(gltf.scene);
  mixer = new THREE.AnimationMixer(gltf.scene);
  const walk = THREE.AnimationClip.findByName(gltf.animations, "Walk");
  mixer.clipAction(walk).play();
});

function animate() {
  requestAnimationFrame(animate);
  if (mixer) mixer.update(clock.getDelta());
  renderer.render(scene, camera);
}
animate();
```

**Godot 4.** Copy `walker.glb` into the project folder. Godot imports it as a scene with a `Skeleton3D`, a `MeshInstance3D` and an `AnimationPlayer` holding Walk and Idle. In the import dock set the Walk and Idle animations to loop. Then play one from GDScript (not run here):

```gdscript
@onready var anim: AnimationPlayer = $Walker/AnimationPlayer

func _ready() -> void:
    anim.play("Walk")
```

**Unity.** Drop `walker.fbx` into the Assets folder. In the Rig tab choose **Generic** (the Walker is not a humanoid), and in the Animation tab tick **Loop Time** on each clip. Add an Animator Controller with Walk and Idle states. The *Unity and C#* book covers Animator Controllers and blend trees.

## 12.6 An export checklist

Before you send an asset to the engine:

1. Scale applied; one Blender unit is one metre; the origin is where the engine expects it.
2. Triangle count inside budget; no n-gons on curved surfaces; no loose geometry.
3. One mesh per skinned character; one material where possible.
4. UVs with margins; textures saved, in powers of two, with the right colour spaces.
5. Deforming bones only, named consistently; no more than four influences per vertex.
6. Every action has a clear name, a manual frame range and Fake User; loops close.
7. Export, then check the file: re-import into Blender, or read it with a script like `read_glb`, or open it in the engine.

## 12.7 Walkthrough: importing into each engine

**Godot 4.**

1. Copy `walker.glb` and nothing else into the project's folder; Godot embeds the textures.
2. Double-click it in the FileSystem dock to open the **Advanced Import Settings** dialog. In the Animation section, set Walk and Idle to **Loop Mode: Linear**.
3. For materials you want to edit in Godot, use **Actions > Extract Materials** to save them as resources.
4. Click **Reimport**. Instance the scene into a level, or right-click it and choose **New Inherited Scene** to add scripts and collision while keeping the import live.
5. Godot can also import `.blend` files directly when **Editor Settings > FileSystem > Import > Blender > Blender Path** points to a Blender install; it then runs Blender's glTF exporter in the background on every change.

**Unity 6.**

1. Drop `walker.fbx` into the Assets folder.
2. **Model** tab: Scale Factor 1 with **Convert Units** on; tick **Bake Axis Conversion** if the root shows a −90 degree X rotation.
3. **Rig** tab: Animation Type **Generic**, Root node `pelvis` if you use root motion.
4. **Animation** tab: select each clip, tick **Loop Time**, and **Apply**.
5. **Materials** tab: **Extract Textures** and **Extract Materials** to edit them, or remap to your own URP or HDRP materials.
6. For glTF instead of FBX, install the glTFast package from the Package Manager and drop the `.glb` in.

**Unreal Engine 5.**

1. Drag `walker.glb` (or the FBX) into the Content Browser. The Interchange import dialog opens.
2. Choose **Skeletal Mesh**, import animations, and leave the scale at 1; Unreal converts metres to its centimetres.
3. Unreal creates a Skeletal Mesh, a Skeleton, a Physics Asset (with generated collision bodies), materials, textures and Animation Sequences.
4. For collision on static meshes from FBX, export the `UCX_` meshes from chapter 5 with the render mesh.

**three.js.** Section 12.5 shows the loader. For production, compress meshes with Draco or meshoptimizer and textures with KTX2 (Basis Universal), and add `DRACOLoader`, `MeshoptDecoder` and `KTX2Loader` to the `GLTFLoader`. The command-line tool `gltf-transform` (an npm package) applies those compressions to an exported `.glb` and can also resize textures, which keeps your Blender export simple.

## 12.8 Checking an export by importing it back

The quickest sanity check needs no engine: import the `.glb` back into an empty Blender scene and compare it with the source.

```python
# file: roundtrip_check.py
"""Chapter 12: import the exported .glb back into an empty scene and compare."""
import bpy

bpy.ops.wm.open_mainfile(filepath="walker_anim.blend")
src_mesh = bpy.data.objects["Walker"].data
source = {"triangles": sum(len(p.vertices) - 2 for p in src_mesh.polygons),
          "deform bones": sum(1 for b in bpy.data.armatures["WalkerRig"].bones if b.use_deform),
          "actions": sorted(a.name for a in bpy.data.actions),
          "materials": len(src_mesh.materials)}

bpy.ops.wm.read_homefile(use_empty=True)          # a clean, empty scene
bpy.ops.import_scene.gltf(filepath="export/walker.glb")
# The importer also adds a small sphere used to draw bones; keep skinned meshes only.
mesh_obs = [o for o in bpy.data.objects if o.type == "MESH" and o.find_armature()]
print("imported objects:", sorted(o.name for o in bpy.data.objects))
rig = next(o for o in bpy.data.objects if o.type == "ARMATURE")
imported = {"triangles": sum(len(p.vertices) - 2 for o in mesh_obs for p in o.data.polygons),
            "deform bones": len(rig.data.bones),
            "actions": sorted(a.name for a in bpy.data.actions),
            "materials": len({m for o in mesh_obs for m in o.data.materials})}
for key in source:
    ok = "same" if source[key] == imported[key] else "DIFFERENT"
    print(f"{key:13s} source {str(source[key]):18s} imported {str(imported[key]):18s} {ok}")
print("Imported rig orientation:", tuple(round(v, 3) for v in rig.rotation_euler),
      "| Walker height:", round(max(o.dimensions.z for o in mesh_obs), 3), "m")
```

Output:

```text
imported objects: ['Icosphere', 'Walker', 'WalkerRig']
triangles     source 1920               imported 1920               same
deform bones  source 11                 imported 11                 same
actions       source ['Idle', 'Walk']   imported ['Idle', 'Walk']   same
materials     source 2                  imported 2                  same
Imported rig orientation: (0.0, 0.0, 0.0) | Walker height: 1.71 m
```

Triangles, deforming bones, actions and materials all survived. The importer also created an object called `Icosphere`: Blender's glTF importer adds a small sphere that it uses as a custom shape to display the imported bones, which is why the script counts only meshes that have an armature. The Khronos **glTF Validator**, available as a web page and a command-line tool, checks a file against the specification and is worth running in a pipeline too.

## 12.9 Common export mistakes

| Mistake | Symptom in the engine | Fix |
| --- | --- | --- |
| Scale not applied | Character 100 times too big or small, or skinning breaks | Apply scale; FBX: Apply Scalings FBX All |
| Exported everything | Cameras, lights, helpers and high-poly copies in the engine | Limit to Selected, or export a collection |
| Animation not sampled | IK-driven legs do not move | Always Sample Animations on |
| Wrong forward axis | Character faces backward | glTF: model faces −Y in Blender. FBX: Forward −Z, Up Y |
| Textures missing | Pink or white materials | GLB embeds; FBX needs Path Mode Copy with Embed Textures |
| Loop pops | One-frame hitch | Check frame ranges (chapter 10) and the engine's loop settings |
| Every clip includes all bones' scale channels | Larger files | Optimise animation size (chapter 19) |

## Exercises

1. **Custom properties.** Add custom properties `hit_points` (120) and `faction` ("scrap") to the Walker object, export with Custom Properties on, and print them from the `.glb`'s JSON. Where in the file do they appear?
2. **Smaller files.** Export the Walker with `export_image_format="WEBP"` and compare file sizes with the PNG export. In which engines and browsers would you choose WebP, and when would you avoid it?
3. **A pre-commit check.** Turn `read_glb` into a function `check(path, max_tris, expected_animations)` that returns a list of problems: too many triangles, missing or extra animations, and any exported node whose name contains `_ik` or `pole`. Run it on the Walker with the right rules and with stricter ones.
4. **Round trip in FBX.** Import `walker.fbx` back into an empty scene and compare it with the source like the 12.8 script. What differs from the glTF round trip, and why?
5. **gltf-transform.** If you have Node.js, run `npx @gltf-transform/cli optimize walker.glb walker_opt.glb --compress meshopt --texture-compress webp` and compare the file sizes. Load both in three.js and confirm the animation still plays.
