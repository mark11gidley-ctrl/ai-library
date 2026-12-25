# Chapter 8. Learned deformers: predicting expensive deformation from the pose


Chapters 3 to 7 built deformers that range from cheap (LBS) to expensive (Delta Mush with a hundred passes, a cage bind, and beyond them muscle and flesh simulation). Film can afford the expensive ones. A game, a real-time cinematic or an interactive posing session usually cannot. *Advanced 3D Animation* (Chapter 12) described the idea that solves this: run the expensive deformer offline on many poses, and train a small model to predict, from the pose alone, the difference between it and cheap skinning. At runtime, skin with LBS and add the prediction. Unreal Engine's **ML Deformer** framework is built on this idea: its documentation lists a general-purpose Neural Morph Model for skin and muscle, an experimental Nearest Neighbor Model aimed at clothing, and a Vertex Delta Model provided as a reference, trained from a skeletal mesh, an animation of varied poses and a geometry cache (imported from Alembic) holding the target deformation.

This chapter builds a complete learned deformer in NumPy, so that each design decision is visible: what the model predicts, in which coordinate system, through what basis, from which input features, and how good it has to be.

## Four decisions

**1. Predict the residual, not the mesh.** LBS already gets the overall motion right. The model predicts only r = target − LBS, which is small and smooth, and much easier to learn than absolute positions.

**2. Predict it in a frame that travels with the bone.** A crease on the inside of the elbow looks the same whatever the whole arm is doing; in world space it points somewhere different in every pose. The listing rotates each vertex's residual into the frame of its most influential bone before learning, and rotates the prediction back at runtime. Without this, the model must also learn rotation, and it learns it badly.

**3. Predict through a small basis.** Residuals of neighbouring vertices are strongly correlated, so a mesh of thousands of vertices has a residual that lives in a space of a few dozen dimensions. Principal component analysis (PCA, the SVD of the centred training residuals) finds that space. The model outputs k coefficients; the runtime multiplies them by a k × 3n basis.

**4. Choose input features that make the mapping simple.** Joint angles wrap around and Euler angles have singularities, so the listing feeds sines and cosines of the joint angles. Production models usually feed rotation matrices or quaternions per joint, and sometimes only the joints near each region, which helps the model generalise.

## The experiment

The expensive target is Delta Mush (60 sparse smoothing passes) on a three-bone tube, plus a muscle bulge that grows with the first joint's bend, under random poses with two bend axes per joint (up to 100° and 50°). The training set is 400 random poses, the test set 100 different ones. The listing compares LBS alone with two predictors at four basis sizes: a linear regression from features to coefficients, and a one-hidden-layer network with 64 tanh units trained with Adam (*Expert*, Chapter 12, covers the training loop).

