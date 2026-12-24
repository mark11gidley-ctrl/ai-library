# Chapter 3. Timing and spacing


Timing is how many frames an action takes; spacing is how far the object travels from one frame to the next. Together they create the illusion of weight, force and emotion, and getting them right matters more than any amount of polish. A perfectly modeled character with poor timing looks dead; a grey box with great timing looks alive.

## Frame rates

The frame rate sets how many images make one second, and so how many frames you have to work with.

| Medium | Usual rate | Notes |
| --- | --- | --- |
| Feature film and most animation | 24 fps | The traditional standard; most timing charts and rules of thumb assume it |
| European broadcast | 25 fps | PAL regions |
| North American broadcast and web video | 30 fps (29.97) | NTSC regions, most online video |
| Games | 30 or 60 fps playback | Animation clips are usually authored at 30 fps and sampled or interpolated by the engine at the game’s frame rate |

Set the frame rate before you animate (Blender: Output Properties ▸ Format ▸ Frame Rate). Changing it afterwards moves every key to a different time, and Blender’s Time Stretching options only remap playback, not your keys. If a client asks for a different rate later, scale the keys in the Dope Sheet by the ratio (for 24 to 30 fps, scale by 1.25) and then snap them to whole frames.

## Timing: the number of frames

The same move with different timing tells different stories:

| Frames at 24 fps | Duration | Reads as |
| --- | --- | --- |
| 2 to 3 | 0.1 s | A snap, a flinch, a hit |
| 6 | 0.25 s | A quick, decisive move |
| 12 | 0.5 s | A normal, comfortable move |
| 24 | 1 s | Slow, careful or heavy |
| 48+ | 2 s or more | Lazy, exhausted, dreamy or enormous |

Weight lives in timing. Heavy objects take longer to start and stop. A bowling ball and a beach ball dropped from the same height fall at almost the same rate (air resistance aside), but the bowling ball hardly bounces and the beach ball bounces high and floats, so their timing after the first contact is completely different.

Useful physics for timing a fall: an object dropped from rest falls h = ½ g t² metres in t seconds, with g = 9.81 m/s². A 1 m fall takes about 0.45 s, roughly 11 frames at 24 fps. A 4 m fall takes about 0.9 s, roughly 22 frames. Because the time grows with the square root of the height, a fall four times higher takes only twice as long. When a jump or drop feels floaty, check it against this.

## Spacing: the distance per frame

Spacing is where the illusion of acceleration comes from. Close spacing means slow motion; wide spacing means fast motion.

Animators plan spacing with a **spacing chart** (also called a timing chart): a line between two keys with tick marks showing where each in-between frame falls. A chart with ticks bunched near the first key is a slow out (ease out of the start); bunched near the second key is a slow in.

```text
Even (linear)      1 |---|---|---|---|---|---| 7
Slow out of 1      1 ||-|--|---|----|-----| 7
Slow in to 7       1 |-----|----|---|--|-|| 7
Slow out and in    1 ||-|---|-----|---|-|| 7
```

In 3D you rarely draw these charts, because the Graph Editor shows them: the steepness of the F-curve is the spacing. But the charts are still the clearest way to plan motion and to talk about it with other animators.

## The favouring rule

Spacing does not have to split evenly around a breakdown. A **breakdown** is the key pose between two extremes that defines *how* you get from one to the other. Placing it closer to the first key (favouring the first) makes the move start slow and finish fast; favouring the second makes it start fast and settle. The quick way to apply this in Blender is to select the breakdown key and use Blend to Neighbor in the Graph Editor (Key ▸ Blend ▸ Blend to Neighbor), dragging towards the key you want to favour.

## Holds

A character who stops completely looks like a statue, because in life nothing is perfectly still. Animators use a **moving hold**: the pose drifts slightly (typically 5 to 10 percent of the motion that led into it) over the length of the hold, so the character stays alive. In the Graph Editor a moving hold is a curve that keeps a gentle slope or a soft drift instead of going flat.

How long to hold depends on the audience: a pose needs about 6 to 8 frames at 24 fps (a quarter to a third of a second) before the eye registers it, and an important storytelling pose often needs 12 frames or more.

## Ones, twos and stepped timing

Hand-drawn animation is often drawn **on twos**, one new drawing every two frames, giving 12 images a second. 3D animation is almost always on ones, because the computer interpolates every frame. Some stylised productions animate on twos in 3D to get a hand-crafted feel, mixing ones for fast action and twos for slower motion. In Blender, the Stepped Interpolation F-curve modifier gives you this effect without changing your keys (set Step Size to 2).

## Timing for games

Game animation has extra constraints, covered fully in chapter 14:

1. **Responsiveness beats realism.** An attack whose anticipation lasts 12 frames feels sluggish to a player who pressed the button. Game animators often shorten anticipation to 2 to 4 frames and put the drama into the follow-through instead, after the gameplay has already responded.
2. **Cycles must loop.** A walk or idle has to end exactly where it starts, with matching curve slopes.
3. **Designers set the speed.** A run cycle’s stride must match the character’s movement speed in the game, or the feet slide.

## Exercises

1. **Fall timing.** How many frames at 24 fps does a 2 m fall from rest take? At 30 fps?
2. **Spacing chart.** Draw spacing charts for a car pulling away from a traffic light and a car braking to a stop at one.
3. **Weight study.** Animate three balls bouncing across the screen: a bowling ball, a tennis ball and a balloon. Use only timing and spacing, no squash and stretch, and ask a friend to identify each.
