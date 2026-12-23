# Chapter 7: LuaJIT and the Tracing Compiler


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

## 7.1 What LuaJIT is, and is not

LuaJIT implements **Lua 5.1** plus a selection of later features: `goto`, the `\x`, `\u{...}` and `\z` string escapes, hexadecimal float literals, `table.pack` and `table.unpack` in some builds, and the `bit` library for bitwise operations. It does not implement Lua 5.3's integer subtype or its operators (`//`, `&`, `|`, `~`, `<<`, `>>`), Lua 5.4's `<const>` and `<close>`, or anything newer. Numbers are 64-bit floats, as the last two lines of the listing above show: `2^53 + 1` cannot be represented, and `math.type` does not exist.

LuaJIT 2.1 has no numbered releases. The project moved to a rolling model in 2023, in which the version number's last component is the timestamp of the latest commit. Distribution packages such as the one used here simply track a commit. In exchange for this unusual release model you get an implementation that has been stable, and largely compatible, for over a decade. Chapter 17 covers writing code that runs on both LuaJIT and Lua 5.5.

## 7.2 How a tracing JIT works

A **method JIT** (such as the JVM's) compiles whole functions. A **tracing JIT** compiles the paths that execution actually takes. LuaJIT works like this:

1. **Interpret and count.** The interpreter runs bytecode and keeps hit counters for loops and function entries. When a counter reaches a threshold (56 iterations for loops by default), the location is **hot**.
2. **Record.** The JIT records one trip through the hot loop, instruction by instruction, following whichever branches and calls actually happen, across function boundaries. The recording is a **trace**: a straight line of operations, with no branches, specialised to the types and values seen.
3. **Guard.** Every assumption made during recording (this value is a number, this table has no metatable, this branch went left) becomes a **guard** in the trace. If a guard fails at run time, the trace takes a **side exit** back to the interpreter, which restores the interpreter's state from a **snapshot**.
4. **Optimise.** The trace is in SSA form, a representation where every value is assigned exactly once, which makes classic optimisations simple: constant folding, common-subexpression elimination, dead-code elimination, load forwarding, loop-invariant code motion (by peeling one iteration off the loop), array bounds-check elimination, and **allocation sinking**, which removes temporary tables and other objects that never escape the trace.
5. **Generate machine code** and patch the loop to jump into it.
6. **Grow side traces.** If one side exit becomes hot (10 exits by default), the JIT records a new trace starting at that exit and links it in. Hot paths through branches and polymorphic code accumulate a tree of traces.

The key consequence is that **LuaJIT compiles what your program does, not what it could do.** A loop that always sees numbers compiles to arithmetic on machine registers. The same loop fed a mix of numbers and strings needs guards and side traces for each case, and runs slower.

## 7.3 How much faster?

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

## 7.4 Watching the compiler: `-jv` and `-jdump`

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

## 7.5 What the JIT cannot compile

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

## 7.6 Writing code the JIT likes

The rules follow from how tracing works:

1. **Keep hot loops free of NYI operations.** Check with `-jv`; any `NYI` or repeated abort in a hot path is your first target.
2. **Keep types stable.** A variable that is sometimes a number and sometimes nil, or a table field that holds different types for different objects, adds guards and side traces. Initialise fields with values of their final type (`hp = 0`, not `hp = nil`).
3. **Keep table shapes stable.** Objects created by the same constructor, with the same fields in the same order, give the JIT the same hash layout to specialise on.
4. **Prefer simple control flow in inner loops.** Every unpredictable branch is a potential side exit. A branch that goes both ways often produces two traces, which is fine; a branch with ten outcomes produces ten.
5. **Avoid megamorphic calls in hot loops.** A loop that calls a different function on every iteration (say, a list of event handlers of a hundred kinds) gives the recorder a different callee each time, so traces exit and new traces form constantly. Group objects by type and loop over each group.
6. **Use the FFI for bulk numeric data** (Chapter 8): FFI arrays of doubles are compiled to raw memory accesses with no type guards at all.
7. **Do not micro-optimise for the interpreter.** Caching `math.sqrt` in a local, for example, makes no difference to compiled code, because the JIT resolves the function once and specialises on it.

## 7.7 The built-in profiler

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

## 7.8 Controlling the JIT

The `jit` module controls compilation at run time:

- `jit.off(f, true)` disables compilation for a function and the functions it defines; `jit.on` re-enables it. Use `jit.off()` with no arguments while debugging a suspected JIT problem.
- `jit.flush()` discards all compiled traces, for example after reloading code.
- `jit.opt.start(...)` sets optimisation parameters, such as `"hotloop=20"` to compile loops sooner or `"maxtrace=2000"` to allow more traces in very large programs. The defaults suit most code.

On platforms that forbid writing executable memory (iOS, some consoles), LuaJIT runs with the JIT disabled. You still get the fast interpreter, and the FFI still works, but compiled-code speed-ups are unavailable.

## 7.9 Common mistakes

- **Assuming everything gets compiled.** Run `-jv` on your hot paths.
- **Creating closures in hot loops.** `FNEW` is not compiled, and it takes the whole loop down with it.
- **Treating numbers as integers.** LuaJIT numbers are doubles. Integers above 2^53 lose precision; use FFI 64-bit types (`1LL`) when you need exact large integers.
- **Using 5.3+ syntax.** `//`, `&` and `<const>` are syntax errors in LuaJIT. Use `math.floor`, the `bit` library and plain locals.
- **Benchmarking a cold JIT.** The first iterations run in the interpreter while counters warm up; time a steady state.
- **Polymorphic hot loops.** Mixing types or callees in one loop multiplies side traces.

## 7.10 Summary

LuaJIT is a Lua 5.1 implementation with an assembly interpreter and a tracing JIT. It records hot loops as straight-line traces specialised to the types and paths observed, guards every assumption, optimises in SSA form (including hoisting invariant loads and bounds checks out of loops and sinking allocations), and links side traces for paths that become hot later. Operations it cannot compile (closure creation, coroutine switches, some library calls) force the surrounding loop back into the interpreter, so `-jv` is the first tool to reach for. Stable types, stable shapes, simple control flow and no NYI operations in hot loops are the recipe for compiled speed, and `-jp` profiles real time including compiled code.

## Exercises

1. Run `-jv` on the Chapter 6 `tuning.lua` program, after replacing `//` with `math.floor` so that LuaJIT can parse it. Which loops compile? Which version benefits most from the JIT, and why?
2. Write a loop over an array of objects that calls `obj:update()`, where the objects belong to 2, 10 and 50 different classes in random order. Measure the time per call under LuaJIT for each case, then sort the array by class and measure again.
3. Find a loop in your own code (or in the Handbook's Skirmish project) that `-jv` reports as aborted, fix the cause, and measure the speed-up.
4. Use `-jdump=is` on a loop that reads `obj.x` and `obj.y` from a table of objects. Identify the guards that check the table's shape. What happens to the trace if one object in the array has a metatable?
5. Use `jit.opt.start("hotloop=1")` and `jit.opt.start("hotloop=500")` on the Mandelbrot kernel. Does the threshold change total run time? Explain why or why not.
