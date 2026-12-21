# Chapter 9: Sorting and searching


Comparison-based sorting cannot beat O(n log n) in the worst case, and merge sort, heapsort and Python’s built-in sort all reach that bound; once data is sorted, binary search finds any item in O(log n). This chapter builds the classic sorts so you understand their trade-offs, then shows why in real code you should almost always call `sorted` and `bisect`.

## 9.1 Properties of a sort

- **Stable:** items with equal keys keep their original relative order. Stability lets you sort by several keys in passes, and it matters whenever records carry more than the key.
- **In place:** uses O(1) or O(log n) extra memory rather than a second array.
- **Adaptive:** runs faster on input that is already partly sorted.
- **Comparison-based:** learns about the data only by comparing pairs of items. Counting and radix sorts are not, which is how they escape the O(n log n) bound.

Every sort below is tested against Python’s `sorted` on random data, using this helper:

```python
import random

def check_sort(sort_fn, trials=200):
    rng = random.Random(0)
    for _ in range(trials):
        data = [rng.randint(-50, 50) for _ in range(rng.randint(0, 40))]
        assert sort_fn(data[:]) == sorted(data), sort_fn.__name__
    return True
```

## 9.2 Simple quadratic sorts

**Selection sort** repeatedly finds the smallest remaining item and swaps it into place. It always makes about n²/2 comparisons but only n − 1 swaps, and it is not stable.

**Insertion sort** grows a sorted prefix, inserting each new item by shifting larger items one place right. It is stable and adaptive: on nearly sorted data it runs in close to O(n), because each item moves only a short distance. That is why real-world sorts, including Python’s, use insertion sort on short runs.

```python
def selection_sort(a):
    n = len(a)
    for i in range(n - 1):
        m = min(range(i, n), key=a.__getitem__)   # index of the smallest remaining
        a[i], a[m] = a[m], a[i]
    return a


def insertion_sort(a):
    for i in range(1, len(a)):
        x, j = a[i], i - 1
        while j >= 0 and a[j] > x:     # strict > keeps it stable
            a[j + 1] = a[j]
            j -= 1
        a[j + 1] = x
    return a


assert check_sort(selection_sort) and check_sort(insertion_sort)
```

Bubble sort, which repeatedly swaps adjacent out-of-order pairs, is the best-known simple sort and the least useful; it is slower in practice than insertion sort and has no advantage over it.

## 9.3 Merge sort

Merge sort splits the list in half, sorts each half recursively, and merges the two sorted halves in linear time. Its recurrence T(n) = 2T(n/2) + O(n) gives O(n log n) in every case. It is stable and works well on linked lists and on data too large for memory (external sorting), but the array version needs O(n) extra space.

```python
def merge_sort(a):
    if len(a) <= 1:
        return a
    mid = len(a) // 2
    left, right = merge_sort(a[:mid]), merge_sort(a[mid:])
    out, i, j = [], 0, 0
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:        # <= takes from the left first: stable
            out.append(left[i]); i += 1
        else:
            out.append(right[j]); j += 1
    out.extend(left[i:])
    out.extend(right[j:])
    return out


assert check_sort(merge_sort)
```

Chapter 10 uses merge sort as the model for the divide-and-conquer technique and counts inversions with it.

## 9.4 Quicksort

Quicksort, published by Tony Hoare in 1962, picks a pivot, partitions the list into items smaller than the pivot and items larger, and sorts the two parts recursively. With a good pivot each partition halves the problem, giving O(n log n). With a bad pivot (always the smallest item, which happens when you pick the first item of sorted data) it degrades to O(n²). Choosing the pivot at random makes the expected time O(n log n) on every input.

The version below partitions in place around a random pivot using Lomuto’s scheme. It sorts in place with O(log n) expected stack depth, which is why quicksort variants are the default in many standard libraries for arrays of numbers.

