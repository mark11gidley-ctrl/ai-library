# Appendix A. Exercise solutions


Numbers marked (run) come from running the book’s listings with the change described. Open-ended exercises have model answers; yours may differ and still be right.

## Chapter 1

1. **Hidden cost** (run): with moving = 1, run = 0.001 and wave = 0.002, one frame takes 3 clip samples (walk, run and wave) instead of 1, for a contribution nobody can see. Snapping weights below 0.01 to 0 and above 0.99 to 1 brings it back to 1 sample. Snap after any smoothing filter, and keep a little hysteresis so a weight hovering at the threshold does not flicker between 0 and 0.01.
2. **A fourth layer.** Put the additive breathing node after the layered blend, so it applies on top of whatever the body is doing, with a chest-and-head mask. An additive node with weight above 0 always evaluates its clip, so it adds one sample per frame; prune it at weight 0 like any other branch, and drop it at distance with bone LOD.
3. **Order.** Character, then lantern (attached to the hand), then light (reads the lantern), then camera (frames the face). If the camera updates before the character, it frames last frame’s face: the face appears to jitter inside the frame at speed, and fast head turns lead the camera by a frame.

## Chapter 2

1. **Late marker** (run): with the run planting 10% later in its cycle, the synced 50/50 blend has the foot planted on 52.5% of frames instead of 64.2%: the two clips agree on the cycle length but not on where the stance is, so the blended foot is lifted on frames where one clip is planted. Peaks per lift stay at 1.0 here because both lifts are smooth, but the blended foot spends more time off the ground than either clip, which reads as skating. Sync markers on left-foot-down align the two stances event by event and remove the offset.
2. **Mend the triangle** (run): with run-right at (1.2, 4.0), the query (0.3, 2.5) falls in the triangle walk forward, run forward, run right, with weights 0.58, 0.17 and 0.25. The sideways component now comes from a run drifting right rather than from a sideways walking strafe, which matches the motion asked for.
3. **Split the speed.** The total factor is 4.6 / 3.8 = 1.21, so equal shares are √1.21 = 1.10 each: 10% faster cadence and 10% longer stride. For a heavy armoured character, bias toward stride warping: heavy characters read as heavy partly through slow, deliberate cadence, and speeding up their step rate makes them look frantic.

## Chapter 3

1. **Match the actor** (run): solving (1 + yt)e^(−yt) = 0.1 gives yt = 3.89; with t = 0.6 s, y = 6.48 and the half-life is 2 ln 2 / y = 0.21 s.
2. **Tags.** Skip a block if any of its frames has a disallowed tag, or better, sort the database so each block contains frames of one tag set only (split takes at tag boundaries when building blocks) and store the tag set per block. Then a whole block can be rejected before its bounding box is even tested, and the boxes stay tight because frames of different tag sets are never mixed in one box.
3. **Dance card.** Share starts, stops and idle-to-walk transitions only if the carry pose can be layered on top (it usually cannot for a heavy box, because the weight changes the whole body). Capture again: carry idle, walk and turn at the slower speeds the weight allows, pick-up and put-down at several heights, plants and pivots with the box, and stepping over obstacles. Do not capture running with a heavy box unless the design needs it.

## Chapter 4

1. **Mixed precision** (run): 14 bits on the clavicle and upper arm, 12 on the forearm and hand, 8 on the three finger segments gives a fingertip error of 0.91 mm in 30.25 bytes a frame, against 0.74 mm in 33.25 bytes with 12 bits everywhere: 9% smaller for a barely larger error. This is the reasoning behind per-track bit rates in modern codecs.
2. **Leaf first** (run): processing from the fingertip inward keeps 302 keys for the same 1 mm limit (305 root-first), with the error at 1.0 mm. The order makes only a small difference here because the error check is always measured at the fingertip; the bigger win came from measuring in object space at all. Production codecs search more globally than a single greedy pass.
3. **Contact check.** Compute the hand position in object space for both clips on the listed frames only and report the largest difference. It is the better acceptance test because the audience judges contact (is the hand on the cup?), not the whole motion: a 5 mm error during a wave is invisible, while 5 mm between a hand and a cup is a visible gap.

