# Chapter 2: Arrays, dynamic arrays and strings


The array is the most important data structure in practice: it gives O(1) access to any position because its items sit side by side in memory. Python's `list` is a dynamic array that grows itself, and most array techniques, such as two pointers, sliding windows and prefix sums, are ways to answer questions in one pass instead of many.

## 2.1 Arrays in memory

An array stores n items of equal size in one contiguous block of memory. If the block starts at address a and each item takes s bytes, item i lives at address a + i · s. Computing that address is one multiplication and one addition, so reading or writing any index costs O(1). This is called random access.

The price of contiguity is that inserting or deleting in the middle means shifting every later item by one place, which costs O(n).

A Python `list` is an array of references (pointers) to objects, not of the objects themselves. Every reference has the same size, which is why a list can hold mixed types and still index in O(1). The companion book on how computers work covers memory layout and pointers in detail.

## 2.2 Dynamic arrays and amortized append

A fixed-size array cannot grow. A dynamic array keeps a larger block than it needs, tracks how many slots are in use, and when it runs out of room it allocates a bigger block and copies everything across. Here is a minimal version that doubles its capacity.

```python
class DynamicArray:
    """A growable array built on fixed-size blocks, to show how list works."""

    def __init__(self):
        self._n = 0                      # slots in use
        self._capacity = 1               # slots allocated
        self._data = [None] * self._capacity
        self.copies = 0                  # count element copies, for analysis

    def __len__(self):
        return self._n

    def __getitem__(self, i):
        if not 0 <= i < self._n:
            raise IndexError("index out of range")
        return self._data[i]

    def append(self, value):
        if self._n == self._capacity:
            self._resize(2 * self._capacity)
        self._data[self._n] = value
        self._n += 1

    def _resize(self, new_capacity):
        new_data = [None] * new_capacity
        for i in range(self._n):         # O(n) copy
            new_data[i] = self._data[i]
            self.copies += 1
        self._data = new_data
        self._capacity = new_capacity


arr = DynamicArray()
for k in range(1000):
    arr.append(k)
assert len(arr) == 1000 and arr[999] == 999
assert arr.copies < 2 * 1000             # total copying is linear, not quadratic
```

**Why append is O(1) amortized.** With doubling, resizes happen when the size reaches 1, 2, 4, 8, and so on. The copies made over n appends total at most 1 + 2 + 4 + … + n/2 + n, a geometric series that sums to less than 2n. Spread over n appends, that is fewer than 2 copies per append, a constant. Any constant growth factor greater than 1 gives the same result; growing by a fixed amount, such as 10 slots each time, does not, and makes n appends cost O(n²).

CPython's list grows by a smaller factor than 2 (roughly an eighth more, plus a small constant) to waste less memory, and you can watch it happen:

```python
import sys

sizes = []
lst = []
for k in range(1000):
    lst.append(k)
    sizes.append(sys.getsizeof(lst))
distinct_allocations = len(set(sizes))
assert distinct_allocations < 100        # far fewer resizes than appends
```

The exact numbers are an implementation detail and change between versions, so never write code that depends on them.

## 2.3 What list operations cost

| Operation | Cost | Notes |
| --- | --- | --- |
| `a[i]`, `a[i] = x` | O(1) | Random access |
| `len(a)` | O(1) | The length is stored |
| `a.append(x)` | O(1) amortized | Occasional resize |
| `a.pop()` | O(1) | Remove from the end |
| `a.pop(i)`, `a.insert(i, x)` | O(n − i) | Shifts later items |
| `x in a`, `a.index(x)`, `a.remove(x)` | O(n) | Linear scan |
| `a[i:j]` | O(j − i) | Slicing copies |
| `a + b`, `a.extend(b)` | O(len(a) + len(b)), O(len(b)) | `+` builds a new list |
| `a.sort()`, `sorted(a)` | O(n log n) | Timsort-family, see Chapter 9 |
| `min(a)`, `max(a)`, `sum(a)` | O(n) | One pass |

These figures match the costs listed on the Python wiki's TimeComplexity page and on the Python documentation’s page on the time complexity of operations on built-in types (see Appendix D).

## 2.4 The two-pointer technique

