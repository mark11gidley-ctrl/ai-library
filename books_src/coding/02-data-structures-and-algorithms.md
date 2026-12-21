# Data Structures and Algorithms: A Practical Guide in Python

Dec 21, 2026 · @Mark Gidley

## Preface

This book teaches the data structures and algorithms that working programmers use every week, and the reasoning that lets you pick the right one. Every structure is built from scratch in Python, analysed for its cost, and compared with what Python already gives you, so you learn both how it works and when to reach for the library version.

### Who this book is for

You should be able to write small Python programs: functions, loops, lists, dictionaries and classes. If you are not there yet, start with the companion book on programming fundamentals with Python, then come back. No mathematics beyond school algebra is assumed; the few ideas you need, such as logarithms and simple sums, are explained where they first appear.

The book suits three kinds of reader:

- **Self-taught programmers** who can build things but want the foundations that a computer science degree covers.
- **Students** taking a first algorithms course who want a second explanation with runnable code.
- **Job seekers** preparing for technical interviews. Chapter 15 is written for you, and every chapter’s exercises include interview-style problems.

### How the book is organised

The chapters build on each other, so read them in order the first time.

1. **Foundations (Chapters 1 and 6):** how to measure an algorithm’s cost, and how to think recursively.
2. **Linear structures (Chapters 2 to 5):** arrays and strings, linked lists, stacks and queues, and hash tables.
3. **Hierarchies (Chapters 7 and 8):** trees, binary search trees, heaps, tries and balanced trees.
4. **Core algorithms (Chapters 9 and 10):** sorting, searching, and divide and conquer.
5. **Graphs (Chapters 11 and 12):** how to represent networks and find paths, orderings and spanning trees.
6. **Design techniques (Chapters 13 and 14):** greedy algorithms and dynamic programming.
7. **Putting it to work (Chapter 15):** a method for solving unfamiliar problems, and how to perform in a coding interview.

Each chapter follows the same pattern: the idea and when to use it, an implementation, a cost analysis, worked examples, what Python provides, common mistakes, and graded exercises. Full solutions are in Appendix A. Appendix B is a one-page cheat sheet of costs, Appendix C is a glossary, and Appendix D lists the textbooks, papers and documentation the book draws on.

Exercises carry a difficulty level.

- **Level 1:** a direct application of the chapter. A few minutes.
- **Level 2:** needs a small idea of your own. Typical interview difficulty.
- **Level 3:** a real design or proof problem. Expect to spend time on it.

Try every exercise before reading its solution. The struggle is where the learning happens.

### Conventions

Code is Python 3, tested with Python 3.13. It uses type hints where they help a reader and leaves them out where they would only add noise. Examples end with `assert` lines that state what the code returns, so each example documents and checks itself. When an idea reads more clearly without Python’s details, it appears as pseudocode in a plain text block.

Costs are written in Big-O notation, explained in Chapter 1. Unless a section says otherwise, n is the number of items, logarithms are base 2, and “time” means the number of basic steps, not seconds.

### How the code was checked

Every Python block in this book was extracted from the manuscript and run, in order, with Python 3.13.18 before publication. Each chapter’s blocks share one namespace, just as they would if you typed them into one file, and every block passed. Appendix E describes the test harness and lists how many blocks each chapter contains. Pseudocode blocks are not runnable and were checked by hand.

### The Coding series

This book is one of five general programming books in the same library. The others cover programming fundamentals with Python, clean code and software design, Git and the command line and developer tools, and how computers work through the C language. Where a topic belongs to one of them, such as memory layout or testing practice, this book gives a short pointer instead of repeating it.

## Chapter 1: Thinking about algorithms, complexity and Big-O

An algorithm’s cost is best described by how its running time and memory grow as the input grows, and Big-O notation is the shorthand for that growth. This chapter teaches you to read a piece of code and state its growth rate, which is the single most useful skill in the rest of the book.

### 1.1 What an algorithm is

An algorithm is a finite, precise sequence of steps that turns an input into an output. A data structure is a way of arranging data so that particular operations are cheap. The two are inseparable: the right structure is often what makes a fast algorithm possible.

Correctness comes first. A fast algorithm that is sometimes wrong is useless. Once an algorithm is correct, the question is how its cost grows. A program that takes one second on 1,000 records might take one second, seventeen minutes or eleven days on 1,000,000 records, depending on its growth rate.

### 1.2 Counting steps

Consider the question “does this list contain a duplicate?”. Here are three correct answers.

```python
def has_duplicate_pairs(items):
    """Compare every pair. About n*n/2 comparisons."""
    n = len(items)
    for i in range(n):
        for j in range(i + 1, n):
            if items[i] == items[j]:
                return True
    return False


def has_duplicate_sorted(items):
    """Sort a copy, then compare neighbours. Sorting dominates: about n log n."""
    s = sorted(items)
    return any(s[i] == s[i + 1] for i in range(len(s) - 1))


def has_duplicate_set(items):
    """Remember what we have seen in a hash set. About n steps on average."""
    seen = set()
    for x in items:
        if x in seen:
            return True
        seen.add(x)
    return False


for f in (has_duplicate_pairs, has_duplicate_sorted, has_duplicate_set):
    assert f([3, 1, 4, 1, 5]) is True
    assert f([2, 7, 1, 8]) is False
    assert f([]) is False
```

To compare them we count basic steps, such as comparisons, as a function of n, the length of the list. In the worst case (no duplicates) the first version makes n(n − 1)/2 comparisons. For n = 1,000,000 that is about 5 × 10¹¹ comparisons. The set version makes about n membership tests, about 10⁶. The sorted version sits between them.

We rarely need exact counts. What matters is the dominant term and how it grows, which is what Big-O captures.

### 1.3 Big-O, Big-Omega and Big-Theta

Let f(n) be the cost of an algorithm on inputs of size n.

- **Big-O (upper bound):** f(n) is O(g(n)) if there are constants c > 0 and n₀ such that f(n) ≤ c · g(n) for all n ≥ n₀.
- **Big-Omega (lower bound):** f(n) is Ω(g(n)) if f(n) ≥ c · g(n) for all n ≥ n₀, for some c > 0.
- **Big-Theta (tight bound):** f(n) is Θ(g(n)) if it is both O(g(n)) and Ω(g(n)).

In words, O says “grows no faster than”, Ω says “grows at least as fast as”, and Θ says “grows at the same rate as”. Donald Knuth set out this usage in 1976, and it is now standard.

Worked example. Let f(n) = 3n² + 10n + 50. For n ≥ 10 we have 10n ≤ n² and 50 ≤ n², so f(n) ≤ 3n² + n² + n² = 5n². Taking c = 5 and n₀ = 10 shows f(n) is O(n²). Since f(n) ≥ 3n² for all n ≥ 1, it is also Ω(n²), and therefore Θ(n²).

In everyday speech programmers say “O(n²)” when they mean the tight bound Θ(n²). This book follows that habit when the meaning is clear, and uses Θ when precision matters.

Two consequences of the definition do most of the work:

1. **Drop constant factors.** 5n and n/2 are both O(n).
2. **Keep only the fastest-growing term.** n² + n log n + 1000 is O(n²).

### 1.4 Common growth rates

The table lists the growth rates you will meet, from fastest to slowest, with rough step counts for n = 1,000,000.

| Growth | Name | Steps at n = 10⁶ | Typical example |
| --- | --- | --- | --- |
| O(1) | Constant | 1 | Index into a list; dictionary lookup on average |
| O(log n) | Logarithmic | 20 | Binary search; one operation on a balanced tree or heap |
| O(n) | Linear | 10⁶ | Scan a list once |
| O(n log n) | Linearithmic | 2 × 10⁷ | Merge sort; Python’s `sorted` |
| O(n²) | Quadratic | 10¹² | Compare every pair |
| O(n³) | Cubic | 10¹⁸ | Naive matrix multiplication; Floyd–Warshall |
| O(2ⁿ) | Exponential | astronomically many | Try every subset |
| O(n!) | Factorial | even more | Try every ordering |

CPython on a modern machine runs very roughly 10⁷ simple steps per second, and compiled languages 10 to 100 times more, so anything above O(n log n) is impractical for a million items. That rough figure varies widely with the work per step; use it to rule options out, not to predict runtimes.

Logarithms deserve a word. log₂ n is the number of times you can halve n before reaching 1. Halving 1,000,000 takes about 20 steps, which is why algorithms that halve their problem are so fast. The base of the logarithm does not matter inside Big-O, because log\_a n = log\_b n / log\_b a, which differs only by a constant factor.

### 1.5 Rules for analysing code

Most code can be analysed with five rules.

1. **Simple statements** (arithmetic, assignment, indexing a list) cost O(1).
2. **Sequence:** the cost of A followed by B is the cost of A plus the cost of B, which is the larger of the two.
3. **Loops:** the cost is the number of iterations times the cost of the body.
4. **Nested loops:** multiply. Two nested loops over n items cost O(n²).
5. **Function calls:** charge the cost of the function, not 1. A hidden O(n) call inside a loop is the most common source of accidental quadratic code.

```python
def count_steps_halving(n):
    """A loop that halves n runs about log2(n) times."""
    steps = 0
    while n > 1:
        n //= 2
        steps += 1
    return steps


assert count_steps_halving(1_000_000) == 19   # floor(log2(1e6)) = 19
assert count_steps_halving(1024) == 10
```

Rule 5 in action. This function looks like one loop, but `x in result` scans a list, so it is O(n²):

```python
def unique_in_order_slow(items):
    result = []
    for x in items:              # n iterations
        if x not in result:      # O(len(result)) scan each time
            result.append(x)
    return result


def unique_in_order_fast(items):
    seen, result = set(), []
    for x in items:              # n iterations
        if x not in seen:        # O(1) on average
            seen.add(x)
            result.append(x)
    return result


data = [4, 2, 4, 1, 2, 9]
assert unique_in_order_slow(data) == unique_in_order_fast(data) == [4, 2, 1, 9]
```

The same trap hides in `list.index`, `list.remove`, `list.insert(0, x)`, string concatenation in a loop, and slicing, all of which take time proportional to the data they touch.

### 1.6 Best, worst and average case

The cost of an algorithm can depend on the input, not only its size. Linear search finds its target in one step if it is first (best case) and n steps if it is last or absent (worst case). Averaged over all positions, it takes about n/2 steps (average case), which is still O(n).

Worst-case bounds are the default in this book because they are guarantees. Average-case bounds need an assumption about the input, and they matter when the worst case is rare: quicksort and hash tables are both O(n²) or O(n) in the worst case and much faster on average.

### 1.7 Amortized cost

Some operations are usually cheap and occasionally expensive. Amortized analysis spreads the rare expensive steps over the many cheap ones and states the average cost per operation over any long sequence of operations. No probability is involved: the bound holds for every sequence.

Python’s `list.append` is the standard example. It is O(1) amortized, even though an append that triggers a resize copies the whole list. Chapter 2 proves this.

### 1.8 Space complexity

Memory is analysed the same way. Auxiliary space is the extra memory an algorithm uses beyond its input. `has_duplicate_set` uses O(n) auxiliary space for the set; `has_duplicate_pairs` uses O(1). Trading memory for time, as the set version does, is one of the most common moves in algorithm design.

Recursion uses space too: each active call keeps a frame on the call stack. A recursion that goes n levels deep uses O(n) stack space even if it allocates nothing else. Chapter 6 returns to this.

### 1.9 Measuring in practice

Big-O tells you how cost grows; it does not tell you which of two O(n) programs is faster, or where the crossover is between an O(n²) method with small constants and an O(n log n) method with large ones. For that, measure. The standard library’s `timeit` module runs a snippet many times and reports the total.

```python
import timeit

setup = "data = list(range(2_000))"
t_pairs = timeit.timeit("has_duplicate_pairs(data)", setup=setup,
                        globals=globals(), number=3)
t_set = timeit.timeit("has_duplicate_set(data)", setup=setup,
                      globals=globals(), number=3)
assert t_set < t_pairs   # roughly 2 million comparisons versus 2,000 set operations
```

Three habits make measurements trustworthy:

- Measure at several sizes, for example n, 2n and 4n. If time roughly quadruples when n doubles, the code is quadratic.
- Run each measurement several times and take the minimum, which is the least disturbed by other work on the machine.
- Profile before optimising. `python -m cProfile script.py` shows where time actually goes; the companion book on developer tools covers profilers in more depth.

### 1.10 Common mistakes

- **Treating Big-O as speed.** O(n) code with a large constant can lose to O(n²) code for small n. Python’s own sort switches to insertion sort for short runs for exactly this reason.
- **Forgetting hidden costs.** `in` on a list, slicing, `str` concatenation and `list.pop(0)` are all O(n).
- **Ignoring input size limits.** If n is at most 20, an O(2ⁿ) solution may be the simplest correct answer.
- **Confusing average and worst case.** A dictionary lookup is O(1) on average, not guaranteed.

### Chapter 1 exercises

1. *(Level 1)* Give a tight Big-O bound for f(n) = 7n log n + 3n + 100, and choose constants c and n₀ that prove the upper bound.
2. *(Level 1)* What is the time complexity of this function? `def f(n): return sum(i * j for i in range(n) for j in range(i))`
3. *(Level 1)* Order these by growth rate: n², 2ⁿ, n log n, √n, log n, n!, n³, 100.
4. *(Level 2)* A loop runs `i = 1; while i < n: i *= 3`. How many iterations does it run, and what is its Big-O cost?
5. *(Level 2)* Write `common_elements(a, b)` that returns the values present in both lists, in O(len(a) + len(b)) average time.
6. *(Level 2)* Explain why building a string with `s += piece` inside a loop can be O(n²) in general, and give the O(n) alternative.
7. *(Level 3)* Prove that log(n!) is Θ(n log n). Hint: bound n! above by nⁿ and below by (n/2)^(n/2).

## Chapter 2: Arrays, dynamic arrays and strings

The array is the most important data structure in practice: it gives O(1) access to any position because its items sit side by side in memory. Python's `list` is a dynamic array that grows itself, and most array techniques, such as two pointers, sliding windows and prefix sums, are ways to answer questions in one pass instead of many.

### 2.1 Arrays in memory

An array stores n items of equal size in one contiguous block of memory. If the block starts at address a and each item takes s bytes, item i lives at address a + i · s. Computing that address is one multiplication and one addition, so reading or writing any index costs O(1). This is called random access.

The price of contiguity is that inserting or deleting in the middle means shifting every later item by one place, which costs O(n).

A Python `list` is an array of references (pointers) to objects, not of the objects themselves. Every reference has the same size, which is why a list can hold mixed types and still index in O(1). The companion book on how computers work covers memory layout and pointers in detail.

### 2.2 Dynamic arrays and amortized append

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

### 2.3 What list operations cost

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

### 2.4 The two-pointer technique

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

### 2.5 Sliding windows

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

### 2.6 Prefix sums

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

### 2.7 Strings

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

### 2.8 Two-dimensional arrays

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

### 2.9 What else Python provides

- **`array.array`** stores numbers of one type compactly, without per-item object overhead.
- **`bytearray`** is a mutable array of bytes.
- **NumPy arrays** store numbers contiguously and run whole-array operations in compiled code. For numeric work they are often 10 to 100 times faster than Python loops.
- **`collections.deque`** gives O(1) appends and pops at both ends, which a list cannot. Chapter 4 explains why.

### 2.10 Common mistakes

