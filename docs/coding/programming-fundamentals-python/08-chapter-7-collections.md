# Chapter 7: Collections


Real programs handle many values at once: a list of orders, a table of prices, the set of users online. Python’s four built-in **collections** (lists, tuples, dictionaries and sets) hold them. This chapter covers each one, when to choose it, and the aliasing behaviour that catches every beginner once.

## 7.1 Lists

A **list** is an ordered sequence of values in square brackets. Each item has a position, its **index**, counted from zero. Negative indexes count from the end.

```python
fruits = ["apple", "banana", "cherry", "date"]

print(fruits[0], fruits[-1])   # first and last
print(fruits[1:3])             # a slice: index 1 up to, not including, 3
print(fruits[:2])              # from the start
print(fruits[::2])             # every second item
print(len(fruits))
```

Output:

```text
apple date
['banana', 'cherry']
['apple', 'banana']
['apple', 'cherry']
4
```

A **slice** `[start:stop:step]` follows the same rule as `range`: start included, stop excluded. Asking for an index that does not exist, such as `fruits[10]`, raises an `IndexError`; a slice beyond the end just returns fewer items.

Lists are **mutable**: you can change them after creating them.

```python
shopping = ["milk", "eggs"]
shopping.append("bread")        # add to the end
shopping.insert(0, "coffee")    # add at a position
shopping.remove("eggs")         # remove the first matching value
last = shopping.pop()           # remove and return the last item
shopping[0] = "tea"             # replace an item

print(shopping)
print(last)
print("milk" in shopping, "eggs" in shopping)
```

Output:

```text
['tea', 'milk']
bread
True False
```

## 7.2 Sorting

`sorted(items)` returns a **new** sorted list and leaves the original alone. The method `items.sort()` sorts the list **in place** and returns `None`. Both accept `reverse=True` and a `key` function (Section 6.6).

```python
scores = [72, 95, 58, 88]

ranked = sorted(scores, reverse=True)
print(ranked)
print(scores)          # unchanged

scores.sort()
print(scores)          # now changed

result = scores.sort()
print(result)          # sort() returns None, a classic trap
```

Output:

```text
[95, 88, 72, 58]
[72, 95, 58, 88]
[58, 72, 88, 95]
None
```

## 7.3 Aliasing: two names, one list

Section 3.3 described variables as labels tied to values. With lists that picture really matters. Assigning a list to a second name does not copy it; both names now label the **same** list, and a change through either name shows through both.

```python
a = [1, 2, 3]
b = a              # b labels the same list as a
b.append(4)
print(a)

c = a.copy()       # c labels a new list with the same items
c.append(5)
print(a, c)
print(a is b, a is c)
```

Output:

```text
[1, 2, 3, 4]
[1, 2, 3, 4] [1, 2, 3, 4, 5]
True False
```

`is` asks “are these the same object?”; `==` asks “do they hold equal values?”. The same thing happens when you pass a list into a function: the function receives a label to your list, so if it changes the list, your list changes. Functions that change their arguments should say so in their docstring; many are clearer if they return a new list instead.

A famous version of this bug appears when building a grid:

```python
grid = [[0] * 3] * 3             # three labels to ONE inner list
grid[0][0] = 1
print(grid)

grid = [[0] * 3 for _ in range(3)]   # three separate inner lists
grid[0][0] = 1
print(grid)
```

Output:

```text
[[1, 0, 0], [1, 0, 0], [1, 0, 0]]
[[1, 0, 0], [0, 0, 0], [0, 0, 0]]
```

The second version uses a list comprehension, explained next.

## 7.4 List comprehensions

A **comprehension** builds a new list from an existing sequence in one readable line. It packs the accumulate pattern of Section 5.5 into `[expression for item in sequence if condition]`.

```python
numbers = [1, 2, 3, 4, 5, 6]

squares = [n * n for n in numbers]
evens = [n for n in numbers if n % 2 == 0]
names = ["  Ada ", "grace", " ALAN"]
clean = [name.strip().title() for name in names]

print(squares)
print(evens)
print(clean)
```

Output:

```text
[1, 4, 9, 16, 25, 36]
[2, 4, 6]
['Ada', 'Grace', 'Alan']
```

Read a comprehension from the `for` outward: “for each n in numbers, if n is even, keep n”. Use comprehensions for simple transformations and filters. When the logic needs more than one condition or a nested loop, a normal `for` loop is usually clearer.

## 7.5 Tuples

A **tuple** is like a list but **immutable**: once created, it cannot change. Tuples are written with parentheses, and you have already met them as multiple return values (Section 6.2).

```python
point = (3, 4)
x, y = point                     # unpacking
print(x, y)

rgb = (255, 128, 0)
print(f"Red is {rgb[0]}")
```

Output:

```text
3 4
Red is 255
```

Trying to change a tuple fails:

```python
point = (3, 4)
point[0] = 10   # raises TypeError
```

The message is `TypeError: 'tuple' object does not support item assignment`. Use a tuple for a fixed group of values whose positions mean something, such as coordinates, a date or an RGB colour. Use a list for a collection of similar items that may grow or shrink.

## 7.6 Dictionaries

A **dictionary** (`dict`) maps **keys** to **values**, like a real dictionary maps words to definitions. You look values up by key rather than by position, and lookups are fast no matter how large the dictionary grows.

