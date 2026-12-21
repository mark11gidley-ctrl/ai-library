# Appendix A: Solutions to exercises


These solutions show one good approach for each exercise; others exist. Each chapter’s solutions reuse the helpers and imports defined in that chapter, such as `Node`, `from_list` and `reverse` from Chapter 3, so run them after that chapter’s code. Every code solution here was run and tested that way along with the rest of the book.

## Chapter 1 solutions

1. f(n) = 7n log n + 3n + 100 is Θ(n log n). For n ≥ 2 we have log₂ n ≥ 1, so 3n ≤ 3n log n and 100 ≤ 100n log n. Then f(n) ≤ (7 + 3 + 100) n log n = 110 n log n, so c = 110 and n₀ = 2 prove the upper bound. The lower bound f(n) ≥ 7n log n is immediate.
2. The inner generator runs i times for each i from 0 to n − 1, a total of n(n − 1)/2 steps, so the function is O(n²).
3. 100 (constant), log n, √n, n log n, n², n³, 2ⁿ, n!.
4. i takes the values 1, 3, 9, 27, … and stops at the first power of 3 that is at least n, so the loop runs ⌈log₃ n⌉ times, which is O(log n).
5. Put one list in a set and scan the other.

```python
def common_elements(a, b):
    in_b = set(b)                       # O(len(b))
    seen, out = set(), []
    for x in a:                         # O(len(a))
        if x in in_b and x not in seen:
            seen.add(x)
            out.append(x)
    return out


assert common_elements([3, 1, 4, 1, 5], [5, 9, 1]) == [1, 5]
```

6. Strings are immutable, so `s += piece` may build a new string and copy everything accumulated so far. Over n pieces that copies 1 + 2 + … + n units, which is O(n²). CPython can sometimes extend the string in place, but other Python implementations do not, and the optimisation fails as soon as another reference to the string exists. Collect pieces in a list and call `"".join(parts)` once, or write to an `io.StringIO`.
7. Upper bound: log(n!) = log 1 + log 2 + … + log n ≤ n log n. Lower bound: the largest n/2 factors of n! are each at least n/2, so n! ≥ (n/2)^(n/2) and log(n!) ≥ (n/2) log(n/2) = (n/2)(log n − 1), which is at least (n/4) log n once n ≥ 4. Both bounds are n log n up to constants, so log(n!) is Θ(n log n).

## Chapter 2 solutions

```python
def rotate_right(a, k):
    if not a:
        return []
    k %= len(a)                          # handles k larger than the length
    return a[-k:] + a[:-k] if k else a[:]


def move_zeros(a):
    write = 0
    for x in a:
        if x != 0:
            a[write] = x
            write += 1
    for i in range(write, len(a)):
        a[i] = 0


def max_profit(prices):
    best, lowest = 0, float("inf")
    for p in prices:
        lowest = min(lowest, p)          # cheapest buy so far
        best = max(best, p - lowest)
    return best


def shortest_subarray_at_least(nums, target):
    left = total = 0
    best = float("inf")
    for right, x in enumerate(nums):
        total += x
        while total >= target:           # shrink while still valid
            best = min(best, right - left + 1)
            total -= nums[left]
            left += 1
    return 0 if best == float("inf") else best


def merge_two(a, b):
    i = j = 0
    out = []
    while i < len(a) and j < len(b):
        if a[i] <= b[j]:
            out.append(a[i]); i += 1
        else:
            out.append(b[j]); j += 1
    return out + a[i:] + b[j:]


def product_except_self(a):
    n = len(a)
    out = [1] * n
    left = 1
    for i in range(n):                   # product of everything to the left
        out[i] = left
        left *= a[i]
    right = 1
    for i in range(n - 1, -1, -1):       # times everything to the right
        out[i] *= right
        right *= a[i]
    return out


assert rotate_right([1, 2, 3, 4, 5], 2) == [4, 5, 1, 2, 3]
assert rotate_right([1, 2, 3], 7) == [3, 1, 2]
z = [0, 1, 0, 3, 12]; move_zeros(z); assert z == [1, 3, 12, 0, 0]
assert max_profit([7, 1, 5, 3, 6, 4]) == 5 and max_profit([7, 6, 4]) == 0
assert shortest_subarray_at_least([2, 3, 1, 2, 4, 3], 7) == 2
assert shortest_subarray_at_least([1, 1], 5) == 0
assert merge_two([1, 4, 9], [2, 3, 10, 11]) == [1, 2, 3, 4, 9, 10, 11]
assert product_except_self([1, 2, 3, 4]) == [24, 12, 8, 6]
```

The sliding window in exercise 4 is O(n) because each index enters and leaves the window at most once; it relies on the numbers being positive, so that shrinking the window always lowers the sum.

7. With growth factor 1.5, the resizes before reaching size n copy at most n + n/1.5 + n/1.5² + … items, a geometric series with sum n / (1 − 2/3) = 3n. So n appends cause at most 3n copies, about 3 per append, which is O(1) amortized. In general a growth factor g > 1 gives at most g/(g − 1) copies per append: 2 for doubling, 3 for 1.5. Smaller factors waste less memory but copy more often.

## Chapter 3 solutions