- Using `list.pop(0)` or `list.insert(0, x)` in a loop. Each is O(n); use `deque`.
- Modifying a list while iterating over it. Iterate over a copy, or build a new list.
- Off-by-one errors with half-open ranges. Python's `range(i, j)` and `a[i:j]` exclude j; keep every range in your own code half-open too, and many errors disappear.
- Building a 2D grid with `[[0] * cols] * rows`.

### Chapter 2 exercises

1. *(Level 1)* Write `rotate_right(a, k)` that returns the list rotated right by k places, so `rotate_right([1, 2, 3, 4, 5], 2) == [4, 5, 1, 2, 3]`. Handle k larger than the length.
2. *(Level 1)* Write `move_zeros(a)` that moves all zeros to the end in place, keeping the order of the other items, in O(n) time and O(1) extra space.
3. *(Level 2)* Given a list of daily prices, return the largest profit from buying on one day and selling on a later day (0 if no profit is possible), in O(n).
4. *(Level 2)* Given a list of positive integers and a target, return the length of the shortest contiguous subarray whose sum is at least the target, or 0 if none exists. Aim for O(n).
5. *(Level 2)* Merge two sorted lists into one sorted list in O(m + n) without calling `sorted`.
6. *(Level 2)* Return a list where item i is the product of all items except a\[i\], without using division, in O(n).
7. *(Level 3)* Suppose a dynamic array grows by a factor of 1.5 instead of 2. Show that appends are still O(1) amortized, and find the constant bound on copies per append.

## Chapter 3: Linked lists

A linked list stores items in separate nodes, each pointing to the next, so it can insert or remove at a known position in O(1) but needs O(n) to reach position i. In Python you will rarely build one for production code, yet linked lists teach pointer manipulation, appear constantly in interviews, and sit inside structures you do use, such as `collections.deque` and `OrderedDict`.

### 3.1 Nodes and pointers

A node holds a value and a reference to the next node. The list itself only needs to remember the first node, called the head. The last node’s `next` is `None`.

```python
class Node:
    __slots__ = ("value", "next")       # saves memory per node

    def __init__(self, value, next=None):
        self.value = value
        self.next = next


class SinglyLinkedList:
    def __init__(self, items=()):
        self.head = None
        self.tail = None
        self._size = 0
        for x in items:
            self.append(x)

    def __len__(self):
        return self._size

    def __iter__(self):
        node = self.head
        while node is not None:
            yield node.value
            node = node.next

    def push_front(self, value):         # O(1)
        self.head = Node(value, self.head)
        if self.tail is None:
            self.tail = self.head
        self._size += 1

    def append(self, value):             # O(1) thanks to the tail pointer
        node = Node(value)
        if self.tail is None:
            self.head = self.tail = node
        else:
            self.tail.next = node
            self.tail = node
        self._size += 1

    def pop_front(self):                 # O(1)
        if self.head is None:
            raise IndexError("pop from empty list")
        node = self.head
        self.head = node.next
        if self.head is None:
            self.tail = None
        self._size -= 1
        return node.value

    def remove(self, value):             # O(n): must find the node before it
        prev, node = None, self.head
        while node is not None and node.value != value:
            prev, node = node, node.next
        if node is None:
            raise ValueError(f"{value!r} not in list")
        if prev is None:
            self.head = node.next
        else:
            prev.next = node.next
        if node is self.tail:
            self.tail = prev
        self._size -= 1


lst = SinglyLinkedList([2, 3])
lst.push_front(1)
lst.append(4)
assert list(lst) == [1, 2, 3, 4] and len(lst) == 4
lst.remove(4)
lst.append(5)                            # the tail pointer was updated correctly
assert list(lst) == [1, 2, 3, 5]
assert lst.pop_front() == 1 and list(lst) == [2, 3, 5]
```

Notice how much of the code handles edge cases: the empty list, removing the head, removing the tail. Most linked-list bugs live there, so test those cases first.

### 3.2 Linked list or array?

| Operation | Python list (dynamic array) | Singly linked list | Doubly linked list |
| --- | --- | --- | --- |
| Access item i | O(1) | O(i) | O(i) |
| Insert or remove at the front | O(n) | O(1) | O(1) |
| Insert or remove at the back | O(1) amortized | O(1) insert with tail pointer; O(n) remove | O(1) |
| Insert or remove next to a node you hold | O(n) | O(1) after the node | O(1) before or after |
| Search for a value | O(n) | O(n) | O(n) |
| Extra memory per item | One reference | Node object plus one reference | Node object plus two references |

The table flatters linked lists. On real hardware, an array’s items sit together in memory, so the processor’s cache loads many of them at once. Linked nodes are scattered, so each step to the next node can be a slow trip to main memory. In Python the gap is wider still, because every node is a full object. Use a linked structure when you truly need O(1) insertion and removal in the middle at positions you already hold, which is exactly the LRU cache case in Chapter 5.

### 3.3 Doubly linked lists and sentinels

A doubly linked node also points to its predecessor, so you can remove a node in O(1) given only a reference to it. A sentinel (dummy) node that sits before the first real node and after the last removes almost every special case: the list is never truly empty, so there is always a node before and after any node you insert or remove.

```python
class DNode:
    __slots__ = ("value", "prev", "next")

    def __init__(self, value=None):
        self.value = value
        self.prev = self.next = None


class DoublyLinkedList:
    def __init__(self):
        self.sentinel = DNode()
        self.sentinel.prev = self.sentinel.next = self.sentinel   # empty ring
        self.size = 0

    def _insert_after(self, node, value):
        new = DNode(value)
        new.prev, new.next = node, node.next
        node.next.prev = new
        node.next = new
        self.size += 1
        return new

    def push_front(self, value):
        return self._insert_after(self.sentinel, value)

    def push_back(self, value):
        return self._insert_after(self.sentinel.prev, value)

    def unlink(self, node):              # O(1), no search needed
        node.prev.next = node.next
        node.next.prev = node.prev
        self.size -= 1
        return node.value

    def __iter__(self):
        node = self.sentinel.next
        while node is not self.sentinel:
            yield node.value
            node = node.next


d = DoublyLinkedList()
b = d.push_back("b")
d.push_back("c")
d.push_front("a")
assert list(d) == ["a", "b", "c"]
d.unlink(b)
assert list(d) == ["a", "c"] and d.size == 2
```

There is no `if head is None` anywhere in that class. Sentinels are worth remembering for any linked structure.

### 3.4 Classic techniques

The following functions work on bare chains of `Node` objects, the form interview questions use. Two helpers convert between Python lists and chains.

```python
def from_list(values):
    head = None
    for v in reversed(values):
        head = Node(v, head)
    return head


def to_list(head):
    out = []
    while head is not None:
        out.append(head.value)
        head = head.next
    return out


assert to_list(from_list([1, 2, 3])) == [1, 2, 3]
```

**Reversing a list in place.** Walk the list once, turning each `next` pointer around. Three variables are enough: the previous node, the current node and the next node, saved before the pointer is overwritten.

```python
def reverse(head):
    prev = None
    while head is not None:
        nxt = head.next      # save the rest of the list
        head.next = prev     # turn this pointer around
        prev, head = head, nxt
    return prev              # the old tail is the new head


assert to_list(reverse(from_list([1, 2, 3, 4]))) == [4, 3, 2, 1]
assert reverse(None) is None
```

**Fast and slow pointers.** Move one pointer two steps for every one step of the other. When the fast pointer reaches the end, the slow one is in the middle.

```python
def middle(head):
    slow = fast = head
    while fast is not None and fast.next is not None:
        slow = slow.next
        fast = fast.next.next
    return slow


assert middle(from_list([1, 2, 3, 4, 5])).value == 3
assert middle(from_list([1, 2, 3, 4])).value == 3     # second of the two middles
```

**Detecting a cycle.** If a chain loops back on itself, a naive walk never ends. In Floyd’s cycle-finding method, often called the tortoise and the hare, the fast pointer gains one node per step on the slow one, so if there is a loop it must eventually land on the slow pointer. It uses O(1) memory, unlike storing visited nodes in a set.

```python
def has_cycle(head):
    slow = fast = head
    while fast is not None and fast.next is not None:
        slow = slow.next
        fast = fast.next.next
        if slow is fast:
            return True
    return False


chain = from_list([1, 2, 3, 4])
assert not has_cycle(chain)
chain.next.next.next.next = chain.next        # 4 -> 2 makes a loop
assert has_cycle(chain)
```

**Merging two sorted lists with a dummy head.** A dummy node gives the result a fixed starting point, so the loop never has to ask whether the output is still empty.

```python
def merge_sorted(a, b):
    dummy = tail = Node(None)
    while a is not None and b is not None:
        if a.value <= b.value:
            tail.next, a = a, a.next
        else:
            tail.next, b = b, b.next
        tail = tail.next
    tail.next = a if a is not None else b    # attach whatever is left
    return dummy.next


merged = merge_sorted(from_list([1, 4, 7]), from_list([2, 3, 8, 9]))
assert to_list(merged) == [1, 2, 3, 4, 7, 8, 9]
```

**Removing the k-th node from the end in one pass.** Move a lead pointer k steps ahead, then move both pointers together; when the lead falls off the end, the trailing pointer is just before the node to remove.

```python
def remove_kth_from_end(head, k):
    dummy = Node(None, head)
    lead = trail = dummy
    for _ in range(k):
        lead = lead.next
        if lead is None:
            raise ValueError("k is larger than the list")
    while lead.next is not None:
        lead, trail = lead.next, trail.next
    trail.next = trail.next.next
    return dummy.next


assert to_list(remove_kth_from_end(from_list([1, 2, 3, 4, 5]), 2)) == [1, 2, 3, 5]
assert to_list(remove_kth_from_end(from_list([1]), 1)) == []
```

### 3.5 What Python provides

- **`collections.deque`** is implemented in CPython as a doubly linked list of fixed-size blocks, which gives O(1) operations at both ends while keeping some of an array’s cache friendliness. Indexing into the middle of a deque is O(n).
- **`collections.OrderedDict`** combines a hash table with a doubly linked list so that `move_to_end` and `popitem(last=False)` are O(1). Chapter 5 uses it for an LRU cache.

### 3.6 Common mistakes

- Losing the rest of the list by overwriting `node.next` before saving it.
- Forgetting to update the tail pointer when the last node is removed.
- Comparing nodes with `==` when you mean identity. Use `is` for “the same node”.
- Writing a recursive walk over a long list. Python’s default recursion limit is about 1,000 frames, so recursion over a 100,000-node list fails.

### Chapter 3 exercises

1. *(Level 1)* Write `length(head)` for a bare chain, both iteratively and recursively. Which one fails on a list of 10,000 nodes, and why?
2. *(Level 1)* Write `delete_duplicates(head)` for a sorted chain, so that each value appears once.
3. *(Level 2)* Decide whether a chain’s values form a palindrome in O(n) time and O(1) extra space. Hint: find the middle, reverse the second half, compare.
4. *(Level 2)* Given two chains that may merge into a shared tail, return the first shared node, or `None`, in O(m + n) time and O(1) space.
5. *(Level 2)* Return the node where a cycle begins, or `None`. Hint: after the fast and slow pointers meet, restart one of them at the head and move both one step at a time.
6. *(Level 3)* Add an `insert_sorted(value)` method to `DoublyLinkedList` that keeps the list in ascending order, and explain why it cannot be faster than O(n) in the worst case.

## Chapter 4: Stacks and queues

A stack returns items in last-in, first-out (LIFO) order and a queue in first-in, first-out (FIFO) order; both do every operation in O(1). They are defined by what they allow rather than how they are stored, which makes them abstract data types, and choosing the right one often turns a hard problem into a simple loop.

### 4.1 Abstract data types

An abstract data type (ADT) is a set of operations with promised behaviour and costs, independent of the implementation. A stack promises `push`, `pop` and `peek` in O(1). You can build it on a Python list, a linked list or anything else that keeps the promise. Thinking in ADTs lets you design an algorithm first (“I need a queue here”) and choose the implementation second.

### 4.2 Stacks

A stack is like a pile of plates: you add to the top and take from the top. A Python list is already a good stack, because `append` and `pop` work at the end in O(1). A thin wrapper makes the intent explicit and gives clear errors.

```python
class Stack:
    def __init__(self):
        self._items = []

    def push(self, x):
        self._items.append(x)

    def pop(self):
        if not self._items:
            raise IndexError("pop from empty stack")
        return self._items.pop()

    def peek(self):
        if not self._items:
            raise IndexError("peek at empty stack")
        return self._items[-1]

    def __len__(self):
        return len(self._items)


s = Stack()
for x in (1, 2, 3):
    s.push(x)
assert s.pop() == 3 and s.peek() == 2 and len(s) == 2
```

Stacks appear wherever the most recent unfinished thing must be dealt with first: the call stack that tracks active function calls, undo histories, backtracking searches, and parsers.

**Worked example: balanced brackets.** Every closing bracket must match the most recent unmatched opening bracket, which is exactly what the top of a stack holds.

```python
def is_balanced(text):
    pairs = {")": "(", "]": "[", "}": "{"}
    stack = []
    for ch in text:
        if ch in "([{":
            stack.append(ch)
        elif ch in pairs:
            if not stack or stack.pop() != pairs[ch]:
                return False
    return not stack            # anything left open is unbalanced


assert is_balanced("f(a[i]) + {x: (y)}")
assert not is_balanced("(]")
assert not is_balanced("((")
```

**Worked example: evaluating postfix expressions.** In postfix (reverse Polish) notation the operator follows its operands, so `3 4 + 2 *` means (3 + 4) × 2. Push numbers; when an operator arrives, pop two operands, apply it, and push the result. Compilers and calculators use the same idea.

```python
import operator

OPS = {"+": operator.add, "-": operator.sub, "*": operator.mul, "/": operator.truediv}

def eval_postfix(expr):
    stack = []
    for token in expr.split():
        if token in OPS:
            right = stack.pop()          # order matters for - and /
            left = stack.pop()
            stack.append(OPS[token](left, right))
        else:
            stack.append(float(token))
    if len(stack) != 1:
        raise ValueError("malformed expression")
    return stack[0]


assert eval_postfix("3 4 + 2 *") == 14
assert eval_postfix("10 2 8 * + 3 -") == 23
```

### 4.3 Monotonic stacks

A monotonic stack keeps its items in increasing or decreasing order by popping anything that would break the order before pushing. It answers “what is the next larger item to the right of each position?” in O(n) total, because every index is pushed once and popped at most once.

```python
def next_greater(nums):
    """For each item, the next item to its right that is larger, or -1."""
    result = [-1] * len(nums)
    stack = []                       # indices whose answer is still unknown
    for i, x in enumerate(nums):
        while stack and nums[stack[-1]] < x:
            result[stack.pop()] = x  # x is the answer for that index
        stack.append(i)
    return result


assert next_greater([2, 1, 2, 4, 3]) == [4, 2, 4, -1, -1]
```

The same pattern answers “how many days until a warmer temperature?”, “what is the largest rectangle in a histogram?” and many stock-span questions.

### 4.4 Queues

A queue is a line at a shop: join at the back, leave from the front. A Python list makes a poor queue, because `pop(0)` shifts every remaining item and costs O(n). Use `collections.deque`, which supports O(1) `append`, `appendleft`, `pop` and `popleft`.

```python
from collections import deque

q = deque()
q.append("first")
q.append("second")
q.append("third")
assert q.popleft() == "first"
assert list(q) == ["second", "third"]
```

