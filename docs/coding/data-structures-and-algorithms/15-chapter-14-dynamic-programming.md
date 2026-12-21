# Chapter 14: Dynamic programming


Dynamic programming (DP) solves a problem by breaking it into overlapping subproblems, solving each subproblem once, and storing the answers, which often turns an exponential search into a polynomial-time table fill. The skill is in defining the right subproblem; once you have the state and the recurrence, the code nearly writes itself.

## 14.1 What makes a problem a DP problem

Two properties signal DP:

1. **Optimal substructure:** an optimal solution is built from optimal solutions to subproblems.
2. **Overlapping subproblems:** a plain recursion would solve the same subproblems many times.

The Fibonacci recursion in Chapter 6 had both, and memoization cut it from about 1.6ⁿ calls to n. Richard Bellman developed the method in the 1950s and chose the name “dynamic programming”, by his own account, partly because it sounded impressive; “programming” here means planning with tables, not writing code.

## 14.2 Top-down and bottom-up

There are two ways to write any DP.

- **Top-down (memoization):** write the natural recursion and cache results. It computes only the subproblems you actually need and is easy to derive, but it uses the call stack.
- **Bottom-up (tabulation):** fill a table in an order that guarantees each entry’s dependencies are already computed. It avoids recursion limits and often lets you keep only the last row or two, saving memory.

Counting the ways to climb n stairs taking 1 or 2 steps at a time shows both. The last move was a 1-step from stair n − 1 or a 2-step from stair n − 2, so ways(n) = ways(n − 1) + ways(n − 2).

```python
from functools import cache

@cache
def ways_top_down(n):
    if n <= 1:
        return 1
    return ways_top_down(n - 1) + ways_top_down(n - 2)


def ways_bottom_up(n):
    prev, curr = 1, 1                 # ways(0), ways(1)
    for _ in range(n - 1):
        prev, curr = curr, prev + curr  # keep only what the recurrence needs
    return curr


assert ways_top_down(10) == ways_bottom_up(10) == 89
assert ways_bottom_up(1) == 1
```

## 14.3 A recipe for DP problems

1. **Define the state.** Say in one sentence what a subproblem’s answer means, such as “best\[i\] is the most money from the first i houses”. Most of the difficulty lives here.
2. **Write the recurrence.** Express a state in terms of smaller states by considering the last decision.
3. **Set the base cases.** The smallest states, answered directly.
4. **Choose an evaluation order** so dependencies come first, or memoize.
5. **Read off the answer**, and reconstruct the choices if needed by storing or retracing decisions.
6. **Analyse the cost:** number of states times work per state.

## 14.4 One-dimensional DP

**Coin change, minimum coins.** This fixes the greedy failure from Chapter 13. State: fewest\[a\] is the fewest coins making amount a. Last decision: which coin was used last.

```python
from math import inf

def min_coins(coins, amount):
    fewest = [0] + [inf] * amount
    for a in range(1, amount + 1):
        for c in coins:
            if c <= a and fewest[a - c] + 1 < fewest[a]:
                fewest[a] = fewest[a - c] + 1
    return fewest[amount] if fewest[amount] < inf else -1


assert min_coins([1, 3, 4], 6) == 2            # 3 + 3, where greedy used 3 coins
assert min_coins([2], 3) == -1
assert min_coins([1, 5, 10, 25], 63) == 6
```

There are `amount` states, each trying every coin, so the cost is O(amount × number of coins). Note that this is polynomial in the amount’s value, not in the number of digits used to write it, a distinction called pseudo-polynomial time.

**Coin change, number of ways.** Counting combinations (not orderings) needs care: loop over coins on the outside, so each combination is built in one fixed coin order and counted once.

```python
def count_change(coins, amount):
    ways = [1] + [0] * amount
    for c in coins:                      # outer loop over coins: combinations
        for a in range(c, amount + 1):
            ways[a] += ways[a - c]
    return ways[amount]


assert count_change([1, 2, 5], 5) == 4      # 5, 2+2+1, 2+1+1+1, 1+1+1+1+1
```

**House robber.** Houses in a row hold amounts of money; you cannot rob two adjacent houses. State: best\[i\] is the most from the first i houses. Either house i − 1 is skipped (best\[i − 1\]) or robbed (best\[i − 2\] plus its money).

```python
def rob(houses):
    take_prev2, take_prev1 = 0, 0          # best[i - 2], best[i - 1]
    for money in houses:
        take_prev2, take_prev1 = take_prev1, max(take_prev1, take_prev2 + money)
    return take_prev1


assert rob([2, 7, 9, 3, 1]) == 12           # 2 + 9 + 1
```