```python
def length_iterative(head):
    n = 0
    while head:
        n, head = n + 1, head.next
    return n


def length_recursive(head):
    return 0 if head is None else 1 + length_recursive(head.next)


def delete_duplicates(head):
    node = head
    while node and node.next:
        if node.next.value == node.value:
            node.next = node.next.next     # skip the duplicate
        else:
            node = node.next
    return head


def is_palindrome_list(head):
    slow = fast = head
    while fast and fast.next:
        slow, fast = slow.next, fast.next.next
    second = reverse(slow)                 # reverse the second half in place
    first, ok = head, True
    p = second
    while p:
        if p.value != first.value:
            ok = False
            break
        p, first = p.next, first.next
    reverse(second)                        # restore the input
    return ok


def first_shared_node(a, b):
    p, q = a, b
    while p is not q:                      # each pointer walks m + n steps at most
        p = p.next if p else b
        q = q.next if q else a
    return p


def cycle_start(head):
    slow = fast = head
    while fast and fast.next:
        slow, fast = slow.next, fast.next.next
        if slow is fast:
            slow = head                    # restart one pointer at the head
            while slow is not fast:
                slow, fast = slow.next, fast.next
            return slow
    return None


long_chain = from_list(list(range(10_000)))
assert length_iterative(long_chain) == 10_000
try:
    length_recursive(long_chain)
except RecursionError:
    pass                                   # 10,000 frames exceed the default limit
assert to_list(delete_duplicates(from_list([1, 1, 2, 3, 3]))) == [1, 2, 3]
assert is_palindrome_list(from_list([1, 2, 3, 2, 1]))
assert not is_palindrome_list(from_list([1, 2]))
shared = from_list([8, 9])
a = Node(1, Node(2, shared)); b = Node(5, shared)
assert first_shared_node(a, b) is shared
assert first_shared_node(from_list([1]), from_list([2])) is None
c = from_list([1, 2, 3, 4, 5]); c.next.next.next.next.next = c.next.next   # 5 -> 3
assert cycle_start(c).value == 3 and cycle_start(from_list([1, 2])) is None
```

In `first_shared_node`, both pointers travel the length of a plus the length of b, so they reach the shared node at the same step, or reach `None` together if there is none. In `cycle_start`, if the tail before the cycle has length μ, the meeting point is μ steps (modulo the cycle length) short of the cycle start, so walking μ steps from both the head and the meeting point lands both pointers on the start.

6. Walk from the first real node until you meet a node whose value is at least the new value, then insert before it with `_insert_after(node.prev, value)`; if you reach the sentinel, insert before the sentinel (at the back). Finding the position is O(n) in the worst case because a linked list offers no way to jump to the middle: binary search needs random access, which only an array or a tree provides.

## Chapter 4 solutions

1. Push every character, then pop them all. In Python, `s[::-1]` does the same in one C-level pass and says what it means, so prefer it.

```python
class MinStack:
    def __init__(self):
        self._items, self._mins = [], []

    def push(self, x):
        self._items.append(x)
        self._mins.append(x if not self._mins else min(x, self._mins[-1]))

    def pop(self):
        self._mins.pop()
        return self._items.pop()

    def get_min(self):
        return self._mins[-1]


def days_until_warmer(temps):
    wait, stack = [0] * len(temps), []
    for i, t in enumerate(temps):
        while stack and temps[stack[-1]] < t:
            j = stack.pop()
            wait[j] = i - j
        stack.append(i)
    return wait


def simplify_path(path):
    parts = []
    for p in path.split("/"):
        if p == "..":
            if parts:
                parts.pop()
        elif p and p != ".":
            parts.append(p)
    return "/" + "/".join(parts)


class QueueOnlyStack:
    """A stack using only the queue operations append and popleft."""
    def __init__(self):
        self._q = deque()

    def push(self, x):                      # O(n)
        self._q.append(x)
        for _ in range(len(self._q) - 1):
            self._q.append(self._q.popleft())   # rotate x to the front

    def pop(self):                          # O(1)
        return self._q.popleft()


def largest_rectangle(heights):
    stack, best = [], 0                     # indices of increasing heights
    for i, h in enumerate(heights + [0]):   # the 0 flushes the stack at the end
        while stack and heights[stack[-1]] >= h:
            height = heights[stack.pop()]
            left = stack[-1] + 1 if stack else 0
            best = max(best, height * (i - left))
        stack.append(i)
    return best


ms = MinStack()
for x in (5, 2, 7, 1):
    ms.push(x)
assert ms.get_min() == 1 and ms.pop() == 1 and ms.get_min() == 2
assert days_until_warmer([73, 74, 75, 71, 69, 72, 76, 73]) == [1, 1, 4, 2, 1, 1, 0, 0]
assert simplify_path("/a/./b/../../c/") == "/c" and simplify_path("/../") == "/"
qs = QueueOnlyStack()
for x in (1, 2, 3):
    qs.push(x)
assert qs.pop() == 3 and qs.pop() == 2
assert largest_rectangle([2, 1, 5, 6, 2, 3]) == 10
```

In `largest_rectangle`, when a bar is popped, the bar below it on the stack is the nearest shorter bar to its left, and the current index is the nearest shorter bar to its right, so the popped bar’s widest rectangle is known. Each index is pushed and popped once: O(n).

## Chapter 5 solutions

```python
def first_unique_char(s):
    counts = Counter(s)
    return next((ch for ch in s if counts[ch] == 1), None)


def multiset_intersection(a, b):
    return list((Counter(a) & Counter(b)).elements())   # & keeps the minimum counts


def longest_consecutive(nums):
    values, best = set(nums), 0
    for x in values:
        if x - 1 not in values:          # only start counting at the start of a run
            length = 1
            while x + length in values:
                length += 1
            best = max(best, length)
    return best


def is_isomorphic(s, t):
    if len(s) != len(t):
        return False
    forward, backward = {}, {}
    for a, b in zip(s, t):
        if forward.setdefault(a, b) != b or backward.setdefault(b, a) != a:
            return False
    return True


class OpenAddressingMap:
    _EMPTY, _TOMBSTONE = object(), object()

    def __init__(self, capacity=8):
        self._keys = [self._EMPTY] * capacity
        self._vals = [None] * capacity
        self._used = 0                     # live keys plus tombstones

    def _probe(self, key):
        i = hash(key) % len(self._keys)
        while True:
            yield i
            i = (i + 1) % len(self._keys)  # linear probing

    def __setitem__(self, key, value):
        if (self._used + 1) * 3 > len(self._keys) * 2:
            self._resize(2 * len(self._keys))
        first_free = None
        for i in self._probe(key):
            k = self._keys[i]
            if k is self._EMPTY:
                if first_free is None:
                    first_free = i
                    self._used += 1
                self._keys[first_free], self._vals[first_free] = key, value
                return
            if k is self._TOMBSTONE:
                if first_free is None:
                    first_free = i         # reuse it, but keep looking for the key
            elif k == key:
                self._vals[i] = value
                return

    def _find(self, key):
        for i in self._probe(key):
            k = self._keys[i]
            if k is self._EMPTY:
                return None
            if k is not self._TOMBSTONE and k == key:
                return i

    def __getitem__(self, key):
        i = self._find(key)
        if i is None:
            raise KeyError(key)
        return self._vals[i]

    def __delitem__(self, key):
        i = self._find(key)
        if i is None:
            raise KeyError(key)
        self._keys[i], self._vals[i] = self._TOMBSTONE, None

    def _resize(self, capacity):
        old = [(k, v) for k, v in zip(self._keys, self._vals)
               if k is not self._EMPTY and k is not self._TOMBSTONE]
        self._keys, self._vals, self._used = [self._EMPTY] * capacity, [None] * capacity, 0
        for k, v in old:
            self[k] = v                    # tombstones are dropped here


assert first_unique_char("swiss") == "w" and first_unique_char("aabb") is None
assert multiset_intersection([1, 2, 2, 3], [2, 2, 2]) == [2, 2]
assert longest_consecutive([100, 4, 200, 1, 3, 2]) == 4
assert is_isomorphic("egg", "add") and not is_isomorphic("foo", "bar")
assert not is_isomorphic("ab", "aa")
oam = OpenAddressingMap()
for i in range(50):
    oam[i] = i * i
for i in range(0, 50, 2):
    del oam[i]
oam[7] = "seven"
assert oam[7] == "seven" and oam[9] == 81
try:
    oam[4]
except KeyError:
    pass
else:
    raise AssertionError("deleted key still present")
```

