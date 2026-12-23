# Chapter 5: The Garbage Collector


Lua frees memory for you with a tracing garbage collector that never moves objects and never stops the world for longer than it must. This chapter explains how it decides what is garbage, how it spreads its work across your program's run, the two modes it offers and how 5.5 changed them, and the tools it gives you: weak tables, finalizers, manual stepping and tuning. It ends with a technique for finding leaks, because in a garbage-collected language a leak is always something still reachable that you thought was gone.

## 5.1 What the collector does

Lua's collector is a **mark-and-sweep** collector. A collection cycle has two jobs:

1. **Mark** every object reachable from the **roots**: the main thread's stack, the registry (which holds the global table, loaded modules and anything C code stored there), and the metatables of the basic types. Reachability follows every reference: table keys and values, closure upvalues, userdata metatables and user values, coroutine stacks.
2. **Sweep** every object the collector knows about, freeing those that were not marked.

Every collectable object is on a linked list through the `next` field of its common header (Chapter 1), which is how the sweeper finds them all. Objects are never moved or compacted, so a pointer into a Lua object, held by C, stays valid for exactly as long as the object stays reachable.

Doing all of a cycle in one go would pause the program for time proportional to the heap. Lua instead interleaves the work with the program, in small steps paid for by allocation.

## 5.2 Incremental marking and the tri-colour invariant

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

## 5.3 Pacing: who pays for collection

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

## 5.4 Generational mode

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

## 5.5 Weak tables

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

### Ephemerons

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

## 5.6 Finalizers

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

## 5.7 The collector in a real-time loop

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

## 5.8 Finding leaks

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

## 5.9 Common mistakes

- **Adding `__gc` to a metatable after `setmetatable`.** The object is never finalized. Put the field in first.
- **Relying on finalizers for timely cleanup.** Use `<close>` and keep `__gc` as a backstop.
- **Calling `collectgarbage()` every frame.** A full collection traverses the whole heap. Use stepping, or leave the collector alone.
- **Tuning by folklore.** The 5.4 advice "set pause to 100" may be wrong for 5.5's different defaults and incremental majors. Measure.
- **Forgetting the units changed.** `collectgarbage("step", n)` takes kilobytes in 5.4 and bytes in 5.5; the tuning parameters moved to `"param"`.
- **Strong references in listener lists and caches.** These are the most common leaks in long-running Lua programs.

## 5.10 Summary

Lua's collector is an incremental tri-colour mark-and-sweep collector that never moves objects. Write barriers keep marking correct while the program runs; the atomic phase and the scan of any single large object are the indivisible pieces. Allocation pays for collection through a debt mechanism controlled by `pause`, `stepmul` and `stepsize`. Generational mode collects young objects cheaply, and in 5.5 its major collections are incremental. Weak tables (with ephemeron semantics for weak keys) and finalizers give you control over lifetimes; finalizers run late and in reverse order, and require `__gc` at `setmetatable` time. Real-time programs step the collector themselves and watch the worst case. Leaks are reachable objects you forgot, found by census and diff.

## Exercises

1. Write `gc_config(mode, params)` that switches mode and applies a table of parameters, working on both 5.4 and 5.5. On 5.4 it should translate `pause`, `stepmul` and `stepsize` into the extra arguments of `collectgarbage("incremental", ...)`.
2. Using the workload from Section 5.4, measure peak memory and total time for `pause` values of 100, 150, 200 and 300. Plot or tabulate the trade-off.
3. Build a weak-valued cache of "textures" whose loader counts how many times it runs. Show that a texture referenced by a live sprite is loaded once, and one that is dropped and requested again is loaded twice.
4. Write a userdata-free resource wrapper in pure Lua: a table with `__gc` and `__close` that both call `release()`, guarded so that `release` runs exactly once whichever happens first. Demonstrate both paths.
5. Extend the census in Section 5.8 so that, for a given kind, it prints one path from the root to an instance, such as `root.bus.listeners[37] (upvalue b)`.
