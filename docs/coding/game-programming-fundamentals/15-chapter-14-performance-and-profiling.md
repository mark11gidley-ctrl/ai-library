# Chapter 14: Performance and profiling


A game that drops frames feels broken, however good it looks. But most performance work is wasted because it is aimed at the wrong place: programmers guess what is slow, optimise it, and find the game is no faster. This chapter teaches the discipline that avoids that: set a budget, measure, find the real cost, fix it with the biggest available lever, and measure again. The examples are in Python, which is slow enough that these habits matter from the first day, but the method is the same in every engine and language.

## 14.1 Think in milliseconds, not frames per second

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

## 14.2 Measure before you change anything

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

## 14.3 The levers, from biggest to smallest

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

## 14.4 Making Python itself faster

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

## 14.5 Rendering performance

In pygame the rendering costs that matter most are the ones from Chapter 11: convert every image; draw only what is visible; cache text; and avoid scaling or rotating surfaces every frame (pre-rotate common angles at load time instead). For games where little of the screen changes, pygame can update only the changed rectangles with `pygame.display.update(rect_list)` ("dirty rectangles"), though full-screen scrolling games gain nothing from it.

On the GPU, in any engine, the usual suspects are too many **draw calls** (batch with atlases), **overdraw** (drawing many transparent layers over the same pixels, common with particles and UI), too-large textures, and expensive shaders on every pixel. Frame-capture tools show exactly which draw calls are costly.

## 14.6 Memory, allocation and garbage collection

Languages with automatic memory management (Python, C#, JavaScript) periodically pause to find and free unused objects. If the game creates and discards many objects every frame (temporary vectors, lists, strings), these pauses grow and appear as hitches. The remedies are the same everywhere:

- **Allocate less in hot paths:** reuse objects, use pools (Section 6.5), and prefer updating in place to creating new objects each frame.
- **Load and create at safe moments:** during loading screens and level transitions, not mid-combat.
- **Control the collector where the language allows it.** CPython frees most objects immediately by reference counting and only runs its cycle collector occasionally, so it hitches less than some languages; `gc.freeze()` after loading moves everything loaded so far out of the collector's way. Unity offers an incremental garbage collector to spread the work.

## 14.7 Frame pacing and power

Running as fast as possible is not the goal. Uncapped frame rates make laptops hot, drain phone and handheld batteries, and spin fans for no visible benefit. Cap the frame rate (`clock.tick(60)`, or vsync), offer a choice in the settings, and lower the rate further in menus and pause screens. Consistent frame times matter more than high ones: a steady 60 FPS feels better than a frame rate that swings between 70 and 110. **Frame pacing**, delivering frames at even intervals, is why engines put so much care into the loop of Chapter 2.

## 14.8 A performance routine

Put it together into a routine you follow on every project:

1. **Set a budget** for your target hardware and frame rate.
2. **Show frame time on screen** during development, with a graph of recent frames so hitches are visible.
3. **Test on the weakest machine you intend to support,** early and often, not just on your development computer.
4. **Profile when over budget,** fix the biggest cost with the biggest lever, and measure again to confirm the fix.
5. **Keep the code clear until you have evidence.** Donald Knuth's warning that "premature optimization is the root of all evil" is about exactly this: optimise the few places the profiler shows, and leave the rest readable.

## Common mistakes

- **Optimising without measuring,** and speeding up code that was never the problem.
- **Reporting only average FPS,** which hides stutters.
- **Measuring in FPS instead of milliseconds.**
- **Tuning an inner loop when the algorithm is the problem.**
- **Allocating many temporary objects every frame** in garbage-collected languages.
- **Testing only on a fast development machine.**
- **Leaving the frame rate uncapped,** wasting power.

## Summary

- Budget in milliseconds per frame; track worst-case frame times, not just averages.
- Measure with instrumentation for known sections and profilers for the unknown.
- Use the biggest lever first: better algorithms, culling, doing work less often, caching, then low-level tuning.
- In Python, use locals, built-ins and NumPy; in any language, reduce allocation and draw calls.
- Cap the frame rate and aim for consistent pacing; test on minimum-spec hardware.

## Exercises

14.1 A game has a 60 FPS target. Its sections take input 0.4 ms, AI 4.1 ms, physics 5.0 ms, rendering 9.2 ms and audio 0.6 ms. Is it within budget? Which single section would you look at first, and how much must it shrink to give a 1 ms safety margin?

14.2 Add a `max` and a "frames over 33 ms" count to `report` in `frame_stats.py`, and run it on the two series.

14.3 Use `SectionTimer` inside the bouncing balls example from Section 9.9 to time the integration and the collision pass separately with 25, 100 and 200 balls. Which grows faster, and why?

14.4 Write a version of `nearest_enemy_slow` that first puts enemies into a spatial hash with 64-pixel cells and searches only nearby cells, widening the search if none are found. Profile both with `cProfile` and compare the number of `distance_sq` calls.

14.5 Convert the particle system from Exercise 11.4 to NumPy arrays (positions, velocities and ages as arrays; dead particles removed with a boolean mask). Compare its time per frame with the list version for 300, 3000 and 30,000 particles.
