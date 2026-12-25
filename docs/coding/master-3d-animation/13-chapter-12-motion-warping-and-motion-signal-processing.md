# Chapter 12. Motion warping and motion signal processing


A motion-capture take arrives with thousands of keys per curve, and it is almost right. The actor stepped onto a box that is 5 cm taller in the game; the foot contact needs to land six frames later to match the music; the director wants the arm swing bigger and the sensor noise gone. Re-keying the take by hand would destroy what makes capture worth having, the small, irregular detail of a real body. The two classic papers that solved this were published at the same SIGGRAPH in 1995: Witkin and Popović's **Motion Warping**, in which the animator sets a few keyframe-like constraints and the system derives a smooth deformation of the curves that keeps their detail, and Bruderlin and Williams's **Motion Signal Processing**, which treats curves as signals and applies multiresolution filtering, dynamic time warping, waveshaping and displacement mapping to them. Animation layers in every modern package are their descendants.

This chapter builds the three most useful operations: the displacement warp, the time warp and band-pass editing, then shows that a Blender additive NLA layer is the same displacement warp.

## The displacement warp

Keep the captured curve c(t) untouched and add a smooth **displacement curve** d(t) defined by a few keys: d(t) = 0 where the motion is already right, and d(t) = the needed offset where it is not. The result c(t) + d(t) passes exactly through the constraints, and because d(t) is smooth and slow, every wiggle of c(t) survives. Witkin and Popović also allowed scaling (c(t) · a(t) + d(t)); the additive form is what animation layers use.

## The time warp

To move events in time without changing their shape, define a **time map** u = τ(t) from new time to old time, and play c(τ(t)). Keys on τ say "new frame 36 shows old frame 30". The map must be **monotone** (always increasing), or the motion would run backwards. A piecewise-linear map is monotone and simple, but its slope jumps at each key, so playback speed jumps and velocity changes suddenly. A monotone cubic (PCHIP) interpolant keeps the speed continuous without overshooting into non-monotone territory.

## Band-pass editing

Bruderlin and Williams split a curve into frequency bands, like a graphic equaliser for motion. Repeatedly smooth the curve with a small kernel ([1, 4, 6, 4, 1]/16) to get progressively blurrier versions G₀ (original), G₁, G₂, G₃. The differences between successive levels are the bands, from finest (noise, tremor) to coarsest (overall shape), and they add back exactly to the original. Scale a band and rebuild: amplify a middle band to exaggerate the main swing, zero the finest band to remove noise. This is the "motion equaliser" idea, and its strength is that it treats the take as a whole instead of key by key.

