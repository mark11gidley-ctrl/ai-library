# Appendix C: Glossary


| Term | Meaning |
| --- | --- |
| Abstract data type (ADT) | A set of operations with promised behaviour, independent of how it is implemented. Stacks, queues and priority queues are ADTs. |
| Adjacency list | A graph representation that stores, for each vertex, the list of its neighbours. |
| Admissible heuristic | In A\* search, an estimate of the remaining cost that never overestimates it. |
| Amortized cost | The average cost per operation over any sequence of operations, which can be low even if a few operations are expensive. |
| Backtracking | Building a solution one choice at a time and undoing choices that cannot lead to a valid answer. |
| Balanced tree | A tree whose height is O(log n), such as an AVL or red-black tree. |
| Big-O, Big-Omega, Big-Theta | Upper, lower and tight bounds on how a cost grows with input size. |
| Binary search | Finding a target in sorted data by repeatedly halving the range that could contain it. |
| Binary search tree (BST) | A binary tree in which every node’s left subtree holds smaller keys and its right subtree larger keys. |
| Bipartite graph | A graph whose vertices split into two groups with every edge going between the groups. |
| Breadth-first search (BFS) | A graph traversal that visits vertices in order of their distance in edges from the start. |
| Collision | Two different keys hashing to the same bucket of a hash table. |
| Cut property | The lightest edge crossing any split of a graph’s vertices belongs to some minimum spanning tree. |
| DAG | A directed acyclic graph: directed edges and no cycles. |
| Depth-first search (DFS) | A graph traversal that follows one path as far as possible before backing up. |
| Divide and conquer | Splitting a problem into independent smaller subproblems, solving them recursively and combining the results. |
| Dynamic programming | Solving overlapping subproblems once each and storing their answers. |
| Exchange argument | A proof that a greedy choice is safe, by swapping it into an optimal solution without making it worse. |
| Greedy algorithm | An algorithm that makes the locally best choice at each step and never reconsiders it. |
| Hash function | A function that maps a key to an integer, used to choose a bucket in a hash table. |
| Heap | A complete binary tree in which every parent is no larger (min-heap) or no smaller (max-heap) than its children. |
| In-place | Using only O(1) or O(log n) memory beyond the input. |
| Inversion | A pair of positions i < j with a\[i\] > a\[j\]. |
| Invariant | A condition that holds before and after every step of a loop or every operation on a structure, used to reason about correctness. |
| Load factor | The number of entries in a hash table divided by its number of buckets. |
| Memoization | Caching the result of a function call so repeated calls with the same arguments are free. |
| Minimum spanning tree (MST) | A set of edges connecting all vertices of a weighted graph with the smallest total weight and no cycles. |
| Monotonic stack or deque | A stack or deque kept in sorted order by removing items that break the order before each insertion. |
| Prefix sum | A running total that lets the sum of any range be computed by one subtraction. |
| Priority queue | An ADT that always removes the item with the highest priority (smallest key, by convention in Python). |
| Pseudo-polynomial time | Polynomial in the numeric value of the input, such as a capacity W, rather than in the number of bits needed to write it. |
| Recurrence | An equation that defines a cost in terms of the cost of smaller inputs, such as T(n) = 2T(n/2) + O(n). |
| Relaxation | In shortest-path algorithms, improving a vertex’s tentative distance using an edge into it. |
| Sentinel | A dummy node or value that removes special cases at the boundaries of a structure. |
| Sliding window | A contiguous range moved across an array while a summary of its contents is updated incrementally. |
| Stable sort | A sort that keeps items with equal keys in their original relative order. |
| Topological order | An ordering of a DAG’s vertices in which every edge points forward. |
| Trie | A tree that stores strings character by character, so prefix queries cost time proportional to the prefix length. |
| Two pointers | A technique that moves two indices through a sequence to avoid checking every pair. |
| Union-find | A structure that tracks groups of items under merging, with nearly constant-time find and union operations. |
