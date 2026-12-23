# Chapter 11: Sandboxing and Security


Lantern's per-script environments (Chapter 10) stop accidents. This chapter is about stopping people: mod authors, players who upload levels, customers who write rules for a server, anyone whose code you run but do not trust. Lua is unusually good at this, because a chunk can see only what you put in its environment, but "unusually good" is not "automatic". This chapter builds a sandbox, throws a set of real attacks at a naive version and a hardened one, and is honest about the limits that no amount of Lua code can remove.

## 11.1 Start with a threat model

A sandbox is only as good as the list of things it is meant to prevent. Write that list down first. For untrusted scripts it usually reads:

1. **Escape.** Reaching the file system, the network, the process (`os.execute`, `io.open`, `require` of a C module, `package.loadlib`), or the host's own private data.
2. **Tampering.** Changing shared state that other scripts or the host rely on: library functions, metatables, the host's tables.
3. **Exhaustion.** Hanging the host with a loop, or exhausting memory, so that everything else stops.
4. **Crashing.** Making the interpreter itself fail, for instance with malformed bytecode.
5. **Information leaks.** Reading what other tenants or the host hold.

And it states what is *not* in scope. A Lua sandbox in a game protects the game from mods; it is not, on its own, a boundary that protects a server from a determined attacker with a zero-day. Section 11.8 returns to that.

## 11.2 The environment is the first wall

Every chunk resolves free names through its `_ENV` (Section 3.4), and `load` lets you choose that table. A sandbox's environment is a **whitelist**: start from an empty table and add what scripts need. Never start from `_G` and remove things; you will forget one, and the next Lua release may add another.

What to leave out, and why:

| Leave out | Why |
|---|---|
| `load`, `loadstring`, `dofile`, `loadfile`, `require`, `package` | Load code with a different environment, from files, or native modules |
| `io`, most of `os` | Files, processes, environment variables, `os.exit` |
| `debug` | Reads and writes locals, upvalues and metatables anywhere; removes hooks |
| `collectgarbage` | Can stop the collector, or force expensive full collections |
| `string.dump` | Not dangerous alone, but bytecode should never cross the boundary |
| `getmetatable` on strings, raw `setmetatable` | Shared string metatable; finalizers (Section 11.5) |
| `ffi`, `jit`, `newproxy` (LuaJIT) | Raw memory access, JIT control, userdata with finalizers |

What scripts usually need: `assert`, `error`, `ipairs`, `pairs`, `next`, `select`, `type`, `tonumber`, `tostring`, the raw access functions, and **copies** of `math`, `string`, `table` and `utf8`. The copies matter: if the environment held the real `string` table, a script could write `string.format = evil`, and every other script and the host would call it.

## 11.3 Text only

Always load untrusted code with mode `"t"`. The manual is explicit that Lua does not check the consistency of binary chunks and that maliciously crafted binary chunks can crash the interpreter. Text is checked by the parser; bytecode is trusted by the VM. A `"t"` mode costs nothing and removes a whole class of attack.

## 11.4 A sandbox in Lua

Here is the sandbox. It has a `naive` switch so that we can compare the obvious version (an environment and a count hook) with a hardened one; everything inside `if not naive` is a fix for an attack in the next section.