Queues model anything served in arrival order: print jobs, network packets, tasks for worker threads, and the frontier of a breadth-first search (Chapter 11).

**A queue on a fixed array: the ring buffer.** When the maximum size is known, a circular array is compact and fast. Two numbers track the front index and the count; indices wrap around with the modulo operator. Ring buffers are common in device drivers, audio processing and logging, where memory must not grow.

```python
class RingQueue:
    def __init__(self, capacity):
        self._buf = [None] * capacity
        self._front = 0
        self._count = 0

    def enqueue(self, x):
        if self._count == len(self._buf):
            raise OverflowError("queue is full")
        back = (self._front + self._count) % len(self._buf)
        self._buf[back] = x
        self._count += 1

    def dequeue(self):
        if self._count == 0:
            raise IndexError("queue is empty")
        x = self._buf[self._front]
        self._buf[self._front] = None          # drop the reference
        self._front = (self._front + 1) % len(self._buf)
        self._count -= 1
        return x

    def __len__(self):
        return self._count


rq = RingQueue(3)
for x in "abc":
    rq.enqueue(x)
assert rq.dequeue() == "a"
rq.enqueue("d")                       # wraps around to slot 0
assert [rq.dequeue() for _ in range(3)] == ["b", "c", "d"]
```

If you want a bounded buffer that silently drops the oldest item instead of refusing new ones, `deque(maxlen=n)` already does that.

### 4.5 A queue from two stacks

A classic puzzle that teaches amortized analysis: build a FIFO queue from two LIFO stacks. Push onto an inbox stack. To dequeue, pop from an outbox stack; if the outbox is empty, first pour the whole inbox into it, which reverses the order.

```python
class TwoStackQueue:
    def __init__(self):
        self._inbox, self._outbox = [], []

    def enqueue(self, x):
        self._inbox.append(x)

    def dequeue(self):
        if not self._outbox:
            while self._inbox:
                self._outbox.append(self._inbox.pop())
        if not self._outbox:
            raise IndexError("queue is empty")
        return self._outbox.pop()


tq = TwoStackQueue()
for x in range(3):
    tq.enqueue(x)
assert tq.dequeue() == 0
tq.enqueue(3)
assert [tq.dequeue() for _ in range(3)] == [1, 2, 3]
```

A single dequeue can cost O(n) when it pours, but each item is moved from inbox to outbox at most once in its life. So any sequence of n operations costs O(n) in total, and each operation is O(1) amortized.

### 4.6 Deques and the sliding window maximum

A deque (double-ended queue) allows O(1) work at both ends. Its best-known algorithmic use is the monotonic deque, which reports the maximum of every window of size k in O(n) total. The deque holds indices whose values are in decreasing order; the front is always the current maximum. New items evict smaller ones from the back, and indices that slide out of the window are dropped from the front.

```python
from collections import deque

def window_maxima(nums, k):
    dq, out = deque(), []
    for i, x in enumerate(nums):
        while dq and nums[dq[-1]] <= x:
            dq.pop()                 # smaller items can never be a maximum again
        dq.append(i)
        if dq[0] <= i - k:
            dq.popleft()             # the front has left the window
        if i >= k - 1:
            out.append(nums[dq[0]])
    return out


assert window_maxima([1, 3, -1, -3, 5, 3, 6, 7], 3) == [3, 3, 5, 5, 6, 7]
```

### 4.7 What Python provides

| Need | Use | Notes |
| --- | --- | --- |
| Stack | `list` with `append` and `pop` | O(1) amortized |
| Queue or deque | `collections.deque` | O(1) at both ends; O(n) indexing in the middle |
| Bounded buffer | `deque(maxlen=n)` | Oldest items fall off automatically |
| Queue shared between threads | `queue.Queue`, `queue.LifoQueue` | Locking built in; blocks when empty or full |
| Queue between coroutines | `asyncio.Queue` | For async code |
| Priority queue | `heapq`, `queue.PriorityQueue` | Smallest item first; see Chapter 8 |

### 4.8 Common mistakes

- Using `list.pop(0)` as a queue. It is O(n) per call.
- Popping from an empty stack or queue. Check first, or catch the `IndexError`.
- Popping the operands of a non-commutative operator in the wrong order.
- Forgetting that the bracket check must also fail when openings are left over at the end.

### Chapter 4 exercises

1. *(Level 1)* Use a stack to reverse a string. Then explain why `s[::-1]` is the better choice in Python.
2. *(Level 1)* Design a `MinStack` with `push`, `pop` and `get_min`, all in O(1). Hint: store a second stack of running minimums.
3. *(Level 2)* Given daily temperatures, return for each day how many days you would wait for a warmer one (0 if never). Aim for O(n).
4. *(Level 2)* Simplify a Unix-style path such as `"/a/./b/../../c/"` to `"/c"` using a stack.
5. *(Level 2)* Implement a stack using only one `deque`, where `push` is O(n) and `pop` is O(1), by rotating after each push.
6. *(Level 3)* Find the area of the largest rectangle in a histogram (a list of bar heights) in O(n) using a monotonic stack.

## Chapter 5: Hash tables

A hash table stores key-value pairs so that insert, lookup and delete take O(1) time on average, by turning each key into an array index. Python’s `dict` and `set` are hash tables, and reaching for one is the most common way to turn an O(n²) solution into an O(n) one.

### 5.1 The idea

An array gives O(1) access by integer position. A hash table extends that to any key. A hash function turns the key into an integer, and the integer modulo the table size picks a slot, called a bucket. To look a key up, hash it again and go straight to its bucket.

Two different keys can land in the same bucket. This is a collision, and it is unavoidable: there are far more possible keys than buckets. A hash table is therefore defined by three choices: the hash function, the way it resolves collisions, and when it grows.

### 5.2 Hash functions and hashability

A good hash function is fast, deterministic for the life of the program, and spreads similar keys across different buckets. Python’s built-in `hash` does this for the built-in types.

The contract that makes a key usable is simple: **if two objects are equal, they must have the same hash**, and the hash must not change while the object is in a table. That is why mutable built-ins such as `list` and `dict` are unhashable, while `tuple`, `str`, `int` and `frozenset` are hashable. If you define `__eq__` on your own class, define `__hash__` from the same fields, or use a frozen dataclass, which does it for you.

```python
from dataclasses import dataclass

@dataclass(frozen=True)
class Point:
    x: int
    y: int


visited = {Point(0, 0), Point(1, 2)}
assert Point(1, 2) in visited                     # equal objects, equal hashes
assert hash(Point(3, 4)) == hash(Point(3, 4))

try:
    {[1, 2]: "a list as a key"}
except TypeError:
    pass                                           # lists are unhashable
else:
    raise AssertionError("expected TypeError")
```

For security, Python randomises the hashes of strings and bytes each time the interpreter starts (you can fix the seed with the `PYTHONHASHSEED` environment variable). Without that, an attacker who knew the hash function could send a web server thousands of keys that all collide, turning every lookup into a slow linear scan. This attack is called hash flooding, and PEP 456 describes Python’s defence.

### 5.3 Separate chaining

The simplest way to handle collisions is to make each bucket a small list of (key, value) pairs. Lookups hash to a bucket and scan its short list.

```python
class ChainedHashMap:
    def __init__(self, capacity=8, max_load=0.75):
        self._buckets = [[] for _ in range(capacity)]
        self._size = 0
        self._max_load = max_load

    def _bucket(self, key):
        return self._buckets[hash(key) % len(self._buckets)]

    def __setitem__(self, key, value):
        bucket = self._bucket(key)
        for i, (k, _) in enumerate(bucket):
            if k == key:
                bucket[i] = (key, value)        # replace an existing key
                return
        bucket.append((key, value))
        self._size += 1
        if self._size / len(self._buckets) > self._max_load:
            self._resize(2 * len(self._buckets))

    def __getitem__(self, key):
        for k, v in self._bucket(key):
            if k == key:
                return v
        raise KeyError(key)

    def __delitem__(self, key):
        bucket = self._bucket(key)
        for i, (k, _) in enumerate(bucket):
            if k == key:
                del bucket[i]
                self._size -= 1
                return
        raise KeyError(key)

    def __contains__(self, key):
        try:
            self[key]
            return True
        except KeyError:
            return False

    def __len__(self):
        return self._size

    def _resize(self, new_capacity):
        old = self._buckets
        self._buckets = [[] for _ in range(new_capacity)]
        for bucket in old:
            for k, v in bucket:
                self._bucket(k).append((k, v))   # every key moves to a new slot


m = ChainedHashMap()
for i in range(100):
    m[f"key{i}"] = i
m["key5"] = 500
del m["key7"]
assert m["key5"] == 500 and "key7" not in m and len(m) == 99
assert len(m._buckets) >= 100 / 0.75            # it grew as items arrived
```

### 5.4 Open addressing

The alternative stores every entry directly in the array. On a collision it probes other slots in a fixed sequence until it finds the key or an empty slot. Linear probing tries the next slot, then the next; other schemes jump in less regular patterns to avoid clusters of filled slots. Deletion needs care: you cannot simply empty a slot, because that would break the probe chain for keys stored beyond it, so deleted slots are marked with a special “tombstone” value.

CPython’s `dict` uses open addressing with a pseudo-random probe sequence driven by the hash’s bits. Since Python 3.6 it also keeps a separate compact array of entries in insertion order, with the hash table holding small indices into it. That design saves memory and is why dictionaries remember insertion order, which the language has guaranteed since Python 3.7.

### 5.5 Load factor, resizing and cost

The load factor is the number of entries divided by the number of buckets. As it rises, chains get longer or probe sequences get longer, so tables resize before they get too full. CPython’s dict grows when it is about two-thirds full. Resizing rehashes every key, an O(n) step, but by the same doubling argument as Chapter 2 it is O(1) amortized per insertion.

With a good hash function and a bounded load factor, the expected cost of each operation is O(1). The worst case is O(n), when many keys collide, which is why the average-case guarantee depends on the hash function behaving well.

| Operation | `dict` / `set` average | Worst case |
| --- | --- | --- |
| Insert, lookup, delete, `in` | O(1) | O(n) |
| Iterate over all items | O(n) | O(n) |
| Copy | O(n) | O(n) |
| Set union of a and b | O(len(a) + len(b)) | O(len(a) · len(b)) |
| Set intersection of a and b | O(min(len(a), len(b))) | O(len(a) · len(b)) |

### 5.6 Patterns that use hash tables

**Counting.** `collections.Counter` is a dict subclass for tallies.

```python
from collections import Counter

def are_anagrams(a, b):
    return Counter(a) == Counter(b)          # O(len(a) + len(b))


assert are_anagrams("listen", "silent")
assert not are_anagrams("apple", "paper")
assert Counter("mississippi").most_common(2) == [("i", 4), ("s", 4)]
```

**Grouping.** `collections.defaultdict` creates a missing value on first access.

```python
from collections import defaultdict

def group_anagrams(words):
    groups = defaultdict(list)
    for w in words:
        groups["".join(sorted(w))].append(w)   # sorted letters as the key
    return list(groups.values())


assert group_anagrams(["eat", "tea", "tan", "ate", "nat", "bat"]) == [
    ["eat", "tea", "ate"], ["tan", "nat"], ["bat"]]
```

**Remembering what you have seen: two-sum.** Given an unsorted list and a target, find two positions whose values add up to the target. For each number, the partner you need is `target - x`; a dictionary from value to index answers “have I seen it?” in O(1).

```python
def two_sum(nums, target):
    index_of = {}
    for i, x in enumerate(nums):
        if target - x in index_of:
            return index_of[target - x], i
        index_of[x] = i
    return None


assert two_sum([2, 7, 11, 15], 9) == (0, 1)
assert two_sum([3, 3], 6) == (0, 1)
assert two_sum([1, 2], 7) is None
```

**Prefix sums plus a hash table.** Count the contiguous subarrays that sum to k, even with negative numbers. A subarray a\[i:j\] sums to k exactly when prefix\[j\] − prefix\[i\] = k, so as you scan, count how many earlier prefixes equal the current prefix minus k.

```python
def count_subarrays_with_sum(nums, k):
    seen = Counter({0: 1})       # the empty prefix
    prefix = count = 0
    for x in nums:
        prefix += x
        count += seen[prefix - k]
        seen[prefix] += 1
    return count


assert count_subarrays_with_sum([1, 1, 1], 2) == 2
assert count_subarrays_with_sum([3, 4, -7, 3, 1, 3, 1, -4], 7) == 3
```

### 5.7 Worked example: an LRU cache

A least-recently-used (LRU) cache holds at most `capacity` items and, when full, evicts the item that was used longest ago. Both `get` and `put` should be O(1). A hash table finds items in O(1); a doubly linked list keeps them in order of use and moves or removes any item in O(1). `OrderedDict` combines both, as Chapter 3 noted.

```python
from collections import OrderedDict

class LRUCache:
    def __init__(self, capacity):
        self.capacity = capacity
        self._data = OrderedDict()

    def get(self, key, default=None):
        if key not in self._data:
            return default
        self._data.move_to_end(key)          # now the most recently used
        return self._data[key]

    def put(self, key, value):
        self._data[key] = value
        self._data.move_to_end(key)
        if len(self._data) > self.capacity:
            self._data.popitem(last=False)   # evict the least recently used


cache = LRUCache(2)
cache.put("a", 1)
cache.put("b", 2)
cache.get("a")              # "a" is now fresher than "b"
cache.put("c", 3)           # evicts "b"
assert cache.get("b") is None and cache.get("a") == 1 and cache.get("c") == 3
```

For caching a function’s results, the standard library already provides `functools.lru_cache` and `functools.cache`; Chapter 14 uses them for dynamic programming.

### 5.8 Sets

A `set` is a hash table with keys and no values. Besides fast membership tests it offers union `|`, intersection `&`, difference `-` and symmetric difference `^`. Use `frozenset` when you need a hashable set, for example as a dictionary key.

```python
morning = {"ana", "ben", "cy"}
evening = {"ben", "dee"}
assert morning & evening == {"ben"}
assert morning - evening == {"ana", "cy"}
assert len(morning | evening) == 4
```

### 5.9 Common mistakes

- Using a mutable object as a key, or mutating an object after using it as a key.
- Defining `__eq__` without a matching `__hash__`. Python then sets `__hash__` to `None`, making instances unhashable.
- Relying on the iteration order of a `set`. Sets have no defined order; dictionaries keep insertion order.
- Assuming O(1) is guaranteed. It is an average; pathological inputs can be slower.
- Using floating-point keys that should be equal but differ in the last bit, such as `0.1 + 0.2` and `0.3`.

### Chapter 5 exercises

1. *(Level 1)* Return the first character in a string that does not repeat, or `None`, in O(n).
2. *(Level 1)* Given two lists, return their intersection with duplicates counted, so `[1, 2, 2, 3]` and `[2, 2, 2]` give `[2, 2]`.
3. *(Level 2)* Find the length of the longest run of consecutive integers in an unsorted list, such as 4 for `[100, 4, 200, 1, 3, 2]`, in O(n).
4. *(Level 2)* Decide whether two strings are isomorphic: whether the characters of one can be replaced to get the other, with a consistent one-to-one mapping (“egg” and “add” are; “foo” and “bar” are not).
5. *(Level 2)* Implement `OpenAddressingMap` with linear probing and tombstones, supporting set, get and delete.
6. *(Level 3)* Explain why the expected length of a chain is the load factor under the assumption that keys hash uniformly and independently, and what this implies for the expected cost of an unsuccessful lookup.

