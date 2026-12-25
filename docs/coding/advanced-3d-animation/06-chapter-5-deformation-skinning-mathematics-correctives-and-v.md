# Chapter 5. Deformation: skinning mathematics, correctives and volume


Animators judge a rig by how the mesh looks in extreme poses, and most deformation problems come from the skinning method itself, not from bad weights. This chapter explains the two skinning methods every package and engine offers, measures where each fails, and covers the tools studios layer on top: pose-space correctives, smoothing deformers, muscles and machine-learned deformers.

## Linear blend skinning

Linear blend skinning (LBS), also called smooth skinning, is the default in Blender, Maya and every game engine. Each vertex v has weights wᵢ for a few bones, each bone has a transform Mᵢ from rest pose to current pose, and the deformed vertex is the weighted average of where each bone would put it:

v′ = Σ wᵢ · Mᵢ · v

It is fast, simple and runs on any GPU. Its flaw is that averaging positions is not the same as averaging rotations. When two bones rotate apart, the average of the two positions lies inside the arc, closer to the joint centre. Twist the bones 180 degrees apart and a vertex weighted 50/50 lands on the axis: the candy-wrapper collapse. Bend them and the elbow thins.

## Dual quaternion skinning

Dual quaternion skinning (DQS), published by Ladislav Kavan and colleagues in 2007 and 2008, blends the bone transforms instead of the positions. Each rigid transform (rotation plus translation) is written as a **dual quaternion**; the weighted sum is normalised, which gives a valid rigid transform that rotates rather than shrinks; then that one transform is applied to the vertex. In Blender it is the Armature modifier’s **Preserve Volume** option; in Maya it is the skin cluster’s Dual Quaternion method. Game engines mostly skin with LBS, and DQS there often needs a custom shader, a plugin or engine changes.

The listing compares both on a tube of radius 5 cm with a vertex weighted 50/50 at the joint.

```python
# skinning.py
def lbs(v, bones, weights):
    # blend the transformed positions: sum_i w_i (R_i v + t_i)
    return sum(w * (qrot(q, v) + t) for (q, t), w in zip(bones, weights))

def dqs(v, bones, weights):
    # blend dual quaternions, normalise, then apply
    real = np.zeros(4); dual = np.zeros(4)
    q0 = bones[0][0]
    for (q, t), w in zip(bones, weights):
        if np.dot(q, q0) < 0: q = -q                 # keep all in one hemisphere
        d = 0.5 * qmul(np.array([0, *t]), q)
        real += w * q; dual += w * d
    n = np.linalg.norm(real); real /= n; dual /= n
    t = 2 * qmul(dual, qconj(real))[1:]
    return qrot(real, v) + t

r = 0.05
for twist in (0, 45, 90, 135, 170):
    bones = [bone_transform(quat([0, 1, 0], 0), [0, 1, 0]),
             bone_transform(quat([0, 1, 0], twist), [0, 1, 0])]
    v = np.array([r, 1.0, 0.0])
    a = lbs(v, bones, [0.5, 0.5]); b = dqs(v, bones, [0.5, 0.5])
    print(twist, np.hypot(a[0], a[2]), np.hypot(b[0], b[2]))
```

Output (run):

```text
twist   LBS radius  DQS radius   (rest radius 5.0 cm, vertex at the joint)
    0       5.00 cm      5.00 cm
   45       4.62 cm      5.00 cm
   90       3.54 cm      5.00 cm
  135       1.91 cm      5.00 cm
  170       0.44 cm      5.00 cm

90 degree bend, distance of the joint's surface from the joint centre:
  outside  LBS  3.54 cm   DQS  5.00 cm
  inside   LBS  3.54 cm   DQS  5.00 cm
```

With LBS the radius at the joint shrinks by cos(θ/2): to 71 percent at 90 degrees of twist and almost nothing at 170. DQS keeps the full 5 cm. The bend shows the same pattern: LBS pulls the joint’s surface in to 3.54 cm from the centre, DQS keeps it at 5 cm.

DQS is not free of faults. Because it preserves the distance from the joint, the inside of a sharp bend bulges outward where flesh should compress, and it handles scale poorly, so stretchy rigs need care. Many studios therefore **blend** the two per vertex: DQS on twisting areas such as forearms and the upper arm, LBS where bulging would show, using a weight map to mix (Maya supports this directly; in Blender you can split the mesh deformation with two Armature modifiers and a vertex group). Engines vary in support, so check before relying on DQS for a game.

## Pose-space correctives

Whatever the skinning method, extreme poses need sculpted fixes. The first book introduced corrective shape keys driven by one bone angle, and *Advanced Blender for Game Developers* (chapter 12) builds them for a game character. The production version is **pose-space deformation** (PSD), from J. P. Lewis, Matt Cordner and Nickson Fong’s 2000 paper of that name: the rigger sculpts fixes at several sample poses, and the rig interpolates between them for any pose in between, across several joints at once.

