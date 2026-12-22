# Chapter 3: Graphs, grids and A* pathfinding


Pathfinding finds a route from where a character is to where it wants to be, around walls and through doors, at the lowest cost. This chapter builds A*, the algorithm almost every game uses, on a grid map. It explains heuristics and why they matter, compares A* with Dijkstra's algorithm and greedy search on the same map, and finishes by turning a jagged grid path into a smooth one.

## 3.1 The level as a graph

Pathfinding algorithms do not work on levels; they work on **graphs**. A graph is a set of **nodes** (places) connected by **edges** (ways to move between places), each edge with a **cost** (how expensive the move is, usually distance, sometimes time or danger). Turning a level into a graph is a design decision, and the three common choices are:

- **Grids**: each cell is a node, and edges join neighbouring cells. Simple to build and to edit, natural for tile-based games and real-time strategy games, but wasteful in open areas and blocky to walk.
- **Waypoint graphs**: designers or tools place points around the level and connect those with a clear line between them. Compact, but characters can only stand on the network, and placing points by hand is slow.
- **Navigation meshes**: the walkable floor is divided into convex polygons, and edges join polygons that share a side. The standard in 3D games since the mid-2000s. Chapter 4 covers them.

The search algorithm is the same for all three, so this chapter uses grids, which are easiest to see. *Data Structures and Algorithms* covers graph representations and breadth-first search in depth; here we go straight to the algorithm games use.

The grid module reads a map from text. Walls are `#`, floor is `.`, and mud `~` costs three times as much to cross, which lets us test that the search really minimises cost rather than steps. Moves go in eight directions, and diagonal moves are forbidden when they would cut the corner of a wall, which stops characters clipping through the edges of buildings.

```python
# file: grid.py
"""Text-based grid maps: '#' wall, '.' floor, '~' mud (costs 3), 'S' start, 'G' goal;
any other letter is open floor that labels a place."""
import math

COSTS = {".": 1.0, "S": 1.0, "G": 1.0, "~": 3.0}
STEPS4 = [(1, 0), (-1, 0), (0, 1), (0, -1)]
STEPS8 = STEPS4 + [(1, 1), (1, -1), (-1, 1), (-1, -1)]


class Grid:
    def __init__(self, text, diagonal=True):
        self.rows = [list(line) for line in text.strip("\n").split("\n")]
        self.h, self.w = len(self.rows), len(self.rows[0])
        self.diagonal = diagonal
        self.start = self.find("S")
        self.goal = self.find("G")

    def find(self, ch):
        for y, row in enumerate(self.rows):
            if ch in row:
                return (row.index(ch), y)
        return None

    def passable(self, cell):
        x, y = cell
        return 0 <= x < self.w and 0 <= y < self.h and self.rows[y][x] != "#"

    def terrain(self, cell):
        return COSTS.get(self.rows[cell[1]][cell[0]], 1.0)   # letters mark open floor

    def neighbours(self, cell):
        x, y = cell
        for dx, dy in (STEPS8 if self.diagonal else STEPS4):
            nxt = (x + dx, y + dy)
            if not self.passable(nxt):
                continue
            # No cutting corners: a diagonal move needs both side cells open.
            if dx and dy and not (self.passable((x + dx, y)) and self.passable((x, y + dy))):
                continue
            yield nxt

    def cost(self, a, b):
        step = math.sqrt(2) if a[0] != b[0] and a[1] != b[1] else 1.0
        return step * (self.terrain(a) + self.terrain(b)) / 2

    def render(self, path=(), marks=None):
        rows = [r[:] for r in self.rows]
        for (x, y) in path:
            if rows[y][x] in ".~":
                rows[y][x] = "*"
        for (x, y), ch in (marks or {}).items():
            rows[y][x] = ch
        return "\n".join("".join(r) for r in rows)


def octile(a, b):
    dx, dy = abs(a[0] - b[0]), abs(a[1] - b[1])
    return max(dx, dy) + (math.sqrt(2) - 1) * min(dx, dy)


def manhattan(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])
```

The cost of a step is its length, one for straight moves and the square root of two for diagonals, multiplied by the average terrain cost of the two cells. The `render` method draws a path on the map with `*`.

## 3.2 From Dijkstra to A*

**Dijkstra's algorithm** (Dijkstra 1959) finds the cheapest path from a start node by exploring outward in order of distance. It keeps a priority queue of nodes ordered by the cost to reach them, called g. It repeatedly removes the cheapest node, marks it done, and updates the costs of its neighbours. Because it always expands the cheapest unfinished node, the first time it reaches the goal it has found the cheapest path. Its weakness is that it explores in every direction equally, including away from the goal.