In `longest_consecutive`, each run is counted only from its smallest value, so every number is visited a constant number of times: O(n) on average.

6. Under the assumption, each of the n keys lands in a particular bucket with probability 1/m, independently, so the expected number of keys in any bucket is n/m = α. An unsuccessful lookup hashes the key (O(1)) and scans the whole chain in its bucket, so its expected cost is O(1 + α). Keeping α below a constant by resizing therefore keeps the expected cost O(1).

## Chapter 6 solutions

```python
def power(x, n):
    if n == 0:
        return 1
    half = power(x, n // 2)          # one recursive call, reused
    return half * half if n % 2 == 0 else half * half * x


def reverse_string(s):
    return "" if not s else reverse_string(s[1:]) + s[0]


def generate_parens(n):
    out = []

    def build(prefix, opened, closed):
        if len(prefix) == 2 * n:
            out.append(prefix)
            return
        if opened < n:
            build(prefix + "(", opened + 1, closed)
        if closed < opened:                # prune: never close more than opened
            build(prefix + ")", opened, closed + 1)

    build("", 0, 0)
    return out


def combination_sum_once(nums, target):
    nums, out, path = sorted(nums), [], []

    def explore(start, remaining):
        if remaining == 0:
            out.append(path.copy())
            return
        for i in range(start, len(nums)):
            if nums[i] > remaining:
                break                      # prune: sorted, so the rest are too big
            path.append(nums[i])
            explore(i + 1, remaining - nums[i])
            path.pop()

    explore(0, target)
    return out


def hanoi(n, source="A", spare="B", target="C"):
    if n == 0:
        return []
    return (hanoi(n - 1, source, target, spare)     # clear the way
            + [(source, target)]                     # move the largest disc
            + hanoi(n - 1, spare, source, target))   # restack on top of it


assert power(3, 13) == 3 ** 13 and power(2, 0) == 1
assert reverse_string("stack") == "kcats"
assert generate_parens(2) == ["(())", "()()"] and len(generate_parens(4)) == 14
assert combination_sum_once([10, 1, 2, 7, 6, 5], 8) == [[1, 2, 5], [1, 7], [2, 6]]
assert len(hanoi(5)) == 2 ** 5 - 1
```

2. `reverse_string` copies a slice and builds a new string at every level, so it costs O(n²) time and O(n) stack depth, and it fails on strings longer than about 1,000 characters. `s[::-1]` is O(n) and has no depth limit.
3. The pruning rule (close only when there is an unmatched opening) guarantees that every completed string is valid, so no completed string is ever thrown away.
4. Let M(n) be the number of moves. The largest disc must move at least once, and before it can move, the other n − 1 discs must all be on the spare peg; afterwards they must be moved back on top of it. So M(n) ≥ 2M(n − 1) + 1, and the algorithm achieves this with equality. With M(0) = 0, the recurrence gives M(n) = 2ⁿ − 1, which can be checked by induction: 2(2ⁿ⁻¹ − 1) + 1 = 2ⁿ − 1.
5. A Sudoku solver that always fills the most constrained empty cell first:

```python
def solve_sudoku(grid):
    """Fill grid (9 lists of 9 ints, 0 = empty) in place; return True if solved."""
    def candidates(r, c):
        used = set(grid[r]) | {grid[i][c] for i in range(9)}
        br, bc = 3 * (r // 3), 3 * (c // 3)
        used |= {grid[i][j] for i in range(br, br + 3) for j in range(bc, bc + 3)}
        return [d for d in range(1, 10) if d not in used]

    best = None
    for r in range(9):
        for c in range(9):
            if grid[r][c] == 0:
                options = candidates(r, c)
                if best is None or len(options) < len(best[2]):
                    best = (r, c, options)
    if best is None:
        return True                        # no empty cells left
    r, c, options = best
    for d in options:
        grid[r][c] = d
        if solve_sudoku(grid):
            return True
    grid[r][c] = 0                         # undo and backtrack
    return False


puzzle = [[int(ch) for ch in row.replace(".", "0")] for row in [
    "53..7....", "6..195...", ".98....6.", "8...6...3", "4..8.3..1",
    "7...2...6", ".6....28.", "...419..5", "....8..79"]]
givens = [row[:] for row in puzzle]
assert solve_sudoku(puzzle)
full = set(range(1, 10))
assert all(set(row) == full for row in puzzle)
assert all({puzzle[r][c] for r in range(9)} == full for c in range(9))
assert all({puzzle[r][c] for r in range(br, br + 3) for c in range(bc, bc + 3)} == full
           for br in (0, 3, 6) for bc in (0, 3, 6))
assert all(givens[r][c] in (0, puzzle[r][c]) for r in range(9) for c in range(9))
```

