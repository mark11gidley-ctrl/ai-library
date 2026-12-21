# Chapter 11: Graphs: representation and traversal


A graph is a set of vertices joined by edges, and it models anything made of connections: roads, networks, dependencies, social ties, game states. Store most graphs as adjacency lists, and two traversals, breadth-first search and depth-first search, each O(V + E), answer a remarkable number of questions on their own: reachability, shortest unweighted paths, components, cycles and dependency order.

## 11.1 Vocabulary

- A graph G = (V, E) has a set V of vertices (nodes) and a set E of edges. We write V and E for their counts too.
- **Undirected** edges go both ways (friendship); **directed** edges go one way (following someone, a task depending on another).
- **Weighted** edges carry a number such as distance or cost.
- The **degree** of a vertex is its number of edges; in a directed graph, in-degree and out-degree count incoming and outgoing edges.
- A **path** is a sequence of vertices joined by edges; a **cycle** is a path that returns to its start.
- An undirected graph is **connected** if every vertex can reach every other. Its maximal connected pieces are its **components**.
- A **DAG** is a directed acyclic graph, the shape of every dependency system.
- A graph is **sparse** when E is close to V, and **dense** when E is close to V². Most real graphs are sparse.
- A tree is a connected undirected graph with no cycles; it always has exactly V − 1 edges.

## 11.2 Representations

| Representation | Memory | Is u–v an edge? | List neighbours of u | Best for |
| --- | --- | --- | --- | --- |
| Adjacency list (dict of lists or sets) | O(V + E) | O(degree), or O(1) with sets | O(degree) | Almost everything, especially sparse graphs |
| Adjacency matrix (V × V table) | O(V²) | O(1) | O(V) | Dense graphs; algorithms that use matrix operations |
| Edge list (list of pairs) | O(E) | O(E) | O(E) | Input formats; Kruskal’s algorithm (Chapter 12) |

In Python a dictionary from each vertex to a list of neighbours is the idiomatic adjacency list. The helper below builds one from an edge list.

```python
from collections import defaultdict, deque

def build_graph(edges, directed=False):
    g = defaultdict(list)
    for u, v in edges:
        g[u].append(v)
        if not directed:
            g[v].append(u)
        else:
            g.setdefault(v, [])           # make sure sinks appear as keys
    return g


#   A --- B --- E        F --- G
#   |     |
#   C --- D
graph = build_graph([("A", "B"), ("A", "C"), ("B", "D"), ("C", "D"),
                     ("B", "E"), ("F", "G")])
assert sorted(graph["B"]) == ["A", "D", "E"]
```

## 11.3 Breadth-first search

Breadth-first search (BFS) explores outward from a start vertex in layers: first all vertices one edge away, then two edges away, and so on. A queue holds the frontier. Because it reaches vertices in order of distance, BFS finds **shortest paths in unweighted graphs**. Recording each vertex’s parent lets you rebuild the path.

```python
def bfs_shortest_path(g, start, goal):
    parent = {start: None}
    queue = deque([start])
    while queue:
        u = queue.popleft()
        if u == goal:
            path = []
            while u is not None:          # walk the parent links back
                path.append(u)
                u = parent[u]
            return path[::-1]
        for v in g[u]:
            if v not in parent:           # mark when queued, not when popped
                parent[v] = u
                queue.append(v)
    return None


assert bfs_shortest_path(graph, "A", "E") == ["A", "B", "E"]
assert bfs_shortest_path(graph, "C", "E") in (["C", "A", "B", "E"], ["C", "D", "B", "E"])
assert bfs_shortest_path(graph, "A", "G") is None
```

Each vertex is queued at most once and each edge examined at most twice, so BFS is O(V + E). Marking a vertex as seen when it is queued, not when it is popped, prevents the same vertex from being queued many times.

## 11.4 Depth-first search

Depth-first search (DFS) follows one path as far as it can before backing up. It is naturally recursive, and it reveals structure that BFS does not: cycles, the order in which vertices finish, and articulation points. It is also O(V + E).

