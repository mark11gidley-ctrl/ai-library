# 3D Animation: From First Keyframe to Demo Reel

A companion to the Blender books in the library · Dec 24, 2026

## Preface

Animation is the craft of making an audience believe that something has weight, intent and a mind of its own. This book teaches that craft in 3D, from the first keyframe you set to the reel you send a studio. It covers the art (the principles, timing, body mechanics and acting) and the technology (rigs, curves, motion capture, scripting and game engines) side by side, because a working animator needs both every day.

### Who it is for

1. **Beginners** who know their way around a 3D program and want to make things move well, not just move.
2. **Game developers** who need characters, props and cameras that feel alive inside an engine.
3. **Artists who model and rig** and want to understand what animators need from their work.
4. **Readers of the library’s Blender books**, *Blender for Game Developers* and *Advanced Blender for Game Developers*, who want to go deeper on performance and motion.

### How it fits with the Blender books

The two Blender books in this library teach the tool: modeling, materials, rigging setups, actions, export pipelines and production scripting. This book teaches the discipline that sits on top of the tool. Where a Blender book already covers a technical step in depth, this book summarises it and points you there, and spends its pages on what those books leave out: why a pose reads, why a walk feels heavy, how to plan a shot and how to judge your own work.

| If you want to learn | Read |
| --- | --- |
| The Blender interface, modeling, UVs, materials | *Blender for Game Developers* |
| Building a production control rig, correctives, slotted action libraries, export validation | *Advanced Blender for Game Developers*, chapters 11 to 13 and 18 |
| How to make motion convincing, and the full path from idea to finished shot | This book |

### Tools and versions

The main tool is **Blender 5.3**, the current release as of December 2026, with notes for Blender 5.2, the long-term support release. Blender is free, runs on every desktop platform and has a complete animation toolset, so anyone can follow every exercise. The ideas are not Blender-specific. Keys, curves, rigs, constraints and layers work the same way in Autodesk Maya, 3ds Max, Cinema 4D and Houdini, and the studios that hire animators mostly use Maya. Each chapter notes where the terms differ, and Appendix B is a translation table between the programs.

The game chapters target **Unity 6**, **Godot 4** and **three.js**, the three engines covered elsewhere in the library.

### How the code was tested

The scripted chapters (13 to 15, and smaller listings elsewhere) were run with the `bpy` module, Blender packaged as a Python module, on Python 3.13, and the outputs shown are from those runs. A few things could not be run in that environment and are marked where they appear: anything that needs Blender’s interface or a GPU, and code for Unity, Godot and three.js. The figures were made from the same scripts: Figure 2.1 is a Cycles render from Blender and Figure 8.1 plots the walk cycle’s curves.

### How to use this book

Read Part I in order: every later chapter assumes its vocabulary. After that, the parts stand alone. Each chapter ends with exercises, and Appendix A has worked solutions. Do the exercises with a timer and a mirror nearby. Animation is learned with your hands and your eyes, and the single most useful habit you can build is acting out a motion yourself before you key it.

| Part | Chapters | What you learn |
| --- | --- | --- |
| I. Foundations | 1 to 4 | The principles, keys and curves, timing and spacing, and the studio workflow |
| II. Rigging | 5 to 7 | Skeletons, skinning, IK/FK, control rigs, shape keys and faces |
| III. Performance | 8 to 10 | Walks, runs, weight, jumps, acting and lip sync |
| IV. Camera and capture | 11 to 12 | Cinematography and motion capture cleanup |
| V. Technical animation | 13 to 15 | Python-driven animation, game animation systems and engine export |
| VI. Finishing | 16 to 17 | Rendering, compositing and building a reel |

## Chapter 1. The twelve principles in 3D

The twelve principles of animation are a checklist for believable motion, and every one of them still applies in 3D, though several work differently when the computer fills in the frames for you. Disney animators Frank Thomas and Ollie Johnston set them down in *The Illusion of Life: Disney Animation* (1981), distilled from decades of hand-drawn work. Software has changed how you apply them, not whether you need them. A 3D program interpolates between your keys with perfect smoothness, and perfect smoothness is the enemy: left alone it produces motion that is floaty, even and lifeless. The principles are how you fight that.

### 1. Squash and stretch

A body’s shape changes as forces act on it, while its volume stays about the same. A ball squashes on impact and stretches as it falls fast. A face stretches in surprise and squashes in a wince.

**In 3D:** scale the object non-uniformly while preserving volume: if you scale Z to 0.7, scale X and Y up to about 1.2 (since 0.7 × 1.2 × 1.2 ≈ 1.0). On characters you get squash and stretch from the rig: stretchy IK limbs, spine bones that scale, and face controls. Realistic styles use it sparingly, as flesh compressing on a landing or cheeks bunching in a smile. Cartoon styles push it hard.

### 2. Anticipation

Before a major action, a smaller action in the opposite direction prepares the audience. A character crouches before a jump and draws back a fist before a punch.

**In 3D:** anticipation is usually a key you add before the main action, moving the opposite way. It also has a storytelling job: it tells the viewer where to look. The bigger and faster the action, the more anticipation it needs to read.

### 3. Staging

Present each idea so it is unmistakable: one clear action, seen from the angle that shows it best, without competing motion.

**In 3D:** staging is the camera, the silhouette and the timing of who moves when. Because you can orbit the viewport, it is easy to animate a pose that reads from your working angle but not from the shot camera. Always judge poses through the shot camera, and check silhouettes by viewing the character as a flat black shape (chapter 4 shows how).

### 4. Straight ahead and pose to pose

Straight ahead means animating frame after frame from the start; pose to pose means planning key poses first and filling in between.

**In 3D:** pose to pose is the default because the curves fill the in-betweens. Straight ahead survives in layered work: animating a tail, hair or a flag frame by frame after the body is done, and in simulations. Most professionals use a hybrid: pose to pose for the body, then straight-ahead passes for overlap.

### 5. Follow-through and overlapping action

Parts of a body do not start and stop together. Loose parts keep moving after the main mass stops (follow-through), and different parts move at different times (overlap).

**In 3D:** the most common beginner fault is that every control is keyed on the same frames, so the whole character starts and stops as a block. The fix is offsetting: shift the keys of the arms, head, tail or clothing a few frames later than the hips. Chapter 9 covers this in detail, and chapter 13 shows how to automate it with Python and with physics.

### 6. Slow in and slow out

Objects take time to accelerate and decelerate, so more frames cluster near the start and end of a move.

**In 3D:** Bezier interpolation gives you slow in and slow out by default, on every key. That sounds helpful but is a trap, because now *everything* eases, including impacts that should be sudden and holds that should settle. You will spend much of your time removing easing where it does not belong. Chapter 2 shows how in the Graph Editor.

### 7. Arcs

Most natural motion travels along curved paths: the swing of an arm, the bob of a head, the toss of a ball.

**In 3D:** interpolation moves things in straight lines between keys unless you plan otherwise, and rotation of a chain of joints produces arcs only at the end of the chain. Turn on motion paths (Blender: Object or Pose ▸ Motion Paths) to see the trail of a hand, foot or nose, and fix kinks, wobbles and straight segments until the path is smooth.

### 8. Secondary action

A secondary action supports the main one and adds character: a character whistles while walking, or adjusts their glasses while thinking.

**In 3D:** add secondary action after the primary motion works, as its own pass, and keep it subordinate. If it draws the eye away from the main idea, it is too big.

### 9. Timing

The number of frames an action takes defines its weight, mood and meaning. The same move done in 6 frames reads as a snap; done in 24 it reads as a lazy drift.

**In 3D:** timing is where you place keys on the timeline. Chapter 3 is about timing and its partner, spacing.

### 10. Exaggeration

Push poses and motion beyond reality so that they read clearly. This is not the same as cartoonishness: even realistic film animation exaggerates slightly, because a literal copy of reality looks dull on screen.

**In 3D:** exaggerate key poses, the size of anticipations and the contrast in timing. Motion capture is often exaggerated in cleanup for exactly this reason (chapter 12).

### 11. Solid drawing

In 2D this meant drawing forms with volume and weight. In 3D the model has volume for free, so the principle becomes **solid posing**: avoid twinning (left and right limbs doing the same thing at the same time), avoid poses that are flat to the camera, give the spine a line of action, and keep weight balanced over the support.

### 12. Appeal

Appeal is the quality that makes the audience want to watch: clear design, readable poses and a personality. Villains need appeal too.

**In 3D:** appeal comes from strong silhouettes, asymmetry, simple shapes and specific choices. A generic pose has no appeal; a pose that tells you who this character is does.

### How the principles map to 3D tools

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

### Exercises

1. **Principle spotting.** Watch a one-minute clip from any animated feature. Write down one example of each principle with its timestamp.
2. **Volume check.** A ball squashes to 0.6 of its height on impact. What X and Y scale keep its volume constant?
3. **Twinning hunt.** Pose a character in a relaxed standing pose with no twinning: no limb mirrors its partner, the hips and shoulders tilt against each other, and the weight sits over one foot. List the four changes you made from the default rest pose.

## Chapter 2. Keyframes, interpolation and the Graph Editor

A keyframe stores a value at a frame; the curve between keys decides everything the audience sees between them, so learning to read and shape curves is the core technical skill of 3D animation. This chapter covers what a key is, the three editors you use to manage keys, the interpolation types, Bezier handles, and the curve shapes every animator learns to recognise.

### Keys, channels and actions

Any animatable property (location X, a bone’s rotation, a light’s strength, a shape key’s value) is a **channel**. Setting a key on a channel stores its value at the current frame. The sequence of keys on one channel forms an **F-curve** (function curve): value on the vertical axis, time on the horizontal.

Blender groups F-curves into an **action**, a reusable data block that holds all the animation for one character or object. Since Blender 4.4, actions have **slots**, so one action can hold animation for several data blocks at once, such as a character’s armature and its face shape keys. *Advanced Blender for Game Developers* (chapter 13) covers slotted action libraries for games; for now, think of an action as “one take”.

| Term | Blender | Maya | 3ds Max |
| --- | --- | --- | --- |
| Curve of one channel | F-curve | Animation curve | Function curve |
| Curve editor | Graph Editor | Graph Editor | Curve Editor |
| Key overview | Dope Sheet | Dope Sheet | Dope Sheet |
| Reusable clip | Action | Clip (Time Editor or Trax) | Motion clip (Motion Mixer) |

### The three editors

1. **Timeline.** A strip of frame numbers with the keys of the selected objects. Use it for playback and quick key moves.
2. **Dope Sheet.** Every key as a diamond, one row per channel, with no values shown. This is where you control **timing**: select keys and slide them earlier or later, scale groups of keys to speed up an action, and offset parts against each other.
3. **Graph Editor.** Every F-curve as a curve, with values. This is where you control **spacing**: the shape of the motion between keys.

A practical rule: block timing in the Dope Sheet, shape motion in the Graph Editor, and never try to do both at once.

### Interpolation

Interpolation is the rule that fills values between two keys. Blender offers three families (set with T in the Graph Editor):

| Mode | What it does | Use it for |
| --- | --- | --- |
| Constant | Holds the value until the next key, then jumps | Blocking (chapter 4), on/off switches, stepped visibility |
| Linear | A straight line, constant speed | Mechanical motion, cycles that must not ease, some impacts |
| Bezier | A smooth curve shaped by two handles per key | Almost all finished animation |
| Easing presets (Sine, Quad, Cubic, Quart, Quint, Expo, Circ) | Mathematical ease curves with ease in, ease out or both | Motion graphics, falling objects, UI |
| Dynamic presets (Back, Bounce, Elastic) | Overshoot, bounce or spring built into the curve | Quick motion graphics; rarely character work |

The script below keys a ball drop and prints its height at every second frame from the top (frame 1) to the impact (frame 13) under three interpolations. It uses Blender 5.x’s API, where F-curves live in a channelbag for the action slot rather than directly on the action.

```python
import bpy
from bpy_extras import anim_utils

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = 24
scene.frame_start, scene.frame_end = 1, 25

bpy.ops.mesh.primitive_uv_sphere_add(radius=0.5)
ball = bpy.context.active_object
ball.name = "Ball"

# Drop from 4 m, hit the ground on frame 13, back up on 25
for frame, z in [(1, 4.0), (13, 0.5), (25, 4.0)]:
    ball.location.z = z
    ball.keyframe_insert(data_path="location", index=2, frame=frame)

action = ball.animation_data.action
slot = ball.animation_data.action_slot
bag = anim_utils.action_get_channelbag_for_slot(action, slot)
fc = bag.fcurves.find("location", index=2)
print("action:", action.name, "| slot:", slot.identifier, "| keys:", len(fc.keyframe_points))

def sample(label):
    vals = [round(fc.evaluate(f), 2) for f in range(1, 14, 2)]
    print(f"{label:<10}", vals)

sample("BEZIER")
for kp in fc.keyframe_points:
    kp.interpolation = 'LINEAR'
sample("LINEAR")
# A bounce: slow at the top, fast at the ground
kp_top, kp_hit, kp_top2 = fc.keyframe_points
kp_top.interpolation = 'QUAD'; kp_top.easing = 'EASE_IN'
kp_hit.interpolation = 'QUAD'; kp_hit.easing = 'EASE_OUT'
sample("QUAD")
```

```text
action: BallAction | slot: OBBall | keys: 3
BEZIER     [4.0, 3.74, 3.09, 2.25, 1.41, 0.76, 0.5]
LINEAR     [4.0, 3.42, 2.83, 2.25, 1.67, 1.08, 0.5]
QUAD       [4.0, 3.9, 3.61, 3.12, 2.44, 1.57, 0.5]
```

Read the numbers as spacing. Bezier eases out of the top *and into the ground*, so the last two-frame step is only 0.26 m: the ball slows down before it hits, which is physically wrong and reads as soft. Linear moves the same 0.58 m every two frames, which reads as mechanical. Quad ease-in accelerates the whole way down, ending with a 1.07 m step into the ground, which is what gravity does. The same three keys produce three different personalities.

