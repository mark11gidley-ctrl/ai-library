# Chapter 2. Synchronised blending: phase, sync markers and blend spaces


The first book blended a walk into a run with a blend space, and the second added inertialised transitions. Both quietly assumed something that is only true if the engine is set up for it: that the two clips are doing the same thing at the same moment. A walk takes 1.1 seconds per cycle and a run 0.7. Blend them by clock time and, a few steps in, the walk’s left foot is planting while the run’s left foot is in the air. This chapter shows exactly what that does to the feet, how engines keep blended clips in step, and how 2D blend spaces choose their weights.

## Measuring the problem

The listing models only the left foot’s height in each clip: planted for the first 60% of the cycle, then one smooth lift. It blends the walk and the run two ways. **Clock** blending samples each clip at the same absolute time. **Synced** blending gives both clips one shared normalised phase (0 to 1 through the cycle) and blends the cycle length instead, so a 50/50 blend has a 0.9 s cycle and both clips plant on the same beat.

```python
# c02_sync.py (core)
def blended_foot(t, w, synced):
    if synced:
        # Sync group: one shared phase; the cycle length is blended, not the clock.
        dur = (1 - w) * WALK["duration"] + w * RUN["duration"]
        pw = pr = t / dur
    else:
        pw, pr = t / WALK["duration"], t / RUN["duration"]
    return (1 - w) * foot_height(pw, WALK["lift"]) + w * foot_height(pr, RUN["lift"])
```

The report measures, over six seconds at 60 frames per second, the share of frames on which the blended foot is planted, the number of lifts per second, and the number of height peaks per complete lift. A clean step has exactly one peak.

Output (run):

```text
blend  mode      foot planted  lifts/s  peaks per lift
 0.0   clock       63.9 %      0.83     1.00
 0.0   synced      63.9 %      0.83     1.00
 0.5   clock       41.9 %      1.33     1.38
 0.5   synced      64.2 %      1.17     1.00
 1.0   clock       64.4 %      1.33     1.00
 1.0   synced      64.4 %      1.33     1.00
```

The pure clips (weights 0 and 1) behave whichever way they are sampled. The halfway blend is where it matters. Blended by clock time, the foot is planted on only 42% of frames instead of about 64%, because one clip is often lifting while the other is planted, and each lift has on average 1.38 peaks: the foot rises, dips and rises again in the air. On screen that is a shuffle, and since the feet are rarely planted the character appears to skate. Synced, the halfway blend keeps the same planted share as the pure clips and one clean peak per lift, at a cadence between the walk’s and the run’s.

## Sync groups and sync markers

Engines solve this in two steps.

1. **Sync groups.** Clips in the same group share one phase. A **leader** (usually the clip with the highest blend weight) advances its own time normally, and **followers** are scaled to stay at the same normalised position. When the weights cross over, leadership passes to the other clip.
2. **Sync markers.** Normalised phase is only right if every clip starts on the same event and has the same rhythm inside the cycle. Real clips do not: a captured run may start on the right foot, or spend proportionally longer in the air. **Markers** placed on named events (left foot down, right foot down) let the engine align clips event by event instead of by percentage. Between two markers, time is mapped linearly; at each marker, the clips are made to agree.

Unreal Engine has both sync groups and sync markers built in; Unity’s blend trees offer 1D and 2D modes (Simple Directional, Freeform Directional and Freeform Cartesian) and keep their children’s normalised time together, and its animation events or curves can carry foot-contact markers for your own systems; Godot’s blend nodes have a sync option that keeps inactive inputs advancing. The animator’s part is consistent clips: cycles that loop cleanly, that start on an agreed event, and that have contact markers placed where the foot actually plants. A marker two frames late becomes a foot that slides for two frames in every blend that uses it.

## Speed: play rate versus stride warping

A blend space covers speeds between its clips by blending. Two further tools cover the speeds in between and beyond:

| Tool | How it changes speed | Looks wrong when |
| --- | --- | --- |
| Play rate | Plays the clip faster or slower, so cadence (steps per second) changes | Pushed beyond about ±20%: legs pedal or move in slow motion |
| Stride warping | Scales the stride length procedurally (moves the feet along the direction of travel and lets IK fix the legs), so cadence stays the same | Pushed too far: the legs straighten or overreach, the hips stop following |
| Both, split | Covers part of the change with each | Rarely; this is what most shipped games do |

A character whose clip moves at 1.4 m/s and needs 1.8 m/s has to cover a 29% speed increase. Play rate alone means 29% faster steps, which reads as hurrying; stride warping alone means 29% longer steps, which reads as lunging. Splitting it (about 13% each, since 1.13 × 1.13 ≈ 1.28) is hard to notice. Unreal Engine ships **Stride Warping** and **Orientation Warping** nodes, the latter of which twists the lower body toward the direction of travel so one forward clip can cover small strafing angles. Rune Skovbo Johansen’s 2009 master’s thesis at Aarhus University, *Automated Semi-Procedural Animation for Character Locomotion*, which this chapter returns to below, is one of the earliest thorough treatments of adapting captured steps to arbitrary speeds and directions with IK.

