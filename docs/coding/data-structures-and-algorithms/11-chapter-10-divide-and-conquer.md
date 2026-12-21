# Chapter 10: Divide and conquer


Divide and conquer splits a problem into independent subproblems of the same kind, solves them recursively, and combines their answers; when the split is even and the combining step is cheap, the result is usually O(n log n) or better. The master theorem gives the cost of most such algorithms in one line, and this chapter applies it to inversion counting, large-number multiplication and the closest pair of points.

## 10.1 The pattern

1. **Divide** the input into a subproblems, each a fraction 1/b of the size.
2. **Conquer** each subproblem recursively, stopping at a small base case.
3. **Combine** the sub-answers into the answer for the whole.

Merge sort (Chapter 9) is the model: divide into two halves, sort each, merge in O(n). Binary search is the degenerate case with one subproblem and no combining. The technique works when subproblems are independent. When they overlap, so that the same subproblem is solved many times, dynamic programming (Chapter 14) is the right tool.

## 10.2 The master theorem

Most divide-and-conquer algorithms have a running time of the form T(n) = a · T(n/b) + O(n^d), with a ≥ 1 subproblems of size n/b and O(n^d) work to divide and combine. Compare d with log\_b a, the exponent that measures how fast the number of subproblems grows:

$$
T(n) = \begin{cases} O(n^d) & \text{if } d > \log_b a \\ O(n^d \log n) & \text{if } d = \log_b a \\ O(n^{\log_b a}) & \text{if } d < \log_b a \end{cases}
$$


Intuitively, the recursion tree has log\_b n levels. If the work shrinks from level to level (first case), the root dominates. If it stays the same (second case), every level costs the same and you multiply by the number of levels. If it grows (third case), the leaves dominate.

| Algorithm | Recurrence | a, b, d | Result |
| --- | --- | --- | --- |
| Binary search | T(n) = T(n/2) + O(1) | 1, 2, 0 | O(log n) |
| Merge sort | T(n) = 2T(n/2) + O(n) | 2, 2, 1 | O(n log n) |
| Tree traversal (balanced) | T(n) = 2T(n/2) + O(1) | 2, 2, 0 | O(n) |
| Karatsuba multiplication | T(n) = 3T(n/2) + O(n) | 3, 2, 1 | O(n^1.585) |
| Strassen matrix multiplication | T(n) = 7T(n/2) + O(n²) | 7, 2, 2 | O(n^2.807) |
| Closest pair of points | T(n) = 2T(n/2) + O(n) | 2, 2, 1 | O(n log n) |

This is the simplified form found in Dasgupta, Papadimitriou and Vazirani’s *Algorithms*; Cormen and colleagues give a more general version. It does not cover recurrences with unequal splits or subtraction, such as T(n) = T(n − 1) + O(n), which is O(n²) by direct summation.

## 10.3 Counting inversions

An inversion is a pair of positions i < j with a\[i\] > a\[j\]. The count measures how far a list is from sorted, and it is used to compare rankings: two people’s orderings of the same films are similar when one has few inversions relative to the other. Checking every pair is O(n²). Merge sort counts them for free: while merging, whenever an item from the right half is placed before items remaining in the left half, it forms an inversion with every one of them.

```python
def sort_and_count(a):
    """Return (sorted copy of a, number of inversions) in O(n log n)."""
    if len(a) <= 1:
        return a, 0
    mid = len(a) // 2
    left, inv_left = sort_and_count(a[:mid])
    right, inv_right = sort_and_count(a[mid:])
    merged, i, j, split = [], 0, 0, 0
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            merged.append(left[i]); i += 1
        else:
            merged.append(right[j]); j += 1
            split += len(left) - i       # right[j] jumps every remaining left item
    merged += left[i:] + right[j:]
    return merged, inv_left + inv_right + split


def inversions_brute(a):
    return sum(a[i] > a[j] for i in range(len(a)) for j in range(i + 1, len(a)))


import random
rng = random.Random(1)
for _ in range(100):
    data = [rng.randint(0, 20) for _ in range(rng.randint(0, 30))]
    assert sort_and_count(data)[1] == inversions_brute(data)
assert sort_and_count([2, 4, 1, 3, 5])[1] == 3       # (2,1), (4,1), (4,3)
```

## 10.4 The maximum subarray

Given a list of numbers, some negative, find the largest sum of a contiguous subarray. The divide-and-conquer solution splits the list in half: the best subarray lies entirely in the left half, entirely in the right half, or crosses the middle. The crossing case is found in O(n) by extending outward from the middle, so T(n) = 2T(n/2) + O(n) = O(n log n).

```python
def max_subarray_dc(a, lo=0, hi=None):
    if hi is None:
        hi = len(a)
    if hi - lo == 1:
        return a[lo]
    mid = (lo + hi) // 2
    best_left = best_right = float("-inf")
    total = 0
    for i in range(mid - 1, lo - 1, -1):     # best sum ending at mid - 1
        total += a[i]
        best_left = max(best_left, total)
    total = 0
    for i in range(mid, hi):                 # best sum starting at mid
        total += a[i]
        best_right = max(best_right, total)
    return max(max_subarray_dc(a, lo, mid), max_subarray_dc(a, mid, hi),
               best_left + best_right)


assert max_subarray_dc([-2, 1, -3, 4, -1, 2, 1, -5, 4]) == 6    # [4, -1, 2, 1]
assert max_subarray_dc([-3, -1, -2]) == -1
```

This problem has a simpler O(n) solution, Kadane’s algorithm, which Chapter 14 derives as a dynamic program. Divide and conquer is a powerful default, but it is not always the best answer; when a single left-to-right pass can carry enough information, it usually wins.

