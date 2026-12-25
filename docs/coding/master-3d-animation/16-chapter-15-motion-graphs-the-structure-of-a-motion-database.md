# Chapter 15. Motion graphs: the structure of a motion database


*Expert 3D Animation* (Chapter 3) built production motion matching, which searches a whole motion database every few frames for the pose that best continues the current motion toward the player's request. Motion matching won because it needs no hand-made structure. To see what it replaced, and what it still shares with its predecessor, this chapter builds a **motion graph**, the structure introduced in 2002 by Kovar, Gleicher and Pighin's *Motion Graphs* (SIGGRAPH 2002) and, at the same conference, in related work by Lee and colleagues and by Arikan and Forsyth. A motion graph turns a set of clips into a graph whose edges are pieces of motion and whose nodes are choice points; walking the graph produces new, seamless motion.

## Building the graph

1. **Find where clips can join.** For every pair of frames (i, j), measure how different "continuing from frame i into whatever follows frame j" would look. Kovar and colleagues compare windows of frames as point clouds after aligning them on the floor; the listing compares five frames after i with five frames before j in a feature space of gait phase and turn rate, a stand-in for joint positions.
2. **Keep only good, distinct transitions.** Accept pairs whose distance is below a threshold *and* is a local minimum of the distance matrix. Without the local-minimum test, every good transition brings its neighbours with it, and the graph fills with near-duplicate edges.
3. **Remove dead ends.** Some frames, such as the end of a clip with no transition out, lead nowhere: a character that walks into them must stop. Keep only the largest **strongly connected component**, the set of frames from which every other frame can be reached and back. Then the character can walk forever.
4. **Search the graph** for a walk that meets the goal: follow a path, reach a point, avoid an obstacle. The original paper used branch-and-bound search over graph walks; interactive systems precompute a table of which edge to take for each request.

## The experiment

Three 5-second walking clips (straight, curving left, curving right; each turn ramps in and out) give 450 frames. The character must reach five goal points in turn. The search here is deliberately simple: at every frame, score each available successor by where two seconds of playing it without branching would leave the character, as a distance to the goal plus half the heading error, with a small penalty for taking a transition rather than continuing the clip.

```python
"""c15_motion_graph.py: build a motion graph from three walking clips, prune
it to its strongly connected core, and walk it to reach a list of goals."""
import numpy as np
import scipy.sparse as sp
from scipy.sparse.csgraph import connected_components

fps, dt, speed = 30, 1 / 30, 1.3


def clip(T, turn):
    """Per frame: gait phase and turn rate (rad/s); a turn ramps in and out."""
    t = np.arange(T) / fps
    ramp = np.clip(np.minimum(t, t[-1] - t) / 1.0, 0, 1)
    omega = turn * ramp + 0.03 * np.sin(2 * np.pi * t / 3)
    phase = 2 * np.pi * t / 1.0 + 0.4                         # one stride per second
    return phase, omega


clips = [clip(150, 0.0), clip(150, 0.9), clip(150, -0.9)]
phase = np.concatenate([c[0] for c in clips]); omega = np.concatenate([c[1] for c in clips])
clip_id = np.repeat(np.arange(3), 150); n = len(phase)
feat = np.c_[np.cos(phase), np.sin(phase), np.cos(2 * phase), np.sin(2 * phase),
             0.3 * omega * np.cos(phase), 0.3 * omega * np.sin(phase), omega]   # stand-in pose features

# Windowed distance: compare 5 frames after i with 5 frames before j.
win = 5
ok = np.array([i + win < n and clip_id[i] == clip_id[i + win] for i in range(n)])
okb = np.array([j - win >= 0 and clip_id[j] == clip_id[j - win] for j in range(n)])
D = np.full((n, n), np.inf)
for i in np.where(ok)[0]:
    for j in np.where(okb)[0]:
        if clip_id[i] == clip_id[j] and abs(i - j) < 30:
            continue                                          # skip trivial near-diagonal jumps
        D[i, j] = np.linalg.norm(feat[i:i + win] - feat[j - win:j])
thr = 0.25
cand = [(i, j) for i in range(1, n - 1) for j in range(1, n - 1)
        if D[i, j] < thr and D[i, j] <= D[i - 1:i + 2, j - 1:j + 2].min()]   # local minima only
print(f"{n} frames in 3 clips; {len(cand)} transitions (local minima below {thr})")

rows = [i for i in range(n - 1) if clip_id[i] == clip_id[i + 1]] + [i for i, _ in cand]
cols = [i + 1 for i in range(n - 1) if clip_id[i] == clip_id[i + 1]] + [j for _, j in cand]
G = sp.csr_matrix((np.ones(len(rows)), (rows, cols)), shape=(n, n))
ncomp, lab = connected_components(G, directed=True, connection="strong")
core = lab == np.bincount(lab).argmax()
print(f"strongly connected core keeps {core.sum()} of {n} frames "
      f"({100 * core.mean():.0f}%); the rest lead to dead ends")
succ = {i: [j for j in G[i].indices if core[j]] for i in range(n) if core[i]}


def rollout(i, pos, head, frames=60):
    """Play forward without branching (as far as two seconds) from frame i."""
    for _ in range(frames):
        nxt = [j for j in succ[i] if j == i + 1 and clip_id[j] == clip_id[i]]
        if not nxt: break
        i = nxt[0]; head += omega[i] * dt
        pos = pos + speed * dt * np.array([np.cos(head), np.sin(head)])
    return pos, head


goals = [np.array(p, float) for p in ((6, 0), (8, 5), (3, 8), (-2, 4), (0, 0))]
i = int(np.where(core & (clip_id == 0))[0][0]); pos, head = np.zeros(2), 0.0
reached, jumps, costs, t = 0, 0, [], 0
while reached < len(goals) and t < 60 * fps:
    goal = goals[reached]
    options = succ[i]
    # Score each option by where two seconds of it would leave us; a small
    # penalty on jumps keeps the walk from switching clips every frame.
    def score(j):
        p, h = rollout(j, pos, head)
        to_goal = goal - p
        miss = abs((np.arctan2(to_goal[1], to_goal[0]) - h + np.pi) % (2 * np.pi) - np.pi)
        return np.linalg.norm(to_goal) + 0.5 * miss + (0.15 if j != i + 1 else 0)
    best = min(options, key=score)
    if best != i + 1:
        jumps += 1; costs.append(D[i, best])
    i = best; head += omega[i] * dt
    pos = pos + speed * dt * np.array([np.cos(head), np.sin(head)]); t += 1
    if np.linalg.norm(pos - goal) < 0.6:
        print(f"  goal {reached + 1} at ({goal[0]:.0f}, {goal[1]:.0f}) m reached at {t / fps:5.1f} s")
        reached += 1
print(f"{reached}/{len(goals)} goals in {t / fps:.1f} s using {jumps} transitions, "
      f"mean transition distance {np.mean(costs):.3f}")
```
```text
450 frames in 3 clips; 86 transitions (local minima below 0.25)
strongly connected core keeps 420 of 450 frames (93%); the rest lead to dead ends
  goal 1 at (6, 0) m reached at   4.2 s
  goal 2 at (8, 5) m reached at  12.6 s
  goal 3 at (3, 8) m reached at  21.5 s
  goal 4 at (-2, 4) m reached at  28.5 s
4/5 goals in 60.0 s using 76 transitions, mean transition distance 0.164
```

