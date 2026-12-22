# Game Programming Fundamentals

*An engine-agnostic guide to how games work, with runnable Python examples*

Dec 21, 2026 · @Mark Gidley

## Preface

This book explains how games work underneath the engine. By the end you will be able to build a small, complete 2D game from an empty file: a loop that runs at a steady rate, movement that feels the same on every computer, objects that collide and bounce, a camera that follows the player, sound, saved progress, menus, and a finished build that someone else can play. You will also understand what Unity, Godot, Unreal and browser frameworks are doing on your behalf, which makes every engine easier to learn and every strange bug easier to find.

It is the first book in the Game development group of the Coding section of this library. The four books that follow it each take one road further: *Building 3D Browser Games with three.js*, *Unity and C# for Game Development*, *Godot 4 and GDScript*, and *Game AI*. This book is engine-agnostic on purpose. The ideas in it, such as the game loop, fixed timesteps, vectors, transforms, collision detection and state machines, are the same in every engine and every language, and the other four books assume them.

### Who it is for

It is written for three kinds of reader:

1. **Programmers who want to make games.** You can write a function, a loop and a class, but you have never built anything that runs sixty times a second.
2. **Engine users who want to know what is underneath.** You have made something in Unity, Godot or Scratch, and you want to understand why `delta` exists, why objects tunnel through walls, or why your jump is higher on a fast computer.
3. **Students and hobbyists** who want one careful, honest path through the fundamentals before choosing an engine.

You should be comfortable with basic Python: variables, functions, lists, dictionaries, classes and modules. If any of that is new, read *Programming Fundamentals with Python* first, the first book in the General programming group. The mathematics needed is taught here from school algebra and a little trigonometry. Nothing beyond that is assumed.

### Why Python and pygame

The examples use Python and **pygame**, a free, open-source library that has been used to teach game programming since 2000. Python lets you see the idea instead of the boilerplate, and pygame is thin: it gives you a window, a way to draw pixels and images, keyboard, mouse and controller input, and sound, and almost nothing else. That is exactly what this book wants. Because pygame does not hide the game loop, the physics or the collision code, you write them yourself and see how they work.

The pure-logic parts of the book, such as vectors, matrices, collision tests, state machines and the entity system, use only the Python standard library, so you can run and test them without a window. Where performance matters, the book says plainly that Python is slower than C++, C# or Rust, and shows how real engines get the speed back.

There is a friendly fork of pygame called **pygame-ce** (Community Edition). Everything in this book works with either, and the fork is a good choice if you want newer features. Install one, not both, because they use the same `import pygame` name.

### How the book is organised

| Part | Chapters | What you learn |
| --- | --- | --- |
| The heartbeat | 1 to 2 | The game loop, frame rate, and fixed versus variable timesteps |
| Game mathematics | 3 to 4 | Vectors, matrices, rotations, transforms and coordinate spaces |
| Structure | 5 to 7 | Input, entities and components, and state machines |
| Physical worlds | 8 to 9 | Collision detection in 2D and 3D, collision response and basic physics |
| Presentation | 10 to 12 | Cameras, rendering, and audio |
| Shipping | 13 to 15 | Assets and save files, performance and profiling, and finishing a small game |

Every chapter has the same parts: what it teaches, explanations with worked examples, common mistakes, a summary and exercises. Solutions to every exercise are in Appendix A, the glossary is Appendix B, the references are Appendix C, and Appendix D says exactly how the code was checked.

### How the code was checked

Every code listing in this book was run before publication. On 2026-12-21 and 2026-12-22 every Python listing was extracted from the finished text and run automatically with Python 3.13.18, pygame 2.6.1 and NumPy 2.5.3 on Linux. Programs that open a window were run with SDL's "dummy" video and audio drivers, which do everything except put pixels on a physical screen, and each game loop was ended after 90 frames by a simulated "close window" event. Where a listing is followed by a block marked **Output**, the printed output was compared character for character with what the program printed. Appendix D lists what was run and the few listings that were not.

To run the examples yourself, install pygame with `python -m pip install pygame` (or `pygame-ce`). Section 14.4 and one exercise solution also use NumPy, which installs with `python -m pip install numpy`. When pygame is imported it prints a one-line greeting with its version; the **Output** blocks leave that line out.

### A note on engines and AI assistants

You do not need to build your own engine to make games, and this book does not argue that you should. Most commercial games use an engine, and most hobby games should too. What the book argues is that every engine is built from the ideas here, and a developer who understands them debugs faster, designs better and learns new tools in days instead of months. The same is true of AI coding assistants. They will happily write a game loop for you; this book teaches you to tell whether the one they wrote is correct.

## Chapter 1: Games as programs: the game loop

Most programs wait. A word processor sits idle until you press a key; a web server sleeps until a request arrives. A game cannot wait, because the world keeps moving whether or not the player does anything. This chapter shows the structure that every game shares, the **game loop**, and builds your first window with something moving in it.

### 1.1 What makes a game program different

A game is a **real-time interactive simulation**. Each of the three words adds a requirement:

- **Simulation:** the program keeps a model of a world (positions, speeds, health, scores) and advances it step by step.
- **Interactive:** the player changes that world while it runs, so input has to be read continuously, not once at the start.
- **Real-time:** the world advances in step with the clock on the wall. One second of game time should take one second, and the screen should be redrawn often enough that motion looks smooth, usually 30 to 144 times per second.

A program that meets all three needs a loop that never blocks. It cannot call `input()` and wait, and it cannot spend half a second on one calculation, because then the picture would freeze.

### 1.2 The three steps

Every game loop, in every engine, does the same three things over and over:

1. **Process input.** Read what happened since last time: keys pressed, mouse moved, controller buttons, the window being closed.
2. **Update.** Advance the simulation by a small step of time: move things, apply physics, check collisions, run enemy logic, count down timers.
3. **Render.** Draw the current state of the world to the screen.

One pass through these three steps is one **frame**. The number of frames per second is the **frame rate**, written FPS. At 60 FPS each frame has a budget of 1000 / 60 ≈ 16.7 milliseconds for all three steps.

Robert Nystrom's *Game Programming Patterns* calls this the Game Loop pattern and gives its intent as decoupling "the progression of game time from user input and processor speed". That second half, processor speed, is the subject of Chapter 2.

### 1.3 A loop without graphics

The structure is easiest to see without a window. This simulation moves a ball along a line and stops when a scripted quit command arrives. The "input" is a scripted list of commands, so the output is the same every time.

```python
# A minimal game loop with scripted input, so it runs the same every time.
script = {3: "faster", 6: "faster", 9: "quit"}   # frame number -> command

position = 0.0
speed = 1.0
frame = 0
running = True

while running:
    # 1. Process input
    command = script.get(frame)
    if command == "faster":
        speed *= 2
    elif command == "quit":
        running = False

    # 2. Update
    position += speed

    # 3. Render
    print(f"frame {frame:2}: " + "." * int(position) + "o")
    frame += 1
```

Output:

```text
frame  0: .o
frame  1: ..o
frame  2: ...o
frame  3: .....o
frame  4: .......o
frame  5: .........o
frame  6: .............o
frame  7: .................o
frame  8: .....................o
frame  9: .........................o
```

Notice the order. The quit command arrives on frame 9, but the loop still updates and renders that frame before `while running` is checked again. Whether a frame finishes after quit is requested is a small design decision every game makes, usually without noticing.

### 1.4 Your first window

Now the same structure with pygame. This program opens a 640 by 360 window and moves a square across it, wrapping round at the right edge.

```python
# file: first_window.py
import pygame

WIDTH, HEIGHT = 640, 360

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("First window")
clock = pygame.time.Clock()

x = 0.0
running = True
while running:
    # 1. Process input
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # 2. Update
    x = (x + 3) % WIDTH

    # 3. Render
    screen.fill((20, 24, 32))                                   # clear to dark blue-grey
    pygame.draw.rect(screen, (240, 180, 60), (int(x), 160, 40, 40))
    pygame.display.flip()                                       # show the finished frame

    clock.tick(60)                                              # wait so we run at most 60 FPS

pygame.quit()
```

Five pieces of pygame appear here, and you will use them in almost every program:

- `pygame.init()` starts pygame's subsystems (display, fonts, sound).
- `pygame.display.set_mode((w, h))` opens the window and returns a **Surface**, an image you can draw on. Whatever you draw on this particular surface is what the window shows.
- `pygame.event.get()` returns every event that happened since the last call and empties the queue. You must call it every frame: if you stop, the operating system decides the program has hung.
- `pygame.display.flip()` shows the finished frame.
- `clock.tick(60)` pauses long enough to keep the loop at no more than 60 frames per second, and returns the number of milliseconds since the previous call. Chapter 2 uses that number.

> **Note.** Move the square by `3` pixels per frame, as here, and it moves 180 pixels per second at 60 FPS but 432 pixels per second on a 144 Hz monitor if you remove the `tick` limit. That is a bug, and Chapter 2 fixes it.

### 1.5 Double buffering

Why draw everything and then call `flip()`, instead of drawing straight to the screen? If the monitor refreshed while you were halfway through drawing, the player would see half a frame: the background cleared but the characters not yet drawn. That flicker was a real problem in early games.

The fix is **double buffering**. You draw into a hidden **back buffer**; when the frame is finished, the back buffer and the visible **front buffer** swap places. The player only ever sees complete frames. In pygame, `display.flip()` performs the swap. Engines do it for you at the end of every frame.

A related artefact is **tearing**, where the swap happens while the monitor is part-way through drawing the screen, so the top and bottom of the picture come from different frames. **Vertical sync** (vsync) waits for the monitor to finish a refresh before swapping. pygame can request it with `pygame.display.set_mode(size, vsync=1)`, though whether the request is honoured depends on the platform and graphics driver.

### 1.6 Structuring the loop

As a game grows, the three steps become functions, and the state they share becomes an object. Here is the moving square again, organised the way the rest of this book organises games.

```python
# file: game_skeleton.py
import pygame


class Game:
    def __init__(self, width=640, height=360):
        pygame.init()
        self.screen = pygame.display.set_mode((width, height))
        self.clock = pygame.time.Clock()
        self.running = True
        self.x = 0.0

    def process_input(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                self.running = False

    def update(self):
        self.x = (self.x + 3) % self.screen.get_width()

    def render(self):
        self.screen.fill((20, 24, 32))
        pygame.draw.rect(self.screen, (240, 180, 60), (int(self.x), 160, 40, 40))
        pygame.display.flip()

    def run(self):
        while self.running:
            self.process_input()
            self.update()
            self.render()
            self.clock.tick(60)
        pygame.quit()


if __name__ == "__main__":
    Game().run()
```

This skeleton has a weakness you may already sense: `update()` takes no notion of time. It assumes every frame is the same length. Chapter 2 gives it a time step.

### 1.7 Where the loop lives in an engine

Engines own the loop and call your code from inside it. The names differ, but the three steps are the same:

| Environment | You write | The engine calls it |
| --- | --- | --- |
| pygame (this book) | the whole `while` loop | (nothing: you are the engine) |
| Unity | `Update()`, `FixedUpdate()`, `LateUpdate()` on a MonoBehaviour | once per frame, once per physics step, after all Updates |
| Godot | `_process(delta)` and `_physics_process(delta)` on a node | once per frame, once per physics tick |
| Browser | a callback passed to `requestAnimationFrame` | before the browser's next repaint |

Once you have written a loop yourself, these hooks stop being magic. The *Unity and C# for Game Development*, *Godot 4 and GDScript* and *Building 3D Browser Games with three.js* books each start from this table.

### Common mistakes

- **Forgetting to read events.** A loop that never calls `pygame.event.get()` freezes the window and the operating system offers to close it.
- **Drawing without clearing.** If you do not fill the screen at the start of each frame, every old position of a moving object stays on screen as a smear.
- **Calling `flip()` more than once per frame,** which shows half-finished frames and wastes time.
- **Blocking the loop** with `input()`, `time.sleep()` for long periods, or a slow file load in the middle of play.
- **Moving by a fixed amount per frame,** which ties game speed to frame rate. Fixed in Chapter 2.

### Summary

- A game is a real-time interactive simulation, so it runs a loop that never waits.
- Every frame does three things: process input, update, render.
- pygame gives you a window surface, an event queue, `display.flip()` and a `Clock`.
- Double buffering shows only finished frames; vsync avoids tearing.
- Engines own the loop and call your `Update` or `_process` from it.

### Exercises

1.1 Change the text simulation in Section 1.3 so the command `"slower"` halves the speed, and add a `"slower"` on frame 7. Predict the output before running it.

1.2 In `first_window.py`, make the square bounce off both edges instead of wrapping. (Hint: keep a direction of `+1` or `-1`.)

1.3 Add a second square that moves vertically at a different speed. Where does the code for it go in each of the three steps?

1.4 Remove `screen.fill(...)` from `first_window.py` and describe what you see. Why does it happen?

1.5 Using the skeleton in Section 1.6, make the space bar toggle a pause, so the square stops moving but the window still responds and can still be closed.

## Chapter 2: Time: frame rate and timesteps

Chapter 1 moved a square three pixels every frame. On a computer that runs at 60 frames per second it crosses the screen in about three and a half seconds; on a 144 Hz gaming monitor with no frame limit, in under one and a half. Games must run at the same speed everywhere, and that means updating by **time**, not by **frames**. This chapter covers how to measure time, the two ways to step a simulation (variable and fixed timesteps), and the small set of techniques every engine uses to keep motion smooth and physics stable.

### 2.1 Measuring frame time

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

### 2.2 The frame-rate bug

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

### 2.3 Where a variable timestep breaks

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

### 2.4 The fixed timestep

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

### 2.5 Interpolation: smooth pictures from fixed steps

A fixed timestep has one visible cost. If the screen refreshes at 144 Hz but physics runs at 60 Hz, some frames show no new physics state and others show a jump of two steps, and motion looks uneven. Fiedler's fix is to render a blend of the previous and current physics states. After the update loop, the accumulator holds a fraction of a step, so

```text
alpha = accumulator / STEP              # between 0 and 1
drawn_position = previous_position * (1 - alpha) + current_position * alpha
```

This draws the world up to one step behind real time (about 17 ms at 60 Hz), which players do not notice, and in return motion is smooth at any refresh rate. Store each object's previous position at the start of each fixed step so you can blend. Chapter 15's game does this.

### 2.6 The spiral of death

Suppose one physics step takes longer to compute than the time it simulates, perhaps because a hundred objects collided at once. The next frame then has even more time in the accumulator, needs even more steps, takes even longer, and the game never recovers. This is the **spiral of death**.

The standard guard is to clamp the frame time, so a single frame can never ask for more than, say, a quarter of a second of simulation:

```python
# not run: one line from the loop in Section 2.7, where it was run
frame_time = min(frame_time, 0.25)
```

When the clamp kicks in, the game runs in slow motion rather than freezing. The same clamp also stops a huge jump in the simulation after the window was dragged, the laptop was asleep, or you paused in a debugger.

### 2.7 A complete fixed-timestep loop in pygame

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

### 2.8 Game time, pausing and determinism

Three more ideas complete the picture.

**Game time is not real time.** Keep your own `game_time` that only advances inside the fixed update. Timers, cooldowns and animations should read game time, so they stop when the game is paused and slow down in slow motion.

**Pausing and time scale.** To pause, stop adding to the accumulator (but keep reading input and rendering, so the pause menu works). For slow motion, multiply the frame time by a **time scale** such as 0.25 before adding it. Never change `STEP` itself to get slow motion, because that changes your physics.

**Determinism.** A fixed step makes the simulation repeatable on one machine, with one build. Across different processors, compilers or operating systems, floating-point results can differ in the last bit, and those differences grow. Games that need exact agreement across machines, such as lockstep multiplayer strategy games or fighting games with rollback netcode, take extra care: fixed-point arithmetic, strict compiler settings, or never sending anything but inputs. For a single-player game, a fixed step plus a seeded random number generator is enough to make replays and bug reports dependable.

### Common mistakes

- **Using frames as units** (pixels per frame, frames of cooldown). Use seconds, or count fixed steps.
- **Mixing `dt` styles:** moving some things with the variable frame time and others with the fixed step, so they drift apart.
- **No clamp on the frame time,** which turns one slow frame into a frozen game.
- **Changing the step size for slow motion** instead of scaling the time fed to the accumulator.
- **Measuring time with `time.time()`,** which can jump backwards or forwards.
- **Rendering directly from physics state with a fixed step,** which looks juddery on high-refresh displays. Interpolate.

### Summary

- Measure frame time with a monotonic clock and express all speeds per second.
- A variable timestep is fine for simple movement but makes physics depend on frame rate.
- A fixed timestep with an accumulator gives consistent, stable, reproducible simulation.
- Interpolate between the last two physics states to render smoothly.
- Clamp the frame time to avoid the spiral of death; keep separate game time for pausing and time scale.

### Exercises

2.1 A car moves at 12 metres per second. Using a variable timestep, how far does it move in a frame that took 0.025 s? In ten frames of 1/60 s each?

2.2 Rewrite `jump_peak` so that it uses semi-implicit Euler (update `v` first, then `y`). Print the peak for 20, 30, 60 and 144 FPS. Is the error smaller or larger than with explicit Euler, and in which direction?

2.3 In `simulate()` from Section 2.4, change `STEP` to 1/30 and then to 1/120. What happens to the peak height? Why is it still the same at every render rate?

2.4 Add a time scale to `fixed_step.py` so that holding the S key runs the game at quarter speed. Check that the bounce height does not change.

2.5 Write a function `steps_this_frame(frame_times, step)` that returns, for each frame time in a list, how many fixed steps the accumulator runs on that frame. Test it with `[0.016, 0.017, 0.05, 0.004]` and a step of 1/60.

## Chapter 3: Vectors for games

Almost every question a game asks about space is a vector question. Where is the enemy relative to me? Which way is it facing? Can it see me? How fast is the ball going, and where does it go after it hits the wall? This chapter builds a small vector class from scratch, so you know exactly what each operation does, and then uses it to answer those questions. Later chapters reuse the class.

### 3.1 Points, vectors and scalars

A **scalar** is a plain number: a speed of 5, a mass of 2 kilograms, a time of 0.016 seconds.

A **vector** has a size and a direction. In 2D it is a pair of numbers (x, y); in 3D a triple (x, y, z). Games use vectors for two different kinds of thing:

- **Positions** (points): where something is, measured from an origin. "The player is at (120, 80)."
- **Displacements** and rates: how far and which way. "Move 3 right and 4 up", a velocity of (300, 0) pixels per second, a force, a direction to face.

The numbers look the same, but the meaning differs, and the difference matters in Chapter 4: you can rotate a direction without moving it, but moving a position changes it. Subtracting two positions gives a displacement; adding a displacement to a position gives a new position; adding two positions together means nothing.

> **Screen coordinates.** In pygame and most 2D libraries, x grows to the right and **y grows downwards**, with (0, 0) at the top-left corner. Mathematics textbooks draw y growing upwards. This book uses the screen convention for 2D, and Chapter 4 shows how to convert. Keep it in mind whenever an angle seems to turn the wrong way.

### 3.2 A vector class

Python's dataclasses make a clean, immutable vector. Operator methods let you write `a + b` and `v * 2` the way you would on paper.

```python
# file: vec2.py
"""A small immutable 2D vector for games."""
from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class Vec2:
    x: float = 0.0
    y: float = 0.0

    # Arithmetic
    def __add__(self, other: Vec2) -> Vec2:
        return Vec2(self.x + other.x, self.y + other.y)

    def __sub__(self, other: Vec2) -> Vec2:
        return Vec2(self.x - other.x, self.y - other.y)

    def __mul__(self, k: float) -> Vec2:
        return Vec2(self.x * k, self.y * k)

    __rmul__ = __mul__

    def __truediv__(self, k: float) -> Vec2:
        return Vec2(self.x / k, self.y / k)

    def __neg__(self) -> Vec2:
        return Vec2(-self.x, -self.y)

    # Size and direction
    def length(self) -> float:
        return math.hypot(self.x, self.y)

    def length_squared(self) -> float:
        return self.x * self.x + self.y * self.y

    def normalized(self) -> Vec2:
        n = self.length()
        return Vec2(0.0, 0.0) if n == 0 else self / n

    # Products
    def dot(self, other: Vec2) -> float:
        return self.x * other.x + self.y * other.y

    def cross(self, other: Vec2) -> float:
        """The 2D 'perp-dot' product: the z part of a 3D cross product."""
        return self.x * other.y - self.y * other.x

    # Handy helpers
    def perpendicular(self) -> Vec2:
        return Vec2(-self.y, self.x)

    def angle(self) -> float:
        """Angle in radians from the +x axis."""
        return math.atan2(self.y, self.x)

    def rotated(self, radians: float) -> Vec2:
        c, s = math.cos(radians), math.sin(radians)
        return Vec2(self.x * c - self.y * s, self.x * s + self.y * c)

    def lerp(self, other: Vec2, t: float) -> Vec2:
        return self + (other - self) * t

    def reflect(self, normal: Vec2) -> Vec2:
        """Bounce this vector off a surface with the given unit normal."""
        return self - normal * (2 * self.dot(normal))

    def __repr__(self) -> str:
        return f"Vec2({self.x:g}, {self.y:g})"


if __name__ == "__main__":
    a, b = Vec2(3, 4), Vec2(1, -2)
    print(a + b, a - b, a * 2, a.length())
```

Output:

```text
Vec2(4, 2) Vec2(2, 6) Vec2(6, 8) 5.0
```

The class is **immutable** (`frozen=True`): every operation returns a new vector and none changes the old one. That avoids a common bug where two objects share one position vector and moving one moves the other. Real engines often use mutable vectors for speed, and pygame provides a fast mutable one, `pygame.math.Vector2`, with nearly the same methods. Use it in real pygame projects; this book uses `Vec2` so you can see the arithmetic.

### 3.3 Adding, subtracting and scaling

Adding vectors joins them head to tail. Moving an object is position plus velocity times time:

```python
from vec2 import Vec2

position = Vec2(100, 200)
velocity = Vec2(300, -150)          # pixels per second: right and up (y grows downwards)
dt = 1 / 60

for _ in range(3):
    position = position + velocity * dt
    print(position)
```

Output:

```text
Vec2(105, 197.5)
Vec2(110, 195)
Vec2(115, 192.5)
```

Subtracting gives the displacement **from** one point **to** another: `target - me` points from me to the target. Get the order backwards and enemies run away from the player instead of towards them.

### 3.4 Length, distance and normalising

The **length** (or magnitude) of (x, y) is √(x² + y²), by Pythagoras. The distance between two points is the length of their difference.

Comparing distances does not need the square root. If you only want to know whether the enemy is within 200 pixels, compare `length_squared()` with 200² = 40000. The square root is cheap on modern hardware, but in a loop over thousands of objects the habit adds up, and it avoids floating-point noise in comparisons.

A **unit vector** has length 1 and represents a pure direction. **Normalising** divides a vector by its length. The usual pattern for "move towards a target at a fixed speed" is:

```python
from vec2 import Vec2

me = Vec2(0, 0)
target = Vec2(30, 40)
speed = 10.0

to_target = target - me
print("distance:", to_target.length())
direction = to_target.normalized()
print("direction:", direction, "length", direction.length())
step = direction * speed
print("one step:", step)
```

Output:

```text
distance: 50.0
direction: Vec2(0.6, 0.8) length 1.0
one step: Vec2(6, 8)
```

Two classic bugs live here. First, normalising a zero vector divides by zero; the class returns the zero vector instead, and you should decide what "no direction" means in your game. Second, diagonal movement: if right gives (1, 0) and down gives (0, 1), pressing both gives (1, 1), whose length is √2 ≈ 1.41. Unless you normalise the input direction, players move about 41% faster diagonally. Chapter 5 fixes this in the input code.

### 3.5 The dot product

The **dot product** of a and b is a.x·b.x + a.y·b.y. It has a geometric meaning that makes it the most useful single operation in game maths:

a · b = |a| |b| cos θ

where θ is the angle between them. For two unit vectors the dot product *is* the cosine of the angle between them. So:

- dot > 0: they point roughly the same way (angle under 90°).
- dot = 0: they are perpendicular.
- dot < 0: they point roughly opposite ways.

**Worked example: can the guard see the player?** A guard faces a direction and sees in a cone 90° wide (45° either side). The player is visible if they are within range and the angle between the guard's facing and the direction to the player is at most 45°, which is the same as cos θ ≥ cos 45°.

```python
import math

from vec2 import Vec2


def can_see(guard_pos, guard_facing, target_pos, view_range=200.0, half_angle_deg=45.0):
    to_target = target_pos - guard_pos
    if to_target.length_squared() > view_range ** 2:
        return False
    cos_limit = math.cos(math.radians(half_angle_deg))
    return guard_facing.normalized().dot(to_target.normalized()) >= cos_limit


guard = Vec2(0, 0)
facing = Vec2(1, 0)                       # looking right
for name, p in [("ahead", Vec2(100, 10)), ("edge", Vec2(100, 99)),
                ("behind", Vec2(-50, 0)), ("too far", Vec2(250, 0))]:
    print(f"{name:8} -> {can_see(guard, facing, p)}")
```

Output:

```text
ahead    -> True
edge     -> True
behind   -> False
too far  -> False
```

No angle is computed and no trigonometry runs per check: one dot product and one comparison against a constant. The *Game AI* book builds full perception systems on this test.

**Projection.** The dot product with a unit vector gives the length of the **projection** onto it: how far `v` goes in direction `u`. If `u` is the ground's direction, `v.dot(u)` is how fast the player moves along the slope. Projection is also the core of the separating axis test in Chapter 8.

### 3.6 The 2D cross product: left or right?

In 3D the cross product of two vectors is a third vector perpendicular to both. In 2D the useful part is a single number, a.x·b.y − a.y·b.x, sometimes called the **perp-dot** product. Its sign says which side one vector lies on relative to another:

- In maths axes (y up), positive means b is anticlockwise from a, to its left.
- In screen axes (y down), the picture flips: positive means b is clockwise from a on screen, to its right as you look at the monitor.

This is the turning question for any steering object. A homing missile computes `facing.cross(to_target)` and turns one way if it is positive and the other if it is negative. The size of the cross product is |a||b| sin θ, which is also twice the area of the triangle a and b span, a fact Chapter 8 uses to test whether a point is inside a triangle.

```python
from vec2 import Vec2

facing = Vec2(1, 0)                                   # pointing right on screen
for label, target in [("below", Vec2(5, 3)), ("above", Vec2(5, -3)), ("dead ahead", Vec2(5, 0))]:
    c = facing.cross(target)
    side = "clockwise on screen" if c > 0 else "anticlockwise on screen" if c < 0 else "in line"
    print(f"target {label:10}: cross = {c:+.0f}, turn {side}")
```

Output:

```text
target below     : cross = +3, turn clockwise on screen
target above     : cross = -3, turn anticlockwise on screen
target dead ahead: cross = +0, turn in line
```

### 3.7 Angles and rotation

To get the angle of a vector, use `math.atan2(y, x)`, never `math.atan(y / x)`. `atan2` handles all four quadrants and the case x = 0. It returns radians between −π and π. Python's `math.degrees` and `math.radians` convert.

To rotate a vector by an angle θ:

```text
x' = x cos θ − y sin θ
y' = x sin θ + y cos θ
```

Chapter 4 derives this as a matrix. In screen coordinates a positive angle rotates clockwise on screen, because y points down.

```python
import math

from vec2 import Vec2

v = Vec2(10, 0)
for degrees in (0, 90, 180, 270):
    r = v.rotated(math.radians(degrees))
    print(f"{degrees:3} deg -> ({r.x:6.2f}, {r.y:6.2f})")
print("angle of (0, 10):", math.degrees(Vec2(0, 10).angle()), "degrees")
```

Output:

```text
  0 deg -> ( 10.00,   0.00)
 90 deg -> (  0.00,  10.00)
180 deg -> (-10.00,   0.00)
270 deg -> ( -0.00, -10.00)
angle of (0, 10): 90.0 degrees
```

The tiny values like `-0.00` come from floating point: cos 90° is not exactly zero in binary. Never compare floating-point positions with `==`; compare with a tolerance (`math.isclose`, or a distance less than a small epsilon).

**Facing without angles.** Many games never store an angle at all. They store a facing vector and rotate it, or set it to the normalised velocity. An angle is only needed to draw a rotated sprite (Chapter 11) and for designer-friendly settings such as "turn speed in degrees per second".

### 3.8 Interpolation

**Linear interpolation**, or **lerp**, blends two values: `a + (b − a) * t`. At t = 0 it gives a, at t = 1 it gives b, and at t = 0.5 the midpoint. You met it in Chapter 2 for rendering between physics states. Games use it everywhere: health bars sliding to a new value, colours fading, cameras following (Chapter 10).

A common trick is `current = current.lerp(target, 0.1)` every frame, which moves 10% of the remaining distance each time and slows smoothly as it arrives. It is frame-rate dependent: at 120 FPS it closes twice as many gaps per second as at 60. The frame-rate independent form uses an exponential:

```text
t = 1 - exp(-rate * dt)
current = current.lerp(target, t)
```

With this form the same `rate` gives the same feel at any frame rate. Exercise 3.5 asks you to check it.

### 3.9 Reflection: bouncing

When a ball hits a wall, the part of its velocity going into the wall reverses and the part along the wall stays. If **n** is the wall's unit **normal** (a unit vector pointing out of the surface), the reflected velocity is

v' = v − 2 (v · n) n

That is exactly `reflect()` in the class. It works for walls at any angle, not just horizontal and vertical ones.

```python
import math

from vec2 import Vec2

ball = Vec2(4, 3)                                       # moving right and down
floor_normal = Vec2(0, -1)                              # floor surface faces up (screen coords)
print("off the floor:", ball.reflect(floor_normal))

slope_normal = Vec2(-1, -1).normalized()                # a 45-degree slope facing up-left
r = ball.reflect(slope_normal)
print(f"off the slope: ({r.x:.2f}, {r.y:.2f})")
print("speed kept:", math.isclose(r.length(), ball.length()))
```

Output:

```text
off the floor: Vec2(4, -3)
off the slope: (-3.00, -4.00)
speed kept: True
```

A perfectly elastic bounce keeps the speed. Real objects lose some; Chapter 9 splits the velocity into normal and tangent parts so each can be damped separately (restitution and friction).

### 3.10 Vectors in 3D

Everything above carries over to 3D with a z component: addition, scaling, length √(x² + y² + z²), normalising, dot product, lerp and reflection all work the same way. Two things change:

- **The cross product is a vector.** a × b = (a.y b.z − a.z b.y, a.z b.x − a.x b.z, a.x b.y − a.y b.x). It is perpendicular to both a and b, with length |a||b| sin θ. Its main use is finding a surface normal: for a triangle with corners p0, p1, p2, the normal is (p1 − p0) × (p2 − p0), normalised.
- **Handedness.** Whether that normal points towards you or away depends on whether the coordinate system is right-handed or left-handed, and engines disagree: Unity uses a left-handed system with y up, while Godot and three.js use right-handed systems with y up. When you move code or models between engines, check which way z points.

```python
import math
from dataclasses import dataclass


@dataclass(frozen=True)
class Vec3:
    x: float
    y: float
    z: float

    def __sub__(self, o):
        return Vec3(self.x - o.x, self.y - o.y, self.z - o.z)

    def dot(self, o):
        return self.x * o.x + self.y * o.y + self.z * o.z

    def cross(self, o):
        return Vec3(self.y * o.z - self.z * o.y,
                    self.z * o.x - self.x * o.z,
                    self.x * o.y - self.y * o.x)

    def normalized(self):
        n = math.sqrt(self.dot(self))
        return Vec3(self.x / n, self.y / n, self.z / n)


p0, p1, p2 = Vec3(0, 0, 0), Vec3(1, 0, 0), Vec3(0, 1, 0)   # a triangle in the xy plane
normal = (p1 - p0).cross(p2 - p0).normalized()
print("normal:", normal)
print("perpendicular to an edge:", normal.dot(p1 - p0) == 0)
```

Output:

```text
normal: Vec3(x=0.0, y=0.0, z=1.0)
perpendicular to an edge: True
```

The *Building 3D Browser Games with three.js* book uses three.js's `Vector3`, which has all of these operations built in.

### Common mistakes

- **Subtracting the wrong way round:** `me - target` points away from the target.
- **Normalising a zero vector,** which divides by zero or produces NaN ("not a number") values that then spread through every calculation they touch.
- **Faster diagonal movement** from adding unnormalised input directions.
- **Using `atan` instead of `atan2`,** which loses the quadrant.
- **Mixing degrees and radians.** Python's `math` functions take radians.
- **Forgetting that screen y points down,** so rotations and cross-product signs look reversed.
- **Comparing floats with `==`.**

### Summary

- Positions and directions are both vectors but behave differently under transforms.
- Length is √(x² + y²); compare squared lengths when you only need "nearer or farther".
- Normalise to get a direction; guard against zero length.
- The dot product measures alignment and projects; the 2D cross product tells left from right.
- Rotation, lerp and reflection are short formulas worth knowing by heart.
- In 3D the cross product gives surface normals; check the engine's handedness.

### Exercises

3.1 A player at (50, 50) throws a ball at a target at (350, 450). Using `Vec2`, find the distance, the unit direction and the velocity for a throw at 250 pixels per second. How long does the ball take to arrive?

3.2 Write `angle_between(a, b)` that returns the angle in degrees between two non-zero vectors, using the dot product. Check it on (1, 0) and (0, 1), and on (1, 0) and (−1, 0). Why should you clamp the cosine to the range −1 to 1 before calling `math.acos`?

3.3 Write `turn_towards(facing, to_target, max_turn)` that rotates `facing` towards `to_target` by at most `max_turn` radians, using the cross product to choose the direction. Show a missile facing (1, 0) turning towards a target at (0, 10) over five steps of 30°.

3.4 A ball moving at (200, −150) hits a wall whose surface runs from (0, 0) to (100, 100). Find the wall's unit normal (either one works for reflection) and the velocity after the bounce.

3.5 Simulate a value chasing a target of 100 from 0 using `lerp` with t = 0.1 per frame, for one second at 30 FPS and at 120 FPS, and print the final values. Then repeat with t = 1 − exp(−rate · dt) for a suitable rate. Which version gives the same result at both frame rates?

## Chapter 4: Matrices, rotations, transforms and coordinate spaces

A tank's turret sits on its hull, and the barrel sits on the turret. When the hull drives forward and turns, the turret goes with it; when the turret rotates, the barrel goes with it. Each part has its own position and rotation relative to its parent, and somewhere the game must work out where the tip of the barrel is on screen. This chapter teaches the tool that makes that easy, the **transform matrix**, and the idea of **coordinate spaces** that every engine is built around.

### 4.1 What a transform is

A **transform** describes how to place an object: where it is (**translation**), which way it faces (**rotation**) and how big it is (**scale**). Every engine stores these three for each object. Unity calls the component `Transform`; Godot's 2D nodes have `position`, `rotation` and `scale`, combined into a `Transform2D`; three.js objects have `position`, `rotation` (or `quaternion`) and `scale`.

Applying a transform to a point means: scale it, then rotate it, then move it. Done by hand for each vertex of a sprite, that is three separate steps. A matrix packs all three into one object you can apply, combine and invert.

### 4.2 Rotation and scale as a 2×2 matrix

A 2×2 matrix multiplies a vector like this:

```text
| a  b |   | x |   | a·x + b·y |
| c  d | × | y | = | c·x + d·y |
```

The rotation formula from Section 3.7 is exactly this shape, with a = cos θ, b = −sin θ, c = sin θ, d = cos θ. Scaling by sx and sy is the matrix with sx and sy on the diagonal and zeros elsewhere.

A good way to read any matrix: **its columns are where the axes go.** The first column is where the x axis (1, 0) ends up, and the second column is where the y axis (0, 1) ends up. For a 90° rotation, the first column is (0, 1) and the second is (−1, 0): x now points down the screen and y points left.

### 4.3 Translation and homogeneous coordinates

A 2×2 matrix cannot move a point, because multiplying (0, 0) by any matrix gives (0, 0). The standard trick is to add a third coordinate, always 1 for points, and use 3×3 matrices:

```text
| a  b  tx |   | x |   | a·x + b·y + tx |
| c  d  ty | × | y | = | c·x + d·y + ty |
| 0  0  1  |   | 1 |   |       1        |
```

These are **homogeneous coordinates**. The extra column holds the translation (tx, ty). A bonus falls out: write a *direction* with a third coordinate of 0 instead of 1, and the translation column is multiplied by 0 and ignored. That is the point-versus-direction distinction from Section 3.1 built into the arithmetic. Rotating a velocity should not move it, and with w = 0 it does not.

3D uses the same idea with 4×4 matrices and (x, y, z, 1).

### 4.4 A matrix class

```python
# file: mat3.py
"""3x3 matrices for 2D transforms (homogeneous coordinates)."""
from __future__ import annotations

import math


class Mat3:
    def __init__(self, rows):
        self.m = [list(map(float, r)) for r in rows]

    @staticmethod
    def identity() -> Mat3:
        return Mat3([[1, 0, 0], [0, 1, 0], [0, 0, 1]])

    @staticmethod
    def translation(tx, ty) -> Mat3:
        return Mat3([[1, 0, tx], [0, 1, ty], [0, 0, 1]])

    @staticmethod
    def rotation(radians) -> Mat3:
        c, s = math.cos(radians), math.sin(radians)
        return Mat3([[c, -s, 0], [s, c, 0], [0, 0, 1]])

    @staticmethod
    def scale(sx, sy=None) -> Mat3:
        sy = sx if sy is None else sy
        return Mat3([[sx, 0, 0], [0, sy, 0], [0, 0, 1]])

    @staticmethod
    def trs(tx, ty, radians, sx=1.0, sy=1.0) -> Mat3:
        """Translate * Rotate * Scale: scale first, then rotate, then move."""
        return Mat3.translation(tx, ty) @ Mat3.rotation(radians) @ Mat3.scale(sx, sy)

    def __matmul__(self, other: Mat3) -> Mat3:
        a, b = self.m, other.m
        return Mat3([[sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)]
                     for i in range(3)])

    def apply(self, x, y, w=1.0):
        """Transform a point (w=1) or a direction (w=0)."""
        m = self.m
        return (m[0][0] * x + m[0][1] * y + m[0][2] * w,
                m[1][0] * x + m[1][1] * y + m[1][2] * w)

    def inverse(self) -> Mat3:
        """Inverse of an affine 2D transform."""
        (a, b, tx), (c, d, ty), _ = self.m
        det = a * d - b * c
        if abs(det) < 1e-12:
            raise ValueError("matrix cannot be inverted (scale of zero?)")
        ia, ib, ic, id_ = d / det, -b / det, -c / det, a / det
        return Mat3([[ia, ib, -(ia * tx + ib * ty)],
                     [ic, id_, -(ic * tx + id_ * ty)],
                     [0, 0, 1]])


def fmt(p):
    return "(" + ", ".join(f"{v:.1f}" for v in p).replace("-0.0", "0.0") + ")"
```

Python's `@` operator is matrix multiplication, so `A @ B` reads like the maths. The `fmt` helper prints points tidily and hides floating-point `-0.0`. Real code uses a library: pygame has `pygame.math.Vector2.rotate`, and for matrices most Python projects use NumPy. The class here is about seeing how it works.

### 4.5 Order matters

Matrix multiplication is not commutative: A @ B is usually different from B @ A. With column vectors, as here, the matrix nearest the point acts **first**. So `T @ R` means "rotate, then translate" and `R @ T` means "translate, then rotate about the origin".

```python
import math

from mat3 import Mat3, fmt

T = Mat3.translation(100, 0)
R = Mat3.rotation(math.radians(90))

point = (10, 0)
print("rotate then move:", fmt((T @ R).apply(*point)))
print("move then rotate:", fmt((R @ T).apply(*point)))
```

Output:

```text
rotate then move: (100.0, 10.0)
move then rotate: (0.0, 110.0)
```

In the first case the point spins around the object's own origin and then the object is placed at x = 100. In the second, the point is pushed out to x = 110 and then swung 90° around the *world* origin, landing far away. Nearly every "my object orbits the corner of the screen" bug is this. The usual object transform is **T · R · S**: scale, then rotate, then translate, which is `Mat3.trs`.

### 4.6 Coordinate spaces

A **coordinate space** is a choice of origin and axes. Games juggle several, and most transform bugs come from mixing them up:

| Space | Origin and axes | Example |
| --- | --- | --- |
| **Local** (object, model) space | the object's own pivot, its own forward direction | a sprite's corners: (−16, −16) to (16, 16) |
| **World** space | the level's fixed origin | the player is at (1840, 420) in the level |
| **View** (camera) space | the camera's position and rotation | the player is 40 px right of the camera centre |
| **Screen** space | top-left pixel of the window, y down | draw at pixel (360, 200) |

An object's transform, sometimes called its **model matrix** or **local-to-world matrix**, converts local space to world space. The camera's transform converts camera space to world space, so its **inverse**, the **view matrix**, converts world to camera space. A final step converts camera space to screen pixels. Chapter 10 builds a 2D camera this way.

Going backwards is just as common. When the player clicks, the mouse gives screen coordinates; to know what was clicked, convert to world space with the inverse matrices:

```python
import math

from mat3 import Mat3, fmt

# The camera is centred on world point (500, 300), zoomed in 2x, on a 640x360 screen.
world_to_screen = (Mat3.translation(320, 180)       # put the camera centre in mid-screen
                   @ Mat3.scale(2)                   # zoom
                   @ Mat3.translation(-500, -300))   # move the world so the camera is at 0, 0
screen_to_world = world_to_screen.inverse()

print("world (500, 300) is at screen", fmt(world_to_screen.apply(500, 300)))
print("world (520, 310) is at screen", fmt(world_to_screen.apply(520, 310)))
print("a click at screen (0, 0) is world", fmt(screen_to_world.apply(0, 0)))
```

Output:

```text
world (500, 300) is at screen (320.0, 180.0)
world (520, 310) is at screen (360.0, 200.0)
a click at screen (0, 0) is world (340.0, 210.0)
```

### 4.7 Hierarchies: parents and children

Back to the tank. Each part stores its **local transform**, relative to its parent. Its **world transform** is its parent's world transform multiplied by its own local one:

world(child) = world(parent) @ local(child)

This **scene graph** or **transform hierarchy** is what Unity, Godot and three.js all build when you drag one object under another.

```python
import math

from mat3 import Mat3, fmt


class Node:
    def __init__(self, name, x=0.0, y=0.0, angle_deg=0.0, parent=None):
        self.name, self.x, self.y, self.angle_deg = name, x, y, angle_deg
        self.parent = parent

    def local(self):
        return Mat3.trs(self.x, self.y, math.radians(self.angle_deg))

    def world(self):
        return self.local() if self.parent is None else self.parent.world() @ self.local()


hull = Node("hull", x=200, y=100)
turret = Node("turret", x=0, y=0, parent=hull)          # sits on the hull's centre
barrel = Node("barrel", x=30, y=0, parent=turret)       # sticks out 30 px in front

tip_local = (20, 0)                                     # the muzzle, 20 px along the barrel
print("start:          muzzle at", fmt(barrel.world().apply(*tip_local)))

turret.angle_deg = 90                                   # turn the turret
print("turret 90:      muzzle at", fmt(barrel.world().apply(*tip_local)))

hull.x += 50                                            # drive the hull right
hull.angle_deg = 180                                    # and turn it round
print("hull moved+180: muzzle at", fmt(barrel.world().apply(*tip_local)))
```

Output:

```text
start:          muzzle at (250.0, 100.0)
turret 90:      muzzle at (200.0, 150.0)
hull moved+180: muzzle at (250.0, 50.0)
```

With the turret at 90° and the hull at 180°, the barrel points 270° from the world's x axis, which in screen coordinates is straight up. Nobody wrote code for "barrel on turret on rotated hull": the multiplication handles it. Engines cache each world matrix and recompute it only when something above it in the tree changes, because walking up the tree for every query, as this example does, is wasteful in a big scene.

### 4.8 Turning y up into y down

If you prefer to do your world maths with y pointing up, as in physics textbooks and most 3D engines, add one final transform when drawing: flip y and shift by the screen height.

```text
screen_x = world_x
screen_y = screen_height − world_y
```

As a matrix that is `Mat3.translation(0, H) @ Mat3.scale(1, -1)`. A scale with one negative factor also mirrors rotations, so an angle that turns anticlockwise in the world turns anticlockwise on screen too, which is usually what you want. Pick one convention for the whole game and convert only at the edge, in rendering and mouse input.

### 4.9 Rotations in 3D

In 2D a rotation is a single angle. In 3D it is harder, and you will meet three representations.

**Euler angles** describe a rotation as three turns about the axes in a fixed order, often called yaw (turn left or right), pitch (look up or down) and roll (tilt). They are easy for people to read and type into an editor. Their famous flaw is **gimbal lock**: when the middle rotation reaches 90°, the first and third axes line up and one degree of freedom disappears, so some orientations cannot be reached smoothly. Interpolating between two sets of Euler angles also gives wobbly, indirect paths.

**Rotation matrices** (the top-left 3×3 of a 4×4 transform) have no gimbal lock and combine by multiplication, but they use nine numbers for three degrees of freedom, and after many multiplications rounding errors make them slightly non-rotational (they start to skew), so they must be cleaned up periodically.

**Quaternions** use four numbers (w, x, y, z). A rotation of angle θ about a unit axis (ax, ay, az) is

q = (cos(θ/2), ax·sin(θ/2), ay·sin(θ/2), az·sin(θ/2))

They combine by quaternion multiplication, have no gimbal lock, are cheap to renormalise, and interpolate smoothly with **slerp** (spherical linear interpolation). Ken Shoemake introduced them to computer animation in 1985, and today Unity, Godot, Unreal and three.js all store rotations as quaternions internally while showing Euler angles in their editors. You almost never need to write quaternion maths yourself, but you should know what the engine is doing and why setting Euler angles each frame can misbehave.

To show they are nothing magical, here is a rotation of a 3D point by a quaternion, using the formula p′ = q p q⁻¹ written out with vector operations.

```python
import math


def quat_from_axis_angle(axis, degrees):
    ax, ay, az = axis
    n = math.sqrt(ax * ax + ay * ay + az * az)
    half = math.radians(degrees) / 2
    s = math.sin(half) / n
    return (math.cos(half), ax * s, ay * s, az * s)


def rotate(q, v):
    """Rotate vector v by unit quaternion q: v' = v + 2w(u x v) + 2 u x (u x v)."""
    w, ux, uy, uz = q
    vx, vy, vz = v
    cx, cy, cz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx      # u x v
    ccx, ccy, ccz = uy * cz - uz * cy, uz * cx - ux * cz, ux * cy - uy * cx   # u x (u x v)
    return (vx + 2 * (w * cx + ccx), vy + 2 * (w * cy + ccy), vz + 2 * (w * cz + ccz))


def show(v):
    return "(" + ", ".join(f"{c:.2f}".replace("-0.00", "0.00") for c in v) + ")"


q = quat_from_axis_angle((0, 1, 0), 90)            # 90 degrees about the y (up) axis
print("q =", show(q))
print("x axis ->", show(rotate(q, (1, 0, 0))))
print("z axis ->", show(rotate(q, (0, 0, 1))))
```

Output:

```text
q = (0.71, 0.00, 0.71, 0.00)
x axis -> (0.00, 0.00, -1.00)
z axis -> (1.00, 0.00, 0.00)
```

A 90° turn about y sends x to −z and z to x, which is the right-handed convention used by three.js and Godot. The *Building 3D Browser Games with three.js* book works with `THREE.Quaternion` and `Object3D.lookAt`; the *Unity and C# for Game Development* book with `Quaternion.LookRotation` and `Quaternion.Slerp`.

### Common mistakes

- **Multiplying matrices in the wrong order,** so objects orbit the origin instead of spinning in place.
- **Translating directions.** Velocities, normals and facing vectors use w = 0.
- **Mixing coordinate spaces,** such as comparing a mouse position in screen space with an enemy position in world space.
- **Non-uniform scale on a parent.** Scaling a parent by (2, 1) and then rotating a child produces a skewed child. Engines allow it, but avoid it unless you mean it.
- **Accumulating rotations in a matrix forever** without renormalising, so objects slowly shear.
- **Setting Euler angles every frame in 3D** and hitting gimbal lock or odd interpolation. Rotate with quaternions or the engine's helpers.

### Summary

- A transform is translation, rotation and scale; a matrix packs them into one object.
- Homogeneous coordinates add w: 1 for points, 0 for directions.
- With column vectors the matrix nearest the point acts first; the usual order is T·R·S.
- Local, world, view and screen spaces are linked by matrices and their inverses.
- A child's world transform is its parent's world transform times its local transform.
- 3D rotations: Euler angles for people, matrices and quaternions for computation.

### Exercises

4.1 Without running code, write the 3×3 matrix for "scale by 2, then rotate 90°, then move by (10, 5)". Apply it by hand to the point (1, 0). Then check with `Mat3.trs`.

4.2 Show with `Mat3` that rotating by 30° and then by 60° gives the same result as rotating by 90°, and that for rotations alone the order does not matter. Then show that for a rotation and a non-uniform scale the order does matter.

4.3 Add a `Node` called `muzzle_flash` as a child of the barrel at (20, 0). Print its world position after the hull has moved and turned as in Section 4.7.

4.4 Using the camera matrix in Section 4.6, the camera zooms out to 0.5 and moves to centre on (800, 300). Where on screen does world point (800, 400) appear? Which world point is under a click at (320, 0)?

4.5 Using `quat_from_axis_angle` and `rotate`, rotate the vector (0, 0, −1), a typical 3D "forward", by 90° about the y axis and then by 90° about the x axis, applying the second rotation to the result of the first. Where does it end up?

## Chapter 5: Input

The player experiences your game through their hands. A jump that fires a few frames late, a character that drifts when the stick is centred, or a menu that ignores a quick tap makes a game feel broken even when everything else is right. This chapter covers the two ways to read input, how to turn raw keys and buttons into game **actions**, mouse and gamepad handling, and the small timing tricks that make controls feel responsive.

### 5.1 Events and polling

There are two ways to ask about input, and games need both.

**Events** report changes: "the space bar went down", "the mouse button came up", "the window was closed". They arrive in a queue, in order, and each happens once. Use events for things that happen at a moment: jumping, firing a single shot, opening a menu, typing text.

**Polling** asks for the current state: "is the right arrow held down right now?". Use polling for things that last: walking while a key is held, accelerating while a trigger is pressed.

In pygame, `pygame.event.get()` gives events, and `pygame.key.get_pressed()` and `pygame.mouse.get_pressed()` give the current state. A common bug is to use polling for a one-off action: `if keys[pygame.K_SPACE]: jump()` fires a jump on every frame the key is held, not once per press. Another is the opposite: using `KEYDOWN` events for movement, so the character moves one step per press and then stops, because holding a key produces one `KEYDOWN` (plus operating-system key repeats, if enabled, which arrive at typing speed rather than game speed).

### 5.2 From keys to actions

Game code should never ask "is the W key down?". It should ask "is the player moving up?". The layer in between is an **input map**: a table from physical inputs to named **actions**. It gives you three things almost for free:

1. **Rebinding:** change the table, and every part of the game follows.
2. **Several devices:** arrow keys, WASD and a gamepad's D-pad can all map to the same action.
3. **Testability:** game logic reads actions, so tests can feed actions directly.

Unity's Input System, Godot's Input Map and most other engines provide exactly this layer. Here is a small one that tracks, for each action, whether it is held, whether it was pressed this frame and whether it was released this frame.

```python
# file: input_map.py
import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
import pygame

DEFAULT_BINDINGS = {
    "left": [pygame.K_LEFT, pygame.K_a],
    "right": [pygame.K_RIGHT, pygame.K_d],
    "up": [pygame.K_UP, pygame.K_w],
    "down": [pygame.K_DOWN, pygame.K_s],
    "jump": [pygame.K_SPACE],
    "pause": [pygame.K_ESCAPE, pygame.K_p],
}


class InputMap:
    def __init__(self, bindings=None):
        self.bindings = {a: list(keys) for a, keys in (bindings or DEFAULT_BINDINGS).items()}
        self.keys_down = set()
        self.pressed = set()      # actions that went down this frame
        self.released = set()     # actions that went up this frame

    def actions_for(self, key):
        return [a for a, keys in self.bindings.items() if key in keys]

    def begin_frame(self):
        self.pressed.clear()
        self.released.clear()

    def handle(self, event):
        if event.type == pygame.KEYDOWN and event.key not in self.keys_down:
            self.keys_down.add(event.key)
            for action in self.actions_for(event.key):
                if not self.is_held(action, ignore=event.key):
                    self.pressed.add(action)
        elif event.type == pygame.KEYUP and event.key in self.keys_down:
            self.keys_down.discard(event.key)
            for action in self.actions_for(event.key):
                if not self.is_held(action):
                    self.released.add(action)

    def is_held(self, action, ignore=None):
        return any(k in self.keys_down and k != ignore for k in self.bindings[action])

    def axis(self, negative, positive):
        return float(self.is_held(positive)) - float(self.is_held(negative))

    def rebind(self, action, keys):
        self.bindings[action] = list(keys)
```

Notice that the map is driven by events but answers polling questions (`is_held`) as well as event questions (`pressed`, `released`). It also handles a subtle case: if both the left arrow and A are held and one is released, "left" is still held and no release is reported.

Because the map only reads event objects, you can test it by creating events yourself, with no keyboard and no window:

```python
import pygame

from input_map import InputMap


def key(kind, k):
    return pygame.event.Event(kind, key=k)


inp = InputMap()
frames = [
    [key(pygame.KEYDOWN, pygame.K_d)],                                  # frame 0: press D
    [],                                                                 # frame 1: hold
    [key(pygame.KEYDOWN, pygame.K_RIGHT)],                              # frame 2: also press Right
    [key(pygame.KEYUP, pygame.K_d)],                                    # frame 3: let go of D
    [key(pygame.KEYUP, pygame.K_RIGHT), key(pygame.KEYDOWN, pygame.K_SPACE)],
]
for n, events in enumerate(frames):
    inp.begin_frame()
    for e in events:
        inp.handle(e)
    print(f"frame {n}: right held={inp.is_held('right')!s:5} "
          f"pressed={sorted(inp.pressed)} released={sorted(inp.released)}")

inp.rebind("jump", [pygame.K_j])
print("jump is now bound to:", [pygame.key.name(k) for k in inp.bindings["jump"]])
```

Output:

```text
frame 0: right held=True  pressed=['right'] released=[]
frame 1: right held=True  pressed=[] released=[]
frame 2: right held=True  pressed=[] released=[]
frame 3: right held=True  pressed=[] released=[]
frame 4: right held=False pressed=['jump'] released=['right']
jump is now bound to: ['j']
```

> **Note.** `pygame.key.name` returns the label of a key on a US keyboard layout. For key bindings that should follow the *position* of a key whatever the layout, such as WASD on a French AZERTY keyboard, check the event's `scancode` attribute instead of `key`. Many games use scancodes for movement and key names for text shown to the player.

### 5.3 Movement from input: fixing the diagonal

Section 3.4 warned that adding a right input to a down input gives a vector of length √2. The fix belongs in the input layer: build the direction, then normalise it if its length is over 1.

```python
import math


def move_direction(left, right, up, down):
    x = float(right) - float(left)
    y = float(down) - float(up)          # screen y grows downwards
    length = math.hypot(x, y)
    if length > 1:
        x, y = x / length, y / length
    return x, y


for held in [dict(right=True), dict(right=True, down=True), dict(left=True, right=True)]:
    args = {k: held.get(k, False) for k in ("left", "right", "up", "down")}
    x, y = move_direction(**args)
    print(f"{sorted(held)!s:20} -> ({x:.3f}, {y:.3f}) length {math.hypot(x, y):.3f}")
```

Output:

```text
['right']            -> (1.000, 0.000) length 1.000
['down', 'right']    -> (0.707, 0.707) length 1.000
['left', 'right']    -> (0.000, 0.000) length 0.000
```

Holding left and right together cancels to zero, which is one reasonable choice. Some games instead let the most recently pressed key win, which feels better on a keyboard for fast dodging; that needs the order of presses, which an event-driven map can track.

Note the check is "longer than 1", not "always normalise". An analogue stick pushed halfway gives a vector of length 0.5, meaning walk slowly, and normalising it would throw that away.

### 5.4 The mouse

pygame reports mouse motion as `MOUSEMOTION` events, with `pos` (position in window pixels) and `rel` (movement since the last event), and clicks as `MOUSEBUTTONDOWN` and `MOUSEBUTTONUP` with a `button` number (1 left, 2 middle, 3 right). The wheel arrives as `MOUSEWHEEL` events with `x` and `y`. `pygame.mouse.get_pos()` polls the position.

Three things to remember:

- The mouse position is in **screen space**. To find what is under the cursor in a scrolling or zoomed world, convert it with the inverse camera transform from Section 4.6.
- For aiming in a first-person or twin-stick game you want relative motion, not position. In pygame, call `pygame.event.set_grab(True)` and `pygame.mouse.set_visible(False)` and read each event's `rel`; pygame-ce also offers `pygame.mouse.set_relative_mode(True)`, which does the same job through SDL's relative mouse mode.
- Mouse aim should **not** be multiplied by `dt`. The player moved the mouse a certain distance, and that distance is the input; scaling it by frame time makes aiming feel wrong at different frame rates.

### 5.5 Gamepads and dead zones

pygame's `pygame.joystick` module reads controllers. Plug-in and unplug events arrive as `JOYDEVICEADDED` and `JOYDEVICEREMOVED`; buttons as `JOYBUTTONDOWN` and `JOYBUTTONUP`; sticks and triggers as `JOYAXISMOTION`, with values from −1 to 1. pygame also has a higher-level `pygame._sdl2.controller` module using SDL's game controller database, which maps hundreds of pads to a standard layout; the *Unity and C# for Game Development* and *Godot 4 and GDScript* books use their engines' equivalents.

Analogue sticks are never perfectly centred. A stick at rest may read (0.03, −0.05), and over time a worn stick reads more. Without a **dead zone**, characters slowly drift. The naive fix, ignoring each axis below a threshold separately (an **axial** dead zone), makes diagonal movement snap to the axes. The better fix is a **radial** dead zone on the stick's length, rescaled so that output starts smoothly from zero just past the dead zone:

```python
import math


def radial_deadzone(x, y, dead=0.2, outer=0.95):
    """Map a raw stick reading to a cleaned direction with length 0..1."""
    length = math.hypot(x, y)
    if length < dead:
        return 0.0, 0.0
    scaled = min((length - dead) / (outer - dead), 1.0)   # 0 at the dead zone, 1 near the rim
    return x / length * scaled, y / length * scaled


for raw in [(0.03, -0.05), (0.25, 0.0), (0.5, 0.5), (0.0, 1.0)]:
    x, y = radial_deadzone(*raw)
    print(f"raw {raw!s:13} -> ({x:.2f}, {y:.2f})")
```

Output:

```text
raw (0.03, -0.05) -> (0.00, 0.00)
raw (0.25, 0.0)   -> (0.07, 0.00)
raw (0.5, 0.5)    -> (0.48, 0.48)
raw (0.0, 1.0)    -> (0.00, 1.00)
```

The **outer** value treats anything near the rim as full speed, because many sticks never quite report 1.0. Both thresholds belong in the options menu: players with worn controllers or motor impairments need different values.

### 5.6 Responsiveness: buffering and coyote time

Human timing is imprecise. A player who presses jump 80 milliseconds before landing feels that they pressed it on time, and a player who presses jump just after running off a ledge feels that they were still on it. Two small tricks, used in many well-loved platformers, make controls forgive both:

- **Input buffering:** remember a jump press for a short window, such as 0.1 seconds. If the player lands within that window, jump then.
- **Coyote time:** let the player jump for a short window after leaving the ground, named after the cartoon coyote who runs off cliffs and only falls when he notices.

Both are just timers, measured in game time:

```python
STEP = 1 / 60
BUFFER_TIME = 0.10
COYOTE_TIME = 0.08


def run(events, label):
    """events: per fixed step, a tuple (on_ground, jump_pressed)."""
    buffer_left = 0.0
    coyote_left = 0.0
    for step, (on_ground, pressed) in enumerate(events):
        coyote_left = COYOTE_TIME if on_ground else max(0.0, coyote_left - STEP)
        buffer_left = BUFFER_TIME if pressed else max(0.0, buffer_left - STEP)
        if buffer_left > 0 and coyote_left > 0:
            print(f"{label}: jump on step {step}")
            return
    print(f"{label}: no jump")


early = [(False, True)] + [(False, False)] * 3 + [(True, False)] * 3   # pressed 4 steps before landing
late = [(True, False)] * 3 + [(False, False)] * 3 + [(False, True)]    # pressed 4 steps after the ledge
too_late = [(True, False)] * 3 + [(False, False)] * 8 + [(False, True)]

run(early, "pressed early  ")
run(late, "pressed late   ")
run(too_late, "pressed too late")
```

Output:

```text
pressed early  : jump on step 4
pressed late   : jump on step 6
pressed too late: no jump
```

Clear both timers once a jump happens, so one press cannot produce two jumps. Steve Swink's book *Game Feel* is the classic study of why these small details matter so much.

### 5.7 Where input fits in the loop

Read input once per rendered frame, at the start of the frame, and store the result in the input map. With a fixed timestep (Chapter 2), one frame may run zero, one or several physics steps. If a "pressed this frame" flag is consumed by the first step, later steps on the same frame will not see it; if a frame runs zero steps, a press can be lost entirely. The safe pattern is to latch one-off actions (like the jump buffer above) until a fixed step consumes them, and to read held actions freely in every step.

Text entry is a separate problem from game controls. Use `TEXTINPUT` events, which deliver characters after the operating system has applied the keyboard layout, accents and input methods for languages such as Japanese and Chinese, rather than trying to build text from `KEYDOWN` events.

### 5.8 Accessibility

Good input design is good accessibility design. The essentials, from guidelines such as the *Game Accessibility Guidelines*, are: let players remap every control; avoid requiring rapid button mashing or long holds, or offer toggles instead; support more than one input device; and make timing windows, dead zones and sensitivity adjustable. An input map makes all of these straightforward, which is one more reason to build one from day one.

### Common mistakes

- **Polling for one-off actions,** so a held key jumps every frame.
- **Using events for continuous movement,** so holding a key does nothing after the first step.
- **Hard-coding keys in game logic** instead of going through an action map.
- **Not normalising diagonal input,** or normalising analogue input and losing half-pushes.
- **Axial dead zones** that snap diagonals, or no dead zone at all.
- **Multiplying mouse movement by `dt`.**
- **Losing presses with a fixed timestep** because a "pressed" flag was cleared before any step ran.

### Summary

- Events report changes; polling reports state. Use each for its own job.
- Map physical inputs to named actions; game code reads only actions.
- Normalise movement vectors longer than 1; keep analogue magnitude.
- Use radial dead zones and make them configurable.
- Input buffering and coyote time make controls forgiving.
- Latch one-off actions until a fixed step consumes them.

### Exercises

5.1 Extend `InputMap` with an `"interact"` action bound to E and to the Enter key. Write a test using synthetic events that shows pressing E and then Enter while E is still held reports `interact` as pressed only once.

5.2 Change `move_direction` so that when left and right are both held, the one pressed most recently wins. You will need to pass in the order of presses.

5.3 Apply `radial_deadzone` with `dead=0.2` to the raw reading (0.15, 0.15). Is it inside the dead zone? Would an axial dead zone of 0.2 per axis give the same answer?

5.4 In the buffering example, what is the latest step on which a press can arrive in the `late` sequence and still produce a jump? Work it out from `COYOTE_TIME` and `STEP`, then check by editing the sequence.

5.5 Write a pygame program that moves a circle with the input map and `move_direction`, at 200 pixels per second, using a variable `dt` from `clock.tick`. Add a key that cycles the movement keys between arrows-only and WASD-only by calling `rebind`.

## Chapter 6: Entities, components and ECS

A game is full of things: the player, enemies, bullets, coins, doors, particles, the camera. How you represent those things in code decides how easy the game is to extend. This chapter starts with the obvious approach, inheritance, shows where it breaks, and then builds the two structures most modern games use instead: **component-based game objects** and the **entity component system** (ECS).

### 6.1 Why inheritance breaks down

The first design most programmers reach for is a class hierarchy:

```text
GameObject
├── Character
│   ├── Player
│   └── Enemy
│       ├── WalkingEnemy
│       └── FlyingEnemy
└── Pickup
    ├── Coin
    └── HealthPack
```

It works until the designer asks for a flying enemy that also shoots, a coin that runs away from the player, or a crate that can be damaged like an enemy but never moves. Each new idea cuts across the tree. You end up with `FlyingShootingEnemy`, copy-pasted code, or behaviour pushed up into `GameObject` until every object carries the code for everything. This is sometimes called the **deep hierarchy** or **blob** problem.

The fix, given by the 1994 *Design Patterns* book as "Favor object composition over class inheritance" and applied to games in Nystrom's Component pattern, is to build objects from parts. A flying, shooting enemy is an object with a `Flies` part, a `Shoots` part and a `Health` part. A runaway coin is a `Pickup` part plus a `FleesFromPlayer` part. New combinations need no new classes.

### 6.2 Game objects with components

The first composition style keeps a `GameObject` class, but gives it a list of **components**, each with its own data and its own `update` method. This is how Unity's classic `GameObject` and `MonoBehaviour` work, and close to how Godot's scene tree works (where child nodes play the role of components).

```python
class Component:
    def update(self, obj, dt):
        pass


class Velocity(Component):
    def __init__(self, vx, vy):
        self.vx, self.vy = vx, vy

    def update(self, obj, dt):
        obj.x += self.vx * dt
        obj.y += self.vy * dt


class Lifetime(Component):
    def __init__(self, seconds):
        self.left = seconds

    def update(self, obj, dt):
        self.left -= dt
        if self.left <= 0:
            obj.alive = False


class GameObject:
    def __init__(self, name, x=0.0, y=0.0, *components):
        self.name, self.x, self.y, self.alive = name, x, y, True
        self.components = list(components)

    def get(self, kind):
        return next((c for c in self.components if isinstance(c, kind)), None)

    def update(self, dt):
        for c in self.components:
            c.update(self, dt)


objects = [
    GameObject("bullet", 0, 0, Velocity(600, 0), Lifetime(0.05)),
    GameObject("crate", 100, 100),                              # no components: never moves
    GameObject("cloud", 0, 20, Velocity(30, 0)),
]
for step in range(4):
    for o in objects:
        o.update(1 / 60)
    objects = [o for o in objects if o.alive]
    print(f"step {step}: " + ", ".join(f"{o.name}@{o.x:.0f}" for o in objects))
```

Output:

```text
step 0: bullet@10, crate@100, cloud@0
step 1: bullet@20, crate@100, cloud@1
step 2: bullet@30, crate@100, cloud@2
step 3: crate@100, cloud@2
```

This is a big improvement and is enough for many games, including the one in Chapter 15. Its weaknesses show at scale: each component's `update` is called object by object, so the computer jumps around memory; components that need each other (`Velocity` needs the object's position) reach into one another; and the order in which things happen is spread across many small `update` methods.

### 6.3 The entity component system

ECS takes composition one step further and separates data from behaviour completely:

- An **entity** is just an identifier, usually an integer. It has no data and no methods.
- A **component** is plain data attached to an entity: `Position(x, y)`, `Velocity(vx, vy)`, `Health(points)`. No methods.
- A **system** is a function that runs every frame over all entities that have a particular set of components. The movement system processes every entity with both `Position` and `Velocity`; the render system every entity with `Position` and `Sprite`.

The world stores components grouped by type, so a system can loop over tightly packed data of one kind. Here is a small, complete ECS. It is written for clarity, not speed; Section 6.6 explains what fast implementations do differently.

```python
# file: ecs.py
"""A tiny entity component system."""
from dataclasses import dataclass
from itertools import count


class World:
    def __init__(self):
        self._ids = count(1)
        self.stores = {}           # component type -> {entity: component}
        self.systems = []          # functions called as system(world, dt)
        self._dead = set()

    # Entities
    def create(self, *components):
        e = next(self._ids)
        for c in components:
            self.add(e, c)
        return e

    def destroy(self, e):
        """Mark for removal at the end of the frame (safe during iteration)."""
        self._dead.add(e)

    def _flush(self):
        for e in self._dead:
            for store in self.stores.values():
                store.pop(e, None)
        self._dead.clear()

    # Components
    def add(self, e, component):
        self.stores.setdefault(type(component), {})[e] = component

    def remove(self, e, kind):
        self.stores.get(kind, {}).pop(e, None)

    def get(self, e, kind):
        return self.stores.get(kind, {}).get(e)

    def has(self, e, kind):
        return e in self.stores.get(kind, {})

    def query(self, *kinds):
        """Yield (entity, comp1, comp2, ...) for entities with all the given kinds."""
        stores = [self.stores.get(k, {}) for k in kinds]
        smallest = min(stores, key=len)
        for e in sorted(smallest):
            if all(e in s for s in stores):
                yield (e, *(s[e] for s in stores))

    # Systems
    def update(self, dt):
        for system in self.systems:
            system(self, dt)
        self._flush()


@dataclass
class Position:
    x: float
    y: float


@dataclass
class Velocity:
    x: float
    y: float


@dataclass
class Health:
    points: int


@dataclass
class Lifetime:
    seconds: float


@dataclass
class Name:
    text: str
```

Systems are ordinary functions. Writing them is where ECS pays off: each one is short, does one job, and states exactly which data it needs.

```python
from ecs import Health, Lifetime, Name, Position, Velocity, World


def movement_system(world, dt):
    for e, pos, vel in world.query(Position, Velocity):
        pos.x += vel.x * dt
        pos.y += vel.y * dt


def lifetime_system(world, dt):
    for e, life in world.query(Lifetime):
        life.seconds -= dt
        if life.seconds <= 0:
            world.destroy(e)


def death_system(world, dt):
    for e, hp in world.query(Health):
        if hp.points <= 0:
            world.destroy(e)


world = World()
world.systems = [movement_system, lifetime_system, death_system]

player = world.create(Name("player"), Position(0, 0), Velocity(100, 0), Health(3))
bullet = world.create(Name("bullet"), Position(0, 0), Velocity(500, 0), Lifetime(0.03))
crate = world.create(Name("crate"), Position(50, 0), Health(1))


def report(step):
    names = [f"{n.text}@{p.x:.1f}" for _, n, p in world.query(Name, Position)]
    print(f"after step {step}: {', '.join(names) or 'nothing left'}")


for step in range(3):
    world.update(1 / 60)
    report(step)

world.get(crate, Health).points -= 1                    # something hit the crate
world.add(player, Lifetime(1 / 60))                     # make the player expire in one step
world.update(1 / 60)
report(3)
```

Output:

```text
after step 0: player@1.7, bullet@8.3, crate@50.0
after step 1: player@3.3, crate@50.0
after step 2: player@5.0, crate@50.0
after step 3: nothing left
```

Three details matter in every ECS, and in every game object system too:

1. **Deferred destruction.** The lifetime system destroys the bullet while the world is iterating. Removing entities from a dictionary you are looping over corrupts the loop, so `destroy` only marks them, and the world removes them after all systems have run. The same rule applies to spawning: queue new objects and add them at a safe point.
2. **Behaviour by data.** Adding a `Lifetime` component to the player made the player expire, without touching player code. Removing `Velocity` from an entity freezes it. Designers can build new kinds of object by combining components, often in data files (Chapter 13).
3. **System order is explicit.** The list `world.systems` is the whole frame's logic, in order. "Move, then check lifetimes, then remove the dead" is readable in one place.

### 6.4 How systems talk to each other

Systems should not call each other directly, or the decoupling is lost. Three patterns cover most needs:

- **Shared components as flags.** The collision system adds a `Hit(damage=2)` component to an entity; the damage system queries `Health` and `Hit`, subtracts the damage and removes the `Hit`. Components that exist only for a frame are sometimes called **tags** or **event components**.
- **An event queue.** Systems push messages such as `("coin_collected", entity)` onto a list; the score, sound and particle systems read them later in the frame. This is the **Observer** and **Event Queue** pattern from *Game Programming Patterns*.
- **Resources.** World-wide singletons such as the input map, the camera, or the current score live outside any entity, and systems read them directly.

### 6.5 Object pools

Shooters can create and destroy hundreds of bullets per second. In Python, creating objects is cheap enough for this, but in engines with a garbage collector (C#, JavaScript) or with costly setup (loading a sprite, creating a physics body), repeated creation causes stutters. The classic fix is an **object pool**: create a fixed number of objects up front, mark them inactive, and reuse them.

```python
class Pool:
    def __init__(self, factory, size):
        self.items = [factory() for _ in range(size)]
        self.free = list(range(size))

    def acquire(self):
        if not self.free:
            return None                  # pool exhausted: caller decides what to do
        return self.items[self.free.pop()]

    def release(self, item):
        self.free.append(self.items.index(item))


class Bullet:
    def __init__(self):
        self.x = self.y = 0.0


pool = Pool(Bullet, 3)
shots = [pool.acquire() for _ in range(4)]
print("fourth shot:", shots[3])
pool.release(shots[0])
again = pool.acquire()
print("reused the first bullet:", again is shots[0])
```

Output:

```text
fourth shot: None
reused the first bullet: True
```

When the pool is empty you must choose: refuse the request (no more bullets on screen), recycle the oldest active object, or grow the pool. All three are used in shipped games; the choice is a design decision, not a technical one.

### 6.6 Data-oriented design and fast ECS

The example ECS stores components in dictionaries of Python objects. Production ECS libraries, such as Unity's Entities package, Bevy's ECS in Rust, and the C and C++ libraries flecs and EnTT, store each component type in tightly packed arrays, often grouped by **archetype** (the exact set of component types an entity has), so that a system walks memory in a straight line. Modern processors are much faster at reading memory in order than at chasing pointers, because each cache line they fetch from main memory then holds the next several components too. This style of programming, organising code around how data flows through the processor, is called **data-oriented design**. *How Computers Work: A Practical Guide Through C*, in the General programming group, explains caches and why this matters.

Two honest caveats. First, in Python none of this layout magic is available; the value of ECS in Python is clarity and flexibility, not speed. Second, ECS is not the only good architecture. Godot deliberately uses a tree of nodes instead, and its developers have written about why; Unity supports both styles. For a small game, plain component-based game objects are often the simplest thing that works. Choose ECS when you have many objects of many mixed kinds and want designers to compose them freely.

### Common mistakes

- **Deep inheritance trees** that force every new idea into a new subclass.
- **Destroying or creating entities while iterating** over them. Defer both.
- **Systems calling systems,** which recreates the coupling ECS was meant to remove.
- **Components with behaviour** in a pure ECS, or with references to other entities' components rather than to entity IDs (the referenced entity may be destroyed; store its ID and check it still exists).
- **Choosing ECS for performance in a language that cannot benefit,** then fighting the extra indirection.

### Summary

- Prefer composition over inheritance for game objects.
- Component-based game objects attach behaviour parts to a shared object.
- ECS separates identity (entities), data (components) and behaviour (systems).
- Defer destruction and spawning to a safe point in the frame.
- Systems communicate through components, event queues and shared resources.
- Pools reuse objects to avoid creation costs; fast ECS libraries pack data for the cache.

### Exercises

6.1 Using the component-based game objects in Section 6.2, write a `Bounce` component that reverses `Velocity.vx` when the object's x goes below 0 or above 200. Run a ball for a few seconds of simulated time and print its positions.

6.2 Add a `Hit` component and a `damage_system` to the ECS example. A `Hit(damage)` added to any entity with `Health` should reduce its points and then be removed. Show the crate being destroyed by a hit.

6.3 Write a `spawn_system` that, every 0.5 seconds of game time, creates a new entity with `Position`, `Velocity` and `Lifetime(1.0)`. Run two seconds of simulated time and print how many entities exist after each half second. Spawn through a queue so that no entity is created while a query is running.

6.4 The `Pool.release` method uses `self.items.index(item)`, which searches the list. Change the pool so that release takes constant time. (Hint: store each item's index on the item, or keep a dictionary.)

6.5 Write a test with an entity that has `Position` but no `Velocity`. Does the movement system see it? Then write a `frozen_report` system that lists entities with `Position` but without `Velocity`, by adding an `exclude` option to `query`.

## Chapter 7: State machines and game flow

A platformer character can stand, run, jump, fall, duck and slide. A game moves between a title screen, play, a pause menu and a game-over screen. A door is open, closed, opening or locked. Each of these is something that is always in exactly one of a small number of **states**, and changes state in response to **events**. The tool for this is the **finite state machine**, and it is the most useful structural idea in game programming after the loop itself.

### 7.1 The boolean trap

Here is how character code often starts:

```python
# not run: the "before" picture, shown only to explain the problem
if keys.jump and not is_jumping and not is_ducking:
    is_jumping = True
    vy = -JUMP_SPEED
if keys.down and not is_jumping:
    is_ducking = True
if is_ducking and keys.jump:
    is_sliding = True      # but is_ducking is still True... and what about is_jumping?
```

Every new ability adds a flag, and the number of flag combinations doubles each time. Most combinations are impossible (ducking in mid-air, sliding while jumping) but nothing in the code prevents them, so bugs appear exactly there. Nystrom's chapter on the State pattern opens with this same example.

A state machine replaces the flags with one variable that can only hold one value, and an explicit list of which changes are allowed.

### 7.2 Finite state machines

A **finite state machine** (FSM) has:

- a fixed set of **states**, exactly one of which is current;
- **transitions** between states, each triggered by an event or condition;
- optionally, **actions** that run when a state is entered, while it is active, or when it is left.

It is easiest to design on paper as a table. For the character:

| From | Event | To |
| --- | --- | --- |
| standing | jump pressed | jumping |
| standing | down held | ducking |
| ducking | down released | standing |
| ducking | jump pressed | sliding |
| jumping | vertical speed turns downward | falling |
| falling | landed | standing |
| sliding | slide timer ends | ducking |

Anything not in the table cannot happen. There is no way to be ducking in mid-air, because no transition leads there.

### 7.3 An enum and a `match`

The simplest implementation is an `Enum` for the states and one function that handles each event according to the current state. Python's `match` statement (Python 3.10 and later) reads like the table.

```python
from enum import Enum, auto


class S(Enum):
    STANDING = auto()
    DUCKING = auto()
    JUMPING = auto()
    FALLING = auto()
    SLIDING = auto()


def next_state(state, event):
    match state, event:
        case S.STANDING, "jump":
            return S.JUMPING
        case S.STANDING, "down":
            return S.DUCKING
        case S.DUCKING, "up":
            return S.STANDING
        case S.DUCKING, "jump":
            return S.SLIDING
        case S.JUMPING, "apex":
            return S.FALLING
        case S.FALLING, "land":
            return S.STANDING
        case S.SLIDING, "slide_done":
            return S.DUCKING
        case _:
            return state            # events that mean nothing in this state are ignored


state = S.STANDING
for event in ["down", "jump", "jump", "slide_done", "up", "jump", "down", "apex", "land"]:
    new = next_state(state, event)
    note = "" if new != state else "  (ignored)"
    print(f"{state.name:8} --{event:>10}--> {new.name}{note}")
    state = new
```

Output:

```text
STANDING --      down--> DUCKING
DUCKING  --      jump--> SLIDING
SLIDING  --      jump--> SLIDING  (ignored)
SLIDING  --slide_done--> DUCKING
DUCKING  --        up--> STANDING
STANDING --      jump--> JUMPING
JUMPING  --      down--> JUMPING  (ignored)
JUMPING  --      apex--> FALLING
FALLING  --      land--> STANDING
```

Notice the ignored events: pressing jump in the middle of a slide does nothing, and pressing down in mid-air does nothing. The machine enforces the rules instead of hoping every `if` remembered them.

### 7.4 States as objects

For a real character each state has its own behaviour as well as its own transitions: the running state applies ground friction, the jumping state applies a lower gravity while the button is held, the sliding state counts down a timer. Putting each state in its own class keeps that behaviour together. This is the **State pattern**. Each state has three hooks:

- `enter()`: runs once when the machine switches into the state (start an animation, play a sound, reset a timer).
- `update(dt)`: runs every step while the state is current, and may return the next state.
- `exit()`: runs once when leaving (stop a sound, restore a hitbox).

```python
# file: fsm.py
class State:
    name = "state"

    def enter(self, owner):
        pass

    def update(self, owner, dt):
        return None                 # stay in this state

    def exit(self, owner):
        pass


class StateMachine:
    def __init__(self, owner, initial):
        self.owner = owner
        self.current = initial
        self.current.enter(owner)

    def change(self, new_state):
        self.current.exit(self.owner)
        self.current = new_state
        self.current.enter(self.owner)

    def update(self, dt):
        nxt = self.current.update(self.owner, dt)
        if nxt is not None:
            self.change(nxt)
```

Now a door that opens over half a second when the player has the key, waits, and closes again:

```python
from fsm import State, StateMachine


class Closed(State):
    name = "closed"

    def update(self, door, dt):
        if door.player_near and door.player_has_key:
            return Opening()


class Opening(State):
    name = "opening"

    def enter(self, door):
        print("  play sound: creak")

    def update(self, door, dt):
        door.openness = min(1.0, door.openness + dt / 0.5)
        if door.openness >= 1.0:
            return Open()


class Open(State):
    name = "open"

    def enter(self, door):
        self.timer = 1.0

    def update(self, door, dt):
        self.timer -= dt
        if self.timer <= 0 and not door.player_near:
            return Closing()


class Closing(State):
    name = "closing"

    def update(self, door, dt):
        door.openness = max(0.0, door.openness - dt / 0.5)
        if door.openness <= 0.0:
            return Closed()

    def exit(self, door):
        print("  play sound: thud")


class Door:
    def __init__(self):
        self.openness = 0.0
        self.player_near = False
        self.player_has_key = True
        self.fsm = StateMachine(self, Closed())


door = Door()
dt = 0.25
for t in range(12):
    door.player_near = 1 <= t <= 5              # the player walks up, waits, walks away
    door.fsm.update(dt)
    print(f"t={t * dt:4.2f}s near={door.player_near!s:5} {door.fsm.current.name:8} "
          f"openness={door.openness:.2f}")
```

Output:

```text
t=0.00s near=False closed   openness=0.00
  play sound: creak
t=0.25s near=True  opening  openness=0.00
t=0.50s near=True  opening  openness=0.50
t=0.75s near=True  open     openness=1.00
t=1.00s near=True  open     openness=1.00
t=1.25s near=True  open     openness=1.00
t=1.50s near=False open     openness=1.00
t=1.75s near=False closing  openness=1.00
t=2.00s near=False closing  openness=0.50
  play sound: thud
t=2.25s near=False closed   openness=0.00
t=2.50s near=False closed   openness=0.00
t=2.75s near=False closed   openness=0.00
```

Every piece of door behaviour lives in one obvious place, the sound effects fire exactly once at the right moments, and a "locked" state is one more small class. Creating a new state object on every transition, as here, keeps each state's private data (like `Open.timer`) fresh. If allocation matters, keep one instance of each state and reset it in `enter`.

### 7.5 Game flow: screens as a state stack

The whole game is also a state machine: title, playing, paused, game over. But a pause menu is different from the other transitions. When you leave it, you want to return to *exactly* the game you paused, not a new one. A plain FSM forgets where it came from.

The answer is a **stack** of states, sometimes called a **pushdown automaton** or, in engines, a **scene stack**:

- **push** a state on top to enter it (open the pause menu); the state underneath is kept, frozen;
- **pop** it to return to the state underneath (close the menu);
- **switch** (pop, then push) to replace the top state (title to playing).

Usually only the top scene receives input and updates, but every scene can be drawn from the bottom up, so the pause menu can appear over a dimmed view of the frozen game.

```python
class Scene:
    def __init__(self, name):
        self.name = name

    def handle(self, event, stack):
        pass


class Title(Scene):
    def handle(self, event, stack):
        if event == "start":
            stack.switch(Playing("playing"))


class Playing(Scene):
    def __init__(self, name):
        super().__init__(name)
        self.score = 0

    def handle(self, event, stack):
        if event == "coin":
            self.score += 10
        elif event == "pause":
            stack.push(Paused("paused"))
        elif event == "die":
            stack.switch(GameOver("game over"))


class Paused(Scene):
    def handle(self, event, stack):
        if event == "pause":
            stack.pop()
        elif event == "quit":
            stack.clear_to(Title("title"))


class GameOver(Scene):
    def handle(self, event, stack):
        if event == "start":
            stack.switch(Title("title"))


class SceneStack:
    def __init__(self, first):
        self.scenes = [first]

    def push(self, scene):
        self.scenes.append(scene)

    def pop(self):
        self.scenes.pop()

    def switch(self, scene):
        self.scenes.pop()
        self.scenes.append(scene)

    def clear_to(self, scene):
        self.scenes = [scene]

    def handle(self, event):
        self.scenes[-1].handle(event, self)       # only the top scene gets input

    def describe(self):
        parts = []
        for s in self.scenes:
            parts.append(f"{s.name}(score={s.score})" if isinstance(s, Playing) else s.name)
        return " > ".join(parts)


stack = SceneStack(Title("title"))
for event in ["start", "coin", "coin", "pause", "coin", "pause", "coin", "pause", "quit"]:
    stack.handle(event)
    print(f"{event:6} -> {stack.describe()}")
```

Output:

```text
start  -> playing(score=0)
coin   -> playing(score=10)
coin   -> playing(score=20)
pause  -> playing(score=20) > paused
coin   -> playing(score=20) > paused
pause  -> playing(score=20)
coin   -> playing(score=30)
pause  -> playing(score=30) > paused
quit   -> title
```

Notice the coin collected while paused is ignored, because the paused scene is on top, and the score survives the pause. Unity's additive scene loading, Godot's `get_tree().paused` with per-node process modes, and the screen managers in many 2D frameworks are variations on this idea.

### 7.6 Hierarchical and concurrent states

Two refinements solve most of the remaining awkward cases.

**Hierarchical state machines** (statecharts, introduced by David Harel in 1987) let states contain sub-states. "On the ground" can contain standing, running and ducking; "in the air" can contain jumping and falling. A transition defined on the parent, such as "took damage → hurt", applies to all its children, so you write it once instead of five times.

**Concurrent (orthogonal) machines** run side by side. A character's movement state (running, jumping) and its weapon state (idle, reloading, firing) are independent; modelling them as one machine would need a state for every combination. Two small machines are simpler.

### 7.7 Where state machines appear

Once you look for them, they are everywhere:

- **Animation:** engines' animation controllers (Unity's Animator, Godot's `AnimationTree` state machine) are visual state machines whose states play clips and whose transitions blend between them.
- **AI:** guard behaviour (patrol, investigate, chase, search, return) is a classic FSM. The *Game AI* book covers FSM-based AI in depth, and explains when to move to **behaviour trees** or utility AI, which scale better for complex agents.
- **UI and menus:** which panel is open, which button has focus.
- **Networking:** connecting, logged in, in a match, disconnected.
- **Tutorials and quests:** each step is a state; each objective completion is a transition.

### Common mistakes

- **Flags instead of states,** allowing impossible combinations.
- **Transition logic scattered** across many functions instead of collected per state or in a table.
- **Changing state in the middle of an update** and then continuing to run the old state's code for the rest of the frame. Return the next state and let the machine switch.
- **Forgetting `exit` actions,** so a looping sound or a temporary hitbox outlives its state.
- **Plain FSM for pausing,** losing the game underneath. Use a stack.
- **One giant machine** for things that are really independent. Split it into concurrent machines.

### Summary

- A finite state machine has one current state and explicit, allowed transitions.
- Design it as a table first; anything not in the table cannot happen.
- Small machines fit an `Enum` and `match`; richer ones use state objects with `enter`, `update` and `exit`.
- Game screens form a stack: push to pause, pop to resume, switch to move on.
- Hierarchical states share transitions; concurrent machines model independent concerns.

### Exercises

7.1 Add a `RUNNING` state to the `match` example: `"move"` from standing goes to running, `"stop"` goes back, and running accepts `"jump"` and `"down"` like standing does. Run an event sequence that exercises every new transition.

7.2 Add a `Locked` state to the door. It ignores the player unless `player_has_key` is true, in which case it moves to `Closed` and prints "click". Start a door in `Locked` with no key, give the player the key halfway through the simulation, and show the door opening.

7.3 Write a `TransitionTable` class that takes a list of `(from, event, to)` tuples, checks that no `(from, event)` pair appears twice, and provides `next_state(state, event)`. Use it to rebuild the Section 7.3 machine from the table in Section 7.2.

7.4 Extend the scene stack with an `Options` scene that can be pushed from `Paused` and popped back to it. What does `describe()` print with all three open?

7.5 A boss has three phases, each a state, entered when its health drops below 66% and then 33%. Write the machine with state objects. Phase changes must happen exactly once, even if one hit takes the boss from 70% to 20%.

## Chapter 8: Collision detection in 2D and 3D

Did the bullet hit the enemy? Is the player standing on the floor? Can the guard see through that doorway? Is the mouse over the button? All of these are **collision detection** questions: do two shapes touch, and if so, where and by how much? This chapter builds the standard tests from simple to general, then shows how games avoid testing every object against every other. Chapter 9 covers what to do once a collision is found.

### 8.1 Two problems: detection and response

Collision handling splits into two separate jobs:

- **Detection** answers "do these overlap, and how?". It is pure geometry and returns facts: yes or no, the point of contact, the direction to push them apart (the **contact normal**), and how far (the **penetration depth**).
- **Response** decides what happens: stop, slide, bounce, take damage, pick up the coin. That is physics and game rules, and it is Chapter 9.

Keeping them separate lets the same detection code serve physics, triggers (an invisible box that starts a cutscene), line-of-sight checks and mouse picking.

Detection itself has two phases. The **narrow phase** tests one pair of shapes exactly. The **broad phase** cheaply rules out pairs that cannot possibly touch, so the narrow phase runs only on likely candidates. Section 8.8 covers the broad phase; everything before it is narrow phase.

### 8.2 Choosing shapes

Game objects are rarely tested against their exact drawn outline. Instead each has one or more simple **collision shapes** (also called colliders or bounding volumes):

| Shape | 2D / 3D | Strengths | Weaknesses |
| --- | --- | --- | --- |
| Axis-aligned bounding box (**AABB**) | rectangle / box, edges parallel to the axes | fastest test; perfect for tiles and walls | cannot rotate; poor fit for round or diagonal things |
| **Circle** / **sphere** | centre and radius | very fast; rotation does not matter | poor fit for long or flat things |
| **Capsule** | a segment with a radius | smooth for characters: slides over steps and corners | slightly more maths |
| Oriented box (**OBB**) / convex **polygon** | any rotation | tight fit for crates, cars, ramps | needs the separating axis test |
| Triangle **mesh** | 3D | exact level geometry | expensive; usually static only |

Most character controllers in 3D engines use a capsule. Most 2D platformers use AABBs. Use the simplest shape that makes the game feel right: players forgive a hitbox that is a little smaller than the sprite far more readily than one that is larger.

### 8.3 Axis-aligned boxes

Two AABBs overlap exactly when their ranges overlap on **both** axes. On one axis, the ranges [a_min, a_max] and [b_min, b_max] overlap when a_min < b_max and b_min < a_max. That is the whole test.

The overlap amounts on each axis also give the cheapest way out: push along the axis with the smaller overlap. pygame's `Rect` class has this test built in as `colliderect`, plus `collidepoint`, `collidelist` and friends. Note that pygame rects use integer coordinates, so keep positions as floats in your own variables and copy them into rects for testing.

```python
# file: collide.py
"""Narrow-phase collision tests on plain tuples."""
import math


# ---------- axis-aligned boxes: (x, y, w, h) with (x, y) the top-left corner ----------
def aabb_overlap(a, b):
    ax, ay, aw, ah = a
    bx, by, bw, bh = b
    return ax < bx + bw and bx < ax + aw and ay < by + bh and by < ay + ah


def aabb_push(a, b):
    """Smallest (dx, dy) to move box a so it no longer overlaps box b, or None."""
    if not aabb_overlap(a, b):
        return None
    ax, ay, aw, ah = a
    bx, by, bw, bh = b
    left = (ax + aw) - bx          # how far a sticks into b from the left
    right = (bx + bw) - ax         # ...from the right
    up = (ay + ah) - by
    down = (by + bh) - ay
    dx = -left if left < right else right
    dy = -up if up < down else down
    return (dx, 0.0) if abs(dx) < abs(dy) else (0.0, dy)


# ---------- circles: (cx, cy, r) ----------
def circle_overlap(a, b):
    (ax, ay, ar), (bx, by, br) = a, b
    return (ax - bx) ** 2 + (ay - by) ** 2 < (ar + br) ** 2


def circle_aabb(c, box):
    """Contact normal (pointing from box to circle) and depth, or None."""
    cx, cy, r = c
    x, y, w, h = box
    px = min(max(cx, x), x + w)            # closest point on the box to the centre
    py = min(max(cy, y), y + h)
    dx, dy = cx - px, cy - py
    d2 = dx * dx + dy * dy
    if d2 >= r * r:
        return None
    if d2 == 0:                            # centre inside the box: push out the short way
        push = aabb_push((cx - r, cy - r, 2 * r, 2 * r), box)
        n = math.hypot(*push)
        return (push[0] / n, push[1] / n), n
    d = math.sqrt(d2)
    return (dx / d, dy / d), r - d


# ---------- convex polygons: list of (x, y) corners, either winding ----------
def _project(poly, ax, ay):
    dots = [px * ax + py * ay for px, py in poly]
    return min(dots), max(dots)


def sat(poly_a, poly_b):
    """Separating axis test. Returns (normal, depth) to push a out of b, or None."""
    best_depth, best_axis = math.inf, None
    for poly in (poly_a, poly_b):
        for i in range(len(poly)):
            x1, y1 = poly[i]
            x2, y2 = poly[(i + 1) % len(poly)]
            ax, ay = -(y2 - y1), x2 - x1          # edge normal
            n = math.hypot(ax, ay)
            ax, ay = ax / n, ay / n
            a_min, a_max = _project(poly_a, ax, ay)
            b_min, b_max = _project(poly_b, ax, ay)
            overlap = min(a_max, b_max) - max(a_min, b_min)
            if overlap <= 0:
                return None                       # found a separating axis: no collision
            if overlap < best_depth:
                best_depth, best_axis = overlap, (ax, ay)
    # make the normal point from b towards a
    ca = [sum(c) / len(poly_a) for c in zip(*poly_a)]
    cb = [sum(c) / len(poly_b) for c in zip(*poly_b)]
    if (ca[0] - cb[0]) * best_axis[0] + (ca[1] - cb[1]) * best_axis[1] < 0:
        best_axis = (-best_axis[0], -best_axis[1])
    return best_axis, best_depth


# ---------- rays: origin (ox, oy), direction (dx, dy) ----------
def ray_aabb(ox, oy, dx, dy, box):
    """Distance t along the ray to the first hit, or None (slab method)."""
    x, y, w, h = box
    t_near, t_far = -math.inf, math.inf
    for o, d, lo, hi in ((ox, dx, x, x + w), (oy, dy, y, y + h)):
        if d == 0:
            if not lo <= o <= hi:
                return None
            continue
        t1, t2 = (lo - o) / d, (hi - o) / d
        t_near, t_far = max(t_near, min(t1, t2)), min(t_far, max(t1, t2))
    if t_near > t_far or t_far < 0:
        return None
    return max(t_near, 0.0)


def ray_circle(ox, oy, dx, dy, circle):
    """Distance along a ray with unit direction to the first hit, or None."""
    cx, cy, r = circle
    fx, fy = ox - cx, oy - cy
    b = fx * dx + fy * dy
    c = fx * fx + fy * fy - r * r
    disc = b * b - c
    if disc < 0:
        return None
    t = -b - math.sqrt(disc)
    if t < 0:
        t = -b + math.sqrt(disc)                  # origin inside the circle
    return t if t >= 0 else None
```

```python
from collide import aabb_overlap, aabb_push

player = (100, 100, 32, 48)
wall = (125, 80, 50, 100)
floor = (0, 145, 400, 40)

print("player vs wall :", aabb_overlap(player, wall), "push", aabb_push(player, wall))
print("player vs floor:", aabb_overlap(player, floor), "push", aabb_push(player, floor))
print("touching edges :", aabb_overlap((0, 0, 10, 10), (10, 0, 10, 10)))
```

Output:

```text
player vs wall : True push (-7, 0.0)
player vs floor: True push (0.0, -3)
touching edges : False
```

The player overlaps the wall by 7 pixels horizontally and the floor by 3 pixels vertically, and in each case the push takes the shortest way out. Boxes that only share an edge do not count as overlapping, because of the strict `<`; decide deliberately whether touching counts in your game, and be consistent.

### 8.4 Circles

Two circles overlap when the distance between their centres is less than the sum of their radii. Compare squared values to avoid the square root, as in Section 3.4.

A circle against a box is the most useful mixed test, for balls, round characters and bullets against tile walls. The trick is to find the **closest point** on the box to the circle's centre by clamping the centre's coordinates into the box. If that point is closer than the radius, they overlap, and the direction from the closest point to the centre is the contact normal.

```python
from collide import circle_aabb, circle_overlap

print("coins touching:", circle_overlap((0, 0, 10), (15, 0, 6)))
box = (100, 100, 80, 40)
for name, ball in [("above", (130, 92, 10)), ("corner", (186, 96, 10)), ("clear", (130, 80, 10))]:
    hit = circle_aabb(ball, box)
    if hit:
        (nx, ny), depth = hit
        print(f"{name:6}: normal ({nx:.2f}, {ny:.2f}), depth {depth:.2f}")
    else:
        print(f"{name:6}: no contact")
```

Output:

```text
coins touching: True
above : normal (0.00, -1.00), depth 2.00
corner: normal (0.83, -0.55), depth 2.79
clear : no contact
```

The ball above the box gets a normal straight up, (0, −1) in screen coordinates. The ball near the corner gets a diagonal normal, so it will bounce off the corner realistically, which an AABB-versus-AABB test could never do.

### 8.5 The separating axis theorem

For rotated boxes and other **convex** polygons (shapes with no dents), the standard test is the **separating axis theorem** (SAT): two convex shapes do *not* overlap if and only if there is some line onto which their projections (their "shadows") do not overlap. For polygons, the only lines worth checking are the normals of their edges. So:

1. For every edge of both polygons, take the edge's normal as an axis.
2. Project both polygons onto it, using the dot product from Section 3.5, to get two intervals.
3. If any pair of intervals does not overlap, the shapes are separate. Stop.
4. If every axis overlaps, the shapes collide. The axis with the *smallest* overlap is the contact normal, and that overlap is the penetration depth: together, the **minimum translation vector** (MTV).

```python
import math

from collide import sat


def box(cx, cy, w, h, degrees):
    a = math.radians(degrees)
    c, s = math.cos(a), math.sin(a)
    corners = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
    return [(cx + x * c - y * s, cy + x * s + y * c) for x, y in corners]


crate = box(0, 0, 40, 40, 0)
for label, other in [("rotated, overlapping", box(45, 0, 40, 40, 45)),
                     ("rotated, apart", box(60, 0, 40, 40, 45)),
                     ("aligned, overlapping", box(35, 10, 40, 40, 0))]:
    result = sat(other, crate)
    if result:
        (nx, ny), depth = result
        nx, ny = round(nx, 2) + 0.0, round(ny, 2) + 0.0      # + 0.0 turns -0.0 into 0.0
        print(f"{label:21}: push ({nx:.2f}, {ny:.2f}) by {depth:.2f}")
    else:
        print(f"{label:21}: separate")
```

Output:

```text
rotated, overlapping : push (1.00, 0.00) by 3.28
rotated, apart       : separate
aligned, overlapping : push (1.00, 0.00) by 5.00
```

A box rotated 45° and centred 45 pixels away reaches its corner 45 − 20√2 ≈ 16.7 pixels from the centre of the crate, which is inside the crate's half-width of 20, so they overlap by about 3.3 pixels. SAT works in 3D too, with more axes: the face normals of both shapes plus the cross products of every pair of edges. For curved convex shapes in 3D, engines use the **GJK** algorithm (Gilbert, Johnson and Keerthi, 1988), usually with **EPA** to find the penetration depth; Christer Ericson's *Real-Time Collision Detection* covers both.

### 8.6 Rays

A **ray** is a starting point and a direction. **Ray casting** asks "travelling along this ray, what do I hit first, and how far away?". Games ray cast constantly: hitscan weapons, line of sight, checking for ground under the feet, finding what the mouse points at in 3D, laser beams, and camera collision (Chapter 10).

The **slab method** finds where a ray enters and leaves an AABB by intersecting it with the pair of parallel lines (slabs) for each axis, then taking the latest entry and the earliest exit. If the latest entry comes after the earliest exit, the ray misses.

A ray against a circle solves a quadratic equation; the two roots are where the ray enters and leaves.

```python
import math

from collide import ray_aabb, ray_circle

eye = (0, 50)
wall = (100, 0, 20, 80)
guard = (200, 50, 15)

t_wall = ray_aabb(*eye, 1, 0, wall)
t_guard = ray_circle(*eye, 1, 0, guard)
print(f"looking right: wall at {t_wall}, guard at {t_guard}")
print("guard visible:", t_guard is not None and (t_wall is None or t_guard < t_wall))

a = math.radians(15)                                      # looking 15 degrees below horizontal
print("looking 15 degrees down hits wall at", round(ray_aabb(*eye, math.cos(a), math.sin(a), wall), 2))
a = math.radians(45)                                      # looking 45 degrees down
print("looking 45 degrees down hits wall at", ray_aabb(*eye, math.cos(a), math.sin(a), wall))
```

Output:

```text
looking right: wall at 100.0, guard at 185.0
guard visible: False
looking 15 degrees down hits wall at 103.53
looking 45 degrees down hits wall at None
```

The guard is behind the wall, so the line-of-sight check fails even though the guard is inside the view cone from Section 3.5. Tilted 15° downwards the ray still strikes the wall's left face, a little further away; tilted 45° it passes underneath the wall's bottom edge, and `ray_aabb` returns `None`. Combining a cone test with a ray cast against walls is the standard way to give enemies sight.

### 8.7 Moving objects and tunnelling

Every test above is **discrete**: it looks at where objects are at one instant. If a bullet moves 50 pixels per step and a wall is 10 pixels thick, the bullet can be in front of the wall on one step and behind it on the next, never overlapping it. That is **tunnelling**, mentioned in Chapter 2.

There are four fixes, in increasing cost:

1. **Smaller steps:** a higher physics rate, or splitting fast objects' movement into several sub-steps.
2. **Thicker walls and slower objects:** a design fix, and often the right one.
3. **Ray cast the movement:** for small fast things like bullets, cast a ray from the old position to the new one and take the first hit. This is cheap and exact.
4. **Swept (continuous) collision:** compute the exact time of first contact during the step for the moving shape. A moving circle against a static box is the same as a ray against the box grown by the radius. Physics engines offer this as **continuous collision detection** (CCD), usually as a per-object option because it costs more.

### 8.8 The broad phase

Testing every object against every other takes n(n − 1)/2 tests: 4950 for 100 objects, nearly 500,000 for 1000. The broad phase cuts that down by sorting objects into space so that only near neighbours are compared.

A **uniform grid** (or **spatial hash**) is the simplest and often the best for 2D games: divide the world into square cells, record which cells each object touches, and test only objects that share a cell.

```python
import random
from collections import defaultdict
from itertools import combinations

from collide import circle_overlap


def brute_force(circles):
    tests, hits = 0, set()
    for i, j in combinations(range(len(circles)), 2):
        tests += 1
        if circle_overlap(circles[i], circles[j]):
            hits.add((i, j))
    return tests, hits


def spatial_hash(circles, cell=40):
    grid = defaultdict(list)
    for i, (x, y, r) in enumerate(circles):
        for gx in range(int((x - r) // cell), int((x + r) // cell) + 1):
            for gy in range(int((y - r) // cell), int((y + r) // cell) + 1):
                grid[gx, gy].append(i)
    tested, hits = set(), set()
    for members in grid.values():
        for i, j in combinations(members, 2):
            pair = (min(i, j), max(i, j))
            if pair in tested:                 # objects in several cells: test each pair once
                continue
            tested.add(pair)
            if circle_overlap(circles[i], circles[j]):
                hits.add(pair)
    return len(tested), hits


rng = random.Random(42)
circles = [(rng.uniform(0, 1600), rng.uniform(0, 900), rng.uniform(5, 15)) for _ in range(500)]
bf_tests, bf_hits = brute_force(circles)
sh_tests, sh_hits = spatial_hash(circles)
print(f"brute force : {bf_tests:6} tests, {len(bf_hits)} overlapping pairs")
print(f"spatial hash: {sh_tests:6} tests, {len(sh_hits)} overlapping pairs")
print("same answer :", bf_hits == sh_hits)
```

Output:

```text
brute force : 124750 tests, 104 overlapping pairs
spatial hash:    579 tests, 104 overlapping pairs
same answer : True
```

Same answer, with a tiny fraction of the narrow-phase tests. Pick the cell size around the size of a typical object; cells much smaller than objects make each object fill many cells, and cells much larger put too many objects in each.

Other broad-phase structures suit other worlds:

- **Quadtrees** (2D) and **octrees** (3D) subdivide space more finely where objects cluster, which suits worlds with very uneven density.
- **Sort and sweep** (also called sweep and prune) sorts objects by their minimum x and only compares objects whose x ranges overlap. Because objects move only a little each frame, the sort is nearly done already and stays cheap.
- **Bounding volume hierarchies** (BVH) wrap groups of objects in larger boxes, recursively. Box2D's dynamic tree and most 3D engines use a BVH.

### 8.9 Layers, masks and triggers

Not every pair should be tested at all. Bullets should not hit the player who fired them; enemies need not collide with each other; pickups only care about the player. Engines handle this with **collision layers** and **masks**: each object is on one or more layers and has a mask of layers it reacts to, stored as bits in an integer. A pair is tested only if each object's mask includes the other's layer, a check of one bitwise AND per object. Unity, Godot and Box2D all work this way, under slightly different names.

A **trigger** (Godot calls it an `Area`; Box2D, a sensor) is a shape that detects overlaps but is never pushed. Doors that open when approached, checkpoints, damage zones and coin pickups are all triggers.

### 8.10 Collision in 3D engines

The ideas carry straight over to 3D: spheres, AABBs, capsules, oriented boxes, rays and SAT all work with an extra coordinate, and broad phases become octrees or BVHs. What changes is scale and difficulty: triangle meshes, many more contact cases, and the cost of getting robust results with floating point. That is why nearly every 3D game uses a physics library rather than hand-written collision: NVIDIA PhysX (used by Unity for 3D), Havok, Jolt Physics (used by *Horizon Forbidden West* and available in Godot), Bullet, and Unreal's own Chaos. Box2D is the dominant 2D library and underlies Unity's 2D physics. Knowing what they do inside, which is this chapter, is what lets you configure them, pick the right shapes and debug them when objects fall through the floor.

### Common mistakes

- **Testing exact sprite outlines** instead of simple shapes, and paying for it in speed and odd snagging.
- **Hitboxes bigger than the art,** which feels unfair. Make them slightly smaller.
- **Forgetting the touching case,** so objects resting exactly on a floor flicker between colliding and not.
- **Integer rectangles for float positions,** so slow objects never move or collide inconsistently. Keep positions as floats.
- **Testing every pair,** which is fine for 50 objects and fatal for 2000.
- **Ignoring tunnelling** for fast objects.
- **Separating detection from response poorly,** so collision code also decides damage, sounds and scoring.

### Summary

- Split collision into detection (geometry) and response (physics and rules), and detection into broad and narrow phases.
- AABBs overlap when their ranges overlap on both axes; circles when centre distance is below the radius sum.
- Clamp to find the closest point for circle-versus-box; SAT handles convex polygons and gives the minimum translation vector.
- Ray casts answer "what is first along this line?" and fix tunnelling for bullets.
- Spatial hashes, trees and sort-and-sweep keep the number of tests near linear.
- Layers, masks and triggers decide which pairs matter; 3D games use physics libraries built on these ideas.

### Exercises

8.1 Write `point_in_aabb(px, py, box)` and `point_in_circle(px, py, circle)`. Use them to report which of three buttons, given as rectangles, a mouse click at (210, 95) lands on.

8.2 Write `point_in_triangle(p, a, b, c)` using the sign of the 2D cross product (Section 3.6): the point is inside if it is on the same side of all three edges. Test a point inside, outside and exactly on an edge.

8.3 A bullet moves from (0, 50) to (300, 50) in one step. Using `ray_aabb` with a direction that is *not* normalised, (300, 0), show that the returned t is between 0 and 1 exactly when the wall `(100, 0, 20, 80)` is hit during the step. What is the hit point?

8.4 Change `spatial_hash` to use cells of 10, 40 and 200 pixels, and print the number of tests for each. Explain the pattern.

8.5 Represent layers as bits: `PLAYER = 1`, `ENEMY = 2`, `BULLET = 4`, `PICKUP = 8`. Give each object a `layer` and a `mask`, and write `should_test(a, b)`. Show that a player bullet hits enemies but not the player or pickups.

## Chapter 9: Collision response and basic physics

Chapter 8 told you that two things overlap, in which direction and by how much. This chapter decides what happens next. It covers the basic physics of moving bodies, the two halves of a physical collision response (separating the objects and changing their velocities), and the very different, deliberately unrealistic movement code that most platformers and top-down games use for their characters.

### 9.1 Bodies, forces and integration

A physics **body** has, at minimum, a position, a velocity and a mass. Each step:

1. Add up the **forces** on it: gravity, thrust, drag, springs.
2. Turn force into **acceleration** with Newton's second law, a = F / m.
3. **Integrate**: change the velocity by the acceleration and the position by the velocity.

Section 2.3 showed that the order inside step 3 matters. **Semi-implicit Euler**, velocity first and then position with the new velocity, is stable for games, cheap, and what Box2D and most game engines use:

```text
velocity += acceleration * dt
position += velocity * dt
```

It is convenient to store **inverse mass** (1 / m) rather than mass. Multiplying by it is cheaper than dividing, and a static, immovable object simply has inverse mass 0: every formula below then leaves it untouched without special cases.

Two simple forces cover most needs:

- **Gravity** is constant acceleration, so it is applied directly to velocity regardless of mass: `vy += g * dt`.
- **Drag** or **damping** slows things down. Realistic air drag grows with the square of speed, but games usually use linear damping, multiplying velocity by a factor slightly under 1 each step. Like the lerp in Section 3.8, that factor depends on the step size; with a fixed timestep (Chapter 2) it does not matter, otherwise use `velocity *= exp(-damping * dt)`.

### 9.2 Step one of a response: separate the objects

When two bodies overlap, the first job is to move them apart along the contact normal by the penetration depth. If both can move, share the correction in proportion to their inverse masses, so a heavy crate barely moves and a light ball moves almost all the way:

```text
total = inv_mass_a + inv_mass_b
a.position += normal * depth * (inv_mass_a / total)
b.position -= normal * depth * (inv_mass_b / total)
```

(Here the normal points from b towards a, as in Chapter 8.) Correcting the full depth at once can make resting stacks jitter, so physics engines usually correct only a fraction, often around 20 to 80 per cent, per step, and allow a small **slop** (a millimetre or a pixel or so) of overlap without correcting. This technique is sometimes called **Baumgarte stabilisation**, after Joachim Baumgarte's 1972 method for keeping simulated mechanical systems on their constraints.

### 9.3 Step two: change the velocities with an impulse

Separating the objects is not enough: if they are still moving towards each other, they will overlap again next step. The second job is to change their velocities. Real collisions apply a huge force for a tiny time; games model that as an **impulse**, an instant change in momentum.

The quantity that matters is the **relative velocity along the normal**:

```text
v_rel = (velocity_a - velocity_b) · normal
```

If v_rel is positive, the bodies are already separating, so do nothing. Otherwise apply an impulse of size

```text
j = -(1 + e) * v_rel / (inv_mass_a + inv_mass_b)
velocity_a += normal * j * inv_mass_a
velocity_b -= normal * j * inv_mass_b
```

where **e** is the **coefficient of restitution**: 0 for a perfectly dead collision (clay), 1 for a perfectly bouncy one, and something like 0.5 to 0.8 for a rubber ball. This formula conserves momentum, and with e = 1 it also conserves kinetic energy.

```python
# file: impulse.py
def resolve(a, b, nx, ny, depth, restitution=1.0, correction=0.8):
    """a and b are dicts with x, y, vx, vy, inv_mass. Normal (nx, ny) points from b to a."""
    total = a["inv_mass"] + b["inv_mass"]
    if total == 0:
        return                                            # two immovable objects
    # 1. positional correction
    share = depth * correction / total
    a["x"] += nx * share * a["inv_mass"]
    a["y"] += ny * share * a["inv_mass"]
    b["x"] -= nx * share * b["inv_mass"]
    b["y"] -= ny * share * b["inv_mass"]
    # 2. impulse along the normal
    v_rel = (a["vx"] - b["vx"]) * nx + (a["vy"] - b["vy"]) * ny
    if v_rel > 0:
        return                                            # already separating
    j = -(1 + restitution) * v_rel / total
    a["vx"] += nx * j * a["inv_mass"]
    a["vy"] += ny * j * a["inv_mass"]
    b["vx"] -= nx * j * b["inv_mass"]
    b["vy"] -= ny * j * b["inv_mass"]


def body(x, vx, mass):
    return {"x": x, "y": 0.0, "vx": vx, "vy": 0.0, "inv_mass": 0.0 if mass is None else 1 / mass}


def momentum(*bodies):
    return sum(b["vx"] / b["inv_mass"] for b in bodies if b["inv_mass"])
```

```python
from impulse import body, momentum, resolve

cases = [
    ("equal masses, e=1", 1, 1, 1.0),
    ("equal masses, e=0", 1, 1, 0.0),
    ("light hits heavy, e=1", 1, 4, 1.0),
]
for label, ma, mb, e in cases:
    a = body(0.0, 5.0, ma)        # moving right
    b = body(1.9, 0.0, mb)        # at rest, slightly overlapping
    before = momentum(a, b)
    resolve(b, a, 1.0, 0.0, 0.1, restitution=e)   # normal from a to b: +x
    print(f"{label:22}: a.vx={a['vx']:+.2f} b.vx={b['vx']:+.2f} "
          f"momentum {before:.2f} -> {momentum(a, b):.2f}")

ball = body(0.0, -6.0, 1)
wall = body(-1.0, 0.0, None)                           # immovable: mass None
resolve(ball, wall, 1.0, 0.0, 0.05, restitution=0.5)
print(f"ball off a wall, e=0.5: vx={ball['vx']:+.2f}, wall vx={wall['vx']:+.2f}")
```

Output:

```text
equal masses, e=1     : a.vx=+0.00 b.vx=+5.00 momentum 5.00 -> 5.00
equal masses, e=0     : a.vx=+2.50 b.vx=+2.50 momentum 5.00 -> 5.00
light hits heavy, e=1 : a.vx=-3.00 b.vx=+2.00 momentum 5.00 -> 5.00
ball off a wall, e=0.5: vx=+3.00, wall vx=+0.00
```

The results match what you would see on a billiard table. Equal masses with e = 1 swap velocities: the moving ball stops dead and the other leaves at full speed. With e = 0 they move off together at half speed. A light ball bounces back off a heavy one. Momentum is the same before and after in every case, and the immovable wall takes no velocity at all, because its inverse mass is 0.

### 9.4 Friction

Restitution handles the part of the velocity along the normal. **Friction** handles the part along the surface, the **tangent**. A simple model, close to what physics engines use:

1. Find the tangent component of the relative velocity: subtract the normal part from it.
2. Apply an impulse against it, with size limited to μ times the normal impulse j, where μ (mu) is the **coefficient of friction**: 0 for ice, around 0.5 for rubber on wood, near 1 for very grippy surfaces.

This is **Coulomb friction**: friction can stop sliding but can never push harder than μ times how hard the surfaces are pressed together. Exercise 9.3 asks you to add it to `resolve`.

### 9.5 Many bodies at once

With many objects touching (a stack of crates, a pile of balls), resolving each contact once is not enough: pushing one pair apart pushes another pair together. Physics engines loop over all contacts several times per step, each pass refining the impulses, until they converge. Erin Catto, the author of Box2D, calls this approach **sequential impulses**, and his GDC presentations are the standard introduction. Engines add many refinements on top: warm starting from the previous step's impulses, **sleeping** bodies that have stopped moving so they cost nothing, joints and motors, and continuous collision for fast objects.

That is the point to stop writing your own physics. A small rigid-body engine for circles and boxes is a rewarding weekend project, and the *Real-Time Collision Detection* and Box2D references in Appendix C show how. For a real game, use a physics library and spend your time on the game: in Python, pymunk (a wrapper around the Chipmunk2D engine) works well with pygame; Box2D sits inside many 2D engines; and Unity's and Godot's built-in physics, Jolt and PhysX cover 3D.

### 9.6 Character movement is not physics

Here is a surprise for many new game programmers: the player character in most platformers and top-down games is **not** a physics body. Realistic physics feels terrible to control. A real person cannot change direction in mid-air, accelerates slowly and slides on slopes. Players expect instant response, precise jumps, and to stop exactly where they let go.

So character controllers are usually **kinematic**: the game sets the velocity directly from input and game rules, moves the character, and then resolves collisions against the level by simply stopping or sliding, with no impulses or bounces. Engines name the three kinds of body:

| Kind | Moved by | Examples | Unity / Godot |
| --- | --- | --- | --- |
| **Static** | nothing; never moves | floors, walls | collider without a Rigidbody / `StaticBody2D`, `StaticBody3D` |
| **Kinematic** | your code | player characters, moving platforms | kinematic Rigidbody or CharacterController / `CharacterBody2D` with `move_and_slide()` |
| **Dynamic** | the physics engine | crates, barrels, ragdolls, balls | Rigidbody / `RigidBody2D`, `RigidBody3D` |

### 9.7 Moving and colliding one axis at a time

The classic way to move a box-shaped character through a tile map is to move along one axis, resolve collisions on that axis, then do the same for the other axis. Moving on both at once and resolving afterwards gets corners wrong: you cannot tell whether a diagonal overlap with a block means you hit its side or its top. Splitting the axes makes the answer obvious.

```python
TILE = 16
LEVEL = [
    "..........",
    "..........",
    "......#...",
    "......#...",
    "##########",
]


def solid_tiles_near(x, y, w, h):
    for row in range(int(y // TILE), int((y + h) // TILE) + 1):
        for col in range(int(x // TILE), int((x + w) // TILE) + 1):
            if 0 <= row < len(LEVEL) and 0 <= col < len(LEVEL[0]) and LEVEL[row][col] == "#":
                yield (col * TILE, row * TILE, TILE, TILE)


def overlaps(x, y, w, h, t):
    tx, ty, tw, th = t
    return x < tx + tw and tx < x + w and y < ty + th and ty < y + h


class Player:
    W, H = 12, 14

    def __init__(self, x, y):
        self.x, self.y, self.vx, self.vy = x, y, 0.0, 0.0
        self.on_ground = False

    def move(self, dt):
        # Horizontal
        self.x += self.vx * dt
        for t in solid_tiles_near(self.x, self.y, self.W, self.H):
            if overlaps(self.x, self.y, self.W, self.H, t):
                if self.vx > 0:
                    self.x = t[0] - self.W           # hit a wall on the right
                elif self.vx < 0:
                    self.x = t[0] + t[2]             # hit a wall on the left
                self.vx = 0.0
        # Vertical
        self.y += self.vy * dt
        self.on_ground = False
        for t in solid_tiles_near(self.x, self.y, self.W, self.H):
            if overlaps(self.x, self.y, self.W, self.H, t):
                if self.vy > 0:
                    self.y = t[1] - self.H           # landed
                    self.on_ground = True
                elif self.vy < 0:
                    self.y = t[1] + t[3]             # bumped head
                self.vy = 0.0


GRAVITY, STEP = 900.0, 1 / 60
p = Player(20, 10)
for step in range(60):
    p.vx = 120.0                                     # holding right
    p.vy += GRAVITY * STEP
    p.move(STEP)
    if step % 10 == 9:
        print(f"step {step + 1:2}: x={p.x:6.2f} y={p.y:6.2f} on_ground={p.on_ground}")
```

Output:

```text
step 10: x= 40.00 y= 23.75 on_ground=False
step 20: x= 60.00 y= 50.00 on_ground=True
step 30: x= 80.00 y= 50.00 on_ground=True
step 40: x= 84.00 y= 50.00 on_ground=True
step 50: x= 84.00 y= 50.00 on_ground=True
step 60: x= 84.00 y= 50.00 on_ground=True
```

The player falls, lands on the floor (y = 64 − 14 = 50), walks right, and is stopped by the wall at x = 96, flush against it (96 − 12 = 84). Two details are worth noticing. Setting `on_ground` only when a downward move is stopped is the standard ground check, and it is what the coyote-time timer of Section 5.6 reads. And because gravity keeps pushing down every step, the player is resolved against the floor every step, which keeps `on_ground` reliable.

This simple version can still tunnel if the player moves more than a tile in one step. Clamp the maximum fall speed (most platformers do this for game-feel reasons anyway) or split large moves into tile-sized sub-steps.

### 9.8 Sliding along walls and slopes

For top-down games and 3D characters, the usual response to hitting a wall is to **slide**: keep the part of the velocity along the wall and remove the part into it. With the contact normal n:

```text
velocity = velocity - n * min(0, velocity · n)
```

The `min(0, ...)` means you only remove motion *into* the surface, never motion away from it. This one line is the heart of Godot's `move_and_slide()` and most character controllers. Engines repeat it a few times per step, because sliding along one wall can push you into another in a corner. Slopes are the same formula with a tilted normal, plus a rule about which slopes count as floor (Godot's `floor_max_angle`, Unity's `slopeLimit`).

### 9.9 A complete example: bouncing balls

This pygame program puts the pieces together: dynamic balls with gravity, wall bounces, ball-against-ball impulses and positional correction, all on a fixed timestep.

```python
# file: balls.py
import math
import random

import pygame

from impulse import resolve

W, H = 640, 360
STEP = 1 / 120
GRAVITY = 600.0
rng = random.Random(3)

balls = []
for _ in range(25):
    r = rng.uniform(8, 18)
    balls.append({"x": rng.uniform(r, W - r), "y": rng.uniform(r, H / 2), "r": r,
                  "vx": rng.uniform(-150, 150), "vy": 0.0, "inv_mass": 1 / (r * r)})


def physics_step():
    for b in balls:
        b["vy"] += GRAVITY * STEP
        b["x"] += b["vx"] * STEP
        b["y"] += b["vy"] * STEP
        if b["x"] < b["r"] or b["x"] > W - b["r"]:           # side walls
            b["x"] = min(max(b["x"], b["r"]), W - b["r"])
            b["vx"] *= -0.9
        if b["y"] > H - b["r"]:                              # floor
            b["y"] = H - b["r"]
            b["vy"] *= -0.7
    for i in range(len(balls)):                              # every pair: fine for 25 balls
        for j in range(i + 1, len(balls)):
            a, b = balls[i], balls[j]
            dx, dy = a["x"] - b["x"], a["y"] - b["y"]
            dist = math.hypot(dx, dy)
            if 0 < dist < a["r"] + b["r"]:
                resolve(a, b, dx / dist, dy / dist, a["r"] + b["r"] - dist, restitution=0.8)


pygame.init()
screen = pygame.display.set_mode((W, H))
clock = pygame.time.Clock()
accumulator = 0.0
running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
    accumulator += min(clock.tick(60) / 1000, 0.25)
    while accumulator >= STEP:
        physics_step()
        accumulator -= STEP
    screen.fill((18, 20, 28))
    for b in balls:
        pygame.draw.circle(screen, (240, 170, 80), (int(b["x"]), int(b["y"])), int(b["r"]))
    pygame.display.flip()
pygame.quit()
```

Mass here is proportional to area (r²), so big balls shove small ones aside. Exercise 9.5 asks you to replace the every-pair loop with the spatial hash from Chapter 8 and see how many balls you can add.

### Common mistakes

- **Only separating, never changing velocity,** so objects sink into each other every step.
- **Only changing velocity, never separating,** so resting objects slowly sink into floors.
- **Applying the impulse when bodies are already separating,** which glues them together.
- **Storing mass instead of inverse mass,** and then dividing by zero for static objects.
- **Using realistic physics for the player character,** and getting floaty, unresponsive controls.
- **Resolving both axes at once** in tile collisions, so characters snag on the seams between floor tiles.
- **Writing your own physics engine for a game** that needed an off-the-shelf one.

### Summary

- Bodies integrate forces into velocity and velocity into position with semi-implicit Euler.
- A collision response separates the bodies along the normal and applies an impulse that respects restitution and friction.
- Inverse mass makes static objects fall out of the formulas naturally.
- Stacks and piles need iterative solvers; use a physics library for those.
- Player characters are usually kinematic: move per axis against tiles, or slide along contact normals.

### Exercises

9.1 Using `resolve`, collide a ball of mass 2 moving at +3 with a ball of mass 1 moving at −3, with e = 1. Check by hand that momentum and kinetic energy (½ m v²) are both conserved.

9.2 A ball falls from rest, 100 pixels above the floor, with gravity 900 and restitution 0.6. Simulate it with a fixed step of 1/120 s and print the height of the first three bounces. What is the ratio between successive bounce heights, and why is it about e²?

9.3 Add Coulomb friction to `resolve`: after the normal impulse, compute the tangent direction and apply a friction impulse limited to `mu * j`. Show a box sliding along a static floor coming to rest faster with μ = 0.8 than with μ = 0.1.

9.4 Extend the tile `Player` with jumping: if `on_ground` and the jump input is pressed, set `vy = -250`. Work out the jump height from v² / (2g), then show in the simulation that the player can jump onto a ledge one tile high but not onto one three tiles high.

9.5 Replace the every-pair loop in `balls.py` with a spatial hash (Section 8.8). Time 300 physics steps with 25, 100 and 400 balls for both versions using `time.perf_counter`, and print the results.

## Chapter 10: Cameras

The camera decides what the player sees, and players feel it constantly even when they never think about it. A camera that lags too far behind makes a game feel sluggish; one that is locked rigidly to the player makes every small hop jerk the whole screen; one that shows too little ahead of a fast character makes the player crash into things they could not see. This chapter builds a 2D camera from the transforms of Chapter 4, adds the techniques that make cameras feel good, and then outlines how 3D cameras differ.

### 10.1 The camera is a transform

In a 2D game the camera is simply a position in the world (and optionally a zoom and a rotation). Drawing an object means converting its world position into screen pixels:

```text
screen = (world − camera_position) × zoom + screen_centre
```

That is the `world_to_screen` matrix of Section 4.6, written out. Going the other way, for mouse clicks, inverts it:

```text
world = (screen − screen_centre) / zoom + camera_position
```

This book keeps `camera_position` at the **centre** of the view, which makes following and zooming simple. Some libraries use the top-left corner instead; the difference is just the `screen_centre` term.

```python
# file: camera.py
import math


class Camera2D:
    def __init__(self, view_w, view_h, x=0.0, y=0.0, zoom=1.0):
        self.view_w, self.view_h = view_w, view_h
        self.x, self.y, self.zoom = x, y, zoom
        self.bounds = None                 # (left, top, right, bottom) of the level
        self.shake_x = self.shake_y = 0.0

    def world_to_screen(self, wx, wy):
        sx = (wx - self.x - self.shake_x) * self.zoom + self.view_w / 2
        sy = (wy - self.y - self.shake_y) * self.zoom + self.view_h / 2
        return sx, sy

    def screen_to_world(self, sx, sy):
        return ((sx - self.view_w / 2) / self.zoom + self.x,
                (sy - self.view_h / 2) / self.zoom + self.y)

    def visible_rect(self, margin=0.0):
        half_w = self.view_w / 2 / self.zoom + margin
        half_h = self.view_h / 2 / self.zoom + margin
        return (self.x - half_w, self.y - half_h, 2 * half_w, 2 * half_h)

    def clamp_to_bounds(self):
        if self.bounds is None:
            return
        left, top, right, bottom = self.bounds
        half_w = self.view_w / 2 / self.zoom
        half_h = self.view_h / 2 / self.zoom
        # if the level is smaller than the view, centre on it
        self.x = (left + right) / 2 if right - left < 2 * half_w else min(max(self.x, left + half_w), right - half_w)
        self.y = (top + bottom) / 2 if bottom - top < 2 * half_h else min(max(self.y, top + half_h), bottom - half_h)

    def follow(self, tx, ty, dt, dead_w=0.0, dead_h=0.0, rate=None):
        """Move towards a target, ignoring movement inside a dead zone."""
        goal_x, goal_y = self.x, self.y
        if tx < self.x - dead_w / 2:
            goal_x = tx + dead_w / 2
        elif tx > self.x + dead_w / 2:
            goal_x = tx - dead_w / 2
        if ty < self.y - dead_h / 2:
            goal_y = ty + dead_h / 2
        elif ty > self.y + dead_h / 2:
            goal_y = ty - dead_h / 2
        if rate is None:                    # snap
            self.x, self.y = goal_x, goal_y
        else:                               # frame-rate independent smoothing (Section 3.8)
            t = 1 - math.exp(-rate * dt)
            self.x += (goal_x - self.x) * t
            self.y += (goal_y - self.y) * t
        self.clamp_to_bounds()
```

### 10.2 Following the player

There are three common ways to follow, and most games blend them.

**Hard lock.** The camera is always exactly on the player. Simple and readable, but every small movement, including a jump or a recoil, moves the whole world on screen, which is tiring to watch.

**Dead zone (window).** The player can move freely inside a rectangle in the middle of the screen; the camera only moves when the player pushes against the rectangle's edge. Small hops and shuffles leave the camera still. Many platformers use a dead zone that is wide horizontally and narrow vertically, and some only move the camera vertically when the player lands on a new platform height (sometimes called platform snapping).

**Smoothing.** Instead of jumping to its goal, the camera moves a fraction of the way each frame, so it eases in and out. Use the exponential form from Section 3.8 so it feels the same at any frame rate.

```python
from camera import Camera2D

cam = Camera2D(320, 180, x=100, y=100)
dt = 1 / 60
player_x = 100.0
print("dead zone 80 px wide, smoothing rate 8 per second:")
for frame in range(1, 61):
    player_x += 200 * dt if frame <= 30 else 0.0     # run right for half a second, then stop
    cam.follow(player_x, 100, dt, dead_w=80, rate=8.0)
    if frame % 10 == 0:
        print(f"  frame {frame:2}: player {player_x:6.1f}  camera {cam.x:6.1f}  "
              f"player on screen at x={cam.world_to_screen(player_x, 100)[0]:5.1f}")
```

Output:

```text
dead zone 80 px wide, smoothing rate 8 per second:
  frame 10: player  133.3  camera  100.0  player on screen at x=193.3
  frame 20: player  166.7  camera  111.3  player on screen at x=215.3
  frame 30: player  200.0  camera  138.7  player on screen at x=221.3
  frame 40: player  200.0  camera  154.4  player on screen at x=205.6
  frame 50: player  200.0  camera  158.5  player on screen at x=201.5
  frame 60: player  200.0  camera  159.6  player on screen at x=200.4
```

At first the player moves inside the dead zone and the camera does not move at all. Once the player passes 40 pixels right of centre, the camera starts to follow, lagging a little because of smoothing. When the player stops, the camera eases to a halt with the player resting at the dead zone's right edge, 40 pixels right of the screen centre (x = 200 on a 320-pixel view).

### 10.3 Looking ahead

A player running right needs to see more of what is to the right. **Look-ahead** offsets the camera's target in the direction of movement: target = player position + velocity × some fraction of a second, or a fixed offset in the facing direction. Smooth the look-ahead itself, or turning round makes the camera lurch. The same idea in a twin-stick shooter shifts the camera towards the aiming direction or the mouse cursor.

Other refinements, from the same family: frame several important things at once (two players, or the player and a boss) by targeting their average position and zooming out to fit them; and let level designers place **camera zones** that change framing or lock the camera in specific rooms. Itay Keren's GDC talk "Scroll Back: The Theory and Practice of Cameras in Side-Scrollers" catalogues dozens of such techniques from shipped games.

### 10.4 Keeping inside the level

Players should not see past the edge of the world. After following, clamp the camera so its view rectangle stays within the level bounds. If the level is smaller than the view in some direction, centre the camera on it instead, as `clamp_to_bounds` does.

```python
from camera import Camera2D

cam = Camera2D(320, 180)
cam.bounds = (0, 0, 1000, 180)          # a long, one-screen-high level
for px in (20, 500, 990):
    cam.follow(px, 50, 1 / 60)          # snap (no dead zone, no smoothing)
    left, top, w, h = cam.visible_rect()
    print(f"player at {px:4}: camera centre ({cam.x:.0f}, {cam.y:.0f}), "
          f"view {left:.0f}..{left + w:.0f}")
```

Output:

```text
player at   20: camera centre (160, 90), view 0..320
player at  500: camera centre (500, 90), view 340..660
player at  990: camera centre (840, 90), view 680..1000
```

Near the left and right ends the camera stops moving and the player walks towards the screen edge, which is what players expect. The level is exactly one view high, so the camera's y stays fixed at its centre.

### 10.5 Zoom

Zoom scales world distances on screen. Zooming in by 2 shows half as much of the world in each direction. Two things go wrong easily. First, zoom about the right point: changing `zoom` with the camera position at the view's centre zooms about the centre; to zoom towards the mouse cursor (as strategy games do), record the world point under the cursor, change the zoom, then move the camera so that the same world point is under the cursor again. Second, pixel art scaled by non-integer amounts looks uneven, because some source pixels become two screen pixels wide and others three. For pixel art, render the game at its native low resolution to an off-screen surface and scale that surface up by a whole number.

### 10.6 Screen shake

A small, brief shake when something big happens (an explosion, a heavy landing, taking damage) is one of the cheapest ways to make a game feel powerful. Squirrel Eiserloh's GDC talk "Math for Game Programmers: Juicing Your Cameras With Math" popularised a clean approach:

1. Keep a **trauma** value between 0 and 1. Events add to it (a small hit +0.3, an explosion +0.6), capped at 1.
2. Trauma decays steadily over time.
3. The shake amount is trauma squared (or cubed), so small trauma barely shakes and large trauma shakes hard, and the falloff feels natural.
4. Offset the camera by the maximum offset × shake × a noise value between −1 and 1. Smooth noise (such as Perlin noise) looks better than pure random numbers, which jitter; a sum of sine waves is a cheap stand-in.

Apply the shake as a separate offset when drawing, never by moving the camera's real position, or the follow logic will fight it.

```python
import math

from camera import Camera2D


class Shake:
    def __init__(self, max_offset=12.0, decay=1.5):
        self.trauma, self.max_offset, self.decay, self.time = 0.0, max_offset, decay, 0.0

    def add(self, amount):
        self.trauma = min(1.0, self.trauma + amount)

    def update(self, cam, dt):
        self.time += dt
        self.trauma = max(0.0, self.trauma - self.decay * dt)
        if self.trauma == 0:
            cam.shake_x = cam.shake_y = 0.0
            return
        amount = self.trauma ** 2
        noise_x = math.sin(self.time * 37.0) * 0.6 + math.sin(self.time * 71.0 + 1.3) * 0.4
        noise_y = math.sin(self.time * 43.0 + 2.1) * 0.6 + math.sin(self.time * 89.0 + 0.4) * 0.4
        cam.shake_x = self.max_offset * amount * noise_x
        cam.shake_y = self.max_offset * amount * noise_y


cam = Camera2D(320, 180)
shake = Shake()
shake.add(0.8)                                   # an explosion
for window in range(6):
    start = shake.trauma
    biggest = 0.0
    for _ in range(10):                          # 10 frames = 1/6 of a second
        shake.update(cam, 1 / 60)
        biggest = max(biggest, abs(cam.shake_x), abs(cam.shake_y))
    print(f"from t={window / 6:4.2f}s: trauma {start:.2f}, largest offset {biggest:5.2f} px")
```

Output:

```text
from t=0.00s: trauma 0.80, largest offset  5.89 px
from t=0.17s: trauma 0.55, largest offset  2.45 px
from t=0.33s: trauma 0.30, largest offset  0.62 px
from t=0.50s: trauma 0.05, largest offset  0.00 px
from t=0.67s: trauma 0.00, largest offset  0.00 px
from t=0.83s: trauma 0.00, largest offset  0.00 px
```

Because the shake uses trauma squared, it dies away faster than the trauma itself: over the first third of a second trauma falls from 0.80 to 0.30, while the largest offset falls from about 6 pixels to under 1. Give players a setting to reduce or turn off screen shake. It causes discomfort for some people, and accessibility guidelines recommend the option.

### 10.7 Parallax and layers

Distant scenery should scroll more slowly than the foreground. **Parallax scrolling** draws each background layer with the camera position multiplied by a factor: 0 for a sky that never moves, 0.2 for far mountains, 0.5 for nearer hills, 1.0 for the play area, and more than 1 for foreground objects that rush past. It is a single multiplication per layer and gives a strong sense of depth.

```python
# file: parallax.py
import pygame

from camera import Camera2D

W, H = 640, 360
pygame.init()
screen = pygame.display.set_mode((W, H))
clock = pygame.time.Clock()
cam = Camera2D(W, H, x=W / 2, y=H / 2)
cam.bounds = (0, 0, 4000, H)

layers = [  # (parallax factor, colour, spacing, height)
    (0.2, (40, 50, 80), 300, 160),
    (0.5, (60, 80, 110), 180, 100),
    (1.0, (90, 130, 90), 120, 40),
]
player_x = W / 2
running = True
while running:
    dt = clock.tick(60) / 1000
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
    player_x = min(player_x + 240 * dt, 4000)
    cam.follow(player_x, H / 2, dt, dead_w=120, rate=6.0)

    screen.fill((15, 18, 30))
    for factor, colour, spacing, height in layers:
        offset = (cam.x - W / 2) * factor           # this layer's own scroll amount
        first = int(offset // spacing) - 1
        for i in range(first, first + W // spacing + 3):
            x = i * spacing - offset
            pygame.draw.rect(screen, colour, (x, H - height, spacing * 0.6, height))
    sx, sy = cam.world_to_screen(player_x, H - 60)
    pygame.draw.rect(screen, (240, 200, 80), (sx - 10, sy - 20, 20, 40))
    pygame.display.flip()
pygame.quit()
```

Each layer only draws the shapes that fall inside the screen, which is **culling**: there is no point drawing what the camera cannot see. `visible_rect` gives the world-space area to test objects against, usually with a small margin so large sprites near the edge are not cut off.

### 10.8 Cameras in 3D

A 3D camera is still a transform, its inverse is still the view matrix, and following, smoothing, look-ahead and shake all carry over. Three things are new.

**Projection.** A perspective camera makes distant things smaller by dividing by depth. For a point in camera space at depth z (distance in front of the camera), with a vertical **field of view** (FOV) θ and a screen h pixels high:

```text
focal = (h / 2) / tan(θ / 2)
screen_x = centre_x + focal × x / z
screen_y = centre_y − focal × y / z
```

(The minus sign converts camera space, where y points up, into screen space, where y points down.) The real pipeline uses a 4×4 **projection matrix** that also maps depth into a range for the depth buffer, between a **near plane** and a **far plane**; the *Building 3D Browser Games with three.js* book shows it in `THREE.PerspectiveCamera`. An **orthographic** camera skips the division, so size does not change with distance, which is how most 2D games, strategy maps and isometric games are drawn.

```python
import math


def project(x, y, z, fov_deg=60, screen_w=640, screen_h=360):
    focal = (screen_h / 2) / math.tan(math.radians(fov_deg) / 2)
    return screen_w / 2 + focal * x / z, screen_h / 2 - focal * y / z


for z in (5, 10, 20):
    left = project(-1, 1, z)
    right = project(1, 1, z)
    print(f"a 2 m wide sign at {z:2} m: from x={left[0]:6.1f} to x={right[0]:6.1f} "
          f"({right[0] - left[0]:5.1f} px wide), top edge at y={left[1]:.1f}")
```

Output:

```text
a 2 m wide sign at  5 m: from x= 257.6 to x= 382.4 (124.7 px wide), top edge at y=117.6
a 2 m wide sign at 10 m: from x= 288.8 to x= 351.2 ( 62.4 px wide), top edge at y=148.8
a 2 m wide sign at 20 m: from x= 304.4 to x= 335.6 ( 31.2 px wide), top edge at y=164.4
```

Doubling the distance halves the size on screen, exactly as the division predicts.

**Third-person cameras** orbit the player at a distance, controlled by yaw and pitch from the right stick or mouse. The essential extra step is **camera collision**: ray cast (Section 8.6) from the player to the desired camera position, and if a wall is in the way, move the camera in front of it. Without this, the camera ends up inside walls. Clamp pitch so the camera cannot flip over the top.

**First-person cameras** sit at the character's eye position. Mouse movement changes yaw and pitch directly (without `dt`, as Section 5.4 explained), and the pitch is clamped to about ±89° to avoid the gimbal lock problems of Section 4.9.

### Common mistakes

- **Moving the camera inside the fixed physics step only,** so it judders relative to an interpolated player. Update the camera once per rendered frame, after interpolation.
- **Following with a frame-dependent lerp,** so the camera feels different at different frame rates.
- **Rounding positions inconsistently,** which makes sprites jitter by a pixel relative to each other. Round the camera once, or render at native resolution and scale up.
- **Shaking the real camera position,** so the follow logic fights the shake.
- **No bounds clamping,** showing the empty void beyond the level.
- **No collision for 3D cameras,** putting the camera inside walls.

### Summary

- A 2D camera is a position, zoom and rotation; `world_to_screen` and its inverse convert between spaces.
- Dead zones stop small movements from shaking the view; exponential smoothing eases the camera.
- Look ahead in the direction of travel; clamp to the level bounds.
- Trauma-based shake, applied as a draw-time offset, adds impact; make it optional.
- Parallax layers scroll at different rates; cull what the camera cannot see.
- 3D cameras add perspective projection, orbit controls and collision.

### Exercises

10.1 Using `Camera2D`, a camera at (500, 300) with zoom 2 on a 640×360 screen: where does world point (520, 280) appear? Which world point is under a click at the top-left corner? Check that `screen_to_world(world_to_screen(p))` returns p.

10.2 Add look-ahead to the follow example: target `player_x + vx * 0.3`, and smooth the look-ahead separately with a rate of 4. Print the camera positions and compare how far ahead of the player the camera sits while running.

10.3 Write `zoom_at(cam, sx, sy, new_zoom)` that changes the zoom while keeping the world point under screen position (sx, sy) fixed. Test that the world point under the mouse is the same before and after.

10.4 Change `Shake` to use trauma cubed instead of squared. Print the offsets for the same explosion. How does the shake's feel change, especially at the end?

10.5 Using `project`, at what distance does a 1.8-metre-tall person appear exactly 100 pixels tall with a 60° vertical FOV on a 360-pixel-high screen? Solve it by algebra, then check by projecting.

## Chapter 11: Rendering basics

Rendering turns the state of your world into pixels, many times per second. In 2D that mostly means copying images onto the screen in the right order; in 3D it means feeding triangles to the graphics card. This chapter covers the 2D essentials with pygame (surfaces, sprites, animation, draw order, tile maps, text and off-screen rendering), and then explains how the modern GPU pipeline works, so that the engine books that follow make sense.

### 11.1 Pixels, colours and surfaces

A screen is a grid of pixels, and each pixel's colour is usually stored as three numbers from 0 to 255 for red, green and blue (**RGB**). A fourth number, **alpha**, stores opacity: 255 is solid, 0 is invisible, and values in between blend with what is behind.

In pygame, any rectangular image is a **Surface**: the window, a loaded sprite, an off-screen buffer. The basic drawing operation is the **blit** (block transfer): copy one surface onto another at a position, blending by alpha if the source has it. Drawing functions in `pygame.draw` (lines, rectangles, circles, polygons) and text from `pygame.font` also write onto surfaces.

Because a Surface does not have to be the window, you can render a scene into memory and inspect the result, which is a handy way to test drawing code:

```python
import pygame

pygame.init()
canvas = pygame.Surface((100, 60))                     # an off-screen surface, no window needed
canvas.fill((0, 0, 0))
pygame.draw.rect(canvas, (255, 0, 0), (10, 10, 30, 20))

glow = pygame.Surface((40, 40), pygame.SRCALPHA)       # a surface with per-pixel alpha
glow.fill((0, 0, 255, 128))                            # blue at half opacity
canvas.blit(glow, (30, 15))

for point in [(5, 5), (15, 15), (35, 20), (60, 40)]:
    print(point, tuple(canvas.get_at(point)))
```

Output:

```text
(5, 5) (0, 0, 0, 255)
(15, 15) (255, 0, 0, 255)
(35, 20) (127, 0, 128, 255)
(60, 40) (0, 0, 128, 255)
```

The pixel at (35, 20) was red and then had half-transparent blue blended over it, giving a purple mix of the two. The pixel at (60, 40) shows blue blended over black.

### 11.2 Loading images and the convert rule

Load images with `pygame.image.load("ship.png")`. Then, always, call `.convert()` (for images without transparency) or `.convert_alpha()` (for images with it) once, after the window is created. These convert the image to the same pixel format as the screen, and blitting a converted image is many times faster than blitting an unconverted one, because pygame no longer has to translate every pixel on every frame. Forgetting this is the most common cause of slow pygame games.

Load each image once, at start-up or level load, and keep it. Never load inside the game loop. Chapter 13 builds an asset cache that does this for you.

### 11.3 Sprites and sprite sheets

A **sprite** is a 2D image drawn at a position in the world. Rather than storing each animation frame as its own file, games pack frames into one image, a **sprite sheet** or **texture atlas**, and draw sub-rectangles of it. One image means one load, less memory overhead and, on the GPU, fewer texture changes (Section 11.9).

To animate, choose which frame to draw from the elapsed **game time**, never from the frame count, so animation speed does not depend on frame rate:

```python
def frame_index(time_s, fps, frame_count, loop=True):
    n = int(time_s * fps)
    return n % frame_count if loop else min(n, frame_count - 1)


walk = [frame_index(t / 10, fps=8, frame_count=4) for t in range(0, 11)]
death = [frame_index(t / 10, fps=8, frame_count=4, loop=False) for t in range(0, 11)]
print("walk  (8 fps, looping):", walk)
print("death (8 fps, once)   :", death)
```

Output:

```text
walk  (8 fps, looping): [0, 0, 1, 2, 3, 0, 0, 1, 2, 3, 0]
death (8 fps, once)   : [0, 0, 1, 2, 3, 3, 3, 3, 3, 3, 3]
```

A walk cycle loops; a death animation plays once and holds its last frame. Real animation systems add per-frame durations, events on specific frames ("play footstep sound on frame 2"), and the state machines of Chapter 7 to choose which animation plays.

Here is a complete animated sprite. To keep the example self-contained, the sprite sheet is drawn in code rather than loaded from a file.

```python
# file: sprites.py
import math

import pygame

FRAME = 32


def make_sheet(frames=4):
    """Draw a strip of frames: a ball that squashes and stretches."""
    sheet = pygame.Surface((FRAME * frames, FRAME), pygame.SRCALPHA)
    for i in range(frames):
        squash = 1 + 0.25 * math.sin(i / frames * 2 * math.pi)
        w, h = int(24 * squash), int(24 / squash)
        rect = pygame.Rect(0, 0, w, h)
        rect.center = (i * FRAME + FRAME // 2, FRAME // 2)
        pygame.draw.ellipse(sheet, (250, 190, 60), rect)
    return sheet


class AnimatedSprite:
    def __init__(self, sheet, frames, fps):
        self.frames = [sheet.subsurface((i * FRAME, 0, FRAME, FRAME)) for i in range(frames)]
        self.fps, self.time = fps, 0.0
        self.x, self.y, self.angle = 0.0, 0.0, 0.0

    def update(self, dt):
        self.time += dt

    def draw(self, target):
        image = self.frames[int(self.time * self.fps) % len(self.frames)]
        if self.angle:
            image = pygame.transform.rotate(image, self.angle)   # rotates anticlockwise
        rect = image.get_rect(center=(round(self.x), round(self.y)))
        target.blit(image, rect)


if __name__ == "__main__":
    pygame.init()
    screen = pygame.display.set_mode((640, 360))
    sheet = make_sheet().convert_alpha()
    sprite = AnimatedSprite(sheet, 4, fps=10)
    clock = pygame.time.Clock()
    running = True
    while running:
        dt = clock.tick(60) / 1000
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
        sprite.update(dt)
        sprite.x = 320 + 200 * math.cos(sprite.time)
        sprite.y = 180 + 100 * math.sin(sprite.time)
        sprite.angle = (sprite.time * 90) % 360
        screen.fill((20, 22, 30))
        sprite.draw(screen)
        pygame.display.flip()
    pygame.quit()
```

Two details deserve attention. `subsurface` creates views into the sheet without copying pixels. And rotation changes an image's size (a rotated square needs a bigger bounding box), so the code positions the rotated image by its **centre**, not its top-left corner; positioning by the corner makes rotating sprites wobble. For best quality, always rotate from the original image, never rotate an already rotated image again, because each rotation blurs and grows it.

### 11.4 Draw order

2D rendering normally uses the **painter's algorithm**: draw from back to front, so nearer things cover farther ones. The background goes first, then the level, then characters, then effects, then the user interface (UI) on top. Most games give every sprite a **layer** number and sort by it.

In top-down and isometric games, objects on the same layer also need sorting: a character standing lower on the screen is nearer the viewer and should be drawn over one standing higher. The standard rule is **y-sorting**: sort by the y coordinate of each object's feet.

```python
objects = [
    {"name": "tree", "layer": 1, "foot_y": 200},
    {"name": "player", "layer": 1, "foot_y": 230},
    {"name": "rock", "layer": 1, "foot_y": 180},
    {"name": "grass", "layer": 0, "foot_y": 999},
    {"name": "health bar", "layer": 9, "foot_y": 0},
]
order = sorted(objects, key=lambda o: (o["layer"], o["foot_y"]))
print(" -> ".join(o["name"] for o in order))
```

Output:

```text
grass -> rock -> tree -> player -> health bar
```

Grass is drawn first because it is on a lower layer, even though its y is largest. Within layer 1, the rock (highest on screen) is drawn first and the player (lowest) last, so the player appears in front of the tree. The health bar's layer puts it on top of everything. In 3D the GPU's depth buffer (Section 11.9) solves ordering per pixel instead, except for transparent objects, which still have to be sorted back to front.

### 11.5 Tile maps

Most 2D levels are built from **tiles**: small square images, often 16 or 32 pixels, arranged in a grid. A level is then just a 2D array of tile numbers, which is compact, easy to edit and fast to collide with (Section 9.7). Editors such as Tiled produce these grids.

Never draw the whole map. Work out which rows and columns the camera can see and draw only those:

```python
TILE = 32
MAP_W, MAP_H = 500, 100                       # a level 500 x 100 tiles (16000 x 3200 px)


def visible_tiles(cam_left, cam_top, view_w, view_h):
    first_col = max(0, int(cam_left // TILE))
    first_row = max(0, int(cam_top // TILE))
    last_col = min(MAP_W - 1, int((cam_left + view_w) // TILE))
    last_row = min(MAP_H - 1, int((cam_top + view_h) // TILE))
    return first_col, last_col, first_row, last_row


c0, c1, r0, r1 = visible_tiles(5000, 1200, 640, 360)
count = (c1 - c0 + 1) * (r1 - r0 + 1)
print(f"columns {c0}..{c1}, rows {r0}..{r1}: {count} tiles drawn of {MAP_W * MAP_H}")
```

Output:

```text
columns 156..176, rows 37..48: 252 tiles drawn of 50000
```

Drawing about 250 tiles instead of 50,000 is the difference between a smooth game and a slideshow. For large static backgrounds, many games go further and pre-render whole chunks of the map into larger cached surfaces, drawing a few big blits instead of hundreds of small ones.

### 11.6 Text and the user interface

Rendering text is surprisingly expensive: a font has to lay out and rasterise every character. In pygame, `font.render(text, True, colour)` returns a new surface each call. Render text once and keep the surface, re-rendering only when the text changes (when the score changes, not every frame). Use `True` for anti-aliased, smooth edges, except in pixel-art games with pixel fonts.

Keep the UI in **screen space**, drawn after the world and unaffected by the camera, while world-anchored labels (a name over a character's head) are converted with `world_to_screen` each frame. Design the UI to cope with different window sizes: anchor elements to corners and edges rather than placing them at fixed pixel positions.

### 11.7 Rendering to an off-screen surface

Rendering the whole game to an off-screen surface and then drawing that surface to the window gives you several effects cheaply:

- **Pixel-perfect scaling:** render at a low native resolution such as 320×180, then scale up by a whole number with `pygame.transform.scale` (nearest-neighbour, so pixels stay crisp). Scaled up 4 times, 320×180 fills a 1280×720 window.
- **Screen transitions:** fade by blitting a black surface with increasing alpha over the frame, or slide the old frame off screen.
- **Effects:** tint the whole frame red when the player is hurt, or blur it behind a pause menu.

pygame also offers `pygame.SCALED` as a flag to `set_mode`, which does the integer scaling and window resizing for you.

### 11.8 Particles

Sparks, smoke, dust, blood and magic are usually **particle systems**: many tiny, short-lived sprites, each with a position, velocity, lifetime, and a colour or size that changes over its life. They are the clearest case for the object pools and tight data loops of Chapter 6, and the cheapest way to make actions feel satisfying. Exercise 11.4 asks you to build one.

### 11.9 How the GPU draws

pygame draws mostly with the processor (CPU), which is simple but slow for many objects or large screens. Every modern engine draws with the **graphics processing unit** (GPU), a processor built to do the same small calculation on millions of pixels at once. The *AI Hardware and Efficient On-Device AI* book in the AI section explains why that design is fast. Understanding the GPU's pipeline in outline explains most rendering advice you will read:

1. **Vertices.** Everything is made of triangles, defined by **vertices** (corners) with positions, texture coordinates, colours and normals. A 2D sprite is two triangles forming a rectangle.
2. **Vertex shader.** A small program runs on every vertex, transforming it by the model, view and projection matrices of Chapters 4 and 10 into screen position.
3. **Rasterisation.** Fixed hardware works out which pixels each triangle covers.
4. **Fragment (pixel) shader.** A small program runs for each covered pixel, sampling **textures** (images) and computing lighting to decide its colour.
5. **Depth test and blending.** A **depth buffer** (z-buffer) stores how far away each pixel's current colour is, and a new pixel is kept only if it is nearer, so opaque 3D objects can be drawn in any order. Transparent pixels blend with what is behind, which is why transparent objects must still be sorted.

The CPU's job is to send work to the GPU, and each separate request, a **draw call**, has an overhead. Drawing ten thousand sprites as ten thousand draw calls is slow; drawing them as one batch that shares a texture atlas is fast. That is why engines **batch** sprites, why atlases matter, and why "reduce draw calls" is the first rendering optimisation in every engine's documentation. The APIs that talk to the GPU are OpenGL, Vulkan, Direct3D 12 and Metal on native platforms, and WebGL and WebGPU in browsers; three.js wraps WebGL and WebGPU, and the *Building 3D Browser Games with three.js* book takes up the story from here, with meshes, materials, lights and shaders.

### Common mistakes

- **Forgetting `convert()` or `convert_alpha()`,** making every blit slow.
- **Loading images inside the game loop.**
- **Animating by frame count** instead of game time.
- **Rotating from an already rotated image,** which blurs and grows it, or positioning rotated images by their corner.
- **Drawing the entire tile map** instead of the visible part.
- **Re-rendering unchanged text every frame.**
- **Non-integer scaling of pixel art.**
- **Thousands of separate draw calls** in a GPU engine instead of batching.

### Summary

- Surfaces are images; blitting copies them with alpha blending; convert every loaded image once.
- Sprite sheets hold animation frames; choose frames from game time.
- Draw back to front by layer, and y-sort objects in top-down views.
- Draw only the tiles and objects the camera can see.
- Cache rendered text; render to an off-screen surface for scaling and screen effects.
- GPUs draw triangles through vertex and fragment shaders with a depth buffer; fewer, larger draw calls are faster.

### Exercises

11.1 Write a function that takes an RGB colour and an alpha value and returns the colour you get by blending it over black, using `result = source × alpha / 255 + destination × (1 − alpha / 255)`. Check your function against the pixel at (60, 40) in Section 11.1.

11.2 Extend `frame_index` to take a list of per-frame durations, such as `[0.1, 0.1, 0.3, 0.1]` for a walk cycle that pauses on its third frame. Print the frame shown at every 0.05 seconds for one second.

11.3 Add a second `AnimatedSprite` to `sprites.py` that follows the first, and make it draw behind or in front of the first by y-sorting. Check visually (or by printing the draw order) that the order swaps when they cross.

11.4 Write a particle system: on each frame, emit 5 particles at a point with random velocities, apply gravity, shrink each particle over a 1-second lifetime, and remove dead ones. Keep the particles in a pool of 300. Print the number of live particles after each of the first ten frames.

11.5 Render a 320×180 scene to an off-screen surface and display it scaled 3× in a 960×540 window using `pygame.transform.scale`. Draw the same scene directly at 960×540 using shapes three times larger, and compare how the two look. Which is better for pixel art, and why?

## Chapter 12: Audio

Sound is half of how a game feels. A jump with a crisp sound feels lighter, a hit with a heavy thud feels stronger, and music sets the mood before the player has read a single word. Players rarely praise good audio, but they notice immediately when it is missing, late or repetitive. This chapter covers how digital sound works, how to play effects and music with pygame, how to organise volumes, and the techniques that make game audio feel alive: variation, positional sound and limiting.

### 12.1 How digital sound works

Sound is a vibration of air pressure. A microphone turns it into a voltage, and a computer measures that voltage many times a second; each measurement is a **sample**. Three numbers describe digital audio:

- **Sample rate:** samples per second. 44,100 Hz (CD quality) and 48,000 Hz (video and most game consoles) are standard. The highest frequency a sample rate can represent is half of it, which is why 44.1 kHz comfortably covers the roughly 20 kHz limit of human hearing.
- **Bit depth:** how precisely each sample is stored. 16-bit gives 65,536 levels and is standard for playback.
- **Channels:** 1 for mono, 2 for stereo, more for surround.

One second of 16-bit stereo at 44.1 kHz is 44,100 × 2 bytes × 2 channels = 176,400 bytes, so a three-minute song uncompressed is about 32 MB. That is why games store short effects uncompressed (fast to start, no decoding) and music compressed.

| Use | Typical format | Why |
| --- | --- | --- |
| Short sound effects | WAV (uncompressed) | instant playback, no decoding cost |
| Music, long ambience | OGG Vorbis (or MP3) | about a tenth of the size; decoded while streaming |

### 12.2 Making a sound from nothing

To show that a sound really is just a list of numbers, this program generates a short beep as a sine wave and turns it into a pygame `Sound`. It runs with no audio files at all.

```python
# file: synth.py
import array
import math

import pygame

RATE = 44100


def tone(freq, seconds, volume=0.5, fade=0.01):
    """A sine wave as 16-bit mono samples, with short fades to avoid clicks."""
    n = int(RATE * seconds)
    fade_n = int(RATE * fade)
    samples = array.array("h")
    for i in range(n):
        envelope = min(1.0, i / fade_n, (n - i) / fade_n)
        samples.append(int(volume * envelope * 32767 * math.sin(2 * math.pi * freq * i / RATE)))
    return samples


if __name__ == "__main__":
    pygame.mixer.pre_init(RATE, -16, 1)          # 44.1 kHz, signed 16-bit, mono
    pygame.init()
    beep = tone(880, 0.15)
    print("samples:", len(beep), " peak:", max(beep), " duration:", len(beep) / RATE, "s")
    sound = pygame.mixer.Sound(buffer=beep)
    print("pygame reports length:", round(sound.get_length(), 3), "s")
    channel = sound.play()
    print("playing on a channel:", channel is not None)
```

Output:

```text
samples: 6615  peak: 16383  duration: 0.15 s
pygame reports length: 0.15 s
playing on a channel: True
```

The short fade-in and fade-out (the **envelope**) matter: a sound that starts or stops abruptly at a non-zero sample makes an audible click. `pygame.mixer.pre_init` must be called before `pygame.init()` to choose the mixer's format; many games also lower the mixer's **buffer** size there to reduce latency, the delay between `play()` and hearing the sound. Too small a buffer causes crackles on slow machines; around 512 samples (about 12 milliseconds at 44.1 kHz) is a common compromise.

Procedural sound is a real technique, not just a demonstration. Tools such as sfxr and its descendants (jsfxr, Bfxr) generate retro sound effects from a few parameters, and many small games ship sounds made that way.

### 12.3 Effects and music in pygame

pygame separates the two jobs:

- `pygame.mixer.Sound` loads a whole sound into memory. Use it for effects. `sound.play()` returns the **Channel** it plays on, or `None` if every channel is busy. pygame mixes 8 channels by default; `pygame.mixer.set_num_channels(32)` raises that.
- `pygame.mixer.music` **streams** one long file from disk while it plays, so a large song never sits in memory all at once. Use it for background music: `music.load("theme.ogg")`, `music.play(loops=-1)` to loop forever, and `music.fadeout(1000)` to fade out over a second.

```python
# not run: needs music and sound files on disk
pygame.mixer.music.load("assets/music/level1.ogg")
pygame.mixer.music.set_volume(0.6)
pygame.mixer.music.play(loops=-1, fade_ms=2000)     # fade in over two seconds, loop forever

jump = pygame.mixer.Sound("assets/sfx/jump.wav")
jump.set_volume(0.8)
jump.play()
```

For crossfading between two pieces of music (exploration to combat, say), `pygame.mixer.music` is too limited, because it plays one stream at a time. Load both tracks as `Sound` objects on two dedicated channels and fade their volumes against each other, or use the audio middleware of Section 12.8.

### 12.4 Volume and decibels

Every game needs at least three volume sliders: **master**, **music** and **effects**, and often voice and ambience too. Implement them as multipliers that combine: an effect's final volume is master × effects × the sound's own volume. Store the slider values in the settings file (Chapter 13), not in code.

Human hearing is roughly **logarithmic**: halving the amplitude does not sound half as loud. Sound levels are therefore measured in **decibels** (dB), where every −6 dB roughly halves the amplitude and about −10 dB sounds roughly half as loud. A slider that maps linearly from 0 to 1 spends most of its travel sounding almost the same and then drops off suddenly at the bottom. Map the slider through decibels instead:

```python
import math


def db_to_gain(db):
    return 10 ** (db / 20)


def gain_to_db(gain):
    return 20 * math.log10(gain) if gain > 0 else float("-inf")


def slider_to_gain(position, floor_db=-40.0):
    """Map a 0..1 slider through decibels so each step sounds like a similar change."""
    if position <= 0:
        return 0.0
    return db_to_gain(floor_db * (1 - position))


for p in (1.0, 0.75, 0.5, 0.25, 0.1, 0.0):
    g = slider_to_gain(p)
    print(f"slider {p:4.2f} -> gain {g:.3f} ({gain_to_db(g):6.1f} dB)")
print(f"halving the gain is {gain_to_db(0.5):.1f} dB")
```

Output:

```text
slider 1.00 -> gain 1.000 (   0.0 dB)
slider 0.75 -> gain 0.316 ( -10.0 dB)
slider 0.50 -> gain 0.100 ( -20.0 dB)
slider 0.25 -> gain 0.032 ( -30.0 dB)
slider 0.10 -> gain 0.016 ( -36.0 dB)
slider 0.00 -> gain 0.000 (  -inf dB)
halving the gain is -6.0 dB
```

### 12.5 Variation: avoiding the machine-gun effect

Hearing exactly the same footstep or gunshot sample over and over sounds mechanical, an artefact sometimes called the **machine-gun effect**. Three cheap remedies:

1. **Several variants:** record or generate three to five versions of each common sound and pick one at random, avoiding the one played last.
2. **Random volume:** vary volume by a few decibels each time.
3. **Random pitch:** vary pitch by a few per cent. pygame's mixer cannot change pitch on playback, but you can pre-generate pitched variants when loading, and every engine's audio system (and middleware) can do it live.

### 12.6 Limiting: when twenty coins are collected at once

If a hundred enemies die in the same frame, playing a hundred explosion sounds produces a deafening, distorted roar, and uses up every channel so the player's own important sounds are cut off. Games limit sounds in several ways: a **cooldown** per sound (do not replay within, say, 50 milliseconds), a **maximum number of instances** per sound, and **priorities**, so that the player's sounds and dialogue steal channels from distant background effects rather than the other way round.

```python
class SoundLimiter:
    def __init__(self, cooldown=0.05, max_instances=3, instance_length=0.3):
        self.cooldown, self.max_instances, self.length = cooldown, max_instances, instance_length
        self.last_played = {}         # name -> game time it last started
        self.playing = {}             # name -> list of start times still sounding

    def request(self, name, now):
        starts = [t for t in self.playing.get(name, []) if now - t < self.length]
        if now - self.last_played.get(name, -1e9) < self.cooldown:
            return False
        if len(starts) >= self.max_instances:
            return False
        starts.append(now)
        self.playing[name] = starts
        self.last_played[name] = now
        return True


limiter = SoundLimiter()
requests = [0.000, 0.000, 0.010, 0.060, 0.120, 0.180, 0.240, 0.400]   # coin pickups, in seconds
played = [t for t in requests if limiter.request("coin", t)]
print(f"{len(requests)} requests, {len(played)} played at {played}")
```

Output:

```text
8 requests, 4 played at [0.0, 0.06, 0.12, 0.4]
```

Two pickups in the same frame produce one sound, and a third request 10 milliseconds later falls inside the cooldown and is dropped. Requests at 0.18 and 0.24 seconds are dropped too, because three coin sounds are still playing; by 0.4 seconds the first has finished and the next request plays. The player still hears a satisfying stream of coins, not a wall of noise.

### 12.7 Positional sound

Sound tells players where things are. In 2D, two settings carry most of the effect:

- **Panning:** a sound to the left of the camera plays louder in the left speaker. pygame's `Channel.set_volume(left, right)` takes separate left and right volumes.
- **Attenuation:** distant sounds are quieter, down to silence beyond a maximum distance. Real sound falls off with the inverse of distance, but games usually use a gentler curve that designers can tune, with a **minimum distance** inside which the sound plays at full volume.

```python
import math


def positional(source_x, source_y, listener_x, listener_y,
               min_dist=100.0, max_dist=800.0, pan_width=400.0):
    dx, dy = source_x - listener_x, source_y - listener_y
    dist = math.hypot(dx, dy)
    if dist >= max_dist:
        return 0.0, 0.0
    if dist <= min_dist:
        loudness = 1.0
    else:
        loudness = 1.0 - (dist - min_dist) / (max_dist - min_dist)   # linear falloff
    pan = max(-1.0, min(1.0, dx / pan_width))                         # -1 left .. +1 right
    angle = (pan + 1) * math.pi / 4                                   # equal-power pan law
    return loudness * math.cos(angle), loudness * math.sin(angle)


for label, (x, y) in [("on top of you", (0, 0)), ("far left", (-400, 0)),
                      ("right, mid distance", (300, 200)), ("out of range", (900, 0))]:
    left, right = positional(x, y, 0, 0)
    print(f"{label:20}: left {left:.2f}  right {right:.2f}")
```

Output:

```text
on top of you       : left 0.71  right 0.71
far left            : left 0.57  right 0.00
right, mid distance : left 0.12  right 0.62
out of range        : left 0.00  right 0.00
```

The **equal-power pan law** uses cosine and sine, rather than a straight line, so that a sound panned to the centre is not quieter than one panned to a side: the total power, left² + right², stays constant. The listener is usually the camera, or a point between the camera and the player. In 3D engines the same model extends to full 3D positions, with the Doppler effect, occlusion by walls, and reverb zones.

### 12.8 Audio in larger games

Professional games usually move audio logic out of game code into **audio middleware**, chiefly **FMOD** and **Audiokinetic Wwise**. Sound designers build events in the middleware's own tool ("footstep": choose a variant by surface type, randomise pitch, attenuate with distance, duck the music) and the game simply triggers the event by name and passes parameters such as surface material or player health. This splits work cleanly between programmers and designers and enables **adaptive music**, which changes layers or sections smoothly as the game state changes. Unity, Unreal and Godot all have integrations, and Unity and Godot have capable built-in mixers with buses and effects.

Two more ideas from that world are worth using even in small games. **Ducking** lowers the music automatically while dialogue or an important sound plays. **Buses** group sounds (music, effects, UI, voice) so that volume, effects and muting apply to a whole group at once, which is exactly the three-slider design of Section 12.4.

### Common mistakes

- **Playing sound from game logic deep inside physics,** so one collision can trigger it dozens of times. Route sound requests through one place that applies cooldowns and limits.
- **Linear volume sliders.**
- **No variation** on frequently repeated sounds.
- **Sounds that start or stop abruptly,** causing clicks. Fade the ends.
- **Loading sounds during play,** causing hitches. Load at start-up or level load.
- **Forgetting players who play muted.** Important information carried only by sound needs a visual cue too; subtitles and captions are basic accessibility features.

### Summary

- Digital audio is samples at a sample rate and bit depth; effects are usually WAV, music usually OGG.
- `pygame.mixer.Sound` plays effects from memory; `pygame.mixer.music` streams one music track.
- Combine master, music and effects volumes as multipliers, and map sliders through decibels.
- Vary repeated sounds and limit how often and how many play at once.
- Pan and attenuate by position relative to the listener; use an equal-power pan law.
- Large games use middleware such as FMOD or Wwise for events, buses, ducking and adaptive music.

### Exercises

12.1 How many bytes does one minute of 16-bit mono audio at 48 kHz take? Of 16-bit stereo at 44.1 kHz?

12.2 Using `tone`, build a two-note "coin" jingle (for example 988 Hz for 0.08 s, then 1319 Hz for 0.2 s) by joining arrays, and play it. Then make a "hurt" sound by lowering the frequency steadily during the tone.

12.3 Write `pick_variant(variants, last)` that chooses a random variant different from the last one played. Show over twenty picks that the same variant never plays twice in a row.

12.4 Change `positional` to use an inverse-distance falloff, loudness = min_dist / distance beyond `min_dist`, cut to zero beyond `max_dist`. Compare the two curves at 100, 200, 400 and 799 pixels. Which sounds more natural, and which is easier for a designer to control?

12.5 Implement ducking: write `music_volume(base, voice_playing, t_since_change, fade=0.3, duck_db=-12)` that returns the music volume, moving smoothly to base × the gain for −12 dB while a voice line plays, and back afterwards.

## Chapter 13: Assets, data and saving

A game is code plus a great deal of content: images, sounds, music, fonts, levels, enemy statistics, dialogue, settings and the player's saved progress. How you organise and load that content decides how fast the game starts, how easily designers can change it without touching code, and whether a power cut in the middle of saving destroys forty hours of someone's progress. This chapter covers asset loading, data-driven design and robust save files.

### 13.1 Organising assets

Keep content in a predictable folder tree next to the code:

```text
my_game/
├── main.py
├── game/              # code
└── assets/
    ├── images/
    ├── sounds/
    ├── music/
    ├── fonts/
    └── data/          # levels, enemy definitions, dialogue (JSON or text)
```

Three habits prevent most asset bugs:

1. **Build paths from the code's location, not the current directory.** A game started from a different folder, by double-clicking or from an installer, has a different current directory. Use `Path(__file__).resolve().parent / "assets"`.
2. **Treat file names as case-sensitive.** Windows and the default macOS file system ignore case, so `Player.png` and `player.png` are the same file there, but Linux, many web servers and some consoles treat them as different. Use lower-case names everywhere.
3. **Never hard-code machine-specific paths** such as `C:\Users\me\Desktop\game\ship.png`.

### 13.2 An asset cache

Loading from disk is slow, and the same image or sound is used by many objects. An **asset cache** (or asset manager) loads each file once, on first request, and returns the same object every time after that. It is also the one place to apply rules such as "always call `convert_alpha()`" (Section 11.2), substitute a bright magenta placeholder for a missing image so the game does not crash, and later add preloading for a level.

This example writes a small image to disk first, so it runs without any asset files:

```python
# file: assets.py
from pathlib import Path

import pygame


class Assets:
    def __init__(self, root):
        self.root = Path(root)
        self._images = {}
        self.disk_loads = 0

    def image(self, name):
        if name not in self._images:
            path = self.root / "images" / name
            try:
                surface = pygame.image.load(path)
                self.disk_loads += 1
            except (FileNotFoundError, pygame.error):
                print(f"warning: missing image {path.name}, using placeholder")
                surface = pygame.Surface((16, 16))
                surface.fill((255, 0, 255))              # loud magenta: easy to spot
            if pygame.display.get_surface() is not None:
                surface = surface.convert_alpha()        # fast blitting (Section 11.2)
            self._images[name] = surface
        return self._images[name]


if __name__ == "__main__":
    pygame.init()
    pygame.display.set_mode((64, 64))
    (Path("assets") / "images").mkdir(parents=True, exist_ok=True)
    ship = pygame.Surface((24, 16), pygame.SRCALPHA)
    pygame.draw.polygon(ship, (200, 220, 255), [(0, 16), (12, 0), (24, 16)])
    pygame.image.save(ship, "assets/images/ship.png")    # make a file to load

    assets = Assets("assets")
    a = assets.image("ship.png")
    b = assets.image("ship.png")
    print("same object both times:", a is b, "| disk loads:", assets.disk_loads)
    print("size:", a.get_size())
    missing = assets.image("boss.png")
    print("placeholder size:", missing.get_size())
```

Output:

```text
same object both times: True | disk loads: 1
size: (24, 16)
warning: missing image boss.png, using placeholder
placeholder size: (16, 16)
```

For large games the cache also unloads what a level no longer needs, and loading moves to a background thread behind a **loading screen**, so the window keeps responding. In Python, `threading` works for this because image decoding and file reading release the interpreter lock for much of their work; keep all `pygame.display` calls on the main thread.

### 13.3 Data-driven design

If the numbers that describe your game live in code, every balance change needs a programmer. If they live in data files, a designer can change an enemy's speed, a level's layout or a weapon's damage, save the file and run the game. This is **data-driven design**, and it scales from a game jam to a large studio.

JSON is a good default format for game data: human-readable, editable in any text editor, and read by Python's standard `json` module. Always **validate** data when loading it, with clear error messages, because a typing mistake in a data file should produce "enemies.json: 'bat' has negative speed" at start-up, not a crash ten minutes into play.

```python
import json

ENEMIES_JSON = """
{
  "slime": {"health": 3, "speed": 40, "damage": 1, "behaviour": "wander"},
  "bat":   {"health": 1, "speed": 120, "damage": 1, "behaviour": "chase"},
  "golem": {"health": 20, "speed": -15, "damage": 4, "behaviour": "guard"}
}
"""

REQUIRED = {"health": int, "speed": (int, float), "damage": int, "behaviour": str}
BEHAVIOURS = {"wander", "chase", "guard"}


def load_enemy_types(text, source="enemies.json"):
    data = json.loads(text)
    errors = []
    for name, spec in data.items():
        for field, kind in REQUIRED.items():
            if field not in spec:
                errors.append(f"{source}: '{name}' is missing '{field}'")
            elif not isinstance(spec[field], kind):
                errors.append(f"{source}: '{name}'.{field} has the wrong type")
        if spec.get("speed", 0) < 0:
            errors.append(f"{source}: '{name}' has negative speed")
        if spec.get("behaviour") not in BEHAVIOURS:
            errors.append(f"{source}: '{name}' has unknown behaviour {spec.get('behaviour')!r}")
    return data, errors


types, problems = load_enemy_types(ENEMIES_JSON)
print("loaded:", ", ".join(types))
for p in problems:
    print("ERROR", p)
```

Output:

```text
loaded: slime, bat, golem
ERROR enemies.json: 'golem' has negative speed
```

The same approach works for levels. Small games often store levels as text grids, as in Section 9.7, which can be edited in any text editor. Larger ones use a level editor: **Tiled**, a free, widely used map editor, saves tile maps, object layers and custom properties as XML (`.tmx`) or JSON files, and libraries exist to load them in pygame, Godot, Unity and most other engines. Unity and Godot also have their own data formats, ScriptableObjects and Resources, covered in their books. Whatever the format, put **data in data files and behaviour in code**: a file can say an enemy's behaviour is `"chase"`, but the chase logic belongs in code (or, for complex behaviour, in the data-driven AI tools of the *Game AI* book).

### 13.4 What to save

A save file should contain the **minimum state needed to reconstruct the game**, not a dump of every object. Save the player's position, health, inventory, which level they are on, which doors are open, which bosses are dead and which collectibles are taken. Do not save things that can be rebuilt: images, the level's static geometry, enemy statistics that come from data files, or anything cached. Smaller saves are faster, survive game updates better, and are easier to debug.

Identify things in the world by **stable IDs** that come from the level data ("door_03", "chest_forest_2"), not by their position in a list, which changes whenever a designer adds an object to the level.

### 13.5 Saving safely

Three rules make a save system trustworthy:

1. **Version every save.** Store a `version` number. When the save format changes in an update, write a **migration** that upgrades old saves step by step, rather than refusing to load them.
2. **Write atomically.** Never overwrite the only copy in place. Write the new save to a temporary file, flush it to disk, then rename it over the old one with `os.replace`, which on modern operating systems swaps the file in one step. If the game crashes or the power fails mid-write, the old save is still intact. Keeping the previous save as a backup is cheap extra protection.
3. **Detect corruption.** Store a checksum (such as a SHA-256 hash of the contents) and check it when loading, so a damaged file produces a clear message and a fallback to the backup, instead of strange behaviour.

A checksum detects accidental damage; it does not stop a determined player from editing their own single-player save, and that is usually fine. For anything that matters to other players (multiplayer progress, leaderboards, purchases), keep the authoritative state on a server.

**Never load save files with `pickle`.** Python's `pickle` format can run arbitrary code when loaded, so a save file shared online could take over the player's computer. Use JSON (or another plain data format) for anything a player might download or share.

```python
# file: saves.py
import hashlib
import json
import os
from pathlib import Path

CURRENT_VERSION = 3


def _checksum(payload):
    return hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()


def migrate(payload):
    """Upgrade an old save one version at a time."""
    while payload["version"] < CURRENT_VERSION:
        v = payload["version"]
        if v == 1:                                    # v2 added a coin counter
            payload["coins"] = 0
        elif v == 2:                                  # v3 renamed 'hp' to 'health'
            payload["health"] = payload.pop("hp")
        payload["version"] = v + 1
    return payload


def save_game(path, state):
    path = Path(path)
    payload = dict(state, version=CURRENT_VERSION)
    blob = {"checksum": _checksum(payload), "data": payload}
    tmp = path.with_name(path.name + ".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(blob, f, indent=2)
        f.flush()
        os.fsync(f.fileno())                          # make sure it reached the disk
    if path.exists():
        os.replace(path, path.with_name(path.name + ".bak"))   # keep the previous save
    os.replace(tmp, path)                             # swap in the new save in one step


def load_game(path):
    path = Path(path)
    for candidate in (path, path.with_name(path.name + ".bak")):
        try:
            blob = json.loads(candidate.read_text(encoding="utf-8"))
            if "checksum" in blob and blob["checksum"] != _checksum(blob["data"]):
                raise ValueError("checksum mismatch")
            data = blob.get("data", blob)             # very old saves had no wrapper
            return migrate(data), candidate.name
        except (OSError, ValueError, KeyError) as error:
            print(f"could not load {candidate.name}: {error}")
    return None, None
```

```python
import json
from pathlib import Path

from saves import load_game, save_game

save_dir = Path("save_demo")
save_dir.mkdir(exist_ok=True)
slot = save_dir / "slot1.json"
for f in save_dir.iterdir():
    f.unlink()

# 1. An old version-1 save from an earlier release, with no checksum wrapper
slot.write_text(json.dumps({"version": 1, "level": "forest", "hp": 5}))
state, source = load_game(slot)
print("migrated old save:", state, "from", source)

# 2. Save normally twice, then damage the newest file
save_game(slot, {"level": "forest", "health": 5, "coins": 12})
save_game(slot, {"level": "caves", "health": 4, "coins": 30})
text = slot.read_text()
slot.write_text(text.replace('"coins": 30', '"coins": 99999'))   # tampering or disk damage
state, source = load_game(slot)
print("after damage:", state, "from", source)
print("files:", sorted(p.name for p in save_dir.iterdir()))
```

Output:

```text
migrated old save: {'version': 3, 'level': 'forest', 'coins': 0, 'health': 5} from slot1.json
could not load slot1.json: checksum mismatch
after damage: {'level': 'forest', 'health': 5, 'coins': 12, 'version': 3} from slot1.json.bak
files: ['slot1.json', 'slot1.json.bak']
```

The old version-1 save is upgraded through both migrations. The damaged newest save fails its checksum, and the loader falls back to the backup, losing one save's progress instead of everything.

### 13.6 Where saves and settings go

Save files belong in the operating system's per-user application data folder, not next to the game, which may be read-only after installation:

| System | Usual location |
| --- | --- |
| Windows | `%APPDATA%\YourGame` (in the user's `AppData\Roaming` folder) |
| macOS | `~/Library/Application Support/YourGame` |
| Linux | `~/.local/share/yourgame` (or `$XDG_DATA_HOME`) |

pygame-ce provides `pygame.system.get_pref_path(org, app)`, which returns the right folder (it wraps SDL's `SDL_GetPrefPath`). With plain pygame, the `platformdirs` package does the same job, or you can build the path from the table. Engines provide their own equivalents: `Application.persistentDataPath` in Unity and the `user://` path in Godot.

Keep **settings** (volume, key bindings, screen mode, accessibility options) in a separate file from **saves**. Settings belong to the player, across every save slot, and should survive starting a new game.

### 13.7 Licences for content you did not make

Not every asset has to be made by you. Free and paid asset packs, fonts and music are widely available, but each has a licence, and the licence decides what you may do. Assets released under **CC0** (public domain dedication), such as the large packs from Kenney, can be used for anything without credit. **CC BY** requires credit to the author. Some licences forbid commercial use or redistribution in source form. Keep a `CREDITS.txt` listing every third-party asset, its author, where you got it and its licence; it is good practice, often required, and it saves a frantic search before release.

### Common mistakes

- **Paths relative to the current directory,** which break when the game is started differently.
- **Mixed-case file names** that work on Windows and fail on Linux or the web.
- **Loading the same file many times,** or loading during play.
- **Balance numbers buried in code.**
- **Saving everything** instead of the minimum state, so saves break with every update.
- **Overwriting the only save in place,** so a crash corrupts it.
- **No version number,** so old saves cannot be migrated.
- **Using `pickle` for save files.**
- **Shipping assets without checking their licences.**

### Summary

- Keep assets in a clear folder tree; build paths from the code's location; use lower-case names.
- An asset cache loads each file once, converts images, and supplies placeholders for missing files.
- Put tunable numbers and level layouts in validated data files.
- Save the minimum state with stable IDs and a version number; migrate old saves.
- Write saves atomically, keep a backup, and verify a checksum on load.
- Store saves and settings in the per-user data folder; credit and respect asset licences.

### Exercises

13.1 Add a `sound(name)` method to `Assets` that caches `pygame.mixer.Sound` objects the same way, with a silent placeholder for missing files.

13.2 Extend `load_enemy_types` so that every enemy may also have an optional `"drops"` list, each item a name that must exist in a separate `items.json`. Report an error for unknown items.

13.3 Write a version 4 of the save format that adds `"settings_hash"` and splits `"level"` into `"world"` and `"stage"` (so `"forest"` becomes world `"forest"`, stage `1`). Add the migration and show a version-1 save loading as version 4.

13.4 Simulate a crash during saving: change `save_game` so that, when a `crash` flag is set, it raises an exception after writing half the temporary file. Show that `load_game` still returns the previous good save.

13.5 Write a `Settings` class with `load()` and `save()` that stores volume levels and key bindings (from Chapter 5's `InputMap`) as JSON, uses defaults for any missing value, and ignores unknown keys, so that settings files from older and newer versions both load.

## Chapter 14: Performance and profiling

A game that drops frames feels broken, however good it looks. But most performance work is wasted because it is aimed at the wrong place: programmers guess what is slow, optimise it, and find the game is no faster. This chapter teaches the discipline that avoids that: set a budget, measure, find the real cost, fix it with the biggest available lever, and measure again. The examples are in Python, which is slow enough that these habits matter from the first day, but the method is the same in every engine and language.

### 14.1 Think in milliseconds, not frames per second

Frames per second is a poor unit for performance work, because it is not linear. Going from 30 to 60 FPS saves 16.7 milliseconds per frame; going from 120 to 150 FPS saves only 1.7. What you actually spend is time per frame, so measure and budget in **milliseconds**.

```python
for fps in (30, 60, 90, 120, 144, 240):
    print(f"{fps:3} FPS = {1000 / fps:5.2f} ms per frame")
print(f"60 -> 30 FPS costs {1000 / 30 - 1000 / 60:.2f} ms; 240 -> 120 FPS costs {1000 / 120 - 1000 / 240:.2f} ms")
```

Output:

```text
 30 FPS = 33.33 ms per frame
 60 FPS = 16.67 ms per frame
 90 FPS = 11.11 ms per frame
120 FPS =  8.33 ms per frame
144 FPS =  6.94 ms per frame
240 FPS =  4.17 ms per frame
60 -> 30 FPS costs 16.67 ms; 240 -> 120 FPS costs 4.17 ms
```

A **frame budget** divides those milliseconds between the parts of the game, for example at 60 FPS: input 0.5 ms, game logic 3 ms, physics 3 ms, rendering 8 ms, audio and everything else 2 ms, leaving a safety margin. When something goes over budget, you know exactly which part to look at.

**Averages hide stutter.** A game that averages 60 FPS but takes 80 milliseconds every few seconds feels far worse than one that holds a steady 50. Track the **worst** frames too: the 99th-percentile frame time (the time that 99% of frames beat), and the count of frames over budget. Benchmarks report this as "1% lows".

```python
# file: frame_stats.py
import random


def percentile(values, p):
    ordered = sorted(values)
    index = min(len(ordered) - 1, int(round(p / 100 * (len(ordered) - 1))))
    return ordered[index]


def report(name, frame_ms, budget=16.7):
    avg = sum(frame_ms) / len(frame_ms)
    over = sum(1 for t in frame_ms if t > budget)
    print(f"{name:7}: average {avg:5.1f} ms ({1000 / avg:4.0f} FPS), "
          f"99th percentile {percentile(frame_ms, 99):5.1f} ms, {over} frames over budget")


if __name__ == "__main__":
    rng = random.Random(7)
    steady = [rng.uniform(15.5, 16.5) for _ in range(600)]                 # always about 16 ms
    spiky = [rng.uniform(12.0, 15.0) for _ in range(600)]
    for i in range(0, 600, 60):
        spiky[i] = 80.0                                                     # a hitch every second
    report("steady", steady)
    report("spiky", spiky)
```

Output:

```text
steady : average  16.0 ms (  63 FPS), 99th percentile  16.5 ms, 0 frames over budget
spiky  : average  14.6 ms (  69 FPS), 99th percentile  80.0 ms, 10 frames over budget
```

The spiky run has the *better* average frame rate but a hitch every second, which players will notice and complain about; the steady run is slightly slower but smooth. Only the percentile reveals the problem. Common causes of hitches are loading files during play, creating many objects at once and then garbage collection (Section 14.6), and expensive work that happens only occasionally, such as pathfinding for every enemy at the same moment.

### 14.2 Measure before you change anything

The first rule of optimisation: **find out where the time goes before changing code.** There are two kinds of tool.

**Instrumentation** means timing named sections of your own code. It is simple, precise for the sections you choose, and the right tool for an always-on in-game performance overlay:

```python
import time
from collections import defaultdict
from contextlib import contextmanager


class SectionTimer:
    def __init__(self):
        self.totals = defaultdict(float)

    @contextmanager
    def section(self, name):
        start = time.perf_counter()
        try:
            yield
        finally:
            self.totals[name] += time.perf_counter() - start

    def ranking(self):
        return sorted(self.totals, key=self.totals.get, reverse=True)


timer = SectionTimer()
for frame in range(5):
    with timer.section("input"):
        time.sleep(0.0005)
    with timer.section("physics"):
        time.sleep(0.004)
    with timer.section("render"):
        time.sleep(0.012)
print("most expensive first:", timer.ranking())
```

Output:

```text
most expensive first: ['render', 'physics', 'input']
```

(The `sleep` calls stand in for real work. The exact times vary from run to run, so only the ranking is printed.)

**Profilers** measure the whole program without you choosing sections in advance, so they find costs you did not suspect. Python includes `cProfile`, which records every function call:

```python
import cProfile
import io
import pstats


def distance_sq(a, b):
    return (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2


def nearest_enemy_slow(player, enemies):
    return min(enemies, key=lambda e: distance_sq(player, e))


def update_all(players, enemies):
    for p in players:
        nearest_enemy_slow(p, enemies)


def draw_hud():
    return "score: 100"


def frame(players, enemies):
    update_all(players, enemies)
    draw_hud()


players = [(i * 3.0, i * 2.0) for i in range(50)]
enemies = [(i * 7.0 % 640, i * 11.0 % 360) for i in range(400)]

profiler = cProfile.Profile()
profiler.enable()
for _ in range(10):
    frame(players, enemies)
profiler.disable()

stats = pstats.Stats(profiler, stream=io.StringIO())
rows = [(fn[2], s[0]) for fn, s in stats.stats.items() if fn[2] in
        ("distance_sq", "draw_hud", "nearest_enemy_slow")]
for name, calls in sorted(rows, key=lambda r: -r[1]):
    print(f"{name:20} called {calls:6} times")
```

Output:

```text
distance_sq          called 200000 times
nearest_enemy_slow   called    500 times
draw_hud             called     10 times
```

The call counts tell the story: `distance_sq` runs 200,000 times in ten frames, so that is where to look. Run `python -m cProfile -s cumulative game.py` to profile a whole program and print the slowest functions. For games, a **sampling profiler** such as py-spy is often better: it peeks at the running program many times a second without slowing it much, and can show a flame graph of where time goes. Engines have their own: the Unity Profiler, Godot's profiler and monitors, Unreal Insights, frame-capture tools such as RenderDoc and PIX for the GPU, and Tracy, a free frame profiler used in many C++ engines.

Python 3.15 added both kinds to the standard library as the `profiling` package: `profiling.tracing` counts every call as `cProfile` does (and `cProfile` still works), while `profiling.sampling` is a built-in sampling profiler.

### 14.3 The levers, from biggest to smallest

Once you know what is slow, reach for the biggest lever first.

1. **Do less work: a better algorithm.** Replacing an O(n²) all-pairs check with a spatial hash (Section 8.8) took 124,750 tests down to 579. No amount of tuning the inner loop competes with that.
2. **Don't do work nobody sees.** Cull off-screen objects (Section 11.5); skip animating, or update less often, the enemies far from the player.
3. **Do it less often.** Not everything needs to run every frame. Enemy decision-making at 10 times a second is indistinguishable from 60 for most games. **Time slicing** spreads expensive jobs across frames so no single frame pays for all of them.
4. **Do it once.** Cache results that do not change: rendered text (Section 11.6), converted images, pathfinding results until the map changes, lookup tables for expensive functions.
5. **Do it faster.** Only now tune the code itself: better data layout, fewer allocations, vectorisation, or moving a hot loop into a faster language.

Here is time slicing: 1000 enemies, each needing an expensive decision, spread so that each frame updates a fixed share of them in rotation.

```python
class TimeSlicer:
    def __init__(self, items, per_frame):
        self.items, self.per_frame, self.cursor = items, per_frame, 0

    def next_batch(self):
        batch = [self.items[(self.cursor + i) % len(self.items)]
                 for i in range(min(self.per_frame, len(self.items)))]
        self.cursor = (self.cursor + self.per_frame) % len(self.items)
        return batch


enemies = [f"enemy{i}" for i in range(1000)]
slicer = TimeSlicer(enemies, per_frame=100)
for frame in range(12):
    batch = slicer.next_batch()
    if frame < 2 or frame >= 9:
        print(f"frame {frame:2}: think for {batch[0]} .. {batch[-1]}")
print("each enemy thinks every", len(enemies) // slicer.per_frame, "frames (6 times a second at 60 FPS)")
```

Output:

```text
frame  0: think for enemy0 .. enemy99
frame  1: think for enemy100 .. enemy199
frame  9: think for enemy900 .. enemy999
frame 10: think for enemy0 .. enemy99
frame 11: think for enemy100 .. enemy199
each enemy thinks every 10 frames (6 times a second at 60 FPS)
```

### 14.4 Making Python itself faster

Python is far slower than C++ or C# for tight numeric loops, often by tens of times. A few habits help:

- **Avoid repeated lookups in hot loops.** Copy `self.items`, `math.sqrt` or a method into a local variable before the loop; local lookups are the fastest in Python.
- **Use built-ins and comprehensions.** `sum`, `min`, `sorted` and list comprehensions run in C internally.
- **Compare squared distances** (Section 3.4) and skip work early with cheap tests before expensive ones.
- **Vectorise with NumPy.** For thousands of similar objects, such as particles, store positions and velocities in NumPy arrays and update them all in one operation, which runs in compiled code.

```python
import time

import numpy as np

N = 20000
rng = np.random.default_rng(1)

# Plain Python lists
xs = list(rng.uniform(0, 640, N))
vxs = list(rng.uniform(-50, 50, N))
start = time.perf_counter()
for _ in range(20):
    xs = [x + vx * (1 / 60) for x, vx in zip(xs, vxs)]
python_time = time.perf_counter() - start

# NumPy arrays: one operation updates every particle
x = rng.uniform(0, 640, N)
vx = rng.uniform(-50, 50, N)
start = time.perf_counter()
for _ in range(20):
    x += vx * (1 / 60)
numpy_time = time.perf_counter() - start

print("NumPy at least 5 times faster:", python_time / numpy_time > 5)
```

Output:

```text
NumPy at least 5 times faster: True
```

On the machine used to check this book the NumPy version was more than a hundred times faster; the listing prints a cautious comparison because exact timings vary between computers. Beyond NumPy, the options are compiling hot code with Cython or Numba, moving to pygame-ce (which has had a number of speed improvements), or, for a large game, choosing an engine whose core is written in C++ or C#, which is one honest reason commercial games rarely use Python for their main loop.

### 14.5 Rendering performance

In pygame the rendering costs that matter most are the ones from Chapter 11: convert every image; draw only what is visible; cache text; and avoid scaling or rotating surfaces every frame (pre-rotate common angles at load time instead). For games where little of the screen changes, pygame can update only the changed rectangles with `pygame.display.update(rect_list)` ("dirty rectangles"), though full-screen scrolling games gain nothing from it.

On the GPU, in any engine, the usual suspects are too many **draw calls** (batch with atlases), **overdraw** (drawing many transparent layers over the same pixels, common with particles and UI), too-large textures, and expensive shaders on every pixel. Frame-capture tools show exactly which draw calls are costly.

### 14.6 Memory, allocation and garbage collection

Languages with automatic memory management (Python, C#, JavaScript) periodically pause to find and free unused objects. If the game creates and discards many objects every frame (temporary vectors, lists, strings), these pauses grow and appear as hitches. The remedies are the same everywhere:

- **Allocate less in hot paths:** reuse objects, use pools (Section 6.5), and prefer updating in place to creating new objects each frame.
- **Load and create at safe moments:** during loading screens and level transitions, not mid-combat.
- **Control the collector where the language allows it.** CPython frees most objects immediately by reference counting and only runs its cycle collector occasionally, so it hitches less than some languages; `gc.freeze()` after loading moves everything loaded so far out of the collector's way. Unity offers an incremental garbage collector to spread the work.

### 14.7 Frame pacing and power

Running as fast as possible is not the goal. Uncapped frame rates make laptops hot, drain phone and handheld batteries, and spin fans for no visible benefit. Cap the frame rate (`clock.tick(60)`, or vsync), offer a choice in the settings, and lower the rate further in menus and pause screens. Consistent frame times matter more than high ones: a steady 60 FPS feels better than a frame rate that swings between 70 and 110. **Frame pacing**, delivering frames at even intervals, is why engines put so much care into the loop of Chapter 2.

### 14.8 A performance routine

Put it together into a routine you follow on every project:

1. **Set a budget** for your target hardware and frame rate.
2. **Show frame time on screen** during development, with a graph of recent frames so hitches are visible.
3. **Test on the weakest machine you intend to support,** early and often, not just on your development computer.
4. **Profile when over budget,** fix the biggest cost with the biggest lever, and measure again to confirm the fix.
5. **Keep the code clear until you have evidence.** Donald Knuth's warning that "premature optimization is the root of all evil" is about exactly this: optimise the few places the profiler shows, and leave the rest readable.

### Common mistakes

- **Optimising without measuring,** and speeding up code that was never the problem.
- **Reporting only average FPS,** which hides stutters.
- **Measuring in FPS instead of milliseconds.**
- **Tuning an inner loop when the algorithm is the problem.**
- **Allocating many temporary objects every frame** in garbage-collected languages.
- **Testing only on a fast development machine.**
- **Leaving the frame rate uncapped,** wasting power.

### Summary

- Budget in milliseconds per frame; track worst-case frame times, not just averages.
- Measure with instrumentation for known sections and profilers for the unknown.
- Use the biggest lever first: better algorithms, culling, doing work less often, caching, then low-level tuning.
- In Python, use locals, built-ins and NumPy; in any language, reduce allocation and draw calls.
- Cap the frame rate and aim for consistent pacing; test on minimum-spec hardware.

### Exercises

14.1 A game has a 60 FPS target. Its sections take input 0.4 ms, AI 4.1 ms, physics 5.0 ms, rendering 9.2 ms and audio 0.6 ms. Is it within budget? Which single section would you look at first, and how much must it shrink to give a 1 ms safety margin?

14.2 Add a `max` and a "frames over 33 ms" count to `report` in `frame_stats.py`, and run it on the two series.

14.3 Use `SectionTimer` inside the bouncing balls example from Section 9.9 to time the integration and the collision pass separately with 25, 100 and 200 balls. Which grows faster, and why?

14.4 Write a version of `nearest_enemy_slow` that first puts enemies into a spatial hash with 64-pixel cells and searches only nearby cells, widening the search if none are found. Profile both with `cProfile` and compare the number of `distance_sq` calls.

14.5 Convert the particle system from Exercise 11.4 to NumPy arrays (positions, velocities and ages as arrays; dead particles removed with a boolean mask). Compare its time per frame with the list version for 300, 3000 and 30,000 particles.

## Chapter 15: Structuring and finishing a small game

Most games that are started are never finished. The usual reason is not a lack of skill but a lack of scope control: the idea grows faster than the code. This chapter is about the craft of finishing. It shows how to scope a small game, how to structure its code, and then builds a complete one, *Orbital Salvage*, which uses nearly every technique in this book: a fixed-timestep loop with interpolation, vectors, input, a scene stack, collision detection and response, a camera shake, procedural sound, data-driven settings and an atomically saved high score. It ends with polish, playtesting, packaging and where to go next.

### 15.1 Scope: make it small, then make it smaller

A finished small game teaches more than an unfinished large one, and it is something you can show people. Three habits keep scope under control.

**Write a one-page design.** Before any code, write down, on one page: the core idea in a sentence, what the player does second to second (the **core loop**), how they win or lose, the controls, and a list of features split into "must have", "nice to have" and "not this game". Everything in "not this game" is a decision already made, which saves arguing with yourself later.

**Find the fun first.** Build the smallest playable version of the core loop with coloured rectangles and no menus, sound or art. If moving and collecting is not fun with rectangles, art will not save it. If it is, everything else is decoration on a solid base.

**Cut, don't stretch.** When time runs short, and it always does, cut features rather than extending the deadline indefinitely. A game with three polished mechanics beats one with ten half-working ones. Game jams, where people make a whole game in 48 hours or a week, are excellent practice at exactly this.

Here is the one-page design for this chapter's game:

| | *Orbital Salvage* |
| --- | --- |
| Idea | Pilot a small salvage drone in a walled arena, collecting energy crystals while dodging drifting rocks. |
| Core loop | Steer towards the crystal, grab it, a new one appears elsewhere; rocks multiply over time. |
| Win / lose | No win: survive and score as high as you can. Three lives; a rock hit costs one, then two seconds of invulnerability. |
| Controls | Arrow keys or WASD to move, P or Escape to pause, Enter or Space to start. |
| Must have | Movement with momentum, crystals, bouncing rocks, lives, score, title, pause and game-over screens, saved high score. |
| Nice to have | Sound, screen shake, combo multiplier for quick pickups. |
| Not this game | Shooting, power-ups, levels, online leaderboards, a story. |

### 15.2 Structuring the code

For a game this size, one file of about 300 lines is easiest to read in a book, and it is split into clear layers that would become separate modules in a larger project:

```text
orbital_salvage/
├── main.py           # start-up: create the Game and run it
├── settings.json     # tunable numbers (Section 13.3)
├── game/
│   ├── world.py      # game rules and simulation only: no pygame, fully testable
│   ├── scenes.py     # title, play, pause, game over (Chapter 7)
│   ├── render.py     # drawing (Chapter 11) and the camera shake (Chapter 10)
│   ├── audio.py      # sound generation and playback (Chapter 12)
│   └── storage.py    # high score and settings files (Chapter 13)
└── tests/
    └── test_world.py
```

The most important split is the first: **keep the rules of the game separate from pygame.** The `World` class below knows about positions, scores and lives, but nothing about windows, keyboards or pixels. That one decision means the whole simulation can run in a test, a replay system or a server, at any speed, with scripted input, as Section 15.4 shows.

### 15.3 The complete game

```python
# file: salvage.py
"""Orbital Salvage: a complete small game built from the techniques in this book."""
import array
import json
import math
import os
import random
from pathlib import Path

import pygame

W, H = 640, 360
STEP = 1 / 60                                    # fixed physics step (Chapter 2)
HIGHSCORE_FILE = Path("salvage_highscore.json")

# Tunable numbers live in data, not code (Section 13.3). A real project loads them from JSON.
SETTINGS = {
    "player_speed": 240.0, "player_accel": 8.0, "player_radius": 10.0,
    "rock_speed": [50.0, 110.0], "rock_radius": [12.0, 26.0],
    "first_spawn": 3.5, "min_spawn": 1.2, "spawn_ramp": 0.03, "max_rocks": 14,
    "crystal_radius": 7.0, "combo_window": 2.0, "lives": 3, "invulnerable": 2.0,
}


# ---------------------------------------------------------------- game rules (no pygame)
class Body:
    def __init__(self, x, y, r, vx=0.0, vy=0.0):
        self.x, self.y, self.r, self.vx, self.vy = x, y, r, vx, vy
        self.prev_x, self.prev_y = x, y                  # for interpolation (Section 2.5)

    def overlaps(self, other):                           # circle test (Section 8.4)
        return (self.x - other.x) ** 2 + (self.y - other.y) ** 2 < (self.r + other.r) ** 2


class World:
    def __init__(self, seed=None, settings=SETTINGS):
        self.s = settings
        self.rng = random.Random(seed)
        self.player = Body(W / 2, H / 2, settings["player_radius"])
        self.rocks, self.events = [], []
        self.crystal = self._new_crystal()
        self.score, self.lives, self.combo = 0, settings["lives"], 1
        self.time = self.invulnerable = self.since_pickup = 0.0
        self.spawn_timer = settings["first_spawn"]

    def _new_crystal(self):
        while True:                                       # not right on top of the player
            c = Body(self.rng.uniform(40, W - 40), self.rng.uniform(40, H - 40), self.s["crystal_radius"])
            if math.hypot(c.x - self.player.x, c.y - self.player.y) > 120:
                return c

    def _spawn_rock(self):
        r = self.rng.uniform(*self.s["rock_radius"])
        side = self.rng.choice("lrtb")                    # enter from a random edge
        x = {"l": r, "r": W - r}.get(side, self.rng.uniform(r, W - r))
        y = {"t": r, "b": H - r}.get(side, self.rng.uniform(r, H - r))
        angle = math.atan2(H / 2 - y, W / 2 - x) + self.rng.uniform(-0.6, 0.6)
        speed = self.rng.uniform(*self.s["rock_speed"])
        self.rocks.append(Body(x, y, r, math.cos(angle) * speed, math.sin(angle) * speed))

    @property
    def game_over(self):
        return self.lives <= 0

    def update(self, move_x, move_y, dt=STEP):
        self.events.clear()
        if self.game_over:
            return
        self.time += dt
        p = self.player
        for b in [p, *self.rocks]:
            b.prev_x, b.prev_y = b.x, b.y

        # Player: steer towards the input velocity with momentum (Sections 3.8 and 5.3)
        length = math.hypot(move_x, move_y)
        if length > 1:
            move_x, move_y = move_x / length, move_y / length
        t = 1 - math.exp(-self.s["player_accel"] * dt)
        p.vx += (move_x * self.s["player_speed"] - p.vx) * t
        p.vy += (move_y * self.s["player_speed"] - p.vy) * t
        p.x = min(max(p.x + p.vx * dt, p.r), W - p.r)
        p.y = min(max(p.y + p.vy * dt, p.r), H - p.r)

        # Rocks drift and bounce off the arena walls (Section 3.9)
        for rock in self.rocks:
            rock.x += rock.vx * dt
            rock.y += rock.vy * dt
            if not rock.r <= rock.x <= W - rock.r:
                rock.vx = -rock.vx
                rock.x = min(max(rock.x, rock.r), W - rock.r)
            if not rock.r <= rock.y <= H - rock.r:
                rock.vy = -rock.vy
                rock.y = min(max(rock.y, rock.r), H - rock.r)

        # Spawning gets faster over time
        self.spawn_timer -= dt
        if self.spawn_timer <= 0 and len(self.rocks) < self.s["max_rocks"]:
            self._spawn_rock()
            self.spawn_timer = max(self.s["min_spawn"],
                                   self.s["first_spawn"] - self.s["spawn_ramp"] * self.time)

        # Crystal pickup, with a combo for quick pickups
        self.since_pickup += dt
        if p.overlaps(self.crystal):
            self.combo = self.combo + 1 if self.since_pickup < self.s["combo_window"] else 1
            self.score += 10 * self.combo
            self.since_pickup = 0.0
            self.crystal = self._new_crystal()
            self.events.append("pickup")

        # Rock hits cost a life, then a short invulnerability
        self.invulnerable = max(0.0, self.invulnerable - dt)
        if self.invulnerable == 0 and any(p.overlaps(r) for r in self.rocks):
            self.lives -= 1
            self.invulnerable = self.s["invulnerable"]
            self.combo = 1
            self.events.append("game_over" if self.game_over else "hit")


# ---------------------------------------------------------------- storage (Chapter 13)
def load_highscore():
    try:
        return int(json.loads(HIGHSCORE_FILE.read_text())["highscore"])
    except (OSError, ValueError, KeyError, TypeError):
        return 0


def save_highscore(value):
    tmp = HIGHSCORE_FILE.with_name(HIGHSCORE_FILE.name + ".tmp")
    tmp.write_text(json.dumps({"version": 1, "highscore": value}))
    os.replace(tmp, HIGHSCORE_FILE)                       # atomic swap (Section 13.5)


# ---------------------------------------------------------------- audio (Chapter 12)
class Audio:
    def __init__(self):
        self.sounds = {}
        try:
            pygame.mixer.init(44100, -16, 1)
        except pygame.error:
            return                                        # no audio device: play silently
        self.sounds["pickup"] = self._sweep(660, 1320, 0.12)
        self.sounds["hit"] = self._sweep(220, 70, 0.30)
        self.sounds["game_over"] = self._sweep(330, 55, 0.80)

    @staticmethod
    def _sweep(f0, f1, seconds, rate=44100):
        n, phase, samples = int(rate * seconds), 0.0, array.array("h")
        for i in range(n):
            phase += 2 * math.pi * (f0 + (f1 - f0) * i / n) / rate
            envelope = min(1.0, i / 200, (n - i) / 400)
            samples.append(int(9000 * envelope * math.sin(phase)))
        return pygame.mixer.Sound(buffer=samples)

    def play(self, name):
        if name in self.sounds:
            self.sounds[name].play()


# ---------------------------------------------------------------- scenes (Chapter 7)
class Scene:
    def handle(self, event, game): ...
    def update(self, frame_time, game): ...
    def draw(self, screen, game): ...


class TitleScene(Scene):
    def handle(self, event, game):
        if event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_SPACE):
            game.switch(PlayScene())

    def draw(self, screen, game):
        screen.fill((10, 12, 24))
        game.text(screen, "ORBITAL SALVAGE", 48, (W / 2, 130))
        game.text(screen, "Collect crystals. Dodge rocks.", 22, (W / 2, 190))
        game.text(screen, f"High score {game.highscore}   -   Enter to start", 22, (W / 2, 230))


class PlayScene(Scene):
    def __init__(self, seed=None):
        self.world = World(seed)
        self.accumulator = 0.0
        self.trauma = 0.0                                  # screen shake (Section 10.6)

    def handle(self, event, game):
        if event.type == pygame.KEYDOWN and event.key in (pygame.K_p, pygame.K_ESCAPE):
            game.push(PausedScene())

    def update(self, frame_time, game, move=None):
        if move is None:                                   # read held keys (Section 5.1)
            keys = pygame.key.get_pressed()
            move = (float(keys[pygame.K_RIGHT] or keys[pygame.K_d]) - float(keys[pygame.K_LEFT] or keys[pygame.K_a]),
                    float(keys[pygame.K_DOWN] or keys[pygame.K_s]) - float(keys[pygame.K_UP] or keys[pygame.K_w]))
        self.accumulator += min(frame_time, 0.25)          # avoid the spiral of death
        while self.accumulator >= STEP:
            self.world.update(*move)
            for e in self.world.events:
                game.audio.play(e)
                if e in ("hit", "game_over"):
                    self.trauma = min(1.0, self.trauma + 0.7)
            self.accumulator -= STEP
        self.trauma = max(0.0, self.trauma - 1.5 * frame_time)
        if self.world.game_over:
            game.switch(GameOverScene(self.world.score))

    def draw(self, screen, game):
        alpha = self.accumulator / STEP                    # interpolation (Section 2.5)
        shake = 10 * self.trauma ** 2
        t = self.world.time
        ox, oy = shake * math.sin(t * 47), shake * math.sin(t * 61 + 1.7)

        def at(b):
            return (int(b.prev_x + (b.x - b.prev_x) * alpha + ox),
                    int(b.prev_y + (b.y - b.prev_y) * alpha + oy))

        screen.fill((10, 12, 24))
        c = self.world.crystal
        pulse = 1 + 0.2 * math.sin(t * 8)
        pygame.draw.circle(screen, (120, 255, 200), at(c), int(c.r * pulse))
        for rock in self.world.rocks:
            pygame.draw.circle(screen, (150, 130, 120), at(rock), int(rock.r))
        p = self.world.player
        blink = self.world.invulnerable > 0 and int(t * 10) % 2 == 0
        if not blink:
            pygame.draw.circle(screen, (255, 210, 90), at(p), int(p.r))
        hud = f"Score {self.world.score}   Lives {self.world.lives}   Combo x{self.world.combo}"
        game.text(screen, hud, 22, (W / 2, 16))


class PausedScene(Scene):
    def handle(self, event, game):
        if event.type == pygame.KEYDOWN and event.key in (pygame.K_p, pygame.K_ESCAPE):
            game.pop()

    def draw(self, screen, game):
        game.scenes[-2].draw(screen, game)                 # the frozen game underneath
        veil = pygame.Surface((W, H), pygame.SRCALPHA)
        veil.fill((0, 0, 0, 150))
        screen.blit(veil, (0, 0))
        game.text(screen, "PAUSED", 48, (W / 2, H / 2))


class GameOverScene(Scene):
    def __init__(self, score):
        self.score = score
        self.new_best = False

    def handle(self, event, game):
        if event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_SPACE):
            game.switch(TitleScene())

    def update(self, frame_time, game):
        if self.score > game.highscore:                    # runs once: the score then equals it
            game.highscore = self.score
            save_highscore(self.score)
            self.new_best = True

    def draw(self, screen, game):
        screen.fill((24, 10, 14))
        game.text(screen, "GAME OVER", 48, (W / 2, 130))
        game.text(screen, f"Score {self.score}" + ("   New high score!" if self.new_best else ""), 26, (W / 2, 190))
        game.text(screen, "Enter for the title screen", 22, (W / 2, 240))


# ---------------------------------------------------------------- the game and its loop
class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((W, H))
        pygame.display.set_caption("Orbital Salvage")
        self.clock = pygame.time.Clock()
        self.audio = Audio()
        self.highscore = load_highscore()
        self.scenes = [TitleScene()]
        self._fonts, self._text_cache = {}, {}

    # scene stack (Section 7.5)
    def push(self, scene): self.scenes.append(scene)
    def pop(self): self.scenes.pop()
    def switch(self, scene): self.scenes[-1] = scene

    def text(self, screen, message, size, centre):
        key = (message, size)
        if key not in self._text_cache:                     # cache rendered text (Section 11.6)
            if size not in self._fonts:
                self._fonts[size] = pygame.font.Font(None, size)
            self._text_cache[key] = self._fonts[size].render(message, True, (235, 235, 245))
            if len(self._text_cache) > 200:
                self._text_cache.clear()
        image = self._text_cache[key]
        screen.blit(image, image.get_rect(center=(int(centre[0]), int(centre[1]))))

    def run(self):
        running = True
        while running:
            frame_time = self.clock.tick(120) / 1000
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                else:
                    self.scenes[-1].handle(event, self)
            self.scenes[-1].update(frame_time, self)
            self.scenes[-1].draw(self.screen, self)
            pygame.display.flip()
        pygame.quit()


if __name__ == "__main__":
    Game().run()
```

A few design points deserve comment.

- **Momentum without physics.** The drone does not use forces and mass. Its velocity eases towards the input direction times its top speed, with the exponential smoothing of Section 3.8. That feels weighty yet responsive, and one number, `player_accel`, tunes it.
- **Events from the world.** The world does not play sounds or shake the screen. It records what happened (`"pickup"`, `"hit"`, `"game_over"`) in `world.events`, and the play scene reacts. This is the event queue of Section 6.4, and it is what keeps `World` free of pygame.
- **The scene owns the clock.** The play scene runs the fixed-step accumulator; the title and game-over screens do not need one. Pausing is simply a scene pushed on top, so the world stops updating, while the paused scene draws the frozen game underneath a dark veil.
- **Robustness.** If no audio device is available, the game runs silently instead of crashing. If the high-score file is missing or damaged, the high score starts at zero.

### 15.4 Testing the game without a window

Because `World` does not touch pygame, it can be tested by feeding it scripted input. This test plays two scripted runs: one that sits still and one that steers towards each crystal. Then it drives the real scenes, including drawing, for two seconds with scripted input, using pygame's dummy video driver, which is how this book's checker ran every game listing.

```python
import math
import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import salvage
from salvage import STEP, World


def play(world, steer, seconds):
    for _ in range(int(seconds / STEP)):
        mx = my = 0.0
        if steer:
            dx = world.crystal.x - world.player.x
            dy = world.crystal.y - world.player.y
            d = math.hypot(dx, dy) or 1.0
            mx, my = dx / d, dy / d
        world.update(mx, my)
        if world.game_over:
            break
    return world


idle = play(World(seed=4), steer=False, seconds=60)
chaser = play(World(seed=4), steer=True, seconds=60)
for name, w in [("sits still", idle), ("chases crystals", chaser)]:
    print(f"{name:16}: score {w.score:4}, lives {w.lives}, rocks {len(w.rocks):2}, "
          f"survived {w.time:5.1f} s")

same = play(World(seed=4), steer=True, seconds=60)
print("same seed, same result:", (same.score, same.lives, same.time) == (chaser.score, chaser.lives, chaser.time))

# Drive the real scenes and drawing for two seconds, headless
salvage.HIGHSCORE_FILE = salvage.Path("test_highscore.json")
game = salvage.Game()
game.switch(salvage.PlayScene(seed=4))
for frame in range(120):
    scene = game.scenes[-1]
    if isinstance(scene, salvage.PlayScene):
        scene.update(1 / 60, game, move=(1.0, 0.0))
    scene.draw(game.screen, game)
print("after two seconds of play the scene is:", type(game.scenes[-1]).__name__,
      "| drone x =", round(game.scenes[-1].world.player.x))
salvage.pygame.quit()
```

Output:

```text
sits still      : score    0, lives 0, rocks 10, survived  31.8 s
chases crystals : score  490, lives 0, rocks  5, survived  18.5 s
same seed, same result: True
after two seconds of play the scene is: PlayScene | drone x = 630
```

Tests like this catch regressions in the rules, prove that the simulation is **deterministic** for a given seed (the foundation for replays and bug reports, Section 2.8), and even work as a crude balancing tool. The bot that steers straight at crystals scores points quickly but, because it ignores the rocks entirely, flies into one within half a minute, while the bot that sits still scores nothing and is eventually hit anyway. Together they confirm that a run can neither be won by doing nothing nor go on for ever, and that dodging is the skill the game rewards; running such bots over many seeds after every change to `SETTINGS` shows at once whether the game got easier or harder. The *Game AI* book develops smarter bots for exactly this kind of automated playtesting.

### 15.5 Polish: game feel

The game works. Making it feel good is a separate, deliberate step, often called adding **juice**. A short list of high-value polish, most of which this game already has:

- **Feedback for every action:** a sound and a visual change whenever the player does something or something happens to them.
- **Screen shake and hit pause** on big impacts (a hit pause freezes the game for a few frames, 50 to 100 milliseconds, to give a blow weight).
- **Easing and smoothing** on movement, cameras and UI rather than instant jumps.
- **Particles** on pickups and impacts (Exercise 15.3).
- **Invulnerability flashing** so the player knows they are temporarily safe.
- **Readable silhouettes and colours:** danger (rocks) and reward (crystals) should never be confused, even at a glance or for colour-blind players. Shape and brightness differences matter as much as hue.

Martin Jonasson and Petri Purho's talk "Juice it or lose it" shows a plain breakout game transformed by exactly these techniques; Steve Swink's *Game Feel* explains why they work.

### 15.6 Playtesting

You cannot judge your own game's difficulty or clarity: you know too much. Watch other people play, without helping. Note where they hesitate, what they misunderstand and when they stop smiling. Ask afterwards what they thought the goal was. Test early, with rectangles if need be, and often. Change one thing at a time between tests so you know what made the difference. Keep a simple list of every bug and request, with the most important at the top, and work from the top.

### 15.7 Packaging and sharing

A game is finished when someone else can play it. Three common routes for a pygame game:

- **A desktop executable** with PyInstaller, which bundles Python, pygame and your assets into a folder or a single file for Windows, macOS or Linux. Build on each target system, and remember the path advice of Section 13.1, because bundled assets live in a different place from your source tree.
- **The web** with pygbag, which runs pygame games in a browser through WebAssembly. The game loop must be made asynchronous (an `async def main()` with `await asyncio.sleep(0)` once per frame), which pygbag's documentation explains.
- **A distribution site** such as itch.io, which hosts both downloadable and browser games for free and is where most game jam entries are published.

Before release, run a checklist: test on a clean machine that has never seen your code; check every asset's licence and write the credits (Section 13.7); check the game works with the window resized or full screen; make sure settings and saves go to the user data folder; and play it once more from the title screen to the end.

### 15.8 Where to go next

You now know what every engine does underneath. The next step is to choose a road. This library's Game development group continues with four books:

- *Building 3D Browser Games with three.js:* 3D rendering, cameras, lighting and physics in the browser, and how to ship a game as a web page.
- *Unity and C# for Game Development:* a commercial engine with a huge ecosystem, used for many indie and mobile games.
- *Godot 4 and GDScript:* a free, open-source engine with an approachable scripting language and excellent 2D support.
- *Game AI:* steering, pathfinding, decision-making with state machines, behaviour trees and utility AI, and procedural content.

If you want to keep building with Python, try remaking *Orbital Salvage* with the full module layout of Section 15.2, then make a different small game in each genre that interests you: a platformer (Chapter 9's tile collision), a top-down adventure (y-sorting and cameras), a puzzle game (state machines). Finish each one.

### Common mistakes

- **Starting with the biggest idea you have.** Start with the smallest one that is still fun.
- **Polishing before the core loop is fun.**
- **Mixing game rules with rendering and input,** so nothing can be tested without playing.
- **Never letting anyone else play** until the end.
- **Adding features instead of finishing.**
- **"It works on my machine":** test packaged builds on other computers.

### Summary

- Scope with a one-page design; find the fun with rectangles; cut features to finish.
- Separate the game rules from pygame so they can be tested and replayed.
- *Orbital Salvage* combines a fixed-step loop, interpolation, input, scenes, collision, shake, sound, data-driven settings and an atomic high-score save.
- Polish with feedback, easing, shake and particles; playtest by watching others.
- Package with PyInstaller or pygbag and share on sites such as itch.io; then choose an engine road.

### Exercises

15.1 Move `SETTINGS` into a `settings.json` file loaded and validated at start-up (Section 13.3). Make an "easy" and a "hard" file and let the title screen choose between them with the 1 and 2 keys.

15.2 Add a hit pause: when the drone is hit, stop updating the world for 80 milliseconds while still drawing. Where in `PlayScene.update` does the change belong?

15.3 Add a particle burst (Exercise 11.4) when a crystal is collected, coloured like the crystal, and a grey one when a rock hits the drone. Drive both from `world.events`.

15.4 Write three more tests for `World`: lives never go below zero; the score only changes when a crystal is collected; and the drone never leaves the arena whatever the input. Run each for several seeds.

15.5 Split `salvage.py` into the module layout of Section 15.2, with `world.py` importing nothing from pygame. Then package the game with PyInstaller and run it on a computer that does not have Python installed.

## Appendix A: Solutions to the exercises

Try each exercise before reading its solution. There is usually more than one good answer; these are one clear way to do each. Listings that build on a chapter's module files (`vec2.py`, `mat3.py`, `input_map.py`, `ecs.py`, `fsm.py`, `collide.py`, `impulse.py`, `camera.py`, `synth.py`, `assets.py`, `saves.py`, `frame_stats.py` and `salvage.py`) import them, so keep those files in the same folder. Every solution listing was run, except the few marked as changes to a longer program, which Appendix D lists.

### Chapter 1

**1.1** The speed doubles on frames 3 and 6 (to 2, then 4) and halves on frame 7 (to 2), so the ball's steps grow and then shrink.

```python
script = {3: "faster", 6: "faster", 7: "slower", 9: "quit"}
position, speed, frame, running = 0.0, 1.0, 0, True
while running:
    command = script.get(frame)
    if command == "faster":
        speed *= 2
    elif command == "slower":
        speed /= 2
    elif command == "quit":
        running = False
    position += speed
    print(f"frame {frame:2}: " + "." * int(position) + "o")
    frame += 1
```

Output:

```text
frame  0: .o
frame  1: ..o
frame  2: ...o
frame  3: .....o
frame  4: .......o
frame  5: .........o
frame  6: .............o
frame  7: ...............o
frame  8: .................o
frame  9: ...................o
```

**1.2** Keep a direction and reverse it at either edge.

```python
import pygame

WIDTH, HEIGHT, SIZE = 640, 360, 40
pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock()
x, direction, running = 0.0, 1, True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
    x += 3 * direction
    if x <= 0 or x >= WIDTH - SIZE:
        x = min(max(x, 0), WIDTH - SIZE)
        direction = -direction
    screen.fill((20, 24, 32))
    pygame.draw.rect(screen, (240, 180, 60), (int(x), 160, SIZE, SIZE))
    pygame.display.flip()
    clock.tick(60)
pygame.quit()
```

**1.3** The second square needs its own state (a `y` variable), but nothing new in input processing. In the update step it moves: `y = (y + 2) % HEIGHT`. In the render step it is drawn after the screen is cleared and before `flip()`. Every new object follows the same pattern: state, update, draw.

**1.4** Without clearing, each frame draws the square on top of the previous frames, so it leaves a solid streak across the window. The window surface keeps whatever was last drawn on it; nothing erases old pixels unless you draw over them.

**1.5** Add a `paused` flag, toggle it on the space bar's `KEYDOWN` event, and skip the update while paused. Input and rendering keep running, so the window still responds.

```python
import pygame

from game_skeleton import Game


class PausableGame(Game):
    def __init__(self):
        super().__init__()
        self.paused = False

    def process_input(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                self.paused = not self.paused

    def update(self):
        if not self.paused:
            super().update()


game = PausableGame()
game.update()
game.paused = True
before = game.x
game.update()
print("moves when running, frozen when paused:", before > 0 and game.x == before)
pygame.quit()
```

Output:

```text
moves when running, frozen when paused: True
```

### Chapter 2

**2.1** Distance is speed times time: 12 × 0.025 = 0.3 metres. Ten frames of 1/60 s are 1/6 s, so 12 × 10/60 = 2 metres.

**2.2** Semi-implicit Euler under-estimates the peak, where explicit Euler over-estimates it, and its error at each frame rate is a little smaller.

```python
def jump_peak_semi(dt, v0=500.0, g=1500.0):
    y, v, peak = 0.0, v0, 0.0
    while True:
        v -= g * dt              # velocity first...
        y += v * dt              # ...then move with the new velocity
        peak = max(peak, y)
        if y <= 0:
            return peak


for fps in (20, 30, 60, 144):
    print(f"{fps:3} FPS: {jump_peak_semi(1 / fps):.1f} px (exact 83.3)")
```

Output:

```text
 20 FPS: 71.2 px (exact 83.3)
 30 FPS: 75.0 px (exact 83.3)
 60 FPS: 79.2 px (exact 83.3)
144 FPS: 81.6 px (exact 83.3)
```

**2.3** A larger step gives a less accurate peak and a smaller step a more accurate one, but for any one step size the peak is the same at every render rate, because the physics always runs the same sequence of fixed steps whatever the rendering does.

```python
def fixed_peak(step, v0=500.0, g=1500.0):
    y, v, peak = 0.0, v0, 0.0
    while v > 0 or y > 0:
        v -= g * step
        y = max(0.0, y + v * step)
        peak = max(peak, y)
    return peak


for step in (1 / 30, 1 / 60, 1 / 120):
    print(f"step 1/{round(1 / step)}: peak {fixed_peak(step):.1f} px")
```

Output:

```text
step 1/30: peak 75.0 px
step 1/60: peak 79.2 px
step 1/120: peak 81.2 px
```

**2.4** Scale the time added to the accumulator, never `STEP`:

```python
# not run: a change to the loop in fixed_step.py (Section 2.7), where it was tested
keys = pygame.key.get_pressed()
time_scale = 0.25 if keys[pygame.K_s] else 1.0
accumulator += frame_time * time_scale
```

The physics still takes exactly the same steps, just fewer per real second, so the bounce height is unchanged.

**2.5** Keep the leftover time between frames, exactly as the game loop does.

```python
def steps_this_frame(frame_times, step):
    accumulator, result = 0.0, []
    for t in frame_times:
        accumulator += t
        n = 0
        while accumulator >= step:
            accumulator -= step
            n += 1
        result.append(n)
    return result


print(steps_this_frame([0.016, 0.017, 0.05, 0.004], 1 / 60))
```

Output:

```text
[0, 1, 3, 1]
```

The first frame is slightly shorter than a step, so it runs none; the long third frame runs three.

### Chapter 3

**3.1**

```python
from vec2 import Vec2

start, target = Vec2(50, 50), Vec2(350, 450)
offset = target - start
direction = offset.normalized()
print("distance", offset.length(), "direction", direction, "velocity", direction * 250)
print("time to arrive", offset.length() / 250, "s")
```

Output:

```text
distance 500.0 direction Vec2(0.6, 0.8) velocity Vec2(150, 200)
time to arrive 2.0 s
```

**3.2** Rounding can make the computed cosine slightly larger than 1 (for example 1.0000000000000002 for parallel vectors), and `math.acos` raises `ValueError` outside −1 to 1, so clamp first.

```python
import math

from vec2 import Vec2


def angle_between(a, b):
    c = a.dot(b) / (a.length() * b.length())
    return math.degrees(math.acos(max(-1.0, min(1.0, c))))


print(angle_between(Vec2(1, 0), Vec2(0, 1)), angle_between(Vec2(1, 0), Vec2(-1, 0)))
```

Output:

```text
90.0 180.0
```

**3.3** In screen coordinates a positive cross product means the target is clockwise, which is a positive rotation.

```python
import math

from vec2 import Vec2


def turn_towards(facing, to_target, max_turn):
    angle = math.atan2(facing.cross(to_target), facing.dot(to_target))  # signed angle
    return facing.rotated(max(-max_turn, min(max_turn, angle)))


facing, to_target = Vec2(1, 0), Vec2(0, 10)
for step in range(5):
    facing = turn_towards(facing, to_target, math.radians(30))
    print(f"step {step + 1}: facing angle {math.degrees(facing.angle()):5.1f} degrees")
```

Output:

```text
step 1: facing angle  30.0 degrees
step 2: facing angle  60.0 degrees
step 3: facing angle  90.0 degrees
step 4: facing angle  90.0 degrees
step 5: facing angle  90.0 degrees
```

The missile reaches 90° (pointing at the target) after three steps and then stays there.

**3.4** The wall runs along (1, 1), so a normal is (−1, 1)/√2.

```python
from vec2 import Vec2

normal = Vec2(-1, 1).normalized()
v = Vec2(200, -150).reflect(normal)
print(f"normal ({normal.x:.3f}, {normal.y:.3f}), new velocity ({v.x:.1f}, {v.y:.1f})")
```

Output:

```text
normal (-0.707, 0.707), new velocity (-150.0, 200.0)
```

**3.5** The fixed `t = 0.1` per frame gets much closer to the target at 120 FPS; the exponential form gives the same answer at both rates (here with a rate of 6.32 per second, which matches t = 0.1 per frame at 60 FPS).

```python
import math

for fps in (30, 120):
    a = b = 0.0
    dt = 1 / fps
    for _ in range(fps):
        a += (100 - a) * 0.1
        b += (100 - b) * (1 - math.exp(-6.32 * dt))
    print(f"{fps:3} FPS: fixed t {a:6.2f}, exponential {b:6.2f}")
```

Output:

```text
 30 FPS: fixed t  95.76, exponential  99.82
120 FPS: fixed t 100.00, exponential  99.82
```

### Chapter 4

**4.1** Rotating the scale matrix diag(2, 2) by 90° gives the columns (0, 2) and (−2, 0), so the matrix is

```text
| 0  -2  10 |
| 2   0   5 |
| 0   0   1 |
```

and (1, 0) goes to (0·1 − 2·0 + 10, 2·1 + 0·0 + 5) = (10, 7).

```python
import math

from mat3 import Mat3, fmt

print(fmt(Mat3.trs(10, 5, math.radians(90), 2, 2).apply(1, 0)))
```

Output:

```text
(10.0, 7.0)
```

**4.2**

```python
import math

from mat3 import Mat3, fmt

R30, R60, R90 = (Mat3.rotation(math.radians(d)) for d in (30, 60, 90))
print("30 then 60:", fmt((R60 @ R30).apply(1, 0)), " 90:", fmt(R90.apply(1, 0)))
print("60 then 30:", fmt((R30 @ R60).apply(1, 0)))
S = Mat3.scale(2, 1)
print("scale then rotate:", fmt((R90 @ S).apply(1, 0)), " rotate then scale:", fmt((S @ R90).apply(1, 0)))
```

Output:

```text
30 then 60: (0.0, 1.0)  90: (0.0, 1.0)
60 then 30: (0.0, 1.0)
scale then rotate: (0.0, 2.0)  rotate then scale: (0.0, 1.0)
```

**4.3**

```python
import math

from mat3 import Mat3, fmt


class Node:
    def __init__(self, x=0.0, y=0.0, angle=0.0, parent=None):
        self.x, self.y, self.angle, self.parent = x, y, angle, parent

    def world(self):
        local = Mat3.trs(self.x, self.y, math.radians(self.angle))
        return local if self.parent is None else self.parent.world() @ local


hull = Node(250, 100, 180)
turret = Node(0, 0, 90, parent=hull)
barrel = Node(30, 0, parent=turret)
flash = Node(20, 0, parent=barrel)
print("muzzle flash at", fmt(flash.world().apply(0, 0)))
```

Output:

```text
muzzle flash at (250.0, 50.0)
```

It matches the muzzle position from Section 4.7, as it should: the flash sits exactly where the muzzle point was.

**4.4**

```python
from mat3 import Mat3, fmt

w2s = Mat3.translation(320, 180) @ Mat3.scale(0.5) @ Mat3.translation(-800, -300)
print("world (800, 400) on screen:", fmt(w2s.apply(800, 400)))
print("click (320, 0) in world:", fmt(w2s.inverse().apply(320, 0)))
```

Output:

```text
world (800, 400) on screen: (320.0, 230.0)
click (320, 0) in world: (800.0, -60.0)
```

**4.5**

```python
import math


def quat(axis, deg):
    h = math.radians(deg) / 2
    return (math.cos(h), *(a * math.sin(h) for a in axis))


def rotate(q, v):
    w, ux, uy, uz = q
    vx, vy, vz = v
    cx, cy, cz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
    dx, dy, dz = uy * cz - uz * cy, uz * cx - ux * cz, ux * cy - uy * cx
    return (vx + 2 * (w * cx + dx), vy + 2 * (w * cy + dy), vz + 2 * (w * cz + dz))


v = rotate(quat((0, 1, 0), 90), (0, 0, -1))
print("after y:", tuple(round(c, 3) + 0.0 for c in v))
v = rotate(quat((1, 0, 0), 90), v)
print("after x:", tuple(round(c, 3) + 0.0 for c in v))
```

Output:

```text
after y: (-1.0, 0.0, 0.0)
after x: (-1.0, 0.0, 0.0)
```

Turning 90° about y swings "forward" (0, 0, −1) round to (−1, 0, 0); the second turn is about the x axis, which that vector lies along, so it does not move.

### Chapter 5

**5.1** `InputMap` already handles this: the second key of an action that is already held does not report a new press.

```python
import pygame

from input_map import DEFAULT_BINDINGS, InputMap

inp = InputMap(dict(DEFAULT_BINDINGS, interact=[pygame.K_e, pygame.K_RETURN]))
presses = 0
for key in (pygame.K_e, pygame.K_RETURN):
    inp.begin_frame()
    inp.handle(pygame.event.Event(pygame.KEYDOWN, key=key))
    presses += "interact" in inp.pressed
print("interact pressed", presses, "time(s)")
```

Output:

```text
interact pressed 1 time(s)
```

**5.2**

```python
def move_x(held, order):
    """held: set of 'left'/'right'; order: keys in the order they were pressed."""
    for key in reversed(order):
        if key in held:
            return 1.0 if key == "right" else -1.0
    return 0.0


print(move_x({"left", "right"}, ["left", "right"]), move_x({"left", "right"}, ["right", "left"]),
      move_x({"left"}, ["right", "left"]))
```

Output:

```text
1.0 -1.0 -1.0
```

**5.3** The reading's length is √(0.15² + 0.15²) ≈ 0.212, which is outside a radial dead zone of 0.2, so it produces a small movement. An axial dead zone of 0.2 ignores each axis separately; both are 0.15, so it produces nothing. The two disagree exactly on diagonals, which is why axial dead zones feel sticky there.

**5.4** After k steps in the air the coyote timer holds 0.08 − k/60, which is positive while k < 4.8, so k can be at most 4. The player is last on the ground on step 2, so the latest press that works is on step 6, which is the one in the example. A press on step 7 fails:

```python
STEP, BUFFER, COYOTE = 1 / 60, 0.10, 0.08


def jumps(events):
    buf = coyote = 0.0
    for step, (ground, pressed) in enumerate(events):
        coyote = COYOTE if ground else max(0.0, coyote - STEP)
        buf = BUFFER if pressed else max(0.0, buf - STEP)
        if buf > 0 and coyote > 0:
            return step
    return None


for press_step in (6, 7):
    seq = [(True, False)] * 3 + [(False, False)] * (press_step - 3) + [(False, True)]
    print(f"press on step {press_step}: jump on step {jumps(seq)}")
```

Output:

```text
press on step 6: jump on step 6
press on step 7: jump on step None
```

**5.5**

```python
import math

import pygame

from input_map import InputMap

ARROWS = {"left": [pygame.K_LEFT], "right": [pygame.K_RIGHT], "up": [pygame.K_UP], "down": [pygame.K_DOWN]}
WASD = {"left": [pygame.K_a], "right": [pygame.K_d], "up": [pygame.K_w], "down": [pygame.K_s]}

pygame.init()
screen = pygame.display.set_mode((640, 360))
clock = pygame.time.Clock()
inp = InputMap({**ARROWS, "swap": [pygame.K_TAB]})
scheme, x, y, running = "arrows", 320.0, 180.0, True
while running:
    dt = clock.tick(60) / 1000
    inp.begin_frame()
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        inp.handle(event)
    if "swap" in inp.pressed:
        scheme = "wasd" if scheme == "arrows" else "arrows"
        for action, keys in (WASD if scheme == "wasd" else ARROWS).items():
            inp.rebind(action, keys)
    dx, dy = inp.axis("left", "right"), inp.axis("up", "down")
    length = math.hypot(dx, dy)
    if length > 1:
        dx, dy = dx / length, dy / length
    x, y = x + dx * 200 * dt, y + dy * 200 * dt
    screen.fill((20, 24, 32))
    pygame.draw.circle(screen, (90, 200, 255), (int(x), int(y)), 14)
    pygame.display.flip()
pygame.quit()
```

### Chapter 6

**6.1**

```python
class Velocity:
    def __init__(self, vx):
        self.vx = vx

    def update(self, obj, dt):
        obj.x += self.vx * dt


class Bounce:
    def update(self, obj, dt):
        v = obj.get(Velocity)
        if obj.x < 0 or obj.x > 200:
            obj.x = min(max(obj.x, 0), 200)
            v.vx = -v.vx


class GameObject:
    def __init__(self, x, *components):
        self.x, self.components = x, list(components)

    def get(self, kind):
        return next(c for c in self.components if isinstance(c, kind))

    def update(self, dt):
        for c in self.components:
            c.update(self, dt)


ball = GameObject(0.0, Velocity(150.0), Bounce())
for half_second in range(1, 7):
    for _ in range(30):
        ball.update(1 / 60)
    print(f"t={half_second / 2:.1f}s x={ball.x:6.1f} vx={ball.get(Velocity).vx:+.0f}")
```

Output:

```text
t=0.5s x=  75.0 vx=+150
t=1.0s x= 150.0 vx=+150
t=1.5s x= 177.5 vx=-150
t=2.0s x= 102.5 vx=-150
t=2.5s x=  27.5 vx=-150
t=3.0s x=  45.0 vx=+150
```

**6.2**

```python
from dataclasses import dataclass

from ecs import Health, Name, World


@dataclass
class Hit:
    damage: int


def damage_system(world, dt):
    for e, hp, hit in list(world.query(Health, Hit)):
        hp.points -= hit.damage
        world.remove(e, Hit)


def death_system(world, dt):
    for e, hp in world.query(Health):
        if hp.points <= 0:
            world.destroy(e)


world = World()
world.systems = [damage_system, death_system]
crate = world.create(Name("crate"), Health(2))
world.add(crate, Hit(1))
world.update(1 / 60)
print("after one hit:", world.get(crate, Health))
world.add(crate, Hit(1))
world.update(1 / 60)
print("after two hits, crate exists:", world.has(crate, Name))
```

Output:

```text
after one hit: Health(points=1)
after two hits, crate exists: False
```

Note `list(...)` around the query: the system removes components from the store it is iterating, so it takes a snapshot first.

**6.3**

```python
from ecs import Lifetime, Position, Velocity, World


class Spawner:
    def __init__(self):
        self.timer, self.queue = 0.0, []

    def system(self, world, dt):
        self.timer += dt
        while self.timer >= 0.5:
            self.timer -= 0.5
            self.queue.append((Position(0, 0), Velocity(10, 0), Lifetime(1.0)))

    def flush(self, world):                          # called after all systems have run
        for components in self.queue:
            world.create(*components)
        self.queue.clear()


def lifetime_system(world, dt):
    for e, life in world.query(Lifetime):
        life.seconds -= dt
        if life.seconds <= 1e-9:
            world.destroy(e)


world, spawner = World(), Spawner()
world.systems = [spawner.system, lifetime_system]
for step in range(1, 121):
    world.update(1 / 60)
    spawner.flush(world)
    if step % 30 == 0:
        print(f"t={step / 60:.1f}s: {len(world.stores.get(Position, {}))} entities")
```

Output:

```text
t=0.5s: 0 entities
t=1.0s: 1 entities
t=1.5s: 2 entities
t=2.0s: 2 entities
```

After the first second the count holds steady at two: one new entity every half second, each living one second. (The tiny tolerance `1e-9` absorbs floating-point rounding in the repeated subtraction of 1/60.)

**6.4**

```python
class Pool:
    def __init__(self, factory, size):
        self.items = []
        for i in range(size):
            item = factory()
            item.pool_index = i
            self.items.append(item)
        self.free = list(range(size))

    def acquire(self):
        return self.items[self.free.pop()] if self.free else None

    def release(self, item):
        self.free.append(item.pool_index)          # constant time: no search


class Bullet:
    pass


pool = Pool(Bullet, 2)
a = pool.acquire()
pool.release(a)
print("reused:", pool.acquire() is a)
```

Output:

```text
reused: True
```

**6.5** The movement system does not see an entity without `Velocity`, because its query requires both components.

```python
from ecs import Name, Position, Velocity, World


def query_excluding(world, kinds, exclude):
    for row in world.query(*kinds):
        if not any(world.has(row[0], k) for k in exclude):
            yield row


world = World()
world.create(Name("tree"), Position(5, 5))
world.create(Name("bird"), Position(0, 0), Velocity(3, 0))
moving = [world.get(e, Name).text for e, _, _ in world.query(Position, Velocity)]
frozen = [n.text for _, n, _ in query_excluding(world, (Name, Position), exclude=(Velocity,))]
print("movement system sees:", moving, "| frozen:", frozen)
```

Output:

```text
movement system sees: ['bird'] | frozen: ['tree']
```

### Chapter 7

**7.1**

```python
from enum import Enum, auto


class S(Enum):
    STANDING = auto()
    RUNNING = auto()
    DUCKING = auto()
    JUMPING = auto()


def next_state(state, event):
    match state, event:
        case S.STANDING, "move":
            return S.RUNNING
        case S.RUNNING, "stop":
            return S.STANDING
        case (S.STANDING | S.RUNNING), "jump":
            return S.JUMPING
        case (S.STANDING | S.RUNNING), "down":
            return S.DUCKING
        case S.DUCKING, "up":
            return S.STANDING
        case S.JUMPING, "land":
            return S.STANDING
        case _:
            return state


state = S.STANDING
for event in ["move", "jump", "land", "move", "down", "up", "move", "stop"]:
    state = next_state(state, event)
    print(f"{event:5} -> {state.name}")
```

Output:

```text
move  -> RUNNING
jump  -> JUMPING
land  -> STANDING
move  -> RUNNING
down  -> DUCKING
up    -> STANDING
move  -> RUNNING
stop  -> STANDING
```

The `|` in `case (S.STANDING | S.RUNNING), "jump"` matches either state, so shared transitions are written once.

**7.2**

```python
from fsm import State, StateMachine


class Locked(State):
    name = "locked"

    def update(self, door, dt):
        if door.player_has_key:
            print("  click")
            return Closed()


class Closed(State):
    name = "closed"

    def update(self, door, dt):
        if door.player_near:
            return Opening()


class Opening(State):
    name = "opening"

    def update(self, door, dt):
        door.openness = min(1.0, door.openness + dt / 0.5)
        if door.openness >= 1.0:
            return Open()


class Open(State):
    name = "open"


class Door:
    def __init__(self):
        self.openness, self.player_near, self.player_has_key = 0.0, True, False
        self.fsm = StateMachine(self, Locked())


door = Door()
for t in range(6):
    door.player_has_key = t >= 2                       # the key is found partway through
    door.fsm.update(0.25)
    print(f"t={t * 0.25:.2f}s {door.fsm.current.name:8} openness={door.openness:.2f}")
```

Output:

```text
t=0.00s locked   openness=0.00
t=0.25s locked   openness=0.00
  click
t=0.50s closed   openness=0.00
t=0.75s opening  openness=0.00
t=1.00s opening  openness=0.50
t=1.25s open     openness=1.00
```

**7.3**

```python
class TransitionTable:
    def __init__(self, rows):
        self.table = {}
        for src, event, dst in rows:
            if (src, event) in self.table:
                raise ValueError(f"duplicate transition: {src} on {event}")
            self.table[src, event] = dst

    def next_state(self, state, event):
        return self.table.get((state, event), state)


fsm = TransitionTable([
    ("standing", "jump", "jumping"), ("standing", "down", "ducking"),
    ("ducking", "up", "standing"), ("ducking", "jump", "sliding"),
    ("jumping", "apex", "falling"), ("falling", "land", "standing"),
    ("sliding", "slide_done", "ducking"),
])
state = "standing"
for e in ["down", "jump", "slide_done", "up", "jump", "apex", "land"]:
    state = fsm.next_state(state, e)
print("final state:", state)
try:
    TransitionTable([("a", "go", "b"), ("a", "go", "c")])
except ValueError as error:
    print("rejected:", error)
```

Output:

```text
final state: standing
rejected: duplicate transition: a on go
```

**7.4** With the game, the pause menu and an options screen open, `describe()` prints `playing(score=20) > paused > options`: the whole stack, bottom first. Add an `Options` scene whose `handle` pops on its "back" event, and have `Paused.handle` push it on an "options" event.

```python
stack = ["playing(score=20)"]
for action, scene in [("push", "paused"), ("push", "options")]:
    stack.append(scene)
print(" > ".join(stack))
stack.pop()                       # 'back' from options
print(" > ".join(stack))
```

Output:

```text
playing(score=20) > paused > options
playing(score=20) > paused
```

**7.5** Each phase checks only the threshold for the next phase, so a big hit moves one phase per update; the machine then moves again on the next update. Because transitions only go forward, each phase is entered exactly once.

```python
from fsm import State, StateMachine


class Phase(State):
    def enter(self, boss):
        print(f"  enter {self.name} at {boss.health}%")


class Phase1(Phase):
    name = "phase 1"

    def update(self, boss, dt):
        if boss.health < 66:
            return Phase2()


class Phase2(Phase):
    name = "phase 2"

    def update(self, boss, dt):
        if boss.health < 33:
            return Phase3()


class Phase3(Phase):
    name = "phase 3"


class Boss:
    def __init__(self):
        self.health = 100
        self.fsm = StateMachine(self, Phase1())


boss = Boss()
for damage in (30, 50, 0, 10):          # 100 -> 70 -> 20 -> 20 -> 10
    boss.health -= damage
    boss.fsm.update(0.1)
print("final:", boss.fsm.current.name)
```

Output:

```text
  enter phase 1 at 100%
  enter phase 2 at 20%
  enter phase 3 at 20%
final: phase 3
```

### Chapter 8

**8.1**

```python
def point_in_aabb(px, py, box):
    x, y, w, h = box
    return x <= px < x + w and y <= py < y + h


def point_in_circle(px, py, circle):
    cx, cy, r = circle
    return (px - cx) ** 2 + (py - cy) ** 2 <= r * r


buttons = {"play": (200, 80, 120, 30), "options": (200, 120, 120, 30), "quit": (200, 160, 120, 30)}
print("clicked:", [name for name, box in buttons.items() if point_in_aabb(210, 95, box)])
print("inside a round button:", point_in_circle(210, 95, (215, 100, 10)))
```

Output:

```text
clicked: ['play']
inside a round button: True
```

**8.2** If the point is on the same side of all three edges, the three cross products have the same sign. A point exactly on an edge gives a zero; this version counts it as inside.

```python
def cross(o, a, b):
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def point_in_triangle(p, a, b, c):
    d1, d2, d3 = cross(a, b, p), cross(b, c, p), cross(c, a, p)
    has_neg = d1 < 0 or d2 < 0 or d3 < 0
    has_pos = d1 > 0 or d2 > 0 or d3 > 0
    return not (has_neg and has_pos)


tri = ((0, 0), (10, 0), (0, 10))
print(point_in_triangle((2, 2), *tri), point_in_triangle((8, 8), *tri), point_in_triangle((5, 0), *tri))
```

Output:

```text
True False True
```

**8.3** With an unnormalised direction equal to the whole step, t is the fraction of the step at which the ray hits: t = 100/300 ≈ 0.333, between 0 and 1, so the bullet hits the wall this step, at (0, 50) + 0.333 × (300, 0) = (100, 50).

```python
from collide import ray_aabb

t = ray_aabb(0, 50, 300, 0, (100, 0, 20, 80))
print(f"t = {t:.3f}, hit during this step: {0 <= t <= 1}, hit point ({0 + 300 * t:.0f}, 50)")
print("a wall at x = 400 is not reached this step:", ray_aabb(0, 50, 300, 0, (400, 0, 20, 80)))
```

Output:

```text
t = 0.333, hit during this step: True, hit point (100, 50)
a wall at x = 400 is not reached this step: 1.3333333333333333
```

For the far wall `ray_aabb` returns t ≈ 1.33, larger than 1, so the wall is beyond this step's movement.

**8.4** The grid trades two costs. Tiny cells test the fewest pairs, because only circles that nearly touch share a cell, but each circle is written into about nine cells on average here, so building the grid and checking for duplicates becomes the main cost. Huge cells are cheap to fill but put many unrelated circles together, so the pair count climbs towards brute force (500 circles make 124,750 pairs). Cells about the size of a typical object keep both costs small.

```python
import random
from collections import defaultdict
from itertools import combinations

rng = random.Random(42)
circles = [(rng.uniform(0, 1600), rng.uniform(0, 900), rng.uniform(5, 15)) for _ in range(500)]
for cell in (10, 40, 200):
    grid = defaultdict(list)
    for i, (x, y, r) in enumerate(circles):
        for gx in range(int((x - r) // cell), int((x + r) // cell) + 1):
            for gy in range(int((y - r) // cell), int((y + r) // cell) + 1):
                grid[gx, gy].append(i)
    pairs = {tuple(sorted(p)) for m in grid.values() for p in combinations(m, 2)}
    entries = sum(len(m) for m in grid.values())
    print(f"cell {cell:3}: {entries:5} grid entries, {len(pairs):5} pairs tested")
```

Output:

```text
cell  10:  4672 grid entries,   217 pairs tested
cell  40:  1174 grid entries,   579 pairs tested
cell 200:   610 grid entries,  4628 pairs tested
```

**8.5**

```python
PLAYER, ENEMY, BULLET, PICKUP = 1, 2, 4, 8


def should_test(a, b):
    return bool(a["mask"] & b["layer"]) and bool(b["mask"] & a["layer"])


player = {"layer": PLAYER, "mask": ENEMY | PICKUP}
enemy = {"layer": ENEMY, "mask": PLAYER | BULLET}
bullet = {"layer": BULLET, "mask": ENEMY}
coin = {"layer": PICKUP, "mask": PLAYER}
for name, other in [("enemy", enemy), ("player", player), ("coin", coin)]:
    print(f"bullet vs {name:6}: {should_test(bullet, other)}")
```

Output:

```text
bullet vs enemy : True
bullet vs player: False
bullet vs coin  : False
```

### Chapter 9

**9.1** Put the heavier ball on the left, so the normal from b to a points left, (−1, 0). The relative speed along the normal is (3 − (−3)) × (−1) = −6, the total inverse mass is ½ + 1 = 1.5, and the impulse is j = (1 + 1) × 6 / 1.5 = 8. Ball a changes velocity by −8 × ½ = −4 (to −1), and ball b by +8 × 1 (to +5). Momentum: 2 × 3 + 1 × (−3) = 3 before and 2 × (−1) + 1 × 5 = 3 after. Kinetic energy: ½·2·9 + ½·1·9 = 13.5 before and ½·2·1 + ½·1·25 = 13.5 after.

```python
from impulse import body, momentum, resolve

a, b = body(0.0, 3.0, 2), body(1.9, -3.0, 1)       # overlapping by 0.1 (both radius 1)
ke = lambda *bs: sum(0.5 / x["inv_mass"] * x["vx"] ** 2 for x in bs)
print(f"before: momentum {momentum(a, b):.1f}, kinetic energy {ke(a, b):.1f}")
resolve(a, b, -1.0, 0.0, 0.1, restitution=1.0)
print(f"after:  a.vx {a['vx']:.1f}, b.vx {b['vx']:.1f}, momentum {momentum(a, b):.1f}, "
      f"kinetic energy {ke(a, b):.1f}")
```

Output:

```text
before: momentum 3.0, kinetic energy 13.5
after:  a.vx -1.0, b.vx 5.0, momentum 3.0, kinetic energy 13.5
```

**9.2** The height after each bounce is v² / (2g), where v is the speed leaving the floor. Each bounce multiplies that speed by e, so it multiplies the height by e² = 0.36. The simulated ratios are close to 0.36 rather than exact, because a fixed step lands a little below the floor before the bounce is detected.

```python
G, E, STEP = 900.0, 0.6, 1 / 120
y, vy = 100.0, 0.0                       # height above the floor, upward speed
peaks, rising = [], False
for _ in range(int(5 / STEP)):
    vy -= G * STEP                       # semi-implicit Euler (Section 2.6)
    y += vy * STEP
    if y < 0:
        y, vy, rising = 0.0, -vy * E, True
    elif rising and vy <= 0:             # the top of a bounce
        peaks.append(y)
        rising = False
    if len(peaks) == 3:
        break
print("bounce heights:", [round(h, 1) for h in peaks])
print("ratios:", [round(peaks[i + 1] / peaks[i], 3) for i in range(2)], " e squared:", E * E)
```

Output:

```text
bounce heights: [35.4, 12.2, 4.0]
ratios: [0.344, 0.328]  e squared: 0.36
```

**9.3** The friction impulse acts along the surface, against the sliding. It tries to stop the tangential motion completely, but it may not be larger than μ times the normal impulse, which is the "Coulomb" limit. Because the normal impulse each step equals the weight times the step, the box slows by about μg per second, so it should stop after v / (μg) seconds: 0.28 s for μ = 0.8 and 2.2 s for μ = 0.1.

```python
import math


def resolve_with_friction(a, b, nx, ny, depth, restitution=0.0, mu=0.5, correction=0.8):
    total = a["inv_mass"] + b["inv_mass"]
    if total == 0:
        return
    share = depth * correction / total
    for body, sign in ((a, 1), (b, -1)):
        body["x"] += sign * nx * share * body["inv_mass"]
        body["y"] += sign * ny * share * body["inv_mass"]
    rvx, rvy = a["vx"] - b["vx"], a["vy"] - b["vy"]
    v_rel = rvx * nx + rvy * ny
    if v_rel > 0:
        return
    j = -(1 + restitution) * v_rel / total
    # tangent: the part of the relative velocity that is not along the normal
    tx, ty = rvx - v_rel * nx, rvy - v_rel * ny
    length = math.hypot(tx, ty)
    jt = 0.0
    if length > 1e-9:
        tx, ty = tx / length, ty / length
        jt = -(rvx * tx + rvy * ty) / total       # the impulse that would stop the sliding
        jt = max(-mu * j, min(mu * j, jt))        # Coulomb limit
    for body, sign in ((a, 1), (b, -1)):
        body["vx"] += sign * (nx * j + tx * jt) * body["inv_mass"]
        body["vy"] += sign * (ny * j + ty * jt) * body["inv_mass"]


G, STEP, FLOOR = 900.0, 1 / 120, 100.0
for mu in (0.8, 0.1):
    box = {"x": 0.0, "y": FLOOR, "vx": 200.0, "vy": 0.0, "inv_mass": 1.0}
    floor = {"x": 0.0, "y": 0.0, "vx": 0.0, "vy": 0.0, "inv_mass": 0.0}
    t = 0.0
    while box["vx"] > 0.01 and t < 5:
        box["vy"] += G * STEP                      # y grows downwards here
        box["x"] += box["vx"] * STEP
        box["y"] += box["vy"] * STEP
        if box["y"] > FLOOR:                       # resting on the floor: normal points up
            resolve_with_friction(box, floor, 0.0, -1.0, box["y"] - FLOOR, mu=mu)
        t += STEP
    print(f"mu {mu}: stopped after {t:.2f} s, slid {box['x']:.0f} px")
```

Output:

```text
mu 0.8: stopped after 0.28 s, slid 29 px
mu 0.1: stopped after 2.22 s, slid 223 px
```

The simulated times match v / (μg), and the distances are close to v² / (2μg), which predicts 28 px and 222 px.

**9.4** The jump height is v² / (2g) = 250² / 1800 ≈ 34.7 pixels. A one-tile ledge is 16 pixels high, so the feet clear it easily. A three-tile ledge is 48 pixels high, which is more than the jump can reach, so the player keeps jumping against the wall. The code repeats the `Player` class from Section 9.7 with a level that can be rebuilt for each ledge height.

```python
TILE, GRAVITY, STEP = 16, 900.0, 1 / 60


def make_level(ledge_tiles):
    rows = []
    for row in range(6):
        if row == 5:
            rows.append("#" * 20)                                  # the floor
        elif row >= 5 - ledge_tiles:
            rows.append("." * 8 + "#" * 12)                        # the ledge, from column 8
        else:
            rows.append("." * 20)
    return rows


def solid_tiles_near(level, x, y, w, h):
    for row in range(int(y // TILE), int((y + h) // TILE) + 1):
        for col in range(int(x // TILE), int((x + w) // TILE) + 1):
            if 0 <= row < len(level) and 0 <= col < len(level[0]) and level[row][col] == "#":
                yield (col * TILE, row * TILE, TILE, TILE)


def overlaps(x, y, w, h, t):
    tx, ty, tw, th = t
    return x < tx + tw and tx < x + w and y < ty + th and ty < y + h


class Player:
    W, H = 12, 14

    def __init__(self, level, x, y):
        self.level, self.x, self.y, self.vx, self.vy = level, x, y, 0.0, 0.0
        self.on_ground = False

    def move(self, dt):
        self.x += self.vx * dt
        for t in solid_tiles_near(self.level, self.x, self.y, self.W, self.H):
            if overlaps(self.x, self.y, self.W, self.H, t):
                self.x = t[0] - self.W if self.vx > 0 else t[0] + t[2]
                self.vx = 0.0
        self.y += self.vy * dt
        self.on_ground = False
        for t in solid_tiles_near(self.level, self.x, self.y, self.W, self.H):
            if overlaps(self.x, self.y, self.W, self.H, t):
                if self.vy > 0:
                    self.y, self.on_ground = t[1] - self.H, True
                elif self.vy < 0:
                    self.y = t[1] + t[3]
                self.vy = 0.0


print(f"jump height: {250 ** 2 / (2 * GRAVITY):.1f} px")
for ledge in (1, 3):
    level = make_level(ledge)
    p = Player(level, 20, 5 * TILE - Player.H)
    for _ in range(120):                                       # two seconds
        p.vx = 120.0
        near_wall = 0 <= 8 * TILE - (p.x + p.W) < 30
        if p.on_ground and near_wall:
            p.vy = -250.0                                      # jump
        p.vy += GRAVITY * STEP
        p.move(STEP)
    top = (5 - ledge) * TILE
    standing_on_ledge = p.on_ground and p.y + p.H == top
    print(f"{ledge}-tile ledge (top at y={top}): player at x={p.x:5.1f}, standing on the ledge: {standing_on_ledge}")
```

Output:

```text
jump height: 34.7 px
1-tile ledge (top at y=64): player at x=260.0, standing on the ledge: True
3-tile ledge (top at y=32): player at x=116.0, standing on the ledge: False
```

**9.5** The spatial hash version puts each ball into the cells its box covers and tests only pairs that share a cell, skipping repeats with a set. Both versions must find the same contacts, which the code checks. To keep the run short it times 60 steps of the collision pass rather than 300; the ratios between the versions do not depend on the number of steps.

```python
import math
import random
import time
from collections import defaultdict
from itertools import combinations


def make_balls(n, seed=3):
    rng = random.Random(seed)
    return [(rng.uniform(0, 640), rng.uniform(0, 360), rng.uniform(4, 9)) for _ in range(n)]


def touching(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1]) < a[2] + b[2]


def contacts_every_pair(balls):
    return {(i, j) for i, j in combinations(range(len(balls)), 2) if touching(balls[i], balls[j])}


def contacts_hashed(balls, cell=20):
    grid = defaultdict(list)
    for i, (x, y, r) in enumerate(balls):
        for gx in range(int((x - r) // cell), int((x + r) // cell) + 1):
            for gy in range(int((y - r) // cell), int((y + r) // cell) + 1):
                grid[gx, gy].append(i)
    found = set()
    for members in grid.values():
        for i, j in combinations(members, 2):
            if (i, j) not in found and touching(balls[i], balls[j]):
                found.add((i, j))
    return found


results = {}
for n in (25, 100, 400):
    balls = make_balls(n)
    same = contacts_every_pair(balls) == contacts_hashed(balls)
    for name, fn in (("pairs", contacts_every_pair), ("hash", contacts_hashed)):
        start = time.perf_counter()
        for _ in range(60):
            fn(balls)
        results[n, name] = time.perf_counter() - start
    print(f"{n:3} balls: same contacts found: {same}")
print("hash faster at 400 balls:", results[400, "hash"] < results[400, "pairs"])
print("pairs grows more than 100x from 25 to 400 balls:",
      results[400, "pairs"] / results[25, "pairs"] > 100)
```

Output:

```text
 25 balls: same contacts found: True
100 balls: same contacts found: True
400 balls: same contacts found: True
hash faster at 400 balls: True
pairs grows more than 100x from 25 to 400 balls: True
```

On the machine used for this book, 60 steps took about 3 ms with every pair and 2 ms with the hash at 25 balls, 61 ms and 8 ms at 100 balls, and 790 ms and 32 ms at 400 balls. Every-pair time grows with the square of the number of balls (16 times the balls, about 240 times the time), while the hash grows roughly in proportion. At 25 balls the difference hardly matters; at 400 the hash is about 25 times faster.

### Chapter 10

**10.1** World to screen is (wx − x) × zoom + half the view: (520 − 500) × 2 + 320 = 360 and (280 − 300) × 2 + 180 = 140. Under the top-left corner is (0 − 320) / 2 + 500 = 340 and (0 − 180) / 2 + 300 = 210.

```python
from camera import Camera2D

cam = Camera2D(640, 360, x=500, y=300, zoom=2)
print("world (520, 280) appears at", cam.world_to_screen(520, 280))
print("a click at (0, 0) is world point", cam.screen_to_world(0, 0))
for p in [(520, 280), (0, 0), (1234.5, -77.25)]:
    back = cam.screen_to_world(*cam.world_to_screen(*p))
    print(p, "->", back, "round trip ok:", all(abs(u - v) < 1e-9 for u, v in zip(p, back)))
```

Output:

```text
world (520, 280) appears at (360.0, 140.0)
a click at (0, 0) is world point (340.0, 210.0)
(520, 280) -> (520.0, 280.0) round trip ok: True
(0, 0) -> (0.0, 0.0) round trip ok: True
(1234.5, -77.25) -> (1234.5, -77.25) round trip ok: True
```

**10.2** While the player runs at 200 pixels per second, the look-ahead target is 60 pixels in front. Smoothing the look-ahead separately stops the camera from lurching forward the moment the player starts or stops, so the lead builds up and fades out over about half a second.

```python
import math

from camera import Camera2D

cam = Camera2D(320, 180, x=100, y=100)
dt, player_x, look = 1 / 60, 100.0, 0.0
for frame in range(1, 61):
    vx = 200.0 if frame <= 30 else 0.0
    player_x += vx * dt
    look += (vx * 0.3 - look) * (1 - math.exp(-4 * dt))        # smoothed look-ahead
    cam.follow(player_x + look, 100, dt, rate=8.0)
    if frame % 10 == 0:
        print(f"frame {frame:2}: player {player_x:6.1f}  camera {cam.x:6.1f}  "
              f"camera ahead by {cam.x - player_x:5.1f}")
```

Output:

```text
frame 10: player  133.3  camera  131.3  camera ahead by  -2.0
frame 20: player  166.7  camera  178.2  camera ahead by  11.5
frame 30: player  200.0  camera  222.4  camera ahead by  22.4
frame 40: player  200.0  camera  231.0  camera ahead by  31.0
frame 50: player  200.0  camera  221.0  camera ahead by  21.0
frame 60: player  200.0  camera  212.2  camera ahead by  12.2
```

Compared with the dead-zone example in Section 10.2, where the player ran towards the edge of the screen, here the camera moves ahead of the player, so the player sees more of what is coming.

**10.3** Find the world point under the screen position, change the zoom, find the world point now under that position, and move the camera by the difference.

```python
from camera import Camera2D


def zoom_at(cam, sx, sy, new_zoom):
    before = cam.screen_to_world(sx, sy)
    cam.zoom = new_zoom
    after = cam.screen_to_world(sx, sy)
    cam.x += before[0] - after[0]
    cam.y += before[1] - after[1]


cam = Camera2D(640, 360, x=400, y=200, zoom=1)
mouse = (500, 90)
before = cam.screen_to_world(*mouse)
zoom_at(cam, *mouse, 2.5)
after = cam.screen_to_world(*mouse)
print("under the mouse before:", before, " after:", tuple(round(v, 9) for v in after))
print("camera moved to", (round(cam.x, 2), round(cam.y, 2)), "zoom", cam.zoom)
```

Output:

```text
under the mouse before: (580.0, 110.0)  after: (580.0, 110.0)
camera moved to (508.0, 146.0) zoom 2.5
```

**10.4** With trauma cubed, small amounts of trauma give much smaller offsets, so the shake is just as violent at the start but dies away sooner and more sharply. It reads as a harder, shorter hit. Squared gives a longer, softer tail.

```python
import math

from camera import Camera2D


class Shake:
    def __init__(self, power, max_offset=12.0, decay=1.5):
        self.power, self.trauma, self.max_offset, self.decay, self.time = power, 0.0, max_offset, decay, 0.0

    def update(self, cam, dt):
        self.time += dt
        self.trauma = max(0.0, self.trauma - self.decay * dt)
        amount = self.trauma ** self.power
        cam.shake_x = self.max_offset * amount * (math.sin(self.time * 37.0) * 0.6 + math.sin(self.time * 71.0 + 1.3) * 0.4)
        cam.shake_y = self.max_offset * amount * (math.sin(self.time * 43.0 + 2.1) * 0.6 + math.sin(self.time * 89.0 + 0.4) * 0.4)


print("largest offset in each sixth of a second (px):")
for power in (2, 3):
    cam, shake = Camera2D(320, 180), Shake(power)
    shake.trauma = 0.8
    row = []
    for window in range(6):
        biggest = 0.0
        for _ in range(10):
            shake.update(cam, 1 / 60)
            biggest = max(biggest, abs(cam.shake_x), abs(cam.shake_y))
        row.append(f"{biggest:5.2f}")
    print(f"trauma ** {power}:", " ".join(row))
```

Output:

```text
largest offset in each sixth of a second (px):
trauma ** 2:  5.89  2.45  0.62  0.00  0.00  0.00
trauma ** 3:  4.27  1.22  0.16  0.00  0.00  0.00
```

**10.5** The focal length is (360 / 2) / tan(30°) ≈ 311.77 pixels. An object of height h at distance z is focal × h / z pixels tall, so 311.77 × 1.8 / z = 100 gives z = 311.77 × 1.8 / 100 ≈ 5.61 metres.

```python
import math


def project(x, y, z, fov_deg=60, screen_w=640, screen_h=360):
    focal = (screen_h / 2) / math.tan(math.radians(fov_deg) / 2)
    return screen_w / 2 + focal * x / z, screen_h / 2 - focal * y / z


focal = 180 / math.tan(math.radians(30))
z = focal * 1.8 / 100
feet, head = project(0, 0, z), project(0, 1.8, z)
print(f"focal length {focal:.2f} px, distance {z:.2f} m, height on screen {feet[1] - head[1]:.1f} px")
```

Output:

```text
focal length 311.77 px, distance 5.61 m, height on screen 100.0 px
```

### Chapter 11

**11.1**

```python
def over_black(rgb, alpha):
    return tuple(round(c * alpha / 255 + 0 * (1 - alpha / 255)) for c in rgb)


print("blue at alpha 128 over black:", over_black((0, 0, 255), 128))
print("orange at alpha 64 over black:", over_black((255, 160, 0), 64))
```

Output:

```text
blue at alpha 128 over black: (0, 0, 128)
orange at alpha 64 over black: (64, 40, 0)
```

The first result matches the pixel (0, 0, 128) that pygame produced at (60, 40) in Section 11.1.

**11.2** Add up the durations until the running total passes the time within the loop.

```python
def frame_index_timed(time_s, durations, loop=True):
    total = sum(durations)
    t = time_s % total if loop else min(time_s, total - 1e-9)
    for i, d in enumerate(durations):
        if t < d:
            return i
        t -= d
    return len(durations) - 1


walk = [0.1, 0.1, 0.3, 0.1]
print([frame_index_timed(round(k * 0.05, 2), walk) for k in range(21)])
```

Output:

```text
[0, 0, 1, 1, 2, 2, 2, 2, 2, 2, 3, 3, 0, 0, 0, 1, 2, 2, 2, 2, 2]
```

The third frame (index 2) is held for six samples, 0.3 seconds, in each 0.6-second cycle. The `round` keeps sums like 0.05 × 3 from landing just below a frame boundary.

**11.3** Sort the sprites by their y position (their feet) before drawing, so lower sprites are drawn last and appear in front.

```python
import pygame

from sprites import AnimatedSprite, make_sheet

pygame.init()
sheet = make_sheet()
a, b = AnimatedSprite(sheet, 4, fps=10), AnimatedSprite(sheet, 4, fps=10)
a.name, b.name = "guard", "follower"
a.x, a.y = 160, 100
screen = pygame.Surface((320, 180))
for step in range(5):
    b.x, b.y = 150 + step * 5, 80 + step * 10          # the follower walks down past the guard
    order = sorted([a, b], key=lambda s: s.y)
    for s in order:
        s.draw(screen)
    print(f"follower y={b.y:3}: drawn first -> last: {[s.name for s in order]}")
```

Output:

```text
follower y= 80: drawn first -> last: ['follower', 'guard']
follower y= 90: drawn first -> last: ['follower', 'guard']
follower y=100: drawn first -> last: ['guard', 'follower']
follower y=110: drawn first -> last: ['guard', 'follower']
follower y=120: drawn first -> last: ['guard', 'follower']
```

When the two have the same y, `sorted` keeps their original order, which avoids flicker as long as the list order stays the same between frames.

**11.4** The pool is a fixed list of particle objects with an `alive` flag. Emitting takes the first dead particle; when all 300 are alive, new particles are simply not emitted.

```python
import random


class Particle:
    __slots__ = ("alive", "x", "y", "vx", "vy", "age", "size")

    def __init__(self):
        self.alive = False


class ParticlePool:
    def __init__(self, size=300, lifetime=1.0, gravity=400.0, seed=1):
        self.items = [Particle() for _ in range(size)]
        self.lifetime, self.gravity, self.rng = lifetime, gravity, random.Random(seed)

    def emit(self, x, y, count):
        for p in self.items:
            if count == 0:
                return
            if not p.alive:
                p.alive, p.x, p.y, p.age = True, x, y, 0.0
                p.vx, p.vy = self.rng.uniform(-80, 80), self.rng.uniform(-200, -50)
                p.size = 4.0
                count -= 1

    def update(self, dt):
        for p in self.items:
            if p.alive:
                p.age += dt
                if p.age >= self.lifetime:
                    p.alive = False                          # back to the pool
                    continue
                p.vy += self.gravity * dt
                p.x += p.vx * dt
                p.y += p.vy * dt
                p.size = 4.0 * (1 - p.age / self.lifetime)   # shrink over the lifetime

    def live(self):
        return sum(p.alive for p in self.items)


pool = ParticlePool()
counts = []
for frame in range(1, 121):
    pool.emit(160, 90, 5)
    pool.update(1 / 60)
    counts.append(pool.live())
print("first ten frames:", counts[:10])
print("after two seconds:", counts[-1], "live (the pool holds 300)")
```

Output:

```text
first ten frames: [5, 10, 15, 20, 25, 30, 35, 40, 45, 50]
after two seconds: 295 live (the pool holds 300)
```

Five particles a frame for a one-second lifetime means about 300 alive at once, so this emitter almost exactly fills the pool; a faster emitter would need a bigger pool or would drop particles.

**11.5** The off-screen version keeps every pixel the same size: each low-resolution pixel becomes a sharp 3×3 block, so pixel art stays crisp and consistent. Drawing at full size with bigger shapes gives smooth diagonals and circles at the high resolution, which mixes fine and coarse pixels and no longer looks like pixel art. The off-screen surface is better for pixel art; drawing at full resolution is better for smooth vector-style games. The check below confirms the scaled image is made of 3×3 blocks.

```python
import pygame

pygame.init()
small = pygame.Surface((320, 180))
small.fill((20, 22, 30))
pygame.draw.circle(small, (240, 170, 80), (160, 90), 20)
pygame.draw.line(small, (120, 200, 255), (10, 170), (310, 10))
big = pygame.transform.scale(small, (960, 540))       # nearest-neighbour: blocky, sharp

sharp = all(len({tuple(big.get_at((3 * x + dx, 3 * y + dy))) for dx in range(3) for dy in range(3)}) == 1
            for x in range(0, 320, 7) for y in range(0, 180, 7))
print("scaled size:", big.get_size(), "| every sampled pixel is a 3x3 block:", sharp)
```

Output:

```text
scaled size: (960, 540) | every sampled pixel is a 3x3 block: True
```

`pygame.transform.scale` copies pixels without blending them, which is what pixel art needs; `pygame.transform.smoothscale` would blur the blocks.

### Chapter 12

**12.1** Bytes = seconds × samples per second × bytes per sample × channels.

```python
mono = 60 * 48_000 * 2 * 1
stereo = 60 * 44_100 * 2 * 2
print(f"16-bit mono, 48 kHz:     {mono:,} bytes ({mono / 2**20:.1f} MiB)")
print(f"16-bit stereo, 44.1 kHz: {stereo:,} bytes ({stereo / 2**20:.1f} MiB)")
```

Output:

```text
16-bit mono, 48 kHz:     5,760,000 bytes (5.5 MiB)
16-bit stereo, 44.1 kHz: 10,584,000 bytes (10.1 MiB)
```

**12.2** Joining two arrays plays one note after the other. For a sweep, you cannot just put a changing frequency into sin(2π f t): the phase must be added up sample by sample, or the pitch jumps around. The code keeps a running phase.

```python
import array
import math

import pygame

from synth import RATE, tone


def sweep(f0, f1, seconds, volume=0.5, fade=0.01):
    n, fade_n = int(RATE * seconds), int(RATE * fade)
    samples, phase = array.array("h"), 0.0
    for i in range(n):
        freq = f0 + (f1 - f0) * i / n                      # falls steadily from f0 to f1
        phase += 2 * math.pi * freq / RATE
        envelope = min(1.0, i / fade_n, (n - i) / fade_n)
        samples.append(int(volume * envelope * 32767 * math.sin(phase)))
    return samples


pygame.mixer.pre_init(RATE, -16, 1)
pygame.init()
coin = tone(988, 0.08) + tone(1319, 0.2)
hurt = sweep(600, 150, 0.25)
for name, samples in (("coin", coin), ("hurt", hurt)):
    sound = pygame.mixer.Sound(buffer=samples)
    print(f"{name}: {len(samples)} samples, {sound.get_length():.3f} s, playing: {sound.play() is not None}")
```

Output:

```text
coin: 12348 samples, 0.280 s, playing: True
hurt: 11025 samples, 0.250 s, playing: True
```

**12.3** Pick from the variants that are not the last one. With only one variant there is no choice, so return it.

```python
import random

rng = random.Random(5)


def pick_variant(variants, last):
    choices = [v for v in variants if v != last] or variants
    return rng.choice(choices)


picks, last = [], None
for _ in range(20):
    last = pick_variant(["step1", "step2", "step3"], last)
    picks.append(last[-1])
print("picks:", " ".join(picks))
print("never the same twice in a row:", all(a != b for a, b in zip(picks, picks[1:])))
```

Output:

```text
picks: 3 2 3 1 3 1 2 1 2 3 2 1 3 1 2 1 2 3 2 1
never the same twice in a row: True
```

**12.4** Sound pressure falls with distance as 1/r, which is 6 dB quieter for each doubling, so the inverse curve sounds more natural: loud close up with a long, quiet tail. It never reaches zero by itself, though, so it needs the cut at `max_dist`, which makes the sound vanish suddenly from 0.125 to 0. The linear curve is easier to control: it reaches zero exactly at `max_dist`, and a designer can predict its value at any distance.

```python
def linear(d, min_dist=100.0, max_dist=800.0):
    if d >= max_dist:
        return 0.0
    return 1.0 if d <= min_dist else 1.0 - (d - min_dist) / (max_dist - min_dist)


def inverse(d, min_dist=100.0, max_dist=800.0):
    if d >= max_dist:
        return 0.0
    return 1.0 if d <= min_dist else min_dist / d


for d in (100, 200, 400, 799, 800):
    print(f"{d:3} px: linear {linear(d):.3f}  inverse {inverse(d):.3f}")
```

Output:

```text
100 px: linear 1.000  inverse 1.000
200 px: linear 0.857  inverse 0.500
400 px: linear 0.571  inverse 0.250
799 px: linear 0.001  inverse 0.125
800 px: linear 0.000  inverse 0.000
```

**12.5** While a voice plays, the target is the base volume times the gain for −12 dB (about 0.25); otherwise it is the base volume. Fading in decibels rather than in raw gain makes the change sound even.

```python
def db_to_gain(db):
    return 10 ** (db / 20)


def music_volume(base, voice_playing, t_since_change, fade=0.3, duck_db=-12):
    progress = min(1.0, t_since_change / fade)
    start_db, end_db = (0.0, duck_db) if voice_playing else (duck_db, 0.0)
    return base * db_to_gain(start_db + (end_db - start_db) * progress)


for t in (0.0, 0.1, 0.2, 0.3, 1.0):
    print(f"{t:.1f} s after the voice starts: {music_volume(0.8, True, t):.3f}")
for t in (0.0, 0.15, 0.3):
    print(f"{t:.2f} s after it ends:        {music_volume(0.8, False, t):.3f}")
```

Output:

```text
0.0 s after the voice starts: 0.800
0.1 s after the voice starts: 0.505
0.2 s after the voice starts: 0.318
0.3 s after the voice starts: 0.201
1.0 s after the voice starts: 0.201
0.00 s after it ends:        0.201
0.15 s after it ends:        0.401
0.30 s after it ends:        0.800
```

A real game also needs to know when a change happened. Store the time when the voice line starts or stops, and pass the difference as `t_since_change`. If a new line starts during the fade back up, start the new fade from the current volume rather than from full volume.

### Chapter 13

**13.1** A silent placeholder is a short buffer of zeros: the game keeps running, and the warning names the missing file.

```python
import array
import math
import wave
from pathlib import Path

import pygame

from assets import Assets


class SoundAssets(Assets):
    def __init__(self, root):
        super().__init__(root)
        self._sounds = {}

    def sound(self, name):
        if name not in self._sounds:
            path = self.root / "sounds" / name
            try:
                self._sounds[name] = pygame.mixer.Sound(str(path))
                self.disk_loads += 1
            except (FileNotFoundError, pygame.error):
                print(f"warning: missing sound {path.name}, using silence")
                self._sounds[name] = pygame.mixer.Sound(buffer=bytes(4410 * 2))   # 0.1 s of silence
        return self._sounds[name]


pygame.mixer.pre_init(44100, -16, 1)
pygame.init()
Path("assets/sounds").mkdir(parents=True, exist_ok=True)
with wave.open("assets/sounds/beep.wav", "wb") as f:          # make a file to load
    f.setnchannels(1)
    f.setsampwidth(2)
    f.setframerate(44100)
    f.writeframes(array.array("h", (int(8000 * math.sin(i / 10)) for i in range(4410))).tobytes())

assets = SoundAssets("assets")
a, b = assets.sound("beep.wav"), assets.sound("beep.wav")
print("same object:", a is b, "| disk loads:", assets.disk_loads, "| length:", round(a.get_length(), 2), "s")
missing = assets.sound("explosion.wav")
print("placeholder length:", round(missing.get_length(), 2), "s")
```

Output:

```text
same object: True | disk loads: 1 | length: 0.1 s
warning: missing sound explosion.wav, using silence
placeholder length: 0.1 s
```

**13.2** Check the drops after the other fields, against the names in the items file. The function returns errors in the same form as `load_enemy_types`, so it can add to the same list.

```python
import json

ITEMS_JSON = '{"coin": {"value": 1}, "gem": {"value": 10}, "potion": {"heal": 5}}'
ENEMIES_JSON = """
{
  "slime": {"health": 3, "drops": ["coin"]},
  "bat":   {"health": 1},
  "golem": {"health": 20, "drops": ["gem", "hammer", "potion"]},
  "imp":   {"health": 2, "drops": "coin"}
}
"""


def check_drops(enemies, items, source="enemies.json"):
    errors = []
    for name, spec in enemies.items():
        drops = spec.get("drops", [])                      # optional: no drops is fine
        if not isinstance(drops, list):
            errors.append(f"{source}: '{name}'.drops must be a list")
            continue
        for item in drops:
            if item not in items:
                errors.append(f"{source}: '{name}' drops unknown item {item!r}")
    return errors


for problem in check_drops(json.loads(ENEMIES_JSON), json.loads(ITEMS_JSON)):
    print("ERROR", problem)
```

Output:

```text
ERROR enemies.json: 'golem' drops unknown item 'hammer'
ERROR enemies.json: 'imp'.drops must be a list
```

**13.3** Version 4 reuses the existing steps for versions 1 to 3, then adds its own. A level name like `"forest"` has no stage number, so it becomes stage 1; a name like `"caves-3"` keeps its number.

```python
import saves


def migrate_v4(payload):
    if payload["version"] < 3:
        payload = saves.migrate(payload)                      # v1 -> v2 -> v3
    if payload["version"] == 3:                               # v4: settings_hash, world + stage
        payload["settings_hash"] = ""
        world, _, stage = payload.pop("level").partition("-")
        payload["world"], payload["stage"] = world, int(stage or 1)
        payload["version"] = 4
    return payload


old = {"version": 1, "level": "forest", "hp": 7, "score": 300}
print(migrate_v4(dict(old)))
print(migrate_v4({"version": 3, "level": "caves-3", "health": 5, "coins": 12, "score": 900}))
```

Output:

```text
{'version': 4, 'score': 300, 'coins': 0, 'health': 7, 'settings_hash': '', 'world': 'forest', 'stage': 1}
{'version': 4, 'health': 5, 'coins': 12, 'score': 900, 'settings_hash': '', 'world': 'caves', 'stage': 3}
```

In a real game `CURRENT_VERSION` would become 4 and these steps would join the loop in `migrate`, so every older save goes through the same chain.

**13.4** The crash happens while the temporary file is half written, before either `os.replace` call, so the real save file is never touched.

```python
import json
from pathlib import Path

import saves


def save_game_crashing(path, state):
    path = Path(path)
    payload = dict(state, version=saves.CURRENT_VERSION)
    text = json.dumps({"checksum": saves._checksum(payload), "data": payload}, indent=2)
    tmp = path.with_name(path.name + ".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(text[: len(text) // 2])                     # half written ...
        raise RuntimeError("power cut!")                     # ... and the game dies here


Path("crash_demo").mkdir(exist_ok=True)
slot = Path("crash_demo/slot.json")
saves.save_game(slot, {"level": "forest", "health": 9, "coins": 4})
try:
    save_game_crashing(slot, {"level": "volcano", "health": 1, "coins": 99})
except RuntimeError as error:
    print("crash while saving:", error)
data, source = saves.load_game(slot)
print("loaded from", source, "->", data["level"], "health", data["health"])
print("half-written temp file left behind:", slot.with_name("slot.json.tmp").exists())
```

Output:

```text
crash while saving: power cut!
loaded from slot.json -> forest health 9
half-written temp file left behind: True
```

A tidy game deletes any leftover `.tmp` file the next time it saves.

**13.5** Start from the defaults, then copy across only known keys with the right type. Unknown keys from a newer version are ignored, and keys missing from an older file keep their defaults. Key bindings are stored as key names, which are readable in the file and do not depend on pygame's internal numbers.

```python
import json
from pathlib import Path

import pygame

from input_map import DEFAULT_BINDINGS, InputMap


class Settings:
    def __init__(self):
        self.volumes = {"master": 1.0, "music": 0.7, "effects": 0.8}
        self.bindings = {a: list(keys) for a, keys in DEFAULT_BINDINGS.items()}

    def save(self, path):
        names = {a: [pygame.key.name(k) for k in keys] for a, keys in self.bindings.items()}
        Path(path).write_text(json.dumps({"volumes": self.volumes, "bindings": names}, indent=2))

    def load(self, path):
        try:
            data = json.loads(Path(path).read_text())
        except (OSError, ValueError):
            return self                                         # no file yet: defaults
        for name, value in data.get("volumes", {}).items():
            if name in self.volumes and isinstance(value, (int, float)):
                self.volumes[name] = min(1.0, max(0.0, float(value)))
        for action, names in data.get("bindings", {}).items():
            if action in self.bindings and isinstance(names, list):
                try:
                    self.bindings[action] = [pygame.key.key_code(n) for n in names]
                except ValueError:
                    pass                                         # an unknown key name: keep the default
        return self


pygame.init()
older = {"volumes": {"master": 0.5}, "bindings": {"jump": ["w"]}}
newer = {"volumes": {"music": 0.2, "voice": 0.9}, "bindings": {"dash": ["left shift"]}, "theme": "dark"}
for label, data in (("older file", older), ("newer file", newer)):
    Path("settings.json").write_text(json.dumps(data))
    s = Settings().load("settings.json")
    print(f"{label}: volumes {s.volumes}, jump keys {[pygame.key.name(k) for k in s.bindings['jump']]}")
s.save("settings.json")
controls = InputMap(Settings().load("settings.json").bindings)
print("round trip keeps the bindings:", controls.bindings == s.bindings)
```

Output:

```text
older file: volumes {'master': 0.5, 'music': 0.7, 'effects': 0.8}, jump keys ['w']
newer file: volumes {'master': 1.0, 'music': 0.2, 'effects': 0.8}, jump keys ['space']
round trip keeps the bindings: True
```

### Chapter 14

**14.1** The total is 0.4 + 4.1 + 5.0 + 9.2 + 0.6 = 19.3 ms, which is over the 16.67 ms budget, so the game drops below 60 FPS. Rendering is the largest section, so look there first. A 1 ms margin means a total of at most 15.67 ms, so rendering must shrink by 3.63 ms, from 9.2 ms to about 5.6 ms (about 40 % less), or the savings must come from several sections together.

```python
sections = {"input": 0.4, "ai": 4.1, "physics": 5.0, "render": 9.2, "audio": 0.6}
budget = 1000 / 60
total = sum(sections.values())
cut = total - (budget - 1.0)
print(f"total {total:.1f} ms, budget {budget:.2f} ms, over by {total - budget:.2f} ms")
print(f"largest: {max(sections, key=sections.get)}; cut {cut:.2f} ms -> render {sections['render'] - cut:.2f} ms")
```

Output:

```text
total 19.3 ms, budget 16.67 ms, over by 2.63 ms
largest: render; cut 3.63 ms -> render 5.57 ms
```

**14.2**

```python
import random

from frame_stats import percentile


def report(name, frame_ms, budget=16.7, hitch=33.0):
    avg = sum(frame_ms) / len(frame_ms)
    over = sum(1 for t in frame_ms if t > budget)
    hitches = sum(1 for t in frame_ms if t > hitch)
    print(f"{name:7}: average {avg:5.1f} ms, 99th percentile {percentile(frame_ms, 99):5.1f} ms, "
          f"max {max(frame_ms):5.1f} ms, {over} over budget, {hitches} over {hitch:.0f} ms")


rng = random.Random(7)
steady = [rng.uniform(15.5, 16.5) for _ in range(600)]
spiky = [rng.uniform(12.0, 15.0) for _ in range(600)]
for i in range(0, 600, 60):
    spiky[i] = 80.0
report("steady", steady)
report("spiky", spiky)
```

Output:

```text
steady : average  16.0 ms, 99th percentile  16.5 ms, max  16.5 ms, 0 over budget, 0 over 33 ms
spiky  : average  14.6 ms, 99th percentile  80.0 ms, max  80.0 ms, 10 over budget, 10 over 33 ms
```

The maximum and the count of frames over 33 ms pick out the hitches at once: every one of the ten spikes would show up as a visible stutter, even though the spiky series has the lower average.

**14.3** The integration touches each ball once, so its cost grows in proportion to the number of balls: eight times the balls, about eight times the time. The every-pair collision pass compares each ball with every other, so its cost grows with the square: eight times the balls, about 64 times the time. Timings change from run to run, so the code prints the comparison rather than the times.

```python
import math
import random
import time
from collections import defaultdict
from contextlib import contextmanager

from impulse import resolve


class SectionTimer:
    def __init__(self):
        self.totals = defaultdict(float)

    @contextmanager
    def section(self, name):
        start = time.perf_counter()
        try:
            yield
        finally:
            self.totals[name] += time.perf_counter() - start


def run(n, steps=60, W=640, H=360, step=1 / 120):
    rng = random.Random(3)
    balls = [{"x": rng.uniform(10, W - 10), "y": rng.uniform(10, H - 10), "r": 6.0,
              "vx": rng.uniform(-150, 150), "vy": 0.0, "inv_mass": 1 / 36} for _ in range(n)]
    timer = SectionTimer()
    for _ in range(steps):
        with timer.section("integration"):
            for b in balls:
                b["vy"] += 600 * step
                b["x"] = min(max(b["x"] + b["vx"] * step, b["r"]), W - b["r"])
                b["y"] = min(max(b["y"] + b["vy"] * step, b["r"]), H - b["r"])
        with timer.section("collision"):
            for i in range(n):
                for j in range(i + 1, n):
                    a, c = balls[i], balls[j]
                    dx, dy = a["x"] - c["x"], a["y"] - c["y"]
                    dist = math.hypot(dx, dy)
                    if 0 < dist < a["r"] + c["r"]:
                        resolve(a, c, dx / dist, dy / dist, a["r"] + c["r"] - dist, restitution=0.8)
    return timer.totals


small, large = run(25), run(200)
grow_int = large["integration"] / small["integration"]
grow_col = large["collision"] / small["collision"]
print("collision grows faster than integration:", grow_col > 3 * grow_int)
print("collision takes most of the time at 200 balls:", large["collision"] > 0.8 * sum(large.values()))
```

Output:

```text
collision grows faster than integration: True
collision takes most of the time at 200 balls: True
```

On the machine used for this book, going from 25 to 200 balls made the integration about 7 times slower and the collision pass about 60 times slower, close to the 8 and 64 that the reasoning predicts.

**14.4** Put the enemies into a grid of 64-pixel cells once per frame. For each player, search the rings of cells around it, one ring further each time. Once an enemy has been found, keep going only until the ring is farther away than the best distance so far, because a closer enemy could still sit just over a cell edge.

```python
import cProfile
import io
import math
import pstats
from collections import defaultdict


def distance_sq(a, b):
    return (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2


def nearest_enemy_slow(player, enemies):
    return min(enemies, key=lambda e: distance_sq(player, e))


def build_grid(enemies, cell=64):
    grid = defaultdict(list)
    for e in enemies:
        grid[int(e[0] // cell), int(e[1] // cell)].append(e)
    return grid


def nearest_enemy_grid(player, grid, cell=64, max_ring=20):
    cx, cy = int(player[0] // cell), int(player[1] // cell)
    best, best_d = None, math.inf
    for ring in range(max_ring + 1):
        if best is not None and (ring - 1) * cell > math.sqrt(best_d):
            break                                        # nothing in this ring can be closer
        for gx in range(cx - ring, cx + ring + 1):
            for gy in range(cy - ring, cy + ring + 1):
                if max(abs(gx - cx), abs(gy - cy)) != ring:
                    continue                             # only the cells on this ring
                for e in grid.get((gx, gy), ()):
                    d = distance_sq(player, e)
                    if d < best_d:
                        best, best_d = e, d
    return best


players = [(i * 3.0, i * 2.0) for i in range(50)]
enemies = [(i * 7.0 % 640, i * 11.0 % 360) for i in range(400)]


def slow_frames():
    for _ in range(10):
        [nearest_enemy_slow(p, enemies) for p in players]


def grid_frames():
    for _ in range(10):
        grid = build_grid(enemies)
        [nearest_enemy_grid(p, grid) for p in players]


for label, fn in (("every enemy", slow_frames), ("grid", grid_frames)):
    profiler = cProfile.Profile()
    profiler.runcall(fn)
    stats = pstats.Stats(profiler, stream=io.StringIO())
    calls = sum(s[0] for f, s in stats.stats.items() if f[2] == "distance_sq")
    print(f"{label:11}: distance_sq called {calls:6} times")
grid = build_grid(enemies)
print("same nearest enemy for every player:",
      all(distance_sq(p, nearest_enemy_slow(p, enemies)) == distance_sq(p, nearest_enemy_grid(p, grid)) for p in players))
```

Output:

```text
every enemy: distance_sq called 200000 times
grid       : distance_sq called  25320 times
same nearest enemy for every player: True
```

The check compares distances rather than enemies, because two enemies at exactly the same distance are both correct answers.

**14.5** In the NumPy version each property is one array, the update is a few whole-array operations, and dead particles are removed with a boolean mask. The comparison times 20 frames at each size and prints whether NumPy wins, because the times themselves change from run to run.

```python
import random
import time

import numpy as np


def list_frame(ps, dt, gravity=400.0, lifetime=1.0):
    alive = []
    for p in ps:
        p[5] += dt
        if p[5] < lifetime:
            p[3] += gravity * dt
            p[0] += p[2] * dt
            p[1] += p[3] * dt
            alive.append(p)
    return alive


def numpy_frame(pos, vel, age, dt, gravity=400.0, lifetime=1.0):
    age += dt
    keep = age < lifetime                                 # boolean mask
    pos, vel, age = pos[keep], vel[keep], age[keep]
    vel[:, 1] += gravity * dt
    pos += vel * dt
    return pos, vel, age


faster, same_count = {}, {}
for n in (300, 3000, 30000):
    rng = random.Random(1)
    ps = [[0.0, 0.0, rng.uniform(-80, 80), rng.uniform(-200, -50), 0, rng.uniform(0, 1)] for _ in range(n)]
    pos = np.array([[p[0], p[1]] for p in ps])
    vel = np.array([[p[2], p[3]] for p in ps])
    age = np.array([p[5] for p in ps])
    start = time.perf_counter()
    for _ in range(20):
        ps = list_frame(ps, 1 / 60)
    t_list = time.perf_counter() - start
    start = time.perf_counter()
    for _ in range(20):
        pos, vel, age = numpy_frame(pos, vel, age, 1 / 60)
    t_numpy = time.perf_counter() - start
    faster[n], same_count[n] = t_numpy / t_list, len(ps) == len(age)
    print(f"{n:5} particles: same survivors {same_count[n]}")
print("NumPy faster at 3000 and 30000:", faster[3000] < 1 and faster[30000] < 1)
```

Output:

```text
  300 particles: same survivors True
 3000 particles: same survivors True
30000 particles: same survivors True
NumPy faster at 3000 and 30000: True
```

On the machine used for this book, NumPy was about four to five times faster at 3000 and 30,000 particles. At 300 it was sometimes slightly faster and sometimes slower than the list version, because every NumPy call has a fixed cost that a small array cannot repay. The gain here is smaller than the hundredfold speed-up in Section 14.4, because each frame makes new arrays when the mask removes dead particles; keeping fixed-size arrays with an `alive` mask, and reusing them, would close more of the gap.

### Chapter 15

**15.1** Load the file, check it against the keys and types of the built-in `SETTINGS`, and fall back to the built-in values with a message if anything is wrong. The title screen then creates the world with the chosen settings. The code makes the two files, loads them, and plays the same seed with each.

```python
import json
import math
from pathlib import Path

from salvage import SETTINGS, STEP, World


def load_settings(path):
    try:
        data = json.loads(Path(path).read_text())
    except (OSError, ValueError) as error:
        print(f"{path}: {error}; using built-in settings")
        return dict(SETTINGS)
    errors = [f"missing {k}" for k in SETTINGS if k not in data]
    errors += [f"unknown {k}" for k in data if k not in SETTINGS]
    errors += [f"{k} has the wrong type" for k in SETTINGS
               if k in data and type(data[k]) is not type(SETTINGS[k])]
    if errors:
        print(f"{path}: {'; '.join(errors)}; using built-in settings")
        return dict(SETTINGS)
    return data


easy = dict(SETTINGS, rock_speed=[35.0, 80.0], min_spawn=1.8, lives=5)
hard = dict(SETTINGS, rock_speed=[80.0, 150.0], min_spawn=0.8, lives=2)
Path("easy.json").write_text(json.dumps(easy, indent=2))
Path("hard.json").write_text(json.dumps(hard, indent=2))
Path("broken.json").write_text(json.dumps(dict(easy, lives="five")))


def play(world, seconds=90):
    for _ in range(int(seconds / STEP)):
        dx, dy = world.crystal.x - world.player.x, world.crystal.y - world.player.y
        d = math.hypot(dx, dy) or 1.0
        world.update(dx / d, dy / d)
        if world.game_over:
            break
    return world


for name in ("easy.json", "hard.json"):
    w = play(World(seed=4, settings=load_settings(name)))
    print(f"{name:9}: score {w.score:4}, lives left {w.lives}, survived {w.time:5.1f} s")
load_settings("broken.json")
```

Output:

```text
easy.json: score  850, lives left 0, survived  29.2 s
hard.json: score  470, lives left 0, survived  16.3 s
broken.json: lives has the wrong type; using built-in settings
```

On the title screen, the key handler stores the choice and passes it on:

```python
# not run: a change to TitleScene in salvage.py; the loading code above was run
def handle(self, event, game):
    if event.type == pygame.KEYDOWN and event.key in (pygame.K_1, pygame.K_2):
        settings = load_settings("easy.json" if event.key == pygame.K_1 else "hard.json")
        game.switch(PlayScene(seed=None, settings=settings))
```

`PlayScene.__init__` then takes a `settings` argument and passes it to `World`.

**15.2** The change belongs at the top of `PlayScene.update`, before any frame time is added to the accumulator. If the frame time kept piling up during the pause, the world would run several steps at once afterwards to catch up, which undoes the effect. Drawing is untouched, because the game loop calls `draw` whether or not the world was updated.

```python
import salvage


class HitPauseScene(salvage.PlayScene):
    def __init__(self, seed=None):
        super().__init__(seed)
        self.hit_pause = 0.0

    def update(self, frame_time, game, move=None):
        if self.hit_pause > 0:
            self.hit_pause -= frame_time
            return                                         # the world is frozen; drawing goes on
        super().update(frame_time, game, move)
        if any(e in ("hit", "game_over") for e in self.world.events):
            self.hit_pause = 0.08


salvage.HIGHSCORE_FILE = salvage.Path("test_highscore.json")
game = salvage.Game()
scene = HitPauseScene(seed=4)
game.switch(scene)
w = scene.world
w.rocks.append(salvage.Body(w.player.x, w.player.y, 20))   # a rock right on the drone
times = []
for frame in range(10):
    scene.update(1 / 60, game, move=(0.0, 0.0))
    scene.draw(game.screen, game)
    times.append(round(w.time * 60))
print("world steps after each frame:", times, "| lives:", w.lives)
salvage.pygame.quit()
```

Output:

```text
world steps after each frame: [1, 1, 1, 1, 1, 1, 2, 3, 4, 5] | lives: 2
```

The world advances one step in the first frame, where the hit happens, then stands still for five frames (80 ms) while drawing continues, and then carries on.

**15.3** The world reports what happened through `world.events`, and the scene turns events into effects, just as it already does for sound. One detail matters: by the time the scene sees a `"pickup"` event, the world has already moved the crystal to a new place, so the burst must start at the drone, which is where the crystal was collected.

```python
import random

from salvage import Body, World


class Bursts:
    def __init__(self, seed=0):
        self.particles, self.rng = [], random.Random(seed)

    def burst(self, x, y, colour, count):
        for _ in range(count):
            self.particles.append({"x": x, "y": y, "vx": self.rng.uniform(-120, 120),
                                   "vy": self.rng.uniform(-120, 120), "age": 0.0, "colour": colour})

    def update(self, dt, lifetime=0.6):
        for p in self.particles:
            p["age"] += dt
            p["x"] += p["vx"] * dt
            p["y"] += p["vy"] * dt
        self.particles = [p for p in self.particles if p["age"] < lifetime]


def effects_for(world, bursts):
    for e in world.events:
        if e == "pickup":
            bursts.burst(world.player.x, world.player.y, (120, 230, 255), 16)    # crystal colour
        elif e in ("hit", "game_over"):
            bursts.burst(world.player.x, world.player.y, (150, 150, 150), 24)    # grey debris


world, bursts = World(seed=4), Bursts()
world.crystal = Body(world.player.x, world.player.y, 7)        # force a pickup on the first step
world.update(0, 0)
effects_for(world, bursts)
print("events:", world.events, "| particles:", len(bursts.particles),
      "| colour:", bursts.particles[0]["colour"])
world.rocks.append(Body(world.player.x, world.player.y, 20))   # force a hit
world.update(0, 0)
effects_for(world, bursts)
print("events:", world.events, "| particles:", len(bursts.particles))
for _ in range(40):
    bursts.update(1 / 60)
print("after 40 frames:", len(bursts.particles), "particles left")
```

Output:

```text
events: ['pickup'] | particles: 16 | colour: (120, 230, 255)
events: ['hit'] | particles: 40
after 40 frames: 0 particles left
```

In `PlayScene.update`, call `effects_for` inside the fixed-step loop, next to the sound, and call `bursts.update(frame_time)` once per frame; `draw` then draws each particle as a small circle that fades with its age.

**15.4** Each test drives the world with random input for a minute of game time per seed and checks a rule after every step. The input includes values longer than 1, to check that `World` normalises them.

```python
import random

from salvage import H, STEP, W, World


def random_run(seed, seconds=60):
    rng = random.Random(seed)
    world = World(seed=seed)
    for _ in range(int(seconds / STEP)):
        move = (rng.uniform(-3, 3), rng.uniform(-3, 3))
        score_before = world.score
        world.update(*move)
        yield world, score_before


def test_lives_never_negative(seed):
    return all(w.lives >= 0 for w, _ in random_run(seed))


def test_score_only_changes_on_pickup(seed):
    return all((w.score != before) == ("pickup" in w.events) for w, before in random_run(seed))


def test_drone_stays_in_arena(seed):
    return all(w.player.r <= w.player.x <= W - w.player.r and w.player.r <= w.player.y <= H - w.player.r
               for w, _ in random_run(seed))


seeds = range(1, 6)
for test in (test_lives_never_negative, test_score_only_changes_on_pickup, test_drone_stays_in_arena):
    print(f"{test.__name__:34}: {all(test(s) for s in seeds)} for seeds 1-5")
```

Output:

```text
test_lives_never_negative         : True for seeds 1-5
test_score_only_changes_on_pickup : True for seeds 1-5
test_drone_stays_in_arena         : True for seeds 1-5
```

With pytest, each function would become `def test_...(seed)` with `@pytest.mark.parametrize("seed", range(1, 6))` and an `assert`, and pytest would report which seed failed.

**15.5** This exercise is mostly moving code into files, so there is nothing new to run here; the order matters more than the code.

1. Create `game/world.py` with `W`, `H`, `STEP`, `SETTINGS`, `Body` and `World`, and nothing else. Its imports are only `math` and `random`.
2. Move `load_highscore` and `save_highscore` into `game/storage.py`, `Audio` into `game/audio.py`, the scene classes into `game/scenes.py`, and the drawing helpers into `game/render.py`. Each imports what it uses from `game.world`.
3. Make `main.py` create `Game()` and call `run()`.
4. Move the tests from Section 15.4 into `tests/test_world.py`. Add one more test that imports `game.world` in a fresh interpreter and checks that `"pygame" not in sys.modules`, so a stray import cannot creep back in.
5. Run the game and the tests after each move, not only at the end.

To package it, install PyInstaller (`python -m pip install pyinstaller`) and build from the project folder:

```text
pyinstaller --onefile --windowed --name OrbitalSalvage main.py
```

The program appears in the `dist` folder. `--onefile` packs everything into one file and `--windowed` stops a console window from opening on Windows and makes an `.app` bundle on macOS. If the game loads files such as `settings.json`, add them with `--add-data` and find them at run time through `sys._MEIPASS` when the game is packaged. PyInstaller builds only for the system it runs on, so build the Windows version on Windows and the macOS version on a Mac. Test the result on a computer without Python, as the exercise asks: that is the test that catches a missing data file or library.

## Appendix B: Glossary

The number after each entry is the section where the term is first explained.

| Term | Meaning |
| --- | --- |
| AABB | Axis-aligned bounding box: a rectangle (or box in 3D) whose sides line up with the axes, described by a position and a size (8.2). |
| Accumulator | In a fixed-timestep loop, the store of real time that has passed but has not yet been simulated; each fixed step takes one step's worth out of it (2.4). |
| Action | A named thing the player wants to do, such as "jump", which an input map connects to keys and buttons (5.2). |
| Alpha | A pixel's opacity, from fully transparent (0) to fully opaque (255) (11.1). |
| Asset cache | A dictionary of loaded images, sounds and fonts, so each file is loaded from disk only once (13.2). |
| Back buffer | The hidden image the game draws into; it is swapped with the front buffer when the frame is finished (1.5). |
| Batch | A group of objects drawn together in one draw call because they share a texture and settings (11.9). |
| Blit | To copy one image (surface) onto another at a given position (11.1). |
| Broad phase | The cheap first pass of collision detection that rules out pairs of objects that are far apart (8.1). |
| Camera dead zone | A region in the middle of the screen in which the player can move without the camera following (10.2). |
| Coefficient of restitution | e: how bouncy a collision is, from 0 (no bounce) to 1 (no energy lost) (9.3). |
| Collision layer and mask | Bit flags saying what group an object belongs to (layer) and which groups it collides with (mask) (8.9). |
| Component | A piece of data, or a piece of behaviour, attached to a game object or entity (6.2, 6.3). |
| Contact normal | The unit vector that says which way to push two overlapping objects apart (8.1). |
| Continuous collision detection | Collision tests that check the whole path an object moved along during a step, not just where it ended (8.7). |
| Coordinate space | A frame of reference in which positions are measured, such as local, world, view or screen space (4.6). |
| Core loop | The short cycle of actions the player repeats throughout a game (15.1). |
| Coyote time | A short grace period after leaving a ledge in which a jump still works (5.6). |
| Culling | Skipping work, usually drawing, for objects that cannot be seen (10.7). |
| Data-driven design | Keeping numbers and content in data files that the code reads, rather than in the code itself (13.3). |
| Dead zone (input) | A range of small stick readings that are treated as zero, so a worn or resting stick does not drift (5.5). |
| Decibel (dB) | A logarithmic unit of loudness ratio; −6 dB is about half the amplitude (12.4). |
| Deferred destruction | Marking entities for removal and removing them after the systems have run, so no loop changes a collection it is iterating (6.3). |
| Delta time (dt) | The time, in seconds, covered by one update (2.1, 2.2). |
| Depth buffer | A per-pixel store of distance that lets the GPU draw nearer surfaces over farther ones (11.9). |
| Deterministic | Giving exactly the same result every time for the same inputs and seed (2.8, 15.4). |
| Dot product | a · b = ax·bx + ay·by; it measures how much two vectors point the same way (3.5). |
| Double buffering | Drawing into a hidden back buffer and showing it all at once, so the player never sees a half-drawn frame (1.5). |
| Draw call | One request from the CPU to the GPU to draw something; each has a fixed overhead (11.9). |
| Ducking | Lowering one sound, such as music, while another, such as dialogue, plays (12.8). |
| Entity | In ECS, just an identifier that components are attached to (6.3). |
| Entity component system (ECS) | An architecture where entities are IDs, components are plain data and systems hold all the behaviour (6.3). |
| Envelope | The way a sound's volume changes over time, such as a short fade in and fade out (12.2). |
| Euler angles | Describing a 3D rotation as three angles about fixed axes (4.9). |
| Explicit Euler | An integration method that moves with the old velocity and then updates the velocity; it gains energy over time (2.3). |
| Field of view (FOV) | The angle a camera can see, which sets how strongly a 3D projection shrinks distant objects (10.8). |
| Finite state machine (FSM) | A model in which something is in exactly one of a fixed set of states and moves between them through transitions (7.2). |
| Fixed timestep | Running the simulation in steps of a constant length, however long each rendered frame takes (2.4). |
| Frame | One pass through the game loop, producing one image (1.2). |
| Frame budget | The time available for one frame at the target rate: 16.67 ms at 60 frames per second (14.1). |
| Frame pacing | Delivering frames at even intervals, which matters as much as how many there are (14.7). |
| Frame time | How long one frame took, usually in milliseconds (2.1). |
| Friction | A force along a surface that resists sliding; Coulomb friction limits it to μ times the normal force (9.4). |
| Game loop | The loop that processes input, updates the game and renders a frame, over and over (1.2). |
| Gimbal lock | Losing one axis of rotation when two Euler-angle axes line up (4.9). |
| Homogeneous coordinates | Adding an extra 1 to a position so that translation can be written as a matrix multiplication (4.3). |
| Impulse | An instant change in momentum, applied at a collision to change velocities in one go (9.3). |
| Input buffering | Remembering a press for a short time so an action pressed slightly too early still happens (5.6). |
| Input map | A table from actions to the keys and buttons that trigger them (5.2). |
| Instrumentation | Timing code that you add yourself, such as a section timer, to measure where frame time goes (14.2). |
| Interpolation (rendering) | Drawing objects between their last two simulated positions so that motion looks smooth with a fixed timestep (2.5). |
| Inverse mass | 1 / mass, stored instead of mass so that immovable objects can simply have an inverse mass of 0 (9.1). |
| Juice | Extra feedback, such as shake, particles, sound and easing, that makes actions feel good (15.5). |
| Kinematic body | An object moved by code rather than by forces, which pushes others but is not pushed back (9.6). |
| Lerp | Linear interpolation: a + (b − a) × t, a blend between two values (3.8). |
| Local space | Coordinates relative to an object's own origin and axes (4.6). |
| Migration | Code that upgrades an old save file to the current format, one version at a time (13.5). |
| Narrow phase | The exact collision tests run on the pairs that the broad phase keeps (8.1). |
| Normal (vector) | A unit vector perpendicular to a surface, pointing away from it (3.9). |
| Normalise | To scale a vector to length 1 while keeping its direction (3.4). |
| Object pool | A set of objects created in advance and reused, instead of being created and destroyed repeatedly (6.5). |
| Orthographic projection | A projection with no perspective, in which objects keep their size at any distance (10.8). |
| Painter's algorithm | Drawing from back to front so nearer things cover farther ones (11.4). |
| Parallax scrolling | Moving background layers more slowly than the foreground to suggest depth (10.7). |
| Particle system | Many small, short-lived images updated together to make effects such as sparks or smoke (11.8). |
| Penetration depth | How far two overlapping shapes are inside each other (8.1). |
| Polling | Asking for the current state of a device, such as which keys are held, each frame (5.1). |
| Profiler | A tool that measures how much time each function takes; a sampling profiler checks what is running many times a second (14.2). |
| Projection | Turning 3D camera-space positions into 2D screen positions (10.8). |
| Pushdown automaton | A state machine with a stack of states, used for scene stacks and pause menus (7.5). |
| Quaternion | A four-number representation of a 3D rotation that avoids gimbal lock and blends smoothly (4.9). |
| Ray casting | Finding where a line from a point in a direction first hits a shape (8.6). |
| Sample rate | How many audio samples are played per second, such as 44,100 or 48,000 (12.1). |
| Scene graph | A tree of objects in which each child's transform is relative to its parent's (4.7). |
| Scene stack | A stack of scenes, such as game, pause menu and options, of which the top one receives input (7.5). |
| Semi-implicit Euler | An integration method that updates the velocity first and then moves with the new velocity; it is simple and stable (2.3, 9.1). |
| Separating axis theorem (SAT) | Two convex shapes do not overlap if and only if there is an axis on which their projections do not overlap (8.5). |
| Slab method | A fast ray–box test that intersects the ray with the pair of planes (slabs) on each axis (8.6). |
| Slerp | Spherical linear interpolation: a smooth, constant-speed blend between two rotations (4.9). |
| Spatial hash | A broad phase that puts objects into grid cells stored in a dictionary, so only objects in the same or nearby cells are tested (8.8). |
| Spiral of death | A fixed-timestep loop falling further and further behind because each frame must simulate more steps than the last (2.6). |
| Sprite | A 2D image drawn in the game world, often animated (11.3). |
| Sprite sheet | One image containing many sprite frames, cut up when drawn (11.3). |
| State pattern | Implementing each state of a machine as its own class with enter, update and exit methods (7.4). |
| Surface | pygame's name for an image in memory, including the window's image (1.4, 11.1). |
| System | In ECS, a function that runs every update over all entities with a given set of components (6.3). |
| Tearing | A visible horizontal split when the screen shows parts of two frames at once (1.5). |
| Time scale | A multiplier on game time, used for slow motion and pausing (2.8). |
| Time slicing | Spreading expensive work over several frames, a part each frame (14.3). |
| Transform | A change of position, rotation and scale, usually written as a matrix (4.1). |
| Trauma | A value between 0 and 1 that drives screen shake and decays over time (10.6). |
| Trigger | A collision shape that reports overlaps but does not block movement (8.9). |
| Tunnelling | A fast object passing through a thin one because no step finds them overlapping (2.3, 8.7). |
| Unit vector | A vector of length 1, used to represent a direction (3.4). |
| Variable timestep | Advancing the simulation by however long the last frame took (2.2). |
| Vector | A quantity with a direction and a length, such as a displacement or velocity, written as (x, y) in 2D (3.1). |
| Vertical sync (vsync) | Waiting for the display to finish showing a frame before swapping buffers, which prevents tearing (1.5). |
| World space | The single shared coordinate system of the game world (4.6). |
| Y-sorting | Drawing objects in order of their y position so that lower objects appear in front in a top-down view (11.4). |

## Appendix C: References

Every web page below was opened and checked on 2026-12-21 or 2026-12-22. Books and papers are listed with their publication details; where a free online edition exists, its page was checked too.

### The game loop and time

1. Nystrom, R. (2014). *Game Programming Patterns*. Genever Benning. Free web edition at [gameprogrammingpatterns.com](https://gameprogrammingpatterns.com/), including the [Game Loop](https://gameprogrammingpatterns.com/game-loop.html) chapter quoted in Section 1.2 and the [Component](https://gameprogrammingpatterns.com/component.html) chapter behind Chapter 6.
2. Fiedler, G. (2004, 10 June). [Fix Your Timestep!](https://gafferongames.com/post/fix_your_timestep/) Gaffer On Games. The accumulator and interpolation of Sections 2.4 and 2.5.
3. Python Software Foundation. [time: Time access and conversions](https://docs.python.org/3/library/time.html), including `time.perf_counter` (Section 2.1).

### pygame and Python tools

4. pygame community. [pygame documentation](https://www.pygame.org/docs/). The library used throughout the book.
5. pygame-ce community. [pygame.mouse](https://pyga.me/docs/ref/mouse.html), including relative mouse mode (Section 5.4), and [pygame.system](https://pyga.me/docs/ref/system.html), including `get_pref_path` (Section 13.6).
6. Python Software Foundation. [profiling: Python profilers](https://docs.python.org/3/library/profiling.html). The `profiling.tracing` and `profiling.sampling` modules added in Python 3.15, and `cProfile` (Section 14.2).
7. Frederickson, B. [py-spy: Sampling profiler for Python programs](https://github.com/benfred/py-spy) (Section 14.2).
8. pygame-web. [pygbag](https://pypi.org/project/pygbag/). Running pygame games in a browser, including the required asynchronous main loop (Section 15.7).
9. PyInstaller Development Team. [Using PyInstaller](https://pyinstaller.org/en/stable/usage.html). Command-line options, including `--onefile`, `--windowed` and `--add-data` (Section 15.7).

### Mathematics

10. Dunn, F. and Parberry, I. (2011). *3D Math Primer for Graphics and Game Development* (2nd ed.). A K Peters/CRC Press. Free online edition at [gamemath.com](https://gamemath.com/). Vectors, matrices and quaternions (Chapters 3 and 4).
11. Shoemake, K. (1985). Animating rotation with quaternion curves. *Computer Graphics (SIGGRAPH '85 Proceedings)*, 19(3), 245–254. Quaternions and slerp (Section 4.9).

### Collision detection and physics

12. Ericson, C. (2005). *Real-Time Collision Detection*. Morgan Kaufmann. The standard reference for Chapter 8.
13. Gilbert, E. G., Johnson, D. W. and Keerthi, S. S. (1988). A fast procedure for computing the distance between complex objects in three-dimensional space. *IEEE Journal of Robotics and Automation*, 4(2), 193–203. The GJK algorithm (Section 8.5).
14. Baumgarte, J. (1972). Stabilization of constraints and integrals of motion in dynamical systems. *Computer Methods in Applied Mechanics and Engineering*, 1(1), 1–16 (Section 9.2).
15. Catto, E. (2006). [Fast and Simple Physics using Sequential Impulses](https://box2d.org/files/ErinCatto_SequentialImpulses_GDC2006.pdf). Game Developers Conference 2006 (Section 9.5).
16. [pymunk](https://pypi.org/project/pymunk/). A Python 2D physics library built on Chipmunk2D (Section 9.5).
17. Rouwé, J. [Jolt Physics](https://github.com/jrouwe/JoltPhysics). An open-source rigid-body engine; its README lists the games that use it (Section 9.5).
18. Godot Engine. [Using Jolt Physics](https://docs.godotengine.org/en/stable/tutorials/physics/using_jolt_physics.html). Godot documentation (Section 9.5).
19. Unity Technologies. [Physics](https://docs.unity3d.com/Manual/PhysicsSection.html). Unity Manual: built-in 3D physics uses Nvidia PhysX (Section 9.5).

### Architecture and state machines

20. Gamma, E., Helm, R., Johnson, R. and Vlissides, J. (1994). *Design Patterns: Elements of Reusable Object-Oriented Software*. Addison-Wesley. Composition over inheritance (Section 6.1) and the State pattern (Section 7.4).
21. Linietsky, J. (2021, 26 February). [Why isn't Godot an ECS-based game engine?](https://godotengine.org/article/why-isnt-godot-ecs-based-game-engine/) Godot Engine (Section 6.6).
22. Harel, D. (1987). Statecharts: a visual formalism for complex systems. *Science of Computer Programming*, 8(3), 231–274 (Section 7.6).
23. Gregory, J. (2018). *Game Engine Architecture* (3rd ed.). CRC Press. How the systems in this book fit together in a full engine.

### Cameras, input and game feel

24. Keren, I. (2015). [Scroll Back: The Theory and Practice of Cameras in Side-Scrollers](https://www.gamedeveloper.com/design/scroll-back-the-theory-and-practice-of-cameras-in-side-scrollers). Game Developer (Section 10.3).
25. Eiserloh, S. (2016). [Math for Game Programmers: Juicing Your Cameras With Math](https://www.gdcvault.com/play/1023146/Math-for-Game-Programmers-Juicing). GDC Vault. Trauma-based screen shake (Section 10.6).
26. Jonasson, M. and Purho, P. [Juice it or lose it](https://www.gdcvault.com/play/1016487/Juice-It-or-Lose). GDC Vault (Section 15.5).
27. Swink, S. (2008). *Game Feel: A Game Designer's Guide to Virtual Sensation*. Morgan Kaufmann (Sections 5.6 and 15.5).
28. Game Accessibility Guidelines. [Allow controls to be remapped / reconfigured](https://gameaccessibilityguidelines.com/allow-controls-to-be-remapped-reconfigured/) (Section 5.8).

### Audio and assets

29. Petersson, T. (DrPetter). [sfxr](https://www.drpetter.se/project_sfxr.html). A small tool for generating retro sound effects (Section 12.2).
30. Tiled. [TMX Map Format](https://doc.mapeditor.org/en/stable/reference/tmx-map-format/) and [JSON Map Format](https://doc.mapeditor.org/en/stable/reference/json-map-format/). Tiled documentation (Section 13.3).
31. Kenney. [Support](https://kenney.nl/support). States that Kenney's game assets are released under CC0 (Section 13.7).

### Performance

32. Knuth, D. E. (1974). Structured programming with go to statements. *ACM Computing Surveys*, 6(4), 261–301. The source of "premature optimization is the root of all evil" (Section 14.8).

### In this library

- *Programming Fundamentals with Python*, for the Python this book assumes.
- *Data Structures and Algorithms: A Practical Guide in Python*, for the dictionaries, grids and complexity behind Chapters 8 and 14.
- *Clean Code and Software Design: A Practical Guide in Python*, for structuring larger programs.
- *How Computers Work: A Practical Guide Through C*, for memory, caches and why data-oriented design is fast.
- The next four books in the Game development group: *Building 3D Browser Games with three.js*, *Unity and C# for Game Development*, *Godot 4 and GDScript: Building 2D and 3D Games* and *Game AI: A Practical Guide to Intelligent Characters and Worlds*.

## Appendix D: How the code was checked

Every Python listing in this book was extracted from the finished text and checked automatically on 2026-12-21 and 2026-12-22, using Python 3.13.18, pygame 2.6.1 and NumPy 2.5.3 on Linux. All checks passed.

| Kind of listing | How it was checked | Count |
| --- | --- | --- |
| Python programs in Chapters 1 to 15 | run as a script, each chapter in its own fresh folder, in book order | 52 |
| Module files (first line `# file: ...`) | saved to disk, run, then imported by later listings | 19 |
| Solution programs in Appendix A | run as a script in one folder that held copies of the chapter modules | 69 |
| Printed output marked **Output** | compared character for character with what the program printed | 123 |

That is 140 of the book's 145 Python listings. Programs that open a window were run with SDL's "dummy" video and audio drivers, which do everything except show pixels on a physical screen or play sound through speakers. Each game loop was ended after 90 frames by a simulated "close window" event, and drawing calls, collisions and scene changes all ran as they would on a desktop.

Five Python listings were deliberately not run by the automatic check:

- **One line shown out of context** in Section 2.6, the clamp on the frame time, which runs as part of the complete loop in Section 2.7.
- **The "before" picture** in Section 7.1, a tangle of flags shown only to explain the problem that state machines solve.
- **The music and sound-file example** in Section 12.3, which needs audio files on disk. The same calls were run with generated sounds in Section 12.2 and in the solution to Exercise 13.1.
- **Two fragments that change a longer program**, in the solutions to Exercises 2.4 and 15.1. The first was tested by adding it to `fixed_step.py`; the loading code of the second was run, and the key handler is three lines of the title scene.

Programs whose timings change from run to run, such as the profiling and NumPy comparisons in Chapter 14 and the solutions to Exercises 9.5, 14.3 and 14.5, print comparisons (such as "NumPy faster: True") rather than raw times. The times measured while checking the book are given in the text around them. Every listing that prints random results makes its own seeded `random.Random`, so those results are the same on every run and every platform.

The listings that are not Python, such as the folder layout in Section 15.2, the matrix in the solution to Exercise 4.1 and the PyInstaller command in the solution to Exercise 15.5, were not run. Packaging needs a desktop computer to test the result on, as that exercise explains.

The printed results should be the same with other recent versions of Python 3 (3.10 or newer, because a few solutions use `match`) and of pygame 2, including pygame-ce, but only the versions above were tested. pygame prints a one-line greeting with its version when it is imported; the **Output** blocks leave it out. The one feature that differs between the two pygame projects, relative mouse mode, is described in Section 5.4 without a listing.
