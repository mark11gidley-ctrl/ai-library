# Chapter 12: Graph algorithms: shortest paths, spanning trees and union-find


When edges carry weights, use Dijkstra’s algorithm for shortest paths from one source if no weight is negative, Bellman–Ford if some are, and Floyd–Warshall for all pairs at once on small graphs. To connect every vertex at minimum total cost, use Kruskal’s or Prim’s minimum spanning tree algorithm. Union-find, the structure behind Kruskal’s, is worth knowing on its own.

## 12.1 Weighted graphs

An adjacency list for a weighted graph stores (neighbour, weight) pairs. The examples in this chapter use this small directed road network, with travel times in minutes:

```python
import heapq
from math import inf

roads = {
    "home":    [("cafe", 4), ("park", 1)],
    "park":    [("cafe", 2), ("library", 5)],
    "cafe":    [("library", 1), ("office", 7)],
    "library": [("office", 3)],
    "office":  [],
}
```

The length of a path is the sum of its weights, and a shortest path minimises that sum. BFS is not enough: it minimises the number of edges, and the direct road home → cafe (4 minutes) is slower than home → park → cafe (3 minutes).

## 12.2 Dijkstra’s algorithm

Edsger Dijkstra published this algorithm in 1959. It grows a set of vertices whose shortest distance is final, always finalising next the unfinished vertex with the smallest tentative distance. When it finalises a vertex u, it relaxes each edge u → v: if going through u gives v a shorter tentative distance, it records it. A min-heap of (distance, vertex) pairs picks the next vertex.

The version below uses lazy deletion: instead of decreasing a key inside the heap, which `heapq` cannot do, it pushes a new pair and skips stale pairs when they are popped.

```python
def dijkstra(g, source):
    dist = {u: inf for u in g}
    parent = {source: None}
    dist[source] = 0
    heap = [(0, source)]
    while heap:
        d, u = heapq.heappop(heap)
        if d > dist[u]:
            continue                       # stale entry: u was already finalised
        for v, w in g[u]:
            if d + w < dist[v]:            # relax the edge u -> v
                dist[v] = d + w
                parent[v] = u
                heapq.heappush(heap, (dist[v], v))
    return dist, parent


def path_to(parent, target):
    if target not in parent:
        return None
    path = []
    while target is not None:
        path.append(target)
        target = parent[target]
    return path[::-1]


dist, parent = dijkstra(roads, "home")
assert dist == {"home": 0, "park": 1, "cafe": 3, "library": 4, "office": 7}
assert path_to(parent, "office") == ["home", "park", "cafe", "library", "office"]
```

Each edge can push one heap entry, so the heap holds O(E) entries and each operation costs O(log E) = O(log V). The total is O((V + E) log V). (With a Fibonacci heap, introduced by Fredman and Tarjan in 1987, the bound improves to O(E + V log V), though binary heaps are usually faster in practice.)

**Why it needs non-negative weights.** The algorithm’s correctness rests on one claim: when the smallest tentative distance is popped, no later path can improve it, because every other path leaves through vertices that are already at least as far away and can only get longer. A negative edge breaks that claim.

The textbook form of the algorithm makes the claim explicit by keeping a set of finished vertices and never touching them again:

```python
def dijkstra_textbook(g, source):
    dist = {u: inf for u in g}
    dist[source] = 0
    done, heap = set(), [(0, source)]
    while heap:
        d, u = heapq.heappop(heap)
        if u in done:
            continue
        done.add(u)                        # u's distance is now final
        for v, w in g[u]:
            if v not in done and d + w < dist[v]:
                dist[v] = d + w
                heapq.heappush(heap, (dist[v], v))
    return dist


tricky = {"s": [("a", 1), ("b", 5)], "a": [], "b": [("a", -10)]}
assert dijkstra_textbook(tricky, "s")["a"] == 1    # wrong: s -> b -> a costs 5 - 10 = -5
```

The lazy version above keeps no finished set, so on this small graph it would process a a second time and happen to find −5. On larger graphs with negative edges that re-processing can take exponential time. Neither version is safe with negative weights; Section 12.4 gives the algorithm that is.

## 12.3 A\* search

When you want the path to one particular target, A\* (Hart, Nilsson and Raphael, 1968) speeds up Dijkstra’s algorithm by preferring vertices that look closer to the goal. It orders the heap by g(v) + h(v), where g is the distance found so far and h is a heuristic estimate of the remaining distance. If h never overestimates (it is admissible), A\* still returns a shortest path. With h = 0 it is exactly Dijkstra. On a grid with four-way moves, the Manhattan distance |Δrow| + |Δcol| is admissible.