**A\*** (Hart, Nilsson and Raphael 1968) adds a guess. For each node it estimates the remaining cost to the goal with a **heuristic** h, and orders the queue by f = g + h: the cost so far plus the estimated cost to go. Nodes in the direction of the goal look cheap and are explored first; nodes behind the start look expensive and are explored late or never. With a good heuristic, A\* explores a narrow band around the best path instead of a widening circle.

A\* is still guaranteed to find the cheapest path, provided the heuristic is **admissible**: it never overestimates the true remaining cost. If it is also **consistent**, meaning the estimate never drops by more than the cost of a step, A\* never needs to revisit a node it has closed. The straight-line distance is admissible because no path is shorter than a straight line.

Here is A\* written for any graph. It takes functions for neighbours, step cost and heuristic, so the same code searches grids, navigation meshes and waypoint graphs.

```python
# file: astar.py
"""A* search over any graph described by neighbours() and cost() functions."""
import heapq
import itertools


def astar(start, goal, neighbours, cost, heuristic, weight=1.0):
    """Return (path, path_cost, nodes_expanded). path is [] if goal unreachable."""
    tie = itertools.count()                       # breaks ties without comparing nodes
    open_heap = [(weight * heuristic(start, goal), next(tie), start)]
    g = {start: 0.0}
    came_from = {start: None}
    closed = set()
    while open_heap:
        _, _, node = heapq.heappop(open_heap)
        if node in closed:
            continue                              # a stale, more expensive duplicate
        if node == goal:
            path = []
            while node is not None:
                path.append(node)
                node = came_from[node]
            return path[::-1], g[goal], len(closed)
        closed.add(node)
        for nxt in neighbours(node):
            new_g = g[node] + cost(node, nxt)
            if new_g < g.get(nxt, float("inf")):
                g[nxt] = new_g
                came_from[nxt] = node
                f = new_g + weight * heuristic(nxt, goal)
                heapq.heappush(open_heap, (f, next(tie), nxt))
    return [], float("inf"), len(closed)


def zero(a, b):
    return 0.0
```

Three details make this implementation correct and fast.

1. **Stale entries are skipped, not removed.** When a cheaper route to a node is found, the code pushes a new entry rather than updating the old one, because Python's `heapq` cannot decrease a key in place. When the old, more expensive entry is popped later, the `closed` check discards it. This "lazy deletion" is the standard approach in practice.
2. **A counter breaks ties.** If two entries have the same f, the heap compares the next item in the tuple. Without the counter it would compare nodes, which may not be comparable at all.
3. **The path is rebuilt backwards.** Each node records the node it was reached from; following those links from the goal gives the path in reverse.

## 3.3 Choosing a heuristic

The heuristic must match how the agent moves.

- **Manhattan distance**, the sum of horizontal and vertical distance, is exact for four-direction movement with no obstacles and admissible for it. With diagonal moves it overestimates.
- **Octile distance** is exact for eight-direction movement with diagonals costing the square root of two: take as many diagonal steps as the smaller difference, then go straight. Use it for eight-direction grids.
- **Euclidean distance**, the straight line, is admissible for any movement but underestimates on grids, so A\* explores more than it needs to.

If terrain costs vary, the heuristic should assume the cheapest terrain everywhere, or it may overestimate. Our map's cheapest terrain costs one per unit, so octile distance stays admissible.

The closer an admissible heuristic is to the truth, the fewer nodes A\* expands. A heuristic of zero turns A\* into Dijkstra's algorithm. A heuristic that overestimates, multiplied by a **weight** greater than one, makes A\* greedier: it explores fewer nodes but may return a longer path. A huge weight ignores g almost entirely, which is **greedy best-first search**. This listing runs all four on the same map.

```python
# file: maps.py
"""Maps shared by the pathfinding examples."""

CAVERN = """
##########################
#S.......#...............#
#........#.......~~~~....#
#........#.......~~~~....#
#....#####.......~~~~....#
#....#...........~~~~....#
#....#...######..~~~~....#
#........#....#..........#
#........#....#.......G..#
##########################
"""
```

The comparison itself imports the map and runs each search in turn.

```python
# compare_searches.py
from grid import Grid, octile
from astar import astar, zero
from maps import CAVERN

grid = Grid(CAVERN)
searches = {
    "Dijkstra (h = 0)": dict(heuristic=zero),
    "A* (octile)": dict(heuristic=octile),
    "Weighted A* (w=2)": dict(heuristic=octile, weight=2.0),
    "Greedy best-first": dict(heuristic=lambda a, b: 1000 * octile(a, b)),
}
for name, kw in searches.items():
    path, cost, expanded = astar(grid.start, grid.goal, grid.neighbours, grid.cost, **kw)
    print(f"{name:<19} cost {cost:6.2f}   cells expanded {expanded:3}")
path, _, _ = astar(grid.start, grid.goal, grid.neighbours, grid.cost, octile)
print(grid.render(path))
```

