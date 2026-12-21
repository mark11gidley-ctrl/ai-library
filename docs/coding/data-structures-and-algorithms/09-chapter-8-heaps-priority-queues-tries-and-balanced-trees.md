# Chapter 8: Heaps, priority queues, tries and balanced trees


Three specialised trees solve problems that lists, hash tables and plain BSTs handle badly: a binary heap always hands you the smallest item in O(log n), a trie finds every word with a given prefix in time proportional to the prefix, and a self-balancing search tree keeps every ordered operation at O(log n) whatever order the keys arrive in.

## 8.1 Priority queues

A priority queue is an abstract data type that supports inserting an item with a priority and removing the item with the smallest (or largest) priority. Schedulers, event simulations, Dijkstra’s shortest-path algorithm (Chapter 12) and Huffman coding (Chapter 13) all need one.

A sorted list makes removal O(1) but insertion O(n). An unsorted list makes insertion O(1) but removal O(n). A binary heap makes both O(log n).

## 8.2 Binary heaps

A binary min-heap is a complete binary tree in which every node is less than or equal to its children. The smallest item is therefore always at the root. Because the tree is complete, it fits in an array with no pointers at all: the children of index i are at 2i + 1 and 2i + 2, and its parent is at (i − 1) // 2.

```text
index:   0  1  2  3  4  5
array:  [1, 3, 2, 7, 4, 5]

            1            level 0: index 0
          /   \
         3     2         level 1: indices 1, 2
        / \   /
       7   4 5           level 2: indices 3, 4, 5
```

Two repair operations keep the heap property:

- **Sift up** after pushing an item at the end: swap it with its parent while it is smaller.
- **Sift down** after moving the last item to the root to replace the popped minimum: swap it with its smaller child while it is larger.

Each moves along one root-to-leaf path, and the height of a complete tree is ⌊log₂ n⌋, so both are O(log n).

```python
class MinHeap:
    def __init__(self, items=()):
        self._a = list(items)
        for i in reversed(range(len(self._a) // 2)):   # heapify bottom-up: O(n)
            self._sift_down(i)

    def __len__(self):
        return len(self._a)

    def peek(self):
        return self._a[0]

    def push(self, x):
        self._a.append(x)
        self._sift_up(len(self._a) - 1)

    def pop(self):
        a = self._a
        if not a:
            raise IndexError("pop from empty heap")
        last = a.pop()
        if not a:
            return last
        smallest, a[0] = a[0], last
        self._sift_down(0)
        return smallest

    def _sift_up(self, i):
        a = self._a
        while i > 0:
            parent = (i - 1) // 2
            if a[i] >= a[parent]:
                break
            a[i], a[parent] = a[parent], a[i]
            i = parent

    def _sift_down(self, i):
        a, n = self._a, len(self._a)
        while True:
            left, right, smallest = 2 * i + 1, 2 * i + 2, i
            if left < n and a[left] < a[smallest]:
                smallest = left
            if right < n and a[right] < a[smallest]:
                smallest = right
            if smallest == i:
                return
            a[i], a[smallest] = a[smallest], a[i]
            i = smallest


h = MinHeap([5, 3, 8, 1, 9, 2])
h.push(0)
assert [h.pop() for _ in range(len(h))] == [0, 1, 2, 3, 5, 8, 9]
```

**Why building a heap is O(n), not O(n log n).** Pushing n items one at a time costs O(n log n). The bottom-up `heapify` in the constructor is faster because most nodes are near the bottom: half the nodes are leaves and need no work, a quarter sit one level up and sift down at most one step, an eighth at most two steps, and so on. The total is at most n × (1/4 + 2/8 + 3/16 + …) = n, which is O(n). Robert Floyd described this construction in 1964, the same year J. W. J. Williams published heapsort.

## 8.3 Python’s heapq

The `heapq` module implements the same algorithm on an ordinary list. It provides a min-heap only.

```python
import heapq
import itertools

nums = [5, 3, 8, 1, 9, 2]
heapq.heapify(nums)                 # O(n), in place
heapq.heappush(nums, 0)
assert heapq.heappop(nums) == 0 and nums[0] == 1

# Max-heap: push negated keys.
max_heap = [-x for x in [5, 3, 8]]
heapq.heapify(max_heap)
assert -heapq.heappop(max_heap) == 8

# Tasks with priorities: a counter breaks ties, so equal-priority tasks come
# out in insertion order and the task objects themselves are never compared.
counter = itertools.count()
tasks = []
for priority, name in [(2, "write tests"), (1, "fix outage"), (2, "review PR")]:
    heapq.heappush(tasks, (priority, next(counter), name))
assert [heapq.heappop(tasks)[2] for _ in range(3)] == ["fix outage", "write tests", "review PR"]
```