Many array problems can be solved by moving two indices through the array instead of trying every pair. The pointers either start at both ends and move inward, or both start at the left and move at different speeds.

Reversing in place, with pointers at both ends:

```python
def reverse_in_place(a):
    i, j = 0, len(a) - 1
    while i < j:
        a[i], a[j] = a[j], a[i]
        i += 1
        j -= 1


nums = [1, 2, 3, 4, 5]
reverse_in_place(nums)
assert nums == [5, 4, 3, 2, 1]
```

Finding two numbers in a sorted list that add up to a target. Trying all pairs is O(n²). With two pointers it is O(n): if the current sum is too small, only moving the left pointer right can increase it; if too large, only moving the right pointer left can decrease it.

```python
def pair_with_sum(sorted_nums, target):
    """Return indices (i, j) with sorted_nums[i] + sorted_nums[j] == target, or None."""
    i, j = 0, len(sorted_nums) - 1
    while i < j:
        s = sorted_nums[i] + sorted_nums[j]
        if s == target:
            return i, j
        if s < target:
            i += 1
        else:
            j -= 1
    return None


assert pair_with_sum([1, 3, 4, 6, 8, 11], 10) == (2, 3)    # 4 + 6
assert pair_with_sum([1, 2, 3], 100) is None
```

Tracing the first call shows why it works: 1 + 11 = 12 is too big, so the right pointer moves; 1 + 8 = 9 is too small, so the left pointer moves; 3 + 8 = 11 is too big; 3 + 6 = 9 is too small; 4 + 6 = 10 is the answer. No pair that the pointers skip can ever be the answer, which is the correctness argument in one sentence.

Removing duplicates from a sorted list in place uses a slow pointer for the write position and a fast pointer for reading:

```python
def dedupe_sorted(a):
    """Keep the first copy of each value; return the new length. O(n) time, O(1) space."""
    if not a:
        return 0
    write = 1
    for read in range(1, len(a)):
        if a[read] != a[write - 1]:
            a[write] = a[read]
            write += 1
    del a[write:]
    return write


values = [1, 1, 2, 3, 3, 3, 7]
assert dedupe_sorted(values) == 4 and values == [1, 2, 3, 7]
```

## 2.5 Sliding windows

A sliding window is a contiguous range \[left, right\] that moves across the array. Instead of recomputing a property of every window from scratch, you update it as one item enters and one leaves.

Fixed size: the largest sum of k consecutive numbers. Recomputing each window costs O(nk); sliding costs O(n).

```python
def max_window_sum(nums, k):
    if k <= 0 or k > len(nums):
        raise ValueError("need 1 <= k <= len(nums)")
    window = sum(nums[:k])
    best = window
    for right in range(k, len(nums)):
        window += nums[right] - nums[right - k]   # add the new item, drop the old
        best = max(best, window)
    return best


assert max_window_sum([2, 1, 5, 1, 3, 2], 3) == 9   # 5 + 1 + 3
```

Variable size: the longest substring without a repeated character. Grow the window on the right; when a repeat appears, shrink it from the left until the window is valid again. Each index enters and leaves the window at most once, so the whole scan is O(n).

```python
def longest_unique_substring(s):
    last_seen = {}            # character -> latest index
    left = best = 0
    for right, ch in enumerate(s):
        if ch in last_seen and last_seen[ch] >= left:
            left = last_seen[ch] + 1       # jump past the earlier copy
        last_seen[ch] = right
        best = max(best, right - left + 1)
    return best


assert longest_unique_substring("abcabcbb") == 3     # "abc"
assert longest_unique_substring("pwwkew") == 3       # "wke"
assert longest_unique_substring("") == 0
```

## 2.6 Prefix sums

If you must answer many questions of the form "what is the sum of a\[i:j\]?", precompute running totals once. With prefix\[k\] = a\[0\] + … + a\[k − 1\], the sum of a\[i:j\] is prefix\[j\] − prefix\[i\]. Building the table costs O(n); each query then costs O(1).