Output:

```text
Dijkstra (h = 0)    cost  27.31   cells expanded 131
A* (octile)         cost  27.31   cells expanded  71
Weighted A* (w=2)   cost  28.14   cells expanded  41
Greedy best-first   cost  29.31   cells expanded  27
##########################
#S.......#...............#
#.*......#.......~~~~....#
#.*......#.......~~~~....#
#..*.#####.......~~~~....#
#..*.#..********.~~~~....#
#..*.#.*.######.*~~~~....#
#...***..#....#..*****...#
#........#....#.......G..#
##########################
```

The numbers show the trade-off clearly. Dijkstra and A\* find the same cheapest path, but A\* expands about half as many cells. Weighted A\* expands fewer again and returns a path about three percent more expensive. Greedy search expands the fewest but returns the most expensive path. In the drawn path, notice that A\* skirts the lower edge of the mud patch instead of crossing it. The route along the edge is exactly as long as a route through the mud, so any extra cost for mud makes the edge route strictly cheaper.

Weighted A\* is a genuinely useful tool in games. Its paths are guaranteed to cost no more than the weight times the optimum, and players rarely notice a path a few percent longer, while they always notice a frame-rate stutter. Many games search with a weight between 1.1 and 1.5.

## 3.4 What A* costs, and how games keep it cheap

A\* on a grid of N cells takes time roughly proportional to N log N in the worst case, when the goal is unreachable and every cell is explored. That worst case matters: a request for a path to a sealed room explores the entire map before giving up. Some standard defences:

- **Check reachability first.** Label each connected region of the map once, with a flood fill, and refuse requests whose start and goal are in different regions. This turns the worst case into a lookup.
- **Cap the search.** Stop after a fixed number of expansions and return the best partial path, toward the node with the lowest h. The agent walks toward the goal and asks again later.
- **Spread searches over frames.** Run a few hundred expansions per frame for each request. Chapter 4 shows how.
- **Use a coarser graph.** Hierarchical pathfinding, navigation meshes and waypoint graphs have far fewer nodes than a fine grid. Chapter 4 again.
- **Cache.** Many agents often want paths to the same few places, such as a base or an objective. A flow field (Chapter 4) computes one answer for all of them.

The benchmark collection at Moving AI Lab (Sturtevant 2012) provides thousands of maps from commercial games with known optimal path costs, which makes it the standard way to test a grid pathfinder for correctness and speed.

## 3.5 Smoothing the path

A grid path zigzags: it can only move in eight directions, so a diagonal route across an open room becomes a staircase. Characters that follow it cell by cell look robotic. The fix is to keep only the waypoints the character actually needs. From each kept waypoint, look ahead along the path for the farthest point that can be reached in a straight line without touching a wall, and jump straight there. This is called **string pulling**, because it is like pulling a string tight along the path.

```python
# file: smoothing.py
"""Line of sight on a grid and greedy path smoothing ("string pulling")."""


def line_of_sight(grid, a, b, samples_per_cell=4):
    """True if the straight segment between cell centres a and b crosses no wall
    and no mud. Samples the segment densely, which is simple and robust."""
    (x0, y0), (x1, y1) = a, b
    n = max(abs(x1 - x0), abs(y1 - y0)) * samples_per_cell
    for i in range(n + 1):
        t = i / n if n else 0.0
        x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        # Check every cell the agent's centre could touch at this sample.
        for cx in {int(x + 0.5 - 1e-9), int(x + 0.5 + 1e-9)}:
            for cy in {int(y + 0.5 - 1e-9), int(y + 0.5 + 1e-9)}:
                if not grid.passable((cx, cy)) or grid.terrain((cx, cy)) > 1.0:
                    return False
    return True


def smooth(grid, path):
    """Keep only the waypoints needed: from each kept point, jump to the
    farthest later point that is still directly visible."""
    if len(path) < 3:
        return list(path)
    out, i = [path[0]], 0
    while i < len(path) - 1:
        j = len(path) - 1
        while j > i + 1 and not line_of_sight(grid, path[i], path[j]):
            j -= 1
        out.append(path[j])
        i = j
    return out
```

This listing smooths the A\* path from the previous section and marks the kept waypoints with their numbers.

```python
# smooth_path.py
import math
from grid import Grid, octile
from astar import astar
from smoothing import smooth
from maps import CAVERN

def length(points):
    return sum(math.dist(a, b) for a, b in zip(points, points[1:]))

grid = Grid(CAVERN)
path, cost, _ = astar(grid.start, grid.goal, grid.neighbours, grid.cost, octile)
waypoints = smooth(grid, path)
print(f"A* path:      {len(path)} cells, length {length(path):.2f}")
print(f"smoothed:     {len(waypoints)} waypoints, length {length(waypoints):.2f}")
print("waypoints:", waypoints)
marks = {p: str(i) for i, p in enumerate(waypoints)}
print(grid.render(marks=marks))
```

