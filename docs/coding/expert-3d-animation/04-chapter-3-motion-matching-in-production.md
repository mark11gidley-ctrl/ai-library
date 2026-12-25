# Chapter 3. Motion matching in production


*Advanced 3D Animation* (Chapter 10) built the core of motion matching: features for the current velocity and the future root positions, normalised and weighted, and a search for the frame with the lowest cost. That search found the right take for requests the database covered and returned a high cost for requests it did not. This chapter covers what turns that core into a system a game can ship: predicting the trajectory the query asks for, adding pose features, searching fast enough, controlling what the search may choose, and planning the capture that feeds it.

## The parts of a shipping system

| Part | Job |
| --- | --- |
| Database | Every frame of every take, with features precomputed, normalised and stored contiguously |
| Trajectory prediction | Turns player input into the future positions and facings the query asks for |
| Query | Current pose features plus predicted trajectory, built every frame |
| Search | Finds the lowest-cost frame, usually every few frames or when the input changes sharply |
| Transition | Jumps to the chosen frame with inertialisation (Chapter 10 of the second book) |
| Tags and channels | Restrict the search to allowed motions (crouched, injured, carrying, in combat) |
| Correction | Small procedural fixes after the search: orientation and stride warping, foot locking, root adjustments |
| Tooling | Debug drawing of trajectories and costs, logging of poorly matched queries, capture planning |

## Predicting the trajectory

The query’s future positions are a prediction of where the character will be if the player keeps holding the stick as they are now. The prediction has to behave the way a person accelerates: smoothly, without overshooting, faster for small changes and settling exactly on the target speed. A **critically damped spring on velocity** has exactly those properties, and Daniel Holden’s March 2021 article “Spring-It-On: The Game Developer’s Spring-Roll-Call” gives an exact closed form for it, parameterised by a **half-life**: the time it takes to close half of the gap between the current and the desired velocity.

```python
# c03_spring_traj.py
import math

def halflife_to_damping(halflife, eps=1e-5):
    return (4.0 * math.log(2)) / (halflife + eps)

def spring_character_update(x, v, a, v_goal, halflife, dt):
    """Exact critically damped spring on velocity (after Daniel Holden, 'Spring-It-On', 2021).
    Returns position, velocity and acceleration after dt."""
    y = halflife_to_damping(halflife) / 2.0
    j0 = v - v_goal
    j1 = a + j0 * y
    e = math.exp(-y * dt)
    x = e * ((-j1) / (y*y) + (-j0 - j1*dt) / y) + j1 / (y*y) + j0 / y + v_goal * dt + x
    v = e * (j0 + j1 * dt) + v_goal
    a = e * (a - j1 * y * dt)
    return x, v, a

# Check the closed form against tiny explicit steps of the same spring:
# a' = -2y a - y^2 (v - v_goal), v' = a, x' = v
```

The first part of the output checks the closed form against 200,000 tiny explicit integration steps of the same differential equation. The second part predicts where a character walking at 1.4 m/s will be when the player pushes to a 4.0 m/s run, for three half-lives.

Output (run):

```text
check (x, v, a after 0.5 s):
  closed form (0.6389, 2.6862, 4.2371)
  tiny steps  (0.6389, 2.6862, 4.2371)

halflife  future 0.33 s   0.67 s   1.00 s  (metres ahead)   speed at 1 s
  0.1 s      0.97           2.29     3.62                    4.00
  0.2 s      0.74           1.94     3.25                    3.98
  0.4 s      0.58           1.49     2.63                    3.64
```

The closed form agrees with brute-force integration to four decimal places, and because it is exact it gives the same answer at any frame rate and for any prediction horizon, which explicit integration does not. The half-life is the designer’s and animator’s control over how heavy the character feels. At 0.1 s the prediction says the character will be at full speed almost at once, so the search will pick run frames immediately; at 0.4 s the character is still accelerating after a second. The prediction has to match what the capture can deliver. If the actor took half a second to reach a run, a 0.1 s half-life asks the database for an acceleration it does not contain, and the search returns whatever is least wrong.

This raises the central design choice of every motion-matched game, which Holden discusses in his September 2021 article “Code vs Data Driven Displacement”. Either the **simulation** (the spring) moves the character’s capsule and animation follows it, which gives responsive control but can make the feet slide when the two disagree; or the **animation** moves the character through its root motion and the simulation follows, which gives perfect feet and a heavier feel. Most games combine them: the capsule follows the simulation, the visual character follows the animation, and the gap between them is clamped and corrected a little every frame.

Facing is predicted the same way, with a spring on angle (wrapped to the shortest direction) or on a quaternion, often with its own half-life so characters can turn their heads and bodies at a different rate from their travel.

## Pose features

The trajectory says where the character should go; the **pose features** say what the body is doing right now, so the chosen frame continues smoothly from the current one. A common set, in the character’s local frame:

| Feature | Dimensions | Why |
| --- | --- | --- |
| Left and right foot positions | 6 | Choose a frame with the feet in the same place |
| Left and right foot velocities | 6 | Choose a frame with the feet moving the same way (which foot is swinging) |
| Hip velocity | 3 | Match momentum |
| Future root positions at three times (ground plane) | 6 | Where the player wants to go |
| Future facing directions at three times (ground plane) | 6 | Which way the player wants to face |

That is 27 numbers per frame, which is the size used in the next listing. Each group gets a weight that the team tunes by watching: raise the trajectory weights for responsiveness, raise the pose weights for continuity.

## Searching fast

