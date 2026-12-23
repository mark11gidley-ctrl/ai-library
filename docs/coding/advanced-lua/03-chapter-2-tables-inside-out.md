# Chapter 2: Tables Inside Out


A Lua table is two data structures sharing one object: a dense array for integer keys from 1 upwards, and a hash table for everything else. Lua moves keys between the two automatically, which is why tables feel like one simple thing. This chapter shows how the two parts are built, when Lua resizes them, what that costs, and how to lay out your data so that the machinery works for you rather than against you.

## 2.1 Two parts in one object

Here is the table header in Lua 5.5, slightly simplified:

```c
typedef struct Table {
  CommonHeader;
  lu_byte flags;          /* cache: which metamethods are known to be absent */
  lu_byte lsizenode;      /* log2 of the size of the hash part */
  unsigned int asize;     /* number of slots in the array part */
  Value *array;           /* array part */
  Node *node;             /* hash part */
  struct Table *metatable;
  GCObject *gclist;       /* used by the garbage collector */
} Table;
```

Three facts are worth memorising:

1. **The hash part's size is always a power of two**, stored as its logarithm. An empty hash part points at a shared, static dummy node, so a table with no hash fields allocates no hash memory at all.
2. **The array part holds keys 1 to `asize`.** Any integer key in that range goes straight to its slot with no hashing. Every other key, including integers outside the range, goes to the hash part.
3. **A table has no idea which part a key "should" be in.** It decides only when it resizes, by counting the integer keys it holds. Between resizes, keys stay where they landed.

## 2.2 The hash part: chained scatter with Brent's variation

The hash part is an array of nodes. Each node holds a value, a key and an integer `next` offset:

```c
/* Simplified from lobject.h */
typedef union Node {
  struct NodeKey {
    TValuefields;         /* the value: 8-byte payload + tag */
    lu_byte key_tt;       /* the key's tag */
    int next;             /* offset to the next node in this chain */
    Value key_val;        /* the key's payload */
  } u;
  TValue i_val;
} Node;
```

That is 24 bytes per node on a 64-bit machine. Collisions are resolved by chaining, but the chains live inside the node array itself rather than in separately allocated lists, so a lookup touches no memory outside the table.

Every key has a **main position**: its hash modulo the size of the node array. Insertion works like this:

1. If the key's main position is free, the key goes there.
2. If it is taken by a key that is *also* in its own main position, the new key goes to a free node, linked into the chain that starts at the main position.
3. If it is taken by a key that is *not* in its main position (an earlier collision that was parked there), that squatter is moved to a free node and the new key takes its rightful place.

Rule 3 is Brent's variation, and it maintains an invariant the source states plainly: if a key is not in its main position, the key occupying its main position *is* in its own. The result is short chains even when the node array is completely full. Lua therefore lets the hash part fill to 100 percent before it grows, which most hash tables cannot afford.

Free nodes are found by a pointer that walks down from the end of the node array. When the pointer reaches the bottom without finding a free node, the table is full and an insertion triggers a **rehash** (Section 2.4).

Removing a key does not remove the node. Assigning `nil` empties the value but leaves the key in place, marked dead if it is a collectable object, so that chains passing through the node stay intact and `next` can continue a traversal. A later insertion whose main position lands on an emptied node reuses it.

## 2.3 The array part, and the 5.5 compact layout

In Lua 5.4 the array part is a plain C array of `TValue`s: 16 bytes per slot, of which 7 are padding after the tag.

Lua 5.5 removes the padding. It stores the 8-byte payloads and the 1-byte tags in two separate arrays inside one allocation, with an unsigned integer between them:

```text
   payloads (in reverse order)       hint   tags (in order)
[ ... | v[3] | v[2] | v[1] ]  [ len ]  [ t[1] | t[2] | t[3] | ... ]
                              ^ t->array points here
```

The `array` pointer points between the two halves, so slot *k*'s payload is just below it and its tag just above, both found with a single subtraction or addition. The unsigned integer in the middle is a hint for the length operator (Section 2.7). The cost per slot drops from 16 bytes to 9, which is where the readme's "large arrays use about 60% less memory" comes from, and it is why Chapter 1 measured 9 MB for a million integers in 5.5 against 16 MB in 5.4.