```python
"""c12_warp.py: motion warping, time warping and multiresolution filtering on
captured curves, the edits an animator makes to mocap without re-keying it."""
import numpy as np
from scipy.interpolate import CubicSpline, PchipInterpolator

rng = np.random.default_rng(11)
fps, T = 30, 120
f = np.arange(T)
# Hip height of a captured walk: 2 Hz bob, a slow drift and sensor noise (metres).
hip = 0.95 + 0.025 * np.cos(2 * np.pi * 2 * f / fps) + 0.01 * np.sin(f / 40) + rng.normal(0, 0.002, T)
np.save("../out/c12_hip.npy", hip)


def highpass(x, width=5):
    k = np.ones(width) / width
    return x - np.convolve(np.pad(x, width // 2, mode="edge"), k, mode="valid")


# 1. Motion warp: the character must be 5 cm higher at frame 40 (a step up)
#    and back on the original curve from frame 80. Offsets go into a smooth
#    displacement curve; the capture's own detail rides on top unchanged.
keys = {0: 0.0, 20: 0.0, 40: 0.05, 60: 0.05, 80: 0.0, 119: 0.0}
disp = CubicSpline(list(keys), list(keys.values()), bc_type="clamped")(f)
np.save("../out/c12_disp.npy", disp)
warped = hip + disp
print("1. displacement warp")
for k, v in keys.items():
    print(f"   frame {k:3d}: wanted +{100 * v:.1f} cm, got +{100 * (warped[k] - hip[k]):.2f} cm")
print(f"   fine detail kept: correlation of high-pass before/after "
      f"{np.corrcoef(highpass(hip), highpass(warped))[0, 1]:.4f}")

# 2. Time warp: a foot contact on frame 30 must land on frame 36; frames 0
#    and 90 stay put. A monotone curve maps new time to old time.
new_k, old_k = [0, 36, 90, 119], [0, 30, 90, 119]
for name, tmap in (("piecewise linear", lambda t: np.interp(t, new_k, old_k)),
                   ("monotone cubic  ", PchipInterpolator(new_k, old_k))):
    src = tmap(f.astype(float))
    retimed = CubicSpline(f, hip)(src)
    speed = np.diff(src)
    jumps = np.abs(np.diff(speed)).max()
    print(f"2. time warp, {name}: frame 36 shows old frame {src[36]:.2f}; playback speed "
          f"{speed.min():.2f}x to {speed.max():.2f}x, largest speed jump {jumps:.3f} per frame")

# 3. Multiresolution filtering: split a joint angle into frequency bands,
#    then scale the bands, as an equaliser does for sound.
elbow = 40 + 25 * np.sin(2 * np.pi * 1.0 * f / fps) + 6 * np.sin(2 * np.pi * 4 * f / fps) \
        + rng.normal(0, 1.0, T)                                     # degrees
kernel = np.array([1, 4, 6, 4, 1]) / 16


def lowpass(x, level):
    for _ in range(4 ** level):                                     # wider each level
        x = np.convolve(np.pad(x, 2, mode="reflect"), kernel, mode="valid")
    return x


G = [elbow] + [lowpass(elbow, l) for l in (0, 1, 2)]
bands = [G[i] - G[i + 1] for i in range(3)] + [G[3]]                # fine ... coarse, residual
print(f"3. bands rebuild the curve to {np.abs(sum(bands) - elbow).max():.1e} degrees; "
      f"original range {elbow.min():.1f} to {elbow.max():.1f} deg")
for name, gains in (("exaggerate mid band x1.6", [1, 1.6, 1, 1]), ("clean: drop finest band", [0, 1, 1, 1])):
    out = sum(gn * b for gn, b in zip(gains, bands))
    rough = np.abs(np.diff(out, 2)).mean()
    print(f"   {name}: range {out.min():5.1f} to {out.max():5.1f} deg, "
          f"roughness {rough:.2f} (original {np.abs(np.diff(elbow, 2)).mean():.2f})")
```
```text
1. displacement warp
   frame   0: wanted +0.0 cm, got +0.00 cm
   frame  20: wanted +0.0 cm, got +0.00 cm
   frame  40: wanted +5.0 cm, got +5.00 cm
   frame  60: wanted +5.0 cm, got +5.00 cm
   frame  80: wanted +0.0 cm, got +0.00 cm
   frame 119: wanted +0.0 cm, got +0.00 cm
   fine detail kept: correlation of high-pass before/after 0.9993
2. time warp, piecewise linear: frame 36 shows old frame 30.00; playback speed 0.83x to 1.11x, largest speed jump 0.278 per frame
2. time warp, monotone cubic  : frame 36 shows old frame 30.00; playback speed 0.73x to 1.17x, largest speed jump 0.014 per frame
3. bands rebuild the curve to 0.0e+00 degrees; original range 9.1 to 70.2 deg
   exaggerate mid band x1.6: range   6.4 to  72.6 deg, roughness 3.37 (original 2.83)
   clean: drop finest band: range  12.1 to  67.7 deg, roughness 1.74 (original 2.83)
```

**Displacement warp.** Every constraint is met to within 0.01 cm, and the high-pass detail of the warped curve correlates with the original's at 0.9993: the capture's texture survived the 5 cm edit.

**Time warp.** Both maps put old frame 30 exactly on new frame 36. The piecewise-linear map plays between 0.83× and 1.11× speed, with a jump of 0.278 in speed at a single frame: a visible hitch at the key. The monotone cubic plays between 0.73× and 1.17× but changes speed by at most 0.014 per frame. It is the one to use.

**Bands.** The four bands rebuild the curve exactly. Amplifying the middle band by 1.6 widens the elbow's range from 9–70° to 6–73° and makes it rougher (2.83 to 3.37). Dropping the finest band cuts the frame-to-frame roughness from 2.83 to 1.74, and also narrows the range to 12–68°, because the finest band holds part of the 4 Hz secondary swing as well as the noise. The lesson is to look at what each band contains before choosing gains: in this curve the 1 Hz main swing lives almost entirely in the two coarsest bands, and the 4 Hz wobble is spread over the two finest, so a gain on the middle band amplified the wobble more than the swing, which is not always what a director means by "bigger".

## The same warp as a Blender layer

An additive layer in an animation package is exactly a displacement warp: the base layer holds the capture, the layer above holds keys for d(t), and the layer is set to add. The listing builds the captured hip curve as an action on one NLA track, the animator's six keys as an action on a second track with blend type Add, and evaluates the result. (Create the `out` folder beside the scripts first; this listing reads the curves saved by the previous one.)

