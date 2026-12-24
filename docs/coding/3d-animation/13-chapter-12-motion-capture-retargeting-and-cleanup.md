# Chapter 12. Motion capture, retargeting and cleanup


Motion capture (mocap) records a real performer’s movement and applies it to a digital character, giving realistic motion quickly, but raw capture is never final: it must be cleaned, retargeted to the character’s proportions, and often edited or exaggerated by an animator. Most game studios and many film studios use capture for body motion, so knowing how to work with it is a core professional skill.

## Capture technologies

| Technology | How it works | Strengths | Weaknesses |
| --- | --- | --- | --- |
| Optical marker-based (Vicon, OptiTrack, Qualisys) | Many infrared cameras track reflective markers on a suit | The most accurate; the film and AAA standard | Expensive studio; markers can be hidden (occlusion) |
| Inertial (Xsens, Rokoko, Perception Neuron) | Sensors in a suit measure orientation | Portable, works anywhere, no occlusion | Position drifts over time; feet can slide or float |
| Markerless video (Move.ai, DeepMotion, Rokoko Video and others) | Machine learning estimates pose from ordinary video | Cheap and quick; phones work | Less accurate; struggles with fast motion and contacts |
| Face capture (head-mounted cameras, phone depth cameras) | Tracks facial features or depth and outputs shape weights | Captures subtle facial performance | Needs a well-built face rig to retarget to (chapter 7) |

Product names change fast in this field; check current options before buying. The workflow below applies to all of them.

## File formats

- **FBX**: the most common interchange format for skeletons and animation between Maya, MotionBuilder, Blender and game engines.
- **BVH** (Biovision Hierarchy): a simple text format holding a skeleton hierarchy and per-frame channel values; widely used for libraries and research. Blender imports it with File ▸ Import ▸ Motion Capture (.bvh).
- **glTF/GLB** and **USD**: increasingly used for real-time and pipeline interchange.
- **C3D**: raw optical marker data, before it is solved onto a skeleton.

## The mocap pipeline

1. **Plan the shoot.** Write a shot list, rehearse, and record extra frames (“handles”) before and after every action. For games, plan loops and transitions: start and end each move in a known pose.
2. **Capture.** Record a calibration pose (T-pose or A-pose) at the start of each session.
3. **Solve.** Software turns marker or sensor data into a skeleton’s joint rotations.
4. **Clean.** Fix noise, foot sliding, gaps and pops (below).
5. **Retarget.** Transfer the motion from the performer’s skeleton to the character’s skeleton, which usually has different proportions and bone names.
6. **Edit and polish.** An animator adjusts timing, strengthens poses, fixes contacts and adds what capture misses: fingers, eyes, props, and exaggeration for the style.

## Retargeting

Retargeting maps each source bone to a target bone, then compensates for differences in proportions and rest pose. Problems it must solve:

- **Rest pose mismatch.** A capture in T-pose applied to a character modelled in A-pose rotates the arms wrongly unless the retargeter accounts for the difference.
- **Proportions.** A short performer’s walk applied to a tall character makes feet slide or float. Good retargeters use IK on the feet and hands to keep contacts.
- **Root and scale.** The hips’ travel must be scaled by the ratio of leg lengths.

Tools: MotionBuilder (the industry standard for capture editing), Maya’s HumanIK, Unreal Engine’s IK Retargeter, Unity’s Humanoid avatar system (which retargets automatically between humanoid rigs), and in Blender, add-ons such as Rokoko’s free plug-in and community retargeting tools. Blender 5.0 added **Copy Global Transform** as a built-in feature, which helps with manual retargeting and fixing contacts by baking world-space transforms from one bone to another.

## Cleanup

Common problems and their fixes:

| Problem | Cause | Fix |
| --- | --- | --- |
| High-frequency jitter (buzzing hands and feet) | Sensor noise | Smoothing filters (Graph Editor: Key ▸ Smooth, or a Butterworth filter in Blender 4.2 and later) |
| Foot sliding | Solver errors, retargeting, inertial drift | Plant feet with IK on the contact frames; lock contact positions |
| Pops and flips | Occlusion, gimbal flips | Delete bad frames and interpolate; Discontinuity (Euler) Filter |
| Floor penetration or floating | Calibration or proportions | Offset the root; use IK for contacts |
| Too many keys to edit | One key per frame from capture | Key reduction (Decimate), or animation layers on top |

The script below shows smoothing and key reduction in pure Python, on a synthetic capture of a hand moving up and down with about 6 mm of sensor noise. It applies a Gaussian-weighted smoothing filter, then a key reduction algorithm (Ramer-Douglas-Peucker) that keeps a key only where the curve departs from a straight line by more than 4 mm. It was run with `bpy` 5.3.1.

