# Chapter 11. Motion data engineering and automatic quality checks


Motion matching (Chapter 3), crowds (Chapter 9) and learned models (Chapter 12) all have the same appetite: large amounts of clean, consistent, well-labelled motion. A studio that captures for these systems ends up running a data pipeline as much as an animation team. This chapter covers how that data is organised and prepared, then builds an automatic quality checker in Blender that catches the classic defects before a person has to.

## What a motion dataset needs

| Requirement | Why | How |
| --- | --- | --- |
| One skeleton definition | Every system downstream assumes the same joints, names, rest pose and axes | A reference skeleton file under version control; every take retargeted onto it |
| Consistent units and axes | Centimetres against metres, or Y-up against Z-up, silently ruin features and training | Convert on ingest, never later; store the convention in metadata |
| Consistent frame rate | Velocities and phase depend on it | Resample on ingest to the project rate |
| Metadata for every take | Search, tagging, coverage reports, rights | Performer, date, session, action, intended use, tags, quality grade, usage rights |
| Contacts and phases | Foot locking, sync markers, motion matching features | Detected automatically, checked by eye on a sample |
| Mirrors | Doubles coverage for symmetric moves | Mirror across the character’s sagittal plane, swapping left and right joints |
| Quality grades | Bad frames poison search and training | Automatic checks first, then human review of flagged takes |

Two of these deserve a warning. **Mirroring** doubles a locomotion dataset for free, but it also mirrors handedness (a right-handed actor’s gestures become left-handed) and asymmetric props and costumes, so tag mirrored takes and exclude them where handedness matters. **Rights** are part of the data: the second book’s section on data, consent and credit applies to every take that feeds a learned system, so record in each take’s metadata what it may be used for.

## File formats in practice

Capture arrives in many formats: **BVH** (simple text, one skeleton and its channels; easy to read and to write, which is why the listing below uses it), **FBX** (the industry’s exchange format for skeletons, meshes and animation), **C3D** (raw marker data from optical systems, before solving), and increasingly **USD** with its skeletal schema (Chapter 13). Whatever arrives, convert it once on ingest to the studio’s canonical form and run the checks there.

## A planted-defect test

The best way to build and trust a checker is to feed it data with known defects. The first listing writes a five-second walk (a hip, a spine and two legs solved with the sagittal two-bone IK from the second book) to a BVH file and plants four classic capture problems in it:

1. **Foot slide**: the left foot drifts 3 cm a frame for seven frames while it should be planted (a contact the solver lost).
2. **Hyperextension**: the right knee bends 8 degrees the wrong way on one frame (a marker swap).
3. **Jitter**: the spine shakes with random noise for 20 frames (a marker partly hidden).
4. **Teleport**: the hips jump 30 cm forward for a single frame and back (a dropped frame or a solver glitch).

```python
# c11_make_bvh.py (defects; walk generation and BVH writing omitted)
lz[40:47] += 0.03 * np.arange(1, 8)            # defect 1: left foot slides while planted
...
if f == 70: rk = -8.0                       # defect 2: knee bends the wrong way
spine = 4 * math.sin(2 * math.pi * 2 * t[f])
if 90 <= f < 110: spine += rng.normal(0, 3)  # defect 3: marker noise on the spine
z = hz[f] + (0.30 if f == 130 else 0.0)     # defect 4: one-frame hip teleport
```

The second listing imports the BVH with Blender’s built-in importer, evaluates the world position of every joint on every frame, and runs four checks, each a few lines of NumPy.