You can watch the array part grow by recording memory after each insertion. The listing records first and prints afterwards, because printing allocates strings and would pollute the measurement:

```lua
-- Watch the array part grow. Record measurements first, print afterwards,
-- so that printing does not allocate in the middle of the experiment.
local N = 140
local mem = {}
for i = 0, N do mem[i] = 0.0 end        -- preallocate the log itself
collectgarbage("collect"); collectgarbage("stop")
local t = {}
mem[0] = collectgarbage("count")
for i = 1, N do
  t[i] = i
  mem[i] = collectgarbage("count")
end
collectgarbage("restart")
for i = 1, N do
  local grew = (mem[i] - mem[i - 1]) * 1024
  if grew > 0 then
    print(string.format("t[%3d] resized the array: +%d bytes", i, math.floor(grew + 0.5)))
  end
end
```

Output (Lua 5.5):

```text
t[  1] resized the array: +13 bytes
t[  2] resized the array: +9 bytes
t[  3] resized the array: +18 bytes
t[  5] resized the array: +36 bytes
t[  9] resized the array: +72 bytes
t[ 17] resized the array: +144 bytes
t[ 33] resized the array: +288 bytes
t[ 65] resized the array: +576 bytes
t[129] resized the array: +1152 bytes
```

Output (Lua 5.4):

```text
t[  1] resized the array: +16 bytes
t[  2] resized the array: +16 bytes
t[  3] resized the array: +32 bytes
t[  5] resized the array: +64 bytes
t[  9] resized the array: +128 bytes
t[ 17] resized the array: +256 bytes
t[ 33] resized the array: +512 bytes
t[ 65] resized the array: +1024 bytes
t[129] resized the array: +2048 bytes
```

The sizes double: 1, 2, 4, 8 and so on. The array is reallocated when key *n* + 1 arrives and *n* is a power of two, and each growth step adds as many slots as already exist. In 5.5 each slot costs 9 bytes (the very first allocation also carries the 4-byte length hint); in 5.4 each costs 16. Over a full run of insertions the copying costs amortise to a constant per element, but the doubling means an array can carry up to 50 percent unused capacity.

## 2.4 Rehash: how Lua decides the sizes

A rehash happens when an insertion needs a free hash node and there is none. Lua then:

1. counts every integer key in the table, both parts, bucketed by powers of two (how many keys fall in 1..1, 2..2, 3..4, 5..8, 9..16 and so on);
2. chooses the largest array size *n* such that **more than half** of the slots 1..*n* would be in use;
3. sizes the hash part to the next power of two that holds all remaining keys;
4. allocates the new parts and reinserts every key.

A rehash is O(number of keys). It happens rarely, because sizes double, but when it does it touches everything. Two consequences matter in practice.

**Insertion order affects speed.** If you fill an array from the top down, the early keys (large integers) go into the hash part, because the array part is too small for them. Rehashes keep moving them, and only once enough small keys exist does the "more than half used" rule let them into the array part:

```lua
-- The same integers, inserted forwards and backwards, end in the same layout,
-- but the backward run pays for keys that start in the hash part.
local N = 2000000
local function fill(first, last, step)
  collectgarbage("collect")
  local t0 = os.clock()
  local t = {}
  for i = first, last, step do t[i] = true end
  local secs = os.clock() - t0
  collectgarbage("collect")
  return t, secs
end
local f, sf = fill(1, N, 1)
local fwd_mem = collectgarbage("count"); f = nil; collectgarbage("collect")
local base = collectgarbage("count")
local r, sr = fill(N, 1, -1)
local rev_mem = collectgarbage("count")
print(string.format("forward : %.2f s", sf))
print(string.format("backward: %.2f s", sr))
print("same length:", #r == N)
```

Output (Lua 5.5):

```text
forward : 0.03 s
backward: 0.07 s
same length:	true
```

Output (Lua 5.4):