## 10.5 Karatsuba multiplication

School multiplication of two n-digit numbers takes O(n²) digit operations. In 1962 Anatoly Karatsuba and Yuri Ofman published a method that needs only three half-size multiplications instead of four. Split x = x₁ · B + x₀ and y = y₁ · B + y₀, where B is a power of the base. Then

$$
xy = z_2 B^2 + z_1 B + z_0, \quad z_2 = x_1 y_1, \quad z_0 = x_0 y_0, \quad z_1 = (x_1 + x_0)(y_1 + y_0) - z_2 - z_0
$$


Three recursive products give T(n) = 3T(n/2) + O(n), which is O(n^(log₂ 3)) ≈ O(n^1.585). CPython itself switches to Karatsuba multiplication for very large integers.

```python
def karatsuba(x, y):
    """Multiply non-negative integers using three recursive products."""
    if x < 1 << 64 or y < 1 << 64:          # small enough: use hardware-backed *
        return x * y
    m = max(x.bit_length(), y.bit_length()) // 2
    x1, x0 = x >> m, x & ((1 << m) - 1)    # split at bit m, so B = 2**m
    y1, y0 = y >> m, y & ((1 << m) - 1)
    z2 = karatsuba(x1, y1)
    z0 = karatsuba(x0, y0)
    z1 = karatsuba(x1 + x0, y1 + y0) - z2 - z0
    return (z2 << (2 * m)) + (z1 << m) + z0


rng = random.Random(7)
for _ in range(20):
    a, b = rng.getrandbits(3000), rng.getrandbits(2500)
    assert karatsuba(a, b) == a * b
```

The lesson generalises: saving one recursive call out of four changes the exponent, and changing the exponent beats any constant-factor tuning for large inputs. Strassen’s 1969 matrix algorithm applies the same idea with seven products instead of eight.

## 10.6 Closest pair of points

Given n points in the plane, find the two closest. Comparing every pair is O(n²). The divide-and-conquer algorithm sorts the points by x, splits them with a vertical line, and solves each half recursively, giving a best distance δ. The closest pair either lies within one half or straddles the line, and a straddling pair must lie in a strip of width 2δ around it. A packing argument shows that each point in the strip, taken in order of y, needs to be compared with at most the next 7 points. Keeping the points sorted by y as the recursion unwinds, merge-sort style, makes the combine step O(n), for O(n log n) overall.

```python
from math import dist, inf

def closest_pair(points):
    """Smallest distance between any two of the (x, y) points."""
    px = sorted(points)

    def solve(pts):                          # pts sorted by x; returns (best, pts sorted by y)
        n = len(pts)
        if n <= 3:
            best = min((dist(p, q) for i, p in enumerate(pts) for q in pts[i + 1:]),
                       default=inf)
            return best, sorted(pts, key=lambda p: p[1])
        mid = n // 2
        mid_x = pts[mid][0]
        d_left, left_y = solve(pts[:mid])
        d_right, right_y = solve(pts[mid:])
        best = min(d_left, d_right)
        by_y, i, j = [], 0, 0                # merge the two y-sorted halves
        while i < len(left_y) and j < len(right_y):
            if left_y[i][1] <= right_y[j][1]:
                by_y.append(left_y[i]); i += 1
            else:
                by_y.append(right_y[j]); j += 1
        by_y += left_y[i:] + right_y[j:]
        strip = [p for p in by_y if abs(p[0] - mid_x) < best]
        for i, p in enumerate(strip):
            for q in strip[i + 1:i + 8]:     # at most 7 neighbours matter
                if q[1] - p[1] >= best:
                    break
                best = min(best, dist(p, q))
        return best, by_y

    return solve(px)[0]


rng = random.Random(3)
for _ in range(50):
    pts = [(rng.uniform(0, 100), rng.uniform(0, 100)) for _ in range(rng.randint(2, 60))]
    brute = min(dist(p, q) for i, p in enumerate(pts) for q in pts[i + 1:])
    assert abs(closest_pair(pts) - brute) < 1e-12
```

The brute-force comparison inside the test is the habit to copy: when you implement a clever algorithm, check it against a slow, obviously correct one on many random inputs. Chapter 15 calls this a reference implementation.

## 10.7 Common mistakes

- Slicing lists at every level (`a[:mid]`), which copies O(n) per level. It does not change the O(n log n) bound for merge sort, but passing index ranges is faster and uses less memory.
- Unbalanced splits. Dividing into sizes 1 and n − 1 gives T(n) = T(n − 1) + O(n) = O(n²), the quicksort worst case.
- Forgetting the crossing case, which is usually where the real work and the bugs are.
- Applying divide and conquer to problems with overlapping subproblems, which leads to exponential time without memoization.

## Chapter 10 exercises

1. *(Level 1)* Use the master theorem to solve T(n) = 4T(n/2) + O(n), T(n) = 4T(n/2) + O(n²) and T(n) = 4T(n/2) + O(n³).
2. *(Level 1)* Find the maximum of a list by divide and conquer and state its recurrence and cost. Is it better than a loop?
3. *(Level 2)* A list first strictly increases and then strictly decreases. Find its peak in O(log n).
4. *(Level 2)* Given two sorted lists of lengths m and n, find the median of their union in O(log(m + n)).
5. *(Level 2)* Count the “important reverse pairs” i < j with a\[i\] > 2 · a\[j\] in O(n log n) by adapting `sort_and_count`.
6. *(Level 3)* Prove the packing argument: inside a 2δ × δ rectangle straddling the dividing line, where points on each side are at least δ apart, there can be at most 8 points. Conclude that comparing each strip point with the next 7 suffices.
