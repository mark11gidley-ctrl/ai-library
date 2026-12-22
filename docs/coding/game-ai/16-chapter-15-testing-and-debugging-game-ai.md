# Chapter 15: Testing and debugging game AI


AI bugs are unusual bugs. The code rarely crashes; instead a guard walks into a wall, a squad freezes, or an enemy is unbeatable on one map and harmless on another. Behaviour emerges from many systems interacting over time, often with randomness, so a problem seen once may not appear again for an hour. This chapter covers the practices that make AI testable and debuggable: determinism, unit and property tests, statistical tests over many runs, visual and textual debugging tools, logging and replays, and performance budgets.

## 15.1 Make it reproducible first

The most important property of AI code, for debugging, is that the same inputs produce the same behaviour. Without that, a bug report says "sometimes the guard gets stuck" and nobody can investigate it. With it, the report includes a seed and an input recording, and anyone can watch the bug happen.

- **Own your randomness.** Every system uses its own seeded random number generator, as every listing in this book does, and the seeds are recorded.
- **Fix the time step.** Simulation advances in fixed increments, independent of frame rate. *Game Programming Fundamentals* explains how.
- **Avoid hidden order dependence.** Iterating over unordered collections, or updating agents in place while others read their state, makes results depend on details that change between runs and machines. Chapter 2 showed computing all steering forces before applying any.
- **Record inputs.** If the simulation is deterministic, recording the player's inputs and the seed is enough to replay an entire session exactly. Many games use this both for debugging and for features such as replays and kill cams.

Determinism across different machines, compilers and platforms is harder, because floating-point results can differ, and games that need it, such as lockstep networked strategy games, take extra care. Determinism on one machine is achievable for almost any game and repays the effort many times over.

## 15.2 Unit tests and property tests

AI code contains plenty of ordinary logic that ordinary tests cover well: a selector picks the first success, an interrupted action is halted, a path never steps through a wall. **Unit tests** check these specific behaviours. **Property tests** check rules that must hold for every input, by generating many random inputs. For pathfinding, a powerful property is that A\* with an admissible heuristic must find paths exactly as cheap as Dijkstra's algorithm, on any map. That one test, run on 200 random maps, catches most heuristic and bookkeeping bugs. *Clean Code and Software Design* and *Git, the Command Line and Developer Tools* cover test frameworks such as pytest; this listing uses a tiny runner so it needs nothing installed.

```python
# ai_tests.py
# Unit tests and property tests for the pathfinding and behavior tree code.
import random
from grid import Grid, octile
from astar import astar, zero
from bt import Status, Selector, Sequence, Condition, Action

def test_astar_matches_dijkstra_on_random_maps():
    rng = random.Random(42)
    for trial in range(200):
        rows = ["".join("#" if rng.random() < 0.25 else "." for _ in range(12)) for _ in range(8)]
        grid = Grid("\n".join(rows))
        open_cells = [(x, y) for y in range(8) for x in range(12) if grid.passable((x, y))]
        a, b = rng.sample(open_cells, 2)
        p1, c1, _ = astar(a, b, grid.neighbours, grid.cost, octile)
        p2, c2, _ = astar(a, b, grid.neighbours, grid.cost, zero)
        assert (p1 == []) == (p2 == []), "reachability must agree"
        assert abs(c1 - c2) < 1e-9 or p1 == [], f"trial {trial}: {c1} != {c2}"
        for u, v in zip(p1, p1[1:]):          # every step must be a legal move
            assert v in set(grid.neighbours(u)), f"illegal step {u}->{v}"

def test_selector_falls_through_to_first_success():
    log = []
    tree = Selector("root", [
        Condition("no", lambda bb: False),
        Action("yes", lambda bb: log.append("yes") or Status.SUCCESS),
        Action("never", lambda bb: log.append("never") or Status.SUCCESS),
    ])
    assert tree.tick({}) is Status.SUCCESS
    assert log == ["yes"]

def test_interrupted_action_is_halted():
    halted = []
    bb = {"danger": False}
    tree = Selector("root", [
        Sequence("flee", [Condition("danger", lambda b: b["danger"]),
                          Action("run", lambda b: Status.RUNNING)]),
        Action("work", lambda b: Status.RUNNING, on_halt=lambda b: halted.append("work")),
    ])
    tree.tick(bb)
    bb["danger"] = True
    tree.tick(bb)
    assert halted == ["work"], halted

def test_unreachable_goal_returns_empty_path():
    grid = Grid("S.#.\n..#G\n..#.")
    path, cost, _ = astar(grid.start, grid.goal, grid.neighbours, grid.cost, octile)
    assert path == [] and cost == float("inf")

tests = [f for name, f in sorted(globals().items()) if name.startswith("test_")]
failures = 0
for t in tests:
    try:
        t()
        print(f"PASS  {t.__name__}")
    except AssertionError as e:
        failures += 1
        print(f"FAIL  {t.__name__}: {e}")
print(f"{len(tests) - failures} of {len(tests)} tests passed")
```