```text
forward : 0.04 s
backward: 0.10 s
same length:	true
```

Both tables end with the same layout, but the backward fill took about twice as long.

**Sparse integer keys stay in the hash part.** A table holding keys 1, 2, 4, 8, 16, ... 1024 has 11 integer keys spread over 1024 slots, far below half full, so all but the smallest live in the hash part. That is the right call for memory, and it means "an integer-keyed table" is not automatically an array.

## 2.5 Building tables efficiently

The cheapest table is one created at its final size. Three tools get you there.

**Constructors presize.** The compiler counts the items in a constructor and emits a `NEWTABLE` instruction with the right array and hash sizes, so `{x = 1, y = 2, z = 3}` allocates its three hash nodes once instead of growing 1, 2, 4.

**`table.create(narray, nhash)` presizes explicitly (5.5 only).** Use it when you know the final size but cannot write a constructor, such as for an array built in a loop or a record whose fields are set conditionally.

**Reuse beats rebuild.** A table you clear and refill keeps its parts (Section 2.9), so a scratch table reused every frame allocates nothing after the first.

```lua
-- Best of R runs each. Growing an array from {} versus preallocating it (table.create is 5.5 only).
local N, R = 1000000, 10
local function time(label, f)
  collectgarbage("collect")
  local best = math.huge
  for _ = 1, R do
    local t0 = os.clock(); f(); best = math.min(best, os.clock() - t0)
  end
  print(string.format("%-24s %5.1f ms", label, best * 1000))
end
time("grow from {}", function()
  local t = {}
  for i = 1, N do t[i] = i end
end)
if table.create then
  time("table.create(N)", function()
    local t = table.create(N)
    for i = 1, N do t[i] = i end
  end)
  time("table.create(0, 8)", function()   -- hash part for 8 fields, no array
    for _ = 1, N // 8 do
      local r = table.create(0, 8)
      r.a, r.b, r.c, r.d, r.e, r.f, r.g, r.h = 1, 2, 3, 4, 5, 6, 7, 8
    end
  end)
end
time("8 fields one by one", function()
  for _ = 1, N // 8 do
    local r = {}
    r.a, r.b, r.c, r.d, r.e, r.f, r.g, r.h = 1, 2, 3, 4, 5, 6, 7, 8
  end
end)
time("8 fields in constructor", function()
  for _ = 1, N // 8 do
    local r = {a = 1, b = 2, c = 3, d = 4, e = 5, f = 6, g = 7, h = 8}
  end
end)
```

Output (Lua 5.5):

```text
grow from {}               6.5 ms
table.create(N)            5.7 ms
table.create(0, 8)        25.0 ms
8 fields one by one       65.4 ms
8 fields in constructor   25.3 ms
```

Output (Lua 5.4):

```text
grow from {}               7.0 ms
8 fields one by one       40.9 ms
8 fields in constructor   19.0 ms
```

Each figure is the best of ten runs. They show where presizing pays and where it does not. For one large array, `table.create` made little difference: doubling amortises well, and the copying is a small share of the work. Small records are a different story. Assigning eight fields one at a time forces the hash part through sizes 1, 2, 4 and 8, three reallocations and three rehashes per record, and took roughly twice as long as the constructor or `table.create(0, 8)`. If your program creates many small tables, make sure they are born at their final size.

## 2.6 Choosing a layout for many objects

The cost model from Chapter 1 says a table costs about 50 bytes of header, 9 or 16 bytes per array slot and 24 bytes per hash node, rounded up to powers of two. For a handful of objects none of this matters. For a million it decides whether your data fits in a cache, or in memory at all.