## Chapter 6: Recursion

A recursive function solves a problem by solving smaller copies of the same problem, and it needs only two things: a base case that is answered directly and a recursive case that makes progress toward it. Recursion is the natural way to work with trees, nested data and search problems, and it is the foundation for divide and conquer (Chapter 10) and dynamic programming (Chapter 14).

### 6.1 Base case and recursive case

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

### 6.2 The call stack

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

### 6.3 Analysing recursive functions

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

### 6.4 Backtracking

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

### 6.5 Recursion and the standard library

`itertools` already produces the classic combinatorial objects lazily, in compiled code. Use these in real programs, and write your own only when you need pruning or extra constraints.

```python
from itertools import combinations, permutations as iter_perms, product

assert list(combinations("abc", 2)) == [("a", "b"), ("a", "c"), ("b", "c")]
assert len(list(iter_perms(range(4)))) == 24
assert len(list(product([0, 1], repeat=3))) == 8
```

### 6.6 Replacing recursion with an explicit stack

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

### 6.7 Common mistakes

- A missing or unreachable base case, which recurses until `RecursionError`.
- A recursive case that does not shrink the problem, such as calling `f(n)` from `f(n)`.
- Mutating a shared list during backtracking and appending it to the results without copying, so every result ends up identical.
- Ignoring overlapping subproblems. If the recursion tree repeats work, memoize.
- Deep recursion over input whose size you do not control.

### Chapter 6 exercises

1. *(Level 1)* Write a recursive `power(x, n)` that computes xⁿ with O(log n) multiplications. Hint: xⁿ = (x^(n/2))² when n is even.
2. *(Level 1)* Write a recursive function that reverses a string, and state its time and space cost. Why is it a poor choice in Python compared with slicing?
3. *(Level 2)* Generate all valid strings of n pairs of parentheses, such as `["(())", "()()"]` for n = 2, using backtracking with pruning.
4. *(Level 2)* Given a list of distinct positive integers and a target, return every combination (each number used at most once) that sums to the target.
5. *(Level 2)* Solve the Tower of Hanoi for n discs, returning the list of moves, and prove that it needs exactly 2ⁿ − 1 moves.
6. *(Level 3)* Write a backtracking Sudoku solver for a 9 × 9 grid stored as a list of lists with 0 for empty cells. Choose the empty cell with the fewest legal digits first, and explain why that ordering speeds up the search.

## Chapter 7: Trees and binary search trees

A tree organises items in a hierarchy, and a binary search tree (BST) keeps them ordered so that search, insert and delete take time proportional to the tree’s height. When the tree stays balanced that height is O(log n); when it does not, it degrades to a linked list, which is why Chapter 8 introduces balanced trees.

### 7.1 Vocabulary

A tree is a set of nodes connected by edges, with one node chosen as the root and no cycles. Every node except the root has exactly one parent. Nodes with no children are leaves.

- **Depth** of a node: the number of edges from the root to it. The root has depth 0.
- **Height** of a tree: the largest depth of any node. A single node has height 0; by convention the empty tree has height −1.
- **Binary tree:** every node has at most two children, called left and right.
- **Complete binary tree:** every level is full except possibly the last, which fills from the left. Heaps (Chapter 8) are complete.
- **Balanced:** the height is O(log n). A binary tree of height h holds at most 2^(h+1) − 1 nodes, so n nodes need height at least about log₂ n.

The example tree used in this chapter:

```text
          8
        /   \
       3     10
      / \      \
     1   6      14
        / \    /
       4   7  13
```

It is a binary search tree: everything in a node’s left subtree is smaller than the node and everything in its right subtree is larger.

### 7.2 Representing a binary tree

```python
class TreeNode:
    __slots__ = ("val", "left", "right")

    def __init__(self, val, left=None, right=None):
        self.val, self.left, self.right = val, left, right


def example_tree():
    return TreeNode(8,
                    TreeNode(3, TreeNode(1), TreeNode(6, TreeNode(4), TreeNode(7))),
                    TreeNode(10, None, TreeNode(14, TreeNode(13))))


root = example_tree()
assert root.left.right.val == 6
```

### 7.3 Traversals

A traversal visits every node once, so it costs O(n). The three depth-first orders differ only in when the node itself is visited relative to its subtrees.

| Order | Visit sequence | Typical use |
| --- | --- | --- |
| Preorder | node, left, right | Copying or serialising a tree |
| Inorder | left, node, right | Reading a BST in sorted order |
| Postorder | left, right, node | Deleting a tree; computing sizes and heights bottom-up |
| Level order | one level at a time, top down | Shortest distance from the root; printing by level |

```python
from collections import deque

def preorder(node):
    if node:
        yield node.val
        yield from preorder(node.left)
        yield from preorder(node.right)


def inorder(node):
    if node:
        yield from inorder(node.left)
        yield node.val
        yield from inorder(node.right)


def postorder(node):
    if node:
        yield from postorder(node.left)
        yield from postorder(node.right)
        yield node.val


def level_order(root):
    """Breadth-first: a queue holds the next nodes to visit."""
    levels, queue = [], deque([root] if root else [])
    while queue:
        level = []
        for _ in range(len(queue)):       # exactly the nodes on this level
            node = queue.popleft()
            level.append(node.val)
            if node.left:
                queue.append(node.left)
            if node.right:
                queue.append(node.right)
        levels.append(level)
    return levels


assert list(preorder(root)) == [8, 3, 1, 6, 4, 7, 10, 14, 13]
assert list(inorder(root)) == [1, 3, 4, 6, 7, 8, 10, 13, 14]     # sorted
assert list(postorder(root)) == [1, 4, 7, 6, 3, 13, 14, 10, 8]
assert level_order(root) == [[8], [3, 10], [1, 6, 14], [4, 7, 13]]
```

The recursive versions use O(h) stack space, where h is the height. For trees that may be very deep, the iterative inorder traversal with an explicit stack avoids the recursion limit:

```python
def inorder_iterative(root):
    out, stack, node = [], [], root
    while stack or node:
        while node:                 # go as far left as possible
            stack.append(node)
            node = node.left
        node = stack.pop()
        out.append(node.val)
        node = node.right           # then the right subtree
    return out


assert inorder_iterative(root) == list(inorder(root))
```

### 7.4 Thinking recursively about trees

Most tree questions are answered by a postorder recursion: ask each subtree for its answer, then combine. Each function below visits every node once, so each is O(n).

```python
def height(node):
    if node is None:
        return -1
    return 1 + max(height(node.left), height(node.right))


def count_nodes(node):
    return 0 if node is None else 1 + count_nodes(node.left) + count_nodes(node.right)


def is_height_balanced(node):
    """True if every node's subtrees differ in height by at most 1."""
    def check(n):                    # returns height, or None if unbalanced
        if n is None:
            return -1
        hl, hr = check(n.left), check(n.right)
        if hl is None or hr is None or abs(hl - hr) > 1:
            return None
        return 1 + max(hl, hr)
    return check(node) is not None


assert height(root) == 3 and count_nodes(root) == 9
assert not is_height_balanced(root)          # node 10 has no left child, height-1 right
```

Note how `is_height_balanced` returns two facts from each call (the height, and whether the subtree is balanced) to avoid recomputing heights. Computing `height` separately at every node would cost O(n²) on a degenerate tree.

### 7.5 Binary search trees

The BST property (smaller keys left, larger keys right, at every node) means a search can discard a whole subtree at each step, just as binary search discards half an array.

```python
class BST:
    def __init__(self, keys=()):
        self.root = None
        self.size = 0
        for k in keys:
            self.insert(k)

    def __contains__(self, key):              # O(h)
        node = self.root
        while node:
            if key == node.val:
                return True
            node = node.left if key < node.val else node.right
        return False

    def insert(self, key):                    # O(h); ignores duplicates
        if self.root is None:
            self.root = TreeNode(key)
            self.size = 1
            return
        node = self.root
        while True:
            if key == node.val:
                return
            side = "left" if key < node.val else "right"
            child = getattr(node, side)
            if child is None:
                setattr(node, side, TreeNode(key))
                self.size += 1
                return
            node = child

    def delete(self, key):                    # O(h)
        self.root, removed = self._delete(self.root, key)
        if removed:
            self.size -= 1

    def _delete(self, node, key):
        if node is None:
            return None, False
        if key < node.val:
            node.left, removed = self._delete(node.left, key)
            return node, removed
        if key > node.val:
            node.right, removed = self._delete(node.right, key)
            return node, removed
        # Found it. Cases 1 and 2: zero or one child, splice it out.
        if node.left is None:
            return node.right, True
        if node.right is None:
            return node.left, True
        # Case 3: two children. Copy in the successor (smallest key on the
        # right), then delete the successor from the right subtree.
        succ = node.right
        while succ.left:
            succ = succ.left
        node.val = succ.val
        node.right, _ = self._delete(node.right, succ.val)
        return node, True

    def __iter__(self):
        return inorder(self.root)


t = BST([8, 3, 10, 1, 6, 14, 4, 7, 13])
assert list(t) == [1, 3, 4, 6, 7, 8, 10, 13, 14]
assert 7 in t and 5 not in t
t.delete(3)            # two children: replaced by its successor, 4
t.delete(14)           # one child
t.delete(1)            # a leaf
assert list(t) == [4, 6, 7, 8, 10, 13] and t.size == 6
assert t.root.left.val == 4
```

Deletion is the subtle operation. Removing a leaf is trivial, and a node with one child is replaced by that child. A node with two children is replaced by its inorder successor, the smallest key in its right subtree, which is larger than everything on the left and smaller than everything else on the right. The successor has no left child, so removing it falls into one of the easy cases.

**Validating a BST.** A common mistake is to check only that each node is larger than its left child and smaller than its right child. That misses a key deep in a left subtree that is larger than an ancestor. The correct check passes down the allowed range:

```python
def is_bst(node, low=float("-inf"), high=float("inf")):
    if node is None:
        return True
    if not low < node.val < high:
        return False
    return is_bst(node.left, low, node.val) and is_bst(node.right, node.val, high)


assert is_bst(example_tree())
sneaky = TreeNode(5, TreeNode(3, None, TreeNode(7)), TreeNode(8))  # 7 is left of 5
assert not is_bst(sneaky)
```

**Lowest common ancestor in a BST.** The lowest common ancestor of two keys is the first node on the search path where they split into different subtrees.

```python
def lca_bst(node, a, b):
    while node:
        if a < node.val and b < node.val:
            node = node.left
        elif a > node.val and b > node.val:
            node = node.right
        else:
            return node.val
    return None


assert lca_bst(example_tree(), 4, 7) == 6
assert lca_bst(example_tree(), 1, 13) == 8
```

### 7.6 Height decides everything

Every BST operation costs O(h). If keys arrive in random order, the expected height is O(log n). If they arrive sorted, each new key becomes the right child of the last, and the tree is a linked list of height n − 1.

```python
import random

def height_iterative(root):
    """Height via level-order traversal: no recursion, so no depth limit."""
    return len(level_order(root)) - 1


random.seed(42)
keys = list(range(1000))
shuffled = keys[:]
random.shuffle(shuffled)

assert height_iterative(BST(keys).root) == 999     # sorted input: a vine
assert height_iterative(BST(shuffled).root) < 30   # random input: a few times log2(n)
```

The recursive `height` from Section 7.4 would raise `RecursionError` on the 1,000-level vine, which is the recursion-depth warning of Chapter 6 in action.

Real data is often sorted or nearly sorted, such as timestamps and IDs, so a plain BST is a risky choice. Self-balancing trees fix this by restructuring as they go; Chapter 8 explains how.

### 7.7 What Python provides

Python’s standard library has no tree map. The usual substitutes are:

- **A sorted list with `bisect`** (Chapter 9): O(log n) search but O(n) insert. Fine for data that changes rarely.
- **`heapq`** when you only need the smallest item (Chapter 8).
- **The third-party `sortedcontainers` package**, whose `SortedList` and `SortedDict` give fast ordered operations and are widely used in production.

### 7.8 Common mistakes

- Validating a BST by comparing only parents and children.
- Forgetting the empty-tree case, which every recursive tree function must handle first.
- Recomputing heights or sizes at every node, which turns O(n) into O(n²).
- Recursing on a tree whose height may be large; use an explicit stack instead.

### Chapter 7 exercises

1. *(Level 1)* Write `mirror(node)` that swaps every node’s left and right children.
2. *(Level 1)* Return the k-th smallest key in a BST using an inorder traversal that stops early.
3. *(Level 2)* Return the diameter of a binary tree: the number of edges on the longest path between any two nodes. Do it in O(n).
4. *(Level 2)* Build a height-balanced BST from a sorted list in O(n).
5. *(Level 2)* Serialise a binary tree to a list using preorder with `None` markers, and write the matching deserialiser.
6. *(Level 3)* Find the lowest common ancestor of two nodes in a general binary tree (not a BST) in O(n), and explain why the BST shortcut does not apply.

## Chapter 8: Heaps, priority queues, tries and balanced trees

Three specialised trees solve problems that lists, hash tables and plain BSTs handle badly: a binary heap always hands you the smallest item in O(log n), a trie finds every word with a given prefix in time proportional to the prefix, and a self-balancing search tree keeps every ordered operation at O(log n) whatever order the keys arrive in.

### 8.1 Priority queues

A priority queue is an abstract data type that supports inserting an item with a priority and removing the item with the smallest (or largest) priority. Schedulers, event simulations, Dijkstra’s shortest-path algorithm (Chapter 12) and Huffman coding (Chapter 13) all need one.

A sorted list makes removal O(1) but insertion O(n). An unsorted list makes insertion O(1) but removal O(n). A binary heap makes both O(log n).

### 8.2 Binary heaps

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

### 8.3 Python’s heapq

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

### 8.4 Heap patterns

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

### 8.5 Tries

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

### 8.6 Self-balancing search trees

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

### 8.7 Choosing among the structures so far

| You need | Choose | Cost |
| --- | --- | --- |
| Fast lookup by key, no ordering | `dict` / `set` | O(1) average |
| Repeatedly take the smallest or largest | `heapq` | O(log n) push and pop, O(1) peek |
| Ordered keys with frequent inserts, range queries, predecessor and successor | Balanced tree, or `sortedcontainers` | O(log n) |
| Ordered data that rarely changes | Sorted list with `bisect` | O(log n) search, O(n) insert |
| Prefix queries over strings | Trie | O(length of prefix) plus output |

### 8.8 Common mistakes

- Expecting `heapq` to keep the whole list sorted. Only `heap[0]` is guaranteed to be the minimum.
- Pushing tuples whose second element is not comparable, such as `(priority, task_object)`; equal priorities then raise `TypeError`. Add a counter as a tie-breaker.
- Forgetting to negate values back when simulating a max-heap.
- Using a heap when you need to search or delete arbitrary items, which costs O(n) in a heap.

### Chapter 8 exercises

1. *(Level 1)* Return the k-th largest element of a list in O(n log k) using `heapq`.
2. *(Level 1)* Add a `delete(word)` method to `Trie` that removes a word and any nodes no longer needed.
3. *(Level 2)* Given n ropes with lengths, the cost of joining two ropes is the sum of their lengths. Find the minimum total cost to join all ropes into one.
4. *(Level 2)* Return the k most frequent words in a list, breaking ties alphabetically, in O(n log k).
5. *(Level 2)* Prove that a heap with n nodes has height ⌊log₂ n⌋.
6. *(Level 3)* Extend the AVL tree with `avl_delete` and test it by inserting and deleting random keys while checking after every operation that heights are correct and every node is balanced.

