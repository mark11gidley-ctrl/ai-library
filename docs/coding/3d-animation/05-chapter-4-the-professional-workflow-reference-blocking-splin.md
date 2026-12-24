# Chapter 4. The professional workflow: reference, blocking, splining, polish


Professional animators work in passes, each one locking in a different decision, so that the expensive work of polishing is never wasted on a shot whose timing or poses will change. The passes have names that every studio uses, and directors review your work at each one. This chapter walks through them in order.

| Pass | Main question | Interpolation | Typical share of shot time |
| --- | --- | --- | --- |
| 1. Planning and reference | What happens, and what does it really look like? | None | 10 to 15 percent |
| 2. Blocking | Are the story poses and timing right? | Constant (stepped) | 25 to 30 percent |
| 3. Blocking plus | Does the motion work between poses? | Constant, with breakdowns and in-betweens added | 15 percent |
| 4. Splining | Is the motion smooth and correct? | Bezier | 20 percent |
| 5. Polish | Is every detail alive? | Bezier, refined | 20 to 30 percent |

The percentages are a guide for a character shot, not a rule; studios and shots vary.

## 1. Planning and reference

No good animator keys from imagination alone. Before touching the computer:

1. **Understand the shot.** What does the character want? What changes from the start of the shot to the end? What is the one idea the audience must take away?
2. **Shoot reference.** Film yourself acting the shot several times, varying the choices. Phone video is fine. Watch it frame by frame and note the key poses and their frame numbers.
3. **Gather external reference.** For actions you cannot perform (a horse gallop, a sword fight, a fall from height), collect footage. Sports and documentary footage are excellent; other animated films are useful for style but are someone else’s choices, so do not copy them.
4. **Thumbnail.** Draw tiny stick-figure sketches of the key poses. Drawing skill does not matter; clarity of idea does.

In Blender, load reference video into the scene as a **reference image empty** or a camera background (Camera Properties ▸ Background Images, with a Movie Clip source) so you can scrub it next to your character. Keep the reference at the same frame rate as the scene.

## 2. Blocking

Blocking establishes the **key poses** (the storytelling poses: the extremes of each action) and their timing. Set every key with **constant interpolation** so the character snaps from pose to pose. This forces everyone, you and the director, to judge only poses and timing, without the distraction of computer-generated in-betweens.

Rules for good blocking:

- **Key every control on every key pose.** If you key only what moved, splining later produces drifting and unwanted interpolation. In Blender, select all controls and insert keys on the whole character (with the pose controls selected, press I in the viewport).
- **Work in silhouette.** A good pose reads as a flat black shape. One way to check in Blender: set the viewport to Solid shading with Flat lighting and a single dark object colour, against a light background. Arms pressed against the body, overlapping limbs and front-on views all hide the pose.
- **Find the line of action.** A strong pose has a single dominant curve running through the spine and limbs. A straight, stiff spine is the most common weakness in beginner poses.
- **Show the director a pose test.** Play the blocking at full speed. If the story is not clear in stepped blocking, splining will not fix it.

## 3. Blocking plus

Add **breakdowns** (the poses that define how the character moves between keys) and some **in-betweens** (frames that control spacing). By the end, there should be a key every 2 to 4 frames, still stepped. This is where arcs, overlap and anticipation are planned. A shot that looks good in blocking plus will spline easily; a shot with gaps of 12 frames between keys will turn to mush.

## 4. Splining

Switch all keys to Bezier (select all keys, T ▸ Bezier). The first playback is always disappointing: motion floats, things drift through the floor, and holds slide. That is normal. Fix it methodically:

1. **Holds:** make sure poses that should be still are held, using copies of keys and moving holds (chapter 3).
2. **Contacts:** feet, hands and props that touch something must not slide. Check every contact in the Graph Editor: the curve should be flat while the contact is planted.
3. **Timing:** check that splining has not changed your timing; Bezier eases often make actions feel slower than in blocking.
4. **Arcs:** turn on motion paths for hands, feet, head and hips, and smooth any kinks.
5. **Curves:** clean up overshoots and unwanted bumps in the Graph Editor.

Many animators prefer to spline by first converting to linear, which keeps spacing honest, and then adding eases by hand where they belong.

## 5. Polish

Polish adds the details that make motion feel alive: overlap and follow-through on hair, clothing and loose parts; finger poses; eye darts and blinks; small weight shifts; breathing; contact compression. Work from big to small: body, then head, then arms, then hands, then face and fingers. Check every frame of fast actions individually; a single bad frame in a fast move is invisible at speed but can make the whole move feel wrong.

## Reviews and notes

At each stage you show the shot to a supervisor or director and get **notes**. Professional habits that make reviews productive:

- Show the shot through the shot camera, at full frame rate, with sound if it has dialogue. In Blender use View ▸ Viewport Render Animation for a quick playblast.
- Address every note and keep a list. If you disagree with a note, try it anyway, then show both versions.
- Never polish before blocking is approved. The most expensive mistake in animation is polishing a shot whose story changes.

## Working with layers

Non-destructive layering lets you add a change on top of existing animation without editing the original keys. In Blender, the **NLA Editor** (Non-Linear Animation) stacks action strips with blend modes such as Replace, Add and Combine, so you can put a breathing cycle or a head adjustment on a layer above the body animation. Maya calls this Animation Layers; MotionBuilder and game engines call it additive animation. Blender is also developing layered actions inside the action itself (the reason actions gained slots in 4.4), though as of 5.3 the NLA remains the main layering tool for animators.

## Exercises

1. **Reference to thumbnails.** Film yourself picking up a heavy box. Find the 4 to 6 key poses and write down their frame numbers.
2. **Silhouette test.** Block those poses on a rig, then check each in silhouette. Fix any pose where a limb disappears into the body.
3. **Blocking plus.** Add breakdowns until no gap between keys is more than 4 frames, then spline and list the three biggest problems you had to fix.