Choosing the cell with the fewest candidates (the “minimum remaining values” heuristic) makes the search branch as little as possible at each level, and a cell with zero candidates is discovered immediately, so dead ends are abandoned early instead of deep in the tree.

## Chapter 7 solutions

```python
from itertools import islice

def mirror(node):
    if node:
        node.left, node.right = mirror(node.right), mirror(node.left)
    return node


def kth_smallest(root, k):
    return next(islice(inorder(root), k - 1, None))   # stops after k items


def diameter(root):
    best = 0

    def depth(node):                     # height in nodes; updates best on the way
        nonlocal best
        if node is None:
            return 0
        left, right = depth(node.left), depth(node.right)
        best = max(best, left + right)   # longest path through this node, in edges
        return 1 + max(left, right)

    depth(root)
    return best


def sorted_to_bst(values, lo=0, hi=None):
    if hi is None:
        hi = len(values)
    if lo >= hi:
        return None
    mid = (lo + hi) // 2
    return TreeNode(values[mid], sorted_to_bst(values, lo, mid),
                    sorted_to_bst(values, mid + 1, hi))


def serialize(node, out=None):
    if out is None:
        out = []
    if node is None:
        out.append(None)
    else:
        out.append(node.val)
        serialize(node.left, out)
        serialize(node.right, out)
    return out


def deserialize(data):
    it = iter(data)

    def build():
        val = next(it)
        if val is None:
            return None
        return TreeNode(val, build(), build())

    return build()


def lca(node, p, q):
    """Lowest common ancestor of values p and q in any binary tree."""
    if node is None or node.val in (p, q):
        return node
    left, right = lca(node.left, p, q), lca(node.right, p, q)
    if left and right:
        return node                      # p and q are on different sides
    return left or right


assert list(inorder(mirror(example_tree()))) == [14, 13, 10, 8, 7, 6, 4, 3, 1]
assert kth_smallest(example_tree(), 3) == 4
assert diameter(example_tree()) == 6     # 4 -> 6 -> 3 -> 8 -> 10 -> 14 -> 13
balanced = sorted_to_bst(list(range(15)))
assert list(inorder(balanced)) == list(range(15)) and height(balanced) == 3
assert serialize(deserialize(serialize(example_tree()))) == serialize(example_tree())
assert lca(example_tree(), 4, 13).val == 8 and lca(example_tree(), 4, 7).val == 6
```

In a general binary tree, values are not ordered, so comparing a value with the current node says nothing about which side to search. The general `lca` must explore both subtrees, which costs O(n) instead of O(h).

## Chapter 8 solutions

```python
import random
from collections import Counter

def kth_largest(nums, k):
    heap = nums[:k]
    heapq.heapify(heap)                    # min-heap of the k largest so far
    for x in nums[k:]:
        if x > heap[0]:
            heapq.heapreplace(heap, x)
    return heap[0]


def trie_delete(trie, word):
    """Remove word from a Trie and prune nodes that no longer lead anywhere."""
    def remove(node, i):                   # returns True if node can be deleted
        if i == len(word):
            if trie._END not in node:
                raise KeyError(word)
            del node[trie._END]
        else:
            child = node.get(word[i])
            if child is None:
                raise KeyError(word)
            if remove(child, i + 1):
                del node[word[i]]
        return not node

    remove(trie.root, 0)


def min_rope_cost(lengths):
    heap = list(lengths)
    heapq.heapify(heap)
    total = 0
    while len(heap) > 1:
        a, b = heapq.heappop(heap), heapq.heappop(heap)   # join the two shortest
        total += a + b
        heapq.heappush(heap, a + b)
    return total


def top_k_words(words, k):
    counts = Counter(words)
    return [w for w, _ in heapq.nsmallest(k, counts.items(), key=lambda wc: (-wc[1], wc[0]))]


assert kth_largest([3, 2, 1, 5, 6, 4], 2) == 5
t8 = Trie()
for w in ["car", "card", "cat"]:
    t8.insert(w)
trie_delete(t8, "card")
assert not t8.contains("card") and t8.contains("car") and "d" not in t8.root["c"]["a"]["r"]
assert min_rope_cost([4, 3, 2, 6]) == 29
assert top_k_words(["i", "love", "code", "i", "love", "coding"], 2) == ["i", "love"]
```

3. Joining the two shortest ropes first is optimal for the same reason Huffman coding is: each rope’s length is paid once for every join it takes part in, so short ropes should sit deepest in the tree of joins. For lengths 4, 3, 2 and 6 the joins cost 5, 9 and 15, a total of 29.
4. A complete binary tree of height h has all levels 0 to h − 1 full and at least one node on level h, so 2^h ≤ n ≤ 2^(h+1) − 1. Taking logarithms, h ≤ log₂ n < h + 1, so h = ⌊log₂ n⌋.
5. AVL deletion, with a checker that validates every node after every operation:

```python
def _rebalance(node):
    _update(node)
    balance = _h(node.left) - _h(node.right)
    if balance > 1:
        if _h(node.left.left) < _h(node.left.right):
            node.left = _rotate_left(node.left)
        return _rotate_right(node)
    if balance < -1:
        if _h(node.right.right) < _h(node.right.left):
            node.right = _rotate_right(node.right)
        return _rotate_left(node)
    return node


def avl_delete(node, key):
    if node is None:
        return None
    if key < node.key:
        node.left = avl_delete(node.left, key)
    elif key > node.key:
        node.right = avl_delete(node.right, key)
    else:
        if node.left is None:
            return node.right
        if node.right is None:
            return node.left
        succ = node.right
        while succ.left:
            succ = succ.left
        node.key = succ.key
        node.right = avl_delete(node.right, succ.key)
    return _rebalance(node)


def check_avl(node):
    """Return the height, asserting stored heights and balance everywhere."""
    if node is None:
        return -1
    hl, hr = check_avl(node.left), check_avl(node.right)
    assert abs(hl - hr) <= 1 and node.height == 1 + max(hl, hr)
    return node.height


rng8 = random.Random(8)
root8, present = None, set()
for _ in range(3000):
    k = rng8.randint(0, 300)
    if k in present:
        root8 = avl_delete(root8, k); present.discard(k)
    else:
        root8 = avl_insert(root8, k); present.add(k)
    check_avl(root8)
assert avl_keys(root8) == sorted(present)
```