## Chapter 9: Sorting and searching

Comparison-based sorting cannot beat O(n log n) in the worst case, and merge sort, heapsort and Python’s built-in sort all reach that bound; once data is sorted, binary search finds any item in O(log n). This chapter builds the classic sorts so you understand their trade-offs, then shows why in real code you should almost always call `sorted` and `bisect`.

### 9.1 Properties of a sort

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

### 9.2 Simple quadratic sorts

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

### 9.3 Merge sort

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

### 9.4 Quicksort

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

### 9.5 Heapsort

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

### 9.6 The O(n log n) lower bound

Any comparison sort can be drawn as a decision tree: each internal node is a comparison, each branch an outcome, and each leaf a final ordering. To sort every possible input correctly, the tree needs at least one leaf for each of the n! orderings. A binary tree with n! leaves has height at least log₂(n!), and log₂(n!) is Θ(n log n) (exercise 1.7). The height is the worst-case number of comparisons, so no comparison sort can do better than Ω(n log n) in the worst case. Merge sort and heapsort are therefore optimal up to constant factors.

### 9.7 Sorting without comparisons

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

### 9.8 Python’s built-in sort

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

### 9.9 Binary search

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

### 9.10 Binary search on the answer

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

### 9.11 Summary of sorting algorithms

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

### 9.12 Common mistakes

- Writing your own sort in production Python. Use `sorted` with a `key`.
- Binary search loops that never end because `lo` or `hi` fails to move, usually from mixing inclusive and exclusive bounds.
- Binary searching data that is not sorted by the same key you search on.
- Calling `list.sort()` and using its return value, which is `None`.
- Assuming quicksort is always O(n log n); without a random or careful pivot, sorted input breaks it.

### Chapter 9 exercises

1. *(Level 1)* Sort a list of strings by length, then alphabetically for equal lengths, in one call to `sorted`.
2. *(Level 1)* Write `last_occurrence(a, target)` with binary search, returning −1 if the target is absent.
3. *(Level 2)* Write an in-place three-way partition that rearranges a list of 0s, 1s and 2s into sorted order in one pass (the Dutch national flag problem).
4. *(Level 2)* Search for a target in a sorted list that has been rotated at an unknown point, such as `[4, 5, 6, 7, 0, 1, 2]`, in O(log n).
5. *(Level 2)* Compute the integer square root of a non-negative integer n (the largest r with r² ≤ n) by binary search, and compare with `math.isqrt`.
6. *(Level 2)* Given intervals as (start, end) pairs, merge all overlapping intervals. Hint: sort first.
7. *(Level 3)* Find the k-th smallest item of an unsorted list in O(n) expected time using quickselect, and explain why its expected cost is linear while quicksort’s is O(n log n).

## Chapter 10: Divide and conquer

Divide and conquer splits a problem into independent subproblems of the same kind, solves them recursively, and combines their answers; when the split is even and the combining step is cheap, the result is usually O(n log n) or better. The master theorem gives the cost of most such algorithms in one line, and this chapter applies it to inversion counting, large-number multiplication and the closest pair of points.

### 10.1 The pattern

1. **Divide** the input into a subproblems, each a fraction 1/b of the size.
2. **Conquer** each subproblem recursively, stopping at a small base case.
3. **Combine** the sub-answers into the answer for the whole.

Merge sort (Chapter 9) is the model: divide into two halves, sort each, merge in O(n). Binary search is the degenerate case with one subproblem and no combining. The technique works when subproblems are independent. When they overlap, so that the same subproblem is solved many times, dynamic programming (Chapter 14) is the right tool.

### 10.2 The master theorem

Most divide-and-conquer algorithms have a running time of the form T(n) = a · T(n/b) + O(n^d), with a ≥ 1 subproblems of size n/b and O(n^d) work to divide and combine. Compare d with log\_b a, the exponent that measures how fast the number of subproblems grows:

```latex
T(n) = \begin{cases} O(n^d) & \text{if } d > \log_b a \\ O(n^d \log n) & \text{if } d = \log_b a \\ O(n^{\log_b a}) & \text{if } d < \log_b a \end{cases}
```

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

### 10.3 Counting inversions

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

### 10.4 The maximum subarray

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

### 10.5 Karatsuba multiplication

School multiplication of two n-digit numbers takes O(n²) digit operations. In 1962 Anatoly Karatsuba and Yuri Ofman published a method that needs only three half-size multiplications instead of four. Split x = x₁ · B + x₀ and y = y₁ · B + y₀, where B is a power of the base. Then

```latex
xy = z_2 B^2 + z_1 B + z_0, \quad z_2 = x_1 y_1, \quad z_0 = x_0 y_0, \quad z_1 = (x_1 + x_0)(y_1 + y_0) - z_2 - z_0
```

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

### 10.6 Closest pair of points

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

### 10.7 Common mistakes

- Slicing lists at every level (`a[:mid]`), which copies O(n) per level. It does not change the O(n log n) bound for merge sort, but passing index ranges is faster and uses less memory.
- Unbalanced splits. Dividing into sizes 1 and n − 1 gives T(n) = T(n − 1) + O(n) = O(n²), the quicksort worst case.
- Forgetting the crossing case, which is usually where the real work and the bugs are.
- Applying divide and conquer to problems with overlapping subproblems, which leads to exponential time without memoization.

### Chapter 10 exercises

1. *(Level 1)* Use the master theorem to solve T(n) = 4T(n/2) + O(n), T(n) = 4T(n/2) + O(n²) and T(n) = 4T(n/2) + O(n³).
2. *(Level 1)* Find the maximum of a list by divide and conquer and state its recurrence and cost. Is it better than a loop?
3. *(Level 2)* A list first strictly increases and then strictly decreases. Find its peak in O(log n).
4. *(Level 2)* Given two sorted lists of lengths m and n, find the median of their union in O(log(m + n)).
5. *(Level 2)* Count the “important reverse pairs” i < j with a\[i\] > 2 · a\[j\] in O(n log n) by adapting `sort_and_count`.
6. *(Level 3)* Prove the packing argument: inside a 2δ × δ rectangle straddling the dividing line, where points on each side are at least δ apart, there can be at most 8 points. Conclude that comparing each strip point with the next 7 suffices.

## Chapter 11: Graphs: representation and traversal

A graph is a set of vertices joined by edges, and it models anything made of connections: roads, networks, dependencies, social ties, game states. Store most graphs as adjacency lists, and two traversals, breadth-first search and depth-first search, each O(V + E), answer a remarkable number of questions on their own: reachability, shortest unweighted paths, components, cycles and dependency order.

### 11.1 Vocabulary

- A graph G = (V, E) has a set V of vertices (nodes) and a set E of edges. We write V and E for their counts too.
- **Undirected** edges go both ways (friendship); **directed** edges go one way (following someone, a task depending on another).
- **Weighted** edges carry a number such as distance or cost.
- The **degree** of a vertex is its number of edges; in a directed graph, in-degree and out-degree count incoming and outgoing edges.
- A **path** is a sequence of vertices joined by edges; a **cycle** is a path that returns to its start.
- An undirected graph is **connected** if every vertex can reach every other. Its maximal connected pieces are its **components**.
- A **DAG** is a directed acyclic graph, the shape of every dependency system.
- A graph is **sparse** when E is close to V, and **dense** when E is close to V². Most real graphs are sparse.
- A tree is a connected undirected graph with no cycles; it always has exactly V − 1 edges.

### 11.2 Representations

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

### 11.3 Breadth-first search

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

### 11.4 Depth-first search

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

### 11.5 Connected components and grids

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

### 11.6 Detecting cycles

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

### 11.7 Topological sort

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

### 11.8 Bipartite graphs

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

### 11.9 Choosing a traversal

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

### 11.10 Common mistakes

- Forgetting to mark vertices as seen, which loops forever on any cycle.
- Marking vertices when they are popped from the BFS queue instead of when they are pushed, which queues duplicates.
- Using BFS for shortest paths in a weighted graph.
- Checking only one start vertex in a graph that may be disconnected.
- Recursive DFS on a graph with long paths, which hits the recursion limit.

### Chapter 11 exercises

1. *(Level 1)* Convert an adjacency list into an adjacency matrix and back.
2. *(Level 1)* Return the number of edges in the shortest path between two cells of a grid maze, where `#` is a wall, moving in four directions.
3. *(Level 2)* In the word ladder puzzle, change one letter at a time to turn “cold” into “warm”, using only words from a given list. Find the shortest sequence with BFS.
4. *(Level 2)* Clone an undirected graph given as a dictionary, so that the copy shares no lists with the original.
5. *(Level 2)* Given course prerequisites as pairs, return a valid order to take all courses or report that it is impossible.
6. *(Level 3)* In a grid of oranges where 2 is rotten, 1 is fresh and 0 is empty, each minute every rotten orange rots its four neighbours. Return the minutes until no fresh orange remains, or −1 if some never rot. Use multi-source BFS.

## Chapter 12: Graph algorithms: shortest paths, spanning trees and union-find

When edges carry weights, use Dijkstra’s algorithm for shortest paths from one source if no weight is negative, Bellman–Ford if some are, and Floyd–Warshall for all pairs at once on small graphs. To connect every vertex at minimum total cost, use Kruskal’s or Prim’s minimum spanning tree algorithm. Union-find, the structure behind Kruskal’s, is worth knowing on its own.

### 12.1 Weighted graphs

An adjacency list for a weighted graph stores (neighbour, weight) pairs. The examples in this chapter use this small directed road network, with travel times in minutes:

```python
import heapq
from math import inf

roads = {
    "home":    [("cafe", 4), ("park", 1)],
    "park":    [("cafe", 2), ("library", 5)],
    "cafe":    [("library", 1), ("office", 7)],
    "library": [("office", 3)],
    "office":  [],
}
```

The length of a path is the sum of its weights, and a shortest path minimises that sum. BFS is not enough: it minimises the number of edges, and the direct road home → cafe (4 minutes) is slower than home → park → cafe (3 minutes).

### 12.2 Dijkstra’s algorithm

Edsger Dijkstra published this algorithm in 1959. It grows a set of vertices whose shortest distance is final, always finalising next the unfinished vertex with the smallest tentative distance. When it finalises a vertex u, it relaxes each edge u → v: if going through u gives v a shorter tentative distance, it records it. A min-heap of (distance, vertex) pairs picks the next vertex.

The version below uses lazy deletion: instead of decreasing a key inside the heap, which `heapq` cannot do, it pushes a new pair and skips stale pairs when they are popped.

```python
def dijkstra(g, source):
    dist = {u: inf for u in g}
    parent = {source: None}
    dist[source] = 0
    heap = [(0, source)]
    while heap:
        d, u = heapq.heappop(heap)
        if d > dist[u]:
            continue                       # stale entry: u was already finalised
        for v, w in g[u]:
            if d + w < dist[v]:            # relax the edge u -> v
                dist[v] = d + w
                parent[v] = u
                heapq.heappush(heap, (dist[v], v))
    return dist, parent


def path_to(parent, target):
    if target not in parent:
        return None
    path = []
    while target is not None:
        path.append(target)
        target = parent[target]
    return path[::-1]


dist, parent = dijkstra(roads, "home")
assert dist == {"home": 0, "park": 1, "cafe": 3, "library": 4, "office": 7}
assert path_to(parent, "office") == ["home", "park", "cafe", "library", "office"]
```

Each edge can push one heap entry, so the heap holds O(E) entries and each operation costs O(log E) = O(log V). The total is O((V + E) log V). (With a Fibonacci heap, introduced by Fredman and Tarjan in 1987, the bound improves to O(E + V log V), though binary heaps are usually faster in practice.)

**Why it needs non-negative weights.** The algorithm’s correctness rests on one claim: when the smallest tentative distance is popped, no later path can improve it, because every other path leaves through vertices that are already at least as far away and can only get longer. A negative edge breaks that claim.

The textbook form of the algorithm makes the claim explicit by keeping a set of finished vertices and never touching them again:

```python
def dijkstra_textbook(g, source):
    dist = {u: inf for u in g}
    dist[source] = 0
    done, heap = set(), [(0, source)]
    while heap:
        d, u = heapq.heappop(heap)
        if u in done:
            continue
        done.add(u)                        # u's distance is now final
        for v, w in g[u]:
            if v not in done and d + w < dist[v]:
                dist[v] = d + w
                heapq.heappush(heap, (dist[v], v))
    return dist


tricky = {"s": [("a", 1), ("b", 5)], "a": [], "b": [("a", -10)]}
assert dijkstra_textbook(tricky, "s")["a"] == 1    # wrong: s -> b -> a costs 5 - 10 = -5
```

The lazy version above keeps no finished set, so on this small graph it would process a a second time and happen to find −5. On larger graphs with negative edges that re-processing can take exponential time. Neither version is safe with negative weights; Section 12.4 gives the algorithm that is.

### 12.3 A\* search

When you want the path to one particular target, A\* (Hart, Nilsson and Raphael, 1968) speeds up Dijkstra’s algorithm by preferring vertices that look closer to the goal. It orders the heap by g(v) + h(v), where g is the distance found so far and h is a heuristic estimate of the remaining distance. If h never overestimates (it is admissible), A\* still returns a shortest path. With h = 0 it is exactly Dijkstra. On a grid with four-way moves, the Manhattan distance |Δrow| + |Δcol| is admissible.

```python
def astar_grid(grid, start, goal, use_heuristic=True):
    """Fewest steps through '.' cells from start to goal; '#' is a wall.
    Returns (steps, number of cells expanded)."""
    rows, cols = len(grid), len(grid[0])
    def h(p):
        return abs(p[0] - goal[0]) + abs(p[1] - goal[1]) if use_heuristic else 0
    g_cost = {start: 0}
    heap = [(h(start), 0, start)]
    expanded = 0
    while heap:
        f, g, (r, c) = heapq.heappop(heap)
        if g > g_cost[(r, c)]:
            continue
        expanded += 1
        if (r, c) == goal:
            return g, expanded
        for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != "#":
                ng = g + 1
                if ng < g_cost.get((nr, nc), inf):
                    g_cost[(nr, nc)] = ng
                    heapq.heappush(heap, (ng + h((nr, nc)), ng, (nr, nc)))
    return None, expanded


maze = ["..........",
        ".########.",
        "..........",
        ".........."]
assert astar_grid(maze, (2, 0), (2, 9)) == (9, 10)                       # A*
assert astar_grid(maze, (2, 0), (2, 9), use_heuristic=False) == (9, 27)  # Dijkstra
```

Both find the 9-step path, but A\* expands only the 10 cells on it, while Dijkstra’s algorithm expands 27 of the 32 open cells because it searches in every direction at once.

Route planners and game path-finding use A\* with geographic or geometric heuristics.

### 12.4 Bellman–Ford

The Bellman–Ford algorithm, from work by Richard Bellman (1958) and Lester Ford, handles negative weights. It relaxes every edge V − 1 times. A shortest path uses at most V − 1 edges, and after round k every shortest path of at most k edges has been found. If a V-th round still improves some distance, the graph contains a negative cycle reachable from the source, and shortest paths are undefined because you could loop forever to reduce the cost. The cost is O(VE).

