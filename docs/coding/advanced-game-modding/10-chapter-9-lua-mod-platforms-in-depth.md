# Chapter 9: Lua Mod Platforms in Depth


The first book built a Factorio mod and a Lua sandbox (first book, Chapters 7 and 10). This chapter goes underneath: how a Lua mod platform keeps mod state across saves, why some code may run on load and some may not, how mods talk to each other when each lives in its own Lua state, and how to spread heavy work over many ticks. The examples run against `harness.py`, a small stand-in for a Factorio-style control stage written with lupa, so every behaviour shown was observed, not assumed. The rules come from Factorio, whose design many Lua platforms share; check your own game's documentation for its exact rules.

## 9.1 The lifecycle of a mod script

A Lua mod's control script is not run once and kept. It runs again every time a save is loaded, on every machine in a multiplayer game. Three moments matter:

| Moment | Factorio handler | What you may do |
| --- | --- | --- |
| A new game starts, or the mod is added to an existing save | `script.on_init` | Create your saved state in `storage` |
| A save is loaded | `script.on_load` | Re-register handlers that depend on saved state; restore metatables; never write `storage` |
| The game, the mod, or other mods changed version | `script.on_configuration_changed` | Migrate your saved state (Chapter 11) |

Only the `storage` table survives a save. In Factorio 2.0 it replaced the older `global` table, but the rule is the same: anything kept in a local variable or an upvalue is gone after a load, and does not exist at all on a player who joined a multiplayer game after it was set.

## 9.2 A harness to experiment with

The harness gives each mod its own Lua 5.4 state, the `script` and `remote` objects, a `storage` table that is serialised on save and restored on load, and a tick loop. It also enforces the most important on-load rule by comparing `storage` before and after `on_load`:

```python
"""harness.py: a tiny stand-in for a Factorio-style control stage (pip install lupa).

Each mod gets its own Lua state, as in Factorio. The harness provides:
  script.on_init / on_load / on_event / on_nth_tick, remote.add_interface / call,
  a per-mod `storage` table that is saved and restored, and game.tick.
Saving serialises `storage` only; everything else in a mod's Lua state is lost on load.
"""
import json
from lupa import lua54

SERIALIZE = r"""
local function ser(v)
  local t = type(v)
  if t == "table" then
    local keys = {}
    for k in pairs(v) do keys[#keys + 1] = k end
    table.sort(keys, function(a, b) return tostring(a) < tostring(b) end)
    local parts = {}
    for _, k in ipairs(keys) do
      local key = type(k) == "number" and ("[" .. k .. "]") or string.format("[%q]", k)
      parts[#parts + 1] = key .. "=" .. ser(v[k])
    end
    return "{" .. table.concat(parts, ",") .. "}"
  elseif t == "string" then return string.format("%q", v)
  elseif t == "number" or t == "boolean" then return tostring(v)
  else error("storage cannot hold a " .. t) end
end
return ser
"""


class Mod:
    def __init__(self, world, name, source):
        self.world, self.name = world, name
        self.lua = lua54.LuaRuntime(unpack_returned_tuples=True, register_eval=False)
        self.handlers = {"init": None, "load": None, "events": {}, "nth": {}}
        g = self.lua.globals()
        g.script = self.lua.table_from({
            "on_init": lambda f: self.handlers.__setitem__("init", f),
            "on_load": lambda f: self.handlers.__setitem__("load", f),
            "on_event": lambda ev, f: self.handlers["events"].__setitem__(ev, f),
            "on_nth_tick": lambda n, f: self.handlers["nth"].__setitem__(n, f),
        })
        g.remote = self.lua.table_from({
            "add_interface": lambda iname, funcs: world.interfaces.__setitem__(iname, funcs),
            "call": lambda iname, fname, *args: world.interfaces[iname][fname](*args),
        })
        g.game = self.lua.table_from({"tick": 0, "print": lambda s: print(f"[{name}] {s}")})
        self.ser = self.lua.execute(SERIALIZE)
        self.source = source

    def boot(self, saved=None):
        g = self.lua.globals()
        if saved is None:
            g.storage = self.lua.table()
            self.lua.execute(self.source)
            if self.handlers["init"]:
                self.handlers["init"]()
        else:
            g.storage = self.lua.execute("return " + saved)
            self.lua.execute(self.source)
            before = self.ser(g.storage)
            if self.handlers["load"]:
                self.handlers["load"]()
            if self.ser(g.storage) != before:
                raise RuntimeError(f"{self.name}: on_load changed storage (desync risk)")

    def save(self):
        return self.ser(self.lua.globals().storage)


class World:
    def __init__(self, mods):
        self.interfaces, self.tick = {}, 0
        self.mod_sources = mods
        self.mods = [Mod(self, n, s) for n, s in mods]
        for m in self.mods:
            m.boot()

    def run(self, ticks):
        for _ in range(ticks):
            self.tick += 1
            for m in self.mods:
                m.lua.globals().game.tick = self.tick
                if "on_tick" in m.handlers["events"]:
                    m.handlers["events"]["on_tick"](self.lua_event(m))
                for n, f in list(m.handlers["nth"].items()):
                    if self.tick % n == 0:
                        f(self.lua_event(m))

    def lua_event(self, m):
        return m.lua.table_from({"tick": self.tick})

    def save(self):
        return json.dumps({"tick": self.tick, "mods": {m.name: m.save() for m in self.mods}})

    @classmethod
    def load(cls, blob, mods):
        data = json.loads(blob)
        world = cls.__new__(cls)
        world.interfaces, world.tick, world.mod_sources = {}, data["tick"], mods
        world.mods = [Mod(world, n, s) for n, s in mods]
        for m in world.mods:
            m.boot(data["mods"][m.name])
        return world
```

