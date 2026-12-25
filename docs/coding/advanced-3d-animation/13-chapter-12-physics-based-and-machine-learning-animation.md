# Chapter 12. Physics-based and machine-learning animation


Two technologies are changing how characters move: physics simulation of the whole body, so characters react to the world instead of replaying clips, and machine learning, which turns large amounts of motion data into controllers, generators and deformers. Both are tools for animators, not replacements: every successful system so far learns from or follows animation that people made or performed. This chapter explains how they work, where they are used and what they demand of animators.

## From ragdoll to active ragdoll

A **ragdoll** is a character whose bones are rigid bodies joined by limited joints, simulated by a physics engine. Pure ragdolls look right for one thing: a body with no muscle tone falling. For anything else they need muscles.

An **active ragdoll** adds a motor at every joint that tries to follow an animation. The standard motor is a **PD controller** (proportional-derivative): the torque is kₚ × (target angle − current angle) + k\_d × (target velocity − current velocity). The proportional gain kₚ is the stiffness, the derivative gain k\_d is the damping. Stiff gains follow the animation closely but react to hits like a statue; soft gains react naturally but sag and lag. NaturalMotion’s Euphoria, which drove characters in *Grand Theft Auto IV* (2008) and later games, made this kind of behaviour famous: characters who stagger, grab for balance and brace for a fall.

The listing simulates one arm, a 3 kg, 0.6 m rod pivoting at the shoulder, following a keyed swing from hanging to horizontal and back, at 240 physics steps per second.

```python
# pd_arm.py
import math
G, M, L = 9.81, 3.0, 0.6
I = M * L * L / 3                  # moment of inertia of a rod about one end

def target(t):
    return math.radians(90) * math.sin(math.pi * min(t, 1.0)) ** 2

def simulate(kp, kd, dt=1/240, hit_at=None, seconds=1.5, gravity_comp=False, inverse_dynamics=False):
    theta, omega = 0.0, 0.0
    for i in range(int(seconds / dt)):
        t = i * dt
        tgt = target(t)
        tgt_v = (target(t + dt) - tgt) / dt
        torque = kp * (tgt - theta) + kd * (tgt_v - omega)
        if gravity_comp or inverse_dynamics:
            torque += M * G * (L / 2) * math.sin(theta)       # feed-forward: hold up the arm's weight
        if inverse_dynamics:
            tgt_a = (target(t + dt) - 2 * tgt + target(t - dt)) / dt**2
            torque += I * tgt_a                                # feed-forward: the torque the keys need
        torque -= M * G * (L / 2) * math.sin(theta)           # gravity on the rod
        if hit_at is not None and abs(t - hit_at) < dt / 2:
            omega += -8.0                                      # an impulse: something hits the arm
        omega += torque / I * dt                               # semi-implicit Euler
        theta += omega * dt
        # (worst error and a log every 0.1 s are recorded)
```

Output (run):

```text
gains (kp, kd)        worst tracking error over the move
  kp   20 kd   2                      25.1 deg
  kp   80 kd   6                       6.8 deg
  kp  300 kd  15                       2.3 deg
  kp   80 kd   6  gravity              7.4 deg
  kp   20 kd   2  inverse dynamics     2.1 deg

hit at 0.5 s (kp 20, kd 2, inverse dynamics): angle every 0.1 s
  t=0.4  keyed  81.4  unhit  82.3  hit  82.3
  t=0.5  keyed  90.0  unhit  89.7  hit  87.7
  t=0.6  keyed  81.4  unhit  79.9  hit  46.9
  t=0.7  keyed  58.9  unhit  56.8  hit  19.6
  t=0.8  keyed  31.1  unhit  29.2  hit   4.9
  t=0.9  keyed   8.6  unhit   7.7  hit   0.7
  t=1.0  keyed   0.0  unhit   0.4  hit   6.2
  t=1.2  keyed   0.0  unhit   0.6  hit   9.7
```

The table shows the central trade-off and the standard way out of it. With PD alone, soft gains (20, 2) miss the animation by 25 degrees, and it takes stiff gains (300, 15) to get within 2.3 degrees. Gravity compensation alone barely helps, because most of the error comes from the arm’s inertia, not its weight. Adding **inverse dynamics**, a feed-forward torque computed from the animation’s own acceleration (plus gravity), lets the soft gains track within 2.1 degrees. The arm follows the keys accurately *and* stays soft. When it is hit at 0.5 s it is knocked 35 degrees off course, swings through, and is still recovering at 1.2 s, which is exactly the loose, physical reaction active ragdolls are for. Engines expose the same ideas as physical animation profiles, physics blend weights and motor strengths (Unreal Engine’s Physics Control and physical animation components; Unity’s articulation bodies with drives).