## Chapter 5

1. **Smooth the shudder** (run): the largest frame-to-frame pitch change falls from 4.04 degrees to 0.72 with the f = 2 Hz, ζ = 1, r = 0 follower.
2. **Wave gait** (run): at least 5 feet are planted at all times instead of 3. Each stance lasts 0.83 s instead of 0.5 s, so the feet travel further relative to the body: after the first steps, feet reach 0.24 m from their rest points instead of 0.16 m (the 0.45 m peak at the start comes from the feet beginning at rest). The legs need about 50% more reach, or the robot must walk more slowly in a wave gait, which is what insects do.
3. **Emergency step.** (Model answer, not run.) The shove carries every rest point 0.2 m sideways in two frames, so the feet planted at that moment end up far from their rest points; those already near the back of their stance cross 0.3 m and lift at once, out of turn, and the gait clock then pulls them back into rhythm over the next cycle (reset each early-lifted leg’s phase to the start of its swing). Without the rule those feet stay planted and the legs overstretch, which the IK shows as straight legs dragging. Log each out-of-turn lift to count them; the count depends on which tripod is in stance when the shove arrives.

## Chapter 6

1. **Your own compliance** (run): k = 0.973 makes PBD hang at 1.270 m at 30 Hz with 5 iterations, but the same k gives 1.071 m at 60 Hz. A tail tuned on the 30 fps platform is visibly stiffer at 60 fps unless the solver uses XPBD or a fixed simulation rate.
2. **Paint the goal** (run): with compliance rising from 0.01 at the root to 1.0 at the tip, the tip strays up to 34.6 cm from the animation, against 28.8 cm for a uniform 0.2: the root follows the keys tightly while the tip is freer than before. Painting lets the animator keep the tail’s base on the keys and the tip expressive.
3. **Stiffer bake** (run): with 16 length passes, segments stay between 9.00 and 9.13 cm and the baked bone tips are within 3.2 mm of the simulation (9.3 mm with 4 passes). The cost is four times the constraint work per substep.

## Chapter 7

1. **Critical step** (run): explicit PD stays stable up to about kₚ = 970 at 60 Hz. The estimate Δt < 2 / √(kₚ / I) alone allows about 5,200; the tighter real limit comes from the damping term, which also has to satisfy Δt · k_d / I < 2, and with critical damping (k_d = 2√(kₚ I)) that gives kₚ < I / Δt² ≈ 1,300. Stiffness and damping limits combine to the observed value.
2. **A child and a giant** (run): the push absorbed without stepping is the foot margin times √(g / z). Scaling the foot with height, the child (0.55 m) absorbs 0.26 m/s, the adult 0.33 m/s and the large creature (1.6 m) 0.44 m/s. The absolute push scales with the square root of size, so large creatures look steady and children stumble easily, as reference shows.
3. **Bracing** (run): leaning 2 cm back increases the margin to the toe from 10 cm to 12 cm, so the absorbable push rises from 0.33 to 0.40 m/s, about 20% more.

## Chapter 8

1. **Stretch budget** (run): the target is 0.75 m from the shoulder; with 4% stretch the arm reaches 0.593 m, so the hand still falls 15.7 cm short. Stretch hides small calibration errors, not large ones; for big misses move the clavicle or the body.
2. **Height and span** (run): body scale 1.81 / 1.64 = 1.104, arm scale 1.92 / 1.66 = 1.157. Scaled by the body scale only, the avatar’s arm is too short for this long-armed user’s straight reach, and the hand falls 30.2 mm short of the controller: the opposite failure to the chapter’s example.
3. **Body yaw.** Compute the hands’ forward direction (perpendicular to the line between the hands, pointing away from the head) when both hands are in front of the body; blend it with the head’s yaw; keep the body yaw unless the target differs by more than 30 degrees, then follow with a spring. Looking over the shoulder with hands at the sides, the hand term is unreliable, so ignore it (hands behind or beside the body), the head yaw exceeds the dead zone, and the body slowly turns toward the look, which is what people do if they keep looking; a short glance stays inside the dead zone and the body does not move.

