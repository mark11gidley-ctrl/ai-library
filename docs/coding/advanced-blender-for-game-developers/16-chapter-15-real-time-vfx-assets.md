# Chapter 15: Real-time VFX assets


Chapter 14 ended with a rule: a simulation is not shipped, its result is. This chapter is about the containers that carry those results into a game's effects system. Smoke becomes a **flipbook**, a grid of pre-rendered frames on one texture. Cloth, crumbling walls and other deforming meshes become **vertex animation textures** (VAT), where each texel holds a vertex position for one frame and the vertex shader moves the mesh. Sparks, chips and dust become small textures, small meshes and ribbons that the engine's particle system spawns by the hundred.

Each of these is a trade between memory, shading cost and fidelity, and each fails in ways that are invisible in Blender and obvious in the game: a tile that clips its smoke, a texture imported at the wrong precision, a vertex that reads another vertex's animation. The scripts in this chapter build the Scrapyard Outpost's exhaust puff, its banner and its breakaway wall as game VFX assets, and measure every conversion so that you can choose formats by numbers rather than habit.

## 15.1 The toolbox

| Technique | What the asset stores | Runtime cost | Typical use |
| --- | --- | --- | --- |
| Flipbook sprite | Frames of a rendered effect in one atlas | One textured quad per particle; fill rate | Smoke, fire, dust, explosions, magic |
| Mesh particle | A small mesh, a few variants | Triangles per particle, one material | Debris, shell casings, rocks, leaves |
| Trail or ribbon | A strip texture; the engine builds the strip | A few triangles per segment | Tracers, sword swings, exhaust streaks |
| Soft VAT | Per-vertex positions (and normals) per frame | Texture fetches in the vertex shader | Cloth, flags, melting, liquid surfaces |
| Rigid VAT | Per-piece position and rotation per frame | Same, but far fewer texels | Destruction, collapsing props |
| Bones | Joint transforms per frame (chapter 14) | Skinning | Anything that needs blending or LODs |

What the first five share is that the engine does almost no work to play them. A flipbook is a texture lookup with a frame index. A VAT is a texture lookup with a vertex index. No solver runs, no skeleton is evaluated, and thousands of instances can play at different times for the price of a per-instance start time.

## 15.2 Running project: a smoke flipbook

The exhaust smoke of chapter 14 could not be simulated in the `bpy` module used for this book (14.8), so this script builds a stand-in: a **procedural volume**, a soft sphere whose edge 4D noise pushes in and out. Animating the sphere's center and radius, the noise's time coordinate and the density gives a puff that rises, spreads, churns and thins. In the Blender application you would render a baked Mantaflow domain with exactly the same camera, film and packing steps.

```python
# file: ch15_flipbook.py
"""Chapter 15: render a smoke puff sequence with Cycles and pack it into a flipbook atlas."""
import math, os, time
import bpy, bmesh
import numpy as np
import adv_common as C

TILE, COLS, ROWS = 128, 4, 4             # 16 frames of 128 px in a 512 x 512 atlas
FRAMES = COLS * ROWS * 2                 # render twice as many: the odd ones check blending (15.3)

C.reset()
sc = bpy.context.scene
bm = bmesh.new()
bmesh.ops.create_cube(bm, size=2.4)      # the volume's bounds: a 2.4 m box around the puff
puff = C.mesh_object("SmokePuff", bm)
puff.location.z = 1.2

# The puff is a procedural volume: a soft sphere whose edge 4D noise pushes in and out.
# Animating the sphere's center, radius, noise time and density gives a
# rising, spreading, thinning puff without a fluid simulation (see 14.8).
mat = bpy.data.materials.new("Smoke")
nt = mat.node_tree
nt.nodes.clear()
N = nt.nodes.new
coord = N("ShaderNodeTexCoord")
sub = N("ShaderNodeVectorMath"); sub.operation = 'SUBTRACT'
ln = N("ShaderNodeVectorMath"); ln.operation = 'LENGTH'
div = N("ShaderNodeMath"); div.operation = 'DIVIDE'
fall = N("ShaderNodeMapRange")            # 1 at the center, 0 at the radius, negative beyond
fall.inputs["From Min"].default_value, fall.inputs["From Max"].default_value = 1.0, 0.0
fall.clamp = False
drift = N("ShaderNodeVectorMath"); drift.operation = 'ADD'
noise = N("ShaderNodeTexNoise"); noise.noise_dimensions = '4D'
noise.inputs["Scale"].default_value, noise.inputs["Detail"].default_value = 3.2, 3.0
warp = N("ShaderNodeMath"); warp.operation = 'MULTIPLY_ADD'   # noise * 1.6 - 0.8: about +-0.5
warp.inputs[1].default_value, warp.inputs[2].default_value = 1.6, -0.8
mul = N("ShaderNodeMath"); mul.operation = 'ADD'             # noise pushes the sphere's edge in and out
shape = N("ShaderNodeMapRange")           # soft edge: density ramps up over a band
shape.inputs["From Min"].default_value, shape.inputs["From Max"].default_value = 0.0, 0.9
dens = N("ShaderNodeMath"); dens.operation = 'MULTIPLY'
vol = N("ShaderNodeVolumePrincipled")
vol.inputs["Color"].default_value = (0.8, 0.78, 0.75, 1)
out = N("ShaderNodeOutputMaterial")
L = nt.links.new
L(coord.outputs["Object"], sub.inputs[0]); L(sub.outputs["Vector"], ln.inputs[0])
L(ln.outputs["Value"], div.inputs[0]); L(div.outputs["Value"], fall.inputs["Value"])
L(coord.outputs["Object"], drift.inputs[0]); L(drift.outputs["Vector"], noise.inputs["Vector"])
L(noise.outputs["Factor"], warp.inputs[0])
L(fall.outputs["Result"], mul.inputs[0]); L(warp.outputs["Value"], mul.inputs[1])
L(mul.outputs["Value"], shape.inputs["Value"]); L(shape.outputs["Result"], dens.inputs[0])
L(dens.outputs["Value"], vol.inputs["Density"])
L(vol.outputs["Volume"], out.inputs["Volume"])
puff.data.materials.append(mat)

def pose(t):
    """Puff state at normalized time t in [0, 1]."""
    sub.inputs[1].default_value = (0.0, 0.0, -0.6 + 0.6 * t)        # rises
    div.inputs[1].default_value = 0.30 + 0.55 * t                     # spreads
    drift.inputs[1].default_value = (0.0, 0.0, -0.6 * t)              # billows rise through it
    noise.inputs["W"].default_value = 1.2 * t                         # billows churn
    dens.inputs[1].default_value = 10.0 * (1.0 - t) ** 2 * min(1.0, t * 10 + 0.3)

# Orthographic camera facing the puff, sun from the upper left, transparent film.
cam = C.link(bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")))
cam.data.type, cam.data.ortho_scale = 'ORTHO', 2.4
cam.location, cam.rotation_euler = (0, -5, 1.2), (math.radians(90), 0, 0)
sc.camera = cam
sun = C.link(bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", 'SUN')))
sun.data.energy, sun.rotation_euler = 5.0, (math.radians(55), 0, math.radians(-50))
world = bpy.data.worlds.new("W"); sc.world = world
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.08, 0.09, 0.1, 1)
sc.render.film_transparent = True        # alpha = how much the smoke covers each pixel
sc.cycles.volume_step_rate = 4.0         # coarser volume steps: fine at 128 px
sc.cycles.volume_bounces = 0             # single scattering: faster, and keeps self-shadowing

frames = []
t0 = time.perf_counter()
for i in range(FRAMES):
    pose(i / (FRAMES - 1))
    path = C.render(C.work(f"ch15_smoke_{i:02d}.png"), res=(TILE, TILE), samples=128)
    img = bpy.data.images.load(path)
    px = np.empty(TILE * TILE * 4, np.float32)
    img.pixels.foreach_get(px)
    frames.append(px.reshape(TILE, TILE, 4))
    bpy.data.images.remove(img)
dt = time.perf_counter() - t0
F = np.stack(frames)                     # (32, 128, 128, 4), rows bottom-up as Blender stores them
np.save(C.work("ch15_smoke_frames.npy"), F)
print(f"rendered {FRAMES} frames at {TILE} px in {dt:.1f} s ({dt / FRAMES:.2f} s per frame)")

# Pack every other frame into the atlas. Engines read frame 0 at the top left
# and go row by row, but Blender's pixel rows start at the bottom, so the
# atlas row index is flipped when placing tiles.
atlas = np.zeros((ROWS * TILE, COLS * TILE, 4), np.float32)
for k in range(COLS * ROWS):
    r, c = divmod(k, COLS)
    y0 = (ROWS - 1 - r) * TILE
    atlas[y0:y0 + TILE, c * TILE:(c + 1) * TILE] = F[2 * k]
img = bpy.data.images.new("smoke_atlas", atlas.shape[1], atlas.shape[0], alpha=True)
img.pixels.foreach_set(atlas.ravel())
img.filepath_raw, img.file_format = C.work("ch15_smoke_atlas.png"), 'PNG'
img.save()
print(f"atlas {atlas.shape[1]} x {atlas.shape[0]}, {COLS} x {ROWS} tiles, "
      f"{os.path.getsize(img.filepath_raw) / 1024:.0f} KB as PNG")

alpha = F[::2, :, :, 3]
cover = (alpha > 0.02).mean(axis=(1, 2))
edge = np.maximum.reduce([alpha[:, 0].max(1), alpha[:, -1].max(1), alpha[:, :, 0].max(1), alpha[:, :, -1].max(1)])
print("coverage per frame: " + " ".join(f"{c:.2f}" for c in cover))
print(f"peak alpha on the tile border: {edge.max():.3f} (above ~0.01 means the smoke is clipped)")
print(f"frame 15 alpha mean {alpha[-1].mean():.3f}: the last frame must fade to nothing so the puff ends cleanly")
union = (alpha > 0.02).any(axis=0)
ys, xs = np.nonzero(union)
box = (ys.max() - ys.min() + 1) * (xs.max() - xs.min() + 1) / TILE ** 2
print(f"pixels ever covered: {union.mean():.0%} of the tile; a quad trimmed to them has {box:.0%} of the area")
```