The graph finds 86 transitions, all at matching gait phases because the features include the phase, and the strongly connected core keeps 420 of the 450 frames: the last 30 frames of the clips, whose windows run past the clip's end, are dead ends and are removed. The greedy walk reaches the first four goals in 28.5 s using 76 transitions with a mean transition distance of 0.164, then orbits the last goal for the remaining 31 s without reaching it.

That failure is the motion graph's central weakness in miniature. The goal at the origin is inside the turning circle the clips allow (radius about speed/turn rate = 1.3/0.9 ≈ 1.4 m), and a greedy two-second lookahead keeps choosing the turn that looks best now, which circles the goal. Reaching it needs a plan: walk away, then turn back. Branch-and-bound search over longer walks finds such plans, at a cost that grows quickly with the search depth. A motion graph can also only produce what its transitions allow: if the data has no tight turn, no search will make one.

## What motion matching changed, and what it kept

| | Motion graph | Motion matching |
| --- | --- | --- |
| Transitions | Found offline, a few per clip | Any frame to any frame, decided at runtime |
| Choice | Search over discrete edges | Nearest-neighbour search over features every few frames |
| Responsiveness | Waits for the next transition point | Can change course within a few frames |
| Data needs | Clips joined into a well-connected graph | Large unstructured database with good coverage |
| What it keeps | | The same distance-between-poses idea, trajectory features and the need for coverage |

Motion matching makes every frame a potential transition and replaces graph search with a short-horizon match against a predicted trajectory (*Expert*, Chapter 3). It inherits the motion graph's lesson that quality depends on data coverage: if the database has no tight turn, motion matching cannot produce one either. Motion graphs remain useful where control is coarse and quality is everything: offline path following for background characters, crowd systems (*Expert*, Chapter 9), and cut-scene tools that assemble a performance from a library of takes.

## In production

- Choose transition features that include contact state (which foot is down) as well as pose; a transition that swaps the planted foot looks wrong whatever the distance says.
- Blend across each transition over a few frames and fix foot contacts afterwards, as Kovar and colleagues did.
- Prune with strongly connected components after every change to the database.
- Plan, do not just react, when goals are tight: search deeper or precompute paths.

## Exercises

1. **Local minima.** Why does accepting every pair below the threshold, without the local-minimum test, give the graph many near-duplicate transitions? What does that cost at search time?
2. **Dead ends.** The windowed distance needs five frames after i and five before j within the same clip. Explain why that makes exactly the last frames of each clip unreachable or inescapable, and how many frames per clip you expect to lose.
3. **Turning circle.** Compute the smallest turning radius the clips allow at 1.3 m/s with a maximum turn rate of 0.9 rad/s, and explain why a goal 0.6 m to the side of the character's path cannot be reached by turning toward it.
4. **A better planner.** Sketch a depth-limited search that considers, at each decision, the transitions available in the next two seconds and then the transitions available after each of them, and say how its cost grows with the number of transitions per second.

# Part V. From paper to production tool
