# Chapter 4: Navigation meshes, flow fields and hierarchical pathfinding


A\* on a fine grid works, but it does not scale to large 3D levels, hundreds of units or long journeys. This chapter covers the three standard answers: navigation meshes, which describe walkable space with a few large polygons; flow fields, which answer one question for many units at once; and hierarchy and time slicing, which keep long searches from stalling a frame.

## 4.1 Navigation meshes

A **navigation mesh**, or navmesh, divides the walkable floor of a level into **convex polygons**. Convex matters: inside a convex polygon, any two points can be joined by a straight line that stays inside it, so a character can walk freely within a polygon without any further pathfinding. Polygons that share an edge are neighbours, and the shared edge is called a **portal**.

Navmeshes have three big advantages over grids.

1. **Fewer nodes.** An open courtyard that would be thousands of grid cells is one or two polygons, so A\* has far less to search.
2. **Exact shape.** Polygons follow walls at any angle, so paths hug real geometry instead of a staircase approximation.
3. **Freedom of position.** Characters can stand anywhere inside a polygon, not only on cell centres or waypoints, which makes movement and formation positions natural.

Nobody builds navmeshes by hand for large levels. Tools generate them from level geometry, taking into account the character's radius, height, maximum slope and step height. The most widely used is Mikko Mononen's open-source Recast and Detour library, which voxelises the level, finds walkable surfaces, and builds polygons. It is the basis of Unreal Engine's navigation system and of many in-house engines. Unity and Godot ship their own navmesh baking; the *Unity and C#* and *Godot and GDScript* books cover those components. Characters of different sizes usually get separate navmeshes, because a gap a goblin fits through may block a giant.

## 4.2 Searching a navmesh

Searching a navmesh is A\* again: the nodes are polygons, the edges are portals, and the cost between neighbours is the distance between polygon centres. The result is a **corridor**, the sequence of polygons the character will walk through. A corridor is not yet a path: the character still needs exact points to walk to. Walking from centre to centre would zigzag needlessly through wide polygons.

The **funnel algorithm** turns a corridor into the shortest path through it. Picture standing at the start, looking through the first portal. Its two ends define a funnel, a wedge of directions you can walk in a straight line. Step through the portals one by one, narrowing the wedge to each new portal's ends. When the next portal lies entirely to one side of the wedge, the straight line must bend: the wedge's corner on that side becomes a waypoint, and the process restarts from there. The result touches only the corners the path has to bend around. The version here follows Mononen's "simple stupid funnel algorithm" (Mononen 2010), which does it in a single loop.