The serialiser sorts keys before writing. That is not cosmetic: Lua's `pairs` visits keys in an order that can differ between runs, and two machines that serialise the same table in different orders produce different bytes. Determinism starts here (Chapter 10).

## 9.3 State that does not survive

Two mods run in the demo. `tally` counts one craft every 60 ticks, in `storage`, and also keeps a running total in a local variable, a common mistake. `inspect` works through a queue of ten machines, three every ten ticks, and asks `tally` for its numbers through a remote interface:

```python
"""Save/load behaviour, remote interfaces and spreading work over ticks."""
from harness import World

# Mod 1: counts crafted items, but keeps a running total in a local (a bug).
TALLY = r'''
local session_total = 0                     -- BUG: not in storage, lost on load
script.on_init(function() storage.crafted = 0 end)
script.on_nth_tick(60, function(e)
  storage.crafted = storage.crafted + 1
  session_total = session_total + 1
end)
remote.add_interface("tally", {
  report = function() return storage.crafted, session_total end
})
'''

# Mod 2: an inspector that works through a long queue, 3 entries every 10 ticks,
# and asks mod 1 for numbers through its remote interface.
INSPECT = r'''
script.on_init(function()
  storage.queue = {}
  for i = 1, 10 do storage.queue[i] = "machine_" .. i end
  storage.next = 1
  storage.done = 0
end)
script.on_nth_tick(10, function(e)
  local last = math.min(storage.next + 2, #storage.queue)
  for i = storage.next, last do storage.done = storage.done + 1 end
  storage.next = last + 1
  if storage.next > #storage.queue then storage.next = 1 end
end)
remote.add_interface("inspect", {
  status = function()
    local saved, session = remote.call("tally", "report")
    return string.format("inspected=%d tally saved=%d session=%d",
                         storage.done, saved, session)
  end
})
'''

MODS = [("tally", TALLY), ("inspect", INSPECT)]
world = World(MODS)
world.run(300)
print("tick", world.tick, world.interfaces["inspect"]["status"]())
blob = world.save()
print("save:", blob)
world = World.load(blob, MODS)
world.run(120)
print("tick", world.tick, world.interfaces["inspect"]["status"]())

# A mod that writes storage in on_load is refused.
BAD = r'''
script.on_init(function() storage.loads = 0 end)
script.on_load(function() storage.loads = storage.loads + 1 end)
'''
w = World([("bad", BAD)])
try:
    World.load(w.save(), [("bad", BAD)])
except RuntimeError as e:
    print("refused:", e)
```

```
Output
tick 300 inspected=76 tally saved=5 session=5
save: {"tick": 300, "mods": {"tally": "{[\"crafted\"]=5}", "inspect": "{[\"done\"]=76,[\"next\"]=7,[\"queue\"]={[1]=\"machine_1\",[10]=\"machine_10\",[2]=\"machine_2\",[3]=\"machine_3\",[4]=\"machine_4\",[5]=\"machine_5\",[6]=\"machine_6\",[7]=\"machine_7\",[8]=\"machine_8\",[9]=\"machine_9\"}}"}}
tick 420 inspected=106 tally saved=7 session=2
refused: bad: on_load changed storage (desync risk)
```