```python
def astar_grid(grid, start, goal, use_heuristic=True):
    """Fewest steps through '.' cells from start to goal; '#' is a wall.
    Returns (steps, number of cells expanded)."""
    rows, cols = len(grid), len(grid[0])
    def h(p):
        return abs(p[0] - goal[0]) + abs(p[1] - goal[1]) if use_heuristic else 0
    g_cost = {start: 0}
    heap = [(h(start), 0, start)]
    expanded = 0
    while heap:
        f, g, (r, c) = heapq.heappop(heap)
        if g > g_cost[(r, c)]:
            continue
        expanded += 1
        if (r, c) == goal:
            return g, expanded
        for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != "#":
                ng = g + 1
                if ng < g_cost.get((nr, nc), inf):
                    g_cost[(nr, nc)] = ng
                    heapq.heappush(heap, (ng + h((nr, nc)), ng, (nr, nc)))
    return None, expanded


maze = ["..........",
        ".########.",
        "..........",
        ".........."]
assert astar_grid(maze, (2, 0), (2, 9)) == (9, 10)                       # A*
assert astar_grid(maze, (2, 0), (2, 9), use_heuristic=False) == (9, 27)  # Dijkstra
```

Both find the 9-step path, but A\* expands only the 10 cells on it, while Dijkstra’s algorithm expands 27 of the 32 open cells because it searches in every direction at once.

Route planners and game path-finding use A\* with geographic or geometric heuristics.

## 12.4 Bellman–Ford

The Bellman–Ford algorithm, from work by Richard Bellman (1958) and Lester Ford, handles negative weights. It relaxes every edge V − 1 times. A shortest path uses at most V − 1 edges, and after round k every shortest path of at most k edges has been found. If a V-th round still improves some distance, the graph contains a negative cycle reachable from the source, and shortest paths are undefined because you could loop forever to reduce the cost. The cost is O(VE).

```python
def bellman_ford(g, source):
    dist = {u: inf for u in g}
    dist[source] = 0
    edges = [(u, v, w) for u in g for v, w in g[u]]
    for _ in range(len(g) - 1):
        changed = False
        for u, v, w in edges:
            if dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
                changed = True
        if not changed:
            break                      # converged early
    for u, v, w in edges:
        if dist[u] + w < dist[v]:
            raise ValueError("negative cycle reachable from source")
    return dist


assert bellman_ford(tricky, "s") == {"s": 0, "a": -5, "b": 5}
assert bellman_ford(roads, "home") == dist                 # agrees with Dijkstra

neg_cycle = {"s": [("a", 1)], "a": [("b", -2)], "b": [("a", 1)]}
try:
    bellman_ford(neg_cycle, "s")
except ValueError:
    pass
else:
    raise AssertionError("expected a negative cycle")
```

Negative cycle detection has real uses: in currency exchange, take each edge weight as −log(rate), and a negative cycle is a sequence of trades that ends with more money than it started with (an arbitrage opportunity).

## 12.5 Floyd–Warshall

To find shortest distances between every pair of vertices, the Floyd–Warshall algorithm (Floyd, 1962, building on Warshall’s 1962 transitive-closure algorithm) is a three-line dynamic program. After considering intermediate vertices 0 to k, d\[i\]\[j\] is the shortest path from i to j that uses only those as stopovers; adding vertex k either helps or it does not. The cost is O(V³) time and O(V²) memory, so it suits graphs with a few hundred vertices. It handles negative edges, and a negative value on the diagonal reveals a negative cycle.

```python
def floyd_warshall(n, edges):
    d = [[0 if i == j else inf for j in range(n)] for i in range(n)]
    for u, v, w in edges:
        d[u][v] = min(d[u][v], w)
    for k in range(n):
        dk = d[k]
        for i in range(n):
            dik = d[i][k]
            if dik == inf:
                continue
            row = d[i]
            for j in range(n):
                if dik + dk[j] < row[j]:
                    row[j] = dik + dk[j]
    return d


d = floyd_warshall(4, [(0, 1, 5), (0, 3, 10), (1, 2, 3), (2, 3, 1)])
assert d[0][3] == 9 and d[1][3] == 4 and d[3][0] == inf
```

## 12.6 Union-find

A union-find (disjoint-set) structure tracks a partition of items into groups and supports two operations: `find(x)`, which returns a representative of x’s group, and `union(x, y)`, which merges two groups. Each group is a tree of parent pointers whose root is the representative.

Two simple tricks make it astonishingly fast:

- **Union by size:** attach the smaller tree under the larger, so trees stay shallow.
- **Path compression:** during `find`, point the nodes you pass through closer to the root. The version below uses path halving, which points each node at its grandparent.

With both, a sequence of m operations on n items costs O(m · α(n)), where α is the inverse Ackermann function, a result due to Robert Tarjan (1975). α(n) is at most 4 for any n that could fit in the physical universe, so in practice each operation is constant time.

```python
class UnionFind:
    def __init__(self, items=()):
        self.parent = {x: x for x in items}
        self.size = {x: 1 for x in items}
        self.groups = len(self.parent)

    def add(self, x):
        if x not in self.parent:
            self.parent[x], self.size[x] = x, 1
            self.groups += 1

    def find(self, x):
        parent = self.parent
        while parent[x] != x:
            parent[x] = parent[parent[x]]     # path halving
            x = parent[x]
        return x

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False                      # already together
        if self.size[ra] < self.size[rb]:
            ra, rb = rb, ra
        self.parent[rb] = ra                  # smaller tree under larger
        self.size[ra] += self.size[rb]
        self.groups -= 1
        return True


uf = UnionFind(range(6))
uf.union(0, 1); uf.union(1, 2); uf.union(3, 4)
assert uf.find(2) == uf.find(0) and uf.find(3) != uf.find(0)
assert uf.groups == 3                         # {0, 1, 2}, {3, 4}, {5}
assert uf.union(2, 0) is False
```

