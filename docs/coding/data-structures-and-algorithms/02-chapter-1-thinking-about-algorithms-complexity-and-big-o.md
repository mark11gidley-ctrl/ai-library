# Chapter 1: Thinking about algorithms, complexity and Big-O


An algorithm’s cost is best described by how its running time and memory grow as the input grows, and Big-O notation is the shorthand for that growth. This chapter teaches you to read a piece of code and state its growth rate, which is the single most useful skill in the rest of the book.

## 1.1 What an algorithm is

An algorithm is a finite, precise sequence of steps that turns an input into an output. A data structure is a way of arranging data so that particular operations are cheap. The two are inseparable: the right structure is often what makes a fast algorithm possible.

Correctness comes first. A fast algorithm that is sometimes wrong is useless. Once an algorithm is correct, the question is how its cost grows. A program that takes one second on 1,000 records might take one second, seventeen minutes or eleven days on 1,000,000 records, depending on its growth rate.

## 1.2 Counting steps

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

## 1.3 Big-O, Big-Omega and Big-Theta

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

## 1.4 Common growth rates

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

## 1.5 Rules for analysing code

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

## 1.6 Best, worst and average case

The cost of an algorithm can depend on the input, not only its size. Linear search finds its target in one step if it is first (best case) and n steps if it is last or absent (worst case). Averaged over all positions, it takes about n/2 steps (average case), which is still O(n).

Worst-case bounds are the default in this book because they are guarantees. Average-case bounds need an assumption about the input, and they matter when the worst case is rare: quicksort and hash tables are both O(n²) or O(n) in the worst case and much faster on average.

## 1.7 Amortized cost

Some operations are usually cheap and occasionally expensive. Amortized analysis spreads the rare expensive steps over the many cheap ones and states the average cost per operation over any long sequence of operations. No probability is involved: the bound holds for every sequence.

Python’s `list.append` is the standard example. It is O(1) amortized, even though an append that triggers a resize copies the whole list. Chapter 2 proves this.

## 1.8 Space complexity

Memory is analysed the same way. Auxiliary space is the extra memory an algorithm uses beyond its input. `has_duplicate_set` uses O(n) auxiliary space for the set; `has_duplicate_pairs` uses O(1). Trading memory for time, as the set version does, is one of the most common moves in algorithm design.

Recursion uses space too: each active call keeps a frame on the call stack. A recursion that goes n levels deep uses O(n) stack space even if it allocates nothing else. Chapter 6 returns to this.

## 1.9 Measuring in practice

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

## 1.10 Common mistakes

- **Treating Big-O as speed.** O(n) code with a large constant can lose to O(n²) code for small n. Python’s own sort switches to insertion sort for short runs for exactly this reason.
- **Forgetting hidden costs.** `in` on a list, slicing, `str` concatenation and `list.pop(0)` are all O(n).
- **Ignoring input size limits.** If n is at most 20, an O(2ⁿ) solution may be the simplest correct answer.
- **Confusing average and worst case.** A dictionary lookup is O(1) on average, not guaranteed.

## Chapter 1 exercises

1. *(Level 1)* Give a tight Big-O bound for f(n) = 7n log n + 3n + 100, and choose constants c and n₀ that prove the upper bound.
2. *(Level 1)* What is the time complexity of this function? `def f(n): return sum(i * j for i in range(n) for j in range(i))`
3. *(Level 1)* Order these by growth rate: n², 2ⁿ, n log n, √n, log n, n!, n³, 100.
4. *(Level 2)* A loop runs `i = 1; while i < n: i *= 3`. How many iterations does it run, and what is its Big-O cost?
5. *(Level 2)* Write `common_elements(a, b)` that returns the values present in both lists, in O(len(a) + len(b)) average time.
6. *(Level 2)* Explain why building a string with `s += piece` inside a loop can be O(n²) in general, and give the O(n) alternative.
7. *(Level 3)* Prove that log(n!) is Θ(n log n). Hint: bound n! above by nⁿ and below by (n/2)^(n/2).