```lua
-- sandbox.lua: run untrusted Lua source with a whitelist environment and
-- budgets for instructions, CPU time and (approximately) memory.
local sandbox = {}
local unpack = table.unpack or unpack
local pack = table.pack or function(...) return { n = select("#", ...), ... } end

-- The error value used to stop a script. A private table, so a script
-- cannot raise it itself or mistake it for one of its own errors.
local EXCEEDED = setmetatable({}, { __tostring = function() return "budget exceeded" end })

local function copy(t)
  local c = {}
  for k, v in pairs(t or {}) do c[k] = v end
  return c
end

-- One call to string.rep can allocate gigabytes before any hook runs.
local MAX_STRING = 1024 * 1024
local rep = string.rep
local function s_rep(s, n, sep)
  local size = #s * n + (sep and #sep * (n - 1) or 0)
  if size > MAX_STRING then error("string.rep result too large", 2) end
  return rep(s, n, sep)
end

-- Every string in the state shares one metatable, whose __index is the real
-- string library: ("x"):rep(n) reaches string.rep through it, whatever the
-- environment holds. Point it at a guarded copy, and lock it so that
-- getmetatable("") cannot hand a script the table. This affects the host's
-- method calls on strings too (s:rep), not its calls through string.rep.
local locked = false
local function lock_strings()
  if locked then return end
  local mt = getmetatable("")
  local guarded = copy(string)
  guarded.rep, guarded.dump = s_rep, nil
  mt.__index = guarded
  mt.__metatable = false
  locked = true
end

function sandbox.new(opts)
  opts = opts or {}
  local naive = opts.naive                  -- true: the obvious, leaky version
  local max_ops = opts.instructions or 1e6
  local max_time = opts.seconds or 1
  local max_kb = opts.memory_kb or 16 * 1024
  local STEP = 1000                          -- check every 1000 VM instructions

  local box = { used = 0 }
  local start, base_kb, exceeded

  local function hook()
    box.used = box.used + STEP
    if exceeded then
      if not naive then error(EXCEEDED, 0) end -- hardened: fires at every check
      return                                   -- naive: one error, then nothing
    end
    if box.used > max_ops then exceeded = "instructions"
    elseif os.clock() - start > max_time then exceeded = "time"
    elseif collectgarbage("count") - base_kb > max_kb then exceeded = "memory" end
    if exceeded then error(EXCEEDED, 0) end
  end

  -- Once a budget is exceeded, catching the error must not help.
  local function rethrow(ok, ...)
    if not ok and exceeded then error(EXCEEDED, 0) end
    return ok, ...
  end
  local function s_pcall(f, ...) return rethrow(pcall(f, ...)) end
  local function s_xpcall(f, h, ...) return rethrow(xpcall(f, h, ...)) end

  -- Hooks belong to one coroutine, so every new coroutine gets the hook too.
  local function s_create(f)
    local co = coroutine.create(f)
    debug.sethook(co, hook, "", STEP)
    return co
  end
  local function s_resume(co, ...) return rethrow(coroutine.resume(co, ...)) end
  local function s_wrap(f)
    local co = s_create(f)
    return function(...)
      local r = pack(s_resume(co, ...))
      if not r[1] then error(r[2], 0) end
      return unpack(r, 2, r.n)
    end
  end

  -- Finalizers run with hooks disabled, so no script may create one.
  local function s_setmetatable(t, mt)
    if type(mt) == "table" and rawget(mt, "__gc") ~= nil then
      error("finalizers (__gc) are not allowed", 2)
    end
    return setmetatable(t, mt)
  end

  local env = {
    assert = assert, error = error, ipairs = ipairs, next = next, pairs = pairs,
    print = opts.print or print, select = select, tonumber = tonumber,
    tostring = tostring, type = type, rawequal = rawequal, rawget = rawget,
    rawlen = rawlen, rawset = rawset, getmetatable = getmetatable,
    math = copy(math), string = copy(string), table = copy(table), utf8 = copy(utf8),
    os = { clock = os.clock, time = os.time, difftime = os.difftime },
  }
  env.string.dump = nil
  env._G = env
  if naive then
    env.pcall, env.xpcall, env.setmetatable = pcall, xpcall, setmetatable
    env.coroutine = copy(coroutine)
  else
    env.pcall, env.xpcall, env.setmetatable = s_pcall, s_xpcall, s_setmetatable
    env.string.rep = s_rep
    env.coroutine = { create = s_create, resume = s_resume, wrap = s_wrap,
                      yield = coroutine.yield, status = coroutine.status,
                      running = coroutine.running, isyieldable = coroutine.isyieldable }
    lock_strings()
  end

  -- Run one script. Returns true plus its results, or false plus a message.
  function box.run(code, name)
    local chunk, err = load(code, "=" .. (name or "script"), "t", env)  -- text only
    if not chunk then return false, err end
    if jit then jit.off(chunk, true) end    -- LuaJIT: compiled code skips count hooks
    box.used, exceeded = 0, nil
    start, base_kb = os.clock(), collectgarbage("count")
    local co = coroutine.create(chunk)
    debug.sethook(co, hook, "", STEP)
    local r = pack(coroutine.resume(co))
    if not r[1] then
      if exceeded then return false, exceeded .. " budget exceeded" end
      local e = r[2]
      if naive or type(e) == "string" then return false, tostring(e) end
      -- Never call tostring on a script's error object: its __tostring would
      -- run script code in the host, outside every budget.
      return false, "script raised a " .. type(e) .. " as an error"
    end
    if coroutine.status(co) ~= "dead" then return false, "script yielded at top level" end
    return unpack(r, 1, r.n)
  end

  return box
end

return sandbox
```

