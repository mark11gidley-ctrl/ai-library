# Chapter 1. The twelve principles in 3D


The twelve principles of animation are a checklist for believable motion, and every one of them still applies in 3D, though several work differently when the computer fills in the frames for you. Disney animators Frank Thomas and Ollie Johnston set them down in *The Illusion of Life: Disney Animation* (1981), distilled from decades of hand-drawn work. Software has changed how you apply them, not whether you need them. A 3D program interpolates between your keys with perfect smoothness, and perfect smoothness is the enemy: left alone it produces motion that is floaty, even and lifeless. The principles are how you fight that.

## 1. Squash and stretch

A body’s shape changes as forces act on it, while its volume stays about the same. A ball squashes on impact and stretches as it falls fast. A face stretches in surprise and squashes in a wince.

**In 3D:** scale the object non-uniformly while preserving volume: if you scale Z to 0.7, scale X and Y up to about 1.2 (since 0.7 × 1.2 × 1.2 ≈ 1.0). On characters you get squash and stretch from the rig: stretchy IK limbs, spine bones that scale, and face controls. Realistic styles use it sparingly, as flesh compressing on a landing or cheeks bunching in a smile. Cartoon styles push it hard.

## 2. Anticipation

Before a major action, a smaller action in the opposite direction prepares the audience. A character crouches before a jump and draws back a fist before a punch.

**In 3D:** anticipation is usually a key you add before the main action, moving the opposite way. It also has a storytelling job: it tells the viewer where to look. The bigger and faster the action, the more anticipation it needs to read.

## 3. Staging

Present each idea so it is unmistakable: one clear action, seen from the angle that shows it best, without competing motion.

**In 3D:** staging is the camera, the silhouette and the timing of who moves when. Because you can orbit the viewport, it is easy to animate a pose that reads from your working angle but not from the shot camera. Always judge poses through the shot camera, and check silhouettes by viewing the character as a flat black shape (chapter 4 shows how).

## 4. Straight ahead and pose to pose

Straight ahead means animating frame after frame from the start; pose to pose means planning key poses first and filling in between.

**In 3D:** pose to pose is the default because the curves fill the in-betweens. Straight ahead survives in layered work: animating a tail, hair or a flag frame by frame after the body is done, and in simulations. Most professionals use a hybrid: pose to pose for the body, then straight-ahead passes for overlap.

## 5. Follow-through and overlapping action

Parts of a body do not start and stop together. Loose parts keep moving after the main mass stops (follow-through), and different parts move at different times (overlap).

**In 3D:** the most common beginner fault is that every control is keyed on the same frames, so the whole character starts and stops as a block. The fix is offsetting: shift the keys of the arms, head, tail or clothing a few frames later than the hips. Chapter 9 covers this in detail, and chapter 13 shows how to automate it with Python and with physics.

## 6. Slow in and slow out

Objects take time to accelerate and decelerate, so more frames cluster near the start and end of a move.

**In 3D:** Bezier interpolation gives you slow in and slow out by default, on every key. That sounds helpful but is a trap, because now *everything* eases, including impacts that should be sudden and holds that should settle. You will spend much of your time removing easing where it does not belong. Chapter 2 shows how in the Graph Editor.

## 7. Arcs

Most natural motion travels along curved paths: the swing of an arm, the bob of a head, the toss of a ball.

**In 3D:** interpolation moves things in straight lines between keys unless you plan otherwise, and rotation of a chain of joints produces arcs only at the end of the chain. Turn on motion paths (Blender: Object or Pose ▸ Motion Paths) to see the trail of a hand, foot or nose, and fix kinks, wobbles and straight segments until the path is smooth.

## 8. Secondary action

A secondary action supports the main one and adds character: a character whistles while walking, or adjusts their glasses while thinking.

**In 3D:** add secondary action after the primary motion works, as its own pass, and keep it subordinate. If it draws the eye away from the main idea, it is too big.

## 9. Timing

The number of frames an action takes defines its weight, mood and meaning. The same move done in 6 frames reads as a snap; done in 24 it reads as a lazy drift.

**In 3D:** timing is where you place keys on the timeline. Chapter 3 is about timing and its partner, spacing.

## 10. Exaggeration

Push poses and motion beyond reality so that they read clearly. This is not the same as cartoonishness: even realistic film animation exaggerates slightly, because a literal copy of reality looks dull on screen.

**In 3D:** exaggerate key poses, the size of anticipations and the contrast in timing. Motion capture is often exaggerated in cleanup for exactly this reason (chapter 12).

## 11. Solid drawing

In 2D this meant drawing forms with volume and weight. In 3D the model has volume for free, so the principle becomes **solid posing**: avoid twinning (left and right limbs doing the same thing at the same time), avoid poses that are flat to the camera, give the spine a line of action, and keep weight balanced over the support.

## 12. Appeal

Appeal is the quality that makes the audience want to watch: clear design, readable poses and a personality. Villains need appeal too.

**In 3D:** appeal comes from strong silhouettes, asymmetry, simple shapes and specific choices. A generic pose has no appeal; a pose that tells you who this character is does.

## How the principles map to 3D tools

| Principle | Main 3D tool or technique |
| --- | --- |
| Squash and stretch | Non-uniform scale, stretchy IK, face and spine controls |
| Anticipation | Keys before the main action, moving the opposite way |
| Staging | Shot camera, silhouette checks, scene layout |
| Straight ahead and pose to pose | Blocking keys, then layered straight-ahead passes |
| Follow-through and overlap | Offsetting keys in the Dope Sheet, physics, procedural lag |
| Slow in and slow out | Interpolation and handles in the Graph Editor |
| Arcs | Motion paths, IK and FK choices |
| Secondary action | A separate layer or pass after the primary motion |
| Timing | Key placement on the timeline |
| Exaggeration | Pushed poses and timing contrast |
| Solid drawing | Posing for silhouette, balance and asymmetry |
| Appeal | Character design, clear and specific choices |

## Exercises

1. **Principle spotting.** Watch a one-minute clip from any animated feature. Write down one example of each principle with its timestamp.
2. **Volume check.** A ball squashes to 0.6 of its height on impact. What X and Y scale keep its volume constant?
3. **Twinning hunt.** Pose a character in a relaxed standing pose with no twinning: no limb mirrors its partner, the hips and shoulders tilt against each other, and the weight sits over one foot. List the four changes you made from the default rest pose.