```lua
-- One million 2D points, three layouts.
local N = 1000000
local function measure(label, build, sum)
  collectgarbage("collect")
  local before = collectgarbage("count")
  local data = build()
  collectgarbage("collect")
  local mb = (collectgarbage("count") - before) / 1024
  local s, best = 0, math.huge
  for _ = 1, 5 do                       -- best of five passes
    local t0 = os.clock(); s = sum(data); best = math.min(best, os.clock() - t0)
  end
  print(string.format("%-26s %6.1f MB   sum pass %4.0f ms", label, mb, best * 1000))
  return s
end

measure("records {x=, y=}", function()
  local pts = {}
  for i = 1, N do pts[i] = {x = i, y = -i} end
  return pts
end, function(pts)
  local s = 0
  for i = 1, #pts do local p = pts[i]; s = s + p.x + p.y end
  return s
end)

measure("pairs {x, y}", function()
  local pts = {}
  for i = 1, N do pts[i] = {i, -i} end
  return pts
end, function(pts)
  local s = 0
  for i = 1, #pts do local p = pts[i]; s = s + p[1] + p[2] end
  return s
end)

measure("two parallel arrays", function()
  local xs, ys = {}, {}
  for i = 1, N do xs[i] = i; ys[i] = -i end
  return {xs = xs, ys = ys}
end, function(d)
  local xs, ys, s = d.xs, d.ys, 0
  for i = 1, #xs do s = s + xs[i] + ys[i] end
  return s
end)
```

Output (Lua 5.5):

```text
records {x=, y=}            100.6 MB   sum pass   17 ms
pairs {x, y}                 75.8 MB   sum pass   12 ms
two parallel arrays          18.0 MB   sum pass    8 ms
```

Output (Lua 5.4):

```text
records {x=, y=}            115.2 MB   sum pass   24 ms
pairs {x, y}                 99.9 MB   sum pass   13 ms
two parallel arrays          32.0 MB   sum pass   14 ms
```

Three layouts of the same million points:

- **Records** (`{x = ..., y = ...}`) are the clearest code and the most expensive: a table header plus two hash nodes per point.
- **Pairs** (`{x, y}`) drop the hash part. The saving is larger in 5.5 because of its compact arrays.
- **Parallel arrays** (one array of all the x values, another of all the y values, sometimes called a *structure of arrays*) remove the per-point tables entirely. They used under a fifth of the memory of records in 5.5, and their summing loop was as fast as the others or faster, because it walks two dense arrays instead of following a million pointers. The timings move by a few milliseconds from run to run; the memory figures do not.

Parallel arrays cost clarity. You pass indices instead of objects, and adding a point means appending to every array. Use them where the numbers demand it: particles, tiles, simulation state, large datasets. Keep records everywhere else. Chapter 6 shows how to find out which parts of a program are the ones where it matters.

## 2.7 The length operator and borders

The manual defines `#t` for a table without a `__len` metamethod as **a border**: any non-negative integer *n* such that `t[n] ~= nil` and `t[n+1] == nil` (or *n* = 0 if `t[1]` is nil). A table with no holes in 1..*n* has exactly one border, *n*, and `#t` returns it. A table with holes has several borders, and `#t` may return any of them.

What `#t` actually does is a fast search, not a count. It looks at the end of the array part first; if that slot is non-nil and the hash part is empty, the answer is the array size. Otherwise it binary-searches the array part for a border, or probes the hash part with doubling indices and then binary-searches. Lua 5.5 adds the length hint stored in the array allocation: the last border found is remembered, and the next `#t` checks near it first, which makes the common `t[#t + 1] = v` pattern cheaper.

Because the search depends on the table's internal layout, the border you get from a table with holes depends on how the table was built and on the Lua version:

```lua
-- '#' returns a border: an index n where t[n] ~= nil and t[n+1] == nil.
-- When a table has holes, any border may be returned.
local a = {1, 2, nil, 4}
print("constructor with a hole:", #a)

local b = {}
b[1] = 1; b[2] = 2; b[4] = 4
print("assigned with a hole:   ", #b)

local c = {1, 2, 3, 4, 5, 6, 7, 8}
c[8] = nil; c[4] = nil
print("holes punched in:       ", #c)

local d = {n = 3, 10, 20, 30}
d[2] = nil
print("trust an explicit n:    ", d.n)
```

Output (Lua 5.5):

```text
constructor with a hole:	2
assigned with a hole:   	2
holes punched in:       	3
trust an explicit n:    	3
```

Output (Lua 5.4):

