# Chapter 7: Trees and binary search trees


A tree organises items in a hierarchy, and a binary search tree (BST) keeps them ordered so that search, insert and delete take time proportional to the tree’s height. When the tree stays balanced that height is O(log n); when it does not, it degrades to a linked list, which is why Chapter 8 introduces balanced trees.

## 7.1 Vocabulary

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

## 7.2 Representing a binary tree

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

## 7.3 Traversals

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

## 7.4 Thinking recursively about trees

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

## 7.5 Binary search trees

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

## 7.6 Height decides everything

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

## 7.7 What Python provides

Python’s standard library has no tree map. The usual substitutes are:

- **A sorted list with `bisect`** (Chapter 9): O(log n) search but O(n) insert. Fine for data that changes rarely.
- **`heapq`** when you only need the smallest item (Chapter 8).
- **The third-party `sortedcontainers` package**, whose `SortedList` and `SortedDict` give fast ordered operations and are widely used in production.

## 7.8 Common mistakes

- Validating a BST by comparing only parents and children.
- Forgetting the empty-tree case, which every recursive tree function must handle first.
- Recomputing heights or sizes at every node, which turns O(n) into O(n²).
- Recursing on a tree whose height may be large; use an explicit stack instead.

## Chapter 7 exercises

1. *(Level 1)* Write `mirror(node)` that swaps every node’s left and right children.
2. *(Level 1)* Return the k-th smallest key in a BST using an inorder traversal that stops early.
3. *(Level 2)* Return the diameter of a binary tree: the number of edges on the longest path between any two nodes. Do it in O(n).
4. *(Level 2)* Build a height-balanced BST from a sorted list in O(n).
5. *(Level 2)* Serialise a binary tree to a list using preorder with `None` markers, and write the matching deserialiser.
6. *(Level 3)* Find the lowest common ancestor of two nodes in a general binary tree (not a BST) in O(n), and explain why the BST shortcut does not apply.
