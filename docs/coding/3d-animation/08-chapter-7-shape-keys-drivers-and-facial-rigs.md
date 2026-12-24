# Chapter 7. Shape keys, drivers and facial rigs


Bones are good at rotating rigid parts, but soft shapes such as a smile, a blink or a flexing bicep are better stored as **shape keys**: sculpted versions of the whole mesh that blend in by a weight. Faces are usually built from both, tied together with **drivers** so an animator moves one control and many things respond. This chapter covers the three tools and how facial rigs combine them.

## Shape keys

A shape key (Maya: blend shape; 3ds Max: morph target; game engines: blend shape or morph target) stores a position for every vertex. The **Basis** key is the neutral mesh; every other key stores a variation, blended in with a value from 0 to 1. Several keys add together, so `smile_L` at 1.0 plus `blink_L` at 1.0 gives a smiling, blinking face.

Uses for shape keys:

| Use | Example |
| --- | --- |
| Facial expressions | Smile, frown, brow raise, blink, jaw open, phoneme shapes |
| Corrective shapes | Fixing the elbow crease when the arm bends 120 degrees |
| Muscle and flesh | Bicep bulge, belly compressing in a crouch |
| Cartoon effects | Squash, smears, extreme stretches |
| Mechanical | Folding fabric, inflating objects |

Blender 5.0 overhauled the shape key panel with multi-selection and drag-and-drop reordering, and added **Make Basis**, which turns the active key into the new neutral shape.

## Drivers

A **driver** sets a property from a formula of other properties, every time the scene updates. In the Graph Editor’s Drivers mode, a driver has variables (for example, a bone’s local Y location) and either an expression or a simple function (average, sum, min, max). A driver’s F-curve can then reshape the response, giving ease-in or a non-linear mapping.

The script below makes a smile shape key on a patch of mesh and drives it from a control bone: lifting the control 10 cm fully activates the smile. It was run with `bpy` 5.3.1.

```python
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)

# A plane stands in for a face patch; one shape key raises its middle row
bpy.ops.mesh.primitive_grid_add(x_subdivisions=4, y_subdivisions=4, size=2)
face = bpy.context.active_object
face.shape_key_add(name="Basis")
smile = face.shape_key_add(name="smile_L", from_mix=False)
for i, v in enumerate(smile.data):
    if abs(face.data.vertices[i].co.y) < 0.5:
        v.co.z += 0.2

# A one-bone smile control
arm = bpy.data.armatures.new("FaceRig")
rig = bpy.data.objects.new("FaceRig", arm)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='EDIT')
b = arm.edit_bones.new("smile_ctrl.L"); b.head = (1.5, 0, 0); b.tail = (1.5, 0, 0.3)
bpy.ops.object.mode_set(mode='POSE')

# Driver: moving the control 0 to 0.1 m (bone-local Y) drives smile_L 0 to 1
fc = smile.driver_add("value")
drv = fc.driver
drv.type = 'SCRIPTED'
var = drv.variables.new()
var.name, var.type = "y", 'TRANSFORMS'
t = var.targets[0]
t.id, t.bone_target = rig, "smile_ctrl.L"
t.transform_type, t.transform_space = 'LOC_Y', 'LOCAL_SPACE'
drv.expression = "clamp(y / 0.1, 0.0, 1.0)"

for y in (0.0, 0.05, 0.1, 0.2):
    rig.pose.bones["smile_ctrl.L"].location.y = y
    bpy.context.view_layer.update()
    print(f"control y = {y:.2f} m  ->  smile_L = {smile.value:.2f}")
```

```text
control y = 0.00 m  ->  smile_L = 0.00
control y = 0.05 m  ->  smile_L = 0.50
control y = 0.10 m  ->  smile_L = 1.00
control y = 0.20 m  ->  smile_L = 1.00
```

The `clamp` keeps the shape from going past 1.0 when the animator overshoots the control. Expressions like this one, built from arithmetic and a small set of functions, run in Blender’s fast built-in evaluator. Expressions that call arbitrary Python only run when the user allows scripts to auto-run, which is a security setting; avoid them in rigs you share.

## Corrective shape keys

A **corrective** (or pose-space) shape key fixes the deformation at a specific pose. You pose the arm at 120 degrees, sculpt the elbow so it looks right, save that as a shape key, then drive it from the elbow’s rotation so it fades in as the arm bends. The result is skinning that looks sculpted at the extremes. *Advanced Blender for Game Developers* (chapter 12) walks through building correctives for a game character, including how to export them.

## Facial rigs

Faces are the hardest part of rigging and the most important part of acting. Most facial rigs mix three approaches:

| Approach | Good for | Limits |
| --- | --- | --- |
| Bones (jaw, eyes, eyelids, tongue, many small face bones) | Jaw rotation, eyes, broad movement; cheap in games | Hard to get subtle, sculpted shapes |
| Shape keys (expressions and their components) | Sculpted, art-directed shapes; precise lip shapes | Many keys needed; combinations can clash and need correctives |
| Both, with drivers | Professional film and high-end game faces | More work to build and maintain |

A systematic way to design face shapes is the **Facial Action Coding System** (FACS), developed by psychologists Paul Ekman and Wallace Friesen in 1978, which breaks every facial expression into **action units** such as AU1 inner brow raiser, AU12 lip corner puller (the smile) and AU26 jaw drop. Film and AAA game face rigs are often built from FACS-based shapes, and many face-capture systems output FACS-like weights. Apple’s ARKit face tracking, for instance, outputs 52 blend-shape coefficients (such as `jawOpen` and `mouthSmileLeft`), which has made that set a common target for real-time face rigs.

## Face controls that animators like

- **On-face controls** that sit on the surface of the face (small handles at the brows, lip corners and cheeks), so you pose by grabbing the part you want to move.
- **A face GUI panel**: sliders in a box beside the head, often used for phonemes and blinks.
- **Eye controls** with an aim target the eyes look at, and a toggle between following the head and keeping the target fixed in the world.
- **Eyelid follow**: the lids move slightly with the eyes when they look up and down, which is easy to overlook and makes eyes look alive.
- **A sticky lips control** for slow mouth opening, and **a jaw control** that also moves the lower teeth and tongue.

Rigify’s face rig gives you bones and on-face controls out of the box. For capture-driven games, a FACS or ARKit-style shape set with a simple control panel is common.

## Exercises

1. **Two-way control.** Change the driver so moving the control down (negative Y) drives a second key, `frown_L`, while moving it up still drives `smile_L`.
2. **Corrective.** Bend a tube rigged as in chapter 5 to 90 degrees, sculpt a corrective shape key that keeps the outside of the bend round, and drive it from the middle bone’s rotation.
3. **FACS reading.** Look in a mirror and make a genuine smile and a polite smile. Which action unit appears in the genuine smile but not the polite one? (Hint: look at the outer eyes.)