```python
"""c08_mldeform.py: a learned deformer. A small network predicts the
difference between cheap LBS and an expensive deformation (Delta Mush plus a
muscle bulge) from the pose, through a PCA basis, as engine ML deformers do."""
import time
import numpy as np
import scipy.sparse as sp
from mcommon import tube, smooth_weights, rot_x

rng = np.random.default_rng(3)
P, F = tube(radius=0.08, length=0.9, rings=31, segs=16)
n = len(P); W = smooth_weights(P, 3, 0.3, width=0.4)
dom = W.argmax(1)


def ry(a):
    c, s = np.cos(a), np.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def bones(q):
    """q = (bend X, bend Y) at joints 1 and 2. Returns 3 skinning matrices."""
    R = np.eye(3); p = np.zeros(3); S = []
    for k in range(3):
        if k > 0:
            R = R @ rot_x(q[2 * k - 2]) @ ry(q[2 * k - 1])
        M = np.eye(4); M[:3, :3] = R; M[:3, 3] = p - R @ [0, 0, 0.3 * k]
        S.append(M); p = p + R @ [0, 0, 0.3]
    return np.stack(S)


def lbs(S):
    ph = np.c_[P, np.ones(n)]
    return np.einsum('vk,kij,vj->vi', W, S[:, :3], ph)


# Expensive target: Delta Mush (60 sparse smoothing passes) plus a bulge on the middle bone.
nb = sp.lil_matrix((n, n))
for a, b, c in F:
    for i, j in ((a, b), (b, c), (c, a)):
        nb[i, j] = 1; nb[j, i] = 1
nb = sp.csr_matrix(nb); nb = sp.diags(1 / np.asarray(nb.sum(1)).ravel()) @ nb
Sm = (0.5 * sp.eye(n) + 0.5 * nb).tocsr()
first = nb.indices[nb.indptr[:-1]]              # one fixed neighbour per vertex


def smooth(X, it=60):
    for _ in range(it):
        X = Sm @ X
    return X


def frames(X):
    N = np.zeros_like(X)
    fn = np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]])
    for k in range(3):
        np.add.at(N, F[:, k], fn)
    N /= np.linalg.norm(N, axis=1, keepdims=True)
    T = X[first] - X; T -= (T * N).sum(1, keepdims=True) * N    # tangent toward a neighbour
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    return np.stack([T, np.cross(N, T), N], 2)


Rs = smooth(P); delta = np.einsum('vji,vj->vi', frames(Rs), P - Rs)


def expensive(q):
    D = lbs(bones(q)); Ds = smooth(D)
    X = Ds + np.einsum('vij,vj->vi', frames(Ds), delta)
    bulge = 0.5 * abs(np.sin(q[0])) * np.exp(-((P[:, 2] - 0.45) / 0.08) ** 2)
    return X + 0.02 * bulge[:, None] * frames(X)[:, :, 2]     # push out along the normal


def residual_local(q, X):
    """GT minus LBS, rotated into each vertex's dominant bone frame (pose-independent)."""
    S = bones(q)
    return np.einsum('vji,vj->vi', S[dom, :3, :3], X - lbs(S))


lim = np.radians([100, 50, 100, 50])
def sample(m):
    return rng.uniform(-lim, lim, size=(m, 4))


def feats(Q):
    return np.c_[np.sin(Q), np.cos(Q), np.sin(Q[:, :1] + Q[:, 2:3])]


Qtr, Qte = sample(400), sample(100)
t0 = time.perf_counter()
Ytr = np.stack([residual_local(q, expensive(q)).ravel() for q in Qtr])
GT_te = [expensive(q) for q in Qte]
t_exp = (time.perf_counter() - t0) / 500 * 1000
mu = Ytr.mean(0); U, s, Vt = np.linalg.svd(Ytr - mu, full_matrices=False)
var = np.cumsum(s ** 2) / np.sum(s ** 2)


def evaluate(pred_fn):
    err = []
    for q, X in zip(Qte, GT_te):
        S = bones(q); r = pred_fn(q).reshape(n, 3)
        Y = lbs(S) + np.einsum('vij,vj->vi', S[dom, :3, :3], r)
        err.append(np.linalg.norm(Y - X, axis=1))
    err = np.array(err) * 1000
    return np.sqrt((err ** 2).mean()), err.max()


def train_mlp(X, Y, hidden=64, epochs=3000, lr=3e-3):
    xm, xs = X.mean(0), X.std(0) + 1e-9; ym, ys = Y.mean(0), Y.std(0) + 1e-9
    Xn, Yn = (X - xm) / xs, (Y - ym) / ys
    p = [rng.normal(0, 1 / np.sqrt(X.shape[1]), (X.shape[1], hidden)), np.zeros(hidden),
         rng.normal(0, 1 / np.sqrt(hidden), (hidden, Y.shape[1])), np.zeros(Y.shape[1])]
    m = [np.zeros_like(a) for a in p]; v = [np.zeros_like(a) for a in p]
    for e in range(1, epochs + 1):                      # full-batch Adam
        h = np.tanh(Xn @ p[0] + p[1]); out = h @ p[2] + p[3]
        g_out = 2 * (out - Yn) / len(Xn)
        g_h = g_out @ p[2].T * (1 - h ** 2)
        grads = [Xn.T @ g_h, g_h.sum(0), h.T @ g_out, g_out.sum(0)]
        for i in range(4):
            m[i] = 0.9 * m[i] + 0.1 * grads[i]; v[i] = 0.999 * v[i] + 0.001 * grads[i] ** 2
            p[i] -= lr * (m[i] / (1 - 0.9 ** e)) / (np.sqrt(v[i] / (1 - 0.999 ** e)) + 1e-8)
    return lambda x: (np.tanh((x - xm) / xs @ p[0] + p[1]) @ p[2] + p[3]) * ys + ym


print(f"{n} vertices; expensive deformation {t_exp:.1f} ms per pose")
rms, mx = evaluate(lambda q: np.zeros(3 * n))
print(f"LBS alone                : RMS {rms:5.2f} mm, worst {mx:5.2f} mm")
for k in (4, 8, 16, 32):
    B = Vt[:k]; C = (Ytr - mu) @ B.T
    A = np.linalg.lstsq(np.c_[feats(Qtr), np.ones(len(Qtr))], C, rcond=None)[0]
    lin = lambda q, A=A, B=B: (np.r_[feats(q[None])[0], 1] @ A) @ B + mu
    mlp = train_mlp(feats(Qtr), C)
    net = lambda q, f=mlp, B=B: f(feats(q[None]))[0] @ B + mu
    r1, m1 = evaluate(lin); r2, m2 = evaluate(net)
    print(f"k={k:2d} ({100 * var[k - 1]:5.1f}% variance): linear RMS {r1:5.2f} worst {m1:5.2f} | "
          f"MLP RMS {r2:5.2f} worst {m2:5.2f} mm")
q = Qte[0]; t0 = time.perf_counter()
for _ in range(200):
    S = bones(q); Y = lbs(S) + np.einsum('vij,vj->vi', S[dom, :3, :3], net(q).reshape(n, 3))
print(f"LBS + MLP(k=32) correction: {(time.perf_counter() - t0) / 200 * 1000:.2f} ms per pose "
      f"(network has {feats(Qtr).shape[1] * 64 + 64 + 64 * 32 + 32} weights + a {32}x{3 * n} basis)")
```
```text
498 vertices; expensive deformation 2.0 ms per pose
LBS alone                : RMS 29.01 mm, worst 105.65 mm
k= 4 ( 83.3% variance): linear RMS 10.88 worst 53.23 | MLP RMS 10.68 worst 51.54 mm
k= 8 ( 98.0% variance): linear RMS  5.61 worst 39.10 | MLP RMS  3.91 worst 30.25 mm
k=16 ( 99.9% variance): linear RMS  5.50 worst 36.87 | MLP RMS  1.19 worst 10.35 mm
k=32 (100.0% variance): linear RMS  5.50 worst 36.19 | MLP RMS  1.13 worst 11.48 mm
LBS + MLP(k=32) correction: 0.28 ms per pose (network has 2720 weights + a 32x1494 basis)
```