Two practical lessons for animators working with these systems. First, physics needs plausible animation: a keyed move that requires impossible torques (a hand teleporting, a hold at full extension with no strain) will be smoothed or refused by the simulation, so physically clean keys matter more than ever. Second, the blend between animation and physics is itself animated: full physics for a fall, a little physics for a stagger, none for a cinematic moment.

## Learning to imitate: physics controllers trained on animation

Hand-tuning gains and balance logic for a whole body is hard. Since the late 2010s, researchers have trained controllers with **reinforcement learning** instead: a simulated character tries to match a reference clip and is rewarded for matching it while staying upright. **DeepMimic** (Xue Bin Peng, Pieter Abbeel, Sergey Levine and Michiel van de Panne, SIGGRAPH 2018) showed simulated characters learning cartwheels, flips and martial-arts moves from single motion-capture clips, then recovering when pushed. **Adversarial Motion Priors** (Peng and colleagues, 2021) replaced the per-clip matching with a learned judgement of whether motion looks like the reference data, so characters could perform tasks in the style of a whole dataset. Results like these now appear in research and in a growing number of game and robotics projects.

What this means for animators: the reference motion is the specification. The quality of the dataset (variety, cleanliness, style consistency) sets the ceiling of what the controller can do, and the animator’s job shifts toward curating and creating that data and judging the results.

## Learning to generate motion

A second family of models does not simulate physics at all. It learns to output poses directly.

| Method | Year | What it does |
| --- | --- | --- |
| Phase-functioned neural network (Daniel Holden, Taku Komura, Jun Saito) | 2017 | Locomotion controller whose network weights change with the walk phase; navigates uneven terrain from a large capture set |
| Mode-adaptive neural networks (He Zhang, Sebastian Starke, Taku Komura, Jun Saito) | 2018 | The same idea for quadrupeds, which switch between gaits |
| Learned motion matching (Daniel Holden and colleagues, Ubisoft La Forge) | 2020 | Reproduces Chapter 10’s motion-matching search with small networks, cutting memory greatly |
| Skeleton-aware networks for retargeting (Kfir Aberman and colleagues) | 2020 | Retargets between skeletons with different structures, not just proportions |
| Motion diffusion models (for example, Guy Tevet and colleagues’ MDM) | 2022 | Generate motion from a text description or other conditions, the motion equivalent of image generators |

Alongside these, video-based capture uses neural networks to estimate 3D poses from ordinary video (Chapter 9’s markerless systems), and audio-driven face systems generate lip sync and expression from speech.

Used well, generative motion tools are fast blocking and variation tools: a first pass of a crowd’s idle variations, a library of background reactions, a rough of a stunt for previs. Used badly, they produce motion that is plausible on average and specific to nothing: the acting choices from Chapter 3 are exactly what an average of many performances lacks. Treat their output the way you would treat raw capture: as material to select from, edit and direct.

## Machine-learned deformers

Chapter 5 mentioned ML deformers. The workflow is the same in Maya’s ML Deformer and Unreal Engine’s ML Deformer framework:

1. Build or keep the expensive, high-quality deformation (muscle simulation, dense correctives, cloth).
2. Generate thousands of training poses, often random combinations within the joints’ range of motion plus poses from real animation.
3. Compute the expensive result for every pose offline.
4. Train a network to predict the difference between plain skinning and that result from the joint rotations.
5. At runtime, run skinning plus the network, which is far cheaper than the original.

The usual failures are poses outside the training range (a network that never saw an arm raised above the head will guess badly there) and temporal jitter, so include real animation in the training set and test on full shots, not single poses.

## Data, consent and credit

Every learned system depends on motion someone performed or animated. Professional practice is settling around a few principles worth following on any project: use data you have the right to use for that purpose, which for performance capture means contracts that say whether recordings may train models; keep records of where every dataset came from; and credit the performers and animators whose work trained a system. Unions and studios have negotiated terms for digital replicas and training on performances in recent years, and the details differ by country and contract. Check the terms that apply to your project rather than assuming.

## Exercises

1. **Statue or noodle.** Run `simulate` with the hit at 0.5 s for gains (300, 15) without feed-forward and for (20, 2) with inverse dynamics. Compare how far the arm is knocked off course and how quickly it returns. Which would you use for a character bracing behind a shield, and which for a character who is stunned?
2. **Physics-ready keys.** List three things in a keyed animation that make it hard for an active ragdoll to follow, and how you would fix each in the keys.
3. **Dataset plan.** A team wants a learned locomotion controller for a limping character. Write a capture plan: what moves, speeds, turns and transitions would the dataset need, and how would you check its coverage (Chapter 10’s cost report is one way)?
