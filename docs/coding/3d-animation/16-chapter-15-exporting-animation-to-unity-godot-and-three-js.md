# Chapter 15. Exporting animation to Unity, Godot and three.js


An animation is only finished when it plays correctly in the engine, and most game animation bugs happen at export: wrong scale, flipped axes, missing clips, sliding loops or bones the engine cannot find. This chapter gives a clean export checklist, a tested Blender export script, and the import steps for the three engines covered in the library. *Advanced Blender for Game Developers*, chapter 18, builds a full validation and multi-engine export pipeline; this chapter covers the animation-specific essentials.

## Formats

| Format | Strengths | Engines |
| --- | --- | --- |
| glTF 2.0 (.glb binary, .gltf text) | Open standard, compact, precise; carries meshes, skins, shape keys, materials and multiple named animations | Godot (native), three.js (native), Unity (with the glTFast package), Unreal (built-in importer) |
| FBX | Industry workhorse; every DCC and engine reads it | Unity (native), Unreal (native), Godot (via its FBX importer) |
| .blend directly | No export step | Godot imports .blend files by running Blender in the background (needs Blender installed and its path set) |

For Godot and three.js, prefer glTF. For Unity, FBX is the traditional route and glTF works through glTFast. Whichever you use, export a test character early in a project and fix the pipeline before animating hundreds of clips.

## The animation export checklist

1. **Scale and units.** Model and animate in metres at real scale. Apply object scale (Ctrl A ▸ Scale) on the armature and meshes before rigging, or scale will be baked oddly into every bone.
2. **Axes.** Blender is Z-up; glTF, Unity and Godot are Y-up. The exporters convert, but rest poses with stray rotations on the armature object cause tilted characters. Keep the armature object at zero rotation.
3. **Root bone.** Keep one root bone at the origin as the top of the hierarchy, and put root motion on it (chapter 14).
4. **Deform bones only.** Engines need only the deform skeleton. Control and mechanism bones should be excluded (FBX: Only Deform Bones; in glTF use the Deforming Bones Only option), which means the controls’ motion must be **baked** onto the deform bones.
5. **Bake.** Constraints, IK, drivers and F-curve modifiers do not export. Bake the final motion to keys on the deform bones (Pose ▸ Animation ▸ Bake Action, with Visual Keying and Clear Constraints, on a copy) or let the exporter sample every frame.
6. **One clip per action.** Name actions clearly (`Walk`, `Run`, `Attack_01`), keep each in its own action, and export them as separate clips (the glTF exporter’s Actions or NLA Tracks mode; FBX’s All Actions or NLA Strips).
7. **Frame ranges and loops.** Set each action’s frame range (Action Properties ▸ Manual Frame Range) so loops do not include the duplicate closing frame.
8. **Whole frames.** Snap keys to whole frames, and author at the frame rate your team agreed (often 30 fps).
9. **Skin limits.** Limit vertex influences to what the engine supports (commonly 4) and normalise weights.
10. **Test in engine.** Watch every clip in the engine, looping, at gameplay speed.

## A tested export

The script below builds a tiny skinned character with a three-bone skeleton and two actions, a looping wave and a one-shot bow, pushes each to an NLA track, and exports a GLB with one animation per track and every frame sampled. It then reads the GLB back to check what an engine will receive. It was run with `bpy` 5.3.1.