Before the save, the saved count and the session count agree at 5. After loading, the saved count carries on to 7, but the session count restarted at 0 and reached only 2. In single-player this is a wrong number in a GUI. In multiplayer it is a desync: a player who joined after tick 300 has `session_total` 0 while the host has 5, and if any game decision depends on it, their simulations diverge. The rule is simple: game state goes in `storage`, always.

The last line shows the other half of the rule. `on_load` runs on each machine as it loads, so if it writes `storage`, machines that loaded at different times hold different state. Factorio refuses such a mod with an error, and the harness does the same.

## 9.4 What on\_load is for

If `on_load` may not write state, what is it for? Two jobs:

1. **Re-registering conditional handlers.** If your mod only listens to `on_tick` while some work is queued, the registration itself is not saved. On load, look at `storage` and register again if needed. Registering in `on_load` must give the same result as the save had, or Factorio reports a mismatch.
2. **Restoring metatables.** `storage` cannot save functions or metatables, so objects with methods come back as plain tables. Factorio's `script.register_metatable(name, mt)` records a metatable by name so the game reattaches it on load; otherwise reattach it yourself in `on_load` without changing any data.

Caching derived data in locals (for example, an index built from `storage`) is fine as long as the cache can always be rebuilt from `storage` and never decides anything that `storage` does not.

## 9.5 Mods talking to mods

Each Factorio mod has its own Lua state, so one mod cannot read another's variables. They communicate in three ways:

| Channel | Use for | Note |
| --- | --- | --- |
| Remote interfaces | Synchronous calls with results: queries and commands | `remote.call("tally", "report")` returns values, as in the demo; only plain data crosses, not functions |
| Custom events | Telling any interested mod that something happened | Generate an event ID with `script.generate_event_name()`, publish it through a remote interface, raise it with `script.raise_event` |
| Shared data stage | Adding or changing prototypes before the game starts | Load order and `data-updates.lua` / `data-final-fixes.lua` decide who sees what |

Treat a remote interface exactly like the service API of Chapter 8: name it after your mod, document it, version it (add a `version` function that returns your interface version), and never remove a function without a deprecation period. Check that an interface exists with `remote.interfaces["tally"]` before calling it, so your mod works without the other.

## 9.6 Spreading work over ticks

A game running at 60 ticks per second has about 16.7 milliseconds for everything in each tick, shared with the game itself and every other mod. A mod that inspects 10,000 machines in one tick causes a visible stutter. `inspect` shows the standard fix: keep a cursor in `storage` and do a fixed amount of work each time:

- **Fixed batch per interval.** Three machines every ten ticks here; in a real mod, measure and pick a batch that costs well under a millisecond.
- **Cursor in storage**, so the work resumes correctly after a save and is identical on every machine.
- **Wrap around** when you reach the end, so the scan runs forever at a steady cost.
- **Choose the interval with `on_nth_tick`** instead of checking `game.tick % n` inside an `on_tick` handler; the game then does not call you at all on the other ticks.

The result is predictable: 300 ticks gave 30 runs, and with batches of 3, 3, 3 and 1 per cycle of ten machines, exactly 76 inspections. Predictable cost is as important as low cost.

## 9.7 Performance habits in Lua mods

1. **Cache API lookups in locals** inside hot loops; every `game.something` access crosses into the engine.
2. **Avoid creating tables per tick.** Reuse tables; garbage collection pauses are a common cause of periodic stutters.
3. **Prefer events to polling.** React to `on_built_entity` instead of scanning the map for new buildings.
4. **Use the game's filters.** Factorio lets you register event filters so your handler only runs for the entity types you care about.
5. **Measure.** Factorio shows per-mod script time in its debug overlay, and Chapter 12 shows how to measure in your own harness.

## Exercises

1. Fix `tally` so its session total survives save and load, while keeping the idea of a count since the save was loaded on this machine for display only. Explain which value may be used for game decisions.
2. Add a `version` function to the `tally` interface that returns `"1.1.0"`, and make `inspect` refuse to use `tally` unless it is at least 1.1.0 with the same major version.
3. Change `inspect` so it only registers its `on_nth_tick` handler while the queue has work, and re-registers correctly in `on_load`. Confirm with the harness that save and load still give the same counts.
4. Explain why the serialiser sorts keys, and what could happen in a multiplayer game if two machines saved the same `storage` with different key orders.