## Chapter 9 solutions

```python
def by_length_then_alpha(words):
    return sorted(words, key=lambda w: (len(w), w))


def last_occurrence(a, target):
    i = bisect.bisect_right(a, target) - 1
    return i if i >= 0 and a[i] == target else -1


def dutch_flag(a):
    low, mid, high = 0, 0, len(a) - 1     # a[:low] == 0, a[low:mid] == 1, a[high+1:] == 2
    while mid <= high:
        if a[mid] == 0:
            a[low], a[mid] = a[mid], a[low]; low += 1; mid += 1
        elif a[mid] == 1:
            mid += 1
        else:
            a[mid], a[high] = a[high], a[mid]; high -= 1
    return a


def search_rotated(a, target):
    lo, hi = 0, len(a) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if a[mid] == target:
            return mid
        if a[lo] <= a[mid]:                # left half is sorted
            if a[lo] <= target < a[mid]:
                hi = mid - 1
            else:
                lo = mid + 1
        else:                              # right half is sorted
            if a[mid] < target <= a[hi]:
                lo = mid + 1
            else:
                hi = mid - 1
    return -1


def integer_sqrt(n):
    lo, hi = 0, n + 1                      # answer in [lo, hi)
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if mid * mid <= n:
            lo = mid
        else:
            hi = mid
    return lo


def merge_intervals(intervals):
    merged = []
    for start, end in sorted(intervals):
        if merged and start <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], end)
        else:
            merged.append([start, end])
    return [tuple(iv) for iv in merged]


def quickselect(a, k):
    """k-th smallest (k = 1 is the minimum), expected O(n)."""
    a = list(a)
    while True:
        pivot = random.choice(a)
        lows = [x for x in a if x < pivot]
        highs = [x for x in a if x > pivot]
        equal = len(a) - len(lows) - len(highs)
        if k <= len(lows):
            a = lows
        elif k <= len(lows) + equal:
            return pivot
        else:
            k -= len(lows) + equal
            a = highs


import math
assert by_length_then_alpha(["pear", "fig", "apple", "kiwi"]) == ["fig", "kiwi", "pear", "apple"]
assert last_occurrence([1, 2, 2, 2, 3], 2) == 3 and last_occurrence([1, 3], 2) == -1
assert dutch_flag([2, 0, 2, 1, 1, 0]) == [0, 0, 1, 1, 2, 2]
assert search_rotated([4, 5, 6, 7, 0, 1, 2], 0) == 4 and search_rotated([4, 5, 6, 7, 0, 1, 2], 3) == -1
assert all(integer_sqrt(n) == math.isqrt(n) for n in range(2000))
assert merge_intervals([(1, 3), (8, 10), (2, 6), (15, 18)]) == [(1, 6), (8, 10), (15, 18)]
rng9 = random.Random(9)
for _ in range(200):
    data = [rng9.randint(0, 30) for _ in range(rng9.randint(1, 25))]
    k = rng9.randint(1, len(data))
    assert quickselect(data, k) == sorted(data)[k - 1]
```

7. Quickselect partitions like quicksort but continues into only one side. With a random pivot, the part it keeps is on average a constant fraction of the current list, so the expected work is about n + n/2 + n/4 + …, a geometric series bounded by a constant times n. Quicksort must recurse into both sides, so every level of its recursion does O(n) work in total, across O(log n) levels.

## Chapter 10 solutions

1. For all three, a = 4 and b = 2, so log\_b a = 2. With d = 1 < 2, T(n) = O(n²). With d = 2 = 2, T(n) = O(n² log n). With d = 3 > 2, T(n) = O(n³).
2. Split in half, take the larger of the two maxima: T(n) = 2T(n/2) + O(1), which is O(n). It is no faster than a loop and adds function-call overhead and O(log n) stack space, so a loop (or `max`) is better.

```python
def bitonic_peak(a):
    lo, hi = 0, len(a) - 1
    while lo < hi:
        mid = (lo + hi) // 2
        if a[mid] < a[mid + 1]:
            lo = mid + 1                   # still climbing: peak is to the right
        else:
            hi = mid                       # descending: peak is here or to the left
    return a[lo]


def median_two_sorted(a, b):
    if len(a) > len(b):
        a, b = b, a                        # binary search the shorter list
    m, n = len(a), len(b)
    half = (m + n + 1) // 2
    lo, hi = 0, m
    while True:
        i = (lo + hi) // 2                 # take i items from a, half - i from b
        j = half - i
        a_left = a[i - 1] if i > 0 else float("-inf")
        a_right = a[i] if i < m else float("inf")
        b_left = b[j - 1] if j > 0 else float("-inf")
        b_right = b[j] if j < n else float("inf")
        if a_left <= b_right and b_left <= a_right:
            if (m + n) % 2:
                return max(a_left, b_left)
            return (max(a_left, b_left) + min(a_right, b_right)) / 2
        if a_left > b_right:
            hi = i - 1
        else:
            lo = i + 1


def count_reverse_pairs(a):
    def go(lst):
        if len(lst) <= 1:
            return lst, 0
        mid = len(lst) // 2
        left, cl = go(lst[:mid])
        right, cr = go(lst[mid:])
        count, j = cl + cr, 0
        for x in left:                     # both halves sorted: one linear sweep
            while j < len(right) and x > 2 * right[j]:
                j += 1
            count += j
        return sorted(left + right), count
    return go(a)[1]


assert bitonic_peak([1, 3, 8, 12, 4, 2]) == 12
assert median_two_sorted([1, 3], [2]) == 2 and median_two_sorted([1, 2], [3, 4]) == 2.5
rng10 = random.Random(10)
for _ in range(300):
    a = sorted(rng10.randint(0, 50) for _ in range(rng10.randint(0, 8)))
    b = sorted(rng10.randint(0, 50) for _ in range(rng10.randint(1, 8)))
    s = sorted(a + b)
    mid = len(s) // 2
    expected = s[mid] if len(s) % 2 else (s[mid - 1] + s[mid]) / 2
    assert median_two_sorted(a, b) == expected
assert count_reverse_pairs([1, 3, 2, 3, 1]) == 2
```

