# Chapter 9. Body mechanics II: weight, jumps, lifts and overlap


Audiences judge weight instinctively, so the fastest way to make animation look amateur is to get weight wrong: a character who lifts a heavy box like an empty one, or lands a jump without absorbing it. This chapter covers the mechanics that sell weight: balance, the jump, lifting and pushing, and the overlap and follow-through that make bodies feel like flesh rather than rigid parts.

## Balance and the centre of gravity

A standing character is balanced when its **centre of gravity** (COG, roughly just in front of the lower spine for an upright adult) sits over its **base of support**, the area between and under the feet. Look at any pose from the front and side: if a vertical line dropped from the COG falls outside the feet, the character must be moving, falling or holding on to something. This is why the rig’s torso or COG control is the most important control in body mechanics: animate it first.

- **Weight shift.** Before a character lifts a foot, the COG moves over the other foot. Skipping this weight shift is a classic mistake that makes characters look like puppets.
- **Leaning into force.** A character pushing a heavy object leans so the COG is well in front of the feet; a character pulling leans back. The angle tells the audience how heavy the object is.

## Anatomy of a jump

A jump has clear phases, each with a job:

| Phase | What happens | Timing guide at 24 fps (a standing jump of about 0.5 m) |
| --- | --- | --- |
| Anticipation | Crouch: knees bend, arms swing back, COG drops | 8 to 12 frames, slower for heavier characters |
| Push-off (take-off) | Legs extend explosively, arms swing up, the body stretches | 2 to 4 frames |
| Flight (airborne) | The COG follows a parabola; limbs can move but cannot change the path | Set by physics (below) |
| Landing (contact) | Feet touch, usually toes first then heels | 1 frame |
| Absorption (recoil) | Knees and hips bend to soak up the impact; the COG drops below the standing height | 3 to 8 frames |
| Recovery | The body rises back to standing, often with a small overshoot | 6 to 12 frames |

The flight phase is pure physics, and getting it right is the single biggest step towards a believable jump. Once the feet leave the ground, the COG travels on a parabola, rising and falling under gravity. For a jump that raises the COG by h metres, the time in the air is 2√(2h/g):

| COG rise | Time airborne | Frames at 24 fps |
| --- | --- | --- |
| 0.25 m | 0.45 s | about 11 |
| 0.5 m | 0.64 s | about 15 |
| 1.0 m | 0.90 s | about 22 |

In the Graph Editor the COG’s height curve during flight should look like an upside-down U: steep at take-off, flat at the top (the **apex**), steep again on the way down, with the same spacing on the way down as on the way up. Its forward motion is linear: once airborne, nothing pushes the character forward or slows it down (ignoring air resistance). Many floaty jumps come from Bezier eases that slow the forward motion before landing.

Stylised animation often extends the hang time near the apex for comedy or drama (the “hang” of a cartoon character before falling); do it on purpose, not by accident.

## Lifting and carrying

Weight in a lift comes from the preparation and the effort, not from the object.

1. **Approach and plan.** The character looks at the object and sets their feet.
2. **Get under it.** Bend the knees, keep the back straighter for a heavy object (or round it if the character is careless), and get the COG close to the object.
3. **The effort.** A heavy object does not move at first. The body strains: tension in the arms, a small push from the legs, hips rising before the object does. This delay is what sells the weight.
4. **The lift.** The object rises slowly, with the legs doing most of the work and the body leaning back to counterbalance.
5. **Carry.** The character’s COG shifts to balance the combined weight; walks become shorter, wider and slower, with more bounce in the knees.

If the object is light, the opposite: little preparation, quick motion, and a small overshoot when the character expects something heavier. Contrast is a great storytelling tool: a character who prepares for a heavy lift and finds the box empty will throw it upwards.

## Pushing and pulling

A push has a lean, a pause where force builds but nothing moves (the effort), a breakaway when the object starts moving, and a stagger or adjustment when it moves suddenly. Feet must grip: during the effort phase the feet are planted, the legs are angled, and the push comes from the legs through a straight-ish back.

## Overlap and follow-through on bodies

Chapter 1 introduced the principle; here is the practical method. Think of the body as a chain of masses connected by joints, each one starting and stopping a little after the one that drives it.

- **Drive from the hips.** The hips (COG) start the motion. The spine follows a frame or two later, then the chest, the neck and the head.
- **Arms trail.** In a turn or stop, the upper arm lags the shoulder, the forearm lags the upper arm, and the hand lags the forearm.
- **Loose parts flop.** Hair, tails, ears, clothing and soft flesh continue past the stop and settle with a decaying wave.
- **Offset, then fix.** In the Dope Sheet, select the keys of a downstream control and slide them 1 to 3 frames later. Then fix the poses at the start and end, because offsetting moves them too.

For chains such as tails, the quick method is to animate the base control and offset each subsequent control by one or two frames, which produces a wave travelling down the chain. Chapter 13 automates this with Python, and physics tools (third-party Blender add-ons such as Wiggle Bones, cloth and soft-body simulation, and the spring-bone and jiggle systems built into game engines) can handle secondary motion, especially in games where it must react to gameplay.

## Exercises

1. **Airtime.** A character’s COG rises 0.8 m in a jump. How many frames at 24 fps should it stay in the air?
2. **Check the apex.** Animate a ball jumping over a wall. Turn on its motion path and confirm the arc is a symmetrical parabola with even forward spacing.
3. **Heavy and light.** Animate the same character picking up two identical-looking boxes, one empty and one full of books, so a viewer can tell which is which.
4. **Tail wave.** Animate a five-control tail where only the base is keyed by hand and each other control copies it with a 2-frame delay.