```python
ages = {"Ada": 36, "Grace": 85}
ages["Alan"] = 41                     # add or replace

print(ages["Ada"])
print(ages.get("Linus"))              # missing key gives None
print(ages.get("Linus", "unknown"))   # or a default you choose
print(len(ages), "Grace" in ages)

for name, age in ages.items():
    print(f"{name} is {age}")

del ages["Grace"]
print(ages)
```

Output:

```text
36
None
unknown
3 True
Ada is 36
Grace is 85
Alan is 41
{'Ada': 36, 'Alan': 41}
```

Dictionaries remember the order in which keys were added. Keys must be immutable (strings, numbers and tuples are fine; lists are not), and each key appears only once. Looking up a missing key with square brackets raises a `KeyError`; use `get` when a key may be absent.

**The counting pattern.** Counting how often things occur is one of the commonest jobs in programming:

```python
text = "the cat and the hat and the bat"

counts = {}
for word in text.split():
    counts[word] = counts.get(word, 0) + 1
print(counts)

from collections import Counter      # the standard library does it for you
print(Counter(text.split()).most_common(2))
```

Output:

```text
{'the': 3, 'cat': 1, 'and': 2, 'hat': 1, 'bat': 1}
[('the', 3), ('and', 2)]
```

## 7.7 Nested data

Collections can hold other collections. A list of dictionaries is the standard shape for a table of records, and it is exactly what you get when you read JSON or CSV files in Chapter 9.

```python
students = [
    {"name": "Ada", "score": 91, "clubs": ["chess", "robotics"]},
    {"name": "Grace", "score": 87, "clubs": ["debate"]},
    {"name": "Alan", "score": 78, "clubs": []},
]

best = max(students, key=lambda student: student["score"])
passed = [s["name"] for s in students if s["score"] >= 80]

print(best["name"])
print(passed)
print(students[0]["clubs"][1])
```

Output:

```text
Ada
['Ada', 'Grace']
robotics
```

Read `students[0]["clubs"][1]` left to right: the first student, their clubs, the second club.

## 7.8 Sets

A **set** is an unordered collection of unique values. Sets remove duplicates automatically, test membership very quickly, and support the operations of set mathematics.

```python
visitors = ["ana", "ben", "ana", "cara", "ben"]
unique = set(visitors)
print(len(unique), sorted(unique))

mine = {"python", "c", "rust"}
yours = {"python", "go"}
print(sorted(mine | yours))   # union: in either
print(sorted(mine & yours))   # intersection: in both
print(sorted(mine - yours))   # difference: in mine only

print(list(dict.fromkeys(visitors)))   # remove duplicates, keep order
```

Output:

```text
3 ['ana', 'ben', 'cara']
['c', 'go', 'python', 'rust']
['python']
['c', 'rust']
['ana', 'ben', 'cara']
```

Sets have no order, so printing one directly can show its items in any order, and that order may change between runs. The examples sort them before printing. An empty set is written `set()`, because `{}` is an empty dictionary.

## 7.9 Choosing a collection

| You need | Use | Why |
| --- | --- | --- |
| An ordered sequence that changes | list | indexing, slicing, append |
| A fixed group of related values | tuple | immutable, unpackable, usable as a dict key |
| Lookup by a name or ID | dict | fast access by key |
| Unique items or fast “is it in here?” | set | no duplicates, fast membership |

Speed is part of the choice. Checking `x in some_list` looks at items one by one, so it takes longer the bigger the list is. Checking `x in some_set` or `key in some_dict` takes about the same short time whatever the size. For a list of a million items, that is the difference between a noticeable delay and an instant answer. The *Data Structures and Algorithms* book explains why, using hash tables and big-O notation.

## Common mistakes

- Expecting `b = a` to copy a list. Use `a.copy()` or `list(a)`.
- Writing `items = items.sort()`, which sets `items` to `None`.
- Indexing past the end of a list, especially `items[len(items)]`. The last index is `len(items) - 1`, or simply `-1`.
- Using `dict[key]` for a key that may be missing. Use `get`.
- Writing `{}` for an empty set. Use `set()`.
- Removing items from a list while looping over it. Build a new list with a comprehension instead.

## Summary

- Lists are ordered and mutable; index from 0, slice with `[start:stop:step]`.
- `sorted()` returns a new list; `.sort()` changes the list and returns `None`.
- Assignment shares a list; `.copy()` makes a new one.
- Comprehensions build lists in one line: `[f(x) for x in xs if test(x)]`.
- Tuples are immutable groups; dicts map keys to values; sets hold unique items.

## Exercises

7.1 Given `temps = [12, 15, 9, 20, 18]`, print the highest, the lowest, the average, and a new list of the temperatures above the average.

7.2 Write `remove_duplicates(items)` that returns a new list with duplicates removed and the original order kept, without using `dict.fromkeys`.

7.3 Write a program that counts how many times each letter appears in `"mississippi"` using a dictionary, then prints the letters in alphabetical order with their counts.

7.4 Given a list of dictionaries of products, each with `"name"` and `"price"`, print the names of the products sorted from cheapest to most expensive.

7.5 Two friends list the films they have seen. Write code that prints the films both have seen, the films only the first has seen, and the total number of different films between them.
