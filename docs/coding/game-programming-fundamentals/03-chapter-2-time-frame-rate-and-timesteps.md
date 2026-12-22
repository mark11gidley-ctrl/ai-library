# Chapter 2: Time: frame rate and timesteps


Chapter 1 moved a square three pixels every frame. On a computer that runs at 60 frames per second it crosses the screen in about three and a half seconds; on a 144 Hz gaming monitor with no frame limit, in under one and a half. Games must run at the same speed everywhere, and that means updating by **time**, not by **frames**. This chapter covers how to measure time, the two ways to step a simulation (variable and fixed timesteps), and the small set of techniques every engine uses to keep motion smooth and physics stable.

## 2.1 Measuring frame time

The time between the start of one frame and the start of the next is the **frame time**, usually written `dt` (delta time) and measured in seconds. At a steady 60 FPS, `dt` is 1/60 ≈ 0.0167 s.

In Python, measure it with `time.perf_counter()`, a high-resolution clock that only ever moves forward. Do not use `time.time()`, the wall clock, because it can jump when the computer adjusts its clock. In pygame, `clock.tick()` returns the milliseconds since its last call, so `dt = clock.tick(60) / 1000` gives seconds.

```python
import time

previous = time.perf_counter()
for frame in range(3):
    time.sleep(0.02)                        # stand-in for a frame's work
    now = time.perf_counter()
    dt = now - previous
    previous = now
    print(f"frame {frame}: dt is about {round(dt, 2)} s")
```

Output:

```text
frame 0: dt is about 0.02 s
frame 1: dt is about 0.02 s
frame 2: dt is about 0.02 s
```

(The exact values vary by a millisecond or so on each run; rounding hides that.)

## 2.2 The frame-rate bug

Here is the bug from Chapter 1 in numbers. Two simulated computers move an object "5 pixels per frame" for one second. One runs at 30 FPS and the other at 120 FPS.

```python
def distance_per_frame_style(fps, seconds=1.0):
    x = 0.0
    for _ in range(int(fps * seconds)):
        x += 5                 # 5 pixels per frame
    return x


def distance_per_second_style(fps, seconds=1.0, speed=300.0):
    x = 0.0
    dt = 1.0 / fps
    for _ in range(int(fps * seconds)):
        x += speed * dt        # 300 pixels per second
    return x


for fps in (30, 60, 120):
    print(f"{fps:3} FPS: per-frame {distance_per_frame_style(fps):6.1f} px, "
          f"per-second {distance_per_second_style(fps):6.1f} px")
```

Output:

```text
 30 FPS: per-frame  150.0 px, per-second  300.0 px
 60 FPS: per-frame  300.0 px, per-second  300.0 px
120 FPS: per-frame  600.0 px, per-second  300.0 px
```

Expressing speed in units per second and multiplying by `dt` fixes it: every computer moves the object 300 pixels in one second. This is called a **variable timestep**, because each update advances the world by however long the last frame actually took.

## 2.3 Where a variable timestep breaks

For constant-speed movement a variable timestep is exact. For anything that **accelerates**, it is not. Consider a jump: the player leaves the ground at 500 pixels per second upward and gravity pulls down at 1500 pixels per second squared. The simplest update, called **explicit Euler** integration, is:

```text
position = position + velocity * dt
velocity = velocity + acceleration * dt
```

The true peak height, from school physics, is v² / (2g) = 500² / 3000 ≈ 83.3 pixels. Watch what the simulation gives at different frame rates.

```python
def jump_peak(dt, v0=500.0, g=1500.0):
    y, v = 0.0, v0
    peak = 0.0
    while v > 0 or y > 0:
        y += v * dt            # explicit Euler: move with the old velocity...
        v -= g * dt            # ...then update the velocity
        peak = max(peak, y)
        if y < 0:
            break
    return peak


print(f"exact answer   : {500**2 / (2 * 1500):.1f} px")
for fps in (20, 30, 60, 144):
    print(f"{fps:3} FPS update: {jump_peak(1 / fps):.1f} px")
```

Output:

```text
exact answer   : 83.3 px
 20 FPS update: 96.2 px
 30 FPS update: 91.7 px
 60 FPS update: 87.5 px
144 FPS update: 85.1 px
```

