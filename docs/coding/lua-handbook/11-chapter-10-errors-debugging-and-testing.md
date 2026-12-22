# Chapter 10: Errors, Debugging and Testing


Things go wrong: files are missing, input is malformed, code has bugs. Lua gives you two ways to report failure, raising errors and returning `nil` plus a message, and tools to catch errors, inspect the call stack and test your code. This chapter shows when to use which, and how to build a simple but serious test setup.

## 10.1 Raising errors

`error(value, level)` raises an error. The value is usually a string, but it can be any value, including a table carrying structured information. For a string, the optional `level` controls the position information added to the message: `1` (the default) points at the function that called `error`, `2` at its caller, and `0` adds no position.

`assert(v, message)` raises an error with `message` if `v` is false or `nil`, and otherwise returns all its arguments, which makes it handy for wrapping calls that follow the `nil, err` convention:

```lua
local function check_hp(hp)
  if type(hp) ~= "number" then
    error("hp must be a number, got " .. type(hp), 2)
  end
  return hp
end

print(pcall(check_hp, 10))
local ok, msg = pcall(check_hp, "ten")
print(ok, (msg:gsub("^.-:%d+: ", "")))
print(pcall(assert, false, "assertion message"))
print(select("#", assert(1, 2, 3)))
```

Output:

```text
true	10
false	hp must be a number, got string
false	assertion message
3
```

## 10.2 Catching errors: pcall and xpcall

`pcall(f, ...)` calls `f` in *protected mode*. If `f` succeeds, `pcall` returns `true` followed by `f`'s results. If `f` raises an error, `pcall` returns `false` and the error value. `xpcall(f, handler, ...)` does the same but calls `handler` with the error *before* the stack unwinds, which is the moment to capture a traceback:

```lua
local function inner() local t = nil; return t.field end
local function outer() return inner() end

local ok, err = pcall(outer)
print(ok, (err:gsub("^.-:%d+: ", "")))

local ok2, trace = xpcall(outer, function(e)
  return debug.traceback("caught: " .. tostring(e):gsub("^.-:%d+: ", ""), 1)
end)
print(ok2, trace:match("^[^\n]*"))     -- first line of the traceback
print(trace:find("stack traceback:", 1, true) ~= nil)
```

Output:

```text
false	attempt to index a nil value (local 't')
false	caught: attempt to index a nil value (local 't')
true
```

Lua's error messages name the variable involved, as in "(local 't')", "(field 'pos')" or "(global 'pritn')", which makes most errors quick to locate.

## 10.3 Error objects

Errors do not have to be strings. Raising a table lets the catcher inspect the error without parsing text:

```lua
local function load_level(name)
  if name ~= "cellar" then
    error({ code = "ENOENT", level = name }, 0)
  end
  return { name = name }
end

local ok, e = pcall(load_level, "attic")
if not ok and type(e) == "table" and e.code == "ENOENT" then
  print("missing level: " .. e.level)
end
```

Output:

```text
missing level: attic
```

Give error tables a `__tostring` metamethod so they still print sensibly when nobody catches them.

## 10.4 Which style to use

| Situation | Style |
| --- | --- |
| A programming mistake: wrong argument type, impossible state | `error` / `assert` |
| An expected failure the caller should handle: file not found, parse failure | return `nil, message` |
| A deep failure that must abort a whole operation | `error`, caught by `pcall` at the operation boundary |

The standard library follows this split. `io.open` returns `nil, message` for a missing file, while `string.rep({}, 2)`, called with a table where a string belongs, raises an error. A useful rule: code that *uses* a library should not need `pcall` for normal operation.

```lua
local f, err = io.open("/no/such/file.txt")
print(f, err ~= nil)
```

Output:

```text
nil	true
```

## 10.5 The debug library

The `debug` library gives access to the interpreter's internals. It is meant for debuggers and tools, not for normal program logic, and many sandboxes remove it. The parts you will use most:

- `debug.traceback(msg, level)` returns a stack trace as a string.
- `debug.getinfo(f or level, what)` returns information about a function: source file, line numbers, name, number of parameters.
- `debug.getlocal(level, n)` and `debug.getupvalue(f, n)` read local variables and upvalues by index.
- `debug.sethook(f, mask, count)` calls `f` on every call, return, line or N instructions. It is the basis of profilers, coverage tools and instruction limits (Chapter 16).

```lua
local function where()
  local info = debug.getinfo(2, "Sl")   -- the caller: source and current line
  return info.short_src ~= nil, info.currentline > 0
end
print(where())

local function adder(a, b) return a + b end
local info = debug.getinfo(adder, "u")
print(info.nparams, info.isvararg)

local count = 0
debug.sethook(function() count = count + 1 end, "", 1000)   -- every 1000 instructions
for i = 1, 100000 do end
debug.sethook()                                            -- remove the hook
print(count > 0)
```

Output:

```text
true	true
2	false
true
```

## 10.6 Debugging techniques

- **Print debugging with structure.** Write a small `dump` function that prints tables recursively with sorted keys. It finds more bugs than any debugger.
- **Assert your assumptions.** `assert(target.hp >= 0, "negative hp")` turns a mysterious later failure into an immediate, labelled one.
- **Catch globals.** In Lua 5.5, global declarations make undeclared names a compile error. In 5.4, a strict-mode metatable on `_G` does the same at run time:

```lua
local function strict()
  setmetatable(_G, {
    __newindex = function(_, k) error("assignment to undeclared global '" .. tostring(k) .. "'", 2) end,
    __index = function(_, k) error("read of undeclared global '" .. tostring(k) .. "'", 2) end,
  })
end
strict()
local ok, err = pcall(function() return undefined_name end)
print((err:gsub("^.-:%d+: ", "")))
setmetatable(_G, nil)   -- remove strict mode again for the rest of the program
```

Output:

```text
read of undeclared global 'undefined_name'
```

- **Use a real debugger when needed.** The Local Lua Debugger extension for VS Code, and the debuggers in ZeroBrane Studio and IntelliJ's EmmyLua plugin, give breakpoints and stepping for standalone Lua and for LÖVE.

## 10.7 Testing

Tests are just code that calls your code and checks the results. A minimal framework fits in twenty lines, and building one is the best way to understand what bigger ones do:

```lua
-- file: tiny_test.lua
local T = { passed = 0, failed = 0, failures = {} }

function T.eq(actual, expected, label)
  if actual ~= expected then
    error(("%s: expected %s, got %s"):format(label or "eq", tostring(expected), tostring(actual)), 2)
  end
end

function T.raises(f, pattern)
  local ok, err = pcall(f)
  if ok then error("expected an error", 2) end
  if pattern and not tostring(err):find(pattern) then
    error("error '" .. tostring(err) .. "' does not match '" .. pattern .. "'", 2)
  end
end

function T.run(name, f)
  local ok, err = pcall(f)
  if ok then T.passed = T.passed + 1
  else
    T.failed = T.failed + 1
    T.failures[#T.failures + 1] = name .. ": " .. tostring(err):gsub("^.-:%d+: ", "")
  end
end

function T.report()
  for _, f in ipairs(T.failures) do print("FAIL " .. f) end
  print(("%d passed, %d failed"):format(T.passed, T.failed))
  return T.failed == 0
end

return T
```

For real projects, **busted** is the standard Lua test framework. It uses `describe`/`it` blocks, has rich assertions, spies and mocks, and runs from the command line. **luaunit** is a lighter single-file alternative. Both work with standalone Lua; for LÖVE games, run game logic tests outside the engine by keeping logic free of LÖVE calls.

## 10.8 Project: tests for Skirmish

The Skirmish modules from Chapter 9 get a test file. Because the game logic does not touch the screen or the keyboard, it is easy to test:

```lua
-- file: skirmish/vec2.lua
local Vec2 = {}
Vec2.__index = Vec2
setmetatable(Vec2, { __call = function(_, x, y) return setmetatable({ x = x, y = y }, Vec2) end })
function Vec2.__add(a, b) return Vec2(a.x + b.x, a.y + b.y) end
function Vec2.__sub(a, b) return Vec2(a.x - b.x, a.y - b.y) end
function Vec2.__eq(a, b) return a.x == b.x and a.y == b.y end
function Vec2:dist(o) return math.max(math.abs(self.x - o.x), math.abs(self.y - o.y)) end
local function sign(n) return n > 0 and 1 or n < 0 and -1 or 0 end
function Vec2:step_towards(o) local d = o - self; return self + Vec2(sign(d.x), sign(d.y)) end
return Vec2
```

```lua
local T = require("tiny_test")
local V = require("skirmish.vec2")

T.run("vectors add", function()
  T.eq(V(1, 2) + V(3, 4), V(4, 6))
end)
T.run("chebyshev distance", function()
  T.eq(V(0, 0):dist(V(3, -5)), 5)
end)
T.run("step towards reaches the target", function()
  local p, target, steps = V(0, 0), V(3, 1), 0
  while p ~= target do p = p:step_towards(target); steps = steps + 1 end
  T.eq(steps, 3, "steps")
end)
T.run("deliberately failing test", function()
  T.eq(V(1, 1):dist(V(2, 2)), 2, "diagonal distance")
end)
T.run("bad input raises", function()
  T.raises(function() return V(1, 1) + 5 end, "index")
end)
T.report()
```

Output:

```text
FAIL deliberately failing test: diagonal distance: expected 2, got 1
4 passed, 1 failed
```

The deliberately failing test shows what a failure report looks like: the label, the expected value and the actual value. Delete it, and keep the rest running every time you change Skirmish.

## 10.9 Error boundaries in a game loop

In a game, one broken enemy script should not crash the whole game. The usual design is an *error boundary*: each independent piece of work (an entity's update, a mod's callback, a UI widget) runs inside `xpcall`, and a failure is logged with a traceback, then that piece is disabled while the rest carry on.

```lua
local entities = {
  { name = "Grub",  update = function(self) self.x = (self.x or 0) + 1 end },
  { name = "Bugsy", update = function(self) return self.target.x end },   -- target is nil
  { name = "Snag",  update = function(self) self.x = (self.x or 0) + 2 end },
}

local function handler(err)
  local tb = debug.traceback(tostring(err), 2)
  return { message = tostring(err), lines = select(2, tb:gsub("\n", "\n")) }
end

for frame = 1, 3 do
  for _, e in ipairs(entities) do
    if not e.disabled then
      local ok, info = xpcall(e.update, handler, e)
      if not ok then
        e.disabled = true
        print(("frame %d: %s disabled: %s"):format(frame, e.name,
          (info.message:gsub("^.-:%d+: ", ""))), info.lines > 0)
      end
    end
  end
end
print(entities[1].x, entities[2].disabled, entities[3].x)
```

Output:

```text
frame 1: Bugsy disabled: attempt to index a nil value (field 'target')	true
3	true	6
```

Three details matter:

- **Use `xpcall` with a handler, not `pcall`, when you want a traceback.** The handler runs *before* the stack unwinds, so `debug.traceback` can still see where the error happened. After `pcall` returns, that information is gone.
- **Keep the handler simple and safe.** An error inside the message handler is itself an error; Lua reports it as an error in error handling. Convert the message with `tostring`, because error values need not be strings.
- **Decide what "disabled" means for your game.** Removing the entity, freezing it, or replacing its script with a safe default are all reasonable. What matters is that the decision is made in one place.

## 10.10 Measuring performance

Guessing where a program is slow is usually wrong. Measure first. `os.clock()` returns processor time in seconds and is good enough for timing a function that runs for at least a few milliseconds:

```lua
local function time(label, f, n)
  local start = os.clock()
  for _ = 1, n do f() end
  local per_call = (os.clock() - start) / n
  return label, per_call >= 0
end

local parts = {}
for i = 1, 200 do parts[i] = tostring(i) end
print(time("concat with ..", function()
  local s = ""
  for i = 1, #parts do s = s .. parts[i] end
end, 200))
print(time("table.concat", function() local s = table.concat(parts) end, 200))
```

Output:

```text
concat with ..	true
table.concat	true
```

The listing prints only whether the measurement worked, because real timings depend on the machine; when you run it, print `per_call` itself. On the machine used for this book, `table.concat` was several times faster for 200 pieces, and the gap grows with the number of pieces.

For finding *which* function is slow, a sampling hook is the simplest profiler. `debug.sethook` with a count calls your function every n virtual machine instructions; recording the function running at that moment shows where time goes:

```lua
local samples = {}
local function sampler()
  local info = debug.getinfo(2, "Sn")
  local key = (info.name or "?") .. ":" .. info.linedefined
  samples[key] = (samples[key] or 0) + 1
end

local function slow() local s = 0; for i = 1, 200000 do s = s + i % 7 end; return s end
local function fast() local s = 0; for i = 1, 20000 do s = s + i end; return s end

debug.sethook(sampler, "", 1000)
slow(); fast()
debug.sethook()

local slow_n, fast_n = 0, 0
for k, n in pairs(samples) do
  if k:match("^slow") then slow_n = slow_n + n elseif k:match("^fast") then fast_n = fast_n + n end
end
print("slow sampled more often:", slow_n > fast_n * 3)
```

Output:

```text
slow sampled more often:	true
```

Hooks slow the program down, so turn them off for release builds. LuaJIT ignores count hooks inside compiled code, so profile with its own `-jp` option instead.

## 10.11 Debugging checklist

When something is wrong and the cause is not obvious, work through these in order:

| Step | Question | Tool |
| --- | --- | --- |
| 1 | What exactly is the error message, and which line? | read the first line of the traceback |
| 2 | Which value was `nil` or the wrong type? | the `(local 'x')` or `(field 'y')` part of the message |
| 3 | Where did that value come from? | `print` or a logger just before the line; `debug.traceback()` |
| 4 | Can you reproduce it in a small script? | copy the failing function and its inputs into a test |
| 5 | Is it timing or order related? | log the order of calls; check coroutine status |
| 6 | Does it happen on another Lua version? | run under 5.4 and 5.5; differences point at `#` on holes or float printing |
| 7 | Is it fixed, and will it stay fixed? | add a test that failed before the fix |

## 10.12 Summary

- Raise errors with `error` and `assert`; catch them with `pcall` and `xpcall`.
- Use `nil, message` for expected failures, errors for programming mistakes.
- Error values can be tables; give them `__tostring`.
- `xpcall` with `debug.traceback` captures where an error happened.
- Keep game logic free of engine calls so you can test it with a tiny framework or busted.

## Exercises

1. Write `safe_divide(a, b)` that returns `nil, "division by zero"` for `b == 0`, and a wrapper that turns that into an error with `assert`.
2. Write `try(f, catch, finally)` built on `pcall`, where `finally` always runs.
3. Write a `dump(t)` function that prints nested tables with sorted keys and indentation, and handles cycles.
4. Use `debug.sethook` with a count to abort any function that runs more than one million instructions, and test it on an infinite loop.
5. Add tests for `Arena:nearest_enemy` and `Arena:winner` to the Skirmish test file.
6. Write `guard(name, f, max_failures)` that returns a wrapped function which catches errors, logs each with the name, and stops calling `f` after `max_failures` failures, returning `nil` from then on.
7. Turn the sampling profiler of Section 10.10 into `profile(f)`, which runs `f` and returns a list of function names sorted by sample count.
