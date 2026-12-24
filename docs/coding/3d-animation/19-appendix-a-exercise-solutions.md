# Appendix A. Exercise solutions


Numeric and scripted answers below were calculated or run with `bpy` 5.3.1; open-ended exercises get a checklist of what a good answer contains. For animation exercises, the real test is playback: compare your result against reference and ask someone else to watch it.

## Chapter 1

1. **Principle spotting.** Any clip works. A good answer finds anticipation before every big action, overlap in hair or clothing, and at least one deliberately held pose.
2. **Volume check.** Volume is X × Y × Z, so X and Y must each scale by 1 ÷ √0.6 ≈ **1.29** (1.29 × 1.29 × 0.6 ≈ 1.0).
3. **Twinning hunt.** Typical changes: weight shifted over one leg; hips tilted (the free-leg side drops); shoulders tilted the opposite way; arms in different positions; head tilted or turned slightly.

## Chapter 2

1. **Three personalities.** Linear reads as mechanical or robotic; default Bezier as soft or floaty; a slow start with a sharp stop (ease-out handle at the first key, broken or vector handle at the last) as forceful, like a slam.
2. **Curve reading.** Three arches of decreasing height and duration, joined by sharp V shapes at each contact. Handles are broken (free or vector) at every contact; the peaks are smooth and rounded.
3. **Script it.** Keys at frames 1 (4.0 m), 13 (0.5), 21 (2.25) and 29 (0.5). The second bounce is half the height, so it takes 12 × √0.5 ≈ 8.5 frames to rise (rounded to 8). With quadratic interpolation (ease out leaving each contact, ease in leaving each peak), frames 13 to 25 print:

```text
[0.5, 0.91, 1.27, 1.57, 1.81, 2.0, 2.14, 2.22, 2.25, 2.22, 2.14, 2.0, 1.81]
```

The spacing is widest leaving the ground (0.41 m in the first frame) and smallest at the apex (0.03 m), which is what gravity produces.

## Chapter 3

1. **Fall timing.** t = √(2h/g) = √(4/9.81) ≈ 0.64 s, which is about **15 frames at 24 fps** and **19 frames at 30 fps**.
2. **Spacing charts.** Pulling away: ticks bunched at the start and widening (slow out). Braking: wide ticks at the start, bunching toward the stop (slow in).
3. **Weight study.** The bowling ball falls fast, barely bounces (a few centimetres) and stops quickly. The tennis ball bounces several times, each lower and shorter. The balloon falls slowly, hangs at the top of each small bounce and drifts sideways.

## Chapter 4

1. A heavy-box lift usually has: look at the box; crouch and grip; effort (no movement); lift with the legs; stand and rebalance; sometimes a step to steady.
2. Common fixes: open the elbows away from the body; turn the torso a few degrees toward camera; separate the head from the shoulders.
3. Typical splining problems: feet sliding during contact, the box drifting between keys, and the lift feeling slower than in blocking.

## Chapter 5

1. **Bend test.** With 4 rings 1 m apart, every vertex sits on a joint ring or an end. The joints split 50/50 and the ends belong to one bone, so the middle bone fully owns no vertex. The tube cannot curve along each bone; it bends as straight segments with hard creases at the joints. Edge loops along each limb are what allow smooth bends.
2. **ROM test.** Expect candy-wrapper twists at the wrists, collapsing elbows and knees, a breaking shoulder and stray weights near the armpits and crotch.
3. **Weight limits.** Automatic weights often give 5 or more influences near joints. After Limit Total (4) and Normalize All, check that the deformation barely changes; if it does, repaint those areas.

## Chapter 6

1. **Flip it.** With a perfectly straight leg, the knee bend stays at 0.0 degrees in every pose: the solver cannot tell which way to bend, so it swings the straight leg instead of bending the knee. The run printed “knee bend -0.0 deg” for all four poses. Always build IK limbs with a slight pre-bend.
2. **IK or FK.** Push-up: IK hands and feet. Pitcher: FK throwing arm and glove arm, IK feet. Ladder: IK hands and feet. Dance: FK arms, IK feet.
3. **Rigify.** The IK/FK slider, snapping buttons, IK stretch, and parent space options appear in the sidebar’s Item tab when the relevant control is selected; the foot roll comes from rotating the heel control under the IK foot.

## Chapter 7

1. **Two-way control.** Add `frown_L` with a second driver on the same control and the expression `clamp(-y / 0.1, 0.0, 1.0)`. The run printed:

```text
control y = -0.10 m  ->  smile_L = 0.00  frown_L = 1.00
control y = -0.05 m  ->  smile_L = 0.00  frown_L = 0.50
control y = 0.00 m  ->  smile_L = 0.00  frown_L = 0.00
control y = 0.05 m  ->  smile_L = 0.50  frown_L = 0.00
control y = 0.10 m  ->  smile_L = 1.00  frown_L = 0.00
```

2. **Corrective.** Drive the shape key from the middle bone’s local X rotation with an expression such as `clamp(rot / radians(90), 0, 1)`, so it reaches full strength exactly at 90 degrees.
3. **FACS reading.** The genuine (Duchenne) smile adds **AU6, the cheek raiser**: the muscles around the eyes contract, lifting the cheeks and creasing the outer eyes. A polite smile uses mostly AU12 at the mouth.

## Chapter 8