```python
# file: navmesh.py
"""A tiny navigation mesh: convex polygons, A* over polygons, and the
funnel algorithm to pull the corridor into the shortest straight path."""
import math
from astar import astar


def cross(o, a, b):
    """Twice the signed area of triangle o-a-b: > 0 if b is left of o->a."""
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


class NavMesh:
    def __init__(self, polygons):
        self.polys = polygons                      # each: list of (x, y), anticlockwise
        self.centre = [(sum(p[0] for p in poly) / len(poly),
                        sum(p[1] for p in poly) / len(poly)) for poly in polygons]
        self.links = {i: {} for i in range(len(polygons))}   # i -> {j: (left, right)}
        edges = {}
        for i, poly in enumerate(polygons):
            for k in range(len(poly)):
                a, b = poly[k], poly[(k + 1) % len(poly)]
                key = frozenset((a, b))
                if key in edges:
                    j, (ja, jb) = edges[key]
                    # Leaving polygon i through edge a->b: b is on the left.
                    self.links[i][j] = (b, a)
                    self.links[j][i] = (jb, ja)
                else:
                    edges[key] = (i, (a, b))

    def locate(self, p):
        for i, poly in enumerate(self.polys):
            if all(cross(poly[k], poly[(k + 1) % len(poly)], p) >= 0 for k in range(len(poly))):
                return i
        return None

    def find_path(self, start, goal):
        s, g = self.locate(start), self.locate(goal)
        if s is None or g is None:
            return None, []
        corridor, _, _ = astar(
            s, g,
            neighbours=lambda i: self.links[i].keys(),
            cost=lambda i, j: math.dist(self.centre[i], self.centre[j]),
            heuristic=lambda i, j: math.dist(self.centre[i], self.centre[j]))
        portals = [self.links[a][b] for a, b in zip(corridor, corridor[1:])]
        return corridor, funnel(start, goal, portals)


def funnel(start, goal, portals):
    """Simple stupid funnel algorithm (after Mononen 2010)."""
    portals = [(start, start)] + portals + [(goal, goal)]
    path = [start]
    apex, left, right = start, portals[0][0], portals[0][1]
    apex_i = left_i = right_i = 0
    i = 1
    while i < len(portals):
        pl, pr = portals[i]
        # Try to narrow the funnel from the right side.
        if cross(apex, right, pr) >= 0:
            if apex == right or cross(apex, left, pr) < 0:
                right, right_i = pr, i
            else:                                  # right crossed over left
                path.append(left)
                apex, apex_i = left, left_i
                left = right = apex
                left_i = right_i = apex_i
                i = apex_i + 1
                continue
        # Try to narrow the funnel from the left side.
        if cross(apex, left, pl) <= 0:
            if apex == left or cross(apex, right, pl) > 0:
                left, left_i = pl, i
            else:                                  # left crossed over right
                path.append(right)
                apex, apex_i = right, right_i
                left = right = apex
                left_i = right_i = apex_i
                i = apex_i + 1
                continue
        i += 1
    if path[-1] != goal:
        path.append(goal)
    return path
```

The level in this test is a U shape built from five rectangles, so the path from the bottom of the left arm to the bottom of the right arm has to go up, across and down.

```python
# navmesh_demo.py
from navmesh import NavMesh

def rect(x0, y0, x1, y1):           # anticlockwise corners
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]

# A U-shaped level: down the left, across the top, down the right.
mesh = NavMesh([
    rect(0, 0, 4, 7),     # 0 left column, lower part
    rect(0, 7, 4, 10),    # 1 top-left corner
    rect(4, 7, 12, 10),   # 2 top corridor
    rect(12, 7, 16, 10),  # 3 top-right corner
    rect(12, 0, 16, 7),   # 4 right column, lower part
])
corridor, path = mesh.find_path((2, 1), (14, 1))
print("polygon corridor:", corridor)
print("straight path:   ", path)
corridor, path = mesh.find_path((1, 9), (6, 8))
print("short trip:      ", corridor, path)
```

Output:

```text
polygon corridor: [0, 1, 2, 3, 4]
straight path:    [(2, 1), (4, 7), (12, 7), (14, 1)]
short trip:       [1, 2] [(1, 9), (6, 8)]
```

The corridor visits all five polygons, but the path needs only two corners: the inner corners of the U at (4, 7) and (12, 7). A trip inside open space produces a straight line with no waypoints at all. That is the shortest path through the corridor, exactly, with no smoothing step.

Two practical notes. First, real characters have width, so they should not walk precisely on a corner; either the navmesh is shrunk by the character radius when it is built, as Recast does, or the path is pushed away from corners afterward. Second, finding the start polygon is a search in itself. The `locate` method here tests every polygon, which is fine for five; real systems use a spatial index.

## 4.3 Off-mesh links and special movement

Not all movement happens on the floor. Characters jump gaps, climb ladders, vault low walls, use doors and take teleporters. Navmesh systems represent these as **off-mesh links**: extra edges between two points on the mesh, with their own cost and an animation or action to play. The search treats them like any other edge. When the character reaches a link, the movement layer hands control to the animation that performs it, then resumes steering on the other side.

Links can also be conditional: a door that is locked for some characters, a ladder only humans can climb. The simplest way to support this is to give each link a set of flags and pass the character's capabilities into the neighbour function, skipping links it cannot use.

