# Chapter 1: The Value Model Under the Hood


Every Lua value, whether a number, a string, a table or a function, travels through the interpreter in the same 16-byte box. Knowing what is in that box explains why integer and float keys collide, why string comparison is usually one pointer comparison, why a table costs more than you think, and why the C API looks the way it does. This chapter opens the box.

## 1.1 Why internals matter to a working programmer

You can write good Lua without reading its source. You cannot write fast Lua, safe embeddings or correct C bindings without a model of what the source does. Three situations come up again and again:

1. **A performance question.** "Is a table of 10,000 small records too big?" "Why did this loop allocate?" You answer these with a cost model: how big each object is, what each operation allocates, what the garbage collector has to trace.
2. **A C boundary.** Every C API call manipulates the same values the VM does. When a C function returns a string that later vanishes, or a userdata is collected while C still holds a pointer, the cause is in the value model.
3. **A surprising result.** `t[1]` and `t[1.0]` are the same slot. `#t` gives an answer you did not expect. A string compares equal to another built a different way. Each of these is the value model showing through.

The source of Lua 5.5 is about 30,000 lines of portable C. This book quotes it sparingly and explains the ideas, so you do not need it open. If you want to read along, the files that matter for this chapter are `lobject.h` (value representation), `lstring.c` (strings) and `ltable.c` (tables, next chapter).

## 1.2 The tagged value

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

## 1.3 Numbers: two variants, one type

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

## 1.4 What lives inside the box, and what lives outside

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

## 1.5 Strings: short, long and interned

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

### External strings (5.5 only)

Lua 5.5 adds **external strings**: a C program can hand Lua a string whose bytes live in memory Lua does not manage, with `lua_pushexternalstring`, and supply a function that frees the memory when the string is collected. Lua uses this itself when it loads precompiled binary chunks: string constants can point straight into the loaded buffer instead of being copied. To Lua code an external string is an ordinary long string. Chapter 9 shows the API.

## 1.6 Identity, equality and hashing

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

## 1.7 Light userdata, full userdata and the boundary with C

Two value kinds exist mainly for C:

- **Light userdata** is a bare C pointer in the `TValue`. It has no metatable of its own (all light userdata share one), no memory managed by Lua, and no way to know when Lua stops using it. It is perfect as a unique key (for example, the address of a static C variable used as a registry key) and dangerous as a handle to memory, because nothing tells C when Lua is done.
- **Full userdata** is a block of memory Lua allocates and collects, with a metatable, optional user values (Lua values attached to it) and an optional `__gc` finalizer. This is how C types such as file handles appear in Lua.

Chapter 9 builds both carefully. For now, note that the choice is a question of ownership. If C owns the memory, Lua must never outlive it; if Lua owns it, C must never keep a pointer past the userdata's collection.

## 1.8 A cost model you can carry in your head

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

## 1.9 Common mistakes

- **Using `/` for indices.** `t[#t/2]` works when the result is integral but pays a conversion each time, and silently produces a hash key such as `2.5` when it is not. Use `//`.
- **Assuming `tostring(t)` is a stable identifier across runs.** It is the address, which changes from run to run and can be reused after the object is collected. Use your own counters for persistent IDs.
- **Building string keys to emulate structs.** `data["x" .. i]` interns a new string per key; `data.x[i]` with a nested array does not.
- **Holding a C pointer to Lua memory past the value's lifetime.** A pointer from `lua_tostring` is valid only while the string is reachable from Lua. Chapter 9 shows how to keep it alive.
- **Treating `collectgarbage("count")` as exact.** It counts bytes requested from the allocator, not what the operating system reports, and it includes garbage not yet collected. Collect before measuring, and measure many objects, not one.

## 1.10 Summary

A Lua value is a 16-byte tagged box. Numbers, booleans, nil and light pointers live inside it; everything else is a pointer to a heap object with a common header. Numbers come in integer and float variants that compare equal and normalise as table keys. Strings come in interned short and uninterned long variants split at 40 bytes. Identity, equality and hashing all follow from these representations, and so does a cost model you can use to predict the memory and speed of your code before you measure it.

## Exercises

1. Write a function `variant(v)` that returns a string naming the internal variant of any value: `"integer"`, `"float"`, `"Lua function"`, `"C function"`, `"table"` and so on. Use only the standard library.
2. Predict, then check, the number of entries in `t` after `t = {}; t[1] = 1; t[1.0] = 2; t["1"] = 3; t[2^0] = 4`. Explain each step.
3. Measure the cost of a table holding `{x = 1.5, y = 2.5}` against an array `{1.5, 2.5}` in both Lua 5.5 and 5.4, using the `cost` function from Section 1.4. Which layout would you use for a million 2D points, and why?
4. Write a loop that creates one million strings of the form `"id" .. i` and measure how long it takes, then the same loop with strings 50 bytes long. Explain the difference using Section 1.5.
5. Show, with `%p`, that a string literal and the same string produced by `string.format` are the same object when short, and different objects when long.