```text
constructor with a hole:	4
assigned with a hole:   	4
holes punched in:       	7
trust an explicit n:    	3
```

The same code gives different answers on 5.5 and 5.4, and both are correct by the definition. The lesson is the one the manual has always given: **`#` is only meaningful on a sequence.** If your data can contain nils, keep the count yourself, as `table.pack` does with its `n` field, and iterate with `for i = 1, t.n`.

## 2.8 Traversal

`pairs(t)` calls `next(t, k)` repeatedly. `next` finds the slot holding `k` (by index for array keys, by hashing for hash keys), then scans forward to the next non-empty slot: first through the rest of the array part, then through the node array. Two consequences:

1. **The order is the internal layout.** Array keys come first in index order; hash keys come in node order, which depends on hashes and insertion history. String hashes are seeded randomly per state, so the order of string keys can change from run to run. Never depend on it.
2. **You may assign to existing fields during traversal, including assigning nil.** The node stays in place, so `next` can still find its way forward. You must not add new keys: an insertion can trigger a rehash, the layout changes under the traversal, and `next` may skip keys, repeat them or raise "invalid key to 'next'".

Traversal speed follows from the mechanism. A numeric `for` over an array reads slots directly. `ipairs` makes a function call per element. `pairs` makes a call to `next` per element:

```lua
-- Best of R runs each. Traversal and append idioms over a 1,000,000-element array.
local N, R = 1000000, 10
local t = {}
for i = 1, N do t[i] = i end
local function time(label, f)
  local best = math.huge
  for _ = 1, R do
    local t0 = os.clock(); f(); best = math.min(best, os.clock() - t0)
  end
  print(string.format("%-26s %6.1f ms", label, best * 1000))
end
time("numeric for, #t once", function() local s = 0; for i = 1, #t do s = s + t[i] end end)
time("ipairs", function() local s = 0; for _, v in ipairs(t) do s = s + v end end)
time("pairs", function() local s = 0; for _, v in pairs(t) do s = s + v end end)
time("append with t[#t+1]", function() local a = {}; for i = 1, N do a[#a + 1] = i end end)
time("append with a counter", function() local a, n = {}, 0; for i = 1, N do n = n + 1; a[n] = i end end)
time("append with table.insert", function() local a = {}; for i = 1, N do table.insert(a, i) end end)
```

Output (Lua 5.5):

```text
numeric for, #t once          5.6 ms
ipairs                       14.4 ms
pairs                        17.6 ms
append with t[#t+1]          13.5 ms
append with a counter         8.5 ms
append with table.insert     28.6 ms
```

Output (Lua 5.4):

```text
numeric for, #t once          6.6 ms
ipairs                       15.1 ms
pairs                        16.1 ms
append with t[#t+1]          18.7 ms
append with a counter        10.6 ms
append with table.insert     34.5 ms
```

The numeric loop is two to three times faster than `ipairs` or `pairs`. For appending, a counter you keep yourself is about twice as fast as `t[#t + 1]`, which in turn beats `table.insert` (a C function call that also computes the length). These differences matter only in loops that run millions of times; in ordinary code, write whichever reads best.

## 2.9 Deletion does not shrink

Assigning nil frees a slot for reuse but never returns memory. A table shrinks only during a rehash, and a rehash happens only when an insertion finds the table full:

```lua
-- Deleting keys never shrinks a table's node array. The emptied slots are
-- reused by later insertions; the memory comes back only with a rehash or
-- when the table itself is dropped.
local N = 100000
local keys = {}
for i = 1, N do keys[i] = "k" .. i end         -- keep the key strings alive throughout
local function kb() collectgarbage("collect"); return collectgarbage("count") end
local base = kb()
local t = {}
for i = 1, N do t[keys[i]] = i end
print(string.format("%-25s %5.0f KB", "filled with " .. N .. " keys:", kb() - base))
for k in pairs(t) do t[k] = nil end           -- assigning nil during traversal is allowed
print(string.format("%-25s %5.0f KB", "all keys cleared:", kb() - base))
for i = 1, N do t[keys[i]] = -i end
print(string.format("%-25s %5.0f KB", "refilled (slots reused):", kb() - base))
t = {}
print(string.format("%-25s %5.0f KB", "replaced by a new table:", kb() - base))
```

