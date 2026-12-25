# Chapter 13. USD for animation


The second book (Chapter 14) followed a shot through a studio pipeline: linked rigs, caches, versions and reviews. Increasingly, the format that holds that pipeline together is **Universal Scene Description** (USD), which Pixar released as open source in 2016 and which is now developed as **OpenUSD**, with the Alliance for OpenUSD (formed in 2023 by Pixar, Adobe, Apple, Autodesk and NVIDIA) working on its standardisation. Blender, Maya, Houdini, Unreal Engine, Unity and NVIDIA Omniverse all read and write it. This chapter explains the parts of USD an animation team uses every day, builds a layered shot with the OpenUSD Python API, and round-trips a skinned, animated rig from Blender through USD to check that nothing was lost.

## The ideas that matter to animation

| Idea | What it means | Why animators care |
| --- | --- | --- |
| Stage and prims | A scene is a tree of prims (objects) with attributes | Same as any scene graph |
| Time samples | An attribute can hold a value per time code | Animation is just time-sampled attributes |
| Layers | A file holding opinions about prims; layers stack | Each department writes its own layer and never edits anyone else’s |
| Strength order | When layers disagree, the stronger one wins | Animation overrides layout, effects override animation, without copying data |
| Overrides (`over`) | An opinion about a prim defined elsewhere | An animation layer contains only what animation changed |
| References and payloads | Bring an asset’s file into the shot; payloads can be left unloaded | Load only the characters you are animating |
| Variant sets | Switchable alternatives inside an asset | Outfits, LODs, rig versions, chosen per shot |
| Value clips | Time samples split across many files, stitched together | Long caches without one enormous file |
| UsdSkel | A schema for skeletons, skinning and joint animation | Rigs and skeletal animation that travel between tools and engines |

The most important row is **layers**. In a file-copying pipeline, animation takes layout’s scene, changes it and saves a new scene; when layout changes later, someone has to merge by hand. In a layered USD pipeline, animation’s file contains only animation’s changes, and the shot is assembled by stacking department layers. A layout change flows into the shot automatically, and every value can be traced to the department that authored it.

## A layered shot

The listing writes four files: a **layout** layer that places a ball at 2 m and sets the frame range; an **animation** layer that overrides only the ball’s translation with 24 time samples of a fall and bounce; an **effects** layer that overrides only the ball’s visibility, hiding it from frame 23 when a simulation takes over; and a **shot** layer that stacks the three, strongest first.

```python
# c13_usd_layers.py (abridged)
anim = Sdf.Layer.CreateNew(paths["anim"])
s = Usd.Stage.Open(anim)
over = s.OverridePrim("/World/Ball")
attr = over.CreateAttribute("xformOp:translate", Sdf.ValueTypeNames.Double3)
for f in range(1, 25):                                # fall from 2 m, bounce at frame 13
    ...
    attr.Set(Gf.Vec3d(0.1 * (f - 1), 0, max(z, 0.0) + 0.2), Usd.TimeCode(f))
anim.Save()

shot = Sdf.Layer.CreateNew(paths["shot"])
shot.subLayerPaths = ["fx.usda", "anim.usda", "layout.usda"]
shot.startTimeCode, shot.endTimeCode, shot.timeCodesPerSecond = 1, 24, 24   # read from the root layer
shot.Save()

stage = Usd.Stage.Open(paths["shot"])
...
stage.MuteLayer(anim.identifier)
```

Output (run with `usd-core` 26.11):

```text
frame   translate (x, y, z)      visibility   value from
   1    (0.00, 0.00, 2.20)       inherited    anim.usda
   7    (0.60, 0.00, 1.70)       inherited    anim.usda
  13    (1.20, 0.00, 0.20)       inherited    anim.usda
  18    (1.70, 0.00, 1.39)       inherited    anim.usda
  22    (2.10, 0.00, 0.91)       inherited    anim.usda
  23    (2.20, 0.00, 0.60)       invisible    anim.usda
layers contributing to translate, strongest first: ['anim.usda', 'layout.usda']
time samples authored: 24  frame range: 1.0 to 24.0
with anim.usda muted, frame 13 translate = (0.0, 0.0, 2.0)
```

