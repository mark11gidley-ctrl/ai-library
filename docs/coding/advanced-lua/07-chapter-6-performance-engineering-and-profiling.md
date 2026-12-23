# Chapter 6: Performance Engineering and Profiling


Part 1 gave you a cost model. This chapter gives you a method: measure honestly, find where the time and memory actually go, change one thing, and measure again. You will build three tools from the debug library (a benchmark harness, a sampling profiler and an allocation profiler) and use them on a small program to get a 40-fold speed-up, most of it from one decision that no micro-optimisation could have made.

## 6.1 The method

Performance work goes wrong in predictable ways: optimising code that does not matter, trusting a benchmark that measured something else, and making several changes at once so that nobody knows which one helped. A disciplined loop avoids all three:

1. **Define the goal.** "The tick must take under 2 ms with 600 entities," not "make it faster".
2. **Measure the whole program** under a realistic load, and keep the number.
3. **Profile** to find where the time or memory goes.
4. **Form one hypothesis** about the hotspot and make one change.
5. **Check correctness**, then **measure again**. Keep the change only if it helped.
6. Stop when you reach the goal.

The rest of this chapter builds the tools for steps 2, 3 and 5.

## 6.2 Measuring honestly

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

## 6.3 A sampling profiler in thirty lines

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

## 6.4 Where does the memory go?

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

## 6.5 Acting on the profile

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

## 6.6 A catalogue of techniques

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

## 6.7 When Lua is not enough

If the algorithm is right, the allocation is gone and the profile still shows a hotspot in tight numeric code, you have three options:

1. **LuaJIT**, which can make such code 10 to 100 times faster without changing it (Chapter 7), and whose FFI lets you use C data structures directly from Lua (Chapter 8).
2. **A C function** for the hotspot, called from Lua with as few crossings as possible (Chapter 9).
3. **Moving the work into the host**, if the host already has a faster way to do it, such as a physics engine's spatial queries.

Profile again after each. Crossing into C has a cost per call, and a hotspot moved into C can become a boundary-crossing hotspot instead.

## 6.8 Lantern: the profiling toolkit

The three modules in this chapter become `lantern.bench`, `lantern.profile` and `lantern.memprof` in the Lantern runtime. Chapter 18 wires the profilers to a console command, so a designer can type `profile 300` in a running game to sample the next 300 frames, and adds per-script attribution by including each entity script's chunk name in the report.

## 6.9 Common mistakes

- **Optimising before profiling.** The hotspot is rarely where you expect; here the obvious suspect (`describe`, with its string formatting) cost almost nothing in time.
- **Benchmarking without checking results.** A faster wrong answer is not an optimisation.
- **Trusting one run.** Report the median and the best of several, and expect noise of several percent.
- **Benchmarks that measure the setup.** Build inputs outside the timed region, and start each round with a collection.
- **Profilers that measure themselves.** Exclude the tool's own allocations and time.
- **Forgetting the C side.** Instruction-count profilers cannot see time spent in C functions.

## 6.10 Summary

Performance work is a loop: set a goal, measure, profile, change one thing, check correctness, measure again. `os.clock` measures CPU time; a harness should calibrate iterations, repeat, reset the heap and report the median and best. The count hook gives a sampling profiler of VM instructions; call and return hooks give exact attribution, including C functions, which this chapter used to profile allocation. In the case study, a local optimisation doubled the speed and an algorithmic change multiplied it by about forty. Look for work that need not happen before making work cheaper.

## Exercises

1. Extend `bench.compare` to check that every candidate returns the same value as the first, and to report an error if not.
2. Add a "by caller" view to the sampling profiler: for each sample, record the calling function as well as the current one (level 3 as well as level 2), and report the top caller-callee pairs.
3. Write an instrumenting time profiler with call and return hooks that reports **inclusive** time per function (time from call to return, including callees). Measure its overhead on `app.tick` compared with the sampling profiler.
4. Profile `strings.lua` from Section 6.2 with `memprof`. Which candidate allocates the most, and does the allocation ranking match the time ranking?
5. The grid in `tick_v2` is rebuilt every tick. Change the program so entities move a little each tick, then compare rebuilding the grid each tick with updating only the entities whose cell changed. Measure both with 600 and with 6,000 entities.
