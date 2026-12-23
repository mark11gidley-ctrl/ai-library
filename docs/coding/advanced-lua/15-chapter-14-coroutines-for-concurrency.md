# Chapter 14: Coroutines for Concurrency


Coroutines let you write code that waits (for time, for an event, for a network reply) as straight-line code, without threads and without callbacks. The Handbook introduced them as generators and simple tasks. This chapter builds the production version: Lantern's scheduler, with sleeping, signals, error reporting and cancellation; it then measures what coroutines cost, shows where they cannot yield, lets C functions yield, and turns callback APIs into sequential code.

## 14.1 The model in one paragraph

A coroutine is a separate Lua stack with its own instruction pointer. `coroutine.resume` runs it until it calls `coroutine.yield` (or returns, or fails); `yield` hands values back to the resumer and freezes the stack until the next `resume`. Nothing runs in parallel. Every switch is explicit, so there are no data races and no locks: between two yields, a task has the whole state to itself. The price is that a task that never yields blocks everything, which is why a scheduler belongs with budgets (Chapter 11) in any system that runs code you did not write.

## 14.2 A scheduler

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

## 14.3 Errors and cancellation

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

## 14.4 Where a coroutine cannot yield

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

## 14.5 What coroutines cost, and when to pool them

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

## 14.6 C functions that yield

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

## 14.7 From callbacks to sequential code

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

## 14.8 Common mistakes

- **A task that never yields**, blocking the scheduler. Budget untrusted tasks (Chapter 11).
- **Forgetting that failed coroutines do not close their `<close>` variables** until `coroutine.close` is called.
- **Cancelling a task by dropping it**, leaving its resources open until the collector runs.
- **Yielding inside `table.sort` or `gsub` callbacks.**
- **Resuming a coroutine twice** from two events. Track who owns the resume, as `await` does.
- **Losing errors.** `coroutine.resume` returns them; it does not raise them. Always check the first result.
- **Pooling by reflex.** Measure with the collector mode you actually use.

## 14.9 Summary

Coroutines make waiting code sequential. Lantern's scheduler keeps sleeping tasks in a heap, delivers signals with values, names failing tasks, closes them, and compares time with a tolerance. Failed coroutines keep their stacks and do not close their to-be-closed variables until `coroutine.close`; cancellation means closing. Lua 5.2 and later can yield through `pcall`, metamethods and iterators, but not through `table.sort` or pattern callbacks. A suspended coroutine costs about 1.1 KB; pooling pays under the incremental collector and loses under the generational one. C functions yield with `lua_yield`, which is how hosts offer blocking-looking APIs, and an `await` helper turns callback APIs into straight-line code.

## Exercises

1. Add `sched.cancel(co)` that removes a task from any signal list, marks it cancelled so `update` skips its heap entry, and closes it. Test that its `<close>` variables run.
2. Add `sched.wait_any(seconds, signal)`, which returns `"timeout"` or the signal's values, whichever comes first, and make sure the task is not resumed twice.
3. Write a test that spawns 10,000 tasks with random waits and checks that each wakes no earlier than its wake time and in wake-time order.
4. Change `cwait.c` so that `wait` also accepts a string naming a signal, and add a host function `signal(name)` that resumes every thread waiting for it.
5. Make `await` time out: `await_timeout(seconds, fn, ...)` raises `"timeout"` if the callback has not fired in time, and ignores the callback if it fires later.