`count_reverse_pairs` uses `sorted(left + right)` for brevity; since both halves are sorted, Timsort merges them in linear time, so the whole function stays O(n log n).

6. Divide the 2δ × δ rectangle into eight squares of side δ/2, four on each side of the line. Any two points in the same square are at most δ/√2 < δ apart, but points on the same side are at least δ apart, so each square holds at most one point, and the rectangle holds at most 8. For a strip point p, every strip point q above p with y\_q − y\_p < δ lies in the 2δ × δ rectangle whose bottom edge passes through p. That rectangle contains at most 8 points including p, so at most 7 others need checking.

## Chapter 11 solutions

```python
def to_matrix(g):
    names = sorted(g)
    index = {v: i for i, v in enumerate(names)}
    m = [[0] * len(names) for _ in names]
    for u in g:
        for v in g[u]:
            m[index[u]][index[v]] = 1
    return names, m


def from_matrix(names, m):
    return {names[i]: [names[j] for j, bit in enumerate(row) if bit] for i, row in enumerate(m)}


def maze_distance(maze, start, goal):
    dist, queue = {start: 0}, deque([start])
    while queue:
        r, c = queue.popleft()
        if (r, c) == goal:
            return dist[(r, c)]
        for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
            if (0 <= nr < len(maze) and 0 <= nc < len(maze[0])
                    and maze[nr][nc] != "#" and (nr, nc) not in dist):
                dist[(nr, nc)] = dist[(r, c)] + 1
                queue.append((nr, nc))
    return -1


def word_ladder(start, goal, words):
    words = set(words) | {goal}
    parent, queue = {start: None}, deque([start])
    while queue:
        w = queue.popleft()
        if w == goal:
            path = []
            while w:
                path.append(w)
                w = parent[w]
            return path[::-1]
        for i in range(len(w)):
            for ch in "abcdefghijklmnopqrstuvwxyz":
                nxt = w[:i] + ch + w[i + 1:]
                if nxt in words and nxt not in parent:
                    parent[nxt] = w
                    queue.append(nxt)
    return None


def clone_graph(g):
    return {u: list(vs) for u, vs in g.items()}     # new lists, same vertex labels


def course_order(n, prerequisites):
    """prerequisites: (course, required_first) pairs. Returns an order or None."""
    g = {c: [] for c in range(n)}
    for course, first in prerequisites:
        g[first].append(course)
    try:
        return topological_sort(g)
    except ValueError:
        return None


def minutes_to_rot(grid):
    rows, cols = len(grid), len(grid[0])
    queue = deque((r, c) for r in range(rows) for c in range(cols) if grid[r][c] == 2)
    fresh = sum(row.count(1) for row in grid)
    grid = [row[:] for row in grid]
    minutes = 0
    while queue and fresh:
        for _ in range(len(queue)):        # one minute = one BFS layer
            r, c = queue.popleft()
            for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == 1:
                    grid[nr][nc] = 2
                    fresh -= 1
                    queue.append((nr, nc))
        minutes += 1
    return minutes if fresh == 0 else -1


names, m = to_matrix({"a": ["b"], "b": ["a", "c"], "c": ["b"]})
assert m == [[0, 1, 0], [1, 0, 1], [0, 1, 0]]
assert from_matrix(names, m) == {"a": ["b"], "b": ["a", "c"], "c": ["b"]}
assert maze_distance(["..#", ".##", "..."], (0, 0), (2, 2)) == 4
ladder = word_ladder("cold", "warm", ["cord", "card", "ward", "word", "worm", "corm"])
assert len(ladder) == 5 and ladder[0] == "cold" and ladder[-1] == "warm"
original = {1: [2], 2: [1]}
copy_ = clone_graph(original)
copy_[1].append(3)
assert original[1] == [2]
assert course_order(2, [(1, 0)]) == [0, 1] and course_order(2, [(1, 0), (0, 1)]) is None
assert minutes_to_rot([[2, 1, 1], [1, 1, 0], [0, 1, 1]]) == 4
assert minutes_to_rot([[2, 1, 1], [0, 1, 1], [1, 0, 1]]) == -1
```

Exercise 4 copies only the lists because the vertices here are plain labels. If vertices were mutable objects with their own neighbour lists, you would walk the graph with BFS and keep a dictionary from each original object to its copy, creating each copy the first time you see it.

## Chapter 12 solutions

1. From “park”: park is finalised at 0; the heap then holds cafe at 2 and library at 5. Cafe is finalised at 2, which improves library to 3 and sets office to 9. Library is finalised at 3, which improves office to 6. Office is finalised at 6. Home is never reached.

