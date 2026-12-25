# Chapter 12: Performance


Players rarely blame a mod for lag. They blame the game, then they uninstall mods at random until it goes away. A mod that costs two milliseconds a frame is invisible alone and painful in a list of eighty. This chapter shows how to set a budget, measure where time goes, fix the usual causes, and spread unavoidable work so it never shows up as a stutter.

## 12.1 Budgets

At 60 frames per second, the whole game has 16.7 milliseconds per frame; at 144, it has 6.9. Simulation games often run a fixed tick (Factorio runs 60 updates per second) and must finish each tick in time or the game slows down. Your mod shares that time with the game and every other mod, so give it a budget and hold it to that:

| Kind of mod | A reasonable per-frame or per-tick budget |
| --- | --- |
| Interface or cosmetic mod | Well under 0.1 ms on average |
| Gameplay system | Under 0.5 ms on average, with no single frame over 2 ms |
| Large overhaul | A few milliseconds at most, measured and documented |

Averages hide stutters. A mod that does nothing for 59 frames and 30 milliseconds of work on the 60th averages 0.5 ms and still produces a visible hitch once a second. Measure the worst frames as well as the average.

## 12.2 Measure before you fix

Guessing where time goes is wrong more often than right. Every platform has a profiler:

| Platform | Tools |
| --- | --- |
| Python tools and harnesses | `cProfile` in the standard library; sampling profilers such as py-spy |
| Unity games | The Unity Profiler (with a development build where available), .NET profilers, simple `Stopwatch` timing around your code |
| Minecraft: Java Edition | The spark profiler mod; Java Flight Recorder |
| Factorio | The game’s debug option that shows script time per mod |
| Unreal games | Unreal Insights where the build supports it; timing around your hooks |

Profile with a realistic save: a large base, many entities, long play time. A mod that is fast in a new game can be slow in the save of a player with 300 hours.

## 12.3 A worked example

A mod checks every tick which of 3,000 machines are within 10 tiles of any of 400 power poles. The first version scans every pole for every machine. Profiling one tick with `cProfile` (paths shortened):

```python
"""perf.py: profile a slow mod tick, fix it, and spread leftover work over a budget."""
import cProfile
import io
import pstats
import random
import time

rng = random.Random(7)
MACHINES = [{"id": i, "kind": rng.choice(["smelter", "press", "drill"]),
             "x": rng.randrange(500), "y": rng.randrange(500)} for i in range(3000)]
POWER_POLES = [{"x": rng.randrange(500), "y": rng.randrange(500)} for _ in range(400)]


def powered_slow(machine):
    """Is any pole within 10 tiles? Scans every pole for every machine."""
    return any(abs(p["x"] - machine["x"]) <= 10 and abs(p["y"] - machine["y"]) <= 10
               for p in POWER_POLES)


def tick_slow():
    return sum(1 for m in MACHINES if powered_slow(m))


# ---- fix: a spatial grid, built once, updated when poles change ----------------
CELL = 10
GRID = {}
for p in POWER_POLES:
    GRID.setdefault((p["x"] // CELL, p["y"] // CELL), []).append(p)


def powered_fast(machine):
    cx, cy = machine["x"] // CELL, machine["y"] // CELL
    for gx in (cx - 1, cx, cx + 1):
        for gy in (cy - 1, cy, cy + 1):
            for p in GRID.get((gx, gy), ()):
                if abs(p["x"] - machine["x"]) <= 10 and abs(p["y"] - machine["y"]) <= 10:
                    return True
    return False


def tick_fast():
    return sum(1 for m in MACHINES if powered_fast(m))


def timed(fn, runs=5):
    best = float("inf")
    for _ in range(runs):
        start = time.perf_counter()
        result = fn()
        best = min(best, time.perf_counter() - start)
    return result, best * 1000


if __name__ == "__main__":
    prof = cProfile.Profile()
    prof.enable()
    tick_slow()
    prof.disable()
    out = io.StringIO()
    pstats.Stats(prof, stream=out).sort_stats("cumulative").print_stats(4)
    lines = [l for l in out.getvalue().splitlines() if l.strip()]
    print("\n".join(lines[:4] + [l for l in lines if "perf.py" in l][:3]))
    slow, slow_ms = timed(tick_slow)
    fast, fast_ms = timed(tick_fast)
    print(f"slow: {slow} powered in {slow_ms:.1f} ms | fast: {fast} powered in {fast_ms:.2f} ms "
          f"| same answer: {slow == fast} | speed-up about {slow_ms / fast_ms:.0f}x")
```

```
Output
         1790954 function calls in 0.511 seconds
   Ordered by: cumulative time
   List reduced from 8 to 4 due to restriction <4>
   ncalls  tottime  percall  cumtime  percall filename:lineno(function)
        1    0.000    0.000    0.511    0.511 perf.py:20(tick_slow)
     1471    0.002    0.000    0.510    0.000 perf.py:21(<genexpr>)
     3000    0.004    0.000    0.509    0.000 perf.py:14(powered_slow)
slow: 1470 powered in 68.9 ms | fast: 1470 powered in 2.83 ms | same answer: True | speed-up about 24x
```