## Chapter 9

1. **Clip spacing** (run): with a 10% play-rate limit, 4 clips cover 94%, 6 cover 98.3% and 8 (0.75 to 2.0 m/s) cover 99.4%. Halving the tolerance roughly doubles the library.
2. **Rows per frame**: 12,000 vertices need ⌈12,000 / 4,096⌉ = 3 rows per frame, so a 60-frame loop is 4,096 × 180 pixels, 5.6 MB in half-float RGBA (8 bytes a pixel).
3. **Turning crowds.** Treat speed and turn rate as a 2D grid: with ±20% on speed you need about three speeds (for example 1.0, 1.35, 1.75 m/s), and turn rate can be covered with straight, ±30 and ±60 degrees per second, so 3 × 5 = 15 clips, fewer if turns are mirrored (3 × 3 = 9 authored). Blend or switch between neighbouring turn clips on the shared beat.

## Chapter 10

1. **Condition and noise** (run): at a 0.85 mix the condition number falls from 43 to 13, and the temporal solver’s errors on jawOpen and mouthStretch fall from about 0.22 to 0.09. Here the per-shape prior makes them worse (0.13 and 0.17), because the data can now tell the shapes apart and the prior only biases the answer: priors help only where the data is ambiguous.
2. **One more landmark set** (run): with 20 landmarks that only mouthStretch moves, jawOpen and mouthStretch errors fall to 0.025 and 0.022. The condition number stays at 44 because the pucker and funnel pair is still ambiguous, and their errors stay near 0.2. The overall condition number hides which pair is the problem; inspect the smallest singular vectors to see which shapes they mix.
3. **Exclusive pair.** A penalty such as c · max(0, w_blink − 0.3) · max(0, w_wide − 0.3) is zero unless both shapes are above 0.3 at once. It is not quadratic or convex (it couples the two weights through a product of hinges), so it does not fit the simple projected-gradient form. Solve it with an iterative method that handles non-convex terms, or alternate: fix one weight, solve for the other, and repeat.

## Chapter 11

1. **Merge ranges**: merging gaps of up to two frames turns the spine report into one range, 90 to 111, while the foot report stays 41 to 48 and 131 to 132.
2. **Bone lengths.** In a rotation-only BVH, as in the listing, bones cannot change length, so the check can only fire on formats that store a translation per joint (many solvers export these) or on world positions computed from markers. The check itself: compute |knee − hip| and |ankle − knee| per frame, take the median of each, and flag frames that differ from it by more than 1%. A 3 cm stretch on a 0.45 m shin is 6.7%, far over the limit.
3. **Floor offset.** A take where the actor never stands on the floor (jumping between boxes, climbing, sitting on a stool) or where one foot is always raised breaks the assumption. Estimate the floor from the stage calibration or a separate standing take, or from the most common height of low ankle positions across many takes of the session (a histogram peak), not from one take’s minimum.

## Chapter 12

