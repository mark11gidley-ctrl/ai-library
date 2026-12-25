# Chapter 4. Learning a rig from animation: skinning decomposition


Some of the best-looking deformation in a production has no rig behind it at all: a cloth simulation, a muscle and fat simulation, a sculpted blend-shape sequence, a scanned performance. Film can play these back as vertex caches. A game usually cannot, because a vertex cache for a 20,000-vertex character costs 60,000 numbers per frame, and engines are built to play skeletons. **Skinning decomposition** bridges the gap. Given any mesh animation, it finds a small set of bones, their transforms on every frame and a set of skin weights, such that linear blend skinning (LBS) reproduces the animation as closely as possible. The output is an ordinary skinned mesh that any engine can play.

The method this chapter builds is Le and Deng's **Smooth Skinning Decomposition with Rigid Bones** (SSDR, SIGGRAPH Asia 2012), the basis of several production tools, including Dem Bones, an open-source (BSD 3-Clause) library from Electronic Arts' SEED team written by the paper's first author. It recovers bones that are rigid (rotation plus translation, no scale or shear, so they behave like a real skeleton) and weights that are sparse and convex (non-negative, summing to one, few influences per vertex), which is what an engine expects.

## The problem

The input is a rest mesh with vertices pᵢ and its positions vᵢᵗ on frames t = 1…T. The unknowns are K bone transforms (Rₖᵗ, tₖᵗ) per frame and weights wᵢₖ. We want

$$
\min \sum_{t}\sum_{i} \Big\| v_i^{t} - \sum_{k} w_{ik}\,(R_k^{t} p_i + t_k^{t}) \Big\|^2
\quad\text{s.t. } w_{ik} \ge 0,\; \sum_k w_{ik} = 1,\; |\{k : w_{ik} > 0\}| \le 4,\; R_k^{t} \text{ a rotation}
$$


That is a hard, non-convex problem as a whole, but it splits into two easy ones, so SSDR alternates between them.

**Weights with bones fixed.** For one vertex, the unknowns are its K weights, and the residual is linear in them: stack the K candidate positions Rₖᵗpᵢ + tₖᵗ over all frames as the columns of a 3T × K matrix. Non-negative least squares (NNLS) handles w ≥ 0; a heavily weighted extra row handles the sum. If more than four weights come out non-zero, keep the four largest and solve again. Each vertex is independent, so this step is embarrassingly parallel.

**Bones with weights fixed.** For one bone on one frame, hold all other bones fixed and subtract their contribution from each vertex. What remains is a weighted rigid fitting problem: find the rotation and translation that best map the rest points to the residual targets, with each point weighted by its skin weight. The solution is the classic **Kabsch** (orthogonal Procrustes) method: centre both point sets, take the SVD of their cross-covariance, and the rotation is VUᵀ with a sign fix that rules out reflections. Appendix B gives the weighted version used here.

**Initialisation.** Alternation finds a local minimum, so where it starts matters. The listing clusters vertices by their whole trajectories with a few rounds of k-means (vertices that move together belong to the same bone), fits one rigid transform per cluster and frame, and starts with every vertex fully weighted to its cluster.

## A test the method has to work for

The test animation is a three-bone tube bending through 40 frames, with one addition that LBS cannot represent: a muscle bulge on the middle bone that swells as it bends, up to 60% wider. A perfect three-bone decomposition is impossible, so the question is what extra bones buy.

