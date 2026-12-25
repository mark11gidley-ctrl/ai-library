# Chapter 13. Time alignment: dynamic time warping for animators


Two takes of the same action are never performed at the same speed. One actor reaches slowly and returns fast; the next does the opposite. To compare them, blend them, average them, pick the best one against a reference, or transfer the timing of one onto the other, you first need to know which frame of one take corresponds to which frame of the other. **Dynamic time warping** (DTW) answers that. It was developed for speech recognition, where the same word is spoken at different speeds (Sakoe and Chiba's 1978 paper in the *IEEE Transactions on Acoustics, Speech, and Signal Processing* is the classic reference), and Bruderlin and Williams brought it to motion in 1995. Kovar and Gleicher's **registration curves** (Symposium on Computer Animation 2003) built on the same idea to blend many motions automatically, capturing how their timing, coordinate frames and constraints relate.

## The algorithm

Given take A with n frames and take B with m frames, build the cost of matching every frame of A with every frame of B, for example the distance between poses. DTW finds the monotone path from (0, 0) to (n−1, m−1) through that cost matrix with the smallest total cost, moving at each step right, down or diagonally. Dynamic programming fills a table of best costs:

$$
D(i, j) = c(i, j) + \min\{D(i-1, j),\; D(i, j-1),\; D(i-1, j-1)\}
$$


and the path is recovered by walking back from the corner along the cheapest predecessors. The cost is O(nm) time and memory. A **Sakoe–Chiba band** restricts the path to cells within a fixed distance of the diagonal, which cuts the work and stops the alignment from making absurd jumps, at the risk of excluding the true path if the band is too narrow.

The path gives, for each frame of A, the matching frames of B: a time map, like the one in Chapter 12, found automatically.

## Aligning two takes

The listing builds a reach-and-return with a small secondary wobble. Take A is 60 frames with even timing. Take B is 75 frames, slow out and fast back (its phase follows u^1.6), with a little sensor noise. Because the listing generated B from a known timing curve, it can measure how close the DTW time map comes to the truth. It runs DTW without a band and with bands of 20 and 8 frames, then blends the two takes twice: once after stretching B uniformly to 60 frames, once after aligning it with DTW.

```python
"""c13_dtw.py: dynamic time warping. Align two takes of the same reach that
were performed at different speeds, recover the time map, and blend them."""
import numpy as np

rng = np.random.default_rng(2)
fps = 30


def reach(T, timing):
    """Wrist (x, z) path of a reach and return, sampled through a timing curve."""
    u = timing(np.linspace(0, 1, T))
    s = np.sin(np.pi * u)                         # out and back
    return np.c_[0.2 + 0.4 * s, 1.0 + 0.25 * s ** 2 + 0.05 * np.sin(6 * np.pi * u)]


A = reach(60, lambda u: u)                                   # 2 s, even timing
true_map = lambda u: u ** 1.6                                # take B: slow start, fast finish
B = reach(75, true_map) + rng.normal(0, 0.003, (75, 2))      # 2.5 s, a little noise


def dtw(A, B, band=None):
    n, m = len(A), len(B)
    D = np.full((n + 1, m + 1), np.inf); D[0, 0] = 0
    cost = np.linalg.norm(A[:, None] - B[None], axis=2)
    cells = 0
    for i in range(1, n + 1):
        lo, hi = 1, m
        if band is not None:                     # Sakoe-Chiba band around the diagonal
            c = i * m / n; lo, hi = max(1, int(c - band)), min(m, int(c + band))
        for j in range(lo, hi + 1):
            D[i, j] = cost[i - 1, j - 1] + min(D[i - 1, j], D[i, j - 1], D[i - 1, j - 1])
            cells += 1
    i, j, path = n, m, []
    while i > 0 and j > 0:                       # walk back along the cheapest route
        path.append((i - 1, j - 1))
        k = np.argmin([D[i - 1, j - 1], D[i - 1, j], D[i, j - 1]])
        i, j = (i - 1, j - 1) if k == 0 else (i - 1, j) if k == 1 else (i, j - 1)
    return D[n, m], path[::-1], cells


for band in (None, 20, 8):
    dist, path, cells = dtw(A, B, band)
    # For each frame of A, the matching time in B (average of matched frames).
    match = np.array([np.mean([j for i, j in path if i == k]) for k in range(len(A))])
    u_a = np.arange(len(A)) / (len(A) - 1)
    # Ground truth: the B frame whose timing phase equals A's phase.
    truth = np.array([np.argmin(np.abs(true_map(np.linspace(0, 1, 75)) - ua)) for ua in u_a])
    err = np.abs(match - truth)
    label = "no band" if band is None else f"band {band}"
    print(f"{label:8s}: cost {dist:6.3f}, {cells:5d} cells filled, time map error mean "
          f"{err.mean():.2f} frames, worst {err.max():.1f}")

_, path, _ = dtw(A, B, 20)
match = np.array([np.mean([j for i, j in path if i == k]) for k in range(len(A))])
Bw = np.stack([np.interp(match, np.arange(75), B[:, c]) for c in range(2)], 1)   # B in A's time
naive = 0.5 * (A + np.stack([np.interp(np.linspace(0, 74, 60), np.arange(75), B[:, c])
                             for c in range(2)], 1))
aligned = 0.5 * (A + Bw)
peak = lambda X: X[:, 0].max()
print(f"peak reach: take A {peak(A):.3f} m, take B {peak(B):.3f} m, "
      f"blend after uniform stretch {peak(naive):.3f} m, blend after DTW {peak(aligned):.3f} m")
```
```text
no band : cost  0.497,  4500 cells filled, time map error mean 0.24 frames, worst 1.5
band 20 : cost  0.497,  2124 cells filled, time map error mean 0.24 frames, worst 1.5
band 8  : cost  2.528,   962 cells filled, time map error mean 2.07 frames, worst 5.0
peak reach: take A 0.600 m, take B 0.600 m, blend after uniform stretch 0.589 m, blend after DTW 0.599 m
```

Without a band, DTW recovers the time map to within 0.24 frames on average and 1.5 frames at worst, filling all 4,500 cells. A 20-frame band gives the identical answer with 2,124 cells, less than half the work. An 8-frame band is too narrow: B's timing drifts more than 8 frames from the diagonal, the true path is excluded, and the cost jumps from 0.50 to 2.53 with a mean error of 2 frames. The band is a safety rail, not a free speed-up; choose it from how different the takes can plausibly be.

The blend shows why alignment matters. Both takes reach 0.600 m. Blending after a uniform stretch averages poses that are not at the same moment of the action, and the averaged reach peaks at only 0.589 m: the peak of one take is averaged with a not-yet-peak of the other. Blending after DTW keeps the peak at 0.599 m. In animation terms, unaligned blending softens every accent; aligned blending keeps them.

## Uses

- **Take selection.** Rank takes by DTW cost against a reference performance or a previs animation. A low cost means "the same action, whatever its timing".
- **Timing transfer.** Take the time map from a reference and apply it to a captured take, so the capture hits the reference's beats. Smooth the map (a monotone fit, as in Chapter 12) before using it; raw DTW paths are staircases.
- **Blending and averaging.** Align all takes to one reference before blending, as registration curves do; blend in the aligned time, then warp the result back to the timing you want.
- **Comparing a student's animation with a reference** for feedback, or an animation before and after a retarget, to see where timing changed.

## Pitfalls

- **Features decide the answer.** Matching on world positions makes DTW sensitive to where the character stands; match on root-relative positions, joint angles or velocities, scaled so no feature dominates.
- **DTW can match one frame of A to many of B** (a horizontal or vertical run in the path). In motion, that is a hold. If a take has a hold the other does not, DTW will put it there; check that is what you want.
- **Cost grows with n·m.** For long takes, align on a downsampled version first, then refine within a band around the coarse path.

## Exercises

1. **Monotone by construction.** Explain why the DTW path can never map a later frame of A to an earlier frame of B than a previous frame of A was mapped to.
2. **Band width.** Take B's timing is u^1.6 against A's u. Estimate the largest frame offset between the diagonal and the true path for n = 60 and m = 75, and say whether a 20-frame band is enough.
3. **Uniform stretch.** Why does blending after a uniform stretch lower the peak reach rather than raise it?
4. **Smoothing the map.** The raw DTW path is a staircase. Describe how to turn it into a smooth, monotone time map suitable for retiming a take, using a method from Chapter 12.