```python
def dfs_recursive(g, start, seen=None, order=None):
    if seen is None:
        seen, order = set(), []
    seen.add(start)
    order.append(start)
    for v in g[start]:
        if v not in seen:
            dfs_recursive(g, v, seen, order)
    return order


def dfs_iterative(g, start):
    seen, order, stack = set(), [], [start]
    while stack:
        u = stack.pop()
        if u in seen:
            continue
        seen.add(u)
        order.append(u)
        for v in reversed(g[u]):           # reversed: visit neighbours in listed order
            if v not in seen:
                stack.append(v)
    return order


assert dfs_recursive(graph, "A") == ["A", "B", "D", "C", "E"]
assert dfs_iterative(graph, "A") == dfs_recursive(graph, "A")
```

Prefer the iterative version for large graphs, since a long path can exceed Python’s recursion limit.

## 11.5 Connected components and grids

Running a traversal from every vertex not yet seen labels each component in O(V + E) total.

```python
def connected_components(g):
    seen, components = set(), []
    for s in g:
        if s not in seen:
            comp = dfs_iterative(g, s)
            seen.update(comp)
            components.append(sorted(comp))
    return components


assert connected_components(graph) == [["A", "B", "C", "D", "E"], ["F", "G"]]
```

Many grid puzzles are graph problems where each cell is a vertex joined to its four neighbours. You do not need to build the graph; generate neighbours on the fly.

**Worked example: counting islands.** In a grid of “1” (land) and “0” (water), count the groups of land cells connected horizontally or vertically.

```python
def count_islands(grid):
    rows, cols = len(grid), len(grid[0]) if grid else 0
    seen = set()

    def flood(r, c):
        queue = deque([(r, c)])
        seen.add((r, c))
        while queue:
            r, c = queue.popleft()
            for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if (0 <= nr < rows and 0 <= nc < cols
                        and grid[nr][nc] == "1" and (nr, nc) not in seen):
                    seen.add((nr, nc))
                    queue.append((nr, nc))

    islands = 0
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == "1" and (r, c) not in seen:
                flood(r, c)
                islands += 1
    return islands


sea = ["11000",
       "11000",
       "00100",
       "00011"]
assert count_islands(sea) == 3
```

## 11.6 Detecting cycles

**Undirected graphs.** During DFS, finding an already-seen neighbour that is not the vertex you came from means a cycle.

**Directed graphs.** An already-seen vertex is not enough, because two paths can reach the same vertex without a cycle. Colour each vertex white (unvisited), grey (on the current DFS path) or black (finished). An edge to a grey vertex points back into the current path, so it closes a cycle.

```python
def has_directed_cycle(g):
    WHITE, GREY, BLACK = 0, 1, 2
    colour = {u: WHITE for u in g}

    def visit(u):
        colour[u] = GREY
        for v in g[u]:
            if colour[v] == GREY:
                return True                # back edge: a cycle
            if colour[v] == WHITE and visit(v):
                return True
        colour[u] = BLACK
        return False

    return any(colour[u] == WHITE and visit(u) for u in list(g))


dag = build_graph([("shop", "cook"), ("cook", "eat"), ("shop", "eat")], directed=True)
assert not has_directed_cycle(dag)          # two paths to "eat", but no cycle
loop = build_graph([("a", "b"), ("b", "c"), ("c", "a")], directed=True)
assert has_directed_cycle(loop)
```

## 11.7 Topological sort

A topological order of a DAG lists the vertices so that every edge points forward: each task comes after everything it depends on. Build systems, package managers, spreadsheet recalculation and course planners all need one. A topological order exists exactly when the graph has no directed cycle.

**Kahn’s algorithm** (1962) repeatedly removes a vertex with in-degree 0, which has no remaining prerequisites. If vertices remain when none has in-degree 0, there is a cycle.

