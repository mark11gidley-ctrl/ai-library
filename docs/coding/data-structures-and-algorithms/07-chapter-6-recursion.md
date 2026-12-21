# Chapter 6: Recursion


A recursive function solves a problem by solving smaller copies of the same problem, and it needs only two things: a base case that is answered directly and a recursive case that makes progress toward it. Recursion is the natural way to work with trees, nested data and search problems, and it is the foundation for divide and conquer (Chapter 10) and dynamic programming (Chapter 14).

## 6.1 Base case and recursive case

The factorial n! = n × (n − 1) × … × 1 has a recursive definition: 0! = 1, and n! = n × (n − 1)! for n > 0. The code mirrors it line for line.

```python
def factorial(n):
    if n < 0:
        raise ValueError("n must be non-negative")
    if n == 0:                    # base case
        return 1
    return n * factorial(n - 1)   # recursive case: a smaller problem


assert factorial(0) == 1
assert factorial(5) == 120
```

The key mental move is the **recursive leap of faith**: when writing the recursive case, assume the call on the smaller input already works, and ask only how to build the answer from it. You check that assumption once, by making sure every call moves toward a base case. This is mathematical induction applied to code.

A second example that is less obvious as a loop: the sum of a list of arbitrarily nested lists.

```python
def nested_sum(data):
    total = 0
    for item in data:
        if isinstance(item, list):
            total += nested_sum(item)    # trust it on the smaller structure
        else:
            total += item
    return total


assert nested_sum([1, [2, [3, 4]], [], 5]) == 15
```

## 6.2 The call stack

Each call creates a frame holding its arguments and local variables. Frames stack up until base cases return, then unwind. `factorial(5)` reaches a depth of six frames before anything returns. Recursion depth therefore costs memory: O(depth) stack space.

CPython limits depth to protect the interpreter, by default to 1,000 frames, and raises `RecursionError` beyond it. You can inspect and raise the limit with `sys.getrecursionlimit` and `sys.setrecursionlimit`, but raising it far risks crashing the process. CPython also does not perform tail-call optimisation, so even a recursive call in the last position of a function uses a new frame.

```python
import sys

assert sys.getrecursionlimit() >= 1000
try:
    factorial(100_000)
except RecursionError:
    pass                     # too deep for the default limit
else:
    raise AssertionError("expected RecursionError")
```

The practical rule: recursion is ideal when depth grows like log n (balanced trees, divide and conquer) or is naturally small (nested data, short searches). When depth can grow like n, as in walking a long linked list, write a loop or use an explicit stack (Section 6.6).

## 6.3 Analysing recursive functions

The cost of a recursive function is described by a recurrence: an equation that gives the cost on size n in terms of the cost on smaller sizes.

- `factorial`: T(n) = T(n − 1) + O(1), which unrolls to O(n).
- Binary search (Chapter 9): T(n) = T(n/2) + O(1), which is O(log n).
- Merge sort (Chapter 10): T(n) = 2T(n/2) + O(n), which is O(n log n).

A recursion tree makes these visible: draw one node per call, label it with the work done outside the recursive calls, and add up the labels level by level. Chapter 10 gives the master theorem, which solves the common divide-and-conquer recurrences at a glance.

The tree also exposes waste. The naive Fibonacci function makes two calls per call:

```python
calls = 0

def fib_naive(n):
    global calls
    calls += 1
    if n < 2:
        return n
    return fib_naive(n - 1) + fib_naive(n - 2)


assert fib_naive(20) == 6765
assert calls == 21_891          # about 1.6^n calls: exponential
```

The same subproblems are solved again and again: `fib_naive(18)` is computed twice, `fib_naive(17)` three times, and so on. Remembering each answer the first time, called memoization, collapses the tree to n distinct calls:

```python
from functools import cache

@cache
def fib(n):
    return n if n < 2 else fib(n - 1) + fib(n - 2)


assert fib(90) == 2_880_067_194_370_816_120
```

That one decorator is the doorway to dynamic programming, the subject of Chapter 14.

## 6.4 Backtracking

Backtracking builds a solution one choice at a time, recurses to make the remaining choices, and then undoes the last choice to try the next option. It explores a tree of partial solutions, and it is how you enumerate subsets, permutations and arrangements, or search for one that satisfies constraints.

The template has three steps: choose, explore, unchoose.

