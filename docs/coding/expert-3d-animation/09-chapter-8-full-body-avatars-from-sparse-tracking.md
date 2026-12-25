# Chapter 8. Full-body avatars from sparse tracking


Virtual reality, augmented reality and many motion-capture setups know only a few points of the body precisely. A headset with two controllers gives the head and both hands: three points, often called **three-point tracking**. Glasses-style AR devices may know only the head and whatever hands their cameras can see. Yet users expect to see a whole body: their own when they look down, and other people’s in a shared space. Producing a convincing body from three points, in real time, with no visible lag, is one of the newest specialisms in animation. This chapter builds the core of such a system: estimating the hidden joints, solving the arms with FABRIK, calibrating to the user, and generating legs.

## What is known and what is guessed

| Body part | Source | Confidence |
| --- | --- | --- |
| Head position and orientation | Headset tracking | Exact, at high rate |
| Hand positions and orientations | Controllers or optical hand tracking | Exact while tracked; lost when out of view (hand tracking) |
| Fingers | Controller buttons and capacitive sensors, or hand tracking | Approximate with controllers; good with hand tracking |
| Neck, chest, pelvis | Estimated from head and hands | Guessed |
| Elbows | IK, with a guessed bend direction | Guessed |
| Legs and feet | Procedurally generated or learned | Invented |

The first rule follows from that table: **never move what the user can verify.** The user knows exactly where their head and hands are. If the rendered hand is a centimetre off the controller or lags it by a frame, they notice at once. Everything else is a plausible guess, and the guesses must bend to keep the known points exact.

## Estimating the torso

The torso is estimated from the head down. A common approach:

1. **Neck** sits a fixed offset below and behind the eyes, rotated with the head’s yaw and part of its pitch.
2. **Body yaw** is not the head’s yaw (people look around without turning their bodies). Estimate it from a blend of the head’s yaw, the direction between the hands when they are in front of the body, and the direction of travel, with a dead zone so small head turns do not swivel the hips, and a spring so the body follows lazily.
3. **Pelvis** hangs below the neck along the spine; when the head drops (the user crouches or bends), decide between bending the spine and bending the knees from how far the head moved forward as well as down.
4. **Spine** is a curve from pelvis to neck, solved with a short FABRIK chain or a spline.

## Arms with FABRIK

The second book described **FABRIK** (Aristidou and Lasenby, 2011) for long chains. It suits avatars well: it handles any number of joints, converges in a few iterations and is easy to constrain. The listing implements it with one addition for arms: after each pass, the elbow is turned about the shoulder-to-wrist axis into the plane of a **pole** point, because three-point tracking says nothing about where the elbow is, and elbows that flip outward look broken.

```python
# c08_fabrik.py (core)
def fabrik(joints, lengths, target, pole=None, tol=1e-3, max_iter=20):
    """Aristidou and Lasenby's FABRIK. joints: (n,3) positions, root first."""
    p = np.array(joints, float); target = np.asarray(target, float)
    root = p[0].copy(); total = sum(lengths)
    if np.linalg.norm(target - root) >= total:          # out of reach: point straight at it
        d = (target - root) / np.linalg.norm(target - root)
        for i, L in enumerate(lengths): p[i + 1] = p[i] + d * L
        return p, 0
    for it in range(1, max_iter + 1):
        p[-1] = target                                  # backward pass: from the end
        for i in range(len(p) - 2, -1, -1):
            d = p[i] - p[i + 1]; p[i] = p[i + 1] + d / np.linalg.norm(d) * lengths[i]
        p[0] = root                                     # forward pass: from the root
        for i in range(len(p) - 1):
            d = p[i + 1] - p[i]; p[i + 1] = p[i] + d / np.linalg.norm(d) * lengths[i]
        if pole is not None and len(p) == 3:            # keep the elbow in the pole's plane
            ...                                         # rotate p[1] about the shoulder-wrist axis
        if np.linalg.norm(p[-1] - target) < tol: return p, it
    return p, max_iter
```

The second half of the listing calibrates an avatar built for a 1.75 m person to a shorter user who holds a T-pose, then has the user reach straight forward with a fully extended arm.

Output (run):

```text
target                      iterations  end error   bone lengths      elbow
[0.55, 0.25, 1.3]                2         0.1 mm   0.300 0.270   [0.412 0.026 1.239]
[0.35, 0.3, 1.75]                2         0.1 mm   0.300 0.270   [0.44  0.155 1.541]
[0.95, 0.0, 1.45]                0       180.0 mm   0.300 0.270   [0.5  0.   1.45]

calibration: body scale 0.927, arm scale 0.904
uncalibrated: hand error   0.8 mm, elbow bent 45.1 deg (user's arm is straight)
calibrated  : hand error   0.0 mm, elbow bent  0.0 deg (user's arm is straight)
```