`heapq` also offers `nsmallest`, `nlargest` and `merge`, which lazily merges already sorted inputs.

## 8.4 Heap patterns

**Top k of a stream.** To keep the k largest items seen so far, hold a min-heap of size k. Its root is the smallest of the current top k; a new item only enters if it beats the root. This costs O(n log k) time and O(k) memory, which beats sorting when k is much smaller than n or the stream does not fit in memory.

```python
def top_k(stream, k):
    heap = []
    for x in stream:
        if len(heap) < k:
            heapq.heappush(heap, x)
        elif x > heap[0]:
            heapq.heapreplace(heap, x)      # pop the root and push x in one step
    return sorted(heap, reverse=True)


assert top_k([7, 2, 9, 4, 11, 3, 8], 3) == [11, 9, 8]
assert top_k(range(1_000_000), 2) == [999_999, 999_998]
```

**Merging k sorted lists.** Keep the current head of each list in a heap; repeatedly pop the smallest and push its successor from the same list. With N items in total this costs O(N log k).

```python
def merge_k_sorted(lists):
    heap = [(lst[0], i, 0) for i, lst in enumerate(lists) if lst]
    heapq.heapify(heap)
    out = []
    while heap:
        value, i, j = heapq.heappop(heap)
        out.append(value)
        if j + 1 < len(lists[i]):
            heapq.heappush(heap, (lists[i][j + 1], i, j + 1))
    return out


parts = [[1, 4, 9], [2, 3, 10], [], [5]]
assert merge_k_sorted(parts) == [1, 2, 3, 4, 5, 9, 10]
assert merge_k_sorted(parts) == list(heapq.merge(*parts))
```

**Running median.** Keep the smaller half of the numbers in a max-heap and the larger half in a min-heap, balanced so their sizes differ by at most one. The median is at the top of one or both heaps, and each new number costs O(log n).

```python
class RunningMedian:
    def __init__(self):
        self.low = []     # max-heap of the smaller half (negated)
        self.high = []    # min-heap of the larger half

    def add(self, x):
        heapq.heappush(self.low, -x)
        heapq.heappush(self.high, -heapq.heappop(self.low))   # move the largest low item up
        if len(self.high) > len(self.low):
            heapq.heappush(self.low, -heapq.heappop(self.high))

    def median(self):
        if len(self.low) > len(self.high):
            return -self.low[0]
        return (-self.low[0] + self.high[0]) / 2


rm = RunningMedian()
medians = []
for x in [5, 15, 1, 3, 8]:
    rm.add(x)
    medians.append(rm.median())
assert medians == [5, 10.0, 5, 4.0, 5]
```

## 8.5 Tries

A trie (prefix tree) stores strings character by character along paths from the root. Every node represents a prefix, and a flag marks nodes where a complete word ends. Looking up a word or prefix of length L takes O(L), independent of how many words are stored. Tries power autocomplete, spell checkers and IP routing tables.

```python
class Trie:
    def __init__(self):
        self.root = {}
        self._END = "$"            # marks the end of a word

    def insert(self, word):
        node = self.root
        for ch in word:
            node = node.setdefault(ch, {})
        node[self._END] = True

    def _walk(self, prefix):
        node = self.root
        for ch in prefix:
            if ch not in node:
                return None
            node = node[ch]
        return node

    def contains(self, word):
        node = self._walk(word)
        return node is not None and self._END in node

    def with_prefix(self, prefix):
        node = self._walk(prefix)
        if node is None:
            return []
        out, stack = [], [(node, prefix)]
        while stack:
            node, text = stack.pop()
            for key, child in node.items():
                if key == self._END:
                    out.append(text)
                else:
                    stack.append((child, text + key))
        return sorted(out)


trie = Trie()
for w in ["car", "card", "care", "cat", "dog"]:
    trie.insert(w)
assert trie.contains("car") and not trie.contains("ca")
assert trie.with_prefix("car") == ["car", "card", "care"]
assert trie.with_prefix("z") == []
```

The `$` marker assumes words never contain `$`; a production version would use a separate attribute instead. Tries trade memory for speed: every node is a dictionary. Compressed variants such as radix trees merge chains of single-child nodes to save space.

## 8.6 Self-balancing search trees

A balanced BST guarantees height O(log n) by restructuring itself during inserts and deletes. The basic tool is the **rotation**, a local rearrangement of three links that changes the shape of the tree while keeping its keys in order.

```text
   right rotation at y              left rotation at x

        y                x                x                 y
       / \              / \              / \               / \
      x   C    -->     A   y            A   y     -->     x   C
     / \                  / \              / \           / \
    A   B                B   C            B   C         A   B
```

