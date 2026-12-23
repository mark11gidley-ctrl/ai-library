# Advanced Lua: Internals, Performance and Embedding

Dec 22, 2026 · @Mark Gidley

*The sequel to The Lua Handbook. Every runnable example was run on Lua 5.5 and 5.4, and on LuaJIT 2.1 or Lua 5.1 where it says so.*

## Preface

*The Lua Handbook* taught you to write Lua well and to put it to work in games, tools and mods. This book is its sequel. It opens the machine: how Lua represents values, how tables and closures are laid out, what the virtual machine executes, how the garbage collector decides what to free, and how all of that shapes the speed and safety of the programs you write. Then it uses that knowledge to do the hard things well: profile and tune real code, use LuaJIT and its FFI, embed Lua in a C host that survives errors and hostile scripts, build sandboxes and domain-specific languages, and organise a large Lua codebase.

### What this book assumes

You have read *The Lua Handbook*, or you know the same ground: tables, metatables, closures, coroutines, modules, error handling, the standard library and a first taste of the C API. You can read C. *How Computers Work: A Practical Guide Through C* in this library covers the C this book uses.

Where the Handbook introduced a topic, this book starts where it stopped. The Handbook's Chapter 13 showed how to read a `luac -l` listing and measure memory; Chapter 4 here teaches the instruction set and what the compiler does with your code. The Handbook's Chapter 14 built a C module and a userdata type; Chapters 9 and 10 here cover error handling across the C boundary, coroutines and yields in C, memory limits, hot reloading and a host architecture that holds up in production. The Handbook's Chapter 16 built a mod loader with a restricted environment; Chapter 11 here takes sandboxing to the level a public mod platform needs, including instruction and memory budgets and a threat model.

### Which Lua

The current release is **Lua 5.5**. Version 5.5.0 shipped on 22 December 2025 and 5.5.1, the latest patch release, on 3 August 2026. Lua 5.4 reached its last release, 5.4.9, on 25 August 2026, and much software you will meet still embeds it. LuaJIT 2.1 remains the fastest Lua implementation and implements Lua 5.1 plus extensions. This book teaches Lua 5.5, marks every difference from 5.4, and gives LuaJIT two chapters of its own. Chapter 17 is a field guide to the differences between all of these.

Internals change between versions. When this book describes how something works inside, it describes Lua 5.5 (from the 5.5.1 source) unless it says otherwise, and it points out where 5.4 does it differently.

### How the examples were checked

Every Lua listing that can run in a plain interpreter, in every chapter and in the exercise solutions, was run while the book was written, and every `Output:` box shows what the interpreter printed. The interpreters were:

- **Lua 5.5**, the runtime bundled in the lupa 2.9 package;
- **Lua 5.4.6**, the standalone interpreter, and `luac` 5.4.6 for bytecode listings;
- **LuaJIT 2.1** (build 2.1.1703358377) for Chapters 7 and 8 and wherever a listing says so;
- **Lua 5.1.5** for the portability examples in Chapter 17.

Most listings ran on both 5.5 and 5.4. Where the two printed different output, the box is labelled with the version it shows, and the text explains the difference. Timings and memory figures came from one ordinary cloud machine (x86-64, Linux); yours will differ, but the ratios between them are what matter.

The C listings were compiled with GCC 13.3 against the Lua 5.4.6 and LuaJIT 2.1 headers and run. The Lua 5.5 C API is the same for everything those listings use, except for the few calls Chapter 9 names, and the text shows the 5.5 form of each. A small number of listings cannot run in a plain interpreter, for example because they need LuaRocks to reach the network or a game engine; each one says "not run" in its first line.

### How to read it

The book has four parts.

1. **Inside Lua (Chapters 1 to 5):** values, tables, closures, the virtual machine and the garbage collector.
2. **Speed (Chapters 6 to 8):** profiling and performance engineering, then LuaJIT's tracing compiler and its FFI.
3. **Lua and its host (Chapters 9 to 11):** the C API in depth, a real embedding architecture, and sandboxing.
4. **Building with Lua (Chapters 12 to 18):** metaprogramming, DSLs, coroutine concurrency, error and resource management, large codebases, portability, and a capstone.

Part 1 is the foundation for everything after it. Parts 2, 3 and 4 can be read in any order once you have it.

Each chapter ends with exercises. Appendix A has full, tested solutions. Try each exercise before reading its solution.

### The running project: Lantern

Through the book you build pieces of **Lantern**, a small game-scripting runtime: a C host that loads Lua scripts for game entities, runs them in sandboxes with time and memory budgets, schedules their coroutines, reloads them while the game runs, and exposes an event language to designers. The profiler comes from Chapter 6, the C binding layer from Chapter 9, the host core from Chapter 10, the sandbox from Chapter 11, the event DSL from Chapter 13, the scheduler from Chapter 14, and the test suite from Chapter 16. Chapter 18 assembles them and adds what is missing.

### Conventions

- Code is in monospace. A line `Output:` followed by a box shows exactly what the code printed.
- `-->` in a comment shows the value an expression produces.
- "5.5 only" marks a feature that Lua 5.4 lacks. "5.4" alone marks behaviour that changed in 5.5.
- Memory addresses in output are replaced with `0x...` where they would differ on every run.

## Chapter 1: The Value Model Under the Hood

Every Lua value, whether a number, a string, a table or a function, travels through the interpreter in the same 16-byte box. Knowing what is in that box explains why integer and float keys collide, why string comparison is usually one pointer comparison, why a table costs more than you think, and why the C API looks the way it does. This chapter opens the box.

### 1.1 Why internals matter to a working programmer

You can write good Lua without reading its source. You cannot write fast Lua, safe embeddings or correct C bindings without a model of what the source does. Three situations come up again and again:

1. **A performance question.** "Is a table of 10,000 small records too big?" "Why did this loop allocate?" You answer these with a cost model: how big each object is, what each operation allocates, what the garbage collector has to trace.
2. **A C boundary.** Every C API call manipulates the same values the VM does. When a C function returns a string that later vanishes, or a userdata is collected while C still holds a pointer, the cause is in the value model.
3. **A surprising result.** `t[1]` and `t[1.0]` are the same slot. `#t` gives an answer you did not expect. A string compares equal to another built a different way. Each of these is the value model showing through.

The source of Lua 5.5 is about 30,000 lines of portable C. This book quotes it sparingly and explains the ideas, so you do not need it open. If you want to read along, the files that matter for this chapter are `lobject.h` (value representation), `lstring.c` (strings) and `ltable.c` (tables, next chapter).

### 1.2 The tagged value

Inside the interpreter a Lua value is a `TValue`: a union holding the payload, plus a one-byte tag that says what the payload is.

```c
/* Simplified from lobject.h (Lua 5.5) */
typedef union Value {
  struct GCObject *gc;    /* collectable objects: strings, tables, closures, ... */
  void *p;                /* light userdata */
  lua_CFunction f;        /* light C function */
  lua_Integer i;          /* integer numbers */
  lua_Number n;           /* float numbers */
} Value;

typedef struct TValue {
  Value value_;
  lu_byte tt_;            /* type tag */
} TValue;
```

On a 64-bit machine the union is 8 bytes and the tag pads out to another 8, so a `TValue` is 16 bytes. Every stack slot, every table array slot, every upvalue and every constant is one of these.

The tag packs three things into one byte:

| Bits | Meaning | Example |
| --- | --- | --- |
| 0 to 3 | the basic type, as `type()` reports it | `LUA_TNUMBER` = 3 |
| 4 to 5 | the variant within that type | integer or float; short or long string |
| 6 | "collectable": the payload is a pointer the GC must trace | set for tables, clear for numbers |

The variants are where the interesting behaviour lives. Lua has eight types, but more than eight kinds of value:

| `type()` | Variants inside | Collectable? |
| --- | --- | --- |
| `nil` | nil, empty slot, absent key | no |
| `boolean` | false, true (two tags, no payload) | no |
| `number` | integer, float | no |
| `string` | short string, long string | yes |
| `function` | Lua closure, C closure, light C function | closures yes, light C function no |
| `userdata` | full userdata, light userdata | full yes, light no |
| `table` | table | yes |
| `thread` | coroutine | yes |

Booleans have two tags, one for false and one for true, so testing truthiness is a tag comparison and nothing else. Nil also has variants that you never see from Lua: an "empty" marker used inside tables and an "absent key" marker used as a sentinel during lookups. They all behave as `nil` to your code.

You can watch some of the variants from Lua itself:

```lua
-- One type name, several internal variants
local samples = { 42, 42.0, "short", string.rep("x", 60), print,
                  function() end, {}, coroutine.create(function() end) }
for _, v in ipairs(samples) do
  local sub = ""
  if type(v) == "number" then sub = math.type(v) end
  local shown = type(v) == "string" and (#v .. " bytes") or tostring(v):gsub("0x%x+", "0x...")
  print(string.format("%-9s %-8s %s", type(v), sub, shown))
end
```

Output:

```text
number    integer  42
number    float    42.0
string             5 bytes
string             60 bytes
function           function: 0x...
function           function: 0x...
table              table: 0x...
thread             thread: 0x...
```

`math.type` exposes the number variant directly. The string variant is invisible from Lua, but its effects are not, as Section 1.5 shows. The difference between the two `function` values (`print` is a light C function, the anonymous function is a Lua closure) is visible from the C API and from `debug.getinfo(f).what`, which reports `"C"` or `"Lua"`.

### 1.3 Numbers: two variants, one type

Since 5.3, a Lua number is either a 64-bit integer or a 64-bit float, and the tag says which. Arithmetic keeps integers as integers where it can (`+`, `-`, `*`, `//`, `%` on two integers give an integer, with wraparound on overflow) and produces floats for `/` and `^` and whenever a float is involved.

The two variants are equal when they hold the same mathematical value (`1 == 1.0` is true), and this has a consequence for tables that surprises people: **a float key with an integral value is converted to an integer key before it is stored or looked up.**

```lua
local t = {}
t[1] = "integer key"
t[1.0] = "float key with an integral value"
t[2^53] = "big float"
print(t[1])                 -- the float 1.0 was normalised to the integer 1
print(math.type(next(t)))   -- keys are stored as integers when they can be
print(t[2^53] == t[math.tointeger(2^53)])
t[-0.0] = "negative zero"
print(t[0])                 -- -0.0 == 0, and it normalises to integer 0
local ok, err = pcall(function() t[0/0] = true end)
print(ok, err)
```

Output:

```text
float key with an integral value
integer
true
negative zero
false	keys.lua:10: table index is NaN
```

Four rules come out of that listing, and all four come from one function in `ltable.c` that normalises keys:

1. A float key that has an exact integer value becomes that integer. `t[1.0]` and `t[1]` are the same slot, which is why the second assignment overwrote the first.
2. `-0.0` becomes the integer `0`.
3. `2^53` is a float, but it converts exactly to an integer, so it is stored as one.
4. NaN cannot be a key at all, because NaN is not equal to itself and could never be found again. Storing it raises an error; reading `t[0/0]` simply returns nil.

The normalisation matters for performance as well as correctness. Integer keys from 1 to n can live in the table's array part (Chapter 2), which is far cheaper than the hash part. Keys computed with `/`, such as `t[n/2]`, are floats; they still land in the array part when they are integral, but each one pays for a float-to-integer conversion on every access. Use `//` when you mean integer division.

### 1.4 What lives inside the box, and what lives outside

Numbers, booleans, nil, light userdata and light C functions fit entirely inside the `TValue`. Copying one copies the value. Creating one allocates nothing. This is why integer arithmetic in a tight loop produces no garbage at all.

Everything else (strings, tables, closures, full userdata, coroutines) lives on the heap. The `TValue` holds a pointer to a `GCObject`, and every heap object starts with the same small header:

```c
/* Simplified from lobject.h */
#define CommonHeader  struct GCObject *next; lu_byte tt; lu_byte marked
```

`next` links every object into the collector's lists; `tt` repeats the type tag; `marked` holds the colour bits and age the garbage collector uses (Chapter 5). Assigning a table to a variable copies the pointer, which is why tables have reference semantics and why `a == b` for two tables compares identity, not contents.

You can measure what heap objects cost. `collectgarbage("count")` returns the bytes Lua has allocated, in kilobytes, so the difference before and after creating many objects, divided by the count, is the cost of one:

```lua
-- How many bytes does an object cost? Measure, don't guess.
local function cost(make, n)
  n = n or 10000
  local keep = {}
  collectgarbage("collect"); collectgarbage("stop")
  local before = collectgarbage("count")
  for i = 1, n do keep[i] = make(i) end
  local after = collectgarbage("count")
  collectgarbage("restart")
  -- subtract the 'keep' array itself (measured separately)
  return (after - before) * 1024 / n
end

local base = cost(function() return true end)       -- cost of the keep array slot
local function show(label, make)
  print(string.format("%-34s %7.1f bytes", label, cost(make) - base))
end

print(_VERSION)
show("empty table {}",            function() return {} end)
show("table with 4 array items",  function() return {1, 2, 3, 4} end)
show("table with 4 hash fields",  function() return {a=1, b=2, c=3, d=4} end)
show("closure, no upvalues",      function() return function() end end)
show("closure, 1 upvalue",        function(i) return function() return i end end)
show("short string (unique)",     function(i) return "k" .. i end)
show("coroutine",                 function() return coroutine.create(print) end)
```

Output (Lua 5.5):

```text
Lua 5.5
empty table {}                        48.0 bytes
table with 4 array items              88.0 bytes
table with 4 hash fields             144.0 bytes
closure, no upvalues                  32.0 bytes
closure, 1 upvalue                    80.0 bytes
short string (unique)                 84.6 bytes
coroutine                            936.0 bytes
```

Output (Lua 5.4):

```text
Lua 5.4
empty table {}                        56.0 bytes
table with 4 array items             120.0 bytes
table with 4 hash fields             152.0 bytes
closure, no upvalues                  32.0 bytes
closure, 1 upvalue                    80.0 bytes
short string (unique)                 84.8 bytes
coroutine                            928.0 bytes
```

Read the numbers as a cost model, not as constants. A few things stand out:

- **An empty table costs about 50 bytes before you put anything in it.** A million small records cost tens of megabytes in headers alone. Chapter 2 shows how to pack such data more densely.
- **Array items are cheaper than hash fields.** Four array items cost 40 bytes in 5.5 (an array slot is 9 bytes there, as Section 2.3 explains) and 64 bytes in 5.4 (16 bytes per slot). Four hash fields cost about 100 bytes in both, because every hash node holds a key and a value plus a link.
- **A closure with an upvalue is much more than a closure without.** The extra 48 bytes is the closure's pointer to its upvalue plus the separate `UpVal` object that holds the captured variable (Chapter 3).
- **Strings carry a header too.** A short string of a few characters costs about 30 bytes plus its characters; the figure above also includes a table slot to keep it alive and the cost of building it.
- **A coroutine costs almost a kilobyte**, mostly its initial stack. Ten thousand idle coroutines are about 9 MB. That is affordable, but it is not free; Chapter 14 shows when to pool them.

### 1.5 Strings: short, long and interned

Lua strings are immutable byte arrays with a length; they may contain any bytes, including zeros. Internally there are two variants, split at a length limit set by `LUAI_MAXSHORTLEN`, which is 40 bytes in both 5.4 and 5.5.

**Short strings** (40 bytes or fewer) are **interned**. When Lua creates a short string, it hashes the bytes and looks the result up in a global string table. If an identical string already exists, Lua returns the existing object instead of making a new one. So there is never more than one copy of a given short string in a Lua state, and:

- comparing two short strings for equality is a pointer comparison;
- a short string used as a table key carries its hash precomputed, so lookup by field name is fast;
- every identifier, field name and short literal in your program is one of these.

**Long strings** (over 40 bytes) are not interned. Creating one copies the bytes into a new object without touching the string table. Comparing two long strings compares their lengths and then their bytes. Their hash is computed only if they are used as a table key, and then cached.

```lua
-- Short strings are interned: building the same short string twice gives one object.
local a = "hello" .. "!"          -- Lua does not fold this; it runs when the line runs
local b = table.concat({"hel", "lo!"})
print(a == b, string.format("%p", a) == string.format("%p", b))

-- Long strings (over 40 bytes) are not interned on creation.
local long1 = string.rep("ab", 30)
local long2 = string.rep("ab", 30)
print(long1 == long2, string.format("%p", long1) == string.format("%p", long2))
```

Output:

```text
true	true
true	false
```

The `%p` format (5.4 and later) prints the address of the object behind a value. The two short strings built in different ways are one object; the two long strings are equal in content but separate objects. Your program cannot tell the difference except through `%p`, but the costs differ:

- Building a short string always pays for a hash and a string-table probe, even if the string is used once and thrown away. This is why a loop that builds many unique short keys (`"enemy" .. i`) is slower than one that uses integer keys.
- Building a long string pays only for the copy, but every equality test may compare bytes.
- The string table grows and shrinks with the number of live short strings. A program that churns through millions of unique short strings spends real time resizing it and real collector time freeing the dead ones.

Two practical rules follow. First, prefer integer keys or reused field names over keys you build by concatenation. Second, when you need a unique identifier, a table (whose identity is its address) is cheaper than a string you build.

#### External strings (5.5 only)

Lua 5.5 adds **external strings**: a C program can hand Lua a string whose bytes live in memory Lua does not manage, with `lua_pushexternalstring`, and supply a function that frees the memory when the string is collected. Lua uses this itself when it loads precompiled binary chunks: string constants can point straight into the loaded buffer instead of being copied. To Lua code an external string is an ordinary long string. Chapter 9 shows the API.

### 1.6 Identity, equality and hashing

Lua's `==` follows simple rules that the value model makes obvious:

| Values | `==` compares |
| --- | --- |
| numbers | mathematical value (integer and float can be equal) |
| short strings | pointers (interned, so this is exact) |
| long strings | length, then bytes |
| booleans, nil | tags |
| light userdata, light C functions | the pointer |
| tables, full userdata | identity, unless both share an `__eq` metamethod |
| closures, coroutines | identity |

Table keys use raw equality (no `__eq`), and the table hashes each key by its variant: integers by value, floats by their bits after normalisation, short strings by their cached hash, long strings by a hash computed once and cached, and objects by their address. This last point matters in Chapter 2: using tables as keys is fast and safe, because their address never changes while they are alive. Lua's collector does not move objects.

### 1.7 Light userdata, full userdata and the boundary with C

Two value kinds exist mainly for C:

- **Light userdata** is a bare C pointer in the `TValue`. It has no metatable of its own (all light userdata share one), no memory managed by Lua, and no way to know when Lua stops using it. It is perfect as a unique key (for example, the address of a static C variable used as a registry key) and dangerous as a handle to memory, because nothing tells C when Lua is done.
- **Full userdata** is a block of memory Lua allocates and collects, with a metatable, optional user values (Lua values attached to it) and an optional `__gc` finalizer. This is how C types such as file handles appear in Lua.

Chapter 9 builds both carefully. For now, note that the choice is a question of ownership. If C owns the memory, Lua must never outlive it; if Lua owns it, C must never keep a pointer past the userdata's collection.

### 1.8 A cost model you can carry in your head

Pull the chapter together into rules of thumb for 64-bit Lua 5.5:

| Thing | Approximate cost |
| --- | --- |
| integer, float, boolean, nil in a variable | 0 bytes extra (inside the 16-byte slot) |
| array slot in a table | 9 bytes (5.5), 16 bytes (5.4) |
| hash field in a table | about 24 to 32 bytes, plus growth slack |
| empty table | about 50 bytes |
| short string | about 30 bytes plus its length, shared if repeated |
| closure | 32 bytes plus 8 per upvalue, plus about 40 per newly captured variable |
| coroutine | about 1 KB |

And the rules of behaviour:

1. Integral float keys become integer keys; NaN cannot be a key.
2. Short strings are unique; equality and hashing are cheap. Building one costs a hash.
3. Assignment copies the box. For heap objects the box holds a pointer, so assignment shares.
4. Objects never move, so their address is a stable identity.

### 1.9 Common mistakes

- **Using `/` for indices.** `t[#t/2]` works when the result is integral but pays a conversion each time, and silently produces a hash key such as `2.5` when it is not. Use `//`.
- **Assuming `tostring(t)` is a stable identifier across runs.** It is the address, which changes from run to run and can be reused after the object is collected. Use your own counters for persistent IDs.
- **Building string keys to emulate structs.** `data["x" .. i]` interns a new string per key; `data.x[i]` with a nested array does not.
- **Holding a C pointer to Lua memory past the value's lifetime.** A pointer from `lua_tostring` is valid only while the string is reachable from Lua. Chapter 9 shows how to keep it alive.
- **Treating `collectgarbage("count")` as exact.** It counts bytes requested from the allocator, not what the operating system reports, and it includes garbage not yet collected. Collect before measuring, and measure many objects, not one.

### 1.10 Summary

A Lua value is a 16-byte tagged box. Numbers, booleans, nil and light pointers live inside it; everything else is a pointer to a heap object with a common header. Numbers come in integer and float variants that compare equal and normalise as table keys. Strings come in interned short and uninterned long variants split at 40 bytes. Identity, equality and hashing all follow from these representations, and so does a cost model you can use to predict the memory and speed of your code before you measure it.

### Exercises

1. Write a function `variant(v)` that returns a string naming the internal variant of any value: `"integer"`, `"float"`, `"Lua function"`, `"C function"`, `"table"` and so on. Use only the standard library.
2. Predict, then check, the number of entries in `t` after `t = {}; t[1] = 1; t[1.0] = 2; t["1"] = 3; t[2^0] = 4`. Explain each step.
3. Measure the cost of a table holding `{x = 1.5, y = 2.5}` against an array `{1.5, 2.5}` in both Lua 5.5 and 5.4, using the `cost` function from Section 1.4. Which layout would you use for a million 2D points, and why?
4. Write a loop that creates one million strings of the form `"id" .. i` and measure how long it takes, then the same loop with strings 50 bytes long. Explain the difference using Section 1.5.
5. Show, with `%p`, that a string literal and the same string produced by `string.format` are the same object when short, and different objects when long.

## Chapter 2: Tables Inside Out

A Lua table is two data structures sharing one object: a dense array for integer keys from 1 upwards, and a hash table for everything else. Lua moves keys between the two automatically, which is why tables feel like one simple thing. This chapter shows how the two parts are built, when Lua resizes them, what that costs, and how to lay out your data so that the machinery works for you rather than against you.

### 2.1 Two parts in one object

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

### 2.2 The hash part: chained scatter with Brent's variation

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

### 2.3 The array part, and the 5.5 compact layout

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

### 2.4 Rehash: how Lua decides the sizes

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

### 2.5 Building tables efficiently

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

### 2.6 Choosing a layout for many objects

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

### 2.7 The length operator and borders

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

### 2.8 Traversal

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

### 2.9 Deletion does not shrink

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

### 2.10 Metamethod lookups and the flags cache

When Lua needs a metamethod such as `__index` or `__newindex` for a table, it looks in the table's metatable. That is a hash lookup on every miss, which would make field access on objects with metatables noticeably slower. To avoid it, every table has a `flags` byte, and when the table is used as a metatable, each bit records that a particular metamethod (`__index`, `__newindex`, `__gc`, `__mode`, `__len`, `__eq` and a few others) was looked up and found absent. The next lookup checks the bit and skips the hash probe. Any assignment to the metatable clears the cache.

The practical rule: a metatable that does *not* define `__index` or `__newindex` costs almost nothing on plain field access. A metatable that does define them costs a lookup on every miss, and an `__index` *function* costs a full function call. Chapter 12 measures the difference and shows how to keep class-heavy code fast.

### 2.11 Common mistakes

- **Using `#t` on data with holes.** The result depends on layout and version (Section 2.7). Keep an explicit count.
- **Adding keys during `pairs`.** Collect the new keys in a separate table and add them after the loop.
- **Filling arrays backwards or sparsely without reason.** Build arrays from 1 upwards when you can, or presize with `table.create`.
- **Creating millions of tiny records.** Each pays a 50-byte header and power-of-two hash rounding. Consider pairs or parallel arrays for bulk data.
- **Clearing a huge table to reuse it after a one-off spike.** It keeps its peak size forever. Replace it instead.
- **Relying on `pairs` order.** It changes with insertion history, table size and, for string keys, a per-run hash seed.

### 2.12 Summary

A table is an array part for keys 1..*n* plus a power-of-two hash part, a chained scatter table with Brent's variation that can fill completely before it grows. Lua resizes only on rehash, choosing the largest array size that would be more than half full and doubling as needed. Lua 5.5 stores arrays as separate payload and tag arrays at 9 bytes per slot instead of 16. Insertion order, presizing and data layout all change what your tables cost. `#` returns a border, which is unambiguous only for sequences, and deletion never shrinks a table by itself.

### Exercises

1. Using the measurement technique from Section 2.3, show the hash part growing as you add string-keyed fields to a table one at a time. At which field counts does memory jump, and by how much?
2. Write a function `layout(t)` that estimates how many of a table's integer keys would sit in its array part after a rehash, by applying the "more than half full" rule from Section 2.4 to the keys `pairs` returns. Test it on `{1, 2, 3}`, on a table with keys 1, 2, 4, 8, ..., 1024 and on a table with keys 1 to 100 plus key 1000.
3. A particle system stores each particle as `{x =, y =, vx =, vy =, life =}`. Rewrite it with parallel arrays, keeping an `add` and an `update(dt)` function, and remove dead particles by swapping the last particle into the dead one's place. Measure memory and update time for 200,000 particles in both versions.
4. Write `compact(t, n)` that removes the nil holes from an array with a known count `n`, preserving order, in place and in O(n), and returns the new count.
5. Explain why `for k in pairs(t) do t[k] = nil end` is safe but `for k, v in pairs(t) do t[k .. "_copy"] = v end` is not. Then write a correct version of the second loop.

## Chapter 3: Functions, Closures and Upvalues

A Lua function value is not code. It is a small object, a **closure**, that pairs shared, immutable code with the variables that code captured. Understanding the split between the two, and the clever trick Lua uses to let closures share variables that may still be living on the stack, explains closure costs, loop-capture bugs, how globals work, and why `load` can give a chunk any environment you like.

### 3.1 Prototypes and closures

When Lua compiles a chunk, it produces a tree of **function prototypes**, one per `function` in the source. A prototype holds everything that is the same for every instance of that function:

```c
/* Simplified from lobject.h */
typedef struct Proto {
  CommonHeader;
  lu_byte numparams;      /* number of fixed parameters */
  lu_byte flag;           /* vararg and other flags */
  lu_byte maxstacksize;   /* registers needed by this function */
  int sizecode, sizek, sizep, sizeupvalues;
  Instruction *code;      /* the bytecode */
  TValue *k;              /* constants used by the function */
  struct Proto **p;       /* prototypes of nested functions */
  Upvaldesc *upvalues;    /* where each upvalue comes from */
  /* ... plus debug information: line numbers, local names, source ... */
} Proto;
```

Executing a `function ... end` expression does not compile anything. It runs one instruction, `CLOSURE`, which allocates a **closure**: a pointer to the prototype plus one pointer per upvalue.

```c
typedef struct LClosure {
  ClosureHeader;          /* CommonHeader + number of upvalues + gclist */
  struct Proto *p;
  UpVal *upvals[1];       /* really 'nupvalues' entries */
} LClosure;
```

Every closure made from the same `function` expression shares its prototype, its bytecode and its constants. What differs is only the upvalue array. That is why a closure is cheap in memory (Chapter 1 measured 32 bytes with no upvalues) and why creating one still costs an allocation and later a collection.

The cost shows up when closures are created in hot loops:

```lua
-- Creating closures inside a hot loop allocates; hoisting them does not.
local N = 2000000
local function best(f)
  local b = math.huge
  for _ = 1, 5 do local t0 = os.clock(); f(); b = math.min(b, os.clock() - t0) end
  return b * 1000
end
local data = {}
for i = 1, 1000 do data[i] = i end

local function apply(f, x) return f(x) end

local inner = best(function()
  local s = 0
  for i = 1, N do
    s = s + apply(function(x) return x * 2 end, i)          -- new closure each time
  end
end)
local captured = best(function()
  local s, k = 0, 3
  for i = 1, N do
    s = s + apply(function(x) return x * k end, i)          -- new closure + upvalue each time
  end
end)
local hoisted = best(function()
  local s = 0
  local double = function(x) return x * 2 end               -- one closure
  for i = 1, N do s = s + apply(double, i) end
end)
local inline = best(function()
  local s = 0
  for i = 1, N do s = s + i * 2 end
end)
print(string.format("closure per iteration      %6.1f ms", inner))
print(string.format("closure + upvalue per iter %6.1f ms", captured))
print(string.format("one hoisted closure        %6.1f ms", hoisted))
print(string.format("no call at all             %6.1f ms", inline))
```

Output (Lua 5.5):

```text
closure per iteration       101.8 ms
closure + upvalue per iter  118.0 ms
one hoisted closure          67.9 ms
no call at all               15.8 ms
```

Output (Lua 5.4):

```text
closure per iteration       117.8 ms
closure + upvalue per iter  153.7 ms
one hoisted closure          73.5 ms
no call at all               17.9 ms
```

Calling through a function value costs something even when the function is reused (compare the hoisted closure with no call at all), and creating a fresh closure on every iteration roughly doubles that cost again, because each iteration allocates an object that the collector must later free. When a callback does not depend on the loop's variables, create it once outside the loop.

### 3.2 Upvalues: open and closed

An inner function can use the local variables of the functions around it. Those variables are its **upvalues**. The difficulty is that a local variable lives in a register on the Lua stack, and the stack frame disappears when its function returns, but a closure that captured the variable may live on.

Lua solves this with `UpVal` objects that change representation during their life:

```c
/* Simplified from lfunc.h / lobject.h */
typedef struct UpVal {
  CommonHeader;
  union {
    TValue *p;            /* points to the variable: on the stack, or to 'value' below */
  } v;
  union {
    struct {              /* while open: links in the list of open upvalues */
      struct UpVal *next;
      struct UpVal **previous;
    } open;
    TValue value;         /* once closed: the variable itself lives here */
  } u;
} UpVal;
```

1. **Open.** When a closure captures a variable that is still on the stack, the `UpVal` points at the stack slot. Reads and writes through the closure go to the same slot the enclosing function uses, so both see every change. Each thread keeps a list of its open upvalues, sorted by stack position, and a variable captured by several closures gets exactly one `UpVal`, found by searching that list.
2. **Closed.** When the variable goes out of scope (its block ends or its function returns), Lua copies the value into the `UpVal`'s own `value` field and repoints `v.p` at it. From then on the closures share the variable through the `UpVal`, and nobody else can reach it.

Closing happens at the instruction level: when a block that declared captured variables exits, the compiler emits a `CLOSE` instruction (or folds the work into `RETURN`). That is the only cost captured variables add to code that does not use them through closures.

Sharing is visible from Lua with `debug.upvalueid`, which returns a unique identity for the `UpVal` object behind a closure's upvalue:

```lua
-- Two closures created in the same scope share one upvalue.
local function counter()
  local n = 0
  local function inc() n = n + 1; return n end
  local function get() return n end
  return inc, get
end
local inc, get = counter()
inc(); inc()
print("get() sees", get())
print("same upvalue object:", debug.upvalueid(inc, 1) == debug.upvalueid(get, 1))

-- Each call of counter() makes a fresh variable, so a fresh upvalue.
local inc2 = counter()
print("different counters share?", debug.upvalueid(inc, 1) == debug.upvalueid(inc2, 1))
```

Output:

```text
get() sees	2
same upvalue object:	true
different counters share?	false
```

`inc` and `get` captured the same `n`, so they share one `UpVal`. A second call of `counter` creates a new `n` and therefore a new `UpVal`.

### 3.3 Loop variables and the capture trap

Because closures capture variables, not values, the question "which variable?" matters. Lua's numeric and generic `for` loops create a **fresh control variable for each iteration**, so closures created in different iterations see different variables. A variable declared outside the loop is one variable for the whole loop:

```lua
-- A for loop creates a fresh control variable on every iteration...
local fs = {}
for i = 1, 3 do fs[#fs + 1] = function() return i end end
print(fs[1](), fs[2](), fs[3]())

-- ...but a variable declared outside the loop is one variable, shared by all.
local gs, j = {}, 0
while j < 3 do
  j = j + 1
  gs[#gs + 1] = function() return j end
end
print(gs[1](), gs[2](), gs[3]())

-- The fix: a local inside the loop body is fresh each iteration.
local hs, k = {}, 0
while k < 3 do
  k = k + 1
  local mine = k
  hs[#hs + 1] = function() return mine end
end
print(hs[1](), hs[2](), hs[3]())
```

Output:

```text
1	2	3
3	3	3
1	2	3
```

The middle loop is the classic bug: three closures, one variable, three copies of its final value. The fix is the third loop: declare a local inside the body, which is fresh on each iteration because the block is entered anew each time.

#### Read-only loop variables (5.5 only)

Lua 5.5 makes `for` control variables read-only. Assigning to one is a compile-time error, which rules out a class of bugs where code changed a loop counter and expected the loop to notice (it never did):

```lua
-- Lua 5.5: for-loop control variables are read-only.
for _, src in ipairs{ "for i = 1, 3 do i = i * 2 end",
                      "for k, v in pairs({}) do k = nil end" } do
  local f, err = load(src)
  print(f and "compiles" or err)
end
-- The usual fix: copy into a local you may change.
for i = 1, 3 do
  local step = i
  step = step * 2
  io.write(step, " ")
end
print()
```

Output (Lua 5.5):

```text
[string "for i = 1, 3 do i = i * 2 end"]:1: attempt to assign to const variable 'i'
[string "for k, v in pairs({}) do k = nil end"]:1: attempt to assign to const variable 'k'
2 4 6 
```

Output (Lua 5.4):

```text
compiles
compiles
2 4 6 
```

In 5.4 both chunks compile, and the assignment changes only the copy of the counter that the body sees. When porting code to 5.5, these errors are the most common thing you will fix; copy the variable into a local, as the last loop shows.

### 3.4 `_ENV`: globals are an upvalue

Lua has no global variables in its implementation. The compiler translates every free name `x` into `_ENV.x`, and every chunk is compiled as a vararg function with exactly one upvalue, named `_ENV`. When `load` creates the chunk's closure, it sets that upvalue to the global table unless you pass a different table as the fourth argument:

```lua
-- Globals are fields of _ENV, and _ENV is the first upvalue of every chunk.
local chunk = load("x = 10; return y")
local name, value = debug.getupvalue(chunk, 1)
print(name, value == _ENV)                 -- upvalue 1 is _ENV, the global table

local sandbox = { y = "from the sandbox" }
local chunk2 = load("x = 10; return y", "demo", "t", sandbox)
print(chunk2(), sandbox.x, rawget(_G, "x"))

-- debug.setupvalue can swap the environment of an existing function.
local chunk3 = load("return who")
debug.setupvalue(chunk3, 1, { who = "a second environment" })
print(chunk3())
```

Output:

```text
_ENV	true
from the sandbox	10	nil
a second environment
```

Three consequences follow, and Chapter 11 builds a sandbox on all of them:

1. **`load(src, name, mode, env)` controls what the chunk can see.** The chunk's globals are fields of `env`, and nothing else.
2. **The environment is fixed per closure, not per call.** Functions defined inside the chunk inherit `_ENV` as an upvalue of their own, so they keep the environment after the chunk returns.
3. **`debug.setupvalue(f, 1, t)` swaps the environment of a chunk after the fact**, and `local _ENV = t` inside code changes the environment for the rest of a block. Both are ordinary upvalue and local-variable operations; there is no special mechanism.

Global access is also why locals are faster than globals. Reading a global is `GETTABUP`: fetch the `_ENV` upvalue, then do a hash lookup with a constant string key. Reading a local is a register access, often no instruction at all. Chapter 4 shows both in bytecode.

### 3.5 Rewiring upvalues

The debug library can also make one closure's upvalue refer to another closure's `UpVal`, which is how tools such as hot-reloaders (Chapter 10) transplant state from an old function into a new one:

```lua
-- debug.upvaluejoin makes one closure's upvalue refer to another's.
local function make(v) return function() return v end end
local a, b = make("A"), make("B")
print(a(), b())
debug.upvaluejoin(b, 1, a, 1)   -- b's upvalue 1 now is a's upvalue 1
print(a(), b())
```

Output:

```text
A	B
A	A
```

After `upvaluejoin`, `b` reads `a`'s variable. Use this sparingly: it breaks the reasoning that a closure's upvalues come from its lexical scope, and it is part of the debug library, which sandboxes must not expose.

### 3.6 Varargs

A vararg function receives its extra arguments in a special area just below its stack frame, not in a table. Expressions that use `...` copy values from that area onto the stack. Three common ways to loop over them have very different costs:

```lua
-- Three ways to walk the arguments of a variadic function.
local function count_select(...)
  local s = 0
  for i = 1, select("#", ...) do s = s + (select(i, ...)) end   -- O(n^2) overall
  return s
end
local function count_pack(...)
  local t = table.pack(...)                                      -- one table
  local s = 0
  for i = 1, t.n do s = s + t[i] end
  return s
end
local function count_ipairs(...)
  local s = 0
  for _, v in ipairs({...}) do s = s + v end                     -- stops at a nil!
  return s
end
local args = {}
for i = 1, 200 do args[i] = i end
local function best(f)
  local b = math.huge
  for _ = 1, 5 do
    local t0 = os.clock()
    for _ = 1, 2000 do f(table.unpack(args)) end
    b = math.min(b, os.clock() - t0)
  end
  return b * 1000
end
print(string.format("select loop   %6.1f ms", best(count_select)))
print(string.format("table.pack    %6.1f ms", best(count_pack)))
print(string.format("{...} ipairs  %6.1f ms", best(count_ipairs)))
-- With a nil among the arguments, only the count from select or table.pack is right.
local seen = 0
for _ in ipairs({1, nil, 3}) do seen = seen + 1 end
print("table.pack n =", table.pack(1, nil, 3).n, "  ipairs saw", seen)
```

Output (Lua 5.5):

```text
select loop     31.3 ms
table.pack       5.0 ms
{...} ipairs     9.8 ms
table.pack n =	3	  ipairs saw	1
```

- `select(i, ...)` pushes all arguments from `i` onwards on every call, so a loop over *n* arguments copies O(*n*²) values. It is fine for three arguments and terrible for two hundred.
- `table.pack(...)` copies once into a table and records the count in `n`, which survives nils.
- `{...}` also copies once, but `#` and `ipairs` stop at the first nil, as the last line shows.

#### Named vararg tables (5.5 only)

Lua 5.5 lets you name the extra arguments as a table: `function f(a, ...args)`. Inside the function `args` is a read-only local holding a table with the arguments at 1, 2, ... and their count in `n`, exactly like `table.pack(...)`:

```lua
-- Lua 5.5 named vararg tables: '...name' gives the extra arguments a name.
local function describe(label, ...args)
  local parts = {}
  for i = 1, args.n do parts[i] = tostring(args[i]) end
  return string.format("%s: %d args [%s]", label, args.n, table.concat(parts, ", "))
end
print(describe("three", 1, nil, 3))
print(describe("none"))
```

Output:

```text
three: 3 args [1, nil, 3]
none: 0 args []
```

The name costs nothing when you use it only in simple ways. The manual specifies that if the vararg table is named, is not captured by a nested function, and is used only as the base of `args[exp]` and `args.name` expressions, Lua creates no table at all and compiles those accesses into direct reads of the vararg area. Pass `args` to another function or capture it in a closure, and a real table is built.

### 3.7 Calls, returns and tail calls

Each Lua-to-Lua call pushes a `CallInfo` record and gives the callee a window of registers on the shared stack. The callee's arguments are already in place, because the caller computed them into the registers that become the callee's parameters, so a call copies nothing. Returning copies results down to where the caller wants them.

A call written as `return f(args)` is a **proper tail call**: the callee reuses the caller's `CallInfo` and stack frame. Tail calls do not grow the stack, so a tail-recursive loop can run forever, while ordinary recursion is limited by the stack size limit (`LUAI_MAXSTACK`, one million slots by default):

```lua
-- Proper tail calls do not grow the stack.
local function loop(n) if n == 0 then return "done" end return loop(n - 1) end
print(loop(10000000))

-- A non-tail call does, and eventually overflows.
local function deep(n) if n == 0 then return 0 end return 1 + deep(n - 1) end
local ok, err = pcall(deep, 10000000)
print(ok, (err:gsub("^.-:%d+: ", "")))
```

Output:

```text
done
false	stack overflow
```

Tail calls have one cost for debugging: the frames they replaced are gone, and a traceback shows `(...tail calls...)` where they were.

Calls into C (`print`, `string.format`, functions from C modules) go through a different path: Lua checks the C stack depth against `LUAI_MAXCCALLS` (200), sets up a frame and calls the C function, which talks to the stack through the C API. C calls cost more than Lua calls for very small functions, which is why `table.insert` lost to a plain assignment in Chapter 2.

### 3.8 Function identity and caching

Two closures with any detectable difference are always different. For closures created at different times with no detectable difference, the manual says they may or may not compare equal, depending on internal caching details, so code must not rely on either behaviour. Never use a freshly created closure as a table key and expect to find it again with another freshly created one, and never compare callbacks by creating them twice. Store the closure once and use that reference.

### 3.9 Common mistakes

- **Creating closures in hot loops.** Each one is an allocation. Hoist callbacks that do not depend on loop variables.
- **Capturing a variable declared outside a loop** and expecting each closure to see a different value. Declare a local inside the loop body.
- **Assigning to a `for` control variable.** It never affected the loop, and in 5.5 it does not compile.
- **Looping with `select(i, ...)`** over many arguments. Use `table.pack` or, in 5.5, a named vararg table.
- **Using `#{...}`** to count arguments that may include nil. Use `select("#", ...)` or `.n`.
- **Relying on `tostring(f)` or `==` to recognise "the same" callback** created in two places.

### 3.10 Summary

A function value is a closure: a shared prototype (bytecode, constants, nested prototypes) plus an array of pointers to `UpVal` objects. An upvalue is open while its variable is on the stack and closed, holding the value itself, after the variable goes out of scope; closures that capture the same variable share one `UpVal`. Loops create a fresh control variable per iteration, read-only in 5.5. Globals are fields of `_ENV`, every chunk's first upvalue, which is how `load` gives a chunk its environment. Varargs live outside the frame; 5.5 named vararg tables give them a name at no cost when used simply. Tail calls reuse their frame.

### Exercises

1. Write `share_count(fs)` that takes a list of closures and returns how many distinct `UpVal` objects they hold in total, using `debug.getinfo(f, "u").nups` and `debug.upvalueid`.
2. Write a function `memoize(f)` that returns a cached version of a one-argument function. Then show, with `debug.upvalueid`, which upvalues the cached version shares with `memoize`'s other locals.
3. Explain the output of this program, then predict what it prints in Lua 5.5:
   `local t = {} for i = 1, 2 do local function f() return i end t[i] = f end print(t[1](), t[2]())`
4. Write `with_env(f, env)` that returns a copy of a function `f` (loaded from source) whose global accesses go to `env`. Hint: you need the source, `load`, and its fourth argument; explain why you cannot do this for an arbitrary closure without the debug library.
5. Write a vararg function `sum(...)` three ways (`select`, `table.pack`, and a 5.5 named vararg table) and measure them with 10, 100 and 1000 arguments.

## Chapter 4: The Register Machine and Its Bytecode

Lua compiles your source to bytecode for a virtual machine, then runs that bytecode in one large C loop. The Handbook showed how to print a listing with `luac -l`. This chapter teaches you to read one fluently: the instruction format, the families of instructions, what the compiler optimises and what it leaves alone. With that skill you can answer performance questions by looking rather than guessing.

All listings in this chapter come from `luac` 5.4.6, with memory addresses masked. Lua 5.5 compiles the same source to almost identical code; Section 4.10 lists the differences.

### 4.1 A register machine

Most bytecode VMs (the JVM, CPython, WebAssembly) are **stack machines**: instructions push operands onto an evaluation stack and pop results off it, so `a = b + c` becomes push b, push c, add, store a. Since 5.0, Lua has been a **register machine**: each function owns a window of slots on the Lua stack, called registers, and instructions name their operands directly, so `a = b + c` is a single `ADD a b c` when all three are locals.

Register machines execute fewer instructions for the same work, at the price of larger instructions. Every Lua instruction is one 32-bit word with a 7-bit opcode and up to three operands:

| Format | Bits 31 to 24 | Bits 23 to 16 | Bit 15 | Bits 14 to 7 | Bits 6 to 0 |
| --- | --- | --- | --- | --- | --- |
| iABC | C (8) | B (8) | k (1) | A (8) | opcode (7) |
| iABx | Bx (17, unsigned) | | | A (8) | opcode (7) |
| iAsBx | sBx (17, signed) | | | A (8) | opcode (7) |
| iAx | Ax (25) | | | | opcode (7) |
| isJ | sJ (25, signed jump) | | | | opcode (7) |

`A` (8 bits) is almost always the destination register, so a function can use at most 255 registers, and the compiler caps local variables at 200 per function to leave room for temporaries. `B` and `C` (8 bits each) are source registers, small constants or immediate integers. The `k` bit says whether `C` names a register or a constant. `Bx` and `sBx` hold larger constant indices and jump offsets.

### 4.2 Reading a listing

Here is a small chunk and its complete listing:

```lua
local x = 1
y = 2
local function f(a, b)
  local c = a + b * 2
  return c, x, y
end
return f
```

```text
$ luac -l -l -p locals.lua

main <locals.lua:0,0> (6 instructions at 0x...)
0+ params, 2 slots, 1 upvalue, 2 locals, 2 constants, 1 function
	1	[1]	VARARGPREP	0
	2	[1]	LOADI    	0 1
	3	[2]	SETTABUP 	0 0 1k	; _ENV "y" 2
	4	[6]	CLOSURE  	1 0	; 0x...
	5	[7]	RETURN   	1 2 1k	; 1 out
	6	[7]	RETURN   	2 1 1k	; 0 out
constants (2) for 0x...:
	0	S	"y"
	1	I	2
locals (2) for 0x...:
	0	x	3	7
	1	f	5	7
upvalues (1) for 0x...:
	0	_ENV	1	0

function <locals.lua:3,6> (9 instructions at 0x...)
2 params, 6 slots, 2 upvalues, 3 locals, 2 constants, 0 functions
	1	[4]	MULK     	2 1 0	; 2
	2	[4]	MMBINK   	1 0 8 0	; __mul 2
	3	[4]	ADD      	2 0 2
	4	[4]	MMBIN    	0 2 6	; __add
	5	[5]	MOVE     	3 2
	6	[5]	GETUPVAL 	4 0	; x
	7	[5]	GETTABUP 	5 1 1	; _ENV "y"
	8	[5]	RETURN   	3 4 0	; 3 out
	9	[6]	RETURN0  	
constants (2) for 0x...:
	0	I	2
	1	S	"y"
locals (3) for 0x...:
	0	a	1	10
	1	b	1	10
	2	c	5	10
upvalues (2) for 0x...:
	0	x	1	0
	1	_ENV	0	0
```

Read it top to bottom.

**The header.** `main <locals.lua:0,0>` is the chunk itself. `0+ params` means zero fixed parameters plus varargs (every chunk is vararg). `2 slots` is its register count. `1 upvalue` is `_ENV`.

**The main chunk.** `VARARGPREP` sets up the vararg area. `LOADI 0 1` puts the integer 1 in register 0, which *is* the local `x`; declaring a local cost nothing beyond computing its value. `SETTABUP 0 0 1k` is the global assignment `y = 2`: upvalue 0 (`_ENV`), key constant 0 (`"y"`), value constant 1 (the integer 2, marked `k`). `CLOSURE 1 0` builds the closure for `f` into register 1, which is the local `f`.

**The function.** `2 params, 6 slots`: `a` and `b` are registers 0 and 1, `c` will be register 2, and registers 3 to 5 are temporaries.

- `MULK 2 1 0` computes `b * 2` into register 2 using constant 0 (the integer 2) directly.
- `MMBINK 1 0 8 0` is the **metamethod fallback** for the instruction before it. The arithmetic instructions handle numbers inline and, if they succeed, skip the next instruction. Only if an operand is not a number does execution fall into `MMBINK`, which calls `__mul`. Every arithmetic and bitwise instruction comes paired with one of these.
- `ADD 2 0 2` adds `a` and the temporary, leaving the result in register 2, which is now `c`.
- `MOVE 3 2`, `GETUPVAL 4 0`, `GETTABUP 5 1 1` place `c`, the upvalue `x` and the global `y` in three consecutive registers, and `RETURN 3 4 0` returns them: `B` = 4 means three values (B − 1).

The tables after each function list its constants (with type letters: `S` string, `I` integer, `F` float, `N` nil, `B` boolean), its locals with the instruction ranges where each is live, and its upvalues with where each one comes from: `1 0` means "register 0 of the enclosing function" (`x` is still on the enclosing stack), and `0 0` means "upvalue 0 of the enclosing function" (`_ENV`, passed down).

### 4.3 Specialised instructions

The 5.4 instruction set (and 5.5's) has many variants of the basic operations, each specialised for a common operand shape. Seeing which variant the compiler picked tells you how fast a line is.

```lua
local function update(e, dt)
  e.age = e.age + 1
  e.pos[1] = e.pos[1] + e.vel[1] * dt
  if e.hp <= 0 then e:die() end
end
return update
```

```text
$ luac -l -p special.lua

main <special.lua:0,0> (4 instructions at 0x...)
0+ params, 2 slots, 1 upvalue, 1 local, 0 constants, 1 function
	1	[1]	VARARGPREP	0
	2	[5]	CLOSURE  	0 0	; 0x...
	3	[6]	RETURN   	0 2 1	; 1 out
	4	[6]	RETURN   	1 1 1	; 0 out

function <special.lua:1,5> (20 instructions at 0x...)
2 params, 5 slots, 0 upvalues, 2 locals, 5 constants, 0 functions
	1	[2]	GETFIELD 	2 0 0	; "age"
	2	[2]	ADDI     	2 2 1
	3	[2]	MMBINI   	2 1 6 0	; __add
	4	[2]	SETFIELD 	0 0 2	; "age"
	5	[3]	GETFIELD 	2 0 1	; "pos"
	6	[3]	GETFIELD 	3 0 1	; "pos"
	7	[3]	GETI     	3 3 1
	8	[3]	GETFIELD 	4 0 2	; "vel"
	9	[3]	GETI     	4 4 1
	10	[3]	MUL      	4 4 1
	11	[3]	MMBIN    	4 1 8	; __mul
	12	[3]	ADD      	3 3 4
	13	[3]	MMBIN    	3 4 6	; __add
	14	[3]	SETI     	2 1 3
	15	[4]	GETFIELD 	2 0 3	; "hp"
	16	[4]	LEI      	2 0 0
	17	[4]	JMP      	2	; to 20
	18	[4]	SELF     	2 0 4k	; "die"
	19	[4]	CALL     	2 2 1	; 1 in 0 out
	20	[5]	RETURN0  	
```

| Instruction | Meaning | Chosen when |
| --- | --- | --- |
| `GETFIELD A B C` | `R[A] = R[B][K[C]]` with a short-string constant key | `e.age`, `e.pos` |
| `GETI A B C` | `R[A] = R[B][C]` with a small integer key | `pos[1]` |
| `GETTABLE A B C` | `R[A] = R[B][R[C]]` | the key is in a register |
| `ADDI A B sC` | `R[A] = R[B] + sC` with an immediate integer | `e.age + 1` |
| `ADDK`, `MULK`, ... | arithmetic with a constant operand | `b * 2.5`, `x + 1000000` |
| `EQI`, `LTI`, `LEI`, `GTI`, `GEI` | compare with an immediate integer | `e.hp <= 0` |
| `EQK` | compare with a constant | `s == "idle"` |
| `SELF A B C` | `R[A+1] = R[B]; R[A] = R[B][K[C]]` | method call `e:die()` |

Two things in the listing deserve a second look. First, `e.pos` is fetched twice (instructions 5 and 6): once as the table to assign into and once to read `pos[1]`. **The compiler does not eliminate common subexpressions.** If `e.pos` were an `__index` lookup, you would pay for it twice. Hoisting it into a local is a real optimisation:

```lua
local pos = e.pos
pos[1] = pos[1] + e.vel[1] * dt
```

Second, `if e.hp <= 0 then` compiled to `LEI` followed by `JMP`. Comparison instructions have no result register: they test, and if the outcome differs from `k` they skip the next instruction, which is a jump. Every conditional in Lua is this pair.

### 4.4 Branches, `and` and `or`

```lua
local function pick(a, b)
  local v = a and b or 10
  if a == 3 then return v end
  return not b
end
return pick
```

```text
$ luac -l -p branches.lua

main <branches.lua:0,0> (4 instructions at 0x...)
0+ params, 2 slots, 1 upvalue, 1 local, 0 constants, 1 function
	1	[1]	VARARGPREP	0
	2	[5]	CLOSURE  	0 0	; 0x...
	3	[6]	RETURN   	0 2 1	; 1 out
	4	[6]	RETURN   	1 1 1	; 0 out

function <branches.lua:1,5> (11 instructions at 0x...)
2 params, 4 slots, 0 upvalues, 3 locals, 0 constants, 0 functions
	1	[2]	TEST     	0 0
	2	[2]	JMP      	2	; to 5
	3	[2]	TESTSET  	2 1 1
	4	[2]	JMP      	1	; to 6
	5	[2]	LOADI    	2 10
	6	[3]	EQI      	0 3 0
	7	[3]	JMP      	1	; to 9
	8	[3]	RETURN1  	2
	9	[4]	NOT      	3 1
	10	[4]	RETURN1  	3
	11	[5]	RETURN0  	
```

`a and b or 10` became `TEST`, `TESTSET` and two jumps. `TEST A k` skips the next instruction if the truthiness of `R[A]` differs from `k`. `TESTSET A B k` does the same test on `R[B]` and, if the test does not skip, also copies `R[B]` into `R[A]`, which is exactly the short-circuit semantics of `and` and `or`: the result is one of the operands, not a boolean. `a == 3` became `EQI` with the immediate 3. `not b` is `NOT`, the only logical operator that produces a real boolean.

The pattern to remember: logical operators cost a test and a jump each, never a function call, and a value used only for control flow never materialises as a boolean.

### 4.5 Loops

```lua
local function sums(t)
  local s = 0
  for i = 1, #t do s = s + t[i] end
  for k, v in pairs(t) do s = s + v end
  return s
end
return sums
```

```text
$ luac -l -p loops.lua

main <loops.lua:0,0> (4 instructions at 0x...)
0+ params, 2 slots, 1 upvalue, 1 local, 0 constants, 1 function
	1	[1]	VARARGPREP	0
	2	[6]	CLOSURE  	0 0	; 0x...
	3	[7]	RETURN   	0 2 1	; 1 out
	4	[7]	RETURN   	1 1 1	; 0 out

function <loops.lua:1,6> (20 instructions at 0x...)
1 param, 9 slots, 1 upvalue, 12 locals, 1 constant, 0 functions
	1	[2]	LOADI    	1 0
	2	[3]	LOADI    	2 1
	3	[3]	LEN      	3 0
	4	[3]	LOADI    	4 1
	5	[3]	FORPREP  	2 3	; exit to 10
	6	[3]	GETTABLE 	6 0 5
	7	[3]	ADD      	1 1 6
	8	[3]	MMBIN    	1 6 6	; __add
	9	[3]	FORLOOP  	2 4	; to 6
	10	[4]	GETTABUP 	2 0 0	; _ENV "pairs"
	11	[4]	MOVE     	3 0
	12	[4]	CALL     	2 2 5	; 1 in 4 out
	13	[4]	TFORPREP 	2 2	; to 16
	14	[4]	ADD      	1 1 7
	15	[4]	MMBIN    	1 7 6	; __add
	16	[4]	TFORCALL 	2 2
	17	[4]	TFORLOOP 	2 4	; to 14
	18	[4]	CLOSE    	2
	19	[5]	RETURN   	1 2 0k	; 1 out
	20	[6]	RETURN   	2 1 0k	; 0 out
```

**Numeric `for`** uses three hidden registers (2, 3, 4 here) plus the visible control variable (register 5). `FORPREP` checks the start, limit and step once and, for an all-integer loop, precomputes the **iteration count**, so `FORLOOP` at the bottom only decrements a counter, adds the step and jumps back. The loop's per-iteration overhead is one instruction. The limit `#t` is evaluated once, before the loop, which is why `for i = 1, #t` is safe even if the body appends to `t`.

**Generic `for`** calls `pairs(t)` once to get the iterator function, state and initial control value (registers 2, 3, 4) plus a to-be-closed slot (register 5). `TFORPREP` jumps to `TFORCALL`, which calls the iterator; `TFORLOOP` stops when the first result is nil and otherwise jumps back to the body. Each iteration costs a function call, which is the gap Chapter 2 measured between a numeric loop and `pairs`. The `CLOSE 2` after the loop closes the to-be-closed slot, a 5.4 feature that lets an iterator release resources when the loop ends early.

### 4.6 What the compiler folds, and what it does not

Lua's compiler is a single pass from source to bytecode, with no separate optimiser. It does a few things well and leaves the rest to you.

```lua
local SIZE <const> = 16
local function f(x)
  local area = SIZE * SIZE        -- folded to 256
  local mix = 2 ^ 10 + 1          -- folded to 1025.0
  local s = "a" .. "b"            -- NOT folded
  if false then print("never") end
  return x * area + mix, s
end
return f
```

```text
$ luac -l -p folding.lua

main <folding.lua:0,0> (4 instructions at 0x...)
0+ params, 2 slots, 1 upvalue, 1 local, 0 constants, 1 function
	1	[1]	VARARGPREP	0
	2	[8]	CLOSURE  	0 0	; 0x...
	3	[9]	RETURN   	0 2 1	; 1 out
	4	[9]	RETURN   	1 1 1	; 0 out

function <folding.lua:2,8> (18 instructions at 0x...)
1 param, 6 slots, 1 upvalue, 4 locals, 4 constants, 0 functions
	1	[3]	LOADI    	1 256
	2	[4]	LOADF    	2 1025
	3	[5]	LOADK    	3 0	; "a"
	4	[5]	LOADK    	4 1	; "b"
	5	[5]	CONCAT   	3 2
	6	[6]	LOADFALSE	4
	7	[6]	TEST     	4 0
	8	[6]	JMP      	3	; to 12
	9	[6]	GETTABUP 	4 0 2	; _ENV "print"
	10	[6]	LOADK    	5 3	; "never"
	11	[6]	CALL     	4 2 1	; 1 in 0 out
	12	[7]	MUL      	4 0 1
	13	[7]	MMBIN    	0 1 8	; __mul
	14	[7]	ADD      	4 4 2
	15	[7]	MMBIN    	4 2 6	; __add
	16	[7]	MOVE     	5 3
	17	[7]	RETURN   	4 3 0	; 2 out
	18	[8]	RETURN0  	
```

**Folded:** numeric operations on constants, including constants declared with `<const>`. `SIZE * SIZE` became `LOADI 1 256` and `2 ^ 10 + 1` became `LOADF 2 1025`. A `<const>` local with a constant value occupies no register at all; every use is replaced by the value. This makes `<const>` the way to name magic numbers at zero cost.

**Not folded:** string concatenation of literals (`"a" .. "b"` still runs `CONCAT`), and dead code. `if false then ... end` still compiles to a test and a jump around the body. There is also no inlining, no loop-invariant hoisting and no common-subexpression elimination. All of these are left to the programmer, or to LuaJIT (Chapter 7).

### 4.7 What accesses cost

The listing tells you what instructions a line runs; a measurement tells you what they cost. This loop measures common accesses with the cost of an empty loop subtracted:

```lua
-- What each kind of access costs, in a 20-million-iteration loop.
-- Best of seven runs; the empty loop is subtracted so only the access remains.
local N = 20000000
local function best(f)
  local b = math.huge
  for _ = 1, 7 do local t0 = os.clock(); f(); b = math.min(b, os.clock() - t0) end
  return b
end
G = 1
local up = 1
local obj = { field = 1, pos = { 1, 2 } }
local base = best(function() local s = 0; for _ = 1, N do s = s + 1 end end)
local function row(label, f)
  local ns = math.max(0, (best(f) - base) / N * 1e9)   -- noise can push tiny costs below 0
  print(string.format("%-28s %3.0f ns", label, ns))
end
row("local", function() local s, l = 0, 1; for _ = 1, N do s = s + l end end)
row("upvalue", function() local s = 0; for _ = 1, N do s = s + up end end)
row("global (_ENV field)", function() local s = 0; for _ = 1, N do s = s + G end end)
row("table field obj.field", function() local s = 0; for _ = 1, N do s = s + obj.field end end)
row("nested obj.pos[2]", function() local s = 0; for _ = 1, N do s = s + obj.pos[2] end end)
row("math.floor(x) via global", function() local s = 0; for _ = 1, N do s = s + math.floor(1.5) end end)
local floor = math.floor
row("floor(x) via local", function() local s = 0; for _ = 1, N do s = s + floor(1.5) end end)
row("x // 1 operator", function() local s, x = 0, 1.5; for _ = 1, N do s = s + x // 1 end end)
```

Output (Lua 5.5):

```text
local                          1 ns
upvalue                        1 ns
global (_ENV field)            3 ns
table field obj.field          7 ns
nested obj.pos[2]             10 ns
math.floor(x) via global      21 ns
floor(x) via local            15 ns
x // 1 operator                4 ns
```

Output (Lua 5.4):

```text
local                          0 ns
upvalue                        1 ns
global (_ENV field)            2 ns
table field obj.field          2 ns
nested obj.pos[2]              5 ns
math.floor(x) via global      15 ns
floor(x) via local            17 ns
x // 1 operator                3 ns
```

Treat the numbers as an order of magnitude; at a few nanoseconds, noise of a nanosecond or two is normal, and you should not read the two columns as a race between versions. (The 5.5 interpreter here runs inside a Python extension, built with different compiler settings from the standalone 5.4.) The pattern is stable:

- Locals cost almost nothing. Upvalues, table fields and globals cost a few nanoseconds; a global is a table lookup through `_ENV`.
- **Function calls dominate.** Calling `math.floor` cost 10 to 25 ns, several times any variable access, and caching `math.floor` in a local saved only the lookup of `math` and `floor`, not the call.
- An operator that does the same work (`x // 1`) avoided the call entirely.

So the classic advice "cache globals in locals" is true but small. The larger win is to avoid calls in the innermost loop, either by using an operator or by restructuring so the call happens once per batch.

### 4.8 Binary chunks

`string.dump(f)` returns the precompiled form of a Lua function, and `load` accepts it back. `luac -o` does the same for whole files. Binary chunks skip parsing, can omit debug information and hide source text from casual inspection:

```lua
-- Precompiled chunks: string.dump, stripping, and loading binary code.
local src = [[
local function fib(n) if n < 2 then return n end return fib(n-1) + fib(n-2) end
return fib(20)
]]
local f = assert(load(src, "=fib"))
local full = string.dump(f)
local stripped = string.dump(f, true)          -- drop line info and local names
print("source bytes:", #src)
print("binary, with debug info:", #full)
print("binary, stripped:", #stripped)
print("result from binary:", load(stripped, "=fib", "b")())
-- A loader that refuses binary chunks protects you from malformed bytecode.
print(load(stripped, "=fib", "t"))
```

Output (Lua 5.5):

```text
source bytes:	95
binary, with debug info:	212
binary, stripped:	166
result from binary:	6765
nil	attempt to load a binary chunk (mode is 't')
```

Output (Lua 5.4):

```text
source bytes:	95
binary, with debug info:	199
binary, stripped:	154
result from binary:	6765
nil	attempt to load a binary chunk (mode is 't')
```

Two cautions:

1. **Binary chunks are not portable** across Lua versions (5.4 and 5.5 use different formats) and may differ between builds with different number types or word sizes. Ship source, or build per target.
2. **Never load a binary chunk you did not produce.** The loader checks the format header but cannot verify that bytecode is well formed, and malicious bytecode can crash the interpreter or worse. Pass mode `"t"` to `load` for anything that comes from outside, as the last line does. Chapter 11 makes this a rule of the sandbox.

Lua 5.5 adds a refinement for embedded systems: when a host loads a binary chunk from memory it promises to keep, Lua can point string constants and other structures directly into that memory instead of copying them (the readme's "static binaries"), which saves RAM on small devices.

### 4.9 Reading a listing to answer a question

The skill this chapter teaches is to settle performance arguments quickly. Three examples:

- *"Is `local x <const> = 5` faster than `local x = 5`?"* In a listing, the `<const>` version has no register and no `MOVE`; uses become immediates or constants. Yes, slightly, and it can never be reassigned by mistake.
- *"Does `obj:method()` cost more than `obj.method(obj)`?"* `SELF` does the field lookup and the copy in one instruction; the explicit form uses `GETFIELD` and `MOVE`. The colon form is marginally cheaper and never worse.
- *"Is `s = s .. x` in a loop slow?"* Each iteration runs `CONCAT`, which creates a new string of growing length: O(*n*²) bytes copied overall. Collect pieces in a table and call `table.concat` once.

When a listing does not settle the question, measure, as Chapter 6 explains.

### 4.10 Differences in Lua 5.5

Lua 5.5's instruction set is a superset of 5.4's with a few changes you may see in its listings:

- `GETVARG` reads an element of a named vararg table directly from the vararg area, which is how 5.5 avoids building the table (Section 3.6).
- `ERRNNIL` supports global declarations: it raises an error if a global that is being declared already holds a non-nil value.
- `NEWTABLE` and `SETLIST` take variable-sized operands (`vB`, `vC` in the source), supporting the readme's "more levels for constructors".

Everything else in this chapter applies unchanged.

### 4.11 Common mistakes

- **Assuming the compiler removes repeated lookups.** It does not; hoist `e.pos` or `self.items` into a local when used repeatedly in a hot path.
- **Assuming dead code disappears.** `if DEBUG then` with a global `DEBUG` costs a global lookup and a test every time. Use a `<const>` local or strip debug code before shipping.
- **Building strings with `..` in a loop.** Use `table.concat`.
- **Loading untrusted binary chunks.** Always pass mode `"t"`.
- **Shipping bytecode across versions.** The format changes with every minor version.

### 4.12 Summary

Lua runs a register-based VM with 32-bit instructions. Locals live in registers; globals are lookups through the `_ENV` upvalue. Specialised instructions handle constant keys, small integers and immediate operands, and every arithmetic instruction is paired with a metamethod fallback that runs only for non-numbers. Comparisons are test-and-skip pairs; `and` and `or` are tests and jumps. Numeric `for` loops precompute their trip count; generic `for` loops call the iterator every step. The compiler folds numeric constants and `<const>` locals but does no common-subexpression elimination, inlining or dead-code removal. Binary chunks load fast but are version-specific and unsafe from untrusted sources.

### Exercises

1. Compile `local function f(t) return t.a.b.c + t.a.b.d end` and count the `GETFIELD` instructions. Rewrite it to use the fewest possible, and confirm with `luac -l`.
2. Compare the listings for `for i = 1, n do ... end` and `local i = 1 while i <= n do ... i = i + 1 end`. How many instructions does each spend per iteration on loop control?
3. Write a function that checks a value against ten string constants with a chain of `if x == "a" then ... elseif ...`, and a second version that looks the value up in a table of handlers. Read both listings and measure both with 1 and with 10 matching cases. When does the table win?
4. Show with a listing that `local DEBUG <const> = false; if DEBUG then print("x") end` still emits code in 5.4. Then propose a way to remove debug code entirely before shipping (hint: a build step that runs over the source).
5. Use `string.dump` and `load` to write `roundtrip(f)` that returns a copy of a Lua function with no upvalues. What happens if `f` has upvalues, and why?

## Chapter 5: The Garbage Collector

Lua frees memory for you with a tracing garbage collector that never moves objects and never stops the world for longer than it must. This chapter explains how it decides what is garbage, how it spreads its work across your program's run, the two modes it offers and how 5.5 changed them, and the tools it gives you: weak tables, finalizers, manual stepping and tuning. It ends with a technique for finding leaks, because in a garbage-collected language a leak is always something still reachable that you thought was gone.

### 5.1 What the collector does

Lua's collector is a **mark-and-sweep** collector. A collection cycle has two jobs:

1. **Mark** every object reachable from the **roots**: the main thread's stack, the registry (which holds the global table, loaded modules and anything C code stored there), and the metatables of the basic types. Reachability follows every reference: table keys and values, closure upvalues, userdata metatables and user values, coroutine stacks.
2. **Sweep** every object the collector knows about, freeing those that were not marked.

Every collectable object is on a linked list through the `next` field of its common header (Chapter 1), which is how the sweeper finds them all. Objects are never moved or compacted, so a pointer into a Lua object, held by C, stays valid for exactly as long as the object stays reachable.

Doing all of a cycle in one go would pause the program for time proportional to the heap. Lua instead interleaves the work with the program, in small steps paid for by allocation.

### 5.2 Incremental marking and the tri-colour invariant

To mark incrementally, while the program keeps changing the object graph, Lua uses the classic **tri-colour** scheme:

- **White** objects have not been reached yet. At the end of marking, white means garbage.
- **Gray** objects have been reached, but their references have not been scanned yet. They sit on a gray list.
- **Black** objects have been reached and fully scanned.

Marking starts by graying the roots, then repeatedly takes an object off the gray list, grays everything it references, and blackens it. The cycle's correctness depends on one invariant: **a black object never points to a white object.** If the program stored a white object into a black table after the table had been scanned, the collector would never see the white object and would free it while it was still in use.

**Write barriers** maintain the invariant. Whenever the program stores a reference into an object, the VM checks the colours:

- For most objects, the barrier is **forward**: it marks the white object gray right away.
- For tables, the barrier is **backward**: it turns the black table gray again and puts it on a special "gray again" list, to be rescanned later. Tables are written constantly, so it is cheaper to rescan a table once than to mark every value stored into it.

Then comes the **atomic** phase, which cannot be interrupted: Lua rescans the "gray again" objects, the running threads' stacks, weak tables and the objects marked for finalization, and decides once and for all what is garbage. After the atomic phase the program resumes, and the **sweep** proceeds incrementally, freeing white objects and flipping the survivors back to white for the next cycle. (Lua actually uses two whites that swap roles each cycle, so objects created during sweeping are not freed by mistake.)

The practical consequences:

- **Most GC work happens in small steps**, but the atomic phase is one indivisible piece, and so is the scan of any single table or coroutine stack. A program with one enormous table, or with a huge amount of "gray again" state, can see occasional long steps.
- **Write barriers cost a little on every store** into a collectable object while a cycle is in progress. This is part of why Lua code that writes to tables a lot runs slightly slower than code that only reads.

### 5.3 Pacing: who pays for collection

The collector runs when the program allocates. Lua keeps a running **debt**: allocating adds to it, and when the debt passes a threshold, the allocator calls the collector to do some work before returning. Three parameters control the pace of the incremental mode:

| Parameter | 5.5 default | 5.4 default | Meaning |
| --- | --- | --- | --- |
| `pause` | 250 | 200 | Start a new cycle when the heap reaches this percentage of what survived the last one. 250 means wait until the heap is 2.5 times the live data. |
| `stepmul` | 200 | 100 | How much work each step does relative to the allocation that triggered it. Larger means fewer, bigger steps and a faster cycle. |
| `stepsize` | 9,600 bytes | 8 KB | How much allocation happens between steps. |

Lowering `pause` keeps the heap smaller at the cost of collecting more often. Raising `stepmul` finishes each cycle sooner, which also keeps the heap smaller, at the cost of longer individual steps. The defaults suit most programs; change them only after measuring.

The API for reading and setting these changed in 5.5:

```lua
-- Which collector mode is running, and what are its parameters?
local function param(name)          -- 5.5 has collectgarbage("param", name)
  local ok, v = pcall(collectgarbage, "param", name)
  return ok and v or "n/a"
end
print(_VERSION)
local previous = collectgarbage("incremental")   -- switch, and learn the old mode
print("mode before switching:", previous)
print("pause", param("pause"), "stepmul", param("stepmul"), "stepsize", param("stepsize"))
```

Output (Lua 5.5):

```text
Lua 5.5
mode before switching:	incremental
pause	250	stepmul	200	stepsize	9600
```

Output (Lua 5.4):

```text
Lua 5.4
mode before switching:	generational
pause	n/a	stepmul	n/a	stepsize	n/a
```

Two surprises in that output are worth knowing:

1. **Lua 5.5 replaced the parameter arguments with `collectgarbage("param", name [, value])`**, which reads a parameter and optionally sets it. In 5.4 the parameters were passed as extra arguments to `collectgarbage("incremental", pause, stepmul, stepsize)` and `collectgarbage("generational", minormul, majormul)`, and could not be read back. Code that tunes the collector needs a version check, and Chapter 17 gives a portable wrapper.
2. **The standalone `lua` interpreter starts in generational mode**, while the library default is incremental. The 5.4 run above was the standalone interpreter, so its previous mode was `generational`; the 5.5 run was an embedded library, so it started incremental. If you embed Lua, your host gets incremental mode unless it asks for generational, and a script that behaved one way under `lua` may behave differently in your host.

A detail for the curious: 5.5 stores each parameter in a compressed one-byte form, so a value you set may read back slightly different (setting 70 can read back as 68).

### 5.4 Generational mode

Most objects die young: the temporary vector, the formatted string, the table of results returned and immediately consumed. A **generational** collector exploits this by collecting young objects often and old objects rarely.

In Lua's generational mode, objects carry an **age**. New objects are young; an object that survives a **minor collection** becomes a survivor; one that survives another becomes old. A minor collection traverses only the young objects plus the old objects that were modified to point at young ones (the write barrier tracks these, as "touched" objects), so its cost depends on the young generation, not the whole heap.

Minor collections cannot free old objects, so garbage accumulates in the old generation. Periodically the collector does a **major collection** of the whole heap. The parameters, with their 5.5 names and defaults:

| Parameter | 5.5 default | Meaning |
| --- | --- | --- |
| `minormul` | 20 | Run a minor collection after the heap grows by 20 percent of its size after the last major. |
| `minormajor` | 70 | Shift to a major collection when the old generation has grown by 70 percent since the last major. |
| `majorminor` | 50 | Shift back to minor collections when a major collection frees at least 50 percent of the new bytes. |

The 5.5 change that matters most for real-time programs is the readme's **"major garbage collections done incrementally"**. In 5.4, a major collection in generational mode was a full, stop-the-world collection, so generational mode could produce a long pause whenever the old generation grew. In 5.5 a major collection runs incrementally, interleaved with the program like an ordinary incremental cycle, which removes the worst objection to generational mode for games and servers.

Which mode is faster depends on the program's allocation pattern. A typical game or server has a large long-lived heap (the world, the caches) and a stream of short-lived garbage:

```lua
-- A workload with a big long-lived heap plus lots of short-lived garbage,
-- the shape of most games and servers. Compare collector modes and settings.
local mode = arg and arg[1] or "incremental"
collectgarbage(mode)
local world = {}                                   -- long-lived: 200,000 entities
for i = 1, 200000 do world[i] = { id = i, x = i, y = -i, tags = { "a", "b" } } end

local peak, t0 = 0, os.clock()
for frame = 1, 300 do
  for i = 1, 3000 do                               -- short-lived: temporary vectors
    local v = { x = i, y = frame }
    local w = { x = v.x * 2, y = v.y * 2 }
  end
  local kb = collectgarbage("count")
  if kb > peak then peak = kb end
end
print(string.format("%-12s %6.0f ms  peak %5.1f MB", mode, (os.clock() - t0) * 1000, peak / 1024))
```

```text
$ for m in incremental generational; do lua5.5 workload.lua $m; done
incremental     339 ms  peak 117.9 MB
generational    332 ms  peak 118.1 MB
```

```text
$ for m in incremental generational; do lua5.4 workload.lua $m; done
incremental     375 ms  peak 100.0 MB
generational    231 ms  peak  96.2 MB
```

Here generational mode helped clearly in 5.4 and made little difference in 5.5, where the incremental mode's defaults are more aggressive. Your program will be different; this is exactly the kind of decision to make by measuring your own workload, in your own host, with both modes.

### 5.5 Weak tables

A **weak table** holds references that do not keep their targets alive. Set its metatable's `__mode` field to `"k"` (weak keys), `"v"` (weak values) or `"kv"` (both). When the collector finds an entry whose weak key or weak value is otherwise unreachable, it removes the entry.

Two uses cover almost every case:

- **Caches with weak values.** Map names to loaded resources; if nothing else holds a resource, it can be collected and reloaded later.
- **Side tables with weak keys.** Attach extra data to objects you do not own, keyed by the object, without keeping the objects alive.

```lua
-- Weak tables: entries vanish when nothing else refers to the key or value.
local cache = setmetatable({}, { __mode = "v" })   -- weak values: a cache
local props = setmetatable({}, { __mode = "k" })   -- weak keys: per-object data

local function load_texture(name)
  local t = cache[name]
  if not t then t = { name = name }; cache[name] = t end
  return t
end

local hero = load_texture("hero.png")
load_texture("tree.png")                            -- nobody keeps this one
local enemy = { kind = "orc" }
props[enemy] = { aggro = 3 }
props[{ kind = "ghost" }] = { aggro = 1 }          -- key unreachable at once

collectgarbage(); collectgarbage()
local function keys(t) local n = 0; for _ in pairs(t) do n = n + 1 end; return n end
print("textures cached:", keys(cache), "hero still there:", cache["hero.png"] == hero)
print("objects with props:", keys(props), "enemy aggro:", props[enemy].aggro)
```

Output:

```text
textures cached:	1	hero still there:	true
objects with props:	1	enemy aggro:	3
```

Strings, numbers and booleans are values, not objects, for the purposes of weakness: they are never removed from a weak table. A weak-valued cache keyed by strings drops entries when the *values* die, which is what you want.

#### Ephemerons

A subtle case: a weak-keyed table whose value refers to its own key. A naive implementation would keep the key alive through the value, so the entry could never be collected. Lua treats weak-keyed tables as **ephemeron tables**: a value is reachable through such an entry only if its key is reachable from somewhere else. So wrappers, proxies and memo tables that point back at their key are collected correctly:

```lua
-- An ephemeron table: a weak-keyed entry whose value refers back to its key.
-- Lua collects such cycles; a naive weak-key table in some languages cannot.
local wrappers = setmetatable({}, { __mode = "k" })
do
  local obj = {}
  wrappers[obj] = { original = obj, label = "wrapper for obj" }   -- value -> key
end
collectgarbage(); collectgarbage()
print("entries left:", next(wrappers) == nil and 0 or "some")
```

Output:

```text
entries left:	0
```

Ephemerons cost extra work in the atomic phase, because the collector must iterate until no more keys become reachable. Very large ephemeron tables can lengthen the atomic phase noticeably.

### 5.6 Finalizers

A table or full userdata whose metatable has a `__gc` field is **marked for finalization**. When the collector finds it unreachable, instead of freeing it at once, it moves it to a list, **resurrects** it (marks it and everything it references), and after the cycle calls `__gc(object)`. The object is freed in a later cycle, if it is still unreachable then.

The rules, all visible in one listing:

```lua
-- Finalizers: __gc must be in the metatable WHEN setmetatable is called.
local log = {}
local function make(name)
  return setmetatable({ name = name }, { __gc = function(o) log[#log + 1] = o.name end })
end

local mt = {}
local late = setmetatable({ name = "late" }, mt)
mt.__gc = function(o) log[#log + 1] = o.name end    -- too late: not marked for finalization

do local a, b, c = make("first"), make("second"), make("third") end
late = nil
collectgarbage(); collectgarbage()
print("finalized, in order:", table.concat(log, ", "))

-- Resurrection: a finalizer can store its object somewhere reachable.
local saved
do setmetatable({ name = "phoenix" }, { __gc = function(o) saved = o end }) end
collectgarbage(); collectgarbage()
print("resurrected:", saved and saved.name)
saved = nil
collectgarbage(); collectgarbage()
print("finalizer runs only once; object now gone for good")
```

Output:

```text
finalized, in order:	third, second, first
resurrected:	phoenix
finalizer runs only once; object now gone for good
```

1. **`__gc` must be present in the metatable when `setmetatable` is called.** Adding it to the metatable later does nothing; that is why `late` was never finalized. If you build metatables incrementally, put a placeholder `__gc = true` (or any value) in first and fill in the function later.
2. **Finalizers run in reverse order of marking**: the object marked for finalization last is finalized first.
3. **A finalizer can resurrect its object** by storing it somewhere reachable. The finalizer is not called again for that object; when it becomes unreachable a second time it is simply freed.
4. **Errors in finalizers do not propagate.** Lua 5.4 and 5.5 turn them into warnings (`warn`), which are off by default in the standalone interpreter. A failing finalizer fails silently unless you enable warnings with `warn("@on")`.
5. **Weak tables and resurrected objects.** Before running finalizers, Lua removes resurrected objects from weak *values*, but leaves them in weak *keys* until they are truly freed, so a finalizer can still look up the object's side data.

Finalizers are the right tool for releasing **non-memory resources owned by userdata**: a file handle, a GPU buffer, a socket. They are the wrong tool for anything that must happen at a known time, because you do not control when the collector runs. For that, use a to-be-closed variable (Chapter 15), which runs `__close` when the variable goes out of scope, deterministically, and keep `__gc` as a safety net.

### 5.7 The collector in a real-time loop

A game at 60 frames per second has 16.7 ms per frame. A collector step that lands in the middle of a frame can cause a visible hitch. The standard technique is to stop automatic collection and run the collector yourself at a chosen point in each frame, paying for exactly what the frame allocated:

```lua
-- Driving the collector from a game loop: stop automatic collection and
-- pay for each frame's allocation with an explicit step at a moment you choose.
local function gc_step(kb)               -- the step argument changed units in 5.5
  if _VERSION == "Lua 5.4" then return collectgarbage("step", math.ceil(kb)) end   -- kilobytes
  return collectgarbage("step", math.floor(kb * 1024))                   -- bytes
end

collectgarbage("incremental")
collectgarbage("stop")
local world = {}
for i = 1, 100000 do world[i] = { i, i } end     -- long-lived data

local times, frames = {}, 600
for frame = 1, frames do
  local before = collectgarbage("count")
  for i = 1, 2000 do local tmp = { frame, i } end -- this frame's garbage
  local allocated = collectgarbage("count") - before
  local t0 = os.clock()
  gc_step(allocated)                              -- pay exactly for this frame
  times[frame] = (os.clock() - t0) * 1000
end
table.sort(times)
local sum = 0
for _, t in ipairs(times) do sum = sum + t end
print(string.format("%s  GC per frame: mean %.3f ms, 99th pct %.3f ms, worst %.3f ms",
  _VERSION, sum / frames, times[math.floor(frames * 0.99)], times[frames]))
print(string.format("heap after %d frames: %.1f MB", frames, collectgarbage("count") / 1024))
```

Output (Lua 5.5):

```text
Lua 5.5  GC per frame: mean 0.054 ms, 99th pct 0.055 ms, worst 12.853 ms
heap after 600 frames: 23.2 MB
```

Output (Lua 5.4):

```text
Lua 5.4  GC per frame: mean 0.123 ms, 99th pct 4.293 ms, worst 4.956 ms
heap after 600 frames: 14.3 MB
```

Read the three timing figures separately. The **mean** is tiny, because most frames fall in the collector's pause between cycles and do no work. The **tail** is what players feel. In 5.4, about one frame in a hundred spent 4 to 5 ms collecting. In 5.5 almost every frame was cheap, but a few steps took over 10 ms: they include the atomic phase and the scanning of large objects, which cannot be split. Notice also that the step's argument changed units in 5.5 (bytes instead of kilobytes), which is why the listing wraps it.

The techniques that actually reduce the worst case:

1. **Allocate less.** Every technique in Chapters 2 and 6 that avoids garbage reduces how often cycles run at all.
2. **Keep the atomic phase small:** fewer and smaller coroutines, no huge ephemeron tables, and avoid writing into enormous tables during a cycle (each write puts the table on the "gray again" list for a full rescan).
3. **Use generational mode in 5.5**, where major collections are now incremental, if your heap has a large stable part.
4. **Schedule big collections deliberately.** Call `collectgarbage()` during a loading screen or level transition, when a pause is invisible, so the next cycle starts from a clean heap.

Always measure the tail, not the mean, and measure on your target hardware.

### 5.8 Finding leaks

A leak in Lua is an object that is still reachable but no longer wanted. The collector is doing its job; your program is keeping a reference you forgot about. The usual culprits are listener lists, caches without weak references, globals assigned by accident, closures that capture more than they need, and coroutines that never finish.

You find a leak by **taking a census** of what is reachable, doing the suspect operation many times, and taking the census again. The difference names what accumulates:

```lua
-- A small heap walker: count what is reachable from a root, by kind,
-- then compare two snapshots to see what is accumulating.
local function census(root)
  local seen, counts = {}, {}
  local function visit(v)
    local tv = type(v)
    if (tv ~= "table" and tv ~= "function" and tv ~= "userdata" and tv ~= "thread")
       or seen[v] then return end
    seen[v] = true
    local mt = getmetatable(v)
    local kind = (type(mt) == "table" and mt.__name) or tv
    counts[kind] = (counts[kind] or 0) + 1
    if tv == "table" then
      for k, x in next, v do visit(k); visit(x) end     -- 'next' avoids __pairs
      if type(mt) == "table" then visit(mt) end
    elseif tv == "function" then
      for i = 1, math.huge do
        local name, up = debug.getupvalue(v, i)
        if not name then break end
        visit(up)
      end
    end
  end
  visit(root)
  return counts
end

local function diff(before, after)
  local lines = {}
  for kind, n in pairs(after) do
    local d = n - (before[kind] or 0)
    if d ~= 0 then lines[#lines + 1] = string.format("%+6d %s", d, kind) end
  end
  table.sort(lines)
  return table.concat(lines, "\n")
end

-- The program under test: an event bus where listeners are never removed.
local Bullet = { __name = "Bullet" }
local bus = { listeners = {} }
function bus.on(f) bus.listeners[#bus.listeners + 1] = f end
local function spawn_bullet()
  local b = setmetatable({ x = 0, y = 0 }, Bullet)
  bus.on(function(dt) b.x = b.x + dt end)   -- the closure keeps the bullet alive
  return b
end

local root = { bus = bus }
local before = census(root)
for _ = 1, 500 do spawn_bullet() end        -- bullets "die", but nobody unsubscribes
collectgarbage()
print(diff(before, census(root)))
```

Output:

```text
    +1 table
  +500 Bullet
  +500 function
```

Five hundred bullets were spawned and dropped, yet 500 `Bullet` objects and 500 functions remain reachable: each bullet subscribed a closure to the event bus and never unsubscribed, and the closure's upvalue keeps the bullet alive. The census names the kind of object (via the metatable's `__name`, which is worth setting on every class for exactly this reason), and from there you can search for the path that holds it. The fix is either to unsubscribe when a bullet dies or to make the listener list hold its subscribers weakly.

For a large program, extend the walker to record one path from the root to each object of a suspicious kind, and to include the registry (`debug.getregistry()`), where C modules keep references.

### 5.9 Common mistakes

- **Adding `__gc` to a metatable after `setmetatable`.** The object is never finalized. Put the field in first.
- **Relying on finalizers for timely cleanup.** Use `<close>` and keep `__gc` as a backstop.
- **Calling `collectgarbage()` every frame.** A full collection traverses the whole heap. Use stepping, or leave the collector alone.
- **Tuning by folklore.** The 5.4 advice "set pause to 100" may be wrong for 5.5's different defaults and incremental majors. Measure.
- **Forgetting the units changed.** `collectgarbage("step", n)` takes kilobytes in 5.4 and bytes in 5.5; the tuning parameters moved to `"param"`.
- **Strong references in listener lists and caches.** These are the most common leaks in long-running Lua programs.

### 5.10 Summary

Lua's collector is an incremental tri-colour mark-and-sweep collector that never moves objects. Write barriers keep marking correct while the program runs; the atomic phase and the scan of any single large object are the indivisible pieces. Allocation pays for collection through a debt mechanism controlled by `pause`, `stepmul` and `stepsize`. Generational mode collects young objects cheaply, and in 5.5 its major collections are incremental. Weak tables (with ephemeron semantics for weak keys) and finalizers give you control over lifetimes; finalizers run late and in reverse order, and require `__gc` at `setmetatable` time. Real-time programs step the collector themselves and watch the worst case. Leaks are reachable objects you forgot, found by census and diff.

### Exercises

1. Write `gc_config(mode, params)` that switches mode and applies a table of parameters, working on both 5.4 and 5.5. On 5.4 it should translate `pause`, `stepmul` and `stepsize` into the extra arguments of `collectgarbage("incremental", ...)`.
2. Using the workload from Section 5.4, measure peak memory and total time for `pause` values of 100, 150, 200 and 300. Plot or tabulate the trade-off.
3. Build a weak-valued cache of "textures" whose loader counts how many times it runs. Show that a texture referenced by a live sprite is loaded once, and one that is dropped and requested again is loaded twice.
4. Write a userdata-free resource wrapper in pure Lua: a table with `__gc` and `__close` that both call `release()`, guarded so that `release` runs exactly once whichever happens first. Demonstrate both paths.
5. Extend the census in Section 5.8 so that, for a given kind, it prints one path from the root to an instance, such as `root.bus.listeners[37] (upvalue b)`.

## Chapter 6: Performance Engineering and Profiling

Part 1 gave you a cost model. This chapter gives you a method: measure honestly, find where the time and memory actually go, change one thing, and measure again. You will build three tools from the debug library (a benchmark harness, a sampling profiler and an allocation profiler) and use them on a small program to get a 40-fold speed-up, most of it from one decision that no micro-optimisation could have made.

### 6.1 The method

Performance work goes wrong in predictable ways: optimising code that does not matter, trusting a benchmark that measured something else, and making several changes at once so that nobody knows which one helped. A disciplined loop avoids all three:

1. **Define the goal.** "The tick must take under 2 ms with 600 entities," not "make it faster".
2. **Measure the whole program** under a realistic load, and keep the number.
3. **Profile** to find where the time or memory goes.
4. **Form one hypothesis** about the hotspot and make one change.
5. **Check correctness**, then **measure again**. Keep the change only if it helped.
6. Stop when you reach the goal.

The rest of this chapter builds the tools for steps 2, 3 and 5.

### 6.2 Measuring honestly

Lua's standard library has two clocks. `os.clock()` returns the **CPU time** used by the process, in seconds, with a resolution of about a microsecond on most systems. `os.time()` returns calendar time in whole seconds. There is no wall-clock timer with sub-second resolution in standard Lua; hosts provide one (LuaSocket's `socket.gettime`, luv's `uv.hrtime`, or your engine's frame timer). For benchmarking pure Lua code, CPU time is what you want: it ignores time the process spent waiting.

A trustworthy micro-benchmark needs four things:

1. **Enough iterations** that the measured interval is far longer than the clock's resolution.
2. **Repetition**, reporting the minimum (the run least disturbed by the rest of the machine) and the median (what to expect).
3. **A clean heap** at the start of each round, so that one candidate does not pay for another's garbage.
4. **Equal work**: every candidate must produce the same result, which you check separately.

Here is a small harness that does the first three. It calibrates the iteration count until a run takes at least 50 ms, then measures several rounds:

```lua
-- bench.lua: a small, honest benchmark harness.
local bench = {}

-- Run f(n) for enough iterations to take at least 'min_time' seconds,
-- repeat 'rounds' times, and report the best and the median per-call time.
function bench.measure(f, opts)
  opts = opts or {}
  local rounds, min_time = opts.rounds or 7, opts.min_time or 0.05
  local n = 1
  while true do                                   -- calibrate the iteration count
    local t0 = os.clock(); f(n); local dt = os.clock() - t0
    if dt >= min_time then break end
    n = n * 2
  end
  local times = {}
  for r = 1, rounds do
    collectgarbage("collect")                     -- start each round from a clean heap
    local t0 = os.clock(); f(n); times[r] = (os.clock() - t0) / n
  end
  table.sort(times)
  return { best = times[1], median = times[(rounds + 1) // 2], n = n }
end

local function fmt(sec)
  if sec >= 1e-3 then return string.format("%8.3f ms", sec * 1e3) end
  if sec >= 1e-6 then return string.format("%8.3f us", sec * 1e6) end
  return string.format("%8.1f ns", sec * 1e9)
end

-- Compare several candidates; the first is the baseline.
function bench.compare(cases, opts)
  local base
  for _, c in ipairs(cases) do
    local r = bench.measure(c[2], opts)
    base = base or r.median
    print(string.format("%-28s median %s  best %s  x%.2f", c[1], fmt(r.median), fmt(r.best), r.median / base))
  end
end

return bench
```

And a first use of it, comparing ways to build a 3,000-word string:

```lua
package.path = "./?.lua;" .. package.path
local bench = require("bench")
local words = {}
for i = 1, 3000 do words[i] = "word" .. i end

bench.compare({
  { "s = s .. w (quadratic)", function(n)
      for _ = 1, n do local s = ""; for i = 1, #words do s = s .. words[i] .. " " end end
    end },
  { "table.concat", function(n)
      for _ = 1, n do
        local parts = {}
        for i = 1, #words do parts[#parts + 1] = words[i] end
        local s = table.concat(parts, " ")
      end
    end },
  { "table.concat, reused buffer", (function()
      local parts = {}
      return function(n)
        for _ = 1, n do
          for i = 1, #words do parts[i] = words[i] end
          local s = table.concat(parts, " ", 1, #words)
        end
      end
    end)() },
  { "string.rep / format", function(n)
      for _ = 1, n do local s = string.format(string.rep("%s ", #words), table.unpack(words)) end
    end },
})
```

Output (Lua 5.5):

```text
s = s .. w (quadratic)       median    4.149 ms  best    3.572 ms  x1.00
table.concat                 median  139.838 us  best  120.914 us  x0.03
table.concat, reused buffer  median   99.893 us  best   97.081 us  x0.02
string.rep / format          median  177.494 us  best  175.098 us  x0.04
```

Output (Lua 5.4):

```text
s = s .. w (quadratic)       median  926.906 us  best  920.828 us  x1.00
table.concat                 median  135.521 us  best  134.221 us  x0.15
table.concat, reused buffer  median   97.949 us  best   91.260 us  x0.11
string.rep / format          median  208.936 us  best  204.373 us  x0.23
```

Concatenating in a loop is quadratic, because each `..` copies the whole string built so far. `table.concat` builds the result once. Reusing the parts table avoids even the table's growth. The ratios vary between versions and machines, which is the point of measuring on yours.

### 6.3 A sampling profiler in thirty lines

A benchmark tells you how long something takes; a **profiler** tells you where the time goes. The debug library's hooks are enough to build one. `debug.sethook(f, "", n)` installs a **count hook** that calls `f` every `n` VM instructions. Inside the hook, `debug.getinfo(2, ...)` describes the code that was interrupted. Counting which function and line is running at each interruption gives a statistical picture of where execution spends its instructions:

```lua
-- profiler.lua: a sampling profiler built on debug.sethook's count hook.
-- Every 'period' VM instructions, record which function and line is running.
local profiler = {}

local by_func, by_line, total = {}, {}, 0

local function sample()
  local info = debug.getinfo(2, "Sl")          -- level 2: the code that was interrupted
  if not info then return end
  local where = info.short_src .. ":" .. (info.linedefined or 0)
  local fn = debug.getinfo(2, "n")
  local name = (fn and fn.name or "?") .. " (" .. where .. ")"
  by_func[name] = (by_func[name] or 0) + 1
  local line = info.short_src .. ":" .. (info.currentline or 0)
  by_line[line] = (by_line[line] or 0) + 1
  total = total + 1
end

function profiler.start(period)
  by_func, by_line, total = {}, {}, 0
  debug.sethook(sample, "", period or 1000)
end

function profiler.stop() debug.sethook() end

local function top(t, n)
  local rows = {}
  for k, v in pairs(t) do rows[#rows + 1] = { k, v } end
  table.sort(rows, function(a, b) return a[2] > b[2] end)
  local out = {}
  for i = 1, math.min(n, #rows) do
    out[i] = string.format("%5.1f%%  %s", rows[i][2] / total * 100, rows[i][1])
  end
  return table.concat(out, "\n")
end

function profiler.report(n)
  return "by function:\n" .. top(by_func, n or 5) .. "\nby line:\n" .. top(by_line, n or 5)
end

return profiler
```

Here is the program we will profile, a toy game tick in which every entity finds its nearest neighbour, records a description of itself and damages the neighbour:

```lua
-- A toy "game tick" with a hidden hotspot, to profile.
local M = {}

local function distance(a, b)
  return math.sqrt((a.x - b.x) ^ 2 + (a.y - b.y) ^ 2)
end

function M.make(n)
  local es = {}
  for i = 1, n do es[i] = { id = i, x = (i * 7919) % 1000, y = (i * 104729) % 1000, hp = 100 } end
  return es
end

local function nearest(es, me)                 -- O(n) scan per entity: O(n^2) per tick
  local best, bd = nil, math.huge
  for i = 1, #es do
    local o = es[i]
    if o ~= me then
      local d = distance(me, o)
      if d < bd then best, bd = o, d end
    end
  end
  return best
end

local function describe(e)                     -- builds a string nobody reads
  return string.format("entity at %d,%d with %d hp", e.x, e.y, e.hp)
end

function M.tick(es)
  for i = 1, #es do
    local e = es[i]
    local target = nearest(es, e)
    e.log = describe(e)
    if target then target.hp = target.hp - 1 end
  end
end

return M
```

```lua
package.path = "./?.lua;" .. package.path
local profiler = require("profiler")
local app = require("app")
local es = app.make(600)
profiler.start(1000)
for _ = 1, 10 do app.tick(es) end
profiler.stop()
print(profiler.report(4))
```

```text
$ lua5.5 profile_app.lua
by function:
 59.7%  distance (./app.lua:4)
 40.2%  nearest (./app.lua:14)
  0.1%  tick (./app.lua:30)
  0.1%  describe (./app.lua:26)
by line:
 59.7%  ./app.lua:5
 20.0%  ./app.lua:19
  5.1%  ./app.lua:20
  5.1%  ./app.lua:16
```

The profile says that almost all the instructions are spent in `distance` and in the scan in `nearest`. Line 5 (the distance formula) alone is 60 percent. That is the hotspot.

Know what this kind of profiler cannot see. **The count hook counts Lua VM instructions, not time**, and C functions execute no VM instructions. Time spent inside `math.sqrt`, `string.format` or a C module is invisible, or rather charged to nothing. Here `describe` looks free, at 0.1 percent, although it calls `string.format` 6,000 times. For code that leans on C functions, combine this profiler with a C-level profiler such as Linux `perf` run on the interpreter itself, or with an instrumenting profiler that uses call and return hooks, as the next section does for memory.

Two more caveats. The hook itself costs time, so use a period of 1,000 instructions or more for whole-program profiles. And tail calls replace frames, so a function reached only by tail calls is charged to its caller's name.

### 6.4 Where does the memory go?

Allocation drives garbage collection, so finding the code that allocates is often the key to a smoother program. This profiler stops the collector, so that the heap only grows, and uses **call and return hooks** (`"cr"`) to track exactly which function is running, including C functions. Every increase in the heap is charged to the function on top of its own stack:

```lua
-- memprof.lua: which functions allocate? With the collector stopped, every
-- increase in heap size happened in whichever function was running. Call and
-- return hooks track that function exactly, including C functions.
local memprof = {}

function memprof.run(f)
  local bytes, stack, depth = {}, {}, 0
  local last
  local function charge()
    local grew = collectgarbage("count") - last
    local top = stack[depth]
    if top and grew > 0 then bytes[top] = (bytes[top] or 0) + grew * 1024 end
  end
  local function hook(event)
    charge()
    if event == "call" or event == "tail call" then
      local info = debug.getinfo(2, "Sn")
      local name = (info.name or "?") .. " (" .. info.short_src .. ":" .. info.linedefined .. ")"
      if event == "tail call" then stack[depth] = name   -- replaces the caller's frame
      else depth = depth + 1; stack[depth] = name end
    elseif depth > 0 then
      depth = depth - 1
    end
    last = collectgarbage("count")       -- exclude what the hook itself allocated
  end
  collectgarbage("collect"); collectgarbage("stop")
  last = collectgarbage("count")
  debug.sethook(hook, "cr")
  f()
  debug.sethook()
  collectgarbage("restart")
  local rows = {}
  for k, v in pairs(bytes) do rows[#rows + 1] = { k, v } end
  table.sort(rows, function(a, b) return a[2] > b[2] end)
  for i = 1, math.min(4, #rows) do
    print(string.format("%9.1f KB  %s", rows[i][2] / 1024, rows[i][1]))
  end
end

return memprof
```

```lua
package.path = "./?.lua;" .. package.path
local memprof = require("memprof")
local app = require("app")
local es = app.make(600)
memprof.run(function() for _ = 1, 10 do app.tick(es) end end)
```

```text
$ lua5.5 memprof_app.lua
    350.6 KB  format ([C]:-1)
     61.0 KB  tick (./app.lua:30)
      0.1 KB  distance (./app.lua:4)
      0.1 KB  nearest (./app.lua:14)
```

Now the hidden cost appears: `string.format`, called from `describe`, allocated 350 KB in ten ticks, and `tick` allocated the rest while storing the results into each entity's `log` field. Neither shows up in the instruction profile.

Notice the line `last = collectgarbage("count")` at the end of the hook. A profiler written in Lua allocates as it runs (the `getinfo` table, the name string), and without that line it would charge its own allocations to the code it is observing. An early version of this listing did exactly that and reported 145 MB of allocation in `distance`, a function that allocates nothing. Always ask whether your measuring tool is measuring itself.

### 6.5 Acting on the profile

The profile points at the nearest-neighbour search. There are two kinds of response.

**A local optimisation** keeps the algorithm and makes the inner loop cheaper: no call to `distance`, no `sqrt` (comparing squared distances gives the same answer), fields read once into locals, and no description string that nobody reads.

**An algorithmic change** makes the inner loop run fewer times. Each entity currently checks every other entity: 600 × 599 distance computations per tick. Putting entities into a grid of cells and searching outward from each entity's own cell, stopping as soon as no unsearched cell could be closer, checks only a handful of neighbours.

```lua
-- Three versions of the same tick, each a response to what the profiler showed.
package.path = "./?.lua;" .. package.path
local bench = require("bench")
local app = require("app")

-- v1: same algorithm, no call and no sqrt in the inner loop, no wasted string.
local function tick_v1(es)
  for i = 1, #es do
    local e = es[i]
    local ex, ey = e.x, e.y
    local best, bd = nil, math.huge
    for j = 1, #es do
      local o = es[j]
      if o ~= e then
        local dx, dy = ex - o.x, ey - o.y
        local d2 = dx * dx + dy * dy            -- compare squared distances
        if d2 < bd then best, bd = o, d2 end
      end
    end
    if best then best.hp = best.hp - 1 end
  end
end

-- v2: a better algorithm. Bucket entities in a grid; search rings of cells
-- outward from the entity's own cell and stop once no closer cell can exist.
local CELL = 50
local function tick_v2(es)
  local grid = {}
  for i = 1, #es do
    local e = es[i]
    local cx, cy = e.x // CELL, e.y // CELL
    local key = cx * 4096 + cy
    local bucket = grid[key]
    if not bucket then bucket = {}; grid[key] = bucket end
    bucket[#bucket + 1] = e
  end
  local maxr = 1000 // CELL + 1
  for i = 1, #es do
    local e = es[i]
    local ex, ey = e.x, e.y
    local cx, cy = ex // CELL, ey // CELL
    local best, bd = nil, math.huge
    for r = 0, maxr do
      if best and ((r - 1) * CELL) ^ 2 > bd then break end   -- ring r cannot beat best
      for gx = cx - r, cx + r do
        for gy = cy - r, cy + r do
          if gx == cx - r or gx == cx + r or gy == cy - r or gy == cy + r then
            local bucket = grid[gx * 4096 + gy]
            if bucket then
              for k = 1, #bucket do
                local o = bucket[k]
                if o ~= e then
                  local dx, dy = ex - o.x, ey - o.y
                  local d2 = dx * dx + dy * dy
                  if d2 < bd or (d2 == bd and o.id < best.id) then best, bd = o, d2 end
                end
              end
            end
          end
        end
      end
    end
    if best then best.hp = best.hp - 1 end
  end
end

-- Check that all versions pick the same targets before timing them.
-- (v2 visits cells out of order, so it breaks distance ties by id, as the scan does.)
local a, b, c = app.make(600), app.make(600), app.make(600)
app.tick(a); tick_v1(b); tick_v2(c)
for i = 1, 600 do assert(a[i].hp == b[i].hp and b[i].hp == c[i].hp, "versions disagree") end
print("all three versions agree")

local es = app.make(600)
bench.compare({
  { "original tick", function(n) for _ = 1, n do app.tick(es) end end },
  { "v1: no call, no sqrt", function(n) for _ = 1, n do tick_v1(es) end end },
  { "v2: spatial grid", function(n) for _ = 1, n do tick_v2(es) end end },
}, { rounds = 5 })
```

```text
$ lua5.5 tuning.lua
all three versions agree
original tick                median   26.756 ms  best   26.176 ms  x1.00
v1: no call, no sqrt         median    9.725 ms  best    9.564 ms  x0.36
v2: spatial grid             median  630.891 us  best  617.734 us  x0.02
```

The listing checks that all three versions choose the same targets before it times anything. Without that check, a "speed-up" might simply be a bug. (The grid visits cells out of order, so it must break ties between equally distant targets the same way the original scan did, by lowest id; an early version did not, and the check caught it.)

The local optimisation gained a factor of two to three. The algorithmic change gained a factor of about forty, and it would gain more with more entities, because it changed the cost from O(*n*²) to roughly O(*n*). This is the most important lesson in performance engineering, and it is not specific to Lua: **find the hotspot, then ask first whether it needs to run at all, or as often.** Only then make it cheaper.

### 6.6 A catalogue of techniques

When the algorithm is right and the profile still shows a hotspot, these techniques help, roughly in order of how often they matter. Each refers to the chapter where it was measured.

1. **Avoid allocation in hot paths.** Reuse scratch tables (Chapter 2), hoist closures (Chapter 3), avoid temporary strings, and return multiple values instead of small tables. Less allocation means fewer collection cycles (Chapter 5).
2. **Avoid calls in the innermost loop.** A call costs more than any variable access (Chapter 4). Inline small helpers by hand in the few loops where it matters, and use operators instead of functions (`x // 1` rather than `math.floor(x)` for numbers you know are positive or when you want floor division semantics).
3. **Read fields once.** `local pos = self.pos` before a loop that uses `pos` repeatedly; the compiler will not do it for you (Chapter 4).
4. **Choose data layouts for bulk data.** Parallel arrays for millions of small records (Chapter 2).
5. **Build strings with `table.concat`**, and format once per output, not per piece.
6. **Memoise** pure functions with expensive results, using a weak table if the arguments are objects (Chapter 5).
7. **Precompute** what does not change per call: lookup tables instead of chains of `if`, compiled patterns instead of repeated parsing.
8. **Batch work across the C boundary.** One call that processes an array is far cheaper than a call per element, both into C modules and into the host's API (Chapters 9 and 10).

And three things that usually do *not* matter: caching globals in locals outside hot loops, choosing between `pairs` and `next` in ordinary code, and replacing readable code with clever code that the profile never pointed at.

### 6.7 When Lua is not enough

If the algorithm is right, the allocation is gone and the profile still shows a hotspot in tight numeric code, you have three options:

1. **LuaJIT**, which can make such code 10 to 100 times faster without changing it (Chapter 7), and whose FFI lets you use C data structures directly from Lua (Chapter 8).
2. **A C function** for the hotspot, called from Lua with as few crossings as possible (Chapter 9).
3. **Moving the work into the host**, if the host already has a faster way to do it, such as a physics engine's spatial queries.

Profile again after each. Crossing into C has a cost per call, and a hotspot moved into C can become a boundary-crossing hotspot instead.

### 6.8 Lantern: the profiling toolkit

The three modules in this chapter become `lantern.bench`, `lantern.profile` and `lantern.memprof` in the Lantern runtime. Chapter 18 wires the profilers to a console command, so a designer can type `profile 300` in a running game to sample the next 300 frames, and adds per-script attribution by including each entity script's chunk name in the report.

### 6.9 Common mistakes

- **Optimising before profiling.** The hotspot is rarely where you expect; here the obvious suspect (`describe`, with its string formatting) cost almost nothing in time.
- **Benchmarking without checking results.** A faster wrong answer is not an optimisation.
- **Trusting one run.** Report the median and the best of several, and expect noise of several percent.
- **Benchmarks that measure the setup.** Build inputs outside the timed region, and start each round with a collection.
- **Profilers that measure themselves.** Exclude the tool's own allocations and time.
- **Forgetting the C side.** Instruction-count profilers cannot see time spent in C functions.

### 6.10 Summary

Performance work is a loop: set a goal, measure, profile, change one thing, check correctness, measure again. `os.clock` measures CPU time; a harness should calibrate iterations, repeat, reset the heap and report the median and best. The count hook gives a sampling profiler of VM instructions; call and return hooks give exact attribution, including C functions, which this chapter used to profile allocation. In the case study, a local optimisation doubled the speed and an algorithmic change multiplied it by about forty. Look for work that need not happen before making work cheaper.

### Exercises

1. Extend `bench.compare` to check that every candidate returns the same value as the first, and to report an error if not.
2. Add a "by caller" view to the sampling profiler: for each sample, record the calling function as well as the current one (level 3 as well as level 2), and report the top caller-callee pairs.
3. Write an instrumenting time profiler with call and return hooks that reports **inclusive** time per function (time from call to return, including callees). Measure its overhead on `app.tick` compared with the sampling profiler.
4. Profile `strings.lua` from Section 6.2 with `memprof`. Which candidate allocates the most, and does the allocation ranking match the time ranking?
5. The grid in `tick_v2` is rebuilt every tick. Change the program so entities move a little each tick, then compare rebuilding the grid each tick with updating only the entities whose cell changed. Measure both with 600 and with 6,000 entities.

## Chapter 7: LuaJIT and the Tracing Compiler

LuaJIT is an independent implementation of Lua 5.1, written by Mike Pall, with an interpreter hand-written in assembly and a **tracing just-in-time compiler** that turns hot loops into machine code. On numeric and table-heavy code it is often ten to fifty times faster than the reference interpreter. It powers OpenResty, LÖVE, many game engines and a great deal of network software. This chapter explains how a tracing JIT works, how to see what it is doing, and how to write code it can compile.

All examples here ran on LuaJIT 2.1 (build 2.1.1703358377) on x86-64 Linux.

```lua
-- What am I running on?
print(jit.version, jit.arch, jit.os)
print("JIT enabled:", (jit.status()))
print("flags:", select(2, jit.status()) and table.concat({ select(2, jit.status()) }, " "))
-- Numbers are 64-bit floats in LuaJIT, as in Lua 5.1: no integer subtype.
print(2^53, 2^53 + 1, math.type)
print(7 / 2, math.floor(7 / 2))
```

Output:

```text
LuaJIT 2.1.1703358377	x64	Linux
JIT enabled:	true
flags:	SSE3 SSE4.1 BMI2 fold cse dce fwd dse narrow loop abc sink fuse
9.007199254741e+15	9.007199254741e+15	nil
3.5	3
```

### 7.1 What LuaJIT is, and is not

LuaJIT implements **Lua 5.1** plus a selection of later features: `goto`, the `\x`, `\u{...}` and `\z` string escapes, hexadecimal float literals, `table.pack` and `table.unpack` in some builds, and the `bit` library for bitwise operations. It does not implement Lua 5.3's integer subtype or its operators (`//`, `&`, `|`, `~`, `<<`, `>>`), Lua 5.4's `<const>` and `<close>`, or anything newer. Numbers are 64-bit floats, as the last two lines of the listing above show: `2^53 + 1` cannot be represented, and `math.type` does not exist.

LuaJIT 2.1 has no numbered releases. The project moved to a rolling model in 2023, in which the version number's last component is the timestamp of the latest commit. Distribution packages such as the one used here simply track a commit. In exchange for this unusual release model you get an implementation that has been stable, and largely compatible, for over a decade. Chapter 17 covers writing code that runs on both LuaJIT and Lua 5.5.

### 7.2 How a tracing JIT works

A **method JIT** (such as the JVM's) compiles whole functions. A **tracing JIT** compiles the paths that execution actually takes. LuaJIT works like this:

1. **Interpret and count.** The interpreter runs bytecode and keeps hit counters for loops and function entries. When a counter reaches a threshold (56 iterations for loops by default), the location is **hot**.
2. **Record.** The JIT records one trip through the hot loop, instruction by instruction, following whichever branches and calls actually happen, across function boundaries. The recording is a **trace**: a straight line of operations, with no branches, specialised to the types and values seen.
3. **Guard.** Every assumption made during recording (this value is a number, this table has no metatable, this branch went left) becomes a **guard** in the trace. If a guard fails at run time, the trace takes a **side exit** back to the interpreter, which restores the interpreter's state from a **snapshot**.
4. **Optimise.** The trace is in SSA form, a representation where every value is assigned exactly once, which makes classic optimisations simple: constant folding, common-subexpression elimination, dead-code elimination, load forwarding, loop-invariant code motion (by peeling one iteration off the loop), array bounds-check elimination, and **allocation sinking**, which removes temporary tables and other objects that never escape the trace.
5. **Generate machine code** and patch the loop to jump into it.
6. **Grow side traces.** If one side exit becomes hot (10 exits by default), the JIT records a new trace starting at that exit and links it in. Hot paths through branches and polymorphic code accumulate a tree of traces.

The key consequence is that **LuaJIT compiles what your program does, not what it could do.** A loop that always sees numbers compiles to arithmetic on machine registers. The same loop fed a mix of numbers and strings needs guards and side traces for each case, and runs slower.

### 7.3 How much faster?

A numeric kernel shows the JIT at its best. This one counts the points of a 400 by 400 grid that lie in the Mandelbrot set:

```lua
-- A numeric kernel: count points of the Mandelbrot set on an N x N grid.
local N, ITER = 400, 100
local function mandel()
  local inside = 0
  for py = 0, N - 1 do
    local ci = py * 2.0 / N - 1.0
    for px = 0, N - 1 do
      local cr = px * 3.0 / N - 2.0
      local zr, zi, k = 0.0, 0.0, 0
      while k < ITER and zr * zr + zi * zi < 4.0 do
        zr, zi = zr * zr - zi * zi + cr, 2.0 * zr * zi + ci
        k = k + 1
      end
      if k == ITER then inside = inside + 1 end
    end
  end
  return inside
end
local t0 = os.clock()
local r = mandel()
print(string.format("%-24s %6d points  %7.1f ms", jit and (jit.status() and "LuaJIT (JIT on)" or "LuaJIT (JIT off)") or _VERSION, r, (os.clock() - t0) * 1000))
```

```text
$ lua5.4 mandel.lua; lua5.5 mandel.lua; luajit -joff mandel.lua; luajit mandel.lua
Lua 5.4                   41294 points    166.9 ms
Lua 5.5                   41294 points    152.9 ms
LuaJIT (JIT off)          41294 points    133.5 ms
LuaJIT (JIT on)           41294 points     13.7 ms
```

Two effects stack. LuaJIT's interpreter alone (`-joff`) is already faster than the reference interpreter, because it is written in assembly. The JIT then adds another large factor. (The 5.5 and 5.4 rows are not a fair race between those versions: as before, the 5.5 interpreter here is built differently.)

Do not expect this on every program. Code that spends its time in C functions, string manipulation, or operations the JIT cannot compile gains much less. The next sections show how to find out which kind of code you have.

### 7.4 Watching the compiler: `-jv` and `-jdump`

LuaJIT ships modules that report what the JIT is doing. The most useful is `-jv` (verbose), which prints one line per trace attempt. This program contains five loops, each using a different feature:

```lua
-- Which of these loops does LuaJIT compile? Run with: luajit -jv nyi.lua
local t = {}
for i = 1, 100 do t[i] = i end
local s = 0
for i = 1, 1000 do s = s + t[(i % 100) + 1] end                     -- plain array loop
local n = 0
for _ = 1, 200 do for k, v in pairs(t) do n = n + v end end          -- pairs
local parts = {}
for i = 1, 200 do parts[#parts + 1] = string.format("%d", i) end     -- string.format
local fs = 0
for i = 1, 200 do local f = function() return i end; fs = fs + f() end   -- closure creation
local co = 0
for i = 1, 200 do co = co + coroutine.wrap(function() coroutine.yield(i) end)() end -- coroutines
print(s, n, #parts, fs, co)
```

```text
$ luajit -jv nyi.lua 2>&1
[TRACE   1 nyi.lua:3 loop]
[TRACE   2 nyi.lua:5 loop]
[TRACE   3 nyi.lua:7 loop]
[TRACE   4 (3/4) nyi.lua:7 -> 3]
[TRACE   5 nyi.lua:9 loop]
[TRACE --- nyi.lua:11 -- NYI: bytecode 51]
[TRACE --- nyi.lua:11 -- NYI: bytecode 51]
[TRACE   6 nyi.lua:11 return]
[TRACE --- nyi.lua:11 -- NYI: bytecode 51]
[TRACE --- nyi.lua:13 -- NYI: bytecode 51]
[TRACE --- nyi.lua:13 -- NYI: bytecode 51]
[TRACE   7 nyi.lua:13 stitch coroutine.yield]
[TRACE --- nyi.lua:13 -- NYI: bytecode 51]
50500	1010000	200	20100	20100
```

Read it line by line:

- `[TRACE 1 nyi.lua:3 loop]` and `[TRACE 2 nyi.lua:5 loop]`: the array loops compiled.
- Traces 3 and 4: the `pairs` loop compiled (LuaJIT 2.1 compiles `pairs` and `next`; 2.0 did not), with a side trace (`3/4` means "side trace from trace 3, exit 4").
- Trace 5: the `string.format` loop compiled; 2.1 compiles common `string.format` cases.
- `NYI: bytecode 51` at lines 11 and 13: **not yet implemented**. Bytecode 51 is `FNEW`, closure creation. A loop that creates a closure cannot be compiled, and the JIT keeps trying and failing until it blacklists the loop.
- `stitch coroutine.yield`: when a trace reaches a C function it cannot compile, 2.1 can **stitch**: end the trace, call the function in the interpreter, and start a new trace after it. Better than aborting, slower than compiling.

For the full detail, `-jdump` prints each trace's intermediate representation and machine code. Here is the IR for a summing loop (`-jdump=is` shows the IR and snapshots, without machine code):

```lua
local t = {}
for i = 1, 100 do t[i] = i * 0.5 end
local s = 0
for i = 1, 100 do s = s + t[i] end
print(s)
```

```text
$ luajit -jdump=is sum.lua
---- TRACE 1 start sum.lua:2
---- TRACE 1 IR
....        SNAP   #0   [ ---- ---- ]
0001    int SLOAD  #3    CI
0002    num CONV   0001  num.int
0003    num MUL    0002  +0.5
0004 >  tab SLOAD  #2    T
0005    int FLOAD  0004  tab.asize
0006 >  int ABC    0005  0001
0007    p64 FLOAD  0004  tab.array
0008    p64 AREF   0007  0001
0009    tab FLOAD  0004  tab.meta
0010 >  tab EQ     0009  NULL
0011    num ASTORE 0008  0003
0012  + int ADD    0001  +1  
....        SNAP   #1   [ ---- ---- ---- ]
0013 >  int LE     0012  +100
....        SNAP   #2   [ ---- ---- ---- 0012 ---- ---- 0012 ]
0014 ------ LOOP ------------
0015    num CONV   0012  num.int
0016    num MUL    0015  +0.5
0017 >  int ABC    0005  0012
0018    p64 AREF   0007  0012
0019    num ASTORE 0018  0016
0020  + int ADD    0012  +1  
....        SNAP   #3   [ ---- ---- ---- ]
0021 >  int LE     0020  +100
0022    int PHI    0012  0020
---- TRACE 1 stop -> loop

---- TRACE 2 start sum.lua:4
---- TRACE 2 IR
....        SNAP   #0   [ ---- ---- ]
0001    int SLOAD  #4    CI
0002 >  tab SLOAD  #2    T
0003    int FLOAD  0002  tab.asize
0004 >  p32 ABC    0003  +100
0005    p64 FLOAD  0002  tab.array
0006    p64 AREF   0005  0001
0007 >  num ALOAD  0006
0008 >  num SLOAD  #3    T
0009  + num ADD    0008  0007
0010  + int ADD    0001  +1  
....        SNAP   #1   [ ---- ---- ---- 0009 ]
0011 >  int LE     0010  +100
....        SNAP   #2   [ ---- ---- ---- 0009 0010 ---- ---- 0010 ]
0012 ------ LOOP ------------
0013    p64 AREF   0005  0010
0014 >  num ALOAD  0013
0015  + num ADD    0014  0009
0016  + int ADD    0010  +1  
....        SNAP   #3   [ ---- ---- ---- 0015 ]
0017 >  int LE     0016  +100
0018    int PHI    0010  0016
0019    num PHI    0009  0015
---- TRACE 2 stop -> loop

2525
```

Look at trace 2, the summing loop. Before the `LOOP` marker is the peeled first iteration, which loads the table (`SLOAD`), its array size and array pointer (`FLOAD`), and checks the bounds once against the loop's limit (`ABC 0003 +100`). After the marker, the loop body is only four operations: compute the slot address (`AREF`), load it with a type guard (`ALOAD`, marked `>`), add, increment, compare. The size, the array pointer and the bounds check have been hoisted out of the loop entirely. The `PHI` instructions at the end carry the loop variables from one iteration to the next. This is what "LuaJIT compiles your loop to a handful of machine instructions" looks like.

### 7.5 What the JIT cannot compile

The set of not-yet-implemented operations shrinks with each 2.1 commit, so treat any list as approximate and trust `-jv` on your own code. The categories that matter in practice:

| Category | Examples | What to do |
| --- | --- | --- |
| Closure creation | `function() ... end` inside a hot loop | Create closures outside the loop. |
| Coroutine switches | `coroutine.resume`, `yield` | Keep them out of inner loops; they stitch at best. |
| Some library functions | parts of `string` and `table` with unusual arguments, `debug.*`, `io.*` | Call them outside hot loops, or accept interpretation. |
| Some vararg handling | `select('#', ...)` with a non-constant count, `unpack` of variable length | Use fixed arities in hot paths. |
| Uncommon metamethod paths | `__index` chains that change during the loop | Keep metatables stable. |

The cost of an NYI is not that one operation runs slowly; it is that **the whole loop falls back to the interpreter**. One closure in a hot loop can turn a compiled loop into an interpreted one:

```lua
-- The same work, written two ways: one the JIT can compile, one it cannot.
local N = 3000000
local function apply(f, x) return f(x) end

local function closures()          -- creates a closure per iteration (NYI: FNEW)
  local s = 0
  for i = 1, N do s = s + apply(function(x) return x + 1 end, i) end
  return s
end
local function hoisted()           -- one closure, created once
  local inc = function(x) return x + 1 end
  local s = 0
  for i = 1, N do s = s + apply(inc, i) end
  return s
end
for _, case in ipairs({ { "closure per iteration", closures }, { "hoisted closure", hoisted } }) do
  local t0 = os.clock()
  local r = case[2]()
  print(string.format("%-22s %8.1f ms", case[1], (os.clock() - t0) * 1000))
end
```

Output (LuaJIT 2.1):

```text
closure per iteration     178.5 ms
hoisted closure             2.7 ms
```

Output (Lua 5.4):

```text
closure per iteration     203.5 ms
hoisted closure           105.4 ms
```

Under the reference interpreter, hoisting the closure helped, as Chapter 3 measured. Under LuaJIT it made the loop over fifty times faster, because the hoisted version compiled (and the JIT then inlined `apply` and `inc` into a tight loop) while the other version could not compile at all.

### 7.6 Writing code the JIT likes

The rules follow from how tracing works:

1. **Keep hot loops free of NYI operations.** Check with `-jv`; any `NYI` or repeated abort in a hot path is your first target.
2. **Keep types stable.** A variable that is sometimes a number and sometimes nil, or a table field that holds different types for different objects, adds guards and side traces. Initialise fields with values of their final type (`hp = 0`, not `hp = nil`).
3. **Keep table shapes stable.** Objects created by the same constructor, with the same fields in the same order, give the JIT the same hash layout to specialise on.
4. **Prefer simple control flow in inner loops.** Every unpredictable branch is a potential side exit. A branch that goes both ways often produces two traces, which is fine; a branch with ten outcomes produces ten.
5. **Avoid megamorphic calls in hot loops.** A loop that calls a different function on every iteration (say, a list of event handlers of a hundred kinds) gives the recorder a different callee each time, so traces exit and new traces form constantly. Group objects by type and loop over each group.
6. **Use the FFI for bulk numeric data** (Chapter 8): FFI arrays of doubles are compiled to raw memory accesses with no type guards at all.
7. **Do not micro-optimise for the interpreter.** Caching `math.sqrt` in a local, for example, makes no difference to compiled code, because the JIT resolves the function once and specialises on it.

### 7.7 The built-in profiler

LuaJIT 2.1 includes a low-overhead sampling profiler that, unlike the count-hook profiler from Chapter 6, measures real time and sees compiled code. Run it with `-jp`, with options such as `f` (by function), `l` (by line) and `v` (by VM state: interpreted, compiled, garbage collection, C code). Here it is on the Chapter 6 tick:

```lua
-- Profile the Chapter 6 tick under LuaJIT's built-in sampling profiler.
-- Run with: luajit -jp=fl profile_jp.lua   (f = by function, l = by line)
package.path = "./?.lua;" .. package.path
local app = require("app")
local es = app.make(600)
for _ = 1, 100 do app.tick(es) end
```

```text
$ luajit -jp=f profile_jp.lua
56%  nearest
42%  distance
```

```text
$ luajit -jp=l profile_jp.lua
56%  app.lua:5
23%  app.lua:19
10%  app.lua:18
 6%  app.lua:17
```

The ranking agrees with Chapter 6's profile, which is reassuring. The same profiler is available from Lua code through the `jit.profile` module, so a host can start and stop it at run time (Lantern's `profile` command uses it when running on LuaJIT).

### 7.8 Controlling the JIT

The `jit` module controls compilation at run time:

- `jit.off(f, true)` disables compilation for a function and the functions it defines; `jit.on` re-enables it. Use `jit.off()` with no arguments while debugging a suspected JIT problem.
- `jit.flush()` discards all compiled traces, for example after reloading code.
- `jit.opt.start(...)` sets optimisation parameters, such as `"hotloop=20"` to compile loops sooner or `"maxtrace=2000"` to allow more traces in very large programs. The defaults suit most code.

On platforms that forbid writing executable memory (iOS, some consoles), LuaJIT runs with the JIT disabled. You still get the fast interpreter, and the FFI still works, but compiled-code speed-ups are unavailable.

### 7.9 Common mistakes

- **Assuming everything gets compiled.** Run `-jv` on your hot paths.
- **Creating closures in hot loops.** `FNEW` is not compiled, and it takes the whole loop down with it.
- **Treating numbers as integers.** LuaJIT numbers are doubles. Integers above 2^53 lose precision; use FFI 64-bit types (`1LL`) when you need exact large integers.
- **Using 5.3+ syntax.** `//`, `&` and `<const>` are syntax errors in LuaJIT. Use `math.floor`, the `bit` library and plain locals.
- **Benchmarking a cold JIT.** The first iterations run in the interpreter while counters warm up; time a steady state.
- **Polymorphic hot loops.** Mixing types or callees in one loop multiplies side traces.

### 7.10 Summary

LuaJIT is a Lua 5.1 implementation with an assembly interpreter and a tracing JIT. It records hot loops as straight-line traces specialised to the types and paths observed, guards every assumption, optimises in SSA form (including hoisting invariant loads and bounds checks out of loops and sinking allocations), and links side traces for paths that become hot later. Operations it cannot compile (closure creation, coroutine switches, some library calls) force the surrounding loop back into the interpreter, so `-jv` is the first tool to reach for. Stable types, stable shapes, simple control flow and no NYI operations in hot loops are the recipe for compiled speed, and `-jp` profiles real time including compiled code.

### Exercises

1. Run `-jv` on the Chapter 6 `tuning.lua` program, after replacing `//` with `math.floor` so that LuaJIT can parse it. Which loops compile? Which version benefits most from the JIT, and why?
2. Write a loop over an array of objects that calls `obj:update()`, where the objects belong to 2, 10 and 50 different classes in random order. Measure the time per call under LuaJIT for each case, then sort the array by class and measure again.
3. Find a loop in your own code (or in the Handbook's Skirmish project) that `-jv` reports as aborted, fix the cause, and measure the speed-up.
4. Use `-jdump=is` on a loop that reads `obj.x` and `obj.y` from a table of objects. Identify the guards that check the table's shape. What happens to the trace if one object in the array has a metatable?
5. Use `jit.opt.start("hotloop=1")` and `jit.opt.start("hotloop=500")` on the Mandelbrot kernel. Does the threshold change total run time? Explain why or why not.

## Chapter 8: The LuaJIT FFI

LuaJIT's **foreign function interface** lets Lua code declare C types and functions in plain C syntax and then use them directly: call C library functions, allocate C structs and arrays, and pass them to C, with no binding code at all. Under the JIT, FFI operations compile to the same machine code a C compiler would produce. The FFI is the main reason many projects choose LuaJIT, and the main reason its users must be careful: it removes every safety net between Lua and raw memory.

Everything in this chapter is LuaJIT-only. Section 8.9 discusses what to do on Lua 5.5.

### 8.1 Declaring and calling C functions

`ffi.cdef` parses C declarations. `ffi.C` is a namespace for the functions of the C library the process already has loaded. Calling a declared function converts Lua values to C types on the way in and C values back on the way out:

```lua
-- Declare C functions, then call them as if they were Lua functions.
local ffi = require("ffi")
ffi.cdef[[
  size_t strlen(const char *s);
  int snprintf(char *buf, size_t size, const char *fmt, ...);
  double sqrt(double x);
]]
print(ffi.C.strlen("hello, FFI"))                      -- a size_t comes back as cdata
local buf = ffi.new("char[64]")                        -- a zero-filled C array
-- Lua numbers pass to C varargs as doubles, so %d needs an explicit int:
local n = ffi.C.snprintf(buf, 64, "%s has %d bytes", "buf", ffi.new("int", ffi.sizeof(buf)))
print(n, ffi.string(buf))                              -- copy C chars into a Lua string
print(ffi.C.sqrt(2))
```

Output:

```text
10ULL
16	buf has 64 bytes
1.4142135623731
```

Three conversions in that listing deserve attention, because they cause most beginners' bugs:

1. **`strlen` returned `10ULL`.** C integer types wider than 32 bits come back as **cdata** objects (here a `size_t`, printed with the `ULL` suffix), not Lua numbers, so that no precision is lost. Use `tonumber(x)` when you want a Lua number.
2. **Variadic arguments follow C's default promotions.** A Lua number passed to the `...` of `snprintf` arrives as a `double`. The format `%d` expects an `int`, so the listing wraps the value in `ffi.new("int", ...)`. Without it, the output read `buf has 0 bytes`, silently wrong. When a C function is variadic, convert every argument to the exact type its format expects.
3. **`ffi.string(buf)`** copies bytes from C memory into a new Lua string, stopping at the first zero byte unless you pass a length.

### 8.2 Structs and arrays

`ffi.new(ctype, ...)` allocates C data inside the Lua heap, zero-filled unless you give initialisers. The `[?]` syntax declares a variable-length array whose length is the first argument. Indexing is **zero-based**, as in C, and field access uses the field names from the declaration:

```lua
-- C structs and arrays: compact, typed, and fast under the JIT.
local ffi = require("ffi")
ffi.cdef[[ typedef struct { double x, y, vx, vy; } particle; ]]
local N = 1000000
local function mb(before) collectgarbage(); return (collectgarbage("count") - before) / 1024 end

collectgarbage()
local base = collectgarbage("count")
local ps = ffi.new("particle[?]", N)       -- one block: N * 32 bytes, zero-filled
for i = 0, N - 1 do                        -- C arrays are 0-based
  ps[i].vx, ps[i].vy = 1.0, 0.5
end
local ffi_mb = mb(base)

base = collectgarbage("count")
local ts = {}                              -- the same data as Lua tables
for i = 1, N do ts[i] = { x = 0.0, y = 0.0, vx = 1.0, vy = 0.5 } end
local tables_mb = mb(base)

local function step_ffi(dt)
  for i = 0, N - 1 do
    local p = ps[i]
    p.x = p.x + p.vx * dt
    p.y = p.y + p.vy * dt
  end
end
local function step_tables(dt)
  for i = 1, N do
    local p = ts[i]
    p.x = p.x + p.vx * dt
    p.y = p.y + p.vy * dt
  end
end
local function time(f)
  local t0 = os.clock()
  for _ = 1, 20 do f(0.016) end
  return (os.clock() - t0) / 20 * 1000
end
print(string.format("tables: %6.2f ms per step, %5.1f MB", time(step_tables), tables_mb))
print(string.format("ffi:    %6.2f ms per step, %5.1f MB", time(step_ffi), ffi_mb))
print(ps[N - 1].x, ts[N].x)
```

Output:

```text
tables:  21.31 ms per step, 160.6 MB
ffi:      2.46 ms per step,  30.5 MB
0.32	0.32
```

The FFI array is about a fifth of the size of the equivalent Lua tables, because each particle is 32 bytes of raw doubles with no table header, no hash nodes and no type tags. Under the JIT, the update loop over it ran about eight times faster: every field access compiles to a single load or store at a fixed offset, with no type guard, since the FFI type already says every field is a double.

FFI memory from `ffi.new` is owned by the garbage collector (it counts in `collectgarbage("count")`, as the memory figure shows) and is freed when the cdata object becomes unreachable.

### 8.3 Metatypes: C structs with methods

`ffi.metatype(ctype, mt)` attaches a metatable to a C type, giving every instance methods and operators. The return value is a constructor for the type. This is how you write fast value types, such as vectors, colours and rectangles, in LuaJIT:

```lua
-- ffi.metatype: give a C struct methods and operators.
local ffi = require("ffi")
ffi.cdef[[ typedef struct { double x, y; } vec2; ]]

local vec2
local mt = {
  __add = function(a, b) return vec2(a.x + b.x, a.y + b.y) end,
  __mul = function(a, s) return vec2(a.x * s, a.y * s) end,
  __eq  = function(a, b) return a.x == b.x and a.y == b.y end,
  __tostring = function(v) return string.format("vec2(%g, %g)", v.x, v.y) end,
  __index = {
    length = function(v) return math.sqrt(v.x * v.x + v.y * v.y) end,
    normalized = function(v) local l = v:length(); return vec2(v.x / l, v.y / l) end,
  },
}
vec2 = ffi.metatype("vec2", mt)            -- the returned ctype is also a constructor

local a, b = vec2(3, 4), vec2(1, 1)
print(a + b, a * 2, a:length(), tostring(a:normalized()))
print(a == vec2(3, 4), ffi.istype(vec2, a), type(a))

-- Under the JIT, temporary vec2 values in a loop are usually sunk: never allocated.
local acc = vec2(0, 0)
for i = 1, 1e6 do acc = acc + vec2(1, 2) * 0.5 end
print(acc)
```

Output:

```text
vec2(4, 5)	vec2(6, 8)	5	vec2(0.6, 0.8)
true	true	cdata
vec2(500000, 1e+06)
```

Two points. First, a metatype is permanent: it cannot be changed after it is set, and its `__index` table should be complete when you call `metatype`. Second, the final loop creates two million temporary `vec2` values, yet under the JIT almost none of them are allocated: **allocation sinking** (Chapter 7) proves the temporaries never escape the loop and keeps their fields in registers. Writing `acc = acc + v * 0.5` with metatypes is idiomatic in LuaJIT and costs little more than the hand-expanded arithmetic.

### 8.4 Pointers and ownership

The FFI gives you C pointers, and with them C's ownership problems:

```lua
-- Who owns the memory? ffi.new memory is owned by the GC; malloc'd memory is not.
local ffi = require("ffi")
ffi.cdef[[ void *malloc(size_t n); void free(void *p); ]]

-- 1. Memory from ffi.new lives as long as the cdata object is referenced.
local arr = ffi.new("int[4]", 1, 2, 3, 4)
local p = arr + 1                          -- a pointer into arr: does NOT keep arr alive
print(p[0], p[2])                          -- fine while 'arr' is still referenced

-- 2. malloc'd memory: attach a finalizer with ffi.gc, or you leak it.
local freed = 0
local function cbuffer(n)
  local raw = ffi.cast("double *", ffi.C.malloc(n * ffi.sizeof("double")))
  return ffi.gc(raw, function(q) freed = freed + 1; ffi.C.free(q) end)
end
do
  for _ = 1, 3 do local b = cbuffer(1000); b[0] = 1 end
end
collectgarbage(); collectgarbage()
print("buffers freed by the collector:", freed)

-- 3. Releasing early: remove the finalizer, then free by hand.
local b = cbuffer(10)
ffi.C.free(ffi.gc(b, nil))
print("freed explicitly; finalizer cleared, so no double free")
```

Output:

```text
2	4
buffers freed by the collector:	3
freed explicitly; finalizer cleared, so no double free
```

The rules:

1. **A pointer does not keep its target alive.** `p = arr + 1` is a pointer into `arr`'s memory; if `arr` becomes unreachable and is collected, `p` dangles. Keep the owning cdata in a variable (or a table field) for as long as any pointer into it is in use. The classic bug is `local p = ffi.new("int[10]") + 0` or passing `ffi.new(...)` directly to a C function that stores the pointer: the temporary is collectable as soon as the expression finishes.
2. **Memory that C allocates is not collected.** Attach a finalizer with `ffi.gc(ptr, finalizer)`, which runs when the cdata is collected.
3. **To release early, detach the finalizer first** with `ffi.gc(ptr, nil)`, then free. Otherwise the finalizer frees it again later.
4. **C code that keeps a pointer must be told when Lua is done.** If a C library stores a pointer to FFI memory (a callback context, a buffer it will fill later), anchor the Lua object somewhere reachable, such as a table keyed by the C handle, until the library releases it.

### 8.5 Loading your own libraries

`ffi.load(name)` loads a shared library and returns a namespace for its functions. Here is a small geometry library in C:

```c
/* geom.c: a tiny C library to call through the FFI. */
#include <math.h>
#include <stddef.h>

typedef struct { double x, y; } point;

/* Total length of a polyline of n points. */
double polyline_length(const point *pts, size_t n) {
  double total = 0.0;
  for (size_t i = 1; i < n; i++) {
    double dx = pts[i].x - pts[i - 1].x, dy = pts[i].y - pts[i - 1].y;
    total += sqrt(dx * dx + dy * dy);
  }
  return total;
}

/* Fill 'out' with n points on a circle; returns how many were written. */
size_t circle(point *out, size_t n, double r) {
  for (size_t i = 0; i < n; i++) {
    double a = 2.0 * 3.141592653589793 * (double)i / (double)(n - 1);
    out[i].x = r * cos(a);
    out[i].y = r * sin(a);
  }
  return n;
}
```

```lua
-- Load our own shared library and call it with FFI arrays.
local ffi = require("ffi")
ffi.cdef[[
  typedef struct { double x, y; } point;
  double polyline_length(const point *pts, size_t n);
  size_t circle(point *out, size_t n, double r);
]]
local geom = ffi.load("./libgeom.so")       -- a library namespace, like ffi.C

local n = 100001
local pts = ffi.new("point[?]", n)
geom.circle(pts, n, 1.0)
print(string.format("circumference ~ %.6f (2*pi = %.6f)", geom.polyline_length(pts, n), 2 * math.pi))
```

```text
$ gcc -O2 -shared -fPIC -o libgeom.so geom.c -lm && luajit use_geom.lua
circumference ~ 6.283185 (2*pi = 6.283185)
```

There is no binding code: the `cdef` declarations are the binding, and they must match the C header exactly. A mismatch (a field in the wrong order, `int` where the library uses `long`) is not detected; it corrupts memory or returns garbage. For real libraries, copy declarations from the library's header, keep them in one module, and test them.

The C function ran over 100,001 points without crossing back into Lua, which is the efficient way to use C from the FFI: hand C a whole array, not one element at a time.

### 8.6 Callbacks

C functions that take function pointers (sort comparators, event handlers) can be given Lua functions by casting them to a function-pointer type:

```lua
-- Passing a Lua function to C as a callback: qsort with a Lua comparator.
local ffi = require("ffi")
ffi.cdef[[
  typedef int (*cmp_fn)(const void *, const void *);
  void qsort(void *base, size_t n, size_t size, cmp_fn cmp);
]]
local N = 10
local a = ffi.new("int[?]", N)
for i = 0, N - 1 do a[i] = (i * 7) % N end

local cb = ffi.cast("cmp_fn", function(pa, pb)
  local x = ffi.cast("const int *", pa)[0]
  local y = ffi.cast("const int *", pb)[0]
  return x < y and -1 or (x > y and 1 or 0)
end)
ffi.C.qsort(a, N, ffi.sizeof("int"), cb)
cb:free()                                  -- callbacks are a limited resource: free them

local out = {}
for i = 0, N - 1 do out[#out + 1] = a[i] end
print(table.concat(out, " "))
```

Output:

```text
0 1 2 3 4 5 6 7 8 9
```

Callbacks work, but they are the slow, fragile corner of the FFI:

- Each call from C into Lua through a callback is much slower than a Lua-to-C call, and a C function that calls back per element (such as `qsort`) is often slower than doing the work in Lua.
- The number of callback slots is limited, and each `ffi.cast` to a function pointer uses one until `cb:free()` releases it. Create callbacks once and reuse them; never cast inside a loop.
- A callback must not be called after it is freed, and must not raise an error that unwinds through C frames that are not prepared for it.

Where you can, restructure so that C returns data and Lua acts on it, instead of C calling Lua.

### 8.7 Integers, bit operations and other gotchas

LuaJIT's numbers are doubles, so the FFI is also how you get exact 64-bit integers:

```lua
-- Exact 64-bit integers in LuaJIT come from the FFI.
local ffi = require("ffi")
local big = 2^53
print(big + 1 == big)                       -- doubles cannot tell them apart
local x = 9007199254740992LL                -- an int64_t cdata literal
print(x + 1, x + 1 == x)
local u = 0xffffffffffffffffULL             -- uint64_t
print(u, u + 1)                             -- wraps around like C
print(tonumber(x), tostring(x))             -- convert back when you need a Lua number
print(bit.band(0xff00, 0x0ff0), bit.lshift(1, 40))  -- 'bit' works on 32-bit values
```

Output:

```text
true
9007199254740993LL	false
18446744073709551615ULL	0ULL
9.007199254741e+15	9007199254740992LL
3840	256
```

- Literals with an `LL` or `ULL` suffix are `int64_t` and `uint64_t` cdata. Arithmetic on them is exact 64-bit integer arithmetic with C wraparound.
- `tonumber` converts back to a Lua number, losing precision above 2^53. `tostring` keeps the exact value, with its suffix.
- The `bit` library operates on **32-bit** integers: `bit.lshift(1, 40)` is `256`, because the shift count is taken modulo 32. For 64-bit bit operations, pass 64-bit cdata (`bit.lshift(1LL, 40)`).
- Comparing cdata with `==` compares values for numbers, but pointers compare by address, and a cdata number never equals a table key holding the same Lua number. Do not use 64-bit cdata as table keys; convert with `tonumber` or `tostring` first.

### 8.8 FFI or C API?

| Question | FFI | Lua C API (Chapter 9) |
| --- | --- | --- |
| Works on | LuaJIT only | every Lua, including LuaJIT |
| Binding code | none: C declarations in Lua | a C function per binding, compiled per platform |
| Speed of calls into C | compiled inline by the JIT | a full C call through the API each time |
| Safety | none: any mistake can crash the process | the API checks types and stack usage |
| Data layout | real C structs, shareable with C | Lua tables or userdata |
| Suitable for untrusted code | never | yes, through a curated API |

Use the FFI on LuaJIT for performance-critical bindings and data, where you control all the code that uses it. Use the C API when the code must run on standard Lua, when the binding must enforce its own invariants (argument checking, lifetime tracking), or when untrusted scripts will call it.

### 8.9 On Lua 5.5

Standard Lua has no FFI, and its design (a portable C interpreter with no code generator) makes an equally fast one impossible. Third-party modules such as cffi-lua implement much of the LuaJIT FFI's API on standard Lua through libffi, which helps when porting code, but calls cost about as much as ordinary C API calls and there is no JIT to compile field accesses. On 5.5, write C modules with the C API for bindings, and use Lua tables or userdata (or parallel arrays, Chapter 2) for bulk data.

### 8.10 Security

The FFI can read and write any address in the process, call any function in any loaded library and load new libraries. **Code that can reach `require("ffi")` can do anything the host process can do.** In a sandbox (Chapter 11), remove `ffi` from `package.preload` and `package.loaded`, block `require` from finding it, and never pass cdata objects into untrusted code: a cdata pointer is a capability to write memory.

### 8.11 Common mistakes

- **Passing Lua numbers to C varargs** expecting integer formats. Convert explicitly.
- **Letting the owner of FFI memory be collected** while a pointer into it is still used.
- **Forgetting `ffi.gc` on malloc'd memory**, or freeing without detaching the finalizer.
- **Declarations that do not match the library's header.** No error, just corruption.
- **Creating callbacks in loops.** Slots run out; create once and reuse.
- **Using 64-bit cdata as table keys.** They are objects, not numbers.
- **Exposing the FFI to untrusted code.**

### 8.12 Summary

The LuaJIT FFI declares C types and functions with `ffi.cdef` and uses them directly from Lua: C library functions through `ffi.C`, other libraries through `ffi.load`, structs and arrays through `ffi.new`, methods and operators through `ffi.metatype`. Under the JIT, FFI data access compiles to plain loads and stores, which made a particle update eight times faster and five times smaller than tables. In exchange, you take on C's responsibilities: exact declarations, explicit conversions for varargs, pointer lifetimes, `ffi.gc` for C-allocated memory and care with callbacks. The FFI is LuaJIT-only and must never be reachable from untrusted code.

### Exercises

1. Declare `gettimeofday` (or `clock_gettime`) with the FFI and write `now()` returning wall-clock seconds as a Lua number with microsecond resolution.
2. Rewrite the Chapter 6 nearest-neighbour tick using an FFI array of `struct { double x, y; int hp, id; }`. Compare its speed under LuaJIT with the table version, and its memory.
3. Build a `ring_buffer(ctype, capacity)` factory that returns an object backed by an FFI array, with `push`, `pop` and `#` (via a metatype). Make it work for `double` and for a struct type.
4. Add a function `void scale(point *pts, size_t n, double k)` to `geom.c`, call it from Lua, and measure calling it once on 100,000 points against calling a one-point version 100,000 times.
5. Write a small module that wraps `malloc`/`free` buffers with `ffi.gc`, plus an explicit `release()` method that frees early and is safe to call twice.

## Chapter 9: The C API in Depth

The Handbook's Chapter 14 covered the C API's everyday use: the virtual stack, pushing and reading values, writing a C module and a userdata type. This chapter covers what goes wrong in real bindings and how to prevent it: errors that unwind through C and leak resources, strings whose memory disappears, userdata that scripts can misuse, C code that must hold Lua values between calls, and C functions that need to cooperate with coroutines. It ends with the changes to the C API in Lua 5.5.

All C listings were compiled with GCC 13.3 against the Lua 5.4.6 headers (`-I/usr/include/lua5.4 -llua5.4`) and run. Section 9.8 shows the 5.5 form of every call that differs.

### 9.1 The rules of the stack

Every C function called from Lua gets its own stack frame. Its arguments are at indices 1 to `lua_gettop(L)`; negative indices count from the top; and three kinds of **pseudo-indices** name places that are not on the stack:

- `LUA_REGISTRYINDEX`: the registry, a table only C code can reach.
- `lua_upvalueindex(n)`: the *n*th upvalue of the running C closure.
- (Lua 5.1 also had `LUA_GLOBALSINDEX` and `LUA_ENVIRONINDEX`; both are gone. Get globals with `lua_getglobal` or from the registry's `LUA_RIDX_GLOBALS` entry.)

A C function is guaranteed only `LUA_MINSTACK` (20) free slots. If it pushes more, for example while building a large result or recursing over a nested table, it must call `luaL_checkstack(L, n, msg)` first. Overflowing the stack without checking does not raise a clean error; it corrupts memory.

The discipline that keeps C bindings correct is simple to state: **at every point, know exactly what is on the stack**, and write it in a comment when it is not obvious. Most binding bugs are a value left behind or an index that was right before an earlier push moved everything.

### 9.2 Errors unwind through C

When Lua raises an error, the interpreter does not return through your C function; it jumps out of it, with `longjmp` (or a C++ exception, if Lua was compiled as C++), straight to the nearest `lua_pcall`. Any C code between the error and the `pcall` simply stops. Every `luaL_check*` function, every `lua_error`, every allocation that fails and every metamethod that raises can trigger this.

The consequence: **a C function must not hold a resource that only C knows about at any moment when an error can occur.** This program shows the failure and the fix:

```c
/* leak.c: what happens to C resources when a Lua error unwinds through C? */
#include <stdio.h>
#include <stdlib.h>
#include <lua.h>
#include <lauxlib.h>
#include <lualib.h>

static int live = 0;                         /* buffers currently allocated */
static void *xalloc(size_t n) { live++; return malloc(n); }
static void xfree(void *p) { live--; free(p); }

/* BAD: allocates, then calls a function that can raise an error. */
static int sum_bad(lua_State *L) {
  lua_Integer n = luaL_checkinteger(L, 1);
  double *tmp = xalloc((size_t)n * sizeof(double));
  double total = 0;
  for (lua_Integer i = 1; i <= n; i++) {
    tmp[i - 1] = luaL_checknumber(L, (int)i + 1);   /* may longjmp out: tmp leaks */
    total += tmp[i - 1];
  }
  xfree(tmp);
  lua_pushnumber(L, total);
  return 1;
}

/* GOOD: the buffer is owned by a userdata whose __gc frees it. */
typedef struct { double *data; } box;
static int box_gc(lua_State *L) {
  box *b = luaL_checkudata(L, 1, "demo.box");
  if (b->data) { xfree(b->data); b->data = NULL; }
  return 0;
}
static int sum_good(lua_State *L) {
  lua_Integer n = luaL_checkinteger(L, 1);
  box *b = lua_newuserdatauv(L, sizeof(box), 0);    /* on the stack, so reachable */
  b->data = NULL;
  luaL_setmetatable(L, "demo.box");
  b->data = xalloc((size_t)n * sizeof(double));
  double total = 0;
  for (lua_Integer i = 1; i <= n; i++) {
    b->data[i - 1] = luaL_checknumber(L, (int)i + 1);  /* an error now leaks nothing */
    total += b->data[i - 1];
  }
  lua_pushnumber(L, total);
  return 1;
}

static void run(lua_State *L, const char *code) {
  if (luaL_dostring(L, code) != LUA_OK) {
    fprintf(stderr, "error: %s\n", lua_tostring(L, -1));
    lua_pop(L, 1);
  }
}

int main(void) {
  lua_State *L = luaL_newstate();
  luaL_openlibs(L);
  luaL_newmetatable(L, "demo.box");
  lua_pushcfunction(L, box_gc); lua_setfield(L, -2, "__gc");
  lua_pop(L, 1);
  lua_register(L, "sum_bad", sum_bad);
  lua_register(L, "sum_good", sum_good);
  run(L,
    "for i = 1, 1000 do pcall(sum_bad, 3, 1, 2, 'oops') end\n"
    "print('after 1000 failed sum_bad calls')");
  printf("  live buffers: %d\n", live);
  live = 0;
  run(L,
    "for i = 1, 1000 do pcall(sum_good, 3, 1, 2, 'oops') end\n"
    "collectgarbage()\n"
    "print('after 1000 failed sum_good calls and a collection')");
  printf("  live buffers: %d\n", live);
  lua_close(L);
  return 0;
}
```

```text
$ gcc -O2 -Wall -o leak leak.c -I/usr/include/lua5.4 -llua5.4 && ./leak
after 1000 failed sum_bad calls
  live buffers: 1000
after 1000 failed sum_good calls and a collection
  live buffers: 0
```

`sum_bad` allocates a buffer with `malloc` and then calls `luaL_checknumber`, which raises an error on the string argument. The `longjmp` skips the `free`, and a thousand calls leak a thousand buffers. `sum_good` makes the buffer the property of a userdata **before** anything can fail. The userdata is on the Lua stack, so the collector can reach it, and its `__gc` frees the C memory whenever the userdata is collected, whether the function returned normally or not.

The patterns, in order of preference:

1. **Let Lua own it.** Allocate with `lua_newuserdatauv`, or build strings with a `luaL_Buffer`, so the memory is collected like any Lua object.
2. **Validate first, allocate second.** Check every argument before acquiring anything, so the risky part comes before the resource exists.
3. **Wrap it in a userdata with `__gc` (and `__close`)** when the resource is not memory: a file descriptor, a lock, a GPU handle.
4. **Run the risky part in a protected call** (`lua_pcall` on a helper C function) and release the resource yourself before re-raising the error with `lua_error`.

A related rule for hosts: **never call API functions that can raise errors outside a protected call.** In the host's `main`, an error with no `pcall` to catch it calls the **panic function** (`lua_atpanic`), whose default prints a message and calls `abort()`. Run all Lua code, and all setup that could fail, under `lua_pcall`.

### 9.3 Strings and lifetimes

`lua_tostring(L, i)` returns a `const char *` that points **into the Lua string object**. It stays valid only while that string is reachable from Lua. If you pop the string from the stack and nothing else refers to it, the collector may free it, and the pointer dangles. The safe patterns:

- Use the pointer only while the value stays on the stack (for the rest of the C function, if you do not pop it).
- Copy it (`strdup`, or into your own buffer) if C needs it later.
- Store the string in the registry or a user value if C needs the Lua string itself later.

A related trap: `lua_tostring` **converts numbers to strings in place**. Called on a number during a `lua_next` traversal, it changes the key on the stack and confuses `lua_next`. Use `lua_type` to check, and convert a copy (`lua_pushvalue` first) if you must.

For building strings in C, use `luaL_Buffer`: it grows on the Lua stack, so an error mid-construction leaks nothing. Remember that the buffer occupies stack slots between `luaL_buffinit` and `luaL_pushresult`, so do not use stack-relative negative indices across buffer operations.

### 9.4 Userdata done properly

A userdata type is an API that scripts will misuse, by accident or deliberately. This one, an `Entity` for the Lantern runtime, shows the complete set of protections and conveniences:

```c
/* entity.c: a userdata type done properly: checked access, methods,
   a user value for script-defined fields, __name, __tostring, __close, __gc. */
#include <stdio.h>
#include <string.h>
#include <lua.h>
#include <lauxlib.h>
#include <lualib.h>

#define ENTITY "lantern.Entity"
typedef struct { int id; double x, y; int alive; } Entity;

static int next_id = 1;

static Entity *check(lua_State *L, int i) { return luaL_checkudata(L, i, ENTITY); }

static int entity_new(lua_State *L) {
  double x = luaL_optnumber(L, 1, 0), y = luaL_optnumber(L, 2, 0);
  Entity *e = lua_newuserdatauv(L, sizeof(Entity), 1);   /* 1 user value slot */
  e->id = next_id++; e->x = x; e->y = y; e->alive = 1;
  luaL_setmetatable(L, ENTITY);
  lua_newtable(L);                       /* the script-side field table */
  lua_setiuservalue(L, -2, 1);
  return 1;
}

static int entity_move(lua_State *L) {
  Entity *e = check(L, 1);
  luaL_argcheck(L, e->alive, 1, "entity was destroyed");
  e->x += luaL_checknumber(L, 2);
  e->y += luaL_checknumber(L, 3);
  lua_settop(L, 1);                      /* return self, for chaining */
  return 1;
}

static int entity_destroy(lua_State *L) {
  Entity *e = check(L, 1);
  if (e->alive) { e->alive = 0; printf("  [C] entity %d released\n", e->id); }
  return 0;
}

static const luaL_Reg methods[] = {
  { "move", entity_move }, { "destroy", entity_destroy }, { NULL, NULL }
};

/* __index: built-in fields, then methods, then the per-entity user value table. */
static int entity_index(lua_State *L) {
  Entity *e = check(L, 1);
  const char *k = lua_tostring(L, 2);
  if (k) {
    if (k[0] == 'x' && !k[1]) { lua_pushnumber(L, e->x); return 1; }
    if (k[0] == 'y' && !k[1]) { lua_pushnumber(L, e->y); return 1; }
    if (!strcmp(k, "id"))     { lua_pushinteger(L, e->id); return 1; }
    lua_pushvalue(L, 2);
    if (lua_gettable(L, lua_upvalueindex(1)) != LUA_TNIL) return 1;   /* a method */
    lua_pop(L, 1);
  }
  lua_getiuservalue(L, 1, 1);            /* script fields */
  lua_pushvalue(L, 2);
  lua_gettable(L, -2);
  return 1;
}

static int entity_newindex(lua_State *L) {
  Entity *e = check(L, 1);
  const char *k = lua_tostring(L, 2);
  if (k && k[0] == 'x' && !k[1]) { e->x = luaL_checknumber(L, 3); return 0; }
  if (k && k[0] == 'y' && !k[1]) { e->y = luaL_checknumber(L, 3); return 0; }
  if (k && !strcmp(k, "id")) return luaL_error(L, "id is read-only");
  lua_getiuservalue(L, 1, 1);
  lua_insert(L, 2);                      /* stack: e, fields, k, v */
  lua_settable(L, 2);
  return 0;
}

static int entity_tostring(lua_State *L) {
  Entity *e = check(L, 1);
  lua_pushfstring(L, "Entity#%d(%f, %f)%s", e->id, e->x, e->y, e->alive ? "" : " [destroyed]");
  return 1;
}

int luaopen_entity(lua_State *L) {
  luaL_newmetatable(L, ENTITY);          /* also sets __name = ENTITY */
  luaL_newlib(L, methods);
  lua_pushcclosure(L, entity_index, 1);  /* method table as upvalue 1 */
  lua_setfield(L, -2, "__index");
  lua_pushcfunction(L, entity_newindex); lua_setfield(L, -2, "__newindex");
  lua_pushcfunction(L, entity_tostring); lua_setfield(L, -2, "__tostring");
  lua_pushcfunction(L, entity_destroy);  lua_setfield(L, -2, "__close");
  lua_pushcfunction(L, entity_destroy);  lua_setfield(L, -2, "__gc");
  lua_pop(L, 1);
  lua_pushcfunction(L, entity_new);
  return 1;                              /* require("entity") returns the constructor */
}
```

```c
/* host.c: a minimal host that preloads the entity module and runs a script
   with a traceback message handler. */
#include <stdio.h>
#include <lua.h>
#include <lauxlib.h>
#include <lualib.h>

int luaopen_entity(lua_State *L);

static int traceback(lua_State *L) {     /* message handler: add a stack trace */
  const char *msg = lua_tostring(L, 1);
  luaL_traceback(L, L, msg ? msg : "(error object is not a string)", 1);
  return 1;
}

int main(int argc, char **argv) {
  lua_State *L = luaL_newstate();
  luaL_openlibs(L);
  luaL_requiref(L, "entity", luaopen_entity, 0);   /* package.loaded.entity */
  lua_pop(L, 1);
  lua_pushcfunction(L, traceback);
  int handler = lua_gettop(L);
  if (luaL_loadfile(L, argc > 1 ? argv[1] : "script.lua") != LUA_OK ||
      lua_pcall(L, 0, 0, handler) != LUA_OK) {
    fprintf(stderr, "%s\n", lua_tostring(L, -1));
    lua_close(L);
    return 1;
  }
  lua_close(L);
  return 0;
}
```

```lua
local Entity = require("entity")
local e = Entity(10, 20)
print(e, e.id, e.x)
e:move(1, 2):move(1, 2)                  -- methods chain
e.hp = 100                               -- a script-defined field, stored in the user value
e.x = 0
print(e, "hp =", e.hp)
print(pcall(function() e.id = 5 end))
print(pcall(e.move, {}, 1, 1))           -- wrong type is caught by luaL_checkudata
do
  local tmp <close> = Entity()           -- released deterministically at block exit
  print("inside block:", tmp)
end
print("after block")
e:destroy()
print(e, pcall(e.move, e, 1, 1))
```

```text
$ gcc -O2 -Wall -o host host.c entity.c -I/usr/include/lua5.4 -llua5.4 && ./host entity_demo.lua
Entity#1(10.0, 20.0)	1	10.0
Entity#1(0.0, 24.0)	hp =	100
false	entity_demo.lua:8: id is read-only
false	bad argument #1 to '?' (lantern.Entity expected, got table)
inside block:	Entity#2(0.0, 0.0)
  [C] entity 2 released
after block
  [C] entity 1 released
Entity#1(0.0, 24.0) [destroyed]	false	bad argument #1 to '?' (entity was destroyed)
```

What each part does:

- **`luaL_newmetatable(L, ENTITY)` and `luaL_checkudata`.** The metatable is registered under a unique name, and every method checks its argument against it. Passing a table, or a userdata of another type, produces a clean error (`lantern.Entity expected, got table`) instead of a crash from reinterpreting someone else's memory. `luaL_newmetatable` also sets `__name`, which error messages and `tostring` use.
- **A user value** (`lua_newuserdatauv(L, size, 1)` plus `lua_setiuservalue`) holds a Lua table attached to each entity. The `__index` and `__newindex` metamethods serve the C fields (`x`, `y`, `id`) from the struct and send every other key to that table, so scripts can add their own fields (`e.hp = 100`) without C knowing about them. Lua 5.4 and later allow any number of user values per userdata.
- **Methods through an upvalue.** `__index` is a C closure with the method table as its upvalue, so looking up `move` needs no global and no registry access.
- **A liveness flag.** `destroy` releases the entity but cannot make the userdata disappear: scripts may still hold references. Every method checks `alive` and raises a clear error, rather than touching released state.
- **`__close` and `__gc` both call `destroy`**, which is idempotent. A script can release an entity deterministically with `local e <close> = Entity()`, and the collector releases any it forgets.
- **Read-only fields** are enforced in `__newindex`.

### 9.5 Holding Lua values in C

C code often needs to keep a Lua value between calls: a callback to call later, a configuration table, an object the C side owns. A pointer from `lua_topointer` is not a reference and does not keep the value alive. The tools that do:

| Tool | Use for |
| --- | --- |
| `luaL_ref(L, LUA_REGISTRYINDEX)` / `luaL_unref` | values C holds for an open-ended time, identified by an integer |
| registry fields with a unique key (a string with your module's prefix, or a light userdata of a static variable's address) | per-state singletons, such as a module's metatable or configuration |
| upvalues of C closures (`lua_pushcclosure(L, f, n)`) | state shared by a group of functions, with no global lookup |
| user values of a userdata | Lua values that belong to one C object |

This timer service combines three of them. The service state lives in a userdata stored as an upvalue of the `after` function (so there are no C globals, and several Lua states can each have their own service), and each pending callback is held by a registry reference until it fires:

```c
/* refs.c: C code that holds on to Lua values between calls, safely.
   A timer service: Lua registers callbacks; C fires them later. */
#include <stdio.h>
#include <lua.h>
#include <lauxlib.h>
#include <lualib.h>

#define MAX_TIMERS 16
typedef struct { int ref; double due; } Timer;
typedef struct { Timer timers[MAX_TIMERS]; int count; double now; } Service;

/* The service lives in a userdata stored as an upvalue of every function,
   so there are no C globals and several Lua states can coexist. */
static Service *service(lua_State *L) { return lua_touserdata(L, lua_upvalueindex(1)); }

static int after(lua_State *L) {                 /* after(seconds, f) */
  Service *s = service(L);
  double delay = luaL_checknumber(L, 1);
  luaL_checktype(L, 2, LUA_TFUNCTION);
  luaL_argcheck(L, s->count < MAX_TIMERS, 1, "too many timers");
  lua_settop(L, 2);
  int ref = luaL_ref(L, LUA_REGISTRYINDEX);      /* pops f, keeps it alive */
  s->timers[s->count++] = (Timer){ ref, s->now + delay };
  return 0;
}

static void advance(lua_State *L, Service *s, double dt) {
  s->now += dt;
  for (int i = 0; i < s->count; ) {
    if (s->timers[i].due <= s->now) {
      int ref = s->timers[i].ref;
      s->timers[i] = s->timers[--s->count];     /* remove before calling */
      lua_rawgeti(L, LUA_REGISTRYINDEX, ref);
      luaL_unref(L, LUA_REGISTRYINDEX, ref);     /* release our hold on f */
      lua_pushnumber(L, s->now);
      if (lua_pcall(L, 1, 0, 0) != LUA_OK) {     /* a bad callback must not kill the host */
        fprintf(stderr, "timer error: %s\n", lua_tostring(L, -1));
        lua_pop(L, 1);
      }
    } else i++;
  }
}

int main(void) {
  lua_State *L = luaL_newstate();
  luaL_openlibs(L);
  Service *s = lua_newuserdatauv(L, sizeof(Service), 0);
  s->count = 0; s->now = 0;
  lua_pushvalue(L, -1);
  lua_pushcclosure(L, after, 1);                 /* 'after' with the service as upvalue */
  lua_setglobal(L, "after");
  lua_setfield(L, LUA_REGISTRYINDEX, "timer.service");  /* keep the service alive */
  if (luaL_dostring(L,
      "after(0.5, function(t) print('half a second', t) end)\n"
      "after(0.2, function(t) print('fifth', t); after(0.2, function(t2) print('chained', t2) end) end)\n"
      "after(0.3, function() error('this callback is broken') end)") != LUA_OK)
    fprintf(stderr, "%s\n", lua_tostring(L, -1));
  for (int frame = 0; frame < 8; frame++) advance(L, s, 0.1);
  printf("timers left: %d\n", s->count);
  lua_close(L);
  return 0;
}
```

```text
$ gcc -O2 -Wall -o refs refs.c -I/usr/include/lua5.4 -llua5.4 && ./refs 2>&1
fifth	0.2
timer error: [string "after(0.5, function(t) print('half a second',..."]:3: this callback is broken
chained	0.4
half a second	0.5
timers left: 0
```

Three details matter in `advance`. It removes the timer from its array *before* calling the callback, because the callback may register new timers (as the second one does) and change the array. It releases the registry reference before the call, since the function is safely on the stack. And it calls each callback with `lua_pcall`, so a broken script (the third timer) produces an error message instead of unwinding through the host's frame loop.

### 9.6 Calling Lua from C, with a traceback

`lua_pcall(L, nargs, nresults, msgh)` takes a **message handler**: the stack index of a function that is called with the error object *before* the stack unwinds, while the frames of the failing code still exist. That is the only moment a traceback can be produced. The host in Section 9.4 installs one built on `luaL_traceback`; every host should, because an error message without a stack trace is a poor thing to debug from a player's log file.

Three rules for calling Lua from C:

1. Push the function and its arguments, call, and pop the results; leave the stack as you found it.
2. Use `lua_pcall` with a handler for anything that runs user code. Use `lua_call` only where an error should propagate to your own caller, which must itself be protected.
3. Treat a non-`LUA_OK` status as normal operation. Scripts fail; the host must report the failure and carry on.

### 9.7 C functions and coroutines

A Lua coroutine can yield from any depth of Lua calls, because Lua frames live on the coroutine's own Lua stack. A C frame lives on the C stack, which the coroutine does not own, so it cannot be suspended. If a C function calls Lua code with `lua_call` and that code yields, Lua raises "attempt to yield across a C-call boundary".

Lua 5.2 and later solve this with **continuations**. A C function calls Lua with `lua_callk` or `lua_pcallk`, passing a continuation function. If the callee yields, Lua abandons the C frame; when the coroutine is resumed and the callee returns, Lua calls the continuation instead of returning into the abandoned frame. For this to work, all of the C function's state must live on the Lua stack, not in C locals:

```c
/* yield.c: a C function that calls Lua callbacks which may yield. */
#include <stdio.h>
#include <lua.h>
#include <lauxlib.h>
#include <lualib.h>

/* each_plain(t, f): calls f(t[i]) for i = 1..#t with lua_call.
   If f yields, Lua cannot save this C frame: an error results. */
static int each_plain(lua_State *L) {
  luaL_checktype(L, 1, LUA_TTABLE);
  luaL_checktype(L, 2, LUA_TFUNCTION);
  lua_Integer n = luaL_len(L, 1);
  for (lua_Integer i = 1; i <= n; i++) {
    lua_pushvalue(L, 2);
    lua_geti(L, 1, i);
    lua_call(L, 1, 0);
  }
  return 0;
}

/* each_k: the same loop written so it can be suspended. All loop state lives
   on the Lua stack (index 3 holds i), and the continuation resumes the loop. */
static int each_k_continue(lua_State *L, int status, lua_KContext ctx);

static int each_k_loop(lua_State *L) {
  lua_Integer n = luaL_len(L, 1);
  for (lua_Integer i = lua_tointeger(L, 3); i <= n; i = lua_tointeger(L, 3)) {
    lua_pushinteger(L, i + 1);
    lua_replace(L, 3);                   /* save the next index before calling */
    lua_pushvalue(L, 2);
    lua_geti(L, 1, i);
    lua_callk(L, 1, 0, 0, each_k_continue);   /* if f yields, we resume below */
  }
  return 0;
}

static int each_k_continue(lua_State *L, int status, lua_KContext ctx) {
  (void)status; (void)ctx;
  return each_k_loop(L);                 /* pick the loop up where it left off */
}

static int each_k(lua_State *L) {
  luaL_checktype(L, 1, LUA_TTABLE);
  luaL_checktype(L, 2, LUA_TFUNCTION);
  lua_settop(L, 2);
  lua_pushinteger(L, 1);                 /* index 3: next element */
  return each_k_loop(L);
}

int main(void) {
  lua_State *L = luaL_newstate();
  luaL_openlibs(L);
  lua_register(L, "each_plain", each_plain);
  lua_register(L, "each_k", each_k);
  const char *script =
    "for _, each in ipairs{ {'each_plain', each_plain}, {'each_k', each_k} } do\n"
    "  local co = coroutine.wrap(function()\n"
    "    each[2]({'a', 'b', 'c'}, function(v) coroutine.yield(v) end)\n"
    "    return 'done'\n"
    "  end)\n"
    "  local ok, r1 = pcall(co)\n"
    "  if not ok then print(each[1], 'failed:', r1)\n"
    "  else print(each[1], r1, co(), co(), co()) end\n"
    "end\n";
  if (luaL_dostring(L, script) != LUA_OK) fprintf(stderr, "%s\n", lua_tostring(L, -1));
  lua_close(L);
  return 0;
}
```

```text
$ gcc -O2 -Wall -o yield yield.c -I/usr/include/lua5.4 -llua5.4 && ./yield
each_plain	failed:	attempt to yield across a C-call boundary
each_k	a	b	c	done
```

`each_k` keeps its loop index in stack slot 3 and saves the next index *before* each call, so the continuation can carry on from the right place. The same technique lets C functions yield themselves (`lua_yieldk`), which is how a host can offer blocking-looking operations such as `wait(seconds)` or `http.get(url)` to scripts running in coroutines. Chapter 14 builds a scheduler on it.

If your C function only calls Lua callbacks that should never yield (comparison functions, for example), `lua_call` is fine, and the "attempt to yield" error is the correct response to a callback that tries.

### 9.8 Changes in the Lua 5.5 C API

Most of the API is unchanged between 5.4 and 5.5. The differences you are likely to meet, from the 5.5.1 headers:

| Area | Lua 5.4 | Lua 5.5 |
| --- | --- | --- |
| Creating a state with your own allocator | `lua_newstate(f, ud)` | `lua_newstate(f, ud, seed)`: a third argument seeds string hashing; use `luaL_makeseed(L)` for a random seed |
| Opening libraries | `luaL_openlibs(L)`, or `luaL_requiref` per library | `luaL_openlibs` is now a macro for `luaL_openselectedlibs(L, ~0, 0)`; the new function takes bit masks (`LUA_GLIBK`, `LUA_TABLIBK`, `LUA_STRLIBK`, ...) of libraries to load and to preload |
| External strings | none | `lua_pushexternalstring(L, s, len, falloc, ud)` pushes a string whose bytes stay in your memory; Lua calls `falloc` to release them when the string is collected |
| Resetting a coroutine | `lua_resetthread` (5.4.0 to 5.4.5), `lua_closethread` (5.4.6) | `lua_closethread(L, from)`; `lua_resetthread` remains as a macro |
| Collector parameters | `lua_gc(L, LUA_GCINC, pause, stepmul, stepsize)` | `lua_gc(L, LUA_GCPARAM, LUA_GCPPAUSE, value)` and friends; `LUA_GCINC` and `LUA_GCGEN` take no parameters; `LUA_GCSTEP` counts bytes |
| Warnings | `luaL_newstate` starts with warnings **off** | `luaL_newstate` starts with warnings **on** (the standalone `lua` still turns them off) |

The last row is easy to miss. An embedded 5.5 state prints `Lua warning: error in __gc (...)` to standard error when a finalizer fails, where an embedded 5.4 state stayed silent. That is an improvement, but a host that captures standard error for its own purposes should install its own warning function with `lua_setwarnf`.

A host that must compile against both versions can hide the differences behind a few macros:

```c
#if LUA_VERSION_NUM >= 505
#  define lantern_newstate(f, ud)  lua_newstate((f), (ud), luaL_makeseed(NULL))
#else
#  define lantern_newstate(f, ud)  lua_newstate((f), (ud))
#endif
```

### 9.9 Threads and states

A `lua_State` is not thread-safe. Two OS threads must never use the same state, or two states that share a main state (coroutines created with `lua_newthread`), at the same time, unless you rebuild Lua with `lua_lock` and `lua_unlock` defined, which serialises everything and is rarely worth it. The usual architectures are:

- **One state per OS thread**, communicating by copying data (strings, serialised tables) through queues the host provides.
- **One state, one thread**, with other threads posting work to it.

A coroutine created with `lua_newthread` is not an OS thread. It shares the global state (the heap, the registry, the string table) with its parent and must be run from the same OS thread.

### 9.10 Common mistakes

- **Allocating a C resource, then calling something that can raise an error.** Make Lua own it, or validate first.
- **Calling API functions outside protected mode in the host.** Errors there call the panic handler and abort.
- **Keeping `lua_tostring` pointers after popping the string.**
- **`lua_tostring` on a key during `lua_next`.** It converts numbers in place.
- **Trusting a userdata's type without `luaL_checkudata`.**
- **Storing Lua values in C globals or behind raw pointers.** Use references, upvalues or user values.
- **Calling yielding Lua code with `lua_call`.** Use `lua_callk` with a continuation, and keep state on the stack.
- **Pushing more than 20 values without `luaL_checkstack`.**

### 9.11 Summary

C functions work on a private stack window, with pseudo-indices for the registry and upvalues, and are guaranteed only 20 slots without `luaL_checkstack`. Errors unwind through C by `longjmp`, so C must never hold an unowned resource when an error can occur; userdata with `__gc` and `__close`, `luaL_Buffer` and validate-first ordering prevent leaks. String pointers live only as long as their strings. Robust userdata types check their type, carry a liveness flag, store script fields in user values and release resources idempotently. C keeps Lua values alive with registry references, upvalues and user values, never raw pointers. Continuations (`lua_callk`, `lua_yieldk`) let C cooperate with coroutines. Lua 5.5 changes `lua_newstate`, library opening, collector parameters and the default for warnings, and adds external strings.

### Exercises

1. Write a C function `read_numbers(path)` that opens a file, reads numbers into a dynamically grown array and returns them as a Lua table. Make it leak-free when the file contains a non-number (the function should raise an error) by applying the patterns of Section 9.2. Prove it with a counter as in `leak.c`.
2. Add a `__eq` metamethod to `Entity` that compares ids, and a `__lt` that orders by id. What happens if a script compares an entity with a table?
3. Extend the timer service with `cancel(handle)`: `after` returns a handle (a light userdata or an integer), and `cancel` releases the reference. Make sure cancelling an already fired timer is harmless.
4. Write a C function `wait(seconds)` that yields the running coroutine with `lua_yieldk`, and a host loop in C that resumes each waiting coroutine when its time comes. Test it with three scripts that print and wait different amounts.
5. Compile one of this chapter's hosts against both 5.4 and 5.5 headers (if you have 5.5 available) using version macros for the calls in Section 9.8. Install a warning function that prefixes warnings with the script's name.

## Chapter 10: Embedding Lua in a Real Host

Chapter 9 covered the individual API calls. This chapter is about architecture: how to structure a program that embeds Lua so that scripts are productive to write, cannot take the host down, stay within memory limits, and can be changed while the program runs. The result is the core of the Lantern runtime, about 150 lines of C and 100 of Lua, run end to end with a misbehaving set of scripts.

### 10.1 Decisions to make first

Every embedding answers the same questions, explicitly or by accident. Answer them explicitly.

1. **Who owns the main loop?** In almost every game and application, the host does: it calls into Lua at defined points (each frame, each event, each request). Letting Lua own the loop makes the host a library of Lua and is right only for tools that are mostly script.
2. **One state or many?** One state is simplest and lets scripts share data cheaply. Several states isolate scripts from each other completely (separate heaps, separate globals, separate collectors) and allow parallelism across OS threads, at the cost of copying data between them. Lantern uses one state, with per-script environments for isolation of globals, and Chapter 11 discusses when to split.
3. **How thick is each side?** A common and effective split is **thin C, thick Lua**: C owns the process, the frame loop, memory, files and anything performance-critical; a Lua "boot" module owns script loading, entities and error policy, because that logic changes often and is easier to write in Lua. Lantern follows it.
4. **What happens when a script fails?** Decide the policy before the first bug: log and continue, retry, disable the script, or stop the program. A script error must never be an unhandled condition in the host.
5. **What is the API surface?** A small, deliberate set of functions and types that scripts may use, designed for the host's needs, not a mirror of the host's internals.

### 10.2 The C half

Here is Lantern's host. It creates a state with a custom allocator that enforces a memory budget, installs a panic handler and a warning function, loads the boot module, spawns three entities from three scripts, and runs six frames. Between frames it checks script files' modification times and asks the boot module to reload any that changed. To exercise everything, it also plays the part of a level designer: it writes the scripts at start-up (one has a bug, one leaks memory) and edits one of them while the game runs:

```c
/* host.c: the C half of the Lantern host: a memory-limited state, a panic
   handler, a warning function, hot reload by file timestamp, and a frame loop. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <lua.h>
#include <lauxlib.h>
#include <lualib.h>

/* ---- memory accounting and a hard limit ---- */
typedef struct { size_t used, peak, limit; } Mem;

static void *budget_alloc(void *ud, void *ptr, size_t osize, size_t nsize) {
  Mem *m = ud;
  if (ptr == NULL) osize = 0;               /* for new blocks, osize is a type code */
  if (nsize == 0) { free(ptr); m->used -= osize; return NULL; }
  if (nsize > osize && m->used + (nsize - osize) > m->limit)
    return NULL;                            /* Lua turns this into "not enough memory" */
  void *p = realloc(ptr, nsize);
  if (p) { m->used = m->used - osize + nsize; if (m->used > m->peak) m->peak = m->used; }
  return p;
}

static int panic(lua_State *L) {            /* last resort: an error outside any pcall */
  fprintf(stderr, "PANIC: %s\n", lua_tostring(L, -1));
  return 0;                                 /* Lua will abort() after this returns */
}

static void warning(void *ud, const char *msg, int tocont) {
  (void)ud;
  fprintf(stdout, "%s%s", msg, tocont ? "" : "\n");
}

/* ---- calling into the boot module ---- */
static int traceback(lua_State *L) {
  luaL_traceback(L, L, lua_tostring(L, 1), 1);
  return 1;
}

/* Call lantern[fn](arg) in protected mode. Returns 1 on success. */
static int call_boot(lua_State *L, int boot_ref, const char *fn, const char *sarg, double narg) {
  lua_pushcfunction(L, traceback);
  int h = lua_gettop(L);
  lua_rawgeti(L, LUA_REGISTRYINDEX, boot_ref);
  lua_getfield(L, -1, fn);
  lua_remove(L, -2);                        /* stack: traceback, function */
  if (sarg) lua_pushstring(L, sarg); else lua_pushnumber(L, narg);
  int ok = lua_pcall(L, 1, 1, h) == LUA_OK;
  if (!ok) fprintf(stdout, "host: %s failed: %s\n", fn, lua_tostring(L, -1));
  lua_settop(L, h - 1);
  return ok;
}

static void write_file(const char *path, const char *text) {
  FILE *f = fopen(path, "w");
  if (f) { fputs(text, f); fclose(f); }
}

static long long stamp(const char *path) { /* modification time in nanoseconds */
  struct stat st;
  if (stat(path, &st) != 0) return 0;
  return (long long)st.st_mtim.tv_sec * 1000000000LL + st.st_mtim.tv_nsec + st.st_size;
}

int main(void) {
  Mem mem = { 0, 0, 2 * 1024 * 1024 };     /* a 2 MB budget for all scripts */
  lua_State *L = lua_newstate(budget_alloc, &mem);
  if (!L) return 1;
  lua_atpanic(L, panic);
  lua_setwarnf(L, warning, NULL);
  luaL_openlibs(L);

  /* The scripts a level designer might have written. */
  write_file("scripts/mover.lua",
    "local M = {}\n"
    "function M.init(s) s.x = 0 end\n"
    "function M.update(s, dt) s.x = s.x + 1 end\n"
    "return M\n");
  write_file("scripts/greeter.lua",
    "local M = {}\n"
    "function M.update(s, dt)\n"
    "  s.n = (s.n or 0) + 1\n"
    "  if s.n == 2 then local t = nil; return t.boom end   -- a bug on frame 2\n"
    "  say('greeter frame', s.n)\n"
    "end\n"
    "return M\n");
  write_file("scripts/hog.lua",
    "local M = {}\n"
    "function M.init(s) s.junk = {} end\n"
    "function M.update(s, dt) s.junk[#s.junk + 1] = string.rep('x', 400000) end\n"
    "return M\n");

  if (luaL_loadfilex(L, "boot.lua", "t") != LUA_OK || lua_pcall(L, 0, 1, 0) != LUA_OK) {
    fprintf(stderr, "boot failed: %s\n", lua_tostring(L, -1));
    return 1;
  }
  int boot = luaL_ref(L, LUA_REGISTRYINDEX);

  const char *names[] = { "mover", "greeter", "hog" };
  long long stamps[3];
  for (int i = 0; i < 3; i++) {
    call_boot(L, boot, "spawn", names[i], 0);
    char path[64]; snprintf(path, sizeof path, "scripts/%s.lua", names[i]);
    stamps[i] = stamp(path);
  }

  for (int frame = 1; frame <= 6; frame++) {
    /* Simulate a designer editing mover.lua while the game runs. */
    if (frame == 4) write_file("scripts/mover.lua",
      "local M = {}\nfunction M.update(s, dt) s.x = s.x + 10 end\nreturn M end\n");  /* typo */
    if (frame == 5) write_file("scripts/mover.lua",
      "local M = {}\nfunction M.update(s, dt) s.x = s.x + 10 end\nreturn M\n");      /* fixed */

    for (int i = 0; i < 3; i++) {          /* hot reload anything that changed */
      char path[64]; snprintf(path, sizeof path, "scripts/%s.lua", names[i]);
      long long s = stamp(path);
      if (s != stamps[i]) { stamps[i] = s; call_boot(L, boot, "reload", names[i], 0); }
    }
    call_boot(L, boot, "update", NULL, 1.0 / 60);

    lua_rawgeti(L, LUA_REGISTRYINDEX, boot);
    lua_getfield(L, -1, "report");
    const char *report = lua_pcall(L, 0, 1, 0) == LUA_OK ? lua_tostring(L, -1) : "?";
    printf("frame %d: %-28s heap %4zu KB (peak %4zu KB)\n",
           frame, report, mem.used / 1024, mem.peak / 1024);
    lua_settop(L, 0);
  }
  lua_close(L);
  printf("after lua_close: %zu bytes still allocated\n", mem.used);
  return 0;
}
```

Three parts of this host matter for any embedding.

**The allocator.** `lua_newstate` takes an allocation function, which Lua calls for every allocation, reallocation and free. The allocator here keeps an exact count of bytes in use and the peak, and refuses any growth beyond a 2 MB budget by returning `NULL`. Lua responds to a refused allocation with a memory error, which unwinds like any other error to the nearest protected call. One subtlety from the manual: when `ptr` is `NULL`, `osize` does not hold a size but a code for the type of object being created, so the allocator must treat it as zero. (On 5.5, `lua_newstate` also takes a seed; see Section 9.8.)

**The panic handler and warning function.** The panic handler is the last line of defence, called if an error escapes every protected call; after it returns, Lua calls `abort`. In a well-built host it never runs, because every call into Lua is protected. The warning function receives messages such as errors in finalizers (Chapter 5); routing them into the host's log means they are seen.

**Every call into Lua is protected.** `call_boot` pushes a traceback handler, looks up the boot function, and calls it with `lua_pcall`. If anything fails, the host logs it and carries on with the next frame.

### 10.3 The Lua half

The boot module owns the script lifecycle:

```lua
-- boot.lua: the Lua half of the Lantern host. C owns the process, the frame
-- loop, memory and files; this module owns scripts, entities and error policy.
local lantern = {}
local scripts = {}      -- name -> { module = table, failures = n, disabled = bool }
local entities = {}     -- list of { id = n, script = name, state = table }
local next_id = 1

local function log(fmt, ...) io.write("  [lantern] ", string.format(fmt, ...), "\n") end

-- The API every script sees. Scripts get their own environment whose
-- __index is this table, so they cannot overwrite it or each other's globals.
local api = { math = math, string = string, table = table, pairs = pairs,
              ipairs = ipairs, tostring = tostring, type = type, error = error }
function api.say(...) io.write("  [script] ", table.concat({ ... }, " "), "\n") end

local function load_module(name)
  local path = "scripts/" .. name .. ".lua"
  local env = setmetatable({}, { __index = api })
  local chunk, err = loadfile(path, "t", env)          -- text only: never bytecode
  if not chunk then return nil, err end
  local ok, mod = pcall(chunk)
  if not ok then return nil, mod end
  if type(mod) ~= "table" or type(mod.update) ~= "function" then
    return nil, path .. ": a script must return a table with an update function"
  end
  return mod
end

function lantern.spawn(name)
  local s = scripts[name]
  if not s then
    local mod, err = load_module(name)
    if not mod then log("cannot load %s: %s", name, err); return nil end
    s = { module = mod, failures = 0 }
    scripts[name] = s
  end
  local e = { id = next_id, script = name, state = {} }
  next_id = next_id + 1
  if s.module.init then s.module.init(e.state) end
  entities[#entities + 1] = e
  return e.id
end

-- Hot reload: swap the code, keep every entity's state. A broken new version
-- is rejected and the old code keeps running.
function lantern.reload(name)
  local s = scripts[name]
  if not s then return end
  local mod, err = load_module(name)
  if not mod then log("reload of %s rejected, old version kept: %s", name, err); return end
  s.module, s.failures, s.disabled = mod, 0, false
  log("reloaded %s", name)
end

local function handler(msg)                             -- runs before the stack unwinds
  return debug.traceback(tostring(msg), 2)
end

local function quarantine(name, why)
  scripts[name].disabled = true
  for i = #entities, 1, -1 do                           -- drop its entities and their state
    if entities[i].script == name then table.remove(entities, i) end
  end
  log("script %s disabled: %s", name, why)
end

function lantern.update(dt)
  local quarantined = false
  for i = 1, #entities do
    local e = entities[i]
    local s = e and scripts[e.script]
    if s and not s.disabled then
      local ok, err = xpcall(s.module.update, handler, e.state, dt)
      if not ok then
        s.failures = s.failures + 1
        local first = tostring(err):match("^[^\n]*")    -- first line of the message
        if first == "not enough memory" or s.failures >= 3 then
          quarantine(e.script, first)
          quarantined = true
        else
          log("error in %s (entity %d), failure %d of 3: %s", e.script, e.id, s.failures, first)
        end
      end
    end
  end
  if quarantined then collectgarbage() end              -- return the memory at once
end

function lantern.report()
  local parts = {}
  for _, e in ipairs(entities) do
    parts[#parts + 1] = string.format("%s#%d%s", e.script, e.id,
      e.state.x and string.format("(x=%g)", e.state.x) or "")
  end
  return table.concat(parts, " ")
end

return lantern
```

The design decisions it encodes:

- **Scripts are modules with callbacks.** Each script returns a table with an `update(state, dt)` function and optionally `init(state)`. The host never calls arbitrary global functions in scripts, so a script's interface is explicit and checkable at load time.
- **State is separate from code.** Each entity's state is a table that the boot module owns and passes to the script's functions. Scripts keep no per-entity state in upvalues or globals. This one rule is what makes hot reloading trivial (Section 10.5).
- **Each script gets its own environment** whose `__index` is the API table. A script can create globals, but they land in its own environment; it cannot overwrite `say`, break another script's globals or see the host's internals. This is not yet a security sandbox (Chapter 11 makes it one), but it prevents most accidents.
- **Scripts are loaded as text only** (mode `"t"`), never as bytecode (Section 4.8).
- **The error policy is explicit.** Each call runs under `xpcall` with a traceback handler. A script that fails three times, or runs out of memory, is **quarantined**: disabled, its entities removed, and their state released. Other scripts keep running.

### 10.4 Running it

```text
$ mkdir -p scripts && gcc -O2 -Wall -o host host.c -I/usr/include/lua5.4 -llua5.4 && ./host
  [script] greeter frame 1
frame 1: mover#1(x=1) greeter#2 hog#3 heap  425 KB (peak  816 KB)
  [lantern] error in greeter (entity 2), failure 1 of 3: scripts/greeter.lua:4: attempt to index a nil value (local 't')
frame 2: mover#1(x=2) greeter#2 hog#3 heap  817 KB (peak 1207 KB)
  [script] greeter frame 3
frame 3: mover#1(x=3) greeter#2 hog#3 heap 1207 KB (peak 1599 KB)
  [lantern] reload of mover rejected, old version kept: scripts/mover.lua:3: <eof> expected near 'end'
  [script] greeter frame 4
frame 4: mover#1(x=4) greeter#2 hog#3 heap 1599 KB (peak 1990 KB)
  [lantern] reloaded mover
  [script] greeter frame 5
  [lantern] script hog disabled: not enough memory
frame 5: mover#1(x=14) greeter#2      heap   34 KB (peak 1991 KB)
  [script] greeter frame 6
frame 6: mover#1(x=24) greeter#2      heap   34 KB (peak 1991 KB)
after lua_close: 0 bytes still allocated
```

Follow the run frame by frame:

- **Frames 1 to 3.** `mover` increments its `x`. `greeter` crashes on frame 2 (it indexes a nil local); the boot module logs the error with the script name, entity and failure count, and the greeter carries on in frame 3. `hog` appends a 400 KB string to its state every frame, and the heap grows by about 400 KB per frame.
- **Frame 4.** Before the frame, the host wrote a new `mover.lua` with a syntax error. The reload is **rejected**, the error is logged, and the old version keeps running: `x` reaches 4. A designer's typo must never break the running game.
- **Frame 5.** The fixed file arrives and is reloaded. The entity's state survives the reload, so `x` continues from 4 and the new code adds 10 per frame. In the same frame, `hog`'s next allocation would exceed the 2 MB budget; the allocator refuses, Lua raises "not enough memory", the boot module quarantines `hog`, and the collection that follows returns the heap to 34 KB.
- **After `lua_close`**, the allocator's count is exactly zero: every byte Lua allocated was returned.

### 10.5 Hot reloading

Hot reloading is the single most valuable feature an embedding can offer designers, and it is easy if you design for it from the start.

The rule is the one from Section 10.3: **code holds no state; state holds no code.** If every piece of per-entity and per-level data lives in tables the host owns, reloading is just replacing the module table, as `lantern.reload` does. If scripts keep state in upvalues or module-level locals, a reload throws that state away, and you are into the much harder territory of transplanting it: matching old upvalues to new ones by name with `debug.getupvalue` and joining them with `debug.upvaluejoin` (Section 3.5). That works for simple cases and fails subtly for others.

Three refinements for production:

1. **Validate before swapping.** Load and check the new module completely (it returned a table, `update` is a function, perhaps a `version` field) before touching the old one. Lantern rejects anything that fails.
2. **Offer a migration hook.** If a new version changes the shape of state (renames a field, say), let the module export `migrate(state, old_version)`, and call it on every entity after a successful reload.
3. **Keep references indirect.** Code that stores `local update = scripts.mover.module.update` holds the old function forever. Always look up the current module at call time, as `lantern.update` does.

On LuaJIT, call `jit.flush()` after a reload if old traces might still run the replaced code paths; they will be recompiled for the new code.

### 10.6 Memory budgets

A counting allocator is cheap: one addition per allocation. It gives you three things you cannot get otherwise:

- **Exact accounting**, independent of `collectgarbage("count")`, which a script can call but cannot fake.
- **A hard limit.** A runaway or malicious script hits a memory error instead of exhausting the machine. The error is ordinary: it unwinds to the protected call, and the host decides what to do.
- **Attribution**, if you need it. With one state per script (or per mod), each state can have its own budget. With one state, you can only attribute memory approximately, by measuring around each script's calls.

Two cautions. When the budget is nearly full, *any* allocation can fail, including in your boot module's error handling, so the error path must allocate as little as possible and the policy should free memory (as the quarantine does) before doing anything else. And memory errors do not call the message handler of `xpcall` (the manual says so explicitly), so the error object is the plain string "not enough memory", with no traceback.

### 10.7 Designing the API scripts see

The API is a contract with every script ever written for your host. Guidelines that hold up:

1. **Expose handles, not pointers.** An entity should be an id (with a generation counter to detect reuse) or a userdata with a liveness flag (Section 9.4), never a raw pointer that dangles when the engine destroys the object.
2. **Batch across the boundary.** `world.query(cx, cy, radius)` returning a table of ids is far cheaper than a script looping over every entity and calling `entity.distance` on each. Every C call has a fixed cost; put loops on the side that owns the data.
3. **Prefer data to callbacks.** A script that returns a description ("spawn three enemies here") is easier to validate, replay and test than a script that calls fifty engine functions. Chapter 13 develops this into a domain-specific language.
4. **Validate every argument** in C, with `luaL_check*`. The script author is not always the person who wrote the binding.
5. **Version the API.** Give scripts `api.version` and keep old functions working for a release after you replace them.

### 10.8 Testing an embedding

The boot module is ordinary Lua, so it can be tested without the C host: give it a fake `scripts/` directory and drive `spawn`, `update` and `reload` from a test runner (Chapter 16). The C host is best tested as a whole program, as above: scripted scenarios (a crashing script, a leaking script, a broken reload) with expected output. Run that scenario in continuous integration; it catches regressions in the error paths, which are the paths that ordinary play-testing never exercises.

### 10.9 Common mistakes

- **Unprotected calls into Lua from the host.** One escaped error aborts the program.
- **Letting a broken reload replace working code.** Load and validate first; swap only on success.
- **Keeping state in script upvalues and module locals.** It makes reloading lose state.
- **No memory limit.** One bad script can take the whole process down.
- **Allocating in the out-of-memory path.** Free first, log second.
- **An API that mirrors engine internals.** It ties every script to today's engine structure and exposes unsafe pointers.

### 10.10 Summary

An embedding is a set of decisions: the host owns the loop; one state with per-script environments or several isolated states; thin C for process, memory and loop, thick Lua for script management; an explicit failure policy; a deliberate API. Lantern's host enforces a memory budget with a counting allocator, protects every call with a traceback handler, routes warnings to its log, and hot-reloads scripts by timestamp. Its boot module loads scripts as text into their own environments, keeps entity state separate from code so reloads preserve it, rejects broken reloads, and quarantines scripts that keep failing or exhaust memory, all of which the run demonstrated.

### Exercises

1. Add a `migrate(state, old_version)` hook to Lantern: if a reloaded module has a `version` field different from the old one and exports `migrate`, call it on every entity of that script. Test it by renaming a state field between versions.
2. Change the allocator to keep a separate budget per script by tracking which script is running (the boot module can tell C through a small C function `lantern_set_owner(name)` called before and after each script call). Report per-script peak memory at exit.
3. Give scripts an event API: `on(event, f)` registers a handler, and the host calls `lantern.emit(event, payload)` when something happens. Make sure handlers are removed when their script is reloaded or quarantined.
4. Replace the timestamp polling with a list of changed files supplied by the host (as a real engine's file watcher would) and make the boot module reload them in dependency order.
5. Write a test scenario that reloads a script 1,000 times in a row and checks that memory returns to its starting level afterwards.

## Chapter 11: Sandboxing and Security

Lantern's per-script environments (Chapter 10) stop accidents. This chapter is about stopping people: mod authors, players who upload levels, customers who write rules for a server, anyone whose code you run but do not trust. Lua is unusually good at this, because a chunk can see only what you put in its environment, but "unusually good" is not "automatic". This chapter builds a sandbox, throws a set of real attacks at a naive version and a hardened one, and is honest about the limits that no amount of Lua code can remove.

### 11.1 Start with a threat model

A sandbox is only as good as the list of things it is meant to prevent. Write that list down first. For untrusted scripts it usually reads:

1. **Escape.** Reaching the file system, the network, the process (`os.execute`, `io.open`, `require` of a C module, `package.loadlib`), or the host's own private data.
2. **Tampering.** Changing shared state that other scripts or the host rely on: library functions, metatables, the host's tables.
3. **Exhaustion.** Hanging the host with a loop, or exhausting memory, so that everything else stops.
4. **Crashing.** Making the interpreter itself fail, for instance with malformed bytecode.
5. **Information leaks.** Reading what other tenants or the host hold.

And it states what is *not* in scope. A Lua sandbox in a game protects the game from mods; it is not, on its own, a boundary that protects a server from a determined attacker with a zero-day. Section 11.8 returns to that.

### 11.2 The environment is the first wall

Every chunk resolves free names through its `_ENV` (Section 3.4), and `load` lets you choose that table. A sandbox's environment is a **whitelist**: start from an empty table and add what scripts need. Never start from `_G` and remove things; you will forget one, and the next Lua release may add another.

What to leave out, and why:

| Leave out | Why |
|---|---|
| `load`, `loadstring`, `dofile`, `loadfile`, `require`, `package` | Load code with a different environment, from files, or native modules |
| `io`, most of `os` | Files, processes, environment variables, `os.exit` |
| `debug` | Reads and writes locals, upvalues and metatables anywhere; removes hooks |
| `collectgarbage` | Can stop the collector, or force expensive full collections |
| `string.dump` | Not dangerous alone, but bytecode should never cross the boundary |
| `getmetatable` on strings, raw `setmetatable` | Shared string metatable; finalizers (Section 11.5) |
| `ffi`, `jit`, `newproxy` (LuaJIT) | Raw memory access, JIT control, userdata with finalizers |

What scripts usually need: `assert`, `error`, `ipairs`, `pairs`, `next`, `select`, `type`, `tonumber`, `tostring`, the raw access functions, and **copies** of `math`, `string`, `table` and `utf8`. The copies matter: if the environment held the real `string` table, a script could write `string.format = evil`, and every other script and the host would call it.

### 11.3 Text only

Always load untrusted code with mode `"t"`. The manual is explicit that Lua does not check the consistency of binary chunks and that maliciously crafted binary chunks can crash the interpreter. Text is checked by the parser; bytecode is trusted by the VM. A `"t"` mode costs nothing and removes a whole class of attack.

### 11.4 A sandbox in Lua

Here is the sandbox. It has a `naive` switch so that we can compare the obvious version (an environment and a count hook) with a hardened one; everything inside `if not naive` is a fix for an attack in the next section.

```lua
-- sandbox.lua: run untrusted Lua source with a whitelist environment and
-- budgets for instructions, CPU time and (approximately) memory.
local sandbox = {}
local unpack = table.unpack or unpack
local pack = table.pack or function(...) return { n = select("#", ...), ... } end

-- The error value used to stop a script. A private table, so a script
-- cannot raise it itself or mistake it for one of its own errors.
local EXCEEDED = setmetatable({}, { __tostring = function() return "budget exceeded" end })

local function copy(t)
  local c = {}
  for k, v in pairs(t or {}) do c[k] = v end
  return c
end

-- One call to string.rep can allocate gigabytes before any hook runs.
local MAX_STRING = 1024 * 1024
local rep = string.rep
local function s_rep(s, n, sep)
  local size = #s * n + (sep and #sep * (n - 1) or 0)
  if size > MAX_STRING then error("string.rep result too large", 2) end
  return rep(s, n, sep)
end

-- Every string in the state shares one metatable, whose __index is the real
-- string library: ("x"):rep(n) reaches string.rep through it, whatever the
-- environment holds. Point it at a guarded copy, and lock it so that
-- getmetatable("") cannot hand a script the table. This affects the host's
-- method calls on strings too (s:rep), not its calls through string.rep.
local locked = false
local function lock_strings()
  if locked then return end
  local mt = getmetatable("")
  local guarded = copy(string)
  guarded.rep, guarded.dump = s_rep, nil
  mt.__index = guarded
  mt.__metatable = false
  locked = true
end

function sandbox.new(opts)
  opts = opts or {}
  local naive = opts.naive                  -- true: the obvious, leaky version
  local max_ops = opts.instructions or 1e6
  local max_time = opts.seconds or 1
  local max_kb = opts.memory_kb or 16 * 1024
  local STEP = 1000                          -- check every 1000 VM instructions

  local box = { used = 0 }
  local start, base_kb, exceeded

  local function hook()
    box.used = box.used + STEP
    if exceeded then
      if not naive then error(EXCEEDED, 0) end -- hardened: fires at every check
      return                                   -- naive: one error, then nothing
    end
    if box.used > max_ops then exceeded = "instructions"
    elseif os.clock() - start > max_time then exceeded = "time"
    elseif collectgarbage("count") - base_kb > max_kb then exceeded = "memory" end
    if exceeded then error(EXCEEDED, 0) end
  end

  -- Once a budget is exceeded, catching the error must not help.
  local function rethrow(ok, ...)
    if not ok and exceeded then error(EXCEEDED, 0) end
    return ok, ...
  end
  local function s_pcall(f, ...) return rethrow(pcall(f, ...)) end
  local function s_xpcall(f, h, ...) return rethrow(xpcall(f, h, ...)) end

  -- Hooks belong to one coroutine, so every new coroutine gets the hook too.
  local function s_create(f)
    local co = coroutine.create(f)
    debug.sethook(co, hook, "", STEP)
    return co
  end
  local function s_resume(co, ...) return rethrow(coroutine.resume(co, ...)) end
  local function s_wrap(f)
    local co = s_create(f)
    return function(...)
      local r = pack(s_resume(co, ...))
      if not r[1] then error(r[2], 0) end
      return unpack(r, 2, r.n)
    end
  end

  -- Finalizers run with hooks disabled, so no script may create one.
  local function s_setmetatable(t, mt)
    if type(mt) == "table" and rawget(mt, "__gc") ~= nil then
      error("finalizers (__gc) are not allowed", 2)
    end
    return setmetatable(t, mt)
  end

  local env = {
    assert = assert, error = error, ipairs = ipairs, next = next, pairs = pairs,
    print = opts.print or print, select = select, tonumber = tonumber,
    tostring = tostring, type = type, rawequal = rawequal, rawget = rawget,
    rawlen = rawlen, rawset = rawset, getmetatable = getmetatable,
    math = copy(math), string = copy(string), table = copy(table), utf8 = copy(utf8),
    os = { clock = os.clock, time = os.time, difftime = os.difftime },
  }
  env.string.dump = nil
  env._G = env
  if naive then
    env.pcall, env.xpcall, env.setmetatable = pcall, xpcall, setmetatable
    env.coroutine = copy(coroutine)
  else
    env.pcall, env.xpcall, env.setmetatable = s_pcall, s_xpcall, s_setmetatable
    env.string.rep = s_rep
    env.coroutine = { create = s_create, resume = s_resume, wrap = s_wrap,
                      yield = coroutine.yield, status = coroutine.status,
                      running = coroutine.running, isyieldable = coroutine.isyieldable }
    lock_strings()
  end

  -- Run one script. Returns true plus its results, or false plus a message.
  function box.run(code, name)
    local chunk, err = load(code, "=" .. (name or "script"), "t", env)  -- text only
    if not chunk then return false, err end
    if jit then jit.off(chunk, true) end    -- LuaJIT: compiled code skips count hooks
    box.used, exceeded = 0, nil
    start, base_kb = os.clock(), collectgarbage("count")
    local co = coroutine.create(chunk)
    debug.sethook(co, hook, "", STEP)
    local r = pack(coroutine.resume(co))
    if not r[1] then
      if exceeded then return false, exceeded .. " budget exceeded" end
      local e = r[2]
      if naive or type(e) == "string" then return false, tostring(e) end
      -- Never call tostring on a script's error object: its __tostring would
      -- run script code in the host, outside every budget.
      return false, "script raised a " .. type(e) .. " as an error"
    end
    if coroutine.status(co) ~= "dead" then return false, "script yielded at top level" end
    return unpack(r, 1, r.n)
  end

  return box
end

return sandbox
```

The core idea is a **count hook**: `debug.sethook(co, hook, "", 1000)` makes Lua call `hook` every 1,000 VM instructions in coroutine `co`. The hook adds up the instructions, checks the clock and the heap, and raises an error when a budget is exceeded. The script runs in its own coroutine, so the hook is attached to it alone and the host's own code is never slowed down.

### 11.5 Ten attacks

The same hostile scripts run against both versions, with a budget of a million instructions, one second and 16 MB:

```lua
-- attacks.lua: the same hostile scripts against a naive and a hardened sandbox.
package.path = "./?.lua;" .. package.path
local sandbox = require("sandbox")
local string_mt, real_upper = getmetatable(""), string.upper  -- to undo damage

local attacks = {
  { "loop",         "while true do end" },
  { "catch_retry",  "for i = 1, 300 do pcall(function() for j = 1, 1e5 do end end) end" },
  { "coroutine",    "coroutine.wrap(function() for j = 1, 3e7 do end end)()" },
  { "finalizer",    "setmetatable({}, { __gc = function() for j = 1, 3e7 do end end })" },
  { "big_string",   "local s = string.rep('x', 2^28)" },
  { "method_rep",   "local s = ('x'):rep(2^28)" },
  { "string_mt",    "getmetatable('').__index.upper = function() return 'pwned' end" },
  { "error_obj",    "error(setmetatable({}, { __tostring = function()\n" ..
                    "  for j = 1, 3e7 do end return 'gotcha' end }))" },
  { "os_execute",   "os.execute('echo hello')" },
  { "bytecode",     string.dump(function() return 1 end) },
}

for _, mode in ipairs({ "naive", "hardened" }) do
  print(("-- %s sandbox (budget: 1e6 instructions, 1 s, 16 MB)"):format(mode))
  local box = sandbox.new({ naive = mode == "naive", instructions = 1e6 })
  for _, a in ipairs(attacks) do
    local t0 = os.clock()
    local ok, err = box.run(a[2], a[1])
    collectgarbage()                         -- finalizers would run here, in the host
    local msg = ok and "finished" or err:gsub("^%S+:%d+: ", "")
    print(("%-12s %-46s %5.1fM instr %5.2f s"):format(
      a[1], msg:sub(1, 46), box.used / 1e6, os.clock() - t0))
  end
  print("host check: ('abc'):upper() = " .. ("abc"):upper())
  string_mt.__index.upper = real_upper            -- undo any damage before the next run
end
```

Output:

```text
-- naive sandbox (budget: 1e6 instructions, 1 s, 16 MB)
loop         instructions budget exceeded                     1.0M instr  0.00 s
catch_retry  finished                                        30.3M instr  0.14 s
coroutine    finished                                         0.0M instr  0.13 s
finalizer    finished                                         0.0M instr  0.10 s
big_string   finished                                         0.0M instr  1.15 s
method_rep   finished                                         0.0M instr  1.13 s
string_mt    finished                                         0.0M instr  0.00 s
error_obj    gotcha                                           0.0M instr  0.10 s
os_execute   attempt to call a nil value (field 'execute')    0.0M instr  0.00 s
bytecode     attempt to load a binary chunk (mode is 't')     0.0M instr  0.00 s
host check: ('abc'):upper() = pwned
-- hardened sandbox (budget: 1e6 instructions, 1 s, 16 MB)
loop         instructions budget exceeded                     1.0M instr  0.00 s
catch_retry  instructions budget exceeded                     1.0M instr  0.01 s
coroutine    instructions budget exceeded                     1.0M instr  0.01 s
finalizer    finalizers (__gc) are not allowed                0.0M instr  0.00 s
big_string   string.rep result too large                      0.0M instr  0.00 s
method_rep   string.rep result too large                      0.0M instr  0.00 s
string_mt    attempt to index a boolean value                 0.0M instr  0.00 s
error_obj    script raised a table as an error                0.0M instr  0.00 s
os_execute   attempt to call a nil value (field 'execute')    0.0M instr  0.00 s
bytecode     attempt to load a binary chunk (mode is 't')     0.0M instr  0.00 s
host check: ('abc'):upper() = ABC
```

Times vary from run to run; the pattern does not. Row by row:

- **loop.** Both versions stop a plain infinite loop at the budget. This is where most sandboxes stop testing.
- **catch_retry.** The naive hook raises its error once. The script catches it with `pcall` and carries on: 30 million instructions on a budget of one million. The hardened hook is **sticky** (once a budget is exceeded, every later check raises again), and the sandbox's `pcall`, `xpcall` and `coroutine.resume` re-raise the stop whatever the script does with it. The error value is a private table, so a script cannot fake or recognise it.
- **coroutine.** Hooks belong to a coroutine. In PUC Lua, `debug.sethook` sets the hook of one coroutine only, and the debug library keeps hook functions in a table keyed by coroutine, so a coroutine the script creates runs with no budget at all (0.0M instructions counted). The hardened `coroutine.create` attaches the hook to every coroutine a script makes. (LuaJIT has one hook for the whole state, so its naive version catches this one; the next row is different there too.)
- **finalizer.** Lua runs `__gc` metamethods with hooks disabled, and it runs them at a time of the collector's choosing, usually in the host's code. The loop ran during the host's `collectgarbage()` and nobody counted it; an infinite loop there would hang the host for good. The hardened `setmetatable` refuses metatables with a `__gc` field. (Checking at `setmetatable` time is enough: Lua marks an object for finalization only if its metatable has `__gc` when it is set.)
- **big_string.** `string.rep('x', 2^28)` is one VM instruction that allocates 256 MB inside a C function; the hook gets no chance to look until it has returned. The hardened sandbox replaces `string.rep` with a size-checked version. `table.concat` and `string.format` with huge widths are the same kind of risk; the general answer is the allocator limit from Chapter 10.
- **method_rep.** The subtle one. `('x'):rep(n)` does not use the environment's `string` table at all: method calls on strings go through the **string metatable**, whose `__index` is the real string library, shared by the whole state. The hardened sandbox points that `__index` at a guarded copy, once, for everyone.
- **string_mt.** The same shared metatable lets a naive script replace `upper` for every string in the program; the host's own `('abc'):upper()` returned `pwned` afterwards. Setting the metatable's `__metatable` field to `false` makes `getmetatable('')` return `false`, so scripts cannot reach it.
- **error_obj.** A script can raise any value as an error, including a table with a `__tostring` metamethod. The naive host called `tostring` on it to log the message, which ran the script's code in the host, outside every budget. The hardened host never calls `tostring` on a non-string error.

`os.execute` and the bytecode chunk fail in both versions, because the environment has no `os.execute` and both load with mode `"t"`.

On LuaJIT and Lua 5.5 the hardened column is the same (LuaJIT's error messages are worded differently). Each of these holes is easy to leave open, and the naive column shows what happens when one is.

### 11.6 What a hook cannot do

Three limits are built into how hooks work, and no Lua code can remove them.

**A C function is atomic.** The hook runs between VM instructions. Inside `string.find`, `table.sort` or `string.rep`, there are no VM instructions. Lua patterns cannot nest quantifiers, so they avoid the catastrophic backtracking of full regular expressions, but each `-` or `*` in a pattern multiplies the work. `.-.-.-b` against a 300-character string with no `b` takes seconds:

```lua
-- c_atomic.lua: a hook cannot interrupt a C function. The time budget is
-- 0.2 s, but the next check only runs after string.find has returned.
package.path = "./?.lua;" .. package.path
local box = require("sandbox").new({ seconds = 0.2 })
local t0 = os.clock()
local ok, err = box.run([[
  local r = string.find(string.rep('a', 300), '.-.-.-b')   -- no match, slowly
  for i = 1, 10000 do end                                  -- a little more Lua
  return r
]], "pattern")
print(ok, err, ("stopped after %.1f s"):format(os.clock() - t0))
```

Output:

```text
false	time budget exceeded	stopped after 2.5 s
```

The time budget was 0.2 s; the script was stopped after 2.5 s, at the first check after `string.find` returned. The defences are to cap input sizes before they reach C functions (as `s_rep` does), to remove or wrap functions with super-linear cost (`string.find`, `string.match`, `string.gsub` and `string.gmatch` with patterns, `table.sort` with a comparison function that does work), and in the end to run untrusted code where the host can kill it (Section 11.8).

**LuaJIT does not run count hooks in compiled code.** A trace is machine code; it contains no hook checks:

```lua
-- jit_hooks.lua: LuaJIT does not run count hooks inside compiled traces.
local function spin(n) local x = 0; for i = 1, n do x = x + i end; return x end
local fired = 0
debug.sethook(function() fired = fired + 1 end, "", 1000)
spin(1e7)
print("JIT on:  hook fired " .. fired .. " times for 10M iterations")
fired = 0
jit.off(spin)            -- or jit.off(chunk, true) for a whole script
spin(1e7)
print("JIT off: hook fired " .. fired .. " times for 10M iterations")
debug.sethook()
```

Output:

```text
JIT on:  hook fired 0 times for 10M iterations
JIT off: hook fired 20000 times for 10M iterations
```

The sandbox therefore calls `jit.off(chunk, true)`, which turns off compilation for the chunk and every function nested in it. Untrusted code runs in LuaJIT's interpreter, which is still fast, and the budget works. Never give scripts the `jit` module, or they can turn compilation back on.

**Hooks are switched off in finalizers**, as the attack table showed. The defence is not to let scripts create finalizers at all.

### 11.7 Memory

A hook that checks `collectgarbage("count")` measures the *whole* state, the host included, and only every thousand instructions; a single C call can allocate far more than the budget between two checks. It is a useful early warning and a poor limit. The hard limit is the counting allocator from Section 10.6: it refuses the allocation itself, inside `string.rep` or anywhere else, and Lua turns that into an ordinary error. If several untrusted tenants share a host, give each its **own state** with its own allocator budget. Then one tenant's memory cannot be attributed to another, a full collection in one does not pause the others, and nothing one tenant does to a shared metatable can reach the next.

### 11.8 Defence in depth

A Lua sandbox stops scripts from using Lua's own features against you. It does not protect against bugs in Lua itself, in your bindings or in the operating system. The Lua team's bug list (lua.org/bugs.html) records the bugs fixed in each release, including crashes and read overflows; a security boundary built on an outdated interpreter inherits them. In order of strength:

1. **A minimal API.** Every C function you expose is attack surface. Validate every argument with `luaL_check*`, never accept or return raw pointers, and design for hostile callers (Section 10.7).
2. **Text only, whitelist environment, guarded shared metatables, budgets.** This chapter.
3. **One state per tenant**, with an allocator limit.
4. **Stay current** with Lua releases and their bug fixes.
5. **Process isolation.** For code from strangers on a server, run the interpreter in a separate process with operating-system limits (CPU time, memory, no network, a restricted file system, seccomp or a container). The host can then kill a runaway process outright, which no hook can guarantee.

For a game's mods, levels 1 to 4 are normally enough, because the attacker gains little. For a service that runs code from anyone on the internet, level 5 is not optional.

### 11.9 Common mistakes

- **A blacklist.** Starting from `_G` and removing dangerous names; you will miss one.
- **Sharing real library tables.** Scripts can replace functions that the host and other scripts use.
- **Forgetting the string metatable.** It reaches the real `string` library whatever the environment holds.
- **A one-shot timeout error.** Scripts catch it with `pcall` and keep running.
- **Setting the hook only on the main coroutine.** New coroutines run unbudgeted.
- **Allowing `__gc`.** Finalizers run without hooks, in the host.
- **Calling `tostring` on script errors.** A `__tostring` metamethod runs script code in the host.
- **Trusting hooks to interrupt C functions,** or JIT-compiled code on LuaJIT.
- **Loading bytecode** from anyone you do not trust.
- **Treating a Lua sandbox as a complete security boundary** for internet-facing services.

### 11.10 Summary

Sandboxing in Lua starts with a whitelist environment of copied library tables and text-only loading. Budgets come from a count hook, which must be sticky, must survive `pcall`, `xpcall` and `coroutine.resume`, must be attached to every coroutine, and must be backed by refusing finalizers, by never calling `tostring` on script errors, by guarding and locking the shared string metatable, and by capping the inputs of expensive C functions. Hooks cannot interrupt C functions, do not run in LuaJIT's compiled traces (so turn the JIT off for untrusted code) and do not run in finalizers. Memory needs an allocator limit, ideally per tenant state, and code from strangers needs process isolation as well.

### Exercises

1. Add a `max_output` option to the sandbox: a `print` replacement that counts the bytes a script prints and raises the sticky stop when the limit is passed.
2. Make the sandbox's pattern functions safe: wrap `string.find`, `string.match`, `string.gmatch` and `string.gsub` so that they refuse subject strings longer than 10,000 bytes and patterns with more than three `-` or `*` quantifiers. Show that `c_atomic.lua` is now stopped at once.
3. Write a test that proves that a script cannot modify any table reachable from another script's environment, by running two scripts in two sandboxes and having the first try to change everything it can reach.
4. Implement the instruction budget in C instead, with `lua_sethook` on a thread created for each script, so that the `debug` library need not be loaded in the state at all. Which of the ten attacks does that change?
5. The sandbox gives scripts `getmetatable`, `rawget` and `rawset`. Explain why each is safe once the string metatable is locked, or find an attack that proves it is not.

## Chapter 12: Advanced Metaprogramming

The first book used metatables to build classes and to overload a few operators. This chapter treats metaprogramming as an engineering tool with costs: what each kind of indirection costs per access, how to build class systems and proxies that stay fast and correct, how to generate code at run time safely, and what the debug library lets a wrapper learn about the function it wraps.

### 12.1 What indirection costs

Section 2.10 explained the metamethod cache. Here are the numbers. Each case reads a field `v` in a loop; the times include the loop itself, so compare the ratios:

```lua
-- mtcost.lua: what a field read costs when it goes through metatables.
package.path = "../ch06/?.lua;" .. package.path
local bench = require("bench")

local own      = { v = 1 }                                   -- field in the object
local Base     = { v = 1 }; Base.__index = Base
local one      = setmetatable({}, Base)                      -- found one level up
local A        = { v = 1 }; A.__index = A
local B        = setmetatable({}, A); B.__index = B
local C        = setmetatable({}, B); C.__index = C
local three    = setmetatable({}, C)                         -- found three levels up
local fn       = setmetatable({}, { __index = function(t, k) return 1 end })
local proxy_target = { v = 1 }
local proxy    = setmetatable({}, { __index = proxy_target,  -- read-only proxy
                                    __newindex = function() error("read-only") end })

local function reader(o)
  return function(n) local s = 0; for i = 1, n do s = s + o.v end; return s end
end

bench.compare({
  { "own field",              reader(own) },
  { "__index table, 1 level", reader(one) },
  { "__index table, 3 levels", reader(three) },
  { "__index function",       reader(fn) },
  { "proxy (__index table)",  reader(proxy) },
}, { rounds = 5 })

-- Writes: an ordinary existing field against a __newindex function that
-- records the change and stores it in a separate table.
local plain = { v = 0 }
local store, changed = { v = 0 }, {}
local observed = setmetatable({}, {
  __index = store,
  __newindex = function(_, k, v) changed[k] = true; store[k] = v end })
local function writer(o)
  return function(n) for i = 1, n do o.v = i end end
end
print()
bench.compare({
  { "plain write",            writer(plain) },
  { "__newindex function",    writer(observed) },
}, { rounds = 5 })
```

Output:

```text
own field                    median      7.7 ns  best      7.7 ns  x1.00
__index table, 1 level       median     16.7 ns  best     16.4 ns  x2.16
__index table, 3 levels      median     28.1 ns  best     28.1 ns  x3.64
__index function             median     24.0 ns  best     23.7 ns  x3.10
proxy (__index table)        median     15.6 ns  best     14.4 ns  x2.02

plain write                  median      5.6 ns  best      5.5 ns  x1.00
__newindex function          median     36.5 ns  best     36.3 ns  x6.54
```

The same benchmark on Lua 5.5 gives ratios within a few per cent of these. Four lessons:

1. **One level of `__index` table roughly doubles the cost of a read**, because the read misses in the object, finds the metatable, checks its cache bit, and repeats the lookup in the class.
2. **Each further level adds about the same again.** A three-level class hierarchy makes every inherited method call pay three misses. Section 12.2 removes that cost.
3. **An `__index` function costs a function call** per read, about as much as three table levels here, and more if the function does real work.
4. **A `__newindex` function makes writes several times slower** (six to seven times in these runs), because every write is a call. That is fine for configuration and observers and wrong for hot numeric data.

None of this matters for code that runs a few thousand times a frame. It matters a great deal for an entity system touching every entity's fields every frame.

### 12.2 Class systems that stay fast

A class library has two jobs: find methods quickly and keep behaviour (including metamethods) consistent down the hierarchy. **Copying down** does both. When a class is created, copy every member of its parent (and any mixins) into it. Every method is then one `__index` level away, whatever the depth, and metamethods such as `__tostring` and `__eq` are present in each class's own table, where Lua looks for them:

```lua
-- class.lua: a small class library that copies inherited members down.
-- Copying makes every method lookup one level deep, whatever the depth of
-- the hierarchy, and makes metamethods such as __tostring inherited too.
local function class(parent, ...)
  local c = {}
  if parent then
    for k, v in pairs(parent) do c[k] = v end        -- copy down from the parent
  end
  for _, mixin in ipairs({ ... }) do                  -- then mix in extra behaviour
    for k, v in pairs(mixin) do c[k] = v end
  end
  c.__index = c
  c.super = parent
  function c.new(...)
    local o = setmetatable({}, c)
    if o.init then o:init(...) end
    return o
  end
  return c
end
return class
```

```lua
-- classes.lua: inheritance, super calls, mixins and two classic traps.
local class = require("class")

local Animal = class()
function Animal:init(name) self.name = name end
function Animal:speak() return self.name .. " makes a sound" end
Animal.__tostring = function(self) return "<" .. self.name .. ">" end

local Describable = {}                       -- a mixin: plain table of methods
function Describable:describe() return tostring(self) .. ": " .. self:speak() end

local Dog = class(Animal, Describable)
function Dog:speak() return Animal.speak(self) .. ", then barks" end  -- explicit super

local d = Dog.new("Rex")
print(d:describe())

-- Trap 1: self.super is the class of the *object*, not of the method.
local Bad = class(Animal)
function Bad:speak() return self.super.speak(self) .. "!" end
local Worse = class(Bad)
function Worse:speak() return self.super.speak(self) .. "?" end
print(pcall(Worse.speak, Worse.new("Ace")))

-- Trap 2: with __index chains instead of copying, metamethods are not
-- inherited, because Lua looks them up with a raw access on the metatable.
local Base = { __tostring = function() return "a Base" end }
Base.__index = Base
local Derived = setmetatable({}, Base); Derived.__index = Derived
print(tostring(setmetatable({}, Base)), (tostring(setmetatable({}, Derived)):gsub("0x%x+", "ADDRESS")))

-- The price of copying: members added to the parent later are not seen.
function Animal:sleep() return "zzz" end
print("Dog has sleep?", Dog.sleep ~= nil)
```

Output:

```text
<Rex>: Rex makes a sound, then barks
false	classes.lua:20: stack overflow
a Base	table: ADDRESS
Dog has sleep?	false
```

What the run shows:

- **Mixins** are just tables of functions copied in after the parent. `describe` comes from one, `speak` from the class, `__tostring` from the parent.
- **Call the parent explicitly**: `Animal.speak(self)`. The tempting `self.super.speak(self)` looks up `super` on the *object*, so in a three-level hierarchy it always finds the object's own class's parent: `Worse.speak` calls `Bad.speak`, which asks `self.super` (still `Bad`, because `self` is a `Worse`) and calls itself until the stack overflows.
- **Metamethods are not inherited through `__index`.** Lua finds metamethods with a raw access to the metatable, so `Derived` instances print as plain tables even though `Base` defines `__tostring`. Copying down puts `__tostring` in every class.
- **The price of copying**: a method added to `Animal` after `Dog` was created is not in `Dog`. Define classes completely before subclassing them, or give the library a `finalize` step (an exercise).

Closure-based objects (all state in upvalues, methods created per object) avoid metatables altogether and give true privacy, at the cost of one closure per method per object (Section 3.1). For a few long-lived objects that is a good trade; for thousands of entities it is not.

### 12.3 Proxies

A proxy is an empty table whose metatable forwards to a hidden target. Because the proxy itself never holds the fields, every read hits `__index` and every write hits `__newindex`, which makes proxies the tool for read-only views, validation, lazy loading and change tracking. Here is a change-tracking proxy of the kind Lantern uses to save only what changed:

```lua
-- observe.lua: a proxy that records which fields changed (for saving only
-- what changed, or redrawing only what changed), and what it can and cannot see.
local function observe(target)
  local dirty = {}
  local proxy = setmetatable({}, {
    __index = target,
    __newindex = function(_, k, v)
      if target[k] ~= v then dirty[k] = true; target[k] = v end
    end,
    __len = function() return #target end,
    __pairs = function() return next, target, nil end,
  })
  local function take_dirty()                      -- return and clear the change set
    local d = dirty; dirty = {}; return d
  end
  return proxy, take_dirty
end

local function keys(set)
  local ks = {}
  for k in pairs(set) do ks[#ks + 1] = tostring(k) end
  table.sort(ks)
  return table.concat(ks, ",")
end

local player, take_dirty = observe({ name = "Ada", hp = 10, items = {} })
player.hp = 7
player.hp = 7                                       -- same value: not a change
player.level = 2
print("dirty:", keys(take_dirty()))

local list, take = observe({})
table.insert(list, "a")                             -- 5.3+: honours __newindex and __len
list[#list + 1] = "b"
print("list length", #list, "dirty:", keys(take()))

local n = 0
for k, v in pairs(player) do n = n + 1 end          -- __pairs walks the target
print("pairs sees", n, "fields; next(player) is", next(player))

player.items[1] = "sword"                           -- a nested change: invisible
print("after nested change, dirty:", "[" .. keys(take_dirty()) .. "]")
```

Output:

```text
dirty:	hp,level
list length	2	dirty:	1,2
pairs sees	4	fields; next(player) is	nil
after nested change, dirty:	[]
```

The things to know about proxies:

- **Writes of an unchanged value are filtered** by comparing with the target, so `dirty` records real changes only.
- **Table functions respect metamethods** since Lua 5.3: `table.insert` uses `__len` and `__newindex`, and `ipairs` respects `__index`. In Lua 5.1 and LuaJIT they use raw access and bypass the proxy.
- **`pairs` needs `__pairs`** (supported in 5.4 and 5.5; LuaJIT only with its 5.2 compatibility option). Without it, `pairs(proxy)` iterates the empty proxy.
- **`next` never consults metamethods**, so `next(proxy) == nil` is true for a non-empty proxy. Code that tests emptiness with `next` must be told about proxies.
- **Nested tables are not tracked.** `player.items[1] = "sword"` reads `items` through the proxy and writes into the plain inner table. Deep tracking needs a proxy per nested table, created lazily in `__index`.
- **`rawset(proxy, k, v)`** stores into the proxy itself and bypasses everything afterwards; use proxies for discipline, not for security (Chapter 11 does security).

### 12.4 Generating code at run time

Some metaprogramming is better done once than on every call. When a function's behaviour depends on data that is known before the hot path runs (a schema, a list of fields, a set of rules), generate a specialised function with `load` and call that instead of interpreting the data every time:

```lua
-- codegen.lua: generate a specialised function from a schema with load,
-- and compare it with a generic function that interprets the schema.
package.path = "../ch06/?.lua;" .. package.path
local bench = require("bench")

local schema = {                                  -- field order matters for output
  { "id", "number" }, { "name", "string" }, { "x", "number" }, { "y", "number" },
}

-- Generic: walks the schema on every call.
local function encode_generic(rec)
  local out = {}
  for i = 1, #schema do
    local f, ty = schema[i][1], schema[i][2]
    local v = rec[f]
    if type(v) ~= ty then error(("field %s: expected %s, got %s"):format(f, ty, type(v)), 2) end
    out[i] = f .. "=" .. (ty == "string" and ("%q"):format(v) or tostring(v))
  end
  return table.concat(out, ",")
end

-- Generated: the schema is turned into straight-line code once.
local function compile(schema)
  local src = { "local type, error, format, tostring = ...\nreturn function(rec)\n" }
  local parts = {}
  for i, field in ipairs(schema) do
    local f, ty = field[1], field[2]
    -- %q quotes names and types safely; the generated code never splices raw text.
    src[#src + 1] = ("  local v%d = rec[%q]\n"):format(i, f)
    src[#src + 1] = ("  if type(v%d) ~= %q then error(format('field %%s: expected %%s, got %%s', %q, %q, type(v%d)), 2) end\n")
      :format(i, ty, f, ty, i)
    parts[#parts + 1] = ("%q .. %s"):format(f .. "=",
      ty == "string" and ("format('%%q', v%d)"):format(i) or ("tostring(v%d)"):format(i))
  end
  src[#src + 1] = "  return " .. table.concat(parts, " .. ',' .. ") .. "\nend\n"
  local code = table.concat(src)
  local chunk = assert(load(code, "=encoder", "t", {}))
  return chunk(type, error, string.format, tostring), code
end

local encode_fast, code = compile(schema)
print(code)
local rec = { id = 7, name = 'Ada "the" Great', x = 1.5, y = -2 }
print(encode_generic(rec))
print(encode_fast(rec))
print(pcall(encode_fast, { id = "seven" }))

bench.compare({
  { "generic (interprets schema)", function(n) for i = 1, n do encode_generic(rec) end end },
  { "generated with load",         function(n) for i = 1, n do encode_fast(rec) end end },
}, { rounds = 5 })
```

Output:

```text
local type, error, format, tostring = ...
return function(rec)
  local v1 = rec["id"]
  if type(v1) ~= "number" then error(format('field %s: expected %s, got %s', "id", "number", type(v1)), 2) end
  local v2 = rec["name"]
  if type(v2) ~= "string" then error(format('field %s: expected %s, got %s', "name", "string", type(v2)), 2) end
  local v3 = rec["x"]
  if type(v3) ~= "number" then error(format('field %s: expected %s, got %s', "x", "number", type(v3)), 2) end
  local v4 = rec["y"]
  if type(v4) ~= "number" then error(format('field %s: expected %s, got %s', "y", "number", type(v4)), 2) end
  return "id=" .. tostring(v1) .. ',' .. "name=" .. format('%q', v2) .. ',' .. "x=" .. tostring(v3) .. ',' .. "y=" .. tostring(v4)
end

id=7,name="Ada \"the\" Great",x=1.5,y=-2
id=7,name="Ada \"the\" Great",x=1.5,y=-2
false	field id: expected number, got string
generic (interprets schema)  median    1.631 us  best    1.612 us  x1.00
generated with load          median    890.2 ns  best    883.3 ns  x0.55
```

On Lua 5.5 the ratio is the same, 0.55. The generated encoder does no loop, no schema lookups and no type dispatch; each field is straight-line code with constants.

Rules for generating code safely:

- **Never splice raw strings into source.** Every name and literal goes through `%q`, which produces a valid, correctly escaped Lua string literal. A field named `x"]..os.exit()..["` then stays a field name.
- **Pass in what the code needs** as arguments to the chunk (`type`, `error`, `format`, `tostring` above) and load it with an empty environment. The generated code can then reach nothing else, and those functions become fast local upvalues inside it.
- **Give the chunk a name** (`"=encoder"`) so error messages and tracebacks say where generated code came from, and keep the source available for debugging (printing it, as above, is the best debugging aid there is).
- **Load as text** (mode `"t"`), even for code you generated yourself.
- **Generate from trusted inputs only.** If a schema comes from users, validate it first: names should match `^[%a_][%w_]*$`, types should come from a fixed list.

### 12.5 Wrapping functions, and what the debug library tells a wrapper

Higher-order functions that take a function and return an improved one (memoization, tracing, timing, argument checking) are the simplest metaprogramming of all. The debug library lets them use the wrapped function's metadata:

```lua
-- decorate.lua: functions that wrap functions, and what the debug library
-- can tell a wrapper about the function it wraps.

-- memoize: cache results of a one-argument pure function.
local function memoize(f)
  local cache = setmetatable({}, { __mode = "k" })   -- table/function keys may be collected
  return function(x)
    local r = cache[x]
    if r == nil then r = f(x); cache[x] = r end
    return r
  end
end

-- trace: report calls with the wrapped function's definition site.
local function trace(f, name)
  local info = debug.getinfo(f, "S")
  local where = info.short_src .. ":" .. info.linedefined
  return function(...)
    print(("-> %s (%s) args: %s"):format(name, where, table.concat({ ... }, ", ")))
    return f(...)
  end
end

-- named: call a Lua function with arguments given by parameter name.
local function named(f)
  local info = debug.getinfo(f, "u")
  local params = {}
  for i = 1, info.nparams do params[i] = debug.getlocal(f, i) end  -- parameter names
  return function(args)
    local list = {}
    for i, p in ipairs(params) do list[i] = args[p] end
    return f(table.unpack(list, 1, #params))
  end
end

local calls = 0
local slow_square = function(x) calls = calls + 1; return x * x end
local square = memoize(slow_square)
print(square(12), square(12), square(12), "computed " .. calls .. " time(s)")

local function area(width, height) return width * height end
local traced = trace(area, "area")
print(traced(3, 4))

local spawn = named(function(kind, x, y, hp) return ("%s at (%d,%d) hp %d"):format(kind, x, y, hp) end)
print(spawn { hp = 30, y = 5, kind = "orc", x = 2 })
```

Output:

```text
144	144	144	computed 1 time(s)
-> area (decorate.lua:41) args: 3, 4
12
orc at (2,5) hp 30
```

- `memoize` keeps a cache in a table with weak keys, so that cached results for table or function arguments do not keep those arguments alive (Section 5.5).
- `trace` uses `debug.getinfo(f, "S")` to find where the wrapped function was defined; `"S"` also gives `what` (Lua, C or main) and the source.
- `named` uses `debug.getinfo(f, "u").nparams` and `debug.getlocal(f, i)`, which, given a function rather than a stack level, returns the names of its parameters. It turns a positional function into one that takes a table of named arguments. Parameter names exist only if the function was compiled with debug information; stripped bytecode has none.

Wrappers have two costs: an extra call per invocation, and lost identity, since `trace(area)` is a different function from `area`. Wrap at registration time, in one place, and keep a table from wrapper to original if code needs to find the original.

### 12.6 Operator overloading

```lua
-- vec.lua: operator overloading, its rules, and its allocation cost.
package.path = "../ch06/?.lua;" .. package.path
local bench = require("bench")

local Vec = {}
Vec.__index = Vec
local function vec(x, y) return setmetatable({ x = x, y = y }, Vec) end
Vec.__add = function(a, b) return vec(a.x + b.x, a.y + b.y) end
Vec.__mul = function(a, b)                       -- number * vec or vec * number
  if type(a) == "number" then return vec(a * b.x, a * b.y) end
  return vec(a.x * b, a.y * b)
end
Vec.__unm = function(a) return vec(-a.x, -a.y) end
Vec.__eq = function(a, b) return a.x == b.x and a.y == b.y end
Vec.__lt = function(a, b) return a.x * a.x + a.y * a.y < b.x * b.x + b.y * b.y end
Vec.__le = function(a, b) return not (b < a) end
Vec.__tostring = function(a) return ("(%g, %g)"):format(a.x, a.y) end
Vec.__concat = function(a, b) return tostring(a) .. tostring(b) end
function Vec:add_in_place(b) self.x = self.x + b.x; self.y = self.y + b.y; return self end

local a, b = vec(1, 2), vec(3, 4)
print(a + b, 2 * a, a * 2, -a, a == vec(1, 2), a < b, a <= a)
print("concat: " .. a)                         -- string .. Vec uses __concat
print("eq with a non-table:", a == 1, "raw identity:", rawequal(a, vec(1, 2)))

-- Every a + b allocates a new table. In a hot loop that is garbage.
local function with_ops(n) local p = vec(0, 0); for i = 1, n do p = p + b end; return p end
local function in_place(n) local p = vec(0, 0); for i = 1, n do p:add_in_place(b) end; return p end
bench.compare({
  { "p = p + v (allocates)", with_ops },
  { "p:add_in_place(v)",     in_place },
}, { rounds = 5 })
```

Output:

```text
(4, 6)	(2, 4)	(2, 4)	(-1, -2)	true	true	true
concat: (1, 2)
eq with a non-table:	false	raw identity:	false
p = p + v (allocates)        median    185.5 ns  best    183.0 ns  x1.00
p:add_in_place(v)            median     64.9 ns  best     64.6 ns  x0.35
```

On Lua 5.5 the in-place version is also about three times faster. The rules that catch people:

- **Arithmetic metamethods are tried on the left operand first, then the right**, so `2 * a` and `a * 2` both reach `Vec.__mul`, which must check which argument is the number.
- **`__eq` is called only when both operands are tables (or both userdata)** and not primitively equal; `a == 1` is simply false. `rawequal` compares identity.
- **Since Lua 5.4, `__le` is not emulated with `__lt`**; define both if you need both.
- **`__concat`** is called when either operand is not a string or number, so `"concat: " .. a` works.
- **Every operator that returns a new vector allocates a table.** In the benchmark, `p = p + v` is about three times slower than an in-place method, and it generates garbage that the collector must clear. Operators are for clarity in code that is not hot; numeric inner loops should use in-place methods or plain numbers (or, on LuaJIT, FFI structs, Sections 8.2 and 8.3).

### 12.7 Common mistakes

- **Deep `__index` chains in hot code.** Copy methods down, or cache them in locals.
- **`self.super.method(self)`** in multi-level hierarchies: infinite recursion. Name the parent class.
- **Expecting metamethods to be inherited through `__index`.** They are looked up raw on the metatable.
- **Testing a proxy with `next`**, or iterating it without `__pairs`.
- **Assuming a proxy tracks nested changes.**
- **Concatenating untrusted text into generated code** instead of using `%q`.
- **Operators in numeric inner loops**, where each result is a new table.

### 12.8 Summary

Metatables cost something on every access: about double for one `__index` level, more for each further level, a function call for an `__index` function and much more for `__newindex` functions. Copy-down classes make method lookup one level deep and carry metamethods with them; call parents by name. Proxies give read-only views and change tracking but need `__len` and `__pairs`, cannot see nested changes and are invisible to `next`. Generating specialised code with `load` removed almost half the cost of a schema-driven encoder; generate from validated input with `%q` and an empty environment. Wrappers can use `debug.getinfo` and `debug.getlocal` to learn about the functions they wrap. Operator overloading reads well and allocates on every operation.

### Exercises

1. Add `__call` to the class library so that `Dog("Rex")` works as well as `Dog.new("Rex")`, and add `finalize(class)` that copies down again any members added to ancestors after the class was created.
2. Extend `observe` to track nested tables: `__index` should wrap a nested table in its own observing proxy on first access, and changes inside it should mark the outer field as dirty.
3. Write `readonly(t)`, a deep read-only view whose `__newindex` raises an error naming the field, with working `#`, `pairs` and `ipairs`. Show that `rawset` still gets through, and explain why that is acceptable outside a sandbox.
4. Extend `compile` in `codegen.lua` to generate a decoder that parses the encoder's output back into a table, and test the round trip with a name containing quotes, commas and an equals sign.
5. Measure the cost of `memoize` on a function that is cheaper than a table lookup (for example `x + 1`), and state a rule for when memoization pays.

## Chapter 13: Domain-Specific Languages

A domain-specific language (DSL) lets the people who know a domain (level designers, writers, analysts) express what they know without writing general-purpose code. Lua was designed for this: it began as a data-description language, and its syntax still bends easily into notations that read like configuration or prose. This chapter builds four DSLs for Lantern, from the simplest, which is nothing but Lua with a chosen environment, to a small language with its own parser, and shows how to give each one the thing users judge it by: clear error messages.

### 13.1 Lua's raw materials

Four features do most of the work:

- **Calls without parentheses.** A function called with a single string literal or table constructor needs no parentheses: `f "x"` and `f { ... }`. Chaining them, `f "x" { ... }`, calls `f("x")` and then calls the result with the table. That is called currying, and it gives the `entity "bat" { ... }` form below.
- **Table constructors** for structured data, with both list and record parts.
- **Environments.** Loading a file with a custom environment (Section 3.4) defines the vocabulary: the DSL's words are the only names the file can see.
- **Metamethods**, so that operators can build data structures instead of computing values (Section 13.4).

When those are not enough, Lua's string patterns make small parsers easy to write (Section 13.5).

### 13.2 A data DSL: level files

Here is a level file. It is ordinary Lua, but a designer reads it as a description, not as code:

```lua
-- level.lua: a level file written in Lantern's level DSL. It is plain Lua:
-- calls without parentheses, table constructors, nothing else.
level "Cave of Echoes" {
  size = { 40, 25 },
  music = "drips.ogg",
}

entity "bat" {
  hp = 4, speed = 6,
  ai = "erratic",
}

entity "troll" {
  hp = "lots",                 -- a mistake the loader should report clearly
  speed = 1,
}

place "bat" { at = { 3, 4 } }
place "bat" { at = { 9, 2 }, count = 3 }
place "ghost" { at = { 1, 1 } }   -- not defined
```

The loader gives the file an environment containing only `level`, `entity` and `place`. Each is a function returning a function, so `entity "bat" { ... }` first captures the name, then receives the table. The loader validates as it goes and reports problems with the line of the level file where they occur:

```lua
-- level_dsl.lua: load a level file into plain data, with error messages
-- that point at the line of the level file, not at the loader.
local schema = {                                -- the fields an entity may have
  hp = "number", speed = "number", ai = "string",
}

local function load_level(path)
  local data = { entities = {}, placements = {} }
  local problems = {}
  local function problem(msg)                   -- record, with the level file's line
    local info = debug.getinfo(3, "Sl")         -- 1 = problem, 2 = DSL function, 3 = level file
    problems[#problems + 1] = ("%s:%d: %s"):format(info.short_src, info.currentline, msg)
  end

  local env = {}
  function env.level(name)                      -- level "name" { ... }
    return function(props) data.name, data.props = name, props end
  end
  function env.entity(name)                     -- entity "name" { ... }
    return function(props)
      for k, v in pairs(props) do
        local want = schema[k]
        if not want then problem(("entity %q: unknown field %q"):format(name, k))
        elseif type(v) ~= want then
          problem(("entity %q: %s must be a %s, not %s"):format(name, k, want, type(v)))
        end
      end
      data.entities[name] = props
    end
  end
  function env.place(name)                      -- place "name" { at = {x, y}, count = n }
    return function(props)
      if not data.entities[name] then problem(("place: no entity called %q"):format(name)) end
      data.placements[#data.placements + 1] =
        { name = name, x = props.at[1], y = props.at[2], count = props.count or 1 }
    end
  end

  local chunk, err = loadfile(path, "t", env)   -- nothing but the DSL is visible
  if not chunk then return nil, { err } end
  local ok, runerr = pcall(chunk)
  if not ok then return nil, { runerr } end
  if #problems > 0 then return nil, problems end
  return data
end

local data, problems = load_level("level.lua")
if not data then
  print(#problems .. " problem(s) in the level:")
  for _, p in ipairs(problems) do print("  " .. p) end
end
```

Output:

```text
2 problem(s) in the level:
  level.lua:13: entity "troll": hp must be a number, not string
  level.lua:20: place: no entity called "ghost"
```

The key line is `debug.getinfo(3, "Sl")` in `problem`. Level 1 is `problem` itself, level 2 is the DSL function (`entity` or `place`'s inner function), and level 3 is the level file's main chunk, at the line of the call. Reporting `level.lua:13` instead of a line in the loader is the difference between a DSL that designers can use alone and one that needs a programmer standing by.

Three more decisions in this loader are worth copying:

- **Collect problems instead of stopping at the first.** A designer would rather fix five mistakes in one pass than run the loader five times.
- **Validate against a schema**, so that a misspelt field (`sped = 3`) is reported instead of silently ignored.
- **Check references after definitions** where the order is free. Here `place` requires the entity to be defined first, which is simple and is stated in the error. A two-pass loader can lift that restriction.

### 13.3 A behaviour DSL that builds data

Behaviour is harder than description because it is tempting to make each DSL word *do* something. Resist it. In the rule language below, `say`, `sound` and `spawn` do nothing; they return small tables (commands). `when` stores rules. A separate interpreter, the only code that touches the game, runs the commands when an event fires:

```lua
-- rules.lua: an event-rule DSL whose words build data (commands), not
-- actions. A separate interpreter runs the commands, so rules can be
-- checked, printed, saved and replayed.
local rules = {}

local function command(kind)                    -- say "hi", spawn "bat", ...
  return function(arg) return { kind, arg } end
end
local times_mt = { __mul = function(cmd, n) cmd.times = n; return cmd end }
local dsl = {
  say = command("say"),
  sound = command("sound"),
  spawn = function(name) return setmetatable({ "spawn", name }, times_mt) end,
}
function dsl.when(event)                        -- when "enter" "cave" { ... }
  return function(where)
    return function(commands)
      rules[#rules + 1] = { event = event, where = where, commands = commands }
    end
  end
end

-- The rule file. With an environment, it reads almost like prose.
local source = [[
when "enter" "cave" {
  sound "drip",
  say "It is dark in here.",
  spawn "bat" * 3,
}
when "leave" "cave" { say "Fresh air at last." }
]]
assert(load(source, "=rules", "t", dsl))()

-- The interpreter: the only code that touches the game.
local function fire(event, where)
  for _, r in ipairs(rules) do
    if r.event == event and r.where == where then
      for _, c in ipairs(r.commands) do
        for i = 1, c.times or 1 do print(("  %-5s %s"):format(c[1], c[2])) end
      end
    end
  end
end

print("player enters the cave:"); fire("enter", "cave")
print("player leaves the cave:"); fire("leave", "cave")
print(("%d rules, first has %d commands"):format(#rules, #rules[1].commands))
```

Output:

```text
player enters the cave:
  sound drip
  say   It is dark in here.
  spawn bat
  spawn bat
  spawn bat
player leaves the cave:
  say   Fresh air at last.
2 rules, first has 3 commands
```

Building data instead of acting has large benefits. Rules can be **validated** before the game starts (does every spawned entity exist?), **printed** for a designer, **saved** and **replayed** in a test, sent over a network, and run by a different interpreter (a debug interpreter that only logs, for instance). It also contains damage: the rule file can only build commands; it cannot call engine functions directly. The `spawn "bat" * 3` form uses `__mul` on the command table to set a repeat count, a small example of operators adding notation.

### 13.4 Expression trees with operators

Queries ("all orcs or trolls below 10 hp that are not bosses") are the classic case for building an expression tree and compiling it. Operator overloading seems ideal, but Lua imposes two limits that shape the design:

```lua
-- query.lua: build expression trees with operators, then compile them to
-- a Lua function. Shows which operators can build trees and which cannot.
local Node = {}
Node.__index = Node
local function node(t) return setmetatable(t, Node) end

-- Comparison operators cannot build trees: Lua converts the result of
-- __lt, __le and __eq to a boolean.
Node.__lt = function(a, b) return node { op = "<", a, b } end
local probe = node { op = "field", "hp" } < 10
print("result of a < metamethod:", probe)

-- So comparisons are methods, and & | ~ (bitwise metamethods, Lua 5.3+)
-- stand in for and, or, not, which cannot be overloaded at all.
local function lit(v) return getmetatable(v) == Node and v or node { op = "lit", v } end
function Node:below(v) return node { op = "<", self, lit(v) } end
function Node:is(v) return node { op = "==", self, lit(v) } end
Node.__band = function(a, b) return node { op = "and", a, b } end
Node.__bor  = function(a, b) return node { op = "or", a, b } end
Node.__bnot = function(a) return node { op = "not", a } end

local F = setmetatable({}, { __index = function(_, k) return node { op = "field", k } end })

-- Compile a tree to Lua source, then to a function (Section 12.4's rules).
local function emit(n)
  if n.op == "field" then return ("e[%q]"):format(n[1])
  elseif n.op == "lit" then return type(n[1]) == "string" and ("%q"):format(n[1]) or tostring(n[1])
  elseif n.op == "not" then return "(not " .. emit(n[1]) .. ")"
  else return "(" .. emit(n[1]) .. " " .. n.op .. " " .. emit(n[2]) .. ")" end
end
local function compile(tree)
  local src = "return function(e) return " .. emit(tree) .. " end"
  return assert(load(src, "=query", "t", {}))(), src
end

local q = F.hp:below(10) & (F.kind:is("orc") | F.kind:is("troll")) & ~F.boss:is(true)
local match, src = compile(q)
print(src)

local mobs = {
  { kind = "orc", hp = 5, boss = false }, { kind = "orc", hp = 50, boss = false },
  { kind = "troll", hp = 8, boss = true }, { kind = "troll", hp = 3, boss = false },
  { kind = "bat", hp = 2, boss = false },
}
for i, m in ipairs(mobs) do
  if match(m) then print(("match: mob %d (%s, hp %d)"):format(i, m.kind, m.hp)) end
end
```

Output:

```text
result of a < metamethod:	true
return function(e) return (((e["hp"] < 10) and ((e["kind"] == "orc") or (e["kind"] == "troll"))) and (not (e["boss"] == true))) end
match: mob 1 (orc, hp 5)
match: mob 4 (troll, hp 3)
```

- **Comparison metamethods cannot build trees.** Lua converts the result of `__lt`, `__le` and `__eq` to a boolean, so `F.hp < 10` evaluates to `true`, not to a node. Comparisons therefore become methods: `F.hp:below(10)`.
- **`and`, `or` and `not` cannot be overloaded at all**, because they are control structures that short-circuit. The bitwise operators `&`, `|` and `~` (Lua 5.3 and later) have metamethods and stand in for them. Their precedence is like that of `and` and `or` (`&` binds tighter than `|`), but they all bind tighter than comparisons, so use parentheses generously.

The `F` table creates a field node for any name on access (`F.hp`, `F.kind`), so queries read naturally. The tree is then compiled to a Lua function with the code-generation rules from Section 12.4 (`%q` for every literal, an empty environment), and the compiled function runs at full speed, with no tree walking per entity. On Lua 5.1 and LuaJIT, which lack the bitwise metamethods, use methods (`a:And(b)`) or `*` and `+` instead.

### 13.5 Your own syntax

Sometimes Lua syntax is the wrong fit: a writer producing branching dialogue should not have to balance braces and quotes. A line-based format is easier to write and to read, and a parser for it is short:

```lua
-- dialogue.lua: when Lua syntax is not the right fit, parse your own.
-- A line-based dialogue format compiled to plain tables, with errors that
-- name the line.
local source = [[
# The guard at the gate
@gate
Guard: Halt! Who goes there?
> A friend. -> friend
> None of your business. -> fight

@friend
Guard: Then pass, friend.

@fight
Guard: Then draw your sword!
> Run away. -> gate
> Fight. -> brawl
]]

local function parse(text, name)
  local nodes, current, errors = {}, nil, {}
  local n = 0
  for raw in (text .. "\n"):gmatch("(.-)\r?\n") do
    n = n + 1
    local function fail(msg) errors[#errors + 1] = ("%s:%d: %s"):format(name, n, msg) end
    local line = raw:match("^%s*(.-)%s*$")                -- trim (5.5: loop variables are read-only)
    if line == "" or line:find("^#") then                 -- blank or comment
    elseif line:find("^@") then
      local id = line:match("^@([%a_][%w_]*)$")
      if not id then fail("bad node name: " .. line)
      elseif nodes[id] then fail("node @" .. id .. " defined twice")
      else current = { id = id, lines = {}, choices = {}, line = n }; nodes[id] = current end
    elseif not current then fail("text before the first @node")
    elseif line:find("^>") then
      local text_, target = line:match("^>%s*(.-)%s*%->%s*([%a_][%w_]*)$")
      if not text_ then fail("a choice must look like: > text -> node")
      else current.choices[#current.choices + 1] = { text = text_, target = target, line = n } end
    else
      local who, said = line:match("^([^:]+):%s*(.+)$")
      if not who then fail("a line must look like: Speaker: text")
      else current.lines[#current.lines + 1] = { who = who, text = said } end
    end
  end
  for _, node in pairs(nodes) do                          -- second pass: links
    for _, c in ipairs(node.choices) do
      if not nodes[c.target] then
        errors[#errors + 1] = ("%s:%d: choice leads to unknown node @%s"):format(name, c.line, c.target)
      end
    end
  end
  table.sort(errors, function(a, b)                     -- report in line order
    return tonumber(a:match(":(%d+):")) < tonumber(b:match(":(%d+):"))
  end)
  return nodes, errors
end

local nodes, errors = parse(source, "guard.dlg")
for _, e in ipairs(errors) do print(e) end
local gate = nodes.gate
print(gate.lines[1].who .. " says: " .. gate.lines[1].text)
for i, c in ipairs(gate.choices) do print(("  %d. %s  (-> @%s)"):format(i, c.text, c.target)) end
```

Output:

```text
guard.dlg:13: choice leads to unknown node @brawl
Guard says: Halt! Who goes there?
  1. A friend.  (-> @friend)
  2. None of your business.  (-> @fight)
```

The parser follows a pattern that scales to most small languages:

1. **Read line by line, counting lines**, and classify each line with an anchored pattern (`^@`, `^>`, `Speaker: text`). Each kind has exactly one pattern that accepts it; anything else is an error that says what the line should look like.
2. **Build plain tables**: nodes with lines and choices, no behaviour.
3. **Check references in a second pass**, once every node is known, and report errors in line order.
4. **Keep line numbers in the data** (`c.line`) so that later checks can still point at the source.

For larger grammars, LPeg (a parsing library by Lua's authors, installed with LuaRocks) builds parsers from composable patterns and is the standard tool; the structure (parse to data, check, then interpret or compile) stays the same.

### 13.6 Choosing a design

| Need | Use |
|---|---|
| Configuration, level and item data | Plain Lua with a DSL environment (13.2) |
| Event rules and scripted sequences | Words that build commands, plus an interpreter (13.3) |
| Queries and filters that run often | Expression trees compiled with `load` (13.4) |
| Text written by non-programmers | A small custom syntax and parser (13.5) |

Whatever the design, load DSL files as text with a minimal environment; if the files come from users, load them through the sandbox from Chapter 11, which supplies instruction and memory budgets as well.

### 13.7 Common mistakes

- **Error messages that point into the loader.** Use `debug.getinfo` levels or `error(msg, level)` so errors name the user's file and line.
- **Stopping at the first error** when the user could fix them all at once.
- **DSL words that act immediately**, so that nothing can be validated, printed or replayed.
- **Overloading `<` or `==` to build trees.** The result is converted to a boolean.
- **Forgetting precedence** when `&` and `|` stand in for `and` and `or`.
- **Loading DSL files with the full global environment**, so that a level file can call `os.remove`.
- **A custom syntax with no line numbers in its errors.**

### 13.8 Summary

Lua's call syntax, table constructors and environments make internal DSLs cheap: a level format is three curried functions in an environment. Report errors at the user's line with `debug.getinfo`, collect them all, and validate against a schema. Behaviour DSLs should build commands that an interpreter runs, so that rules can be checked, printed and replayed. Operators can build expression trees, except comparisons (results become booleans) and `and`, `or`, `not` (not overloadable); compile the trees with `load` for speed. When Lua syntax does not fit, a line-based parser with anchored patterns, a second pass for references and line-numbered errors is short and robust.

### Exercises

1. Make the level loader two-pass, so that `place` may come before the `entity` it names, while still reporting unknown names with the line of the `place`.
2. Add a `check()` function to the rule DSL that reports every `spawn` of an entity not defined in a level, using the data from `level_dsl.lua`.
3. Extend the query language with `F.hp:between(a, b)` and `F.name:matches(pattern)`, and make the compiler reject a pattern that is not a string with an error naming the query.
4. Add conditions to the dialogue format: a choice line may end with `[if has_key]`, and the parsed choice should carry the condition name. Report a condition that uses anything but a plain identifier.
5. Write a dialogue runner that walks the parsed nodes, prints lines and reads a choice number from standard input, and a test that drives it with a fixed list of choices.

## Chapter 14: Coroutines for Concurrency

Coroutines let you write code that waits (for time, for an event, for a network reply) as straight-line code, without threads and without callbacks. The Handbook introduced them as generators and simple tasks. This chapter builds the production version: Lantern's scheduler, with sleeping, signals, error reporting and cancellation; it then measures what coroutines cost, shows where they cannot yield, lets C functions yield, and turns callback APIs into sequential code.

### 14.1 The model in one paragraph

A coroutine is a separate Lua stack with its own instruction pointer. `coroutine.resume` runs it until it calls `coroutine.yield` (or returns, or fails); `yield` hands values back to the resumer and freezes the stack until the next `resume`. Nothing runs in parallel. Every switch is explicit, so there are no data races and no locks: between two yields, a task has the whole state to itself. The price is that a task that never yields blocks everything, which is why a scheduler belongs with budgets (Chapter 11) in any system that runs code you did not write.

### 14.2 A scheduler

Lantern's scheduler gives tasks three ways to wait: for a number of seconds, for a named signal, and implicitly until the next frame. Sleeping tasks go in a binary heap ordered by wake-up time, so each frame costs O(log n) per task that wakes, not a scan of every sleeping task:

```lua
-- sched.lua: Lantern's cooperative scheduler. Tasks are coroutines that
-- wait for time, for frames or for named signals; the host calls update(dt)
-- once per frame.
local sched = {}
local now = 0
local EPS = 1e-9          -- ten frames of 0.1 s add up to 0.9999999999999999
local sleeping = {}        -- binary min-heap of { wake = t, co = co }
local waiting = {}         -- signal name -> list of coroutines
local ready = {}           -- coroutines to resume this frame
local names = setmetatable({}, { __mode = "k" })   -- coroutine -> task name
local on_error = function(name, msg) print("task " .. name .. " failed: " .. msg) end

local function push(heap, item)                  -- heap insert, O(log n)
  heap[#heap + 1] = item
  local i = #heap
  while i > 1 do
    local p = i // 2
    if heap[p].wake <= item.wake then break end
    heap[i], heap[p] = heap[p], item
    i = p
  end
end

local function pop(heap)                         -- remove the earliest, O(log n)
  local top, last = heap[1], heap[#heap]
  heap[#heap] = nil
  local n = #heap
  if n > 0 then
    local i = 1
    while true do
      local l, r, m = 2 * i, 2 * i + 1, i
      if l <= n and heap[l].wake < (m == i and last or heap[m]).wake then m = l end
      if r <= n and heap[r].wake < (m == i and last or heap[m]).wake then m = r end
      if m == i then break end
      heap[i] = heap[m]; i = m
    end
    heap[i] = last
  end
  return top
end

local function run(co, ...)
  local ok, err = coroutine.resume(co, ...)
  if not ok then
    on_error(names[co] or "?", debug.traceback(co, tostring(err)):match("^[^\n]*"))
    coroutine.close(co)                          -- release it and run its <close> variables
  end
end

function sched.spawn(name, f, ...)
  local co = coroutine.create(f)
  names[co] = name
  run(co, ...)                                   -- runs until its first wait
  return co
end

function sched.wait(seconds)                     -- call only from inside a task
  push(sleeping, { wake = now + seconds, co = (coroutine.running()) })
  return coroutine.yield()
end

function sched.wait_signal(name)
  local list = waiting[name] or {}
  waiting[name] = list
  list[#list + 1] = coroutine.running()
  return coroutine.yield()                       -- returns the signal's arguments
end

function sched.signal(name, ...)
  local list = waiting[name]
  if not list then return 0 end
  waiting[name] = nil                            -- waiters registered during resume wait for the next one
  for _, co in ipairs(list) do run(co, ...) end
  return #list
end

function sched.update(dt)
  now = now + dt
  while sleeping[1] and sleeping[1].wake <= now + EPS do
    local item = pop(sleeping)
    if coroutine.status(item.co) == "suspended" then ready[#ready + 1] = item.co end
  end
  local batch = ready; ready = {}
  for _, co in ipairs(batch) do run(co) end
end

function sched.time() return now end
function sched.set_error_handler(f) on_error = f end
sched._push, sched._pop = push, pop              -- exposed for the tests in Appendix A
return sched
```

A cutscene, written as three tasks:

```lua
-- cutscene.lua: three tasks written as straight-line code.
local sched = require("sched")
local function log(...) print(("t=%4.1f  "):format(sched.time()) .. table.concat({ ... }, " ")) end

sched.spawn("door", function()
  log("door: waiting for the lever")
  local who = sched.wait_signal("lever")
  log("door: opening, lever pulled by " .. who)
  sched.wait(1.5)
  log("door: open")
  sched.signal("door_open")
end)

sched.spawn("guard", function()
  for i = 1, 3 do
    log("guard: patrol step " .. i)
    sched.wait(1)
  end
  sched.wait_signal("door_open")
  log("guard: \"Who opened that door?\"")
  local t = nil
  return t.oops                                  -- a bug, reported with the task's name
end)

sched.spawn("player", function()
  sched.wait(2)
  log("player: pulls the lever")
  sched.signal("lever", "Ada")
end)

for frame = 1, 50 do sched.update(0.1) end       -- five seconds at 10 frames per second
```

Output:

```text
t= 0.0  door: waiting for the lever
t= 0.0  guard: patrol step 1
t= 1.0  guard: patrol step 2
t= 2.0  player: pulls the lever
t= 2.0  door: opening, lever pulled by Ada
t= 2.0  guard: patrol step 3
t= 3.5  door: open
t= 3.5  guard: "Who opened that door?"
task guard failed: cutscene.lua:22: attempt to index a nil value (local 't')
```

Points of design:

- **`wait` and `wait_signal` are ordinary functions that yield.** A task reads as a script: open the door, wait 1.5 seconds, signal. All the bookkeeping lives in the scheduler.
- **Signals carry values.** `sched.signal("lever", "Ada")` resumes every waiter with `"Ada"` as the result of `wait_signal`.
- **Waiters are detached before they are resumed.** `signal` replaces the waiting list before resuming, so a task that waits for the same signal again inside its handler waits for the *next* signal instead of being resumed twice by this one.
- **Time is compared with a tolerance.** Ten frames of 0.1 s add up to 0.9999999999999999 in floating point, so without `EPS` a one-second wait takes eleven frames. Engines that need exact timing count integer ticks instead.
- **Errors are reported with the task's name**, from a weak table that maps coroutines to names, and the failed coroutine is closed (Section 14.3).
- **Only suspended coroutines are resumed.** A task that was cancelled while asleep still has an entry in the heap; `update` skips it.

### 14.3 Errors and cancellation

Two facts about coroutines and cleanup surprise most people. First, **a coroutine that fails does not unwind**: its to-be-closed variables are not closed when `resume` returns the error, because the stack is kept for inspection (`debug.traceback(co)` can still walk it). Second, **a suspended coroutine that is never resumed** keeps its pending `<close>` variables forever, or until the collector frees it. `coroutine.close` (Lua 5.4 and later) handles both: it closes all pending to-be-closed variables, in reverse order, and kills the coroutine:

```lua
-- cancel.lua: cancelling a suspended task with coroutine.close, which runs
-- its pending to-be-closed variables (Lua 5.4 and later).
local function resource(name)
  print("  open " .. name)
  return setmetatable({}, { __close = function(_, err)
    print("  close " .. name .. (err and (" (error: " .. tostring(err) .. ")") or ""))
  end })
end

local task = coroutine.create(function()
  local sound <close> = resource("ambient sound")
  local lock <close> = resource("door lock")
  coroutine.yield("waiting for the player")
  print("  never reached: the task was cancelled")
end)

print("resume:", coroutine.resume(task))
print("status before close:", coroutine.status(task))
print("close:", coroutine.close(task))          -- closes in reverse order
print("status after close:", coroutine.status(task))

-- A task that died with an error: close reports the error object.
local broken = coroutine.create(function()
  local h <close> = resource("file")
  error("disk full", 0)
end)
print("resume:", coroutine.resume(broken))
print("close:", coroutine.close(broken))
```

Output:

```text
  open ambient sound
  open door lock
resume:	true	waiting for the player
status before close:	suspended
  close door lock
  close ambient sound
close:	true
status after close:	dead
  open file
resume:	false	disk full
  close file (error: disk full)
close:	false	disk full
```

In the second half, `close file` is printed *after* `resume` has returned the error, during `coroutine.close`. This is why the scheduler calls `coroutine.close` on every failed task, and why cancelling a task means closing it rather than just forgetting it. A `__close` metamethod receives the error object, if any, as its second argument.

Lua 5.1 and LuaJIT have neither to-be-closed variables nor `coroutine.close`; there, cleanup on cancellation needs explicit `finally` code in the task or a finalizer.

### 14.4 Where a coroutine cannot yield

A coroutine can yield only when every function between the `resume` and the `yield` is a Lua function or a C function written to support yielding (Section 9.7):

```lua
-- boundaries.lua: where a coroutine can and cannot yield.
local function try(label, f)
  local co = coroutine.create(f)
  local ok, val = coroutine.resume(co)
  print(("%-28s %s"):format(label, ok and ("yielded " .. tostring(val)) or ("error: " .. val)))
end

try("inside pcall", function()
  local ok, err = pcall(function() coroutine.yield("ok") end)
  if not ok then error(err, 0) end                 -- pass on what pcall caught
end)
try("inside a metamethod", function()
  local t = setmetatable({}, { __index = function() return coroutine.yield("ok") end })
  return t.x
end)
try("inside a for iterator", function()
  for v in function() return coroutine.yield("ok") end do end
end)
try("inside table.sort compare", function()
  table.sort({ 3, 1, 2 }, function(a, b) coroutine.yield("x"); return a < b end)
end)
try("inside string.gsub callback", function()
  string.gsub("abc", "%w", function(c) coroutine.yield(c) end)
end)
print("main thread:", pcall(coroutine.yield, 1))
```

Output:

```text
inside pcall                 yielded ok
inside a metamethod          yielded ok
inside a for iterator        yielded ok
inside table.sort compare    error: attempt to yield across a C-call boundary
inside string.gsub callback  error: attempt to yield across a C-call boundary
main thread:	false	attempt to yield from outside a coroutine
```

On Lua 5.5 the results are the same. LuaJIT matches 5.4 here, and Lua 5.1 refuses every case except a plain call:

| Yield inside | 5.4 / 5.5 | LuaJIT 2.1 | 5.1 |
|---|---|---|---|
| `pcall`, metamethods, `for` iterators | yes | yes | no |
| `table.sort` comparator, `string.gsub` callback | no | no | no |

`pcall` became yieldable in 5.2 because it was rewritten with continuations; `table.sort` and the pattern functions were not, since their C loops would have to save their state. In practice: do not wait inside callbacks given to library functions. Collect what you need, return, and wait afterwards.

### 14.5 What coroutines cost, and when to pool them

```lua
-- pool.lua: what a coroutine costs, and when reusing coroutines pays.
package.path = "../ch06/?.lua;" .. package.path
local bench = require("bench")

-- Memory: ten thousand suspended coroutines.
collectgarbage(); collectgarbage()
local before = collectgarbage("count")
local cos = {}
for i = 1, 10000 do
  cos[i] = coroutine.create(function() coroutine.yield() end)
  coroutine.resume(cos[i])                       -- suspended inside the function
end
print(("10000 suspended coroutines: %.0f bytes each"):format(
  (collectgarbage("count") - before) * 1024 / 10000))
cos = nil

-- Time: a short task run in a new coroutine, or in a reused one.
local function task(x) return x * 2 end

local function fresh(n)
  for i = 1, n do
    local co = coroutine.create(task)
    coroutine.resume(co, i)
  end
end

local pool = {}
local function worker()                          -- runs tasks forever
  local f, arg = coroutine.yield()
  while true do
    f(arg)
    f, arg = coroutine.yield()
  end
end
local function pooled_run(f, arg)
  local co = table.remove(pool)
  if not co then co = coroutine.create(worker); coroutine.resume(co) end
  coroutine.resume(co, f, arg)
  if coroutine.status(co) == "suspended" then pool[#pool + 1] = co end
end
local function reused(n) for i = 1, n do pooled_run(task, i) end end

-- The collector's mode decides how much the garbage from fresh coroutines costs.
for _, mode in ipairs({ "incremental", "generational" }) do
  collectgarbage(mode)
  print(mode .. " collector:")
  bench.compare({
    { "  new coroutine per task", fresh },
    { "  pooled coroutine",       reused },
  }, { rounds = 5 })
end
```

Output (Lua 5.5):

```text
10000 suspended coroutines: 1119 bytes each
incremental collector:
  new coroutine per task     median    329.4 ns  best    327.2 ns  x1.00
  pooled coroutine           median    187.4 ns  best    186.5 ns  x0.57
generational collector:
  new coroutine per task     median    135.1 ns  best    134.4 ns  x1.00
  pooled coroutine           median    188.1 ns  best    186.5 ns  x1.39
```

Lua 5.4 shows the same pattern: the pool was faster under the incremental collector and about 1.4 times slower under the generational one.

A suspended coroutine costs about 1.1 KB, mostly its initial stack (Section 1.4). Ten thousand idle tasks are 11 MB: affordable, but worth knowing.

The timing has a twist. Whether reusing coroutines from a pool pays depends on the **collector mode**. A fresh coroutine per task produces a thread object of garbage each time. Under the incremental collector that garbage is expensive, and the pool is faster. Under the generational collector, short-lived objects die young and cheaply, and creating a fresh coroutine beats the pool's bookkeeping. (The standalone `lua` program starts in generational mode in both 5.4 and 5.5, while an embedded state starts incremental unless its host changes it; Section 5.4 has the details. The script sets each mode explicitly so that both versions are compared fairly.) So: measure before pooling, and remember that a pool keeps its coroutines' stacks alive, and with them anything those stacks still reference.

### 14.6 C functions that yield

A C function can suspend the coroutine that called it by returning `lua_yield(L, n)`, which hands `n` values to the resumer. The host then decides when to resume. This is how a host offers `wait(frames)` or `http.get(url)` that look blocking to the script but block nothing:

```c
/* cwait.c: a C function that yields. Scripts call wait(frames) as if it
   blocked; the host keeps the suspended thread and resumes it later. */
#include <stdio.h>
#include <lua.h>
#include <lauxlib.h>
#include <lualib.h>

typedef struct { lua_State *co; int ref, wake; const char *name; } Task;

static int l_wait(lua_State *L) {
  luaL_checkinteger(L, 1);
  return lua_yield(L, 1);          /* hand the frame count to the host */
}

static const char *script =
  "local name = ...\n"
  "for i = 1, 3 do\n"
  "  print(('  %s step %d'):format(name, i))\n"
  "  wait(name == 'fast' and 1 or 2)\n"
  "end\n"
  "return name .. ' done'\n";

static void step(lua_State *L, Task *t, int frame, int nargs) {
  int nres;
  int st = lua_resume(t->co, L, nargs, &nres);
  if (st == LUA_YIELD) {           /* wait(n): sleep n frames */
    t->wake = frame + (int)lua_tointeger(t->co, -1);
    lua_pop(t->co, nres);
  } else {
    printf("  %s finished: %s\n", t->name, lua_tostring(t->co, -1));
    luaL_unref(L, LUA_REGISTRYINDEX, t->ref);   /* let the thread be collected */
    t->co = NULL;
  }
}

int main(void) {
  lua_State *L = luaL_newstate();
  luaL_openlibs(L);
  lua_register(L, "wait", l_wait);
  Task tasks[2] = { { 0, 0, 0, "fast" }, { 0, 0, 0, "slow" } };
  for (int i = 0; i < 2; i++) {
    tasks[i].co = lua_newthread(L);
    tasks[i].ref = luaL_ref(L, LUA_REGISTRYINDEX);  /* keep the thread alive */
    luaL_loadstring(tasks[i].co, script);
    lua_pushstring(tasks[i].co, tasks[i].name);
    step(L, &tasks[i], 0, 1);                       /* first resume passes the name */
  }
  for (int frame = 1; frame <= 6; frame++) {
    printf("frame %d\n", frame);
    for (int i = 0; i < 2; i++)
      if (tasks[i].co && tasks[i].wake <= frame) step(L, &tasks[i], frame, 0);
  }
  lua_close(L);
  return 0;
}
```

```text
$ gcc -O2 -Wall -o cwait cwait.c -I/usr/include/lua5.4 -llua5.4 && ./cwait
  fast step 1
  slow step 1
frame 1
  fast step 2
frame 2
  fast step 3
  slow step 2
frame 3
  fast finished: fast done
frame 4
  slow step 3
frame 5
frame 6
  slow finished: slow done
```

The host keeps each thread in the registry with `luaL_ref` (a thread with no references would be collected), resumes it with `lua_resume`, reads the yielded frame count, and releases the reference when the script finishes. `lua_yield` ends the C function: nothing after it runs. If the C function needs to continue after the resume, it uses `lua_yieldk` with a continuation function (Section 9.7).

### 14.7 From callbacks to sequential code

Event loops (libuv, game engines, servers) deliver results through callbacks. Coroutines turn that inside out: a task calls `await`, which starts the operation, yields, and is resumed by the callback:

```lua
-- async.lua: turning a callback API into straight-line code with coroutines.
-- A fake event loop stands in for a real one (libuv, a game engine, a server).
local loop = { now = 0, timers = {} }
function loop.after(delay, f) loop.timers[#loop.timers + 1] = { at = loop.now + delay, f = f } end
function loop.run()
  while #loop.timers > 0 do
    table.sort(loop.timers, function(a, b) return a.at < b.at end)
    local t = table.remove(loop.timers, 1)
    loop.now = t.at
    t.f()
  end
end

-- A callback-style API: fetch(url, cb) calls cb(err, body) later.
local function fetch(url, cb)
  loop.after(#url / 10, function()
    if url:find("missing") then cb("404 not found: " .. url) else cb(nil, "<" .. url .. ">") end
  end)
end

-- await: call a callback-style function and suspend until the callback fires.
local function await(fn, ...)
  local co = assert(coroutine.running(), "await must be called inside a task")
  local done, results = false, nil
  fn(..., function(...)
    results = table.pack(...)
    if done then assert(coroutine.resume(co)) end  -- resume only if we already yielded
    done = true
  end)
  if not done then done = true; coroutine.yield() end
  local err = results[1]
  if err then error(err, 2) end                       -- errors become ordinary errors
  return table.unpack(results, 2, results.n)
end

local function task(name, f)
  local co = coroutine.create(function()
    local ok, err = pcall(f)
    if not ok then print(("[%4.1f] %s failed: %s"):format(loop.now, name, err)) end
  end)
  assert(coroutine.resume(co))
end

task("page", function()
  local a = await(fetch, "example.org/index")
  print(("[%4.1f] page got %s"):format(loop.now, a))
  local b = await(fetch, "example.org/style.css")
  print(("[%4.1f] page got %s"):format(loop.now, b))
end)
task("image", function()
  local c = await(fetch, "cdn/missing.png")
  print("never printed", c)
end)
loop.run()
```

Output:

```text
[ 1.5] image failed: async.lua:51: 404 not found: cdn/missing.png
[ 1.7] page got <example.org/index>
[ 3.8] page got <example.org/style.css>
```

Three details make `await` correct:

- **The callback may fire immediately** (a cached result) or later. The `done` flag handles both: if the callback runs before the yield, `await` does not yield at all; if it runs later, it resumes the task.
- **Errors become ordinary errors.** A callback's error argument is raised with `error(err, 2)`, so the task sees the failure at the line of its `await` and can handle it with `pcall`, exactly as with synchronous code.
- **Each task runs concurrently**: `page` makes two requests in sequence while `image` fails independently.

### 14.8 Common mistakes

- **A task that never yields**, blocking the scheduler. Budget untrusted tasks (Chapter 11).
- **Forgetting that failed coroutines do not close their `<close>` variables** until `coroutine.close` is called.
- **Cancelling a task by dropping it**, leaving its resources open until the collector runs.
- **Yielding inside `table.sort` or `gsub` callbacks.**
- **Resuming a coroutine twice** from two events. Track who owns the resume, as `await` does.
- **Losing errors.** `coroutine.resume` returns them; it does not raise them. Always check the first result.
- **Pooling by reflex.** Measure with the collector mode you actually use.

### 14.9 Summary

Coroutines make waiting code sequential. Lantern's scheduler keeps sleeping tasks in a heap, delivers signals with values, names failing tasks, closes them, and compares time with a tolerance. Failed coroutines keep their stacks and do not close their to-be-closed variables until `coroutine.close`; cancellation means closing. Lua 5.2 and later can yield through `pcall`, metamethods and iterators, but not through `table.sort` or pattern callbacks. A suspended coroutine costs about 1.1 KB; pooling pays under the incremental collector and loses under the generational one. C functions yield with `lua_yield`, which is how hosts offer blocking-looking APIs, and an `await` helper turns callback APIs into straight-line code.

### Exercises

1. Add `sched.cancel(co)` that removes a task from any signal list, marks it cancelled so `update` skips its heap entry, and closes it. Test that its `<close>` variables run.
2. Add `sched.wait_any(seconds, signal)`, which returns `"timeout"` or the signal's values, whichever comes first, and make sure the task is not resumed twice.
3. Write a test that spawns 10,000 tasks with random waits and checks that each wakes no earlier than its wake time and in wake-time order.
4. Change `cwait.c` so that `wait` also accepts a string naming a signal, and add a host function `signal(name)` that resumes every thread waiting for it.
5. Make `await` time out: `await_timeout(seconds, fn, ...)` raises `"timeout"` if the callback has not fired in time, and ignores the callback if it fires later.

## Chapter 15: Errors and Resource Management

Large programs fail in ordinary ways all the time: a missing file, a malformed level, a script with a bug, a network that does not answer. What separates robust Lua code from fragile code is not the absence of errors but a clear policy for them: which failures are raised and which are returned, what an error carries, where it says it happened, and what happens to files, locks and half-finished changes on the way out. This chapter covers each, ending with Lua 5.4's to-be-closed variables, which make cleanup deterministic, and its warning system.

### 15.1 Where an error says it happened

`error(msg, level)` adds position information to string messages. Level 1 (the default) names the line that called `error`; level 2 names the caller of the function that called `error`, which is what a library function checking its arguments wants; level 0 adds nothing:

```lua
-- levels.lua: where an error says it happened, and what error objects carry.
local function check_hp(hp)
  if type(hp) ~= "number" then
    error("hp must be a number", 2)              -- blame the caller's line
  end
  return hp
end

local function spawn(def)
  local hp = check_hp(def.hp)                           -- level 2 points here
  return hp
end
local function spawn_tail(def) return check_hp(def.hp) end  -- a tail call

print(pcall(spawn, { hp = "lots" }))
print(pcall(spawn_tail, { hp = "lots" }))               -- the caller's frame is gone
print(pcall(error, "no position", 0))                   -- level 0: none added
print(pcall(function() error("default level 1") end))   -- level 1: error's own line

-- Tables as error objects: no position is added, but fields survive.
local NotFound = { __tostring = function(e) return e.kind .. ": " .. e.path end }
local ok, err = pcall(function()
  error(setmetatable({ kind = "not_found", path = "levels/7.lua", code = 404 }, NotFound))
end)
print(ok, type(err), err.code, tostring(err))

-- assert passes a non-string message through unchanged.
ok, err = pcall(assert, false, { code = 500 })
print(ok, type(err), err.code)
```

Output:

```text
false	levels.lua:10: hp must be a number
false	hp must be a number
false	no position
false	levels.lua:18: default level 1
false	table	404	not_found: levels/7.lua
false	table	500
```

Three things to notice:

- **Level 2 blames the caller**: `check_hp`'s error points at line 10, in `spawn`, where the bad value came from.
- **A tail call destroys the frame level 2 would name.** `spawn_tail` returns `check_hp(...)` directly, so its frame is gone by the time `check_hp` runs, and the error has no position at all. If a function's errors must name a caller, do not reach it through a tail call.
- **Tables as error objects carry fields and get no position.** A structured error (`kind`, `path`, `code`) lets handlers decide what to do without parsing strings; give it `__tostring` so logs stay readable, and add a position field yourself if you need one. `assert` passes a non-string message through unchanged.

Lua 5.5 also defines what happens with `error(nil)`: the manual now says that Lua changes a nil error object into a string message, so handlers always receive a value (in 5.4, `pcall(error)` returns `false, nil`).

### 15.2 Message handlers

`pcall` returns after the stack has unwound, so it can only see the error object. `xpcall`'s message handler runs **before** unwinding, at the point of failure, so it can inspect the failing function's locals as well as build a traceback:

```lua
-- handler.lua: a message handler runs before the stack unwinds, so it can
-- look at the failing function's locals as well as build a traceback.
local function report(err)
  local lines = { "error: " .. tostring(err) }
  local info = debug.getinfo(2, "Sl")          -- level 2: the function that failed
  lines[#lines + 1] = ("  at %s:%d"):format(info.short_src, info.currentline)
  local i = 1
  while true do                                -- the failing frame's locals
    local name, value = debug.getlocal(2, i)
    if not name then break end
    if name:sub(1, 1) ~= "(" then              -- skip temporaries
      local shown = type(value) == "table" and ("table (name=%s)"):format(tostring(value.name))
                    or tostring(value)
      lines[#lines + 1] = ("  local %s = %s"):format(name, shown)
    end
    i = i + 1
  end
  return table.concat(lines, "\n")
end

local function damage(target, amount)
  local armour = target.armour or 0
  local dealt = amount - armour
  return target.hp - dealt                     -- target.hp is nil: arithmetic on nil
end

print(select(2, xpcall(damage, report, { name = "crate", armour = 2 }, 10)))
```

Output:

```text
error: handler.lua:24: attempt to perform arithmetic on a nil value (field 'hp')
  at handler.lua:24
  local target = table (name=crate)
  local amount = 10
  local armour = 2
  local dealt = 8
```

The handler uses `debug.getinfo(2)` for the failing frame (level 1 is the handler itself) and `debug.getlocal(2, i)` for its locals, skipping temporaries whose names start with `(`. A report like this, with the values that caused the failure, is worth more than any stack trace alone; Lantern logs it for every script error. Three rules for handlers:

1. **Keep them simple and safe.** If the handler itself raises an error, Lua gives up and returns `"error in error handling"`.
2. **Do not call `tostring` blindly** on error objects from untrusted code: a `__tostring` metamethod runs their code (Section 11.5). The handler above is for trusted code.
3. **Memory errors do not call the handler** (Section 10.6), so a report must not depend on it running.

### 15.3 Two protocols, and how to choose

Lua code uses two error protocols, and good libraries use both deliberately:

- **Return `nil` plus an error** for failures the caller should expect and handle: a file that does not exist, a malformed input, a lookup that finds nothing. `io.open` does this.
- **Raise an error** for programmer mistakes (a wrong argument type, a broken invariant) and for failures that the immediate caller cannot do anything about.

Errors also gain value when each layer adds what it knows. A low-level "No such file or directory" means nothing to a player; "the game could not start, because the level could not be loaded, because this file is missing" tells a developer exactly where to look:

```lua
-- chain.lua: two error protocols, converting between them, and wrapping
-- errors with context so the final message explains the whole story.
local Err = {}
Err.__tostring = function(e)
  local s = e.msg
  local cause = e.cause
  while cause do                                 -- walk the chain of causes
    if getmetatable(cause) == Err then
      s = s .. "\n  caused by: " .. cause.msg; cause = cause.cause
    else
      s = s .. "\n  caused by: " .. tostring(cause); cause = nil
    end
  end
  return s
end
local function wrap(cause, msg) return setmetatable({ msg = msg, cause = cause }, Err) end

-- Protocol 1: expected failures return nil plus an error (like io.open).
local function read_file(path)
  local f, err = io.open(path, "r")
  if not f then return nil, err end
  local text = f:read("a"); f:close()
  return text
end

local function load_level(path)
  local text, err = read_file(path)
  if not text then return nil, wrap(err, "cannot load level " .. path) end
  return text
end

-- Protocol 2: at the top, a failure the caller cannot handle is raised.
local function start_game()
  local level, err = load_level("levels/missing.lua")
  if not level then error(wrap(err, "the game could not start"), 0) end
end

-- Converting: try() turns a raised error into nil plus the error object.
local function try(f, ...)
  local r = table.pack(pcall(f, ...))
  if r[1] then return table.unpack(r, 2, r.n) end
  return nil, r[2]
end

local ok, err = try(start_game)
print(tostring(err))
```

Output:

```text
the game could not start
  caused by: cannot load level levels/missing.lua
  caused by: levels/missing.lua: No such file or directory
```

`wrap` keeps the original error as `cause`, so nothing is lost, and `__tostring` walks the chain. `try` converts a raised error back into the return protocol, which is useful at a boundary such as a script loader or a request handler. The rules: a library never prints errors and never calls `os.exit`; it returns or raises, and the application decides how to report.

### 15.4 To-be-closed variables

A local declared with `<close>` (Lua 5.4 and later) has its value's `__close` metamethod called when the variable goes out of scope, by any route. The rules, tested:

```lua
-- close.lua: exactly when to-be-closed variables are closed.
local log = {}
local function res(name, fail)
  return setmetatable({}, { __close = function(_, err)
    log[#log + 1] = name .. (err and ("(" .. tostring(err):gsub("^.-:%d+: ", "") .. ")") or "")
    if fail then error("close of " .. name .. " failed", 0) end
  end })
end
local function show(label, ...)
  print(("%-22s %-40s %s"):format(label, table.concat(log, " "), table.concat({ ... }, " ")))
  log = {}
end

do local a <close> = res("a"); local b <close> = res("b") end
show("end of block")

for i = 1, 3 do local r <close> = res("loop" .. i); if i == 2 then break end end
show("break")

local function early() local r <close> = res("r"); return "returned" end
show("return", early())

local ok, err = pcall(function() local r <close> = res("r"); error("boom") end)
show("error", tostring(ok), (err:gsub("^.-:%d+: ", "")))

ok, err = pcall(function()
  local a <close> = res("a")
  local b <close> = res("b", true)             -- this close fails
  local c <close> = res("c")
end)
show("failing __close", tostring(ok), err)

ok, err = pcall(function() local x <close> = nil; local f <close> = false end)
show("nil and false", tostring(ok))

ok, err = pcall(function() local t <close> = {} end)
show("no __close", tostring(ok), (err:gsub("^.-:%d+: ", "")))
```

Output:

```text
end of block           b a                                      
break                  loop1 loop2                              
return                 r                                        returned
error                  r(boom)                                  false boom
failing __close        c b a(close of b failed)                 false close of b failed
nil and false                                                   true
no __close                                                      false variable 't' got a non-closable value
```

- **Every exit closes**: the end of a block, `break`, `return`, and an error unwinding through a `pcall`. Variables close in reverse order of declaration.
- **`__close` receives the error** as its second argument when the scope exits because of an error, so cleanup can tell success from failure.
- **An error inside a `__close` does not stop the others.** In the `failing __close` case, `c` closed normally, `b`'s close failed, and `a` was still closed, receiving `b`'s error. The error from the close becomes the error of the whole scope.
- **`nil` and `false` are allowed** (nothing is closed), which makes optional resources easy. Any other value without `__close` is an error at the point of declaration.
- **The variable is constant**: assigning to it is a compile-time error.

The one important exception is coroutines (Section 14.3): a coroutine that fails, or that is suspended and never resumed, does not close its variables until `coroutine.close` is called.

### 15.5 Patterns: defer and transactions

Two small helpers cover most uses. `defer(f)` runs any cleanup code at scope exit. A transaction snapshot uses the error argument to choose between commit and rollback:

```lua
-- patterns.lua: defer and transactions built on to-be-closed variables.

-- defer(f): run f when the variable goes out of scope, however it leaves.
local function defer(f) return setmetatable({}, { __close = function(_, err) f(err) end }) end

-- A transaction on a table: changes are kept only if the scope ends without
-- an error. __close receives the error, so it can decide to roll back.
local function transaction(t)
  local saved = {}
  for k, v in pairs(t) do saved[k] = v end
  local tx = { committed = false }
  return setmetatable(tx, { __close = function(_, err)
    if err then                                   -- restore the snapshot
      for k in pairs(t) do t[k] = nil end
      for k, v in pairs(saved) do t[k] = v end
      print("  rolled back because: " .. tostring(err):gsub("^.-:%d+: ", ""))
    else
      print("  committed")
    end
  end })
end

local inventory = { gold = 100, potions = 2 }

local function buy(item, price)
  local _ <close> = transaction(inventory)
  local _ <close> = defer(function() print("  (shop closed)") end)
  inventory.gold = inventory.gold - price
  inventory[item] = (inventory[item] or 0) + 1
  if inventory.gold < 0 then error("not enough gold for " .. item) end
end

print("buy a sword for 60:"); print(pcall(buy, "sword", 60))
print("buy a shield for 80:"); print((pcall(buy, "shield", 80)))
print(("gold %d, sword %s, shield %s"):format(inventory.gold,
  tostring(inventory.sword), tostring(inventory.shield)))
```

Output:

```text
buy a sword for 60:
  (shop closed)
  committed
true
buy a shield for 80:
  (shop closed)
  rolled back because: not enough gold for shield
false
gold 40, sword 1, shield nil
```

The failed purchase changed `gold` and added a shield before discovering the problem; the transaction restored both, so the inventory is exactly as it was after the successful purchase. This is the pattern for any multi-step change that must be all or nothing: saving a game, applying an editor operation, moving an item between containers.

Use `<close>` for every resource with a release step: files (`local f <close> = assert(io.open(path))`; file handles have `__close` since 5.4), locks, temporary state changes, timers, and profiler sections. Keep `__gc` finalizers as a safety net for resources whose owner forgets (Section 5.6), never as the main mechanism.

### 15.6 Warnings

Lua 5.4 added `warn`, a channel for problems that should be seen but should not stop the program:

```lua
-- warnings.lua: warn() and what happens to errors in finalizers.
warn("@off")                                     -- start from a known state
warn("this warning is discarded")
warn("@on")                                      -- control message: switch on
warn("texture ", "missing: ", "bat.png")         -- pieces are concatenated

setmetatable({}, { __gc = function() error("finalizer failed") end })
collectgarbage()                                 -- the error becomes a warning
print("still running after the failed finalizer")
```

Output:

```text
still running after the failed finalizer
Lua warning: texture missing: bat.png
Lua warning: error in __gc (warnings.lua:7: finalizer failed)
```

- **`warn("@off")` and `warn("@on")`** are control messages that switch warnings off and on. The standalone `lua` program starts with them off (the `-W` option turns them on); a host chooses with `lua_setwarnf`, and on Lua 5.5 a state made by `luaL_newstate` starts with them on (Section 9.8).
- **Several arguments are concatenated** into one warning.
- **An error in a finalizer becomes a warning** instead of propagating, because a finalizer runs at an unpredictable point where raising an error would hit unrelated code. If warnings are off, the error is silently lost, which is why Lantern's host routes warnings into its log (Section 10.2).

Use `warn` for deprecations ("`spawn_at` is deprecated; use `spawn`"), fallbacks ("texture missing, using placeholder") and failed cleanup.

### 15.7 Common mistakes

- **Raising errors for expected failures**, forcing every caller into `pcall`, or returning `nil` for programmer errors, which then surface far from their cause.
- **Losing the cause** when converting an error into a friendlier message.
- **Tail calls from functions whose errors use level 2.**
- **String-matching error messages** to decide what to do. Use error objects with fields.
- **Cleanup that runs only on success**, because it was written after the code that can fail. Use `<close>`.
- **Relying on `__gc` to close files**, which happens whenever the collector gets round to it.
- **Leaving warnings off in a host**, so finalizer errors vanish.
- **Libraries that print or exit.**

### 15.8 Summary

Use `error(msg, 2)` to blame the caller, avoid tail calls where that matters, and use tables with `__tostring` for structured errors. Message handlers run before unwinding, so they can report the failing frame's locals. Return `nil` plus an error for expected failures, raise for mistakes, and wrap errors with context while keeping their causes. To-be-closed variables close on every exit, in reverse order, receive the error, keep closing when one close fails, and accept `nil` and `false`; they make `defer` and transactions a few lines each. Warnings carry problems that must be seen but must not stop the program, including errors in finalizers.

### Exercises

1. Extend `report` in `handler.lua` to include the upvalues of the failing function (`debug.getupvalue`) and to truncate long strings, and make it safe against a `__tostring` that raises an error.
2. Write `with_lock(lock, f)` that acquires a lock, runs `f` and always releases it, first with `pcall` and then with `<close>`. Which version still releases the lock if the release of a second resource inside `f` fails?
3. Make the transaction in `patterns.lua` work on nested tables by snapshotting them deeply, and show a rollback that restores a nested change.
4. Give `chain.lua`'s error objects a `code` field and write a handler that retries an operation three times for `"busy"` errors and gives up at once for all others.
5. Write a module that warns once, and only once, per deprecated function name, and test it with `lua_setwarnf`-style capture by replacing `warn` during the test.

## Chapter 16: Large Codebases

Lua's small core is a gift for embedding and a challenge for large projects: no compiler checks types, globals are one typo away, and the language itself has no package manager or test framework. Teams that run hundreds of thousands of lines of Lua (games, network infrastructure, editors) make it work with a handful of conventions and tools. This chapter covers them in the order a project needs them: modules and packages, protection against stray globals (including Lua 5.5's new global declarations), static analysis with luacheck, tests with busted, and packaging with LuaRocks. Lantern's library code becomes a real package along the way.

The tools used here are those packaged with the operating system of the test machine: luacheck 1.1.2, busted 2.2.0 and LuaRocks 3.8.0. Newer releases exist for some of them; the features shown are long-standing.

### 16.1 Modules and packages

A module is a file that returns a table and creates no globals. A package is a directory of modules with an `init.lua`, which `require("lantern")` finds through the `?/init.lua` pattern in `package.path`. Lantern's entry point loads its submodules lazily:

```lua
-- lantern/init.lua: the package's entry point. require("lantern") loads this
-- file; submodules load lazily on first use, so requiring the package is cheap.
local M = { _VERSION = "0.3.0" }
local prefix = ... .. "."                    -- "lantern.", whatever the package is called

return setmetatable(M, { __index = function(t, k)
  -- Check that the file exists, then require it unprotected, so that a real
  -- error inside the module is reported as itself, not as "no module".
  if not package.searchpath(prefix .. k, package.path) then
    error(("lantern has no module %q"):format(k), 2)
  end
  local mod = require(prefix .. k)
  rawset(t, k, mod)                          -- cache: later accesses are plain fields
  return mod
end })
```

```lua
-- modules.lua: how require finds, caches and names modules.
package.path = "./proj/?.lua;./proj/?/init.lua;" .. package.path
local lantern = require("lantern")
print("version", lantern._VERSION)
print("sched loaded yet?", package.loaded["lantern.sched"] ~= nil)
local sched = lantern.sched                    -- loaded on first access
print("sched loaded now?", package.loaded["lantern.sched"] ~= nil, sched == require("lantern.sched"))
print(pcall(function() return lantern.missing end))
print("searchpath:", package.searchpath("lantern.class", package.path))
```

Output:

```text
version	0.3.0
sched loaded yet?	false
sched loaded now?	true	true
false	modules.lua:8: lantern has no module "missing"
searchpath:	./proj/lantern/class.lua
```

What `require` does, in order: it looks in `package.loaded`; if the module is not there, it asks each function in `package.searchers` (the preload table, then `package.path` for Lua files, then `package.cpath` for C libraries); it runs the loader found, passing it the module name and the file path as `...`; and it stores the result in `package.loaded`. Three consequences:

- **A module runs once.** Later `require` calls return the cached table; to reload one (in tests, or for hot reloading), set `package.loaded[name] = nil` first.
- **Modules should not hard-code their own names.** `init.lua` uses `...` to learn its name, so the package still works if it is installed as `vendor.lantern`.
- **Lazy loading should not hide errors.** The first version of this `init.lua` wrapped `require` in `pcall` and reported every failure as "no module", which turned a syntax error inside `sched.lua` into a misleading message. Checking `package.searchpath` first and then calling `require` unprotected reports real errors as themselves.

**Cyclic requires** need care. If `a` requires `b` and `b` requires `a`, the result depends on the version:

```lua
local b = require("b")          -- a needs b...
return { name = "a", partner = b }
```

```lua
local a = require("a")          -- ...and b needs a
return { name = "b", partner = a }
```

```lua
-- cycle.lua: what happens when two modules require each other.
package.path = "./cyc/?.lua;" .. package.path
local ok, err = pcall(require, "a")
print(ok, (tostring(err):gsub("%s*\n%s*", " ")))
```

Output (Lua 5.4):

```text
false	error loading module 'b' from file './cyc/b.lua': C stack overflow
```

Output (Lua 5.1):

```text
false	./cyc/b.lua:1: loop or previous error loading module 'a'
```

Lua 5.1 and LuaJIT detect the loop. Lua 5.4 and 5.5 do not: `b` starts loading `a` again, which loads `b` again, until the C stack overflows. Break cycles by moving the shared part into a third module, or by requiring lazily inside the function that needs the other module.

### 16.2 Stray globals

Every assignment to an undeclared name creates a global, and every misspelt read silently returns `nil`. In a large program that is the most common class of bug. There are three defences, and serious projects use at least two.

**At run time, on any version**, a metatable on `_G` can reject undeclared globals. This version allows globals to be declared only in the main chunk:

```lua
-- strict.lua: catch undeclared globals at run time, on any Lua version.
-- Globals must be declared (assigned) in the main chunk; anywhere else,
-- reading or writing an undeclared global is an error.
local declared = {}
setmetatable(_G, {
  __newindex = function(t, k, v)
    if not declared[k] then
      local w = debug.getinfo(2, "S").what
      if w ~= "main" and w ~= "C" then
        error(("assignment to undeclared global '%s'"):format(k), 2)
      end
      declared[k] = true
    end
    rawset(t, k, v)
  end,
  __index = function(_, k)
    if not declared[k] then error(("undeclared global '%s'"):format(k), 2) end
  end,
})

config = { volume = 0.8 }                -- main chunk: declares the global
local function damage(target, amount)
  local armour = target.armour or 0
  return amount - armor                  -- typo: reads an undeclared global
end
local function heal() total_healed = 1 end  -- writes an undeclared global

print(pcall(damage, { armour = 2 }, 10))
print(pcall(heal))
print(config.volume)
```

Output:

```text
false	strict.lua:24: undeclared global 'armor'
false	strict.lua:26: assignment to undeclared global 'total_healed'
0.8
```

It finds the misspelt `armor` and the accidental `total_healed` at the moment they are used, with their lines. Its weakness is that it only finds what the tests execute.

**At compile time, on Lua 5.5**, global declarations do the job without any run-time cost. A chunk that starts with `global<const> *` can read any global but assign none it has not declared; a chunk that declares a list of names (`global print, string`) can use only those:

```lua
-- globals55.lua: Lua 5.5 global declarations catch stray globals at
-- compile time. Each snippet is compiled with load, without running it.
local snippets = {
  { "read-only by default", "global<const> *\nlocal M = {}\ntotal = 0\nreturn M" },
  { "declare what you use", "global none\nlocal x = print\nreturn x" },
  { "explicit list",        "global print, string\nprint(string.rep('-', 3))" },
  { "typo in a name",       "global print\nlocal armour = 2\nprint(armor)" },
}
for _, s in ipairs(snippets) do
  local f, err = load(s[2], "=" .. s[1])
  print(("%-22s %s"):format(s[1], f and "compiles" or err))
end
```

Output:

```text
read-only by default   read-only by default:3: attempt to assign to const variable 'total'
declare what you use   declare what you use:2: variable 'print' not declared
explicit list          compiles
typo in a name         typo in a name:3: variable 'armor' not declared
```

On Lua 5.4 every one of these snippets is a syntax error. The 5.5 manual lists `global` as a reserved word, but the standard build keeps old code that uses `global` as an ordinary name working (Chapter 17 explains how). For new 5.5 code, starting each module with `global<const> *` or an explicit list is the cheapest protection available.

**Statically, on every version**, luacheck reads source code without running it.

### 16.3 Static analysis with luacheck

Here is a module with typical mistakes:

```lua
-- buggy.lua: a module with the mistakes luacheck exists to find.
local M = {}

local function damage(target, amount)
  local armor = target.armour or 0       -- note the spelling below
  local dealt = amount - armour          -- 'armour' is an undefined global
  target.hp = target.hp - dealt
end

function M.heal(target, amount)
  local amount = amount or 10            -- shadows the argument
  total_healed = (total_healed or 0) + amount   -- accidental global
  target.hp = target.hp + amount
end

function M.update(entities, dt)
  for i, e in ipairs(entities) do        -- i is never used
    M.heal(e)
  end
end

return M
```

```text
$ luacheck --no-color --std lua54 buggy.lua || echo "exit status $?"
Checking buggy.lua                                8 warnings

    buggy.lua:4:16: unused function 'damage'
    buggy.lua:5:9: unused variable 'armor'
    buggy.lua:6:26: accessing undefined variable 'armour'
    buggy.lua:11:9: variable 'amount' was previously defined as an argument on line 10
    buggy.lua:12:3: setting non-standard global variable 'total_healed'
    buggy.lua:12:19: accessing undefined variable 'total_healed'
    buggy.lua:16:29: unused argument 'dt'
    buggy.lua:17:7: unused loop variable 'i'

Total: 8 warnings / 0 errors in 1 file
exit status 1
```

Every warning is a real or likely bug: the misspelt `armour` (an undefined global) and the unused `armor` beside it, the shadowed argument, the accidental global, unused variables and arguments that hint at unfinished code. luacheck also checks line length, unreachable code and unused values. A project keeps its settings in `.luacheckrc`:

```lua
-- .luacheckrc: project settings for luacheck.
std = "lua54"
files["spec/"] = { std = "+busted" }    -- describe, it, assert... in tests
exclude_files = { "rocks/", "demo/" }
max_line_length = 110
self = false                            -- methods need not use their implicit self
```

Run it in continuous integration and before every commit, and keep the warning count at zero, so that a new warning is noticed. Silence a warning on purpose, with an inline `-- luacheck: ignore` comment, never by tolerating a growing list.

For static *types*, the Lua Language Server reads annotations in comments (`---@param target Entity`) and reports type errors in editors and on the command line; projects that want stronger guarantees also consider typed dialects that compile to Lua. Both are beyond this book; luacheck plus tests catches most bugs at much lower cost.

### 16.4 Tests with busted

busted is the most widely used Lua test framework. Tests live in `spec/` files as nested `describe` and `it` blocks, with `assert` extended by matchers such as `same` (deep equality), `near` and `is_nil`. Here are Lantern's tests for the scheduler from Chapter 14:

```lua
-- spec/sched_spec.lua: tests for lantern.sched, run with busted.
describe("lantern.sched", function()
  local sched

  before_each(function()
    package.loaded["lantern.sched"] = nil       -- the module keeps state:
    sched = require("lantern.sched")            -- give every test a fresh copy
  end)

  it("wakes a task after its wait", function()
    local woke_at
    sched.spawn("t", function() sched.wait(1); woke_at = sched.time() end)
    for _ = 1, 9 do sched.update(0.1) end
    assert.is_nil(woke_at)
    sched.update(0.1)
    assert.near(1.0, woke_at, 1e-9)
  end)

  it("wakes tasks in order of their wake time", function()
    local order = {}
    for _, d in ipairs({ 3, 1, 2, 5, 4 }) do
      sched.spawn("t" .. d, function() sched.wait(d); order[#order + 1] = d end)
    end
    for _ = 1, 6 do sched.update(1) end
    assert.same({ 1, 2, 3, 4, 5 }, order)
  end)

  it("passes signal arguments to every waiter", function()
    local got = {}
    for i = 1, 2 do
      sched.spawn("w" .. i, function() got[i] = { sched.wait_signal("go") } end)
    end
    assert.equal(2, sched.signal("go", "now", 42))
    assert.same({ { "now", 42 }, { "now", 42 } }, got)
  end)

  it("reports a failing task by name and keeps running others", function()
    local failures, ran = {}, false
    sched.set_error_handler(function(name) failures[#failures + 1] = name end)
    sched.spawn("bad", function() error("boom") end)
    sched.spawn("good", function() sched.wait(0.5); ran = true end)
    sched.update(1)
    assert.same({ "bad" }, failures)
    assert.is_true(ran)
  end)
end)
```

A `.busted` file in the project root tells busted where the code and the specs are, so that a plain `busted` works:

```lua
-- .busted: project settings, so a plain `busted` finds the code and specs.
return {
  default = {
    lpath = "./?.lua;./?/init.lua",
    ROOT = { "spec" },
  },
}
```

```text
$ cd proj && busted --lua=lua5.4 -o TAP
ok 1 - lantern.class copies methods and metamethods down
ok 2 - lantern.class calls init with the constructor's arguments
ok 3 - lantern.class does not see members added to the parent later
ok 4 - lantern.sched wakes a task after its wait
ok 5 - lantern.sched wakes tasks in order of their wake time
ok 6 - lantern.sched passes signal arguments to every waiter
ok 7 - lantern.sched reports a failing task by name and keeps running others
1..7
```

The `--lua` option chooses the interpreter (busted itself runs on any supported version), and TAP output is a plain, machine-readable format that CI systems understand. A failing test reports the file, line and message:

```text
$ cd proj && busted --lua=lua5.4 -o TAP demo || echo "exit status $?"
not ok 1 - a mistaken expectation expects inherited members to update
# demo/broken_spec.lua @ 4
# Failure message: demo/broken_spec.lua:8: attempt to call a nil value (method 'late')
1..1
exit status 1
```

What makes Lua code testable:

- **Avoid module-level state, or make it resettable.** The scheduler keeps its clock and queues at module level, so each test reloads it (`package.loaded["lantern.sched"] = nil` in `before_each`). A constructor (`sched.new()`) returning an independent scheduler would be cleaner, and is an exercise.
- **Inject dependencies** (the clock, the file system, the random number generator) instead of calling `os.time` or `io.open` directly, so tests can supply fakes. busted also has `spy` and `stub` for replacing functions temporarily.
- **Test behaviour, not implementation**: the tests above check what tasks observe (wake order, signal values), not the heap's layout, so the heap can be rewritten without touching them.
- **Test the error paths.** The last scheduler test checks that a failing task is reported and that others keep running, the property that matters most in production.

For coverage, the LuaCov module records which lines the tests executed (`busted --coverage`, then `luacov` for a report).

### 16.5 Packaging with LuaRocks

LuaRocks installs Lua modules and their dependencies, and builds C modules. A package is described by a **rockspec**:

```lua
-- lantern-0.3.0-1.rockspec: how LuaRocks builds and installs the package.
rockspec_format = "3.0"
package = "lantern"
version = "0.3.0-1"
source = {
  url = "git+https://example.com/lantern.git",   -- where a published rock comes from
  tag = "v0.3.0",
}
description = {
  summary = "A small game-scripting runtime: scheduler, classes and more.",
  license = "MIT",
}
dependencies = {
  "lua >= 5.4",
}
build = {
  type = "builtin",                              -- pure Lua: no compiler needed
  modules = {
    ["lantern"] = "lantern/init.lua",
    ["lantern.sched"] = "lantern/sched.lua",
    ["lantern.class"] = "lantern/class.lua",
  },
}
test = {
  type = "busted",
}
```

```text
$ cd proj && rm -rf rocks && luarocks --lua-version=5.4 lint lantern-0.3.0-1.rockspec && luarocks --lua-version=5.4 --tree=./rocks make lantern-0.3.0-1.rockspec 2>&1 && find rocks/share -name "*.lua" | sort

lantern 0.3.0-1 depends on lua >= 5.4 (5.4-1 provided by VM)
No existing manifest. Attempting to rebuild...
lantern 0.3.0-1 is now installed in /root/build/ch16/proj/rocks (license: MIT)

rocks/share/lua/5.4/lantern/class.lua
rocks/share/lua/5.4/lantern/init.lua
rocks/share/lua/5.4/lantern/sched.lua
```

`lint` checks the rockspec; `make` builds the package from the current directory and installs it into a **project-local tree** (`--tree=./rocks`), which keeps each project's dependencies separate from the system and from each other. The `builtin` build type copies Lua modules (and compiles C modules listed with their sources) without any external build system. `dependencies` names other rocks with version constraints; `test` lets `luarocks test` run the busted suite. Publishing to the public rocks server needs an account and `luarocks upload`; private projects often keep a rockspec only for local installs.

A typical project layout, which Lantern now has:

```text
lantern/            modules: init.lua, sched.lua, class.lua, ...
spec/               busted tests, one *_spec.lua per module
.busted             test settings
.luacheckrc         static-analysis settings
lantern-0.3.0-1.rockspec
```

### 16.6 Conventions that keep a large codebase healthy

- **One module per file, no globals**, enforced by luacheck and, on 5.5, by global declarations.
- **Explicit public interfaces.** Return a table of public functions; keep helpers `local`. Document every public function's arguments, results and errors (which protocol, Section 15.3).
- **Semantic versioning** in `_VERSION` and the rockspec, and deprecation with warnings for a release before removal (Section 15.6).
- **Data separate from code.** Configuration and content in data files or DSLs (Chapter 13), validated at load time.
- **CI that runs luacheck and the tests on every Lua version you support** (Chapter 17), so that a 5.4-only construct cannot slip into code that must also run on LuaJIT.

### 16.7 Common mistakes

- **Modules that set globals**, or depend on globals set by other modules.
- **Swallowing errors in lazy loaders** with `pcall(require, ...)`.
- **Cyclic requires**, which overflow the stack on 5.4 and 5.5.
- **Module-level state that tests cannot reset.**
- **A growing list of tolerated luacheck warnings.**
- **Installing dependencies system-wide** instead of into a project tree.
- **Testing only the happy path.**

### 16.8 Summary

Modules return tables and create no globals; packages use `init.lua`, learn their own names from `...`, and should load lazily without hiding errors. `require` caches in `package.loaded`, and cyclic requires overflow the stack on 5.4 and 5.5. Stray globals are caught at run time by a strict `_G` metatable, at compile time by Lua 5.5's global declarations, and statically by luacheck, which belongs in CI with zero warnings. busted organises tests in `describe` and `it` blocks with rich assertions; testable code avoids module-level state and injects its dependencies. LuaRocks builds and installs packages from a rockspec into project-local trees.

### Exercises

1. Turn `lantern.sched` into a constructor, `sched.new()`, that returns an independent scheduler, and simplify the tests so that they no longer reload the module.
2. Add a test that the scheduler skips a task cancelled while asleep (after Exercise 1 of Chapter 14), and a test that a task waiting for a signal is not resumed twice when the signal is raised from inside its own handler.
3. Make `strict.lua` allow globals declared in any file's main chunk, not only the program's, by checking `what == "main"` and recording the chunk name, and report the file that first declared each global.
4. Add a `lantern.config` module that loads a configuration DSL file (Chapter 13) and test it with a fake file system injected through a `read_file` argument.
5. Write a rockspec for a C module (the `geom.c` library from Chapter 8 or the entity binding from Chapter 9) using the `builtin` build type, and install it into a project tree.

## Chapter 17: Versions and Portability

There is no single Lua. Lua 5.1 and LuaJIT 2.1 still run a large share of deployed code (game engines, network servers, editor plugins); Lua 5.4 is what most embedders ship today; Lua 5.5 is the current release; and dialects such as Roblox's Luau descend from 5.1 with their own extensions. Code written for one often fails on another in small ways. This chapter is a tested field guide to the differences that matter, with a compatibility module that hides most of them and the portable collector wrapper promised in Chapter 5.

### 17.1 What each implementation has

Rather than trusting version strings, test for features. This script compiles small snippets and checks for library functions; a shell script runs it on all four implementations installed on the test machine (`lua5.5` is the Lua 5.5 interpreter there) and lines up the answers:

```lua
-- features.lua: detect language features at run time, so code (and people)
-- can tell which Lua they are on. Syntax is tested by compiling snippets.
local loadstring = loadstring or load
local function compiles(src) return loadstring(src) ~= nil end
local function yes(b) return b and "yes" or "no" end

local rows = {
  { "version",               _VERSION:match("%d+%.%d+") .. (jit and " (JIT)" or "") },
  { "integer subtype",       yes(math.type ~= nil) },
  { "operators // & | ~",    yes(compiles("return 7 // 2, 5 & 3, 5 | 3, 5 ~ 3")) },
  { "goto",                  yes(compiles("goto done ::done::")) },
  { "_ENV",                  yes(compiles("local _ENV = {} return x") and setfenv == nil) },
  { "setfenv",               yes(setfenv ~= nil) },
  { "table.unpack",          yes(table.unpack ~= nil) },
  { "table.pack",            yes(table.pack ~= nil) },
  { "utf8 library",          yes(utf8 ~= nil) },
  { "string.pack",           yes(string.pack ~= nil) },
  { "bit library (LuaJIT)",  yes(bit ~= nil) },
  { "__gc on tables",        (function()
      local ran = false
      setmetatable({}, { __gc = function() ran = true end })
      collectgarbage(); collectgarbage()
      return yes(ran) end)() },
  { "<const> and <close>",   yes(compiles("local x <const> = 1")) },
  { "coroutine.close",       yes(coroutine.close ~= nil) },
  { "warn",                  yes(warn ~= nil) },
  { "assign to loop var",    yes(compiles("for i = 1, 2 do i = 0 end")) },
  { "'global' as a name",    yes(compiles("local global = 1")) },
  { "global declarations",   yes(compiles("global x")) },
  { "table.create",          yes(table.create ~= nil) },
}
for _, r in ipairs(rows) do print(r[2]) end
```

```text
$ sh compare.sh
                       5.1        LuaJIT     5.4        5.5       
version                5.1        5.1 (JIT)  5.4        5.5       
integer subtype        no         no         yes        yes       
operators // & | ~     no         no         yes        yes       
goto                   no         yes        yes        yes       
_ENV                   no         no         yes        yes       
setfenv                yes        yes        no         no        
table.unpack           no         no         yes        yes       
table.pack             no         no         yes        yes       
utf8 library           no         no         yes        yes       
string.pack            no         no         yes        yes       
bit library (LuaJIT)   no         yes        no         no        
__gc on tables         no         no         yes        yes       
<const> and <close>    no         no         yes        yes       
coroutine.close        no         no         yes        yes       
warn                   no         no         yes        yes       
assign to loop var     yes        yes        yes        no        
'global' as a name     yes        yes        yes        yes       
global declarations    no         no         no         yes       
table.create           no         no         no         yes       
```

The main boundaries:

- **5.1 to 5.2: environments.** `setfenv` and `getfenv` were replaced by `_ENV` (Section 3.4), `loadstring` by `load` with an environment argument, and `unpack` moved to `table.unpack`. `goto`, `__gc` on tables and `__pairs` arrived. LuaJIT adopted `goto` and the extended `load`, but kept 5.1's environments.
- **5.2 to 5.3: integers.** Numbers gained an integer subtype, bitwise operators, `//`, `utf8` and `string.pack`. LuaJIT has none of these, but offers the `bit` library and 64-bit integer cdata through the FFI (Section 8.7).
- **5.3 to 5.4: resources.** `<const>`, `<close>`, `coroutine.close`, `warn`, generational collection and the new `__gc`-to-warning behaviour.
- **5.4 to 5.5: declarations.** Global declarations (Section 16.2), read-only `for` loop variables, `table.create` (Section 2.5), named varargs (Section 3.6), the collector's `param` interface (Section 5.3), and changes in the C API (Section 9.8).

### 17.2 Numbers

The integer subtype is the change most likely to alter results silently when code moves between 5.1-family and 5.3+ implementations:

```lua
-- integers.lua: number differences that bite when code moves between
-- Lua 5.1/LuaJIT (every number is a double) and 5.3+ (integers and floats).
local idiv = (loadstring or load)("return 7 // 2")   -- // is a syntax error before 5.3
print("4 / 2, 7 // 2   ", 4 / 2, idiv and idiv() or "(no // operator)")
print("9007199254740993", 9007199254740993)           -- 2^53 + 1 as a literal
print("0.1 + 0.2       ", 0.1 + 0.2)
print("100 / 3         ", 100 / 3)
print("%d with 3.0     ", pcall(string.format, "%d", 3.0))
print("%d with 3.5     ", (select(2, pcall(string.format, "%d", 3.5)):gsub("^.-%((.-)%)$", "%1")))
print("t[1] vs t[1.0]  ", (function() local t = { [1] = "a" }; return t[1.0] end)())
if math.type then
  print("math.type       ", math.type(1), math.type(1.0), math.type("1"))
  print("maxinteger + 1  ", math.maxinteger + 1 == math.mininteger and "wraps to mininteger")
end
```

Output (Lua 5.4):

```text
4 / 2, 7 // 2   	2.0	3
9007199254740993	9007199254740993
0.1 + 0.2       	0.3
100 / 3         	33.333333333333
%d with 3.0     	true	3
%d with 3.5     	number has no integer representation
t[1] vs t[1.0]  	a
math.type       	integer	float	nil
maxinteger + 1  	wraps to mininteger
```

Output (LuaJIT 2.1):

```text
4 / 2, 7 // 2   	2	(no // operator)
9007199254740993	9.007199254741e+15
0.1 + 0.2       	0.3
100 / 3         	33.333333333333
%d with 3.0     	true	3
%d with 3.5     	3
t[1] vs t[1.0]  	a
```

Output (Lua 5.5):

```text
4 / 2, 7 // 2   	2.0	3
9007199254740993	9007199254740993
0.1 + 0.2       	0.30000000000000004
100 / 3         	33.333333333333336
%d with 3.0     	true	3
%d with 3.5     	number has no integer representation
t[1] vs t[1.0]  	a
math.type       	integer	float	nil
maxinteger + 1  	wraps to mininteger
```

Read the three outputs side by side:

- **Division always produces a float** in 5.3+: `4 / 2` is `2.0`. Code that prints or concatenates the result shows a different string, and code that uses it as a table key still works (`t[2.0]` and `t[2]` are the same key, because floats with integral values are normalised; the `t[1.0]` line shows it).
- **Integer literals beyond 2^53 are exact** in 5.3+ and rounded on LuaJIT, where every number is a double.
- **`string.format("%d", x)` requires an integral value** in 5.3+; LuaJIT truncates `3.5` silently.
- **Integers wrap around** at `math.maxinteger` in 5.3+, as in C; doubles lose precision instead.
- **Lua 5.5 prints floats so that they read back exactly.** It formats with 15 significant digits and, if that does not round-trip, with 17: `0.1 + 0.2` prints as `0.30000000000000004` where 5.4 printed `0.3`. Code that compares `tostring` output with expected strings (tests, save files, logs parsed by tools) can break on upgrade, and gains correctness: a 5.5 float written with `tostring` and read back with `tonumber` is the same number.

### 17.3 Syntax changes in 5.5

Two changes in Lua 5.5 can stop old code from compiling:

- **`for` loop control variables are read-only.** `for i = 1, n do i = i + 1 end` is now a compile-time error ("attempt to assign to const variable 'i'"). The manual's advice is to declare a local with the same name inside the loop body. Chapter 13's dialogue parser hit exactly this when its loop variable was trimmed in place.
- **`global` is a reserved word.** The manual lists it with the other keywords, but the standard `luaconf.h` defines `LUA_COMPAT_GLOBAL`, which keeps `global` usable as an ordinary name wherever it cannot start a declaration. That is why the table above shows `local global = 1` compiling on 5.5. Do not rely on it: a build without the compatibility option rejects such code, so rename variables called `global` when you port to 5.5.

Smaller changes: an error with `nil` as its object now reports a string message (Section 15.1), and a chain of `__call` metamethods may be at most 15 objects long.

### 17.4 A compatibility module

Most differences in the standard library can be hidden behind a small module. Test features, not `_VERSION`, except where a version string is the only way to know (the collector's API):

```lua
-- compat.lua: one interface over Lua 5.1, LuaJIT 2.1, 5.4 and 5.5.
-- Test for features, not for version strings, wherever possible.
local compat = {}

compat.unpack = table.unpack or unpack
compat.pack = table.pack or function(...) return { n = select("#", ...), ... } end

-- load(source, name, env), always text-only. Lua 5.1's load takes only a
-- function, so fall back to loadstring + setfenv and reject bytecode by hand.
local native_load_ok = pcall(load, "return 1", "=probe", "t", {})
function compat.load(source, name, env)
  if native_load_ok then return load(source, name, "t", env) end
  if source:byte(1) == 27 then return nil, "attempt to load a binary chunk" end
  local f, err = loadstring(source, name)
  if f and env then setfenv(f, env) end
  return f, err
end

-- Bitwise AND/OR/XOR: native operators (5.3+), LuaJIT's bit, or bit32 (5.2).
local native = (loadstring or load)("return function(a, b) return a & b end, " ..
  "function(a, b) return a | b end, function(a, b) return a ~ b end")
if native then
  compat.band, compat.bor, compat.bxor = native()
elseif bit or bit32 then
  local b = bit or bit32
  compat.band, compat.bor, compat.bxor = b.band, b.bor, b.bxor
else                                       -- plain Lua 5.1: 32-bit arithmetic
  local function bitop(a, b, keep)         -- keep(x, y) decides each result bit
    local r, p = 0, 1
    for _ = 1, 32 do
      local x, y = a % 2, b % 2
      if keep(x, y) then r = r + p end
      a, b, p = (a - x) / 2, (b - y) / 2, p * 2
    end
    return r
  end
  compat.band = function(a, b) return bitop(a, b, function(x, y) return x + y == 2 end) end
  compat.bor  = function(a, b) return bitop(a, b, function(x, y) return x + y >= 1 end) end
  compat.bxor = function(a, b) return bitop(a, b, function(x, y) return x + y == 1 end) end
end

-- The collector's pause and step multiplier, read and set portably.
-- Returns the previous value when the version can report it, else nil.
function compat.gc_param(name, value)
  assert(name == "pause" or name == "stepmul", "only pause and stepmul are portable")
  if pcall(collectgarbage, "param", name) then           -- 5.5
    return collectgarbage("param", name, value)
  elseif _VERSION == "Lua 5.4" then                      -- 5.4: set only; 0 keeps a value
    if value then
      if name == "pause" then collectgarbage("incremental", value, 0, 0)
      else collectgarbage("incremental", 0, value, 0) end
    end
    return nil
  else                                                    -- 5.1 and LuaJIT
    if value == nil then                                  -- read by setting and restoring
      local old = collectgarbage("set" .. name, 100)
      collectgarbage("set" .. name, old)
      return old
    end
    return collectgarbage("set" .. name, value)
  end
end

return compat
```

```lua
-- use_compat.lua: the same code on every version.
package.path = "./?.lua;" .. package.path
local compat = require("compat")
local f = assert(compat.load("return a + b", "=sum", { a = 2, b = 3 }))
print("load with env:", f())
print("binary chunk: ", compat.load(string.dump(function() end), "=bin", {}))
print("unpack, pack: ", select("#", compat.unpack({ 1, 2, 3 })), compat.pack(nil, nil).n)
print("band/bor/bxor:", compat.band(12, 10), compat.bor(12, 10), compat.bxor(12, 10))
print("pause before: ", compat.gc_param("pause"))
compat.gc_param("pause", 150)
print("pause after:  ", compat.gc_param("pause"))
```

Output (Lua 5.1):

```text
load with env:	5
binary chunk: 	nil	attempt to load a binary chunk
unpack, pack: 	3	2
band/bor/bxor:	8	14	6
pause before: 	200
pause after:  	150
```

Output (LuaJIT 2.1):

```text
load with env:	5
binary chunk: 	nil	attempt to load chunk with wrong mode
unpack, pack: 	3	2
band/bor/bxor:	8	14	6
pause before: 	200
pause after:  	150
```

Output (Lua 5.4):

```text
load with env:	5
binary chunk: 	nil	attempt to load a binary chunk (mode is 't')
unpack, pack: 	3	2
band/bor/bxor:	8	14	6
pause before: 	nil
pause after:  	nil
```

Output (Lua 5.5):

```text
load with env:	5
binary chunk: 	nil	attempt to load a binary chunk (mode is 't')
unpack, pack: 	3	2
band/bor/bxor:	8	14	6
pause before: 	250
pause after:  	150
```

Notes on each part:

- **`compat.load`** is always text-only, as Chapter 11 recommends. On plain 5.1 it rejects chunks that start with the bytecode signature byte (27) by hand, since `loadstring` has no mode argument.
- **Bitwise operations** use native operators where the parser accepts them, LuaJIT's `bit` or 5.2's `bit32` library where present, and plain arithmetic on 5.1. The arithmetic version is slow; use it for configuration, not inner loops.
- **`compat.gc_param`** is the portable collector wrapper. Lua 5.5 reads and sets parameters with `collectgarbage("param", name, value)`; 5.1 and LuaJIT set them with `"setpause"` and `"setstepmul"`, which return the old value, so reading means setting and restoring; 5.4 can set them through `collectgarbage("incremental", pause, stepmul, stepsize)` (where 0 keeps a value unchanged) but cannot read them, so the wrapper returns `nil`. The *meaning* of the numbers also differs between versions (Section 5.3: step units changed, and 5.5 stores parameters in a compressed form, so a value may read back slightly different), so treat portable tuning as a starting point and measure on each version.

For larger projects, the `compat53` rock provides much of the 5.3 standard library on 5.1, 5.2 and LuaJIT, and LuaJIT itself can be built with `LUAJIT_ENABLE_LUA52COMPAT` to add several 5.2 features (`table.pack`, `__pairs` and others).

### 17.5 Porting checklists

**From 5.1 or LuaJIT to 5.4 or 5.5:**

1. Replace `setfenv`, `getfenv` and `module(...)` with `_ENV` and modules that return tables.
2. Replace `unpack` with `table.unpack` and `loadstring` with `load`; check calls to `math.pow`, `table.getn`, `string.gfind` and other functions removed long ago.
3. Audit arithmetic: `/` now returns floats, so look for division results used as strings, `%d` formats with non-integral values, and comparisons of `tostring` output.
4. Replace `bit.band(a, b)` and friends with operators (mind that operators work on 64-bit integers, while `bit` works on 32-bit values).
5. On 5.5, fix assignments to `for` loop variables and rename anything called `global`.
6. Rebuild every C module against the new headers; binaries are never compatible between Lua versions.

**From 5.4 or 5.5 to LuaJIT:**

1. Remove `<const>`, `<close>`, integer division and bitwise operators. `goto` works on LuaJIT, so loops that use it for `continue` need no change.
2. Replace integer-dependent code: LuaJIT numbers are doubles (use FFI `int64_t` cdata where exact 64-bit integers are needed).
3. Replace `__gc` on tables with FFI finalizers (`ffi.gc`) or userdata; remove `coroutine.close` and `warn`.
4. Remember that `table.insert`, `ipairs` and `#` ignore metamethods (`__len` on tables is not supported), so proxies behave differently (Section 12.3).

**Supporting several versions at once:**

1. Run the test suite on every supported implementation in CI (busted runs on all of them; Section 16.4).
2. Run luacheck with the strictest common standard (`--std lua51c` for code that must run on 5.1 and 5.3+, or a custom combination).
3. Put every version difference behind a module like `compat`, and keep the rest of the code version-free.

### 17.6 Choosing a version

| If you need | Choose |
|---|---|
| The fastest execution, and an FFI to C libraries | LuaJIT 2.1 |
| Compatibility with a 5.1 ecosystem (OpenResty, many editor plugins) | LuaJIT 2.1 |
| A conventional embedded interpreter today, with the widest current tooling | Lua 5.4 |
| The newest language features (global declarations, compact arrays, incremental major collections) | Lua 5.5 |
| Scripts for a specific platform | Whatever that platform embeds (Roblox: Luau, covered by the Roblox books in this library) |

When in doubt for a new embedding, start with the current release and keep the C boundary small, so that a move later costs little.

### 17.7 Common mistakes

- **Testing `_VERSION` strings** instead of the feature you need. LuaJIT reports 5.1 but has `goto` and the extended `load`.
- **Assuming `tostring` of floats is stable** across 5.4 and 5.5.
- **Mixing 32-bit `bit` semantics with 64-bit operators** when porting.
- **Reusing compiled C modules or bytecode** across versions.
- **Relying on `LUA_COMPAT_GLOBAL`** to keep `global` as a name on 5.5.
- **Portable GC tuning without measurement**: the same numbers mean different things.

### 17.8 Summary

The Lua family divides at four boundaries: environments (5.2), integers (5.3), resources (5.4) and declarations (5.5), with LuaJIT taking `goto` and the extended `load` from 5.2 and staying 5.1 otherwise. The integer subtype changes division results, large literals, `%d` formatting and overflow; Lua 5.5 also changes float printing so that values round-trip. Lua 5.5 makes loop variables read-only and reserves `global` (kept usable as a name by a default compatibility option). A small compatibility module hides library differences, including the collector's three different parameter interfaces, and a test suite run on every target keeps code portable.

### Exercises

1. Extend `features.lua` with rows for `math.ult`, `utf8.char`, `__close` on file handles, `string.format("%q", 1/3)` round-tripping, and `#` respecting `__len` on tables, and explain each result.
2. Add `compat.idiv(a, b)` and `compat.tointeger(x)` that behave like `//` and `math.tointeger` on every version, and test them with negative numbers and large values.
3. Port the scheduler from Chapter 14 to run on LuaJIT: replace the `<close>`-based cleanup and `coroutine.close`, and run its busted tests on both LuaJIT and Lua 5.5.
4. Write a script that scans Lua source files for the 5.5 porting hazards in Section 17.3 (assignments to loop variables, names called `global`) using `load` to find compile errors, and reports file and line.
5. Measure the effect of `compat.gc_param("pause", 150)` on peak memory for the workload from Chapter 5 on LuaJIT, 5.4 and 5.5, and explain the differences.

## Chapter 18: Capstone: Assembling Lantern

Each chapter since the sixth has built a piece of Lantern, the small game-scripting runtime that runs through this book. This chapter assembles them into one runtime: entity scripts run as coroutine tasks (Chapter 14) in restricted environments (Chapter 11), each script under a per-frame instruction budget, reloadable while the game runs without losing state (Chapter 10), driven by rules in the event language (Chapter 13), profiled per script from a designer's console (Chapter 6), and covered by a test suite (Chapter 16). Assembling the pieces exposes the problems that none of them shows alone, and those problems are the real lessons of the chapter.

### 18.1 What has to fit together

Three conflicts appear as soon as the pieces meet:

1. **One hook per coroutine.** The sandbox's budget (Chapter 11) and the sampling profiler (Chapter 6) both use `debug.sethook`, and a coroutine has exactly one hook. Installing the profiler's hook would silently remove the budget. The runtime therefore installs a single *meter* function on every script coroutine that does both jobs: it charges the running script's budget and, while a profile is being taken, records a sample.
2. **Tasks versus sandboxed chunks.** Chapter 11's `box.run` runs a chunk to completion in its own coroutine and treats a top-level yield as an error, while the scheduler's tasks yield all the time. The runtime creates task coroutines itself and attaches the meter to each, so every task is budgeted whether it is running, waiting for time or waiting for a signal.
3. **Reloading code that lives in coroutines.** Chapter 10 reloaded modules whose `update` function was called each frame. A task's code is suspended in the middle of a function, which cannot be swapped. The runtime keeps all entity state in the entity table passed to `start(self)`; a reload closes the script's old coroutines (running their `<close>` variables, Section 14.3) and starts new ones with the same tables, so the state survives and only the code changes.

### 18.2 The runtime

```lua
-- lantern/runtime.lua: the assembled runtime. Entity scripts run as
-- coroutine tasks in sandboxed environments, under a per-frame instruction
-- budget; they can be hot-reloaded, profiled per script, and driven by
-- rules written in the event DSL.
local R = {}
R.__index = R

local STEP = 1000                                  -- hook interval, in VM instructions
local STOP = setmetatable({}, { __tostring = function() return "budget exceeded" end })

local function copy(t) local c = {}; for k, v in pairs(t) do c[k] = v end; return c end

function R.new(opts)
  opts = opts or {}
  local self = setmetatable({
    budget = opts.budget or 200000,                -- instructions per script per frame
    read_file = opts.read_file,                    -- injected, so tests need no files
    log = opts.log or print,
    now = 0, frame = 0,
    scripts = {},       -- name -> { module, used, disabled, entities = {} }
    tasks = {},         -- coroutine -> { script, entity, wake, signal }
    signals = {},       -- signal name -> list of coroutines waiting
    profile = nil,      -- { frames_left, samples = { [key] = n }, total }
    rules = {},
  }, R)
  return self
end

-- One hook per coroutine, so a single function does both jobs: it charges
-- the running script's budget and, while profiling, takes a sample.
function R:_meter(script)
  return function()
    local s = self.scripts[script]
    s.used = s.used + STEP
    local p = self.profile
    if p then
      local info = debug.getinfo(2, "Sl")
      if info then
        local key = info.short_src .. ":" .. info.currentline
        p.samples[key] = (p.samples[key] or 0) + 1
        p.total = p.total + 1
      end
    end
    if s.used > self.budget then error(STOP, 0) end -- sticky: fires on every later check
  end
end

-- The API a script sees. Each script gets its own copy of the environment.
function R:_env(script)
  local rt = self
  local env = {
    assert = assert, error = error, ipairs = ipairs, pairs = pairs, next = next,
    select = select, tonumber = tonumber, tostring = tostring, type = type,
    math = copy(math), string = copy(string), table = copy(table),
  }
  env.pcall = function(f, ...)                      -- catching the stop must not help
    local r = table.pack(pcall(f, ...))
    if not r[1] and r[2] == STOP then error(STOP, 0) end
    return table.unpack(r, 1, r.n)
  end
  function env.say(...) rt.log(("[%s] %s"):format(script, table.concat({ ... }, " "))) end
  function env.wait(seconds)                        -- yield to the scheduler
    local t = rt.tasks[coroutine.running()]
    t.wake = rt.now + seconds - 1e-9
    return coroutine.yield()
  end
  function env.wait_signal(name)
    local list = rt.signals[name] or {}
    rt.signals[name] = list
    list[#list + 1] = coroutine.running()
    rt.tasks[coroutine.running()].wake = math.huge
    return coroutine.yield()
  end
  function env.signal(name, ...) rt:signal(name, ...) end
  return env
end

function R:_compile(name)
  local src = assert(self.read_file("scripts/" .. name .. ".lua"))
  local chunk, err = load(src, "@scripts/" .. name .. ".lua", "t", self:_env(name))
  if not chunk then return nil, err end
  local ok, mod = pcall(chunk)
  if not ok then return nil, tostring(mod) end
  if type(mod) ~= "table" or type(mod.start) ~= "function" then
    return nil, name .. ": a script must return a table with a start function"
  end
  return mod
end

function R:_start_task(name, entity)
  local co = coroutine.create(self.scripts[name].module.start)
  debug.sethook(co, self:_meter(name), "", STEP)
  self.tasks[co] = { script = name, entity = entity, wake = self.now }
  self:_resume(co, entity)
end

function R:_resume(co, ...)
  local t = self.tasks[co]
  local ok, err = coroutine.resume(co, ...)
  if not ok then
    if err == STOP then self:quarantine(t.script, "instruction budget exceeded")
    else                                          -- never tostring() a script's object (11.5)
      local msg = type(err) == "string" and err or ("a " .. type(err) .. " was raised")
      self.log(("error in %s: %s"):format(t.script, msg))
      self:_end_task(co)
    end
  elseif coroutine.status(co) == "dead" then
    self:_end_task(co)
  end
end

function R:_end_task(co)
  self.tasks[co] = nil
  coroutine.close(co)
end

function R:spawn(name, entity)
  local s = self.scripts[name]
  if not s then
    local mod, err = self:_compile(name)
    if not mod then self.log("cannot load " .. name .. ": " .. err); return end
    s = { module = mod, used = 0, entities = {} }
    self.scripts[name] = s
  end
  entity = entity or {}
  s.entities[#s.entities + 1] = entity
  self:_start_task(name, entity)
  return entity
end

-- Hot reload: compile first; on success restart the script's tasks with the
-- same entity tables, so state kept in 'self' survives the reload.
function R:reload(name)
  local s = self.scripts[name]
  local mod, err = self:_compile(name)
  if not mod then return self.log("reload of " .. name .. " rejected: " .. err) end
  for co, t in pairs(self.tasks) do
    if t.script == name then self:_end_task(co) end
  end
  s.module, s.disabled, s.used = mod, false, 0
  for _, e in ipairs(s.entities) do self:_start_task(name, e) end
  self.log("reloaded " .. name)
end

function R:quarantine(name, why)
  self.scripts[name].disabled = true
  for co, t in pairs(self.tasks) do
    if t.script == name then self:_end_task(co) end
  end
  self.log(("script %s disabled: %s"):format(name, why))
end

function R:signal(name, ...)
  local list = self.signals[name]
  self.signals[name] = nil
  for _, co in ipairs(list or {}) do
    if self.tasks[co] then self:_resume(co, ...) end
  end
end

-- Rules in the Chapter 13 DSL: when "event" "place" { commands }.
function R:load_rules(src)
  local rules = self.rules
  local function command(kind) return function(arg) return { kind, arg } end end
  local dsl = { say = command("say"), signal = command("signal"), spawn = command("spawn") }
  function dsl.when(event) return function(place) return function(cmds)
    rules[#rules + 1] = { event = event, place = place, commands = cmds }
  end end end
  assert(load(src, "=rules", "t", dsl))()
end

function R:fire(event, place)
  for _, r in ipairs(self.rules) do
    if r.event == event and r.place == place then
      for _, c in ipairs(r.commands) do
        if c[1] == "say" then self.log("[rules] " .. c[2])
        elseif c[1] == "signal" then self:signal(c[2])
        elseif c[1] == "spawn" then self:spawn(c[2]) end
      end
    end
  end
end

function R:update(dt)
  self.now, self.frame = self.now + dt, self.frame + 1
  for _, s in pairs(self.scripts) do s.used = 0 end -- a fresh budget every frame
  local due = {}
  for co, t in pairs(self.tasks) do
    if t.wake <= self.now then due[#due + 1] = co end
  end
  table.sort(due, function(a, b) return self.tasks[a].wake < self.tasks[b].wake end)
  for _, co in ipairs(due) do
    if self.tasks[co] and not self.scripts[self.tasks[co].script].disabled then self:_resume(co) end
  end
  local p = self.profile
  if p then
    p.frames_left = p.frames_left - 1
    if p.frames_left == 0 then self.profile = nil; self:_report(p) end
  end
end

function R:_report(p)
  local rows = {}
  for k, n in pairs(p.samples) do rows[#rows + 1] = { k, n } end
  table.sort(rows, function(a, b) return a[2] > b[2] or (a[2] == b[2] and a[1] < b[1]) end)
  self.log(("profile: %d samples"):format(p.total))
  for i = 1, math.min(3, #rows) do
    self.log(("  %3.0f%%  %s"):format(rows[i][2] / p.total * 100, rows[i][1]))
  end
end

-- The designer's console.
function R:command(line)
  local cmd, arg = line:match("^(%S+)%s*(.*)$")
  if cmd == "profile" then
    self.profile = { frames_left = tonumber(arg) or 60, samples = {}, total = 0 }
    self.log("profiling the next " .. self.profile.frames_left .. " frames")
  elseif cmd == "reload" then self:reload(arg)
  elseif cmd == "stats" then
    local names = {}
    for n, s in pairs(self.scripts) do
      names[#names + 1] = ("%s(%d%s)"):format(n, #s.entities, s.disabled and ", disabled" or "")
    end
    table.sort(names)
    local n = 0
    for _ in pairs(self.tasks) do n = n + 1 end
    self.log(("frame %d: %d tasks; scripts: %s"):format(self.frame, n, table.concat(names, " ")))
  else self.log("unknown command: " .. line) end
end

return R
```

How the pieces map to earlier chapters:

- **`_meter`** is the combined hook: budget accounting in instructions, made sticky (once `used` exceeds the budget, every later check raises again), plus profile sampling attributed to the script's chunk name (`scripts/bat.lua:2`), which is how a designer learns *which script* is slow (Chapter 6's promise of per-script attribution).
- **`_env`** builds each script's environment from a whitelist with copied library tables, a `pcall` that re-raises the budget stop, and the scripting API (`say`, `wait`, `wait_signal`, `signal`). Scripts never see `debug`, `load`, `io`, `os`, `coroutine` or `setmetatable` (Section 11.2).
- **`_compile`** loads scripts as text with a chunk name of `@scripts/name.lua`, so errors and profiles name the file, and validates the module's shape (Section 10.3).
- **`_resume`** distinguishes the budget stop from ordinary errors, never calls `tostring` on a script's error object (Section 11.5), and closes finished or failed coroutines.
- **`reload`** compiles first and keeps the old code if compilation fails (Section 10.5), then restarts tasks with the existing entity tables.
- **`load_rules` and `fire`** are Chapter 13's rule language: rules build commands; `fire` interprets them, including `signal`, which wakes tasks waiting in `wait_signal`.
- **`command`** is the designer's console: `profile N` samples the next N frames, `reload name` hot-reloads a script, and `stats` lists tasks and scripts.

### 18.3 A session

The driver plays three parts: the game (100 frames at 10 frames per second), a designer typing console commands, and a designer editing scripts. Scripts live on an in-memory "disk", so that editing them is part of the program:

```lua
-- main.lua: run the assembled Lantern runtime for 100 frames, with a
-- designer editing scripts and typing console commands while it runs.
package.path = "./?.lua;" .. package.path
local Runtime = require("lantern.runtime")

local files = {}                                   -- an in-memory "disk"
files["scripts/guard.lua"] = [[
local M = {}
function M.start(self)
  self.rounds = self.rounds or 0                   -- state lives in self: survives reload
  while true do
    wait(1)
    self.rounds = self.rounds + 1
    if self.rounds % 3 == 0 then say("patrol round " .. self.rounds) end
  end
end
return M]]
files["scripts/door.lua"] = [[
local M = {}
function M.start(self)
  say("door is open")
  wait_signal("alarm")
  say("door slams shut")
end
return M]]
files["scripts/bat.lua"] = [[
local M = {}
local function flap(n) local x = 0; for i = 1, n do x = x + i % 7 end; return x end
function M.start(self)
  self.frames = 0
  while true do
    self.frames = self.frames + 1
    flap(20000)                                    -- the expensive part of every frame
    if self.frames == 50 then while true do end end  -- a bug: an endless loop
    wait(0)
  end
end
return M]]

local rt                                           -- declared first: log refers to it
rt = Runtime.new({
  budget = 200000,
  read_file = function(path) return files[path] end,
  log = function(msg) print(("%3d  %s"):format(rt and rt.frame or 0, msg)) end,
})
rt:load_rules([[when "enter" "cave" { say "Something stirs in the dark.", signal "alarm" }]])
rt:spawn("guard"); rt:spawn("door"); rt:spawn("bat")

for frame = 1, 100 do
  if frame == 10 then rt:command("profile 20") end
  if frame == 35 then rt:fire("enter", "cave") end
  if frame == 60 then                              -- a designer edits guard.lua...
    files["scripts/guard.lua"] = files["scripts/guard.lua"]:gsub('"patrol round "', '"(v2) round "')
      :gsub("wait%(1%)", "wait(1) end end")        -- ...with a typo first
    rt:command("reload guard")
    files["scripts/guard.lua"] = files["scripts/guard.lua"]:gsub(" end end", "")
    rt:command("reload guard")                     -- then fixes it
  end
  if frame == 99 then rt:command("stats") end
  rt:update(0.1)
end
```

```lua
-- main.lua: run the assembled Lantern runtime for 100 frames, with a
-- designer editing scripts and typing console commands while it runs.
package.path = "./?.lua;" .. package.path
local Runtime = require("lantern.runtime")

local files = {}                                   -- an in-memory "disk"
files["scripts/guard.lua"] = [[
local M = {}
function M.start(self)
  self.rounds = self.rounds or 0                   -- state lives in self: survives reload
  while true do
    wait(1)
    self.rounds = self.rounds + 1
    if self.rounds % 3 == 0 then say("patrol round " .. self.rounds) end
  end
end
return M]]
files["scripts/door.lua"] = [[
local M = {}
function M.start(self)
  say("door is open")
  wait_signal("alarm")
  say("door slams shut")
end
return M]]
files["scripts/bat.lua"] = [[
local M = {}
local function flap(n) local x = 0; for i = 1, n do x = x + i % 7 end; return x end
function M.start(self)
  self.frames = 0
  while true do
    self.frames = self.frames + 1
    flap(20000)                                    -- the expensive part of every frame
    if self.frames == 50 then while true do end end  -- a bug: an endless loop
    wait(0)
  end
end
return M]]

local rt                                           -- declared first: log refers to it
rt = Runtime.new({
  budget = 200000,
  read_file = function(path) return files[path] end,
  log = function(msg) print(("%3d  %s"):format(rt and rt.frame or 0, msg)) end,
})
rt:load_rules([[when "enter" "cave" { say "Something stirs in the dark.", signal "alarm" }]])
rt:spawn("guard"); rt:spawn("door"); rt:spawn("bat")

for frame = 1, 100 do
  if frame == 10 then rt:command("profile 20") end
  if frame == 35 then rt:fire("enter", "cave") end
  if frame == 60 then                              -- a designer edits guard.lua...
    files["scripts/guard.lua"] = files["scripts/guard.lua"]:gsub('"patrol round "', '"(v2) round "')
      :gsub("wait%(1%)", "wait(1) end end")        -- ...with a typo first
    rt:command("reload guard")
    files["scripts/guard.lua"] = files["scripts/guard.lua"]:gsub(" end end", "")
    rt:command("reload guard")                     -- then fixes it
  end
  if frame == 99 then rt:command("stats") end
  rt:update(0.1)
end
```

Output:

```text
  0  [door] door is open
  9  profiling the next 20 frames
 29  profile: 1240 samples
 29    100%  scripts/bat.lua:2
 30  [guard] patrol round 3
 34  [rules] Something stirs in the dark.
 34  [door] door slams shut
 49  script bat disabled: instruction budget exceeded
 59  reload of guard rejected: scripts/guard.lua:8: <eof> expected near 'end'
 59  reloaded guard
 69  [guard] (v2) round 6
 98  frame 98: 1 tasks; scripts: bat(1, disabled) door(1) guard(1)
 99  [guard] (v2) round 9
```

The number at the start of each line is the frame count when the line was logged. In order:

- **Frame 9 to 29:** `profile 20` samples twenty frames. Every sample lands in `scripts/bat.lua:2`, the `flap` function, so a designer knows at once which script, and which line, costs the frame time; the guard and the door are invisible because they spend nearly all their time waiting.
- **Frame 34:** the rule for entering the cave fires; it prints its line and raises `alarm`, which wakes the door's task from `wait_signal`.
- **Frame 49:** the bat's bug, an endless loop, exceeds the 200,000-instruction budget within the frame. The meter stops it and the runtime quarantines the script; the rest of the game is unaffected.
- **Frame 59:** the first edit of `guard.lua` has a syntax error; the reload is rejected and the old guard keeps patrolling. The fixed version reloads, and its next report says `(v2) round 6`: the round counter, kept in the entity table, carried on from 5 across the reload.
- **Frame 98:** `stats` shows the bat disabled and one task left, the guard's. The door's task ended when its `start` function returned after the alarm, and the bat's was closed when the script was quarantined.

### 18.4 The test suite

The runtime takes `read_file` and `log` as arguments, so its tests need neither files nor a host (Section 16.4). They cover the four properties that matter most in production: runaway scripts are stopped, `pcall` cannot defeat the stop, reloads keep state and reject broken code, and rules reach scripts:

```lua
-- spec/runtime_spec.lua: Lantern's runtime, tested without files or a host.
local Runtime = require("lantern.runtime")

local function make(files)
  local log = {}
  local rt = Runtime.new({
    budget = 50000,
    read_file = function(path) return files[path] end,
    log = function(msg) log[#log + 1] = msg end,
  })
  return rt, log
end

describe("lantern.runtime", function()
  it("quarantines a script that exceeds its frame budget", function()
    local rt, log = make({ ["scripts/spin.lua"] =
      "return { start = function() while true do end end }" })
    rt:spawn("spin")
    assert.is_true(rt.scripts.spin.disabled)
    assert.matches("disabled: instruction budget exceeded", log[#log])
  end)

  it("does not let pcall swallow the budget stop", function()
    local rt = make({ ["scripts/sly.lua"] = [[
      return { start = function()
        while true do pcall(function() while true do end end) end
      end }]] })
    rt:spawn("sly")
    assert.is_true(rt.scripts.sly.disabled)
  end)

  it("keeps entity state across a reload and rejects broken code", function()
    local files = { ["scripts/c.lua"] =
      "return { start = function(self) while true do self.n = (self.n or 0) + 1; wait(1) end end }" }
    local rt, log = make(files)
    local e = rt:spawn("c")
    for _ = 1, 3 do rt:update(1) end
    assert.equal(4, e.n)
    files["scripts/c.lua"] = "return {"                       -- broken
    rt:reload("c")
    assert.matches("rejected", log[#log])
    files["scripts/c.lua"] =
      "return { start = function(self) while true do self.n = self.n + 10; wait(1) end end }"
    rt:reload("c")
    assert.equal(14, e.n)                                       -- state kept, new code runs
  end)

  it("lets rules wake scripts waiting for a signal", function()
    local rt, log = make({ ["scripts/d.lua"] =
      "return { start = function() wait_signal('alarm'); say('shut') end }" })
    rt:load_rules([[when "enter" "cave" { signal "alarm" }]])
    rt:spawn("d")
    rt:fire("enter", "cave")
    assert.equal("[d] shut", log[#log])
  end)
end)
```

```text
$ busted --lua=lua5.4 -o TAP
ok 1 - lantern.runtime quarantines a script that exceeds its frame budget
ok 2 - lantern.runtime does not let pcall swallow the budget stop
ok 3 - lantern.runtime keeps entity state across a reload and rejects broken code
ok 4 - lantern.runtime lets rules wake scripts waiting for a signal
1..4
```

### 18.5 Connecting the C host

The runtime is pure Lua, so it slots into Chapter 10's host in place of `boot.lua`. The host keeps its jobs: it creates the state with the counting allocator (the memory limit that Lua code cannot enforce, Section 11.7), installs the warning function, loads `lantern.runtime` as text, and each frame calls `rt:update(dt)` through `call_boot`. File timestamps trigger `rt:reload(name)`, and console input from the game's debug overlay goes to `rt:command(line)`. On LuaJIT, the host would also call `jit.off` on script chunks, since compiled traces skip the meter (Section 11.6); the runtime itself uses `table.pack` and `coroutine.close`, which LuaJIT lacks, so a LuaJIT port also needs the compatibility changes of Section 17.5.

### 18.6 What a production version adds

Lantern is deliberately small. A production runtime built on the same structure would add:

- **The rest of Chapter 11's hardening:** the locked and guarded string metatable (scripts here can still call `("x"):rep(n)` through it), a size limit on strings, and the allocator limit from the host.
- **Per-script memory accounting**, by switching the allocator's owner around each resume, or by giving untrusted mods their own states (Section 11.7).
- **Persistence:** observing proxies (Section 12.3) on entity tables, so that a save writes only what changed, and a serializer generated from a schema (Section 12.4).
- **A binary heap for sleeping tasks** (Section 14.2) instead of scanning every task each frame; the scan is fine for hundreds of tasks and too slow for tens of thousands.
- **Collector tuning** for the frame budget (Section 5.7), measured with the profilers from Chapter 6.
- **Documentation for script authors**, generated from the API table, and a deprecation path for API changes (Section 15.6).

### 18.7 Summary

Assembling Lantern showed that the pieces of a scripting runtime interact in ways that unit-sized examples hide. A coroutine has one hook, so budgeting and profiling share a single meter. Sandboxed chunks and scheduled tasks need a runtime that creates and meters task coroutines itself. Hot reloading code that is suspended inside coroutines works when state lives in entity tables and reloads restart tasks. The result runs untrusted scripts under per-frame budgets, reloads them safely, profiles them per script, drives them with designer-written rules, and is covered by tests that need no host.

### Exercises

1. Replace the task scan in `update` with the binary heap from Chapter 14, and measure the frame time with 10,000 waiting tasks before and after.
2. Add `lock_strings` and the size-checked `string.rep` from Chapter 11 to the runtime, and add a test proving that `("x"):rep(2^28)` is refused.
3. Give each script a memory budget by wrapping the host's allocator so that it charges the script being resumed (the runtime can tell the host through a C function before and after each resume), and quarantine scripts that exceed it.
4. Add a `save` console command that serializes every entity table with a generated encoder (Section 12.4) and a `load` command that restores them and restarts the tasks.
5. Port the runtime to LuaJIT using the compatibility module from Chapter 17, turn off compilation for script chunks, and run the test suite on both LuaJIT and Lua 5.4.

## Appendix A: Solutions to the Exercises

Every solution that is code was run for this book on Lua 5.5 and 5.4 (and on LuaJIT or 5.1 where the exercise concerns them); outputs are shown as produced, and timings will differ on your machine. Where an exercise asks for a design rather than a program, or the program would need a C host beyond the chapter's own, the solution is given as an outline and labelled **Not run**.

### Chapter 1

```lua
-- Solutions to Chapter 1's exercises.
-- 1.1  variant(v)
local function variant(v)
  local t = type(v)
  if t == "number" then return math.type(v) end
  if t == "function" then
    return debug.getinfo(v, "S").what == "C" and "C function" or "Lua function"
  end
  if t == "string" then return #v <= 40 and "short string" or "long string" end
  return t
end
for _, v in ipairs({ 1, 1.0, print, variant, {}, "x", ("y"):rep(41), true,
                     coroutine.create(print) }) do
  io.write(variant(v), "  ")
end
print()

-- 1.2  how many entries?
local t = {}; t[1] = 1; t[1.0] = 2; t["1"] = 3; t[2^0] = 4
local n = 0; for _ in pairs(t) do n = n + 1 end
print("entries:", n, "t[1] =", t[1], "t['1'] =", t["1"])

-- 1.3  record or array for a 2D point?
local function cost(make, count)
  count = count or 10000
  local keep = {}
  collectgarbage(); collectgarbage("stop")
  local before = collectgarbage("count")
  for i = 1, count do keep[i] = make(i) end
  local after = collectgarbage("count")
  collectgarbage("restart")
  return (after - before) * 1024 / count
end
local base = cost(function() return true end)
print(("record {x=,y=}: %.0f bytes, array {a,b}: %.0f bytes"):format(
  cost(function() return { x = 1.5, y = 2.5 } end) - base,
  cost(function() return { 1.5, 2.5 } end) - base))

-- 1.4  creating short and long strings
local function time_strings(len)
  local pad = ("x"):rep(len - 8)
  local t0 = os.clock()
  for i = 1, 1e6 do local s = pad .. string.format("%08d", i) end
  return os.clock() - t0
end
local s8, s50 = time_strings(8), time_strings(50)
print(("8-byte strings: %.2f s, 50-byte strings: %.2f s, ratio %.1f"):format(s8, s50, s50 / s8))

-- 1.5  identity of short and long strings
local short_lit, long_lit = "hello", ("hello"):rep(10)
print("short same object:", ("%p"):format(short_lit) == ("%p"):format(string.format("%s", "hello")))
print("long same object: ", ("%p"):format(long_lit) == ("%p"):format(string.format("%s", ("hello"):rep(10))))
```

Output (Lua 5.5):

```text
integer  float  C function  Lua function  table  short string  long string  boolean  thread  
entries:	2	t[1] =	4	t['1'] =	3
record {x=,y=}: 96 bytes, array {a,b}: 70 bytes
8-byte strings: 0.14 s, 50-byte strings: 0.20 s, ratio 1.4
short same object:	true
long same object: 	false
```

Output (Lua 5.4):

```text
integer  float  C function  Lua function  table  short string  long string  boolean  thread  
entries:	2	t[1] =	4	t['1'] =	3
record {x=,y=}: 104 bytes, array {a,b}: 88 bytes
8-byte strings: 0.14 s, 50-byte strings: 0.16 s, ratio 1.2
short same object:	true
long same object: 	false
```

1. `variant` combines `type`, `math.type` (integer or float), `debug.getinfo(f, "S").what` (C or Lua function) and the 40-byte rule for short strings.
2. Two entries. `t[1] = 1` creates key 1; `t[1.0] = 2` uses the *same* key, because a float with an integral value is normalised to the integer key; `t["1"] = 3` adds a string key; `t[2^0] = 4` again writes key 1 (`2^0` is the float `1.0`). So `t[1]` is 4 and `t["1"]` is 3.
3. The array `{1.5, 2.5}` is smaller than the record on both versions (70 against 96 bytes on 5.5, 88 against 104 on 5.4), because it needs no hash nodes and no key strings. For a million points, parallel arrays of x and y beat both (Section 2.6); if each point must be a table, the array form saves about a quarter of the memory, at the price of `p[1]` instead of `p.x`.
4. Building 50-byte strings costs a little more than 8-byte ones here. Short strings (40 bytes or fewer) are hashed and looked up in the string table on creation, so equal ones become one object; long strings skip interning but copy and allocate more bytes. Most of the time in this loop is `string.format`, which is why the difference is small; the lesson is that interning is cheap, not free, and that long strings compared for equality cost a length check and a memory comparison.
5. `%p` prints the address of the string object: the two short strings are one object (interned), while the long ones are two.

### Chapter 2

```lua
-- Solutions to Chapter 2's exercises.
-- 2.1  the hash part growing one field at a time. Record into a preallocated
-- array first and format afterwards, so the measurement allocates nothing.
local names, counts = {}, {}
for i = 1, 40 do names[i] = "field" .. i; counts[i] = 0.0 end
collectgarbage(); collectgarbage("stop")
local t = {}
local start = collectgarbage("count")
for i = 1, 40 do t[names[i]] = i; counts[i] = collectgarbage("count") end
collectgarbage("restart")
local jumps, last = {}, start
for i = 1, 40 do
  if counts[i] ~= last then jumps[#jumps + 1] = ("%d:+%d"):format(i, (counts[i] - last) * 1024) end
  last = counts[i]
end
print("jumps (field count:+bytes): " .. table.concat(jumps, " "))

-- 2.2  layout(t): integer keys that would sit in the array part
local function layout(tbl)
  local count = {}                                    -- count[b]: keys in (2^(b-1), 2^b]
  for k in pairs(tbl) do
    if math.type(k) == "integer" and k > 0 then
      local b = 0
      while (1 << b) < k do b = b + 1 end
      count[b] = (count[b] or 0) + 1
    end
  end
  local size, total, best = 1, 0, 0
  for b = 0, 62 do
    total = total + (count[b] or 0)
    if total > size // 2 then best = size end         -- more than half full
    if size >= (1 << 30) then break end
    size = size * 2
  end
  local inarray = 0
  for k in pairs(tbl) do
    if math.type(k) == "integer" and k >= 1 and k <= best then inarray = inarray + 1 end
  end
  return best, inarray
end
local powers = {}; for b = 0, 10 do powers[1 << b] = true end
local hundred = {}; for i = 1, 100 do hundred[i] = true end; hundred[1000] = true
print(("layout {1,2,3}:       size %d, keys in array %d"):format(layout({ 1, 2, 3 })))
print(("layout powers of 2:   size %d, keys in array %d"):format(layout(powers)))
print(("layout 1..100 + 1000: size %d, keys in array %d"):format(layout(hundred)))

-- 2.4  compact(t, n) in place, O(n)
local function compact(a, n)
  local j = 0
  for i = 1, n do
    if a[i] ~= nil then j = j + 1; a[j] = a[i] end
  end
  for i = j + 1, n do a[i] = nil end
  return j
end
local arr = { 1, nil, 3, nil, nil, 6, 7 }
local m = compact(arr, 7)
print("compact:", m, table.concat(arr, ",", 1, m))

-- 2.5  copying keys while iterating: collect first, then insert
local src = { a = 1, b = 2, c = 3 }
local add = {}
for k, v in pairs(src) do add[k .. "_copy"] = v end   -- never add keys to src here
for k, v in pairs(add) do src[k] = v end
local keys = {}; for k in pairs(src) do keys[#keys + 1] = k end; table.sort(keys)
print("after copy:", table.concat(keys, " "))
```

Output (Lua 5.5):

```text
jumps (field count:+bytes): 1:+24 2:+24 3:+48 5:+104 9:+192 17:+384 33:+768
layout {1,2,3}:       size 4, keys in array 3
layout powers of 2:   size 4, keys in array 3
layout 1..100 + 1000: size 128, keys in array 100
compact:	4	1,3,6,7
after copy:	a a_copy b b_copy c c_copy
```

Output (Lua 5.4):

```text
jumps (field count:+bytes): 1:+24 2:+24 3:+48 5:+96 9:+192 17:+384 33:+768
layout {1,2,3}:       size 4, keys in array 3
layout powers of 2:   size 4, keys in array 3
layout 1..100 + 1000: size 128, keys in array 100
compact:	4	1,3,6,7
after copy:	a a_copy b b_copy c c_copy
```

1. Memory jumps when the 1st, 2nd, 3rd, 5th, 9th, 17th and 33rd fields are added: the hash part doubles each time it is full (1, 2, 4, 8, 16, 32 nodes), and each jump is the new node array (24 bytes per node, so 192 bytes at 8 nodes and 768 at 32). Recording into a preallocated array and formatting afterwards keeps the measurement from measuring itself.
2. `layout` counts the integer keys in each power-of-two slice and picks the largest size that is more than half full. `{1, 2, 3}` fits an array of 4; of the powers of two, only 1, 2 and 4 make it into the array (size 4), and the rest go to the hash; keys 1 to 100 fill an array of 128, and key 1000 goes to the hash.
3. Parallel arrays (solution below) use far less memory than one table per particle and update almost twice as fast, because each update touches five dense arrays instead of chasing 200,000 tables. Lua 5.5's compact arrays make the gap larger still (11.3 MB against 20 MB on 5.4).

```lua
-- Solution 2.3: particles as records versus parallel arrays.
local N = 200000
local function mem(f) collectgarbage(); collectgarbage()
  local before = collectgarbage("count"); local keep = f()
  collectgarbage(); collectgarbage()
  return (collectgarbage("count") - before) / 1024, keep end

-- Records: one table per particle; dead particles swapped out.
local Rec = {}
function Rec.new() return { n = 0 } end
function Rec.add(ps, x, y, vx, vy, life)
  ps.n = ps.n + 1; ps[ps.n] = { x = x, y = y, vx = vx, vy = vy, life = life } end
function Rec.update(ps, dt)
  local i = 1
  while i <= ps.n do
    local p = ps[i]
    p.x, p.y, p.life = p.x + p.vx * dt, p.y + p.vy * dt, p.life - dt
    if p.life <= 0 then ps[i] = ps[ps.n]; ps[ps.n] = nil; ps.n = ps.n - 1
    else i = i + 1 end
  end
end

-- Parallel arrays: one array per field.
local Par = {}
function Par.new() return { n = 0, x = {}, y = {}, vx = {}, vy = {}, life = {} } end
function Par.add(ps, x, y, vx, vy, life)
  local n = ps.n + 1; ps.n = n
  ps.x[n], ps.y[n], ps.vx[n], ps.vy[n], ps.life[n] = x, y, vx, vy, life end
function Par.update(ps, dt)
  local x, y, vx, vy, life = ps.x, ps.y, ps.vx, ps.vy, ps.life
  local i, n = 1, ps.n
  while i <= n do
    x[i], y[i], life[i] = x[i] + vx[i] * dt, y[i] + vy[i] * dt, life[i] - dt
    if life[i] <= 0 then                           -- swap the last particle in
      x[i], y[i], vx[i], vy[i], life[i] = x[n], y[n], vx[n], vy[n], life[n]
      x[n], y[n], vx[n], vy[n], life[n] = nil, nil, nil, nil, nil
      n = n - 1
    else i = i + 1 end
  end
  ps.n = n
end

for _, impl in ipairs({ { "records", Rec }, { "parallel arrays", Par } }) do
  local M = impl[2]
  local mb, ps = mem(function()
    local ps = M.new()
    for i = 1, N do M.add(ps, i, i, 1.5, -0.5, (i % 100) / 500 + 0.001) end
    return ps end)
  local t0 = os.clock()
  for _ = 1, 10 do M.update(ps, 0.016) end
  print(("%-16s %6.1f MB  10 updates %.3f s  alive %d"):format(impl[1], mb, os.clock() - t0, ps.n))
end
```

Output (Lua 5.5):

```text
records            49.6 MB  10 updates 0.093 s  alive 40000
parallel arrays    11.3 MB  10 updates 0.054 s  alive 40000
```

Output (Lua 5.4):

```text
records            51.3 MB  10 updates 0.095 s  alive 40000
parallel arrays    20.0 MB  10 updates 0.053 s  alive 40000
```

4. `compact` moves each non-nil element down to the next free slot and clears the tail, in one pass.
5. Assigning `nil` to an existing field during traversal is explicitly allowed by `next`; adding a new key may trigger a rehash, after which `next` can skip or repeat keys (the manual calls the behaviour undefined). The correct version collects the new pairs in a separate table and inserts them after the loop.

### Chapter 3

```lua
-- Solutions to Chapter 3's exercises (5.4 and 5.5; 3.5 needs 5.5 for one variant).
-- 3.1  share_count(fs): distinct UpVal objects across closures
local function share_count(fs)
  local seen, n = {}, 0
  for _, f in ipairs(fs) do
    for i = 1, debug.getinfo(f, "u").nups do
      local id = debug.upvalueid(f, i)
      if not seen[id] then seen[id] = true; n = n + 1 end
    end
  end
  return n
end
local function counter()
  local count = 0
  return function() count = count + 1 end, function() return count end
end
local inc, get = counter()
local inc2 = counter()
print("3.1 distinct upvalues:", share_count({ inc, get }), share_count({ inc, get, inc2 }))

-- 3.2  memoize, and which upvalues the cached version holds
local function memoize(f)
  local cache = {}
  local hits = 0
  local function cached(x)
    local r = cache[x]
    if r == nil then r = f(x); cache[x] = r else hits = hits + 1 end
    return r
  end
  local function stats() return hits end
  return cached, stats
end
local sq, stats = memoize(function(x) return x * x end)
sq(3); sq(3)
local names = {}
for i = 1, debug.getinfo(sq, "u").nups do
  local name = debug.getupvalue(sq, i)
  local shared = false
  for j = 1, debug.getinfo(stats, "u").nups do
    if debug.upvalueid(sq, i) == debug.upvalueid(stats, j) then shared = true end
  end
  names[#names + 1] = name .. (shared and " (shared with stats)" or "")
end
print("3.2 cached's upvalues:", table.concat(names, ", "), "hits:", stats())

-- 3.3  each iteration has a fresh i, so the closures differ
local t = {} for i = 1, 2 do local function f() return i end t[i] = f end
print("3.3", t[1](), t[2]())

-- 3.4  with_env: needs the source, because a closure's _ENV is fixed when
-- it is created; only debug.setupvalue/upvaluejoin could change it afterwards.
local function with_env(src, env) return assert(load(src, "=with_env", "t", env)) end
local f = with_env("return greeting .. ', ' .. name", { greeting = "hello", name = "Ada" })
print("3.4", f())

-- 3.5  sum(...) three ways
local function sum_select(...)
  local s = 0
  for i = 1, select("#", ...) do s = s + select(i, ...) end
  return s
end
local function sum_pack(...)
  local t, s = table.pack(...), 0
  for i = 1, t.n do s = s + t[i] end
  return s
end
local sum_named = load([[return function(...args)
  local s = 0
  for i = 1, args.n do s = s + args[i] end
  return s
end]])                                           -- nil on 5.4: named varargs are 5.5 only
sum_named = sum_named and sum_named()
for _, n in ipairs({ 10, 100, 1000 }) do
  local args = {}; for i = 1, n do args[i] = i end
  local row = { ("n=%4d"):format(n) }
  for _, c in ipairs({ { "select", sum_select }, { "pack", sum_pack }, { "named", sum_named } }) do
    if c[2] then
      local reps = 2e5 // n
      local t0 = os.clock()
      for _ = 1, reps do c[2](table.unpack(args, 1, n)) end
      row[#row + 1] = ("%s %6.0f ns"):format(c[1], (os.clock() - t0) / reps * 1e9)
    end
  end
  print("3.5 " .. table.concat(row, "  "))
end
```

Output (Lua 5.5):

```text
3.1 distinct upvalues:	1	2
3.2 cached's upvalues:	cache, f, hits (shared with stats)	hits:	1
3.3	1	2
3.4	hello, Ada
3.5 n=  10  select    381 ns  pack    318 ns  named    161 ns
3.5 n= 100  select   5916 ns  pack   1453 ns  named    796 ns
3.5 n=1000  select 359555 ns  pack  12560 ns  named   7180 ns
```

Output (Lua 5.4):

```text
3.1 distinct upvalues:	1	2
3.2 cached's upvalues:	cache, f, hits (shared with stats)	hits:	1
3.3	1	2
3.4	hello, Ada
3.5 n=  10  select    368 ns  pack    332 ns
3.5 n= 100  select   6335 ns  pack   1794 ns
3.5 n=1000  select 358175 ns  pack  16040 ns
```

1. `inc` and `get` share one `UpVal` (`count`); a second counter adds another, so three closures hold two distinct upvalues.
2. `cached` holds `cache`, `f` and `hits`; only `hits` is shared with `stats`, because only those two functions refer to it.
3. It prints `1 2` on every version from 5.2: each iteration of a numeric `for` creates a fresh local `i`, so each closure captures its own. Lua 5.5 prints the same; what changes in 5.5 is that `i` is read-only inside the loop.
4. A closure's `_ENV` upvalue is fixed when the closure is created, so the only general way to give the *code* a new environment is to compile it again with `load(source, name, "t", env)`. Without the source, you would need `debug.setupvalue` or `debug.upvaluejoin` to replace the closure's `_ENV`, which changes that closure (and any closure sharing the upvalue) rather than making a copy.
5. `select(i, ...)` inside a loop is quadratic: each call copies the remaining arguments, so it is fine for 10 arguments and dreadful for 1,000. `table.pack` is linear, and Lua 5.5's named vararg table is the fastest because it avoids building a separate table when the function only indexes it.

### Chapter 4

1. The original expression evaluates `t.a.b` twice, so it has six `GETFIELD` instructions; caching `t.a.b` in a local leaves four:

```text
$ cd sol/s04 && for f in orig better; do echo "$f.lua: $(luac -l -p $f.lua | grep -c GETFIELD) GETFIELD"; done
orig.lua: 6 GETFIELD
better.lua: 4 GETFIELD
```

2. The numeric `for` spends one instruction per iteration on loop control (`FORLOOP`); the `while` loop spends three (`LE`, `ADDI`, and the `JMP` back; the `MMBINI` after `ADDI` runs only if the addition needs a metamethod):

```text
$ cd sol/s04 && luac -l -p forloop.lua | grep FOR && echo --- && luac -l -p whileloop.lua | grep -E "LE|ADDI|MMBINI|JMP"
	6	[2]	FORPREP  	1 0	; exit to 8
	7	[2]	FORLOOP  	1 1	; to 7
---
	4	[3]	LE       	1 0 0
	5	[3]	JMP      	3	; to 9
	6	[3]	ADDI     	1 1 1
	7	[3]	MMBINI   	1 1 6 0	; __add
	8	[3]	JMP      	-5	; to 4
```

3. The chain costs one comparison per case tested, so it wins when the match is first and loses when it is tenth; the table costs one lookup and one call whatever the case:

```lua
-- Solutions 4.3 and 4.5.
-- 4.3  if-chain versus handler table, matching the first or the tenth case
local function chain(x)
  if x == "a" then return 1 elseif x == "b" then return 2 elseif x == "c" then return 3
  elseif x == "d" then return 4 elseif x == "e" then return 5 elseif x == "f" then return 6
  elseif x == "g" then return 7 elseif x == "h" then return 8 elseif x == "i" then return 9
  elseif x == "j" then return 10 end
end
local handlers = {}
for i, k in ipairs({ "a", "b", "c", "d", "e", "f", "g", "h", "i", "j" }) do
  handlers[k] = function() return i end
end
local function lookup(x) local h = handlers[x]; return h and h() end
local function bench(f, x)
  local best = math.huge
  for _ = 1, 5 do
    local t0 = os.clock()
    for _ = 1, 2e6 do f(x) end
    best = math.min(best, os.clock() - t0)
  end
  return best / 2e6 * 1e9
end
for _, x in ipairs({ "a", "j" }) do
  print(("4.3 match %q: chain %5.1f ns, table %5.1f ns"):format(x, bench(chain, x), bench(lookup, x)))
end

-- 4.5  roundtrip through bytecode
local function roundtrip(f) return load(string.dump(f), "=copy", "b") end
local function pure(a, b) return a * b end
print("4.5 pure copy:", roundtrip(pure)(6, 7))
local secret = 42
local function uses_upvalue() return secret end
local v = roundtrip(uses_upvalue)()
print("4.5 upvalue copy returns:", type(v), "is _G:", v == _G)
```

Output (Lua 5.5):

```text
4.3 match "a": chain  13.3 ns, table  26.7 ns
4.3 match "j": chain  59.8 ns, table  26.6 ns
4.5 pure copy:	42
4.5 upvalue copy returns:	table	is _G:	true
```

Output (Lua 5.4):

```text
4.3 match "a": chain  17.2 ns, table  34.9 ns
4.3 match "j": chain  59.0 ns, table  34.6 ns
4.5 pure copy:	42
4.5 upvalue copy returns:	table	is _G:	true
```

The table wins once a typical value is more than three or four comparisons down the chain; with ten roughly equally likely cases, use the table.

4. The listing shows `LOADFALSE`, `TEST`, `JMP` and then the whole `print` call: `<const>` makes `DEBUG` a compile-time constant, but the compiler does not remove the dead branch (Section 4.6). To remove debug code before shipping, run a build step over the source, for instance one that deletes lines between `--[[DEBUG` and `--DEBUG]]` markers, or one that compiles with `load` after replacing `if DEBUG then` blocks, and check the result with `luac -p`.

```text
$ cd sol/s04 && luac -l -p debugconst.lua | grep -E "LOADFALSE|TEST|JMP|GETTABUP|CALL"
	2	[2]	LOADFALSE	0
	3	[2]	TEST     	0 0
	4	[2]	JMP      	3	; to 8
	5	[2]	GETTABUP 	0 0 0	; _ENV "print"
	7	[2]	CALL     	0 2 1	; 1 in 0 out
```

5. `string.dump` and `load` copy a function with no upvalues exactly. With upvalues the copy is not a closure over the same variables: `load` sets the copy's **first** upvalue to the global environment (it assumes the first upvalue is `_ENV`) and the others to `nil`. In the run above, `uses_upvalue`'s copy returns the global table instead of 42.

### Chapter 5

```lua
-- Solutions to Chapter 5's exercises (5.1 runs on 5.4 and 5.5).
-- 5.1  gc_config(mode, params) for 5.4 and 5.5
local function gc_config(mode, params)
  params = params or {}
  if pcall(collectgarbage, "param", "pause") then            -- 5.5: switch, then set
    collectgarbage(mode)
    for name, v in pairs(params) do collectgarbage("param", name, v) end
  elseif mode == "incremental" then                         -- 5.4: extra arguments; 0 = keep
    collectgarbage("incremental", params.pause or 0, params.stepmul or 0, params.stepsize or 0)
  else
    collectgarbage("generational", params.minormul or 0, params.majormul or 0)
  end
end
gc_config("incremental", { pause = 150, stepmul = 300 })
print("5.1 configured; mode now:", collectgarbage("incremental"))

-- 5.3  a weak-valued texture cache
local loads = 0
local cache = setmetatable({}, { __mode = "v" })
local function texture(name)
  local t = cache[name]
  if not t then loads = loads + 1; t = { name = name }; cache[name] = t end
  return t
end
local sprite = { tex = texture("hero.png") }                 -- kept alive by a sprite
texture("bat.png")                                          -- dropped at once
collectgarbage(); collectgarbage()
texture("hero.png"); texture("bat.png")
print("5.3 loads:", loads, "(hero once, bat twice)", sprite.tex.name)

-- 5.4  release exactly once, by __close or by __gc
local function resource(name)
  local released = false
  local r = { name = name }
  local function release()
    if released then return end
    released = true
    print("5.4 released " .. name)
  end
  return setmetatable(r, { __close = release, __gc = release })
end
do local a <close> = resource("closed by scope") end         -- __close runs; __gc later does nothing
resource("collected")                                        -- only __gc will run
collectgarbage(); collectgarbage()
```

Output (Lua 5.5 and Lua 5.4, identical):

```text
5.1 configured; mode now:	incremental
5.3 loads:	3	(hero once, bat twice)	hero.png
5.4 released closed by scope
5.4 released collected
```

1. On 5.5, `gc_config` switches mode and applies each parameter with `collectgarbage("param", name, value)`; on 5.4 it passes them as the extra arguments of `"incremental"` or `"generational"`, with 0 for "keep".
2. Lower pauses trade time for memory. On 5.4, a pause of 100 starts a new cycle as soon as one ends, so the collector never stops working; the run took 10 seconds instead of a fraction of one. A pause between 150 and 200 is the usual balance:

```lua
-- Solution 5.2: the pause trade-off on Section 5.4's workload (incremental mode).
local function set_pause(p)
  collectgarbage("incremental")
  if pcall(collectgarbage, "param", "pause") then collectgarbage("param", "pause", p)
  else collectgarbage("incremental", p, 0, 0) end
end
local world = {}
for i = 1, 200000 do world[i] = { id = i, x = i, y = -i, tags = { "a", "b" } } end
for _, pause in ipairs({ 100, 150, 200, 300 }) do
  set_pause(pause)
  collectgarbage()
  local peak, t0 = 0, os.clock()
  for frame = 1, 300 do
    for i = 1, 3000 do
      local v = { x = i, y = frame }
      local w = { x = v.x * 2, y = v.y * 2 }
    end
    local kb = collectgarbage("count")
    if kb > peak then peak = kb end
  end
  print(("pause %3d: %5.0f ms, peak %5.1f MB"):format(pause, (os.clock() - t0) * 1000, peak / 1024))
end
```

Output (Lua 5.5):

```text
pause 100:   530 ms, peak  55.8 MB
pause 150:   327 ms, peak  75.2 MB
pause 200:   255 ms, peak  96.6 MB
pause 300:   173 ms, peak 139.8 MB
```

Output (Lua 5.4):

```text
pause 100: 10263 ms, peak  50.3 MB
pause 150:   386 ms, peak  74.1 MB
pause 200:   267 ms, peak 100.0 MB
pause 300:   194 ms, peak 149.8 MB
```

3. The hero texture, referenced by a live sprite, is loaded once; the bat texture is collected after the sprite-less request and loaded again, so three loads in total.
4. A local flag shared by `__close` and `__gc` makes `release` idempotent: the first path that runs releases, and the other does nothing.
5. `find_path` walks the heap like the census, carrying a textual path, and stops at the first object of the requested kind:

```lua
-- Solution 5.5: a census that also finds one path from the root to an
-- instance of a kind, naming fields, array indices and upvalues on the way.
local function find_path(root, kind)
  local seen = {}
  local function kind_of(v)
    local mt = getmetatable(v)
    return (type(mt) == "table" and mt.__name) or type(v)
  end
  local function key_text(k)
    if type(k) == "string" and k:match("^[%a_][%w_]*$") then return "." .. k end
    return "[" .. tostring(k) .. "]"
  end
  local function visit(v, path)
    local tv = type(v)
    if (tv ~= "table" and tv ~= "function") or seen[v] then return nil end
    seen[v] = true
    if kind_of(v) == kind then return path end
    if tv == "table" then
      for k, x in next, v do
        local p = visit(x, path .. key_text(k))
        if p then return p end
      end
    else
      for i = 1, math.huge do
        local name, up = debug.getupvalue(v, i)
        if not name then break end
        local p = visit(up, path .. " (upvalue " .. name .. ")")
        if p then return p end
      end
    end
  end
  return visit(root, "root")
end

local Bullet = { __name = "Bullet" }
local bus = { listeners = {} }
for i = 1, 40 do
  local b = setmetatable({ x = i }, Bullet)
  bus.listeners[i] = function(dt) b.x = b.x + dt end
end
print("5.5 " .. find_path({ bus = bus }, "Bullet"))
```

Output:

```text
5.5 root.bus.listeners[1] (upvalue b)
```

### Chapter 6

```lua
-- Solutions 6.1 to 6.4 (run from this directory; uses Chapter 6's modules).
package.path = "../ch06/?.lua;" .. package.path
local bench = require("bench")
local app = require("app")

-- 6.1  compare, but first check that every candidate agrees with the first
local function compare_checked(cases, opts)
  local want = table.pack(cases[1][2](1))
  for i = 2, #cases do
    local got = table.pack(cases[i][2](1))
    for k = 1, math.max(want.n, got.n) do
      if got[k] ~= want[k] then
        error(("%q returned %s, expected %s"):format(cases[i][1], tostring(got[k]), tostring(want[k])), 2)
      end
    end
  end
  return bench.compare(cases, opts)
end
local data = {}; for i = 1, 1000 do data[i] = i end
local function sum_loop(n) local s; for _ = 1, n do s = 0; for i = 1, #data do s = s + data[i] end end; return s end
local function sum_wrong(n) local s; for _ = 1, n do s = 0; for i = 2, #data do s = s + data[i] end end; return s end
print("6.1", pcall(compare_checked, { { "loop", sum_loop }, { "off by one", sum_wrong } }))

-- 6.2  sampling profiler with caller -> callee pairs
local pairs_count, total = {}, 0
local function name_at(level)
  local info = debug.getinfo(level, "Sn")
  return info and ((info.name or "?") .. ":" .. info.linedefined) or "?"
end
debug.sethook(function()
  local key = name_at(4) .. " -> " .. name_at(3)   -- 3: interrupted function, 4: its caller
  pairs_count[key] = (pairs_count[key] or 0) + 1
  total = total + 1
end, "", 1000)
local es = app.make(600)
for _ = 1, 5 do app.tick(es) end
debug.sethook()
local rows = {}
for k, v in pairs(pairs_count) do rows[#rows + 1] = { k, v } end
table.sort(rows, function(a, b) return a[2] > b[2] end)
for i = 1, 3 do print(("6.2 %5.1f%%  %s"):format(rows[i][2] / total * 100, rows[i][1])) end

-- 6.3  inclusive time per function, from call and return hooks
local function inclusive(f)
  local stack, depth, incl = {}, 0, {}
  debug.sethook(function(event)
    if event == "call" or event == "tail call" then
      local info = debug.getinfo(2, "Sn")
      depth = depth + 1
      stack[depth] = { (info.name or "?") .. ":" .. info.linedefined, os.clock() }
    elseif depth > 0 then
      local top = stack[depth]; depth = depth - 1
      incl[top[1]] = (incl[top[1]] or 0) + (os.clock() - top[2])
    end
  end, "cr")
  f()
  debug.sethook()
  return incl
end
local t0 = os.clock(); app.tick(es); local plain = os.clock() - t0
t0 = os.clock()
local incl = inclusive(function() app.tick(es) end)
local instrumented = os.clock() - t0
local list = {}
for k, v in pairs(incl) do list[#list + 1] = { k, v } end
table.sort(list, function(a, b) return a[2] > b[2] end)
for i = 1, 3 do print(("6.3 %-14s inclusive %.3f s"):format(list[i][1], list[i][2])) end
print(("6.3 overhead: tick %.3f s plain, %.3f s instrumented (x%.0f)"):format(plain, instrumented, instrumented / plain))
local profiler = require("profiler")
t0 = os.clock(); profiler.start(1000); app.tick(es); profiler.stop()
print(("6.3 sampling profiler on the same tick: %.3f s (x%.1f)"):format(os.clock() - t0, (os.clock() - t0) / plain))

-- 6.4  memprof on the string-building candidates of Section 6.2
local memprof = require("memprof")
local words = {}; for i = 1, 3000 do words[i] = "word" .. i end
local function quadratic() local s = ""; for i = 1, #words do s = s .. words[i] .. " " end; return s end
local function concat() local p = {}; for i = 1, #words do p[i] = words[i] end; return table.concat(p, " ") end
local function format_rep() return string.format(string.rep("%s ", #words), table.unpack(words)) end
print("6.4 bytes allocated, by function:")
memprof.run(function() quadratic(); concat(); format_rep() end)
```

Output:

```text
6.1	false	"off by one" returned 500499, expected 500500
6.2  59.8%  nearest:14 -> distance:4
6.2  40.0%  tick:30 -> nearest:14
6.2   0.1%  ?:0 -> tick:30
6.3 f:62           inclusive 1.040 s
6.3 tick:30        inclusive 1.040 s
6.3 nearest:14     inclusive 1.037 s
6.3 overhead: tick 0.023 s plain, 1.040 s instrumented (x45)
6.3 sampling profiler on the same tick: 0.048 s (x2.1)
6.4 bytes allocated, by function:
  36885.6 KB  quadratic (s06.lua:76)
     92.6 KB  unpack ([C]:-1)
     64.1 KB  concat (s06.lua:77)
     25.5 KB  concat ([C]:-1)
```

1. `compare_checked` runs each candidate once with `n = 1` and compares every result with the first candidate's before benchmarking; the off-by-one version is caught.
2. Recording level 4 (the caller) beside level 3 (the interrupted function; levels are one deeper inside the hook's helper) shows that 60% of samples are `nearest` calling `distance` and 40% are inside `nearest` itself, called from `tick`.
3. Inclusive time puts `tick` and `nearest` at the top, as expected, but call and return hooks on every call made the tick about 45 times slower, against about twice as slow for the sampling profiler. Instrumenting profilers answer different questions (exact call counts, inclusive time) at a much higher cost; sample first.
4. The quadratic concatenation allocates about 36 MB to build a 26 KB string; the `table.concat` version allocates about 90 KB. The allocation ranking matches the time ranking from Section 6.2, which is typical: allocation is usually what makes slow string code slow.
5. Updating the grid incrementally refiles only the entities that changed cell (about 2% per tick here) and was faster at both sizes; the times include moving the entities, which both versions pay:

```lua
-- Solution 6.5: maintaining the spatial grid incrementally as entities move.
local CELL = 50
local function key(x, y) return (x // CELL) * 4096 + (y // CELL) end

local function make(n)
  local es = {}
  for i = 1, n do es[i] = { x = (i * 7919) % 1000, y = (i * 104729) % 1000 } end
  return es
end
local function move(es, t)                           -- small steps, wrapping at the edge
  for i = 1, #es do
    local e = es[i]
    e.x = (e.x + ((i + t) % 3) - 1) % 1000
    e.y = (e.y + ((i * 7 + t) % 3) - 1) % 1000
  end
end

local function rebuild(es)                           -- what tick_v2 did every tick
  local grid = {}
  for i = 1, #es do
    local e = es[i]; local k = key(e.x, e.y)
    local b = grid[k]; if not b then b = {}; grid[k] = b end
    b[#b + 1] = e
  end
  return grid
end

local function make_incremental(es)
  local grid, cell = {}, {}                          -- cell[e]: the key e is filed under
  for i = 1, #es do
    local e = es[i]; local k = key(e.x, e.y)
    grid[k] = grid[k] or {}; grid[k][e] = true; cell[e] = k
  end
  return function()                                  -- refile only entities that changed cell
    local moved = 0
    for i = 1, #es do
      local e = es[i]; local k = key(e.x, e.y)
      if k ~= cell[e] then
        grid[cell[e]][e] = nil
        grid[k] = grid[k] or {}; grid[k][e] = true; cell[e] = k
        moved = moved + 1
      end
    end
    return moved
  end
end

for _, n in ipairs({ 600, 6000 }) do
  local es = make(n)
  local t0 = os.clock()
  for t = 1, 200 do move(es, t); rebuild(es) end
  local t_rebuild = os.clock() - t0
  es = make(n)
  local update = make_incremental(es)
  local moved = 0
  t0 = os.clock()
  for t = 1, 200 do move(es, t); moved = moved + update() end
  local t_incr = os.clock() - t0
  print(("n=%4d  rebuild %.3f s  incremental %.3f s  (%.1f%% of entities changed cell per tick)")
    :format(n, t_rebuild, t_incr, moved / (200 * n) * 100))
end
```

Output (Lua 5.5):

```text
n= 600  rebuild 0.022 s  incremental 0.009 s  (2.2% of entities changed cell per tick)
n=6000  rebuild 0.136 s  incremental 0.095 s  (2.2% of entities changed cell per tick)
```

Output (Lua 5.4):

```text
n= 600  rebuild 0.021 s  incremental 0.010 s  (2.2% of entities changed cell per tick)
n=6000  rebuild 0.140 s  incremental 0.100 s  (2.2% of entities changed cell per tick)
```

### Chapter 7

1. LuaJIT cannot parse `//`, so the copy of `tuning.lua` used here replaces `a // b` with `math.floor(a / b)` in four places (three in `tuning.lua`, one in `bench.lua`). With `-jv`, every hot loop compiles: the inner `j` loop of v1 (line 12), the grid-building loop (29), the ring loop (43) and the bucket loop (50) of v2, and both loops of `app.lua`. Nothing aborts, because the code uses only numbers, tables and calls to Lua functions and `math.sqrt`, all of which the JIT handles. The speed-up comes from comparing the JIT on and off:

```sh
# Run the three tick versions with the JIT on and off.
echo "== LuaJIT, JIT off";  luajit -joff tuning.lua
echo "== LuaJIT, JIT on";   luajit tuning.lua
```

```text
$ sh compare.sh
== LuaJIT, JIT off
all three versions agree
original tick                median   31.199 ms  best   30.940 ms  x1.00
v1: no call, no sqrt         median    8.426 ms  best    8.240 ms  x0.27
v2: spatial grid             median  530.789 us  best  529.547 us  x0.02
== LuaJIT, JIT on
all three versions agree
original tick                median    5.718 ms  best    5.616 ms  x1.00
v1: no call, no sqrt         median    2.453 ms  best    2.424 ms  x0.43
v2: spatial grid             median  225.762 us  best  222.070 us  x0.04
```

The original tick gains most from the JIT. Its cost was the call to `distance` and the call to `math.sqrt` in the inner loop; the JIT inlines both, so it does by itself what v1 did by hand, and the gap between the original and v1 shrinks from almost 4 to 1 in the interpreter to about 2 to 1 under the JIT. The grid version gains least in proportion, because it does far less work per tick and more of that work is in bookkeeping (building the buckets) that runs once per tick rather than in a tight loop. The general lesson: under LuaJIT, the algorithmic change still matters, but hand-inlining matters much less.

2. Each class gets its own `update` function. Note the use of `load` to give each class a separate prototype: once many closures have been made from one function prototype, LuaJIT's trace guards check the prototype rather than the closure, so they would all look like one function and hide the effect being measured. Both orders allocate their objects in the order they are visited, so memory layout does not distort the comparison:

```lua
-- Exercise 7.2: method calls on objects of 1, 2, 10 and 50 classes, shuffled and grouped.
local N, PASSES = 20000, 200

local function make_classes(k)
  local classes = {}
  for c = 1, k do
    local C = {}
    C.__index = C
    C.id = c
    -- load gives each class its own function prototype, as separate source code would.
    -- (Closures of one prototype would let LuaJIT treat them as one function.)
    C.update = load("return function(self) self.x = self.x + " .. c .. " end")()
    classes[c] = C
  end
  return classes
end

-- The same multiset of classes in two orders. Both arrays are allocated in the order
-- they are visited, so the comparison is not distorted by memory layout.
local function make_objects(classes, seed)
  math.randomseed(seed)
  local picks = {}
  for i = 1, N do picks[i] = math.random(#classes) end
  local shuffled = {}
  for i = 1, N do shuffled[i] = setmetatable({ x = 0 }, classes[picks[i]]) end
  table.sort(picks)
  local grouped = {}
  for i = 1, N do grouped[i] = setmetatable({ x = 0 }, classes[picks[i]]) end
  return shuffled, grouped
end

local function time_calls(objs)
  for i = 1, #objs do objs[i]:update() end              -- warm up (lets the JIT trace)
  local t0 = os.clock()
  for _ = 1, PASSES do
    for i = 1, #objs do objs[i]:update() end
  end
  return (os.clock() - t0) / (PASSES * #objs) * 1e9      -- ns per call
end

print(string.format("%-8s %13s %13s", "classes", "shuffled ns", "grouped ns"))
for _, k in ipairs({ 1, 2, 10, 50 }) do
  local shuffled, grouped = make_objects(make_classes(k), 42)
  print(string.format("%-8d %13.2f %13.2f", k, time_calls(shuffled), time_calls(grouped)))
end
```

Output (LuaJIT 2.1):

```text
classes    shuffled ns    grouped ns
1                 8.46          7.96
2                23.59          8.62
10               78.10          9.29
50              178.70        141.60
```

For comparison, the same program on Lua 5.4:

```text
$ lua5.4 s07_poly.lua
classes    shuffled ns    grouped ns
1                48.04         48.25
2                49.46         48.23
10               48.49         50.18
50               64.30         56.72
```

Under LuaJIT, one class costs a few nanoseconds per call. Each extra class adds a side trace for the method call, and with the classes in random order the processor also mispredicts which trace comes next, so with 10 shuffled classes LuaJIT is already slower than the Lua 5.4 interpreter, and with 50 it is about three times slower. Grouping objects by class removes the misprediction and restores the speed for a handful of classes; with 50 classes the grouped loop is still slow, most likely because a call to a late class passes a long chain of failed guards before reaching its own side trace. The interpreter barely cares: its cost per call rises only a little at 50 classes. In practice, keep the number of types that flow through one hot call site small, and process objects of the same type together (one loop per type, or an array sorted by type).

3. The Handbook's Skirmish code compiles cleanly, so the example here is the most common real cause of an abort: a closure created inside a hot loop, which LuaJIT 2.1 cannot compile (`NYI: bytecode 51` is `FNEW`). Moving the function out of the loop and passing the value as an argument fixes it:

```lua
-- Exercise 7.3: a loop that creates a closure per iteration aborts its trace (NYI: FNEW).
local N = 2000000

local function before()
  local s = 0
  for i = 1, N do
    local f = function() return i end        -- new closure every iteration
    s = s + f()
  end
  return s
end

local function get(i) return i end            -- created once, outside the loop
local function after()
  local s = 0
  for i = 1, N do s = s + get(i) end
  return s
end

for _, case in ipairs({ { "closure in loop", before }, { "hoisted function", after } }) do
  local t0 = os.clock()
  local r = case[2]()
  print(string.format("%-18s %14.0f %8.1f ms", case[1], r, (os.clock() - t0) * 1000))
end
```

Output (LuaJIT 2.1):

```text
closure in loop     2000001000000    124.1 ms
hoisted function    2000001000000      1.3 ms
```

```text
$ luajit -jv s07_closure.lua 2>&1 | grep TRACE | sort | uniq -c
      1 [TRACE   1 s07_closure.lua:7 return]
      1 [TRACE   2 s07_closure.lua:16 loop]
     11 [TRACE --- s07_closure.lua:6 -- NYI: bytecode 51 at s07_closure.lua:7]
```

The first loop never compiles (the same abort repeats until LuaJIT gives up on that loop and leaves it to the interpreter); the second compiles into one trace and runs about a hundred times faster. A callback passed to a library inside a loop, `table.sort(t, function(a, b) ... end)` inside a frame update, or an `ipairs` over a table built with a closure per element are the forms this usually takes in real code.

4. A loop that reads `o.x` and `o.y` from an array of tables, with an optional argument that gives one object a metatable:

```lua
-- Exercise 7.4: read obj.x and obj.y from an array of objects. Run with: luajit -jdump=i s07_shape.lua [mt|miss]
local objs = {}
for i = 1, 1000 do objs[i] = { x = i, y = 2 * i } end
if arg[1] == "mt" then
  setmetatable(objs[500], { __index = function() return 0 end })   -- one object gets a metatable
elseif arg[1] == "miss" then
  objs[500] = setmetatable({ x = 500 }, { __index = { y = 1000 } })  -- y comes from __index
end
local function sum(list)
  local s = 0
  for i = 1, #list do
    local o = list[i]
    s = s + o.x + o.y
  end
  return s
end
local total = 0
for _ = 1, 100 do total = total + sum(objs) end
print(total)
```

```text
$ luajit -jdump=i s07_shape.lua 2>&1 | sed -n '/TRACE 2 IR/,/LOOP/p'
---- TRACE 2 IR
0001 >  int SLOAD  #5    CRI
0002 >  int LE     0001  +2147483646
0003    int SLOAD  #4    CI
0004 >  tab SLOAD  #2    T
0005    int FLOAD  0004  tab.asize
0006 >  p32 ABC    0005  0001
0007    p64 FLOAD  0004  tab.array
0008    p64 AREF   0007  0003
0009 >  tab ALOAD  0008
0010    int FLOAD  0009  tab.hmask
0011 >  int EQ     0010  +1  
0012    p64 FLOAD  0009  tab.node
0013 >  p64 HREFK  0012  "x"  @0
0014 >  num HLOAD  0013
0015 >  num SLOAD  #3    T
0016    num ADD    0015  0014
0017 >  p64 HREFK  0012  "y"  @1
0018 >  num HLOAD  0017
0019  + num ADD    0018  0016
0020  + int ADD    0003  +1  
0021 >  int LE     0020  0001
0022 ------ LOOP ------------
```

The shape guards are instructions 0010 to 0017. `FLOAD tab.hmask` and `EQ +1` check that the object's hash part has exactly two slots, and each `HREFK ... "x" @0` checks that the key in slot 0 is `"x"` (and slot 1 holds `"y"`). If both hold, `HLOAD` reads the value straight from the slot, without hashing. Every object was built by the same constructor, so every object passes.

Giving object 500 a metatable changes nothing in this trace:

```text
$ luajit -jdump=i s07_shape.lua mt 2>&1 | sed -n '/TRACE 2 IR/,/TRACE 2 stop/p' | grep -c HREFK; luajit -jdump=i s07_shape.lua mt 2>&1 | grep -c "^---- TRACE [0-9]* start"
4
3
```

The trace still has its four `HREFK` guards, and the run produces the same three traces as without the metatable (the building loop, the sum, and a short side trace for the outer loop). A metatable is consulted only when a key is missing; `x` and `y` are found in their slots, so the trace never needs to look at it. The picture changes when the object really depends on its metatable, for example when `y` comes from `__index`:

```text
$ luajit -jdump=i s07_shape.lua miss 2>&1 | sed -n '/TRACE 3 start/,/TRACE 3 stop/p' | grep -E "TRACE|meta|HREFK"
---- TRACE 3 start 2/2 s07_shape.lua:12
---- TRACE 3 IR
0013 >  p64 HREFK  0012  "x"  @1
0018    tab FLOAD  0009  tab.meta
0023 >  p64 HREFK  0022  "__index" @1
0028 >  p64 HREFK  0027  "y"  @1
---- TRACE 3 stop -> 2
```

Now the `"y"` guard fails for object 500, and after a few failures LuaJIT compiles a side trace (trace 3) from that exit that loads the metatable, checks that its `__index` is the expected table and reads `y` from there. The main trace is unchanged; the odd object costs a side exit and a jump into the side trace each time round.

5. The kernel with the threshold taken from the command line, run five times in one process:

```lua
-- Exercise 7.5: run the Mandelbrot kernel with the hot-loop threshold given as argument.
local level = tonumber(arg[1])
jit.opt.start("hotloop=" .. level)
local N, ITER = 400, 100
local function mandel()
  local inside = 0
  for py = 0, N - 1 do
    local ci = py * 2.0 / N - 1.0
    for px = 0, N - 1 do
      local cr = px * 3.0 / N - 2.0
      local zr, zi, k = 0.0, 0.0, 0
      while k < ITER and zr * zr + zi * zi < 4.0 do
        zr, zi = zr * zr - zi * zi + cr, 2.0 * zr * zi + ci
        k = k + 1
      end
      if k == ITER then inside = inside + 1 end
    end
  end
  return inside
end
local best = math.huge
for _ = 1, 5 do                                   -- each run in a fresh process would be fairer;
  local t0 = os.clock()                           -- here the first run carries the warm-up
  local r = mandel()
  local ms = (os.clock() - t0) * 1000
  if _ == 1 then io.write(string.format("hotloop=%-4d first run %7.2f ms", level, ms)) end
  best = math.min(best, ms)
end
print(string.format("   best of 5 %7.2f ms", best))
```

```text
$ for l in 1 56 500 5000; do luajit s07_hotloop.lua $l; done
hotloop=1    first run   15.92 ms   best of 5   15.61 ms
hotloop=56   first run   15.25 ms   best of 5   13.65 ms
hotloop=500  first run   15.33 ms   best of 5   14.46 ms
hotloop=5000 first run   15.71 ms   best of 5   15.54 ms
```

The differences are within the run-to-run noise of a millisecond or so, for the first run as for the best. The inner `while` loop runs tens of millions of iterations; whether it is compiled after 1, 56 or 5,000 of them changes the warm-up by microseconds, a tiny fraction of the total. What the threshold does change is how much gets compiled: `hotloop=1` compiles everything that runs even once, including code paths that are not yet typical, and produces several times as many traces for no gain:

```text
$ for l in 1 56 500 5000; do echo "hotloop=$l: $(luajit -jv s07_hotloop.lua $l 2>&1 | grep -c '^\[TRACE') traces"; done
hotloop=1: 24 traces
hotloop=56: 7 traces
hotloop=500: 6 traces
hotloop=5000: 5 traces
```

The threshold matters for programs with many lukewarm loops (a lower value compiles them sooner) or for short-lived scripts (where compiling at all may not pay); for a long-running numeric kernel, the default is fine.

### Chapter 8

1. `clock_gettime` with a reused `timespec`, so `now()` allocates nothing:

```lua
-- Exercise 8.1: wall-clock time with microsecond resolution through the FFI.
local ffi = require("ffi")
ffi.cdef[[
  typedef long time_t;
  typedef struct { time_t tv_sec; long tv_nsec; } timespec;
  int clock_gettime(int clk_id, timespec *tp);
]]
local CLOCK_REALTIME, CLOCK_MONOTONIC = 0, 1      -- Linux values; check <time.h> elsewhere
local ts = ffi.new("timespec")                    -- reused: no allocation per call

local function now(clock)
  assert(ffi.C.clock_gettime(clock or CLOCK_REALTIME, ts) == 0, "clock_gettime failed")
  return tonumber(ts.tv_sec) + tonumber(ts.tv_nsec) * 1e-9
end

local wall = now()
print(string.format("seconds since 1970: %.6f (os.time says %d)", wall, os.time()))
local t0 = now(CLOCK_MONOTONIC)
local x = 0
for i = 1, 1e6 do x = x + i end
print(string.format("1e6 additions took %.1f microseconds (monotonic clock)", (now(CLOCK_MONOTONIC) - t0) * 1e6))
-- A double has 53 significant bits. Today's time, about 1.8e9 s, lies between 2^30 and
-- 2^31, so neighbouring doubles there are 2^(30-52) = 2^-22 s apart: about 0.24 us.
local e = math.floor(math.log(wall) / math.log(2))
print(string.format("spacing of doubles near now(): %.3g s", 2 ^ (e - 52)))
```

Output (LuaJIT 2.1):

```text
seconds since 1970: 1797983302.276237 (os.time says 1797983302)
1e6 additions took 862.4 microseconds (monotonic clock)
spacing of doubles near now(): 2.38e-07 s
```

`CLOCK_REALTIME` is wall-clock time; `CLOCK_MONOTONIC` never jumps when the system clock is set, which makes it the right clock for measuring intervals. The constants 0 and 1 are Linux's; macOS and the BSDs use other values, so a portable module should take them from a small C helper or a per-platform table. The last line answers whether a Lua number can carry microseconds: near today's time, consecutive doubles are about 0.24 microseconds apart, so it can, with a little to spare.

2. The same tick over an FFI array of structs. `best` becomes an index rather than a reference, because comparing two cdata references to the same struct element is comparing pointers, which works, but an index is clearer and cheaper:

```lua
-- Exercise 8.2: the Chapter 6 nearest-neighbour tick over a table array and an FFI array.
local ffi = require("ffi")
ffi.cdef[[ typedef struct { double x, y; int hp, id; } ent; ]]
local N, TICKS = 600, 20

local function make_tables()
  local es = {}
  for i = 1, N do es[i] = { id = i, x = (i * 7919) % 1000, y = (i * 104729) % 1000, hp = 100 } end
  return es
end
local function make_ffi()
  local es = ffi.new("ent[?]", N)                -- 0-based, one block of N * 24 bytes
  for i = 0, N - 1 do
    local e, k = es[i], i + 1
    e.id, e.x, e.y, e.hp = k, (k * 7919) % 1000, (k * 104729) % 1000, 100
  end
  return es
end

local function tick_tables(es)
  for i = 1, N do
    local e = es[i]
    local ex, ey, best, bd = e.x, e.y, nil, math.huge
    for j = 1, N do
      local o = es[j]
      if o ~= e then
        local dx, dy = o.x - ex, o.y - ey
        local d = dx * dx + dy * dy
        if d < bd then best, bd = o, d end
      end
    end
    best.hp = best.hp - 1
  end
end
local function tick_ffi(es)
  for i = 0, N - 1 do
    local e = es[i]
    local ex, ey, best, bd = e.x, e.y, -1, math.huge
    for j = 0, N - 1 do
      if j ~= i then                             -- compare indexes, not cdata references
        local o = es[j]
        local dx, dy = o.x - ex, o.y - ey
        local d = dx * dx + dy * dy
        if d < bd then best, bd = j, d end
      end
    end
    es[best].hp = es[best].hp - 1
  end
end

local function measure(make, tick)
  collectgarbage(); collectgarbage()
  local before = collectgarbage("count")
  local es = make()
  collectgarbage(); collectgarbage()
  local kb = collectgarbage("count") - before
  tick(es)                                       -- warm-up
  local t0 = os.clock()
  for _ = 1, TICKS do tick(es) end
  return (os.clock() - t0) / TICKS * 1000, kb, es
end

local tms, tkb, tes = measure(make_tables, tick_tables)
local fms, fkb, fes = measure(make_ffi, tick_ffi)
for i = 1, N do assert(tes[i].hp == fes[i - 1].hp, "versions disagree") end
print(string.format("%-12s %8.2f ms per tick %9.1f KB", "tables", tms, tkb))
print(string.format("%-12s %8.2f ms per tick %9.1f KB", "FFI structs", fms, fkb))
```

Output (LuaJIT 2.1):

```text
tables           2.05 ms per tick     104.2 KB
FFI structs      0.79 ms per tick      15.1 KB
```

The struct version is more than twice as fast and uses about a seventh of the memory: each entity is 24 bytes in one contiguous block (two doubles and two ints), against a table with a hash part of four entries, a header and a slot in the array part. The speed comes from the memory layout, not from the arithmetic, which is identical: the inner loop walks memory in order instead of following a pointer to each table.

3. The ring is a C struct with a variable-length array, so its header and storage are one allocation, and `#` works through the metatype's `__len` (LuaJIT ignores `__len` on plain tables unless built with Lua 5.2 compatibility):

```lua
-- Exercise 8.3: a ring buffer backed by an FFI array, for any C type.
local ffi = require("ffi")

-- LuaJIT ignores __len on plain tables (unless built with LUAJIT_ENABLE_LUA52COMPAT),
-- so the ring itself is a cdata struct with a metatype, where __len always works.
local cache = {}                                 -- one metatype per element type

local function ring_type(ctype)
  if cache[ctype] then return cache[ctype] end
  local T = ffi.typeof(ctype)
  -- A struct with a variable-length array: the header and the storage in one block.
  local RT = ffi.typeof("struct { int head, count, cap; $ items[?]; }", T)
  local methods = {}
  function methods.push(r, v)
    if r.count == r.cap then return false end    -- full: caller decides what to do
    r.items[(r.head + r.count) % r.cap] = v
    r.count = r.count + 1
    return true
  end
  function methods.pop(r)
    if r.count == 0 then return nil end
    local v = r.items[r.head]
    r.head = (r.head + 1) % r.cap
    r.count = r.count - 1
    return v
  end
  ffi.metatype(RT, {
    __index = methods,
    __len = function(r) return r.count end,      -- # works on cdata with a metatype
  })
  cache[ctype] = RT
  return RT
end

local function ring_buffer(ctype, capacity)
  local r = ring_type(ctype)(capacity)            -- VLA size first, fields zero-filled
  r.cap = capacity
  return r
end

local d = ring_buffer("double", 3)
print(d:push(1.5), d:push(2.5), d:push(3.5), d:push(4.5), #d)
print(d:pop(), d:pop(), #d)
d:push(9); d:push(10)
print(d:pop(), d:pop(), d:pop(), d:pop(), #d)

ffi.cdef[[ typedef struct { int id; float x, y; } event; ]]
local q = ring_buffer("event", 2)
q:push({ 1, 0.5, 0.25 }); q:push({ id = 2, x = 3, y = 4 })
local e = q:pop()
print(e.id, e.x, e.y, #q)
-- Careful: for a struct, pop returns a reference into the buffer, not a copy.
-- Copy it (ffi.new("event", e)) if you will push again before you are done with it.
local copy = ffi.new("event", q:pop())
q:push({ 3, 0, 0 })
print(copy.id, #q)
```

Output (LuaJIT 2.1):

```text
true	true	true	false	3
1.5	2.5	1
3.5	9	10	nil	0
1	0.5	0.25	1
2	1
```

`push` returns `false` when the ring is full rather than overwriting; a ring for log lines might prefer to overwrite the oldest entry, which is a small change: when the ring is full, advance `head` by one and write without increasing `count`. The comment on `pop` for structs is the important part: indexing a struct array gives a reference into the array, so a popped event is overwritten by the next push unless it is copied.

4. Two C functions, one for a whole array and one for one point:

```c
/* geom2.c: Exercise 8.4 adds a batch and a one-point scale function. */
#include <stddef.h>

typedef struct { double x, y; } point;

void scale(point *pts, size_t n, double k) {
  for (size_t i = 0; i < n; i++) { pts[i].x *= k; pts[i].y *= k; }
}

void scale1(point *p, double k) { p->x *= k; p->y *= k; }
```

```lua
-- Exercise 8.4: one C call over 100,000 points against 100,000 one-point calls.
local ffi = require("ffi")
ffi.cdef[[
  typedef struct { double x, y; } point;
  void scale(point *pts, size_t n, double k);
  void scale1(point *p, double k);
]]
local g = ffi.load("./libgeom2.so")
local N, REPS = 100000, 50
local pts = ffi.new("point[?]", N)
for i = 0, N - 1 do pts[i].x, pts[i].y = i, -i end

local function batch() g.scale(pts, N, 1.0000001) end
local function per_point() for i = 0, N - 1 do g.scale1(pts + i, 1.0000001) end end
local function in_lua()                          -- for comparison: no C call at all
  for i = 0, N - 1 do local p = pts[i]; p.x = p.x * 1.0000001; p.y = p.y * 1.0000001 end
end

for _, c in ipairs({ { "one call, n points", batch }, { "n calls, 1 point", per_point },
                     { "plain Lua loop", in_lua } }) do
  c[2]()
  local t0 = os.clock()
  for _ = 1, REPS do c[2]() end
  print(string.format("%-20s %8.3f ms per 100k points", c[1], (os.clock() - t0) / REPS * 1000))
end
```

```text
$ gcc -O2 -shared -fPIC -o libgeom2.so geom2.c && luajit use_scale.lua
one call, n points      0.071 ms per 100k points
n calls, 1 point        0.272 ms per 100k points
plain Lua loop          0.114 ms per 100k points
```

One call over all the points is nearly four times faster than one call per point, and faster than the same loop written in Lua. Each FFI call is cheap (the JIT compiles it into a direct call), but it still costs a call and stops the JIT from optimizing across it, while the batch version runs one tight loop compiled by the C compiler. The plain Lua loop, compiled by the JIT, sits in between, which is a useful reminder: before moving a loop into C for speed, measure the Lua version under the JIT.

5. A buffer object with a finalizer on its pointer and an explicit `release`:

```lua
-- Exercise 8.5: malloc'd buffers freed by the GC, or early with release().
local ffi = require("ffi")
ffi.cdef[[ void *malloc(size_t n); void free(void *p); ]]

local M = {}
M.live = 0                                        -- how many buffers are allocated now

local Buffer = {}
Buffer.__index = Buffer

local function free_raw(p)
  ffi.C.free(p)
  M.live = M.live - 1
end

function M.new(n)
  local raw = ffi.C.malloc(n)
  if raw == nil then error("out of memory allocating " .. n .. " bytes", 2) end
  M.live = M.live + 1
  -- The cdata pointer carries the finalizer; the Lua table carries the methods.
  return setmetatable({ ptr = ffi.gc(ffi.cast("uint8_t *", raw), free_raw), size = n }, Buffer)
end

function Buffer:release()
  if self.ptr == nil then return false end        -- second call: nothing to do
  free_raw(ffi.gc(self.ptr, nil))                 -- clear the finalizer, then free now
  self.ptr, self.size = nil, 0
  return true
end

function Buffer:bytes()
  assert(self.ptr, "buffer used after release")
  return self.ptr
end

-- Test.
local a, b = M.new(1024), M.new(4096)
a:bytes()[0] = 42
print("live:", M.live)
print("release:", a:release(), "again:", a:release(), "live:", M.live)
print("use after release:", pcall(a.bytes, a))
b = nil
collectgarbage(); collectgarbage()
print("after GC, live:", M.live)
return M
```

Output (LuaJIT 2.1):

```text
live:	2
release:	true	again:	false	live:	1
use after release:	false	cbuf.lua:32: buffer used after release
after GC, live:	0
```

`release` removes the finalizer with `ffi.gc(ptr, nil)` before freeing, so the collector cannot free the same block again, and sets `ptr` to `nil`, so a second `release` returns `false` and any later use fails with a clear error instead of touching freed memory. The finalizer sits on the cdata pointer rather than on the Lua table because LuaJIT, like Lua 5.1, does not run `__gc` on plain tables.

### Chapter 9

1. A userdata owns both the open file and the growing array, so an error raised anywhere (an unreadable item, a failed `realloc`, even a memory error inside `lua_createtable`) leaves them reachable from the stack, and the userdata's `__gc` releases them:

```c
/* readnum.c: Exercise 9.1. read_numbers(path) -> table, leak-free on errors. */
#include <stdio.h>
#include <stdlib.h>
#include <lua.h>
#include <lauxlib.h>
#include <lualib.h>

static int live = 0;                      /* open files + allocated arrays */

/* Everything that must be released lives in one userdata. Its __gc runs
   whether read_numbers returns normally or an error unwinds through it. */
typedef struct { FILE *f; double *data; size_t n, cap; } Reader;

static void reader_release(Reader *r) {
  if (r->f)    { fclose(r->f); r->f = NULL; live--; }
  if (r->data) { free(r->data); r->data = NULL; live--; }
}

static int reader_gc(lua_State *L) {
  reader_release(luaL_checkudata(L, 1, "demo.Reader"));
  return 0;
}

static int read_numbers(lua_State *L) {
  const char *path = luaL_checkstring(L, 1);
  Reader *r = lua_newuserdatauv(L, sizeof(Reader), 0);
  r->f = NULL; r->data = NULL; r->n = r->cap = 0;   /* safe for __gc before anything else */
  luaL_setmetatable(L, "demo.Reader");

  r->f = fopen(path, "r");
  if (!r->f) return luaL_error(L, "cannot open %s", path);
  live++;

  for (;;) {
    double v;
    int got = fscanf(r->f, "%lf", &v);
    if (got == EOF) break;
    if (got != 1)                                    /* not a number: raise; __gc cleans up */
      return luaL_error(L, "%s: item %d is not a number", path, (int)r->n + 1);
    if (r->n == r->cap) {
      size_t cap = r->cap ? r->cap * 2 : 8;
      double *p = realloc(r->data, cap * sizeof(double));
      if (!p) return luaL_error(L, "out of memory");  /* old block still owned by r */
      if (!r->data) live++;                           /* count the array once */
      r->data = p; r->cap = cap;
    }
    r->data[r->n++] = v;
  }

  lua_createtable(L, (int)r->n, 0);
  for (size_t i = 0; i < r->n; i++) {
    lua_pushnumber(L, r->data[i]);
    lua_rawseti(L, -2, (lua_Integer)i + 1);
  }
  reader_release(r);                     /* release now; __gc later finds nothing to do */
  return 1;
}

int main(void) {
  FILE *g = fopen("good.txt", "w"); fputs("1 2.5 -3\n4e2\n", g); fclose(g);
  FILE *b = fopen("bad.txt", "w");  fputs("1 2 three 4\n", b); fclose(b);

  lua_State *L = luaL_newstate();
  luaL_openlibs(L);
  luaL_newmetatable(L, "demo.Reader");
  lua_pushcfunction(L, reader_gc); lua_setfield(L, -2, "__gc");
  lua_pop(L, 1);
  lua_register(L, "read_numbers", read_numbers);

  if (luaL_dostring(L,
      "print(table.concat(read_numbers('good.txt'), ' '))\n"
      "print(pcall(read_numbers, 'bad.txt'))\n"
      "print(pcall(read_numbers, 'missing.txt'))\n"
      "for i = 1, 1000 do pcall(read_numbers, 'bad.txt') end") != LUA_OK)
    fprintf(stderr, "%s\n", lua_tostring(L, -1));
  printf("after 1000 failures, before a collection: %d live\n", live);
  lua_gc(L, LUA_GCCOLLECT, 0);
  printf("after a full collection: %d live\n", live);
  lua_close(L);
  return 0;
}
```

```text
$ gcc -O2 -Wall -o readnum readnum.c -I/usr/include/lua5.4 -llua5.4 && ./readnum
1.0 2.5 -3.0 400.0
false	bad.txt: item 3 is not a number
false	cannot open missing.txt
after 1000 failures, before a collection: 240 live
after a full collection: 0 live
```

Before the collection, the boxes of failed calls are garbage that has not been collected yet, so the counter is not zero; after a full collection, every file and array has been released. On success, the function releases at once rather than waiting for the collector, which matters for files: a program that reads many files in a loop would otherwise run out of file descriptors long before the collector felt any memory pressure.

2. `__eq` and `__lt` added to the binding of Section 9.4:

```c
static int entity_eq(lua_State *L) {
  lua_pushboolean(L, check(L, 1)->id == check(L, 2)->id);
  return 1;
}

static int entity_lt(lua_State *L) {
  lua_pushboolean(L, check(L, 1)->id < check(L, 2)->id);
  return 1;
}
/* in luaopen_entity: */
  lua_pushcfunction(L, entity_eq);       lua_setfield(L, -2, "__eq");
  lua_pushcfunction(L, entity_lt);       lua_setfield(L, -2, "__lt");
```

```lua
-- Exercise 9.2: comparing entities.
local Entity = require("entity")
local a, b = Entity(0, 0), Entity(5, 5)
local a_again = a
print("a == a_again:", a == a_again)              -- same userdata: __eq not even called
print("a == b:", a == b, "a < b:", a < b, "b <= a:", b <= a)
-- table.sort needs only <, so __lt is enough to sort. (b <= a above worked only because
-- this Lua 5.4 build has LUA_COMPAT_5_3, which computes it as not (a < b). Lua 5.5, and
-- 5.4 built without that option, raise an error instead: define __le too if scripts use <=.)
local list = { b, a }
table.sort(list)
print("sorted ids:", list[1].id, list[2].id)
-- Against a table:
local t = { id = a.id }
print("a == t:", a == t)                          -- different types: false, no __eq call
print("a < t:", pcall(function() return a < t end))
```

```text
$ gcc -O2 -Wall -o host host.c entity.c -I/usr/include/lua5.4 -llua5.4 && ./host compare.lua
a == a_again:	true
a == b:	false	a < b:	true	b <= a:	false
sorted ids:	1	2
a == t:	false
a < t:	false	compare.lua:16: bad argument #2 to 'lt' (lantern.Entity expected, got table)
  [C] entity 2 released
  [C] entity 1 released
```

Comparing an entity with a table for equality gives `false` without calling `__eq` at all: Lua calls `__eq` only when both operands are tables or both are full userdata. Ordering is different. For `<`, Lua looks for `__lt` in the first operand and then the second, finds the entity's, and calls it with the table as the second argument; `check` then raises a clear argument error. That is the behaviour you want. A `__lt` that returned `false` for foreign types would make `table.sort` see an inconsistent order and could raise "invalid order function for sorting" far away from the real mistake.

3. `after` now returns an integer handle that is never reused, and `cancel` releases the reference if the timer is still pending:

```c
/* timers.c: Exercise 9.3. The refs.c timer service with handles and cancel(). */
#include <stdio.h>
#include <lua.h>
#include <lauxlib.h>
#include <lualib.h>

#define MAX_TIMERS 16
typedef struct { int ref; lua_Integer handle; double due; } Timer;
typedef struct { Timer timers[MAX_TIMERS]; int count; lua_Integer next; double now; } Service;

static Service *service(lua_State *L) { return lua_touserdata(L, lua_upvalueindex(1)); }

static int after(lua_State *L) {                 /* handle = after(seconds, f) */
  Service *s = service(L);
  double delay = luaL_checknumber(L, 1);
  luaL_checktype(L, 2, LUA_TFUNCTION);
  luaL_argcheck(L, s->count < MAX_TIMERS, 1, "too many timers");
  lua_settop(L, 2);
  int ref = luaL_ref(L, LUA_REGISTRYINDEX);
  lua_Integer h = ++s->next;                     /* never reused, unlike a ref or a slot */
  s->timers[s->count++] = (Timer){ ref, h, s->now + delay };
  lua_pushinteger(L, h);
  return 1;
}

static int cancel(lua_State *L) {                /* ok = cancel(handle) */
  Service *s = service(L);
  lua_Integer h = luaL_checkinteger(L, 1);
  for (int i = 0; i < s->count; i++) {
    if (s->timers[i].handle == h) {
      luaL_unref(L, LUA_REGISTRYINDEX, s->timers[i].ref);
      s->timers[i] = s->timers[--s->count];
      lua_pushboolean(L, 1);
      return 1;
    }
  }
  lua_pushboolean(L, 0);                         /* fired, cancelled or never existed */
  return 1;
}

static void advance(lua_State *L, Service *s, double dt) {
  s->now += dt;
  for (int i = 0; i < s->count; ) {
    if (s->timers[i].due <= s->now + 1e-9) {
      int ref = s->timers[i].ref;
      s->timers[i] = s->timers[--s->count];     /* removed before the call, so a callback */
      lua_rawgeti(L, LUA_REGISTRYINDEX, ref);   /* that cancels itself finds nothing */
      luaL_unref(L, LUA_REGISTRYINDEX, ref);
      lua_pushnumber(L, s->now);
      if (lua_pcall(L, 1, 0, 0) != LUA_OK) {
        fprintf(stderr, "timer error: %s\n", lua_tostring(L, -1));
        lua_pop(L, 1);
      }
      i = 0;                                     /* a callback may have changed the list */
    } else i++;
  }
}

int main(void) {
  lua_State *L = luaL_newstate();
  luaL_openlibs(L);
  Service *s = lua_newuserdatauv(L, sizeof(Service), 0);
  s->count = 0; s->next = 0; s->now = 0;
  lua_pushvalue(L, -1); lua_pushcclosure(L, after, 1);  lua_setglobal(L, "after");
  lua_pushvalue(L, -1); lua_pushcclosure(L, cancel, 1); lua_setglobal(L, "cancel");
  lua_setfield(L, LUA_REGISTRYINDEX, "timer.service");
  if (luaL_dostring(L,
      "local a = after(0.2, function(t) print('a fired', t) end)\n"
      "local b = after(0.3, function(t) print('b fired (should not happen)') end)\n"
      "print('cancel b:', cancel(b), 'again:', cancel(b))\n"
      "local self_h\n"
      "self_h = after(0.1, function(t) print('c fired, cancels itself:', cancel(self_h)) end)\n"
      "after(0.4, function() print('cancel a after it fired:', cancel(a)) end)\n"
      "print('cancel unknown handle:', cancel(999))") != LUA_OK)
    fprintf(stderr, "%s\n", lua_tostring(L, -1));
  for (int frame = 0; frame < 5; frame++) advance(L, s, 0.1);
  printf("timers left: %d\n", s->count);
  lua_close(L);
  return 0;
}
```

```text
$ gcc -O2 -Wall -o timers timers.c -I/usr/include/lua5.4 -llua5.4 && ./timers
cancel b:	true	again:	false
cancel unknown handle:	false
c fired, cancels itself:	false
a fired	0.2
cancel a after it fired:	false
timers left: 0
```

An integer handle is safer than a light userdata pointing into the timer array (slots move when timers are removed) and safer than returning the registry reference itself (references are reused after `luaL_unref`, so a stale handle could cancel someone else's timer). Because the timer is removed before its callback runs, cancelling a timer that has fired, including from inside its own callback, finds nothing and returns `false`. The loop in `advance` restarts after each callback, since a callback may add or cancel timers and so reorder the array.

4. `wait` yields with a continuation, so that when the host resumes the thread, `wait` can return a value computed at that moment, the time actually slept. Everything the continuation needs (here, the start time) must be on the thread's stack, since the C frame of `l_wait` is gone after the yield:

```c
/* yieldk.c: Exercise 9.4. wait(seconds) yields with lua_yieldk; when the host
   resumes the thread, the continuation returns the time actually slept. */
#include <stdio.h>
#include <lua.h>
#include <lauxlib.h>
#include <lualib.h>

static double now = 0.0;                    /* the host's clock, advanced by the loop */

typedef struct { lua_State *co; int ref; double wake; const char *name; int done; } Task;

static int wait_k(lua_State *L, int status, lua_KContext ctx) {
  (void)status;
  double start = *(double *)lua_touserdata(L, (int)ctx);  /* saved on the thread's stack */
  lua_pushnumber(L, now - start);                         /* result of wait() */
  return 1;
}

static int l_wait(lua_State *L) {
  double secs = luaL_checknumber(L, 1);
  luaL_argcheck(L, secs >= 0, 1, "negative wait");
  /* The C frame is gone after the yield, so any state the continuation needs must
     live on the Lua stack (or in ctx). We keep the start time in a small userdata. */
  double *start = lua_newuserdatauv(L, sizeof(double), 0);
  *start = now;
  int slot = lua_gettop(L);
  lua_pushnumber(L, now + secs);                          /* tell the host when to wake us */
  return lua_yieldk(L, 1, (lua_KContext)slot, wait_k);
}

static const char *scripts[3][2] = {
  { "fast",   "for i = 1, 3 do print(('  t=%.1f fast  %d'):format(clock(), i)); wait(0.2) end" },
  { "slow",   "for i = 1, 2 do print(('  t=%.1f slow  %d'):format(clock(), i))\n"
              "  local slept = wait(0.5); print(('  slow slept %.1f'):format(slept)) end" },
  { "once",   "print(('  t=%.1f once  waits 0.3'):format(clock())); wait(0.3); print('  once done')" },
};

static int l_clock(lua_State *L) { lua_pushnumber(L, now); return 1; }

static void resume(lua_State *L, Task *t) {
  int nres;
  int st = lua_resume(t->co, L, 0, &nres);
  if (st == LUA_YIELD) {
    t->wake = lua_tonumber(t->co, -1);
    lua_pop(t->co, nres);
  } else {
    if (st != LUA_OK) fprintf(stderr, "%s: %s\n", t->name, lua_tostring(t->co, -1));
    t->done = 1;
    luaL_unref(L, LUA_REGISTRYINDEX, t->ref);  /* let the thread be collected */
  }
}

int main(void) {
  lua_State *L = luaL_newstate();
  luaL_openlibs(L);
  lua_register(L, "wait", l_wait);
  lua_register(L, "clock", l_clock);
  Task tasks[3];
  for (int i = 0; i < 3; i++) {
    tasks[i].co = lua_newthread(L);
    tasks[i].ref = luaL_ref(L, LUA_REGISTRYINDEX);       /* keep the thread alive */
    tasks[i].name = scripts[i][0];
    tasks[i].done = 0;
    tasks[i].wake = 0.0;
    if (luaL_loadstring(tasks[i].co, scripts[i][1]) != LUA_OK) {
      fprintf(stderr, "%s\n", lua_tostring(tasks[i].co, -1));
      return 1;
    }
  }
  for (int frame = 0; frame <= 12; frame++, now = frame * 0.1) {
    for (int i = 0; i < 3; i++)
      if (!tasks[i].done && tasks[i].wake <= now + 1e-9) resume(L, &tasks[i]);
  }
  lua_close(L);
  return 0;
}
```

```text
$ gcc -O2 -Wall -o yieldk yieldk.c -I/usr/include/lua5.4 -llua5.4 && ./yieldk
  t=0.0 fast  1
  t=0.0 slow  1
  t=0.0 once  waits 0.3
  t=0.2 fast  2
  once done
  t=0.4 fast  3
  slow slept 0.5
  t=0.5 slow  2
  slow slept 0.5
```

A plain `lua_yield` would be enough if `wait` returned nothing; Chapter 14's `cwait.c` does exactly that. The continuation earns its place when the C function has work left to do after the resume: return a result, check a cancellation flag, or loop and yield again.

5. The version macros of Section 9.8, plus a warning function that keeps its state (on or off, in the middle of a multi-part message, the script's name) in the `ud` pointer:

```c
/* host2.c: Exercise 9.5. One host for Lua 5.4 and 5.5, with a warning function
   that prefixes each warning with the script's name. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <lua.h>
#include <lauxlib.h>
#include <lualib.h>

#if LUA_VERSION_NUM >= 505
#  define lantern_newstate(f, ud)  lua_newstate((f), (ud), luaL_makeseed(NULL))
#  define lantern_closethread(co, from)  lua_closethread((co), (from))
#elif LUA_VERSION_NUM == 504
#  define lantern_newstate(f, ud)  lua_newstate((f), (ud))
#  if LUA_VERSION_RELEASE_NUM >= 50406
#    define lantern_closethread(co, from)  lua_closethread((co), (from))
#  else
#    define lantern_closethread(co, from)  lua_resetthread(co)
#  endif
#else
#  error "this host needs Lua 5.4 or 5.5"
#endif

static void *alloc(void *ud, void *p, size_t osize, size_t nsize) {
  (void)ud; (void)osize;
  if (nsize == 0) { free(p); return NULL; }
  return realloc(p, nsize);
}

/* Warning state: the script name, whether warnings are on, and whether we are in
   the middle of a multi-part message (lua_warning with tocont = 1). */
typedef struct { const char *script; int on; int midline; } WarnState;

static void warnf(void *ud, const char *msg, int tocont) {
  WarnState *w = ud;
  if (!w->midline && msg[0] == '@') {          /* control message: "@on" / "@off" */
    if (strcmp(msg, "@on") == 0) w->on = 1;
    else if (strcmp(msg, "@off") == 0) w->on = 0;
    return;
  }
  if (!w->on) { w->midline = tocont; return; }
  if (!w->midline) fprintf(stdout, "[%s] warning: ", w->script);
  fputs(msg, stdout);
  if (!tocont) fputc('\n', stdout);
  w->midline = tocont;
}

int main(int argc, char **argv) {
  const char *script = argc > 1 ? argv[1] : "script.lua";
  lua_State *L = lantern_newstate(alloc, NULL);
  if (!L) return 1;
  luaL_openlibs(L);
  WarnState w = { script, 1, 0 };              /* on from the start, in both versions */
  lua_setwarnf(L, warnf, &w);
  printf("%s host\n", LUA_RELEASE);
  if (luaL_dofile(L, script) != LUA_OK) {
    fprintf(stderr, "%s\n", lua_tostring(L, -1));
    lua_close(L);
    return 1;
  }
  lua_close(L);
  return 0;
}
```

```lua
warn("first ", "warning, in ", "three parts")
warn("@off")
warn("this one is hidden")
warn("@on")
setmetatable({}, { __gc = function() error("finalizer failed") end })
collectgarbage()                  -- the failed finalizer is reported as a warning
print("script finished")
```

```text
$ gcc -O2 -Wall -o host2 host2.c -I/usr/include/lua5.4 -llua5.4 && ./host2 warns.lua
Lua 5.4.6 host
[warns.lua] warning: first warning, in three parts
[warns.lua] warning: error in __gc (warns.lua:5: finalizer failed)
script finished
```

Against the Lua 5.5.1 headers (here in `lua-5.5.1/src`), the same file compiles without warnings, and the preprocessor picks the three-argument `lua_newstate`:

```text
$ gcc -Wall -fsyntax-only -Ilua-5.5.1/src host2.c && echo "host2.c: no errors, no warnings" && gcc -E -P -Ilua-5.5.1/src host2.c | tr -s ' \n' ' ' | grep -o 'L = lua_newstate([^;]*'
host2.c: no errors, no warnings
L = lua_newstate((alloc), (((void *)0)), luaL_makeseed(((void *)0)))
```

**Not run on 5.5:** no Lua 5.5 library was available to link against here, so the 5.5 build was checked by compiling only. The warning function has to handle three details: control messages (`@on`, `@off`) arrive as single, complete messages; a warning made of several pieces (`warn("a", "b")`) arrives as several calls with `tocont` set on all but the last, so the prefix must be printed only at the start; and the function is shared by every warning in the state, including the "error in __gc" reports that Lua itself emits.

### Chapter 10

Exercises 1, 3, 4 and 5 change only the boot module, so one new version, `boot2.lua`, answers them together, and a small driver plays the part of the C host. Exercise 2 needs the C side as well.

```lua
-- boot2.lua: Lantern's boot module with the Chapter 10 exercises added:
-- migrate on reload (10.1), owner tracking for per-script budgets (10.2),
-- an event API (10.3), and dependency-ordered reloads (10.4).
local lantern = {}
local scripts = {}      -- name -> { module, failures, disabled, gen }
local entities = {}     -- list of { id = n, script = name, state = table }
local handlers = {}     -- event -> list of { script = name, gen = n, f = function }
local deps = {}         -- name -> set of script names it uses
local next_id, next_gen = 1, 1

lantern.verbose = true
local function log(fmt, ...)
  if lantern.verbose then io.write("  [lantern] ", string.format(fmt, ...), "\n") end
end

-- 10.2: tell the host whose code is running, if the host offers the hook.
local set_owner = rawget(_G, "lantern_set_owner") or function() end
local function as(name, f, ...)
  set_owner(name)
  local r = table.pack(xpcall(f, function(m) return debug.traceback(tostring(m), 2) end, ...))
  set_owner(nil)
  return table.unpack(r, 1, r.n)
end

local api = { math = math, string = string, table = table, pairs = pairs,
              ipairs = ipairs, tostring = tostring, type = type, error = error }
function api.say(...) io.write("  [script] ", table.concat({ ... }, " "), "\n") end

local load_module                                 -- defined below; use() needs it

-- Each script gets its own environment, so `on` and `use` know who is calling.
local function make_env(name, gen)
  local env = {}
  function env.on(event, f)                       -- 10.3
    local list = handlers[event] or {}
    handlers[event] = list
    list[#list + 1] = { script = name, gen = gen, f = f }
  end
  function env.use(lib)                           -- 10.4: a shared library script
    deps[name] = deps[name] or {}
    deps[name][lib] = true
    local s = scripts[lib]
    if not s then
      local mod, err = load_module(lib)
      if not mod then error("cannot use " .. lib .. ": " .. err, 2) end
      s = mod
    end
    return s.module
  end
  return setmetatable(env, { __index = api })
end

local function drop_handlers(name, keep)          -- remove a script's handlers, except gen keep
  for _, list in pairs(handlers) do
    for i = #list, 1, -1 do
      if list[i].script == name and list[i].gen ~= keep then table.remove(list, i) end
    end
  end
end

-- Load (or reload) a script. Returns the record; on failure, removes whatever the
-- half-loaded chunk registered and returns nil, err.
function load_module(name)
  local gen = next_gen; next_gen = next_gen + 1
  local path = "scripts/" .. name .. ".lua"
  local chunk, err = loadfile(path, "t", make_env(name, gen))
  local ok, mod = false, err
  if chunk then ok, mod = as(name, chunk) end
  if ok and type(mod) ~= "table" then ok, mod = false, path .. ": a script must return a table" end
  if not ok then                                  -- forget what the broken chunk registered
    for _, list in pairs(handlers) do
      for i = #list, 1, -1 do if list[i].gen == gen then table.remove(list, i) end end
    end
    return nil, mod
  end
  local s = scripts[name] or { failures = 0 }
  s.module, s.gen = mod, gen
  scripts[name] = s
  return s
end

function lantern.spawn(name)
  local s = scripts[name]
  if not s then
    local err
    s, err = load_module(name)
    if not s then log("cannot load %s: %s", name, err); return nil end
  end
  local e = { id = next_id, script = name, state = {} }
  next_id = next_id + 1
  if s.module.init then as(name, s.module.init, e.state) end
  entities[#entities + 1] = e
  return e.id
end

local function copy(t) local c = {}; for k, v in pairs(t) do c[k] = v end; return c end

-- 10.1: reload with migration. States are migrated on copies and committed only if
-- every migration succeeds, so a failing migrate leaves the old code and states alone.
function lantern.reload(name)
  local s = scripts[name]
  if not s then return end
  local old_mod, old_gen = s.module, s.gen
  local new, err = load_module(name)
  if not new then log("reload of %s rejected, old version kept: %s", name, err); return end
  local mod = new.module
  if mod.version ~= old_mod.version and mod.migrate then
    local migrated = {}
    for _, e in ipairs(entities) do
      if e.script == name then
        local st = copy(e.state)
        local ok, merr = as(name, mod.migrate, st, old_mod.version)
        if not ok then
          s.module, s.gen = old_mod, old_gen          -- roll back
          drop_handlers(name, old_gen)
          log("migration of %s failed, old version kept: %s", name, merr:match("^[^\n]*"))
          return
        end
        migrated[e] = st
      end
    end
    for e, st in pairs(migrated) do e.state = st end
    log("migrated %s from version %s to %s", name, tostring(old_mod.version), tostring(mod.version))
  end
  drop_handlers(name, new.gen)                    -- 10.3: old version's handlers go
  s.failures, s.disabled = 0, false
  log("reloaded %s", name)
end

-- 10.4: reload a list of changed files in dependency order. Every script that uses a
-- changed one is reloaded too, after it, because it holds the old module table.
function lantern.reload_changed(changed)
  local need = {}
  local function mark(n)
    if need[n] then return end
    need[n] = true
    for user, used in pairs(deps) do if used[n] then mark(user) end end
  end
  for _, n in ipairs(changed) do mark(n) end
  local order, state = {}, {}
  local function visit(n)                         -- depth-first: dependencies first
    if state[n] == "done" then return end
    if state[n] == "visiting" then error("dependency cycle through " .. n) end
    state[n] = "visiting"
    for d in pairs(deps[n] or {}) do if need[d] then visit(d) end end
    state[n] = "done"
    order[#order + 1] = n
  end
  local names = {}
  for n in pairs(need) do names[#names + 1] = n end
  table.sort(names)                               -- deterministic order among equals
  for _, n in ipairs(names) do visit(n) end
  for _, n in ipairs(order) do lantern.reload(n) end
  return order
end

local function quarantine(name, why)
  scripts[name].disabled = true
  for i = #entities, 1, -1 do
    if entities[i].script == name then table.remove(entities, i) end
  end
  drop_handlers(name, nil)                        -- 10.3: and its handlers
  log("script %s disabled: %s", name, why)
end

local function failed(name, id, err)
  local s = scripts[name]
  s.failures = s.failures + 1
  local first = tostring(err):match("^[^\n]*")
  if first == "not enough memory" or s.failures >= 3 then quarantine(name, first); return true end
  log("error in %s (%s), failure %d of 3: %s", name, id, s.failures, first)
end

function lantern.update(dt)
  local quarantined = false
  for i = 1, #entities do
    local e = entities[i]
    local s = e and scripts[e.script]
    if s and not s.disabled and s.module.update then
      local ok, err = as(e.script, s.module.update, e.state, dt)
      if not ok and failed(e.script, "entity " .. e.id, err) then quarantined = true end
    end
  end
  if quarantined then collectgarbage() end
end

-- 10.3: the host calls emit; handlers run protected and count as their script's failures.
function lantern.emit(event, payload)
  local list = handlers[event]
  if not list then return 0 end
  local snapshot = { table.unpack(list) }          -- handlers may (un)register while we run
  for _, h in ipairs(snapshot) do
    if not scripts[h.script].disabled then
      local ok, err = as(h.script, h.f, payload)
      if not ok then failed(h.script, "on " .. event, err) end
    end
  end
  return #snapshot
end

function lantern.handler_count()
  local n = 0
  for _, list in pairs(handlers) do n = n + #list end
  return n
end

function lantern.report()
  local parts = {}
  for _, e in ipairs(entities) do
    local extra = {}
    for k, v in pairs(e.state) do
      if type(v) ~= "table" then extra[#extra + 1] = k .. "=" .. tostring(v) end
    end
    table.sort(extra)
    parts[#parts + 1] = string.format("%s#%d(%s)", e.script, e.id, table.concat(extra, ","))
  end
  return table.concat(parts, " ")
end

return lantern
```

The design decisions behind it:

1. **Migration (10.1).** `reload` loads the new version first, and only then, if `version` changed and the module exports `migrate`, migrates each entity's state. It migrates *copies* and swaps them in only when every migration succeeded, so a migration that fails halfway leaves the old code and every old state exactly as they were. Without the copies, a failure on the third entity would leave two entities in the new format running old code.
2. **Events (10.3).** Each script gets its own environment table, which holds its own `on` (and `use`), so a handler is recorded with the name of the script that registered it and the *generation* (load number) of the code that did. A successful reload drops the handlers of older generations; a rejected reload drops the handlers that the broken chunk registered before it failed; quarantine drops all of a script's handlers. `emit` runs handlers under the same protection and failure counting as `update`, and walks a snapshot of the list, because a handler may register or remove handlers while it runs.
3. **Dependency order (10.4).** A script that calls `use("util")` keeps the module table it received, so reloading `util` alone would leave it calling the old functions. `reload_changed` therefore reloads every script that depends, directly or not, on a changed one, in dependency order (a depth-first topological sort, which also detects cycles).

The driver writes the scripts, then calls the boot module as the host would:

```lua
-- run10.lua: drives boot2.lua the way the C host would, for Exercises 10.1, 10.3-10.5.
local function write(name, text)
  local f = assert(io.open("scripts/" .. name .. ".lua", "w")); f:write(text); f:close()
end
os.execute("mkdir -p scripts")
local lantern = dofile("boot2.lua")

print("-- 10.1 migrate")
write("walker", [[
local M = { version = 1 }
function M.init(s) s.pos = 0 end
function M.update(s) s.pos = s.pos + 1 end
return M]])
lantern.spawn("walker"); lantern.spawn("walker")
lantern.update(1); lantern.update(1)
print(lantern.report())
write("walker", [[
local M = { version = 2 }
function M.migrate(s, old) s.x, s.pos = s.pos * 10, nil end   -- pos renamed x, new units
function M.update(s) s.x = s.x + 10 end
return M]])
lantern.reload("walker"); lantern.update(1)
print(lantern.report())
write("walker", [[
local M = { version = 3 }
function M.migrate(s) error("bad migration") end
function M.update(s) s.x = -1 end
return M]])
lantern.reload("walker"); lantern.update(1)
print(lantern.report())

print("-- 10.3 events")
write("door", [[
local M = {}
on("button", function(p) say("door opens for", p.who) end)
function M.update() end
return M]])
write("flaky", [[
local M = {}
on("button", function() error("handler bug") end)
function M.update() end
return M]])
lantern.spawn("door"); lantern.spawn("flaky")
print("handlers:", lantern.handler_count())
for i = 1, 3 do lantern.emit("button", { who = "player" .. i }) end
print("handlers after flaky was quarantined:", lantern.handler_count())
write("door", [[
local M = {}
on("button", function(p) say("door v2 opens for", p.who) end)
function M.update() end
return M]])
lantern.reload("door")
print("handlers after reloading door:", lantern.handler_count())
lantern.emit("button", { who = "player4" })
write("door", "on('button', function() end) return 42")   -- broken: registers, then fails
lantern.reload("door")
print("handlers after a rejected reload:", lantern.handler_count())

print("-- 10.4 dependency order")
write("util", "return { version = 1, step = function() return 1 end }")
write("ai", [[
local util = use("util")
local M = {}
function M.init(s) s.v = 0 end
function M.update(s) s.v = s.v + util.step() end
return M]])
write("boss", [[
local ai = use("ai")
local M = {}
function M.update() end
return M]])
lantern.spawn("ai"); lantern.spawn("boss")
lantern.update(1)
write("util", "return { version = 2, step = function() return 100 end }")
print("reload order:", table.concat(lantern.reload_changed({ "util" }), " -> "))
lantern.update(1)
print(lantern.report():match("ai#%d+%b()"))

print("-- 10.5 reload 1000 times")
write("door", [[
local M = {}
local big = string.rep("door data ", 1000)       -- 10 KB per loaded version
on("button", function(p) return #big end)
function M.update() end
return M]])
lantern.reload("door")
lantern.verbose = false
collectgarbage(); collectgarbage()
local before = collectgarbage("count")
for _ = 1, 1000 do lantern.reload("door") end
collectgarbage(); collectgarbage()
print(string.format("heap change after 1000 reloads: %.1f KB, handlers: %d",
  collectgarbage("count") - before, lantern.handler_count()))
```

Output (Lua 5.5):

```text
-- 10.1 migrate
walker#1(pos=2) walker#2(pos=2)
  [lantern] migrated walker from version 1 to 2
  [lantern] reloaded walker
walker#1(x=30) walker#2(x=30)
  [lantern] migration of walker failed, old version kept: scripts/walker.lua:2: bad migration
walker#1(x=40) walker#2(x=40)
-- 10.3 events
handlers:	2
  [script] door opens for player1
  [lantern] error in flaky (on button), failure 1 of 3: scripts/flaky.lua:2: handler bug
  [script] door opens for player2
  [lantern] error in flaky (on button), failure 2 of 3: scripts/flaky.lua:2: handler bug
  [script] door opens for player3
  [lantern] script flaky disabled: scripts/flaky.lua:2: handler bug
handlers after flaky was quarantined:	1
  [lantern] reloaded door
handlers after reloading door:	1
  [script] door v2 opens for player4
  [lantern] reload of door rejected, old version kept: scripts/door.lua: a script must return a table
handlers after a rejected reload:	1
-- 10.4 dependency order
  [lantern] reloaded util
  [lantern] reloaded ai
  [lantern] reloaded boss
reload order:	util -> ai -> boss
ai#5(v=101)
-- 10.5 reload 1000 times
  [lantern] reloaded door
heap change after 1000 reloads: -0.2 KB, handlers: 1
```

The migration renamed `pos` to `x` and changed its units in both entities; the third version's migration failed, and both entities kept their migrated state and the version 2 code (their `x` went on growing by 10). The flaky handler was quarantined after three failures and its registration went with it; reloading `door` replaced its handler rather than adding a second one, and the rejected reload left the count at 1. Changing `util` reloaded `ai` and `boss` after it, and `ai` now uses the new `step`.

**10.5.** The last block of the driver is the test: 1,000 reloads of a script that registers a handler and holds a 10 KB string, followed by a full collection. The heap is back where it started, within a fraction of a kilobyte, and there is still exactly one handler. Had the old handlers survived, each would have kept its version's string alive through its closure, about 10 MB after 1,000 reloads; that is the leak this test is designed to catch, and it belongs in the test suite of any host with hot reload.

**10.2.** A per-script budget needs to know, for every block, which script allocated it, because blocks are freed later by the collector while some other script, or the host, is running. The allocator below puts a small header in front of each block recording its size and owner; `lantern_set_owner`, called by `boot2.lua` around every script call (the `as` helper), selects the owner for new blocks:

```c
/* owners.c: Exercise 10.2. Per-script memory budgets. Every block carries a
   small header naming the script that allocated it, so a block freed later,
   by the collector, while another script runs, is still charged correctly. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stddef.h>
#include <lua.h>
#include <lauxlib.h>
#include <lualib.h>

#define MAX_OWNERS 16
typedef struct { char name[32]; size_t used, peak, limit; } Owner;
typedef struct { Owner owners[MAX_OWNERS]; int count, current; } Budget;

/* The header keeps blocks aligned like malloc's own result. */
typedef union { struct { size_t size; int owner; } h; max_align_t align; } Header;

static void *owner_alloc(void *ud, void *ptr, size_t osize, size_t nsize) {
  Budget *b = ud;
  (void)osize;                                   /* the header knows the real size */
  Header *old = ptr ? (Header *)ptr - 1 : NULL;
  int who = old ? old->h.owner : b->current;     /* a block stays charged to its creator */
  Owner *o = &b->owners[who];
  size_t before = old ? old->h.size : 0;
  if (nsize == 0) { o->used -= before; free(old); return NULL; }
  if (nsize > before && o->limit && o->used + (nsize - before) > o->limit)
    return NULL;                                 /* this script is over its own budget */
  Header *n = realloc(old, sizeof(Header) + nsize);
  if (!n) return NULL;
  n->h.size = nsize; n->h.owner = who;
  o->used = o->used - before + nsize;
  if (o->used > o->peak) o->peak = o->used;
  return n + 1;
}

static int find_owner(Budget *b, const char *name) {
  for (int i = 0; i < b->count; i++) if (strcmp(b->owners[i].name, name) == 0) return i;
  if (b->count == MAX_OWNERS) return 0;          /* table full: charge the host */
  Owner *o = &b->owners[b->count];
  snprintf(o->name, sizeof o->name, "%s", name);
  o->used = o->peak = 0;
  o->limit = 512 * 1024;                         /* 512 KB per script */
  return b->count++;
}

/* lantern_set_owner(name) before a script call, lantern_set_owner(nil) after. */
static int set_owner(lua_State *L) {
  Budget *b = lua_touserdata(L, lua_upvalueindex(1));
  b->current = lua_isnoneornil(L, 1) ? 0 : find_owner(b, luaL_checkstring(L, 1));
  return 0;
}

static void write_file(const char *path, const char *text) {
  FILE *f = fopen(path, "w");
  if (f) { fputs(text, f); fclose(f); }
}

int main(void) {
  static Budget budget;                          /* owner 0 is the host and boot module */
  snprintf(budget.owners[0].name, sizeof budget.owners[0].name, "(host)");
  budget.count = 1;
  lua_State *L = lua_newstate(owner_alloc, &budget);
  luaL_openlibs(L);
  lua_pushlightuserdata(L, &budget);
  lua_pushcclosure(L, set_owner, 1);
  lua_setglobal(L, "lantern_set_owner");

  write_file("scripts/mover.lua",
    "local M = {}\nfunction M.init(s) s.x = 0 end\n"
    "function M.update(s) s.x = s.x + 1 end\nreturn M\n");
  write_file("scripts/cache.lua",                /* grows to about 200 KB, then stops */
    "local M = {}\nfunction M.init(s) s.t = {} end\n"
    "function M.update(s) if #s.t < 4 then s.t[#s.t + 1] = string.rep('c', 50000) end end\n"
    "return M\n");
  write_file("scripts/hog.lua",                  /* grows without limit */
    "local M = {}\nfunction M.init(s) s.junk = {} end\n"
    "function M.update(s) s.junk[#s.junk + 1] = string.rep('x', 100000) end\nreturn M\n");

  if (luaL_dofile(L, "boot2.lua") != LUA_OK) { fprintf(stderr, "%s\n", lua_tostring(L, -1)); return 1; }
  int boot = luaL_ref(L, LUA_REGISTRYINDEX);
  const char *names[] = { "mover", "cache", "hog" };
  for (int i = 0; i < 3; i++) {
    lua_rawgeti(L, LUA_REGISTRYINDEX, boot);
    lua_getfield(L, -1, "spawn"); lua_pushstring(L, names[i]); lua_call(L, 1, 0);
    lua_pop(L, 1);
  }
  for (int frame = 1; frame <= 8; frame++) {
    lua_rawgeti(L, LUA_REGISTRYINDEX, boot);
    lua_getfield(L, -1, "update"); lua_pushnumber(L, 1.0 / 60);
    if (lua_pcall(L, 1, 0, 0) != LUA_OK) { printf("update: %s\n", lua_tostring(L, -1)); lua_pop(L, 1); }
    lua_pop(L, 1);
  }
  lua_gc(L, LUA_GCCOLLECT, 0);
  printf("%-8s %10s %10s %10s\n", "owner", "now KB", "peak KB", "limit KB");
  for (int i = 0; i < budget.count; i++) {
    Owner *o = &budget.owners[i];
    printf("%-8s %10zu %10zu %10s\n", o->name, o->used / 1024, o->peak / 1024,
           o->limit ? "512" : "none");
  }
  lua_close(L);
  size_t left = 0;
  for (int i = 0; i < budget.count; i++) left += budget.owners[i].used;
  printf("after lua_close: %zu bytes still charged\n", left);
  return 0;
}
```

```text
$ mkdir -p scripts && gcc -O2 -Wall -o owners owners.c -I/usr/include/lua5.4 -llua5.4 && ./owners
  [lantern] script hog disabled: not enough memory
owner        now KB    peak KB   limit KB
(host)           43         55       none
mover             0          0        512
cache           196        245        512
hog               0        489        512
after lua_close: 0 bytes still charged
```

`hog` hit its own 512 KB limit and was quarantined, while `cache`, which also allocated a few hundred kilobytes, ran untouched; with Chapter 10's single shared budget, `hog` could just as well have made `cache`'s next allocation fail. Two limitations are worth knowing. Short strings are interned, so a string that two scripts both create is charged to whichever created it first. And a block keeps its first owner when it grows, so a table created by the boot module (such as an entity's state table) is charged to the host even when a script fills it; this is why `mover` shows nothing. The header costs 32 bytes per block on a typical 64-bit system (the size of `max_align_t`, which keeps the blocks correctly aligned), which for a state with many small objects is a large share of memory, so a production host would enable this accounting in development builds or only for untrusted scripts.

### Chapter 11

1. and 2. Both changes go into a copy of the sandbox, `sandbox2.lua`. The output budget is one more sticky stop:

```lua
  local max_output = opts.max_output or 64 * 1024            -- 11.1: bytes a run may print
  local out = opts.print or print
  -- ...
  -- Exercise 11.1: count what a script prints; passing the limit is a sticky stop
  -- like any other budget, so pcall cannot swallow it.
  local function s_print(...)
    local parts = pack(...)
    for i = 1, parts.n do parts[i] = tostring(parts[i]) end
    local line = table.concat(parts, "\t", 1, parts.n)
    box.printed = box.printed + #line + 1
    if box.printed > max_output then exceeded = "output"; error(EXCEEDED, 0) end
    out(line)
  end

  -- ... and in the hardened environment:
    for name, f in pairs(safe) do env.string[name] = f end   -- 11.2
    env.print = s_print                                    -- 11.1
```

For the pattern functions, the limits the exercise asks for (subjects of at most 10,000 bytes, at most three `-` or `*` quantifiers) are not enough on their own: `c_atomic.lua`'s pattern `'.-.-.-b'` has exactly three quantifiers on a 300-byte subject, passes both rules, and still blocks for seconds, as Section 11.6 measured. The cost of a pattern grows like a power of the subject length, one power per quantifier, so the solution adds a third rule that bounds that estimate. The wrappers are installed both in the environment's `string` table and in the guarded string metatable, because `("a"):find(p)` goes through the metatable:

```lua
-- Exercise 11.2: pattern functions run in C, where no hook can stop them, so refuse
-- calls whose worst case is too slow. Each quantifier (*, +, -) can add a level of
-- backtracking, and an unanchored pattern is tried at every start position, so the
-- worst case grows like n^(k+1) for k quantifiers on n bytes (n^k when anchored).
local MAX_SUBJECT, MAX_QUANT, MAX_COST = 10000, 3, 1e8
local function quantifiers(p)
  local k, i, n = 0, 1, #p
  while i <= n do
    local c = p:sub(i, i)
    if c == "%" then i = i + 2                          -- escaped character: not special
    elseif c == "[" then                                -- skip a set: '-' there is a range
      i = i + 1
      if p:sub(i, i) == "^" then i = i + 1 end
      if p:sub(i, i) == "]" then i = i + 1 end
      while i <= n and p:sub(i, i) ~= "]" do
        if p:sub(i, i) == "%" then i = i + 1 end
        i = i + 1
      end
      i = i + 1
    else
      if (c == "*" or c == "+" or c == "-") and i > 1 then k = k + 1 end
      i = i + 1
    end
  end
  return k
end
local function check_pattern(fname, s, p, plain)
  s, p = tostring(s), tostring(p)
  if #s > MAX_SUBJECT then error(fname .. ": subject longer than " .. MAX_SUBJECT .. " bytes", 3) end
  if plain then return end
  local k = quantifiers(p)
  if k > MAX_QUANT then error(fname .. ": pattern has more than " .. MAX_QUANT .. " quantifiers", 3) end
  local cost = (#s) ^ (p:sub(1, 1) == "^" and k or k + 1)   -- (#s)^k: # binds looser than ^
  if cost > MAX_COST then error(fname .. ": pattern too costly for a subject this long", 3) end
end
local real = { find = string.find, match = string.match, gmatch = string.gmatch, gsub = string.gsub }
local safe = {
  find = function(s, p, init, plain) check_pattern("find", s, p, plain); return real.find(s, p, init, plain) end,
  match = function(s, p, init) check_pattern("match", s, p); return real.match(s, p, init) end,
  gmatch = function(s, p, init) check_pattern("gmatch", s, p); return real.gmatch(s, p, init) end,
  gsub = function(s, p, r, n) check_pattern("gsub", s, p); return real.gsub(s, p, r, n) end,
}

-- in lock_strings, after the guarded copy is made:
for name, f in pairs(safe) do guarded[name] = f end       -- 11.2: method calls too
```

```lua
-- Exercises 11.1 and 11.2 against the hardened sandbox.
package.path = "./?.lua;" .. package.path
local sandbox = require("sandbox2")
local lines = 0
local box = sandbox.new({ max_output = 200, print = function() lines = lines + 1 end })

print("11.1", box.run("for i = 1, 1e6 do print('spam', i) end"))
print("     lines that reached the host:", lines)
lines = 0
print("11.1", box.run([[
  for i = 1, 100 do pcall(print, ('x'):rep(50)) end   -- catching the stop does not help
  return 'not reached' ]]))
print("     lines that reached the host:", lines)

local function try(code, name)
  local t0 = os.clock()
  local ok, err = box.run(code, name)
  print(("11.2 %-10s %-5s %-62s %.2f s"):format(name, tostring(ok), tostring(err), os.clock() - t0))
end
try("return string.find(string.rep('a', 300), '.-.-.-b')", "c_atomic")
try("return ('a'):rep(300):find('.-.-.-b')", "method")
try("return string.match(('a'):rep(20000), 'a')", "long")
try("return ('k=v'):match('^(%w+)=(%w*)$')", "ordinary")
try("return (('  padded  '):gsub('^%s*(.-)%s*$', '%1'))", "trim")
try("return ('[a-z]-x'):find('[a-z-]+')", "set")
```

Output:

```text
11.1	false	output budget exceeded
     lines that reached the host:	26
11.1	false	output budget exceeded
     lines that reached the host:	3
11.2 c_atomic   false find: pattern too costly for a subject this long               0.00 s
11.2 method     false find: pattern too costly for a subject this long               0.00 s
11.2 long       false match: subject longer than 10000 bytes                         0.00 s
11.2 ordinary   true  k                                                              0.00 s
11.2 trim       true  padded                                                         0.00 s
11.2 set        true  2                                                              0.00 s
```

The second output test shows the budget is sticky: the script wraps each `print` in `pcall`, and the run still stops at the limit. With the cost rule, `c_atomic` is refused at once, through either calling style, while ordinary patterns (a key=value match, a trim, a set containing `-`) run normally. The counting function skips escaped characters and the contents of sets, where `-` means a range rather than a quantifier. The limit of 10^8 estimated steps is a policy choice: it allows a single-quantifier pattern over the full 10,000 bytes but refuses `'^%s*(.-)%s*$'` (a trim) on strings longer than about 450 bytes. A host that needs heavy text processing should offer its own functions written in C with explicit limits, or LPeg, whose matching can be bounded, rather than raise these limits.

3. The first script walks everything it can reach (fields, keys, metatables, and the string metatable) and vandalizes every table and replaces every function; the second, in another sandbox, looks for any trace:

```lua
-- Exercise 11.3: can a script in one sandbox change anything another sandbox sees?
package.path = "./?.lua;" .. package.path
local sandbox = require("sandbox2")
local a = sandbox.new({ instructions = 1e7 })
local b = sandbox.new({ instructions = 1e7 })

-- Script A walks every table it can reach (fields, keys, metatables, string metatable)
-- and vandalizes each one: a marker field, and every function replaced by a fake.
local vandal = [[
  local pairs, ipairs, rawget, rawset, getmetatable, type =   -- keep the real ones:
        pairs, ipairs, rawget, rawset, getmetatable, type     -- the walk replaces them
  local seen, tables, funcs = {}, 0, 0
  local function fake() return "pwned" end
  local function walk(t)
    if type(t) ~= "table" or seen[t] then return end
    seen[t] = true
    tables = tables + 1
    local mt = getmetatable(t)
    if type(mt) == "table" then walk(mt) end
    local keys = {}
    for k in pairs(t) do keys[#keys + 1] = k end
    for _, k in ipairs(keys) do
      local v = rawget(t, k)
      walk(k); walk(v)
      if type(v) == "function" then rawset(t, k, fake); funcs = funcs + 1 end
    end
    rawset(t, "__pwned", true)
  end
  walk(_G)
  walk(getmetatable(""))           -- false once strings are locked: nothing to walk
  return tables, funcs
]]

-- Script B looks for any trace of A in everything it can reach, and uses a few functions.
local inspector = [[
  local seen, marked = {}, 0
  local function walk(t)
    if type(t) ~= "table" or seen[t] then return end
    seen[t] = true
    if rawget(t, "__pwned") then marked = marked + 1 end
    local mt = getmetatable(t)
    if type(mt) == "table" then walk(mt) end
    for k, v in pairs(t) do walk(k); walk(v) end
  end
  walk(_G)
  return marked, string.upper("ok"), ("ok"):rep(2), math.max(1, 2), tostring(print):sub(1, 9)
]]

print("A vandalized (tables, functions):", select(2, a.run(vandal, "A")))
print("A's own world afterwards:", select(2, a.run("return string.upper('x')", "A2")))
print("B finds marked tables, then:", select(2, b.run(inspector, "B")))
print("host: ('abc'):upper() =", ("abc"):upper(), " string.upper =", string.upper("abc"))
```

Output (Lua 5.5):

```text
A vandalized (tables, functions):	7	82
A's own world afterwards:	pwned
B finds marked tables, then:	0	OK	okok	2	function:
host: ('abc'):upper() =	ABC	 string.upper =	ABC
```

The vandal reached seven tables (its environment and the library copies in it) and replaced every function in them, which broke its own sandbox for later runs, but the other sandbox found no marked table and its functions work, and so does the host. Isolation holds because `sandbox.new` gives every box its own copies of the library tables, the string metatable is locked (`getmetatable("")` returns `false`), and functions cannot be modified, only replaced in tables. The output also shows that a box's environment persists from one `run` to the next: if scripts from different authors share a box, the first can booby-trap the second, so give each script, or each author, its own box. (The function count differs between versions because their string and table libraries differ.)

4. A host that sets the hook in C, on a thread it creates for each script, and loads only the base, coroutine and string libraries:

```c
/* cbudget.c: Exercise 11.4. The instruction budget set from C with lua_sethook,
   in a state that never loads the debug library. */
#include <stdio.h>
#include <string.h>
#include <time.h>
#include <lua.h>
#include <lauxlib.h>
#include <lualib.h>

#define STEP 1000
static long used, limit = 1000000;
static int exceeded;

static void hook(lua_State *L, lua_Debug *ar) {
  (void)ar;
  used += STEP;
  if (used > limit) exceeded = 1;
  if (exceeded) luaL_error(L, "instruction budget exceeded");  /* sticky: every check */
}

static int s_pcall(lua_State *L) {             /* pcall that cannot swallow the stop */
  luaL_checkany(L, 1);
  int st = lua_pcall(L, lua_gettop(L) - 1, LUA_MULTRET, 0);
  if (st != LUA_OK && exceeded) return lua_error(L);
  lua_pushboolean(L, st == LUA_OK);
  lua_insert(L, 1);
  return lua_gettop(L);
}

static void run(lua_State *L, const char *name, const char *code) {
  lua_State *co = lua_newthread(L);            /* one thread per script */
  lua_sethook(co, hook, LUA_MASKCOUNT, STEP);
  used = 0; exceeded = 0;
  clock_t t0 = clock();
  int nres, st = luaL_loadbufferx(co, code, strlen(code), name, "t");
  if (st == LUA_OK) st = lua_resume(co, L, 0, &nres);
  lua_gc(L, LUA_GCCOLLECT, 0);                 /* finalizers, if any, run here */
  printf("%-12s %-36s %5.1fM instr %5.2f s\n", name,
         st == LUA_OK ? "finished" : lua_tostring(co, -1),
         used / 1e6, (double)(clock() - t0) / CLOCKS_PER_SEC);
  lua_pop(L, 1);                               /* drop the thread */
}

int main(void) {
  lua_State *L = luaL_newstate();
  luaL_requiref(L, LUA_GNAME, luaopen_base, 1);          /* no debug library */
  luaL_requiref(L, LUA_COLIBNAME, luaopen_coroutine, 1);
  luaL_requiref(L, LUA_STRLIBNAME, luaopen_string, 1);
  lua_settop(L, 0);
  lua_register(L, "pcall", s_pcall);
  run(L, "loop",        "while true do end");
  run(L, "catch_retry", "for i = 1, 300 do pcall(function() for j = 1, 1e5 do end end) end");
  run(L, "coroutine",   "coroutine.wrap(function() for j = 1, 3e7 do end end)()");
  run(L, "finalizer",   "setmetatable({}, { __gc = function() for j = 1, 3e7 do end end })");
  run(L, "c_function",  "return string.find(string.rep('a', 300), '.-.-.-b')");
  printf("debug library present: %s\n", lua_getglobal(L, "debug") == LUA_TNIL ? "no" : "yes");
  lua_close(L);
  return 0;
}
```

```text
$ gcc -O2 -Wall -o cbudget cbudget.c -I/usr/include/lua5.4 -llua5.4 && ./cbudget
loop         instruction budget exceeded            1.0M instr  0.00 s
catch_retry  instruction budget exceeded            1.0M instr  0.01 s
coroutine    [string "coroutine"]:1: instruction budget exceeded   1.0M instr  0.01 s
finalizer    finished                               0.0M instr  0.09 s
c_function   finished                               0.0M instr  2.80 s
debug library present: no
```

Of the ten attacks, this changes two things. The `coroutine` attack is now stopped without the wrapped `coroutine.create`: `lua_newthread` copies the creating thread's hook into the new thread, so every coroutine a script makes inherits the C hook. The `debug` library hook did not inherit in practice, because it keeps its Lua hook functions in a table keyed by thread, and a new thread has no entry. And the `debug` library is gone, which removes its considerable attack surface even though the hardened sandbox never exposed it. Everything else stays as it was: catching the error still needs the sticky stop (`s_pcall` here), finalizers still run outside any budget (here in the host's own thread, during the collection, and Lua disables hooks while finalizers run in any case), and the C function `string.find` still runs to the end, as the last two rows show.

5. All three are safe in Chapter 11's sandbox only because every value a script can reach is either its own or immutable. `getmetatable` returns `false` for strings, because the string metatable is locked, and every table the sandbox provides is a fresh copy without a metatable. `rawset` and `rawget` bypass `__newindex` and `__index`, but no table the host shares relies on those metamethods. Add one shared value that has a reachable metatable, or one shared proxy, and that changes:

```lua
-- Exercise 11.5: getmetatable, rawget and rawset are safe only while nothing with a
-- reachable metatable is shared. Two host values that break that rule:
package.path = "./?.lua;" .. package.path
local sandbox = require("sandbox2")

-- A vector class whose instances the host hands to every sandbox.
local Vec = {}
Vec.__index = Vec
Vec.__add = function(a, b) return setmetatable({ x = a.x + b.x }, Vec) end
local origin = setmetatable({ x = 0 }, Vec)

-- A read-only view of the game's settings, shared by all sandboxes.
local settings = { difficulty = "normal" }
local view = setmetatable({}, { __index = settings,
  __newindex = function() error("settings are read-only", 2) end })

local api = { origin = origin, settings = view }
local a = sandbox.new({ api = api })
local b = sandbox.new({ api = api })

print("A:", a.run([[
  getmetatable(origin).__add = function() return "pwned" end   -- reach the class
  rawset(settings, "difficulty", "trivial")                   -- step past __newindex
  return "done" ]]))
print("B sees:", b.run("return origin + origin, settings.difficulty"))

-- The fixes: hide the metatable, and keep proxies out of rawset's reach by making
-- the proxy a userdata (in C) or by giving scripts a rawset that refuses host tables.
Vec.__add = function(a, b) return setmetatable({ x = a.x + b.x }, Vec) end
rawset(view, "difficulty", nil)
Vec.__metatable = "locked"
local host_tables = setmetatable({ [view] = true }, { __mode = "k" })
local function s_rawset(t, k, v)
  if host_tables[t] then error("cannot rawset a host table", 2) end
  return rawset(t, k, v)
end
local c = sandbox.new({ api = { origin = origin, settings = view, rawset = s_rawset } })
print("A again:", c.run("return getmetatable(origin), pcall(rawset, settings, 'difficulty', 'trivial')"))
print("B sees:", b.run("return (origin + origin).x, settings.difficulty"))
```

Output:

```text
A:	true	done
B sees:	true	pwned	trivial
A again:	true	locked	false	cannot rawset a host table
B sees:	true	0	normal
```

The first script changed the vector class for every sandbox by reaching it through `getmetatable(origin)`, and "changed" a read-only setting by writing into the proxy table itself with `rawset`, which shadows the real value for everyone who reads through that proxy. The fixes are a `__metatable` field on every metatable the host exposes, and either a `rawset` that refuses host tables or proxies that are userdata (which `rawset` cannot touch). `rawget` is the least dangerous of the three, but it too sees past `__index`, so a proxy that hides fields by filtering in `__index` must not keep them in the proxy table itself.

### Chapter 12

1. `__call` lives on a metatable shared by all classes, and each class remembers which members were copied down and with which values. `finalize` refreshes a member only if it still holds the value that was copied, so an override defined in the class itself, before or after creation, is never replaced:

```lua
-- Exercise 12.1: the copy-down class library with Class(...) construction and finalize().
local inherited = setmetatable({}, { __mode = "k" })  -- class -> { key = value copied down }

local class_mt = { __call = function(c, ...) return c.new(...) end }

local function class(parent, ...)
  local c, copied = {}, {}
  if parent then
    for k, v in pairs(parent) do c[k] = v; copied[k] = v end
  end
  for _, mixin in ipairs({ ... }) do
    for k, v in pairs(mixin) do c[k] = v; copied[k] = nil end   -- mixins count as own
  end
  c.__index = c
  c.super = parent
  copied.__index, copied.super, copied.new = nil, nil, nil
  function c.new(...)
    local o = setmetatable({}, c)
    if o.init then o:init(...) end
    return o
  end
  inherited[c] = copied
  return setmetatable(c, class_mt)                     -- Dog("Rex") calls Dog.new("Rex")
end

-- Copy down again what ancestors gained or changed since c was created. A member still
-- holding the value that was copied down is inherited and is refreshed; one that c has
-- since redefined (or that c defined itself) is an override and is left alone.
local function finalize(c)
  local parent = c.super
  if not parent then return c end
  finalize(parent)                                     -- the parent first, recursively
  local copied = inherited[c]
  for k, v in pairs(parent) do
    if k ~= "__index" and k ~= "super" and k ~= "new"
       and (c[k] == nil or (copied[k] ~= nil and c[k] == copied[k])) then
      c[k] = v
      copied[k] = v
    end
  end
  return c
end

-- Test.
local Animal = class()
function Animal:init(name) self.name = name end
function Animal:speak() return self.name .. " makes a sound" end
local Dog = class(Animal)
function Dog:speak() return self.name .. " barks" end
local Puppy = class(Dog)

local rex = Dog("Rex")
print(rex:speak(), getmetatable(rex) == Dog)

-- Added to an ancestor after the subclasses were created: invisible until finalize.
function Animal:describe() return "I am " .. self.name end
function Dog:fetch() return self.name .. " fetches" end
local bit = Puppy("Bit")
print(bit.describe, bit.fetch)
finalize(Puppy)
print(bit:describe(), bit:fetch(), bit:speak())
-- Changing a method in the parent replaces an inherited copy, not an override:
function Animal:speak() return self.name .. " is silent" end
function Dog:speak() return self.name .. " woofs" end
finalize(Puppy)
print(Puppy("Pip"):speak(), Animal("Cat"):speak())
return { class = class, finalize = finalize }
```

Output:

```text
Rex barks	true
nil	nil
I am Bit	Bit fetches	Bit barks
Pip woofs	Cat is silent
```

Before `finalize`, a `Puppy` cannot see `describe` and `fetch`, which were added to its ancestors after it was created (`nil nil`). After it, both are there, and `speak` still comes from `Dog`, the nearest class that overrides it. The second `finalize` picks up the changed `Dog:speak`. The book's library has no bookkeeping table of its own in the class, which is why the record of copied members is kept in a weak table outside it: a field in the class would also appear as a member of every instance.

2. The `__index` function wraps a nested table in a proxy of its own on first access, caches it so that the same nested table always gets the same proxy, and gives it a callback that marks the parent's field as dirty:

```lua
-- Exercise 12.2: an observing proxy that follows nested tables.
local function observe(target, on_change)
  local dirty = {}
  local children = setmetatable({}, { __mode = "k" })  -- nested table -> its proxy
  local proxy = setmetatable({}, {
    __index = function(_, k)
      local v = target[k]
      if type(v) ~= "table" then return v end
      local child = children[v]
      if not child then                                 -- wrap on first access
        child = observe(v, function() dirty[k] = true; if on_change then on_change(k) end end)
        children[v] = child
      end
      return child
    end,
    __newindex = function(_, k, v)
      if target[k] ~= v then
        target[k] = v
        dirty[k] = true
        if on_change then on_change(k) end              -- tell the parent, if any
      end
    end,
    __len = function() return #target end,
    __pairs = function() return next, target, nil end,
  })
  local function take_dirty() local d = dirty; dirty = {}; return d end
  return proxy, take_dirty
end

local function keys(set)
  local ks = {}
  for k in pairs(set) do ks[#ks + 1] = tostring(k) end
  table.sort(ks)
  return "[" .. table.concat(ks, ",") .. "]"
end

local player, take = observe({ name = "Ada", hp = 10, items = {}, pos = { x = 0, y = 0 } })
player.items[1] = "sword"                   -- nested change: marks "items"
player.pos.x = 5                            -- marks "pos"
print("dirty:", keys(take()))
local pos = player.pos
pos.y = 2                                   -- a saved reference still reports
print("dirty:", keys(take()))
print("same proxy each time:", player.pos == player.pos, "x =", player.pos.x)
table.insert(player.items, "shield")        -- 5.3+: honours __len and __newindex
print("dirty:", keys(take()), "items:", #player.items)
```

Output:

```text
dirty:	[items,pos]
dirty:	[pos]
same proxy each time:	true	x =	5
dirty:	[items]	items:	2
```

A reference to the nested proxy that the program keeps (`pos` above) still reports changes, because the callback is attached to the proxy, not looked up through the parent. Two limits remain: a change made through the *raw* nested table, obtained before the proxy existed, is still invisible; and a nested table shared by two parents gets one proxy, attached to the parent that reached it first.

3. A view that wraps nested tables in views of their own, with an error naming the full path of the field:

```lua
-- Exercise 12.3: a deep read-only view.
local views = setmetatable({}, { __mode = "k" })       -- target -> its view

local function readonly(t, path)
  path = path or "value"
  if views[t] then return views[t] end
  local view = setmetatable({}, {
    __index = function(_, k)
      local v = t[k]
      if type(v) == "table" then return readonly(v, path .. "." .. tostring(k)) end
      return v
    end,
    __newindex = function(_, k)
      error(("attempt to set field '%s' of read-only %s"):format(tostring(k), path), 2)
    end,
    __len = function() return #t end,
    __pairs = function()                                 -- nested tables come back as views
      return function(_, k)
        local nk, nv = next(t, k)
        if type(nv) == "table" then nv = readonly(nv, path .. "." .. tostring(nk)) end
        return nk, nv
      end, t, nil
    end,
    __metatable = "read-only",
  })
  views[t] = view
  return view
end

local config = readonly({ title = "Lantern", size = { w = 800, h = 600 }, levels = { "a", "b", "c" } }, "config")
print(config.title, config.size.w, #config.levels)
for i, v in ipairs(config.levels) do io.write(i, "=", v, " ") end print()
local n = 0
for k, v in pairs(config) do n = n + 1 end
print("pairs:", n, "fields")
print(pcall(function() config.title = "x" end))
print(pcall(function() config.size.w = 1 end))
print(pcall(function() table.insert(config.levels, "d") end))
-- rawset goes around __newindex: it writes into the empty view table itself.
rawset(config, "title", "changed")
print("after rawset:", config.title, "and the real data is untouched")
```

Output:

```text
Lantern	800	3
1=a 2=b 3=c 
pairs:	3	fields
false	readonly.lua:36: attempt to set field 'title' of read-only config
false	readonly.lua:37: attempt to set field 'w' of read-only config.size
false	attempt to set field '4' of read-only config.levels
after rawset:	changed	and the real data is untouched
```

`#`, `ipairs` (which honours `__index` since 5.3) and `pairs` (through `__pairs`) all work, and nested tables come back as views from every route. `rawset` gets through: it writes into the empty view table, which shadows the real field for anyone reading through the view, while the real data stays unchanged. Outside a sandbox that is acceptable, because a read-only view is a guard against mistakes, not against an attacker: code that calls `rawset` on a configuration object has chosen to break the rule, and could equally have changed the data through any other reference it holds. Inside a sandbox the view should be a userdata, or `rawset` should be withheld, as Exercise 11.5 showed.

4. The decoder is generated from the same schema, as straight-line code that calls a few runtime helpers; the string helper undoes the escapes that `%q` produces (`\"`, `\\`, a backslash before a newline, and `\ddd` for other control characters):

```lua
-- Exercise 12.4: generate a decoder for the encoder of Section 12.4, and test the round trip.
local schema = { { "id", "number" }, { "name", "string" }, { "x", "number" }, { "y", "number" } }

-- The encoder generator from codegen.lua, unchanged.
local function compile(schema)
  local src = { "local type, error, format, tostring = ...\nreturn function(rec)\n" }
  local parts = {}
  for i, field in ipairs(schema) do
    local f, ty = field[1], field[2]
    src[#src + 1] = ("  local v%d = rec[%q]\n"):format(i, f)
    src[#src + 1] = ("  if type(v%d) ~= %q then error(format('field %%s: expected %%s, got %%s', %q, %q, type(v%d)), 2) end\n")
      :format(i, ty, f, ty, i)
    parts[#parts + 1] = ("%q .. %s"):format(f .. "=",
      ty == "string" and ("format('%%q', v%d)"):format(i) or ("tostring(v%d)"):format(i))
  end
  src[#src + 1] = "  return " .. table.concat(parts, " .. ',' .. ") .. "\nend\n"
  return assert(load(table.concat(src), "=encoder", "t", {}))(type, error, string.format, tostring)
end

-- Runtime helpers the generated decoder calls. Each takes the text and a position
-- and returns the value and the position after it, or raises an error naming the field.
local helpers = {}
function helpers.expect(s, i, lit, field)
  if s:sub(i, i + #lit - 1) ~= lit then
    error(("field %s: expected %q at position %d"):format(field, lit, i), 0)
  end
  return i + #lit
end
function helpers.number(s, i, field)
  local text = s:match("^[^,]*", i)
  local v = tonumber(text)
  if not v then error(("field %s: bad number %q"):format(field, text), 0) end
  return v, i + #text
end
-- Read a string written by %q: "...", with \" \\ \<newline> and \ddd escapes.
function helpers.quoted(s, i, field)
  if s:sub(i, i) ~= '"' then error(("field %s: expected a quoted string"):format(field), 0) end
  local out, j = {}, i + 1
  while true do
    local c = s:sub(j, j)
    if c == "" then error(("field %s: unterminated string"):format(field), 0) end
    if c == '"' then return table.concat(out), j + 1 end
    if c == "\\" then
      local d = s:match("^%d%d?%d?", j + 1)
      if d then out[#out + 1] = string.char(tonumber(d)); j = j + 1 + #d
      else out[#out + 1] = s:sub(j + 1, j + 1); j = j + 2 end   -- \" \\ and \<newline>
    else
      out[#out + 1] = c; j = j + 1
    end
  end
end

local function compile_decoder(schema)
  local src = { "local h = ...\nreturn function(s)\n  local i, rec = 1, {}\n" }
  for n, field in ipairs(schema) do
    local f, ty = field[1], field[2]
    local lit = (n > 1 and "," or "") .. f .. "="
    src[#src + 1] = ("  i = h.expect(s, i, %q, %q)\n"):format(lit, f)
    src[#src + 1] = ("  rec[%q], i = h.%s(s, i, %q)\n"):format(f, ty == "string" and "quoted" or "number", f)
  end
  src[#src + 1] = "  if i <= #s then error('trailing text at position ' .. i, 0) end\n  return rec\nend\n"
  local code = table.concat(src)
  return assert(load(code, "=decoder", "t", {}))(helpers), code
end

local encode = compile(schema)
local decode, code = compile_decoder(schema)
print(code)
local rec = { id = 7, name = 'Ada "the, great"=1\\65\nline two\r\0', x = 1.5, y = -2 }
local text = encode(rec)
print(text)
local back = decode(text)
for _, f in ipairs(schema) do
  assert(back[f[1]] == rec[f[1]], "round trip failed for " .. f[1])
end
print("round trip ok:", back.name == rec.name, #back.name .. " bytes")
print(pcall(decode, 'id=7,name="unterminated'))
print(pcall(decode, 'id=seven,name="x",x=1,y=2'))
```

Output:

```text
local h = ...
return function(s)
  local i, rec = 1, {}
  i = h.expect(s, i, "id=", "id")
  rec["id"], i = h.number(s, i, "id")
  i = h.expect(s, i, ",name=", "name")
  rec["name"], i = h.quoted(s, i, "name")
  i = h.expect(s, i, ",x=", "x")
  rec["x"], i = h.number(s, i, "x")
  i = h.expect(s, i, ",y=", "y")
  rec["y"], i = h.number(s, i, "y")
  if i <= #s then error('trailing text at position ' .. i, 0) end
  return rec
end

id=7,name="Ada \"the, great\"=1\\65\
line two\13\0",x=1.5,y=-2
round trip ok:	true	32 bytes
false	field name: unterminated string
false	field id: bad number "seven"
```

The test name contains quotes, a comma, an equals sign, a backslash followed by digits (which must not be mistaken for a `\ddd` escape), a newline, a carriage return and a zero byte, and comes back intact. One caution applies to the numbers rather than the strings: the encoder writes numbers with `tostring`, which in Lua 5.4 uses 14 significant digits, so a float such as `0.1 + 0.2` does not survive the round trip on 5.4. Lua 5.5's `tostring` chooses the shortest form that reads back exactly, so it does. An encoder meant for floats should write them with `string.format("%.17g", v)` (or `%a`) on every version.

5. The same loop calling a cheap function and a costly one, directly and memoized, with 100 distinct arguments so that almost every memoized call is a cache hit:

```lua
-- Exercise 12.5: what memoize costs when the function is cheap, and when it pays.
local function memoize(f)
  local cache = {}
  return function(x)
    local r = cache[x]
    if r == nil then r = f(x); cache[x] = r end
    return r
  end
end

local function time(f, n)
  local t0 = os.clock()
  local s = 0
  for i = 1, n do s = s + f(i % 100) end      -- 100 distinct arguments: hits after warm-up
  return (os.clock() - t0) / n * 1e9, s
end

local function cheap(x) return x + 1 end
local function costly(x)                       -- about 200 multiply-adds
  local acc = 0
  for k = 1, 200 do acc = (acc * 31 + x + k) % 1000003 end
  return acc
end

local N = 2000000
print(string.format("%-8s %12s %12s", "function", "direct ns", "memoized ns"))
for _, c in ipairs({ { "cheap", cheap }, { "costly", costly } }) do
  local d = time(c[2], c[1] == "cheap" and N or N / 20)
  local m = time(memoize(c[2]), c[1] == "cheap" and N or N / 20)
  print(string.format("%-8s %12.1f %12.1f", c[1], d, m))
end
```

Output (Lua 5.5):

```text
function    direct ns  memoized ns
cheap            18.1         22.3
costly         2371.8         22.7
```

Output (Lua 5.4):

```text
function    direct ns  memoized ns
cheap            21.8         22.8
costly         2651.9         25.3
```

Output (LuaJIT 2.1):

```text
function    direct ns  memoized ns
cheap             3.1          3.0
costly         2245.4          6.5
```

Memoizing `x + 1` gains nothing: the call itself dominates, and the memoized version adds a table lookup to it. Memoizing a function that does a few hundred operations makes each repeated call about a hundred times cheaper in the interpreter, and several hundred times cheaper under LuaJIT. A workable rule: memoize a pure function when one call costs well over the cost of a call plus a table lookup (tens of nanoseconds in the interpreter, a few under LuaJIT), and its arguments repeat. Then check the memory side: the cache grows with the number of distinct arguments, and the weak-keyed cache of Section 12.5 is no help when the keys are numbers or strings, which are never collected from a weak table. For those, bound the cache (clear it every frame, or keep a fixed number of recent entries).

### Chapter 13

1. The first pass is the level file itself: `place` now only records the placement, together with the file and line it came from, and checks nothing. When the chunk has run, every `entity` has been seen, so the second pass checks the placements and reports with the recorded line:

```lua
-- level_dsl2.lua: Exercise 13.1. A two-pass loader: the file runs first (pass 1,
-- collecting definitions and placements), then placements are checked (pass 2).
local schema = { hp = "number", speed = "number", ai = "string" }
local M = {}

function M.load_level(path)
  local data = { entities = {}, placements = {} }
  local problems = {}
  local function where(level)                  -- "file:line" in the level file
    local info = debug.getinfo(level, "Sl")
    return ("%s:%d"):format(info.short_src, info.currentline)
  end
  local function problem(at, msg) problems[#problems + 1] = at .. ": " .. msg end

  local env = {}
  function env.level(name)
    return function(props) data.name, data.props = name, props end
  end
  function env.entity(name)
    return function(props)
      for k, v in pairs(props) do
        local want = schema[k]
        if not want then problem(where(3), ("entity %q: unknown field %q"):format(name, k))
        elseif type(v) ~= want then
          problem(where(3), ("entity %q: %s must be a %s, not %s"):format(name, k, want, type(v)))
        end
      end
      data.entities[name] = props
    end
  end
  function env.place(name)
    return function(props)                     -- pass 1: record, with the line, check later
      data.placements[#data.placements + 1] =
        { name = name, x = props.at[1], y = props.at[2], count = props.count or 1, at = where(3) }
    end
  end

  local chunk, err = loadfile(path, "t", env)
  if not chunk then return nil, { err } end
  local ok, runerr = pcall(chunk)
  if not ok then return nil, { runerr } end
  for _, p in ipairs(data.placements) do       -- pass 2: every name is known by now
    if not data.entities[p.name] then problem(p.at, ("place: no entity called %q"):format(p.name)) end
  end
  if #problems > 0 then return nil, problems end
  return data
end

return M
```

```lua
-- level2.lua: placements before the entities they name.
level "Cave of Echoes" { size = { 40, 25 } }

place "bat" { at = { 3, 4 } }
place "troll" { at = { 9, 2 }, count = 2 }
place "ghost" { at = { 1, 1 } }   -- never defined

entity "bat" { hp = 4, speed = 6, ai = "erratic" }
entity "troll" { hp = 30, speed = 1 }
```

```lua
-- Exercise 13.1: placements may come before the entities they name.
package.path = "./?.lua;" .. package.path
local data, problems = require("level_dsl2").load_level("level2.lua")
print(data and "loaded" or #problems .. " problem(s):")
for _, p in ipairs(problems or {}) do print("  " .. p) end
```

Output:

```text
1 problem(s):
  level2.lua:6: place: no entity called "ghost"
```

The `bat` and `troll` placements, which come before their entities, are accepted; the undefined `ghost` is still reported, at line 6, where it was placed. The line has to be captured during the first pass, because by the second the level file's frames are gone and `debug.getinfo` can no longer see them.

2. `spawn` records where it was written, in the same way, and `check` compares every `spawn` command against the entities of a level loaded with Exercise 1's loader (here `level3.lua`, which defines `bat` and `troll`):

```lua
-- rules2.lua: Exercise 13.2. The rule DSL with check(), which reports every spawn of
-- an entity that the level does not define, at the line of the rule file.
local rules = {}
local function command(kind)
  return function(arg) return { kind, arg } end
end
local times_mt = { __mul = function(cmd, n) cmd.times = n; return cmd end }
local dsl = { say = command("say"), sound = command("sound") }
function dsl.spawn(name)                       -- remember where the spawn was written
  local info = debug.getinfo(2, "Sl")
  return setmetatable({ "spawn", name, at = info.short_src .. ":" .. info.currentline }, times_mt)
end
function dsl.when(event)
  return function(where)
    return function(commands)
      rules[#rules + 1] = { event = event, where = where, commands = commands }
    end
  end
end

local function check(level)
  local problems = {}
  for _, r in ipairs(rules) do
    for _, c in ipairs(r.commands) do
      if c[1] == "spawn" and not level.entities[c[2]] then
        problems[#problems + 1] = ("%s: spawn of %q, which level %q does not define"):format(
          c.at, c[2], level.name)
      end
    end
  end
  return problems
end

local source = [[
when "enter" "cave" {
  sound "drip",
  spawn "bat" * 3,
  spawn "dragon",
}
when "leave" "cave" {
  say "Fresh air at last.",
  spawn "troll",
  spawn "ghost" * 2,
}
]]
assert(load(source, "=cave.rules", "t", dsl))()

package.path = "./?.lua;" .. package.path
local level = assert(require("level_dsl2").load_level("level3.lua"))
for _, p in ipairs(check(level)) do print(p) end
```

Output:

```text
cave.rules:4: spawn of "dragon", which level "Cave of Echoes" does not define
cave.rules:9: spawn of "ghost", which level "Cave of Echoes" does not define
```

`check` is possible only because the rule words build data rather than act: the rules can be inspected without running them, which is the main argument of Section 13.3 for that design.

3. `between` builds an `and` of two comparisons, so the compiler needs nothing new for it. `matches` builds a node whose pattern the compiler checks; the generated code also guards against fields that are not strings, which make the query false rather than raising an error in the middle of a scan:

```lua
-- query2.lua: Exercise 13.3. The query language with between and matches, and a
-- compiler that rejects a non-string pattern with an error naming the query.
local Node = {}
Node.__index = Node
local function node(t) return setmetatable(t, Node) end
local function lit(v) return getmetatable(v) == Node and v or node { op = "lit", v } end

function Node:below(v) return node { op = "<", self, lit(v) } end
function Node:is(v) return node { op = "==", self, lit(v) } end
function Node:between(a, b)                    -- inclusive at both ends
  return node { op = "and", node { op = ">=", self, lit(a) }, node { op = "<=", self, lit(b) } }
end
function Node:matches(pattern) return node { op = "match", self, lit(pattern) } end
Node.__band = function(a, b) return node { op = "and", a, b } end
Node.__bor  = function(a, b) return node { op = "or", a, b } end
Node.__bnot = function(a) return node { op = "not", a } end

local F = setmetatable({}, { __index = function(_, k) return node { op = "field", k } end })

local function emit(n, name)
  if n.op == "field" then return ("e[%q]"):format(n[1])
  elseif n.op == "lit" then return type(n[1]) == "string" and ("%q"):format(n[1]) or tostring(n[1])
  elseif n.op == "not" then return "(not " .. emit(n[1], name) .. ")"
  elseif n.op == "match" then
    local p = n[2]
    if p.op ~= "lit" or type(p[1]) ~= "string" then
      error(("query %q: matches needs a string pattern, got %s"):format(
        name, p.op == "lit" and type(p[1]) or "an expression"), 0)
    end
    -- A field that is not a string makes the query false, not an error.
    return ("(type(%s) == 'string' and find(%s, %q) ~= nil)"):format(
      emit(n[1], name), emit(n[1], name), p[1])
  else return "(" .. emit(n[1], name) .. " " .. n.op .. " " .. emit(n[2], name) .. ")" end
end

local function compile(tree, name)
  local src = "local type, find = ...\nreturn function(e) return " .. emit(tree, name) .. " end"
  return assert(load(src, "=query " .. name, "t", {}))(type, string.find), src
end

local mobs = {
  { name = "Grok the Orc", hp = 12 }, { name = "bat", hp = 2 },
  { name = "Old Orc", hp = 40 }, { name = 17, hp = 15 },
}
local q, src = compile(F.hp:between(10, 20) & F.name:matches("[Oo]rc"), "mid-level orcs")
print(src)
for _, m in ipairs(mobs) do
  if q(m) then print("match:", m.name, m.hp) end
end
print(pcall(compile, F.name:matches(42), "bad pattern"))
print(pcall(compile, F.name:matches(F.other), "pattern from a field"))
```

Output:

```text
local type, find = ...
return function(e) return (((e["hp"] >= 10) and (e["hp"] <= 20)) and (type(e["name"]) == 'string' and find(e["name"], "[Oo]rc") ~= nil)) end
match:	Grok the Orc	12
false	query "bad pattern": matches needs a string pattern, got number
false	query "pattern from a field": matches needs a string pattern, got an expression
```

The pattern is checked when the query is compiled, not when it is built, so a pattern computed from another field (`F.name:matches(F.other)`) is caught too, with the query's name in the message. Passing `string.find` into the compiled chunk as an upvalue keeps the chunk's environment empty, as in Section 12.4.

4. and 5. The parser accepts an optional `[if name]` at the end of a choice and rejects anything that is not a plain identifier. The runner takes its input and output as functions, so the test can feed it a fixed list of answers and check the transcript:

```lua
-- dialogue2.lua: Exercises 13.4 and 13.5. Choices may carry [if flag]; a runner walks
-- the nodes, and a test drives it with a fixed list of answers.
local function parse(text, name)
  local nodes, current, errors = {}, nil, {}
  local n = 0
  for raw in (text .. "\n"):gmatch("(.-)\r?\n") do
    n = n + 1
    local function fail(msg) errors[#errors + 1] = ("%s:%d: %s"):format(name, n, msg) end
    local line = raw:match("^%s*(.-)%s*$")
    if line == "" or line:find("^#") then
    elseif line:find("^@") then
      local id = line:match("^@([%a_][%w_]*)$")
      if not id then fail("bad node name: " .. line)
      elseif nodes[id] then fail("node @" .. id .. " defined twice")
      else current = { id = id, lines = {}, choices = {}, line = n }; nodes[id] = current end
    elseif not current then fail("text before the first @node")
    elseif line:find("^>") then
      -- 13.4: an optional condition in brackets at the end of the line.
      local body, cond = line:match("^(.-)%s*%[if%s+(.-)%s*%]$")
      if not body then body = line end
      local text_, target = body:match("^>%s*(.-)%s*%->%s*([%a_][%w_]*)$")
      if not text_ then fail("a choice must look like: > text -> node [if flag]")
      elseif cond and not cond:match("^[%a_][%w_]*$") then
        fail("a condition must be a plain name, not: " .. cond)
      else
        current.choices[#current.choices + 1] = { text = text_, target = target, cond = cond, line = n }
      end
    else
      local who, said = line:match("^([^:]+):%s*(.+)$")
      if not who then fail("a line must look like: Speaker: text")
      else current.lines[#current.lines + 1] = { who = who, text = said } end
    end
  end
  for _, node in pairs(nodes) do
    for _, c in ipairs(node.choices) do
      if not nodes[c.target] then
        errors[#errors + 1] = ("%s:%d: choice leads to unknown node @%s"):format(name, c.line, c.target)
      end
    end
  end
  table.sort(errors, function(a, b) return tonumber(a:match(":(%d+):")) < tonumber(b:match(":(%d+):")) end)
  return nodes, errors
end

-- 13.5: the runner. Input and output are functions, so a test can replace them.
local function run(nodes, start, flags, read, write)
  local node = nodes[start]
  while node do
    for _, l in ipairs(node.lines) do write(l.who .. ": " .. l.text) end
    local open = {}
    for _, c in ipairs(node.choices) do
      if not c.cond or flags[c.cond] then open[#open + 1] = c end
    end
    if #open == 0 then return node.id end              -- a node without choices ends it
    for i, c in ipairs(open) do write(("  %d. %s"):format(i, c.text)) end
    local pick
    repeat
      local answer = read()
      if answer == nil then return nil, "input ended" end
      pick = open[tonumber(answer)]
      if not pick then write("  (choose 1 to " .. #open .. ")") end
    until pick
    write("> " .. pick.text)
    node = nodes[pick.target]
  end
end

local source = [[
@gate
Guard: Halt! Who goes there?
> A friend. -> friend
> I have the key. -> friend [if has_key]
> None of your business. -> fight
@friend
Guard: Then pass, friend.
@fight
Guard: Then draw your sword!
> Run away. -> gate
]]
local nodes, errors = parse(source, "guard.dlg")
assert(#errors == 0, errors[1])

-- A bad condition is reported with its line:
local _, errs = parse("@a\nX: hi\n> go -> a [if has key]\n> go -> a [if not(x)]", "bad.dlg")
for _, e in ipairs(errs) do print(e) end

-- The test: a fixed list of answers, the transcript collected and checked.
local function script(answers)
  local i = 0
  return function() i = i + 1; return answers[i] end
end
local transcript = {}
local ending = run(nodes, "gate", { has_key = false }, script({ "3", "2", "1", "1" }),
                   function(s) transcript[#transcript + 1] = s end)
print(table.concat(transcript, "\n"))
assert(ending == "friend", "expected to end at @friend")
assert(transcript[3] == "  2. None of your business.", "the key choice must be hidden")
print("test passed; ended at @" .. ending)
```

Output:

```text
bad.dlg:3: a condition must be a plain name, not: has key
bad.dlg:4: a condition must be a plain name, not: not(x)
Guard: Halt! Who goes there?
  1. A friend.
  2. None of your business.
  (choose 1 to 2)
> None of your business.
Guard: Then draw your sword!
  1. Run away.
> Run away.
Guard: Halt! Who goes there?
  1. A friend.
  2. None of your business.
> A friend.
Guard: Then pass, friend.
test passed; ended at @friend
```

With `has_key` false, the key choice is not offered, so the numbers the player sees are 1 and 2; the test's first answer, 3, is out of range and is asked again. In the real game, `read` is `io.read` and `write` is `print`; nothing else changes. Keeping the condition a plain name, looked up in a table of flags, is deliberate: it keeps the format declarative and lets a tool list every flag a dialogue depends on, which arbitrary Lua expressions would not.

### Chapter 14

1. and 2. Both changes rest on one idea: every wait gets a fresh *token*, recorded in the task's record and in the heap entry or signal registration that will resume it. Resuming checks that the token is still current and then clears it, so a task is resumed at most once per wait, and entries made stale by a cancellation or by the other half of a `wait_any` are skipped instead of searched for and removed:

```lua
-- sched2.lua: Chapter 14's scheduler with cancel (14.1) and wait_any (14.2).
-- Every wait gets a fresh token; a heap entry or a signal registration resumes its task
-- only if the token is still current, so a task is never resumed twice for one wait,
-- and stale entries left in the heap or in signal lists are simply skipped.
local sched = {}
local now = 0
local EPS = 1e-9
local sleeping = {}        -- min-heap of { wake = t, co = co, token = n }
local waiting = {}         -- signal name -> list of { co = co, token = n }
local task = setmetatable({}, { __mode = "k" })    -- co -> { name, token, cancelled }
local next_token = 0
local on_error = function(name, msg) print("task " .. name .. " failed: " .. msg) end

local function push(heap, item)
  heap[#heap + 1] = item
  local i = #heap
  while i > 1 do
    local p = i // 2
    if heap[p].wake <= item.wake then break end
    heap[i], heap[p] = heap[p], item
    i = p
  end
end

local function pop(heap)
  local top, last = heap[1], heap[#heap]
  heap[#heap] = nil
  local n = #heap
  if n > 0 then
    local i = 1
    while true do
      local l, r, m = 2 * i, 2 * i + 1, i
      if l <= n and heap[l].wake < (m == i and last or heap[m]).wake then m = l end
      if r <= n and heap[r].wake < (m == i and last or heap[m]).wake then m = r end
      if m == i then break end
      heap[i] = heap[m]; i = m
    end
    heap[i] = last
  end
  return top
end

local function run(co, ...)
  local ok, err = coroutine.resume(co, ...)
  if not ok then
    on_error(task[co] and task[co].name or "?", debug.traceback(co, tostring(err)):match("^[^\n]*"))
    coroutine.close(co)
  end
end

-- Resume co for the wait identified by token, if that wait is still pending.
local function wake(co, token, ...)
  local t = task[co]
  if not t or t.cancelled or t.token ~= token or coroutine.status(co) ~= "suspended" then
    return false
  end
  t.token = nil                                   -- this wait is used up
  run(co, ...)
  return true
end

local function new_token(co)
  next_token = next_token + 1
  task[co].token = next_token
  return next_token
end

function sched.spawn(name, f, ...)
  local co = coroutine.create(f)
  task[co] = { name = name }
  run(co, ...)
  return co
end

function sched.wait(seconds)
  local co = coroutine.running()
  push(sleeping, { wake = now + seconds, co = co, token = new_token(co) })
  return coroutine.yield()
end

function sched.wait_signal(name)
  local co = coroutine.running()
  local list = waiting[name] or {}
  waiting[name] = list
  list[#list + 1] = { co = co, token = new_token(co) }
  return coroutine.yield()
end

-- 14.2: whichever comes first. Returns "timeout", or the signal's values.
function sched.wait_any(seconds, name)
  local co = coroutine.running()
  local token = new_token(co)                     -- one token shared by both entries
  push(sleeping, { wake = now + seconds, co = co, token = token, timeout = true })
  local list = waiting[name] or {}
  waiting[name] = list
  list[#list + 1] = { co = co, token = token }
  return coroutine.yield()
end

function sched.signal(name, ...)
  local list = waiting[name]
  if not list then return 0 end
  waiting[name] = nil
  local n = 0
  for _, w in ipairs(list) do
    if wake(w.co, w.token, ...) then n = n + 1 end
  end
  return n
end

-- 14.1: cancel a task wherever it waits; its <close> variables run.
function sched.cancel(co)
  local t = task[co]
  if not t or t.cancelled then return false end
  if coroutine.status(co) == "running" then error("a task cannot cancel itself; return instead", 2) end
  t.cancelled, t.token = true, nil                -- heap entries are skipped from now on
  for name, list in pairs(waiting) do             -- signal lists are cleaned at once
    for i = #list, 1, -1 do if list[i].co == co then table.remove(list, i) end end
    if #list == 0 then waiting[name] = nil end
  end
  local ok, err = coroutine.close(co)
  if not ok then on_error(t.name, "error while closing: " .. tostring(err)) end
  return true
end

function sched.update(dt)
  now = now + dt
  local due = {}
  while sleeping[1] and sleeping[1].wake <= now + EPS do
    local item = pop(sleeping)
    due[#due + 1] = item
  end
  for _, item in ipairs(due) do
    if item.timeout then wake(item.co, item.token, "timeout") else wake(item.co, item.token) end
  end
end

function sched.time() return now end
function sched.count_sleeping() return #sleeping end
function sched.set_error_handler(f) on_error = f end
return sched
```

```lua
-- Exercises 14.1 and 14.2.
package.path = "./?.lua;" .. package.path
local sched = require("sched2")

local function resource(name)
  return setmetatable({}, { __close = function() print(("  [%.1f] closed %s"):format(sched.time(), name)) end })
end

print("-- 14.1 cancel")
local sleeper = sched.spawn("sleeper", function()
  local snd <close> = resource("sleeper's sound")
  sched.wait(5)
  print("  never: sleeper woke")
end)
local listener = sched.spawn("listener", function()
  local lock <close> = resource("listener's lock")
  sched.wait_signal("door")
  print("  never: listener heard the door")
end)
sched.update(1)
print("cancel sleeper:", sched.cancel(sleeper), "again:", sched.cancel(sleeper))
print("cancel listener:", sched.cancel(listener))
print("door signal resumed", sched.signal("door"), "task(s)")
for _ = 1, 6 do sched.update(1) end
print("heap entries left:", sched.count_sleeping())

print("-- 14.2 wait_any")
local function guard(name, timeout)
  sched.spawn(name, function()
    local r = table.pack(sched.wait_any(timeout, "alarm"))
    print(("  [%.1f] %s: %s"):format(sched.time(), name, table.concat(r, " ", 1, r.n)))
    sched.wait(10)                    -- would a stale timeout or signal wake it early?
    print(("  [%.1f] %s: slept its full 10 s"):format(sched.time(), name))
  end)
end
guard("patient", 3)
guard("impatient", 1)
for _ = 1, 2 do sched.update(1) end
print(("[%.1f] alarm resumed %d task(s)"):format(sched.time(), sched.signal("alarm", "intruder", 2)))
print(("[%.1f] alarm again resumed %d task(s)"):format(sched.time(), sched.signal("alarm", "again")))
for _ = 1, 12 do sched.update(1) end
```

Output:

```text
-- 14.1 cancel
  [1.0] closed sleeper's sound
cancel sleeper:	true	again:	false
  [1.0] closed listener's lock
cancel listener:	true
door signal resumed	0	task(s)
heap entries left:	0
-- 14.2 wait_any
  [8.0] impatient: timeout
  [9.0] patient: intruder 2
[9.0] alarm resumed 1 task(s)
[9.0] alarm again resumed 0 task(s)
  [18.0] impatient: slept its full 10 s
  [19.0] patient: slept its full 10 s
```

Cancelling runs each task's `<close>` variable at once, removes the listener from the signal list (so the signal resumes nobody), and leaves the sleeper's heap entry to be skipped when it comes due. A task cannot cancel itself, because `coroutine.close` refuses a running coroutine; it should simply return. In the `wait_any` test, the impatient guard timed out and the patient one received the alarm; neither was woken a second time, by the second alarm or by its stale timeout, as their full 10-second sleeps show. One caution about the interface the exercise asks for: a signal whose first value is the string `"timeout"` cannot be told apart from a timeout. An interface that returns a tag first (`"signal", ...` or `"timeout"`) avoids that.

3. Ten thousand tasks with random waits of up to ten seconds, run at 60 frames per second:

```lua
-- Exercise 14.3: 10,000 tasks with random waits wake no earlier than their wake
-- time, and in wake-time order.
package.path = "./?.lua;" .. package.path
local sched = require("sched2")
math.randomseed(14)
local N, DT = 10000, 1 / 60
local log = {}                                    -- { due = t, woke = t } in resume order
for i = 1, N do
  local delay = math.random() * 10                -- up to 10 seconds
  sched.spawn("t" .. i, function()
    local due = sched.time() + delay
    sched.wait(delay)
    log[#log + 1] = { due = due, woke = sched.time() }
  end)
end
local frames = 0
while #log < N and frames < 1000 do sched.update(DT); frames = frames + 1 end

local early, disorder, late = 0, 0, 0
for i, e in ipairs(log) do
  if e.woke < e.due - 1e-9 then early = early + 1 end
  if e.woke > e.due + DT + 1e-9 then late = late + 1 end      -- at most one frame late
  if i > 1 and e.due < log[i - 1].due then disorder = disorder + 1 end
end
print(("%d of %d tasks woke in %d frames"):format(#log, N, frames))
print(("woke early: %d, woke more than one frame late: %d, out of order: %d"):format(early, late, disorder))
assert(#log == N and early == 0 and late == 0 and disorder == 0)
print("test passed")
```

Output:

```text
10000 of 10000 tasks woke in 600 frames
woke early: 0, woke more than one frame late: 0, out of order: 0
test passed
```

The test checks three things for every task: it did not wake before its wake time, it woke at most one frame after it (a frame is the scheduler's resolution), and the tasks woke in order of their wake times. Tasks due in the same frame come out of the heap in order of wake time, so the order holds within a frame too.

4. `wait` now accepts a string. The host records what each thread waits for, and `signal`, which scripts can call too, resumes every thread waiting for that name, passing it the signal's extra values as the results of `wait`:

```c
/* cwait2.c: Exercise 14.4. wait(frames) or wait("signal"); signal(name, ...)
   resumes every thread waiting for that name and passes it the extra values. */
#include <stdio.h>
#include <string.h>
#include <lua.h>
#include <lauxlib.h>
#include <lualib.h>

#define MAX_TASKS 8
typedef struct { lua_State *co; int ref, wake; char signal[32]; const char *name; } Task;
static Task tasks[MAX_TASKS];
static int ntasks, frame;

static int l_wait(lua_State *L) {
  if (lua_type(L, 1) == LUA_TSTRING) luaL_argcheck(L, lua_rawlen(L, 1) < 32, 1, "signal name too long");
  else luaL_checkinteger(L, 1);
  lua_settop(L, 1);
  return lua_yield(L, 1);                       /* the host reads what we wait for */
}

static void step(lua_State *L, Task *t, int nargs) {
  int nres;
  int st = lua_resume(t->co, L, nargs, &nres);
  if (st == LUA_YIELD) {
    t->signal[0] = '\0';
    if (lua_type(t->co, -1) == LUA_TSTRING)     /* wait("name") */
      snprintf(t->signal, sizeof t->signal, "%s", lua_tostring(t->co, -1));
    else                                        /* wait(n) */
      t->wake = frame + (int)lua_tointeger(t->co, -1);
    lua_pop(t->co, nres);
  } else {
    if (st != LUA_OK) printf("  %s failed: %s\n", t->name, lua_tostring(t->co, -1));
    else printf("  %s finished\n", t->name);
    luaL_unref(L, LUA_REGISTRYINDEX, t->ref);
    t->co = NULL;
  }
}

static int l_signal(lua_State *L) {             /* n = signal(name, ...) */
  const char *name = luaL_checkstring(L, 1);
  int nargs = lua_gettop(L) - 1, woken = 0;
  /* Collect the waiters first: a resumed task may wait for the same name again,
     and must then wait for the next signal, not this one. */
  Task *list[MAX_TASKS]; int n = 0;
  for (int i = 0; i < ntasks; i++)
    if (tasks[i].co && strcmp(tasks[i].signal, name) == 0) list[n++] = &tasks[i];
  for (int i = 0; i < n; i++) {
    Task *t = list[i];
    t->signal[0] = '\0';
    for (int a = 2; a <= nargs + 1; a++) lua_pushvalue(L, a);
    lua_xmove(L, t->co, nargs);                 /* the values become wait()'s results */
    step(L, t, nargs);
    woken++;
  }
  lua_pushinteger(L, woken);
  return 1;
}

static void spawn(lua_State *L, const char *name, const char *code) {
  Task *t = &tasks[ntasks++];
  t->co = lua_newthread(L);
  t->ref = luaL_ref(L, LUA_REGISTRYINDEX);
  t->name = name; t->wake = 0; t->signal[0] = '\0';
  if (luaL_loadstring(t->co, code) != LUA_OK) { printf("%s\n", lua_tostring(t->co, -1)); return; }
  step(L, t, 0);
}

int main(void) {
  lua_State *L = luaL_newstate();
  luaL_openlibs(L);
  lua_register(L, "wait", l_wait);
  lua_register(L, "signal", l_signal);
  spawn(L, "door",
    "local who = wait('opened'); print('  door: opened by ' .. who)");
  spawn(L, "guard",
    "for i = 1, 2 do local who = wait('opened'); print('  guard: heard the door, ' .. who) end");
  spawn(L, "player",
    "wait(2); print('  player: opening'); print('  player: woke ' .. signal('opened', 'the player'))\n"
    "wait(1); print('  player: woke ' .. signal('opened', 'the wind'))");
  for (frame = 1; frame <= 4; frame++) {
    printf("frame %d\n", frame);
    for (int i = 0; i < ntasks; i++)
      if (tasks[i].co && !tasks[i].signal[0] && tasks[i].wake <= frame) step(L, &tasks[i], 0);
  }
  lua_close(L);
  return 0;
}
```

```text
$ gcc -O2 -Wall -o cwait2 cwait2.c -I/usr/include/lua5.4 -llua5.4 && ./cwait2
frame 1
frame 2
  player: opening
  door: opened by the player
  door finished
  guard: heard the door, the player
  player: woke 2
frame 3
  guard: heard the door, the wind
  guard finished
  player: woke 1
  player finished
frame 4
```

`signal` collects the waiting threads before resuming any of them: the guard waits for `"opened"` again as soon as it is resumed, and must wait for the next signal, not be resumed a second time by this one. Here the player's coroutine calls `signal`, which resumes the door and the guard from inside it; `lua_resume` allows that (the `from` argument is the player's thread), but a real host would more often queue signals and deliver them from its own loop, so that a signal never runs other scripts in the middle of the one that raised it.

5. A settle function that only the first caller gets through, used by both the callback and a timer:

```lua
-- async2.lua: Exercise 14.5. await with a timeout; a callback that fires after the
-- timeout is ignored.
local loop = { now = 0, timers = {} }
function loop.after(delay, f) loop.timers[#loop.timers + 1] = { at = loop.now + delay, f = f } end
function loop.run()
  while #loop.timers > 0 do
    table.sort(loop.timers, function(a, b) return a.at < b.at end)
    local t = table.remove(loop.timers, 1)
    loop.now = t.at
    t.f()
  end
end

-- A callback API whose speed we control: the reply comes after `delay` seconds.
local function fetch(url, delay, cb)
  loop.after(delay, function() cb(nil, "<" .. url .. ">") end)
end

local function await_timeout(seconds, fn, ...)
  local co = assert(coroutine.running(), "await must be called inside a task")
  local settled, suspended, results = false, false, nil
  local function settle(...)                      -- the first of callback or timer wins
    if settled then return end                    -- the loser is ignored
    settled = true
    results = table.pack(...)
    if suspended then assert(coroutine.resume(co)) end
  end
  loop.after(seconds, function() settle("timeout") end)
  -- f(..., cb) would cut ... down to one value; append the callback explicitly.
  local args = table.pack(...)
  args[args.n + 1] = function(...) settle(...) end
  fn(table.unpack(args, 1, args.n + 1))
  if not settled then suspended = true; coroutine.yield() end
  local err = results[1]
  if err then error(err, 2) end
  return table.unpack(results, 2, results.n)
end

local function task(name, f)
  assert(coroutine.resume(coroutine.create(function()
    local ok, err = pcall(f)
    if not ok then print(("[%4.1f] %s failed: %s"):format(loop.now, name, err)) end
  end)))
end

task("fast", function()
  local body = await_timeout(2, fetch, "a", 0.5)
  print(("[%4.1f] fast got %s"):format(loop.now, body))
end)
task("slow", function()
  local body = await_timeout(1, fetch, "b", 3)  -- the reply at 3.0 must change nothing
  print("never printed", body)
end)
task("instant", function()                      -- a callback that fires before fn returns
  local body = await_timeout(1, function(cb) cb(nil, "cached") end)
  print(("[%4.1f] instant got %s"):format(loop.now, body))
end)
loop.run()
print(("[%4.1f] loop finished"):format(loop.now))  -- a second resume would have failed the assert
```

Output:

```text
[ 0.0] instant got cached
[ 0.5] fast got <a>
[ 1.0] slow failed: async2.lua:51: timeout
[ 3.0] loop finished
```

The slow request's callback fires at 3.0, after its task has already failed with `"timeout"`, and is ignored; a second resume of a finished coroutine would have made the `assert` in `settle` fail. The `instant` case covers a callback that fires before `fn` even returns, which a cache produces; the `suspended` flag makes sure the task is resumed only if it really yielded. Writing this solution also exposed a trap in Section 14.7's `await`: in a call such as `fn(..., cb)`, Lua cuts `...` down to exactly one value, because only a vararg expression in the last position expands. So `await(fetch, url, timeout)` would lose `timeout`, and an `await` with no arguments would pass `nil` before the callback. The version here builds the argument list explicitly, and the same change belongs in `await`.

### Chapter 15

1. A `show` function protects every conversion with `pcall`, quotes and truncates strings, and is used for locals, upvalues and an error object that is not a string. The handler also skips C frames, so that an error raised with `error(...)` reports the Lua function that called `error`, not `error` itself:

```lua
-- Exercise 15.1: a report with locals and upvalues, truncated strings, and no way for
-- a broken __tostring to break the report itself.
local MAX = 40

local function show(v)
  local ok, s = pcall(tostring, v)                     -- __tostring may raise
  if not ok then return ("<%s whose __tostring failed: %s>"):format(type(v), tostring(s)) end
  if type(v) == "string" then s = ("%q"):format(v) end
  if #s > MAX then s = s:sub(1, MAX) .. ("... (%d bytes)"):format(#s) end
  return s
end

local function report(err)
  local msg = type(err) == "string" and err or show(err)   -- the message itself is not cut
  local lines = { "error: " .. msg }
  local level = 2                                      -- the failing function, skipping
  while debug.getinfo(level, "S").what == "C" do       -- C functions such as error()
    level = level + 1
  end
  local info = debug.getinfo(level, "Slf")
  lines[#lines + 1] = ("  at %s:%d"):format(info.short_src, info.currentline)
  for i = 1, math.huge do
    local name, value = debug.getlocal(level, i)
    if not name then break end
    if name:sub(1, 1) ~= "(" then lines[#lines + 1] = ("  local %s = %s"):format(name, show(value)) end
  end
  for i = 1, math.huge do                              -- upvalues of the same function
    local name, value = debug.getupvalue(info.func, i)
    if not name then break end
    lines[#lines + 1] = ("  upvalue %s = %s"):format(name, show(value))
  end
  return table.concat(lines, "\n")
end

local evil = setmetatable({}, { __tostring = function() error("no string for you") end })
local log_prefix = ("[combat] "):rep(10)               -- a long string
local multiplier = 1.5

local function damage(target, amount)
  local scaled = amount * multiplier
  local tag = log_prefix .. target.name
  return target.hp - scaled                            -- target.hp is nil
end

print(select(2, xpcall(damage, report, { name = "crate" }, 10)))
print(select(2, xpcall(function() error(evil) end, report)))
```

Output:

```text
error: report2.lua:42: attempt to perform arithmetic on a nil value (field 'hp')
  at report2.lua:42
  local target = table: 0x55fe406e0f80
  local amount = 10
  local scaled = 15.0
  local tag = "[combat] [combat] [combat] [combat] [co... (97 bytes)
  upvalue multiplier = 1.5
  upvalue log_prefix = "[combat] [combat] [combat] [combat] [co... (92 bytes)
error: <table whose __tostring failed: report2.lua:35: no string for you>
  at report2.lua:46
  upvalue _ENV = table: 0x55fe406dac50
  upvalue evil = <table whose __tostring failed: report2.lua:35: no string for you>
```

The first report shows the two upvalues the failing function uses (`multiplier` and `log_prefix`), with the long string cut at 40 characters and its full length given. In the second, the error object's own `__tostring` raises an error, and the report says so instead of failing; without the `pcall`, the message handler would itself have raised an error, and Lua would have replaced the whole report with a bare "error in error handling". (Table addresses differ from run to run.)

2. Two versions of `with_lock`, each tried with two failures: inside `f`, the release of a second resource raises an error; and `f` is suspended in a task that is then cancelled:

```lua
-- Exercise 15.2: with_lock written with pcall and with <close>, under two failures.
local function new_lock(name)
  local lock = { name = name, held = false }
  function lock.acquire() assert(not lock.held, name .. " already held"); lock.held = true end
  function lock.release() lock.held = false end
  return lock
end

local function with_lock_pcall(lock, f, ...)
  lock.acquire()
  local r = table.pack(pcall(f, ...))
  lock.release()
  if not r[1] then error(r[2], 0) end
  return table.unpack(r, 2, r.n)
end

local function with_lock_close(lock, f, ...)
  lock.acquire()
  local _ <close> = setmetatable({}, { __close = function() lock.release() end })
  return f(...)
end

local function failing_resource()                     -- its release fails
  return setmetatable({}, { __close = function() error("file system went away", 0) end })
end

for _, impl in ipairs({ { "pcall", with_lock_pcall }, { "<close>", with_lock_close } }) do
  local name, with_lock = impl[1], impl[2]
  -- Failure 1: inside f, the release of a second resource raises an error.
  local lock = new_lock("save lock")
  local ok, err = pcall(with_lock, lock, function()
    local file <close> = failing_resource()
    return "saved"
  end)
  print(("%-8s release fails inside f: ok=%s err=%q, lock held afterwards: %s"):format(
    name, tostring(ok), tostring(err), tostring(lock.held)))
  -- Failure 2: f is suspended inside a task, and the task is cancelled.
  lock = new_lock("save lock")
  local co = coroutine.create(function()
    with_lock(lock, function() coroutine.yield("waiting for the disk") end)
  end)
  coroutine.resume(co)
  coroutine.close(co)
  print(("%-8s task cancelled inside f:  lock held afterwards: %s"):format(name, tostring(lock.held)))
end
```

Output:

```text
pcall    release fails inside f: ok=false err="file system went away", lock held afterwards: false
pcall    task cancelled inside f:  lock held afterwards: true
<close>  release fails inside f: ok=false err="file system went away", lock held afterwards: false
<close>  task cancelled inside f:  lock held afterwards: false
```

Both versions release the lock when the release of the second resource fails: that failure is an ordinary error propagating out of `f`, and both handle errors. They differ when the task is cancelled. `coroutine.close` discards the suspended frames without raising an error in them, so the `pcall` version never reaches its `lock.release()`, while the `<close>` variable's handler runs as part of closing the coroutine. That is the general reason to prefer `<close>` for cleanup in code that may run inside a scheduler's tasks.

3. The snapshot records, for every table reachable from the root (once each, so shared tables and cycles are fine), a shallow copy of its contents. Rollback clears each original table and refills it from its copy, so tables keep their identity:

```lua
-- Exercise 15.3: a transaction that snapshots nested tables and restores them in place,
-- so references to a nested table held elsewhere see the rollback too.
local function snapshot(root)
  local saved = {}                                     -- table -> shallow copy of its contents
  local function walk(t)
    if saved[t] then return end                        -- shared or cyclic: once is enough
    local copy = {}
    saved[t] = copy
    for k, v in pairs(t) do
      copy[k] = v
      if type(v) == "table" then walk(v) end
      if type(k) == "table" then walk(k) end
    end
  end
  walk(root)
  return saved
end

local function restore(saved)
  for t, copy in pairs(saved) do
    for k in pairs(t) do t[k] = nil end                -- clear, then refill: identity is kept
    for k, v in pairs(copy) do t[k] = v end
  end
end

local function transaction(t)
  local saved = snapshot(t)
  return setmetatable({}, { __close = function(_, err)
    if err then restore(saved); print("  rolled back: " .. tostring(err):gsub("^.-:%d+: ", "")) end
  end })
end

local player = { gold = 100, bag = { potions = 2, scrolls = { "fire" } } }
player.bag.owner = player                              -- a cycle, for good measure
local scrolls = player.bag.scrolls                     -- a reference held elsewhere

local function trade()
  local _ <close> = transaction(player)
  player.gold = player.gold - 30
  player.bag.potions = player.bag.potions + 1
  table.insert(player.bag.scrolls, "ice")
  player.bag.gem = { value = 50 }                      -- a new nested table
  error("the merchant changed their mind")
end

print(pcall(trade))
print(("gold %d, potions %d, scrolls %s, gem %s"):format(player.gold, player.bag.potions,
  table.concat(scrolls, ","), tostring(player.bag.gem)))
print("same scrolls table:", scrolls == player.bag.scrolls, "cycle intact:", player.bag.owner == player)
```

Output:

```text
  rolled back: the merchant changed their mind
false	deeptx.lua:43: the merchant changed their mind
gold 100, potions 2, scrolls fire, gem nil
same scrolls table:	true	cycle intact:	true
```

Restoring in place matters: another part of the program held a reference to the `scrolls` table, and it sees the rollback (`fire` only) because it is still the same table. A rollback that replaced nested tables with copies would have left that reference pointing at the changed version. The nested table created during the transaction (`gem`) disappears because its parent's contents are restored. The cost is proportional to everything reachable from the root, so for large state a real game would log changes instead of snapshotting.

4. Error objects get a `code`, and `retry` decides by the code alone, never by parsing the message:

```lua
-- Exercise 15.4: error objects with a code, and a handler that retries "busy" errors.
local Err = {}
Err.__index = Err
Err.__tostring = function(e)
  local s, cause = ("%s [%s]"):format(e.msg, e.code), e.cause
  while cause do
    if getmetatable(cause) == Err then
      s = s .. "\n  caused by: " .. cause.msg .. " [" .. cause.code .. "]"; cause = cause.cause
    else s = s .. "\n  caused by: " .. tostring(cause); cause = nil end
  end
  return s
end
local function new_err(code, msg, cause) return setmetatable({ code = code, msg = msg, cause = cause }, Err) end
local function code_of(e) return getmetatable(e) == Err and e.code or nil end

-- retry(f, ...): up to 3 attempts while f raises errors whose code is "busy".
local function retry(f, ...)
  local last
  for attempt = 1, 3 do
    local r = table.pack(pcall(f, ...))
    if r[1] then return table.unpack(r, 2, r.n) end
    last = r[2]
    if code_of(last) ~= "busy" then error(last, 0) end -- anything else: give up at once
    print(("  attempt %d: busy, retrying"):format(attempt))
  end
  error(new_err("gave_up", "still busy after 3 attempts", last), 0)
end

-- A save operation that is busy a given number of times, then succeeds.
local function make_save(busy_times)
  local calls = 0
  return function(slot)
    calls = calls + 1
    if calls <= busy_times then error(new_err("busy", "disk busy"), 0) end
    if slot == "corrupt" then error(new_err("corrupt", "save file is damaged"), 0) end
    return "saved to " .. slot
  end
end

print("busy twice:"); print("  ->", pcall(retry, make_save(2), "slot1"))
print("busy five times:")
local ok, e = pcall(retry, make_save(5), "slot1"); print("  ->", ok, tostring(e))
print("corrupt:")
ok, e = pcall(retry, make_save(0), "corrupt"); print("  ->", ok, tostring(e))
print("a plain Lua error:")
ok, e = pcall(retry, function() local t = nil; return t.x end); print("  ->", ok, tostring(e))
```

Output:

```text
busy twice:
  attempt 1: busy, retrying
  attempt 2: busy, retrying
  ->	true	saved to slot1
busy five times:
  attempt 1: busy, retrying
  attempt 2: busy, retrying
  attempt 3: busy, retrying
  ->	false	still busy after 3 attempts [gave_up]
  caused by: disk busy [busy]
corrupt:
  ->	false	save file is damaged [corrupt]
a plain Lua error:
  ->	false	retry.lua:46: attempt to index a nil value (local 't')
```

A busy disk that recovers on the third attempt succeeds; one that stays busy produces a `gave_up` error whose cause is the last `busy` error, so the chain explains what happened; a `corrupt` error and a plain Lua error (a string, with no code) are passed through at once, unchanged. Retrying only what is known to be transient is the important design choice: retrying a corrupt save or a programming error three times only delays the report.

5. The module looks `warn` up at call time rather than keeping a local copy, which is what lets the test replace it; under LuaJIT, which has no `warn`, it writes to standard error instead:

```lua
-- Exercise 15.5: warn once per deprecated name, tested by replacing warn.
local M = {}
local warned = {}

local function emit(...)                               -- look warn up at call time, so a test
  local w = rawget(_G, "warn")                         -- can replace it; LuaJIT has none
  if w then w(...) else io.stderr:write(table.concat({ ... }), "\n") end
end

function M.deprecate(name, f, instead)
  return function(...)
    if not warned[name] then
      warned[name] = true
      emit("deprecated: ", name, instead and (", use " .. instead .. " instead") or "")
    end
    return f(...)
  end
end
function M.reset() warned = {} end                      -- for tests

-- The test.
local captured = {}
local real_warn = warn
warn = function(...) captured[#captured + 1] = table.concat({ ... }) end

local api = {}
api.spawn = function(kind) return "spawned " .. kind end
api.create = M.deprecate("create", api.spawn, "spawn")
api.make = M.deprecate("make", api.spawn, "spawn")
for _ = 1, 5 do api.create("bat") end
api.make("orc"); api.make("orc")
print(api.create("troll"))

warn = real_warn
print(#captured .. " warning(s):")
for _, w in ipairs(captured) do print("  " .. w) end
assert(#captured == 2, "each name must warn exactly once")
print("test passed")
```

Output:

```text
spawned troll
2 warning(s):
  deprecated: create, use spawn instead
  deprecated: make, use spawn instead
test passed
```

Six calls to `create` and two to `make` produced exactly two warnings, one per name. The test puts the real `warn` back as soon as the calls are done. In a busted suite, install the replacement in `before_each` and restore it in `after_each` (or with `finally`), so that a test that fails halfway cannot leave the replacement installed for the tests after it.

### Chapter 16

1. and 2. `sched.new()` builds every piece of state (the clock, the heap, the signal lists, the task records and the error handler) inside the function, so each call returns a scheduler that shares nothing with any other. The module itself holds only the two heap functions, which have no state:

```lua
-- lantern/sched.lua: Exercise 16.1. The scheduler of Exercises 14.1 and 14.2, made a
-- constructor: sched.new() returns an independent scheduler with its own clock and tasks.
local M = {}
local EPS = 1e-9

local function push(heap, item)
  heap[#heap + 1] = item
  local i = #heap
  while i > 1 do
    local p = i // 2
    if heap[p].wake <= item.wake then break end
    heap[i], heap[p] = heap[p], item
    i = p
  end
end

local function pop(heap)
  local top, last = heap[1], heap[#heap]
  heap[#heap] = nil
  local n = #heap
  if n > 0 then
    local i = 1
    while true do
      local l, r, m = 2 * i, 2 * i + 1, i
      if l <= n and heap[l].wake < (m == i and last or heap[m]).wake then m = l end
      if r <= n and heap[r].wake < (m == i and last or heap[m]).wake then m = r end
      if m == i then break end
      heap[i] = heap[m]; i = m
    end
    heap[i] = last
  end
  return top
end

function M.new()
  local sched = {}
  local now = 0
  local sleeping = {}        -- min-heap of { wake = t, co = co, token = n }
  local waiting = {}         -- signal name -> list of { co = co, token = n }
  local task = setmetatable({}, { __mode = "k" })    -- co -> { name, token, cancelled }
  local next_token = 0
  local on_error = function(name, msg) print("task " .. name .. " failed: " .. msg) end

  local function run(co, ...)
    local ok, err = coroutine.resume(co, ...)
    if not ok then
      on_error(task[co] and task[co].name or "?", debug.traceback(co, tostring(err)):match("^[^\n]*"))
      coroutine.close(co)
    end
  end

  -- Resume co for the wait identified by token, if that wait is still pending.
  local function wake(co, token, ...)
    local t = task[co]
    if not t or t.cancelled or t.token ~= token or coroutine.status(co) ~= "suspended" then
      return false
    end
    t.token = nil                                   -- this wait is used up
    run(co, ...)
    return true
  end

  local function new_token(co)
    next_token = next_token + 1
    task[co].token = next_token
    return next_token
  end

  function sched.spawn(name, f, ...)
    local co = coroutine.create(f)
    task[co] = { name = name }
    run(co, ...)
    return co
  end

  function sched.wait(seconds)
    local co = coroutine.running()
    push(sleeping, { wake = now + seconds, co = co, token = new_token(co) })
    return coroutine.yield()
  end

  function sched.wait_signal(name)
    local co = coroutine.running()
    local list = waiting[name] or {}
    waiting[name] = list
    list[#list + 1] = { co = co, token = new_token(co) }
    return coroutine.yield()
  end

  -- 14.2: whichever comes first. Returns "timeout", or the signal's values.
  function sched.wait_any(seconds, name)
    local co = coroutine.running()
    local token = new_token(co)                     -- one token shared by both entries
    push(sleeping, { wake = now + seconds, co = co, token = token, timeout = true })
    local list = waiting[name] or {}
    waiting[name] = list
    list[#list + 1] = { co = co, token = token }
    return coroutine.yield()
  end

  function sched.signal(name, ...)
    local list = waiting[name]
    if not list then return 0 end
    waiting[name] = nil
    local n = 0
    for _, w in ipairs(list) do
      if wake(w.co, w.token, ...) then n = n + 1 end
    end
    return n
  end

  -- 14.1: cancel a task wherever it waits; its <close> variables run.
  function sched.cancel(co)
    local t = task[co]
    if not t or t.cancelled then return false end
    if coroutine.status(co) == "running" then error("a task cannot cancel itself; return instead", 2) end
    t.cancelled, t.token = true, nil                -- heap entries are skipped from now on
    for name, list in pairs(waiting) do             -- signal lists are cleaned at once
      for i = #list, 1, -1 do if list[i].co == co then table.remove(list, i) end end
      if #list == 0 then waiting[name] = nil end
    end
    local ok, err = coroutine.close(co)
    if not ok then on_error(t.name, "error while closing: " .. tostring(err)) end
    return true
  end

  function sched.update(dt)
    now = now + dt
    local due = {}
    while sleeping[1] and sleeping[1].wake <= now + EPS do
      local item = pop(sleeping)
      due[#due + 1] = item
    end
    for _, item in ipairs(due) do
      if item.timeout then wake(item.co, item.token, "timeout") else wake(item.co, item.token) end
    end
  end

  function sched.time() return now end
  function sched.count_sleeping() return #sleeping end
  function sched.set_error_handler(f) on_error = f end

  return sched
end

return M
```

The tests now make a fresh scheduler in `before_each`, instead of clearing `package.loaded` and requiring the module again, and one test checks that two schedulers really are independent. The two tests for Exercise 2 are at the end:

```lua
-- spec/sched_spec.lua: tests for lantern.sched (Exercises 16.1 and 16.2).
local Sched = require("lantern.sched")

describe("lantern.sched", function()
  local sched
  before_each(function() sched = Sched.new() end)   -- a fresh scheduler, no module reload

  it("wakes a task after its wait", function()
    local woke_at
    sched.spawn("t", function() sched.wait(1); woke_at = sched.time() end)
    for _ = 1, 9 do sched.update(0.1) end
    assert.is_nil(woke_at)
    sched.update(0.1)
    assert.near(1.0, woke_at, 1e-9)
  end)

  it("wakes tasks in order of their wake time", function()
    local order = {}
    for _, d in ipairs({ 3, 1, 2, 5, 4 }) do
      sched.spawn("t" .. d, function() sched.wait(d); order[#order + 1] = d end)
    end
    for _ = 1, 6 do sched.update(1) end
    assert.same({ 1, 2, 3, 4, 5 }, order)
  end)

  it("passes signal arguments to every waiter", function()
    local got = {}
    for i = 1, 2 do
      sched.spawn("w" .. i, function() got[i] = { sched.wait_signal("go") } end)
    end
    assert.equal(2, sched.signal("go", "now", 42))
    assert.same({ { "now", 42 }, { "now", 42 } }, got)
  end)

  it("keeps two schedulers independent", function()
    local other = Sched.new()
    local a, b = false, false
    sched.spawn("a", function() sched.wait(1); a = true end)
    other.spawn("b", function() other.wait(1); b = true end)
    sched.update(1)
    assert.is_true(a)
    assert.is_false(b)
  end)

  it("skips a task cancelled while asleep, and closes it", function()      -- 16.2
    local woke, closed = false, false
    local co = sched.spawn("sleeper", function()
      local _ <close> = setmetatable({}, { __close = function() closed = true end })
      sched.wait(1)
      woke = true
    end)
    assert.is_true(sched.cancel(co))
    assert.is_true(closed)
    for _ = 1, 3 do sched.update(1) end
    assert.is_false(woke)
    assert.equal(0, sched.count_sleeping())
  end)

  it("does not resume a waiter twice when it raises the signal itself", function()  -- 16.2
    local runs = 0
    sched.spawn("echo", function()
      while true do
        sched.wait_signal("go")
        runs = runs + 1
        sched.signal("go")           -- raised from inside its own handler
      end
    end)
    assert.equal(1, sched.signal("go"))
    assert.equal(1, runs)
    assert.equal(1, sched.signal("go"))   -- and it is still listening for the next one
    assert.equal(2, runs)
  end)

  it("reports a task's error to the handler and carries on", function()
    local msgs = {}
    sched.set_error_handler(function(name, msg) msgs[#msgs + 1] = name .. ": " .. msg end)
    sched.spawn("bad", function() sched.wait(1); error("boom") end)
    sched.update(1)
    assert.equal(1, #msgs)
    assert.matches("bad: .*boom", msgs[1])
  end)
end)
```

The second Exercise 2 test catches a real bug class. When `echo` raises `"go"` from inside its own handler, the signal list has already been taken and cleared, and `echo` has not yet called `wait_signal` again, so the inner `signal` finds nobody and returns 0. A version that walked the live list instead of taking it would meet `echo` again: when `echo` loops back to `wait_signal`, it appends a fresh registration to that same list, the outer loop reaches it, and `echo` is resumed again for the same signal, and again, forever.

3. The metatable records the file and line of the first assignment to each global, and allows the assignment when the assigning function is any file's main chunk (`what == "main"`), or C code such as `require` setting a module global:

```lua
-- strict2.lua: Exercise 16.3. Globals may be declared in the main chunk of any file;
-- strict.declared() reports which file declared each one first.
local declared = {}                       -- name -> "file:line" of the first declaration
local strict = {}

setmetatable(_G, {
  __newindex = function(t, k, v)
    if not declared[k] then
      local info = debug.getinfo(2, "Sl")
      if info.what ~= "main" and info.what ~= "C" then
        error(("assignment to undeclared global '%s'"):format(k), 2)
      end
      declared[k] = info.what == "C" and "(C)" or ("%s:%d"):format(info.short_src, info.currentline)
    end
    rawset(t, k, v)
  end,
  __index = function(_, k)
    if not declared[k] then error(("undeclared global '%s'"):format(k), 2) end
  end,
})

function strict.declared()
  local names = {}
  for k, where in pairs(declared) do names[#names + 1] = ("%-8s %s"):format(k, where) end
  table.sort(names)
  return names
end
return strict
```

Two small mods use it. `settings.lua` declares `VOLUME` and `DIFFICULTY` in its main chunk; `combat.lua` declares `SEED`, then misspells `DIFFICULTY` and assigns an undeclared `HITS` inside functions:

```lua
-- mods/combat.lua: declares one global, then misuses two inside functions.
SEED = 42
local M = {}
function M.damage(amount) return amount * (DIFICULTY == "hard" and 2 or 1) end  -- typo
function M.reset() HITS = 0 end                                   -- not declared anywhere
function M.louder() VOLUME = VOLUME + 0.1 end                     -- declared elsewhere: fine
return M
```

```lua
-- Exercise 16.3: globals declared in any file's main chunk.
package.path = "./?.lua;" .. package.path
local strict = require("strict2")
dofile("mods/settings.lua")
local combat = dofile("mods/combat.lua")
print(pcall(combat.damage, 10))
print(pcall(combat.reset))
combat.louder()
print("VOLUME", VOLUME)
for _, line in ipairs(strict.declared()) do print(line) end
```

Output:

```text
false	mods/combat.lua:4: undeclared global 'DIFICULTY'
false	mods/combat.lua:5: assignment to undeclared global 'HITS'
VOLUME	0.9
DIFFICULTY mods/settings.lua:3
SEED     mods/combat.lua:2
VOLUME   mods/settings.lua:2
```

Both mistakes are caught, with the line that made them, and `combat.louder` may update `VOLUME` because `settings.lua` declared it. The original `strict.lua` already accepted assignments from any main chunk, since `debug.getinfo` reports `"main"` for every file's top level; what this version adds is the record of where each global came from, which is what a reader of a mod-heavy codebase needs when a global's value surprises them.

4. The configuration language has two sections with typed fields, plus `bind "key" "action"`. `load` takes the file system as an optional argument, defaulting to `io.open`, and collects every problem with the line of the configuration file it came from instead of stopping at the first:

```lua
-- lantern/config.lua: Exercise 16.4. Load a configuration file written in a small DSL.
-- The file system is a parameter, so tests can pass a fake one.
local M = {}

local schema = {
  window = { width = "number", height = "number", fullscreen = "boolean" },
  audio  = { volume = "number", music = "boolean" },
}

local function default_read_file(path)
  local f, err = io.open(path, "r")
  if not f then return nil, err end
  local text = f:read("a")
  f:close()
  return text
end

-- load(path [, read_file]) -> config table, or nil and a list of problems.
function M.load(path, read_file)
  read_file = read_file or default_read_file
  local text, err = read_file(path)
  if not text then return nil, { err } end
  local config = { window = {}, audio = {}, bindings = {} }
  local problems = {}
  local function problem(msg)
    local info = debug.getinfo(3, "Sl")          -- the line in the configuration file
    problems[#problems + 1] = ("%s:%d: %s"):format(info.short_src, info.currentline, msg)
  end
  local env = {}
  for section, fields in pairs(schema) do       -- window { ... }, audio { ... }
    env[section] = function(t)
      if type(t) ~= "table" then problem(section .. " needs a table"); return end
      for k, v in pairs(t) do
        if not fields[k] then problem(("%s: unknown setting %q"):format(section, k))
        elseif type(v) ~= fields[k] then
          problem(("%s.%s must be a %s, not %s"):format(section, k, fields[k], type(v)))
        else config[section][k] = v end
      end
    end
  end
  function env.bind(key)                        -- bind "space" "jump"
    return function(action) config.bindings[key] = action end
  end
  local chunk, lerr = load(text, "@" .. path, "t", env)
  if not chunk then return nil, { lerr } end
  local ok, rerr = pcall(chunk)
  if not ok then return nil, { rerr } end
  if #problems > 0 then return nil, problems end
  return config
end

return M
```

```lua
-- spec/config_spec.lua: tests for lantern.config, with a fake file system.
local config = require("lantern.config")

local function fake_fs(files)
  return function(path)
    if files[path] then return files[path] end
    return nil, path .. ": No such file or directory"
  end
end

describe("lantern.config", function()
  it("loads a valid file", function()
    local fs = fake_fs({ ["game.cfg"] = [[
window { width = 1280, height = 720 }
audio { volume = 0.5 }
bind "space" "jump"
]] })
    local c = assert(config.load("game.cfg", fs))
    assert.same({ width = 1280, height = 720 }, c.window)
    assert.equal(0.5, c.audio.volume)
    assert.equal("jump", c.bindings.space)
  end)

  it("reports every problem with its line", function()
    local fs = fake_fs({ ["bad.cfg"] = "window { width = 'wide' }\naudio { loud = true }\n" })
    local c, problems = config.load("bad.cfg", fs)
    assert.is_nil(c)
    assert.same({
      "bad.cfg:1: window.width must be a number, not string",
      'bad.cfg:2: audio: unknown setting "loud"',
    }, problems)
  end)

  it("reports a missing file", function()
    local c, problems = config.load("none.cfg", fake_fs({}))
    assert.is_nil(c)
    assert.matches("No such file", problems[1])
  end)

  it("gives the file nothing but the DSL", function()
    local fs = fake_fs({ ["evil.cfg"] = "os.exit(1)" })
    local c, problems = config.load("evil.cfg", fs)
    assert.is_nil(c)
    assert.matches("attempt to index a nil value", problems[1])
  end)
end)
```

```text
$ cd proj && busted --lua=lua5.4 && luacheck -q --no-color lantern spec
++++++++++++++
14 successes / 0 failures / 0 errors / 0 pending : 0.007791 seconds
Total: 0 warnings / 0 errors in 7 files
```

The fake file system is a table of contents turned into a function with the same contract as the real one: text, or `nil` and an error message. Because the configuration file runs with only the DSL in its environment, the last test can show that `os.exit` is simply not there. The rockspec gains one line, `["lantern.config"] = "lantern/config.lua"`.

5. The entity binding from Chapter 9 needs nothing but its own source file, so the `builtin` build type can compile it with no makefile:

```lua
-- entity-0.1-1.rockspec: Exercise 16.5. The Chapter 9 entity binding as a rock.
rockspec_format = "3.0"
package = "entity"
version = "0.1-1"
source = { url = "git+https://example.com/entity.git", tag = "v0.1" }
description = {
  summary = "Lantern's Entity userdata type, as a C module.",
  license = "MIT",
}
dependencies = { "lua >= 5.4, < 5.6" }
build = {
  type = "builtin",                    -- no makefile: LuaRocks calls the C compiler itself
  modules = {
    entity = { sources = { "entity.c" } },   -- builds entity.so, which exports luaopen_entity
  },
}
```

```lua
-- try.lua: use the installed rock from the project tree.
package.cpath = "./rocks/lib/lua/5.4/?.so;" .. package.cpath
local Entity = require("entity")
local e = Entity(1, 2):move(3, 4)
print(e, package.searchpath("entity", package.cpath))
```

```text
$ cd rock && luarocks --lua-version=5.4 --tree=./rocks make > build.log 2>&1 && lua5.4 try.lua
Entity#1(4.0, 6.0)	./rocks/lib/lua/5.4/entity.so
  [C] entity 1 released
```

The second line of output is the binding's own `__gc` message from Chapter 9, printed when the state closes. `luarocks make` reads the rockspec in the current directory, compiles `entity.c` with the flags it found for Lua 5.4's headers, and installs `entity.so` under `rocks/lib/lua/5.4/`; `--tree` keeps it inside the project instead of the system tree. `try.lua` adds that directory to `package.cpath`; in a real project the same line comes from `luarocks path`, or from the host setting the path when it creates the state. The `source.url` is a placeholder: `make` builds from the local files and never fetches it, but `luarocks pack` and a published rock would.

### Chapter 17

1. The five probes, each written so that it runs everywhere and reports instead of failing:

```lua
-- features2.lua: Exercise 17.1. Five more rows for Chapter 17's feature table.
local function yes(b) return b and "yes" or "no" end
local rows = {
  { "math.ult",              yes(math.ult ~= nil) },
  { "utf8.char",             utf8 and utf8.char(72, 233, 8364) == "H\195\169\226\130\172" and "yes" or "no" },
  { "__close on files",      (function()
      local f = io.tmpfile()
      local mt = getmetatable(f)
      local has = type(mt) == "table" and mt.__close ~= nil
      f:close()
      return yes(has) end)() },
  { "%q round-trips 1/3",    (function()
      local ok, s = pcall(string.format, "%q", 1 / 3)
      if not ok then return "error" end
      local f = (loadstring or load)("return " .. s)
      return yes(f and f() == 1 / 3) end)() },
  { "# honours __len",       yes(#setmetatable({}, { __len = function() return 42 end }) == 42) },
}
for _, r in ipairs(rows) do print(r[2]) end
```

```text
$ sh compare2.sh
                       5.1      LuaJIT   5.4      5.5     
math.ult               no       no       yes      yes     
utf8.char              no       no       yes      yes     
__close on files       no       no       yes      yes     
%q round-trips 1/3     no       no       yes      yes     
# honours __len        no       no       yes      yes     
```

- **`math.ult`** (unsigned comparison) arrived with integers in 5.3; there is nothing to compare unsigned on 5.1 or LuaJIT, whose numbers are doubles (LuaJIT's 64-bit integers are FFI `cdata`, not Lua numbers).
- **`utf8.char`** arrived with the `utf8` library in 5.3. LuaJIT does not have the library, though LuaJIT strings hold UTF-8 bytes perfectly well.
- **`__close` on files** belongs to to-be-closed variables (5.4); with it, `local f <close> = io.open(...)` closes the file on any exit.
- **`%q` with floats.** From 5.4, `%q` writes a float in hexadecimal (`0x1.5555555555555p-2`), which reads back exactly. 5.1 and LuaJIT turn the number into a string with 14 significant digits and quote that, so `1/3` comes back as a string, and a shorter number than it was.
- **`#` and `__len`.** Only 5.2 and later consult `__len` for tables; 5.1 and LuaJIT ignore it and return the raw border, here 0.

2. `idiv` compiles the real `//` operator at run time where it exists, so this file still parses on 5.1 and LuaJIT; elsewhere it uses `math.floor(a / b)`, which is the same floor division on doubles. `tointeger` follows `math.tointeger` where it exists and imitates it elsewhere:

```lua
-- compat_num.lua: Exercise 17.2. idiv and tointeger that behave alike on every version.
local M = {}

-- Floor division. On 5.3+ the operator itself (compiled at run time, so that 5.1 and
-- LuaJIT can still parse this file); elsewhere math.floor of the quotient.
local native = (loadstring or load)("return function(a, b) return a // b end")
M.idiv = native and native() or function(a, b) return math.floor(a / b) end

-- tointeger: the integer value of x if x is a number with an exact integer value,
-- else nil. math.tointeger exists from 5.3; before that, numbers are doubles.
local mt_toint = math.tointeger
function M.tointeger(x)
  if type(x) ~= "number" then return nil end              -- strings too: as in 5.4.3+
  if mt_toint then return mt_toint(x) end
  if x ~= x or x == math.huge or x == -math.huge then return nil end
  if x ~= math.floor(x) then return nil end
  if x > 2^53 or x < -2^53 then return nil end              -- beyond 2^53 doubles skip integers
  if x == 0 then return 0 end                               -- -0.0 becomes 0, as in 5.3+
  return x
end
return M
```

```lua
-- Exercise 17.2: test idiv and tointeger with negative and large values.
package.path = "./?.lua;" .. package.path
local c = require("compat_num")
local show = function(v) return v == nil and "nil" or (string.format("%.17g", v):gsub("%.0+$", "")) end
local cases = { { 7, 2 }, { -7, 2 }, { 7, -2 }, { -7, -2 }, { 7.5, 2 }, { -0.5, 1 },
                { 2^53, 3 }, { -2^53 - 2, 4 } }
local out = {}
for _, p in ipairs(cases) do out[#out + 1] = show(c.idiv(p[1], p[2])) end
print("idiv:      " .. table.concat(out, " "))
out = {}
for _, x in ipairs({ 3, -3, 3.0, 3.5, -0.0, 2^31, 2^53, 2^63, 1/0, "7" }) do
  out[#out + 1] = show(c.tointeger(x))
end
print("tointeger: " .. table.concat(out, " "))
```

Output:

```text
idiv:      3 -4 -4 3 3 -1 3002399751580330 -2251799813685249
tointeger: 3 -3 3 nil 0 2147483648 9007199254740992 nil nil nil
```

All four implementations print the same two lines, which is the test. The values chosen are the ones that differ between naive implementations: `-7 // 2` is `-4` (floor, not truncation toward zero as in C); `7.5 // 2` is `3` (a float in 5.4, printed without its `.0` here); `2^53` divides exactly; and `tointeger(2^53)` is an integer but `2^63` is not, because a double that large is beyond what an integer can hold on 5.4 and beyond the 2^53 range where every integer is representable on 5.1. Two decisions are worth stating. `tointeger("7")` is `nil` everywhere: 5.4.3 and later reject strings, and earlier 5.4 releases converted them, so the portable rule is "numbers only". And `-0.0` becomes `0`, as `math.tointeger` does.

3. Three changes make the scheduler portable. `i // 2` becomes `math.floor(i / 2)`; `coroutine.close` is looked up once with `rawget` and called only if it exists; and `<close>` variables, which 5.1 and LuaJIT cannot parse, are replaced by `sched.defer(f)`, which registers a cleanup function that runs when the task finishes, fails or is cancelled, newest first, each under `pcall`:

```lua
-- lantern/sched.lua: Exercise 17.3. The scheduler of Exercise 16.1, ported to run on
-- LuaJIT and Lua 5.1 as well: no //, and cleanup through sched.defer instead of <close>.
local M = {}
local EPS = 1e-9
local co_close = rawget(coroutine, "close")   -- 5.4+ only: a feature test, not a version test

local function push(heap, item)
  heap[#heap + 1] = item
  local i = #heap
  while i > 1 do
    local p = math.floor(i / 2)
    if heap[p].wake <= item.wake then break end
    heap[i], heap[p] = heap[p], item
    i = p
  end
end

local function pop(heap)
  local top, last = heap[1], heap[#heap]
  heap[#heap] = nil
  local n = #heap
  if n > 0 then
    local i = 1
    while true do
      local l, r, m = 2 * i, 2 * i + 1, i
      if l <= n and heap[l].wake < (m == i and last or heap[m]).wake then m = l end
      if r <= n and heap[r].wake < (m == i and last or heap[m]).wake then m = r end
      if m == i then break end
      heap[i] = heap[m]; i = m
    end
    heap[i] = last
  end
  return top
end

function M.new()
  local sched = {}
  local now = 0
  local sleeping = {}        -- min-heap of { wake = t, co = co, token = n }
  local waiting = {}         -- signal name -> list of { co = co, token = n }
  local task = setmetatable({}, { __mode = "k" })    -- co -> { name, token, cancelled, cleanups }
  local next_token = 0
  local on_error = function(name, msg) print("task " .. name .. " failed: " .. msg) end

  -- Run a task's cleanup functions, newest first, each protected.
  local function cleanup(co)
    local t = task[co]
    local list = t and t.cleanups
    if not list then return end
    t.cleanups = nil
    for i = #list, 1, -1 do
      local ok, err = pcall(list[i])
      if not ok then on_error(t.name, "error in cleanup: " .. tostring(err)) end
    end
  end

  local function run(co, ...)
    local ok, err = coroutine.resume(co, ...)
    if not ok then
      on_error(task[co] and task[co].name or "?", debug.traceback(co, tostring(err)):match("^[^\n]*"))
    end
    if coroutine.status(co) == "dead" then cleanup(co) end   -- finished or failed
  end

  -- Resume co for the wait identified by token, if that wait is still pending.
  local function wake(co, token, ...)
    local t = task[co]
    if not t or t.cancelled or t.token ~= token or coroutine.status(co) ~= "suspended" then
      return false
    end
    t.token = nil                                   -- this wait is used up
    run(co, ...)
    return true
  end

  local function new_token(co)
    next_token = next_token + 1
    task[co].token = next_token
    return next_token
  end

  function sched.spawn(name, f, ...)
    local co = coroutine.create(f)
    task[co] = { name = name }
    run(co, ...)
    return co
  end

  function sched.wait(seconds)
    local co = coroutine.running()
    push(sleeping, { wake = now + seconds, co = co, token = new_token(co) })
    return coroutine.yield()
  end

  function sched.wait_signal(name)
    local co = coroutine.running()
    local list = waiting[name] or {}
    waiting[name] = list
    list[#list + 1] = { co = co, token = new_token(co) }
    return coroutine.yield()
  end

  -- 14.2: whichever comes first. Returns "timeout", or the signal's values.
  function sched.wait_any(seconds, name)
    local co = coroutine.running()
    local token = new_token(co)                     -- one token shared by both entries
    push(sleeping, { wake = now + seconds, co = co, token = token, timeout = true })
    local list = waiting[name] or {}
    waiting[name] = list
    list[#list + 1] = { co = co, token = token }
    return coroutine.yield()
  end

  function sched.signal(name, ...)
    local list = waiting[name]
    if not list then return 0 end
    waiting[name] = nil
    local n = 0
    for _, w in ipairs(list) do
      if wake(w.co, w.token, ...) then n = n + 1 end
    end
    return n
  end

  -- defer(f): call f when the current task ends, fails or is cancelled (the portable
  -- stand-in for a <close> variable).
  function sched.defer(f)
    local t = task[coroutine.running()]
    assert(t, "defer must be called inside a task")
    t.cleanups = t.cleanups or {}
    t.cleanups[#t.cleanups + 1] = f
  end

  function sched.cancel(co)
    local t = task[co]
    if not t or t.cancelled then return false end
    if coroutine.status(co) == "running" then error("a task cannot cancel itself; return instead", 2) end
    t.cancelled, t.token = true, nil
    for name, list in pairs(waiting) do
      for i = #list, 1, -1 do if list[i].co == co then table.remove(list, i) end end
      if #list == 0 then waiting[name] = nil end
    end
    cleanup(co)
    if co_close then co_close(co) end                     -- 5.4+: also free its stack now
    return true
  end

  function sched.update(dt)
    now = now + dt
    local due = {}
    while sleeping[1] and sleeping[1].wake <= now + EPS do
      local item = pop(sleeping)
      due[#due + 1] = item
    end
    for _, item in ipairs(due) do
      if item.timeout then wake(item.co, item.token, "timeout") else wake(item.co, item.token) end
    end
  end

  function sched.time() return now end
  function sched.count_sleeping() return #sleeping end
  function sched.set_error_handler(f) on_error = f end

  return sched
end

return M
```

The tests change the same way: the `<close>` variable in the cancellation test becomes a `sched.defer`, and one new test checks that cleanups also run when a task finishes normally or fails. Busted runs on LuaJIT and on 5.4 from the same LuaRocks tree; on 5.5, which has no LuaRocks tree here, a 40-line runner that provides `describe`, `it`, `before_each` and the handful of assertions the spec uses runs the same file:

```text
$ cd port && busted --lua=luajit && busted --lua=lua5.4 && lua5.5 mini_busted.lua spec/sched_spec.lua && luacheck -q --no-color --std luajit lantern
++++++++
8 successes / 0 failures / 0 errors / 0 pending : 0.002541 seconds
++++++++
8 successes / 0 failures / 0 errors / 0 pending : 0.004429 seconds
ok 1 - lantern.sched wakes a task after its wait
ok 2 - lantern.sched wakes tasks in order of their wake time
ok 3 - lantern.sched passes signal arguments to every waiter
ok 4 - lantern.sched keeps two schedulers independent
ok 5 - lantern.sched skips a task cancelled while asleep, and closes it
ok 6 - lantern.sched does not resume a waiter twice when it raises the signal itself
ok 7 - lantern.sched runs deferred cleanups when a task finishes or fails
ok 8 - lantern.sched reports a task's error to the handler and carries on
1..8
Total: 0 warnings / 0 errors in 1 file
```

`defer` is less convenient than `<close>`, because a task must call it explicitly, but it has one advantage: it works for cleanups registered in a loop or conditionally, which a `<close>` variable, tied to one block, does not. Once the scheduler runs on 5.4 and 5.5 only, the deferred functions can go back to being `<close>` variables without changing the tests' expectations.

4. Assignments to loop variables are compile errors in 5.5, so the scanner lets Lua 5.5's own compiler find them, with `load`. Uses of `global` as a name still compile in a stock 5.5.1 build, because `LUA_COMPAT_GLOBAL` keeps `global` a contextual keyword, so a small lexer finds those: it blanks out comments and strings (keeping newlines, so line numbers survive) and then looks for `global` that does not start a declaration:

```lua
-- scan55.lua: Exercise 17.4. Report Lua 5.5 porting hazards in source files.
-- Run it with Lua 5.5: compiling each file finds assignments to loop variables (and
-- reports the first per file); a small lexer finds uses of `global` as a name, which
-- stock 5.5 still accepts (LUA_COMPAT_GLOBAL) but a strict build rejects.

-- Blank out comments and string literals, keeping newlines so line numbers survive.
local function strip(src)
  local out, i, n = {}, 1, #src
  local function blank(s) return (s:gsub("[^\n]", " ")) end
  while i <= n do
    local c = src:sub(i, i)
    local long = src:match("^%-%-%[(=*)%[", i) or (c == "[" and src:match("^%[(=*)%[", i))
    if src:sub(i, i + 1) == "--" then
      local eq = src:match("^%-%-%[(=*)%[", i)
      local stop
      if eq then stop = select(2, src:find("]" .. eq .. "]", i, true)) or n
      else stop = (src:find("\n", i, true) or n + 1) - 1 end
      out[#out + 1] = blank(src:sub(i, stop)); i = stop + 1
    elseif long then
      local stop = select(2, src:find("]" .. long .. "]", i, true)) or n
      out[#out + 1] = blank(src:sub(i, stop)); i = stop + 1
    elseif c == '"' or c == "'" then
      local j = i + 1
      while j <= n and src:sub(j, j) ~= c do
        if src:sub(j, j) == "\\" then j = j + 1 end
        j = j + 1
      end
      out[#out + 1] = blank(src:sub(i, j)); i = j + 1
    else
      out[#out + 1] = c; i = i + 1
    end
  end
  return table.concat(out)
end

local function scan(path)
  local f = assert(io.open(path, "r"))
  local src = f:read("a")
  f:close()
  local found = {}
  local chunk, err = load(src, "@" .. path, "t")
  if not chunk then
    local line, msg = err:match(":(%d+): (.*)")
    if msg and msg:find("attempt to assign to const variable") then
      found[#found + 1] = { tonumber(line), "assignment to a loop variable (" .. msg .. ")" }
    else
      found[#found + 1] = { tonumber(line) or 0, "does not compile: " .. (msg or err) }
    end
  end
  local code, lineno = strip(src), 1
  for line in (code .. "\n"):gmatch("(.-)\n") do
    for pos, after in line:gmatch("()%f[%w_]global%f[^%w_]%s*(.?)") do
      -- `global x`, `global<const> ...`, `global function`, `global *` are 5.5 declarations;
      -- anything else (an assignment, a field, a parameter) uses `global` as a name.
      local before = line:sub(1, pos - 1)
      local declaration = before:match("^%s*$") and after:match("[%a_<*]")
      if not declaration then found[#found + 1] = { lineno, "'global' used as a name" } end
    end
    lineno = lineno + 1
  end
  table.sort(found, function(a, b) return a[1] < b[1] end)
  for _, h in ipairs(found) do print(("%s:%d: %s"):format(path, h[1], h[2])) end
  return #found
end

local total = 0
for _, path in ipairs(arg) do total = total + scan(path) end
print(("%d hazard(s) in %d file(s)"):format(total, #arg))
```

Three sample files: one with both hazards and the word `global` in a string and a comment, one with nothing to change, and one with an ordinary syntax error:

```lua
-- old/inventory.lua: written for Lua 5.4.
local global = { items = {} }          -- a variable called "global"
local function trim_all(list)
  for i = 1, #list do
    local s = list[i]
    for j = 1, 3 do
      j = j + 1                        -- assigns to the loop variable
    end
    list[i] = s:match("^%s*(.-)%s*$")
  end
end
local note = "the word global in a string is fine" -- global in a comment is fine too
return { global = global, trim_all = trim_all }
```

```text
$ lua5.5 scan55.lua old/inventory.lua old/ok.lua old/broken.lua
old/inventory.lua:2: 'global' used as a name
old/inventory.lua:7: assignment to a loop variable (attempt to assign to const variable 'j')
old/inventory.lua:13: 'global' used as a name
old/inventory.lua:13: 'global' used as a name
old/broken.lua:2: does not compile: unexpected symbol near '='
5 hazard(s) in 3 file(s)
```

Three limits of this approach are worth knowing. The compiler stops at the first error, so a file with two loop-variable assignments reports only the first; fix it and run again. A syntax error unrelated to 5.5 hides any loop-variable assignment after it, which is why it is reported rather than skipped. And the lexer is deliberately simple: it does not understand `[==[` strings that contain their own closing bracket of a different level, which real code almost never does. The scanner must run on 5.5 itself, since 5.4's compiler accepts assignments to loop variables.

5. The workload is Chapter 5's: 200,000 long-lived entity tables, then 300 frames that each create 3,000 short-lived vectors. Standalone Lua 5.4 starts in generational mode, which ignores the pause, so the script switches 5.4 and 5.5 to incremental mode first, to compare like with like; LuaJIT is incremental anyway:

```lua
-- gc_pause.lua: Exercise 17.5. Chapter 5's workload in incremental mode, with the
-- default pause and with compat.gc_param("pause", 150).
package.path = "./?.lua;" .. package.path
local compat = require("compat")
local pause = tonumber(arg and arg[1])

if _VERSION ~= "Lua 5.1" then           -- 5.4 and 5.5 (LuaJIT reports "Lua 5.1")
  collectgarbage("incremental")       -- standalone 5.4 starts in generational mode
end
local before = compat.gc_param("pause")             -- nil where it cannot be read (5.4)
if pause then compat.gc_param("pause", pause) end

local world = {}
for i = 1, 200000 do world[i] = { id = i, x = i, y = -i, tags = { "a", "b" } } end
collectgarbage(); collectgarbage()
local live = collectgarbage("count")
local peak, t0 = 0, os.clock()
for frame = 1, 300 do
  for i = 1, 3000 do
    local v = { x = i, y = frame }
    local w = { x = v.x * 2, y = v.y * 2 }
  end
  local kb = collectgarbage("count")
  if kb > peak then peak = kb end
end
print(("%-11s pause %-8s live %5.1f MB  peak %5.1f MB (%.2fx live)  %4.0f ms"):format(
  jit and (jit.status() and "LuaJIT" or "LuaJIT -joff") or _VERSION, pause and tostring(pause) or ("default" .. (before and "=" .. before or "")),
  live / 1024, peak / 1024, peak / live, (os.clock() - t0) * 1000))
```

```text
$ sh gc_compare.sh
LuaJIT      pause default=200 live  49.3 MB  peak  49.4 MB (1.00x live)     0 ms
LuaJIT      pause 150      live  49.3 MB  peak  49.4 MB (1.00x live)     0 ms
LuaJIT -joff pause default=200 live  49.3 MB  peak 121.2 MB (2.46x live)   181 ms
LuaJIT -joff pause 150      live  49.3 MB  peak  96.9 MB (1.96x live)   216 ms
Lua 5.4     pause default  live  49.8 MB  peak 100.0 MB (2.01x live)   423 ms
Lua 5.4     pause 150      live  49.8 MB  peak  74.1 MB (1.49x live)   430 ms
Lua 5.5     pause default=250 live  43.1 MB  peak 118.4 MB (2.75x live)   262 ms
Lua 5.5     pause 150      live  43.1 MB  peak  75.2 MB (1.74x live)   330 ms
```

The pause decides when a new cycle starts: when the heap reaches that percentage of the memory that survived the last collection. With incremental collection, peak memory tracks it: 5.4 runs at about twice the live data with its default pause of 200, and about one and a half times with 150. 5.5's default pause is 250, so its default peak is higher still, and 150 brings it down by more. In exchange, a lower pause starts cycles sooner, so the collector does more work; the timings show a small cost, though they vary from run to run.

LuaJIT needs two rows. With the JIT on, peak memory equals live memory, because the compiler's allocation sinking sees that the temporary vectors never escape the loop and never allocates them at all: there is nothing for the pause to act on. The timing agrees, since the whole loop of 900,000 iterations takes about a millisecond. With `-joff`, the interpreter allocates every vector, and the pause behaves as on 5.4, starting from LuaJIT's default of 200. Its peak at the same pause is higher than 5.4's, because LuaJIT's collector and table layout differ from 5.4's, so equal settings do not give equal peaks. The lesson for tuning is that the same setting means different things on different implementations, so measure on the one you ship.

### Chapter 18

All five solutions are applied to one file, `lantern/runtime2.lua`, so that they can be tested together; each change is marked with its exercise number:

```lua
-- lantern/runtime2.lua: the Chapter 18 runtime with the exercises applied:
-- a heap of sleeping tasks (18.1), locked strings and a size-checked string.rep (18.2),
-- an owner hook for per-script memory budgets (18.3), save and load (18.4), and the
-- portability changes that let it run on LuaJIT as well as 5.4 and 5.5 (18.5).
local R = {}
R.__index = R

local STEP = 1000
local EPS = 1e-9
local STOP = setmetatable({}, { __tostring = function() return "budget exceeded" end })
-- 18.5: what differs between LuaJIT and 5.4/5.5 comes from Chapter 17's compat module;
-- the two names it lacks are looked up with rawget, so luacheck passes with --std luajit
-- and with --std lua54.
local compat = require("compat")
local pack, unpack, load = compat.pack, compat.unpack, compat.load
local co_close = rawget(coroutine, "close")         -- 5.4+; LuaJIT's dead coroutines just go
local jit = rawget(_G, "jit")

local function copy(t) local c = {}; for k, v in pairs(t) do c[k] = v end; return c end

-- 18.2: the string metatable is shared by every script, so lock it once, with a guarded
-- copy of the library behind it (Section 11.4).
local MAX_STRING = 1024 * 1024
local real_rep = string.rep
local function s_rep(s, n, sep)
  local size = #s * n + (sep and #sep * (n - 1) or 0)
  if size > MAX_STRING then error("string.rep result too large", 2) end
  return real_rep(s, n, sep)
end
local function lock_strings()
  local mt = debug.getmetatable("")                  -- getmetatable sees false once locked
  if mt.__metatable ~= nil then return end           -- already locked by an earlier runtime
  local guarded = copy(string)
  guarded.rep, guarded.dump = s_rep, nil
  mt.__index = guarded
  mt.__metatable = false
end

-- 18.1: a binary min-heap of { wake, co, token }.
local function push(heap, item)
  heap[#heap + 1] = item
  local i = #heap
  while i > 1 do
    local p = math.floor(i / 2)                      -- not //: LuaJIT cannot parse it
    if heap[p].wake <= item.wake then break end
    heap[i], heap[p] = heap[p], item
    i = p
  end
end
local function pop(heap)
  local top, last = heap[1], heap[#heap]
  heap[#heap] = nil
  local n = #heap
  if n > 0 then
    local i = 1
    while true do
      local l, r, m = 2 * i, 2 * i + 1, i
      if l <= n and heap[l].wake < (m == i and last or heap[m]).wake then m = l end
      if r <= n and heap[r].wake < (m == i and last or heap[m]).wake then m = r end
      if m == i then break end
      heap[i] = heap[m]; i = m
    end
    heap[i] = last
  end
  return top
end

function R.new(opts)
  opts = opts or {}
  lock_strings()
  local self = setmetatable({
    budget = opts.budget or 200000,
    read_file = opts.read_file,
    write_file = opts.write_file,                    -- 18.4
    set_owner = opts.set_owner or function() end,    -- 18.3: the host's allocator hook
    log = opts.log or print,
    now = 0, frame = 0, next_token = 0,
    scripts = {},       -- name -> { module, used, disabled, entities = {} }
    tasks = {},         -- coroutine -> { script, entity, token }
    heap = {},          -- 18.1: sleeping tasks
    signals = {},       -- signal name -> list of { co, token }
    profile = nil,
    rules = {},
    encoders = {},      -- 18.4: field signature -> generated encoder
  }, R)
  self.hook = self:_meter()
  return self
end

-- 18.5: one hook for all tasks, which finds the running task's script itself. Under
-- LuaJIT a hook is global rather than per coroutine, so a hook per script (as in the
-- chapter) would charge every script to whichever one was started last.
function R:_meter()
  return function()
    local t = self.tasks[coroutine.running()]
    if not t then return end                         -- host code (LuaJIT's hook is global)
    local s = self.scripts[t.script]
    s.used = s.used + STEP
    local p = self.profile
    if p then
      local info = debug.getinfo(2, "Sl")
      if info then
        local key = info.short_src .. ":" .. info.currentline
        p.samples[key] = (p.samples[key] or 0) + 1
        p.total = p.total + 1
      end
    end
    if s.used > self.budget then error(STOP, 0) end
  end
end

function R:_token(co)
  self.next_token = self.next_token + 1
  self.tasks[co].token = self.next_token
  return self.next_token
end

function R:_env(script)
  local rt = self
  local env = {
    assert = assert, error = error, ipairs = ipairs, pairs = pairs, next = next,
    select = select, tonumber = tonumber, tostring = tostring, type = type,
    math = copy(math), string = copy(string), table = copy(table),
  }
  env.string.rep, env.string.dump = s_rep, nil       -- 18.2
  env.pcall = function(f, ...)
    local r = pack(pcall(f, ...))
    if not r[1] and r[2] == STOP then error(STOP, 0) end
    return unpack(r, 1, r.n)
  end
  function env.say(...) rt.log(("[%s] %s"):format(script, table.concat({ ... }, " "))) end
  function env.wait(seconds)
    local co = coroutine.running()
    push(rt.heap, { wake = rt.now + seconds, co = co, token = rt:_token(co) })
    return coroutine.yield()
  end
  function env.wait_signal(name)
    local co = coroutine.running()
    local list = rt.signals[name] or {}
    rt.signals[name] = list
    list[#list + 1] = { co = co, token = rt:_token(co) }
    return coroutine.yield()
  end
  function env.signal(name, ...) rt:signal(name, ...) end
  return env
end

function R:_compile(name)
  local src = assert(self.read_file("scripts/" .. name .. ".lua"))
  local chunk, err = load(src, "@scripts/" .. name .. ".lua", self:_env(name))
  if not chunk then return nil, err end
  if jit then jit.off(chunk, true) end               -- 18.5: compiled code skips count hooks
  self.set_owner(name)
  local ok, mod = pcall(chunk)
  self.set_owner(nil)
  if not ok then return nil, tostring(mod) end
  if type(mod) ~= "table" or type(mod.start) ~= "function" then
    return nil, name .. ": a script must return a table with a start function"
  end
  return mod
end

function R:_start_task(name, entity)
  local co = coroutine.create(self.scripts[name].module.start)
  debug.sethook(co, self.hook, "", STEP)
  self.tasks[co] = { script = name, entity = entity }
  self:_resume(co, entity)
end

function R:_resume(co, ...)
  local t = self.tasks[co]
  t.token = nil                                      -- the wait that resumed it is used up
  self.set_owner(t.script)                           -- 18.3: charge this script's allocations
  local ok, err = coroutine.resume(co, ...)
  self.set_owner(nil)
  if not ok then
    if err == STOP then self:quarantine(t.script, "instruction budget exceeded")
    elseif err == "not enough memory" then self:quarantine(t.script, "memory budget exceeded")
    else
      local msg = type(err) == "string" and err or ("a " .. type(err) .. " was raised")
      self.log(("error in %s: %s"):format(t.script, msg))
      self:_end_task(co)
    end
  elseif coroutine.status(co) == "dead" then
    self:_end_task(co)
  end
end

function R:_end_task(co)
  self.tasks[co] = nil                               -- its heap and signal entries go stale
  if co_close then co_close(co) end
end

function R:spawn(name, entity)
  local s = self.scripts[name]
  if not s then
    local mod, err = self:_compile(name)
    if not mod then self.log("cannot load " .. name .. ": " .. err); return end
    s = { module = mod, used = 0, entities = {} }
    self.scripts[name] = s
  end
  entity = entity or {}
  s.entities[#s.entities + 1] = entity
  self:_start_task(name, entity)
  return entity
end

function R:_stop_tasks(name)
  for co, t in pairs(self.tasks) do
    if t.script == name then self:_end_task(co) end
  end
end

function R:reload(name)
  local s = self.scripts[name]
  local mod, err = self:_compile(name)
  if not mod then return self.log("reload of " .. name .. " rejected: " .. err) end
  self:_stop_tasks(name)
  s.module, s.disabled, s.used = mod, false, 0
  for _, e in ipairs(s.entities) do self:_start_task(name, e) end
  self.log("reloaded " .. name)
end

function R:quarantine(name, why)
  self.scripts[name].disabled = true
  self:_stop_tasks(name)
  self.log(("script %s disabled: %s"):format(name, why))
end

function R:signal(name, ...)
  local list = self.signals[name]
  self.signals[name] = nil
  for _, w in ipairs(list or {}) do
    local t = self.tasks[w.co]
    if t and t.token == w.token then self:_resume(w.co, ...) end
  end
end

function R:load_rules(src)
  local rules = self.rules
  local function command(kind) return function(arg) return { kind, arg } end end
  local dsl = { say = command("say"), signal = command("signal"), spawn = command("spawn") }
  function dsl.when(event) return function(place) return function(cmds)
    rules[#rules + 1] = { event = event, place = place, commands = cmds }
  end end end
  assert(load(src, "=rules", dsl))()
end

function R:fire(event, place)
  for _, r in ipairs(self.rules) do
    if r.event == event and r.place == place then
      for _, c in ipairs(r.commands) do
        if c[1] == "say" then self.log("[rules] " .. c[2])
        elseif c[1] == "signal" then self:signal(c[2])
        elseif c[1] == "spawn" then self:spawn(c[2]) end
      end
    end
  end
end

-- 18.1: pop only the tasks that are due, instead of scanning every task.
function R:update(dt)
  self.now, self.frame = self.now + dt, self.frame + 1
  for _, s in pairs(self.scripts) do s.used = 0 end
  local due = {}
  while self.heap[1] and self.heap[1].wake <= self.now + EPS do due[#due + 1] = pop(self.heap) end
  for _, item in ipairs(due) do
    local t = self.tasks[item.co]
    if t and t.token == item.token and not self.scripts[t.script].disabled then
      self:_resume(item.co)
    end
  end
  local p = self.profile
  if p then
    p.frames_left = p.frames_left - 1
    if p.frames_left == 0 then self.profile = nil; self:_report(p) end
  end
end

function R:_report(p)
  local rows = {}
  for k, n in pairs(p.samples) do rows[#rows + 1] = { k, n } end
  table.sort(rows, function(a, b) return a[2] > b[2] or (a[2] == b[2] and a[1] < b[1]) end)
  self.log(("profile: %d samples"):format(p.total))
  for i = 1, math.min(3, #rows) do
    self.log(("  %3.0f%%  %s"):format(rows[i][2] / p.total * 100, rows[i][1]))
  end
end

-- 18.4: an encoder generated for each set of field names (Section 12.4): straight-line
-- code that writes one entity as E{...}. Numbers use %.17g so floats round-trip exactly;
-- booleans are written by hand, because LuaJIT's %q quotes them as strings.
local function value(v)
  local tv = type(v)
  if tv == "number" then
    if v ~= v or v == math.huge or v == -math.huge then error("cannot save " .. tostring(v)) end
    return ("%.17g"):format(v)
  elseif tv == "boolean" then return tostring(v)
  else return ("%q"):format(v) end
end

local function encoder_for(keys)
  local src = { "local format, value = ...\nreturn function(script, e)\n  return format('E{script=%q', script)" }
  for _, k in ipairs(keys) do
    src[#src + 1] = ("\n    .. %q .. value(e[%q])"):format(", [" .. ("%q"):format(k) .. "]=", k)
  end
  src[#src + 1] = "\n    .. '}'\nend\n"
  return assert(load(table.concat(src), "=encoder", {}))(string.format, value)
end

function R:save()
  local out = {}
  local names = {}
  for name in pairs(self.scripts) do names[#names + 1] = name end
  table.sort(names)
  for _, name in ipairs(names) do
    for _, e in ipairs(self.scripts[name].entities) do
      local keys = {}
      for k, v in pairs(e) do
        local tv = type(v)
        if type(k) == "string" and (tv == "number" or tv == "string" or tv == "boolean") then
          keys[#keys + 1] = k
        end
      end
      table.sort(keys)
      local sig = table.concat(keys, "\0")
      local enc = self.encoders[sig]
      if not enc then enc = encoder_for(keys); self.encoders[sig] = enc end
      out[#out + 1] = enc(name, e)
    end
  end
  return table.concat(out, "\n") .. "\n"
end

function R:load_state(text)
  local records = {}
  local chunk, err = load(text, "=save", { E = function(t) records[#records + 1] = t end })
  if not chunk then return nil, err end
  local ok, rerr = pcall(chunk)
  if not ok then return nil, rerr end
  for name, s in pairs(self.scripts) do self:_stop_tasks(name); s.entities = {} end
  for _, rec in ipairs(records) do
    local name = rec.script
    rec.script = nil
    if self.scripts[name] then self.scripts[name].disabled = false; self:spawn(name, rec)
    else self.log("load: no script called " .. tostring(name)) end
  end
  return #records
end

function R:command(line)
  local cmd, arg = line:match("^(%S+)%s*(.*)$")
  if cmd == "profile" then
    self.profile = { frames_left = tonumber(arg) or 60, samples = {}, total = 0 }
    self.log("profiling the next " .. self.profile.frames_left .. " frames")
  elseif cmd == "reload" then self:reload(arg)
  elseif cmd == "save" then
    local path = arg ~= "" and arg or "save.dat"
    self.write_file(path, self:save())
    self.log("saved to " .. path)
  elseif cmd == "load" then
    local path = arg ~= "" and arg or "save.dat"
    local n, err = self:load_state(assert(self.read_file(path)))
    self.log(n and ("loaded %d entities from %s"):format(n, path) or ("load failed: " .. err))
  elseif cmd == "stats" then
    local names = {}
    for n, s in pairs(self.scripts) do
      names[#names + 1] = ("%s(%d%s)"):format(n, #s.entities, s.disabled and ", disabled" or "")
    end
    table.sort(names)
    local n = 0
    for _ in pairs(self.tasks) do n = n + 1 end
    self.log(("frame %d: %d tasks; scripts: %s"):format(self.frame, n, table.concat(names, " ")))
  else self.log("unknown command: " .. line) end
end

return R
```

1. Sleeping tasks go into the binary heap from Chapter 14, keyed by wake time, with the token scheme from Exercise 14.1: each wait records a fresh token in the task, and an entry whose token no longer matches (because the task was reloaded, quarantined or woken by something else) is skipped when it comes out of the heap. `update` pops only the tasks that are due, instead of scanning all of them:

```lua
-- bench_heap.lua: Exercise 18.1. Frame time with 10,000 sleeping tasks, scanning every
-- task each frame (lantern.runtime) against a heap of wake times (lantern.runtime2).
package.path = "./?.lua;" .. package.path
local files = { ["scripts/sleeper.lua"] = [[
return { start = function(self)
  while true do wait(self.nap) end                 -- naps of 5 to 50 seconds
end }]] }

local function run(module_name)
  local R = require(module_name)
  local rt = R.new({ read_file = function(p) return files[p] end, log = function() end })
  for i = 1, 10000 do rt:spawn("sleeper", { nap = 5 + (i * 7919) % 46 }) end
  local frames, t0 = 600, os.clock()               -- 60 seconds at 0.1 s a frame
  for _ = 1, frames do rt:update(0.1) end
  return (os.clock() - t0) / frames * 1000
end

local function best(name)                         -- the fastest of three runs
  return math.min(run(name), run(name), run(name))
end
local old, new = best("lantern.runtime"), best("lantern.runtime2")
print(("10000 tasks: scan %.3f ms/frame, heap %.3f ms/frame (%.0fx faster)"):format(old, new, old / new))
```

```text
$ lua5.4 bench_heap.lua
10000 tasks: scan 1.447 ms/frame, heap 0.162 ms/frame (9x faster)
```

With 10,000 tasks, the scan visits every task every frame; the heap visits only the few dozen due ones, plus a logarithmic cost for each, so the frame time falls several times over. What remains is mostly the cost of resuming the due tasks, which both versions pay.

2. `lock_strings` replaces the shared string metatable's `__index` with a guarded copy of the string library and sets `__metatable`, so that `getmetatable("")` returns `false` and scripts cannot reach the metatable to undo it. The script environment's own `string` table gets the same `rep`. Two details matter. The metatable is shared by every string in the state, so the lock is done once, and later runtimes must check whether it is already locked with `debug.getmetatable`, because `getmetatable` now returns `false`. And because the metatable is shared, host code that calls `("x"):rep(n)` as a method is limited too; host code that needs a big string calls `string.rep` from the real library, which is unchanged. The new test:

```lua
-- spec/runtime_spec.lua: Chapter 18's tests, plus tests for Exercises 18.2 and 18.4,
-- run against lantern.runtime2 (on Lua 5.4 and on LuaJIT: Exercise 18.5).
local Runtime = require("lantern.runtime2")

local function make(files)
  local log = {}
  local rt = Runtime.new({
    budget = 50000,
    read_file = function(path) return files[path] end,
    log = function(msg) log[#log + 1] = msg end,
  })
  return rt, log
end

describe("lantern.runtime", function()
  it("quarantines a script that exceeds its frame budget", function()
    local rt, log = make({ ["scripts/spin.lua"] =
      "return { start = function() while true do end end }" })
    rt:spawn("spin")
    assert.is_true(rt.scripts.spin.disabled)
    assert.matches("disabled: instruction budget exceeded", log[#log])
  end)

  it("does not let pcall swallow the budget stop", function()
    local rt = make({ ["scripts/sly.lua"] = [[
      return { start = function()
        while true do pcall(function() while true do end end) end
      end }]] })
    rt:spawn("sly")
    assert.is_true(rt.scripts.sly.disabled)
  end)

  it("keeps entity state across a reload and rejects broken code", function()
    local files = { ["scripts/c.lua"] =
      "return { start = function(self) while true do self.n = (self.n or 0) + 1; wait(1) end end }" }
    local rt, log = make(files)
    local e = rt:spawn("c")
    for _ = 1, 3 do rt:update(1) end
    assert.equal(4, e.n)
    files["scripts/c.lua"] = "return {"                       -- broken
    rt:reload("c")
    assert.matches("rejected", log[#log])
    files["scripts/c.lua"] =
      "return { start = function(self) while true do self.n = self.n + 10; wait(1) end end }"
    rt:reload("c")
    assert.equal(14, e.n)                                       -- state kept, new code runs
  end)

  it("lets rules wake scripts waiting for a signal", function()
    local rt, log = make({ ["scripts/d.lua"] =
      "return { start = function() wait_signal('alarm'); say('shut') end }" })
    rt:load_rules([[when "enter" "cave" { signal "alarm" }]])
    rt:spawn("d")
    rt:fire("enter", "cave")
    assert.equal("[d] shut", log[#log])
  end)

  it("refuses a huge string.rep, also through the string metatable", function()  -- 18.2
    local rt, log = make({ ["scripts/big.lua"] = [[
      return { start = function() local s = ("x"):rep(2^28) end }]] })
    rt:spawn("big")
    assert.matches("string.rep result too large", log[#log])
    assert.equal(2^21, #string.rep("x", 2^21))                   -- the host's string.rep is the real one
    assert.is_false(getmetatable(""))                              -- the metatable is locked
  end)

  it("saves entities and restores them, restarting their tasks", function()  -- 18.4
    local files = { ["scripts/g.lua"] =
      "return { start = function(self) while true do self.n = (self.n or 0) + 1; wait(1) end end }" }
    local rt, log = make(files)
    rt.write_file = function(path, text) files[path] = text end
    local a = rt:spawn("g", { name = 'Ann "the" Guard', speed = 0.1 + 0.2 })
    rt:spawn("g", { name = "Bo", alert = true })
    for _ = 1, 3 do rt:update(1) end
    rt:command("save")
    assert.equal(4, a.n)
    for _ = 1, 5 do rt:update(1) end                               -- play on, then go back
    rt:command("load")
    assert.matches("loaded 2 entities", log[#log])
    local back = rt.scripts.g.entities[1]
    assert.equal('Ann "the" Guard', back.name)
    assert.equal(0.1 + 0.2, back.speed)                           -- exact float round trip
    assert.equal(5, back.n)                                       -- restored at 4, task ran once
    assert.is_true(rt.scripts.g.entities[2].alert)
  end)
end)
```

3. The runtime cannot measure memory itself, so it tells the host whose code is about to run: the host passes a `set_owner` function in the options, and the runtime calls it with the script's name around every resume and around running a script's main chunk, and with `nil` afterwards. The host's allocator is the one from Exercise 10.2, which tags every block with its owner, so a block freed later by the collector, while another script runs, is still credited to the script that made it. When a script's allocation would pass its limit, the allocator returns `NULL`; Lua turns that into a "not enough memory" error inside the script's coroutine, after an emergency collection, and the runtime quarantines the script:

```c
/* host18.c: Exercise 18.3. Per-script memory budgets for the Chapter 18 runtime.
   The allocator is the one from Exercise 10.2 (owners.c): every block carries a header
   naming the script that allocated it. The runtime tells the host whose code is about
   to run through opts.set_owner, and quarantines a script whose allocation fails. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stddef.h>
#include <lua.h>
#include <lauxlib.h>
#include <lualib.h>

#define MAX_OWNERS 16
#define LIMIT (512 * 1024)                      /* 512 KB per script */
typedef struct { char name[32]; size_t used, peak, limit; } Owner;
typedef struct { Owner owners[MAX_OWNERS]; int count, current; } Budget;
typedef union { struct { size_t size; int owner; } h; max_align_t align; } Header;

static void *owner_alloc(void *ud, void *ptr, size_t osize, size_t nsize) {
  Budget *b = ud;
  (void)osize;
  Header *old = ptr ? (Header *)ptr - 1 : NULL;
  int who = old ? old->h.owner : b->current;    /* a block stays charged to its creator */
  Owner *o = &b->owners[who];
  size_t before = old ? old->h.size : 0;
  if (nsize == 0) { o->used -= before; free(old); return NULL; }
  if (nsize > before && o->limit && o->used + (nsize - before) > o->limit)
    return NULL;                                /* over this script's budget */
  Header *n = realloc(old, sizeof(Header) + nsize);
  if (!n) return NULL;
  n->h.size = nsize; n->h.owner = who;
  o->used = o->used - before + nsize;
  if (o->used > o->peak) o->peak = o->used;
  return n + 1;
}

static int find_owner(Budget *b, const char *name) {
  for (int i = 0; i < b->count; i++) if (strcmp(b->owners[i].name, name) == 0) return i;
  if (b->count == MAX_OWNERS) return 0;         /* table full: charge the host */
  Owner *o = &b->owners[b->count];
  snprintf(o->name, sizeof o->name, "%s", name);
  o->used = o->peak = 0;
  o->limit = LIMIT;
  return b->count++;
}

static int set_owner(lua_State *L) {            /* set_owner(name) or set_owner(nil) */
  Budget *b = lua_touserdata(L, lua_upvalueindex(1));
  b->current = lua_isnoneornil(L, 1) ? 0 : find_owner(b, luaL_checkstring(L, 1));
  return 0;
}

static int usage(lua_State *L) {                /* usage() -> { name = {used, peak} } */
  Budget *b = lua_touserdata(L, lua_upvalueindex(1));
  lua_newtable(L);
  for (int i = 0; i < b->count; i++) {
    lua_createtable(L, 2, 0);
    lua_pushinteger(L, (lua_Integer)(b->owners[i].used / 1024)); lua_rawseti(L, -2, 1);
    lua_pushinteger(L, (lua_Integer)(b->owners[i].peak / 1024)); lua_rawseti(L, -2, 2);
    lua_setfield(L, -2, b->owners[i].name);
  }
  return 1;
}

int main(int argc, char **argv) {
  static Budget budget;
  snprintf(budget.owners[0].name, sizeof budget.owners[0].name, "(host)");
  budget.count = 1;                             /* owner 0, the host, has no limit */
  lua_State *L = lua_newstate(owner_alloc, &budget);
  luaL_openlibs(L);
  lua_pushlightuserdata(L, &budget); lua_pushcclosure(L, set_owner, 1);
  lua_setglobal(L, "lantern_set_owner");
  lua_pushlightuserdata(L, &budget); lua_pushcclosure(L, usage, 1);
  lua_setglobal(L, "lantern_usage");
  if (luaL_dofile(L, argc > 1 ? argv[1] : "mem18.lua") != LUA_OK) {
    fprintf(stderr, "%s\n", lua_tostring(L, -1));
    return 1;
  }
  lua_close(L);
  return 0;
}
```

```lua
-- mem18.lua: run by host18. Three scripts; one of them keeps every string it builds.
package.path = "./?.lua;" .. package.path
local Runtime = require("lantern.runtime2")
local files = {
  ["scripts/mover.lua"] = "return { start = function(self) self.x = 0\n" ..
    "  while true do self.x = self.x + 1; wait(0) end end }",
  ["scripts/cache.lua"] = "return { start = function(self) self.t = {}\n" ..   -- about 200 KB
    "  while true do if #self.t < 4 then self.t[#self.t + 1] = ('c'):rep(50000) end; wait(0) end end }",
  ["scripts/hog.lua"] = "return { start = function(self) self.junk = {}\n" ..   -- no limit
    "  while true do self.junk[#self.junk + 1] = ('x'):rep(100000); wait(0) end end }",
}
local rt                                         -- declared first: log refers to it
rt = Runtime.new({
  read_file = function(path) return files[path] end,
  set_owner = lantern_set_owner,
  log = function(msg) print(("%2d  %s"):format(rt and rt.frame or 0, msg)) end,
})
rt:spawn("mover"); rt:spawn("cache"); rt:spawn("hog")
for _ = 1, 8 do rt:update(1 / 60) end
rt.scripts.hog.entities = {}                     -- forget the hog's entity, then collect
collectgarbage(); collectgarbage()
local use = lantern_usage()
print(("%-8s %8s %8s"):format("owner", "now KB", "peak KB"))
for _, name in ipairs({ "(host)", "mover", "cache", "hog" }) do
  print(("%-8s %8d %8d"):format(name, use[name][1], use[name][2]))
end
```

```text
$ gcc -O2 -Wall -o host18 host18.c -I/usr/include/lua5.4 -llua5.4 && ./host18
 4  script hog disabled: memory budget exceeded
owner      now KB  peak KB
(host)         78       84
mover           0        1
cache         196      245
hog             0      489
```

The hog builds a 100 KB string every frame and keeps them all, so it passes 512 KB on its fifth allocation and is disabled; once its entity is dropped and the collector runs, everything it allocated is freed and its charge falls back to zero. The cache stops at four strings and stays well under its limit. Two cautions. Everything allocated while a script runs is charged to it, including the runtime's own work on its behalf, such as the heap entry for its `wait`; that is fair, but the limit must leave room for it. And a failed allocation can surface in the runtime's code rather than the script's, for example while it records a profile sample; the runtime treats any "not enough memory" from a script's resume the same way.

4. `save` writes every entity as one `E{...}` constructor, using an encoder generated for each distinct set of field names, as in Section 12.4: straight-line code with the field names compiled in, cached by the sorted list of names. Numbers are written with `%.17g`, which round-trips every double exactly; infinities and NaN are refused, since `%.17g` would write `inf`, which does not read back. Booleans are written with `tostring`, because LuaJIT's `%q` would turn `true` into the string `"true"`, a difference the LuaJIT test run found. Only string keys with number, string or boolean values are saved; a production version would save nested tables too, with the generator recursing. `load` runs the file with nothing but `E` in its environment, so a save file cannot run code, stops every task, and spawns each record again with its script:

```lua
-- peek.lua: Exercise 18.4. What a save file looks like.
package.path = "./?.lua;" .. package.path
local Runtime = require("lantern.runtime2")
local files = { ["scripts/g.lua"] = "return { start = function(self) wait(1) end }" }
local rt = Runtime.new({ read_file = function(p) return files[p] end, log = function() end })
rt:spawn("g", { name = 'Ann "the" Guard', speed = 0.1 + 0.2, alert = true, n = 4 })
io.write(rt:save())
```

Output:

```text
E{script="g", ["alert"]=true, ["n"]=4, ["name"]="Ann \"the\" Guard", ["speed"]=0.30000000000000004}
```

The test in the spec above saves after three frames, runs five more, loads, and checks that the names, the float and the boolean come back exactly and that the restored tasks run again.

5. The port needs four changes. `table.pack`, `table.unpack` and a text-only `load` come from Chapter 17's compatibility module; `coroutine.close` is called only where it exists; script chunks are compiled with `jit.off(chunk, true)`, so that their code stays in the interpreter, where count hooks fire; and the meter becomes one hook shared by all tasks, which looks up the running coroutine's script itself. The last change is the important one. On 5.4 a hook belongs to a coroutine, so the chapter installed a hook per script; LuaJIT has a single, global hook, so the chapter's version would charge every script to whichever was started last. The shared hook also ignores code running outside any task, which matters on LuaJIT, where it fires in the host's code too.

```text
$ busted --lua=luajit && busted --lua=lua5.4 && luacheck -q --no-color --std luajit lantern/runtime2.lua && luacheck -q --no-color --std lua54 lantern/runtime2.lua
++++++
6 successes / 0 failures / 0 errors / 0 pending : 0.006854 seconds
++++++
6 successes / 0 failures / 0 errors / 0 pending : 0.014242 seconds
Total: 0 warnings / 0 errors in 1 file
Total: 0 warnings / 0 errors in 1 file
```

Chapter 18's session runs on all three implementations with `main2.lua`, which is `main.lua` with `require("lantern.runtime2")`:

```text
$ luajit main2.lua
  0  [door] door is open
  9  profiling the next 20 frames
 29  profile: 1200 samples
 29    100%  scripts/bat.lua:2
 30  [guard] patrol round 3
 34  [rules] Something stirs in the dark.
 34  [door] door slams shut
 49  script bat disabled: instruction budget exceeded
 59  reload of guard rejected: scripts/guard.lua:8: '<eof>' expected near 'end'
 59  reloaded guard
 69  [guard] (v2) round 6
 98  frame 98: 1 tasks; scripts: bat(1, disabled) door(1) guard(1)
 99  [guard] (v2) round 9
```

Lua 5.4 and 5.5 print identical output, and LuaJIT differs from them in three small details. Its sample count is slightly different (1,200 against 1,249), since the two interpreters execute different numbers of instructions for the same code. The profile on 5.4 and 5.5 also lists two lines of the runtime itself with almost no samples (`wait`, called from the script, runs inside the script's coroutine and is charged to it, which is correct). And LuaJIT's parser quotes `'<eof>'` in its error message. Turning compilation off for scripts costs them LuaJIT's speed, so the trade is explicit: run untrusted scripts metered in the interpreter, and let the trusted engine code around them be compiled.

## Glossary

Terms are defined as this book uses them. The chapter or section where a term is explained in full is given in brackets.

- **Allocation sinking.** A LuaJIT optimization that removes the allocation of a table or `cdata` object that never escapes a compiled trace, keeping its fields in registers instead (7.6, 17.5).
- **Allocator (`lua_Alloc`).** The single C function through which a Lua state gets, resizes and frees all of its memory. A host can replace it to count, limit or tag memory (10.6, 11.7).
- **Array part.** The section of a table that stores values for integer keys 1 to *n* in a plain vector, without storing the keys (2.1, 2.3).
- **Binary chunk.** Precompiled bytecode produced by `string.dump` or `luac`. Loading one bypasses the compiler's checks, which is why sandboxes load text only (4.8, 11.3).
- **Border.** An index *n* in a table such that `t[n]` is not `nil` and `t[n+1]` is `nil` (or *n* is 0 and `t[1]` is `nil`). The length operator returns some border, which is unique only for a sequence (2.7).
- **Brent's variation.** The collision rule in Lua's hash part: when a new key's main position is taken by a key that is not in its own main position, the intruder is moved, so every key in its main position heads its own chain (2.2).
- **Budget (instruction or memory).** A per-script limit enforced by a count hook (instructions) or by the allocator (memory), after which the host stops or disables the script (10.6, 11.4, 18.2).
- **C boundary.** A point where a call passes from Lua into C or back. Errors unwind across it with `longjmp` (or C++ exceptions), and a coroutine cannot yield across it unless the C function uses a continuation (9.2, 14.4).
- **`cdata`.** A value of a C type created through LuaJIT's FFI: a struct, array, pointer or 64-bit integer (8.2).
- **Closure.** A function value: a prototype plus the upvalues it captured (3.1).
- **Continuation (`lua_KFunction`).** The C function that `lua_callk`, `lua_pcallk` or `lua_yieldk` resumes after a yield, so that C code can take part in coroutines (9.7, 14.6).
- **Count hook.** A debug hook that runs every *n* VM instructions, used for instruction budgets and sampling profilers. Code compiled by LuaJIT does not run count hooks (6.3, 11.6).
- **DSL (domain-specific language).** A small language for one job, here usually written as Lua code with a custom environment, so that Lua's parser does the work (13).
- **`_ENV`.** The upvalue through which a chunk reaches its global variables. Every free name `x` means `_ENV.x`, so changing `_ENV` changes what "global" means (3.4, 11.2).
- **Ephemeron table.** A table with weak keys and strong values, in which a value does not keep its own key alive: the entry goes once the key can be reached only through values in the table (5.5).
- **External string.** A Lua 5.5 string whose bytes stay in memory owned by the host, created with `lua_pushexternalstring` (9.8).
- **FFI (foreign function interface).** LuaJIT's `ffi` library, which declares C types and functions in C syntax and calls them directly from Lua (8).
- **Finalizer.** A `__gc` metamethod, run by the collector before an object's memory is reclaimed. An object is marked for finalization only if its metatable has `__gc` when `setmetatable` is called (5.6).
- **Generational mode.** A collector mode that collects young objects often (minor collections) and the whole heap rarely (major collections). Standalone Lua 5.4 and 5.5 start in it (5.4).
- **Guard.** A check inside a compiled LuaJIT trace that the assumptions the trace was recorded under still hold. A failing guard exits the trace (7.2).
- **Hash part.** The section of a table that stores all keys not in the array part, in a power-of-two array of nodes with chaining (2.2).
- **Hot reload.** Loading a new version of a script while the program runs, keeping state that lives outside the module (10.5, 18.2).
- **Incremental mode.** A collector mode that interleaves marking and sweeping with the program in small steps, paced by the pause and step multiplier (5.2, 5.3).
- **Interning.** Keeping one copy of each short string, so that equal short strings are the same object and compare by pointer (1.5).
- **Light userdata.** A bare C pointer stored in a Lua value, with no metatable of its own and no memory managed by Lua (1.7).
- **Main position.** The node of the hash part where a key's hash says it belongs (2.2).
- **Message handler.** The function given to `xpcall` or `lua_pcall` that runs at the point of the error, before the stack unwinds, and can therefore add a traceback (9.6, 15.2).
- **Metamethod.** A function stored under a key such as `__index` or `__add` in a metatable, which Lua calls for that operation (2.10, 12).
- **Metatype.** A LuaJIT FFI struct type with a metatable attached by `ffi.metatype`, which gives `cdata` objects methods and operators (8.3).
- **NYI (not yet implemented).** A bytecode or library function that LuaJIT's trace compiler cannot compile, which aborts the trace and leaves the code in the interpreter (7.5).
- **Pause.** The collector parameter that decides when a new incremental cycle starts: when the heap reaches this percentage of the memory that survived the last collection, so 200 means twice the live data. The default is 200 in 5.4 and LuaJIT and 250 in 5.5 (5.3, 17.5).
- **Prototype.** The compiled form of a function: its bytecode, constants and nested prototypes, shared by every closure made from it (3.1).
- **Proxy.** An empty table whose metamethods forward or intercept every access to another table, used for read-only views, change tracking and validation (12.3).
- **Register.** A slot in a function's stack frame. Lua's VM is a register machine: instructions name their operands by register number (4.1).
- **Registry.** A table that only C code can reach, where the C API keeps references to Lua values (9.5).
- **Rehash.** The operation that recomputes the sizes of a table's array and hash parts when the hash part is full (2.4).
- **Rockspec.** The file that tells LuaRocks how to build and install a package (16.5).
- **Sandbox.** A restricted environment, with resource limits, in which untrusted code runs without being able to reach anything the host did not give it (11).
- **Sequence.** A table whose positive integer keys are exactly 1 to *n*. Only for a sequence is the length operator well defined (2.7).
- **Side trace.** A LuaJIT trace that starts at a frequently failing guard of another trace and continues from there (7.2).
- **Step multiplier.** The collector parameter that sets how much collection work is done for each unit of memory allocated (5.3).
- **Tagged value.** Lua's representation of a value as a payload and a type tag, so that any value fits in one fixed-size slot (1.2).
- **Tail call.** A call in the form `return f(args)`, which reuses the caller's stack frame, so that tail recursion runs in constant stack space (3.7).
- **To-be-closed variable.** A local declared with `<close>`, whose value's `__close` metamethod runs when the variable goes out of scope, however the block exits (15.4).
- **Token (wait token).** A number recorded with each wait in this book's schedulers, so that a stale wake-up (from a cancelled or already woken wait) can be recognized and skipped (14, Appendix A).
- **Trace.** A straight-line path through the program, recorded by LuaJIT as it runs a hot loop or function and compiled to machine code (7.2).
- **Tri-colour invariant.** The rule of incremental marking that no black (fully marked) object points to a white (unvisited) object; write barriers maintain it while the program runs (5.2).
- **Upvalue.** A local variable of an enclosing function captured by a closure. It is open while that variable is still on the stack, and closed (copied into the upvalue) when the variable goes out of scope (3.2).
- **Userdata (full).** A block of memory allocated and collected by Lua, with an optional metatable and user values, used to give C data a Lua identity (1.7, 9.4).
- **Vararg.** The `...` expression. It expands to all its values only as the last item of a list; anywhere else it is cut to one value (3.6).
- **Warning.** A message sent with `warn`, or by Lua itself when a finalizer fails, to the warning function, which hosts can replace (15.6).
- **Weak table.** A table whose `__mode` makes its keys, values or both not count as references for the collector (5.5).
- **Write barrier.** The code that runs when a black object is made to point to a white one, restoring the tri-colour invariant (5.2).
- **Yield across a C call.** An attempt to yield from inside a C function that called back into Lua without a continuation, which fails with "attempt to yield across a C-call boundary" (14.4).

## References

These are the primary sources behind this book. Each link was checked on 23 December 2026. Release dates and version facts in the text come from the Lua.org pages listed first; behaviour claims were checked by running the code, as the Preface describes.

### Lua itself

- Roberto Ierusalimschy, Luiz Henrique de Figueiredo and Waldemar Celes, *Lua 5.5 Reference Manual*. The official definition of the language and the C API. https://www.lua.org/manual/5.5/
- *Lua 5.4 Reference Manual*, for the differences this book marks. https://www.lua.org/manual/5.4/
- Lua.org, "Version history": release dates and the main changes in each version, including 5.5.0 (22 December 2025). https://www.lua.org/versions.html
- Lua.org, "News": bug-fix releases, including Lua 5.5.1 (3 August 2026) and Lua 5.4's last release (25 August 2026). https://www.lua.org/news.html
- Lua.org, "Bugs": known bugs in each release, with examples and fixes. Worth reading before you blame your own code for a crash in a C module. https://www.lua.org/bugs.html
- Lua source repository on GitHub, mirrored irregularly from the authors' own repository; the headers quoted in Chapters 2, 4, 5 and 9 are from the 5.5.1 source. https://github.com/lua/lua
- Roberto Ierusalimschy, Luiz Henrique de Figueiredo and Waldemar Celes, "The Implementation of Lua 5.0", *Journal of Universal Computer Science* 11(7), 2005. The register machine, the array part of tables, closures and coroutines; much of it still describes Lua 5.5. https://www.lua.org/doc/jucs05.pdf
- Roberto Ierusalimschy, *Programming in Lua*, 4th edition, Lua.org, 2016. The standard introduction, written for Lua 5.3.

### LuaJIT

- The LuaJIT project: documentation for the compiler, its command-line options (`-jv`, `-jdump`, `-jp`) and its extensions. https://luajit.org/
- "Extensions": what LuaJIT adds to Lua 5.1, including the parts of 5.2 it supports. https://luajit.org/extensions.html
- "FFI Library" and its API reference, the basis of Chapter 8. https://luajit.org/ext_ffi.html and https://luajit.org/ext_ffi_api.html
- LuaJIT source repository. https://github.com/LuaJIT/LuaJIT

### Tools and libraries used in this book

- luacheck, the static analyzer of Chapter 16. Its documentation states support for the syntax of Lua 5.1 to 5.4 and LuaJIT, so check 5.5-only syntax with the 5.5 compiler itself, as Exercise 17.4 does. https://github.com/lunarmodules/luacheck
- busted, the test framework of Chapters 16 to 18. https://lunarmodules.github.io/busted/ (source: https://github.com/lunarmodules/busted)
- LuaRocks, the package manager, and its rockspec format. https://luarocks.org/ and https://github.com/luarocks/luarocks/wiki/Rockspec-format
- compat53, a compatibility module that provides Lua 5.3 functions on 5.1 and 5.2, a more complete alternative to Chapter 17's small module. https://luarocks.org/modules/lunarmodules/compat53
- LPeg, Roberto Ierusalimschy's parsing library, the next step after Chapter 13's hand-written parsers. https://www.inf.puc-rio.br/~roberto/lpeg/ ; background in Roberto Ierusalimschy, "A Text Pattern-Matching Tool based on Parsing Expression Grammars", *Software: Practice and Experience* 39(3), 2009, https://www.inf.puc-rio.br/~roberto/docs/peg.pdf
- Lua Language Server (LuaLS), which adds type annotations, completion and diagnostics to editors, and complements luacheck in a large codebase. https://luals.github.io/
- lupa, the Python binding whose bundled Lua 5.5 runtime ran this book's 5.5 examples. https://github.com/scoder/lupa

### Companion books in this library

- *The Lua Handbook*, the first book, which this one continues.
- *How Computers Work: A Practical Guide Through C*, for the C used in Chapters 8 to 11.
- *Data Structures and Algorithms: A Practical Guide in Python*, for the heaps, hash tables and graphs that appear throughout.