The interpolation is usually done with **radial basis functions** (RBF): each sample pose contributes according to its distance from the current pose, and the contributions are solved so that each sample gets exactly the weights the rigger chose. The listing drives two correctives, an elbow fix and a forearm twist fix, from a two-dimensional pose: elbow bend and forearm twist.

```python
# rbf_corrective.py
import numpy as np

# Pose = (elbow bend, forearm twist), degrees. Weights chosen at each sculpted pose.
samples = [((0,   0),    (0.0, 0.0)),
           ((90,  0),    (0.5, 0.0)),
           ((140, 0),    (1.0, 0.0)),
           ((0,   90),   (0.0, 1.0)),
           ((140, 90),   (1.0, 0.6))]   # both at once needs less twist fix

P = np.array([p for p, _ in samples], float)
Y = np.array([w for _, w in samples], float)
scale = np.array([140.0, 90.0])          # normalise each axis to about 0..1
Pn = P / scale

def kernel(d, eps=1.5):
    return np.exp(-(eps * d) ** 2)        # Gaussian radial basis

D = np.linalg.norm(Pn[:, None, :] - Pn[None, :, :], axis=2)
W = np.linalg.solve(kernel(D), Y)

def weights(pose):
    d = np.linalg.norm(Pn - np.asarray(pose, float) / scale, axis=1)
    return np.clip(kernel(d) @ W, 0.0, 1.0)
```

Output (run):

```text
elbow  twist   elbow_fix  twist_fix
    0      0       0.00       0.00
   45      0       0.09       0.00
   90      0       0.50       0.00
  120      0       0.84       0.00
  140      0       1.00       0.00
    0     45       0.00       0.52
  140     45       1.00       0.31
   70     45       0.40       0.43
  140     90       1.00       0.60
```

Every sculpted pose gets exactly its weights back, and poses in between get smooth blends. Two things to notice. At 45 degrees of bend the elbow fix is only 0.09, not the 0.25 a straight line would give, because a Gaussian RBF eases in from the rest pose. If the elbow needs fixing earlier, add a sample at 45 degrees rather than fighting the kernel. And the combined pose (140, 90) uses only 0.6 of the twist fix, which is the point of solving in more than one dimension: the fix for two joints at once is not the sum of the two fixes.

Practical rules for correctives:

1. **Normalise the pose axes**, as `scale` does above. Without it, an axis measured in degrees swamps one measured in fractions.
2. **Sculpt in pose space.** Blender’s Corrective Smooth and the “sculpt on the posed mesh, then convert back to rest” workflow (Blender stores shape keys before the Armature modifier, so the tool must invert the skinning) matter here; Maya’s pose editor and Blender add-ons for correctives handle the inversion for you.
3. **Keep the count low.** Each corrective costs memory and blend-shape evaluation in a game. Fix the worst poses first: shoulders raised, elbows and knees fully bent, wrists bent back, the hip in a deep squat.

## Smoothing and collision deformers

- **Delta Mush** (Maya; Blender’s **Corrective Smooth** modifier is the same idea) smooths the deformed mesh, then adds back the rest pose’s fine detail. It hides weight-painting noise and LBS pinching with very little work, and is now standard on film characters. For games it must be baked into weights or correctives, because engines do not run it.
- **Collision and contact**: fingers pressing a cheek, a belly against a table. Blender’s Shrinkwrap and Maya’s tension and collision deformers handle simple cases; film work often adds simulation.

## Muscles, fat and skin

Feature films and high-end games layer simulated anatomy under the skin: muscles that bulge and slide, fat that jiggles, and skin that slides over them. Ziva VFX (acquired by Unity in 2022) popularised finite-element muscle and fat simulation; many studios have in-house systems. For most productions the cheaper path is a **jiggle** layer (Chapter 7’s springs applied to helper bones in the belly, chest and thighs) plus correctives for the extremes.

## Machine-learned deformers

A newer approach trains a neural network to reproduce a slow, high-quality deformation (simulated muscles or a dense corrective set) from the skeleton’s pose, so the result can run in real time. Maya’s ML Deformer and Unreal Engine’s ML Deformer framework both follow this pattern: you generate many training poses offline, run the expensive deformer on each, and the network learns the difference from plain skinning. Chapter 12 covers how these are trained and where they fit.

## Testing deformation

Build a **range-of-motion** (ROM) animation for every character: each joint through its full range, then common combinations (arm raised and twisted, squat with a torso twist, a fist with the wrist bent back). Play it after every change to weights, correctives or the skinning method. A scripted check helps too: measure the volume of the mesh, or of a body part, at each ROM frame and flag frames where it drops by more than a few percent.

## Exercises

1. **Half and half.** Using the LBS formula, at what twist angle does a 50/50 vertex lose a quarter of its radius? Check your answer with `skinning.py`.
2. **Earlier fix.** Add a sample at (45, 0) with elbow fix 0.25 to `rbf_corrective.py`. What does the elbow fix become at 30 and 60 degrees?
3. **Blend map.** For a game character with LBS-only skinning in the engine, list the areas where you would add twist bones and where you would add correctives, and explain the choice for each.
