# Chapter 9. Crowds: from agents to thousands of animated characters


A stadium, a battlefield, a city street: crowds turn a scene from a set into a world. They are also the place where every per-character cost in the earlier chapters is multiplied by a thousand. Film crowds can spend hours of render time; game crowds have the same one or two milliseconds of animation budget as a single hero character. This chapter covers how crowd animation is driven, how clip libraries for crowds are planned, how variety is created cheaply, and how animation is moved onto the GPU with vertex animation textures, baked and checked in Blender.

## Layers of a crowd system

| Layer | Job | Typical tools |
| --- | --- | --- |
| Simulation | Where each agent goes: navigation, avoidance, flocking, behaviour | Navigation meshes, steering behaviours, reciprocal velocity obstacles; Houdini crowds and Golaem in film; Unreal Engine’s Mass framework in games |
| Animation selection | Which clip each agent plays, at what rate and phase, from its speed, turn rate and state | Small state machines, nearest-clip lookup, motion matching for nearby agents |
| Animation playback | Turning the chosen clip into a pose and a skinned mesh | Full skeletal evaluation near the camera; GPU playback further away |
| Variety | Making a thousand copies of a few characters look like individuals | Mesh and texture variants, colour tints, scale, clip offsets and rates, props |
| Level of detail | Spending effort where the camera is | Several representations, from full characters to impostors |

The relationship between simulation and animation is the first design decision. Either the **simulation leads** (agents move as the crowd solver says and animation is chosen to match, with some foot sliding accepted at distance) or the **animation leads** (agents follow their clips’ root motion and the solver only steers). Most systems let the simulation lead for the mass and switch the nearest agents to animation-led movement with foot locking, because foot sliding is only visible close up.

## Planning the clip library

A crowd needs enough clips that every agent’s speed is close to one of them, so play-rate adjustments stay invisible. The listing gives 5,000 pedestrians a normal spread of walking speeds (mean 1.35 m/s) and measures how many can be covered with a play-rate change of at most 20% for libraries of one to six walk clips.

```python
# c09_crowd_clips.py (core)
def coverage(clip_speeds):
    clip_speeds = np.array(clip_speeds)
    nearest = clip_speeds[np.abs(speeds[:, None] - clip_speeds[None]).argmin(1)]
    rate = speeds / nearest
    ok = np.abs(rate - 1) <= LIMIT
    return ok.mean(), np.abs(rate - 1).max()
```

Output (run):

```text
clips (m/s)                         agents within +-20% play rate   worst play-rate change
[1.35]                                     71.8 %                      63.0 %
[1.1, 1.6]                                 91.1 %                      45.5 %
[0.9, 1.25, 1.6, 2.0]                      99.2 %                      33.3 %
[0.8, 1.05, 1.3, 1.55, 1.8, 2.1]           99.8 %                      25.0 %
random start offsets False: largest group in the same pose = 5000 agents
random start offsets True : largest group in the same pose = 195 agents
```

One clip covers under three-quarters of the crowd; two clips cover 91%; four clips spaced about 0.35 m/s apart cover 99%. Beyond that, extra clips buy little. The same arithmetic works for any parameter (turn rate, slope, carrying weight) and gives a capture or keying list with a reason behind every entry.

The last two lines show the cheapest variety trick of all. If every agent starts its walk loop on frame 0, all 5,000 share the same pose on every frame, and the eye catches the synchronised march at once. Random start offsets spread them across the 30 frames of the loop so that the largest group in the same pose falls to under 200, scattered across the whole crowd. Small random play-rate changes (±5%) make sure they never drift back into step.

## Variety

Audiences notice repetition in three ways: identical silhouettes, identical colours and identical timing. Each has cheap fixes.

- **Silhouette:** several body meshes, interchangeable heads, hair and hats; scale variation of a few percent (more makes some agents look like children or giants); props such as bags, phones and umbrellas, each with its own arm layer.
- **Colour:** per-instance tints of clothing and skin from palettes chosen by an art director, not random RGB; texture variants.
- **Timing and motion:** start offsets and rate jitter as above; several clips per action (three idles, four walks); additive layers (looking around, gesturing) triggered at random intervals; and small per-agent differences in stride and posture applied through the same additive mechanism.

## Vertex animation textures