A large database has hundreds of thousands of frames. Comparing every one every frame for many characters is too slow, so systems precompute an **acceleration structure**. A k-d tree works but behaves poorly in many dimensions. A simpler approach, used in Holden’s open-source motion-matching example code, is to store an **axis-aligned bounding box** (the minimum and maximum of every feature) for each block of 16 consecutive frames and for each block of 64; the listing follows that two-level arrangement. Consecutive frames of capture are similar, so the boxes are tight. For any query, the lowest possible cost of anything inside a box can be computed from the box alone; if that bound is already worse than the best frame found so far, the whole block is skipped.

```python
# c03_mm_aabb.py (core: synthetic 60,000-frame database, 27 features)
def box_bound(q, lo, hi):
    """Lowest possible cost of any frame inside the box."""
    d = np.maximum(0, np.maximum(lo - q, q - hi))
    return ((d * W) ** 2).sum(-1)

def pruned(q):
    best, best_i, evaluated = np.inf, -1, 0
    lb_large = box_bound(q, large_lo, large_hi)
    for L in np.argsort(lb_large):                    # most promising boxes first
        if lb_large[L] >= best: break
        for s in range(L * 4, L * 4 + 4):
            if box_bound(q, small_lo[s], small_hi[s]) >= best: continue
            blk = F[s * SMALL:(s + 1) * SMALL]
            c = (((blk - q) * W) ** 2).sum(1)
            evaluated += SMALL
            i = int(np.argmin(c))
            if c[i] < best: best, best_i = c[i], s * SMALL + i
    return best_i, evaluated
```

The database is synthetic: 60,000 frames (about 33 minutes at 30 fps) of 27 features that drift smoothly over time, with a new take every minute, which mimics the way captured features behave. The 200 queries are database frames with noise added, standing in for a live character that is close to, but never exactly on, a captured frame.

Output (run):

```text
brute force:    60000 frames compared per query (100.0 %),   7.50 ms
box pruned :      133 frames compared per query (  0.2 %),   0.28 ms
same answer for all 200 queries: True
```

The pruned search compares about 0.2% of the frames and returns exactly the same answer as the brute-force search for every query, because the bound can never skip the true best frame. The timing ratio here is smaller than the frame-count ratio because Python’s loop overhead dominates the pruned search; in compiled engine code the saving is closer to the frame ratio. Real feature data is less tidy than this synthetic set, so expect to compare more frames in practice, but the method stays exact.

Three more savings are standard:

- **Search less often.** Search every few frames (every 0.1 s is common) and immediately when the input changes sharply, and let the current clip play in between.
- **Skip the current neighbourhood.** If the best frame is within a few frames of where the character already is, keep playing instead of jumping, which avoids tiny, constant transitions.
- **Learned motion matching.** As the second book described, Holden and colleagues’ 2020 method replaces the database with small neural networks for memory-limited platforms.

## Tags, channels and rules

Unconstrained, the search will happily choose a crouched frame for a standing character if its features happen to match. Production systems attach **tags** to frame ranges (standing, crouched, injured, carrying a box, combat-ready, not-for-locomotion) and give each query a set of allowed tags. Frames outside it are excluded before the search, either by splitting the database into separate indexes per tag set or by adding an infinite cost. Tags also mark ranges that should never be entered mid-way (the first frames of a take while the actor was still standing still, the end where they walk out of the volume).

Engines ship this as part of their motion-matching tools. Unreal Engine 5’s **Pose Search** plugin (with its Motion Matching node and pose search databases and schemas) and the free Game Animation Sample project that Epic Games released in June 2024, with more than 500 animations, show a complete setup with predicted trajectories, databases, schemas of weighted channels and debug tools. Unity does not ship a built-in motion-matching system; teams use their own systems or third-party packages.

## Planning the capture

The cost is a coverage report, as the second book showed, and production teams act on it with a **dance card**: a list of moves for the actor to perform that covers every speed, turn angle, start, stop and pivot the game needs. A typical locomotion dance card covers:

1. Starts from idle into walk, jog and run, in eight directions.
2. Stops from each speed, with both feet leading.
3. Plants and pivots: 45, 90, 135 and 180 degree direction changes at each speed.
4. Circles and figure-eights of several radii at each speed (they fill the gentle-turn space that straight lines miss).
5. Strafing in all directions with the facing held, and transitions between facings while moving.
6. Long, varied, unstructured movement, which fills the gaps between the planned moves.

Log every search whose cost is above a threshold during play-testing, together with the requested velocity and turn rate. Plotted, those logs show exactly which parts of the dance card need another take.

## What animators do on a motion-matching team

Motion matching does not remove animators; it moves their work. They direct the capture (performance, style, character), clean takes so that every frame is usable (a single bad frame will be found by the search and used), tag ranges, tune weights by eye, author the non-locomotion actions that sit on top, and hand-key the moves an actor cannot perform. The quality bar for raw data rises, because the search uses everything.

## Exercises

1. **Match the actor.** A captured start reaches 90% of run speed 0.6 s after leaving idle. What half-life gives the same, if the spring starts from rest? (The spring’s velocity gap after time t is (1 + yt)e^(−yt) times the initial gap, with y as in the listing.)
2. **Tags.** Add a column of tags to the synthetic database (standing for most frames, crouched for one take in four) and make the pruned search respect them by skipping excluded blocks. How should the bounding boxes change so tagged blocks are still pruned efficiently?
3. **Dance card.** Write a dance card for a character who also walks while carrying a heavy box, listing what can be shared with the normal locomotion set and what has to be captured again.