```text
rendered 32 frames at 128 px in 161.8 s (5.06 s per frame)
atlas 512 x 512, 4 x 4 tiles, 244 KB as PNG
coverage per frame: 0.05 0.07 0.08 0.10 0.12 0.14 0.16 0.18 0.20 0.22 0.21 0.23 0.25 0.26 0.19 0.00
peak alpha on the tile border: 0.000 (above ~0.01 means the smoke is clipped)
frame 15 alpha mean 0.001: the last frame must fade to nothing so the puff ends cleanly
pixels ever covered: 30% of the tile; a quad trimmed to them has 49% of the area
```

The rendering choices are the ones every flipbook needs:

- **An orthographic camera.** A sprite is drawn as a flat card, so perspective inside the frame would be wrong from every angle but one. The puff's 2.4 m volume fills the camera's 2.4 m orthographic width.
- **Transparent film.** **Render Properties > Film > Transparent** makes the background alpha 0, so alpha is exactly how much smoke covers each pixel. That alpha is the particle's coverage in the engine.
- **Render more frames than you ship.** The script renders 32 frames and packs every second one into a 4 by 4 atlas. The 16 frames in between are kept as ground truth to measure frame blending (15.3).
- **Coarse volume settings.** `volume_step_rate = 4` and single scattering (`volume_bounces = 0`) keep a 128 pixel frame at about 5 seconds on four CPU cores. At this size the coarser ray marching is not visible.

The packing step has one trap. Engines and most texture tools put frame 0 at the **top left** of the atlas and read row by row. Blender stores pixel rows **bottom-up**, so writing frame 0 into the first rows of the array would put it at the bottom left of the saved image. The script flips the row index when it places tiles.

The checks print what an effects artist looks for before handing the atlas over:

- **Nothing touches the tile border** (peak alpha 0.000). Smoke that reaches the edge of its tile shows as a hard straight cut in the game, and with mipmapping it bleeds into the neighboring frame. The first version of this script used a 2 m volume box and reported 0.020 here: the rising puff reached the top of the box and of the frame, a clipped edge that only this check caught.
- **The last frame is empty** (mean alpha 0.001), so the puff ends cleanly instead of popping out of existence.
- **Only 30% of the tile is ever covered**, and a quad trimmed to the covered area would have 49% of the full tile's area. The engine draws and blends every pixel of the quad, covered or not, so the trimmed card halves the fill cost of this effect (15.9).

