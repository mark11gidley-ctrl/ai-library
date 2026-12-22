# Chapter 5: Tables, the One Data Structure


Lua has exactly one data structure, and it is enough. A table is an associative array: a collection of key-value pairs where keys can be any value except `nil` and NaN. With it you build arrays, dictionaries, sets, records, objects, modules, queues and graphs. Understanding tables well is understanding Lua.

## 5.1 Creating and using tables

```lua
local t = {}                 -- an empty table
t["name"] = "Pip"
t.hp = 12                    -- t.hp is sugar for t["hp"]
t[1] = "first"
t[true] = "a boolean key works too"
print(t.name, t["hp"], t[1], t[true])
print(t.missing)             -- absent keys read as nil
t.hp = nil                   -- assigning nil removes the key
print(t.hp)
```

Output:

```text
Pip	12	first	a boolean key works too
nil
nil
```

The constructor syntax fills a table at once. Positional items get consecutive integer keys starting at **1**; `name = value` sets a string key; `[expr] = value` sets any key:

```lua
local enemy = {
  "goblin", "sword",            -- [1] and [2]
  hp = 7, speed = 3,
  ["max-hp"] = 7,               -- keys that are not valid names need brackets
  [10] = "tenth",
}
print(enemy[1], enemy[2], enemy.hp, enemy["max-hp"], enemy[10])
```

Output:

```text
goblin	sword	7	7	tenth
```

Tables are **reference** values. Assigning a table to another variable does not copy it; both names refer to the same table. Two separately constructed tables are never equal with `==`, even if their contents match.

```lua
local a = { 1, 2 }
local b = a
b[1] = 99
print(a[1], a == b, { 1 } == { 1 })
```

Output:

```text
99	true	false
```

## 5.2 Tables as arrays

An array in Lua is a table with keys `1, 2, ..., n`. Indexing starts at 1 by convention, and the standard library assumes it. The length operator `#` returns the number of elements of such a *sequence*:

```lua
local inv = { "rope", "lamp", "bread" }
print(#inv, inv[#inv])           -- length and last element
inv[#inv + 1] = "key"            -- append
table.insert(inv, "map")         -- append, the library way
table.insert(inv, 1, "coin")     -- insert at position 1, shifting the rest
print(table.concat(inv, ", "))
print(table.remove(inv), table.remove(inv, 1))   -- remove last, remove first
print(table.concat(inv, ", "))
```

Output:

```text
3	bread
coin, rope, lamp, bread, key, map
map	coin
rope, lamp, bread, key
```

**Holes break `#`.** If a table has `nil` values in the middle, `#` may return the position of *any* border (an index `n` where `t[n]` is non-nil and `t[n+1]` is nil). Never put `nil` in an array you intend to measure. If you need "empty slots", use a sentinel value such as `false`, or keep an explicit count in a field `n`.

## 5.3 Tables as dictionaries and sets

```lua
local prices = { sword = 30, shield = 25, potion = 5 }
prices.bow = 40

local names = {}
for item in pairs(prices) do names[#names + 1] = item end
table.sort(names)                          -- pairs has no order, so sort
for _, item in ipairs(names) do
  print(item, prices[item])
end

local seen = {}                            -- a set: keys with value true
for _, w in ipairs({ "a", "b", "a", "c", "b" }) do seen[w] = true end
local count = 0
for _ in pairs(seen) do count = count + 1 end
print("distinct:", count, seen.a, seen.z)
```

Output:

```text
bow	40
potion	5
shield	25
sword	30
distinct:	3	true	nil
```

`#` does not count dictionary entries; count them with a loop over `pairs`. Modifying existing fields or clearing them (assigning `nil`) during a `pairs` traversal is allowed, but adding *new* keys during traversal is not.

## 5.4 Nested tables and records

Tables can contain tables, which gives you records, matrices and trees:

```lua
local level = {
  name = "Cellar",
  size = { w = 8, h = 4 },
  tiles = {
    { "#", "#", "#" },
    { "#", ".", "#" },
  },
}
print(level.size.w * level.size.h, level.tiles[2][2])

-- a 2D grid built with loops
local grid = {}
for y = 1, 3 do
  grid[y] = {}
  for x = 1, 4 do grid[y][x] = (x + y) % 2 == 0 and "#" or "." end
end
for y = 1, 3 do print(table.concat(grid[y])) end
```

Output:

```text
32	.
#.#.
.#.#
#.#.
```

## 5.5 Copying and comparing

Because tables are references, copying means building a new table. A *shallow* copy copies the top-level keys; a *deep* copy recurses into nested tables:

```lua
local function shallow_copy(t)
  local c = {}
  for k, v in pairs(t) do c[k] = v end
  return c
end

local function deep_copy(t, seen)
  if type(t) ~= "table" then return t end
  seen = seen or {}
  if seen[t] then return seen[t] end      -- handles cycles
  local c = {}
  seen[t] = c
  for k, v in pairs(t) do c[deep_copy(k, seen)] = deep_copy(v, seen) end
  return c
end

local orig = { stats = { str = 5 } }
local s, d = shallow_copy(orig), deep_copy(orig)
orig.stats.str = 9
print(s.stats.str, d.stats.str)
```

Output:

```text
9	5
```

`table.move(src, from, to, dest, target)` copies a range of array elements efficiently, and `table.unpack(t, i, j)` returns elements as multiple values.

## 5.6 Sorting

`table.sort(t, comp)` sorts an array in place. The comparison function must be a strict "less than": it must return false for equal elements, or the sort may raise "invalid order function". It is not stable, so equal elements may change their relative order:

```lua
local heroes = {
  { name = "Ash", lvl = 3 },
  { name = "Bea", lvl = 5 },
  { name = "Cy",  lvl = 3 },
}
table.sort(heroes, function(a, b)
  if a.lvl ~= b.lvl then return a.lvl > b.lvl end   -- highest level first
  return a.name < b.name                            -- tie-break makes it deterministic
end)
for _, h in ipairs(heroes) do io.write(h.name, ":", h.lvl, " ") end
print()
```

Output:

```text
Bea:5 Ash:3 Cy:3 
```

## 5.7 Common structures

**Stack:** `t[#t+1] = v` to push, `table.remove(t)` to pop.

**Queue:** `table.remove(t, 1)` is O(n), so for a real queue use two indices:

```lua
local Queue = {}
function Queue.new() return { first = 1, last = 0 } end
function Queue.push(q, v) q.last = q.last + 1; q[q.last] = v end
function Queue.pop(q)
  if q.first > q.last then return nil end
  local v = q[q.first]
  q[q.first] = nil                 -- let the value be collected
  q.first = q.first + 1
  return v
end

local q = Queue.new()
Queue.push(q, "a"); Queue.push(q, "b"); Queue.push(q, "c")
print(Queue.pop(q), Queue.pop(q), Queue.pop(q), Queue.pop(q))
```

Output:

```text
a	b	c	nil
```

**Dispatch table:** a table of functions replaces a `switch` statement:

```lua
local commands = {
  attack = function(who) return who .. " attacks!" end,
  defend = function(who) return who .. " raises a shield." end,
}
local function run(cmd, who)
  local f = commands[cmd]
  if not f then return "unknown command: " .. cmd end
  return f(who)
end
print(run("attack", "Pip"))
print(run("dance", "Pip"))
```

Output:

```text
Pip attacks!
unknown command: dance
```

## 5.8 How tables work inside

Each table has two parts: an *array part* for integer keys 1..n stored contiguously, and a *hash part* for everything else. Lua moves keys between them as the table grows, so a table filled with `t[i] = v` for consecutive `i` is as compact and fast as an array in C. Lua 5.5 made the array part more compact still. Two practical consequences:

- Filling arrays in order, from 1 upwards, is the fast path.
- Creating many small tables has a cost (allocation and garbage collection). Chapter 13 shows when that matters.

## 5.9 Project: Skirmish begins

Skirmish starts as data. Each fighter is a record; the arena is an array of fighters. A turn picks the first living opponent and applies damage.

```lua
local fighters = {
  { name = "Pip",   hp = 20, atk = 5, team = "hero" },
  { name = "Grub",  hp = 12, atk = 4, team = "goblin" },
  { name = "Snag",  hp = 10, atk = 3, team = "goblin" },
}

local function first_enemy(of)
  for _, f in ipairs(fighters) do
    if f.team ~= of.team and f.hp > 0 then return f end
  end
end

local function turn(attacker)
  local target = first_enemy(attacker)
  if not target then return false end
  target.hp = math.max(0, target.hp - attacker.atk)
  print(("%s hits %s for %d (%d left)"):format(
    attacker.name, target.name, attacker.atk, target.hp))
  return true
end

for round = 1, 3 do
  for _, f in ipairs(fighters) do
    if f.hp > 0 then turn(f) end
  end
end
```

Output:

```text
Pip hits Grub for 5 (7 left)
Grub hits Pip for 4 (16 left)
Snag hits Pip for 3 (13 left)
Pip hits Grub for 5 (2 left)
Grub hits Pip for 4 (9 left)
Snag hits Pip for 3 (6 left)
Pip hits Grub for 5 (0 left)
Snag hits Pip for 3 (3 left)
```

It works, but every fighter is a loose bag of fields and the logic lives in free functions. Chapters 7 and 8 turn these records into proper objects.

## 5.10 Table performance and memory

A table has two parts: an *array part* for the keys 1 to n, stored as a plain vector, and a *hash part* for everything else. Knowing which part a key lands in explains most table performance advice.