```python
def topological_sort(g):
    indegree = {u: 0 for u in g}
    for u in g:
        for v in g[u]:
            indegree[v] += 1
    ready = deque(u for u in g if indegree[u] == 0)
    order = []
    while ready:
        u = ready.popleft()
        order.append(u)
        for v in g[u]:
            indegree[v] -= 1
            if indegree[v] == 0:
                ready.append(v)
    if len(order) != len(g):
        raise ValueError("graph has a cycle")
    return order


courses = build_graph([("intro", "data structures"), ("intro", "discrete math"),
                       ("data structures", "algorithms"), ("discrete math", "algorithms"),
                       ("algorithms", "compilers")], directed=True)
order = topological_sort(courses)
position = {c: i for i, c in enumerate(order)}
assert all(position[u] < position[v] for u in courses for v in courses[u])
assert order[0] == "intro" and order[-1] == "compilers"
```

The alternative is DFS-based: list each vertex when it finishes, then reverse the list. Both are O(V + E). Python’s standard library includes `graphlib.TopologicalSorter`, which takes each node’s predecessors and can also hand out batches of tasks that are ready to run in parallel.

```python
from graphlib import TopologicalSorter, CycleError

ts = TopologicalSorter({"eat": {"cook"}, "cook": {"shop"}})   # node: its prerequisites
assert list(ts.static_order()) == ["shop", "cook", "eat"]

try:
    list(TopologicalSorter({"a": {"b"}, "b": {"a"}}).static_order())
except CycleError:
    pass
else:
    raise AssertionError("expected CycleError")
```

## 11.8 Bipartite graphs

A graph is bipartite if its vertices can be split into two groups with every edge going between the groups, such as job applicants and jobs. BFS decides this in O(V + E) by colouring each vertex the opposite colour of its parent; an edge between two vertices of the same colour proves it is not bipartite. Equivalently, a graph is bipartite exactly when it has no cycle of odd length.

```python
def is_bipartite(g):
    colour = {}
    for s in g:
        if s in colour:
            continue
        colour[s] = 0
        queue = deque([s])
        while queue:
            u = queue.popleft()
            for v in g[u]:
                if v not in colour:
                    colour[v] = 1 - colour[u]
                    queue.append(v)
                elif colour[v] == colour[u]:
                    return False
    return True


assert is_bipartite(build_graph([(1, 2), (2, 3), (3, 4), (4, 1)]))        # even cycle
assert not is_bipartite(build_graph([(1, 2), (2, 3), (3, 1)]))            # odd cycle
```

## 11.9 Choosing a traversal

| Question | Use |
| --- | --- |
| Fewest edges from s to t | BFS |
| Can s reach t? Which vertices can s reach? | BFS or DFS |
| Connected components, flood fill | BFS or DFS |
| Cycle in an undirected graph | DFS (or union-find, Chapter 12) |
| Cycle in a directed graph | DFS with three colours, or Kahn’s algorithm |
| Order tasks by dependencies | Topological sort |
| Two-colouring, bipartite matching setup | BFS |
| Shortest path with weights | Dijkstra or Bellman–Ford (Chapter 12) |

## 11.10 Common mistakes

- Forgetting to mark vertices as seen, which loops forever on any cycle.
- Marking vertices when they are popped from the BFS queue instead of when they are pushed, which queues duplicates.
- Using BFS for shortest paths in a weighted graph.
- Checking only one start vertex in a graph that may be disconnected.
- Recursive DFS on a graph with long paths, which hits the recursion limit.

## Chapter 11 exercises

1. *(Level 1)* Convert an adjacency list into an adjacency matrix and back.
2. *(Level 1)* Return the number of edges in the shortest path between two cells of a grid maze, where `#` is a wall, moving in four directions.
3. *(Level 2)* In the word ladder puzzle, change one letter at a time to turn “cold” into “warm”, using only words from a given list. Find the shortest sequence with BFS.
4. *(Level 2)* Clone an undirected graph given as a dictionary, so that the copy shares no lists with the original.
5. *(Level 2)* Given course prerequisites as pairs, return a valid order to take all courses or report that it is impossible.
6. *(Level 3)* In a grid of oranges where 2 is rotten, 1 is fresh and 0 is empty, each minute every rotten orange rots its four neighbours. Return the minutes until no fresh orange remains, or −1 if some never rot. Use multi-source BFS.