1. **Brisk walk.** Two 0.7 m steps in 16 frames (0.667 s) gives 1.4 ÷ 0.667 = **2.1 m/s**.
2. **Find the fault.** Hips highest at passing make the character bob like a pogo stick, rising as weight transfers instead of after the push. Move the lowest point to just after contact (down) and the highest to the up pose.
3. **Run.** Keys per step: contact (frame 1), down (3), push-off (5, the last frame on the ground), flight (6), heel landing (8), with 1.6 m steps. The check printed `frames with both feet off the ground: [6, 7, 14, 15]`, two frames per step, and a speed of 4.8 m/s. The hips are lowest at down (0.84 m) and highest in flight (0.98 m).
4. **Three walks.** Late: short fast steps, head leading, arms pumping. Bad news: slow, chest collapsed, little bounce, head down. Sneaking: wide slow steps, knees bent, weight placed carefully on each foot before transferring.

## Chapter 9

1. **Airtime.** 2√(2 × 0.8 / 9.81) ≈ 0.81 s, about **19 frames** at 24 fps.
2. **Apex check.** The motion path should be a symmetrical arc with even horizontal spacing; uneven spacing means the forward channel has eases that should be linear.
3. **Heavy and light.** The full box gets a long effort phase and a slow lift; the empty box is lifted too fast with an overshoot when the character expects weight.
4. **Tail wave.** Script it with Example 1 of chapter 13, or by hand by copying the base keys to each control and sliding them 2 frames later per control.

## Chapter 10

1. **Thought shot.** Three beats: notice (eyes then head turn to the phone), decide not to answer (a small head shake or a look away and a breath), change of mind (eyes go back first, then a reach).
2. **Viseme breakdown.** May-be: Closed, Wide, Closed, Wide. We: U/W, Wide. Should: U/W (SH and OO push the lips forward), Rest (D). Leave: L/Th, Wide, F/V. Before: Closed, Wide, F/V, O. Five: F/V, Open, F/V. The shapes you must hit: every Closed (the M and both Bs) and every F/V (the V in leave, the F in before, and the F and V in five).
3. **Lip sync.** The mumble test passes when the jaw rhythm matches the syllables and the closed-lip shapes land 1 to 2 frames before their sounds.

## Chapter 11

1. **Field of view.** 2 × atan(36 ÷ (2 × 28)) ≈ **65.5 degrees**.
2. **Three cameras.** Wide and low: powerful, dynamic, exaggerated depth. Normal at eye level: neutral, documentary. Long and far: detached, observational, with flattened depth.
3. **Conversation.** Keep all four cameras on one side of the line between the characters; character A stays screen left and B screen right in every shot.

## Chapter 12

1. **Tolerance.** `tol=0.001` keeps 48 keys and `tol=0.01` keeps 15. The tighter tolerance adds keys without improving accuracy (the worst error stays 12.2 mm, from the clip’s end); the looser one reaches 32.5 mm of error, which on a hand is visible.
2. **BVH round trip.** Typical problems: foot sliding, jitter in the hands, and a pop at the start or end of the take.
3. **Retarget.** Expect to fix rest-pose differences in the arms and to plant the feet with IK on every contact.

## Chapter 13

1. **Stiffer tail.** Raise `GAIN` (for example to 1.4) and reduce the `0.6` in the divisor, so the tip swings much more than the base; raise `DELAY` for a slower, looser wave.
2. **Critical damping.** 2√120 ≈ 21.9. With `DAMPING = 21.9` the antenna never overshoots (largest overshoot 0.0 m); it creeps up to the body’s position, reaching 2.00 m by frame 27, and lags 0.59 m when the body stops.
3. **Action report.** The script below was run on a file with two keyed objects:

```python
import bpy
from bpy_extras import anim_utils
for action in bpy.data.actions:
    start, end = action.frame_range
    print(f"{action.name}: frames {start:g}-{end:g}, users {action.users}")
    for slot in action.slots:
        bag = anim_utils.action_get_channelbag_for_slot(action, slot)
        n = len(bag.fcurves) if bag else 0
        print(f"   slot {slot.identifier:<12} {n} F-curves")
```

```text
CubeAction: frames 1-30, users 1
   slot OBCube       3 F-curves
LampAction: frames 1-30, users 1
   slot OBLamp       3 F-curves
```

## Chapter 14

1. **Root speed.** 3.2 m in 20 ÷ 30 = 0.667 s gives **4.8 m/s**.
2. **Jog.** With a 0.8 s jog at 3.0 m/s added between walk and run:

```text
speed 2.5 m/s -> weights: walk 0.31, jog 0.69    playback: walk x1.16, jog x0.93
speed 4.0 m/s -> weights: jog 0.44, run 0.56     playback: jog x1.10, run x0.92
```

No clip now plays more than 16 percent off its authored speed, compared with 25 percent before. 3. **State machine.** States: Idle, Locomotion (a blend space by speed), Crouch locomotion, Jump start, Fall, Land, Hit react. Transitions are driven by speed, a crouch flag, jump input, a grounded flag and a damage trigger, with Hit react reachable from any state.

## Chapter 15

1. **Trim the loop.** Before creating the NLA strip, set `action.use_frame_range = True` and `action.frame_start, action.frame_end = 1, 30`. The check then printed `animation Wave  9 channels, sample counts [2, 30], 0.97 s`.
2. **Round trip.** Success is the Wave looping with no hitch and the Bow blending in and out on a key press.
3. **Diagnose.** Check, in order: that the clip’s last frame is not a duplicate of its first (frame range); that the loop mode is set on import; that the first and last poses and curve slopes match in Blender.

## Chapter 16

1. **Budget.** 90 s × 24 = 2,160 frames × 4 min = 8,640 min = 144 hours. To finish in 48 hours you need **3 computers** (and a spare for re-renders).
2. **Shutter.** 0.25 gives crisp, slightly strobing motion; 0.5 looks natural; 1.0 smears fast motion.
3. **Passes.** Changing the glossy pass’s level in the compositor brightens or dims reflections without re-rendering.

## Chapter 17

These exercises are personal. A good reel plan lists shots that match the job description, and a good shot breakdown credits every rig, model and piece of audio you did not make.