```python
def bellman_ford(g, source):
    dist = {u: inf for u in g}
    dist[source] = 0
    edges = [(u, v, w) for u in g for v, w in g[u]]
    for _ in range(len(g) - 1):
        changed = False
        for u, v, w in edges:
            if dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
                changed = True
        if not changed:
            break                      # converged early
    for u, v, w in edges:
        if dist[u] + w < dist[v]:
            raise ValueError("negative cycle reachable from source")
    return dist


assert bellman_ford(tricky, "s") == {"s": 0, "a": -5, "b": 5}
assert bellman_ford(roads, "home") == dist                 # agrees with Dijkstra

neg_cycle = {"s": [("a", 1)], "a": [("b", -2)], "b": [("a", 1)]}
try:
    bellman_ford(neg_cycle, "s")
except ValueError:
    pass
else:
    raise AssertionError("expected a negative cycle")
```

Negative cycle detection has real uses: in currency exchange, take each edge weight as −log(rate), and a negative cycle is a sequence of trades that ends with more money than it started with (an arbitrage opportunity).

### 12.5 Floyd–Warshall

To find shortest distances between every pair of vertices, the Floyd–Warshall algorithm (Floyd, 1962, building on Warshall’s 1962 transitive-closure algorithm) is a three-line dynamic program. After considering intermediate vertices 0 to k, d\[i\]\[j\] is the shortest path from i to j that uses only those as stopovers; adding vertex k either helps or it does not. The cost is O(V³) time and O(V²) memory, so it suits graphs with a few hundred vertices. It handles negative edges, and a negative value on the diagonal reveals a negative cycle.

```python
def floyd_warshall(n, edges):
    d = [[0 if i == j else inf for j in range(n)] for i in range(n)]
    for u, v, w in edges:
        d[u][v] = min(d[u][v], w)
    for k in range(n):
        dk = d[k]
        for i in range(n):
            dik = d[i][k]
            if dik == inf:
                continue
            row = d[i]
            for j in range(n):
                if dik + dk[j] < row[j]:
                    row[j] = dik + dk[j]
    return d


d = floyd_warshall(4, [(0, 1, 5), (0, 3, 10), (1, 2, 3), (2, 3, 1)])
assert d[0][3] == 9 and d[1][3] == 4 and d[3][0] == inf
```

### 12.6 Union-find

A union-find (disjoint-set) structure tracks a partition of items into groups and supports two operations: `find(x)`, which returns a representative of x’s group, and `union(x, y)`, which merges two groups. Each group is a tree of parent pointers whose root is the representative.

Two simple tricks make it astonishingly fast:

- **Union by size:** attach the smaller tree under the larger, so trees stay shallow.
- **Path compression:** during `find`, point the nodes you pass through closer to the root. The version below uses path halving, which points each node at its grandparent.

With both, a sequence of m operations on n items costs O(m · α(n)), where α is the inverse Ackermann function, a result due to Robert Tarjan (1975). α(n) is at most 4 for any n that could fit in the physical universe, so in practice each operation is constant time.

```python
class UnionFind:
    def __init__(self, items=()):
        self.parent = {x: x for x in items}
        self.size = {x: 1 for x in items}
        self.groups = len(self.parent)

    def add(self, x):
        if x not in self.parent:
            self.parent[x], self.size[x] = x, 1
            self.groups += 1

    def find(self, x):
        parent = self.parent
        while parent[x] != x:
            parent[x] = parent[parent[x]]     # path halving
            x = parent[x]
        return x

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False                      # already together
        if self.size[ra] < self.size[rb]:
            ra, rb = rb, ra
        self.parent[rb] = ra                  # smaller tree under larger
        self.size[ra] += self.size[rb]
        self.groups -= 1
        return True


uf = UnionFind(range(6))
uf.union(0, 1); uf.union(1, 2); uf.union(3, 4)
assert uf.find(2) == uf.find(0) and uf.find(3) != uf.find(0)
assert uf.groups == 3                         # {0, 1, 2}, {3, 4}, {5}
assert uf.union(2, 0) is False
```

Union-find answers “are these two connected?” while edges keep arriving, detects cycles in undirected graphs (an edge whose ends are already connected closes a cycle), and groups duplicate records.

### 12.7 Minimum spanning trees

A spanning tree of a connected, undirected, weighted graph is a set of V − 1 edges that connects every vertex without cycles. A minimum spanning tree (MST) has the smallest total weight. MSTs plan cheapest networks of cables, pipes or roads, and they underlie clustering methods.

Both classic algorithms rely on the **cut property**: for any split of the vertices into two sides, the lightest edge crossing the split belongs to some MST. This is also why they are greedy algorithms that are provably correct, a theme Chapter 13 develops.

**Kruskal’s algorithm** (1956) sorts all edges by weight and adds each edge that joins two different components, using union-find to check. Cost: O(E log E) for the sort.

**Prim’s algorithm** (1957, discovered earlier by Vojtěch Jarník in 1930) grows one tree from a start vertex, always adding the cheapest edge that leaves the tree, using a heap. Cost: O(E log V).

```python
def kruskal(vertices, edges):
    uf = UnionFind(vertices)
    tree = []
    for w, u, v in sorted(edges):
        if uf.union(u, v):
            tree.append((u, v, w))
            if len(tree) == len(vertices) - 1:
                break
    return tree


def prim(adj, start):
    in_tree, tree = {start}, []
    heap = [(w, start, v) for v, w in adj[start]]
    heapq.heapify(heap)
    while heap and len(in_tree) < len(adj):
        w, u, v = heapq.heappop(heap)
        if v in in_tree:
            continue
        in_tree.add(v)
        tree.append((u, v, w))
        for x, wx in adj[v]:
            if x not in in_tree:
                heapq.heappush(heap, (wx, v, x))
    return tree


city_edges = [(7, "A", "B"), (5, "A", "D"), (8, "B", "C"), (9, "B", "D"),
              (7, "B", "E"), (5, "C", "E"), (15, "D", "E"), (6, "D", "F"),
              (8, "E", "F"), (9, "E", "G"), (11, "F", "G")]
vertices = sorted({x for _, u, v in city_edges for x in (u, v)})
adj = {x: [] for x in vertices}
for w, u, v in city_edges:
    adj[u].append((v, w))
    adj[v].append((u, w))

k_tree, p_tree = kruskal(vertices, city_edges), prim(adj, "A")
assert len(k_tree) == len(p_tree) == len(vertices) - 1
assert sum(w for *_, w in k_tree) == sum(w for *_, w in p_tree) == 39
```

When several edges share a weight there can be more than one MST, but every MST has the same total weight, which is why the test compares totals rather than edge lists.

### 12.8 Summary

| Problem | Algorithm | Cost | Conditions |
| --- | --- | --- | --- |
| Shortest paths, unweighted | BFS | O(V + E) |  |
| Single source, non-negative weights | Dijkstra with a binary heap | O((V + E) log V) | No negative edges |
| Single target with a good estimate | A\* | Often far less than Dijkstra | Admissible heuristic |
| Single source, any weights | Bellman–Ford | O(VE) | Detects negative cycles |
| Shortest paths in a DAG | Relax edges in topological order | O(V + E) | No cycles; negative edges allowed |
| All pairs | Floyd–Warshall | O(V³) | Small graphs |
| Minimum spanning tree | Kruskal or Prim | O(E log V) | Undirected, connected |
| Dynamic connectivity, merges only | Union-find | Nearly O(1) per operation |  |

### 12.9 Common mistakes

- Running Dijkstra’s algorithm with negative weights. Depending on the version, it returns wrong answers or takes exponential time, without any error.
- Forgetting the stale-entry check in lazy Dijkstra, which wastes time re-scanning the edges of vertices that are already final.
- Running an MST algorithm on a directed graph. Directed graphs need different algorithms (minimum arborescences).
- Writing union-find without path compression or union by size, which can degrade to O(n) per operation.
- Using an inadmissible A\* heuristic and expecting optimal paths.

### Chapter 12 exercises

1. *(Level 1)* Run Dijkstra’s algorithm by hand on the road network from “park”, listing the order in which vertices are finalised.
2. *(Level 1)* Use union-find to count the connected components of an undirected graph given as an edge list.
3. *(Level 2)* Network delay: given directed weighted edges and a source, return how long until a signal reaches every vertex, or −1 if some vertex is unreachable.
4. *(Level 2)* Find the cheapest flight from one city to another with at most k stops. Explain why plain Dijkstra’s algorithm is not enough, and adapt Bellman–Ford.
5. *(Level 2)* Compute single-source shortest paths in a DAG in O(V + E) by relaxing edges in topological order, and use it to find the longest path in a DAG.
6. *(Level 3)* Prove the cut property, and use it to prove that Kruskal’s algorithm returns a minimum spanning tree.

## Chapter 13: Greedy algorithms

A greedy algorithm builds a solution by repeatedly taking the choice that looks best right now and never reconsidering it. Greedy algorithms are short and fast, often just a sort and a loop, but they are only correct for problems with the right structure, so every greedy algorithm needs a proof or a counterexample before you trust it.

### 13.1 When greedy works

Two properties together make a greedy algorithm optimal:

1. **Greedy-choice property:** some optimal solution begins with the greedy choice.
2. **Optimal substructure:** after making that choice, what remains is a smaller instance of the same problem, and an optimal solution to it completes an optimal solution to the whole.

Dynamic programming (Chapter 14) also needs optimal substructure, but it considers every choice at each step. Greedy commits to one. When greedy works it is usually much faster; when it does not, it can be arbitrarily bad.

### 13.2 Interval scheduling

You have requests for a single meeting room, each with a start and end time. Accept as many as possible with no overlaps. Natural greedy rules include “shortest meeting first” and “earliest start first”, and both fail on simple examples. The rule that works is **earliest finish first**: sort by end time, and accept each meeting that starts after the last accepted one ends.

```python
def max_non_overlapping(intervals):
    """Largest set of pairwise non-overlapping (start, end) intervals."""
    chosen, last_end = [], float("-inf")
    for start, end in sorted(intervals, key=lambda iv: iv[1]):
        if start >= last_end:          # touching endpoints are allowed
            chosen.append((start, end))
            last_end = end
    return chosen


meetings = [(1, 4), (3, 5), (0, 6), (5, 7), (3, 9), (5, 9), (6, 10), (8, 11), (8, 12), (2, 14), (12, 16)]
assert max_non_overlapping(meetings) == [(1, 4), (5, 7), (8, 11), (12, 16)]
```

**Proof by exchange argument.** Let g₁ be the meeting that finishes first. Take any optimal schedule and let o₁ be its earliest-finishing meeting. Since g₁ finishes no later than o₁, swapping o₁ for g₁ cannot create an overlap, so there is an optimal schedule that starts with g₁. What remains is the same problem on the meetings that start after g₁ ends, so by induction the greedy choices build an optimal schedule. The cost is O(n log n) for the sort.

The exchange argument is the standard tool for proving greedy algorithms: show that any optimal solution can be transformed, one swap at a time, into the greedy one without getting worse.

### 13.3 When greedy fails: making change

To pay an amount with the fewest coins, the obvious greedy rule takes the largest coin that fits, again and again. For coin systems such as 1, 5, 10 and 25 this is optimal. For other systems it is not.

```python
def greedy_change(amount, coins):
    used = []
    for c in sorted(coins, reverse=True):
        while amount >= c:
            amount -= c
            used.append(c)
    return used if amount == 0 else None


assert greedy_change(63, [1, 5, 10, 25]) == [25, 25, 10, 1, 1, 1]   # optimal
assert greedy_change(6, [1, 3, 4]) == [4, 1, 1]                     # 3 coins, but 3 + 3 uses 2
```

The greedy choice (take the 4) is not part of any optimal solution for 6, so the greedy-choice property fails. Chapter 14 solves the general problem with dynamic programming. Before trusting a greedy rule, try to break it with small examples, ideally by comparing it with a brute-force search on many random inputs.

### 13.4 Fractional and 0/1 knapsack

A thief can carry weight W and chooses among items with values and weights. In the **fractional** version the thief may take part of an item, like gold dust. Greedy by value per unit weight is optimal: take the most valuable-per-kilogram item first, as much as fits, then the next.

```python
def fractional_knapsack(items, capacity):
    """items: (value, weight) pairs. Returns the best total value."""
    total = 0.0
    for value, weight in sorted(items, key=lambda it: it[0] / it[1], reverse=True):
        take = min(weight, capacity)
        total += value * take / weight
        capacity -= take
        if capacity == 0:
            break
    return total


items = [(60, 10), (100, 20), (120, 30)]
assert fractional_knapsack(items, 50) == 240.0     # all of the first two, 2/3 of the third
```

In the **0/1** version each item is taken whole or not at all. Greedy by ratio now fails: for the same items and capacity, it takes the first two items for a value of 160, while the best choice is the second and third for 220. The 0/1 problem needs dynamic programming (Section 14.5). The two problems look almost identical, which is exactly why greedy algorithms demand proof.

### 13.5 Huffman coding

Huffman coding, published by David Huffman in 1952, compresses text by giving frequent characters short bit codes and rare ones long codes. The codes are prefix-free (no code is the start of another), so a bit stream can be decoded without separators. The greedy step: repeatedly merge the two least frequent subtrees into one whose frequency is their sum. Characters merged early end up deep in the tree, with long codes.

```python
import heapq
from collections import Counter
from itertools import count

def huffman_codes(text):
    freq = Counter(text)
    if len(freq) == 1:                         # one symbol still needs one bit
        return {next(iter(freq)): "0"}
    tie = count()                              # tie-breaker so trees are never compared
    heap = [(f, next(tie), ch) for ch, f in freq.items()]
    heapq.heapify(heap)
    while len(heap) > 1:
        f1, _, left = heapq.heappop(heap)
        f2, _, right = heapq.heappop(heap)
        heapq.heappush(heap, (f1 + f2, next(tie), (left, right)))
    codes = {}

    def assign(node, prefix):
        if isinstance(node, str):
            codes[node] = prefix
        else:
            assign(node[0], prefix + "0")
            assign(node[1], prefix + "1")

    assign(heap[0][2], "")
    return codes


def decode(bits, codes):
    reverse, out, current = {v: k for k, v in codes.items()}, [], ""
    for b in bits:
        current += b
        if current in reverse:                 # prefix-free: the first match is right
            out.append(reverse[current])
            current = ""
    return "".join(out)


text = "a" * 45 + "b" * 13 + "c" * 12 + "d" * 16 + "e" * 9 + "f" * 5
codes = huffman_codes(text)
encoded = "".join(codes[ch] for ch in text)
assert decode(encoded, codes) == text
assert len(encoded) == 224          # versus 300 bits with a fixed 3-bit code
assert len(codes["a"]) == 1 and len(codes["f"]) == 4
codes_list = list(codes.values())
assert not any(a != b and b.startswith(a) for a in codes_list for b in codes_list)
```

The frequencies in the example (45, 13, 12, 16, 9, 5) are the classic textbook case from Cormen and colleagues: six symbols that would need 3 bits each with a fixed-length code compress to 224 bits instead of 300. Huffman coding, in refined forms, is part of the DEFLATE format used by gzip and PNG.

### 13.6 Interval partitioning

Now you must schedule every meeting, using as few rooms as possible. Process meetings by start time; keep a min-heap of the end times of rooms in use. If the earliest-ending room is free by the time the next meeting starts, reuse it; otherwise open a new room. The answer equals the largest number of meetings that overlap at any moment, and no schedule can use fewer rooms than that.

