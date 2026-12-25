# Appendix A. Exercise solutions


Numbers marked (run) come from running the book’s listings with the change described. Open-ended exercises have model answers; yours may differ and still be right.

## Chapter 1

1. **Shoulder order.** Sampling a shoulder that swings 70 degrees in X, raises 50 in Y and twists 20 in Z, and testing all six orders (run): XYZ 50.0, XZY 19.5, YXZ 68.8, YZX 51.0, ZXY 74.5, ZYX 50.5 degrees worst middle angle. Choose **XZY**: the twist, the smallest motion, sits in the middle and never comes within 70 degrees of lock. Note that YZX also has Z in the middle but measures 51 degrees, because the outer axes interact with how the motion was performed; this is why the chapter says to measure.
2. **Spin.** A 200 degree turn between samples is closer to −160 degrees than to +200, so the filter reads it as a 160 degree turn the other way and the wheel appears to spin backwards. Bake or key more often (any interval under 180 degrees of rotation, and well under it for safety), or key spinning parts with Euler curves that are allowed to exceed 360.
3. **Fix the arc.** Moving the frame 13 key to (0.57, 0, 0.93) puts it back on the arc (run): no frame is flagged, the largest turn falls below 7 degrees, and the spacing now decreases smoothly from 7.7 cm per frame around frame 8 to 5.2 cm at frame 18, instead of dipping and jumping around the bad key.

## Chapter 2

1. **Canter** (run): three beats, RH first, then LH and RF together, then LF, with one column of flight (column 23) after the leading fore leaves the ground.
2. **Pony and giant** (run, Fr = 0.25): the pony’s cycle is 0.92 s, about 22 frames; the 4 m robot dog’s is 1.94 s, about 46 to 47 frames.
3. **Tripod**: L1, R2 and L3 at phase 0; R1, L2 and R3 at phase 0.5; duty factor 0.55 (run). Each half of the cycle has a short overlap where all six feet are down, so the insect is never unsupported.

## Chapter 3

1. **Beats.** Model answer. Objective A, *to make him feel guilty*: beat 1 is wounded (“I said I’d be there”), beat 2 turns to accusation (“didn’t I?”); operative word **said**. Objective B, *to reassure her*: one warm beat with a small smile; operative word **there**.
2. **Status swap.** Model answer: at frame 140 of 240 the junior colleague stops fidgeting and holds eye contact; the manager breaks the gaze first and touches their collar; the staging shifts as the junior steps forward into the light.
3. **Anxious planner** (run): the anxious version adds thinking darts 6 frames before each look (frames 6 and 144) and idle blinks at frames 72, 190 and 258, so no gap without a lid or eye event exceeds 3 seconds.

## Chapter 4

1. **Head space** (run, head 0.45 m above the chest and nodding forward): without compensation the hand jumps 52.6 cm at frame 30; with L = P⁻¹ · W computed from the head’s matrix at frame 30 it moves 0.00 cm.
2. **Two twist bones.** If the hand or wrist bone itself carries the full twist, shares of 1/3 and 2/3 give even steps along the forearm (0, 1/3, 2/3, 1). Shares of 0.5 and 1.0 put two bones at the wrist end with the same twist and leave the elbow half untwisted.
3. **Volume.** Width and depth scale by 1/√1.6 = 0.79. With half the thinning, scale by 1.6^−0.25 = 0.89 (or 0.895 if the rig blends the scale linearly between 1 and 0.79).

## Chapter 5

1. **Quarter loss.** cos(θ/2) = 0.75 gives θ = 82.8 degrees.
2. **Earlier fix** (run, with a sample at (45, 0) set to 0.25): the elbow fix is 0.18 at 30 degrees, 0.25 at 45 and 0.32 at 60, close to a straight line.
3. **Blend map.** Model answer: twist bones in the forearm and upper arm (and the thigh if the legs twist), where the problem is twist; correctives at the shoulder raised, elbow and knee fully bent, wrist bent back and hip in a deep squat, where the problem is volume at a bend and twist bones cannot help.

## Chapter 6