Output:

```text
A* path:      25 cells, length 27.31
smoothed:     8 waypoints, length 26.24
waypoints: [(1, 1), (4, 7), (6, 7), (9, 5), (15, 5), (16, 6), (17, 7), (22, 8)]
##########################
#0.......#...............#
#........#.......~~~~....#
#........#.......~~~~....#
#....#####.......~~~~....#
#....#...3.....4.~~~~....#
#....#...######.5~~~~....#
#...1.2..#....#..6.......#
#........#....#.......7..#
##########################
```

Twenty-five cells become eight waypoints, and the walked length drops by about a unit because the character now cuts across open space instead of zigzagging. The steering code from Chapter 2 can follow these waypoints directly.

The line-of-sight test checks every cell the character's centre could touch along the segment and refuses to cross mud, so the smoothed path keeps the same cost profile as the original. It is deliberately conservative: it treats a segment that grazes a wall corner as blocked. That keeps characters off corners, which is usually what you want, but it means this greedy method does not always find the shortest smooth path.

For better results there are **any-angle** algorithms such as Theta\* (Nash et al. 2007), which do the line-of-sight check during the search rather than afterward and produce paths close to the true shortest straight-line route. On navigation meshes, the funnel algorithm in Chapter 4 produces the exact shortest path through the corridor of polygons.

## 3.6 Variations you will meet

A\* has many relatives. You do not need to implement them all, but you should know what they are for.

- **Bidirectional search** runs one search forward from the start and one backward from the goal and stops when they meet. Useful when both ends are known and the graph is large.
- **Jump Point Search** (Harabor and Grastien 2011) speeds up A\* on uniform-cost grids by skipping over runs of open cells that cannot be part of a better path, often by an order of magnitude, with the same optimal result.
- **Iterative deepening A\*** (IDA\*) uses almost no memory by repeating depth-first searches with an increasing cost limit. Rarely used in games today but standard for puzzles such as sliding tiles.
- **D\* Lite** (Koenig and Likhachev 2002) repairs an existing path when the map changes instead of searching from scratch, which suits units exploring unknown or changing terrain.
- **Hierarchical A\*** (HPA\*, Botea et al. 2004) searches a coarse abstraction of the map first and refines only the parts it needs. Chapter 4.

## 3.7 Common mistakes

- **An inadmissible heuristic by accident.** Using Manhattan distance with diagonal moves, or forgetting that terrain can cost less than one, silently produces non-optimal paths.
- **Corner cutting.** Allowing diagonal moves between two walls lets characters walk through the corner of a building.
- **Searching for unreachable goals.** Without a reachability check, a path to a sealed area explores the whole map every time it is requested.
- **Comparing nodes in the heap.** Without a tie-breaker, equal priorities make Python compare nodes, which fails for nodes that cannot be ordered.
- **Following the raw grid path.** Characters stair-step across open rooms; smooth the path and let steering handle the motion.

## 3.8 Summary

Pathfinding searches a graph built from the level: a grid, a waypoint graph or a navigation mesh. Dijkstra's algorithm finds the cheapest path by expanding nodes in order of cost so far; A\* adds an admissible heuristic estimate of the cost remaining and finds the same path while expanding far fewer nodes. The heuristic must match the movement rules: Manhattan for four directions, octile for eight. Weighting the heuristic trades path quality for speed with a known bound. Games protect themselves from A\*'s worst case with reachability checks, search caps, time slicing and coarser graphs, and smooth grid paths by string pulling.

## 3.9 Exercises

1. Change the mud's cost in `COSTS` to 1.0, so that it costs the same as floor. Predict whether the path changes and whether its cost changes, then run the listing and check.
2. Run `compare_searches.py` with `Grid(CAVERN, diagonal=False)` and the Manhattan heuristic. How do the costs and expansions compare with the eight-direction version?
3. Write `connected_regions(grid)` that labels every passable cell with a region number using a flood fill, and a `reachable(a, b)` check that uses it. Add a sealed room to the map and confirm that requests into it return immediately.
4. Add a maximum expansion count to `astar`. When it runs out, return the path to the closed node with the smallest heuristic value. Test it with a limit of 20.
5. Prove that octile distance is admissible on an eight-direction grid where every terrain cost is at least one.
6. Modify `astar` to accept several goal cells and stop at whichever is cheapest to reach, using the minimum heuristic over all goals. A unit looking for the nearest health pack is the classic use.