The core idea is a **count hook**: `debug.sethook(co, hook, "", 1000)` makes Lua call `hook` every 1,000 VM instructions in coroutine `co`. The hook adds up the instructions, checks the clock and the heap, and raises an error when a budget is exceeded. The script runs in its own coroutine, so the hook is attached to it alone and the host's own code is never slowed down.

## 11.5 Ten attacks

The same hostile scripts run against both versions, with a budget of a million instructions, one second and 16 MB:

```lua
-- attacks.lua: the same hostile scripts against a naive and a hardened sandbox.
package.path = "./?.lua;" .. package.path
local sandbox = require("sandbox")
local string_mt, real_upper = getmetatable(""), string.upper  -- to undo damage

local attacks = {
  { "loop",         "while true do end" },
  { "catch_retry",  "for i = 1, 300 do pcall(function() for j = 1, 1e5 do end end) end" },
  { "coroutine",    "coroutine.wrap(function() for j = 1, 3e7 do end end)()" },
  { "finalizer",    "setmetatable({}, { __gc = function() for j = 1, 3e7 do end end })" },
  { "big_string",   "local s = string.rep('x', 2^28)" },
  { "method_rep",   "local s = ('x'):rep(2^28)" },
  { "string_mt",    "getmetatable('').__index.upper = function() return 'pwned' end" },
  { "error_obj",    "error(setmetatable({}, { __tostring = function()\n" ..
                    "  for j = 1, 3e7 do end return 'gotcha' end }))" },
  { "os_execute",   "os.execute('echo hello')" },
  { "bytecode",     string.dump(function() return 1 end) },
}

for _, mode in ipairs({ "naive", "hardened" }) do
  print(("-- %s sandbox (budget: 1e6 instructions, 1 s, 16 MB)"):format(mode))
  local box = sandbox.new({ naive = mode == "naive", instructions = 1e6 })
  for _, a in ipairs(attacks) do
    local t0 = os.clock()
    local ok, err = box.run(a[2], a[1])
    collectgarbage()                         -- finalizers would run here, in the host
    local msg = ok and "finished" or err:gsub("^%S+:%d+: ", "")
    print(("%-12s %-46s %5.1fM instr %5.2f s"):format(
      a[1], msg:sub(1, 46), box.used / 1e6, os.clock() - t0))
  end
  print("host check: ('abc'):upper() = " .. ("abc"):upper())
  string_mt.__index.upper = real_upper            -- undo any damage before the next run
end
```

Output:

```text
-- naive sandbox (budget: 1e6 instructions, 1 s, 16 MB)
loop         instructions budget exceeded                     1.0M instr  0.00 s
catch_retry  finished                                        30.3M instr  0.14 s
coroutine    finished                                         0.0M instr  0.13 s
finalizer    finished                                         0.0M instr  0.10 s
big_string   finished                                         0.0M instr  1.15 s
method_rep   finished                                         0.0M instr  1.13 s
string_mt    finished                                         0.0M instr  0.00 s
error_obj    gotcha                                           0.0M instr  0.10 s
os_execute   attempt to call a nil value (field 'execute')    0.0M instr  0.00 s
bytecode     attempt to load a binary chunk (mode is 't')     0.0M instr  0.00 s
host check: ('abc'):upper() = pwned
-- hardened sandbox (budget: 1e6 instructions, 1 s, 16 MB)
loop         instructions budget exceeded                     1.0M instr  0.00 s
catch_retry  instructions budget exceeded                     1.0M instr  0.01 s
coroutine    instructions budget exceeded                     1.0M instr  0.01 s
finalizer    finalizers (__gc) are not allowed                0.0M instr  0.00 s
big_string   string.rep result too large                      0.0M instr  0.00 s
method_rep   string.rep result too large                      0.0M instr  0.00 s
string_mt    attempt to index a boolean value                 0.0M instr  0.00 s
error_obj    script raised a table as an error                0.0M instr  0.00 s
os_execute   attempt to call a nil value (field 'execute')    0.0M instr  0.00 s
bytecode     attempt to load a binary chunk (mode is 't')     0.0M instr  0.00 s
host check: ('abc'):upper() = ABC
```

Times vary from run to run; the pattern does not. Row by row:

- **loop.** Both versions stop a plain infinite loop at the budget. This is where most sandboxes stop testing.
- **catch_retry.** The naive hook raises its error once. The script catches it with `pcall` and carries on: 30 million instructions on a budget of one million. The hardened hook is **sticky** (once a budget is exceeded, every later check raises again), and the sandbox's `pcall`, `xpcall` and `coroutine.resume` re-raise the stop whatever the script does with it. The error value is a private table, so a script cannot fake or recognise it.
- **coroutine.** Hooks belong to a coroutine. In PUC Lua, `debug.sethook` sets the hook of one coroutine only, and the debug library keeps hook functions in a table keyed by coroutine, so a coroutine the script creates runs with no budget at all (0.0M instructions counted). The hardened `coroutine.create` attaches the hook to every coroutine a script makes. (LuaJIT has one hook for the whole state, so its naive version catches this one; the next row is different there too.)
- **finalizer.** Lua runs `__gc` metamethods with hooks disabled, and it runs them at a time of the collector's choosing, usually in the host's code. The loop ran during the host's `collectgarbage()` and nobody counted it; an infinite loop there would hang the host for good. The hardened `setmetatable` refuses metatables with a `__gc` field. (Checking at `setmetatable` time is enough: Lua marks an object for finalization only if its metatable has `__gc` when it is set.)
- **big_string.** `string.rep('x', 2^28)` is one VM instruction that allocates 256 MB inside a C function; the hook gets no chance to look until it has returned. The hardened sandbox replaces `string.rep` with a size-checked version. `table.concat` and `string.format` with huge widths are the same kind of risk; the general answer is the allocator limit from Chapter 10.
- **method_rep.** The subtle one. `('x'):rep(n)` does not use the environment's `string` table at all: method calls on strings go through the **string metatable**, whose `__index` is the real string library, shared by the whole state. The hardened sandbox points that `__index` at a guarded copy, once, for everyone.
- **string_mt.** The same shared metatable lets a naive script replace `upper` for every string in the program; the host's own `('abc'):upper()` returned `pwned` afterwards. Setting the metatable's `__metatable` field to `false` makes `getmetatable('')` return `false`, so scripts cannot reach it.
- **error_obj.** A script can raise any value as an error, including a table with a `__tostring` metamethod. The naive host called `tostring` on it to log the message, which ran the script's code in the host, outside every budget. The hardened host never calls `tostring` on a non-string error.

`os.execute` and the bytecode chunk fail in both versions, because the environment has no `os.execute` and both load with mode `"t"`.