1. **Combination weight.** 0.8 × 0.5 = 0.4. If the jaw closes, the combination falls to 0 even though the smile stays at 0.8.
2. **Hold closures** (run): the first B now holds for two frames, so the AH moves from frame 4 to 5; every other key is unchanged because the other closures were already long enough.
3. **Different character.** Apply the extra opening to the jaw values of open vowels only, through a remapping curve in the SHAPES table or a step after `lipsync`, not as a global multiply. Multiplying every jaw value would also open the F and V shape (0.1 to 0.15) and the N and S shapes, which must stay nearly closed to read.

## Chapter 7

1. **Critical** (run, f = 2 Hz at 24 fps): ζ = 0.66 gives a peak of 1.0076, the first value under 1.01 (0.64 gives 1.0142). In theory a continuous system at ζ = 0.66 overshoots by about 6 percent and only gets below 1 percent near ζ = 0.83; at 240 fps the simulation agrees (1.058 at ζ = 0.66). At 24 fps the integration step adds damping of its own. The practical lesson: tune followers at the frame rate they will run at, and expect a little more bounce at higher frame rates.
2. **Cascade** (run): link 1 peaks at 1.20 at 0.167 s, link 2 at 1.31 at 0.292 s, link 3 at 1.42 at 0.458 s. Each link adds about 0.13 to 0.17 s of delay, and the overshoot grows toward the tip, which is the travelling wave you want in a tail.
3. **Cape plan.** Model answer: 40-frame pre-roll from the rest pose; pins at the neck and shoulders; a three-bone guide rig in the cape keyed by the animator for the turn; collision capsules on the torso, arms and legs; a wind gust keyed on the stop; blend to the keyed guide over 8 frames for the turn to camera, back to sim afterward.

## Chapter 8

1. **Back to the table** (run): with a third Child Of targeting the table and its inverse set at frame 48 from T⁻¹ · W · B⁻¹, the cup moves 0.00 cm at the put-down and stays at the same world position on every frame from 48 to 60 while hand B moves away. (In a real shot, animate the hand down to the table surface first.)
2. **Return trip.** The `in_A` inverse was set for hand A’s pose at frame 1; at frame 60 hand A is elsewhere, so switching back makes the cup jump. Fix it by adding a second constraint for hand A with its own inverse, or by not using inverse matrices at all and keying the prop’s local transform at each switch instead (inverse matrices cannot be animated).
3. **A punch.** Model answer at 24 fps: wind-up 1 to 12 with a hold from 9 to 12; strike 13 to 15; contact on 16; reaction travels head 16 to 18, shoulders 17 to 20, hips 18 to 22; stagger steps 22 to 30; recovery 30 to 36 with a settle.

## Chapter 9

1. **Thresholds** (run, `h_on=0.082`): the contacts break into fragments, (15, 21), (23, 34), (62, 68) and (81, 88), and at 0.080 none are found. The planted foot sits at 0.08 m with 2 mm of noise, so a threshold that close to the planted height flickers. Leave a margin of several times the noise.
2. **Short legs.** 2.8 × 0.55 / 0.92 = 1.67 m. Also scale the hip height by the same ratio, keep the timing, and pin the feet with IK to the source’s contact frames so each step lands where the shorter stride puts it.
3. **Heel and toe.** In a walk the heel lifts before the toe. Locking only the ankle holds the heel down while the toe should be pivoting, so the foot rolls about the wrong point and the toe slides. Detect heel and toe contacts separately (each with its own low-and-slow test), lock the toe through toe-off and let the foot roll about it.

## Chapter 10

1. **Arm IK** (run): elbow at (0.244, 0, −0.175); bone lengths measure exactly 0.30 and 0.27 m; the hand reaches (0.45, 0, 0).
2. **Blend time** (run, 0.15 s): frames 7 to 12 read 36.87, 36.10, 23.69, 13.78, 10.30 and 10.00 degrees, so the arm settles at frame 12. The shorter blend removes the one-frame continuation seen with 0.3 s and drops faster, which reads as snappier but slightly harder.
3. **Fill the gap** (run, with a 2.5 m/s jog and a 0.6 rad/s gentle turn added): the jog query now finds the jog at cost 0.00 and the gentle turn finds the gentle-turn take at 0.14. The other costs move slightly (the run to 0.28, the left turn to 1.15) because adding data changes the normalisation.