**Kadane’s algorithm for the maximum subarray.** Chapter 10 solved this in O(n log n). As a DP, let best\_ending\_here be the largest sum of a subarray that ends at the current position: either extend the previous best or start fresh. One pass, O(n), O(1) memory. Joseph Kadane devised it in 1977, as Jon Bentley recounts in Programming Pearls.

```python
def max_subarray(nums):
    best = best_ending_here = nums[0]
    for x in nums[1:]:
        best_ending_here = max(x, best_ending_here + x)
        best = max(best, best_ending_here)
    return best


assert max_subarray([-2, 1, -3, 4, -1, 2, 1, -5, 4]) == 6
assert max_subarray([-3, -1, -2]) == -1
```

**Longest increasing subsequence.** A subsequence keeps order but may skip items. State: lis\[i\] is the length of the longest increasing subsequence ending at i, found by checking every earlier j with a smaller value. That is O(n²). A clever alternative keeps, for each length, the smallest possible tail value; those tails are sorted, so binary search places each new item in O(log n), for O(n log n) total.

```python
import bisect

def lis_quadratic(a):
    if not a:
        return 0
    lis = [1] * len(a)
    for i in range(len(a)):
        for j in range(i):
            if a[j] < a[i]:
                lis[i] = max(lis[i], lis[j] + 1)
    return max(lis)


def lis_fast(a):
    tails = []                   # tails[k]: smallest tail of an increasing run of length k + 1
    for x in a:
        k = bisect.bisect_left(tails, x)
        if k == len(tails):
            tails.append(x)
        else:
            tails[k] = x
    return len(tails)


seq = [10, 9, 2, 5, 3, 7, 101, 18]
assert lis_quadratic(seq) == lis_fast(seq) == 4      # for example 2, 3, 7, 18
```

## 14.5 The 0/1 knapsack

Items have values and weights; choose a subset with total weight at most W and the largest total value. State: best\[i\]\[w\] is the best value using the first i items with capacity w. Last decision: take item i or not.

$$
\text{best}[i][w] = \max\big(\text{best}[i-1][w],\; \text{best}[i-1][w - w_i] + v_i\big) \quad (\text{second option only if } w_i \le w)
$$


```python
def knapsack(items, capacity):
    """items: (value, weight). Returns (best value, indices of chosen items)."""
    n = len(items)
    best = [[0] * (capacity + 1) for _ in range(n + 1)]
    for i, (v, wt) in enumerate(items, start=1):
        for w in range(capacity + 1):
            best[i][w] = best[i - 1][w]
            if wt <= w and best[i - 1][w - wt] + v > best[i][w]:
                best[i][w] = best[i - 1][w - wt] + v
    chosen, w = [], capacity                   # retrace the decisions
    for i in range(n, 0, -1):
        if best[i][w] != best[i - 1][w]:
            chosen.append(i - 1)
            w -= items[i - 1][1]
    return best[n][capacity], chosen[::-1]


assert knapsack([(60, 10), (100, 20), (120, 30)], 50) == (220, [1, 2])
```

The table has (n + 1)(W + 1) entries, each O(1), so the cost is O(nW). Because each row depends only on the previous row, you can keep one row and iterate capacities downward (so each item is used at most once), cutting memory to O(W). The knapsack problem is NP-hard in general; the O(nW) algorithm is pseudo-polynomial and fast only when W is modest.

## 14.6 Two-dimensional DP on strings

**Longest common subsequence (LCS).** The LCS of two strings is the longest sequence of characters appearing in both in order. It drives `diff` tools and DNA comparison. State: L\[i\]\[j\] is the LCS length of the first i characters of a and the first j of b. If the last characters match, extend L\[i − 1\]\[j − 1\]; otherwise drop one of them.

```python
def lcs(a, b):
    m, n = len(a), len(b)
    L = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if a[i - 1] == b[j - 1]:
                L[i][j] = L[i - 1][j - 1] + 1
            else:
                L[i][j] = max(L[i - 1][j], L[i][j - 1])
    out, i, j = [], m, n                       # walk back to recover one LCS
    while i and j:
        if a[i - 1] == b[j - 1]:
            out.append(a[i - 1]); i -= 1; j -= 1
        elif L[i - 1][j] >= L[i][j - 1]:
            i -= 1
        else:
            j -= 1
    return "".join(reversed(out))


assert len(lcs("ABCBDAB", "BDCABA")) == 4
assert lcs("AGGTAB", "GXTXAYB") == "GTAB"
```

**Edit distance.** The Levenshtein distance between two strings is the fewest single-character insertions, deletions and substitutions that turn one into the other; the table-filling algorithm is usually credited to Wagner and Fischer (1974). Spell checkers and fuzzy search use it. State: D\[i\]\[j\] is the distance between the first i characters of a and the first j of b.

