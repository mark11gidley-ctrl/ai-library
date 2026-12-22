# Chapter 13: Performance and Garbage Collection


Lua is fast for an interpreted language, and most Lua code is fast enough without any tuning. When it is not, the cause is nearly always one of a handful of patterns: work in a hot loop that could be hoisted out, too many temporary tables or strings, or a garbage collector working harder than it needs to. This chapter shows how to measure, what to change, and how Lua's memory management works.

## 13.1 Measure first

Never optimise without measuring. `os.clock()` returns processor time and is precise enough for micro-benchmarks:

```lua
local function bench(label, f, n)
  n = n or 1
  local start = os.clock()
  for _ = 1, n do f() end
  local elapsed = os.clock() - start
  return label, elapsed
end

local _, t1 = bench("concat in a loop", function()
  local s = ""
  for i = 1, 20000 do s = s .. "x" end
end)
local _, t2 = bench("table.concat", function()
  local parts = {}
  for i = 1, 20000 do parts[i] = "x" end
  local s = table.concat(parts)
end)
print(t2 < t1)
```

Output:

```text
true
```

The listing prints only the comparison because timings vary between machines and runs. On the machine used for this book, the table version was more than ten times faster. Run each benchmark several times, compare like with like, and remember that a micro-benchmark only tells you about the code it measures.

For whole programs, use a profiler. A simple sampling profiler can be built from `debug.sethook` with a count hook (Section 13.6); for LÖVE there are libraries such as jprof and AppleCake, and LuaJIT has a built-in profiler (`-jp`).

## 13.2 Locals, upvalues and globals

Local variables live in VM registers; globals live in a table. Each global access is a table lookup, and a field like `math.sin` is two lookups. In a hot loop, cache them:

```lua
local function slow(n)
  local s = 0
  for i = 1, n do s = s + math.sin(i) end
  return s
end

local function fast(n)
  local sin = math.sin            -- one lookup instead of n
  local s = 0
  for i = 1, n do s = s + sin(i) end
  return s
end
print(slow(1000) == fast(1000))
```

Output:

```text
true
```

The gain is real but modest, typically 10 to 30 percent in a tight loop. Do this in hot paths, not everywhere.

## 13.3 Seeing the bytecode

`luac -l` lists the virtual machine instructions a chunk compiles to. This listing is from `luac5.4 -l -p` on a three-line file; 5.5 produces very similar code:

```lua
-- not run: the source of the listing below
local a, b = 1, 2
local c = a + b * 2
print(c)
```

```text
main <b.lua:0,0> (11 instructions)
0+ params, 5 slots, 1 upvalue, 3 locals, 2 constants, 0 functions
	1	[1]	VARARGPREP	0
	2	[1]	LOADI    	0 1
	3	[1]	LOADI    	1 2
	4	[2]	MULK     	2 1 0	; 2
	5	[2]	MMBINK   	1 0 8 0	; __mul 2
	6	[2]	ADD      	2 0 2
	7	[2]	MMBIN    	0 2 6	; __add
	8	[3]	GETTABUP 	3 0 1	; _ENV "print"
	9	[3]	MOVE     	4 2
	10	[3]	CALL     	3 2 1	; 1 in 0 out
	11	[3]	RETURN   	3 1 1	; 0 out
```

Notice that the locals `a`, `b` and `c` are registers 0, 1 and 2, arithmetic works directly on registers, and the global `print` needs a `GETTABUP` lookup in `_ENV`. The `MMBIN` instructions are only executed if the arithmetic needs a metamethod.

## 13.4 Tables and allocation

Every `{}` allocates memory that the garbage collector must later reclaim. Most performance problems in Lua games come from creating many short-lived tables every frame, such as a new vector for every intermediate result.

- **Reuse tables** instead of creating new ones in hot loops. Clear an array by setting its elements to `nil`, or keep a count and overwrite.
- **Fill arrays in order** from index 1, so elements stay in the array part.
- **Use constructors with known contents**, `{x, y, z}`, which allocate the right size at once, instead of empty tables grown by assignment. In Lua 5.5, `table.create(nseq, nrec)` preallocates an empty table with room for `nseq` array elements and `nrec` other fields, which avoids repeated resizing when you know the final size.
- **Avoid closures in hot loops.** A `function` expression inside a loop creates a new closure on every iteration.
- **Prefer numeric fields for very hot data.** Some engines store positions in parallel arrays (`xs[i]`, `ys[i]`) instead of one table per entity, which removes almost all allocation.

