# Chapter 9. Advanced motion capture: solving, retargeting, contacts and layers


The first book covered capture technologies, the pipeline, smoothing and key reduction. This chapter goes into the parts that decide whether capture looks like a performance or like a puppet: how a solve turns data into a skeleton, why retargeting between differently built characters goes wrong and how to fix it, how to find and lock foot contacts automatically, and how animators layer their own work over capture without destroying it.

## From data to skeleton: the solve

Every capture system produces something other than bone rotations: optical systems give marker positions, inertial suits give sensor orientations and accelerations, markerless systems give estimated joint positions from video. The **solve** fits a skeleton to that data, frame by frame.

| System | What it measures | Typical problems the solve must handle |
| --- | --- | --- |
| Optical markers | 3D marker positions, very precise | Occluded markers (gaps), swapped labels, markers sliding on clothing |
| Inertial (IMU) suits | Orientation and acceleration of each body part | Drift over time, no true world position, magnetic interference |
| Markerless video | Joint positions estimated by a neural network | Depth errors, jitter, joints hidden behind the body, fast motion blur |

The step that most affects quality is **calibration**: measuring the actor’s bone lengths and the marker or sensor offsets from a range-of-motion take at the start of each session. A skeleton with the wrong bone lengths cannot match the data, so the solver compromises, and the compromise shows up as knees that never quite straighten or feet that slide. When capture looks wrong everywhere, check the calibration before touching a single curve.

## Retargeting: why it breaks

Retargeting moves motion from the captured skeleton to a character with different proportions, a different rest pose or different bone axes. Each difference breaks something different:

1. **Different rest pose.** Animation data is usually stored as rotations relative to the rest pose. If the actor’s skeleton rests in an A-pose (arms 45 degrees down) and the character rests in a T-pose, copying the local rotations offsets every arm by 45 degrees.
2. **Different bone axes.** One rig’s arm points along X, another’s along Y. Copied rotations turn the arm about the wrong axis.
3. **Different proportions.** A short-legged character given a tall actor’s hip motion travels too far per step and its feet slide or float.

The listing shows the first problem and its fix: match world directions instead of copying local values.

```python
# retarget.py
# Both upper-arm bones point along their local +X. Rest poses (world rotations):
src_rest = quat([0, 1, 0], 45)     # source captured in an A-pose: arm 45 deg down
tgt_rest = quat([0, 1, 0], 0)      # target character modelled in a T-pose

for src_down in (45, 0, -60, 80):            # the actor's arm: rest, horizontal, raised, down
    src_world = quat([0, 1, 0], src_down)
    src_local = qmul(qinv(src_rest), src_world)   # how the data is stored: relative to rest
    naive = qmul(tgt_rest, src_local)             # copy local values across
    matched = src_world                           # match world directions instead
    target_local = qmul(qinv(tgt_rest), matched)  # what gets keyed on the target
    print(elevation(src_world), elevation(naive), elevation(qmul(tgt_rest, target_local)))
```

Output (run):

```text
actor's arm   naive copy   direction-matched
       45.0        -0.0              45.0
       -0.0       -45.0              -0.0
      -60.0       -75.0             -60.0
       80.0        35.0              80.0
```

The naive copy is wrong by 45 degrees in every pose: the actor’s relaxed arm becomes a T-pose, a horizontal arm points 45 degrees up, and a raised arm goes past vertical (−75 here means 15 degrees beyond straight up, tipping backwards). Matching world directions puts the character’s arm exactly where the actor’s was.

In production this becomes the **retarget pose**: before retargeting, you pose both skeletons the same way (both in a T-pose, say) and record, per bone, the fixed rotation that maps one to the other. That offset handles different rest poses and different bone axes at once. Unreal Engine’s IK Retargeter, MotionBuilder’s HumanIK characterisation, Maya’s HumanIK and Blender add-ons for retargeting all work this way, with different names for the same idea.

**Proportions** need more than rotations. Scale the hips’ translation by the ratio of leg lengths so the stride fits the new legs. Then run **IK on the feet and hands** after the rotation copy, pinning them to the contacts found in the source (next section), so short legs do not float and long arms do not punch through the table the actor touched. Retargeters call this IK retargeting or goal-based retargeting; it is the difference between a stocky character that walks and one that skates.

## Finding and locking foot contacts

Even a good solve leaves feet creeping a centimetre or two while planted. Cleaning that by hand on every step of every take is the most tedious job in a capture pipeline, so studios automate it: detect contacts, lock them, then fix the legs with IK.