Output:

```text
PASS  test_astar_matches_dijkstra_on_random_maps
PASS  test_interrupted_action_is_halted
PASS  test_selector_falls_through_to_first_success
PASS  test_unreachable_goal_returns_empty_path
4 of 4 tests passed
```

Notice what the tests check. The property test checks three things on every random map: both searches agree on whether a path exists, their costs agree, and every step of the A\* path is a legal move. The behavior tree tests pin down exactly the subtle behaviour Chapter 6 had to get right: falling through to the first success, and halting a running action when a higher priority takes over. Tests like these are cheap to write while the code is fresh and catch regressions for the rest of the project.

## 15.3 Scenario tests

A **scenario test** sets up a specific situation, runs the AI for a while and checks the outcome: "a guard who hears a noise behind a wall investigates within five seconds", "a squad under fire reaches cover within three seconds", "a soldier with no ammunition reloads before attacking". The utility table in Chapter 7 and the guard timeline in Chapter 5 are scenario tests in disguise. Scenario tests belong in the build: when a designer retunes a curve, the scenarios show whether the important behaviours survived. They are also the way to pin down a bug once found: write the scenario that reproduces it, fix it, and keep the scenario forever.

## 15.4 Statistical tests

Many AI properties are statistical. No single run proves that a difficulty setting gives a 70 percent win rate, that a generator produces connected levels, or that an enemy is beatable. These need **statistical tests**: run many seeds, compute summary numbers, and check them against agreed ranges. This listing runs the cave generator from Chapter 12 for 200 seeds and checks three numbers a level designer cares about.

```python
# generator_stats.py
# A statistical regression test: run the cave generator over many seeds and
# check that the numbers designers care about stay inside agreed ranges.
from pcg import cave, regions

stats = []
for seed in range(200):
    wall = cave(50, 16, seed=seed)
    areas = regions(wall)
    total_open = sum(len(a) for a in areas)
    stats.append((len(areas), len(areas[0]) / total_open, total_open / (50 * 16)))

def summary(values):
    values = sorted(values)
    return values[0], values[len(values) // 2], values[-1]

checks = {
    "separate regions":          (summary([s[0] for s in stats]), (1, 12)),
    "share in largest region":   (summary([s[1] for s in stats]), (0.60, 1.00)),
    "open fraction of map":      (summary([s[2] for s in stats]), (0.25, 0.65)),
}
for name, ((lo, mid, hi), (allowed_lo, allowed_hi)) in checks.items():
    ok = allowed_lo <= lo and hi <= allowed_hi
    print(f"{name:<24} min {lo:6.2f}  median {mid:6.2f}  max {hi:6.2f}   "
          f"allowed {allowed_lo}-{allowed_hi}  {'PASS' if ok else 'FAIL'}")
worst = min(range(200), key=lambda i: stats[i][1])
print(f"worst seed for connectivity: {worst} (largest region holds {stats[worst][1]:.0%} of the open space)")
```

Output:

```text
separate regions         min   1.00  median   2.00  max   7.00   allowed 1-12  PASS
share in largest region  min   0.33  median   0.82  max   1.00   allowed 0.6-1.0  FAIL
open fraction of map     min   0.24  median   0.44  max   0.59   allowed 0.25-0.65  FAIL
worst seed for connectivity: 174 (largest region holds 33% of the open space)
```

Two checks fail, and that is the test doing its job. One sample in Chapter 12 looked fine, but over 200 seeds the worst cave keeps only a third of its open space in the main region, and some caves are too closed. Either the post-processing must fix such seeds (by joining regions, as Exercise 12.3 suggests) or the generator should reject and regenerate them. The worst seed is reported so a developer can look at it directly. This kind of test catches problems that inspecting a few outputs by eye never will, and running it on every change catches regressions as a generator evolves.