<figure markdown="span">
  ![Left: the 16-frame smoke flipbook atlas, 512 x 512, frame 1 at the top left. Right: the banner's vertex animation textures, one column per vertex and one row per frame (frame 1 at the bottom), shown five times taller: positions as 16-bit offsets within bounds (top, red = x, green = y, blue = z) and normals (bottom).](images/blender-advanced/fig_ch15_flipbook_vat.png){ loading=lazy }
  <figcaption>Left: the 16-frame smoke flipbook atlas, 512 x 512, frame 1 at the top left. Right: the banner's vertex animation textures, one column per vertex and one row per frame (frame 1 at the bottom), shown five times taller: positions as 16-bit offsets within bounds (top, red = x, green = y, blue = z) and normals (bottom).</figcaption>
</figure>

## 15.3 Frame blending and motion vectors

A 16-frame puff that plays over 2 seconds shows each frame for 3 game frames at 24 fps, or for 7 or 8 at 60 fps. Played as is, the steps are visible as stutter. Shaders hide them by **crossfading**: sample frame *i* and frame *i + 1* and mix them by the fractional part of the frame index. **Motion-vector blending** goes further: a second texture stores, for each pixel, how far the image moves between frames, and the shader shifts the two samples toward each other before mixing, so a billow slides into place instead of fading through.

Because 15.2 kept the in-between frames, the three approaches can be compared with the truth. The script computes motion vectors by block matching (for each 8 by 8 block of the next frame, find the offset in the previous frame that matches best), warps, blends and measures:

```python
# file: ch15_motion_vectors.py
"""Chapter 15: frame blending in a flipbook, plain crossfade versus motion vectors."""
import numpy as np
import adv_common as C

F = np.load(C.work("ch15_smoke_frames.npy"))          # 32 frames from ch15_flipbook.py
F = F.copy()
F[..., :3] *= F[..., 3:]                              # premultiply: blend color and coverage together
T, B, R = F.shape[1], 8, 8                            # tile size, block size, search radius in pixels

def flow(a, b):
    """Block matching: for each 8 x 8 block of b, the offset d with b(x) ~ a(x - d)."""
    pa = np.pad(a, R, mode="constant")
    nb = T // B
    best = np.full((nb, nb), np.inf)
    d = np.zeros((nb, nb, 2))
    bb = b.reshape(nb, B, nb, B).transpose(0, 2, 1, 3)
    for dy in range(-R, R + 1):
        for dx in range(-R, R + 1):
            sh = pa[R - dy:R - dy + T, R - dx:R - dx + T]          # a shifted by (dy, dx)
            err = ((sh.reshape(nb, B, nb, B).transpose(0, 2, 1, 3) - bb) ** 2).sum((2, 3))
            err += 1e-4 * (dx * dx + dy * dy)                      # prefer small motion when flat
            m = err < best
            best[m], d[m] = err[m], (dy, dx)
    full = np.kron(d, np.ones((B, B, 1)))                          # per pixel
    k = np.ones(B) / B                                             # soften block edges
    for ax in (0, 1):
        full = np.apply_along_axis(lambda v: np.convolve(v, k, "same"), ax, full)
    return full

def sample(img, dy, dx):
    """Bilinear lookup of img at (y + dy, x + dx), zero outside."""
    yy, xx = np.mgrid[0:T, 0:T].astype(float)
    y, x = np.clip(yy + dy, 0, T - 1.001), np.clip(xx + dx, 0, T - 1.001)
    y0, x0 = y.astype(int), x.astype(int)
    fy, fx = (y - y0)[..., None], (x - x0)[..., None]
    g = lambda j, i: img[j, i]
    return ((1 - fy) * ((1 - fx) * g(y0, x0) + fx * g(y0, x0 + 1)) +
            fy * ((1 - fx) * g(y0 + 1, x0) + fx * g(y0 + 1, x0 + 1)))

flows, peak = [], 0.0
for step in (2, 4):                                   # 16-frame atlas, then an 8-frame atlas
    err = {"hold": [], "crossfade": [], "motion vectors": []}
    for i in range(0, 32 - step, step):               # atlas frames i and i + step, true middle i + step/2
        a, b, mid = F[i], F[i + step], F[i + step // 2]
        d = flow(a[..., 3], b[..., 3])
        flows.append(d)
        peak = max(peak, np.abs(d).max())
        warped = (0.5 * sample(a, -d[..., 0] / 2, -d[..., 1] / 2) +
                  0.5 * sample(b, d[..., 0] / 2, d[..., 1] / 2))
        for name, est in (("hold", a), ("crossfade", 0.5 * (a + b)), ("motion vectors", warped)):
            err[name].append(np.sqrt(((est - mid) ** 2).mean()))
    print(f"{32 // step}-frame atlas (every {step} rendered frames):")
    for name, e in err.items():
        print(f"  in-between frame vs truth, {name:>14}: RMS {np.mean(e):.4f}, worst pair {np.max(e):.4f}")
print(f"block matching: {T // B} x {T // B} blocks per frame, peak motion {peak:.1f} px")

# Encode the flow for the engine: 8-bit RG, 0.5 = no motion, scaled by the peak.
scale = np.ceil(peak)
D = np.stack(flows)
enc = np.round((D / scale * 0.5 + 0.5) * 255) / 255
dec = (enc - 0.5) * 2 * scale
print(f"8-bit flow encoding with range +-{scale:.0f} px: worst rounding {np.abs(dec - D).max():.3f} px "
      f"(store the range as a material parameter)")
```

```text
16-frame atlas (every 2 rendered frames):
  in-between frame vs truth,           hold: RMS 0.0164, worst pair 0.0304
  in-between frame vs truth,      crossfade: RMS 0.0062, worst pair 0.0096
  in-between frame vs truth, motion vectors: RMS 0.0072, worst pair 0.0112
8-frame atlas (every 4 rendered frames):
  in-between frame vs truth,           hold: RMS 0.0319, worst pair 0.0489
  in-between frame vs truth,      crossfade: RMS 0.0146, worst pair 0.0267
  in-between frame vs truth, motion vectors: RMS 0.0138, worst pair 0.0235
block matching: 16 x 16 blocks per frame, peak motion 8.0 px
8-bit flow encoding with range +-8 px: worst rounding 0.031 px (store the range as a material parameter)
```

Three results, and the third is not the one most tutorials promise:

- **Crossfading is the big win.** Against holding the previous frame, it removes 62% of the error at 16 frames and 54% at 8. Always blend.
- **Motion vectors did not help the 16-frame puff** (RMS 0.0072 against 0.0062) and helped only a little at 8 frames (0.0138 against 0.0146, with the worst pair 12% better). This puff changes mostly by churning and fading, not by moving. A motion field cannot predict a billow that appears from nothing.
- **Motion vectors pay off when content travels.** Fast sparks, expanding shock fronts and debris clouds move many pixels between frames, and that is where flow-based blending lets you ship 8 or even 4 frames instead of 16. Measure on your own effect before committing to a second texture.

The flow is small and cheap to store. Its peak here is 8 pixels between atlas frames, and an 8-bit RG texture with a range of plus or minus 8 pixels rounds it by at most 0.031 pixels. Store the range as a material parameter, and 0.5 as "no motion". Blender's **Vector** pass (**View Layer Properties > Passes > Data > Vector**) gives screen-space motion of surfaces from the previous and next frames, which suits sparks or debris rendered as geometry; the manual notes that the pass is disabled when motion blur is on. For a volume like this puff, compute the flow from the frames, as the script does, or with an optical-flow tool.

## 15.4 Vertex animation textures

A VAT replaces a mesh's animation with a texture. In the layout used here, **each column is one vertex and each row is one frame**. The vertex shader works out its own column, works out the row from the time, fetches one texel, and adds the stored offset to its rest position. Nothing about the mesh changes between frames, so the engine can draw it as a static mesh, instance it and cull it by a fixed bounding box.

The banner from chapter 14 is rebuilt here, simulated for 48 frames, and baked in five formats:

```python
# file: ch15_vat.py
"""Chapter 15: bake the cloth banner into vertex animation textures and measure precision."""
import os
import bpy, bmesh
from mathutils import Matrix
import numpy as np
import adv_common as C

C.reset()
sc = bpy.context.scene
END = 48                                              # a 2-second loopable flap at 24 fps
sc.frame_start, sc.frame_end = 1, END

# The chapter 14 banner, rebuilt: 1 x 1.6 m, top row pinned, wind with a fixed seed.
bm = bmesh.new()
bm.loops.layers.uv.new("UVMap")                       # the banner's texture UVs: glTF TEXCOORD_0
bmesh.ops.create_grid(bm, x_segments=16, y_segments=26, size=0.5, calc_uvs=True)
bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(1.5708, 3, 'X'))
bmesh.ops.scale(bm, vec=(1.0, 1, 1.6), verts=bm.verts)
bmesh.ops.translate(bm, vec=(0, 0, 3.0 - 0.8), verts=bm.verts)
banner = C.mesh_object("Banner", bm)
rest = np.empty(len(banner.data.vertices) * 3)
banner.data.vertices.foreach_get("co", rest)
rest = rest.reshape(-1, 3)
V = len(rest)
pin = banner.vertex_groups.new(name="pin")
pin.add([int(i) for i in np.flatnonzero(rest[:, 2] > rest[:, 2].max() - 1e-4)], 1.0, 'REPLACE')
cloth = banner.modifiers.new("Cloth", 'CLOTH')
cloth.settings.vertex_group_mass, cloth.settings.quality, cloth.settings.mass = "pin", 6, 0.005
cloth.settings.air_damping = 1.0
cloth.point_cache.frame_start, cloth.point_cache.frame_end = 1, END
bpy.ops.object.effector_add(type='WIND', location=(0, -2, 2.2), rotation=(-1.5708, 0, 0))
wind = bpy.context.object
wind.field.strength, wind.field.noise, wind.field.seed = 40.0, 2.0, 7

pos, nrm = [], []
for f in range(1, END + 1):
    sc.frame_set(f)
    me = banner.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    p = np.empty(V * 3); me.vertices.foreach_get("co", p)
    n = np.empty(V * 3); me.vertex_normals.foreach_get("vector", n)
    pos.append(p.reshape(-1, 3)); nrm.append(n.reshape(-1, 3))
P, N = np.stack(pos), np.stack(nrm)                   # (frames, verts, 3)
O = P - rest                                          # offsets from the rest pose
np.savez(C.work("ch15_banner_vat.npz"), P=P, N=N, rest=rest)   # for the exercises
lo, hi = O.min((0, 1)), O.max((0, 1))
print(f"{V} vertices x {END} frames; offset bounds min {np.round(lo, 3)} max {np.round(hi, 3)} m")

# Texture layout: one column per vertex, one row per frame (row 0 = frame 1).
def write(name, rgb, fmt, depth):
    h, w = rgb.shape[:2]
    img = bpy.data.images.new(name, w, h, float_buffer=True, alpha=True)
    img.colorspace_settings.name = 'Non-Color'          # data, not color: no transform on save
    px = np.ones((h, w, 4), np.float32); px[..., :3] = rgb
    img.pixels.foreach_set(px.ravel())
    s = sc.render.image_settings
    s.file_format, s.color_mode, s.color_depth = fmt, 'RGBA', depth
    if fmt == 'OPEN_EXR':
        s.exr_codec = 'ZIP'
    path = C.work(name + (".exr" if fmt == 'OPEN_EXR' else ".png"))
    img.save_render(path, scene=sc)
    back = bpy.data.images.load(path)
    back.colorspace_settings.name = 'Non-Color'
    out = np.empty(h * w * 4, np.float32); back.pixels.foreach_get(out)
    return out.reshape(h, w, 4)[..., :3], os.path.getsize(path)

span = hi - lo
variants = [
    ("EXR float32, raw offsets", "ch15_vat_f32", O, 'OPEN_EXR', '32', None),
    ("EXR half, raw offsets", "ch15_vat_f16", O, 'OPEN_EXR', '16', None),
    ("EXR half, absolute positions", "ch15_vat_abs16", P, 'OPEN_EXR', '16', "abs"),
    ("PNG 16-bit, offsets in bounds", "ch15_vat_png16", (O - lo) / span, 'PNG', '16', "norm"),
    ("PNG 8-bit, offsets in bounds", "ch15_vat_png8", (O - lo) / span, 'PNG', '8', "norm"),
]
print(f"{'format':<31} {'file':>7} {'max err':>9} {'mean err':>9}")
for label, name, data, fmt, depth, enc in variants:
    got, size = write(name, data, fmt, depth)
    dec = rest + got if enc is None else (got if enc == "abs" else rest + lo + got * span)
    e = np.linalg.norm(dec - P, axis=2) * 1000
    print(f"{label:<31} {size / 1024:5.0f} KB {e.max():7.3f} mm {e.mean():7.3f} mm")

# Normals: 8 bits per channel, n * 0.5 + 0.5, re-normalized on decode.
got, size = write("ch15_vat_normals", N * 0.5 + 0.5, 'PNG', '8')
dn = got * 2 - 1
dn /= np.linalg.norm(dn, axis=2, keepdims=True)
ang = np.degrees(np.arccos(np.clip((dn * N).sum(2), -1, 1)))
print(f"normals as 8-bit PNG: {size / 1024:.0f} KB, angle error max {ang.max():.2f} deg, mean {ang.mean():.2f} deg")

# The shader finds its column through a second UV map, not the vertex index:
# engines re-order and split vertices on import, so VERTEX_ID is not Blender's index.
uv2 = banner.data.uv_layers.new(name="VAT")         # second UV map: TEXCOORD_1, Godot's UV2
vi = np.empty(len(banner.data.loops), np.int64)
banner.data.loops.foreach_get("vertex_index", vi)
uv = np.zeros((len(vi), 2)); uv[:, 0] = (vi + 0.5) / V
uv2.data.foreach_set("uv", uv.ravel())
# A UV seam down the middle (two texture islands) splits those vertices on export.
tex = banner.data.uv_layers["UVMap"].data
for poly in banner.data.polygons:
    if poly.center.x > 0:
        for li in poly.loop_indices:
            tex[li].uv.x += 0.02
banner.modifiers.remove(cloth)
banner.select_set(True)
glb = C.work("ch15_banner_vat.glb")
bpy.ops.export_scene.gltf(filepath=glb, export_format='GLB', use_selection=True)
C.reset()
bpy.ops.import_scene.gltf(filepath=glb)
ob = next(o for o in bpy.context.scene.objects if o.type == 'MESH')
me = ob.data
co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
same = len(co) == V and np.allclose(co, rest, atol=1e-5)  # vertex i is still vertex i?
lv = np.empty(len(me.loops), np.int64); me.loops.foreach_get("vertex_index", lv)
u2 = np.empty(len(me.loops) * 2); me.uv_layers[1].data.foreach_get("uv", u2)
col = np.zeros(len(co), np.int64); col[lv] = np.floor(u2[0::2] * V).astype(int)
ok = np.allclose(co, rest[col], atol=1e-5)
print(f"after a glTF round trip: {len(co)} vertices, same order as Blender: {same}; "
      f"UV maps {[u.name for u in me.uv_layers]}; every vertex finds its column through the second: {ok}")
print(f"GPU memory: RGBA16F {V * END * 8 / 1024:.0f} KB positions + RGBA8 {V * END * 4 / 1024:.0f} KB normals; "
      f"width {V} is fine (limit 16384 on desktop GPUs)")
```

```text
459 vertices x 48 frames; offset bounds min [-0.026 -0.027 -0.   ] max [0.031 0.5   0.144] m
format                             file   max err  mean err
EXR float32, raw offsets          241 KB   0.000 mm   0.000 mm
EXR half, raw offsets              87 KB   0.133 mm   0.033 mm
EXR half, absolute positions       63 KB   0.988 mm   0.396 mm
PNG 16-bit, offsets in bounds     123 KB   0.004 mm   0.002 mm
PNG 8-bit, offsets in bounds       41 KB   1.071 mm   0.548 mm
normals as 8-bit PNG: 41 KB, angle error max 0.35 deg, mean 0.17 deg
after a glTF round trip: 486 vertices, same order as Blender: False; UV maps ['UVMap', 'UVMap.001']; every vertex finds its column through the second: True
GPU memory: RGBA16F 172 KB positions + RGBA8 86 KB normals; width 459 is fine (limit 16384 on desktop GPUs)
```

Three design decisions sit behind the script:

- **Store offsets, not positions.** The banner hangs 3 m above its origin, but the cloth moves less than 0.5 m away from its rest pose. Offsets are small numbers, and both floating-point and normalized formats store small ranges more precisely (15.5).
- **Find the column through a second UV map**, never through the vertex index. Engines split vertices on import wherever UVs, normals or materials differ, and may re-order them for the GPU's vertex cache. The script adds a UV seam down the middle of the banner as a texture island would: the glTF round trip comes back with 486 vertices instead of 459, in a different order, but every vertex still finds its own column through the `VAT` UV map, because duplicates carry the same coordinate. In glTF the second UV map is `TEXCOORD_1`, which Godot exposes as `UV2`. Use a column center, `(i + 0.5) / width`, so rounding can never land on a neighbor.
- **Bake normals too.** A deforming mesh needs new normals every frame or its lighting freezes in the rest pose. Here they cost 86 KB as an 8-bit texture with 0.35 degrees of error at worst.

The texture is 459 by 48. GPUs do not need power-of-two sizes when the shader fetches exact texels, but they do limit width, 16384 texels on Direct3D 11-class hardware. A mesh with more vertices than that wraps each frame across several rows, and the shader computes column and row from the index.

## 15.5 Texture formats and precision

The measured results from 15.4, with the theory behind them:

| Format | Step size near the stored value | Banner max error | File | GPU memory (459 x 48) |
| --- | --- | --- | --- | --- |
| EXR float32, raw offsets | 2^-23 x value | 0.000 mm | 241 KB | 344 KB (RGBA32F) |
| EXR half, raw offsets | 2^-10 x value: 0.24 mm just under 0.5 m | 0.133 mm | 87 KB | 172 KB (RGBA16F) |
| EXR half, absolute positions | 2^-10 x value: 2 mm at 3 m | 0.988 mm | 63 KB | 172 KB |
| PNG 16-bit, offsets in bounds | span / 65535: 0.008 mm | 0.004 mm | 123 KB | 172 KB (RGBA16) |
| PNG 8-bit, offsets in bounds | span / 255: 2 mm | 1.071 mm | 41 KB | 86 KB (RGBA8) |

**Half floats** have 10 bits of mantissa, so their step is relative: about 1/1024 of the value's power of two. That is why the same half texture is seven times worse storing absolute positions (values near 3 m) than offsets (values under 0.5 m). The worst error is half a step.

**Bounds encoding** maps the range [min, max] of each channel onto [0, 1] and stores the result as an unsigned integer: `stored = (value - min) / (max - min)`, decoded as `value = min + stored * (max - min)`. The step is the span divided by 255 or 65535, the same everywhere in the range. The bounds are two vectors that must travel with the texture, usually as material parameters. A 16-bit PNG with bounds was the most accurate compact option here: 0.004 mm.

The engine decides what survives import, and Godot shows why this matters. Its import documentation states that PNG precision "is limited to 8 bits per channel upon importing", so the 16-bit PNG would arrive as 8-bit data with millimeter errors. OpenEXR imports as HDR. For VAT in Godot, then: bake EXR half of offsets (or EXR float if half is not enough), and import with **Compress > Mode** set to **VRAM Uncompressed**, which the documentation describes as useful for "raw floating-point images", and with **Mipmaps > Generate** off. Do not let a VAT be VRAM compressed: block compression formats average neighboring texels, and neighbors here are unrelated vertices. Also check the setting after the texture is first used, because Godot's **Detect 3D** option switches textures it sees used in 3D to VRAM Compressed with mipmaps.

Saving data textures from Blender needs one precaution: set the image's color space to **Non-Color** before writing, so no view or display transform touches the numbers. The script writes and reads back every file, so the errors in the table include everything the file format does.

## 15.6 Rigid pieces: pivots and rotations

Baking the fractured wall of chapter 14 per vertex would waste memory: every vertex of a piece follows the same rigid motion. A **rigid VAT** stores one column per piece instead, with two textures, the piece's position and its rotation as a quaternion, plus each piece's **pivot**, the rest position it rotates about. The vertex shader computes

`p = rotate(q, p_rest - pivot) + position`

and rotates the normal by the same quaternion. This script rebuilds a 24-block breakaway panel, keys a scripted burst as ordinary object animation, samples it from Blender's evaluation as ground truth, and checks the decode:

```python
# file: ch15_vat_rigid.py
"""Chapter 15: rigid-piece vertex animation: one pivot, position and rotation per piece."""
import random
import bpy, bmesh
from mathutils import Quaternion, Vector
import numpy as np
import adv_common as C

C.reset()
sc = bpy.context.scene
END, COLS, ROWS = 48, 4, 6                            # 2 s, a 2 x 3 m panel of 24 blocks
IMPACT = Vector((0.2, -0.3, 1.3))
rng = random.Random(3)

# 24 blocks with origins at their centers: the pivots the shader rotates about.
pieces = []
for r in range(ROWS):
    for c in range(COLS):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=(0.49, 0.25, 0.49), verts=bm.verts)
        for v in bm.verts:                            # a little irregularity, like broken blocks
            v.co += Vector([rng.uniform(-0.015, 0.015) for _ in range(3)])
        ob = C.mesh_object(f"block_{r}_{c}", bm)
        ob.location = (-0.75 + 0.5 * c, 0.0, 0.25 + 0.5 * r)
        ob.rotation_mode = 'QUATERNION'
        pieces.append(ob)
N = len(pieces)

# A scripted burst stands in for the chapter 14 rigid body bake: ballistic flight,
# spin, and a crude bounce. Keys are ordinary object keys, as a real bake makes.
dt, g = 1 / 24, Vector((0, 0, -9.81))
for ob in pieces:
    p, q = ob.location.copy(), Quaternion()
    away = p - IMPACT
    vel = away.normalized() * (4.0 / (1 + 2 * away.length)) + Vector((0, 1.5, 0.5))
    axis = Vector([rng.uniform(-1, 1) for _ in range(3)]).normalized()
    spin = rng.uniform(3, 10)                         # rad/s
    for f in range(1, END + 1):
        ob.location, ob.rotation_quaternion = p, q
        ob.keyframe_insert("location", frame=f)
        ob.keyframe_insert("rotation_quaternion", frame=f)
        vel += g * dt
        p = p + vel * dt
        if p.z < 0.2:                                 # hit the ground: bounce, scrub, slow the spin
            p.z, vel.z = 0.2, -0.3 * vel.z
            vel.x, vel.y, spin = vel.x * 0.6, vel.y * 0.6, spin * 0.5
        q = Quaternion(axis, spin * dt) @ q

# Ground truth: every vertex in world space, every frame, from Blender's own evaluation.
local = [np.array([v.co[:] for v in ob.data.vertices]) for ob in pieces]
pos = np.zeros((END, N, 3)); rot = np.zeros((END, N, 4)); truth = []
for f in range(1, END + 1):
    sc.frame_set(f)
    frame = []
    for i, ob in enumerate(pieces):
        loc, q, _ = ob.matrix_world.decompose()
        pos[f - 1, i] = loc
        rot[f - 1, i] = (q.x, q.y, q.z, q.w)
        M = np.array(ob.matrix_world)
        frame.append(local[i] @ M[:3, :3].T + M[:3, 3])
    truth.append(np.concatenate(frame))
truth = np.stack(truth)
pivot = pos[0].copy()                                 # rest pivots: piece centers at frame 1

flips = int(((rot[1:] * rot[:-1]).sum(2) < 0).sum())
for f in range(1, END):                               # keep neighbors in one hemisphere
    neg = (rot[f] * rot[f - 1]).sum(1) < 0
    rot[f, neg] *= -1
print(f"{N} pieces x {END} frames; quaternion sign flips between frames: {flips} before, "
      f"{int(((rot[1:] * rot[:-1]).sum(2) < 0).sum())} after the fix")

# Per vertex the mesh stores its piece's column (second UV map) and its rest position.
col = np.concatenate([np.full(len(l), i) for i, l in enumerate(local)])
rest = np.concatenate([l + pivot[i] for i, l in enumerate(local)])

def qrot(q, v):
    """Rotate vectors v by unit quaternions q = (x, y, z, w), as the shader does."""
    u, w = q[..., :3], q[..., 3:]
    t = 2 * np.cross(u, v)
    return v + w * t + np.cross(u, t)

def decode(P, Q, piv):
    q = Q / np.linalg.norm(Q, axis=-1, keepdims=True)  # quantization breaks unit length
    return qrot(q[:, col], rest - piv[col]) + P[:, col]

lo, hi = pos.min((0, 1)), pos.max((0, 1))       # bounds for the normalized (PNG) encodings
# The formats are simulated in numpy here; ch15_vat.py showed they match the files Blender writes.
def quant(x, bits, a, b):
    s = (2 ** bits - 1)
    return np.round((x - a) / (b - a) * s) / s * (b - a) + a
half = lambda x: x.astype(np.float16).astype(np.float64)
cases = [
    ("float32 (UV-stored pivot, EXR float)", pos, rot, pivot),
    ("half float (EXR half)", half(pos), half(rot), pivot),
    ("16-bit in bounds (PNG 16)", quant(pos, 16, lo, hi), quant(rot, 16, -1, 1), pivot),
    ("8-bit in bounds (PNG 8)", quant(pos, 8, lo, hi), quant(rot, 8, -1, 1), pivot),
    ("float textures, pivot in 8-bit vertex color", pos, rot, quant(pivot, 8, rest.min(0), rest.max(0))),
]
print(f"position bounds {np.round(lo, 2)} to {np.round(hi, 2)} m")
for label, P, Q, piv in cases:
    e = np.linalg.norm(decode(P, Q, piv) - truth, axis=2) * 1000
    print(f"{label:<44} max {e.max():7.3f} mm, mean {e.mean():6.3f} mm")
print(f"textures: {N} x {END} texels each; RGBA16F position + rotation = {2 * N * END * 8 / 1024:.1f} KB, "
      f"vs {len(rest)} vertices x {END} frames for a per-vertex bake = {len(rest) * END * 8 / 1024:.0f} KB")
```

```text
24 pieces x 48 frames; quaternion sign flips between frames: 13 before, 0 after the fix
position bounds [-1.75  0.    0.2 ] to [1.83 2.67 2.83] m
float32 (UV-stored pivot, EXR float)         max   0.000 mm, mean  0.000 mm
half float (EXR half)                        max   1.062 mm, mean  0.340 mm
16-bit in bounds (PNG 16)                    max   0.050 mm, mean  0.021 mm
8-bit in bounds (PNG 8)                      max  12.407 mm, mean  5.586 mm
float textures, pivot in 8-bit vertex color  max   5.792 mm, mean  3.553 mm
textures: 24 x 48 texels each; RGBA16F position + rotation = 18.0 KB, vs 192 vertices x 48 frames for a per-vertex bake = 72 KB
```

What the output shows:

- **192 vertices, 24 pieces.** Two 24 by 48 textures take 18 KB at half precision, a quarter of the 72 KB a per-vertex bake of the same mesh would take. For a 2,000-vertex wall in 40 pieces, the ratio is 25 to 1.
- **Quaternion signs flip.** `matrix_world.decompose()` returned rotations whose sign flipped 13 times between neighboring frames. A shader that interpolates between two rows would then spin a piece the long way round, exactly as in chapter 14's keyframe bake. The script flips each quaternion into the same hemisphere as the previous frame before storing it.
- **Normalize after decoding.** Quantization breaks unit length, and a non-unit quaternion scales the piece as well as rotating it. Both the script and the shader in 15.7 normalize.
- **Precision is in meters, not texels.** Half floats give 1.06 mm at worst for positions up to 2.8 m from the origin, 16-bit bounds encoding 0.05 mm, and 8-bit encoding 12 mm, visible as jitter on slow pieces.

Where to put the pivot is the question that differs most between pipelines. The options:

| Pivot stored in | Precision | Notes |
| --- | --- | --- |
| A row of the position texture (row 0 = rest pivots) | Same as the texture | One fetch more per vertex; the mesh needs only a column index |
| UV channels | 32-bit float in glTF | Uses up two UV maps (x, y and z need three floats) |
| Vertex color | 8 bits per channel in Godot | Godot's documentation for `COLOR`: "Limited to values between 0.0 and 1.0 for each channel and 8 bits per channel precision" |

The last row of the output measures that third option: with float textures but the pivot quantized to 8 bits within the panel's bounds, vertices land up to 5.8 mm away from where they should, because they rotate about a point that is a few millimeters off. That is why this book stores pivots in the texture or in UVs. If a color attribute is the only free channel, store pivots relative to small per-object bounds, or as a piece index and look the pivot up.

## 15.7 Playing it in Godot

The shaders in this section are Godot 4 shading language. They were not run for this book, which tests Blender only; the built-ins and hints they use (`texelFetch`, `textureSize`, `UV2`, `VERTEX`, `NORMAL`, `TIME`, `filter_nearest`, `repeat_disable`, `instance uniform`) are taken from Godot's shading reference.

Two conversions must happen at bake time or in the shader. **Axes:** Blender is Z-up and Godot is Y-up, so a Blender vector (x, y, z) becomes (x, z, -y), for positions, offsets, normals and the x, y, z of quaternions. **Rows:** Blender writes frame 1 in the bottom row of the image, while `texelFetch` counts rows from the top, so the shader reads row `height - 1 - frame`. The snippets assume offsets already converted to Y-up when the textures were written.

```glsl
shader_type spatial;
render_mode cull_disabled;   // a banner is seen from both sides

uniform sampler2D vat_offsets : filter_nearest, repeat_disable;  // EXR half, RGB = offset
uniform sampler2D vat_normals : filter_nearest, repeat_disable;  // RGB8, n * 0.5 + 0.5
uniform float frame_count = 48.0;
uniform float fps = 24.0;
instance uniform float start_time = 0.0;   // set per instance when the effect starts

void vertex() {
    ivec2 size = textureSize(vat_offsets, 0);
    int column = int(UV2.x * float(size.x));             // (i + 0.5) / width, so this is i
    float f = mod((TIME - start_time) * fps, frame_count);
    int r0 = int(floor(f));
    int r1 = (r0 + 1) % int(frame_count);               // looping clip
    float a = fract(f);
    int y0 = size.y - 1 - r0;                            // frame 1 is the bottom row
    int y1 = size.y - 1 - r1;
    vec3 o = mix(texelFetch(vat_offsets, ivec2(column, y0), 0).rgb,
                 texelFetch(vat_offsets, ivec2(column, y1), 0).rgb, a);
    vec3 n = mix(texelFetch(vat_normals, ivec2(column, y0), 0).rgb,
                 texelFetch(vat_normals, ivec2(column, y1), 0).rgb, a) * 2.0 - 1.0;
    VERTEX += o;
    NORMAL = normalize(n);
}
```

For rigid pieces, the position texture has the rest pivots in its top row and frames below it, and a second texture holds quaternions:

```glsl
uniform sampler2D vat_pos : filter_nearest, repeat_disable;  // top row: pivots, then frames
uniform sampler2D vat_rot : filter_nearest, repeat_disable;  // quaternion xyzw per frame

vec3 qrot(vec4 q, vec3 v) {
    vec3 t = 2.0 * cross(q.xyz, v);
    return v + q.w * t + cross(q.xyz, t);
}

void vertex() {
    int col = int(UV2.x * float(textureSize(vat_pos, 0).x));
    // r0, r1, a as above, but clamped instead of wrapped: destruction plays once.
    vec3 pivot = texelFetch(vat_pos, ivec2(col, 0), 0).rgb;
    vec3 p = mix(texelFetch(vat_pos, ivec2(col, 1 + r0), 0).rgb,
                 texelFetch(vat_pos, ivec2(col, 1 + r1), 0).rgb, a);
    vec4 q = normalize(mix(texelFetch(vat_rot, ivec2(col, r0), 0),
                           texelFetch(vat_rot, ivec2(col, r1), 0), a));  // same hemisphere, baked so
    VERTEX = qrot(q, VERTEX - pivot) + p;
    NORMAL = qrot(q, NORMAL);
}
```

The rigid snippet assumes its textures were written top row first, the engine's convention, to show the other way of solving the row problem. Pick one convention per project and put it in the bake script's docstring.

Three runtime details matter. `TIME` in Godot repeats every 3,600 seconds by default, so a long-running level should restart effects relative to a `start_time` rather than rely on absolute time. The mesh's bounding box no longer matches what is drawn, so enlarge the custom culling box to cover every frame (the offset bounds from the bake give it), or pieces vanish when the rest pose leaves the screen. And shadows are drawn with the same vertex shader, so they move correctly without extra work.

## 15.8 Mesh particles, sparks and trails

The rest of the effect is many small things: chips of concrete, a spray of sparks, a streak behind a projectile. Blender's job is to make each of them small, correctly pivoted and textured to the engine's conventions.

```python
# file: ch15_particles.py
"""Chapter 15: mesh-particle debris variants, a spark texture and a trail ribbon."""
import os, random
import bpy, bmesh
from mathutils import Vector
import numpy as np
import adv_common as C

C.reset()
rng = random.Random(11)

# 1. Debris variants for a mesh-particle emitter: small convex chunks, origin at
#    the center of mass so they tumble correctly, a handful of triangles each.
shards = []
for k in range(4):
    bm = bmesh.new()
    for _ in range(9):
        bm.verts.new(Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.5, 0.5))))
    bmesh.ops.convex_hull(bm, input=bm.verts[:])
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    s = rng.uniform(0.04, 0.09)                       # chunks roughly 8 to 18 cm across
    bmesh.ops.scale(bm, vec=(s, s, s), verts=bm.verts)
    center = sum((v.co for v in bm.verts), Vector()) / len(bm.verts)
    bmesh.ops.translate(bm, vec=-center, verts=bm.verts)
    ob = C.mesh_object(f"SM_Debris_{k:02d}", bm)
    ob.location.x = 0.25 * k
    shards.append(ob)
tris = [len(o.data.polygons) for o in shards]
print("debris variants: " + ", ".join(f"{o.name} {t} tris {max(o.dimensions) * 100:.0f} cm"
                                       for o, t in zip(shards, tris)))
print(f"a 300-chunk burst costs {300 * sum(tris) / len(tris):,.0f} triangles while it lasts; "
      f"all four share one material")

# 2. Spark texture for additive blending: white-hot head, orange tail, black = no
#    contribution, so it needs no alpha and no sorting.
W, H = 128, 32
x = np.linspace(0, 1, W)[None, :]                     # 0 = tail, 1 = head
y = np.linspace(-1, 1, H)[:, None]
core = np.exp(-(y / (0.12 + 0.25 * (1 - x))) ** 2)    # the streak thins toward the head
fade = x ** 2.2
heat = np.clip(x * 1.4 - 0.3, 0, 1)                   # hotter toward the head
rgb = np.stack([core * fade, core * fade * (0.35 + 0.6 * heat), core * fade * (0.08 + 0.8 * heat ** 3)], -1)
img = bpy.data.images.new("T_Spark", W, H, alpha=True)
px = np.ones((H, W, 4), np.float32); px[..., :3] = np.clip(rgb, 0, 1)
img.pixels.foreach_set(px.ravel())
img.filepath_raw, img.file_format = C.work("T_Spark.png"), 'PNG'
img.save()
print(f"T_Spark.png {W} x {H}: brightest texel {px[..., :3].max():.2f} at the head, "
      f"{(px[..., :3].max(2) < 1 / 255).mean():.0%} of texels black (they add nothing under additive blending, but still cost fill rate)")

# 3. A trail ribbon: U runs along the trail (0 at the emitter, 1 at the end),
#    V across it, so one texture scrolls or stretches along any length.
SEG, LENGTH, WIDTH = 16, 1.2, 0.06
me = bpy.data.meshes.new("Trail")
verts = [(LENGTH * i / SEG, 0.0, side * WIDTH / 2) for i in range(SEG + 1) for side in (-1, 1)]
faces = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(SEG)]
me.from_pydata(verts, [], faces)
uv = me.uv_layers.new(name="UVMap")
for poly in me.polygons:
    for li in poly.loop_indices:
        vi = me.loops[li].vertex_index
        uv.data[li].uv = ((vi // 2) / SEG, vi % 2)
trail = C.mesh_object("Trail", me)
u = np.array([d.uv.x for d in uv.data]); v = np.array([d.uv.y for d in uv.data])
print(f"trail ribbon: {SEG} segments, {len(me.polygons) * 2} tris, U {u.min():.2f}..{u.max():.2f} along, "
      f"V {v.min():.0f}..{v.max():.0f} across")

bpy.ops.object.select_all(action='DESELECT')
for o in shards:
    o.select_set(True)
glb = C.work("ch15_debris.glb")
bpy.ops.export_scene.gltf(filepath=glb, export_format='GLB', use_selection=True)
print(f"ch15_debris.glb: {os.path.getsize(glb) / 1024:.1f} KB for {len(shards)} variants")
```

```text
debris variants: SM_Debris_00 10 tris 11 cm, SM_Debris_01 12 tris 11 cm, SM_Debris_02 12 tris 15 cm, SM_Debris_03 12 tris 9 cm
a 300-chunk burst costs 3,450 triangles while it lasts; all four share one material
T_Spark.png 128 x 32: brightest texel 0.93 at the head, 62% of texels black (they add nothing under additive blending, but still cost fill rate)
trail ribbon: 16 segments, 32 tris, U 0.00..1.00 along, V 0..1 across
ch15_debris.glb: 6.3 KB for 4 variants
```

- **Debris variants** are convex hulls of a few random points, triangulated, with the origin at the center so they tumble about it. Ten to twelve triangles each is enough at the size and speed they are seen; a 300-chunk burst costs about 3,450 triangles for the second or two it lives. Four variants with random rotation and scale read as hundreds of different chunks.
- **The spark texture** is made for **additive blending**: black adds nothing, so it needs no alpha channel and no back-to-front sorting, which is why sparks, muzzle flashes and glows are usually additive. The black 62% of its texels still costs fill rate, so the card should be as narrow as the streak. Stretching the card along the particle's velocity (velocity-aligned billboards) makes one texture serve every speed.
- **The trail ribbon** shows the UV convention engines expect: U along the trail from 0 at the emitter to 1 at the end, V across. Engines usually build the ribbon at runtime from the particle's recent positions; what you author is the texture, with its fade toward U = 1, and that convention.

Mesh particles have one more requirement: the engine instances them, so all variants should share one material and, ideally, one texture atlas.

## 15.9 Budgets

| Item | Rule of thumb | This chapter |
| --- | --- | --- |
| Flipbook texture | RGBA8 is 4 bytes per texel; BC3 and BC7 are 1 byte; mipmaps add a third | 512 x 512: 1 MB raw, 256 KB BC7 (plus mips) |
| Flipbook frames | Fewest frames whose blended playback passes review | 16; 8 doubles the error (exercise 2) |
| Fill rate | Covered screen area x number of layers, every frame | Trimmed quads halve the puff's cost |
| Mesh particles | Triangles x live particles | 300 chunks: about 3,450 triangles |
| Soft VAT | Vertices x frames x 8 bytes (RGBA16F) | Banner: 172 KB positions + 86 KB normals |
| Rigid VAT | Pieces x frames x 16 bytes (two RGBA16F) | Panel: 18 KB |
| Precision | Error well under a pixel at the closest view | Half offsets 0.13 mm; 8-bit 1 mm or worse |

Fill rate deserves the arithmetic, because it is usually the limit for smoke. Suppose a column of 20 smoke sprites each covers 15% of a 1920 by 1080 screen when the player stands in it. That is 20 x 0.15 = 3 full screens, about 6.2 million blended pixels per frame, each running the particle shader and reading the atlas. Trimming the cards to the 49% of the tile that the puff ever covers takes that down to about 3 million with no visible change. Fewer, larger, denser sprites and rendering particles at half resolution are the other standard levers.

## 15.10 Walkthrough: render a flipbook by hand

This is 15.2 in the Blender application, with a real smoke simulation.

1. Select the object that should emit smoke and choose **Object > Quick Effects > Quick Smoke**. Blender adds a domain around it. In the domain's **Physics Properties > Fluid > Cache**, set **Type** to **All**, set **End** to 32, and click **Bake All**. Play the timeline: smoke should rise inside the domain.
2. Add a camera (**Shift+A > Camera**). In **Object Data Properties > Lens**, set **Type** to **Orthographic** and raise **Orthographic Scale** until the whole domain fits. Point it at the smoke from the side (**Numpad 0** looks through it), so the puff never reaches the frame's edges.
3. In **Render Properties**, set **Render Engine** to **Cycles**, and under **Film** enable **Transparent**. The background should render as a checkerboard.
4. In **Output Properties > Format**, set **Resolution X** and **Y** to 128 and the percentage to 100%. Under **Frame Range**, set **Start** 1, **End** 32 and **Step** 2, which renders 16 frames.
5. In **Output Properties > Output**, set the path to `//flipbook/smoke_`, **File Format** to **PNG** and **Color** to **RGBA**.
6. Choose **Render > Render Animation** (**Ctrl+F12**). The folder should fill with `smoke_0001.png`, `smoke_0003.png` and so on, 16 files in all.
7. Open the frames in the **Image Editor** and check the first and last ones: nothing should touch the edges, and the last one should be nearly empty. If smoke is cut off, enlarge the orthographic scale and render again.
8. Pack the frames into an atlas with the packing part of `ch15_flipbook.py`: in the **Scripting** workspace, open a new text in the **Text Editor**, paste the loop that places tiles (load each PNG with `bpy.data.images.load`), and run it with **Text > Run Script** (**Alt+P**).

## 15.11 Common mistakes

| Mistake | Symptom | Fix |
| --- | --- | --- |
| Effect touches the tile border | Straight cut in the smoke; neighboring frames bleed in at a distance | Check border alpha in the pack script; enlarge the camera or the domain |
| Atlas rows packed bottom-up | Frames play in the wrong order or upside down | Flip the row index when placing tiles from Blender pixel data |
| Last frame not empty | The puff pops off at the end of its life | Fade density to zero; check the last tile's mean alpha |
| Full quads around small sprites | Frame rate drops when the player stands in smoke | Trim cards to the covered area; use a few vertices more |
| VAT indexed by vertex ID | Vertices take each other's animation in the engine | Store the column in a second UV map at the column center |
| 16-bit PNG VAT in Godot | Millimeter jitter despite a "16-bit" texture | Godot imports PNG as 8 bits per channel; use EXR |
| VAT VRAM compressed or mipmapped | Mesh explodes into spikes | Uncompressed float import, no mipmaps, nearest filtering |
| Absolute positions in half floats | Visible jitter far from the origin | Store offsets from the rest pose |
| Quaternions stored with sign flips | Pieces spin a full turn between frames | Keep neighbors in one hemisphere; normalize after mixing |
| Pivot in an 8-bit color attribute | Pieces wobble about the wrong point | Pivot in the texture or in UVs |
| Culling box left at the rest pose | Animated mesh disappears near screen edges | Set the bounds from the baked offsets |

## 15.12 Pro tips

- Render flipbooks at twice the frame count you plan to ship. The spare frames cost minutes and let you measure blending, or ship more frames if review asks for it.
- Print the bounds next to every normalized texture and store them in the asset (as custom properties on the Blender object, and as material parameters in the engine). A texture without its bounds is just noise.
- Write a decoder in the bake script and compare it with Blender's own evaluation, as 15.4 and 15.6 do. Most VAT bugs are encoding bugs, and they are much easier to find in numpy than in a shader.
- Keep one convention sheet per project: axis swizzle, row order, which UV map holds the column, where pivots live. Every VAT shader and bake script follows it.
- For effects seen at a distance, render the flipbook at 64 pixels and let mipmaps do the rest; 128 is enough for most smoke, and 256 only for hero effects close to the camera.
- Additive for light (sparks, glows, flashes), alpha blending for matter (smoke, dust). Mixing the two in one atlas forces one blend mode to be wrong.

## Exercises

1. **A spark flipbook.** Render an 8-frame burst of emissive streaks (stretched cubes along their velocity, falling under gravity) with Cycles at 128 pixels on a black background, and pack a 4 by 2 atlas with no alpha. Report the share of black texels and check that no spark crosses a tile border.
2. **How many frames?** Using the 32 frames saved by `ch15_flipbook.py`, compare 16-, 8- and 4-frame atlases played with crossfading against every rendered frame. Report the RMS and worst error and the atlas memory in RGBA8 and BC7, and recommend a frame count.
3. **A cheaper VAT.** Bake the banner VAT with one row every 2, 3 and 4 frames (always keeping the last frame) and play it with linear interpolation between rows, as the shader does. Report the maximum and mean error and the memory of each.
4. **Octahedral normals.** Encode the banner's baked normals with octahedral mapping (two values per normal) at 8 and 16 bits per value, and compare the angular error with the chapter's three-channel 8-bit encoding at the same or lower memory.
5. **Preview a flipbook in Blender.** In the UI, build a material that plays the atlas from 15.2 on a plane: a Value node driven by the frame number picks the tile, and Math and Vector Math nodes turn it into a UV offset. Play the timeline and confirm that all 16 tiles appear in order, top-left first.