```python
def min_rooms(intervals):
    ends = []                                    # end times of occupied rooms
    for start, end in sorted(intervals):
        if ends and ends[0] <= start:
            heapq.heapreplace(ends, end)         # reuse the room that frees first
        else:
            heapq.heappush(ends, end)            # open a new room
    return len(ends)


assert min_rooms([(0, 30), (5, 10), (15, 20)]) == 2
assert min_rooms([(9, 10), (10, 11), (11, 12)]) == 1
assert min_rooms(meetings) == 6
```

### 13.7 Other greedy classics

| Problem | Greedy rule | Why it works |
| --- | --- | --- |
| Minimum spanning tree (Chapter 12) | Add the lightest safe edge | Cut property |
| Dijkstra’s shortest paths (Chapter 12) | Finalise the closest unfinished vertex | Non-negative weights |
| Scheduling to minimise maximum lateness | Earliest deadline first | Exchange argument |
| Minimising total waiting time | Shortest job first | Exchange argument |
| Jump game: can you reach the end? | Track the farthest reachable index | A “stays ahead” invariant |
| Assign cookies to children | Sort both; match smallest sufficient | Exchange argument |

There is also a deep theory of when greedy works, built on structures called matroids; spanning trees are the standard example. Cormen and colleagues and Kleinberg and Tardos both cover it.

### 13.8 Common mistakes

- Trusting a greedy rule because it works on the examples you thought of. Look for a counterexample, or test against brute force.
- Sorting by the wrong key, such as by start time or length in interval scheduling.
- Mixing up the fractional and 0/1 versions of a problem.
- Forgetting that ties can matter; decide how equal keys are ordered.

### Chapter 13 exercises

1. *(Level 1)* Given a list of jump lengths where a\[i\] is the farthest you can jump from i, decide whether you can reach the last index, in O(n).
2. *(Level 1)* Find the minimum number of arrows that burst all balloons, where each balloon is an interval and an arrow at x bursts every interval containing x.
3. *(Level 2)* A gas station circuit: given gas available at each station and the cost to reach the next, find the starting station from which you can travel around once, or −1, in O(n).
4. *(Level 2)* Show with a counterexample that “shortest meeting first” fails for interval scheduling, and another that “earliest start first” fails.
5. *(Level 2)* Prove that shortest job first minimises the total waiting time of jobs run one after another.
6. *(Level 3)* Write a function that decides, for coin systems with up to 6 denominations and amounts up to 200, whether greedy change is always optimal, by comparing it with an optimal dynamic programming solution.

## Chapter 14: Dynamic programming

Dynamic programming (DP) solves a problem by breaking it into overlapping subproblems, solving each subproblem once, and storing the answers, which often turns an exponential search into a polynomial-time table fill. The skill is in defining the right subproblem; once you have the state and the recurrence, the code nearly writes itself.

### 14.1 What makes a problem a DP problem

Two properties signal DP:

1. **Optimal substructure:** an optimal solution is built from optimal solutions to subproblems.
2. **Overlapping subproblems:** a plain recursion would solve the same subproblems many times.

The Fibonacci recursion in Chapter 6 had both, and memoization cut it from about 1.6ⁿ calls to n. Richard Bellman developed the method in the 1950s and chose the name “dynamic programming”, by his own account, partly because it sounded impressive; “programming” here means planning with tables, not writing code.

### 14.2 Top-down and bottom-up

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

### 14.3 A recipe for DP problems

1. **Define the state.** Say in one sentence what a subproblem’s answer means, such as “best\[i\] is the most money from the first i houses”. Most of the difficulty lives here.
2. **Write the recurrence.** Express a state in terms of smaller states by considering the last decision.
3. **Set the base cases.** The smallest states, answered directly.
4. **Choose an evaluation order** so dependencies come first, or memoize.
5. **Read off the answer**, and reconstruct the choices if needed by storing or retracing decisions.
6. **Analyse the cost:** number of states times work per state.

### 14.4 One-dimensional DP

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

### 14.5 The 0/1 knapsack

Items have values and weights; choose a subset with total weight at most W and the largest total value. State: best\[i\]\[w\] is the best value using the first i items with capacity w. Last decision: take item i or not.

```latex
\text{best}[i][w] = \max\big(\text{best}[i-1][w],\; \text{best}[i-1][w - w_i] + v_i\big) \quad (\text{second option only if } w_i \le w)
```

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

### 14.6 Two-dimensional DP on strings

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

### 14.7 Grid DP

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

### 14.8 DP over subsets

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

### 14.9 Recognising DP problems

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

### 14.10 Common mistakes

- Starting to code before writing the state definition in words. Write it as a comment first.
- Wrong loop order in bottom-up code, which reads entries before they are filled.
- In counting problems, looping in the order that counts permutations when you want combinations, or the reverse.
- In the one-row knapsack, iterating capacity upward, which lets an item be used more than once.
- Using mutable default arguments or unhashable arguments with `functools.cache`.

### Chapter 14 exercises

1. *(Level 1)* Return the minimum cost to climb stairs where cost\[i\] is paid when you step on stair i and you may climb 1 or 2 stairs at a time, starting from stair 0 or 1.
2. *(Level 1)* Count the ways to decode a string of digits where “1” maps to A through “26” to Z, so “226” has 3 decodings.
3. *(Level 2)* Decide whether a list of positive integers can be split into two parts with equal sums.
4. *(Level 2)* Given a string and a dictionary of words, decide whether the string can be segmented into dictionary words.
5. *(Level 2)* Find the length of the longest palindromic subsequence of a string. Hint: it is the LCS of the string and its reverse, but write the direct interval DP too.
6. *(Level 3)* Rewrite `knapsack` to use a single row of O(W) memory, then explain how to recover the chosen items without the full table (or why you cannot without extra storage).

## Chapter 15: Problem solving and interview technique

Solving an unfamiliar problem is a repeatable process: understand it, find a correct brute-force solution, recognise the pattern that removes the waste, implement carefully, and test against the brute force. Coding interviews reward exactly that process, spoken aloud, more than a memorised answer.

### 15.1 A four-step method

George Pólya’s *How to Solve It* (1945) described four phases for mathematical problems: understand the problem, devise a plan, carry out the plan, and look back. They map directly onto programming.

1. **Understand.** Restate the problem in your own words. Work two or three small examples by hand, including an awkward one. Pin down the input size, value ranges, whether input is sorted, whether duplicates or negative numbers can occur, and what to return when there is no answer.
2. **Plan.** Find a brute-force solution first, even an O(n³) one, and state its cost. Then ask where it repeats work, and which structure or technique would remove that repetition. Pick the target complexity from the constraints (Section 15.2).
3. **Implement.** Write clean code with clear names, small helper functions and explicit edge-case handling. The companion book on clean code and software design covers this in depth.
4. **Look back.** Test with your examples and edge cases, state the time and space cost, and ask whether a simpler or faster version exists.

### 15.2 Let the constraints choose the algorithm

Input limits are a strong hint about the intended complexity. The table assumes that roughly 10⁷ simple operations fit in a second or two of Python, the scale online judges typically allow; compiled languages manage 10 to 100 times more. Treat the boundaries as rough.

| Largest n | Feasible complexity | Typical techniques |
| --- | --- | --- |
| About 10 | O(n!) | Permutations, brute-force search |
| About 20 | O(2ⁿ) or O(2ⁿ n) | Subsets, bitmask DP, backtracking |
| About 500 | O(n³) | Floyd–Warshall, interval DP, triple loops |
| About 5,000 | O(n²) | Pairwise DP, nested loops |
| About 10⁶ | O(n log n) | Sorting, heaps, binary search, divide and conquer |
| About 10⁷ or more | O(n) or O(log n) | One pass, hashing, two pointers, math |

### 15.3 Recognising the pattern

Most problems are variations on a few dozen patterns. The clues in the statement usually point to them.

| Clue in the problem | Technique to try | Chapter |
| --- | --- | --- |
| Sorted array; find a pair or a position | Two pointers, binary search | 2, 9 |
| Contiguous subarray or substring with a property | Sliding window, prefix sums | 2, 5 |
| “Have I seen this before?”, counting, grouping | Hash table | 5 |
| Nested structure, matching brackets, “most recent” | Stack | 4 |
| “Next greater” or “previous smaller” | Monotonic stack | 4 |
| Process in arrival order; levels; fewest steps | Queue, BFS | 4, 11 |
| k largest, k smallest, running median, merging streams | Heap | 8 |
| Prefix queries over strings | Trie | 8 |
| Hierarchy; recursive structure | Tree recursion | 7 |
| All combinations, permutations or arrangements | Backtracking | 6 |
| Minimise the maximum or maximise the minimum | Binary search on the answer | 9 |
| Connections, dependencies, networks, grids | Graph traversal, topological sort | 11 |
| Weighted shortest path; cheapest network | Dijkstra, Bellman–Ford, MST | 12 |
| Merging groups; “are these connected?” as edges arrive | Union-find | 12 |
| Intervals; schedules; locally best choice provably safe | Sort plus greedy | 13 |
| Count ways, or optimise over choices with repeated subproblems | Dynamic programming | 14 |

### 15.4 Worked example: trapping rain water

**Problem.** Given bar heights, such as `[0, 1, 0, 2, 1, 0, 1, 3, 2, 1, 2, 1]`, how many units of rain water are trapped between the bars?

**Understand.** The water above bar i rises to the lower of the tallest bar to its left and the tallest bar to its right, minus the bar’s own height, and never below zero. For the example, the answer is 6.

**Brute force.** For every bar, scan left and right for the maxima: O(n²) time, O(1) space. Correct, and a reference to test the faster versions against.

```python
def trap_brute(h):
    water = 0
    for i in range(len(h)):
        left = max(h[:i + 1])
        right = max(h[i:])
        water += min(left, right) - h[i]
    return water


assert trap_brute([0, 1, 0, 2, 1, 0, 1, 3, 2, 1, 2, 1]) == 6
```

**Remove the repeated work.** The brute force recomputes the same maxima again and again. Precompute them once with two passes (prefix maxima from the left, suffix maxima from the right): O(n) time, O(n) space.

```python
from itertools import accumulate

def trap_prefix(h):
    if not h:
        return 0
    left_max = list(accumulate(h, max))
    right_max = list(accumulate(reversed(h), max))[::-1]
    return sum(min(l, r) - x for l, r, x in zip(left_max, right_max, h))


assert trap_prefix([0, 1, 0, 2, 1, 0, 1, 3, 2, 1, 2, 1]) == 6
```

**Optimise space.** With two pointers moving inward, the side with the smaller running maximum is the limiting side: its water level is already known, whatever lies between. O(n) time, O(1) space.

```python
def trap(h):
    i, j = 0, len(h) - 1
    left_max = right_max = water = 0
    while i < j:
        if h[i] < h[j]:
            left_max = max(left_max, h[i])
            water += left_max - h[i]
            i += 1
        else:
            right_max = max(right_max, h[j])
            water += right_max - h[j]
            j -= 1
    return water


assert trap([0, 1, 0, 2, 1, 0, 1, 3, 2, 1, 2, 1]) == 6
assert trap([]) == 0 and trap([5]) == 0 and trap([3, 0, 3]) == 3
```

**Look back: stress testing.** Clever solutions hide subtle bugs. Compare them against the brute force on thousands of small random inputs; if they disagree, the failing input is printed and small enough to debug by hand.

```python
import random

def stress_test(fast, reference, make_input, trials=2000, seed=0):
    rng = random.Random(seed)
    for _ in range(trials):
        data = make_input(rng)
        if fast(data) != reference(data):
            raise AssertionError(f"mismatch on {data!r}")
    return True


def random_heights(rng):
    return [rng.randint(0, 6) for _ in range(rng.randint(0, 12))]


def trap_brute_safe(h):            # the brute force, extended to empty input
    return trap_brute(h) if h else 0


assert stress_test(trap, trap_brute_safe, random_heights)
assert stress_test(trap_prefix, trap_brute_safe, random_heights)
```

Random testing against a reference implementation is one of the highest-value habits in this book. Property-based testing libraries such as Hypothesis automate it, including shrinking a failing input to a minimal example; the companion book on clean code covers testing practice.

### 15.5 An edge-case checklist

Run through this list before you call any solution finished:

- Empty input; a single element; two elements.
- All elements equal; already sorted; sorted in reverse.
- Negative numbers, zero, and very large values.
- Duplicates, and the target appearing more than once or not at all.
- The answer at the very first or very last position.
- For strings: empty string, one character, repeated characters, Unicode.
- For graphs: disconnected parts, self-loops, cycles, a single vertex.
- For trees: empty tree, a single node, a vine (every node has one child).

### 15.6 The coding interview

Technical interviews at many software companies include one or more sessions where you solve an algorithmic problem in 30 to 45 minutes while an interviewer watches, either on a shared editor or a whiteboard. Interviewers usually assess four things: problem solving, coding, testing and communication. A correct answer reached in silence scores worse than a slightly slower answer that the interviewer could follow throughout.

**A plan for the session:**

1. **Listen, then clarify (2 to 5 minutes).** Repeat the problem back. Ask about input size, ranges, edge cases and the expected output format. Work one example together.
2. **Propose a brute force (2 minutes).** State it and its cost. This shows you can always produce a correct answer, and it gives you a baseline.
3. **Improve it aloud (5 to 10 minutes).** Name the waste and the pattern that removes it. Agree on the approach with the interviewer before coding; they will often steer you if you are heading somewhere difficult.
4. **Code (15 minutes).** Write readable code with good names. Narrate what each part does. If you are unsure of a library detail, say so and state the assumption.
5. **Test (5 minutes).** Trace your example through the code line by line. Then try edge cases from Section 15.5. Fix bugs calmly; finding your own bug is a positive signal.
6. **Analyse (2 minutes).** State the time and space complexity, and mention trade-offs or follow-ups such as handling a stream or a much larger input.

**If you are stuck:** go back to small examples and solve them by hand, noticing what you do; try each likely pattern from the table in Section 15.3; solve a simpler version first (sorted input, no duplicates, smaller n); and ask for a hint, which is far better than silence.

Many interview processes also include system design and behavioural rounds, which are outside the scope of this book. Gayle Laakmann McDowell’s *Cracking the Coding Interview* covers the whole process, and the problems in this book’s exercises are representative of the algorithmic rounds.

### 15.7 A practice plan

Skill comes from solving many problems with feedback, not from reading solutions. A sustainable eight-week plan, at around an hour a day:

| Weeks | Focus | Chapters |
| --- | --- | --- |
| 1 | Complexity; arrays, strings, two pointers, sliding windows | 1, 2 |
| 2 | Hash tables, stacks, queues, linked lists | 3, 4, 5 |
| 3 | Recursion, backtracking, sorting and binary search | 6, 9 |
| 4 | Trees, BSTs, heaps, tries | 7, 8 |
| 5 | Graph traversal and topological sort | 11 |
| 6 | Weighted graphs, union-find, greedy | 12, 13 |
| 7 | Dynamic programming | 14 |
| 8 | Mixed timed practice and mock interviews | 15 |

Three habits make practice count:

- **Time-box.** Try for 30 to 45 minutes. If you have not solved it, study a solution until you could explain it to someone, then re-solve it from scratch the next day.
- **Keep a mistake log.** Record what pattern you missed or which bug you wrote. Patterns in your own errors are the most useful study guide you will ever have.
- **Revisit.** Re-solve problems after a few days and again after a few weeks. Spaced repetition turns recognition into recall.