```python
import bpy, json, math, struct, os, tempfile
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = 30

# A tiny rigged character: a two-bone "arm" with a box mesh weighted to it
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 1))
mesh = bpy.context.active_object
mesh.scale = (0.2, 0.2, 1.0); bpy.ops.object.transform_apply(scale=True)
arm = bpy.data.armatures.new("Rig")
rig = bpy.data.objects.new("Rig", arm)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='EDIT')
root = arm.edit_bones.new("root"); root.head = (0, 0, 0); root.tail = (0, 0.3, 0)
b1 = arm.edit_bones.new("upper"); b1.head = (0, 0, 0.5); b1.tail = (0, 0, 1.0); b1.parent = root
b2 = arm.edit_bones.new("lower"); b2.head = b1.tail; b2.tail = (0, 0, 1.5)
b2.parent, b2.use_connect = b1, True
bpy.ops.object.mode_set(mode='OBJECT')
mesh.select_set(True); rig.select_set(True); bpy.context.view_layer.objects.active = rig
bpy.ops.object.parent_set(type='ARMATURE_AUTO')

# Two actions: a looping wave and a one-shot bow. Each is pushed to an NLA track
# so the exporter sees it as a separate clip.
def make_action(name, keys):
    rig.animation_data_create()
    action = bpy.data.actions.new(name)
    rig.animation_data.action = action
    pb = rig.pose.bones["lower"]; pb.rotation_mode = 'XYZ'
    for f, deg in keys:
        pb.rotation_euler.x = math.radians(deg)
        pb.keyframe_insert("rotation_euler", index=0, frame=f)
    action.use_fake_user = True
    track = rig.animation_data.nla_tracks.new(); track.name = name
    track.strips.new(name, int(keys[0][0]), action)
    rig.animation_data.action = None
make_action("Wave", [(1, -30), (16, 30), (31, -30)])
make_action("Bow",  [(1, 0), (10, 70), (25, 70), (40, 0)])

out = os.path.join(tempfile.mkdtemp(), "character.glb")
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB',
                          export_animations=True, export_animation_mode='NLA_TRACKS',
                          export_force_sampling=True)          # bake every frame for engines

# Read the GLB's JSON chunk to check what the engine will receive
with open(out, "rb") as fh:
    fh.read(12)                                     # header: magic, version, length
    length, kind = struct.unpack("<I4s", fh.read(8))
    gltf = json.loads(fh.read(length))
print(f"file size: {os.path.getsize(out)} bytes, nodes: {[n['name'] for n in gltf['nodes']]}")
print(f"skins: {len(gltf.get('skins', []))}, joints: {len(gltf['skins'][0]['joints'])}")
for anim in gltf["animations"]:
    inputs = [gltf["accessors"][s["input"]] for s in anim["samplers"]]
    duration = max(a["max"][0] for a in inputs) - min(a["min"][0] for a in inputs)
    counts = sorted({a["count"] for a in inputs})
    print(f"animation {anim['name']:<5} {len(anim['channels'])} channels, "
          f"sample counts {counts}, {duration:.2f} s")
```

```text
file size: 8248 bytes, nodes: ['lower', 'upper', 'root', 'Cube', 'Rig']
skins: 1, joints: 3
animation Wave  9 channels, sample counts [2, 31], 1.00 s
animation Bow   9 channels, sample counts [2, 40], 1.30 s
```

The GLB holds one skin with three joints and two named clips. Each clip has 9 channels (translation, rotation and scale for each of 3 bones). The animated channel is sampled on every frame (31 samples for the 1-second wave, 40 for the 1.3-second bow), while the exporter stores unchanging channels with just 2 samples to save space. The wave is 1.00 s long: frames 1 to 31 at 30 fps. For a seamless loop in an engine, the last sample duplicates the first; either set the action’s frame range to 1 to 30 before export, or trim it in the engine. (The bpy module also printed a harmless warning that its optional MeshOptimizer library was missing; it does not affect this export.)

## Unity 6

1. **Import.** Drop the FBX (or GLB with glTFast installed) into the Assets folder.
2. **Rig tab.** Choose **Humanoid** for human characters, which maps the skeleton to Unity’s Avatar so clips can be retargeted between humanoid characters, or **Generic** for anything else (creatures, robots, props). Check that the Avatar configuration shows every bone mapped.
3. **Animation tab.** Each clip appears with its frame range. Tick **Loop Time** (and Loop Pose if needed) for cycles. Root motion settings for each clip decide whether root rotation and position are baked into the pose or extracted; Unity shows loop-match indicators that turn green when the start and end poses match.
4. **Animator.** Build an Animator Controller (state machine) and assign it to the Animator component. Tick **Apply Root Motion** for root-motion clips.
5. **Events.** Add animation events in the clip’s import settings, for footsteps and hit frames.

