# Chapter 4: Stacks and queues


A stack returns items in last-in, first-out (LIFO) order and a queue in first-in, first-out (FIFO) order; both do every operation in O(1). They are defined by what they allow rather than how they are stored, which makes them abstract data types, and choosing the right one often turns a hard problem into a simple loop.

## 4.1 Abstract data types

An abstract data type (ADT) is a set of operations with promised behaviour and costs, independent of the implementation. A stack promises `push`, `pop` and `peek` in O(1). You can build it on a Python list, a linked list or anything else that keeps the promise. Thinking in ADTs lets you design an algorithm first (“I need a queue here”) and choose the implementation second.

## 4.2 Stacks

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

## 4.3 Monotonic stacks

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

## 4.4 Queues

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

## 4.5 A queue from two stacks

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

## 4.6 Deques and the sliding window maximum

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

## 4.7 What Python provides

| Need | Use | Notes |
| --- | --- | --- |
| Stack | `list` with `append` and `pop` | O(1) amortized |
| Queue or deque | `collections.deque` | O(1) at both ends; O(n) indexing in the middle |
| Bounded buffer | `deque(maxlen=n)` | Oldest items fall off automatically |
| Queue shared between threads | `queue.Queue`, `queue.LifoQueue` | Locking built in; blocks when empty or full |
| Queue between coroutines | `asyncio.Queue` | For async code |
| Priority queue | `heapq`, `queue.PriorityQueue` | Smallest item first; see Chapter 8 |

## 4.8 Common mistakes

- Using `list.pop(0)` as a queue. It is O(n) per call.
- Popping from an empty stack or queue. Check first, or catch the `IndexError`.
- Popping the operands of a non-commutative operator in the wrong order.
- Forgetting that the bracket check must also fail when openings are left over at the end.

## Chapter 4 exercises

1. *(Level 1)* Use a stack to reverse a string. Then explain why `s[::-1]` is the better choice in Python.
2. *(Level 1)* Design a `MinStack` with `push`, `pop` and `get_min`, all in O(1). Hint: store a second stack of running minimums.
3. *(Level 2)* Given daily temperatures, return for each day how many days you would wait for a warmer one (0 if never). Aim for O(n).
4. *(Level 2)* Simplify a Unix-style path such as `"/a/./b/../../c/"` to `"/c"` using a stack.
5. *(Level 2)* Implement a stack using only one `deque`, where `push` is O(n) and `pop` is O(1), by rotating after each push.
6. *(Level 3)* Find the area of the largest rectangle in a histogram (a list of bar heights) in O(n) using a monotonic stack.
