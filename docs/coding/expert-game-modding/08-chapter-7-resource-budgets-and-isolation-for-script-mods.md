# Chapter 7: Resource Budgets and Isolation for Script Mods


One badly written script mod can ruin a game for everyone who installs it: an endless loop freezes the game, a slow function drops the frame rate, a leak eats memory until the game crashes. The player rarely knows which mod did it. A platform that runs script mods should therefore treat each one as untrusted with respect to resources, even when its author is entirely honest. The second book (14.3) audited a Lua sandbox for *security*. This chapter is about *resources*: giving each mod a budget of instructions and memory, enforcing it, attributing costs, and disabling mods that keep breaking their budget while the game carries on.

## 7.1 Three resources and three tools

| Resource | Failure it causes | Tool to enforce a budget |
| --- | --- | --- |
| CPU per tick | Freezes and stutter | An instruction-count hook that interrupts a script |
| Memory | Crashes after long sessions | A per-state allocator with a cap |
| Long work | Spikes when a big job runs at once | Coroutines that spread the job over ticks |

Lua is a good host for all three, which is one reason so many games embed it. Its debug library can call a hook function every N virtual machine instructions; an embedding program can give each Lua state its own memory allocator; and coroutines let a script pause in the middle of a loop and resume next tick.

## 7.2 Counting instructions

In Lua 5.4, `debug.sethook([thread,] hook, mask [, count])` installs a hook. When `count` is positive, the hook is called every `count` instructions. The optional first argument picks the coroutine the hook applies to, because hooks belong to a thread, not to the whole state. Tinkerton 3 runs each mod’s tick in its own coroutine and installs a hook on it that subtracts from a budget and raises an error when the budget runs out.

One detail of the implementation matters. The hook function that `debug.sethook` installs is called from C with a plain `lua_call`, as Lua 5.4’s `ldblib.c` shows. A Lua hook therefore cannot yield, so it cannot pause a script politely; it can only raise an error, which ends that tick’s coroutine. Pausing must be cooperative: the mod calls `yield()` itself.

The hook fires every `STEP` instructions, so costs are measured in units of `STEP`. A mod that runs fewer than `STEP` instructions in a tick shows zero. That is fine for budgets, which care about mods that run millions of instructions, and you can lower `STEP` when profiling at the price of more hook calls.

## 7.3 Capping memory

The C API lets an embedder give each Lua state its own allocation function, and an allocator that refuses requests beyond a limit makes Lua raise a memory error inside the script instead of exhausting the computer. The lupa library exposes this as `LuaRuntime(max_memory=...)`. Giving each mod its own Lua state costs some memory, a few hundred kilobytes each, but it makes memory attribution exact: every byte in a state belongs to that mod.

## 7.4 The scheduler

```python
"""Per-mod resource budgets for Lua script mods (Lua 5.4 through lupa).

Each mod gets its own Lua state with a memory cap, and every tick its code
runs inside a coroutine with an instruction budget enforced by a count hook.
A mod may yield to continue next tick. Mods that keep breaking their budget
are disabled, and the game goes on.
"""
import time
from lupa import lua54

STEP = 1000           # the hook fires every STEP VM instructions

RUNNER = """
local STEP = ...
local left
local function hook()
  left = left - STEP
  if left <= 0 then error("instruction budget exceeded", 0) end
end
-- Resume (or start) a mod's tick coroutine with a fresh budget.
return function(co, fn, budget)
  if co == nil then co = coroutine.create(fn) end
  left = budget
  debug.sethook(co, hook, "", STEP)
  local ok, err = coroutine.resume(co)
  debug.sethook(co)
  local used = budget - left
  if not ok then return nil, tostring(err), used end
  if coroutine.status(co) == "suspended" then return co, "yielded", used end
  return nil, "done", used
end
"""

SAFE_GLOBALS = ["assert", "error", "ipairs", "next", "pairs", "pcall", "select",
                "tonumber", "tostring", "type", "math", "string", "table"]


class ScriptMod:
    def __init__(self, name, source, api, memory_limit=4_000_000):
        self.name = name
        self.lua = lua54.LuaRuntime(max_memory=memory_limit, register_eval=False,
                                    unpack_returned_tuples=True)
        g = self.lua.globals()
        self.run = self.lua.execute(RUNNER, STEP)
        # The mod's own environment: no io, os, load, debug or require.
        env = self.lua.table()
        for k in SAFE_GLOBALS:
            env[k] = g[k]
        env["yield"] = g.coroutine["yield"]
        env["api"] = self.lua.table_from(api)
        chunk = self.lua.eval("function(src, env) return load(src, '=mod', 't', env) end")
        result = chunk(source, env)
        if isinstance(result, tuple):          # load returned nil, message
            raise SyntaxError(f"{name}: {result[1]}")
        fn = result
        fn()
        self.env = env
        self.on_tick = env["on_tick"]
        self.pending = None           # a suspended coroutine from last tick
        self.strikes, self.disabled = 0, False
        self.used, self.ms = 0, 0.0


class Scheduler:
    def __init__(self, budget=50_000, max_strikes=3):
        self.budget, self.max_strikes = budget, max_strikes
        self.mods, self.events = [], []

    def add(self, mod):
        self.mods.append(mod)

    def tick(self, n):
        for m in self.mods:
            if m.disabled:
                continue
            t0 = time.perf_counter()
            try:
                co, status, used = m.run(m.pending, m.on_tick, self.budget)
            except lua54.LuaMemoryError:
                co, status, used = None, "not enough memory", self.budget
            m.ms += (time.perf_counter() - t0) * 1000
            m.used += used
            m.pending = co
            if status in ("done", "yielded"):
                continue
            m.strikes += 1
            self.events.append(f"tick {n}: {m.name}: {status} (strike {m.strikes})")
            if m.strikes >= self.max_strikes or "memory" in status:
                m.disabled = True
                self.events.append(f"tick {n}: {m.name} disabled")
```