The first two targets are solved to a tenth of a millimetre in two iterations with both bone lengths intact and the elbow down and back where the pole puts it. The third is out of reach: the arm points straight at it and the hand falls 18 cm short. In an avatar that is the worst possible outcome, because the user sees the virtual hand leave their real hand. Systems handle it by letting the arm stretch slightly, moving the shoulder (the clavicle can travel several centimetres forward), and above all by **calibrating**, so it rarely happens.

The calibration rows show the most common avatar bug in its simplest form. The user’s arm is straight, but the uncalibrated avatar’s arm is longer than the user’s, so to put the hand on the controller it has to bend the elbow 45 degrees. That is the familiar “chicken wing” of VR avatars, and it gets worse the more the user’s proportions differ from the avatar’s. Scaling the arm by the ratio of the measured hand span to the avatar’s span removes it entirely. Production systems calibrate height and arm span separately (people’s arm spans differ from their heights by several centimetres either way), often from a T-pose or by asking the user to reach forward, and recalibrate quietly over time from the furthest reaches they observe.

## Legs

The legs are pure invention: three-point tracking knows nothing about them. There are three common approaches, often combined:

1. **Procedural stepping**, as in Chapter 5: feet stay planted until the pelvis estimate moves too far from them (or turns too far), then step to a new spot under the body. Step timing is driven by how fast the head is moving.
2. **Animation driven by head velocity**: a locomotion blend space (Chapter 2) driven by the headset’s horizontal velocity, with foot locking while standing.
3. **Learned estimation**: networks trained on full-body capture predict the whole pose from the history of the three tracked points. Research such as AvatarPoser (Jiaxi Jiang and colleagues, ECCV 2022), which predicts full-body poses from the head and hands alone, and QuestSim (Alexander Winkler, Jungdam Won and Yuting Ye, 2022), which drives a physically simulated body from a headset and two controllers, showed what full-body estimation can do, and headset makers have since shipped estimation in their own tools; Meta, for example, added inside-out body tracking and “Generative Legs” to its Movement SDK for Quest 3 in 2023.

Seated users break all three, so many products detect sitting (the head stays low and still for several seconds) and switch to a sitting pose, or show the legs only to other people and not to the user looking down. Showing the user legs that do not match their own body is often more disturbing than showing none, which is why many applications render only the upper body for the first-person view.

## Latency and prediction

Tracking data is a few milliseconds old when it arrives and the frame is shown some milliseconds later. Headset runtimes already **predict** the head and controller poses forward to the moment the frame will be displayed, and the avatar system must use the predicted poses for anything the user sees in first person, or the hands will trail the controllers. For other people’s avatars over a network, the delays are tens of milliseconds and the usual answer is to show them slightly in the past, interpolating between received states, and to smooth estimated joints more heavily than tracked ones.

## Hands

Hands deserve their own attention because people look at them. With controllers, buttons and capacitive sensors tell you which fingers are touching which surfaces, and the hand blends between a handful of authored poses (open, point, thumbs-up, fist, grip). With optical hand tracking, finger joints come from the device but drop out when the hand is turned away or hidden, so the system needs a graceful fallback: hold the last pose, relax toward a neutral one, and fade the hand rather than let it freeze in an unnatural position. When a hand grabs an object, adjust the fingers to the object’s surface (a short IK or a pose-matching search over authored grips), because fingers passing through a cup read immediately as wrong.

## What good looks like

The tests for an avatar system are perceptual, so they need users, not just numbers. Watch for these:

- Hands exactly on the controllers or tracked hands, at every reach, with no lag.
- Elbows in natural positions through the whole range of motion, including overhead and behind the back.
- A body that turns with the user but not with every glance.
- Crouching, bending and sitting read correctly.
- Other users’ avatars look relaxed and human from across a room, even when individual joints are guesses.

## Exercises

1. **Stretch budget.** Modify `fabrik` so that when the target is out of reach it lets each bone stretch by up to 4% before falling short. How far short does the hand fall for the third target now?
2. **Height and span.** A user has a head height of 1.81 m and a hand span in T-pose of 1.92 m. Compute both scales for the avatar in the listing and the elbow bend if you scale the arm by the body scale only.
3. **Body yaw.** Write a function that returns a body yaw from the head yaw and the two hand positions, with a 30 degree dead zone, and describe what it does when the user looks over their shoulder with their hands at their sides.