The same approach tests learned and adaptive systems: train or run with several seeds, measure success rates with confidence intervals, and fail the build if they leave the expected range.

## 15.5 Seeing what the AI is thinking

The best AI debugging tool is a view of the AI's internal state, live, in the running game. Studios invest heavily in these, and engine tools such as Unreal Engine's Gameplay Debugger and Visual Logger exist for this reason. Useful views include:

- the current state, behavior tree path or chosen utility action, with the scores of the alternatives;
- the path and its waypoints, the navigation mesh, and the corridor being followed;
- perception: view cones, lines of sight that succeeded and failed, heard sounds, the last known position;
- steering forces as arrows, colour-coded by behaviour;
- influence maps as heat maps, and the cover points considered with their scores.

The text equivalent for behavior trees is shown below: it records what every node returned on the last tick and prints the tree with those results, so you can see exactly which branch is running and why the others failed.

```python
# file: bt_debug.py
"""Record what every node of a behavior tree returned on the last tick and
print the tree with those results: a text version of a tree debugger."""
from bt import Composite, Inverter, Cooldown, Status

MARK = {Status.SUCCESS: "ok", Status.FAILURE: "fail", Status.RUNNING: "RUN"}


def instrument(node, record):
    """Wrap node.tick so each call stores its result in record[node]."""
    original = node.tick
    def traced(bb, _orig=original, _node=node):
        result = _orig(bb)
        record[_node] = result
        return result
    node.tick = traced
    for child in children(node):
        instrument(child, record)


def children(node):
    if isinstance(node, Composite):
        return node.children
    if isinstance(node, (Inverter, Cooldown)):
        return [node.child]
    return []


def render(node, record, prefix="", last=True, top=True):
    status = record.get(node)
    tag = f"[{MARK[status]}]" if status else "[ - ]"
    branch = "" if top else ("└── " if last else "├── ")
    lines = [f"{prefix}{branch}{tag:<6} {type(node).__name__} {node.name}"]
    kids = children(node)
    for i, child in enumerate(kids):
        extension = "" if top else ("    " if last else "│   ")
        lines += render(child, record, prefix + extension, i == len(kids) - 1, False)
    return lines
```

Here it is applied to a small soldier tree for two ticks with different blackboards.

```python
# tree_debugger_demo.py
from bt import Status, Selector, Sequence, Condition, Action
from bt_debug import instrument, render

tree = Selector("root", [
    Sequence("flee when hurt", [Condition("health < 30", lambda bb: bb["health"] < 30),
                                Action("run to safety", lambda bb: Status.RUNNING)]),
    Sequence("fight", [Condition("sees enemy", lambda bb: bb["sees_enemy"]),
                       Action("shoot", lambda bb: Status.SUCCESS)]),
    Action("patrol", lambda bb: Status.RUNNING),
])
record = {}
instrument(tree, record)
for bb in ({"health": 80, "sees_enemy": False}, {"health": 20, "sees_enemy": True}):
    record.clear()
    print(f"tick with health={bb['health']}, sees_enemy={bb['sees_enemy']}:")
    tree.tick(bb)
    print("\n".join(render(tree, record)))
```

Output:

```text
tick with health=80, sees_enemy=False:
[RUN]  Selector root
├── [fail] Sequence flee when hurt
│   ├── [fail] Condition health < 30
│   └── [ - ]  Action run to safety
├── [fail] Sequence fight
│   ├── [fail] Condition sees enemy
│   └── [ - ]  Action shoot
└── [RUN]  Action patrol
tick with health=20, sees_enemy=True:
[RUN]  Selector root
├── [RUN]  Sequence flee when hurt
│   ├── [ok]   Condition health < 30
│   └── [RUN]  Action run to safety
├── [ - ]  Sequence fight
│   ├── [ - ]  Condition sees enemy
│   └── [ - ]  Action shoot
└── [ - ]  Action patrol
```

In the first tick, both higher-priority branches failed at their first condition, so the soldier patrols. In the second, the flee branch's condition succeeded, its action is running, and the lower branches were never evaluated at all, marked with a dash. A designer who asks "why didn't it shoot? it could see the enemy" gets an immediate answer: shooting was never considered, because fleeing had priority.

## 15.6 Logging, tracing and replays

