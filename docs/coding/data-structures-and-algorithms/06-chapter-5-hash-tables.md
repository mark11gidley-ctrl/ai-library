# Chapter 5: Hash tables


A hash table stores key-value pairs so that insert, lookup and delete take O(1) time on average, by turning each key into an array index. Python’s `dict` and `set` are hash tables, and reaching for one is the most common way to turn an O(n²) solution into an O(n) one.

## 5.1 The idea

An array gives O(1) access by integer position. A hash table extends that to any key. A hash function turns the key into an integer, and the integer modulo the table size picks a slot, called a bucket. To look a key up, hash it again and go straight to its bucket.

Two different keys can land in the same bucket. This is a collision, and it is unavoidable: there are far more possible keys than buckets. A hash table is therefore defined by three choices: the hash function, the way it resolves collisions, and when it grows.

## 5.2 Hash functions and hashability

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

## 5.3 Separate chaining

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

## 5.4 Open addressing

The alternative stores every entry directly in the array. On a collision it probes other slots in a fixed sequence until it finds the key or an empty slot. Linear probing tries the next slot, then the next; other schemes jump in less regular patterns to avoid clusters of filled slots. Deletion needs care: you cannot simply empty a slot, because that would break the probe chain for keys stored beyond it, so deleted slots are marked with a special “tombstone” value.

CPython’s `dict` uses open addressing with a pseudo-random probe sequence driven by the hash’s bits. Since Python 3.6 it also keeps a separate compact array of entries in insertion order, with the hash table holding small indices into it. That design saves memory and is why dictionaries remember insertion order, which the language has guaranteed since Python 3.7.

## 5.5 Load factor, resizing and cost

The load factor is the number of entries divided by the number of buckets. As it rises, chains get longer or probe sequences get longer, so tables resize before they get too full. CPython’s dict grows when it is about two-thirds full. Resizing rehashes every key, an O(n) step, but by the same doubling argument as Chapter 2 it is O(1) amortized per insertion.

With a good hash function and a bounded load factor, the expected cost of each operation is O(1). The worst case is O(n), when many keys collide, which is why the average-case guarantee depends on the hash function behaving well.

| Operation | `dict` / `set` average | Worst case |
| --- | --- | --- |
| Insert, lookup, delete, `in` | O(1) | O(n) |
| Iterate over all items | O(n) | O(n) |
| Copy | O(n) | O(n) |
| Set union of a and b | O(len(a) + len(b)) | O(len(a) · len(b)) |
| Set intersection of a and b | O(min(len(a), len(b))) | O(len(a) · len(b)) |

## 5.6 Patterns that use hash tables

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

## 5.7 Worked example: an LRU cache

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

## 5.8 Sets

A `set` is a hash table with keys and no values. Besides fast membership tests it offers union `|`, intersection `&`, difference `-` and symmetric difference `^`. Use `frozenset` when you need a hashable set, for example as a dictionary key.

```python
morning = {"ana", "ben", "cy"}
evening = {"ben", "dee"}
assert morning & evening == {"ben"}
assert morning - evening == {"ana", "cy"}
assert len(morning | evening) == 4
```

## 5.9 Common mistakes

- Using a mutable object as a key, or mutating an object after using it as a key.
- Defining `__eq__` without a matching `__hash__`. Python then sets `__hash__` to `None`, making instances unhashable.
- Relying on the iteration order of a `set`. Sets have no defined order; dictionaries keep insertion order.
- Assuming O(1) is guaranteed. It is an average; pathological inputs can be slower.
- Using floating-point keys that should be equal but differ in the last bit, such as `0.1 + 0.2` and `0.3`.

## Chapter 5 exercises

1. *(Level 1)* Return the first character in a string that does not repeat, or `None`, in O(n).
2. *(Level 1)* Given two lists, return their intersection with duplicates counted, so `[1, 2, 2, 3]` and `[2, 2, 2]` give `[2, 2]`.
3. *(Level 2)* Find the length of the longest run of consecutive integers in an unsorted list, such as 4 for `[100, 4, 200, 1, 3, 2]`, in O(n).
4. *(Level 2)* Decide whether two strings are isomorphic: whether the characters of one can be replaced to get the other, with a consistent one-to-one mapping (“egg” and “add” are; “foo” and “bar” are not).
5. *(Level 2)* Implement `OpenAddressingMap` with linear probing and tombstones, supporting set, get and delete.
6. *(Level 3)* Explain why the expected length of a chain is the load factor under the assumption that keys hash uniformly and independently, and what this implies for the expected cost of an unsuccessful lookup.