Union-find answers “are these two connected?” while edges keep arriving, detects cycles in undirected graphs (an edge whose ends are already connected closes a cycle), and groups duplicate records.

## 12.7 Minimum spanning trees

A spanning tree of a connected, undirected, weighted graph is a set of V − 1 edges that connects every vertex without cycles. A minimum spanning tree (MST) has the smallest total weight. MSTs plan cheapest networks of cables, pipes or roads, and they underlie clustering methods.

Both classic algorithms rely on the **cut property**: for any split of the vertices into two sides, the lightest edge crossing the split belongs to some MST. This is also why they are greedy algorithms that are provably correct, a theme Chapter 13 develops.

**Kruskal’s algorithm** (1956) sorts all edges by weight and adds each edge that joins two different components, using union-find to check. Cost: O(E log E) for the sort.

**Prim’s algorithm** (1957, discovered earlier by Vojtěch Jarník in 1930) grows one tree from a start vertex, always adding the cheapest edge that leaves the tree, using a heap. Cost: O(E log V).

```python
def kruskal(vertices, edges):
    uf = UnionFind(vertices)
    tree = []
    for w, u, v in sorted(edges):
        if uf.union(u, v):
            tree.append((u, v, w))
            if len(tree) == len(vertices) - 1:
                break
    return tree


def prim(adj, start):
    in_tree, tree = {start}, []
    heap = [(w, start, v) for v, w in adj[start]]
    heapq.heapify(heap)
    while heap and len(in_tree) < len(adj):
        w, u, v = heapq.heappop(heap)
        if v in in_tree:
            continue
        in_tree.add(v)
        tree.append((u, v, w))
        for x, wx in adj[v]:
            if x not in in_tree:
                heapq.heappush(heap, (wx, v, x))
    return tree


city_edges = [(7, "A", "B"), (5, "A", "D"), (8, "B", "C"), (9, "B", "D"),
              (7, "B", "E"), (5, "C", "E"), (15, "D", "E"), (6, "D", "F"),
              (8, "E", "F"), (9, "E", "G"), (11, "F", "G")]
vertices = sorted({x for _, u, v in city_edges for x in (u, v)})
adj = {x: [] for x in vertices}
for w, u, v in city_edges:
    adj[u].append((v, w))
    adj[v].append((u, w))

k_tree, p_tree = kruskal(vertices, city_edges), prim(adj, "A")
assert len(k_tree) == len(p_tree) == len(vertices) - 1
assert sum(w for *_, w in k_tree) == sum(w for *_, w in p_tree) == 39
```

When several edges share a weight there can be more than one MST, but every MST has the same total weight, which is why the test compares totals rather than edge lists.

## 12.8 Summary

| Problem | Algorithm | Cost | Conditions |
| --- | --- | --- | --- |
| Shortest paths, unweighted | BFS | O(V + E) |  |
| Single source, non-negative weights | Dijkstra with a binary heap | O((V + E) log V) | No negative edges |
| Single target with a good estimate | A\* | Often far less than Dijkstra | Admissible heuristic |
| Single source, any weights | Bellman–Ford | O(VE) | Detects negative cycles |
| Shortest paths in a DAG | Relax edges in topological order | O(V + E) | No cycles; negative edges allowed |
| All pairs | Floyd–Warshall | O(V³) | Small graphs |
| Minimum spanning tree | Kruskal or Prim | O(E log V) | Undirected, connected |
| Dynamic connectivity, merges only | Union-find | Nearly O(1) per operation |  |

## 12.9 Common mistakes

- Running Dijkstra’s algorithm with negative weights. Depending on the version, it returns wrong answers or takes exponential time, without any error.
- Forgetting the stale-entry check in lazy Dijkstra, which wastes time re-scanning the edges of vertices that are already final.
- Running an MST algorithm on a directed graph. Directed graphs need different algorithms (minimum arborescences).
- Writing union-find without path compression or union by size, which can degrade to O(n) per operation.
- Using an inadmissible A\* heuristic and expecting optimal paths.

## Chapter 12 exercises

1. *(Level 1)* Run Dijkstra’s algorithm by hand on the road network from “park”, listing the order in which vertices are finalised.
2. *(Level 1)* Use union-find to count the connected components of an undirected graph given as an edge list.
3. *(Level 2)* Network delay: given directed weighted edges and a source, return how long until a signal reaches every vertex, or −1 if some vertex is unreachable.
4. *(Level 2)* Find the cheapest flight from one city to another with at most k stops. Explain why plain Dijkstra’s algorithm is not enough, and adapt Bellman–Ford.
5. *(Level 2)* Compute single-source shortest paths in a DAG in O(V + E) by relaxing edges in topological order, and use it to find the longest path in a DAG.
6. *(Level 3)* Prove the cut property, and use it to prove that Kruskal’s algorithm returns a minimum spanning tree.
