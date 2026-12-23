# Chapter 18: Capstone: Assembling Lantern


Each chapter since the sixth has built a piece of Lantern, the small game-scripting runtime that runs through this book. This chapter assembles them into one runtime: entity scripts run as coroutine tasks (Chapter 14) in restricted environments (Chapter 11), each script under a per-frame instruction budget, reloadable while the game runs without losing state (Chapter 10), driven by rules in the event language (Chapter 13), profiled per script from a designer's console (Chapter 6), and covered by a test suite (Chapter 16). Assembling the pieces exposes the problems that none of them shows alone, and those problems are the real lessons of the chapter.

## 18.1 What has to fit together

Three conflicts appear as soon as the pieces meet:

1. **One hook per coroutine.** The sandbox's budget (Chapter 11) and the sampling profiler (Chapter 6) both use `debug.sethook`, and a coroutine has exactly one hook. Installing the profiler's hook would silently remove the budget. The runtime therefore installs a single *meter* function on every script coroutine that does both jobs: it charges the running script's budget and, while a profile is being taken, records a sample.
2. **Tasks versus sandboxed chunks.** Chapter 11's `box.run` runs a chunk to completion in its own coroutine and treats a top-level yield as an error, while the scheduler's tasks yield all the time. The runtime creates task coroutines itself and attaches the meter to each, so every task is budgeted whether it is running, waiting for time or waiting for a signal.
3. **Reloading code that lives in coroutines.** Chapter 10 reloaded modules whose `update` function was called each frame. A task's code is suspended in the middle of a function, which cannot be swapped. The runtime keeps all entity state in the entity table passed to `start(self)`; a reload closes the script's old coroutines (running their `<close>` variables, Section 14.3) and starts new ones with the same tables, so the state survives and only the code changes.

## 18.2 The runtime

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

## 18.3 A session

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

## 18.4 The test suite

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

## 18.5 Connecting the C host

The runtime is pure Lua, so it slots into Chapter 10's host in place of `boot.lua`. The host keeps its jobs: it creates the state with the counting allocator (the memory limit that Lua code cannot enforce, Section 11.7), installs the warning function, loads `lantern.runtime` as text, and each frame calls `rt:update(dt)` through `call_boot`. File timestamps trigger `rt:reload(name)`, and console input from the game's debug overlay goes to `rt:command(line)`. On LuaJIT, the host would also call `jit.off` on script chunks, since compiled traces skip the meter (Section 11.6); the runtime itself uses `table.pack` and `coroutine.close`, which LuaJIT lacks, so a LuaJIT port also needs the compatibility changes of Section 17.5.

## 18.6 What a production version adds

Lantern is deliberately small. A production runtime built on the same structure would add:

- **The rest of Chapter 11's hardening:** the locked and guarded string metatable (scripts here can still call `("x"):rep(n)` through it), a size limit on strings, and the allocator limit from the host.
- **Per-script memory accounting**, by switching the allocator's owner around each resume, or by giving untrusted mods their own states (Section 11.7).
- **Persistence:** observing proxies (Section 12.3) on entity tables, so that a save writes only what changed, and a serializer generated from a schema (Section 12.4).
- **A binary heap for sleeping tasks** (Section 14.2) instead of scanning every task each frame; the scan is fine for hundreds of tasks and too slow for tens of thousands.
- **Collector tuning** for the frame budget (Section 5.7), measured with the profilers from Chapter 6.
- **Documentation for script authors**, generated from the API table, and a deprecation path for API changes (Section 15.6).

## 18.7 Summary

Assembling Lantern showed that the pieces of a scripting runtime interact in ways that unit-sized examples hide. A coroutine has one hook, so budgeting and profiling share a single meter. Sandboxed chunks and scheduled tasks need a runtime that creates and meters task coroutines itself. Hot reloading code that is suspended inside coroutines works when state lives in entity tables and reloads restart tasks. The result runs untrusted scripts under per-frame budgets, reloads them safely, profiles them per script, drives them with designer-written rules, and is covered by tests that need no host.

## Exercises

1. Replace the task scan in `update` with the binary heap from Chapter 14, and measure the frame time with 10,000 waiting tasks before and after.
2. Add `lock_strings` and the size-checked `string.rep` from Chapter 11 to the runtime, and add a test proving that `("x"):rep(2^28)` is refused.
3. Give each script a memory budget by wrapping the host's allocator so that it charges the script being resumed (the runtime can tell the host through a C function before and after each resume), and quarantine scripts that exceed it.
4. Add a `save` console command that serializes every entity table with a generated encoder (Section 12.4) and a `load` command that restores them and restarts the tasks.
5. Port the runtime to LuaJIT using the compatibility module from Chapter 17, turn off compilation for script chunks, and run the test suite on both LuaJIT and Lua 5.4.