```python
import random

def quicksort(a, lo=0, hi=None):
    if hi is None:
        hi = len(a) - 1
    while lo < hi:
        p = _partition(a, lo, hi)
        # Recurse into the smaller side, loop on the larger: O(log n) stack depth.
        if p - lo < hi - p:
            quicksort(a, lo, p - 1)
            lo = p + 1
        else:
            quicksort(a, p + 1, hi)
            hi = p - 1
    return a


def _partition(a, lo, hi):
    r = random.randint(lo, hi)
    a[r], a[hi] = a[hi], a[r]          # move a random pivot to the end
    pivot, store = a[hi], lo
    for i in range(lo, hi):
        if a[i] < pivot:
            a[i], a[store] = a[store], a[i]
            store += 1
    a[store], a[hi] = a[hi], a[store]  # pivot lands in its final position
    return store


assert check_sort(quicksort)
assert quicksort(list(range(5000, 0, -1))) == list(range(1, 5001))   # no blow-up on sorted input
```

Many equal keys still hurt Lomuto’s scheme. Three-way partitioning, which splits into less than, equal to and greater than the pivot (Dijkstra’s “Dutch national flag” problem), fixes that; exercise 9.3 asks you to write it. Quicksort is not stable.

## 9.5 Heapsort

Heapsort builds a max-heap in O(n) and then repeatedly swaps the maximum to the end of the array and sifts down, for O(n log n) in the worst case with O(1) extra space. It is not stable, and its scattered memory access makes it slower than quicksort in practice. Its role today is as a safety net: introsort, used by many C++ standard library implementations, starts with quicksort and switches to heapsort if the recursion gets too deep.

```python
def heapsort(a):
    def sift_down(i, n):
        while True:
            largest, l, r = i, 2 * i + 1, 2 * i + 2
            if l < n and a[l] > a[largest]:
                largest = l
            if r < n and a[r] > a[largest]:
                largest = r
            if largest == i:
                return
            a[i], a[largest] = a[largest], a[i]
            i = largest

    n = len(a)
    for i in reversed(range(n // 2)):     # build a max-heap
        sift_down(i, n)
    for end in range(n - 1, 0, -1):
        a[0], a[end] = a[end], a[0]       # move the max to its final place
        sift_down(0, end)
    return a


assert check_sort(heapsort)
```

## 9.6 The O(n log n) lower bound

Any comparison sort can be drawn as a decision tree: each internal node is a comparison, each branch an outcome, and each leaf a final ordering. To sort every possible input correctly, the tree needs at least one leaf for each of the n! orderings. A binary tree with n! leaves has height at least log₂(n!), and log₂(n!) is Θ(n log n) (exercise 1.7). The height is the worst-case number of comparisons, so no comparison sort can do better than Ω(n log n) in the worst case. Merge sort and heapsort are therefore optimal up to constant factors.

## 9.7 Sorting without comparisons

When keys are small integers, you can sort by counting instead of comparing.

**Counting sort** tallies how many times each key occurs, then writes the keys out in order. It runs in O(n + k) for keys in the range 0 to k − 1. The stable version below computes each key’s starting position, so it can sort records by an integer key.

**Radix sort** applies a stable counting sort digit by digit, starting from the least significant digit. For n integers of d digits in base b it costs O(d(n + b)), which is linear when d is a constant.