LBS alone is 29 mm RMS from the target, with a worst vertex 106 mm off: on this deliberately strong target, the expensive deformer changes the shape a lot. A linear model removes most of the error but stalls at 5.5 mm RMS whatever the basis size, because the residual is not a linear function of the pose features. The network keeps improving with the basis: 3.9 mm at 8 components, 1.2 mm at 16 and 1.1 mm at 32, with the worst vertex near 10 mm. Sixteen components already hold 99.9% of the training variance. The runtime cost is 0.28 ms per pose for the network and basis multiply in NumPy against 2.0 ms for the target in this sparse implementation; in production the target is often a muscle simulation that takes seconds per frame, so the ratio is in the thousands.

## Reading the numbers like a supervisor

- **RMS is not what people see.** The worst vertex, 10 mm, is the number to watch, and where it is: on the silhouette or in a crease is worse than inside a fold. Production teams render turntables of the worst test poses rather than trust a single error.
- **The basis caps the quality.** No network can recover detail the basis discarded. Check the reconstruction error of the basis alone first; if it is not small, the model will not be either.
- **Test on poses that were not in training.** The listing's test poses come from the same random distribution as training, which is the easy case. Real animation has poses outside it, and a network outside its training range can produce wild shapes. Train on a range of motion wider than the animation needs, and clamp or fade the correction for poses far from the training data.
- **Linear is a strong baseline.** If a linear model in a good basis is within tolerance, ship it: it is predictable, tiny and cannot hallucinate.

## Building one for production

1. Generate training poses: a range-of-motion animation plus random poses per joint group, typically thousands.
2. Run the expensive deformer on all of them offline and export the meshes (Alembic is the usual container).
3. Compute residuals in bone-local frames and the PCA basis; check the basis error.
4. Train, then validate on held-out animation, not only held-out random poses.
5. Ship the network weights, the basis and the mean residual; at runtime skin, predict and add, usually on the GPU.

Chapter 16 builds the simplest form of this pipeline, a pose-space corrective baker, as a Blender extension.

## Exercises

1. **Why local frames?** A vertex on the elbow crease has residual (0, 0, −5 mm) in its bone's frame in every pose with the same bend. What does that residual look like in world space when the whole arm is raised 90° at the shoulder? What would a world-space model have to learn?
2. **Basis size.** From the listing's output, what is the smallest k you would ship if the requirement were "RMS under 2 mm and worst vertex under 15 mm"? Justify it.
3. **Linear plateau.** Explain why the linear model's error stops falling after k = 8 while the network's keeps falling.
4. **Out of range.** Propose a simple runtime safeguard that keeps the correction from misbehaving when a pose is far outside the training poses, using only quantities the runtime already has.

# Part III. Simulation for characters
