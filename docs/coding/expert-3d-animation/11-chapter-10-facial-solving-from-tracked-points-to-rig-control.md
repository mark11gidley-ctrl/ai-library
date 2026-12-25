# Chapter 10. Facial solving: from tracked points to rig controls


The second book (Chapter 6) built FACS-based facial rigs and described the capture pipeline in outline: a head-mounted camera tracks the face, a **solver** turns the tracking into rig control values, and animators polish the result. This chapter opens the solver. It is the step where most of the quality of facial capture is won or lost, and its failures (jittering lips, eyes that never quite close, a jaw that opens when the actor only stretched their mouth) are the ones animators spend weeks fixing by hand.

## The problem in one line

A linear blendshape face moves each tracked point by a weighted sum of shape offsets: **y = B w**, where y holds the tracked offsets of every landmark from the neutral face, each column of B is one shape’s offsets for those landmarks, and w holds the shape weights. The solver’s job is the inverse: given y from the camera, find w. Real systems also solve head motion first (to remove it before solving the face), use more expressive rig models than plain blendshapes, and increasingly use machine learning, but the linear problem contains every difficulty that matters.

## Four solvers compared

The listing builds a synthetic face with 60 tracked landmarks and 12 shapes. Two pairs of shapes are deliberately nearly dependent, as they are on real faces: **mouthStretch** moves the landmarks almost exactly as **jawOpen** does, and **funnel** almost exactly as **pucker**. An actor’s true weights over 120 frames are turned into landmark positions with 0.7 mm of tracking noise, and four solvers try to recover the weights.

1. **Least squares**: minimise |Bw − y|² with no limits.
2. **Bounded**: the same, with every weight kept between 0 and 1, solved by projected gradient descent.
3. **Regularised**: adds a small penalty on the size of the weights, which prefers simple explanations.
4. **Temporal**: adds a penalty on change from the previous frame’s weights, which suppresses jitter without a separate filter.

```python
# c10_face_solve.py (the bounded solver)
def solve_bounded(y, prev=None, reg=0.0, smooth=0.0, iters=300):
    """min |Bw - y|^2 + reg |w|^2 + smooth |w - prev|^2, with 0 <= w <= 1,
    by projected gradient descent with a safe fixed step."""
    H = B.T @ B + np.diag(np.broadcast_to(reg, K)) + smooth * np.eye(K)
    g0 = B.T @ y + (smooth * prev if prev is not None else 0)
    step = 1.0 / np.linalg.eigvalsh(H).max()
    w = np.clip(prev if prev is not None else np.full(K, 0.5), 0, 1)
    for _ in range(iters):
        w = np.clip(w - step * (H @ w - g0), 0, 1)
    return w
```

Output (run):

```text
condition number of the shape basis: 43
jitter of the true weights: 0.0069
solver                             weight RMS  outside 0-1  jitter    landmark RMS
least squares                       0.151      13.0 %    0.1964       0.68 mm
bounded 0..1                        0.127       0.0 %    0.0462       0.69 mm
bounded + regularised               0.131       0.0 %    0.0370       0.69 mm
bounded + regularised + temporal    0.125       0.0 %    0.0228       0.69 mm
... + per-shape priors              0.096       0.0 %    0.0216       0.70 mm

RMS error per shape (temporal, then with priors):
  jawOpen       0.216   0.155
  mouthStretch  0.222   0.171
  pucker        0.205   0.159
  funnel        0.216   0.172
  smile_L       0.017   0.017
```

Read the last column first. Every solver fits the landmarks equally well, about 0.7 mm, which is the tracking noise. **Fitting the points says almost nothing about whether the weights are right.** That is the central fact of facial solving, and it is why a solve can look fine as dots on the video and wrong as a face.

Plain least squares is the worst on every other measure: 13% of its weights fall outside 0 to 1 (a negative smile is not a thing a rig can show sensibly), and its jitter is about 28 times that of the true weights. The bounds remove the impossible values and cut jitter by three quarters, because the solver can no longer cancel a large positive weight against a large negative one. The temporal term halves jitter again. Each step makes the curves more animatable.

None of them fixes the large weight errors, and the per-shape breakdown shows why. The smile is recovered to within 0.017 on every frame; the two dependent pairs are wrong by around 0.2 whatever the solver does, because the landmarks genuinely cannot tell jawOpen from mouthStretch. A per-shape prior (penalising the two secondary shapes more, which encodes the knowledge that actors open their jaws far more often than they stretch their mouths without opening them) improves them, at a small cost in fit, but cannot recover information the camera did not capture.

## What actually fixes ambiguity

- **Better shapes.** Shapes that move the tracked points in nearly the same way are a rig design problem. FACS-based rigs keep each shape anatomically distinct and use **combination shapes** (corrective shapes triggered by pairs of weights) for the interactions, so the solver sees a well-conditioned basis. A condition number (here 43) is a quick health check of any shape set against any landmark set.
- **Better observations.** Add landmarks where the ambiguous shapes differ: inner-lip contours, the corners of the mouth in depth, the chin. Depth cameras and multi-view head rigs separate jaw rotation from lip stretch far better than a single 2D view.
- **Better priors.** Per-shape penalties, mutually exclusive pairs (a full blink and a wide eye), and learned priors from many solved performances.
- **Actor-specific calibration.** Capture a **range-of-motion** session (the actor performs each FACS action in isolation) and build or fit the actor’s own shapes, so the basis matches the face being tracked.

## Retargeting to a different face

Usually the actor’s face and the character’s face differ: a human actor drives a creature, or an adult drives a stylised child. Weights can be transferred directly only if both rigs share the same shape definitions. Production pipelines therefore solve onto an **actor rig** first, which matches the performer, and transfer to the **character rig** by shape name, with per-shape gains and curves that an animator tunes (a creature’s smile may need to start later and go further). Unreal Engine’s MetaHuman Animator, for example, solves performances captured with an iPhone or Android phone, a calibrated stereo head-mounted camera pair or, for real-time tracking, an ordinary webcam onto a MetaHuman rig, and from there the performance can drive other characters through the shared control set.

## Machine-learned solvers

Modern pipelines increasingly train networks to map images directly to rig controls, skipping explicit landmarks. They are trained on large sets of solved, animator-approved frames, so they learn the studio’s priors and the actor’s face together. The lessons above still apply: they fail where their training data was thin (extreme expressions, unusual lighting, occlusion by a hand or a cup), and the fit-versus-correctness gap means they need to be judged on the character, by animators, not by image error.

## The animator’s part

However good the solver, the result is raw material. The professional workflow keeps the solve on a separate layer, adds animator layers on top for intent (an eyebrow raise the performance implied but the solve missed), and fixes the classic problems in this order: eye closures and eye direction (audiences look at the eyes first), lip contact on b, m and p sounds, jaw timing, then everything else. Lip contacts are the second book’s lip-sync rules applied as corrections: if the audio says “m” and the lips do not meet, the solve is wrong, whatever the landmark error.

## Exercises

1. **Condition and noise.** Rerun the listing with the dependent shapes mixed at 0.85 instead of 0.95. What happens to the condition number and to the weight errors of jawOpen and mouthStretch?
2. **One more landmark set.** Add 20 landmarks on which mouthStretch moves the points sideways and jawOpen does not move them at all. Report the condition number and the per-shape errors.
3. **Exclusive pair.** Add a penalty that discourages blink_L and a new eyeWide_L from both being above 0.3 at the same time. Write the penalty and explain why it is not a simple quadratic term like the others.
