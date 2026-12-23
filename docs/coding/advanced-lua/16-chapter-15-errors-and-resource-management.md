# Chapter 15: Errors and Resource Management


Large programs fail in ordinary ways all the time: a missing file, a malformed level, a script with a bug, a network that does not answer. What separates robust Lua code from fragile code is not the absence of errors but a clear policy for them: which failures are raised and which are returned, what an error carries, where it says it happened, and what happens to files, locks and half-finished changes on the way out. This chapter covers each, ending with Lua 5.4's to-be-closed variables, which make cleanup deterministic, and its warning system.

## 15.1 Where an error says it happened

`error(msg, level)` adds position information to string messages. Level 1 (the default) names the line that called `error`; level 2 names the caller of the function that called `error`, which is what a library function checking its arguments wants; level 0 adds nothing:

```lua
-- levels.lua: where an error says it happened, and what error objects carry.
local function check_hp(hp)
  if type(hp) ~= "number" then
    error("hp must be a number", 2)              -- blame the caller's line
  end
  return hp
end

local function spawn(def)
  local hp = check_hp(def.hp)                           -- level 2 points here
  return hp
end
local function spawn_tail(def) return check_hp(def.hp) end  -- a tail call

print(pcall(spawn, { hp = "lots" }))
print(pcall(spawn_tail, { hp = "lots" }))               -- the caller's frame is gone
print(pcall(error, "no position", 0))                   -- level 0: none added
print(pcall(function() error("default level 1") end))   -- level 1: error's own line

-- Tables as error objects: no position is added, but fields survive.
local NotFound = { __tostring = function(e) return e.kind .. ": " .. e.path end }
local ok, err = pcall(function()
  error(setmetatable({ kind = "not_found", path = "levels/7.lua", code = 404 }, NotFound))
end)
print(ok, type(err), err.code, tostring(err))

-- assert passes a non-string message through unchanged.
ok, err = pcall(assert, false, { code = 500 })
print(ok, type(err), err.code)
```

Output:

```text
false	levels.lua:10: hp must be a number
false	hp must be a number
false	no position
false	levels.lua:18: default level 1
false	table	404	not_found: levels/7.lua
false	table	500
```

Three things to notice:

- **Level 2 blames the caller**: `check_hp`'s error points at line 10, in `spawn`, where the bad value came from.
- **A tail call destroys the frame level 2 would name.** `spawn_tail` returns `check_hp(...)` directly, so its frame is gone by the time `check_hp` runs, and the error has no position at all. If a function's errors must name a caller, do not reach it through a tail call.
- **Tables as error objects carry fields and get no position.** A structured error (`kind`, `path`, `code`) lets handlers decide what to do without parsing strings; give it `__tostring` so logs stay readable, and add a position field yourself if you need one. `assert` passes a non-string message through unchanged.

Lua 5.5 also defines what happens with `error(nil)`: the manual now says that Lua changes a nil error object into a string message, so handlers always receive a value (in 5.4, `pcall(error)` returns `false, nil`).

## 15.2 Message handlers

`pcall` returns after the stack has unwound, so it can only see the error object. `xpcall`'s message handler runs **before** unwinding, at the point of failure, so it can inspect the failing function's locals as well as build a traceback:

```lua
-- handler.lua: a message handler runs before the stack unwinds, so it can
-- look at the failing function's locals as well as build a traceback.
local function report(err)
  local lines = { "error: " .. tostring(err) }
  local info = debug.getinfo(2, "Sl")          -- level 2: the function that failed
  lines[#lines + 1] = ("  at %s:%d"):format(info.short_src, info.currentline)
  local i = 1
  while true do                                -- the failing frame's locals
    local name, value = debug.getlocal(2, i)
    if not name then break end
    if name:sub(1, 1) ~= "(" then              -- skip temporaries
      local shown = type(value) == "table" and ("table (name=%s)"):format(tostring(value.name))
                    or tostring(value)
      lines[#lines + 1] = ("  local %s = %s"):format(name, shown)
    end
    i = i + 1
  end
  return table.concat(lines, "\n")
end

local function damage(target, amount)
  local armour = target.armour or 0
  local dealt = amount - armour
  return target.hp - dealt                     -- target.hp is nil: arithmetic on nil
end

print(select(2, xpcall(damage, report, { name = "crate", armour = 2 }, 10)))
```