An object pool reuses tables for objects that are created and destroyed often, such as bullets and particles:

```lua
local Pool = {}
Pool.__index = Pool

function Pool.new(make) return setmetatable({ free = {}, make = make, created = 0 }, Pool) end
function Pool:get()
  local obj = table.remove(self.free)
  if not obj then
    obj = self.make()
    self.created = self.created + 1
  end
  return obj
end
function Pool:put(obj) self.free[#self.free + 1] = obj end

local bullets = Pool.new(function() return { x = 0, y = 0, alive = false } end)
for frame = 1, 100 do
  local b = bullets:get()        -- fire one bullet per frame
  b.x, b.y, b.alive = 0, 0, true
  bullets:put(b)                 -- it hits something at once and returns
end
print("tables created:", bullets.created)
```

Output:

```text
tables created:	1
```

## 13.5 Strings

Strings are interned: equal short strings share one copy, so comparing strings is a pointer comparison and using them as table keys is fast. Creating new strings is not free, though:

- Build long strings with a table and `table.concat` (Chapter 6).
- Avoid `string.format` and `..` in per-frame code when the result does not change; cache it.
- `tostring(number)` allocates a string. In a game HUD, update text only when the number changes.

## 13.6 A sampling profiler in a dozen lines

`debug.sethook` with a count hook calls a function every N VM instructions. Recording `debug.getinfo(2, "Sl")` at each call gives a statistical profile of where time goes:

```lua
local samples = {}
local function hook()
  local info = debug.getinfo(2, "Sl")
  if info then
    local key = info.short_src .. ":" .. (info.currentline or 0)
    samples[key] = (samples[key] or 0) + 1
  end
end

local function busy()
  local s = 0
  for i = 1, 200000 do s = s + i % 7 end   -- the hot line
  return s
end

debug.sethook(hook, "", 100)
busy()
debug.sethook()

local best, best_n = nil, 0
for k, n in pairs(samples) do if n > best_n then best, best_n = k, n end end
print(best ~= nil, best_n > 10)
```

Output:

```text
true	true
```

Printing `best` would show the file name and the line number of the loop. The profiler slows the program while it runs, but the proportions it reports are what you need to find a hot spot.

## 13.7 How the garbage collector works

