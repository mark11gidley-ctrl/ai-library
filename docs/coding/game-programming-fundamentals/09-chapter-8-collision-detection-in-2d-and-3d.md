# Chapter 8: Collision detection in 2D and 3D


Did the bullet hit the enemy? Is the player standing on the floor? Can the guard see through that doorway? Is the mouse over the button? All of these are **collision detection** questions: do two shapes touch, and if so, where and by how much? This chapter builds the standard tests from simple to general, then shows how games avoid testing every object against every other. Chapter 9 covers what to do once a collision is found.

## 8.1 Two problems: detection and response

Collision handling splits into two separate jobs:

- **Detection** answers "do these overlap, and how?". It is pure geometry and returns facts: yes or no, the point of contact, the direction to push them apart (the **contact normal**), and how far (the **penetration depth**).
- **Response** decides what happens: stop, slide, bounce, take damage, pick up the coin. That is physics and game rules, and it is Chapter 9.

Keeping them separate lets the same detection code serve physics, triggers (an invisible box that starts a cutscene), line-of-sight checks and mouse picking.

Detection itself has two phases. The **narrow phase** tests one pair of shapes exactly. The **broad phase** cheaply rules out pairs that cannot possibly touch, so the narrow phase runs only on likely candidates. Section 8.8 covers the broad phase; everything before it is narrow phase.

## 8.2 Choosing shapes

Game objects are rarely tested against their exact drawn outline. Instead each has one or more simple **collision shapes** (also called colliders or bounding volumes):

| Shape | 2D / 3D | Strengths | Weaknesses |
| --- | --- | --- | --- |
| Axis-aligned bounding box (**AABB**) | rectangle / box, edges parallel to the axes | fastest test; perfect for tiles and walls | cannot rotate; poor fit for round or diagonal things |
| **Circle** / **sphere** | centre and radius | very fast; rotation does not matter | poor fit for long or flat things |
| **Capsule** | a segment with a radius | smooth for characters: slides over steps and corners | slightly more maths |
| Oriented box (**OBB**) / convex **polygon** | any rotation | tight fit for crates, cars, ramps | needs the separating axis test |
| Triangle **mesh** | 3D | exact level geometry | expensive; usually static only |

Most character controllers in 3D engines use a capsule. Most 2D platformers use AABBs. Use the simplest shape that makes the game feel right: players forgive a hitbox that is a little smaller than the sprite far more readily than one that is larger.

## 8.3 Axis-aligned boxes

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

## 8.4 Circles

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

## 8.5 The separating axis theorem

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

## 8.6 Rays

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

## 8.7 Moving objects and tunnelling

Every test above is **discrete**: it looks at where objects are at one instant. If a bullet moves 50 pixels per step and a wall is 10 pixels thick, the bullet can be in front of the wall on one step and behind it on the next, never overlapping it. That is **tunnelling**, mentioned in Chapter 2.

There are four fixes, in increasing cost:

1. **Smaller steps:** a higher physics rate, or splitting fast objects' movement into several sub-steps.
2. **Thicker walls and slower objects:** a design fix, and often the right one.
3. **Ray cast the movement:** for small fast things like bullets, cast a ray from the old position to the new one and take the first hit. This is cheap and exact.
4. **Swept (continuous) collision:** compute the exact time of first contact during the step for the moving shape. A moving circle against a static box is the same as a ray against the box grown by the radius. Physics engines offer this as **continuous collision detection** (CCD), usually as a per-object option because it costs more.

## 8.8 The broad phase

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

## 8.9 Layers, masks and triggers

Not every pair should be tested at all. Bullets should not hit the player who fired them; enemies need not collide with each other; pickups only care about the player. Engines handle this with **collision layers** and **masks**: each object is on one or more layers and has a mask of layers it reacts to, stored as bits in an integer. A pair is tested only if each object's mask includes the other's layer, a check of one bitwise AND per object. Unity, Godot and Box2D all work this way, under slightly different names.

A **trigger** (Godot calls it an `Area`; Box2D, a sensor) is a shape that detects overlaps but is never pushed. Doors that open when approached, checkpoints, damage zones and coin pickups are all triggers.

## 8.10 Collision in 3D engines

The ideas carry straight over to 3D: spheres, AABBs, capsules, oriented boxes, rays and SAT all work with an extra coordinate, and broad phases become octrees or BVHs. What changes is scale and difficulty: triangle meshes, many more contact cases, and the cost of getting robust results with floating point. That is why nearly every 3D game uses a physics library rather than hand-written collision: NVIDIA PhysX (used by Unity for 3D), Havok, Jolt Physics (used by *Horizon Forbidden West* and available in Godot), Bullet, and Unreal's own Chaos. Box2D is the dominant 2D library and underlies Unity's 2D physics. Knowing what they do inside, which is this chapter, is what lets you configure them, pick the right shapes and debug them when objects fall through the floor.

## Common mistakes

- **Testing exact sprite outlines** instead of simple shapes, and paying for it in speed and odd snagging.
- **Hitboxes bigger than the art,** which feels unfair. Make them slightly smaller.
- **Forgetting the touching case,** so objects resting exactly on a floor flicker between colliding and not.
- **Integer rectangles for float positions,** so slow objects never move or collide inconsistently. Keep positions as floats.
- **Testing every pair,** which is fine for 50 objects and fatal for 2000.
- **Ignoring tunnelling** for fast objects.
- **Separating detection from response poorly,** so collision code also decides damage, sounds and scoring.

## Summary

- Split collision into detection (geometry) and response (physics and rules), and detection into broad and narrow phases.
- AABBs overlap when their ranges overlap on both axes; circles when centre distance is below the radius sum.
- Clamp to find the closest point for circle-versus-box; SAT handles convex polygons and gives the minimum translation vector.
- Ray casts answer "what is first along this line?" and fix tunnelling for bullets.
- Spatial hashes, trees and sort-and-sweep keep the number of tests near linear.
- Layers, masks and triggers decide which pairs matter; 3D games use physics libraries built on these ideas.

## Exercises

8.1 Write `point_in_aabb(px, py, box)` and `point_in_circle(px, py, circle)`. Use them to report which of three buttons, given as rectangles, a mouse click at (210, 95) lands on.

8.2 Write `point_in_triangle(p, a, b, c)` using the sign of the 2D cross product (Section 3.6): the point is inside if it is on the same side of all three edges. Test a point inside, outside and exactly on an edge.

8.3 A bullet moves from (0, 50) to (300, 50) in one step. Using `ray_aabb` with a direction that is *not* normalised, (300, 0), show that the returned t is between 0 and 1 exactly when the wall `(100, 0, 20, 80)` is hit during the step. What is the hit point?

8.4 Change `spatial_hash` to use cells of 10, 40 and 200 pixels, and print the number of tests for each. Explain the pattern.

8.5 Represent layers as bits: `PLAYER = 1`, `ENEMY = 2`, `BULLET = 4`, `PICKUP = 8`. Give each object a `layer` and a `mask`, and write `should_test(a, b)`. Show that a player bullet hits enemies but not the player or pickups.