For distant agents, even an optimised skeletal pipeline is too expensive. The standard game technique is the **vertex animation texture** (VAT): bake the animated mesh’s vertex positions for every frame of a clip into a texture, one column per vertex and one row per frame, and let the vertex shader look up each vertex’s position for the current frame. The CPU does nothing per agent except set a time; thousands of instances are drawn in a single instanced call. Houdini’s game tools popularised the workflow, and the same files work in any engine whose shaders can read a texture in the vertex stage.

The listing builds a stand-in crowd character in Blender (a 1.8 m tube with 156 vertices skinned to a three-bone spine), animates a 24-frame sway loop, bakes the evaluated mesh on every frame into a half-float OpenEXR texture of offsets from the rest positions, then reads the file back as an engine would and rebuilds every frame.

```python
# c09_vat.py (bake and check; scene setup omitted)
rest = np.array([v.co[:] for v in body.data.vertices])
nv = len(rest)
pos = np.zeros((FRAMES, nv, 3), np.float32)
for f in range(1, FRAMES + 1):
    scene.frame_set(f)
    ev = body.evaluated_get(bpy.context.evaluated_depsgraph_get())
    m = ev.to_mesh()
    pos[f - 1] = [v.co[:] for v in m.vertices]
    ev.to_mesh_clear()
offsets = pos - rest[None]

img = bpy.data.images.new("vat", width=nv, height=FRAMES, alpha=True, float_buffer=True)
pixels = np.ones((FRAMES, nv, 4), np.float32); pixels[..., :3] = offsets
img.pixels.foreach_set(pixels.ravel())
settings = scene.render.image_settings
settings.file_format, settings.color_depth = "OPEN_EXR", "16"      # half floats
settings.exr_codec = "ZIP"
img.save_render(path, scene=scene)
```

Output (run in `bpy` 5.3.1):

```text
mesh: 156 vertices, 24 frames -> texture 156 x 24
largest offset 0.987 m; largest error after the EXR round trip 0.266 mm
file size 9.4 KB; raw half-float RGBA would be 29.2 KB
```

Every vertex of every frame comes back within 0.27 mm of the original, which is the precision of a half float at offsets of about a metre, far below what anyone can see on a distant agent. The file is small because neighbouring vertices and frames are similar and the EXR is compressed.

The practical rules for VATs:

| Decision | Options and trade-offs |
| --- | --- |
| What to store | Positions as offsets from rest (smaller numbers, better precision) or absolute positions; normals in a second texture or packed, or recomputed approximately |
| Precision | Half floats suit most crowds; for 8-bit textures, normalise each texture to the bounding box of its offsets and store the box in the material |
| Size | One column per vertex limits resolution: textures are usually capped at 4,096 or 8,192 pixels a side, so wrap long vertex lists into several rows per frame |
| Many clips | Stack clips vertically in one atlas and pass each agent’s clip start row and length to the shader |
| Blending | VATs do not blend well; switch clips on a shared beat, or crossfade two lookups for a few frames at double cost |
| Alternative | **Bone animation textures**: store bone matrices per frame instead of vertex positions and skin on the GPU; much smaller for detailed meshes, supports blending and attachments, slightly more shader work |

## Levels of detail for crowds

A typical game crowd uses several representations at once, chosen per agent each frame by distance and screen size:

1. **Near:** full skeletal characters with the normal pose graph, IK and cloth, perhaps a few dozen.
2. **Middle:** skeletal characters with a cheap graph, reduced bones and no IK, or bone-texture GPU skinning.
3. **Far:** vertex animation textures on simplified meshes.
4. **Very far:** impostors (camera-facing cards with pre-rendered animated sprites) or simply particles.

Switching between them is where crowds most often break. Switch at distances where the change is smaller than a pixel or two, keep the clip and phase continuous across the switch (the far representation must play the same clip at the same time as the near one), and add hysteresis so an agent at the boundary does not flicker between levels.

## Exercises

1. **Clip spacing.** Find the smallest set of clips that covers 99% of the pedestrians with a play-rate limit of 10% instead of 20%. What does halving the tolerance cost?
2. **Rows per frame.** A 12,000-vertex character must fit in textures no wider than 4,096 pixels. How many rows does each frame need, and how tall is the texture for a 60-frame loop? How much memory does it use in half-float RGBA?
3. **Turning crowds.** Add turn rate as a second parameter, with agents turning at up to ±60 degrees per second, and design the smallest library of walk-and-turn clips that keeps both speed and turn-rate adjustments under 20%.