### 15.8 Common mistakes

- Coding before understanding the problem or agreeing on an approach.
- Going silent for long stretches.
- Jumping to an optimised solution and never producing a working one.
- Not testing, or testing only the happy path.
- Misstating complexity, especially forgetting the cost of sorting, slicing or hidden scans.
- Memorising solutions instead of patterns; a small change to the problem then breaks the memorised answer.

### Chapter 15 exercises

These mixed problems do not say which chapter they come from. Identifying the technique is part of the exercise.

1. *(Level 1)* Return the majority element of a list (one that appears more than n/2 times) in O(n) time and O(1) space.
2. *(Level 2)* Given a list of words, return the length of the longest chain where each word is formed by adding one letter anywhere in the previous word.
3. *(Level 2)* Find the minimum window substring of s that contains every character of t (with multiplicity), or the empty string.
4. *(Level 2)* Given a 2D grid of non-negative integers, find the path from the top-left to the bottom-right (moving in four directions) that minimises the largest height difference between consecutive cells.
5. *(Level 2)* Design a data structure supporting insert, delete and get\_random, each in O(1) average time.
6. *(Level 3)* Given n tasks with durations and dependencies, and unlimited workers, find the earliest time all tasks can finish.

## Appendix A: Solutions to exercises

These solutions show one good approach for each exercise; others exist. Each chapter’s solutions reuse the helpers and imports defined in that chapter, such as `Node`, `from_list` and `reverse` from Chapter 3, so run them after that chapter’s code. Every code solution here was run and tested that way along with the rest of the book.

### Chapter 1 solutions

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

### Chapter 2 solutions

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

### Chapter 3 solutions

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

### Chapter 4 solutions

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

### Chapter 5 solutions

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

### Chapter 6 solutions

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

### Chapter 7 solutions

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

### Chapter 8 solutions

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

### Chapter 9 solutions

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

### Chapter 10 solutions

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

### Chapter 11 solutions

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

### Chapter 12 solutions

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

### Chapter 13 solutions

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

### Chapter 14 solutions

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

### Chapter 15 solutions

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

## Appendix B: Complexity cheat sheet

Average-case costs unless marked. n is the number of items; V and E are vertex and edge counts; h is tree height.

### Python built-in structures

| Structure | Fast operations | Slow operations |
| --- | --- | --- |
| `list` | Index, assign, `len`, `append` (amortized), `pop()`: O(1) | `insert(i)`, `pop(i)`, `in`, `index`, `remove`: O(n); slicing: O(k) |
| `dict` | Get, set, delete, `in`: O(1) | Worst case O(n) per operation under heavy collisions |
| `set` | Add, remove, `in`: O(1) | Intersection O(min(m, n)); union O(m + n) |
| `collections.deque` | `append`, `appendleft`, `pop`, `popleft`: O(1) | Indexing the middle: O(n) |
| `heapq` on a list | `heap[0]`: O(1); push, pop: O(log n); `heapify`: O(n) | Search or delete arbitrary item: O(n) |
| Sorted list with `bisect` | Search: O(log n) | `insort`: O(n) because of shifting |
| `str` | Index, `len`: O(1) | Concatenation in a loop: O(n²) worst case; use `join` |

### Data structures built in this book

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

### Algorithms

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

### Master theorem

For T(n) = a · T(n/b) + O(n^d): if d > log\_b a, T(n) = O(n^d); if d = log\_b a, T(n) = O(n^d log n); if d < log\_b a, T(n) = O(n^(log\_b a)).

## Appendix C: Glossary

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

## Appendix D: References and further reading

Bibliographic details were checked against publisher, library or official pages on 21 December 2026 where a link is given; the classic papers are cited in their standard published form.

### Textbooks

- Cormen, T. H., Leiserson, C. E., Rivest, R. L. and Stein, C. [*Introduction to Algorithms*, 4th edition](https://mitpressbookstore.mit.edu/book/9780262046305). MIT Press, 2022. The standard comprehensive reference; the source of the general master theorem, the Huffman example in Chapter 13, and full treatments of red-black trees and matroids.
- Skiena, S. S. [*The Algorithm Design Manual*, 3rd edition](https://www.springer.com/978-3-030-54255-9). Springer, 2020. Practical and problem-oriented, with a catalogue of algorithmic problems.
- Goodrich, M. T., Tamassia, R. and Goldwasser, M. H. [*Data Structures and Algorithms in Python*](https://oreilly.com/library/view/data-structures-and/9781118290279). Wiley, 2013. A full textbook treatment in Python, close in spirit to Chapters 2 to 8.
- Dasgupta, S., Papadimitriou, C. H. and Vazirani, U. V. *Algorithms*. McGraw-Hill, 2006. Concise and elegant; the simplified master theorem in Chapter 10 follows its form.
- Kleinberg, J. and Tardos, É. *Algorithm Design*. Addison-Wesley, 2005. The best treatment of greedy proofs, exchange arguments and network flow.
- Sedgewick, R. and Wayne, K. *Algorithms*, 4th edition. Addison-Wesley, 2011. Strong on sorting, searching and implementation detail.
- Knuth, D. E. *The Art of Computer Programming*, Volume 1: *Fundamental Algorithms* (3rd edition, 1997) and Volume 3: *Sorting and Searching* (2nd edition, 1998). Addison-Wesley. The definitive deep reference.
- Roughgarden, T. *Algorithms Illuminated*, Parts 1–4. Soundlikeyourself Publishing, 2017–2020. Clear, lecture-style explanations.
- Bentley, J. *Programming Pearls*, 2nd edition. Addison-Wesley, 2000. Essays on problem solving; the binary search and maximum subarray stories in Chapters 9 and 14.
- Pólya, G. *How to Solve It*. Princeton University Press, 1945. The four-phase method behind Chapter 15.
- McDowell, G. L. *Cracking the Coding Interview*, 6th edition. CareerCup, 2015. The interview process end to end.

### Python documentation

- Python Software Foundation. [TimeComplexity](https://wiki.python.org/moin/TimeComplexity), Python wiki. Costs of operations on CPython’s built-in types.
- Python Software Foundation. [Time complexity of operations on built-in types](https://docs.python.org/3/builtins/time-complexity.html), Python documentation (the page appears in the Python 3.15 documentation). The official version of the same table, used to check Chapter 2 and Appendix B.
- Python Software Foundation. Library reference for the `collections`, `heapq`, `bisect`, `itertools`, `functools`, `graphlib` and `timeit` modules, and the Sorting Techniques HOWTO, in the Python 3 documentation.
- Peters, T. `Objects/listsort.txt` in the CPython source tree: the design notes for Timsort.
- Peters, T. [bpo-34561: Switch to Munro & Wild “powersort” merge strategy](https://mail.python.org/pipermail/python-checkins/2021-September/172195.html), python-checkins, September 2021. The change that shipped in Python 3.11.
- Heimes, C. PEP 456, *Secure and interchangeable hash algorithm*, 2013. The background to hash randomisation in Chapter 5.

### Original papers

- Adelson-Velsky, G. M. and Landis, E. M. An algorithm for the organization of information. *Soviet Mathematics Doklady* 3, 1259–1263, 1962. (AVL trees.)
- Bayer, R. and McCreight, E. Organization and maintenance of large ordered indexes. *Acta Informatica* 1(3), 173–189, 1972. (B-trees.)
- Bellman, R. On a routing problem. *Quarterly of Applied Mathematics* 16(1), 87–90, 1958.
- Bellman, R. *Dynamic Programming*. Princeton University Press, 1957.
- Bentley, J. Programming pearls: algorithm design techniques. *Communications of the ACM* 27(9), 865–873, 1984. (Kadane’s algorithm.)
- Bloch, J. [Extra, Extra – Read All About It: Nearly All Binary Searches and Mergesorts are Broken](https://research.google/blog/extra-extra-read-all-about-it-nearly-all-binary-searches-and-mergesorts-are-broken/). Google Research blog, June 2006.
- Dijkstra, E. W. A note on two problems in connexion with graphs. *Numerische Mathematik* 1, 269–271, 1959.
- Floyd, R. W. Algorithm 97: Shortest path. *Communications of the ACM* 5(6), 345, 1962.
- Floyd, R. W. Algorithm 245: Treesort 3. *Communications of the ACM* 7(12), 701, 1964. (Linear-time heap construction.)
- Ford, L. R. *Network Flow Theory*. RAND Corporation paper P-923, 1956.
- Fredman, M. L. and Tarjan, R. E. Fibonacci heaps and their uses in improved network optimization algorithms. *Journal of the ACM* 34(3), 596–615, 1987.
- Guibas, L. J. and Sedgewick, R. A dichromatic framework for balanced trees. *Proceedings of the 19th Annual Symposium on Foundations of Computer Science*, 8–21, 1978. (Red-black trees.)
- Hart, P. E., Nilsson, N. J. and Raphael, B. A formal basis for the heuristic determination of minimum cost paths. *IEEE Transactions on Systems Science and Cybernetics* 4(2), 100–107, 1968. (A\* search.)
- Held, M. and Karp, R. M. A dynamic programming approach to sequencing problems. *Journal of the Society for Industrial and Applied Mathematics* 10(1), 196–210, 1962.
- Hoare, C. A. R. Quicksort. *The Computer Journal* 5(1), 10–16, 1962.
- Huffman, D. A. A method for the construction of minimum-redundancy codes. *Proceedings of the IRE* 40(9), 1098–1101, 1952.
- Jarník, V. O jistém problému minimálním. *Práce Moravské Přírodovědecké Společnosti* 6, 57–63, 1930.
- Kahn, A. B. Topological sorting of large networks. *Communications of the ACM* 5(11), 558–562, 1962.
- Karatsuba, A. and Ofman, Yu. Multiplication of many-digital numbers by automatic computers. *Doklady Akademii Nauk SSSR* 145, 293–294, 1962.
- Knuth, D. E. Big Omicron and big Omega and big Theta. *SIGACT News* 8(2), 18–24, 1976.
- Kruskal, J. B. On the shortest spanning subtree of a graph and the traveling salesman problem. *Proceedings of the American Mathematical Society* 7(1), 48–50, 1956.
- Levenshtein, V. I. Binary codes capable of correcting deletions, insertions, and reversals. *Soviet Physics Doklady* 10(8), 707–710, 1966.
- Munro, J. I. and Wild, S. Nearly-optimal mergesorts: fast, practical sorting methods that optimally adapt to existing runs. *26th Annual European Symposium on Algorithms (ESA 2018)*, LIPIcs 112, 63:1–63:16, 2018.
- Musser, D. R. Introspective sorting and selection algorithms. *Software: Practice and Experience* 27(8), 983–993, 1997.
- Prim, R. C. Shortest connection networks and some generalizations. *Bell System Technical Journal* 36(6), 1389–1401, 1957.
- Pugh, W. Skip lists: a probabilistic alternative to balanced trees. *Communications of the ACM* 33(6), 668–676, 1990.
- Strassen, V. Gaussian elimination is not optimal. *Numerische Mathematik* 13, 354–356, 1969.
- Tarjan, R. E. Efficiency of a good but not linear set union algorithm. *Journal of the ACM* 22(2), 215–225, 1975.
- Wagner, R. A. and Fischer, M. J. The string-to-string correction problem. *Journal of the ACM* 21(1), 168–173, 1974.
- Warshall, S. A theorem on Boolean matrices. *Journal of the ACM* 9(1), 11–12, 1962.
- Williams, J. W. J. Algorithm 232: Heapsort. *Communications of the ACM* 7(6), 347–348, 1964.

### Practice

Online judges such as LeetCode, Codeforces and Kattis host thousands of problems in the style of this book’s exercises, graded automatically. Pick problems by pattern (Section 15.3) rather than at random, and follow the practice habits in Section 15.7.

## Appendix E: How the code was tested

All 132 runnable Python blocks in this book passed when the finished manuscript was tested on 21 December 2026 with CPython 3.13.18 on Linux. The test exported the book to Markdown, pulled out every block marked as Python, and ran the blocks exactly as printed.

### Method

- **Chapters:** each chapter’s blocks run in order in one fresh namespace, the same as typing them into one file. A block may use anything an earlier block in its chapter defined, never anything from another chapter.
- **Solutions:** the solutions for each chapter in Appendix A run in a copy of that chapter’s namespace, because they reuse its helpers.
- **Checks:** a block passes if it runs without raising an exception. Because examples end in `assert` statements, running a block also checks its stated results. Several examples go further and compare a fast algorithm with a brute-force reference on hundreds of random inputs (sorting, inversion counting, Karatsuba multiplication, closest pair, quickselect, the AVL tree, the median of two sorted lists and trapping rain water).
- **Repeatability:** every randomised test uses a fixed seed, so the same inputs are generated on every run. The one timing comparison (Section 1.9) asserts only an ordering that holds by a factor of roughly a thousand.
- **Not run:** the three plain-text diagrams, the formulas, and the testing script below.

### Results

| Part | Python blocks | Passed |
| --- | --- | --- |
| Chapter 1: Complexity and Big-O | 4 | 4 |
| Chapter 2: Arrays, dynamic arrays and strings | 11 | 11 |
| Chapter 3: Linked lists | 8 | 8 |
| Chapter 4: Stacks and queues | 8 | 8 |
| Chapter 5: Hash tables | 8 | 8 |
| Chapter 6: Recursion | 10 | 10 |
| Chapter 7: Trees and binary search trees | 8 | 8 |
| Chapter 8: Heaps, priority queues, tries and balanced trees | 7 | 7 |
| Chapter 9: Sorting and searching | 10 | 10 |
| Chapter 10: Divide and conquer | 4 | 4 |
| Chapter 11: Graphs: representation and traversal | 9 | 9 |
| Chapter 12: Shortest paths, spanning trees and union-find | 8 | 8 |
| Chapter 13: Greedy algorithms | 5 | 5 |
| Chapter 14: Dynamic programming | 11 | 11 |
| Chapter 15: Problem solving and interview technique | 4 | 4 |
| Appendix A: Solutions | 17 | 17 |
| **Total** | **132** | **132** |

### The testing script

This is a shortened version of the script, for readers who want to test their own notes the same way. Run it as `python run_book.py book.md`.

````python
import contextlib, io, re, sys, traceback

BLOCK = re.compile(r"^```python\n(.*?)^```", re.S | re.M)

def run_blocks(label, text, namespace):
    passed = 0
    blocks = BLOCK.findall(text)
    for i, code in enumerate(blocks, 1):
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                exec(compile(code, f"{label} block {i}", "exec"), namespace)
            passed += 1
        except Exception:
            traceback.print_exc()
    print(f"{label}: {passed}/{len(blocks)}")


def main(path):
    sections = re.split(r"(?m)^(?=## )", open(path, encoding="utf-8").read())
    chapters = {}
    for sec in sections:
        title = sec.partition("\n")[0]
        if m := re.match(r"## Chapter (\d+)", title):
            chapters[int(m[1])] = ns = {"__name__": "__main__"}
            run_blocks(title[3:], sec, ns)
        elif title.startswith("## Appendix A"):
            for part in re.split(r"(?m)^(?=### Chapter \d+ solutions)", sec):
                if m := re.match(r"### Chapter (\d+) solutions", part):
                    run_blocks(f"Solutions {m[1]}", part, dict(chapters[int(m[1])]))


if __name__ == "__main__" and len(sys.argv) > 1:
    main(sys.argv[1])
````