```python
from itertools import accumulate

def build_prefix(a):
    return [0] + list(accumulate(a))


def range_sum(prefix, i, j):
    """Sum of a[i:j] (j exclusive)."""
    return prefix[j] - prefix[i]


a = [3, -1, 4, 1, 5, 9, 2]
p = build_prefix(a)
assert range_sum(p, 2, 5) == 4 + 1 + 5
assert range_sum(p, 0, len(a)) == sum(a)
```

Prefix sums combine with a hash table to count subarrays that sum to a target in O(n); that technique appears in Chapter 5.

## 2.7 Strings

A Python `str` is an immutable array of Unicode code points. Indexing and `len` are O(1). Because strings cannot change, every "modification" builds a new string. That makes repeated concatenation in a loop risky: each `s += piece` may copy everything built so far, giving O(n²) total work. CPython sometimes optimises this case in place, but the optimisation is not guaranteed by the language, so the portable idiom is to collect pieces in a list and join once:

```python
def build_csv_row(fields):
    parts = []
    for f in fields:
        parts.append(str(f))
    return ",".join(parts)      # one O(total length) pass


assert build_csv_row([1, "a", 2.5]) == "1,a,2.5"
```

Two classic string checks, both O(n):

```python
def is_palindrome(s):
    """Ignore case and anything that is not a letter or digit."""
    i, j = 0, len(s) - 1
    while i < j:
        if not s[i].isalnum():
            i += 1
        elif not s[j].isalnum():
            j -= 1
        elif s[i].lower() != s[j].lower():
            return False
        else:
            i += 1
            j -= 1
    return True


assert is_palindrome("A man, a plan, a canal: Panama")
assert not is_palindrome("algorithm")
```

Checking whether two strings are anagrams by sorting is O(n log n); counting characters with a dictionary is O(n), and Chapter 5 shows that version.

## 2.8 Two-dimensional arrays

A grid is usually a list of row lists, indexed `grid[row][col]`. One trap catches almost everyone once:

```python
bad = [[0] * 3] * 2          # two references to the SAME row
bad[0][0] = 1
assert bad == [[1, 0, 0], [1, 0, 0]]

good = [[0] * 3 for _ in range(2)]   # a new row each time
good[0][0] = 1
assert good == [[1, 0, 0], [0, 0, 0]]
```

Many grid problems are really graph problems in disguise, with each cell connected to its neighbours. Chapter 11 treats them that way.

## 2.9 What else Python provides

- **`array.array`** stores numbers of one type compactly, without per-item object overhead.
- **`bytearray`** is a mutable array of bytes.
- **NumPy arrays** store numbers contiguously and run whole-array operations in compiled code. For numeric work they are often 10 to 100 times faster than Python loops.
- **`collections.deque`** gives O(1) appends and pops at both ends, which a list cannot. Chapter 4 explains why.

## 2.10 Common mistakes

- Using `list.pop(0)` or `list.insert(0, x)` in a loop. Each is O(n); use `deque`.
- Modifying a list while iterating over it. Iterate over a copy, or build a new list.
- Off-by-one errors with half-open ranges. Python's `range(i, j)` and `a[i:j]` exclude j; keep every range in your own code half-open too, and many errors disappear.
- Building a 2D grid with `[[0] * cols] * rows`.

## Chapter 2 exercises

1. *(Level 1)* Write `rotate_right(a, k)` that returns the list rotated right by k places, so `rotate_right([1, 2, 3, 4, 5], 2) == [4, 5, 1, 2, 3]`. Handle k larger than the length.
2. *(Level 1)* Write `move_zeros(a)` that moves all zeros to the end in place, keeping the order of the other items, in O(n) time and O(1) extra space.
3. *(Level 2)* Given a list of daily prices, return the largest profit from buying on one day and selling on a later day (0 if no profit is possible), in O(n).
4. *(Level 2)* Given a list of positive integers and a target, return the length of the shortest contiguous subarray whose sum is at least the target, or 0 if none exists. Aim for O(n).
5. *(Level 2)* Merge two sorted lists into one sorted list in O(m + n) without calling `sorted`.
6. *(Level 2)* Return a list where item i is the product of all items except a\[i\], without using division, in O(n).
7. *(Level 3)* Suppose a dynamic array grows by a factor of 1.5 instead of 2. Show that appends are still O(1) amortized, and find the constant bound on copies per append.