```python
import bpy, math, random
from bpy_extras import anim_utils
bpy.ops.wm.read_factory_settings(use_empty=True)
random.seed(7)

# Fake "raw capture": a hand moving up and down, keyed every frame with sensor jitter
hand = bpy.data.objects.new("hand_raw", None)
bpy.context.collection.objects.link(hand)
truth = lambda f: 1.2 + 0.3 * math.sin(f / 120 * math.tau)      # one wave in 5 s at 24 fps
for f in range(1, 121):
    hand.location.z = truth(f) + random.gauss(0, 0.006)          # about 6 mm noise
    hand.keyframe_insert("location", index=2, frame=f)
bag = anim_utils.action_get_channelbag_for_slot(hand.animation_data.action,
                                                hand.animation_data.action_slot)
fc = bag.fcurves.find("location", index=2)
raw = [kp.co.y for kp in fc.keyframe_points]

def jitter(vals):
    """Mean absolute frame-to-frame acceleration: high values read as buzzing."""
    return sum(abs(vals[i-1] - 2*vals[i] + vals[i+1]) for i in range(1, len(vals)-1)) / (len(vals)-2)

# 1. Smooth: a centred Gaussian-weighted average over +-3 frames
w = [math.exp(-(k*k) / (2 * 1.5**2)) for k in range(-3, 4)]
smooth = []
for i in range(len(raw)):
    acc = tot = 0.0
    for k, wk in zip(range(-3, 4), w):
        j = min(max(i + k, 0), len(raw) - 1)
        acc += raw[j] * wk; tot += wk
    smooth.append(acc / tot)

# 2. Reduce keys: Ramer-Douglas-Peucker keeps a key only where the curve
#    would otherwise be more than `tol` away from a straight line
def rdp(points, tol):
    if len(points) < 3:
        return points
    (x0, y0), (x1, y1) = points[0], points[-1]
    def dist(p):
        x, y = p
        t = (x - x0) / (x1 - x0)
        return abs(y - (y0 + t * (y1 - y0)))
    i, d = max(((i, dist(p)) for i, p in enumerate(points[1:-1], 1)), key=lambda t: t[1])
    if d <= tol:
        return [points[0], points[-1]]
    return rdp(points[:i+1], tol)[:-1] + rdp(points[i:], tol)
keys = rdp(list(zip(range(1, 121), smooth)), tol=0.004)

# Write the reduced keys back as Bezier keys and measure the result
fc.keyframe_points.clear()
for f, v in keys:
    fc.keyframe_points.insert(f, v)
fc.update()
cleaned = [fc.evaluate(f) for f in range(1, 121)]
err = max(abs(cleaned[i] - truth(i + 1)) for i in range(120))
print(f"raw:     {len(raw)} keys, jitter {jitter(raw)*1000:.2f} mm/frame^2")
print(f"smooth:  {len(smooth)} keys, jitter {jitter(smooth)*1000:.2f} mm/frame^2")
print(f"cleaned: {len(keys)} keys, jitter {jitter(cleaned)*1000:.2f} mm/frame^2, "
      f"max error from true motion {err*1000:.1f} mm")
worst = max(range(120), key=lambda i: abs(cleaned[i] - truth(i + 1)))
print("worst frame:", worst + 1, "| smooth-only max error:",
      round(max(abs(smooth[i] - truth(i + 1)) for i in range(120)) * 1000, 1), "mm")
```

```text
raw:     120 keys, jitter 11.03 mm/frame^2
smooth:  120 keys, jitter 0.98 mm/frame^2
cleaned: 23 keys, jitter 0.76 mm/frame^2, max error from true motion 12.2 mm
worst frame: 120 | smooth-only max error: 12.2 mm
```

Smoothing cuts the jitter by a factor of about 11, and key reduction then replaces 120 keys with 23 editable ones without adding error: the cleaned curve’s worst error equals the smoothed curve’s. That worst error sits on the very last frame, where the smoothing window runs off the end of the clip and has no data to average. This is exactly why capture sessions record handles before and after each action: you clean the whole take, then trim the handles off, along with the edge errors.

In Blender, the same operations are interactive: Graph Editor ▸ Key ▸ Smooth (Gaussian) and Butterworth Smooth for filtering, and Key ▸ Decimate (by ratio or by allowed error) for key reduction.

## Editing capture as an animator

Treat capture as very good reference that happens to be on your rig. Professional approaches:

- **Layer, don’t destroy.** Put edits on an additive layer (NLA strip in Add or Combine mode in Blender; animation layers in Maya or MotionBuilder) so the capture stays intact underneath.
- **Re-time.** Speed up anticipations and slow down accents; capture timing is real but not always clear.
- **Push the poses.** Exaggerate key poses slightly for clarity, especially in stylised games.
- **Fix contacts with IK.** Plant feet and hands precisely; audiences notice a sliding foot instantly.
- **Add what’s missing.** Fingers, eyes, facial animation, props and secondary motion are often keyed by hand.

## Exercises

1. **Tolerance.** Rerun the script with `tol=0.001` and `tol=0.01`. How many keys does each keep, and what happens to the error?
2. **BVH round trip.** Download a free BVH clip from a public capture library (for example the CMU Graphics Lab Motion Capture Database), import it into Blender, and identify three cleanup problems.
3. **Retarget.** Retarget that clip onto a Rigify or Mixamo character and fix the foot contacts with IK.