## 4.4 Flow fields

When many units head for the same place, running A\* for each one repeats almost the same work again and again. A **flow field** flips the problem around. Run Dijkstra's algorithm once, outward from the goal, to compute every cell's cost to the goal; this is the **integration field**. Then give each cell an arrow pointing at its cheapest neighbour; this is the **flow field**. Any unit anywhere just reads the arrow under its feet and follows it. The technique was popularised for large real-time strategy crowds, notably in Elijah Emerson's account of the pathfinding in *Supreme Commander 2* (Emerson 2013).

```python
# file: flowfield.py
"""Flow fields: one Dijkstra pass from the goal gives every cell its cost to
the goal; each cell then points at its cheapest neighbour."""
import heapq

ARROWS = {(1, 0): ">", (-1, 0): "<", (0, 1): "v", (0, -1): "^",
          (1, 1): "\\", (-1, -1): "\\", (1, -1): "/", (-1, 1): "/"}


def integration_field(grid, goal):
    dist = {goal: 0.0}
    heap = [(0.0, goal)]
    while heap:
        d, cell = heapq.heappop(heap)
        if d > dist[cell]:
            continue
        for nxt in grid.neighbours(cell):       # moves are symmetric on our grids
            nd = d + grid.cost(cell, nxt)
            if nd < dist.get(nxt, float("inf")):
                dist[nxt] = nd
                heapq.heappush(heap, (nd, nxt))
    return dist


def flow_field(grid, dist):
    flow = {}
    for cell in dist:
        best = min(grid.neighbours(cell), key=lambda n: dist.get(n, float("inf")), default=None)
        if best is not None and dist[best] < dist[cell]:
            flow[cell] = (best[0] - cell[0], best[1] - cell[1])
    return flow


def render_flow(grid, flow, goal):
    marks = {cell: ARROWS[d] for cell, d in flow.items()}
    marks[goal] = "G"
    return grid.render(marks=marks)
```

This listing builds a field toward the goal on the Chapter 3 map, then sends fifty units at it. In the drawing, `>`, `<`, `^` and `v` are straight moves, and `\` and `/` are diagonals. The small sealed room in the middle keeps its dots because no arrow can reach it.

```python
# flow_field_demo.py
import random
from grid import Grid, octile
from astar import astar
from maps import CAVERN
from flowfield import integration_field, flow_field, render_flow

grid = Grid(CAVERN)
goal = grid.goal
dist = integration_field(grid, goal)
flow = flow_field(grid, dist)
print(render_flow(grid, flow, goal))

# Fifty units scattered over the map all head for the goal.
rng = random.Random(3)
floor = [c for c in dist if c != goal]
units = rng.sample(floor, 50)
astar_work = sum(astar(u, goal, grid.neighbours, grid.cost, octile)[2] for u in units)
print(f"one flow field explored {len(dist)} cells for all 50 units")
print(f"50 separate A* searches expanded {astar_work} cells in total")

steps = 0
while any(u != goal for u in units):
    units = [u if u == goal else (u[0] + flow[u][0], u[1] + flow[u][1]) for u in units]
    steps += 1
