# Chapter 13. Stylised 3D animation


For most of its history, 3D animation chased smooth, physically plausible motion. Since *Spider-Man: Into the Spider-Verse* (Sony Pictures Animation, 2018), studios have embraced the opposite as well: stepped timing, smears, held drawings, painterly rendering and graphic shapes taken from 2D. Films such as *The Mitchells vs. the Machines* (2021), *Puss in Boots: The Last Wish* (2022) and *Teenage Mutant Ninja Turtles: Mutant Mayhem* (2023) each built their own look on these ideas, and games have followed. This chapter covers the techniques and the judgement behind them.

## Ones, twos and mixing them

The first book explained animating on ones (a new pose every frame) and twos (every second frame held). In 2D, twos were partly an economy. In stylised 3D they are a choice: twos make motion feel graphic and handmade, and they sharpen poses because each one is held long enough to read. *Into the Spider-Verse* animated its main character on twos for much of the film and moved him onto ones as he grew in confidence, so the frame rate itself became part of the story.

The practical difficulty is that smooth 3D curves stepped mechanically look like a low frame rate, not like 2D. Two rules make the difference:

1. **Keep the extremes.** Every key pose must land on a held frame. Stepping blindly every second frame can skip the frame where the pose is strongest.
2. **Use ones where motion is fast**, twos (or threes) where it is slow. Fast actions on twos strobe; slow actions on ones lose the graphic feel.

The listing turns a smooth throw (a slow wind-up from frames 1 to 14, a fast throw from 14 to 20, a slow settle to 36) into stepped keys, choosing ones or twos by speed, always keeping the original keys, and flagging frames fast enough to need a smear.

```python
# stepped.py
def step_keys(obj, start, end, fast=0.12, smear=0.3, keep=()):
    """Rebuild obj's keys as held poses: on ones where it moves faster than `fast`
    metres per frame, on twos elsewhere. Frames in `keep` (the extremes) are always keyed."""
    pos = sample(obj, start, end)
    keyed, smears, f = [], [], start
    while f <= end:
        speed = (pos[min(f + 1, end)] - pos[f]).length
        keyed.append(f)
        if speed > smear:
            smears.append(f)
        step = 1 if speed > fast else 2
        if any(f < k < f + step for k in keep):
            step = 1                      # never step over an extreme
        f += step
    # ...remove the old F-curves, key each chosen frame, set CONSTANT interpolation
    return keyed, smears

keyed, smears = step_keys(ball, 1, 36, keep=original)
```

Output (run):

```text
original keys: [1, 14, 20, 36]
keyed frames: [1, 3, 5, 7, 9, 11, 13, 14, 15, 16, 17, 18, 19, 20, 22, 24, 26, 28, 30, 32, 34, 36]
smear candidates: [15, 16, 17, 18]
frame 9 x=-0.268, frame 10 x=-0.268 (held: True)
```

The wind-up and the settle are on twos, the throw is on ones, and frame 14, the extreme of the wind-up, is keyed even though the twos pattern would have skipped from 13 to 15. In the first version of this script, without the `keep` rule, it did exactly that and lost the pose the whole throw depends on. Frames 15 to 18 move more than 30 cm per frame and are flagged for smears.

In production, stepping is usually done on the rig’s controls in the final pass, with each control’s held frames chosen by hand from the script’s suggestion. Cameras usually stay on ones even when characters are on twos; a camera on twos makes the whole frame judder, though some stylised films step the camera deliberately for impact. Effects, crowds and background characters may run at their own rates.

## Smears, multiples and breaking the model

In 2D, very fast motion is drawn as a **smear** (the shape stretched along its path for one frame) or as **multiples** (several copies of a limb in one frame). Both read as speed and avoid strobing. In 3D they are built with rig and modelling tricks:

- **Stretch controls** that pull a limb or the whole body along the path for one or two frames, using the rig’s squash and stretch (Chapter 4).
- **Duplicated geometry** for multiples: copies of the arm, keyed visible for one frame, each at a different position along the arc.
- **Shape keys or lattice deformers** sculpted for a specific frame, often called “breaking the model”: a face pulled into a shape no rig control would make, held for a single frame.
- **Speed lines and painted effects** added in compositing or with Grease Pencil.

Smears are seen for a single frame at full speed, so judge them only in playback. A smear that looks grotesque on a paused frame is usually right.

## Posing for a graphic look

Stylised 3D borrows the 2D animator’s concern with **silhouette** and **line of action** even more strongly than realistic work does. Poses are pushed further, held longer and designed for the camera, with limbs cheated, scaled or bent in ways that would look broken from another angle. Rigs for this style give animators per-shot freedom: bendy limbs, scalable body parts, and controls that deform the character in camera space, so that a hand can be made bigger toward the lens without moving it.

## 2D in 3D: Grease Pencil and line work

Blender’s **Grease Pencil** draws 2D strokes in the 3D scene, with onion skinning, and can be layered over 3D characters or used for whole productions. Uses in stylised 3D include hand-drawn effects (smoke, impact stars, speed lines), drawn facial details and line art, and animated 2D elements that track 3D objects. Blender’s **Line Art** modifier generates stroke outlines from 3D geometry, which can then be drawn over or animated. Other packages and studio pipelines have equivalents; the important idea is that 2D elements are animated with 2D timing (often on twos or threes) even when the 3D under them is on ones.

## Rendering for style

Timing and rendering have to agree. Painterly or comic-book rendering with perfectly smooth motion looks like a filter; stepped motion with photoreal lighting looks like a dropped frame rate. Stylised productions develop the look and the timing together, with test shots that are judged as finished frames: non-photoreal shading (Blender’s EEVEE with shader-to-RGB setups, custom toon shaders), halftone or hatching textures, outlines, and deliberate choices about motion blur (usually none on twos, because blur on held frames looks like a mistake).

## Stylised animation in games

Games that adopt stepped timing must solve a problem films do not have: the game runs at 60 frames per second or more and the player controls the camera. Common solutions are stepping only the character’s animation (the engine samples the clip at 12 or 24 poses per second and holds), keeping the camera and the world smooth, and keeping input response on ones so control does not feel laggy even when the animation is on twos.

## Exercises

1. **Threes.** Add a third rate to `step_keys`: threes where the speed is below 0.03 m per frame. Print the new keyed frames for the same throw.
2. **Smear frames.** For the throw, plan the smear: which frame or frames get it, what shape each takes, and which rig controls or tricks you would use.
3. **A style bible.** Write a one-page style guide for a stylised short: default rate, when to go to ones, camera rate, smear rules, motion blur, and what animators may break on the model.
