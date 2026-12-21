# Chapter 15: Problem solving and interview technique


Solving an unfamiliar problem is a repeatable process: understand it, find a correct brute-force solution, recognise the pattern that removes the waste, implement carefully, and test against the brute force. Coding interviews reward exactly that process, spoken aloud, more than a memorised answer.

## 15.1 A four-step method

George Pólya’s *How to Solve It* (1945) described four phases for mathematical problems: understand the problem, devise a plan, carry out the plan, and look back. They map directly onto programming.

1. **Understand.** Restate the problem in your own words. Work two or three small examples by hand, including an awkward one. Pin down the input size, value ranges, whether input is sorted, whether duplicates or negative numbers can occur, and what to return when there is no answer.
2. **Plan.** Find a brute-force solution first, even an O(n³) one, and state its cost. Then ask where it repeats work, and which structure or technique would remove that repetition. Pick the target complexity from the constraints (Section 15.2).
3. **Implement.** Write clean code with clear names, small helper functions and explicit edge-case handling. The companion book on clean code and software design covers this in depth.
4. **Look back.** Test with your examples and edge cases, state the time and space cost, and ask whether a simpler or faster version exists.

## 15.2 Let the constraints choose the algorithm

Input limits are a strong hint about the intended complexity. The table assumes that roughly 10⁷ simple operations fit in a second or two of Python, the scale online judges typically allow; compiled languages manage 10 to 100 times more. Treat the boundaries as rough.

| Largest n | Feasible complexity | Typical techniques |
| --- | --- | --- |
| About 10 | O(n!) | Permutations, brute-force search |
| About 20 | O(2ⁿ) or O(2ⁿ n) | Subsets, bitmask DP, backtracking |
| About 500 | O(n³) | Floyd–Warshall, interval DP, triple loops |
| About 5,000 | O(n²) | Pairwise DP, nested loops |
| About 10⁶ | O(n log n) | Sorting, heaps, binary search, divide and conquer |
| About 10⁷ or more | O(n) or O(log n) | One pass, hashing, two pointers, math |

## 15.3 Recognising the pattern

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

## 15.4 Worked example: trapping rain water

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

## 15.5 An edge-case checklist

Run through this list before you call any solution finished:

- Empty input; a single element; two elements.
- All elements equal; already sorted; sorted in reverse.
- Negative numbers, zero, and very large values.
- Duplicates, and the target appearing more than once or not at all.
- The answer at the very first or very last position.
- For strings: empty string, one character, repeated characters, Unicode.
- For graphs: disconnected parts, self-loops, cycles, a single vertex.
- For trees: empty tree, a single node, a vine (every node has one child).

## 15.6 The coding interview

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

## 15.7 A practice plan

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

## 15.8 Common mistakes

- Coding before understanding the problem or agreeing on an approach.
- Going silent for long stretches.
- Jumping to an optimised solution and never producing a working one.
- Not testing, or testing only the happy path.
- Misstating complexity, especially forgetting the cost of sorting, slicing or hidden scans.
- Memorising solutions instead of patterns; a small change to the problem then breaks the memorised answer.

## Chapter 15 exercises

These mixed problems do not say which chapter they come from. Identifying the technique is part of the exercise.

1. *(Level 1)* Return the majority element of a list (one that appears more than n/2 times) in O(n) time and O(1) space.
2. *(Level 2)* Given a list of words, return the length of the longest chain where each word is formed by adding one letter anywhere in the previous word.
3. *(Level 2)* Find the minimum window substring of s that contains every character of t (with multiplicity), or the empty string.
4. *(Level 2)* Given a 2D grid of non-negative integers, find the path from the top-left to the bottom-right (moving in four directions) that minimises the largest height difference between consecutive cells.
5. *(Level 2)* Design a data structure supporting insert, delete and get\_random, each in O(1) average time.
6. *(Level 3)* Given n tasks with durations and dependencies, and unlimited workers, find the earliest time all tasks can finish.