print(f"every unit reached the goal within {steps} steps")
```

Output:

```text
##########################
#\\\v////#\\\\\\>>>>\\v//#
#\\\v////#\\\\\\v//\\\v//#
#\\\v<<<<#\\\\\\v/\\\\v//#
#\\\v#####\\\\\\v/\\\\v//#
#\\\v#>>>>>>>>>\v\\\\\v//#
#\\\v#//^######\\\\\\\v//#
#>>>>>//^#....#\\\\\\\v//#
#///////^#....#>>>>>>>G<<#
##########################
one flow field explored 164 cells for all 50 units
50 separate A* searches expanded 1668 cells in total
every unit reached the goal within 25 steps
```

One field explores each reachable cell once, 164 cells, and serves all fifty units. Fifty separate A\* searches expand about ten times as many cells in total. The gap grows with the number of units, which is why flow fields are the standard for large crowds heading to shared destinations.

Flow fields have costs of their own. A field covers the whole map, so memory grows with map size and with the number of distinct goals, and a field must be recomputed when its goal moves. Large games divide the map into sectors, compute fields only for the sectors on a coarse route, and cache them. Units also still need steering: the field says which way to go, while separation and avoidance from Chapter 2 keep units from piling into each other.

## 4.5 Hierarchical pathfinding

People plan long journeys in layers: first which cities to drive through, then which roads, then which lanes. **Hierarchical pathfinding** does the same. HPA\* (Botea, Müller and Schaeffer 2004) divides a grid into square clusters, finds the entrances between neighbouring clusters, and precomputes the cost of crossing each cluster between its entrances. A long search runs on this small abstract graph of entrances, which finds the sequence of clusters, and then refines only the first part of the route into cells. The paper reports paths within about one percent of optimal, at a fraction of the search effort, on maps from commercial games.

The idea generalises: a strategy game might plan across regions, then across a navmesh, then steer locally. The important property is that the coarse plan can be refined lazily. A unit only needs the next few metres in detail; the rest can be refined as it walks, by which time the world may have changed anyway.

## 4.6 Spreading work across frames

Even a fast search is too slow if fifty units ask for paths in the same frame. A **path service** queues requests and gives each a small budget of node expansions per frame. A character whose path is not ready yet can start walking toward the goal in a straight line or play a short "thinking" animation. Players do not notice a path that arrives a few frames late; they always notice a frame that takes too long.

Python generators make this easy to write: `yield` pauses the search mid-loop and `next()` resumes it, keeping all its state.

```python
# file: sliced.py
"""A* that does a fixed amount of work per call, so a long search can be
spread over several frames. It is a generator: next() runs one slice."""
import heapq
import itertools


def astar_sliced(start, goal, neighbours, cost, heuristic, budget=20):
    tie = itertools.count()
    open_heap = [(heuristic(start, goal), next(tie), start)]
    g, came_from, closed = {start: 0.0}, {start: None}, set()
    work = 0
    while open_heap:
        _, _, node = heapq.heappop(open_heap)
        if node in closed:
            continue
        if node == goal:
            path = []
            while node is not None:
                path.append(node)
                node = came_from[node]
            return path[::-1]                   # becomes StopIteration.value
        closed.add(node)
        for nxt in neighbours(node):
            new_g = g[node] + cost(node, nxt)
            if new_g < g.get(nxt, float("inf")):
                g[nxt], came_from[nxt] = new_g, node
                heapq.heappush(open_heap, (new_g + heuristic(nxt, goal), next(tie), nxt))
        work += 1
        if work % budget == 0:
            yield len(closed)                   # pause: "come back next frame"
    return []


class PathService:
    """Runs many path requests, giving each a slice of work per frame."""
    def __init__(self):
        self.jobs = {}                          # name -> generator
        self.results = {}

    def request(self, name, search):
        self.jobs[name] = search

    def tick(self):
        for name, job in list(self.jobs.items()):
            try:
                next(job)
            except StopIteration as done:
                self.results[name] = done.value
                del self.jobs[name]
```

Here three soldiers request paths in the same frame, with a budget of ten expansions each per frame.

```python
# path_service_demo.py
from grid import Grid, octile
from maps import CAVERN
from sliced import astar_sliced, PathService

grid = Grid(CAVERN)
service = PathService()
for name, start in [("archer", (1, 1)), ("knight", (6, 7)), ("scout", (20, 1))]:
    service.request(name, astar_sliced(start, grid.goal, grid.neighbours,
                                       grid.cost, octile, budget=10))