```python
# c11_qa_blender.py (checks, abridged; import, sampling and helpers omitted)
# 1. Foot slide: an ankle near the ground that moves sideways or forward.
low = a[:, 2] < a[:, 2].min() + 0.02
step = np.linalg.norm(np.diff(a[:, :2], axis=0), axis=1)
bad = [f0 + i + 1 for i in range(len(step)) if low[i] and low[i + 1] and step[i] > 0.01]
# 2. Knee bending the wrong way: signed knee angle about the hip-to-hip axis.
ang = np.degrees(np.arctan2(np.einsum("ij,ij->i", np.cross(a, b), lat_unit),
                            np.einsum("ij,ij->i", a, b)))
bad = [f0 + i for i in range(len(ang)) if ang[i] * np.sign(np.median(ang)) < -2.0]
# 3. Jitter: frame-to-frame acceleration of the spine's direction.
acc = np.degrees(np.linalg.norm(d[2:] - 2 * d[1:-1] + d[:-2], axis=1))
# 4. Teleports: the hips moving faster than any person can.
v = np.linalg.norm(np.diff(track["hips"][:, :2], axis=0), axis=1) * fps
```

Output (run in `bpy` 5.3.1; Blender numbers frames from 1, so the defects planted at indices 40, 70, 90 and 130 appear at frames 41, 71, 91 and 131):

```text
take: walk_take.bvh, frames 1-150 at 30 fps, bones 6
  Left foot slides (> 1 cm/frame while planted)  41-48, 131-132
  Right foot slides (> 1 cm/frame while planted) none
  Left knee hyperextends (> 2 deg backward)      none
  Right knee hyperextends (> 2 deg backward)     71
  Spine jitter (> 1 deg/frame^2)                 90, 92-98, 101-106, 109-111
  Hip teleport (> 3 m/s)                         131-132
```

All four defects are found, each within a frame of where it was planted, and nothing in the clean parts of the take is flagged. The details are instructive:

- The slide is flagged on frames 41 to 48: seven frames of drift, plus frame 48, where the foot snaps back to where it belongs. A real lost contact usually looks like this, drift then a pop.
- The teleport shows up twice: as a hip speed impossible for a person, and as a left foot slide on the same frames, because the planted foot travelled with the hips. One defect often trips several checks; a good report groups them by frame so the reviewer sees one problem, not two.
- The jitter is flagged in broken ranges, because random noise is sometimes small for a frame or two. Reviewers should treat close ranges as one event, and the checker can merge ranges separated by a frame or two.
- The knee check needs no knowledge of how the rig’s bone axes are set up, because it measures the angle between the thigh and the shin about the hip-to-hip axis in world space. Checks written in world or character space survive skeleton changes; checks written on local rotation channels break whenever someone changes a rig’s bone roll.

## More checks worth running

| Check | Catches |
| --- | --- |
| Bone length variation over the take | Solver stretching, wrong skeleton |
| Joint limits per joint (from the reference skeleton) | Elbows and knees bending backwards, impossible wrist twists |
| Self-penetration with a capsule body | Hands through the torso, legs crossing through each other |
| Floor penetration and floating | Wrong floor calibration, a feet-height offset across the whole take |
| Root and hip speed and acceleration | Teleports, dropped frames, a take recorded at the wrong rate |
| Duplicate frames | Dropped frames filled by repetition |
| Spectral energy above about 10 Hz on each joint | Marker jitter that the eye sees as buzz |
| Contact consistency with left-right alternation | Lost contacts and false contacts |
| Coverage against the dance card | Missing moves before the actor goes home |

Run the checks on ingest and again after every processing step (retargeting, mirroring, resampling, compression), and store the results with the take. A take that passes automatically is not yet good; a take that fails automatically saves a reviewer’s time.

## From takes to training sets

For learned systems, the dataset pipeline continues: split takes into training, validation and test sets by **session or performer**, not by random frames (random frames leak near-identical neighbours from the same take into both sets and make results look better than they are); normalise features with statistics from the training set only; and keep a manifest of exactly which takes, at which processing version, went into each trained model, so results can be reproduced and rights questions answered later.

## Exercises

1. **Merge ranges.** Change `ranges` so flagged frames separated by gaps of up to two frames are reported as one range, and rerun the checker.
2. **Bone lengths.** Add a check that flags any frame where the thigh or shin length differs from its median by more than 1%. Plant a defect that stretches the shin by 3 cm on one frame and confirm the check finds it.
3. **Floor offset.** The ankle-height threshold assumes the lowest ankle position in the take is on the floor. Describe a take for which that assumption fails, and design a more robust floor estimate.