Three design choices deserve a note.

- **The environment is built, not stripped.** The mod’s code runs with `load(src, name, "t", env)`, where `env` contains only the listed safe functions. Nothing that is not listed exists for the mod: no `io`, `os`, `load`, `require` or `debug`. The `"t"` mode refuses precompiled bytecode, for the reasons the second book gave (14.4).
- **Strikes, not instant death, for CPU.** A mod that exceeds its budget once may have hit a rare expensive case. Three strikes disables it. Memory is different: a state that ran out of memory may be left inconsistent, so one strike is enough.
- **The continuation is kept.** If a mod yields, the scheduler keeps its suspended coroutine and resumes it next tick with a fresh budget, so the mod’s loop carries on where it stopped.

## 7.5 Four mods under budget

```python
import sys; sys.path.insert(0, "..")
from tinkerton3.budget import ScriptMod, Scheduler

entities = list(range(20_000))
api = {"entity_count": len(entities)}

MODS = {
 "tidy": """
    local ticks = 0
    function on_tick() ticks = ticks + 1 end
 """,
 "spinner": """   -- a bug: an endless loop
    function on_tick() local i = 0 while true do i = i + 1 end end
 """,
 "hoarder": """  -- a leak: keeps every string it ever makes
    local keep = {}
    function on_tick()
      for i = 1, 5 do keep[#keep + 1] = string.rep("x", 100000 + #keep) end
    end
 """,
 "census": """   -- long work, split by yielding
    passes, sum = 0, 0
    function on_tick()
      sum = 0
      for i = 1, api.entity_count do
        sum = sum + i
        if i % 4000 == 0 then yield() end
      end
      passes = passes + 1
    end
 """,
}
sched = Scheduler(budget=50_000)
for name, src in MODS.items():
    sched.add(ScriptMod(name, src, api, memory_limit=2_000_000))
for n in range(1, 7):
    sched.tick(n)
print(*sched.events, sep="\n")
for m in sched.mods:
    state = "disabled" if m.disabled else "running"
    print(f"{m.name:8} {state:8} instructions={m.used:>7} strikes={m.strikes}")
census = sched.mods[3]
print("census passes finished:", census.env["passes"], "last sum:", census.env["sum"])
```

```
Output
tick 1: spinner: instruction budget exceeded (strike 1)
tick 2: spinner: instruction budget exceeded (strike 2)
tick 3: spinner: instruction budget exceeded (strike 3)
tick 3: spinner disabled
tick 4: hoarder: not enough memory (strike 1)
tick 4: hoarder disabled
tidy     running  instructions=      0 strikes=0
spinner  disabled instructions= 150000 strikes=3
hoarder  disabled instructions=      0 strikes=1
census   running  instructions= 120000 strikes=0
census passes finished: 1 last sum: 200010000
```

Without budgets, the spinner would have frozen the game on the first tick, and nothing else in this listing would ever have run. With them, it costs three ticks of 50,000 instructions each and is switched off. The hoarder keeps about half a megabyte more each tick and hits its 2 MB cap on the fourth. The census needs about 100,000 instructions for a full pass, more than one tick’s budget, so it yields every 4,000 entities and finishes its pass across six ticks with the correct sum, 20,000 times 20,001 divided by 2. Tidy’s cost shows as zero because it never reaches one hook interval of 1,000 instructions.

## 7.6 Attribution and reporting

Budgets are only half the value; the other half is telling players and authors what happened. A platform should show, per mod:

- instructions and wall-clock time per tick, averaged and at the worst tick;
- memory in use and at its peak;
- strikes, with the error and the tick they happened on;
- whether the mod is disabled, and a button to re-enable it.

The scheduler already collects `used`, `ms` and `strikes`, and Exercise 7.2 turns them into such a report. Authors who see their mod at the top of a cost table fix it; authors who receive vague “your mod lags” complaints usually cannot.

## 7.7 Choosing budgets

A budget should leave the game its frame time. If a tick has 16 milliseconds and the base game needs 10, all mods together get perhaps 4. Divide that among mods, not equally but with a floor for each and a shared pool, and measure what an instruction costs on a low-end machine to convert time into instructions. Let players raise limits for mods they trust, and never let a budget setting disable error isolation, which protects them even when budgets are generous.

## 7.8 Isolation in other runtimes

The same three tools exist outside Lua, and you should look for them in any runtime you embed. WebAssembly is a strong example for new platforms. In Wasmtime, enabling fuel with `Config::consume_fuel(true)` and giving a store a budget with `set_fuel` makes execution trap with an out-of-fuel error when the budget runs out, and a `StoreLimits` resource limiter caps how far each linear memory may grow. Because many languages compile to WebAssembly, a platform built this way can accept mods written in several languages with the same budgets. Whatever the runtime, if it cannot interrupt a script safely, fall back on error isolation and per-mod profiling, and say plainly that a runaway mod can still freeze the game.

## Exercises

1. The top-level code of a mod (`fn()` in `ScriptMod.__init__`) runs without a budget, so a mod could loop forever while loading. Run it through `self.run` with a load budget, and disable a mod that fails to load in budget.
2. Write `Scheduler.report()` that returns one line per mod with average instructions per tick, total milliseconds, strikes and state, sorted by cost.
3. Give the scheduler a shared pool: each mod gets a guaranteed 10,000 instructions per tick, and up to 200,000 more are shared first come, first served. Show that a busy mod can use the pool when others are idle, but not starve a quiet mod of its guaranteed share.

# Part III: Ecosystem Infrastructure