frame = 0
while service.jobs:
    frame += 1
    service.tick()
    finished = ", ".join(f"{n} ({len(p)} cells)" for n, p in service.results.items())
    print(f"frame {frame}: still searching {sorted(service.jobs)}; done: {finished or '-'}")
```

Output:

```text
frame 1: still searching ['archer', 'knight', 'scout']; done: -
frame 2: still searching ['archer', 'knight']; done: scout (8 cells)
frame 3: still searching ['archer']; done: scout (8 cells), knight (17 cells)
frame 4: still searching ['archer']; done: scout (8 cells), knight (17 cells)
frame 5: still searching ['archer']; done: scout (8 cells), knight (17 cells)
frame 6: still searching ['archer']; done: scout (8 cells), knight (17 cells)
frame 7: still searching ['archer']; done: scout (8 cells), knight (17 cells)
frame 8: still searching []; done: scout (8 cells), knight (17 cells), archer (25 cells)
```

The scout's short search finishes on the second frame and the knight's on the third, while the archer's long one takes eight frames. No frame does more than thirty expansions of work, however many long requests are queued. A production service would also prioritise requests, such as units near the camera first, and cancel requests whose agents have died or changed their minds.

## 4.7 Changing worlds

Levels change during play: doors close, bridges collapse, players build walls. Each representation copes differently.

- **Grids** update a cell and invalidate any cached paths through it. Agents whose next waypoints became blocked re-plan. D\* Lite (Chapter 3) repairs paths incrementally.
- **Navmeshes** are rebuilt in tiles. Recast divides the mesh into tiles so that a change only rebuilds the tiles it touches. Moving obstacles such as vehicles are often handled by local avoidance instead of carving the mesh.
- **Flow fields** must be recomputed for affected sectors, which is another reason to divide them into sectors.

A simple, robust rule covers most games: validate the next few waypoints every so often, and re-plan when one becomes blocked or when the agent has drifted far from its path.

## 4.8 Common mistakes

- **Walking polygon centres.** A navmesh corridor followed centre to centre zigzags. Use the funnel algorithm.
- **Ignoring agent radius.** Paths that touch corners exactly make characters scrape walls. Shrink the mesh or offset the path.
- **One navmesh for every size of character.** Large characters get stuck in gaps built for small ones.
- **Recomputing flow fields every frame.** Recompute when the goal or the map changes, and cache by goal.
- **Synchronous path requests.** A burst of requests causes a frame spike. Queue and slice them.

## 4.9 Summary

Navigation meshes describe walkable space as convex polygons, which gives fewer search nodes, paths that follow real geometry and freedom of position. A\* over polygons finds a corridor, and the funnel algorithm pulls it into the exact shortest path. Off-mesh links handle jumps, ladders and doors. Flow fields compute one Dijkstra pass from a goal that every unit can follow, which beats per-unit A\* for crowds with shared destinations. Hierarchical pathfinding plans on a coarse abstraction and refines lazily. A path service spreads search work across frames so that no frame overruns its budget.

## 4.10 Exercises

1. Add a sixth rectangle to the navmesh demo that connects the bottoms of the two arms directly, and confirm that the path now runs straight across. Then make the new rectangle very narrow; does the path still use it?
2. Extend `NavMesh` with off-mesh links: `add_link(a_point, b_point, cost)`. Represent each link as an extra edge between the polygons containing its ends. Test a "jump" across a gap.
3. The flow field drawing uses arrows that point to the cheapest neighbour. Units following it move in only eight directions. Compute a smoother direction for each cell by taking the gradient of the integration field (the difference of costs left and right, up and down) and compare the paths.
4. Implement a two-level hierarchy on the Chapter 3 map: divide it into 6 by 5 clusters, find the entrance cells along each shared border, connect entrances inside each cluster with A\*, and search the entrance graph. Compare the path cost with plain A\*.
5. Give `PathService` priorities: each request carries a priority, and the service spends its total budget of 30 expansions per frame on the highest-priority job first. What can go wrong for low-priority requests, and how would you prevent it?