The composed shot shows animation’s values (the property stack lists `anim.usda` as strongest for the translation, with `layout.usda`’s static value underneath it) and effects’ visibility switch at frame 23, though neither file knows the other exists. Muting the animation layer brings back layout’s static placement without deleting or editing anything, which is how supervisors compare versions and how a broken layer is isolated in seconds. Note the small trap the listing had to handle: the frame range is read from the **root** layer of the stage, so it has to be set on the shot layer, not only on layout’s.

## UsdSkel and moving rigs between tools

USD’s skeletal schema stores a **skeleton** (joint names as paths, so `upper/lower` is a child of `upper`, plus rest and bind transforms), a **SkelAnimation** (time-sampled joint translations, rotations as quaternions and scales), and **skinning** data on meshes (joint indices and weights). It deliberately does not store rig controls, constraints or deformers: USD carries the *result* of a rig, not the rig. Rigs stay in the tool that runs them; USD moves animation between tools and into engines and renderers.

The Blender listing builds a two-bone arm with a skinned mesh, animates a shoulder raise and elbow bend over 24 frames, records where the wrist is on frame 12, and exports to USD. The second listing, run in a separate process with OpenUSD (not Blender), opens the file, finds the skeleton, and recomputes the wrist position on frame 12 from the skeletal animation alone.

```python
# c13_read_usd.py (core)
cache = UsdSkel.Cache()
for prim in stage.Traverse():
    if prim.IsA(UsdSkel.Skeleton):
        skel = UsdSkel.Skeleton(prim)
        query = cache.GetSkelQuery(skel)
        anim = query.GetAnimQuery()
        joints = list(skel.GetJointsAttr().Get())
        world = query.ComputeJointWorldTransforms(UsdGeom.XformCache(Usd.TimeCode(12)))
        lower = world[[j.split("/")[-1] for j in joints].index("lower")]
        tip = lower.Transform(Gf.Vec3d(0, 0.27, 0))      # bone tail: 0.27 m along its local Y
```

Output (run; the first line from `bpy` 5.3.1, the rest from `usd-core` 26.11):

```text
exported arm.usda ; Blender wrist at frame 12: (0.0, -0.3959, -0.0824)
up axis: Z  metres per unit: 1.0  frames 1.0 to 24.0
skeleton /root/Arm/Arm joints ['upper', 'upper/lower']
animated joint transforms on frames: [1.0, 2.0, 3.0] ... 24 samples
wrist at frame 12 from USD: (0.0, -0.3959, -0.0824)  difference from Blender: 0.000 mm
```

The export carries the axis convention (Z up), the units (metres), the frame range, both joints with their hierarchy and all 24 animated samples, and the wrist recomputed by an independent implementation lands exactly where Blender put it. This kind of **round-trip test** is worth automating for every tool pair in a pipeline (Blender to engine, Maya to Houdini, capture solver to animation tool), because conventions break silently: a centimetre scene read as metres, a Y-up file read as Z-up, a joint order changed by one exporter version. Chapter 14 turns tests like this into a pipeline habit.

## Practical rules for an animation USD pipeline

- **One department, one layer.** Layout, animation, character effects, effects and lighting each write their own layers; nobody edits another department’s file.
- **Overrides, not copies.** Animation layers should contain only animated attributes. If an animation layer contains the whole character, someone exported it wrong.
- **Bake at the boundary.** What leaves the animation department is baked time samples (skeletal animation or point caches), not live rig evaluation, so downstream departments do not depend on the rigging tool.
- **Keep time explicit.** Set time codes per second and frame ranges on every shot’s root layer, and agree whether animation is authored on whole frames or with subframe samples (motion blur needs subframes).
- **Check composition, not just files.** Tools such as `usdview` and the command-line `usdcat`, `usdtree` and `usdchecker` show what the composed stage contains and where each opinion comes from.

## Exercises

1. **A stronger opinion.** Add a fourth layer, `fix.usda`, above effects that nudges the ball’s translation on frame 13 only. What does the composed translation do on frames 12, 13 and 14, and why? (Hint: time samples in a stronger layer replace the whole set of samples, not just the frames they name.)
2. **Variants.** Give the ball a variant set `size` with variants `small` (radius 0.1) and `large` (radius 0.3) in the layout layer, select `large` in the shot layer, and print the composed radius.
3. **Round trip at 30 fps.** Change the Blender scene to 30 fps and export again. What time codes per second does the USD file declare, and what happens if a tool assumes 24?