A foot is in contact when it is both **low** and **slow**. Height alone fails on a shuffle; speed alone fails at the top of a step. A minimum duration filters out flickers.

```python
# foot_contacts.py
import numpy as np

def detect_contacts(x, z, fps, h_on=0.10, v_on=0.25, min_frames=6):
    """Contact when the foot is low AND slow, kept only if it lasts long enough."""
    speed = np.abs(np.gradient(x)) * fps                    # m/s along the walk
    speed = np.convolve(speed, np.ones(5) / 5, mode="same")  # light smoothing
    raw = (z < h_on) & (speed < v_on)
    contacts, start = [], None
    for i, c in enumerate(np.append(raw, False)):
        if c and start is None: start = i
        if not c and start is not None:
            if i - start >= min_frames: contacts.append((start, i - 1))
            start = None
    return contacts

def lock(x, contacts, blend=4):
    """Hold the foot at its position at the start of each contact; ease out."""
    out = x.copy()
    for a, b in contacts:
        anchor = x[a:a + 3].mean()
        out[a:b + 1] = anchor
        for k in range(1, blend + 1):
            if b + k < len(x):
                w = 1 - k / (blend + 1)
                out[b + k] = w * anchor + (1 - w) * x[b + k]
    return out
```

The test data is a synthetic ankle marker at 60 fps: a step every second, planted for 0.6 s, with the planted foot creeping 1.5 cm forward and 2 mm of sensor noise, which is typical of what a solve hands you.

Output (run):

```text
contacts (frames @60 fps): [(0, 34), (61, 94)]
raw    worst slide during a contact: 1.98 cm
locked worst slide during a contact: 0.00 cm
```

The true stances run from frame 0 to 35 and 60 to 95; the detector finds them within a frame at each end, and locking removes the slide entirely. In a real pipeline you would run this on the heel and toe separately (the heel lifts before the toe), on all three axes, then solve the leg with IK so the knee absorbs the difference. Thresholds depend on the character’s scale and the capture’s noise, so tune them on one take and check the detected contacts on a timeline before running a whole session.

## Layering animation over capture

Directors always want changes after capture: the head turned more toward the other character, the arm higher on the wave, a reach that actually reaches the door handle. Re-keying the captured curves destroys the performance’s detail. Instead, animate on a **layer** above it:

- **Additive layers** store offsets: a 10 degree head turn added to whatever the capture does underneath, so the actor’s small motions survive.
- **Override layers** replace the capture for some controls over a range, with a blend in and out, for moments the capture cannot fix (a prop the actor did not have).
- **Masks** limit a layer to some bones.

Maya and MotionBuilder have animation layers built in. In Blender, stack actions on **NLA tracks** with the Add or Combine blend modes (Combine handles rotations correctly for quaternions and scale), or bake the capture to the control rig and key offsets on controls that sit above the capture in the hierarchy. Keep the capture untouched on its own layer or track, so you can always go back to it.

Work with sparse keys on the layer: block the change with a handful of keys, spline it, and blend it in over several frames. A layer keyed on every frame is just a second capture, with none of the first one’s life.

## Editing takes together

Long sequences are often built from several takes: the best start from take 3, the best ending from take 7. Join them where the poses match closely, usually during a moment of low speed (a plant, a pause), and blend over 5 to 15 frames. Match the root position and facing at the join first, then blend the rest. For game data, the same pose-matching idea drives automatic transition finding, and at its most general, motion matching (Chapter 10).

## Faces and fingers

Fingers and faces are where capture is weakest and where audiences look most. Finger capture from gloves or optical markers is noisy and often has crossing or merging fingers; many productions capture only a few finger poses or animate hands by hand. Faces follow Chapter 6’s pipeline. Budget extra cleanup time for both, and agree early with the director which shots get hand-animated hands.

## Exercises

1. **Thresholds.** Run `detect_contacts` with `h_on=0.082`. What happens to the detected contacts, and why does the height threshold need margin above the foot’s planted height?
2. **Short legs.** An actor’s leg (hip to ankle) is 0.92 m and the character’s is 0.55 m. The actor’s hips travel 2.8 m in a walk. How far should the character’s hips travel, and what else must change to stop the feet sliding?
3. **Heel and toe.** Explain why locking only the ankle can make a captured walk look worse at toe-off, and how you would detect heel and toe contacts separately.