From Blender, typical FBX settings for Unity: Apply Scalings set to FBX All, Forward -Z and Up Y, Apply Transform enabled, Only Deform Bones on, Add Leaf Bones off, Bake Animation on. Test with your Unity version, since defaults and recommendations shift between releases. These steps were written against the Unity 6 manual and were not run here.

## Godot 4

1. **Import.** Copy the GLB (or .blend) into the project. Godot imports it as a scene with an **AnimationPlayer** holding every clip.
2. **Loops.** In the Advanced Import Settings dialog, set each animation’s loop mode, or name clips with a `-loop` or `_loop` suffix in Blender, which Godot reads as an import hint and loops automatically.
3. **Retargeting.** For humanoids, set a **BoneMap** with the SkeletonProfileHumanoid in the import settings so animations can be shared between characters.
4. **AnimationTree.** Add an AnimationTree node with an AnimationNodeStateMachine or BlendSpace1D/2D root, as in chapter 14.
5. **Root motion.** Set the AnimationTree’s root motion track to the root bone, then read the motion each frame and apply it to the CharacterBody3D.

```gdscript
# Godot 4: apply root motion from an AnimationTree to a CharacterBody3D (not run here)
extends CharacterBody3D
@onready var tree: AnimationTree = $AnimationTree

func _physics_process(delta: float) -> void:
    var motion: Vector3 = tree.get_root_motion_position()
    velocity = (global_transform.basis * motion) / delta
    move_and_slide()
```

## three.js

three.js loads glTF with **GLTFLoader** and plays clips through an **AnimationMixer**, one per model. *Building 3D Browser Games with three.js* (chapter 7) covers the mixer in depth; the essentials:

```javascript
// three.js: load a GLB, play a looping clip and cross-fade to another (not run here)
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

const clock = new THREE.Clock();
let mixer, actions = {};

new GLTFLoader().load('character.glb', (gltf) => {
  scene.add(gltf.scene);
  mixer = new THREE.AnimationMixer(gltf.scene);
  for (const clip of gltf.animations) actions[clip.name] = mixer.clipAction(clip);
  actions.Wave.play();                                   // loops by default
  actions.Bow.setLoop(THREE.LoopOnce).clampWhenFinished = true;
});

function bow() {                                         // blend over 0.25 s
  actions.Bow.reset().play();
  actions.Wave.crossFadeTo(actions.Bow, 0.25, false);
}

renderer.setAnimationLoop(() => {
  if (mixer) mixer.update(clock.getDelta());
  renderer.render(scene, camera);
});
```

three.js has no built-in state machine or root motion: you write the state logic in JavaScript, and for root motion you read the root bone’s movement each frame and move the model yourself, or author in-place clips. Keep GLB files small for the web by sampling only what moves (the exporter’s default optimisation, seen in the script above) and compressing meshes.

## Troubleshooting

| Symptom in engine | Likely cause | Fix |
| --- | --- | --- |
| Character is 100 times too big or small | Unit scale mismatch | Apply scale; check exporter scale and unit options |
| Character lies on its back | Axis conversion or rotated armature object | Zero the armature’s rotation; check Forward and Up settings |
| Animation plays but IK or constraints are missing | Constraints do not export | Bake to deform bones, or sample all frames |
| Visible hitch every loop | Duplicate closing frame or mismatched slopes | Trim the range; match first and last poses |
| Feet slide | Speed mismatch between root motion or gameplay speed and the clip | Measure the clip’s speed (chapter 14) |
| Extra bones or “\_end” bones | Leaf bones or control bones exported | Only Deform Bones; Add Leaf Bones off |
| Mesh spikes when animating | Too many influences or unnormalised weights | Limit to 4 influences and normalise |

## Exercises

1. **Trim the loop.** Change the export script so the Wave clip exports 30 samples instead of 31, and confirm the duration becomes 0.97 s.
2. **Round trip.** Export the GLB and load it in three.js, Godot or Unity. Make the Wave loop and trigger the Bow with a key press.
3. **Diagnose.** A character imported into Godot plays its run with a visible hitch every cycle. List three things to check, in order.