```python
def count_components(n, edges):
    uf = UnionFind(range(n))
    for u, v in edges:
        uf.union(u, v)
    return uf.groups


def network_delay(edges, n, source):
    g = {v: [] for v in range(1, n + 1)}
    for u, v, w in edges:
        g[u].append((v, w))
    dist, _ = dijkstra(g, source)
    worst = max(dist.values())
    return -1 if worst == inf else worst


def cheapest_with_stops(n, flights, src, dst, k):
    """Bellman-Ford limited to k + 1 edges."""
    cost = [inf] * n
    cost[src] = 0
    for _ in range(k + 1):
        prev = cost[:]                     # only extend paths from the previous round
        for u, v, w in flights:
            if prev[u] + w < cost[v]:
                cost[v] = prev[u] + w
    return -1 if cost[dst] == inf else cost[dst]


def dag_shortest_and_longest(g, source):
    order = topological_sort_weighted(g)
    short = {u: inf for u in g}
    long_ = {u: -inf for u in g}
    short[source] = long_[source] = 0
    for u in order:                        # every edge relaxed once, in dependency order
        for v, w in g[u]:
            short[v] = min(short[v], short[u] + w)
            long_[v] = max(long_[v], long_[u] + w)
    return short, long_


def topological_sort_weighted(g):
    indegree = {u: 0 for u in g}
    for u in g:
        for v, _ in g[u]:
            indegree[v] += 1
    ready = [u for u in g if indegree[u] == 0]
    order = []
    while ready:
        u = ready.pop()
        order.append(u)
        for v, _ in g[u]:
            indegree[v] -= 1
            if indegree[v] == 0:
                ready.append(v)
    return order


assert count_components(5, [(0, 1), (1, 2), (3, 4)]) == 2
assert network_delay([(2, 1, 1), (2, 3, 1), (3, 4, 1)], 4, 2) == 2
assert network_delay([(1, 2, 1)], 2, 2) == -1
flights = [(0, 1, 100), (1, 2, 100), (2, 3, 100), (0, 2, 500), (1, 3, 600)]
assert cheapest_with_stops(4, flights, 0, 3, 1) == 600        # 0 -> 2 -> 3
assert cheapest_with_stops(4, flights, 0, 3, 2) == 300        # 0 -> 1 -> 2 -> 3
dag = {"s": [("a", 2), ("b", 6)], "a": [("b", 3), ("t", 9)], "b": [("t", 1)], "t": []}
short, long_ = dag_shortest_and_longest(dag, "s")
assert short["t"] == 6 and long_["t"] == 11
```

4. Dijkstra’s algorithm keeps only the cheapest cost to each city. The cheapest route to an intermediate city may already use too many stops, while a dearer route with fewer stops is the one that can be extended within the limit, and Dijkstra’s algorithm has thrown that information away. Running exactly k + 1 rounds of Bellman–Ford, each extending only paths from the previous round, limits the number of edges directly.
5. In a DAG, processing vertices in topological order means every edge into v has been relaxed before v’s edges are used, so one pass suffices, even with negative weights. Longest paths are hard in general graphs, but in a DAG the same pass with `max` in place of `min` finds them, which is how project schedules find their critical path.
6. **Cut property.** Let S be any subset of vertices, and let e be a lightest edge crossing from S to the rest. Take any MST T. If T contains e, we are done. Otherwise, adding e to T creates a cycle, and that cycle must cross the cut a second time, through some edge f. Replacing f by e gives another spanning tree whose weight is no larger, because e is a lightest crossing edge. So some MST contains e. **Kruskal’s algorithm.** When Kruskal adds edge e = (u, v), u and v are in different components; let S be u’s component. No lighter edge crosses from S, or Kruskal would already have taken it, so e is a lightest edge across that cut and belongs to some MST consistent with the edges chosen so far. By induction, the final tree is an MST.

## Chapter 13 solutions

```python
def can_reach_end(jumps):
    farthest = 0
    for i, j in enumerate(jumps):
        if i > farthest:
            return False                   # stranded before i
        farthest = max(farthest, i + j)
    return True


def min_arrows(balloons):
    arrows, last = 0, float("-inf")
    for start, end in sorted(balloons, key=lambda b: b[1]):
        if start > last:                   # this balloon survived: shoot at its end
            arrows += 1
            last = end
    return arrows


def gas_station_start(gas, cost):
    if sum(gas) < sum(cost):
        return -1
    start = tank = 0
    for i, (g, c) in enumerate(zip(gas, cost)):
        tank += g - c
        if tank < 0:                       # no station up to i can be the start
            start, tank = i + 1, 0
    return start


def greedy_is_optimal(coins, limit=200):
    for amount in range(1, limit + 1):
        g = greedy_change(amount, coins)
        best = min_coins_dp(coins, amount)
        if g is None or len(g) != best:
            return False
    return True


def min_coins_dp(coins, amount):
    fewest = [0] + [float("inf")] * amount
    for a in range(1, amount + 1):
        fewest[a] = min((fewest[a - c] + 1 for c in coins if c <= a), default=float("inf"))
    return fewest[amount]


assert can_reach_end([2, 3, 1, 1, 4]) and not can_reach_end([3, 2, 1, 0, 4])
assert min_arrows([(10, 16), (2, 8), (1, 6), (7, 12)]) == 2
assert gas_station_start([1, 2, 3, 4, 5], [3, 4, 5, 1, 2]) == 3
assert gas_station_start([2, 3, 4], [3, 4, 3]) == -1
assert greedy_is_optimal([1, 5, 10, 25]) and not greedy_is_optimal([1, 3, 4])
```

3. If the tank goes negative on reaching station i + 1, no station from the current start up to i can be a valid start, because each of them would arrive at i + 1 with no more fuel than the current start did. And if the total gas covers the total cost, the station after the last failure must succeed.
4. Shortest first: intervals (0, 10), (9, 12) and (11, 20). The shortest, (9, 12), overlaps both others, so greedy keeps one interval, but (0, 10) and (11, 20) give two. Earliest start first: (0, 10), (1, 2) and (3, 4). Greedy takes (0, 10) and nothing else fits, but (1, 2) and (3, 4) give two.
5. Suppose an optimal order runs a longer job directly before a shorter one. Swapping them leaves every other job’s waiting time unchanged, the shorter job now waits less by the longer job’s duration, and the longer job waits more by the shorter job’s duration, a net decrease. Repeating such swaps reaches shortest-job-first order without ever increasing the total, so that order is optimal.

## Chapter 14 solutions