```python
"""c04_ssdr.py: skinning decomposition. Fit bones and weights to a mesh
animation that has no skeleton (here: a bending tube with a muscle bulge)."""
import numpy as np
from scipy.optimize import nnls
from mcommon import tube, chain_fk, lbs, smooth_weights

rng = np.random.default_rng(7)
P, Fc = tube(radius=0.08, length=0.9, rings=25, segs=12)
NV, T = len(P), 40
W0 = smooth_weights(P, 3, 0.3)

# Ground truth: 3-bone LBS plus a bulge on the middle bone that grows with the bend.
frames = []
for t in range(T):
    ang = np.radians([25 * np.sin(0.2 * t), 70 * max(0, np.sin(0.15 * t)), 30 * np.sin(0.27 * t + 1)])
    world, rest = chain_fk(ang, 0.3)
    bulge = 1 + 0.6 * (ang[1] / np.radians(70)) * np.exp(-((P[:, 2] - 0.45) / 0.07) ** 2)
    Q = P.copy(); Q[:, :2] *= bulge[:, None]
    frames.append(lbs(Q, W0, world, rest))
X = np.stack(frames)                               # T x NV x 3


def kabsch(Pw, Qw):
    U, _, Vt = np.linalg.svd(Qw.T @ Pw)
    D = np.diag([1, 1, np.sign(np.linalg.det(U @ Vt))])
    return U @ D @ Vt


def fit(K, iters=12, max_inf=4):
    # Initialise: cluster vertices by their trajectories (a few k-means steps).
    traj = X.transpose(1, 0, 2).reshape(NV, -1)
    C = traj[rng.choice(NV, K, replace=False)]
    for _ in range(20):
        lab = ((traj[:, None] - C[None]) ** 2).sum(-1).argmin(1)
        C = np.stack([traj[lab == k].mean(0) if np.any(lab == k) else C[k] for k in range(K)])
    W = np.eye(K)[lab]
    R = np.tile(np.eye(3), (T, K, 1, 1)); t = np.zeros((T, K, 3))
    hist = []
    for it in range(iters):
        # Bone update: weighted Procrustes for each bone, others held fixed.
        for f in range(T):
            for k in range(K):
                w = W[:, k]
                if w.sum() < 1e-6: continue
                others = sum(W[:, j:j + 1] * (P @ R[f, j].T + t[f, j]) for j in range(K) if j != k)
                q = X[f] - others
                ps = (w[:, None] ** 2 * P).sum(0) / (w ** 2).sum()
                qs = (w[:, None] * q).sum(0) / (w ** 2).sum()
                R[f, k] = kabsch(w[:, None] * (P - ps), q - w[:, None] * qs)
                t[f, k] = qs - R[f, k] @ ps
        # Weight update: non-negative least squares per vertex, sum-to-one as a stiff row.
        for i in range(NV):
            A = np.stack([(R[:, k] @ P[i]) + t[:, k] for k in range(K)], -1).reshape(-1, K)
            b = X[:, i].reshape(-1)
            A2 = np.vstack([A, 1000 * np.ones(K)]); b2 = np.r_[b, 1000]
            w, _ = nnls(A2, b2)
            if (w > 0).sum() > max_inf:            # keep the largest influences, refit
                keep = np.argsort(w)[-max_inf:]
                w = np.zeros(K); w[keep], _ = nnls(A2[:, keep], b2)
            W[i] = w / w.sum()
        Y = np.einsum('vk,fkvj->fvj', W, np.einsum('fkij,vj->fkvi', R, P) + t[:, :, None])
        hist.append(np.sqrt(((Y - X) ** 2).sum(-1).mean()) * 1000)
    return hist, W


print(f"mesh: {NV} vertices, {T} frames; storing every vertex costs {NV * 3 * T} floats")
for K in (3, 6, 10):
    hist, W = fit(K)
    print(f"K={K:2d}: RMS error mm by iteration " + " ".join(f"{h:.2f}" for h in hist[::3])
          + f" -> {hist[-1]:.2f}; storage {K * 12 * T + NV * 8} floats "
          f"(max {int((W > 1e-6).sum(1).max())} influences per vertex)")
```
```text
mesh: 302 vertices, 40 frames; storing every vertex costs 36240 floats
K= 3: RMS error mm by iteration 7.23 6.25 6.16 6.13 -> 6.12; storage 3856 floats (max 3 influences per vertex)
K= 6: RMS error mm by iteration 6.49 2.83 0.80 0.53 -> 0.44; storage 5296 floats (max 4 influences per vertex)
K=10: RMS error mm by iteration 4.50 1.63 1.10 1.04 -> 1.03; storage 7216 floats (max 4 influences per vertex)
```

With three bones the error stops at 6.1 mm RMS: the skeleton is recovered, but the bulge is not, because three rigid bones cannot make a cross-section grow. With six bones the error falls to 0.44 mm. The decomposition has invented bones whose only job is the bulge: bones that slide outward as the elbow bends, with weights concentrated on the muscle. Nobody told it where the muscle was. Storage falls from 36,240 numbers for the raw cache to 5,296 (ten 3 × 4 matrices per frame plus four weight/index pairs per vertex), and the saving grows with the length of the animation, because the per-frame cost is per bone, not per vertex.

With ten bones the result is *worse* than with six: 1.03 mm. More bones can never make the best possible fit worse, so this is not the method's limit; it is the alternation stopping in a poorer local minimum from a worse start. In practice you run the decomposition from several initialisations and keep the best, or grow the bone count gradually, splitting the bone with the largest error, as the SSDR paper does. Exercise 2 asks you to try it.

## Where it is used

- **Simulation to game.** Bake cloth, flesh or hair simulation into a few dozen extra bones so an engine plays it with ordinary skinning. Skirts, capes, long coats and jiggle on large creatures are common cases.
- **Blend shapes to bones.** Facial animation from a blend-shape rig can be decomposed into face bones for platforms with a tight morph-target budget.
- **Rigging from scans.** A captured performance (a 4D scan) can be decomposed into a first-pass rig and weights for a technical artist to clean up.

Three cautions apply. The bones are not anatomical: they move only where the data moved, and they cannot be posed beyond the training animation. The decomposition fits only the frames it saw, so include extreme poses. And because the bones are rigid and the weights convex, sharp folds in cloth will be smoothed; for that, keep more bones near the folds or pair the decomposition with a learned corrective (Chapter 8).

## In production

- Fix the bone count from the engine budget, then measure the error, not the other way round.
- Decompose against a hierarchy if the engine needs one: give each helper bone a parent in the real skeleton and solve for its local transform.
- Measure error where it shows: silhouette and contact regions matter more than the RMS over the whole mesh.

## Exercises

1. **Why rigid?** If bone transforms were allowed to be any affine map (12 numbers instead of 6), the fit would be better. Give two reasons why game pipelines still prefer rigid bones.
2. **Restarts.** Modify `fit` to run five different random seeds for K = 10 and keep the lowest final error. What do you expect the best error to be compared with K = 6, and why?
3. **The sum-to-one row.** The listing enforces Σw = 1 with a row weighted by 1,000. What goes wrong if that weight is 1? What goes wrong if it is 10⁹?
4. **Storage.** A 20,000-vertex cape is simulated for 3,000 frames. Compare the storage of a full vertex cache (floats) with a decomposition into 40 bones with four influences per vertex.
