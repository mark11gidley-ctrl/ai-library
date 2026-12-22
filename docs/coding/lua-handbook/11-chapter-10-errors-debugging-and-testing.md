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

## 10.9 Summary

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