```python
def min_cost_stairs(cost):
    a = b = 0                              # cheapest cost to stand on stair i - 2, i - 1
    for i in range(2, len(cost) + 1):
        a, b = b, min(b + cost[i - 1], a + cost[i - 2])
    return b


def decode_ways(s):
    if not s:
        return 0
    prev2, prev1 = 1, 1 if s[0] != "0" else 0
    for i in range(1, len(s)):
        curr = prev1 if s[i] != "0" else 0            # single digit
        if 10 <= int(s[i - 1:i + 1]) <= 26:
            curr += prev2                              # two digits
        prev2, prev1 = prev1, curr
    return prev1


def can_partition(nums):
    total = sum(nums)
    if total % 2:
        return False
    reachable = {0}
    for x in nums:
        reachable |= {s + x for s in reachable if s + x <= total // 2}
    return total // 2 in reachable


def word_break(s, words):
    words = set(words)
    ok = [True] + [False] * len(s)         # ok[i]: s[:i] can be segmented
    for i in range(1, len(s) + 1):
        ok[i] = any(ok[j] and s[j:i] in words for j in range(i))
    return ok[-1]


def longest_palindromic_subsequence(s):
    n = len(s)
    if n == 0:
        return 0
    L = [[0] * n for _ in range(n)]        # L[i][j]: answer for s[i..j]
    for i in range(n - 1, -1, -1):
        L[i][i] = 1
        for j in range(i + 1, n):
            if s[i] == s[j]:
                L[i][j] = L[i + 1][j - 1] + 2
            else:
                L[i][j] = max(L[i + 1][j], L[i][j - 1])
    return L[0][n - 1]


def knapsack_one_row(items, capacity):
    best = [0] * (capacity + 1)
    for v, wt in items:
        for w in range(capacity, wt - 1, -1):      # downward: each item used once
            best[w] = max(best[w], best[w - wt] + v)
    return best[capacity]


assert min_cost_stairs([10, 15, 20]) == 15
assert min_cost_stairs([1, 100, 1, 1, 1, 100, 1, 1, 100, 1]) == 6
assert decode_ways("226") == 3 and decode_ways("06") == 0 and decode_ways("10") == 1
assert can_partition([1, 5, 11, 5]) and not can_partition([1, 2, 3, 5])
assert word_break("applepenapple", ["apple", "pen"]) and not word_break("catsandog", ["cats", "dog", "sand", "and", "cat"])
assert longest_palindromic_subsequence("bbbab") == 4 == len(lcs("bbbab", "babbb"))
assert knapsack_one_row([(60, 10), (100, 20), (120, 30)], 50) == 220
```

6. With only the final row you know the best value but not which items produced it, because each row overwrote the previous one. To recover the items, keep one boolean per (item, capacity) recording whether the item was taken there. That is still O(nW) memory, but bits instead of numbers; walking back from the last item uses the same retracing as the two-dimensional version. Hirschberg’s divide-and-conquer technique, best known for LCS, can recover a solution in linear memory at the cost of extra time.

## Chapter 15 solutions

```python
def majority(nums):
    """Boyer-Moore voting: assumes a majority element exists."""
    candidate, votes = None, 0
    for x in nums:
        if votes == 0:
            candidate = x
        votes += 1 if x == candidate else -1
    return candidate


def longest_word_chain(words):
    best = {}
    for w in sorted(words, key=len):       # predecessors are shorter, so come first
        best[w] = 1 + max((best.get(w[:i] + w[i + 1:], 0) for i in range(len(w))), default=0)
    return max(best.values(), default=0)


def min_window(s, t):
    from collections import Counter
    need, missing = Counter(t), len(t)
    left, best = 0, (0, float("inf"))
    for right, ch in enumerate(s):
        if need[ch] > 0:
            missing -= 1
        need[ch] -= 1
        while missing == 0:                # window covers t: shrink it
            if right - left < best[1] - best[0]:
                best = (left, right)
            need[s[left]] += 1
            if need[s[left]] > 0:
                missing += 1
            left += 1
    return "" if best[1] == float("inf") else s[best[0]:best[1] + 1]


def min_effort_path(heights):
    import heapq
    rows, cols = len(heights), len(heights[0])
    effort = {(0, 0): 0}
    heap = [(0, 0, 0)]
    while heap:
        e, r, c = heapq.heappop(heap)
        if (r, c) == (rows - 1, cols - 1):
            return e
        if e > effort[(r, c)]:
            continue
        for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
            if 0 <= nr < rows and 0 <= nc < cols:
                ne = max(e, abs(heights[nr][nc] - heights[r][c]))   # cost is the worst step
                if ne < effort.get((nr, nc), float("inf")):
                    effort[(nr, nc)] = ne
                    heapq.heappush(heap, (ne, nr, nc))


class RandomizedSet:
    def __init__(self):
        self._items, self._pos = [], {}

    def insert(self, x):
        if x in self._pos:
            return False
        self._pos[x] = len(self._items)
        self._items.append(x)
        return True

    def remove(self, x):
        if x not in self._pos:
            return False
        i, last = self._pos.pop(x), self._items.pop()
        if i < len(self._items):           # move the last item into the gap
            self._items[i] = last
            self._pos[last] = i
        return True

    def get_random(self):
        return random.choice(self._items)


def earliest_finish(durations, deps):
    """durations: {task: time}; deps: {task: [tasks it waits for]}."""
    from graphlib import TopologicalSorter
    finish = {}
    for task in TopologicalSorter({t: deps.get(t, []) for t in durations}).static_order():
        finish[task] = durations[task] + max((finish[d] for d in deps.get(task, [])), default=0)
    return max(finish.values())


assert majority([2, 2, 1, 1, 1, 2, 2]) == 2
assert longest_word_chain(["a", "b", "ba", "bca", "bda", "bdca"]) == 4
assert min_window("ADOBECODEBANC", "ABC") == "BANC" and min_window("a", "aa") == ""
assert min_effort_path([[1, 2, 2], [3, 8, 2], [5, 3, 5]]) == 2
rs = RandomizedSet()
for x in (1, 2, 3):
    rs.insert(x)
rs.remove(1)
assert rs.get_random() in {2, 3} and not rs.remove(1)
assert earliest_finish({"a": 3, "b": 2, "c": 4, "d": 1}, {"c": ["a", "b"], "d": ["c"]}) == 8
```

The techniques were: 1, a voting trick that cancels pairs of different values; 2, dynamic programming over words sorted by length; 3, a variable sliding window with counts; 4, Dijkstra’s algorithm with “cost” redefined as the largest step so far (binary search on the answer plus BFS also works); 5, a list for random access plus a hash table for positions; 6, the longest path in a DAG, known in project management as the critical path.