```python
"""c12_blender_layer.py: the displacement warp as an additive NLA layer in
Blender: the capture stays untouched on one track, the animator's six keys
sit on a track above it set to Add."""
import numpy as np
import bpy

hip = np.load("../out/c12_hip.npy"); disp = np.load("../out/c12_disp.npy")
keys = {0: 0.0, 20: 0.0, 40: 0.05, 60: 0.05, 80: 0.0, 119: 0.0}
bpy.ops.wm.read_factory_settings(use_empty=True)
ob = bpy.data.objects.new("Hips", None); bpy.context.collection.objects.link(ob)
ad = ob.animation_data_create()


def keyed_action(name, values):
    act = bpy.data.actions.new(name); ad.action = act
    for frame, v in values.items():
        ob.location.z = v
        ob.keyframe_insert("location", index=2, frame=frame + 1)   # Blender frames start at 1
    ad.action = None
    return act


base = keyed_action("Capture", {i: float(v) for i, v in enumerate(hip)})
layer = keyed_action("StepUp", keys)
for act, blend in ((base, 'REPLACE'), (layer, 'ADD')):
    strip = ad.nla_tracks.new().strips.new(act.name, 1, act)
    strip.blend_type = blend
print(f"tracks: {[t.strips[0].name + ' (' + t.strips[0].blend_type + ')' for t in ad.nla_tracks]}")
out = []
for i in range(len(hip)):
    bpy.context.scene.frame_set(i + 1)
    out.append(ob.location.z)
out = np.array(out)
for k, v in keys.items():
    print(f"frame {k:3d}: layer adds {100 * (out[k] - hip[k]):+.2f} cm (wanted {100 * v:+.1f})")
print(f"Blender's auto-clamped keys vs the clamped cubic spline in c12_warp.py: "
      f"largest difference {1000 * np.abs((out - hip) - disp).max():.2f} mm")
```
```text
tracks: ['Capture (REPLACE)', 'StepUp (ADD)']
frame   0: layer adds +0.00 cm (wanted +0.0)
frame  20: layer adds -0.00 cm (wanted +0.0)
frame  40: layer adds +5.00 cm (wanted +5.0)
frame  60: layer adds +5.00 cm (wanted +5.0)
frame  80: layer adds +0.00 cm (wanted +0.0)
frame 119: layer adds +0.00 cm (wanted +0.0)
Blender's auto-clamped keys vs the clamped cubic spline in c12_warp.py: largest difference 10.66 mm
```

Every constraint frame is exact. Between keys, Blender's result differs from the NumPy displacement curve by up to 10.7 mm, and the difference is instructive: the NumPy version interpolates the six keys with a clamped cubic spline, which overshoots, peaking at 5.98 cm between the two 5 cm keys at frames 40 and 60 and dipping to −1.07 cm after returning to zero; Blender's default auto-clamped Bézier handles hold flat between equal keys and never overshoot. For a displacement layer, which should do exactly what the animator keyed and nothing else, auto-clamped handles are the better choice. If you write your own warp tools, use an interpolant that does not overshoot, such as PCHIP, for the same reason.

## In production

- Edit capture with layers, never by baking edits into the raw take. Keep the take, the time map and the displacement layers separate so any of them can be revised.
- Apply time warps before displacement warps, and set displacement keys in the warped timing.
- Put contacts back after any warp: a warped foot may slide, so follow warps with the foot-locking and IK passes from *Advanced* (Chapter 9) and *Expert* (Chapter 11).
- Filter rotations as quaternions or after an Euler filter (*Advanced*, Chapter 1), never raw Euler curves with flips in them.

## Exercises

1. **Detail survives.** Show that if d(t) is a cubic spline with keys 20 frames apart, its contribution to the high-pass filtered curve (5-frame moving-average high-pass) is small, and say why that explains the 0.9993 correlation.
2. **Monotone maps.** Give a set of time-map keys for which an ordinary (not monotone) cubic spline through them would make the motion run backwards for a few frames. Why does PCHIP not do this?
3. **Equaliser gains.** Which band and gain would you use to make a captured idle look calmer without making it stiff? Explain using the listing's bands.
4. **Layer interpolation.** You want a displacement layer that eases out of 0 at frame 20 and into 5 cm at frame 40, then holds exactly until frame 60. Which Blender interpolation and handle settings give that, and why would a clamped cubic spline not?