| Operation | Typical cost | Notes |
| --- | --- | --- |
| `t[i]` for `i` in the array part | very cheap | a bounds check and an index |
| `t.name`, `t[k]` in the hash part | cheap | one hash and a probe; short strings are pre-hashed |
| `t[#t + 1] = v` | cheap on average | the array part doubles when full, so growth is amortised |
| `table.insert(t, 1, v)`, `table.remove(t, 1)` | proportional to `#t` | every element moves; use a queue (Section 5.7) instead |
| `#t` | logarithmic in the worst case | a binary search for a border |
| `pairs` over a table | proportional to the table's size, including empty slots | |

**Avoid holes in arrays.** Setting `t[i] = nil` in the middle of a sequence makes `#t` unreliable, and `ipairs` stops at the first `nil`. Remove with `table.remove`, or use a separate `n` field and a sentinel such as `false`.

**Reuse tables in hot code.** Creating a table costs an allocation now and garbage collection work later. In a game loop that runs sixty times a second, building a fresh `{x = ..., y = ...}` for every bullet every frame adds up. Keep a pool, or update fields in place:

```lua
local pool = {}
local function acquire() return table.remove(pool) or {} end
local function release(t)
  for k in pairs(t) do t[k] = nil end    -- clear every field before reuse
  pool[#pool + 1] = t
end

local b = acquire(); b.x, b.y = 10, 20
release(b)
local c = acquire()
print(c == b, next(c))                   -- the same table, now empty
```

Output:

```text
true	nil
```

**Move blocks with `table.move`.** It copies a range of elements in one call, which is clearer and faster than a loop, and it handles overlapping ranges correctly:

```lua
local a = { 1, 2, 3, 4, 5 }
table.move(a, 2, 5, 1)                  -- shift elements 2..5 down to 1..4
a[5] = nil
print(table.concat(a, " "))
local b = table.move({ 7, 8 }, 1, 2, 3, { 1, 2 })   -- append into another table
print(table.concat(b, " "))
```

Output:

```text
2 3 4 5
1 2 7 8
```

**Preallocate when you know the size.** Lua 5.5 adds `table.create(narray, nhash)`, which reserves space up front so that a table filled in a loop never has to grow. It is only an optimisation: the table behaves exactly like one built with `{}`.

```lua
-- 5.5 only
local grid = table.create(100)
for i = 1, 100 do grid[i] = 0 end
print(#grid)
```

Output:

```text
100
```

On Lua 5.4 a constructor with placeholders, such as `{0, 0, 0, 0}`, gives a similar effect for small fixed sizes.

## 5.11 Common table mistakes

| Mistake | What goes wrong | Fix |
| --- | --- | --- |
| `local b = a` to copy | both names share one table | write a copy function (Section 5.5) |
| `t[1.0]` and `t[1]` thought different | floats with integer values are normalised, so they are the same key | none needed, but `t["1"]` *is* different |
| Using `#t` on a dictionary | always 0 or meaningless | count with `pairs` |
| Modifying a table's keys during `pairs` | undefined order or an error | assigning `nil` to existing fields is allowed; adding new keys is not |
| Expecting `pairs` order | order changes between runs and versions | sort the keys first |
| Using `nil` as a value | the key disappears | store `false` or a sentinel table |
| `table.insert(t, pos, v)` with `pos > #t + 1` | an error, "position out of bounds" | append with `t[#t + 1] = v` |

The last row is easy to check:

```lua
local t = { 1, 2 }
local ok, err = pcall(table.insert, t, 5, "x")
print(ok, err:match("%(.-%)$"))
```

Output:

```text
false	(position out of bounds)
```

The listing prints only the part in parentheses because the function name in the message differs: Lua 5.4 says `'insert'` and Lua 5.5 says `'table.insert'`.

## 5.12 Summary

- A table maps any non-nil key to a value. `t.k` is sugar for `t["k"]`.
- Arrays start at 1. `#` is reliable only for sequences without holes.
- `pairs` iterates everything in no order; `ipairs` iterates 1..n in order.
- Tables are references: copying needs a loop, and `==` compares identity.
- Use dispatch tables instead of `switch`, and two-index queues instead of `table.remove(t, 1)`.

## Exercises

1. Write `count_words(s)` that returns a table mapping each word in a sentence to how often it appears. (Use `s:gmatch("%a+")`, explained in Chapter 6.)
2. Write `invert(t)` that swaps keys and values.
3. Write `keys_sorted(t)` that returns the keys of a dictionary as a sorted array, and use it to print a price list in alphabetical order.
4. Write a `Set` with functions `union(a, b)`, `intersection(a, b)` and `tolist(s)`.
5. Extend the Skirmish loop so it stops as soon as one team has no living fighters, and prints the winning team.
6. Write `deep_copy(t)` that copies nested tables, copies a table that appears twice only once, and copes with a table that contains itself.
7. Write `group_by(list, keyfn)` that returns a table mapping each key to an array of the items that produced it, keeping the original order, and use it to group Skirmish fighters by team.