```python
def counting_sort(items, key=lambda x: x, k=None):
    """Stable sort by an integer key in range(k)."""
    if not items:
        return []
    keys = [key(x) for x in items]
    k = k or max(keys) + 1
    counts = [0] * k
    for kk in keys:
        counts[kk] += 1
    start, total = [0] * k, 0
    for v in range(k):                  # where each key's block begins
        start[v], total = total, total + counts[v]
    out = [None] * len(items)
    for x, kk in zip(items, keys):
        out[start[kk]] = x
        start[kk] += 1
    return out


def radix_sort(nums, base=10):
    """LSD radix sort for non-negative integers."""
    if not nums:
        return []
    place, biggest = 1, max(nums)
    while place <= biggest:
        nums = counting_sort(nums, key=lambda x: (x // place) % base, k=base)
        place *= base
    return nums


assert counting_sort([3, 0, 2, 3, 1]) == [0, 1, 2, 3, 3]
people = [("ana", 2), ("ben", 1), ("cy", 2), ("dee", 1)]
assert counting_sort(people, key=lambda p: p[1]) == [("ben", 1), ("dee", 1), ("ana", 2), ("cy", 2)]
assert radix_sort([170, 45, 75, 90, 802, 24, 2, 66]) == [2, 24, 45, 66, 75, 90, 170, 802]
```

## 9.8 Python’s built-in sort

`list.sort()` (in place) and `sorted()` (returns a new list) use Timsort, designed by Tim Peters for Python in 2002. Timsort finds runs that are already in order, extends short runs with binary insertion sort, and merges runs with a carefully balanced policy; since Python 3.11 that merge policy is Munro and Wild’s powersort. The result is stable, O(n log n) in the worst case, and close to O(n) on data that is already mostly sorted. It runs in C, so it beats any sort you write in Python by a wide margin.

Use the `key` argument rather than a comparison function. The key is computed once per item, and tuples compare item by item, so sorting by several criteria is one call. Stability also allows multi-pass sorts: sort by the secondary key first, then by the primary key.

```python
from operator import itemgetter

rows = [("eve", "ops", 31), ("bo", "dev", 25), ("al", "dev", 31), ("cy", "ops", 25)]

# Department ascending, then age descending, then name.
best = sorted(rows, key=lambda r: (r[1], -r[2], r[0]))
assert best == [("al", "dev", 31), ("bo", "dev", 25), ("eve", "ops", 31), ("cy", "ops", 25)]

# The same result in two stable passes: secondary key first.
two_pass = sorted(rows, key=itemgetter(0))
two_pass.sort(key=itemgetter(2), reverse=True)
two_pass.sort(key=itemgetter(1))
assert two_pass == best
```

## 9.9 Binary search

Binary search finds a target in a sorted list by comparing it with the middle item and discarding the half that cannot contain it. Each step halves the range, so it takes O(log n): at most 20 comparisons for a million items, 30 for a billion.

It is famously easy to get wrong. Jon Bentley reported in Programming Pearls that most professional programmers he tested failed to write a correct version, and in 2006 Joshua Bloch described an overflow bug in the midpoint calculation that had gone unnoticed for years in Java’s library. (Python integers do not overflow, but the boundary errors remain.) The safest approach is to fix one invariant and keep it: below, every index before `lo` holds a value less than the target, and every index from `hi` on holds a value greater than or equal to it.

```python
def lower_bound(a, target):
    """First index i with a[i] >= target (len(a) if none). Same as bisect_left."""
    lo, hi = 0, len(a)
    while lo < hi:
        mid = (lo + hi) // 2
        if a[mid] < target:
            lo = mid + 1       # a[mid] and everything left of it are too small
        else:
            hi = mid           # a[mid] might be the answer; keep it
    return lo


def binary_search(a, target):
    i = lower_bound(a, target)
    return i if i < len(a) and a[i] == target else -1


data = [2, 3, 5, 7, 7, 7, 11, 13]
assert binary_search(data, 7) == 3          # the first 7
assert binary_search(data, 6) == -1
assert lower_bound(data, 100) == len(data)
```

The standard library’s `bisect` module provides `bisect_left`, `bisect_right` and `insort`, and since Python 3.10 they accept a `key` argument.

```python
import bisect

assert bisect.bisect_left(data, 7) == 3
assert bisect.bisect_right(data, 7) == 6
assert bisect.bisect_right(data, 7) - bisect.bisect_left(data, 7) == 3   # count of 7s

def grade(score, cutoffs=(60, 70, 80, 90), letters="FDCBA"):
    return letters[bisect.bisect_right(cutoffs, score)]

assert [grade(s) for s in (55, 60, 85, 90, 100)] == ["F", "D", "B", "A", "A"]
```