```python
def edit_distance(a, b):
    prev = list(range(len(b) + 1))              # distances from "" to prefixes of b
    for i, ca in enumerate(a, start=1):
        curr = [i]
        for j, cb in enumerate(b, start=1):
            curr.append(min(prev[j] + 1,                 # delete ca
                            curr[j - 1] + 1,             # insert cb
                            prev[j - 1] + (ca != cb)))   # substitute, or match for free
        prev = curr
    return prev[-1]


assert edit_distance("kitten", "sitting") == 3
assert edit_distance("", "abc") == 3
assert edit_distance("flaw", "lawn") == 2
```

This version keeps only two rows, so it uses O(len(b)) memory while still taking O(len(a) × len(b)) time.

## 14.7 Grid DP

Count the paths from the top-left to the bottom-right of a grid moving only right or down, avoiding obstacles. Each cell’s count is the sum of the counts above and to the left.

```python
def grid_paths(grid):
    """grid: list of strings, '#' marks an obstacle."""
    cols = len(grid[0])
    row = [0] * cols
    row[0] = 1
    for r in range(len(grid)):
        for c in range(cols):
            if grid[r][c] == "#":
                row[c] = 0
            elif c > 0:
                row[c] += row[c - 1]      # above (old value) + left (new value)
    return row[-1]


assert grid_paths(["......."] * 3) == 28              # a 3 x 7 grid: C(8, 2)
assert grid_paths(["...", ".#.", "..."]) == 2
```

## 14.8 DP over subsets

When the state must remember which items have been used, a bitmask can represent the set. The travelling salesman problem asks for the shortest tour visiting every city once. Trying all orders is O(n!). The Held–Karp algorithm (1962) uses the state (set of visited cities, current city), giving O(2ⁿ · n²), which is still exponential but practical for about 20 cities, where n! is hopeless.

```python
def shortest_tour(dist):
    n = len(dist)
    FULL = 1 << n
    best = [[inf] * n for _ in range(FULL)]
    best[1][0] = 0                              # start at city 0, visited = {0}
    for mask in range(FULL):
        if not mask & 1:
            continue
        for last in range(n):
            if best[mask][last] == inf:
                continue
            for nxt in range(n):
                if mask & (1 << nxt):
                    continue
                new = mask | (1 << nxt)
                cost = best[mask][last] + dist[last][nxt]
                if cost < best[new][nxt]:
                    best[new][nxt] = cost
    return min(best[FULL - 1][last] + dist[last][0] for last in range(1, n))


cities = [[0, 10, 15, 20],
          [10, 0, 35, 25],
          [15, 35, 0, 30],
          [20, 25, 30, 0]]
assert shortest_tour(cities) == 80               # 0 -> 1 -> 3 -> 2 -> 0
```

## 14.9 Recognising DP problems

Look for these signals: the problem asks for a count, a minimum, a maximum or a yes/no answer over an exponential number of choices; choices are made in a sequence; and the future depends only on a small summary of the past (the state), not on the whole history.

| Problem | State | Cost |
| --- | --- | --- |
| Fibonacci, climbing stairs | Position i | O(n) |
| Coin change (minimum or ways) | Amount a | O(amount × coins) |
| House robber | Prefix of houses | O(n) |
| Maximum subarray (Kadane) | Best sum ending at i | O(n) |
| Longest increasing subsequence | Smallest tail per length | O(n log n) |
| 0/1 knapsack | Items considered, capacity | O(nW) |
| LCS, edit distance | Prefix lengths i, j | O(mn) |
| Grid paths | Cell (r, c) | O(rows × cols) |
| Travelling salesman (Held–Karp) | Visited set, current city | O(2ⁿ n²) |

## 14.10 Common mistakes

- Starting to code before writing the state definition in words. Write it as a comment first.
- Wrong loop order in bottom-up code, which reads entries before they are filled.
- In counting problems, looping in the order that counts permutations when you want combinations, or the reverse.
- In the one-row knapsack, iterating capacity upward, which lets an item be used more than once.
- Using mutable default arguments or unhashable arguments with `functools.cache`.

## Chapter 14 exercises

1. *(Level 1)* Return the minimum cost to climb stairs where cost\[i\] is paid when you step on stair i and you may climb 1 or 2 stairs at a time, starting from stair 0 or 1.
2. *(Level 1)* Count the ways to decode a string of digits where “1” maps to A through “26” to Z, so “226” has 3 decodings.
3. *(Level 2)* Decide whether a list of positive integers can be split into two parts with equal sums.
4. *(Level 2)* Given a string and a dictionary of words, decide whether the string can be segmented into dictionary words.
5. *(Level 2)* Find the length of the longest palindromic subsequence of a string. Hint: it is the LCS of the string and its reverse, but write the direct interval DP too.
6. *(Level 3)* Rewrite `knapsack` to use a single row of O(W) memory, then explain how to recover the chosen items without the full table (or why you cannot without extra storage).