The jump is higher on slower computers. A player on a struggling laptop could reach a ledge that a player on a fast desktop cannot. The error comes from the integration method, and it depends on `dt`, so a variable `dt` means variable physics. Collision detection suffers too: at a large `dt` a fast object can move clean through a thin wall between two frames (Chapter 9 calls this **tunnelling**).

A better integrator helps. **Semi-implicit Euler** (also called symplectic Euler) updates velocity first and then moves with the *new* velocity. It costs nothing extra and is what most game physics engines use as their basic step. Exercise 2.2 asks you to compare it. But even with a better integrator, results still depend on `dt`. The robust fix is to stop using a variable `dt` for the simulation at all.

## 2.4 The fixed timestep

A **fixed timestep** always advances the simulation by exactly the same amount, for example 1/60 of a second, no matter how long frames really take. The loop keeps an **accumulator** of real time not yet simulated. Each frame adds the real frame time to it, then runs as many fixed steps as fit, and carries the leftover forward. The technique was popularised by Glenn Fiedler's 2004 article "Fix Your Timestep!", and it is what Unity's `FixedUpdate` and Godot's `_physics_process` do behind the scenes.

```text
accumulator += frame_time
while accumulator >= STEP:
    update(STEP)
    accumulator -= STEP
render()
```

This program runs the same jump with a fixed 1/60 s physics step while the *rendering* happens at three very different rates. The frame times are generated from a seeded random number generator, so they are uneven but repeatable.

```python
import random

STEP = 1 / 60


def simulate(render_fps, jitter, seconds=0.6, seed=1):
    rng = random.Random(seed)
    y, v, g = 0.0, 500.0, 1500.0
    peak = 0.0
    accumulator = 0.0
    elapsed = 0.0
    steps = 0
    frames = 0
    while elapsed < seconds:
        frame_time = (1 / render_fps) * rng.uniform(1 - jitter, 1 + jitter)
        elapsed += frame_time
        accumulator += frame_time
        frames += 1
        while accumulator >= STEP:
            v -= g * STEP                  # semi-implicit Euler
            y = max(0.0, y + v * STEP)
            peak = max(peak, y)
            accumulator -= STEP
            steps += 1
    return peak, steps, frames


for fps, jitter in ((24, 0.3), (60, 0.0), (144, 0.5)):
    peak, steps, frames = simulate(fps, jitter)
    print(f"render ~{fps:3} FPS: {frames:3} frames, {steps} physics steps, peak {peak:.1f} px")
```

Output:

```text
render ~ 24 FPS:  15 frames, 36 physics steps, peak 79.2 px
render ~ 60 FPS:  36 frames, 36 physics steps, peak 79.2 px
render ~144 FPS:  87 frames, 36 physics steps, peak 79.2 px
```

The number of rendered frames varies from 15 to 87, but every run takes the same 36 physics steps and reaches the same peak, because the physics always takes exactly the same sequence of steps. The peak, 79.2 px, sits a little below the exact 83.3 px because a 1/60 s step is not infinitely small; that small error is the same on every machine, so the level designer can simply measure it and build around it. A fixed timestep gives three valuable properties:

1. **Consistency:** physics behaves the same on every machine.
2. **Stability:** you can choose a step small enough for your physics and collision code to stay accurate.
3. **Reproducibility:** given the same inputs, the simulation produces the same result, which makes replays, networked games and bug reports possible (with care about floating point; see Section 2.8).

## 2.5 Interpolation: smooth pictures from fixed steps

A fixed timestep has one visible cost. If the screen refreshes at 144 Hz but physics runs at 60 Hz, some frames show no new physics state and others show a jump of two steps, and motion looks uneven. Fiedler's fix is to render a blend of the previous and current physics states. After the update loop, the accumulator holds a fraction of a step, so

```text
alpha = accumulator / STEP              # between 0 and 1
drawn_position = previous_position * (1 - alpha) + current_position * alpha
```

This draws the world up to one step behind real time (about 17 ms at 60 Hz), which players do not notice, and in return motion is smooth at any refresh rate. Store each object's previous position at the start of each fixed step so you can blend. Chapter 15's game does this.

## 2.6 The spiral of death

Suppose one physics step takes longer to compute than the time it simulates, perhaps because a hundred objects collided at once. The next frame then has even more time in the accumulator, needs even more steps, takes even longer, and the game never recovers. This is the **spiral of death**.

The standard guard is to clamp the frame time, so a single frame can never ask for more than, say, a quarter of a second of simulation:

```python
# not run: one line from the loop in Section 2.7, where it was run
frame_time = min(frame_time, 0.25)
```

When the clamp kicks in, the game runs in slow motion rather than freezing. The same clamp also stops a huge jump in the simulation after the window was dragged, the laptop was asleep, or you paused in a debugger.

## 2.7 A complete fixed-timestep loop in pygame

Here is the full loop with clamping and interpolation. A ball falls under gravity and bounces; the physics runs at 60 Hz and the rendering at whatever rate the display allows.

```python
# file: fixed_step.py
import time

import pygame

STEP = 1 / 60
GRAVITY = 900.0
FLOOR = 320.0

pygame.init()
screen = pygame.display.set_mode((640, 360))
clock = pygame.time.Clock()

y, vy = 50.0, 0.0
previous_y = y
accumulator = 0.0
last = time.perf_counter()

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    now = time.perf_counter()
    frame_time = min(now - last, 0.25)          # guard against the spiral of death
    last = now
    accumulator += frame_time

    while accumulator >= STEP:
        previous_y = y
        vy += GRAVITY * STEP                     # semi-implicit Euler
        y += vy * STEP
        if y > FLOOR:                            # bounce, losing 20% of the speed
            y = FLOOR
            vy = -vy * 0.8
        accumulator -= STEP

    alpha = accumulator / STEP
    drawn_y = previous_y * (1 - alpha) + y * alpha

    screen.fill((20, 24, 32))
    pygame.draw.circle(screen, (90, 200, 255), (320, int(drawn_y)), 16)
    pygame.display.flip()
    clock.tick(144)

pygame.quit()
```

## 2.8 Game time, pausing and determinism

Three more ideas complete the picture.

**Game time is not real time.** Keep your own `game_time` that only advances inside the fixed update. Timers, cooldowns and animations should read game time, so they stop when the game is paused and slow down in slow motion.

**Pausing and time scale.** To pause, stop adding to the accumulator (but keep reading input and rendering, so the pause menu works). For slow motion, multiply the frame time by a **time scale** such as 0.25 before adding it. Never change `STEP` itself to get slow motion, because that changes your physics.

**Determinism.** A fixed step makes the simulation repeatable on one machine, with one build. Across different processors, compilers or operating systems, floating-point results can differ in the last bit, and those differences grow. Games that need exact agreement across machines, such as lockstep multiplayer strategy games or fighting games with rollback netcode, take extra care: fixed-point arithmetic, strict compiler settings, or never sending anything but inputs. For a single-player game, a fixed step plus a seeded random number generator is enough to make replays and bug reports dependable.

## Common mistakes

- **Using frames as units** (pixels per frame, frames of cooldown). Use seconds, or count fixed steps.
- **Mixing `dt` styles:** moving some things with the variable frame time and others with the fixed step, so they drift apart.
- **No clamp on the frame time,** which turns one slow frame into a frozen game.
- **Changing the step size for slow motion** instead of scaling the time fed to the accumulator.
- **Measuring time with `time.time()`,** which can jump backwards or forwards.
- **Rendering directly from physics state with a fixed step,** which looks juddery on high-refresh displays. Interpolate.

## Summary

- Measure frame time with a monotonic clock and express all speeds per second.
- A variable timestep is fine for simple movement but makes physics depend on frame rate.
- A fixed timestep with an accumulator gives consistent, stable, reproducible simulation.
- Interpolate between the last two physics states to render smoothly.
- Clamp the frame time to avoid the spiral of death; keep separate game time for pausing and time scale.

## Exercises

2.1 A car moves at 12 metres per second. Using a variable timestep, how far does it move in a frame that took 0.025 s? In ten frames of 1/60 s each?

2.2 Rewrite `jump_peak` so that it uses semi-implicit Euler (update `v` first, then `y`). Print the peak for 20, 30, 60 and 144 FPS. Is the error smaller or larger than with explicit Euler, and in which direction?

2.3 In `simulate()` from Section 2.4, change `STEP` to 1/30 and then to 1/120. What happens to the peak height? Why is it still the same at every render rate?

2.4 Add a time scale to `fixed_step.py` so that holding the S key runs the game at quarter speed. Check that the bounce height does not change.

2.5 Write a function `steps_this_frame(frame_times, step)` that returns, for each frame time in a list, how many fixed steps the accumulator runs on that frame. Test it with `[0.016, 0.017, 0.05, 0.004]` and a step of 1/60.
