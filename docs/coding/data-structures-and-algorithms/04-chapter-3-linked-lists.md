# Chapter 3: Linked lists


A linked list stores items in separate nodes, each pointing to the next, so it can insert or remove at a known position in O(1) but needs O(n) to reach position i. In Python you will rarely build one for production code, yet linked lists teach pointer manipulation, appear constantly in interviews, and sit inside structures you do use, such as `collections.deque` and `OrderedDict`.

## 3.1 Nodes and pointers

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

## 3.2 Linked list or array?

| Operation | Python list (dynamic array) | Singly linked list | Doubly linked list |
| --- | --- | --- | --- |
| Access item i | O(1) | O(i) | O(i) |
| Insert or remove at the front | O(n) | O(1) | O(1) |
| Insert or remove at the back | O(1) amortized | O(1) insert with tail pointer; O(n) remove | O(1) |
| Insert or remove next to a node you hold | O(n) | O(1) after the node | O(1) before or after |
| Search for a value | O(n) | O(n) | O(n) |
| Extra memory per item | One reference | Node object plus one reference | Node object plus two references |

The table flatters linked lists. On real hardware, an array’s items sit together in memory, so the processor’s cache loads many of them at once. Linked nodes are scattered, so each step to the next node can be a slow trip to main memory. In Python the gap is wider still, because every node is a full object. Use a linked structure when you truly need O(1) insertion and removal in the middle at positions you already hold, which is exactly the LRU cache case in Chapter 5.

## 3.3 Doubly linked lists and sentinels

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

## 3.4 Classic techniques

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

## 3.5 What Python provides

- **`collections.deque`** is implemented in CPython as a doubly linked list of fixed-size blocks, which gives O(1) operations at both ends while keeping some of an array’s cache friendliness. Indexing into the middle of a deque is O(n).
- **`collections.OrderedDict`** combines a hash table with a doubly linked list so that `move_to_end` and `popitem(last=False)` are O(1). Chapter 5 uses it for an LRU cache.

## 3.6 Common mistakes

- Losing the rest of the list by overwriting `node.next` before saving it.
- Forgetting to update the tail pointer when the last node is removed.
- Comparing nodes with `==` when you mean identity. Use `is` for “the same node”.
- Writing a recursive walk over a long list. Python’s default recursion limit is about 1,000 frames, so recursion over a 100,000-node list fails.

## Chapter 3 exercises

1. *(Level 1)* Write `length(head)` for a bare chain, both iteratively and recursively. Which one fails on a list of 10,000 nodes, and why?
2. *(Level 1)* Write `delete_duplicates(head)` for a sorted chain, so that each value appears once.
3. *(Level 2)* Decide whether a chain’s values form a palindrome in O(n) time and O(1) extra space. Hint: find the middle, reverse the second half, compare.
4. *(Level 2)* Given two chains that may merge into a shared tail, return the first shared node, or `None`, in O(m + n) time and O(1) space.
5. *(Level 2)* Return the node where a cycle begins, or `None`. Hint: after the fast and slow pointers meet, restart one of them at the head and move both one step at a time.
6. *(Level 3)* Add an `insert_sorted(value)` method to `DoublyLinkedList` that keeps the list in ascending order, and explain why it cannot be faster than O(n) in the worst case.