1. **Without the noise** (run): the one-step errors fall to 0.08 degrees for the network, the linear model still collapses (23 degrees of swing against 71), and the phase-conditioned network **explodes** (its legs swing through hundreds of degrees). Trained only on perfect data, it never saw a slightly wrong pose, so its own small errors take it somewhere it has no idea how to return from. Noise in the training data works as augmentation that teaches recovery; production systems add noise deliberately, or train on their own rollouts.
2. **Wrong clock** (run): with the phase advanced 15% too fast, the generated walk steps at about 1.5 cycles a second instead of 1.3, while the thigh swing stays at the speed-appropriate 69 degrees. The network follows the phase for timing and the speed for the shape of the step, so the character hurries with normal-length steps. The phase is a strong control, which is why games must drive it at the cadence their capture really has.
3. **Unseen and outside** (run): at 2.2 m/s the linear model collapses again (38 degrees of swing against 98), the network without phase keeps the swing but drifts out of time, and the phase network tracks within 4 degrees, because the extrapolation in this toy data is smooth. On real capture, extrapolation is far less reliable: a sprint is not a faster walk. A game that lets players outrun the data should clamp the model’s inputs to the trained range and get extra speed from procedural stride warping (Chapter 2), or capture the sprint.

## Chapter 13

1. **A stronger opinion** (run): with one time sample on frame 13 in `fix.usda`, the ball sits at the fixed position on frames 12, 13 and 14, and on every other frame. USD takes all of an attribute’s time samples from the strongest layer that has any; it does not merge samples frame by frame across layers. A fix layer must contain the whole curve (or use a different attribute, such as an extra translate op), which is a common surprise for animators coming from layered animation in DCC tools.
2. **Variants** (run): if the radius is still authored directly on the prim in the layout layer, the composed radius stays at 0.2 whatever variant is selected, because in USD’s strength order local opinions beat variant opinions in the same layer. After clearing the local radius, the layout layer alone shows 0.1 (small is the default selection) and the shot, selecting large, shows 0.3.
3. **Round trip at 30 fps** (run): Blender writes `timeCodesPerSecond = 30` and `framesPerSecond = 30`. A tool that assumes 24 plays the 24 time codes over one second instead of 0.8 seconds, 25% too slow, and anything synchronised by seconds (audio, other assets) drifts against it. Always read time codes per second from the file.

## Chapter 14

1. **Tolerance.** Use per-region tolerances: tight on the face and hands (0.5 mm or less, close-ups magnify), looser on the body (1 to 2 mm), loosest on parts covered by clothing or rarely seen (feet in boots, 3 to 5 mm). Weight production poses from close-up shots more heavily than range-of-motion extremes that never appear on screen.
2. **A fourth rule.** Count the vertex groups with non-zero weight for each vertex that belong to deform bones and report vertices above the limit. Adding a third deform bone and parenting with automatic weights makes some vertices near the joints take three influences, which the rule reports.
3. **Which shots?** For each shot, sample the elbow’s bend angle (and any other joint the change affects) over the shot’s frames, and find shots that reach the region of motion where the regression test showed the change (here, elbows bent beyond about 90 degrees). Rank them by how far into that region they go and how close the camera is to the arm, and review the top of the list first.

## Chapter 15

1. **The other direction** (run): 01:23:45;10 is frame 150,610, which converts back to 01:23:45;10. 00:02:00;00 is not a valid label: at minute 2 the labels ;00 and ;01 are skipped, so the frame after 00:01:59;29 is 00:02:00;02, and the conversion formula maps the invalid label onto a frame that already has another label.
2. **23.976.** The two rates differ by 24 − 24000/1001 = 0.024 frames a second, so they are a whole frame apart after about 41.7 seconds, well under a minute. This is why everything on a stage is genlocked.
3. **A 50 fps stage.** No. Drop-frame timecode exists only to make labels at the fractional NTSC rates (30000/1001 and multiples) match the clock. At exactly 50 fps, 50 labels a second count real time exactly.

## Chapter 16

The three exercises are open-ended. Good answers to the first name a measurable goal (for example, a specified reduction in locomotion foot sliding and authoring time), the capture budget and rights, the animator controls (tags, weights, overrides), the measures (Chapter 3’s cost logs, Chapter 11’s checks), a vertical slice on one character, and a fallback to the existing state machines until the new system has shipped once.
