# Chapter 13: Greedy algorithms


A greedy algorithm builds a solution by repeatedly taking the choice that looks best right now and never reconsidering it. Greedy algorithms are short and fast, often just a sort and a loop, but they are only correct for problems with the right structure, so every greedy algorithm needs a proof or a counterexample before you trust it.

## 13.1 When greedy works

Two properties together make a greedy algorithm optimal:

1. **Greedy-choice property:** some optimal solution begins with the greedy choice.
2. **Optimal substructure:** after making that choice, what remains is a smaller instance of the same problem, and an optimal solution to it completes an optimal solution to the whole.

Dynamic programming (Chapter 14) also needs optimal substructure, but it considers every choice at each step. Greedy commits to one. When greedy works it is usually much faster; when it does not, it can be arbitrarily bad.

## 13.2 Interval scheduling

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

## 13.3 When greedy fails: making change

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

## 13.4 Fractional and 0/1 knapsack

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

## 13.5 Huffman coding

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

## 13.6 Interval partitioning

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

## 13.7 Other greedy classics

| Problem | Greedy rule | Why it works |
| --- | --- | --- |
| Minimum spanning tree (Chapter 12) | Add the lightest safe edge | Cut property |
| Dijkstra’s shortest paths (Chapter 12) | Finalise the closest unfinished vertex | Non-negative weights |
| Scheduling to minimise maximum lateness | Earliest deadline first | Exchange argument |
| Minimising total waiting time | Shortest job first | Exchange argument |
| Jump game: can you reach the end? | Track the farthest reachable index | A “stays ahead” invariant |
| Assign cookies to children | Sort both; match smallest sufficient | Exchange argument |

There is also a deep theory of when greedy works, built on structures called matroids; spanning trees are the standard example. Cormen and colleagues and Kleinberg and Tardos both cover it.

## 13.8 Common mistakes

- Trusting a greedy rule because it works on the examples you thought of. Look for a counterexample, or test against brute force.
- Sorting by the wrong key, such as by start time or length in interval scheduling.
- Mixing up the fractional and 0/1 versions of a problem.
- Forgetting that ties can matter; decide how equal keys are ordered.

## Chapter 13 exercises

1. *(Level 1)* Given a list of jump lengths where a\[i\] is the farthest you can jump from i, decide whether you can reach the last index, in O(n).
2. *(Level 1)* Find the minimum number of arrows that burst all balloons, where each balloon is an interval and an arrow at x bursts every interval containing x.
3. *(Level 2)* A gas station circuit: given gas available at each station and the cost to reach the next, find the starting station from which you can travel around once, or −1, in O(n).
4. *(Level 2)* Show with a counterexample that “shortest meeting first” fails for interval scheduling, and another that “earliest start first” fails.
5. *(Level 2)* Prove that shortest job first minimises the total waiting time of jobs run one after another.
6. *(Level 3)* Write a function that decides, for coin systems with up to 6 denominations and amounts up to 200, whether greedy change is always optimal, by comparing it with an optimal dynamic programming solution.