Visual debugging shows the present; logs show the past. A **decision log** records, per agent, each decision with a reason, as the Chapter 5 state machine did ("chase -> search (lost sight)"). Good logs are structured, so they can be filtered by agent, system and time; tagged with the frame number and seed; and cheap enough to leave on in development builds.

Combined with deterministic replays, logs make it possible to answer questions after the fact. A tester reports "at 14:03 the squad stopped moving". The developer loads the recording, jumps to that frame, and inspects every agent's state and log. Many studios also record AI state into a timeline that can be scrubbed backwards, which turns "what happened?" into "watch it happen".

## 15.7 Performance and budgets

AI code must fit its share of the frame. Three practices keep it there.

1. **Measure per system and per agent.** Use the engine's profiler, or Python's `cProfile` while prototyping, to see where time goes: pathfinding, perception raycasts, utility scoring, planning. Measure in the worst realistic case, such as the largest battle, not the average.
2. **Count work, not only time.** Node expansions per path, raycasts per frame and considerations scored per decision are stable, machine-independent measures that can be checked automatically in tests, unlike wall-clock times. The listings in Chapters 3 and 4 report expansions for this reason.
3. **Set budgets and enforce them.** Give each system a budget per frame, such as pathfinding 0.5 milliseconds or perception 40 raycasts, and make the systems respect it with time slicing (Chapter 4) and staggering (Chapter 9). Log and alert when a budget is exceeded.

## 15.8 A debugging checklist

When an AI misbehaves, these questions, in this order, find most bugs quickly.

1. **Can I reproduce it?** Get the seed, the inputs and the build. If not, add logging and wait for it.
2. **What did the agent know?** Check perception and memory. Many "dumb AI" bugs are perception bugs: the agent never saw the player, or remembered the wrong place.
3. **What did it decide, and why?** Check the state, tree path or scores at the moment it went wrong.
4. **Could it do what it decided?** Check the path, the navmesh, the reachability of the target. Many "stuck" bugs are missing navmesh connections.
5. **Did movement carry it out?** Check steering forces and blending. An agent that decided correctly may still be pushed into a wall by a strong avoidance force.
6. **Is it a design issue, not a code issue?** Sometimes the AI did exactly what its rules say and the rules are wrong. That is a tuning conversation with a designer.

## 15.9 Common mistakes

- **Non-deterministic simulations.** Without reproducibility, rare bugs cannot be fixed.
- **Testing one seed.** Generators and learned systems must be tested statistically.
- **No in-game AI visualisation.** Debugging behaviour from code alone is slow guesswork.
- **Logs without reasons.** "Changed state" tells you nothing; "changed state because the target moved out of range" tells you where to look.
- **Profiling the average case.** AI cost spikes in the worst moments: the big fight, the crowded square. Measure those.

## 15.10 Summary

AI bugs are behaviour bugs that emerge over time, so reproducibility comes first: own seeded random generators, fixed time steps, no hidden order dependence and recorded inputs. Unit tests pin down specific logic, property tests check rules over many random inputs, scenario tests check important behaviours in set-up situations, and statistical tests check distributions over many seeds; in this chapter, a statistical test found cave seeds that a single sample hid. Live visualisation, tree debuggers, structured decision logs and deterministic replays show what the AI knew and decided. Performance is managed by measuring per system in the worst case, counting work, and enforcing per-frame budgets.

## 15.11 Exercises

1. Add a property test for the funnel algorithm: on random corridors built from rectangles, the path's length must never exceed the length of the path through portal midpoints, and every path segment must stay inside the corridor polygons.
2. Write a scenario test for the Chapter 9 awareness model: a player visible at strength 0.5 for two seconds must make the guard at least suspicious, and a player never visible must leave it unaware.
3. Fix the cave generator so that `generator_stats.py` passes: join or remove small regions, and reject seeds whose open fraction falls outside the range. Then rerun the test.
4. Extend `bt_debug.py` so that it also prints, for each tick, the blackboard keys that any node read. (Hint: wrap the blackboard in a dictionary subclass that records accessed keys.)
5. Use `cProfile` to profile `flow_field_demo.py` from Chapter 4 and identify the function that takes most time. Propose an optimisation and measure it.
6. Design a decision-log format for a squad of four soldiers: list the fields, write three example entries, and describe how you would filter it to answer "why did Ben stop advancing at 14:03?".