Output:

```text
error: handler.lua:24: attempt to perform arithmetic on a nil value (field 'hp')
  at handler.lua:24
  local target = table (name=crate)
  local amount = 10
  local armour = 2
  local dealt = 8
```

The handler uses `debug.getinfo(2)` for the failing frame (level 1 is the handler itself) and `debug.getlocal(2, i)` for its locals, skipping temporaries whose names start with `(`. A report like this, with the values that caused the failure, is worth more than any stack trace alone; Lantern logs it for every script error. Three rules for handlers:

1. **Keep them simple and safe.** If the handler itself raises an error, Lua gives up and returns `"error in error handling"`.
2. **Do not call `tostring` blindly** on error objects from untrusted code: a `__tostring` metamethod runs their code (Section 11.5). The handler above is for trusted code.
3. **Memory errors do not call the handler** (Section 10.6), so a report must not depend on it running.

## 15.3 Two protocols, and how to choose

Lua code uses two error protocols, and good libraries use both deliberately:

- **Return `nil` plus an error** for failures the caller should expect and handle: a file that does not exist, a malformed input, a lookup that finds nothing. `io.open` does this.
- **Raise an error** for programmer mistakes (a wrong argument type, a broken invariant) and for failures that the immediate caller cannot do anything about.

Errors also gain value when each layer adds what it knows. A low-level "No such file or directory" means nothing to a player; "the game could not start, because the level could not be loaded, because this file is missing" tells a developer exactly where to look:

```lua
-- chain.lua: two error protocols, converting between them, and wrapping
-- errors with context so the final message explains the whole story.
local Err = {}
Err.__tostring = function(e)
  local s = e.msg
  local cause = e.cause
  while cause do                                 -- walk the chain of causes
    if getmetatable(cause) == Err then
      s = s .. "\n  caused by: " .. cause.msg; cause = cause.cause
    else
      s = s .. "\n  caused by: " .. tostring(cause); cause = nil
    end
  end
  return s
end
local function wrap(cause, msg) return setmetatable({ msg = msg, cause = cause }, Err) end

-- Protocol 1: expected failures return nil plus an error (like io.open).
local function read_file(path)
  local f, err = io.open(path, "r")
  if not f then return nil, err end
  local text = f:read("a"); f:close()
  return text
end

local function load_level(path)
  local text, err = read_file(path)
  if not text then return nil, wrap(err, "cannot load level " .. path) end
  return text
end

-- Protocol 2: at the top, a failure the caller cannot handle is raised.
local function start_game()
  local level, err = load_level("levels/missing.lua")
  if not level then error(wrap(err, "the game could not start"), 0) end
end

-- Converting: try() turns a raised error into nil plus the error object.
local function try(f, ...)
  local r = table.pack(pcall(f, ...))
  if r[1] then return table.unpack(r, 2, r.n) end
  return nil, r[2]
end

local ok, err = try(start_game)
print(tostring(err))
```

Output:

```text
the game could not start
  caused by: cannot load level levels/missing.lua
  caused by: levels/missing.lua: No such file or directory
```

`wrap` keeps the original error as `cause`, so nothing is lost, and `__tostring` walks the chain. `try` converts a raised error back into the return protocol, which is useful at a boundary such as a script loader or a request handler. The rules: a library never prints errors and never calls `os.exit`; it returns or raises, and the application decides how to report.

## 15.4 To-be-closed variables

A local declared with `<close>` (Lua 5.4 and later) has its value's `__close` metamethod called when the variable goes out of scope, by any route. The rules, tested:

```lua
-- close.lua: exactly when to-be-closed variables are closed.
local log = {}
local function res(name, fail)
  return setmetatable({}, { __close = function(_, err)
    log[#log + 1] = name .. (err and ("(" .. tostring(err):gsub("^.-:%d+: ", "") .. ")") or "")
    if fail then error("close of " .. name .. " failed", 0) end
  end })
end
local function show(label, ...)
  print(("%-22s %-40s %s"):format(label, table.concat(log, " "), table.concat({ ... }, " ")))
  log = {}
end

do local a <close> = res("a"); local b <close> = res("b") end
show("end of block")

for i = 1, 3 do local r <close> = res("loop" .. i); if i == 2 then break end end
show("break")

local function early() local r <close> = res("r"); return "returned" end
show("return", early())

local ok, err = pcall(function() local r <close> = res("r"); error("boom") end)
show("error", tostring(ok), (err:gsub("^.-:%d+: ", "")))

ok, err = pcall(function()
  local a <close> = res("a")
  local b <close> = res("b", true)             -- this close fails
  local c <close> = res("c")
end)
show("failing __close", tostring(ok), err)

ok, err = pcall(function() local x <close> = nil; local f <close> = false end)
show("nil and false", tostring(ok))

ok, err = pcall(function() local t <close> = {} end)
show("no __close", tostring(ok), (err:gsub("^.-:%d+: ", "")))
```

Output:

```text
end of block           b a                                      
break                  loop1 loop2                              
return                 r                                        returned
error                  r(boom)                                  false boom
failing __close        c b a(close of b failed)                 false close of b failed
nil and false                                                   true
no __close                                                      false variable 't' got a non-closable value
```

- **Every exit closes**: the end of a block, `break`, `return`, and an error unwinding through a `pcall`. Variables close in reverse order of declaration.
- **`__close` receives the error** as its second argument when the scope exits because of an error, so cleanup can tell success from failure.
- **An error inside a `__close` does not stop the others.** In the `failing __close` case, `c` closed normally, `b`'s close failed, and `a` was still closed, receiving `b`'s error. The error from the close becomes the error of the whole scope.
- **`nil` and `false` are allowed** (nothing is closed), which makes optional resources easy. Any other value without `__close` is an error at the point of declaration.
- **The variable is constant**: assigning to it is a compile-time error.

The one important exception is coroutines (Section 14.3): a coroutine that fails, or that is suspended and never resumed, does not close its variables until `coroutine.close` is called.

## 15.5 Patterns: defer and transactions

Two small helpers cover most uses. `defer(f)` runs any cleanup code at scope exit. A transaction snapshot uses the error argument to choose between commit and rollback:

```lua
-- patterns.lua: defer and transactions built on to-be-closed variables.

-- defer(f): run f when the variable goes out of scope, however it leaves.
local function defer(f) return setmetatable({}, { __close = function(_, err) f(err) end }) end

-- A transaction on a table: changes are kept only if the scope ends without
-- an error. __close receives the error, so it can decide to roll back.
local function transaction(t)
  local saved = {}
  for k, v in pairs(t) do saved[k] = v end
  local tx = { committed = false }
  return setmetatable(tx, { __close = function(_, err)
    if err then                                   -- restore the snapshot
      for k in pairs(t) do t[k] = nil end
      for k, v in pairs(saved) do t[k] = v end
      print("  rolled back because: " .. tostring(err):gsub("^.-:%d+: ", ""))
    else
      print("  committed")
    end
  end })
end

local inventory = { gold = 100, potions = 2 }

local function buy(item, price)
  local _ <close> = transaction(inventory)
  local _ <close> = defer(function() print("  (shop closed)") end)
  inventory.gold = inventory.gold - price
  inventory[item] = (inventory[item] or 0) + 1
  if inventory.gold < 0 then error("not enough gold for " .. item) end
end

print("buy a sword for 60:"); print(pcall(buy, "sword", 60))
print("buy a shield for 80:"); print((pcall(buy, "shield", 80)))
print(("gold %d, sword %s, shield %s"):format(inventory.gold,
  tostring(inventory.sword), tostring(inventory.shield)))
```

Output:

```text
buy a sword for 60:
  (shop closed)
  committed
true
buy a shield for 80:
  (shop closed)
  rolled back because: not enough gold for shield
false
gold 40, sword 1, shield nil
```

The failed purchase changed `gold` and added a shield before discovering the problem; the transaction restored both, so the inventory is exactly as it was after the successful purchase. This is the pattern for any multi-step change that must be all or nothing: saving a game, applying an editor operation, moving an item between containers.

Use `<close>` for every resource with a release step: files (`local f <close> = assert(io.open(path))`; file handles have `__close` since 5.4), locks, temporary state changes, timers, and profiler sections. Keep `__gc` finalizers as a safety net for resources whose owner forgets (Section 5.6), never as the main mechanism.

## 15.6 Warnings

Lua 5.4 added `warn`, a channel for problems that should be seen but should not stop the program:

```lua
-- warnings.lua: warn() and what happens to errors in finalizers.
warn("@off")                                     -- start from a known state
warn("this warning is discarded")
warn("@on")                                      -- control message: switch on
warn("texture ", "missing: ", "bat.png")         -- pieces are concatenated

setmetatable({}, { __gc = function() error("finalizer failed") end })
collectgarbage()                                 -- the error becomes a warning
print("still running after the failed finalizer")
```

Output:

```text
still running after the failed finalizer
Lua warning: texture missing: bat.png
Lua warning: error in __gc (warnings.lua:7: finalizer failed)
```

- **`warn("@off")` and `warn("@on")`** are control messages that switch warnings off and on. The standalone `lua` program starts with them off (the `-W` option turns them on); a host chooses with `lua_setwarnf`, and on Lua 5.5 a state made by `luaL_newstate` starts with them on (Section 9.8).
- **Several arguments are concatenated** into one warning.
- **An error in a finalizer becomes a warning** instead of propagating, because a finalizer runs at an unpredictable point where raising an error would hit unrelated code. If warnings are off, the error is silently lost, which is why Lantern's host routes warnings into its log (Section 10.2).

Use `warn` for deprecations ("`spawn_at` is deprecated; use `spawn`"), fallbacks ("texture missing, using placeholder") and failed cleanup.

## 15.7 Common mistakes

- **Raising errors for expected failures**, forcing every caller into `pcall`, or returning `nil` for programmer errors, which then surface far from their cause.
- **Losing the cause** when converting an error into a friendlier message.
- **Tail calls from functions whose errors use level 2.**
- **String-matching error messages** to decide what to do. Use error objects with fields.
- **Cleanup that runs only on success**, because it was written after the code that can fail. Use `<close>`.
- **Relying on `__gc` to close files**, which happens whenever the collector gets round to it.
- **Leaving warnings off in a host**, so finalizer errors vanish.
- **Libraries that print or exit.**

## 15.8 Summary

Use `error(msg, 2)` to blame the caller, avoid tail calls where that matters, and use tables with `__tostring` for structured errors. Message handlers run before unwinding, so they can report the failing frame's locals. Return `nil` plus an error for expected failures, raise for mistakes, and wrap errors with context while keeping their causes. To-be-closed variables close on every exit, in reverse order, receive the error, keep closing when one close fails, and accept `nil` and `false`; they make `defer` and transactions a few lines each. Warnings carry problems that must be seen but must not stop the program, including errors in finalizers.

## Exercises

1. Extend `report` in `handler.lua` to include the upvalues of the failing function (`debug.getupvalue`) and to truncate long strings, and make it safe against a `__tostring` that raises an error.
2. Write `with_lock(lock, f)` that acquires a lock, runs `f` and always releases it, first with `pcall` and then with `<close>`. Which version still releases the lock if the release of a second resource inside `f` fails?
3. Make the transaction in `patterns.lua` work on nested tables by snapshotting them deeply, and show a rollback that restores a nested change.
4. Give `chain.lua`'s error objects a `code` field and write a handler that retries an operation three times for `"busy"` errors and gives up at once for all others.
5. Write a module that warns once, and only once, per deprecated function name, and test it with `lua_setwarnf`-style capture by replacing `warn` during the test.