## Choosing weights in a 2D blend space

A **2D blend space** places clips at points in a parameter space, typically sideways and forward velocity, and blends them according to where the current velocity falls. There are two common ways to turn a position into weights.

**Triangulated barycentric** weights split the space into triangles whose corners are clips (often with a Delaunay triangulation) and take the barycentric coordinates inside whichever triangle contains the point. At most three clips are blended, which is cheap. Unreal Engine’s blend spaces work this way over a triangulation of the sample points.

**Gradient band interpolation**, described by Johansen in the same thesis (section 6.3), gives each clip an influence that falls off linearly toward every other clip, takes the minimum over all of them, and normalises. It does not depend on how the space happens to be triangulated.

```python
# c02_blendspace.py (core)
names = ["idle", "walk_f", "walk_b", "strafe_l", "strafe_r", "run_f"]
P = np.array([[0, 0], [0, 1.4], [0, -1.2], [-1.2, 0], [1.2, 0], [0, 4.0]])  # (x=strafe, y=forward) m/s
TRIS = [(0, 1, 4), (0, 1, 3), (0, 2, 4), (0, 2, 3), (1, 5, 4), (1, 5, 3)]

def gradient_band(p):
    """Johansen (2009), Cartesian form: each sample's influence falls off linearly
    toward every other sample; take the minimum, clamp at 0, normalise."""
    h = np.ones(len(P))
    for i in range(len(P)):
        for j in range(len(P)):
            if i == j: continue
            d = P[j] - P[i]
            h[i] = min(h[i], 1 - np.dot(p - P[i], d) / np.dot(d, d))
    h = np.clip(h, 0, None)
    return h / h.sum()
```

Output (run; weights for four velocities):

```text
query (x, y)     method          idle    walk_f    walk_b  strafe_l  strafe_r     run_f
( 0.0,  1.4)   barycentric      0.00      1.00      0.00      0.00      0.00      0.00
( 0.0,  1.4)   gradient_band    0.00      1.00      0.00      0.00      0.00      0.00
( 0.6,  0.7)   barycentric      0.00      0.50      0.00      0.00      0.50      0.00
( 0.6,  0.7)   gradient_band    0.33      0.33      0.00      0.00      0.33      0.00
( 0.3,  2.5)   barycentric      0.00      0.19      0.00      0.00      0.25      0.56
( 0.3,  2.5)   gradient_band    0.00      0.58      0.00      0.00      0.00      0.42
(-0.9, -0.3)   barycentric      0.00      0.00      0.25      0.75      0.00      0.00
(-0.9, -0.3)   gradient_band    0.20      0.00      0.20      0.60      0.00      0.00
```

Both methods agree exactly on the sample points, and both give sensible weights near the middle of a triangle. The third query is the one to study. Running forward at 2.5 m/s and drifting right at 0.3 m/s falls in the long, thin triangle between walk forward, run forward and strafe right, so the barycentric blend gives the sideways strafe a quarter of the weight. On screen, a little of a sideways stepping walk leaks into a forward run, which shows as crossed feet. Gradient band interpolation blends only the walk and the run, which is what an animator would choose. The fix with a triangulated blend space is to add samples (a run-right clip, or a run-forward-slightly-right clip) so no triangle is long and thin, and to check the triangulation the editor drew rather than trusting it.

The general lessons hold whichever engine you use:

- **Place samples where motion changes character,** not on a uniform grid. A walk changes into a jog quite suddenly around 2 m/s for most people, so a sample there earns its place.
- **Keep the axes in the same units and similar scales,** or the falloffs and triangles will be distorted. Velocity in metres per second on both axes is the usual choice.
- **Direction is an angle, not a position.** For velocities that turn all the way round, Johansen’s polar variant of gradient band interpolation (his section 6.3.1) measures differences in angle and speed separately, which avoids blending a forward and a backward clip into a standstill.
- **Sync everything in the space.** Every clip in a locomotion blend space belongs in one sync group with consistent foot markers.

## Exercises

1. **Late marker.** In `c02_sync.py`, make the run’s foot plant 10% later in its cycle than the walk’s (stance from 0.1 to 0.7 instead of 0 to 0.6) and rerun the synced 50/50 blend. What happens to the planted share and the peaks, and how would sync markers fix it?
2. **Mend the triangle.** Add a run-right clip at (1.2, 4.0) to the blend space, re-triangulate by hand, and recompute the barycentric weights for the query (0.3, 2.5).
3. **Split the speed.** A run clip moves at 3.8 m/s and the game needs 4.6 m/s. Compute the play-rate and stride-warp factors if each covers an equal share of the change, and say which you would bias toward for a heavy armoured character and why.