Lua frees memory automatically with a mark-and-sweep collector: it marks every object reachable from the roots (the registry, the main thread's stack, globals), then frees the rest. You never free memory yourself, but you control when objects become unreachable, and you can tune the collector.

Lua has two modes:

- **Incremental** mode interleaves small steps of collection with your program, so there are no long pauses. Its `pause` parameter controls how long it waits before starting a new cycle, and `stepmul` how much work each step does.
- **Generational** mode, available since 5.4, collects young objects often and old objects rarely, based on the observation that most objects die young. It suits programs that allocate many short-lived objects, such as games.

Lua 5.5 makes the major collections of generational mode incremental too, so even full collections no longer cause one long pause. It also replaces the old `"setpause"` and `"setstepmul"` options with a single `"param"` option.

`collectgarbage` controls it:

```lua
print(math.type(collectgarbage("count")))   -- memory in use, in kilobytes (a float)
local before = collectgarbage("count")
do
  local junk = {}
  for i = 1, 100000 do junk[i] = { i } end
end
collectgarbage("collect")                   -- a full collection now
print(collectgarbage("count") < before + 100)
collectgarbage("step")                      -- do one incremental step
print(collectgarbage("isrunning"))
```

Output:

```text
float
true
true
```

| Call | Effect |
| --- | --- |
| `collectgarbage("collect")` | Full collection now. |
| `collectgarbage("count")` | Kilobytes in use. |
| `collectgarbage("step", n)` | Perform a step; returns true if a cycle finished. |
| `collectgarbage("stop")` / `("restart")` | Pause and resume automatic collection. |
| `collectgarbage("incremental")` / `("generational")` | Switch mode; returns the previous mode. |
| `collectgarbage("param", name, value)` | 5.5: read or set `"pause"`, `"stepmul"`, `"stepsize"` and generational parameters. |
| `collectgarbage("setpause", v)` / `("setstepmul", v)` | 5.4 only: the older way to tune incremental mode. |

A common game technique is to stop automatic collection and call `collectgarbage("step")` with a small budget once per frame, or to run a full collection on loading screens where a pause does not matter.

## 13.8 Weak tables and finalizers

A **weak table** holds references that do not keep objects alive. Set the metatable field `__mode` to `"k"` (weak keys), `"v"` (weak values) or `"kv"`:

```lua
local cache = setmetatable({}, { __mode = "v" })   -- values may be collected
cache.big = { data = string.rep("x", 1000) }
collectgarbage("collect")
print(cache.big)                                   -- nothing else referred to it

local props = setmetatable({}, { __mode = "k" })    -- extra data attached to objects
local obj = {}
props[obj] = "selected"
print(props[obj])
obj = nil
collectgarbage("collect")
local n = 0
for _ in pairs(props) do n = n + 1 end
print(n)
```

Output:

```text
nil
selected
0
```

Weak-valued tables make memoisation caches that do not leak; weak-keyed tables attach data to objects you do not own without keeping them alive. Strings and numbers are values, not objects, so they are never removed from weak tables.

A **finalizer** is a `__gc` metamethod, called before an object is freed. It must be present in the metatable when `setmetatable` is called:

```lua
local log = {}
do
  local res = setmetatable({ name = "texture" }, {
    __gc = function(self) log[#log + 1] = "freed " .. self.name end,
  })
end
collectgarbage("collect")
print(log[1])
```

Output:

```text
freed texture
```

Finalizers run at an unpredictable time, so never rely on them for anything that must happen promptly, such as closing a file or saving data. Use `<close>` for that, and keep `__gc` as a safety net, mainly for userdata that wraps C resources.

## 13.9 LuaJIT

LuaJIT is a separate, very fast implementation of Lua 5.1 with a tracing just-in-time compiler. It is the Lua inside LÖVE and OpenResty, and in tight numeric code it can run many times faster than standard Lua. Points to know:

- Its language is Lua 5.1 plus a few extensions: no integer subtype, no `//` or bitwise operators (use the `bit` library), no `<const>`/`<close>`, and `setfenv` instead of `_ENV`.
- Its **FFI** library calls C functions and uses C structs directly from Lua, without writing a C binding, and C arrays of structs avoid table overhead entirely.
- Code the JIT cannot compile ("NYI" operations such as some string functions or `pairs` in older versions) falls back to the interpreter, which is still fast.

Write portable Lua where you can, and check which dialect your engine uses before using features from this book's later versions.

## 13.10 The garbage collector in a game loop

A game has a frame budget: at 60 frames per second each frame has about 16.7 milliseconds. A collector that does a lot of work in one frame causes a visible stutter. Three techniques keep collection smooth.

**Measure allocation per frame.** The amount of memory allocated each frame is the best single predictor of collector work. Measure it by stopping the collector briefly and comparing `collectgarbage("count")` before and after one frame's work:

```lua
local function allocated_kb(f)
  collectgarbage("collect")
  collectgarbage("stop")
  local before = collectgarbage("count")
  f()
  local used = collectgarbage("count") - before
  collectgarbage("restart")
  return used
end

local entities = {}
for i = 1, 1000 do entities[i] = { x = i, y = 0, vx = 1, vy = 2 } end

local function update_allocating()          -- builds a new position table per entity
  for _, e in ipairs(entities) do e.pos = { x = e.x + e.vx, y = e.y + e.vy } end
end
local function update_in_place()            -- reuses the entity's own fields
  for _, e in ipairs(entities) do e.x, e.y = e.x + e.vx, e.y + e.vy end
end

local a, b = allocated_kb(update_allocating), allocated_kb(update_in_place)
print(("allocating version: more than 10 KB per frame: %s"):format(tostring(a > 10)))
print(("in-place version: under 1 KB per frame: %s"):format(tostring(b < 1)))
```

Output:

```text
allocating version: more than 10 KB per frame: true
in-place version: under 1 KB per frame: true
```

On the interpreters used for this book, the allocating version used about 195 KB on the first frame for 1,000 entities (that frame also grows every entity table to hold the new `pos` field) and about 95 KB on each later frame, which at 60 frames per second is more than 5 MB of garbage every second. The in-place version used none.

**Step the collector in spare time.** If a frame finishes early, give the spare time to the collector with `collectgarbage("step", n)`, which does a step of roughly `n` kilobytes' worth of work and returns `true` when a cycle has just finished. Some engines keep the collector stopped during gameplay and step it explicitly each frame, so that collection happens only where they choose:

```lua
local frame_garbage = {}
collectgarbage("collect")
local base = collectgarbage("count")
collectgarbage("stop")
for frame = 1, 120 do
  for i = 1, 200 do frame_garbage[i] = { frame, i } end   -- simulate per-frame garbage
  collectgarbage("step", 64)                              -- budgeted collection work
end
collectgarbage("restart")
print("memory stayed bounded:", collectgarbage("count") - base < 2048)
```

Output:

```text
memory stayed bounded:	true
```

**Choose the mode deliberately.** Generational mode (`collectgarbage("generational")`) usually suits games, because most per-frame objects die young. Incremental mode (`collectgarbage("incremental")`) can be better when the program keeps large, long-lived structures that change slowly. Both calls return the previous mode, so you can switch and switch back. Measure frame times in both modes on your target hardware before deciding; the defaults differ between Lua versions and builds.

## 13.11 Optimisation cookbook

Once a profiler has shown where the time goes, these are the changes that most often help, roughly in order of how much they matter in game code:

| Technique | Why it helps | Typical place |
| --- | --- | --- |
| Avoid creating tables, closures and strings in hot loops | less allocation means less collection | update loops, collision checks |
| Cache globals and library functions in locals (`local floor = math.floor`) | a local is a register; a global is a table lookup | top of a module used in hot code |
| Hoist invariant work out of loops | do once what does not change per iteration | lengths, lookups, constants |
| Use arrays instead of dictionaries for dense data | array access is cheaper than hashing | grids, particles |
| Use numeric `for` over `ipairs` in the hottest loops | avoids a function call per element on the reference interpreter | inner loops over arrays |
| Use spatial structures instead of all-pairs checks | turns O(n²) into roughly O(n) | collision, nearest-enemy queries (Chapter 17) |
| Build strings with `table.concat` | linear rather than quadratic | logs, text output |
| Move truly hot code to C or LuaJIT FFI | native code is faster still | physics, pathfinding on huge maps |

A typical before and after, hoisting a global function and a length out of a loop, looks like this. Both versions compute the same result; the second does less work per iteration:

```lua
local data = {}
for i = 1, 1000 do data[i] = i * 0.5 end

local function slow_sum()
  local s = 0
  for i = 1, #data do s = s + math.floor(data[i]) end    -- global lookup of math every time
  return s
end

local floor = math.floor
local function fast_sum()
  local s, n = 0, #data
  for i = 1, n do s = s + floor(data[i]) end
  return s
end
print(slow_sum() == fast_sum(), fast_sum())
```

Output:

```text
true	250000
```

Do not apply every rule everywhere. Most code is not hot, and readable code is easier to make fast later than fast code is to make readable.

## 13.12 Summary

- Measure with `os.clock` and a profiler before changing anything.
- Cache globals and fields in locals in hot loops; avoid closures and table creation there.
- Reuse tables, use pools for frequently created objects, and build strings with `table.concat`.
- The collector is incremental or generational; 5.5 makes major generational collections incremental and adds `collectgarbage("param", ...)`.
- Weak tables give caches that do not leak; finalizers are a safety net, not a cleanup mechanism.

## Exercises

1. Benchmark `t[#t + 1] = v` against `table.insert(t, v)` for one million inserts, five runs each.
2. Write a `Vec2` pool and a version of `step_towards` that writes into an existing vector instead of creating a new one.
3. Extend the sampling profiler to report the top five lines with their percentage of samples.
4. Use a weak-valued cache to memoise an expensive function, and show with `collectgarbage("count")` that the cache does not grow without limit.
5. Measure the memory used by one million `{x, y}` tables versus two arrays of one million numbers each.
6. Write `frame_meter()` that returns an object with `begin()` and `finish()` methods. `finish` returns the kilobytes allocated since `begin`, and the object keeps the largest value seen. Use it to compare two versions of an update function over ten frames.
7. Rewrite `function neighbours(x, y) return { {x+1,y}, {x-1,y}, {x,y+1}, {x,y-1} } end` so that it fills a table passed in by the caller instead of allocating, and show with `frame_meter` that calling it 1,000 times now allocates almost nothing.