Both trees hold A < x < B < y < C, so an inorder traversal is unchanged.

The main families are:

| Structure | Balance rule | Where you meet it |
| --- | --- | --- |
| AVL tree (Adelson-Velsky and Landis, 1962) | Subtree heights at every node differ by at most 1 | In-memory indexes where lookups dominate |
| Red-black tree (Guibas and Sedgewick, 1978) | Colouring rules keep the longest path at most twice the shortest | Java’s `TreeMap`, C++ `std::map` in common implementations, the Linux kernel |
| B-tree and B+ tree (Bayer and McCreight, 1972) | Many keys per node; all leaves at the same depth | Database indexes and file systems, where each node is one disk page |
| Skip list (Pugh, 1990) | Randomised levels of express lanes over a linked list | Redis sorted sets; some concurrent maps |

Here is a compact AVL insert. Each node stores its height; after inserting recursively, the function checks the balance factor on the way back up and applies one or two rotations where the heights differ by 2.

```python
class AVLNode:
    __slots__ = ("key", "left", "right", "height")

    def __init__(self, key):
        self.key, self.left, self.right, self.height = key, None, None, 0


def _h(node):
    return node.height if node else -1


def _update(node):
    node.height = 1 + max(_h(node.left), _h(node.right))


def _rotate_right(y):
    x = y.left
    y.left, x.right = x.right, y
    _update(y); _update(x)
    return x


def _rotate_left(x):
    y = x.right
    x.right, y.left = y.left, x
    _update(x); _update(y)
    return y


def avl_insert(node, key):
    if node is None:
        return AVLNode(key)
    if key < node.key:
        node.left = avl_insert(node.left, key)
    elif key > node.key:
        node.right = avl_insert(node.right, key)
    else:
        return node                              # ignore duplicates
    _update(node)
    balance = _h(node.left) - _h(node.right)
    if balance > 1:                              # left side too tall
        if key > node.left.key:                  # left-right case
            node.left = _rotate_left(node.left)
        return _rotate_right(node)
    if balance < -1:                             # right side too tall
        if key < node.right.key:                 # right-left case
            node.right = _rotate_right(node.right)
        return _rotate_left(node)
    return node


def avl_keys(node):
    return avl_keys(node.left) + [node.key] + avl_keys(node.right) if node else []


avl_root = None
for k in range(1000):                    # sorted input: the worst case for a plain BST
    avl_root = avl_insert(avl_root, k)
assert avl_keys(avl_root) == list(range(1000))
assert avl_root.height <= 1.45 * 10      # AVL height is below about 1.44 log2(n)
```

The recursion here is safe because the tree’s height stays near log₂ n. Inserting 1,000 sorted keys gives height 9, against 999 for the plain BST of Chapter 7. Deletion follows the same pattern with a few more cases; Appendix D lists textbooks that cover it in full.

## 8.7 Choosing among the structures so far

| You need | Choose | Cost |
| --- | --- | --- |
| Fast lookup by key, no ordering | `dict` / `set` | O(1) average |
| Repeatedly take the smallest or largest | `heapq` | O(log n) push and pop, O(1) peek |
| Ordered keys with frequent inserts, range queries, predecessor and successor | Balanced tree, or `sortedcontainers` | O(log n) |
| Ordered data that rarely changes | Sorted list with `bisect` | O(log n) search, O(n) insert |
| Prefix queries over strings | Trie | O(length of prefix) plus output |

## 8.8 Common mistakes

- Expecting `heapq` to keep the whole list sorted. Only `heap[0]` is guaranteed to be the minimum.
- Pushing tuples whose second element is not comparable, such as `(priority, task_object)`; equal priorities then raise `TypeError`. Add a counter as a tie-breaker.
- Forgetting to negate values back when simulating a max-heap.
- Using a heap when you need to search or delete arbitrary items, which costs O(n) in a heap.

## Chapter 8 exercises

1. *(Level 1)* Return the k-th largest element of a list in O(n log k) using `heapq`.
2. *(Level 1)* Add a `delete(word)` method to `Trie` that removes a word and any nodes no longer needed.
3. *(Level 2)* Given n ropes with lengths, the cost of joining two ropes is the sum of their lengths. Find the minimum total cost to join all ropes into one.
4. *(Level 2)* Return the k most frequent words in a list, breaking ties alphabetically, in O(n log k).
5. *(Level 2)* Prove that a heap with n nodes has height ⌊log₂ n⌋.
6. *(Level 3)* Extend the AVL tree with `avl_delete` and test it by inserting and deleting random keys while checking after every operation that heights are correct and every node is balanced.
