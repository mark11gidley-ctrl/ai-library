# Chapter 12. Learning motion: training small models yourself


The second book surveyed machine learning for animation: phase-functioned networks, learned motion matching, DeepMimic, motion diffusion. Reading about these models is not the same as understanding why they are built the way they are. This chapter trains small motion models from scratch in about a hundred lines of NumPy and reproduces, at toy scale, the two lessons that shaped the field: motion lives in a small space, and a model that predicts each frame from the last one drifts unless something keeps it in time.

## The data

The listing generates walk takes at speeds between 0.6 and 1.8 m/s, each 20 seconds long at 30 fps, with capture noise. A pose is six numbers: thigh and knee angles for both legs, a hip bob and a forward lean. Cadence (steps per second) rises with speed, as it does in people. Takes between 1.15 and 1.35 m/s are left out of training, and the test take walks at 1.25 m/s, a speed the models have never seen. That split, by condition rather than by random frames, is the rule from Chapter 11: it tests whether a model generalises rather than whether it remembers.

## Motion lives in a small space

The first part of the listing runs **principal component analysis** (PCA) on all training poses: it finds the directions in pose space along which the data varies most.

Output (run, first line):

```text
PCA: variance explained by 1, 2, 3, 4 components: 48.0% 66.1% 82.8% 93.9%
```

Four directions carry 94% of the variation of six channels. On real full-body data the effect is far stronger: a 60-joint skeleton has over 180 rotation numbers, but a few dozen components describe almost any everyday motion, because joints move together (when the left thigh swings forward, the right swings back, the arms counter-swing, the spine twists). This is why compression by PCA works for crowds and why learned models can be small. It is also a warning: a model that only ever saw walks has learned a tiny corner of the space of human motion, and asked for anything outside that corner it will produce something from inside it.

## Predicting the next frame

The simplest generative motion model is **autoregressive**: given the current pose (and a control, here the speed), predict the change to the next pose, add it, and repeat. The listing trains three such models on the same data:

1. A **linear** model (least squares).
2. A small **neural network** (two hidden layers of 64 units, tanh activations, trained with the Adam optimiser).
3. The same network with two extra inputs: the sine and cosine of the **gait phase**, which the game advances at the cadence for the requested speed.

```python
# c12_learn_motion.py (the rollout; data, network and training omitted)
def rollout(model, use_phase, frames):
    p = (test_pose[0] - mu) / sd; out = [p]
    cadence = 0.75 + 0.45 * test_speed
    for f in range(1, frames):
        feats = [p, [test_speed]]
        if use_phase:
            ph = test_ph[0] + 2 * np.pi * cadence * (f - 1) / FPS     # phase advanced by the game
            feats += [[np.sin(ph)], [np.cos(ph)]]
        x = np.concatenate(feats)[None]
        p = p + (model(x)[0]); out.append(p)
    return np.array(out) * sd + mu
```

Each model is then started on the first frame of the unseen 1.25 m/s take and left to generate 12 seconds on its own, feeding its own output back in.

Output (run):

```text
model                     1-step error   thigh swing after 10 s (true 72 deg)   error at 10 s
linear, no phase            1.62 deg         26.1 deg                            33.6 deg
MLP, no phase               0.61 deg         68.0 deg                            47.0 deg
MLP + phase input           0.54 deg         71.8 deg                             0.7 deg
```

The one-step errors look good for all three, around the level of the capture noise, and that is exactly the trap. Judged frame by frame, every model works. Judged over ten seconds of feeding its own predictions back, they behave completely differently:

- The **linear** model’s walk shrinks: its thigh swings 26 degrees instead of 72. Small errors in each step damp the oscillation, and after a few seconds the character is shuffling toward a standstill. Autoregressive models that regress to the average pose are the most common failure in learned motion.
- The **network without phase** keeps a healthy swing (68 degrees) but drifts out of time: after ten seconds its legs are 47 degrees away from where the real walk’s are, because nothing tells it how far through the step it should be. It has learned how a walk looks but not when.
- The **network with phase** stays on the real walk, within 0.7 degrees after ten seconds, at a speed it never saw in training.

That last result is the idea behind the **phase-functioned neural network** (Holden, Komura and Saito, 2017), which went further and made the network’s weights themselves a function of phase, and behind later work such as **DeepPhase** (Sebastian Starke, Ian Mason and Taku Komura, SIGGRAPH 2022), which learns phase variables from unlabelled data with a periodic autoencoder instead of requiring hand-labelled foot contacts. An external clock that the game controls gives the model structure it cannot drift away from, and gives designers a dial they understand.

## Evaluating a motion model

Losses on held-out frames are necessary but not enough. Evaluate generated motion the way the earlier chapters evaluated everything else:

| Test | What it catches |
| --- | --- |
| Long rollouts (tens of seconds) | Drift, collapse to the mean, exploding motion |
| Unseen controls (speeds, directions, terrain held out of training) | Memorisation instead of generalisation |
| Foot skating and contact consistency (Chapter 11’s checks on generated output) | Physically implausible motion that looks fine in a loss curve |
| Transitions (sudden changes of control) | Models that only work in steady state |
| Diversity (does the same control always give the same motion?) | Over-smoothed, characterless output |
| Side-by-side review by animators | Everything the numbers miss |

## What scales and what does not

Production models are bigger than this one by orders of magnitude and use full skeletons, trajectories and environment features, but the lessons scale unchanged: give the model the structure it needs (phase, contacts, trajectory), test it on long rollouts and unseen conditions, and judge it on the character. Diffusion models and transformers trained on large datasets can produce strikingly varied motion from text or other conditions; they are still bounded by what the data contained, and they still need the curation, rights records and animator review described in Chapter 11 and in the second book.

## Exercises

1. **Without the noise.** Set the capture noise to zero and retrain. Do the one-step errors fall? Does the linear model still collapse, and why?
2. **Wrong clock.** Run the phase model with a cadence 15% too fast for the speed. What does the generated walk look like, and which value does the network follow, the phase or the speed?
3. **Unseen and outside.** Test all three models at 2.2 m/s, outside the training range entirely. Describe what each produces and what this means for a game that lets players sprint faster than anything that was captured.
