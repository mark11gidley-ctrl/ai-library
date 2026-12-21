# Appendix B: Complexity cheat sheet


Average-case costs unless marked. n is the number of items; V and E are vertex and edge counts; h is tree height.

## Python built-in structures

| Structure | Fast operations | Slow operations |
| --- | --- | --- |
| `list` | Index, assign, `len`, `append` (amortized), `pop()`: O(1) | `insert(i)`, `pop(i)`, `in`, `index`, `remove`: O(n); slicing: O(k) |
| `dict` | Get, set, delete, `in`: O(1) | Worst case O(n) per operation under heavy collisions |
| `set` | Add, remove, `in`: O(1) | Intersection O(min(m, n)); union O(m + n) |
| `collections.deque` | `append`, `appendleft`, `pop`, `popleft`: O(1) | Indexing the middle: O(n) |
| `heapq` on a list | `heap[0]`: O(1); push, pop: O(log n); `heapify`: O(n) | Search or delete arbitrary item: O(n) |
| Sorted list with `bisect` | Search: O(log n) | `insort`: O(n) because of shifting |
| `str` | Index, `len`: O(1) | Concatenation in a loop: O(n²) worst case; use `join` |

## Data structures built in this book

| Structure | Search | Insert | Delete | Notes |
| --- | --- | --- | --- | --- |
| Dynamic array | O(n) | O(1) amortized at end | O(n) in middle | Chapter 2 |
| Singly linked list | O(n) | O(1) at head or tail | O(1) at head; O(n) by value | Chapter 3 |
| Doubly linked list | O(n) | O(1) at a known node | O(1) at a known node | Chapter 3 |
| Stack, queue, ring buffer | n/a | O(1) | O(1) | Chapter 4 |
| Hash table | O(1) | O(1) | O(1) | O(n) worst case; Chapter 5 |
| Binary search tree | O(h) | O(h) | O(h) | h can be n; Chapter 7 |
| AVL tree | O(log n) | O(log n) | O(log n) | Chapter 8 |
| Binary heap | O(n) | O(log n) | O(log n) for the minimum | Chapter 8 |
| Trie | O(L) for length L | O(L) | O(L) | Chapter 8 |
| Union-find | find: almost O(1) | union: almost O(1) | n/a | Chapter 12 |

## Algorithms

| Algorithm | Time | Space | Chapter |
| --- | --- | --- | --- |
| Binary search | O(log n) | O(1) | 9 |
| Insertion sort | O(n²), O(n) if nearly sorted | O(1) | 9 |
| Merge sort | O(n log n) | O(n) | 9 |
| Quicksort, random pivot | O(n log n) expected | O(log n) | 9 |
| Heapsort | O(n log n) | O(1) | 9 |
| Counting sort | O(n + k) | O(n + k) | 9 |
| Quickselect | O(n) expected | O(1) extra in place | 9 |
| BFS, DFS | O(V + E) | O(V) | 11 |
| Topological sort | O(V + E) | O(V) | 11 |
| Dijkstra (binary heap) | O((V + E) log V) | O(V + E) | 12 |
| Bellman–Ford | O(VE) | O(V) | 12 |
| Floyd–Warshall | O(V³) | O(V²) | 12 |
| Kruskal, Prim | O(E log V) | O(V + E) | 12 |
| Huffman coding | O(n log n) for n symbols | O(n) | 13 |
| LCS, edit distance | O(mn) | O(mn), or O(min(m, n)) for the length only | 14 |
| 0/1 knapsack | O(nW) | O(W) for the value | 14 |
| Held–Karp travelling salesman | O(2ⁿ n²) | O(2ⁿ n) | 14 |

## Master theorem

For T(n) = a · T(n/b) + O(n^d): if d > log\_b a, T(n) = O(n^d); if d = log\_b a, T(n) = O(n^d log n); if d < log\_b a, T(n) = O(n^(log\_b a)).