![The ball's position on every second frame from the top (frame 1) to the ground (frame 13) under three interpolations](images/3d-animation/fig_spacing.png)

*Figure 2.1. The heights printed by the script, rendered in Blender as one ball per two frames. Bezier bunches the balls at both ends, so the ball slows before it hits; Linear spaces them evenly; Quad ease-in spreads them wider and wider as the ball accelerates into the ground.*

### Bezier handles

Each Bezier key has two handles that set the slope (speed) and curvature on either side. Handle types:

| Handle type | Behaviour | When to use |
| --- | --- | --- |
| Auto Clamped (default) | Smooth, and flattens at peaks and valleys so the curve never overshoots the key | General starting point |
| Auto | Smooth through the key, may overshoot | Rarely; can cause unwanted drift |
| Aligned | Two handles stay in a straight line but can have different lengths | Smooth keys you want to shape by hand |
| Free | Handles move independently, giving a sharp corner | Impacts, direction changes, the bottom of a bounce |
| Vector | Each handle points at its neighbour key, giving straight segments | Mechanical motion, sharp contacts |

The bottom of a bounce is the textbook case for **broken** (free or vector) handles: the curve should come in steep and leave steep, forming a sharp V, because the ball changes direction instantly.

### Reading curve shapes

The slope of an F-curve is speed; its curvature is acceleration. Learn these shapes and you can diagnose motion without playing it.

| Curve shape | What you see in playback |
| --- | --- |
| Flat | A hold: no motion |
| Straight diagonal | Constant speed |
| Gets steeper | Acceleration (ease in to the next key) |
| Gets flatter | Deceleration (ease out) |
| Sharp V or peak | An instant change of direction: impact or bounce |
| Rounded peak | A gradual turn-around, like the top of a jump |
| Small bump past the key | Overshoot, then settle |
| Unexpected wiggle between keys | A pop or wobble, usually a mistake |

### Essential Graph Editor tools

- **View All (Home) and Frame Selected (Numpad .)** to see curves, and **Normalize** to show curves of very different ranges on the same scale.
- **Only Show Selected** and channel filters, so you work on one or two curves at a time.
- **Key ▸ Snap** to snap keys to whole frames. Keys on fractional frames are a common cause of jitter in game exports.
- **Key ▸ Clean Channels and Decimate** to reduce dense keys from motion capture or baking (chapter 12).
- **Slider operators** (Blend to Neighbor, Ease, Blend Offset, Push/Pull and others, under Key ▸ Blend), which nudge selected keys toward their neighbours or exaggerate them. These are the 3D animator’s equivalent of a tween machine.
- **F-curve modifiers** in the sidebar (N): Cycles (repeat a curve, used for loops in chapter 8), Noise (procedural shake, used for camera work in chapter 11), Stepped (fake low frame rate), Envelope, Generator and Limits.
- **Extrapolation** (Shift E): Constant holds the first and last values; Linear continues the end slopes forever; Make Cyclic adds a Cycles modifier.

### Rotation channels and gimbal lock

Euler rotation stores three angles applied in an order (XYZ by default). When the middle axis turns 90 degrees, the first and last axes line up and you lose a degree of freedom: **gimbal lock**. Symptoms include a control that suddenly flips, or a curve that jumps by 180 or 360 degrees.

Fixes, in order of preference: choose a rotation order that puts the axis that turns least in the middle (for a head, often YXZ or ZXY depending on the rig’s axes); use **Discontinuity (Euler) Filter** in the Graph Editor (Channel ▸ Discontinuity (Euler) Filter) to remove 360-degree jumps; or switch a bone to quaternion rotation, which never locks but gives you four curves that are hard to edit by hand. Most character rigs use Euler on controls and quaternion on deform bones.

### Exercises

1. **Three personalities.** Key a cube moving 5 m along X in 24 frames. Make three copies: one linear, one default Bezier, one with a slow start and a sharp stop. Describe each in one adjective.
2. **Curve reading.** Sketch the Z curve of a ball that bounces three times, losing height each time. Mark where the handles should be broken.
3. **Script it.** Change the script above so the ball bounces twice with the second bounce at half height, and print the values at frames 13 to 25.

## Chapter 3. Timing and spacing

Timing is how many frames an action takes; spacing is how far the object travels from one frame to the next. Together they create the illusion of weight, force and emotion, and getting them right matters more than any amount of polish. A perfectly modeled character with poor timing looks dead; a grey box with great timing looks alive.

### Frame rates

The frame rate sets how many images make one second, and so how many frames you have to work with.

| Medium | Usual rate | Notes |
| --- | --- | --- |
| Feature film and most animation | 24 fps | The traditional standard; most timing charts and rules of thumb assume it |
| European broadcast | 25 fps | PAL regions |
| North American broadcast and web video | 30 fps (29.97) | NTSC regions, most online video |
| Games | 30 or 60 fps playback | Animation clips are usually authored at 30 fps and sampled or interpolated by the engine at the game’s frame rate |

Set the frame rate before you animate (Blender: Output Properties ▸ Format ▸ Frame Rate). Changing it afterwards moves every key to a different time, and Blender’s Time Stretching options only remap playback, not your keys. If a client asks for a different rate later, scale the keys in the Dope Sheet by the ratio (for 24 to 30 fps, scale by 1.25) and then snap them to whole frames.

### Timing: the number of frames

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

### Spacing: the distance per frame

Spacing is where the illusion of acceleration comes from. Close spacing means slow motion; wide spacing means fast motion.

Animators plan spacing with a **spacing chart** (also called a timing chart): a line between two keys with tick marks showing where each in-between frame falls. A chart with ticks bunched near the first key is a slow out (ease out of the start); bunched near the second key is a slow in.

```text
Even (linear)      1 |---|---|---|---|---|---| 7
Slow out of 1      1 ||-|--|---|----|-----| 7
Slow in to 7       1 |-----|----|---|--|-|| 7
Slow out and in    1 ||-|---|-----|---|-|| 7
```

In 3D you rarely draw these charts, because the Graph Editor shows them: the steepness of the F-curve is the spacing. But the charts are still the clearest way to plan motion and to talk about it with other animators.

### The favouring rule

Spacing does not have to split evenly around a breakdown. A **breakdown** is the key pose between two extremes that defines *how* you get from one to the other. Placing it closer to the first key (favouring the first) makes the move start slow and finish fast; favouring the second makes it start fast and settle. The quick way to apply this in Blender is to select the breakdown key and use Blend to Neighbor in the Graph Editor (Key ▸ Blend ▸ Blend to Neighbor), dragging towards the key you want to favour.

### Holds

A character who stops completely looks like a statue, because in life nothing is perfectly still. Animators use a **moving hold**: the pose drifts slightly (typically 5 to 10 percent of the motion that led into it) over the length of the hold, so the character stays alive. In the Graph Editor a moving hold is a curve that keeps a gentle slope or a soft drift instead of going flat.

How long to hold depends on the audience: a pose needs about 6 to 8 frames at 24 fps (a quarter to a third of a second) before the eye registers it, and an important storytelling pose often needs 12 frames or more.

### Ones, twos and stepped timing

Hand-drawn animation is often drawn **on twos**, one new drawing every two frames, giving 12 images a second. 3D animation is almost always on ones, because the computer interpolates every frame. Some stylised productions animate on twos in 3D to get a hand-crafted feel, mixing ones for fast action and twos for slower motion. In Blender, the Stepped Interpolation F-curve modifier gives you this effect without changing your keys (set Step Size to 2).

### Timing for games

Game animation has extra constraints, covered fully in chapter 14:

1. **Responsiveness beats realism.** An attack whose anticipation lasts 12 frames feels sluggish to a player who pressed the button. Game animators often shorten anticipation to 2 to 4 frames and put the drama into the follow-through instead, after the gameplay has already responded.
2. **Cycles must loop.** A walk or idle has to end exactly where it starts, with matching curve slopes.
3. **Designers set the speed.** A run cycle’s stride must match the character’s movement speed in the game, or the feet slide.

### Exercises

1. **Fall timing.** How many frames at 24 fps does a 2 m fall from rest take? At 30 fps?
2. **Spacing chart.** Draw spacing charts for a car pulling away from a traffic light and a car braking to a stop at one.
3. **Weight study.** Animate three balls bouncing across the screen: a bowling ball, a tennis ball and a balloon. Use only timing and spacing, no squash and stretch, and ask a friend to identify each.

## Chapter 4. The professional workflow: reference, blocking, splining, polish

Professional animators work in passes, each one locking in a different decision, so that the expensive work of polishing is never wasted on a shot whose timing or poses will change. The passes have names that every studio uses, and directors review your work at each one. This chapter walks through them in order.

| Pass | Main question | Interpolation | Typical share of shot time |
| --- | --- | --- | --- |
| 1. Planning and reference | What happens, and what does it really look like? | None | 10 to 15 percent |
| 2. Blocking | Are the story poses and timing right? | Constant (stepped) | 25 to 30 percent |
| 3. Blocking plus | Does the motion work between poses? | Constant, with breakdowns and in-betweens added | 15 percent |
| 4. Splining | Is the motion smooth and correct? | Bezier | 20 percent |
| 5. Polish | Is every detail alive? | Bezier, refined | 20 to 30 percent |

The percentages are a guide for a character shot, not a rule; studios and shots vary.

### 1. Planning and reference

No good animator keys from imagination alone. Before touching the computer:

1. **Understand the shot.** What does the character want? What changes from the start of the shot to the end? What is the one idea the audience must take away?
2. **Shoot reference.** Film yourself acting the shot several times, varying the choices. Phone video is fine. Watch it frame by frame and note the key poses and their frame numbers.
3. **Gather external reference.** For actions you cannot perform (a horse gallop, a sword fight, a fall from height), collect footage. Sports and documentary footage are excellent; other animated films are useful for style but are someone else’s choices, so do not copy them.
4. **Thumbnail.** Draw tiny stick-figure sketches of the key poses. Drawing skill does not matter; clarity of idea does.

In Blender, load reference video into the scene as a **reference image empty** or a camera background (Camera Properties ▸ Background Images, with a Movie Clip source) so you can scrub it next to your character. Keep the reference at the same frame rate as the scene.

### 2. Blocking

Blocking establishes the **key poses** (the storytelling poses: the extremes of each action) and their timing. Set every key with **constant interpolation** so the character snaps from pose to pose. This forces everyone, you and the director, to judge only poses and timing, without the distraction of computer-generated in-betweens.

Rules for good blocking:

- **Key every control on every key pose.** If you key only what moved, splining later produces drifting and unwanted interpolation. In Blender, select all controls and insert keys on the whole character (with the pose controls selected, press I in the viewport).
- **Work in silhouette.** A good pose reads as a flat black shape. One way to check in Blender: set the viewport to Solid shading with Flat lighting and a single dark object colour, against a light background. Arms pressed against the body, overlapping limbs and front-on views all hide the pose.
- **Find the line of action.** A strong pose has a single dominant curve running through the spine and limbs. A straight, stiff spine is the most common weakness in beginner poses.
- **Show the director a pose test.** Play the blocking at full speed. If the story is not clear in stepped blocking, splining will not fix it.

### 3. Blocking plus

Add **breakdowns** (the poses that define how the character moves between keys) and some **in-betweens** (frames that control spacing). By the end, there should be a key every 2 to 4 frames, still stepped. This is where arcs, overlap and anticipation are planned. A shot that looks good in blocking plus will spline easily; a shot with gaps of 12 frames between keys will turn to mush.

### 4. Splining

Switch all keys to Bezier (select all keys, T ▸ Bezier). The first playback is always disappointing: motion floats, things drift through the floor, and holds slide. That is normal. Fix it methodically:

1. **Holds:** make sure poses that should be still are held, using copies of keys and moving holds (chapter 3).
2. **Contacts:** feet, hands and props that touch something must not slide. Check every contact in the Graph Editor: the curve should be flat while the contact is planted.
3. **Timing:** check that splining has not changed your timing; Bezier eases often make actions feel slower than in blocking.
4. **Arcs:** turn on motion paths for hands, feet, head and hips, and smooth any kinks.
5. **Curves:** clean up overshoots and unwanted bumps in the Graph Editor.

Many animators prefer to spline by first converting to linear, which keeps spacing honest, and then adding eases by hand where they belong.

### 5. Polish

Polish adds the details that make motion feel alive: overlap and follow-through on hair, clothing and loose parts; finger poses; eye darts and blinks; small weight shifts; breathing; contact compression. Work from big to small: body, then head, then arms, then hands, then face and fingers. Check every frame of fast actions individually; a single bad frame in a fast move is invisible at speed but can make the whole move feel wrong.

### Reviews and notes

At each stage you show the shot to a supervisor or director and get **notes**. Professional habits that make reviews productive:

- Show the shot through the shot camera, at full frame rate, with sound if it has dialogue. In Blender use View ▸ Viewport Render Animation for a quick playblast.
- Address every note and keep a list. If you disagree with a note, try it anyway, then show both versions.
- Never polish before blocking is approved. The most expensive mistake in animation is polishing a shot whose story changes.

### Working with layers

Non-destructive layering lets you add a change on top of existing animation without editing the original keys. In Blender, the **NLA Editor** (Non-Linear Animation) stacks action strips with blend modes such as Replace, Add and Combine, so you can put a breathing cycle or a head adjustment on a layer above the body animation. Maya calls this Animation Layers; MotionBuilder and game engines call it additive animation. Blender is also developing layered actions inside the action itself (the reason actions gained slots in 4.4), though as of 5.3 the NLA remains the main layering tool for animators.

### Exercises

1. **Reference to thumbnails.** Film yourself picking up a heavy box. Find the 4 to 6 key poses and write down their frame numbers.
2. **Silhouette test.** Block those poses on a rig, then check each in silhouette. Fix any pose where a limb disappears into the body.
3. **Blocking plus.** Add breakdowns until no gap between keys is more than 4 frames, then spline and list the three biggest problems you had to fix.

## Chapter 5. Rigging I: armatures, bones and skinning

A rig is the puppet that animators move: a hierarchy of bones that deforms a mesh, plus controls that make the bones easy to pose. Animators who understand rigging animate faster, file better bug reports and can fix small rig problems themselves. This chapter covers the skeleton and skinning; chapter 6 covers the control layer on top, and chapter 7 the face. For a full production rig build, see *Advanced Blender for Game Developers*, chapters 11 and 12.

### Bones and hierarchy

In Blender a skeleton is an **armature** object containing **bones**. Each bone has a head (its pivot), a tail and a roll (its twist around its own length). Bones are arranged in a **hierarchy**: a child bone inherits the transforms of its parent, so rotating the upper arm carries the forearm and hand with it.

Armatures have three modes:

| Mode | What you edit | Used by |
| --- | --- | --- |
| Edit Mode | Bone placement, length, roll and parenting (the rest pose) | Riggers |
| Pose Mode | Bone transforms over time | Animators |
| Object Mode | The armature object as a whole | Scene layout |

A typical humanoid deform skeleton has 50 to 70 bones (without fingers about 20 to 25), arranged as root ▸ hips ▸ spine chain ▸ neck ▸ head, with arms branching from the upper spine and legs from the hips. The **root** bone sits on the ground between the feet and moves the whole character; game engines use it for root motion (chapter 14).

### Bone orientation and naming

Two conventions save hours of pain:

1. **Consistent axes.** Point every bone’s Y axis along its length (Blender does this automatically) and choose a consistent roll so that the main bending axis is the same across limbs. Then “rotate X to bend” works for every elbow, knee and finger. Recalculate roll (Shift N in Edit Mode) with a consistent option and check with the bone axes overlay.
2. **Symmetrical names.** Name paired bones with a side suffix such as `.L` and `.R` (`upper_arm.L`, `upper_arm.R`). Blender’s mirror tools, pose copy and paste flipped, and symmetrize all rely on these suffixes. Maya rigs usually use prefixes (`L_arm`, `R_arm`); retargeting tools can map either.

### Skinning: binding the mesh to the bones

**Skinning** (Blender calls it parenting with an Armature modifier; Maya calls it binding) makes each vertex follow one or more bones. Each bone has a **vertex group** of the same name, and each vertex stores a weight from 0 to 1 per group. In standard **linear blend skinning**, a vertex’s final position is the weighted average of where each influencing bone would move it.

Three ways to set weights:

1. **Automatic weights** (bone heat). Blender spreads weights based on distance and visibility from each bone. Fast and often good for a first pass.
2. **Weight painting.** Paint weights by hand in Weight Paint mode. Every production rig is finished this way.
3. **Data transfer.** Copy weights from a similar, already weighted mesh, such as a body to its clothing, with the Data Transfer modifier.

The script below builds a tube, a three-bone chain and binds them with automatic weights, then prints the weights at five heights and bends the chain. It was run with `bpy` 5.3.1.

```python
import bpy, math
import bmesh
bpy.ops.wm.read_factory_settings(use_empty=True)

# A 3 m tall open tube, built ring by ring
mesh = bpy.data.meshes.new("Tail")
bm = bmesh.new()
rings = 13                      # a ring every 0.25 m gives the bend room to deform
ring_verts = []
for r in range(rings):
    z = r * 0.25
    ring_verts.append([bm.verts.new((0.2 * math.cos(a * math.tau / 16),
                                     0.2 * math.sin(a * math.tau / 16), z))
                       for a in range(16)])
for r in range(rings - 1):
    for a in range(16):
        b = (a + 1) % 16
        bm.faces.new((ring_verts[r][a], ring_verts[r][b],
                      ring_verts[r + 1][b], ring_verts[r + 1][a]))
bm.to_mesh(mesh); bm.free()
tail = bpy.data.objects.new("Tail", mesh)
bpy.context.collection.objects.link(tail)

# A three-bone chain along Z
arm_data = bpy.data.armatures.new("TailRig")
rig = bpy.data.objects.new("TailRig", arm_data)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='EDIT')
parent = None
for i in range(3):
    b = arm_data.edit_bones.new(f"tail.{i+1:02d}")
    b.head = (0, 0, i * 1.0)
    b.tail = (0, 0, (i + 1) * 1.0)
    if parent:
        b.parent = parent
        b.use_connect = True
    parent = b
bpy.ops.object.mode_set(mode='OBJECT')

# Parent with automatic weights (bone heat)
bpy.ops.object.select_all(action='DESELECT')
tail.select_set(True); rig.select_set(True)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.parent_set(type='ARMATURE_AUTO')
print("vertex groups:", [vg.name for vg in tail.vertex_groups])

# Weight of each bone at a few heights along the tail
def weights_at(z):
    v = min(tail.data.vertices, key=lambda v: abs((tail.matrix_world @ v.co).z - z))
    names = {vg.index: vg.name for vg in tail.vertex_groups}
    return {names[g.group]: round(g.weight, 2) for g in v.groups if g.weight > 0.01}
for z in (0.25, 1.0, 1.5, 2.0, 2.75):
    print(f"z={z:<5}", weights_at(z))

# Bend the chain 30 degrees per bone
for pb in rig.pose.bones:
    pb.rotation_mode = 'XYZ'
    pb.rotation_euler.x = math.radians(30)
bpy.context.view_layer.update()
tip = rig.matrix_world @ rig.pose.bones["tail.03"].tail
print("tip after bend:", tuple(round(c, 2) for c in tip))
```

```text
vertex groups: ['tail.01', 'tail.02', 'tail.03']
z=0.25  {'tail.01': 1.0}
z=1.0   {'tail.01': 0.5, 'tail.02': 0.5}
z=1.5   {'tail.02': 0.98}
z=2.0   {'tail.02': 0.5, 'tail.03': 0.5}
z=2.75  {'tail.03': 1.0}
tip after bend: (0.0, -2.37, 1.37)
```

At each joint (z = 1.0 and 2.0) the weights split 50/50, which is what makes the tube bend smoothly instead of creasing. An earlier draft of this script used a cylinder with no rings in the middle: every vertex then sat at the very bottom or top, so automatic weighting gave the middle bone nothing to hold. Bones can only deform the vertices that exist, which is why riggers ask modelers for edge loops at every joint.

### What good weights look like

- **Smooth falloff across joints.** Weights should blend over a short band around the joint, wider for soft areas (belly, shoulders) and narrower for bony ones (knuckles, knees).
- **Normalized.** A vertex’s weights should sum to 1. Use Weights ▸ Normalize All, and turn on Auto Normalize while painting.
- **Limited influences.** Game engines often limit each vertex to 4 bone influences (some allow 8). Use Weights ▸ Limit Total before export.
- **No stray weights.** A vertex on the left hand weighted to the right foot causes spikes when the foot moves. Clean with Weights ▸ Clean.

### Testing deformation

Riggers test every rig with a **range-of-motion** (ROM) animation: each joint bends through its full range, one after another. Check for:

| Problem | Cause | Fix |
| --- | --- | --- |
| Candy-wrapper twist at the wrist or upper arm | One bone carries the whole twist | Add twist bones that share the rotation |
| Elbow or knee collapses to a thin crease | Linear blend skinning loses volume at sharp bends | Preserve Volume (dual quaternion) on the Armature modifier, helper bones, or corrective shape keys (chapter 7) |
| Shoulder breaks when the arm lifts | Shoulders are the hardest joint in rigging | A clavicle bone, careful weights, and correctives |
| Spikes or stray vertices | Weights to the wrong bone | Clean weights; paint them out |

Blender’s Armature modifier offers **Preserve Volume**, which switches to dual quaternion skinning. It keeps volume in twists and bends but can make joints bulge. Many rigs combine both by using a vertex group to choose where Preserve Volume applies.

### Exercises

1. **Bend test.** Run the script above, then change it to 4 rings spaced 1 m apart (`rings = 4` and `z = r * 1.0`) and rerun. Which vertices does the middle bone now fully own, and what will the tube look like when it bends?
2. **ROM test.** Bind any humanoid mesh with automatic weights. Make a 120-frame ROM animation and list every deformation problem you find.
3. **Weight limits.** Find the maximum number of bone influences on any vertex of your mesh, then limit it to 4 and compare the deformation.

## Chapter 6. Rigging II: constraints, IK/FK and control rigs

The deform skeleton from chapter 5 is not what animators touch; they pose a **control rig**, a layer of custom-shaped controls and constraints that drives the deform bones and makes common tasks fast. A good control rig lets an animator plant a foot, swing an arm in an arc, or roll a heel onto the toes with one control instead of five. This chapter explains the parts, so you can choose and judge rigs even if you never build one.

### Constraints

A **constraint** makes a bone or object follow a rule instead of (or on top of) its own keys. The ones animators meet most often:

| Constraint | What it does | Typical use |
| --- | --- | --- |
| Copy Location, Rotation, Scale, Transforms | Matches another bone or object | Driving deform bones from controls |
| Child Of | Parents something to a target that can be switched on and off over time | A character picking up and putting down a prop |
| Damped Track, Locked Track, Track To | Points an axis at a target | Eyes looking at a target, mechanical pistons |
| Inverse Kinematics (IK) | Solves a chain so its end reaches a target | Legs, arms, tails |
| Spline IK | Fits a chain along a curve | Spines, tails, tentacles, ropes |
| Stretch To | Stretches a bone to reach a target | Squash and stretch, pistons |
| Limit Location, Rotation, Scale, Distance | Keeps values inside a range | Stopping knees bending backwards |
| Armature | Blends a bone between several parents by weight | Multi-parent space switching |

Constraints have an **influence** slider (0 to 1) that can be keyed, so a constraint can fade in and out over time.

### Forward and inverse kinematics

**Forward kinematics (FK)** means rotating each bone of a chain yourself, from the root outward: shoulder, then elbow, then wrist. The hand ends up wherever the rotations put it. FK makes natural arcs easily, because rotating a joint always moves its children on an arc.

**Inverse kinematics (IK)** means placing a target for the end of the chain (the hand or foot), and letting a solver work out the joint angles. The end stays exactly where you put it, even when the body moves.

| Situation | Use | Why |
| --- | --- | --- |
| Feet on the ground during walks, runs, jumps | IK | Planted feet must not slide when the hips move |
| Hands on a table, wall, weapon or another character | IK | The contact must stay fixed |
| Free-swinging arms in a walk, gestures, throws | FK | Natural arcs and follow-through |
| Tails, hair, chains | FK, or Spline IK | Overlapping, wave-like motion |

Most character rigs give arms and legs both systems, with an **IK/FK switch** (a slider or property) that chooses which one drives the deform bones, and **snapping** tools that match one to the other so you can switch mid-shot without a pop.

### Pole targets

A two-bone IK chain (thigh and shin) has a free axis: the knee can point in any direction around the hip-to-ankle line. A **pole target** is a control that the knee or elbow points towards. The script below builds a two-bone leg with an IK target and a pole, then moves them. It was run with `bpy` 5.3.1.

```python
import bpy, math
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)

arm = bpy.data.armatures.new("LegRig")
rig = bpy.data.objects.new("LegRig", arm)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='EDIT')
thigh = arm.edit_bones.new("thigh.L");  thigh.head = (0, 0, 1.0);  thigh.tail = (0, -0.02, 0.5)
shin = arm.edit_bones.new("shin.L");    shin.head = thigh.tail;    shin.tail = (0, 0, 0.05)
shin.parent = thigh; shin.use_connect = True
# Controls are not parented to the leg, so they stay where the animator puts them
ik = arm.edit_bones.new("foot_ik.L");   ik.head = (0, 0, 0.05);    ik.tail = (0, 0.2, 0.05)
ik.use_deform = False
pole = arm.edit_bones.new("knee_pole.L"); pole.head = (0, -0.6, 0.5); pole.tail = (0, -0.7, 0.5)
pole.use_deform = False
bpy.ops.object.mode_set(mode='POSE')

c = rig.pose.bones["shin.L"].constraints.new('IK')
c.target, c.subtarget = rig, "foot_ik.L"
c.pole_target, c.pole_subtarget = rig, "knee_pole.L"
c.pole_angle = math.radians(-90)
c.chain_count = 2

def report(label):
    bpy.context.view_layer.update()
    pb = rig.pose.bones
    hip, knee, ankle = pb["thigh.L"].head, pb["shin.L"].head, pb["shin.L"].tail
    a, b = (hip - knee).normalized(), (ankle - knee).normalized()
    bend = 180 - math.degrees(a.angle(b))
    print(f"{label:<22} knee at {tuple(round(v, 2) for v in knee)}  knee bend {bend:5.1f} deg")

report("rest")

def move_control(name, offset):
    """Move a control by a world-space offset (the rig sits at the origin)."""
    pb = rig.pose.bones[name]
    m = pb.bone.matrix_local.copy()
    m.translation += Vector(offset)
    pb.matrix = m

move_control("foot_ik.L", (0, 0, 0.35))         # lift the foot 35 cm
report("foot lifted 35 cm")
move_control("foot_ik.L", (0, -0.3, 0.35))      # and forward 30 cm (Blender front is -Y)
report("lifted and forward")
move_control("foot_ik.L", (0, 0, 0))
move_control("knee_pole.L", (0.4, 0, 0))        # swing the knee target outward
move_control("foot_ik.L", (0, 0, 0.35))
report("lifted, pole out")
```

```text
rest                   knee at (0.0, -0.02, 0.5)  knee bend   4.8 deg
foot lifted 35 cm      knee at (0.0, -0.37, 0.66)  knee bend 101.9 deg
lifted and forward     knee at (0.0, -0.47, 0.82)  knee bend  90.4 deg
lifted, pole out       knee at (0.2, -0.31, 0.66)  knee bend 101.9 deg
```

Three things to notice. First, the rest pose has a small **pre-bend** (the knee sits 2 cm forward, giving 4.8 degrees). A perfectly straight chain gives the solver no hint which way to bend, and it may flip; every IK limb is modelled and rigged with a slight bend. Second, moving the foot target alone bends the knee by the amount the geometry requires: you place the foot, the solver does the trigonometry. Third, moving the pole swings the knee outward (X = 0.2) without changing how much it bends. The **pole angle** (-90 degrees here) corrects for the bones’ roll so the knee points exactly at the pole; if your knee points sideways after adding a pole, this is the value to change.

### The anatomy of a control rig

A production rig usually has three bone layers:

1. **Deform bones** (DEF) that the mesh is weighted to, hidden from the animator.
2. **Mechanism bones** (MCH) that do the internal work: IK chains, twist solvers, switches.
3. **Control bones** (CTRL) with custom shapes (circles, boxes, arrows) that the animator selects and keys.

Standard controls you should expect on a biped:

- **Root** (also called world or master): moves and scales everything.
- **Torso or COG** (centre of gravity): moves the hips and upper body together.
- **Hips** and **chest** controls that can rotate independently.
- **IK foot** with a **foot roll** setup: one control or attribute that rolls the foot from heel to ball to toe tip, the motion of every step.
- **IK hand** and FK arm chain, with IK/FK switch and snapping.
- **Space switching** on the head and arms, so the head can follow the chest or keep its world orientation, and an IK hand can be parented to the world, the hips or a prop.
- **Finger** controls, often with a curl attribute.

Blender’s armature has **bone collections** (since Blender 4.0) to organise layers and show only the controls, and bone **custom shapes** for the control icons. Blender 5.0 added custom-shape options that let a control’s gizmo sit on one bone while it pivots around another, which riggers use for controls that look natural but rotate correctly.

### Rigify and auto-riggers

Building a full control rig by hand takes days. **Rigify**, an add-on shipped with Blender, generates a complete control rig from a simple **metarig**: you add a human (or animal) metarig, fit its bones to your character, and click Generate. The result has IK/FK arms and legs with snapping, foot roll, space switching, a spine with FK and IK-like controls, fingers, and a face rig. Rigify is a good default for personal projects and many productions use customised versions of it.

Other common routes: Maya’s HumanIK and Advanced Skeleton; Mixamo’s web auto-rigger for quick humanoids (deform skeleton only, with no control rig); and AccuRIG. For games, check that the generated deform skeleton matches what the engine expects (chapter 15).

### What animators should ask of a rig

| Question | Why it matters |
| --- | --- |
| Can I select every control easily, and are they clearly coloured left, right and centre? | Speed, and avoiding keying the wrong side |
| Do controls have zero rotation and location in their rest pose? | So resetting a control (Alt G, Alt R) returns to the default |
| Is there a seamless IK/FK switch with snapping? | So you can change mid-shot without a pop |
| Does the foot roll work without the knee popping? | Walks expose every foot problem |
| Is there space switching for head, hands and props? | Avoids counter-animating |
| Does it deform well at the extremes? | Animators push poses further than riggers expect |
| Does it play back in real time? | You cannot judge timing at 8 fps |

### Exercises

1. **Flip it.** In the script, set the thigh’s tail to `(0, 0, 0.5)` so the leg is perfectly straight, rerun, and describe what the solver does.
2. **IK or FK?** For each action, choose IK or FK for each limb: a push-up; a pitcher throwing a ball; a character climbing a ladder; a dance where the arms swing freely while the feet stamp in place.
3. **Rigify.** Generate a Rigify human rig on a simple character. Find the IK/FK switch, the foot roll and the head’s space switch, and write down where each lives.

## Chapter 7. Shape keys, drivers and facial rigs

Bones are good at rotating rigid parts, but soft shapes such as a smile, a blink or a flexing bicep are better stored as **shape keys**: sculpted versions of the whole mesh that blend in by a weight. Faces are usually built from both, tied together with **drivers** so an animator moves one control and many things respond. This chapter covers the three tools and how facial rigs combine them.

### Shape keys

A shape key (Maya: blend shape; 3ds Max: morph target; game engines: blend shape or morph target) stores a position for every vertex. The **Basis** key is the neutral mesh; every other key stores a variation, blended in with a value from 0 to 1. Several keys add together, so `smile_L` at 1.0 plus `blink_L` at 1.0 gives a smiling, blinking face.

Uses for shape keys:

| Use | Example |
| --- | --- |
| Facial expressions | Smile, frown, brow raise, blink, jaw open, phoneme shapes |
| Corrective shapes | Fixing the elbow crease when the arm bends 120 degrees |
| Muscle and flesh | Bicep bulge, belly compressing in a crouch |
| Cartoon effects | Squash, smears, extreme stretches |
| Mechanical | Folding fabric, inflating objects |

Blender 5.0 overhauled the shape key panel with multi-selection and drag-and-drop reordering, and added **Make Basis**, which turns the active key into the new neutral shape.

### Drivers

A **driver** sets a property from a formula of other properties, every time the scene updates. In the Graph Editor’s Drivers mode, a driver has variables (for example, a bone’s local Y location) and either an expression or a simple function (average, sum, min, max). A driver’s F-curve can then reshape the response, giving ease-in or a non-linear mapping.

The script below makes a smile shape key on a patch of mesh and drives it from a control bone: lifting the control 10 cm fully activates the smile. It was run with `bpy` 5.3.1.

```python
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)

# A plane stands in for a face patch; one shape key raises its middle row
bpy.ops.mesh.primitive_grid_add(x_subdivisions=4, y_subdivisions=4, size=2)
face = bpy.context.active_object
face.shape_key_add(name="Basis")
smile = face.shape_key_add(name="smile_L", from_mix=False)
for i, v in enumerate(smile.data):
    if abs(face.data.vertices[i].co.y) < 0.5:
        v.co.z += 0.2

# A one-bone smile control
arm = bpy.data.armatures.new("FaceRig")
rig = bpy.data.objects.new("FaceRig", arm)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='EDIT')
b = arm.edit_bones.new("smile_ctrl.L"); b.head = (1.5, 0, 0); b.tail = (1.5, 0, 0.3)
bpy.ops.object.mode_set(mode='POSE')

# Driver: moving the control 0 to 0.1 m (bone-local Y) drives smile_L 0 to 1
fc = smile.driver_add("value")
drv = fc.driver
drv.type = 'SCRIPTED'
var = drv.variables.new()
var.name, var.type = "y", 'TRANSFORMS'
t = var.targets[0]
t.id, t.bone_target = rig, "smile_ctrl.L"
t.transform_type, t.transform_space = 'LOC_Y', 'LOCAL_SPACE'
drv.expression = "clamp(y / 0.1, 0.0, 1.0)"

for y in (0.0, 0.05, 0.1, 0.2):
    rig.pose.bones["smile_ctrl.L"].location.y = y
    bpy.context.view_layer.update()
    print(f"control y = {y:.2f} m  ->  smile_L = {smile.value:.2f}")
```

```text
control y = 0.00 m  ->  smile_L = 0.00
control y = 0.05 m  ->  smile_L = 0.50
control y = 0.10 m  ->  smile_L = 1.00
control y = 0.20 m  ->  smile_L = 1.00
```

The `clamp` keeps the shape from going past 1.0 when the animator overshoots the control. Expressions like this one, built from arithmetic and a small set of functions, run in Blender’s fast built-in evaluator. Expressions that call arbitrary Python only run when the user allows scripts to auto-run, which is a security setting; avoid them in rigs you share.

### Corrective shape keys

A **corrective** (or pose-space) shape key fixes the deformation at a specific pose. You pose the arm at 120 degrees, sculpt the elbow so it looks right, save that as a shape key, then drive it from the elbow’s rotation so it fades in as the arm bends. The result is skinning that looks sculpted at the extremes. *Advanced Blender for Game Developers* (chapter 12) walks through building correctives for a game character, including how to export them.

### Facial rigs

Faces are the hardest part of rigging and the most important part of acting. Most facial rigs mix three approaches:

| Approach | Good for | Limits |
| --- | --- | --- |
| Bones (jaw, eyes, eyelids, tongue, many small face bones) | Jaw rotation, eyes, broad movement; cheap in games | Hard to get subtle, sculpted shapes |
| Shape keys (expressions and their components) | Sculpted, art-directed shapes; precise lip shapes | Many keys needed; combinations can clash and need correctives |
| Both, with drivers | Professional film and high-end game faces | More work to build and maintain |

A systematic way to design face shapes is the **Facial Action Coding System** (FACS), developed by psychologists Paul Ekman and Wallace Friesen in 1978, which breaks every facial expression into **action units** such as AU1 inner brow raiser, AU12 lip corner puller (the smile) and AU26 jaw drop. Film and AAA game face rigs are often built from FACS-based shapes, and many face-capture systems output FACS-like weights. Apple’s ARKit face tracking, for instance, outputs 52 blend-shape coefficients (such as `jawOpen` and `mouthSmileLeft`), which has made that set a common target for real-time face rigs.

### Face controls that animators like

- **On-face controls** that sit on the surface of the face (small handles at the brows, lip corners and cheeks), so you pose by grabbing the part you want to move.
- **A face GUI panel**: sliders in a box beside the head, often used for phonemes and blinks.
- **Eye controls** with an aim target the eyes look at, and a toggle between following the head and keeping the target fixed in the world.
- **Eyelid follow**: the lids move slightly with the eyes when they look up and down, which is easy to overlook and makes eyes look alive.
- **A sticky lips control** for slow mouth opening, and **a jaw control** that also moves the lower teeth and tongue.

Rigify’s face rig gives you bones and on-face controls out of the box. For capture-driven games, a FACS or ARKit-style shape set with a simple control panel is common.

### Exercises

1. **Two-way control.** Change the driver so moving the control down (negative Y) drives a second key, `frown_L`, while moving it up still drives `smile_L`.
2. **Corrective.** Bend a tube rigged as in chapter 5 to 90 degrees, sculpt a corrective shape key that keeps the outside of the bend round, and drive it from the middle bone’s rotation.
3. **FACS reading.** Look in a mirror and make a genuine smile and a polite smile. Which action unit appears in the genuine smile but not the polite one? (Hint: look at the outer eyes.)

## Chapter 8. Body mechanics I: walk and run cycles

The walk cycle is the most important exercise in character animation because it combines everything at once: weight, timing, arcs, overlap and personality. A walk is a controlled fall, repeated: the body tips forward, a leg swings out to catch it, and the cycle starts again. This chapter breaks the walk into its four key poses, builds one with a script, and then covers runs and personality.

### The four key poses

Each step (one foot moving from behind to in front) has four main poses. A full **cycle** is two steps, left and right, after which the character is back where it started.

| Pose | What happens | Hips | Feet |
| --- | --- | --- | --- |
| **Contact** | The front heel touches the ground; the legs are at their widest | Middle height | Front heel down, back toe about to leave |
| **Down** (recoil) | The front leg bends to absorb the weight | **Lowest** point | Front foot flat, back foot lifting |
| **Passing** | The swing leg passes the support leg | Rising | Swing foot at its highest, beside the support leg |
| **Up** (high point) | The support leg pushes the body up and forward | **Highest** point | Support heel lifts, swing leg reaches forward |

The hips trace a smooth wave, two bumps per cycle: down after each contact, up before the next one. Students often reverse this (highest at passing) because the passing pose looks tall; it is the *up* pose, where the support leg straightens and pushes, that is highest.

### Timing a walk

An average adult walks at about 1.3 to 1.4 m/s, taking roughly 100 to 120 steps a minute, so a step lasts about half a second. At 24 fps that is the classic **12 frames per step, 24 per cycle**. Other timings change the character:

| Frames per step (24 fps) | Reads as |
| --- | --- |
| 8 | Brisk, hurried |
| 12 | Normal |
| 16 | Relaxed, strolling |
| 20 or more | Slow, tired, old, sneaking |

### Building a cycle

There are two ways to animate a cycle:

1. **In place** (treadmill): the hips stay over the origin and the planted foot slides backwards at a constant speed. The character’s forward motion comes from somewhere else: the root bone, the NLA or the game engine. This is how game cycles are built.
2. **Travelling**: the character really moves forward, and planted feet stay fixed in the world. Better for film shots, where the character walks across a set.

The script below builds a treadmill cycle with empties standing in for the hips and feet, so you can see the data that a walk is made of. It keys the four poses of the left step, mirrors them for the right step, closes the loop, and adds a Cycles F-curve modifier so the motion repeats forever. Planted-foot Y curves are linear, so the foot moves at exactly the treadmill speed. It was run with `bpy` 5.3.1.

```python
import bpy
from bpy_extras import anim_utils
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = 24
scene.frame_start, scene.frame_end = 1, 24     # 24 frames = 2 steps = one cycle

def empty(name):
    ob = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(ob)
    return ob

hips, foot_l, foot_r = empty("hips"), empty("foot.L"), empty("foot.R")

# Walk in place (a treadmill cycle): the root moves forward in the game or the NLA.
# Key poses for the left step (frames 1-13); the right step mirrors it.
#   frame: pose      hips Z  | left foot (Y fwd, Z up) | right foot
STEP = 0.7   # step length in metres
poses = {
    1:  ("contact",  0.95, ( STEP/2, 0.00), (-STEP/2, 0.00)),
    4:  ("down",     0.90, ( STEP/4, 0.00), (-STEP/4, 0.08)),
    7:  ("passing",  0.97, ( 0.00,   0.00), ( 0.00,   0.12)),
    10: ("up",       1.00, (-STEP/4, 0.00), ( STEP/4, 0.06)),
}
def key(ob, frame, y, z):
    ob.location = (ob.location.x, y, z)
    ob.keyframe_insert("location", frame=frame)

for f, (name, hz, (ly, lz), (ry, rz)) in poses.items():
    key(hips, f, 0, hz)
    key(foot_l, f, ly, lz); key(foot_r, f, ry, rz)
    # mirrored half: same hips, feet swapped, 12 frames later
    key(hips, f + 12, 0, hz)
    key(foot_l, f + 12, ry, rz); key(foot_r, f + 12, ly, lz)
# Close the loop: frame 25 equals frame 1 so the curves meet
for ob in (hips, foot_l, foot_r):
    bag = anim_utils.action_get_channelbag_for_slot(ob.animation_data.action,
                                                    ob.animation_data.action_slot)
    for fc in bag.fcurves:
        first = fc.keyframe_points[0]
        fc.keyframe_points.insert(25, first.co.y)
        if ob.name.startswith("foot") and fc.array_index == 1:
            for kp in fc.keyframe_points:   # constant speed, so planted feet match the treadmill
                kp.interpolation = 'LINEAR'
        fc.modifiers.new('CYCLES')

def val(ob, i, f):
    bag = anim_utils.action_get_channelbag_for_slot(ob.animation_data.action,
                                                    ob.animation_data.action_slot)
    return bag.fcurves.find("location", index=i).evaluate(f)

print("frame  pose      hipsZ  L(y,z)        R(y,z)")
for f in (1, 4, 7, 10, 13, 16, 19, 22, 25):
    label = poses.get(((f - 1) % 12) + 1, ("",))[0]
    print(f"{f:>5}  {label:<8} {val(hips,2,f):5.2f}  "
          f"({val(foot_l,1,f):5.2f},{val(foot_l,2,f):4.2f})  ({val(foot_r,1,f):5.2f},{val(foot_r,2,f):4.2f})")
print("loop seam (frame 24.5 vs 0.5) hips Z:", round(val(hips, 2, 24.5), 3), round(val(hips, 2, 0.5), 3))
speed = 2 * STEP / (24 / scene.render.fps)
print(f"cycle: 2 steps x {STEP} m in 1.0 s -> character must move at {speed:.2f} m/s")
```

```text
frame  pose      hipsZ  L(y,z)        R(y,z)
    1  contact   0.95  ( 0.35,0.00)  (-0.35,0.00)
    4  down      0.90  ( 0.17,0.00)  (-0.17,0.08)
    7  passing   0.97  ( 0.00,0.00)  ( 0.00,0.12)
   10  up        1.00  (-0.17,0.00)  ( 0.17,0.06)
   13  contact   0.95  (-0.35,0.00)  ( 0.35,0.00)
   16  down      0.90  (-0.17,0.08)  ( 0.17,0.00)
   19  passing   0.97  ( 0.00,0.12)  ( 0.00,0.00)
   22  up        1.00  ( 0.17,0.06)  (-0.17,0.00)
   25  contact   0.95  ( 0.35,0.00)  (-0.35,0.00)
loop seam (frame 24.5 vs 0.5) hips Z: 0.962 0.962
cycle: 2 steps x 0.7 m in 1.0 s -> character must move at 1.40 m/s
```

Three checks every cycle needs, all visible in the output:

1. **The loop is seamless.** Frame 25 equals frame 1, and the half-frame values either side of the seam match (0.962), so there is no hitch when it repeats. In Blender, set the scene’s end frame to 24, not 25, so frame 25 is not played twice.
2. **The planted foot moves at a constant speed.** The left foot moves back 0.175 m every 3 frames while planted, exactly matching the 1.40 m/s that the root must travel. Any mismatch reads as **foot sliding**, the most common fault in game animation.
3. **The hips are lowest on down and highest on up.** The wave has two cycles per walk cycle.

![Hips height and both foot heights over one 24-frame walk cycle, with the eight key poses marked](images/3d-animation/fig_walk.png)

*Figure 8.1. The curves of the cycle built by the script. The hips dip to their lowest on each down pose and peak on each up pose; each foot lifts only while the other is planted, peaking at passing.*

### The rest of the body

With the legs and hips working, add the upper body in this order:

1. **Hip rotation.** Seen from above, the hips rotate so the leg swinging forward carries its hip forward; seen from the front, the hip on the swing side drops slightly.
2. **Spine and shoulders.** Shoulders counter-rotate against the hips: when the left leg is forward, the right shoulder is forward. This twist is what makes a walk look natural.
3. **Arms.** Arms swing opposite to the legs, in FK, as pendulums from the shoulder. They reach their extreme a frame or two after the legs do (overlap), and the forearms trail the upper arms.
4. **Head.** The head counteracts the body’s bob to keep the eyes level, so it rises and falls less than the hips and slightly later.
5. **Feet details.** Heel strike, foot roll onto the ball, toe push-off, and the toes flexing up at the start of the swing.

### Runs

A run differs from a walk in one decisive way: a walk always has at least one foot on the ground, while a run has a **flight phase** with both feet off the ground. Other differences:

|  | Walk | Run |
| --- | --- | --- |
| Ground contact | Always at least one foot; both feet during double support | Never both; a flight phase between steps |
| Lowest hip position | Just after contact (down) | Just after contact (down), and much lower |
| Highest hip position | Up pose | Mid-flight |
| Typical step timing at 24 fps | 12 frames | 6 to 8 frames (a sprint can be 4 to 5) |
| Body lean | Nearly upright | Forward, more with speed |
| Arms | Loose, relaxed swing | Bent at about 90 degrees, driving |

Run key poses are usually named contact, down, passing (push-off) and up (flight).

### Personality

Once the mechanics work, a walk is a character sketch. Change one thing at a time and see what it says:

- **Timing:** faster steps read as eager or nervous; slower as confident, sad or heavy.
- **Bounce:** a big hip wave reads as happy or cartoony; a flat one as stealthy or depressed.
- **Posture:** the chest leading reads as proud; the head leading, as determined or rushed; hips leading, as relaxed or sexy; slumped shoulders, as tired or sad.
- **Step length and width:** long strides read as confident; short, narrow steps as timid; wide steps as heavy or swaggering.
- **Asymmetry:** a limp, a favoured side, a hand in a pocket.

Treat personality walks as acting: decide who the character is and what they want, then shoot reference of yourself walking that way.

### Exercises

1. **Brisk walk.** Change the script to 8 frames per step (16 per cycle). What speed must the character now move at?
2. **Find the fault.** A walk cycle’s hips are highest at the passing pose. What does it look like, and how do you fix it?
3. **Run.** Adapt the script into a run cycle of 16 frames (8 per step) with a flight phase in which both feet are off the ground for 2 frames per step.
4. **Three walks.** Animate the same character walking as: late for a train; walking home after bad news; sneaking past a guard.

## Chapter 9. Body mechanics II: weight, jumps, lifts and overlap

Audiences judge weight instinctively, so the fastest way to make animation look amateur is to get weight wrong: a character who lifts a heavy box like an empty one, or lands a jump without absorbing it. This chapter covers the mechanics that sell weight: balance, the jump, lifting and pushing, and the overlap and follow-through that make bodies feel like flesh rather than rigid parts.

### Balance and the centre of gravity

A standing character is balanced when its **centre of gravity** (COG, roughly just in front of the lower spine for an upright adult) sits over its **base of support**, the area between and under the feet. Look at any pose from the front and side: if a vertical line dropped from the COG falls outside the feet, the character must be moving, falling or holding on to something. This is why the rig’s torso or COG control is the most important control in body mechanics: animate it first.

- **Weight shift.** Before a character lifts a foot, the COG moves over the other foot. Skipping this weight shift is a classic mistake that makes characters look like puppets.
- **Leaning into force.** A character pushing a heavy object leans so the COG is well in front of the feet; a character pulling leans back. The angle tells the audience how heavy the object is.

### Anatomy of a jump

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

### Lifting and carrying

Weight in a lift comes from the preparation and the effort, not from the object.

1. **Approach and plan.** The character looks at the object and sets their feet.
2. **Get under it.** Bend the knees, keep the back straighter for a heavy object (or round it if the character is careless), and get the COG close to the object.
3. **The effort.** A heavy object does not move at first. The body strains: tension in the arms, a small push from the legs, hips rising before the object does. This delay is what sells the weight.
4. **The lift.** The object rises slowly, with the legs doing most of the work and the body leaning back to counterbalance.
5. **Carry.** The character’s COG shifts to balance the combined weight; walks become shorter, wider and slower, with more bounce in the knees.

If the object is light, the opposite: little preparation, quick motion, and a small overshoot when the character expects something heavier. Contrast is a great storytelling tool: a character who prepares for a heavy lift and finds the box empty will throw it upwards.

### Pushing and pulling

A push has a lean, a pause where force builds but nothing moves (the effort), a breakaway when the object starts moving, and a stagger or adjustment when it moves suddenly. Feet must grip: during the effort phase the feet are planted, the legs are angled, and the push comes from the legs through a straight-ish back.

### Overlap and follow-through on bodies

Chapter 1 introduced the principle; here is the practical method. Think of the body as a chain of masses connected by joints, each one starting and stopping a little after the one that drives it.

- **Drive from the hips.** The hips (COG) start the motion. The spine follows a frame or two later, then the chest, the neck and the head.
- **Arms trail.** In a turn or stop, the upper arm lags the shoulder, the forearm lags the upper arm, and the hand lags the forearm.
- **Loose parts flop.** Hair, tails, ears, clothing and soft flesh continue past the stop and settle with a decaying wave.
- **Offset, then fix.** In the Dope Sheet, select the keys of a downstream control and slide them 1 to 3 frames later. Then fix the poses at the start and end, because offsetting moves them too.

For chains such as tails, the quick method is to animate the base control and offset each subsequent control by one or two frames, which produces a wave travelling down the chain. Chapter 13 automates this with Python, and physics tools (third-party Blender add-ons such as Wiggle Bones, cloth and soft-body simulation, and the spring-bone and jiggle systems built into game engines) can handle secondary motion, especially in games where it must react to gameplay.

### Exercises

1. **Airtime.** A character’s COG rises 0.8 m in a jump. How many frames at 24 fps should it stay in the air?
2. **Check the apex.** Animate a ball jumping over a wall. Turn on its motion path and confirm the arc is a symmetrical parabola with even forward spacing.
3. **Heavy and light.** Animate the same character picking up two identical-looking boxes, one empty and one full of books, so a viewer can tell which is which.
4. **Tail wave.** Animate a five-control tail where only the base is keyed by hand and each other control copies it with a 2-frame delay.

## Chapter 10. Acting, facial animation and lip sync

Animation acting is thinking made visible: the audience should see a character have a thought, feel something about it, and decide what to do, before and during every action. Mechanics make a character move correctly; acting makes the audience care. This chapter covers how to plan a performance, the eyes and face, and the craft of lip sync.

### The thought before the action

The most useful rule in animation acting comes from stage and screen acting teachers such as Ed Hooks, whose *Acting for Animators* is a standard text: **thinking leads to emotion, and emotion leads to action**. In practice:

1. **The eyes move first.** A character notices something with the eyes, then the head turns, then the body follows. Reverse the order and the character looks like a robot.
2. **The beat before the move.** A short pause, a change of expression, a breath: these show the decision being made.
3. **Every action has an objective.** Before animating, write down what the character wants in this shot and what stands in the way. An action with no objective reads as generic.

### Planning a performance

1. **Listen to the dialogue many times** (if there is any). Mark the stressed words, the pauses and the changes of thought.
2. **Find the subtext.** What does the character mean, as opposed to what they say? “I’m fine” can mean a dozen things.
3. **Choose specific, not general.** “Angry” is general. “Trying to stay polite while their boss takes credit for their work” is specific and gives you choices.
4. **Shoot acting reference** of yourself performing the line several ways. Pick the most interesting take, not the first one.
5. **Thumbnail the key poses**, with one pose per thought, not per word. A common beginner fault is a new gesture on every word, which looks busy and fake.

### Gestures and the body

- **Gesture on the thought, not the word.** A gesture usually starts slightly before the stressed word it supports and lands on it.
- **Fewer, clearer gestures.** Hold poses and let the face carry the performance between them.
- **Avoid twinning** in gestures: both hands doing the same thing at the same time looks mechanical.
- **Status and energy.** High-status characters move less and take up more space; nervous characters fidget and make themselves small.

### The eyes

The eyes are where the audience looks, and the most common reason animation feels dead.

| Element | Guideline |
| --- | --- |
| **Eye darts** | Real eyes jump between points (saccades) rather than drifting. Animate quick moves of 1 to 3 frames between holds, with tiny darts while a character thinks or looks at another face. |
| **Blinks** | People blink roughly 15 to 20 times a minute, and a blink takes about a tenth to a third of a second, so 3 to 6 frames at 24 fps (close fast, open a little slower). Use blinks deliberately: on a change of thought, at the start of a head turn, or to punctuate a line. |
| **Head turns** | A blink often accompanies a large head turn, and the eyes usually lead the head. |
| **Lids** | The upper lid follows the eyeball when the eye looks up and down. Lids at the top edge of the iris read as alert; lower lids read as tired, bored or sly. |
| **Focus** | Both eyes must converge on what the character looks at. Divergent eyes (“wall-eyed”) are a common error when eyes are animated separately or when the look-at target is too far away. |

### Expressions

Build expressions from parts. The brows show most emotion; the mouth corners show the rest; the lids and cheeks tie them together. Keep asymmetry: a slightly raised brow on one side reads as thought or doubt, while a perfectly symmetrical face looks like a mask. When changing between expressions, go through a breakdown expression rather than blending straight across, the way a real face passes through intermediate states.

### Lip sync

Lip sync matches mouth shapes to dialogue. The workflow:

1. **Break down the audio.** Mark where each sound happens in the timeline. In Blender, add the audio file in the Video Sequencer (or as a scene speaker), turn on audio scrubbing, and enable the waveform display in the Timeline or Sequencer.
2. **Animate the jaw first.** The jaw opens on vowels and closes on consonants. Get the rhythm of open and closed right before any mouth shapes.
3. **Add mouth shapes (visemes)** on top: the shapes the lips make for groups of sounds.
4. **Add the tongue and teeth**, then refine with the cheeks, nostrils and lip corners.
5. **Polish with the face.** Brows, eyes and head movement on the stressed words do as much for believable speech as the mouth does.

A **phoneme** is a unit of sound; a **viseme** is a visible mouth shape. Many sounds share a shape, so a small set of visemes covers speech. A common set for animation, close to those used in classic studio mouth charts:

| Viseme | Sounds | Shape |
| --- | --- | --- |
| Closed | M, B, P | Lips pressed together. Always close fully, or the sound will not read |
| F/V | F, V | Lower lip tucked under the upper teeth |
| Wide | EE, I (as in “see”), some E | Lips stretched, teeth close together |
| Open | AH, A (as in “father”) | Jaw open, relaxed lips |
| O | OH | Jaw open, lips rounded |
| U/W | OO, W | Lips pushed forward into a small round shape |
| L/Th | L, TH | Tongue visible behind or against the teeth |
| Rest/Other | Most remaining consonants (D, T, K, G, N, S...) | Slightly open, teeth close together; mostly shaped by the surrounding vowels |

Rules of thumb that animators share:

- **Lead the sound.** Place the mouth shape 1 to 2 frames *before* the sound in the audio. Audiences read sync as late if the shape lands exactly on the sound.
- **Do not animate every phoneme.** Fast speech has more sounds than frames. Hit the shapes that are visible (closed lips for M, B, P; F and V; strong vowels) and let the jaw carry the rest.
- **Watch your own mouth.** A mirror is the best lip sync reference there is.
- **Mumble test.** Turn the sound off. If the mouth still looks like speech with the right rhythm, the sync is good.

### Automatic lip sync

Tools can produce a first pass from the audio. Rhubarb Lip Sync is an open-source command-line tool that analyses a recording and outputs timed mouth shapes from a small set modelled on classic cartoon mouths; community add-ons bring its output into Blender. Game studios often use audio-driven or text-driven facial animation systems for large amounts of dialogue, and face capture (chapter 12) for hero scenes. In every case the output is a starting point that an animator polishes, especially the closed-lip shapes and the accents.

### Exercises

1. **Thought shot.** Animate a character sitting at a table who notices their phone buzz, decides not to answer, then changes their mind. No dialogue. Show three distinct thoughts.
2. **Viseme breakdown.** Write the visemes for the sentence “Maybe we should leave before five”, and mark which shapes you must hit.
3. **Lip sync.** Animate a 3 to 5 second line of dialogue: jaw pass, then visemes, then face polish. Do a mumble test at the end.

## Chapter 11. Cameras and cinematography

The camera decides what the audience sees, so it is part of the performance, not an afterthought: the same animation can feel intimate, epic, tense or comic depending on where the camera sits and how it moves. This chapter covers shot sizes, lenses, composition, camera movement and continuity, with the Blender settings for each.

### Shot sizes

| Shot | Frames | Use |
| --- | --- | --- |
| Extreme wide (establishing) | The whole location; characters are small | Show where we are |
| Wide (long) | The full body with space around it | Action, body language, relationships in space |
| Medium | From the waist up | Conversation, gesture |
| Medium close-up | From the chest up | Dialogue with emotion |
| Close-up | The face | Emotion, reaction, important thoughts |
| Extreme close-up | Part of the face or an object | Emphasis, tension, detail |

Cutting from wide to close builds intensity; a close-up used everywhere loses its power. Choose the shot size that shows what matters in the moment: a character’s feet in a dance, their eyes in a decision.

### Lenses and field of view

Focal length controls how much of the scene the camera sees and how depth looks. Blender’s default camera uses a 36 mm wide sensor, like a full-frame photography camera, so focal lengths behave as photographers expect. The script below prints the horizontal field of view for common lenses. It was run with `bpy` 5.3.1.

```python
import bpy, math
from bpy_extras import anim_utils
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = 24
scene.frame_start, scene.frame_end = 1, 96

cam_data = bpy.data.cameras.new("ShotCam")
cam = bpy.data.objects.new("ShotCam", cam_data)
bpy.context.collection.objects.link(cam)
scene.camera = cam
cam_data.sensor_fit = 'HORIZONTAL'
cam_data.sensor_width = 36.0          # full-frame sensor, the Blender default

print("lens   horizontal field of view")
for lens in (18, 24, 35, 50, 85, 135):
    cam_data.lens = lens
    print(f"{lens:>3} mm  {math.degrees(cam_data.angle):5.1f} deg")

# A gentle dolly-in: 35 mm lens, camera moves 2 m closer over 4 seconds
cam_data.lens = 35
for frame, y in [(1, -8.0), (96, -6.0)]:
    cam.location = (0, y, 1.6)
    cam.keyframe_insert("location", index=1, frame=frame)

# Handheld feel: low-amplitude noise on rotation, added on top of any keys
cam.rotation_euler = (math.radians(90), 0, 0)
for axis in (0, 2):
    cam.keyframe_insert("rotation_euler", index=axis, frame=1)
bag = anim_utils.action_get_channelbag_for_slot(cam.animation_data.action,
                                                cam.animation_data.action_slot)
for axis in (0, 2):
    fc = bag.fcurves.find("rotation_euler", index=axis)
    noise = fc.modifiers.new('NOISE')
    noise.scale = 12          # frames per wobble: larger is slower
    noise.strength = math.radians(0.8)
    noise.phase = axis * 10   # different seed per axis
rx = bag.fcurves.find("rotation_euler", index=0)
print("tilt wobble (deg from 90) at frames 1,13,25,37:",
      [round(math.degrees(rx.evaluate(f)) - 90, 2) for f in (1, 13, 25, 37)])
```

```text
lens   horizontal field of view
 18 mm   90.0 deg
 24 mm   73.7 deg
 35 mm   54.4 deg
 50 mm   39.6 deg
 85 mm   23.9 deg
135 mm   15.2 deg
tilt wobble (deg from 90) at frames 1,13,25,37: [-0.1, -0.04, -0.1, 0.13]
```

The field of view is 2 × atan(sensor width / (2 × focal length)). What each range does to the image:

| Lens range | Character | Typical use |
| --- | --- | --- |
| Wide (14 to 24 mm) | Exaggerates depth; near things look big, far things small; distorts faces up close | Establishing shots, action, comedy, cramped spaces |
| Normal (35 to 50 mm) | Close to how we perceive the world | Most coverage, natural scenes |
| Long (85 mm and above) | Compresses depth; background looks close and large; flatters faces | Close-ups, isolating a character, voyeuristic or tense moments |

Keep the lens fixed within a shot unless the zoom is the point; changing focal length during a shot (a zoom) reads differently from moving the camera (a dolly), because a zoom does not change perspective. The famous **dolly zoom** (or “Vertigo effect”) moves the camera in while zooming out, so the subject stays the same size while the background appears to stretch away.

**Depth of field** blurs what is out of focus and directs the eye. Enable it in the camera’s properties, set a focus object (a character’s head or an empty you animate) and an f-stop: lower f-stop numbers give shallower focus. A **rack focus**, animating the focus from one subject to another, moves the audience’s attention without a cut.

### Composition

- **Rule of thirds.** Place eyes and subjects near the intersections of a 3 × 3 grid. Blender shows composition guides in the camera’s Viewport Display panel (thirds, golden ratio, centre and more).
- **Look room and lead room.** Leave space in front of a character’s gaze or direction of travel. A character facing a frame edge feels trapped, which can be the point.
- **Headroom.** Keep a small gap above the head in medium shots; cutting into the top of the head in close-ups is normal and intimate.
- **Depth.** Layer foreground, midground and background, and use leading lines (roads, walls, light) to point at the subject.
- **Camera height.** A low camera looking up makes a character powerful; a high camera looking down makes them small or vulnerable. Eye level is neutral.
- **Silhouette in the frame.** Check that the action reads as a shape from this exact camera, as in chapter 4.

### Camera movement

| Move | What it is | Feel |
| --- | --- | --- |
| Pan / tilt | Rotate horizontally / vertically from a fixed position | Following action, revealing |
| Dolly / truck | Move forward and back / sideways | Approaching emotion, travelling with a character |
| Crane / pedestal | Move up and down | Reveals, grand openings and endings |
| Orbit (arc) | Circle around the subject | Drama, showing an object or hero |
| Handheld | Small irregular motion | Documentary realism, tension, chaos |
| Locked off | No movement | Stability, comedy, letting the performance play |

Rules for animating cameras well:

1. **Motivate every move.** The camera follows action, reveals information or expresses emotion. A move for no reason pulls the audience out.
2. **Ease in and out.** Real camera operators accelerate and decelerate smoothly; start and end moves with eases, and avoid sudden stops.
3. **Lead with the subject.** When following a character, let them start moving first; the camera catches up a few frames later, like a real operator reacting.
4. **Add imperfection carefully.** Pure computer moves look sterile. A Noise F-curve modifier on rotation, as in the script above, adds a handheld feel; keep it small, as the wobble of a tenth of a degree shows. Some animators record real phone motion or use camera-shake presets instead.
5. **Use a camera rig.** Parent the camera to empties for pan, tilt and dolly so each move is a separate, clean curve, or install the free Add Camera Rigs extension from the Blender Extensions platform, which builds dolly and crane rigs for you.

Blender’s **Follow Path** and **Track To** or **Damped Track** constraints let a camera travel along a curve while aiming at a target, which is convenient for orbits and flythroughs.

### Continuity and editing

When a scene has several shots, the cuts must make sense to the viewer:

- **The 180-degree rule.** Imagine a line through two characters talking. Keep every camera on one side of the line, so the characters stay on consistent sides of the screen. Crossing it confuses the audience unless you show the camera crossing.
- **Screen direction.** A character who exits right should enter the next shot from the left, so they keep travelling the same way.
- **Match on action.** Cut in the middle of a movement (a door opening, a sit-down), with the action continuing in the next shot; the motion hides the cut.
- **Shot-reverse-shot.** Conversations alternate over-the-shoulder shots on the same side of the line.

In Blender you can put several cameras in one scene and switch between them with **markers bound to cameras** (in the Timeline, Marker ▸ Bind Camera to Markers), which makes a quick edit inside one file. For longer pieces, render shots separately and edit them in the Video Sequencer or a dedicated editor.

### Exercises

1. **Field of view.** What horizontal field of view does a 28 mm lens give on a 36 mm sensor?
2. **Same action, three cameras.** Animate one short action (a character slamming a book on a table) and film it with a wide lens low down, a normal lens at eye level, and a long lens from far away. Describe how each feels.
3. **Conversation.** Block a two-character conversation of four shots that respects the 180-degree rule, using camera markers to cut between them.

## Chapter 12. Motion capture, retargeting and cleanup

Motion capture (mocap) records a real performer’s movement and applies it to a digital character, giving realistic motion quickly, but raw capture is never final: it must be cleaned, retargeted to the character’s proportions, and often edited or exaggerated by an animator. Most game studios and many film studios use capture for body motion, so knowing how to work with it is a core professional skill.

### Capture technologies

| Technology | How it works | Strengths | Weaknesses |
| --- | --- | --- | --- |
| Optical marker-based (Vicon, OptiTrack, Qualisys) | Many infrared cameras track reflective markers on a suit | The most accurate; the film and AAA standard | Expensive studio; markers can be hidden (occlusion) |
| Inertial (Xsens, Rokoko, Perception Neuron) | Sensors in a suit measure orientation | Portable, works anywhere, no occlusion | Position drifts over time; feet can slide or float |
| Markerless video (Move.ai, DeepMotion, Rokoko Video and others) | Machine learning estimates pose from ordinary video | Cheap and quick; phones work | Less accurate; struggles with fast motion and contacts |
| Face capture (head-mounted cameras, phone depth cameras) | Tracks facial features or depth and outputs shape weights | Captures subtle facial performance | Needs a well-built face rig to retarget to (chapter 7) |

Product names change fast in this field; check current options before buying. The workflow below applies to all of them.

### File formats

- **FBX**: the most common interchange format for skeletons and animation between Maya, MotionBuilder, Blender and game engines.
- **BVH** (Biovision Hierarchy): a simple text format holding a skeleton hierarchy and per-frame channel values; widely used for libraries and research. Blender imports it with File ▸ Import ▸ Motion Capture (.bvh).
- **glTF/GLB** and **USD**: increasingly used for real-time and pipeline interchange.
- **C3D**: raw optical marker data, before it is solved onto a skeleton.

### The mocap pipeline

1. **Plan the shoot.** Write a shot list, rehearse, and record extra frames (“handles”) before and after every action. For games, plan loops and transitions: start and end each move in a known pose.
2. **Capture.** Record a calibration pose (T-pose or A-pose) at the start of each session.
3. **Solve.** Software turns marker or sensor data into a skeleton’s joint rotations.
4. **Clean.** Fix noise, foot sliding, gaps and pops (below).
5. **Retarget.** Transfer the motion from the performer’s skeleton to the character’s skeleton, which usually has different proportions and bone names.
6. **Edit and polish.** An animator adjusts timing, strengthens poses, fixes contacts and adds what capture misses: fingers, eyes, props, and exaggeration for the style.

### Retargeting

Retargeting maps each source bone to a target bone, then compensates for differences in proportions and rest pose. Problems it must solve:

- **Rest pose mismatch.** A capture in T-pose applied to a character modelled in A-pose rotates the arms wrongly unless the retargeter accounts for the difference.
- **Proportions.** A short performer’s walk applied to a tall character makes feet slide or float. Good retargeters use IK on the feet and hands to keep contacts.
- **Root and scale.** The hips’ travel must be scaled by the ratio of leg lengths.

Tools: MotionBuilder (the industry standard for capture editing), Maya’s HumanIK, Unreal Engine’s IK Retargeter, Unity’s Humanoid avatar system (which retargets automatically between humanoid rigs), and in Blender, add-ons such as Rokoko’s free plug-in and community retargeting tools. Blender 5.0 added **Copy Global Transform** as a built-in feature, which helps with manual retargeting and fixing contacts by baking world-space transforms from one bone to another.

### Cleanup

Common problems and their fixes:

| Problem | Cause | Fix |
| --- | --- | --- |
| High-frequency jitter (buzzing hands and feet) | Sensor noise | Smoothing filters (Graph Editor: Key ▸ Smooth, or a Butterworth filter in Blender 4.2 and later) |
| Foot sliding | Solver errors, retargeting, inertial drift | Plant feet with IK on the contact frames; lock contact positions |
| Pops and flips | Occlusion, gimbal flips | Delete bad frames and interpolate; Discontinuity (Euler) Filter |
| Floor penetration or floating | Calibration or proportions | Offset the root; use IK for contacts |
| Too many keys to edit | One key per frame from capture | Key reduction (Decimate), or animation layers on top |

The script below shows smoothing and key reduction in pure Python, on a synthetic capture of a hand moving up and down with about 6 mm of sensor noise. It applies a Gaussian-weighted smoothing filter, then a key reduction algorithm (Ramer-Douglas-Peucker) that keeps a key only where the curve departs from a straight line by more than 4 mm. It was run with `bpy` 5.3.1.

```python
import bpy, math, random
from bpy_extras import anim_utils
bpy.ops.wm.read_factory_settings(use_empty=True)
random.seed(7)

# Fake "raw capture": a hand moving up and down, keyed every frame with sensor jitter
hand = bpy.data.objects.new("hand_raw", None)
bpy.context.collection.objects.link(hand)
truth = lambda f: 1.2 + 0.3 * math.sin(f / 120 * math.tau)      # one wave in 5 s at 24 fps
for f in range(1, 121):
    hand.location.z = truth(f) + random.gauss(0, 0.006)          # about 6 mm noise
    hand.keyframe_insert("location", index=2, frame=f)
bag = anim_utils.action_get_channelbag_for_slot(hand.animation_data.action,
                                                hand.animation_data.action_slot)
fc = bag.fcurves.find("location", index=2)
raw = [kp.co.y for kp in fc.keyframe_points]

def jitter(vals):
    """Mean absolute frame-to-frame acceleration: high values read as buzzing."""
    return sum(abs(vals[i-1] - 2*vals[i] + vals[i+1]) for i in range(1, len(vals)-1)) / (len(vals)-2)

# 1. Smooth: a centred Gaussian-weighted average over +-3 frames
w = [math.exp(-(k*k) / (2 * 1.5**2)) for k in range(-3, 4)]
smooth = []
for i in range(len(raw)):
    acc = tot = 0.0
    for k, wk in zip(range(-3, 4), w):
        j = min(max(i + k, 0), len(raw) - 1)
        acc += raw[j] * wk; tot += wk
    smooth.append(acc / tot)

# 2. Reduce keys: Ramer-Douglas-Peucker keeps a key only where the curve
#    would otherwise be more than `tol` away from a straight line
def rdp(points, tol):
    if len(points) < 3:
        return points
    (x0, y0), (x1, y1) = points[0], points[-1]
    def dist(p):
        x, y = p
        t = (x - x0) / (x1 - x0)
        return abs(y - (y0 + t * (y1 - y0)))
    i, d = max(((i, dist(p)) for i, p in enumerate(points[1:-1], 1)), key=lambda t: t[1])
    if d <= tol:
        return [points[0], points[-1]]
    return rdp(points[:i+1], tol)[:-1] + rdp(points[i:], tol)
keys = rdp(list(zip(range(1, 121), smooth)), tol=0.004)

# Write the reduced keys back as Bezier keys and measure the result
fc.keyframe_points.clear()
for f, v in keys:
    fc.keyframe_points.insert(f, v)
fc.update()
cleaned = [fc.evaluate(f) for f in range(1, 121)]
err = max(abs(cleaned[i] - truth(i + 1)) for i in range(120))
print(f"raw:     {len(raw)} keys, jitter {jitter(raw)*1000:.2f} mm/frame^2")
print(f"smooth:  {len(smooth)} keys, jitter {jitter(smooth)*1000:.2f} mm/frame^2")
print(f"cleaned: {len(keys)} keys, jitter {jitter(cleaned)*1000:.2f} mm/frame^2, "
      f"max error from true motion {err*1000:.1f} mm")
worst = max(range(120), key=lambda i: abs(cleaned[i] - truth(i + 1)))
print("worst frame:", worst + 1, "| smooth-only max error:",
      round(max(abs(smooth[i] - truth(i + 1)) for i in range(120)) * 1000, 1), "mm")
```

```text
raw:     120 keys, jitter 11.03 mm/frame^2
smooth:  120 keys, jitter 0.98 mm/frame^2
cleaned: 23 keys, jitter 0.76 mm/frame^2, max error from true motion 12.2 mm
worst frame: 120 | smooth-only max error: 12.2 mm
```

Smoothing cuts the jitter by a factor of about 11, and key reduction then replaces 120 keys with 23 editable ones without adding error: the cleaned curve’s worst error equals the smoothed curve’s. That worst error sits on the very last frame, where the smoothing window runs off the end of the clip and has no data to average. This is exactly why capture sessions record handles before and after each action: you clean the whole take, then trim the handles off, along with the edge errors.

In Blender, the same operations are interactive: Graph Editor ▸ Key ▸ Smooth (Gaussian) and Butterworth Smooth for filtering, and Key ▸ Decimate (by ratio or by allowed error) for key reduction.

### Editing capture as an animator

Treat capture as very good reference that happens to be on your rig. Professional approaches:

- **Layer, don’t destroy.** Put edits on an additive layer (NLA strip in Add or Combine mode in Blender; animation layers in Maya or MotionBuilder) so the capture stays intact underneath.
- **Re-time.** Speed up anticipations and slow down accents; capture timing is real but not always clear.
- **Push the poses.** Exaggerate key poses slightly for clarity, especially in stylised games.
- **Fix contacts with IK.** Plant feet and hands precisely; audiences notice a sliding foot instantly.
- **Add what’s missing.** Fingers, eyes, facial animation, props and secondary motion are often keyed by hand.

### Exercises

1. **Tolerance.** Rerun the script with `tol=0.001` and `tol=0.01`. How many keys does each keep, and what happens to the error?
2. **BVH round trip.** Download a free BVH clip from a public capture library (for example the CMU Graphics Lab Motion Capture Database), import it into Blender, and identify three cleanup problems.
3. **Retarget.** Retarget that clip onto a Rigify or Mixamo character and fix the foot contacts with IK.

## Chapter 13. Procedural and scripted animation with Blender Python

Scripts let you generate motion that would be tedious or impossible to key by hand, such as overlap on a long chain, springy secondary motion, crowds of objects or data-driven animation, and they automate the repetitive parts of an animator’s day. This chapter covers the four ways to animate with code in Blender (writing keys, drivers, handlers and baked simulations), with tested examples. It assumes the `bpy` basics from *Blender for Game Developers*, chapter 13.

### Four ways to animate with code

| Method | How it works | Best for | Drawback |
| --- | --- | --- | --- |
| Write keyframes | A script inserts keys once; the result is normal animation | Generating cycles, overlap, crowds; anything an animator will edit afterwards | Must rerun the script if inputs change |
| Drivers | An expression is evaluated live every update | Rig behaviour, simple procedural motion (spins, bobs) | Limited to expressions; hard to debug in bulk |
| Handlers (`bpy.app.handlers.frame_change_pre` and others) | A Python function runs on every frame change | Live procedural systems during previews | Slow; does not travel to game engines; needs scripts enabled |
| Bake a simulation | Run your own physics or logic in Python, then write the result as keys | Springs, flocking, anything stateful | Must re-bake after changes |

The first and last methods produce ordinary keys, which is what you want for anything that must be exported to a game engine or edited by an animator. Live methods are fine for renders made inside Blender.

### Example 1: procedural overlap on a chain

Chapter 9 described overlap on a tail as “animate the base, then offset each child”. The script below does exactly that: it designs one motion for the base of a five-bone tail and writes keys for every bone, each playing the motion 2 frames later than its parent and slightly stronger toward the tip. It was run with `bpy` 5.3.1.

```python
import bpy, math
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = 24
scene.frame_start, scene.frame_end = 1, 48

# Build a five-bone tail chain along -Y
arm = bpy.data.armatures.new("TailRig")
rig = bpy.data.objects.new("TailRig", arm)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='EDIT')
parent = None
names = []
for i in range(5):
    b = arm.edit_bones.new(f"tail.{i+1:02d}")
    b.head = (0, -0.3 * i, 1.0)
    b.tail = (0, -0.3 * (i + 1), 1.0)
    if parent:
        b.parent, b.use_connect = parent, True
    parent = b
    names.append(b.name)
bpy.ops.object.mode_set(mode='POSE')

def base_swing(f):
    """The only hand-designed motion: the base swings side to side twice in 48 frames."""
    return math.radians(25) * math.sin((f - 1) / 24 * math.tau)

DELAY = 2      # frames each bone lags its parent
GAIN = 1.15    # each bone swings a little more than the one before (looser tip)
for f in range(1, 49):
    for i, name in enumerate(names):
        pb = rig.pose.bones[name]
        pb.rotation_mode = 'XYZ'
        # Bone i plays the base motion i*DELAY frames late, scaled up toward the tip.
        # Rotations are local, so the chain's total bend adds up along the tail.
        pb.rotation_euler.z = base_swing(f - i * DELAY) * (GAIN ** i) / (1 + i * 0.6)
        pb.keyframe_insert("rotation_euler", index=2, frame=f)

def tip_x(f):
    scene.frame_set(f)
    return (rig.matrix_world @ rig.pose.bones[names[-1]].tail).x

base_peak = max(range(1, 25), key=lambda f: base_swing(f))
tip_peak = max(range(1, 25), key=lambda f: tip_x(f))
print(f"base reaches its extreme on frame {base_peak}, tip on frame {tip_peak}")
print("tip X every 4 frames:", [round(tip_x(f), 2) for f in range(1, 25, 4)])
```

```text
base reaches its extreme on frame 7, tip on frame 9
tip X every 4 frames: [-0.55, 0.6, 1.06, 0.55, -0.6, -1.06]
```

The tip reaches its extreme 2 frames after the base, and on frame 1 it is still swinging from the previous cycle (X = -0.55) while the base is centred: a wave travels down the tail. Because the sine has a whole number of cycles in 48 frames, the result loops. Change `DELAY` and `GAIN` to make the tail stiffer or looser. The keys are ordinary keys, so an animator can open the Graph Editor and adjust any frame by hand.

### Example 2: a baked spring and a driver

Secondary motion such as an antenna, a ponytail or a backpack responds to the body’s acceleration. A **damped spring** models this: the follower accelerates toward its target in proportion to the distance (stiffness) and loses speed in proportion to its velocity (damping). The script simulates the spring in Python, bakes the result to keys, and then adds a keyless hover bob with a driver that uses the built-in `frame` variable.

```python
import bpy, math
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = 24
scene.frame_start, scene.frame_end = 1, 48

# A robot body that dashes 2 m along X between frames 1 and 12, then stops dead
body = bpy.data.objects.new("body", None)
bpy.context.collection.objects.link(body)
for f, x in [(1, 0.0), (12, 2.0)]:
    body.location.x = x
    body.keyframe_insert("location", index=0, frame=f)

# An antenna tip that follows the body through a damped spring, baked to keys
antenna = bpy.data.objects.new("antenna_tip", None)
bpy.context.collection.objects.link(antenna)
STIFFNESS, DAMPING = 120.0, 9.0          # per second^2 and per second
dt = 1.0 / scene.render.fps
SUBSTEPS = 4
pos, vel = 0.0, 0.0
log = []
for f in range(1, 49):
    scene.frame_set(f)
    target = body.location.x
    for _ in range(SUBSTEPS):            # semi-implicit Euler, small steps for stability
        acc = STIFFNESS * (target - pos) - DAMPING * vel
        vel += acc * dt / SUBSTEPS
        pos += vel * dt / SUBSTEPS
    antenna.location.x = pos
    antenna.keyframe_insert("location", index=0, frame=f)
    log.append((f, target, pos))

for f, t, p in log[8:30:3]:
    print(f"frame {f:>2}: body {t:4.2f}  antenna {p:4.2f}  lag {p - t:+.2f}")

# A driver can also animate procedurally with no keys at all: a hover bob
drv = body.driver_add("location", 2).driver
drv.expression = "0.05 * sin(frame / 24 * 2 * pi)"
for f in (1, 7, 13, 19):
    scene.frame_set(f)
    print(f"frame {f:>2}: hover z {body.location.z:+.3f}")
```

```text
frame  9: body 1.63  antenna 1.21  lag -0.42
frame 12: body 2.00  antenna 2.01  lag +0.01
frame 15: body 2.00  antenna 2.23  lag +0.23
frame 18: body 2.00  antenna 2.07  lag +0.07
frame 21: body 2.00  antenna 1.95  lag -0.05
frame 24: body 2.00  antenna 1.96  lag -0.04
frame 27: body 2.00  antenna 2.00  lag +0.00
frame 30: body 2.00  antenna 2.01  lag +0.01
frame  1: hover z +0.013
frame  7: hover z +0.048
frame 13: hover z -0.013
frame 19: hover z -0.048
```

The output reads like an animator’s checklist for follow-through: the antenna drags 42 cm behind during the dash, overshoots by 23 cm three frames after the body stops, swings back past the rest point, and settles by frame 27. Raising `DAMPING` settles it faster with less overshoot; raising `STIFFNESS` makes it snappier. Splitting each frame into substeps keeps the simulation stable when the spring is stiff.

The driver uses the scene’s current frame directly. Expressions built from simple maths functions like this one run in Blender’s fast built-in evaluator and do not need scripts enabled.

### Handlers

A **handler** is a Python function Blender calls at a moment such as before or after each frame change, or after loading a file:

```python
import bpy

def spin(scene, depsgraph=None):
    ob = scene.objects.get("Fan")
    if ob:
        ob.rotation_euler.z = scene.frame_current * 0.25

bpy.app.handlers.frame_change_pre.append(spin)
```

Handlers are powerful for live previews, but the motion exists only while the script runs: it is not keyed, it will not export to a game engine, and anyone who opens the file without enabling scripts sees nothing. Use them for tools and previews, and bake to keys for delivery. Run with the bpy module 5.3.1 on an empty named Fan, setting the scene to frames 1, 10 and 20 gave rotations of 0.25, 2.5 and 5.0 radians.

### Other procedural tools

- **F-curve modifiers** (chapter 2): Noise, Cycles and Generator add procedural motion to keyed channels without code.
- **Geometry Nodes** can animate geometry procedurally from the scene time (the Scene Time node), which suits motion graphics, mechanical systems and effects. The Blender books cover Geometry Nodes in depth.
- **Simulation zones** in Geometry Nodes (since Blender 4.0) run frame-to-frame simulations inside a node tree, such as particles that remember their velocity.
- **Physics**: rigid bodies, cloth and soft bodies can generate secondary motion that you bake to keys or caches.

### Automating everyday animation tasks

Scripts also save time on non-creative chores. Useful small tools to write:

| Tool | What it does |
| --- | --- |
| Key snapper | Snaps every key in every action to whole frames before export |
| Euler cleaner | Runs the discontinuity filter over all rotation curves |
| Batch playblast | Renders viewport previews of every shot overnight |
| Pose mirror and reset | Resets selected controls to rest, or mirrors a pose using the `.L` and `.R` naming convention |
| Action report | Lists every action, its frame range, slot and key count for a game’s animation list |

Blender 5.3 added a built-in operator for converting animation between rotation modes (in the Object and Pose Animation menus), which replaces one of the most common custom scripts.

### Exercises

1. **Stiffer tail.** Change Example 1 so the tail is stiff near the base and very loose at the tip. Which two numbers did you change?
2. **Critical damping.** For a spring with stiffness k, critical damping (fastest settle with no overshoot) is 2√k. Set `DAMPING` to that value for `STIFFNESS = 120` and rerun. What is the largest overshoot now?
3. **Action report.** Write a script that prints, for every action in a file, its name, its frame range and the number of F-curves in each of its slots.

## Chapter 14. Game animation: loops, root motion, state machines and blending

Game animation is interactive: instead of one fixed performance, you build a library of short clips that the engine selects, blends and adjusts in real time in response to the player. That changes the craft. Clips must loop and connect cleanly, respond instantly, and keep feet on uneven ground the animator never saw. This chapter covers what game animators deliver and how engines put it together.

### The animation set

A typical third-person character needs dozens to hundreds of clips:

| Category | Examples | Notes |
| --- | --- | --- |
| Locomotion cycles | Idle, walk, jog, run, sprint, crouch walk, strafes in 4 or 8 directions | Must loop seamlessly; speeds must match gameplay |
| Starts, stops and turns | Walk start, run stop, turn on the spot 90 and 180 degrees, pivots | Make movement feel grounded instead of sliding |
| Actions | Attacks, reloads, interacts, pick up, open door | Need clear gameplay timing: when the hit lands, when the action can be cancelled |
| Reactions | Hit reacts, knockdowns, get up, deaths | Often several variations to avoid repetition |
| Traversal | Jump start, loop and land; climb, vault, ledge grab | Usually split into parts so jumps of any height work |
| Additives | Breathing, leaning, aim offsets, flinches | Layered on top of other clips |
| Facial and dialogue | Expressions, lip sync | Often a separate system |

### Loops

A looping clip’s last frame must lead seamlessly into its first. In Blender, key the first pose, copy it to the frame after the end (so the curves can ease into it), set the action’s end one frame earlier so that duplicate frame is not exported, and check the curves with a Cycles modifier as in chapter 8. Common faults are a pop at the seam (values differ) and a hitch (values match but the slopes do not).

### Root motion versus in-place animation

There are two ways to move a character through a game world:

1. **In-place animation.** Clips are authored on a treadmill. Gameplay code moves the character’s capsule, and the animation’s speed is tuned to match. This gives the designers full control and is very responsive, but feet slide if the speeds disagree.
2. **Root motion.** Clips contain the real travel, stored on the **root** bone. The engine reads the root’s movement each frame and applies it to the character’s capsule. Movement then matches the animation exactly, which is ideal for attacks, vaults and anything with an irregular path, but the animation now controls gameplay, which can feel less responsive.

Most games mix them: in-place or speed-matched locomotion, root motion for actions. Either way, the animator must put the right motion on the root. The script below takes a walk whose hips travel through the world (as motion capture delivers it) and extracts the smooth forward travel onto a root bone, leaving only the bob, sway and stride surge on the hips. It was run with `bpy` 5.3.1.

```python
import bpy
from bpy_extras import anim_utils
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = 30                      # games usually author at 30 fps
scene.frame_start, scene.frame_end = 1, 30

def empty(name, parent=None):
    ob = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(ob)
    ob.parent = parent
    return ob

def curve(ob, i):
    bag = anim_utils.action_get_channelbag_for_slot(ob.animation_data.action,
                                                    ob.animation_data.action_slot)
    return bag.fcurves.find("location", index=i)

# An "in-world" walk, as capture delivers it: the hips travel 1.4 m forward in
# one second, with a 5 cm bob, a 2 cm sway and a small surge in each step.
root = empty("root")
hips = empty("hips", parent=root)
for f in range(1, 31):
    t = (f - 1) / 30
    hips.location = (0.02 * ((f % 30) / 15 - 1), 1.4 * t + 0.03 * ((f % 15) / 7.5 - 1) ** 2,
                     0.95 + 0.05 * abs(((f - 1) % 15) / 7.5 - 1))
    hips.keyframe_insert("location", frame=f)

# Root motion extraction: move the smooth forward travel onto the root,
# leave the bob, sway and stride variation on the hips.
hy = curve(hips, 1)
start, end = hy.evaluate(1), hy.evaluate(30)
speed_per_frame = (end - start) / 29
for f in range(1, 31):
    root_y = start + speed_per_frame * (f - 1)          # straight, constant-speed line
    root.location.y = root_y
    root.keyframe_insert("location", index=1, frame=f)
for kp in hy.keyframe_points:
    f = kp.co.x
    kp.co.y -= start + speed_per_frame * (f - 1)
hy.update()                                        # recalculate the handles

def world_y(f):
    scene.frame_set(f)
    return root.matrix_world.translation.y, hips.matrix_world.translation.y

print(f"root speed: {speed_per_frame * 30:.2f} m/s")
for f in (1, 8, 15, 22, 30):
    r, h = world_y(f)
    print(f"frame {f:>2}: root {r:5.3f}  hips world {h:5.3f}  hips local {curve(hips, 1).evaluate(f):+.3f}")
```

```text
root speed: 1.41 m/s
frame  1: root 0.023  hips world 0.023  hips local +0.000
frame  8: root 0.351  hips world 0.327  hips local -0.024
frame 15: root 0.679  hips world 0.683  hips local +0.004
frame 22: root 1.008  hips world 0.980  hips local -0.028
frame 30: root 1.383  hips world 1.383  hips local +0.000
```

The hips’ world positions are unchanged (the character looks identical), but the motion is now split into two useful parts. The root travels in a straight line at a constant 1.41 m/s, which the engine can apply to the capsule or use as the clip’s authored speed. The hips keep only a few centimetres of surge, which is the part of the motion that makes a walk look alive. For a looping clip, check that the root’s travel per cycle divided by the cycle length matches the gameplay speed.

### State machines

An **animation state machine** decides which clip plays. Each **state** plays a clip or a blend of clips, and **transitions** between states fire on conditions from gameplay (speed, a jump button, being hit) with a blend time.

| From | To | Condition | Blend |
| --- | --- | --- | --- |
| Locomotion | Jump start | Jump pressed and on the ground | 0.05 to 0.1 s |
| Jump start | Jump loop (falling) | Jump start clip finished | 0.1 s |
| Jump loop | Land | Touched the ground | 0.05 s |
| Land | Locomotion | Land clip finished, or the player moves (early exit) | 0.15 to 0.2 s |
| Any state | Hit react | Took damage | 0.05 s |

Names by engine: Unity’s **Animator Controller** (Mecanim), Unreal’s **Animation Blueprint** state machines, Godot’s **AnimationTree** with an AnimationNodeStateMachine. All share the same ideas: states, transitions, parameters set by gameplay code, and sub-state machines for grouping.

Animator jobs in a state machine:

- **Exit times and cancel windows.** Mark the frame where an attack can be interrupted or chained, usually with an **animation event** (Unity) or **notify** (Unreal) at that frame. Events also trigger footstep sounds, particle effects and hit detection.
- **Matching poses at transitions.** A transition blends from wherever the current clip is, so clips that start and end in a shared neutral pose blend more cleanly.
- **Short blend times for responsiveness.** Long blends look smooth but feel laggy to the player.

### Blend spaces

A **blend space** (Unreal’s term; Unity calls it a **blend tree**; Godot a BlendSpace1D or BlendSpace2D) blends several clips by one or two parameters, such as speed and direction. The engine computes weights for the clips nearest the current parameter value and, for cycles, keeps them **synchronised** so the feet stay in phase. The plain-Python script below does the arithmetic a 1D speed blend space performs every frame.

```python
# Pure Python: the arithmetic a game engine's 1D blend space does every frame.
clips = [            # name, length in seconds, speed the clip was authored for (m/s)
    ("idle", 2.0, 0.0),
    ("walk", 1.0, 1.4),
    ("run",  0.667, 4.8),
]

def blend(speed):
    """Return (weights, playback rates) for a requested movement speed."""
    if speed <= clips[0][2]:
        return {clips[0][0]: 1.0}, {clips[0][0]: 1.0}
    for (a, la, sa), (b, lb, sb) in zip(clips, clips[1:]):
        if speed <= sb:
            t = (speed - sa) / (sb - sa)
            w = {a: 1 - t, b: t}
            # Sync: both cycles play at the same normalised rate so feet stay in phase.
            # The blended cycle length is interpolated, and each clip is time-scaled to it.
            if a == "idle":                          # idle is not a cycle in step with the walk
                rates = {a: 1.0, b: 1.0}
            else:
                length = (1 - t) * la + t * lb
                rates = {a: la / length, b: lb / length}
            return w, rates
    name, _, top = clips[-1]
    return {name: 1.0}, {name: speed / top}          # faster than authored: speed the run up

for s in (0.0, 0.7, 1.4, 2.5, 4.8, 5.5):
    w, r = blend(s)
    ws = ", ".join(f"{k} {v:.2f}" for k, v in w.items())
    rs = ", ".join(f"{k} x{v:.2f}" for k, v in r.items())
    print(f"speed {s:3.1f} m/s -> weights: {ws:<22} playback: {rs}")
```

```text
speed 0.0 m/s -> weights: idle 1.00              playback: idle x1.00
speed 0.7 m/s -> weights: idle 0.50, walk 0.50   playback: idle x1.00, walk x1.00
speed 1.4 m/s -> weights: idle 0.00, walk 1.00   playback: idle x1.00, walk x1.00
speed 2.5 m/s -> weights: walk 0.68, run 0.32    playback: walk x1.12, run x0.75
speed 4.8 m/s -> weights: walk 0.00, run 1.00    playback: walk x1.50, run x1.00
speed 5.5 m/s -> weights: run 1.00               playback: run x1.15
```

At 2.5 m/s the walk speeds up by 12 percent and the run slows down by 25 percent, so both complete a cycle in the same 0.89 s and their foot contacts line up. Two weaknesses are visible too, and they shape what animators are asked for. At 0.7 m/s the walk plays at full speed at half weight, so the feet slide against the ground; games fix this with a dedicated slow walk, with start and stop clips, or by scaling playback. And a blended walk and run is a gait no person uses; it passes at speed but looks odd if a character lingers there, so many games add a jog clip at about 3 m/s.

### Additive animation and layers

An **additive** clip stores the difference from a reference pose rather than a full pose. The engine adds it on top of whatever else is playing: a breathing additive on an idle, an aim offset that bends the spine up and down while the legs run, a flinch while the character keeps walking. **Layers** (Unity: Animator layers with avatar masks; Unreal: layered blend per bone) restrict a clip to part of the body, such as upper-body reloading while the lower body runs.

### Runtime adjustments

Engines modify animation at runtime so a finite set of clips fits an infinite variety of situations:

- **Foot IK** raises and lowers feet and hips to match uneven ground and stairs.
- **Look-at and aim IK** turns the head and spine toward targets.
- **Hand IK** places hands on weapons, ledges and doors.
- **Procedural physics** for secondary motion, ragdolls and hit reactions blended with keyframed animation.
- **Motion matching** picks, many times a second, the frame in a large motion database whose pose and future trajectory best match what the player is asking for. It replaces large hand-built state machines for locomotion in many modern AAA games, and needs long unstructured capture takes rather than tidy cycles.

### Performance budgets

Animation costs memory and processing per character on screen. Keep within budgets by limiting bone counts (often 50 to 100 for a hero, fewer for crowds), limiting skin influences to 4 per vertex where the target platform requires it, using animation compression settings in the engine, and avoiding animating scale unless needed, since scale channels add data.

### Exercises

1. **Root speed.** A run cycle is 20 frames at 30 fps and the root travels 3.2 m per cycle. What gameplay speed should the designers use?
2. **Jog.** Add a 3.0 m/s jog clip of 0.8 s to the blend space script and print the weights and playback rates at 2.5 m/s and 4.0 m/s.
3. **State machine.** Design the states and transitions for a character who can idle, walk, run, crouch, jump and take damage. Draw it on paper, then build it in Unity, Godot or Unreal with placeholder clips.

## Chapter 15. Exporting animation to Unity, Godot and three.js

An animation is only finished when it plays correctly in the engine, and most game animation bugs happen at export: wrong scale, flipped axes, missing clips, sliding loops or bones the engine cannot find. This chapter gives a clean export checklist, a tested Blender export script, and the import steps for the three engines covered in the library. *Advanced Blender for Game Developers*, chapter 18, builds a full validation and multi-engine export pipeline; this chapter covers the animation-specific essentials.

### Formats

| Format | Strengths | Engines |
| --- | --- | --- |
| glTF 2.0 (.glb binary, .gltf text) | Open standard, compact, precise; carries meshes, skins, shape keys, materials and multiple named animations | Godot (native), three.js (native), Unity (with the glTFast package), Unreal (built-in importer) |
| FBX | Industry workhorse; every DCC and engine reads it | Unity (native), Unreal (native), Godot (via its FBX importer) |
| .blend directly | No export step | Godot imports .blend files by running Blender in the background (needs Blender installed and its path set) |

For Godot and three.js, prefer glTF. For Unity, FBX is the traditional route and glTF works through glTFast. Whichever you use, export a test character early in a project and fix the pipeline before animating hundreds of clips.

### The animation export checklist

1. **Scale and units.** Model and animate in metres at real scale. Apply object scale (Ctrl A ▸ Scale) on the armature and meshes before rigging, or scale will be baked oddly into every bone.
2. **Axes.** Blender is Z-up; glTF, Unity and Godot are Y-up. The exporters convert, but rest poses with stray rotations on the armature object cause tilted characters. Keep the armature object at zero rotation.
3. **Root bone.** Keep one root bone at the origin as the top of the hierarchy, and put root motion on it (chapter 14).
4. **Deform bones only.** Engines need only the deform skeleton. Control and mechanism bones should be excluded (FBX: Only Deform Bones; in glTF use the Deforming Bones Only option), which means the controls’ motion must be **baked** onto the deform bones.
5. **Bake.** Constraints, IK, drivers and F-curve modifiers do not export. Bake the final motion to keys on the deform bones (Pose ▸ Animation ▸ Bake Action, with Visual Keying and Clear Constraints, on a copy) or let the exporter sample every frame.
6. **One clip per action.** Name actions clearly (`Walk`, `Run`, `Attack_01`), keep each in its own action, and export them as separate clips (the glTF exporter’s Actions or NLA Tracks mode; FBX’s All Actions or NLA Strips).
7. **Frame ranges and loops.** Set each action’s frame range (Action Properties ▸ Manual Frame Range) so loops do not include the duplicate closing frame.
8. **Whole frames.** Snap keys to whole frames, and author at the frame rate your team agreed (often 30 fps).
9. **Skin limits.** Limit vertex influences to what the engine supports (commonly 4) and normalise weights.
10. **Test in engine.** Watch every clip in the engine, looping, at gameplay speed.

### A tested export

The script below builds a tiny skinned character with a three-bone skeleton and two actions, a looping wave and a one-shot bow, pushes each to an NLA track, and exports a GLB with one animation per track and every frame sampled. It then reads the GLB back to check what an engine will receive. It was run with `bpy` 5.3.1.

```python
import bpy, json, math, struct, os, tempfile
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = 30

# A tiny rigged character: a two-bone "arm" with a box mesh weighted to it
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 1))
mesh = bpy.context.active_object
mesh.scale = (0.2, 0.2, 1.0); bpy.ops.object.transform_apply(scale=True)
arm = bpy.data.armatures.new("Rig")
rig = bpy.data.objects.new("Rig", arm)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='EDIT')
root = arm.edit_bones.new("root"); root.head = (0, 0, 0); root.tail = (0, 0.3, 0)
b1 = arm.edit_bones.new("upper"); b1.head = (0, 0, 0.5); b1.tail = (0, 0, 1.0); b1.parent = root
b2 = arm.edit_bones.new("lower"); b2.head = b1.tail; b2.tail = (0, 0, 1.5)
b2.parent, b2.use_connect = b1, True
bpy.ops.object.mode_set(mode='OBJECT')
mesh.select_set(True); rig.select_set(True); bpy.context.view_layer.objects.active = rig
bpy.ops.object.parent_set(type='ARMATURE_AUTO')

# Two actions: a looping wave and a one-shot bow. Each is pushed to an NLA track
# so the exporter sees it as a separate clip.
def make_action(name, keys):
    rig.animation_data_create()
    action = bpy.data.actions.new(name)
    rig.animation_data.action = action
    pb = rig.pose.bones["lower"]; pb.rotation_mode = 'XYZ'
    for f, deg in keys:
        pb.rotation_euler.x = math.radians(deg)
        pb.keyframe_insert("rotation_euler", index=0, frame=f)
    action.use_fake_user = True
    track = rig.animation_data.nla_tracks.new(); track.name = name
    track.strips.new(name, int(keys[0][0]), action)
    rig.animation_data.action = None
make_action("Wave", [(1, -30), (16, 30), (31, -30)])
make_action("Bow",  [(1, 0), (10, 70), (25, 70), (40, 0)])

out = os.path.join(tempfile.mkdtemp(), "character.glb")
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB',
                          export_animations=True, export_animation_mode='NLA_TRACKS',
                          export_force_sampling=True)          # bake every frame for engines

# Read the GLB's JSON chunk to check what the engine will receive
with open(out, "rb") as fh:
    fh.read(12)                                     # header: magic, version, length
    length, kind = struct.unpack("<I4s", fh.read(8))
    gltf = json.loads(fh.read(length))
print(f"file size: {os.path.getsize(out)} bytes, nodes: {[n['name'] for n in gltf['nodes']]}")
print(f"skins: {len(gltf.get('skins', []))}, joints: {len(gltf['skins'][0]['joints'])}")
for anim in gltf["animations"]:
    inputs = [gltf["accessors"][s["input"]] for s in anim["samplers"]]
    duration = max(a["max"][0] for a in inputs) - min(a["min"][0] for a in inputs)
    counts = sorted({a["count"] for a in inputs})
    print(f"animation {anim['name']:<5} {len(anim['channels'])} channels, "
          f"sample counts {counts}, {duration:.2f} s")
```

```text
file size: 8248 bytes, nodes: ['lower', 'upper', 'root', 'Cube', 'Rig']
skins: 1, joints: 3
animation Wave  9 channels, sample counts [2, 31], 1.00 s
animation Bow   9 channels, sample counts [2, 40], 1.30 s
```

The GLB holds one skin with three joints and two named clips. Each clip has 9 channels (translation, rotation and scale for each of 3 bones). The animated channel is sampled on every frame (31 samples for the 1-second wave, 40 for the 1.3-second bow), while the exporter stores unchanging channels with just 2 samples to save space. The wave is 1.00 s long: frames 1 to 31 at 30 fps. For a seamless loop in an engine, the last sample duplicates the first; either set the action’s frame range to 1 to 30 before export, or trim it in the engine. (The bpy module also printed a harmless warning that its optional MeshOptimizer library was missing; it does not affect this export.)

### Unity 6

1. **Import.** Drop the FBX (or GLB with glTFast installed) into the Assets folder.
2. **Rig tab.** Choose **Humanoid** for human characters, which maps the skeleton to Unity’s Avatar so clips can be retargeted between humanoid characters, or **Generic** for anything else (creatures, robots, props). Check that the Avatar configuration shows every bone mapped.
3. **Animation tab.** Each clip appears with its frame range. Tick **Loop Time** (and Loop Pose if needed) for cycles. Root motion settings for each clip decide whether root rotation and position are baked into the pose or extracted; Unity shows loop-match indicators that turn green when the start and end poses match.
4. **Animator.** Build an Animator Controller (state machine) and assign it to the Animator component. Tick **Apply Root Motion** for root-motion clips.
5. **Events.** Add animation events in the clip’s import settings, for footsteps and hit frames.

From Blender, typical FBX settings for Unity: Apply Scalings set to FBX All, Forward -Z and Up Y, Apply Transform enabled, Only Deform Bones on, Add Leaf Bones off, Bake Animation on. Test with your Unity version, since defaults and recommendations shift between releases. These steps were written against the Unity 6 manual and were not run here.

### Godot 4

1. **Import.** Copy the GLB (or .blend) into the project. Godot imports it as a scene with an **AnimationPlayer** holding every clip.
2. **Loops.** In the Advanced Import Settings dialog, set each animation’s loop mode, or name clips with a `-loop` or `_loop` suffix in Blender, which Godot reads as an import hint and loops automatically.
3. **Retargeting.** For humanoids, set a **BoneMap** with the SkeletonProfileHumanoid in the import settings so animations can be shared between characters.
4. **AnimationTree.** Add an AnimationTree node with an AnimationNodeStateMachine or BlendSpace1D/2D root, as in chapter 14.
5. **Root motion.** Set the AnimationTree’s root motion track to the root bone, then read the motion each frame and apply it to the CharacterBody3D.

```gdscript
# Godot 4: apply root motion from an AnimationTree to a CharacterBody3D (not run here)
extends CharacterBody3D
@onready var tree: AnimationTree = $AnimationTree

func _physics_process(delta: float) -> void:
    var motion: Vector3 = tree.get_root_motion_position()
    velocity = (global_transform.basis * motion) / delta
    move_and_slide()
```

### three.js

three.js loads glTF with **GLTFLoader** and plays clips through an **AnimationMixer**, one per model. *Building 3D Browser Games with three.js* (chapter 7) covers the mixer in depth; the essentials:

```javascript
// three.js: load a GLB, play a looping clip and cross-fade to another (not run here)
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

const clock = new THREE.Clock();
let mixer, actions = {};

new GLTFLoader().load('character.glb', (gltf) => {
  scene.add(gltf.scene);
  mixer = new THREE.AnimationMixer(gltf.scene);
  for (const clip of gltf.animations) actions[clip.name] = mixer.clipAction(clip);
  actions.Wave.play();                                   // loops by default
  actions.Bow.setLoop(THREE.LoopOnce).clampWhenFinished = true;
});

function bow() {                                         // blend over 0.25 s
  actions.Bow.reset().play();
  actions.Wave.crossFadeTo(actions.Bow, 0.25, false);
}

renderer.setAnimationLoop(() => {
  if (mixer) mixer.update(clock.getDelta());
  renderer.render(scene, camera);
});
```

three.js has no built-in state machine or root motion: you write the state logic in JavaScript, and for root motion you read the root bone’s movement each frame and move the model yourself, or author in-place clips. Keep GLB files small for the web by sampling only what moves (the exporter’s default optimisation, seen in the script above) and compressing meshes.

### Troubleshooting

| Symptom in engine | Likely cause | Fix |
| --- | --- | --- |
| Character is 100 times too big or small | Unit scale mismatch | Apply scale; check exporter scale and unit options |
| Character lies on its back | Axis conversion or rotated armature object | Zero the armature’s rotation; check Forward and Up settings |
| Animation plays but IK or constraints are missing | Constraints do not export | Bake to deform bones, or sample all frames |
| Visible hitch every loop | Duplicate closing frame or mismatched slopes | Trim the range; match first and last poses |
| Feet slide | Speed mismatch between root motion or gameplay speed and the clip | Measure the clip’s speed (chapter 14) |
| Extra bones or “\_end” bones | Leaf bones or control bones exported | Only Deform Bones; Add Leaf Bones off |
| Mesh spikes when animating | Too many influences or unnormalised weights | Limit to 4 influences and normalise |

### Exercises

1. **Trim the loop.** Change the export script so the Wave clip exports 30 samples instead of 31, and confirm the duration becomes 0.97 s.
2. **Round trip.** Export the GLB and load it in three.js, Godot or Unity. Make the Wave loop and trigger the Bow with a key press.
3. **Diagnose.** A character imported into Godot plays its run with a visible hitch every cycle. List three things to check, in order.

## Chapter 16. Rendering and compositing animation

Rendering turns a scene into finished frames, and for animation the main concerns are different from a single still: consistency from frame to frame, render time multiplied by thousands of frames, motion blur, and a pipeline that survives crashes. This chapter covers the settings that matter for animation, playblasts, render passes and compositing. For lighting and portfolio-quality stills, see *Advanced Blender for Game Developers*, chapter 16.

### Playblasts first

A **playblast** is a fast preview rendered from the viewport, used for reviews and for judging timing. In Blender: View ▸ Viewport Render Animation, from the shot camera, with overlays turned off. Make playblasts constantly; render final frames only when the animation is approved. A playblast at full frame rate tells you more about timing than any number of beautiful stills.

### Render engines

| Engine | How it works | Speed | Use for animation |
| --- | --- | --- | --- |
| EEVEE | Real-time rasterisation with screen-space and ray-traced effects | Seconds per frame or faster on a GPU | Stylised work, previz, motion graphics, most personal projects, game-like looks |
| Cycles | Path tracing | Seconds to minutes per frame | Photoreal lighting, final film-quality frames |
| Workbench | Viewport shading | Near instant | Playblasts, clay renders, technical previews |

Render time adds up quickly: a 1-minute shot at 24 fps is 1,440 frames, so 2 minutes per frame is 48 hours. Estimate before committing, and plan for re-renders.

### Settings that matter for animation

The script below sets up a small scene with a falling ball and renders three frames with Cycles on the CPU, using settings suited to animation. It was run with `bpy` 5.3.1.

```python
import bpy, os, time, tempfile
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = 24
scene.frame_start, scene.frame_end = 1, 25

# Scene: a ball that falls onto a floor, a camera and a sun
bpy.ops.mesh.primitive_plane_add(size=20)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.5, segments=48, ring_count=24)
ball = bpy.context.active_object
bpy.ops.object.shade_smooth()
for f, z in [(1, 4.0), (13, 0.5), (25, 4.0)]:
    ball.location.z = z
    ball.keyframe_insert("location", index=2, frame=f)
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
scene.collection.objects.link(cam)
cam.location = (0, -9, 2.2); cam.rotation_euler = (1.45, 0, 0)
scene.camera = cam
sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", 'SUN'))
scene.collection.objects.link(sun); sun.rotation_euler = (0.8, 0.2, 0.5)
sun.data.energy = 3.0

# Render settings for an animation
r = scene.render
r.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = 32
scene.cycles.use_denoising = True
r.resolution_x, r.resolution_y, r.resolution_percentage = 640, 360, 100
r.use_motion_blur = True
r.motion_blur_shutter = 0.5                  # a 180-degree shutter, the film standard
r.image_settings.file_format = 'PNG'         # an image sequence survives crashes
out_dir = tempfile.mkdtemp()

for frame in (1, 10, 13):
    scene.frame_set(frame)
    r.filepath = os.path.join(out_dir, f"ball_{frame:04d}")
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    print(f"frame {frame:>2}: rendered in {time.time() - t0:4.1f} s -> {os.path.basename(r.filepath)}.png")
print("files:", sorted(os.listdir(out_dir)))
```

```text
frame  1: rendered in  3.0 s -> ball_0001.png
frame 10: rendered in  2.9 s -> ball_0010.png
frame 13: rendered in  2.8 s -> ball_0013.png
files: ['ball_0001.png', 'ball_0010.png', 'ball_0013.png']
```

Render times are from a cloud CPU and will differ on your machine. In a real job you render the whole range with Render ▸ Render Animation (Ctrl F12) or from the command line, and Blender numbers the frames for you. EEVEE renders were not tested here because they need a GPU.

The settings, and why they matter:

- **Image sequences, not video.** Render to PNG, TIFF or OpenEXR frames. If a render crashes at frame 900, you lose one frame, not the whole file, and you can re-render just the frames that changed. Encode video at the end. Blender’s Output panel has **Overwrite** and **Placeholders** options so several computers can share a sequence.
- **Motion blur.** Real cameras blur moving things during the exposure. The **shutter** setting is the fraction of the frame interval the shutter stays open; 0.5 equals the film-standard **180-degree shutter**. Without blur, fast motion strobes; with too much it smears. Check fast actions frame by frame, since motion blur can reveal problems such as a hand that teleports between two frames.
- **Consistent noise.** Denoising per frame can flicker in animation. Use enough samples, and in Cycles keep the seed fixed or use animated seed deliberately, then check playback, not single frames.
- **Frame rate and range** must match the edit. Render with handles if the editor may want extra frames.
- **Colour management.** Blender’s default view transform (AgX since Blender 4.0) handles bright lights gracefully; keep it consistent across all shots in a project.

### Render passes and compositing

**Render passes** split the image into components (diffuse light, glossy reflections, shadows, emission, depth, normals, object and material IDs) saved as layers, usually in a multilayer OpenEXR file. **Compositing** recombines them, so you can adjust one element without re-rendering.

| Compositing task | Passes or nodes used |
| --- | --- |
| Brighten a character without re-rendering | Light passes per view layer, or a Cryptomatte mask with a colour correction |
| Add depth of field or fog afterwards | Z (depth) pass with Defocus or Mix nodes |
| Glow on emissive parts | Emission pass with a Glare node |
| Separate characters and background | View layers or Cryptomatte, combined with Alpha Over |
| Final look | Colour balance, vignette, film grain, lens distortion |

Blender’s **compositor** works with nodes (and, since Blender 4.x, can preview in the viewport). For larger productions, frames are often composited in dedicated software such as Nuke, DaVinci Resolve’s Fusion or After Effects.

### Output and delivery

| Deliverable | Typical format |
| --- | --- |
| Intermediate frames | OpenEXR (high dynamic range, passes) or 16-bit PNG/TIFF |
| Review copies | H.264 MP4 at the project frame rate |
| Editing masters | ProRes or DNxHR |
| Web and reels | H.264 or H.265 MP4 at high bitrate, 1080p or higher |

Blender’s Video Sequencer can assemble an image sequence, add sound and encode a video; dedicated editors are more comfortable for long edits.

### Exercises

1. **Budget.** A 90-second short at 24 fps renders at 4 minutes per frame on one computer. How long will it take, and how many computers do you need to render it in one weekend (48 hours)?
2. **Shutter test.** Render the same fast frame with shutter 0.25, 0.5 and 1.0, and describe the difference.
3. **Passes.** Render a character shot with diffuse, glossy and emission passes to a multilayer EXR and rebalance the glossy pass in the compositor.

## Chapter 17. Building a demo reel and a career

A demo reel is a short video of your best animation, and it is the single most important thing in an animator’s job application: recruiters and supervisors often decide within the first 20 or 30 seconds whether to keep watching. A strong reel is short, specific to the job you want, and shows only work you are proud of. This chapter covers what to put in it, how to present it, and how animators build careers in film, television and games.

### What studios look for

Animation supervisors look for the fundamentals first, then the specialism:

1. **Body mechanics.** Weight, balance, timing and contact. If a walk slides or a jump floats, nothing else matters.
2. **Acting** (for film and story-driven games). A clear thought process, specific choices, readable poses, believable lip sync.
3. **Polish.** Clean arcs, no pops, overlap that feels natural.
4. **Specialism.** For games: cycles that loop, responsive combat, clean transitions, and an understanding of how clips work in a state machine. For creature work: quadrupeds and weight on non-human bodies. For previs and layout: cameras and staging.

A reel built around the job you want beats a general one. A games studio wants to see game animation; a feature studio wants acting and mechanics.

### Reel structure

| Guideline | Why |
| --- | --- |
| 1 to 2 minutes total; shorter is fine | Reviewers are busy; a tight minute of great work beats three minutes of mixed work |
| Best shot first | Many viewers stop early |
| Your name, the role you want, email and website on the first and last frames | So they can contact you without searching |
| Only your own animation, or clearly credit what is yours | Studios check, and dishonesty ends careers |
| Simple presentation | Plain titles and clean edits; no long intros or loud music |
| Music optional and quiet | Many reviewers watch with sound off; dialogue shots need their audio |

Always include a **shot breakdown**: a short document, or a caption on screen, listing for each shot what you did (“animation only; rig by Rigify; model by X”) and the software used. Group work and course assignments are welcome when credited.

### Presenting each shot

- **Show the animation clearly.** Neutral lighting, a simple set, a camera that frames the action. Plain grey (“playblast”) renders are fine and common; supervisors want to see motion, not rendering.
- **Show game work in context and in isolation.** A clip playing in an engine prototype with a character controller shows you understand gameplay. A side view on a turntable or grid shows the cycle’s mechanics.
- **Loop cycles a few times** so viewers see the seam is clean.
- **Show the process selectively.** A short blocking-to-final comparison, or reference beside the final, shows how you work. Keep it brief.

### Building the work

If you are starting out, a classic progression of exercises covers what studios want to see:

| Exercise | Skills it shows |
| --- | --- |
| Bouncing balls of different weights | Timing, spacing, weight |
| Tail or pendulum | Overlap and follow-through |
| Walk and run cycles, then a personality walk | Mechanics, loops, character |
| Jump, or a weight lift | Weight, balance, anticipation |
| Pantomime acting shot (no dialogue) | Thought process and clarity |
| Dialogue shot (one or two characters) | Lip sync, acting, subtext |
| For games: locomotion set with starts, stops and turns; a three-hit combo; a hit react | Game-specific craft |

Use free, well-made rigs so you can focus on animation; many professional-quality rigs are available free for personal use (check each rig’s licence before showing work publicly or selling it). Join communities that give critique, such as the 11 Second Club’s monthly dialogue competition, online schools and forums, and Discord groups; feedback from experienced animators is the fastest way to improve.

### Careers in animation

| Path | What the job involves | Common tools |
| --- | --- | --- |
| Feature film and series animator | Acting and mechanics shots for characters, polished to a high standard | Maya; some studios use Blender or in-house tools |
| Game animator | Gameplay clips, cycles, cinematics; working closely with designers and programmers | Maya, MotionBuilder, Blender; Unity, Unreal, proprietary engines |
| Technical animator | Rigs, retargeting, animation systems, engine integration, tools in Python | Maya, Blender, MotionBuilder, Python, engine animation systems |
| Motion capture animator | Cleaning and editing capture, retargeting, adding hands and faces | MotionBuilder, Maya, capture software |
| Previs and layout artist | Cameras, staging and rough animation to plan film sequences | Maya, Blender, Unreal |
| Motion designer | Animated graphics for ads, apps, broadcast and product videos | Cinema 4D, After Effects, Blender |

Most studio jobs list a degree or equivalent experience; the reel matters more than the credential. Junior roles are competitive, so internships, game jams, indie games and freelance work are all valid ways in. Keep learning Maya even if you prefer Blender: most film and many game studios still use it, and the concepts in this book transfer directly (Appendix B).

### Online presence

- A simple website with the reel at the top, the shot breakdown, a short bio and contact details.
- An ArtStation or similar profile; LinkedIn for studio recruiters.
- Share work in progress with the community to get feedback, but keep the reel itself to finished work.
- Update the reel at least once a year, and remove older work as soon as you have better.

### Exercises

1. **Reel plan.** Choose the job you want, then list the 4 to 6 shots your reel needs to get it. Mark which you have and which you still need to make.
2. **Shot breakdown.** Write a shot breakdown for one finished piece, crediting every asset you did not make.
3. **First 20 seconds.** Show the opening 20 seconds of your reel to three people who have not seen it. Ask each what they remember. If they do not mention your best shot, reorder.

## Appendix A. Exercise solutions

Numeric and scripted answers below were calculated or run with `bpy` 5.3.1; open-ended exercises get a checklist of what a good answer contains. For animation exercises, the real test is playback: compare your result against reference and ask someone else to watch it.

### Chapter 1

1. **Principle spotting.** Any clip works. A good answer finds anticipation before every big action, overlap in hair or clothing, and at least one deliberately held pose.
2. **Volume check.** Volume is X × Y × Z, so X and Y must each scale by 1 ÷ √0.6 ≈ **1.29** (1.29 × 1.29 × 0.6 ≈ 1.0).
3. **Twinning hunt.** Typical changes: weight shifted over one leg; hips tilted (the free-leg side drops); shoulders tilted the opposite way; arms in different positions; head tilted or turned slightly.

### Chapter 2

1. **Three personalities.** Linear reads as mechanical or robotic; default Bezier as soft or floaty; a slow start with a sharp stop (ease-out handle at the first key, broken or vector handle at the last) as forceful, like a slam.
2. **Curve reading.** Three arches of decreasing height and duration, joined by sharp V shapes at each contact. Handles are broken (free or vector) at every contact; the peaks are smooth and rounded.
3. **Script it.** Keys at frames 1 (4.0 m), 13 (0.5), 21 (2.25) and 29 (0.5). The second bounce is half the height, so it takes 12 × √0.5 ≈ 8.5 frames to rise (rounded to 8). With quadratic interpolation (ease out leaving each contact, ease in leaving each peak), frames 13 to 25 print:

```text
[0.5, 0.91, 1.27, 1.57, 1.81, 2.0, 2.14, 2.22, 2.25, 2.22, 2.14, 2.0, 1.81]
```

The spacing is widest leaving the ground (0.41 m in the first frame) and smallest at the apex (0.03 m), which is what gravity produces.

### Chapter 3

1. **Fall timing.** t = √(2h/g) = √(4/9.81) ≈ 0.64 s, which is about **15 frames at 24 fps** and **19 frames at 30 fps**.
2. **Spacing charts.** Pulling away: ticks bunched at the start and widening (slow out). Braking: wide ticks at the start, bunching toward the stop (slow in).
3. **Weight study.** The bowling ball falls fast, barely bounces (a few centimetres) and stops quickly. The tennis ball bounces several times, each lower and shorter. The balloon falls slowly, hangs at the top of each small bounce and drifts sideways.

### Chapter 4

1. A heavy-box lift usually has: look at the box; crouch and grip; effort (no movement); lift with the legs; stand and rebalance; sometimes a step to steady.
2. Common fixes: open the elbows away from the body; turn the torso a few degrees toward camera; separate the head from the shoulders.
3. Typical splining problems: feet sliding during contact, the box drifting between keys, and the lift feeling slower than in blocking.

### Chapter 5

1. **Bend test.** With 4 rings 1 m apart, every vertex sits on a joint ring or an end. The joints split 50/50 and the ends belong to one bone, so the middle bone fully owns no vertex. The tube cannot curve along each bone; it bends as straight segments with hard creases at the joints. Edge loops along each limb are what allow smooth bends.
2. **ROM test.** Expect candy-wrapper twists at the wrists, collapsing elbows and knees, a breaking shoulder and stray weights near the armpits and crotch.
3. **Weight limits.** Automatic weights often give 5 or more influences near joints. After Limit Total (4) and Normalize All, check that the deformation barely changes; if it does, repaint those areas.

### Chapter 6

1. **Flip it.** With a perfectly straight leg, the knee bend stays at 0.0 degrees in every pose: the solver cannot tell which way to bend, so it swings the straight leg instead of bending the knee. The run printed “knee bend -0.0 deg” for all four poses. Always build IK limbs with a slight pre-bend.
2. **IK or FK.** Push-up: IK hands and feet. Pitcher: FK throwing arm and glove arm, IK feet. Ladder: IK hands and feet. Dance: FK arms, IK feet.
3. **Rigify.** The IK/FK slider, snapping buttons, IK stretch, and parent space options appear in the sidebar’s Item tab when the relevant control is selected; the foot roll comes from rotating the heel control under the IK foot.

### Chapter 7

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

### Chapter 8

1. **Brisk walk.** Two 0.7 m steps in 16 frames (0.667 s) gives 1.4 ÷ 0.667 = **2.1 m/s**.
2. **Find the fault.** Hips highest at passing make the character bob like a pogo stick, rising as weight transfers instead of after the push. Move the lowest point to just after contact (down) and the highest to the up pose.
3. **Run.** Keys per step: contact (frame 1), down (3), push-off (5, the last frame on the ground), flight (6), heel landing (8), with 1.6 m steps. The check printed `frames with both feet off the ground: [6, 7, 14, 15]`, two frames per step, and a speed of 4.8 m/s. The hips are lowest at down (0.84 m) and highest in flight (0.98 m).
4. **Three walks.** Late: short fast steps, head leading, arms pumping. Bad news: slow, chest collapsed, little bounce, head down. Sneaking: wide slow steps, knees bent, weight placed carefully on each foot before transferring.

### Chapter 9

1. **Airtime.** 2√(2 × 0.8 / 9.81) ≈ 0.81 s, about **19 frames** at 24 fps.
2. **Apex check.** The motion path should be a symmetrical arc with even horizontal spacing; uneven spacing means the forward channel has eases that should be linear.
3. **Heavy and light.** The full box gets a long effort phase and a slow lift; the empty box is lifted too fast with an overshoot when the character expects weight.
4. **Tail wave.** Script it with Example 1 of chapter 13, or by hand by copying the base keys to each control and sliding them 2 frames later per control.

### Chapter 10

1. **Thought shot.** Three beats: notice (eyes then head turn to the phone), decide not to answer (a small head shake or a look away and a breath), change of mind (eyes go back first, then a reach).
2. **Viseme breakdown.** May-be: Closed, Wide, Closed, Wide. We: U/W, Wide. Should: U/W (SH and OO push the lips forward), Rest (D). Leave: L/Th, Wide, F/V. Before: Closed, Wide, F/V, O. Five: F/V, Open, F/V. The shapes you must hit: every Closed (the M and both Bs) and every F/V (the V in leave, the F in before, and the F and V in five).
3. **Lip sync.** The mumble test passes when the jaw rhythm matches the syllables and the closed-lip shapes land 1 to 2 frames before their sounds.

### Chapter 11

1. **Field of view.** 2 × atan(36 ÷ (2 × 28)) ≈ **65.5 degrees**.
2. **Three cameras.** Wide and low: powerful, dynamic, exaggerated depth. Normal at eye level: neutral, documentary. Long and far: detached, observational, with flattened depth.
3. **Conversation.** Keep all four cameras on one side of the line between the characters; character A stays screen left and B screen right in every shot.

### Chapter 12

1. **Tolerance.** `tol=0.001` keeps 48 keys and `tol=0.01` keeps 15. The tighter tolerance adds keys without improving accuracy (the worst error stays 12.2 mm, from the clip’s end); the looser one reaches 32.5 mm of error, which on a hand is visible.
2. **BVH round trip.** Typical problems: foot sliding, jitter in the hands, and a pop at the start or end of the take.
3. **Retarget.** Expect to fix rest-pose differences in the arms and to plant the feet with IK on every contact.

### Chapter 13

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

### Chapter 14

1. **Root speed.** 3.2 m in 20 ÷ 30 = 0.667 s gives **4.8 m/s**.
2. **Jog.** With a 0.8 s jog at 3.0 m/s added between walk and run:

```text
speed 2.5 m/s -> weights: walk 0.31, jog 0.69    playback: walk x1.16, jog x0.93
speed 4.0 m/s -> weights: jog 0.44, run 0.56     playback: jog x1.10, run x0.92
```

No clip now plays more than 16 percent off its authored speed, compared with 25 percent before. 3. **State machine.** States: Idle, Locomotion (a blend space by speed), Crouch locomotion, Jump start, Fall, Land, Hit react. Transitions are driven by speed, a crouch flag, jump input, a grounded flag and a damage trigger, with Hit react reachable from any state.

### Chapter 15

1. **Trim the loop.** Before creating the NLA strip, set `action.use_frame_range = True` and `action.frame_start, action.frame_end = 1, 30`. The check then printed `animation Wave  9 channels, sample counts [2, 30], 0.97 s`.
2. **Round trip.** Success is the Wave looping with no hitch and the Bow blending in and out on a key press.
3. **Diagnose.** Check, in order: that the clip’s last frame is not a duplicate of its first (frame range); that the loop mode is set on import; that the first and last poses and curve slopes match in Blender.

### Chapter 16

1. **Budget.** 90 s × 24 = 2,160 frames × 4 min = 8,640 min = 144 hours. To finish in 48 hours you need **3 computers** (and a spare for re-renders).
2. **Shutter.** 0.25 gives crisp, slightly strobing motion; 0.5 looks natural; 1.0 smears fast motion.
3. **Passes.** Changing the glossy pass’s level in the compositor brightens or dims reflections without re-rendering.

### Chapter 17

These exercises are personal. A good reel plan lists shots that match the job description, and a good shot breakdown credits every rig, model and piece of audio you did not make.

## Appendix B. Translating between Blender, Maya and other programs

The concepts in this book are the same in every major 3D package; the names differ. Use this table when you move between programs or read tutorials written for another one.

| Concept | Blender | Maya | 3ds Max | Houdini | Cinema 4D |
| --- | --- | --- | --- | --- | --- |
| Skeleton object | Armature | Joints (skeleton) | Bones, Biped or CAT | Bones (KineFX skeleton) | Joints |
| Pose the skeleton | Pose Mode | Select controls in the viewport | Animation mode | KineFX rig pose and Character Blend tools | Animation mode |
| Skinning | Armature modifier with vertex groups | Bind Skin (skinCluster) | Skin modifier | Capture and Deform (KineFX joint capture) | Skin object with weight tag |
| Weight editing | Weight Paint mode | Paint Skin Weights | Skin weight tools | Capture Layer Paint | Weight tool |
| Blend shapes | Shape keys | Blend shapes | Morpher modifier | Blend shapes | Pose Morph tag |
| Expression-driven values | Drivers | Set Driven Keys and expressions | Wire parameters and controllers | Channel references and expressions | XPresso and constraints |
| Curve editor | Graph Editor | Graph Editor | Curve Editor | Animation Editor | F-Curve Manager |
| Key overview | Dope Sheet | Dope Sheet and Time Slider | Dope Sheet | Dope Sheet | Dope Sheet |
| Non-linear clips and layers | NLA Editor | Time Editor, animation layers | Motion Mixer, layers | Motion clips (KineFX) | Motion system |
| Viewport preview render | Viewport Render Animation | Playblast | Make Preview | Flipbook | Make Preview |
| Auto-rigger | Rigify | HumanIK, Advanced Skeleton | Biped, CAT | APEX and KineFX autorig tools | Character object |

Houdini’s rigging tools (KineFX and APEX) have changed quickly between releases; check the current documentation for exact node names.

### Habits that transfer everywhere

- Block in stepped (constant) interpolation, then spline.
- Keep controls zeroed in the rest pose so they reset cleanly.
- Name sides consistently (`.L`/`.R` in Blender; usually `L_`/`R_` or `_L`/`_R` in Maya).
- Snap keys to whole frames before export.
- Use the curve editor’s tangent types: Blender’s Vector, Free, Aligned and Auto Clamped correspond roughly to Maya’s Linear, broken tangents, unified tangents and Auto or Clamped tangents.

### Default viewport keys for animators in Blender

| Task | Key |
| --- | --- |
| Insert key on selected | I |
| Play and stop | Space |
| Next and previous keyframe | Up and Down arrows |
| Jump to start or end | Shift Left, Shift Right |
| Reset location, rotation, scale | Alt G, Alt R, Alt S |
| Copy and paste pose (Pose Mode) | Ctrl C, Ctrl V; paste flipped Shift Ctrl V |
| Interpolation menu (Graph Editor, Dope Sheet) | T |
| Handle type menu (Graph Editor) | V |
| Extrapolation menu | Shift E |
| Frame all curves | Home |

## Appendix C. Glossary

| Term | Meaning |
| --- | --- |
| Action | Blender data block holding a set of F-curves; one clip or take. Since 4.4 it has slots for several data blocks |
| Additive animation | A clip storing differences from a reference pose, added on top of other animation |
| Anticipation | A preparatory move opposite to the main action |
| Arc | The curved path most natural motion follows |
| Armature | Blender’s skeleton object |
| Blend space / blend tree | Engine node that blends clips by parameters such as speed and direction |
| Blocking | First animation pass: key poses with stepped timing |
| Breakdown | Key pose between two extremes that defines how the motion travels |
| COG | Centre of gravity; also the rig control that moves the body’s mass |
| Constraint | A rule that makes a bone or object follow a target |
| Contact pose | Walk pose where the front heel touches the ground |
| Corrective shape | Shape key that fixes deformation at a particular pose |
| Cycle | A clip that loops seamlessly |
| Dope Sheet | Editor showing keys as markers per channel, used for timing |
| Driver | A property set by an expression of other properties |
| Ease (slow in and slow out) | Acceleration and deceleration near keys |
| F-curve | The curve of one animated channel over time |
| FACS | Facial Action Coding System; breaks expressions into action units |
| FK | Forward kinematics: posing a chain joint by joint from the root |
| Follow-through | Parts continuing to move after the main mass stops |
| Gimbal lock | Loss of a rotation axis when Euler axes align |
| Graph Editor | Editor for shaping F-curves, used for spacing |
| Handle | Bezier control that sets the slope and curvature at a key |
| Hold, moving hold | A paused pose; a moving hold drifts slightly to stay alive |
| IK | Inverse kinematics: placing the end of a chain and solving the joints |
| In-between | Frame or key between breakdowns that controls spacing |
| Key pose | A storytelling pose; the extremes of an action |
| Line of action | The main curve running through a pose |
| Motion matching | Runtime selection of the best-fitting frame from a motion database |
| NLA | Blender’s Non-Linear Animation editor for layering and sequencing actions |
| Overlap | Parts of a body moving at different times |
| Playblast | Fast viewport preview render |
| Pole target | Control that sets which way an IK knee or elbow points |
| Retargeting | Transferring animation between skeletons with different proportions or names |
| Rig | The skeleton and controls used to pose a character |
| Root motion | Character travel stored on the root bone and applied by the engine |
| Shape key | Stored mesh shape blended in by a weight (blend shape, morph target) |
| Silhouette | The outline of a pose, used to judge readability |
| Skinning | Binding a mesh’s vertices to bones with weights |
| Spacing | Distance travelled from one frame to the next |
| Splining | Converting stepped blocking to smooth interpolation |
| State machine | Engine graph of animation states and transitions |
| Timing | Number of frames an action takes |
| Twinning | Limbs mirroring each other at the same time; usually a fault |
| Viseme | A visible mouth shape covering one or more speech sounds |

## Appendix D. Sources and further reading

### Checked for this edition

The version-specific statements in this book were checked against these pages in December 2026:

- [Blender 5.3 release notes: Animation and Rigging](https://developer.blender.org/docs/release_notes/5.3/animation_rigging/): rotation mode conversion operator, Replace with Duplicate Action, pose-mode Align to Transform Orientation.
- [Blender 5.0 release notes: Animation and Rigging](https://developer.blender.org/docs/release_notes/5.0/animation_rigging/): built-in Copy Global Transform, shape key panel overhaul and Make Basis, custom shape options, Geometry Attribute constraint.
- [Godot forum: Blender import and the -loop suffix](https://forum.godotengine.org/t/blender-import-integration-not-respecting-nla-action-track-loop-suffix/113928), which confirms that Godot reads the `-loop` suffix as a loop hint.
- [The 11 Second Club](https://11secondclub.com/), whose monthly competitions were still running in 2026.

Every Blender script was run with the `bpy` 5.3.1 module from the Python Package Index on Python 3.13. Engine-side code for Unity, Godot and three.js was written against those engines’ documentation but not run.

### Books

- Frank Thomas and Ollie Johnston, *The Illusion of Life: Disney Animation* (1981). The source of the twelve principles.
- Richard Williams, *The Animator’s Survival Kit* (2001; expanded edition 2009). The standard practical reference for timing, walks and acting, written for 2D but used by 3D animators everywhere.
- Ed Hooks, *Acting for Animators* (several editions). Acting theory written for animators.
- Paul Ekman and Wallace V. Friesen, *Facial Action Coding System* (1978; revised 2002 with Joseph Hager). The foundation of FACS-based face rigs.
- Jonathan Cooper, *Game Anim: Video Game Animation Explained* (2019; second edition 2021). A practical guide to game animation by a AAA animation director.

### Documentation

- The Blender Manual (docs.blender.org): Animation & Rigging chapters, the Graph Editor, the NLA and the glTF and FBX exporters.
- The Blender Python API reference: `bpy.types.Action`, `ActionSlot`, `FCurve` and `bpy_extras.anim_utils`.
- Unity Manual: the Animation section (Mecanim, Avatars, Animator Controllers, root motion).
- Godot documentation: Importing 3D scenes, AnimationTree, Retargeting 3D skeletons.
- three.js documentation: Animation system, AnimationMixer, GLTFLoader.

### In this library

- *Blender for Game Developers*: chapters 9 and 10 (rigging and animation basics), 12 (export), 13 (Python).
- *Advanced Blender for Game Developers*: chapters 11 to 13 (production rigging and animation pipelines), 16 (portfolio rendering), 18 (validation and export).
- *Unity and C# for Game Development*, *Godot 4 and GDScript* and *Building 3D Browser Games with three.js*, for the engine side of chapters 14 and 15.
- *Game Programming Fundamentals* and *Game AI*, for state machines and the systems that drive animation in games.

### Practice resources

- The CMU Graphics Lab Motion Capture Database: a large free library of BVH motion capture for study.
- Rhubarb Lip Sync: an open-source command-line tool for automatic mouth shapes.
- Free character rigs: many are available for personal use from rig authors and studios; check each licence before using one in public or commercial work.