## Chapter 11

1. **Opposite-frame mirror.** Read the left bones’ values at frame f (by evaluating their F-curves, or by setting the frame and reading the pose), mirror them with the chapter’s formulas and key the right bones at f + n, wrapping around the cycle length. Test by checking that the right foot’s world path at frames 13 to 24 mirrors the left foot’s path at frames 1 to 12.
2. **Rounding rule** (run): rounding halves away from the pivot moves the key on 13 to 12 instead of 11.
3. **Symmetry check** (run): comparing each `.L` bone’s head, tail and roll with its `.R` partner reports nothing on the symmetrised rig; after setting `upper_arm.R`’s roll to 0 it reports `upper_arm.L: roll 0.300 vs 0.000`.

## Chapter 12

1. **Statue or noodle** (run, difference between hit and unhit angles at 0.6, 0.7, 0.8, 1.0, 1.2 and 1.4 s): stiff gains (300, 15): −2.1, 0.2, 0, 0, 0, 0 degrees; soft gains with inverse dynamics: −33.0, −37.2, −24.3, 5.7, 9.1, 0 degrees. Use the stiff setting for a character bracing behind a shield and the soft one for a stunned character.
2. **Physics-ready keys.** Model answer: sudden velocity changes with no anticipation (add ease or anticipation); poses that are off balance with nothing to support them (move the centre of mass over the feet or add a contact); limbs held at full extension for long holds (bend them slightly, add strain).
3. **Dataset plan.** Model answer: limping walk at three speeds, starts and stops, turns of 45, 90 and 180 degrees each way, a limping jog, stairs up and down, transitions into and out of idle, and a long free-roaming take for motion-matching coverage. Check coverage by logging high-cost queries in a playtest.

## Chapter 13

1. **Threes** (run): keyed frames 1, 4, 6, 8, 10, 12, 13, 14, 15, 16, 17, 18, 19, 20, 22, 24, 26, 29, 32, 35, 36. The slowest parts at the very start and the end of the settle are now on threes.
2. **Smear frames.** Model answer: one smear at frame 16, the fastest frame, with the arm stretched along the arc from the frame 15 to the frame 17 position, built with the arm’s stretch control and a one-frame shape key on the hand; possibly a lighter one at 17.
3. **A style bible.** Open-ended: the key decisions are the default rate (twos), the speed at which characters go to ones, the camera rate (ones), when smears are used, no motion blur on held frames, and which parts of the model animators may break and for how many frames.

## Chapter 14

1. **Handles.** Animate and cache 993 to 1080: 88 frames.
2. **Format choice.** Dust from footsteps: Alembic (the effects artist needs the geometry and its contact with the ground). Game cinematic: skeletal USD, or the engine’s native skeletal format, because the engine evaluates skeletons. Geometry-only renderer: Alembic. Lighting with updates for a week: USD layers, so new animation versions replace the animation layer without disturbing lighting’s own work (Alembic with strictly stable names also works).
3. **Rename migration.** Model answer: for each shot file, open it, find every F-curve whose data path names `hand_ik.L`, rewrite the path to `IK_hand.L`, then check that the new path resolves on the rig, that the number of keyed channels before and after is equal, and that the control’s world position on a few frames matches a playblast or cache from before the change; save as a new version, never over the old one, and log the result.

## Chapters 15 and 16

These exercises are personal or open-ended. For Chapter 15’s second exercise, model rewrites: “The reaction in the middle reads as surprised, but the scene needs her to be hurt”; “The reach falls short of the shelf by a few centimetres on frame 52, so the grab doesn’t read”; “The head and chest start and stop together; offset the head a few frames so the turn leads with the eyes”; “The ending holds too long after the line; the scene wants to cut on her look”.