Output:

```text
filled with 100000 keys:   3072 KB
all keys cleared:          3072 KB
refilled (slots reused):   3072 KB
replaced by a new table:      0 KB
```

The node array for 100,000 keys is 131,072 nodes of 24 bytes, exactly 3 MB, and it stays allocated after every key is removed. Refilling the table with the same number of keys reuses the emptied nodes and costs nothing extra. Only dropping the table returns the memory.

This is usually what you want: a cache or a work queue that fills and drains repeatedly settles at its peak size and stops allocating. It becomes a leak when a table balloons once (a burst of events, a level with thousands of entities) and then stays small for the rest of the program. The fix is to replace the table rather than clear it: `queue = {}` in place of a loop that nils every key.

## 2.10 Metamethod lookups and the flags cache

When Lua needs a metamethod such as `__index` or `__newindex` for a table, it looks in the table's metatable. That is a hash lookup on every miss, which would make field access on objects with metatables noticeably slower. To avoid it, every table has a `flags` byte, and when the table is used as a metatable, each bit records that a particular metamethod (`__index`, `__newindex`, `__gc`, `__mode`, `__len`, `__eq` and a few others) was looked up and found absent. The next lookup checks the bit and skips the hash probe. Any assignment to the metatable clears the cache.

The practical rule: a metatable that does *not* define `__index` or `__newindex` costs almost nothing on plain field access. A metatable that does define them costs a lookup on every miss, and an `__index` *function* costs a full function call. Chapter 12 measures the difference and shows how to keep class-heavy code fast.

## 2.11 Common mistakes

- **Using `#t` on data with holes.** The result depends on layout and version (Section 2.7). Keep an explicit count.
- **Adding keys during `pairs`.** Collect the new keys in a separate table and add them after the loop.
- **Filling arrays backwards or sparsely without reason.** Build arrays from 1 upwards when you can, or presize with `table.create`.
- **Creating millions of tiny records.** Each pays a 50-byte header and power-of-two hash rounding. Consider pairs or parallel arrays for bulk data.
- **Clearing a huge table to reuse it after a one-off spike.** It keeps its peak size forever. Replace it instead.
- **Relying on `pairs` order.** It changes with insertion history, table size and, for string keys, a per-run hash seed.

## 2.12 Summary

A table is an array part for keys 1..*n* plus a power-of-two hash part, a chained scatter table with Brent's variation that can fill completely before it grows. Lua resizes only on rehash, choosing the largest array size that would be more than half full and doubling as needed. Lua 5.5 stores arrays as separate payload and tag arrays at 9 bytes per slot instead of 16. Insertion order, presizing and data layout all change what your tables cost. `#` returns a border, which is unambiguous only for sequences, and deletion never shrinks a table by itself.

## Exercises

1. Using the measurement technique from Section 2.3, show the hash part growing as you add string-keyed fields to a table one at a time. At which field counts does memory jump, and by how much?
2. Write a function `layout(t)` that estimates how many of a table's integer keys would sit in its array part after a rehash, by applying the "more than half full" rule from Section 2.4 to the keys `pairs` returns. Test it on `{1, 2, 3}`, on a table with keys 1, 2, 4, 8, ..., 1024 and on a table with keys 1 to 100 plus key 1000.
3. A particle system stores each particle as `{x =, y =, vx =, vy =, life =}`. Rewrite it with parallel arrays, keeping an `add` and an `update(dt)` function, and remove dead particles by swapping the last particle into the dead one's place. Measure memory and update time for 200,000 particles in both versions.
4. Write `compact(t, n)` that removes the nil holes from an array with a known count `n`, preserving order, in place and in O(n), and returns the new count.
5. Explain why `for k in pairs(t) do t[k] = nil end` is safe but `for k, v in pairs(t) do t[k .. "_copy"] = v end` is not. Then write a correct version of the second loop.