The profiler points straight at `powered_slow`: 3,000 calls, nearly all the time, and 1.8 million function calls in total from scanning poles. (The profiled run is slower than the plain timing because profiling itself adds overhead.) The fix is a spatial grid: poles are put in 10-tile cells once, and each machine checks only the nine cells around it. Same answer, about 24 times faster on this machine. Exact timings will differ on yours; the ratio is what matters.

The pattern generalises. When a mod is slow, it is usually doing work proportional to *everything* when it only needs *what is near* or *what changed*. Grids, indexes, and event-driven updates turn “every tick, check everything” into “when something changes, update one entry”.

## 12.4 Usual suspects

| Cause | Typical example | Fix |
| --- | --- | --- |
| Scanning everything every tick | Searching all entities or scene objects each frame | Index by location or type; react to events instead of polling |
| Allocation in hot paths | Creating lists, strings or closures per entity per tick | Reuse buffers; build strings only when they are shown |
| Logging in hot paths | A debug log line inside a per-entity loop | Guard with a check that is off by default; log summaries |
| Reflection and name lookups | Finding a method or field by name on every call | Look up once and cache (Chapter 5, 5.8) |
| Patches on very hot methods | A Harmony postfix on a method called a million times a second | Patch a less frequent caller, or keep the patch to a few instructions |
| Unbounded caches | A dictionary that remembers every entity ever seen | Remove entries when entities are destroyed; use weak references where the language has them |
| Doing work the player cannot see | Updating machines in unloaded or off-screen areas | Skip or slow down updates outside the player’s view, if the game’s rules allow it |

## 12.5 Spreading work

Some work cannot be made small, such as rebuilding a large map overlay. Spread it over frames instead. There are two kinds of budget, and choosing the wrong one causes bugs:

- **Count budgets** do a fixed number of items per tick (Chapter 9, 9.6). They are deterministic, so they are the only safe choice for anything that affects shared simulation state in a lockstep game.
- **Time budgets** do as much as fits in a few milliseconds. They adapt to the player’s machine, which is ideal for client-side work such as rebuilding meshes or interface caches, and wrong for simulation state, because two machines would process different amounts.

```python
"""budget.py: process a long job a little each frame, within a time budget."""
import time
from collections import deque


class BudgetedQueue:
    """Run queued jobs until this frame's budget is spent; carry the rest over.

    Time budgets adapt to the player's machine, so use them only for work that
    never affects shared simulation state (client-side, or single-player only).
    In lockstep games use a fixed count per tick instead (Chapter 9, 9.6).
    """

    def __init__(self, budget_ms):
        self.jobs, self.budget = deque(), budget_ms / 1000

    def add(self, job):
        self.jobs.append(job)

    def run_frame(self):
        start, done = time.perf_counter(), 0
        while self.jobs and time.perf_counter() - start < self.budget:
            self.jobs.popleft()()
            done += 1
        return done


def rebuild_chunk_mesh():                 # stands in for ~0.2 ms of real work
    end = time.perf_counter() + 0.0002
    while time.perf_counter() < end:
        pass


q = BudgetedQueue(budget_ms=2.0)
for _ in range(100):
    q.add(rebuild_chunk_mesh)
frames, per_frame = 0, []
while q.jobs:
    per_frame.append(q.run_frame())
    frames += 1
print(f"100 jobs finished in {frames} frames; jobs per frame: {per_frame}")
```

```
Output
100 jobs finished in 10 frames; jobs per frame: [10, 10, 10, 10, 10, 10, 10, 10, 10, 10]
```

One hundred jobs of about 0.2 ms each would have been one 20 ms hitch. With a 2 ms budget they finish in ten frames of 2 ms each, and the player sees no stutter. On a slower machine the same queue would take more frames, which is fine for a visual rebuild and exactly why it would be wrong for game state.

## 12.6 Memory

Long sessions expose memory problems that short tests never show. The most common in mods are event handlers that are never removed (so destroyed objects stay referenced and keep running), caches that grow forever, and textures or asset bundles loaded repeatedly instead of once. Watch your mod’s memory over an hour of play, and again after several scene or level changes; it should level off, not climb.

## 12.7 Benchmark honestly

1. **Warm up** before timing, so just-in-time compilation and caches settle.
2. **Take the best of several runs** for code speed, and the distribution of frame times for stutters.
3. **Change one thing at a time,** and keep the answer identical, as the example checks with `same answer: True`.
4. **Record results** with the machine, game version and save used, so later comparisons mean something.
5. **Guard against regressions** with a benchmark in continuous integration that fails only on large slow-downs, because shared build machines are noisy (Chapter 13).

## Exercises

1. The grid in 12.3 is built once. Add `add_pole(p)` and `remove_pole(p)` that keep it correct when players build and remove poles, and test that results match `powered_slow` after random changes.
2. Change `budget.py` so it reports the longest frame as well as the counts, and add one job that takes 5 ms. What happens to that frame, and how would you split such a job?
3. A Unity mod calls `FindObjectsOfType<Enemy>()` in `Update`. Explain the cost, and design a replacement using events when enemies spawn and despawn.
4. A player says your mod makes their 300-hour save stutter every few seconds but runs smoothly in a new game. List what you would measure, in order.