On LuaJIT and Lua 5.5 the hardened column is the same (LuaJIT's error messages are worded differently). Each of these holes is easy to leave open, and the naive column shows what happens when one is.

## 11.6 What a hook cannot do

Three limits are built into how hooks work, and no Lua code can remove them.

**A C function is atomic.** The hook runs between VM instructions. Inside `string.find`, `table.sort` or `string.rep`, there are no VM instructions. Lua patterns cannot nest quantifiers, so they avoid the catastrophic backtracking of full regular expressions, but each `-` or `*` in a pattern multiplies the work. `.-.-.-b` against a 300-character string with no `b` takes seconds:

```lua
-- c_atomic.lua: a hook cannot interrupt a C function. The time budget is
-- 0.2 s, but the next check only runs after string.find has returned.
package.path = "./?.lua;" .. package.path
local box = require("sandbox").new({ seconds = 0.2 })
local t0 = os.clock()
local ok, err = box.run([[
  local r = string.find(string.rep('a', 300), '.-.-.-b')   -- no match, slowly
  for i = 1, 10000 do end                                  -- a little more Lua
  return r
]], "pattern")
print(ok, err, ("stopped after %.1f s"):format(os.clock() - t0))
```

Output:

```text
false	time budget exceeded	stopped after 2.5 s
```

The time budget was 0.2 s; the script was stopped after 2.5 s, at the first check after `string.find` returned. The defences are to cap input sizes before they reach C functions (as `s_rep` does), to remove or wrap functions with super-linear cost (`string.find`, `string.match`, `string.gsub` and `string.gmatch` with patterns, `table.sort` with a comparison function that does work), and in the end to run untrusted code where the host can kill it (Section 11.8).

**LuaJIT does not run count hooks in compiled code.** A trace is machine code; it contains no hook checks:

```lua
-- jit_hooks.lua: LuaJIT does not run count hooks inside compiled traces.
local function spin(n) local x = 0; for i = 1, n do x = x + i end; return x end
local fired = 0
debug.sethook(function() fired = fired + 1 end, "", 1000)
spin(1e7)
print("JIT on:  hook fired " .. fired .. " times for 10M iterations")
fired = 0
jit.off(spin)            -- or jit.off(chunk, true) for a whole script
spin(1e7)
print("JIT off: hook fired " .. fired .. " times for 10M iterations")
debug.sethook()
```

Output:

```text
JIT on:  hook fired 0 times for 10M iterations
JIT off: hook fired 20000 times for 10M iterations
```

The sandbox therefore calls `jit.off(chunk, true)`, which turns off compilation for the chunk and every function nested in it. Untrusted code runs in LuaJIT's interpreter, which is still fast, and the budget works. Never give scripts the `jit` module, or they can turn compilation back on.

**Hooks are switched off in finalizers**, as the attack table showed. The defence is not to let scripts create finalizers at all.

## 11.7 Memory

A hook that checks `collectgarbage("count")` measures the *whole* state, the host included, and only every thousand instructions; a single C call can allocate far more than the budget between two checks. It is a useful early warning and a poor limit. The hard limit is the counting allocator from Section 10.6: it refuses the allocation itself, inside `string.rep` or anywhere else, and Lua turns that into an ordinary error. If several untrusted tenants share a host, give each its **own state** with its own allocator budget. Then one tenant's memory cannot be attributed to another, a full collection in one does not pause the others, and nothing one tenant does to a shared metatable can reach the next.

## 11.8 Defence in depth

A Lua sandbox stops scripts from using Lua's own features against you. It does not protect against bugs in Lua itself, in your bindings or in the operating system. The Lua team's bug list (lua.org/bugs.html) records the bugs fixed in each release, including crashes and read overflows; a security boundary built on an outdated interpreter inherits them. In order of strength:

1. **A minimal API.** Every C function you expose is attack surface. Validate every argument with `luaL_check*`, never accept or return raw pointers, and design for hostile callers (Section 10.7).
2. **Text only, whitelist environment, guarded shared metatables, budgets.** This chapter.
3. **One state per tenant**, with an allocator limit.
4. **Stay current** with Lua releases and their bug fixes.
5. **Process isolation.** For code from strangers on a server, run the interpreter in a separate process with operating-system limits (CPU time, memory, no network, a restricted file system, seccomp or a container). The host can then kill a runaway process outright, which no hook can guarantee.

For a game's mods, levels 1 to 4 are normally enough, because the attacker gains little. For a service that runs code from anyone on the internet, level 5 is not optional.

## 11.9 Common mistakes

- **A blacklist.** Starting from `_G` and removing dangerous names; you will miss one.
- **Sharing real library tables.** Scripts can replace functions that the host and other scripts use.
- **Forgetting the string metatable.** It reaches the real `string` library whatever the environment holds.
- **A one-shot timeout error.** Scripts catch it with `pcall` and keep running.
- **Setting the hook only on the main coroutine.** New coroutines run unbudgeted.
- **Allowing `__gc`.** Finalizers run without hooks, in the host.
- **Calling `tostring` on script errors.** A `__tostring` metamethod runs script code in the host.
- **Trusting hooks to interrupt C functions,** or JIT-compiled code on LuaJIT.
- **Loading bytecode** from anyone you do not trust.
- **Treating a Lua sandbox as a complete security boundary** for internet-facing services.

## 11.10 Summary

Sandboxing in Lua starts with a whitelist environment of copied library tables and text-only loading. Budgets come from a count hook, which must be sticky, must survive `pcall`, `xpcall` and `coroutine.resume`, must be attached to every coroutine, and must be backed by refusing finalizers, by never calling `tostring` on script errors, by guarding and locking the shared string metatable, and by capping the inputs of expensive C functions. Hooks cannot interrupt C functions, do not run in LuaJIT's compiled traces (so turn the JIT off for untrusted code) and do not run in finalizers. Memory needs an allocator limit, ideally per tenant state, and code from strangers needs process isolation as well.

## Exercises

1. Add a `max_output` option to the sandbox: a `print` replacement that counts the bytes a script prints and raises the sticky stop when the limit is passed.
2. Make the sandbox's pattern functions safe: wrap `string.find`, `string.match`, `string.gmatch` and `string.gsub` so that they refuse subject strings longer than 10,000 bytes and patterns with more than three `-` or `*` quantifiers. Show that `c_atomic.lua` is now stopped at once.
3. Write a test that proves that a script cannot modify any table reachable from another script's environment, by running two scripts in two sandboxes and having the first try to change everything it can reach.
4. Implement the instruction budget in C instead, with `lua_sethook` on a thread created for each script, so that the `debug` library need not be loaded in the state at all. Which of the ten attacks does that change?
5. The sandbox gives scripts `getmetatable`, `rawget` and `rawset`. Explain why each is safe once the string metatable is locked, or find an attack that proves it is not.