```python
def subsets(items):
    result, chosen = [], []

    def explore(i):
        if i == len(items):
            result.append(chosen.copy())   # one complete decision path
            return
        explore(i + 1)                     # leave items[i] out
        chosen.append(items[i])            # choose
        explore(i + 1)                     # explore
        chosen.pop()                       # unchoose

    explore(0)
    return result


assert len(subsets([1, 2, 3])) == 8
assert sorted(subsets([1, 2])) == [[], [1], [1, 2], [2]]
```

```python
def permutations(items):
    result, path, used = [], [], [False] * len(items)

    def explore():
        if len(path) == len(items):
            result.append(path.copy())
            return
        for i, x in enumerate(items):
            if not used[i]:
                used[i] = True
                path.append(x)
                explore()
                path.pop()
                used[i] = False

    explore()
    return result


assert permutations([1, 2, 3]) == [[1, 2, 3], [1, 3, 2], [2, 1, 3],
                                   [2, 3, 1], [3, 1, 2], [3, 2, 1]]
```

There are 2ⁿ subsets and n! permutations, so these algorithms are exponential by nature; the output alone is that large. Backtracking earns its keep when constraints let you **prune**: abandon a partial solution as soon as it cannot lead to a valid answer.

**Worked example: the n-queens puzzle.** Place n queens on an n × n chessboard so that no two attack each other. Place one queen per row; before recursing, reject any column or diagonal that is already attacked. Squares on the same diagonal share row − col, and squares on the same anti-diagonal share row + col.

```python
def count_n_queens(n):
    cols, diag, anti = set(), set(), set()

    def place(row):
        if row == n:
            return 1
        count = 0
        for c in range(n):
            if c in cols or row - c in diag or row + c in anti:
                continue                    # prune: this square is attacked
            cols.add(c); diag.add(row - c); anti.add(row + c)
            count += place(row + 1)
            cols.remove(c); diag.remove(row - c); anti.remove(row + c)
        return count

    return place(0)


assert count_n_queens(4) == 2
assert count_n_queens(8) == 92
```

There are 4,426,165,368 ways to put eight queens on the 64 squares, and still 16,777,216 (8⁸) with one queen per row, yet pruning lets this search finish in well under a second.

## 6.5 Recursion and the standard library

`itertools` already produces the classic combinatorial objects lazily, in compiled code. Use these in real programs, and write your own only when you need pruning or extra constraints.

```python
from itertools import combinations, permutations as iter_perms, product

assert list(combinations("abc", 2)) == [("a", "b"), ("a", "c"), ("b", "c")]
assert len(list(iter_perms(range(4)))) == 24
assert len(list(product([0, 1], repeat=3))) == 8
```

## 6.6 Replacing recursion with an explicit stack

Any recursion can be turned into a loop that manages its own stack. You lose some clarity but gain control over memory and escape the recursion limit. Here is the nested sum again, with no recursion at all:

```python
def nested_sum_iterative(data):
    total, stack = 0, [data]
    while stack:
        item = stack.pop()
        if isinstance(item, list):
            stack.extend(item)          # defer the parts
        else:
            total += item
    return total


deep = 1
for _ in range(5_000):                 # 5,000 levels of nesting
    deep = [deep]
assert nested_sum_iterative(deep) == 1
assert nested_sum_iterative([1, [2, [3, 4]], [], 5]) == 15
```

## 6.7 Common mistakes

- A missing or unreachable base case, which recurses until `RecursionError`.
- A recursive case that does not shrink the problem, such as calling `f(n)` from `f(n)`.
- Mutating a shared list during backtracking and appending it to the results without copying, so every result ends up identical.
- Ignoring overlapping subproblems. If the recursion tree repeats work, memoize.
- Deep recursion over input whose size you do not control.

## Chapter 6 exercises

1. *(Level 1)* Write a recursive `power(x, n)` that computes xⁿ with O(log n) multiplications. Hint: xⁿ = (x^(n/2))² when n is even.
2. *(Level 1)* Write a recursive function that reverses a string, and state its time and space cost. Why is it a poor choice in Python compared with slicing?
3. *(Level 2)* Generate all valid strings of n pairs of parentheses, such as `["(())", "()()"]` for n = 2, using backtracking with pruning.
4. *(Level 2)* Given a list of distinct positive integers and a target, return every combination (each number used at most once) that sums to the target.
5. *(Level 2)* Solve the Tower of Hanoi for n discs, returning the list of moves, and prove that it needs exactly 2ⁿ − 1 moves.
6. *(Level 3)* Write a backtracking Sudoku solver for a 9 × 9 grid stored as a list of lists with 0 for empty cells. Choose the empty cell with the fewest legal digits first, and explain why that ordering speeds up the search.
