# Chapter 11: Coroutines


A coroutine is a function that can pause itself and be resumed later, keeping all its local state. Coroutines give Lua cooperative multitasking without threads, locks or callbacks. In games they are the natural way to write behaviour that unfolds over many frames: a cutscene, an enemy patrol, a dialogue, a timed spawn wave. This chapter explains the four core operations, then builds generators, pipelines, a scheduler and Skirmish's scripted enemies.

## 11.1 Creating, resuming and yielding

- `coroutine.create(f)` makes a coroutine from a function, in the *suspended* state.
- `coroutine.resume(co, ...)` starts or continues it. Arguments go in; the values it yields come out.
- `coroutine.yield(...)` inside the coroutine pauses it, handing values back to `resume`.
- `coroutine.status(co)` reports `"suspended"`, `"running"`, `"normal"` or `"dead"`.

```lua
local co = coroutine.create(function(a, b)
  print("start", a, b)
  local c = coroutine.yield(a + b)     -- pause, sending a+b out
  print("got", c)
  local d, e = coroutine.yield(c * 2)
  print("got", d, e)
  return "finished"
end)

print(coroutine.resume(co, 1, 2))      -- starts: arguments become a and b
print(coroutine.status(co))
print(coroutine.resume(co, 10))        -- 10 becomes the result of the first yield
print(coroutine.resume(co, "x", "y"))
print(coroutine.status(co), coroutine.resume(co))
```

Output:

```text
start	1	2
true	3
suspended
got	10
true	20
got	x	y
true	finished
dead	false	cannot resume dead coroutine
```

Data flows both ways: values passed to `resume` become the results of the `yield` that paused the coroutine, and values passed to `yield` become the results of `resume`. A coroutine that raises an error dies, and `resume` returns `false` with the error, just like `pcall`.

## 11.2 coroutine.wrap

`coroutine.wrap(f)` returns a plain function that resumes the coroutine each time it is called. It returns the yielded values directly, without the leading `true`, and raises errors instead of returning them. It is the convenient form for generators:

```lua
local function fib_gen(limit)
  return coroutine.wrap(function()
    local a, b = 0, 1
    while a <= limit do
      coroutine.yield(a)
      a, b = b, a + b
    end
  end)
end

for n in fib_gen(100) do io.write(n, " ") end
print()
```

Output:

```text
0 1 1 2 3 5 8 13 21 34 55 89 
```

Compare this with the closure-based iterator in Chapter 4: the coroutine version keeps its state in ordinary local variables and loops, so complex traversals (trees, graphs, permutations) stay simple.

```lua
local function walk(node)
  if not node then return end
  walk(node.left)
  coroutine.yield(node.value)
  walk(node.right)
end

local tree = { value = 5,
  left = { value = 3, left = { value = 1 } },
  right = { value = 8, left = { value = 7 } } }

for v in coroutine.wrap(function() walk(tree) end) do io.write(v, " ") end
print()
```

Output:

```text
1 3 5 7 8 
```

A yield can happen anywhere in the call stack of the coroutine, here inside recursive calls to `walk`. This is what makes Lua's coroutines *full* coroutines, more powerful than the generators of many other languages.

## 11.3 Producers, consumers and pipelines

Coroutines turn a push-style producer and a pull-style consumer into a chain of small filters:

```lua
local function producer(items)
  return coroutine.wrap(function()
    for _, v in ipairs(items) do coroutine.yield(v) end
  end)
end

local function filter(source, pred)
  return coroutine.wrap(function()
    for v in source do if pred(v) then coroutine.yield(v) end end
  end)
end

local function map(source, f)
  return coroutine.wrap(function()
    for v in source do coroutine.yield(f(v)) end
  end)
end

local pipeline = map(filter(producer({ 1, 2, 3, 4, 5, 6 }),
  function(x) return x % 2 == 0 end),
  function(x) return x * 10 end)
for v in pipeline do io.write(v, " ") end
print()
```

Output:

```text
20 40 60 
```

Each stage processes one value at a time, so pipelines work on streams too large to hold in memory, such as lines of a huge log file.

## 11.4 Coroutines as game scripts

The killer use in games is writing behaviour as straight-line code that waits. Without coroutines, a guard that walks, waits two seconds, then turns needs a state machine with a timer and a state variable. With coroutines, it is a loop:

```lua
local function wait(seconds)
  local t = 0
  while t < seconds do
    local dt = coroutine.yield()       -- the game loop passes the frame time in
    t = t + dt
  end
end

local guard = coroutine.wrap(function()
  for lap = 1, 2 do
    print("walk to the gate")
    wait(1.0)
    print("look around")
    wait(0.5)
  end
  print("go home")
end)

-- a fake game loop: 12 frames of 0.25 s
guard()                                -- start the script
for frame = 1, 12 do
  guard(0.25)
end
```

Output:

```text
walk to the gate
look around
walk to the gate
look around
go home
```

The script reads like a description of the behaviour, and the game loop does not need to know anything about it except "resume every frame".

## 11.5 A small scheduler

A scheduler keeps a list of coroutines and resumes each one every tick, removing those that finish. Add sleeping and you have a cooperative multitasking system:

```lua
local Scheduler = { tasks = {}, now = 0 }

function Scheduler.spawn(name, f)
  table.insert(Scheduler.tasks, { name = name, co = coroutine.create(f), wake = 0 })
end

function Scheduler.sleep(t)
  coroutine.yield(t)
end

function Scheduler.tick(dt)
  Scheduler.now = Scheduler.now + dt
  for i = #Scheduler.tasks, 1, -1 do          -- backwards, so removal is safe
    local task = Scheduler.tasks[i]
    if Scheduler.now >= task.wake then
      local ok, delay = coroutine.resume(task.co)
      if not ok then
        print("task " .. task.name .. " failed: " .. tostring(delay))
        table.remove(Scheduler.tasks, i)
      elseif coroutine.status(task.co) == "dead" then
        table.remove(Scheduler.tasks, i)
      else
        task.wake = Scheduler.now + (delay or 0)
      end
    end
  end
end

Scheduler.spawn("spawner", function()
  for wave = 1, 3 do
    print(("t=%.1f wave %d"):format(Scheduler.now, wave))
    Scheduler.sleep(1.0)
  end
end)
Scheduler.spawn("clock", function()
  for i = 1, 2 do
    print(("t=%.1f tick"):format(Scheduler.now))
    Scheduler.sleep(1.5)
  end
end)

for _ = 1, 8 do Scheduler.tick(0.5) end
print("tasks left:", #Scheduler.tasks)
```

Output:

```text
t=0.5 tick
t=0.5 wave 1
t=1.5 wave 2
t=2.0 tick
t=2.5 wave 3
tasks left:	0
```

Because tasks are resumed from the end of the list, the clock (spawned second) runs before the spawner in each tick. Real schedulers often add priorities, signals ("wait until the door opens") and cancellation, but the core stays this small.

## 11.6 Rules and limits

- **Coroutines are cooperative.** A coroutine runs until it yields. An infinite loop without a yield freezes everything; there is no pre-emption.
- **They are not OS threads.** They do not run in parallel and cannot use multiple CPU cores. For real parallelism, run separate Lua states in separate threads from C.
- **Yield across C boundaries is limited.** You can yield through `pcall`, metamethods and iterators in Lua 5.4 and 5.5, but a C function can only be yielded across if it was written with continuation support (Chapter 14).
- **`coroutine.close(co)`** (5.4 and later) closes a suspended or dead coroutine and runs any pending to-be-closed variables in it, returning `true` or `false` plus an error.
- **`coroutine.running()`** returns the running coroutine and whether it is the main one; `coroutine.isyieldable()` tells you whether `yield` is allowed here.

## 11.7 Project: Skirmish enemy scripts

Skirmish enemies get behaviour scripts. Each fighter may carry a script, a coroutine that yields an *intent* each turn: `"advance"`, `"attack"` or `"wait"`. The arena resumes the script and carries out the intent. Scripts read like plans:

```lua
local function make_script(f)
  local co = coroutine.create(f)
  return function(self, world)
    if coroutine.status(co) == "dead" then return "wait" end
    local ok, intent = coroutine.resume(co, self, world)
    if not ok then error(intent, 0) end
    return intent or "wait"
  end
end

-- a cautious goblin: waits for allies, then charges, retreating when hurt
local cautious = make_script(function(self, world)
  while world.round < 2 do
    self, world = coroutine.yield("wait")
  end
  while true do
    if self.hp <= 3 then
      self, world = coroutine.yield("retreat")
    elseif world.range > 1 then
      self, world = coroutine.yield("advance")
    else
      self, world = coroutine.yield("attack")
    end
  end
end)

local grub = { name = "Grub", hp = 12 }
local world = { round = 1, range = 3 }
local log = {}
for round = 1, 6 do
  world.round = round
  local intent = cautious(grub, world)
  log[#log + 1] = ("round %d: %s"):format(round, intent)
  if intent == "advance" then world.range = world.range - 1 end
  if round == 5 then grub.hp = 2 end              -- Grub gets hurt
end
print(table.concat(log, "\n"))
```

Output:

```text
round 1: wait
round 2: advance
round 3: advance
round 4: attack
round 5: attack
round 6: retreat
```

Every turn, the arena passes in the fresh state of the fighter and the world, and the script's `yield` receives it. Modders can write new behaviours like this one without touching the arena code, which is exactly how Chapter 16's mod loader will use them.

## 11.8 Summary

- `create`, `resume`, `yield` and `status` are the core; `wrap` gives a generator-style function.
- Values flow both ways: into the coroutine through `resume`, out through `yield`.
- Lua's coroutines are full coroutines: you can yield from any depth of nested calls.
- Use coroutines for generators, pipelines, schedulers and game scripts that wait.
- They are cooperative and single-threaded: a script must yield to let others run.

## Exercises

1. Write a generator `permutations(t)` that yields every permutation of an array.
2. Write `take(n, gen)` and `zip(gen1, gen2)` for coroutine generators.
3. Extend the scheduler with `Scheduler.wait_for(predicate)`, which suspends a task until a function returns true.
4. Write a dialogue script for a shopkeeper as a coroutine that yields lines and receives the player's choice, and drive it with a fixed list of choices.
5. Write a Skirmish script for an archer that keeps its distance: it retreats when the range is 1, attacks at range 2 or 3, and advances otherwise.