## 9.10 Binary search on the answer

Binary search works on any monotone yes-or-no question, not only on arrays. If you can check “is x big enough?” and the answer flips from no to yes exactly once as x grows, you can find the smallest x that works in O(log(range)) checks. This turns many optimisation problems into decision problems.

**Worked example.** Packages with given weights must ship in order within `days` days. What is the smallest ship capacity that works? Checking a capacity is a greedy O(n) scan, and larger capacities never make it harder, so binary search the capacity between the heaviest package and the total weight.

```python
def min_ship_capacity(weights, days):
    def feasible(cap):
        needed, load = 1, 0
        for w in weights:
            if load + w > cap:
                needed, load = needed + 1, 0
            load += w
        return needed <= days

    lo, hi = max(weights), sum(weights)
    while lo < hi:
        mid = (lo + hi) // 2
        if feasible(mid):
            hi = mid           # mid works; maybe something smaller does too
        else:
            lo = mid + 1
    return lo


assert min_ship_capacity([1, 2, 3, 4, 5, 6, 7, 8, 9, 10], 5) == 15
assert min_ship_capacity([3, 2, 2, 4, 1, 4], 3) == 6
```

The same pattern computes integer square roots, finds the minimum speed to finish a job on time, and locates the first failing commit in a history, which is exactly what `git bisect` does.

## 9.11 Summary of sorting algorithms

| Algorithm | Best | Average | Worst | Extra space | Stable |
| --- | --- | --- | --- | --- | --- |
| Selection sort | O(n²) | O(n²) | O(n²) | O(1) | No |
| Insertion sort | O(n) | O(n²) | O(n²) | O(1) | Yes |
| Merge sort | O(n log n) | O(n log n) | O(n log n) | O(n) | Yes |
| Quicksort (random pivot) | O(n log n) | O(n log n) | O(n²) | O(log n) | No |
| Heapsort | O(n log n) | O(n log n) | O(n log n) | O(1) | No |
| Counting sort | O(n + k) | O(n + k) | O(n + k) | O(n + k) | Yes |
| Radix sort (d digits, base b) | O(d(n + b)) | O(d(n + b)) | O(d(n + b)) | O(n + b) | Yes |
| Timsort (Python) | O(n) | O(n log n) | O(n log n) | O(n) | Yes |

## 9.12 Common mistakes

- Writing your own sort in production Python. Use `sorted` with a `key`.
- Binary search loops that never end because `lo` or `hi` fails to move, usually from mixing inclusive and exclusive bounds.
- Binary searching data that is not sorted by the same key you search on.
- Calling `list.sort()` and using its return value, which is `None`.
- Assuming quicksort is always O(n log n); without a random or careful pivot, sorted input breaks it.

## Chapter 9 exercises

1. *(Level 1)* Sort a list of strings by length, then alphabetically for equal lengths, in one call to `sorted`.
2. *(Level 1)* Write `last_occurrence(a, target)` with binary search, returning −1 if the target is absent.
3. *(Level 2)* Write an in-place three-way partition that rearranges a list of 0s, 1s and 2s into sorted order in one pass (the Dutch national flag problem).
4. *(Level 2)* Search for a target in a sorted list that has been rotated at an unknown point, such as `[4, 5, 6, 7, 0, 1, 2]`, in O(log n).
5. *(Level 2)* Compute the integer square root of a non-negative integer n (the largest r with r² ≤ n) by binary search, and compare with `math.isqrt`.
6. *(Level 2)* Given intervals as (start, end) pairs, merge all overlapping intervals. Hint: sort first.
7. *(Level 3)* Find the k-th smallest item of an unsorted list in O(n) expected time using quickselect, and explain why its expected cost is linear while quicksort’s is O(n log n).
