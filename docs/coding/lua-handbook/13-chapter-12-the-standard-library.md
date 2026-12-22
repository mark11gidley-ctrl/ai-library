# Chapter 12: The Standard Library


Lua's standard library is small on purpose. It covers what an embedded language needs everywhere, and leaves the rest to the host program or to libraries. This chapter tours the parts not yet covered in depth: `table`, `math`, `io`, `os`, `load` and friends, and the packing functions in `string`. It ends by giving Skirmish save files.

## 12.1 What is in the box

| Library | Main contents |
| --- | --- |
| basic | `print`, `type`, `pairs`, `ipairs`, `select`, `tostring`, `tonumber`, `error`, `pcall`, `assert`, `load`, `dofile`, `setmetatable`, `rawget`, `next`, `collectgarbage` |
| `string` | searching, patterns, formatting, `pack`/`unpack` (Chapter 6 and below) |
| `table` | `insert`, `remove`, `concat`, `sort`, `unpack`, `pack`, `move` |
| `math` | functions and constants, random numbers, integer helpers |
| `utf8` | UTF-8 encoding and decoding (Chapter 6) |
| `io` | files and standard streams |
| `os` | time, dates, environment, files, exit |
| `coroutine` | Chapter 11 |
| `package` | `require` and its searchers (Chapter 9) |
| `debug` | introspection and hooks (Chapter 10) |

A host can open any subset of these. Game engines and sandboxes commonly leave out `io`, `os` and `debug`, so check what your environment provides.

## 12.2 table

```lua
local t = { 5, 3, 8 }
table.insert(t, 2, 4)                -- insert at position 2
print(table.concat(t, " "))
print(table.unpack({ "a", "b", "c" }, 2))
local packed = table.pack(1, nil, 3)
print(packed.n, packed[3])
local dest = table.move({ 1, 2, 3 }, 1, 3, 2, { 0 })   -- copy into another table at index 2
print(table.concat(dest, ","))
print(table.concat({ 1, 2, 3 }, ", ", 2, 3))
```

Output:

```text
5 4 3 8
b	c
3	3
0,1,2,3
2, 3
```

`table.concat` only joins strings and numbers; anything else raises an error. Convert other values with `tostring` first.

## 12.3 math

```lua
print(math.floor(3.7), math.ceil(3.2), math.abs(-4), math.max(3, 9, 2))
print(math.fmod(7, 3), math.fmod(-7, 3), -7 % 3)   -- fmod truncates, % floors
print(math.sqrt(16), math.exp(0), math.log(8, 2), math.log(100, 10))
print(("%.6f"):format(math.pi), math.huge, -math.huge)
print(math.tointeger(5.0), math.tointeger(5.5), math.ult(1, -1))
print(string.format("%.4f", math.sin(math.pi / 6)))
```

Output:

```text
3	4	4	9
1	-1	2
4.0	1.0	3.0	2.0
3.141593	inf	-inf
5	nil	true
0.5000
```

`math.ult(a, b)` compares integers as unsigned, which is handy for hash and bit tricks.

The listing formats `math.pi` explicitly because the two versions print floats differently. Lua 5.5 converts a float to a string so that it reads back as exactly the same number: it uses 14 significant digits when that is enough and up to 17 when it is not, so `print(math.pi)` shows `3.1415926535897931` and `print(1/3)` shows `0.33333333333333331`. Lua 5.4 always used 14 digits and prints `3.1415926535898`. Simple values such as `0.1` or `2.5` print the same in both. When output format matters, use `string.format`.

**Random numbers.** `math.random()` returns a float in [0, 1); `math.random(m)` an integer in [1, m]; `math.random(m, n)` an integer in [m, n]. Since 5.4 the generator is xoshiro256**, and it is seeded randomly at startup. `math.randomseed(x)` fixes the seed so a run can be repeated, which is essential for replays and tests:

```lua
math.randomseed(2025)
local a = { math.random(100), math.random(100), math.random(100) }
math.randomseed(2025)
local b = { math.random(100), math.random(100), math.random(100) }
print(a[1] == b[1] and a[2] == b[2] and a[3] == b[3])
```

Output:

```text
true
```

The sequence for a given seed may differ between Lua versions and builds, so do not ship data that depends on exact random values. For games that need identical results everywhere (lockstep multiplayer, shareable seeds), write your own small generator in Lua.

## 12.4 io

The `io` library uses file handles. `io.open(name, mode)` returns a handle or `nil, message`. Modes are `"r"`, `"w"`, `"a"`, with `"+"` for update and `"b"` for binary on systems that distinguish it.

```lua
local path = os.tmpname()
do
  local f <close> = assert(io.open(path, "w"))   -- closed automatically at block end
  f:write("first line\n", "second line\n", 42, "\n")
end

for line in io.lines(path) do io.write("[", line, "] ") end
print()

local f <close> = assert(io.open(path, "r"))
print(f:read("l"))          -- one line, without the newline
print(f:read("l"))
print(f:read("n"))          -- a number
print(f:read("a") == "\n")  -- the rest of the file
os.remove(path)
```

Output:

```text
[first line] [second line] [42] 
first line
second line
42
true
```

Read formats: `"l"` a line, `"L"` a line with its newline, `"n"` a number, `"a"` everything, or a number of bytes. `io.read` and `io.write` use standard input and output; `io.stderr:write(...)` writes errors. `f:seek(whence, offset)` moves within a file and returns the position, so `f:seek("end")` gives the file size.

## 12.5 os

```lua
print(type(os.time()), type(os.clock()))
local t = os.time({ year = 2026, month = 12, day = 22, hour = 12 })
print(os.date("!%Y-%m-%d", t) ~= nil)
local d = os.date("*t", os.time({ year = 2026, month = 3, day = 1, hour = 12 }))
print(d.year, d.month, d.day, d.yday)
print(os.difftime(t + 3600, t))
print(os.getenv("NO_SUCH_VARIABLE_HOPEFULLY"))
```

Output:

```text
number	number
true
2026	3	1	60
3600.0
nil
```

- `os.time()` returns the current time as a number of seconds; with a table it converts a date to that number.
- `os.date(format, t)` formats a time with `strftime` codes, or returns a table for `"*t"` (`"!*t"` for UTC).
- `os.clock()` returns CPU time used by the program, the right tool for timing code (Chapter 13).
- `os.getenv`, `os.remove`, `os.rename`, `os.tmpname`, `os.execute` and `os.exit` do what their names say.

## 12.6 load, loadfile and dofile

`load(chunk, name, mode, env)` compiles a string (or a function that returns pieces) into a function without running it. It returns `nil, message` on a syntax error. `mode` restricts the input to `"t"` text, `"b"` precompiled binary, or `"bt"` both; **always pass `"t"` for untrusted input**, because malformed bytecode can crash the interpreter. `env` sets the chunk's `_ENV`:

```lua
local f = load("return 2 + 3")
print(f())
print(load("return +"))                 -- a syntax error: nil and a message

local env = { x = 5 }
local g = load("y = x * 2; return y", "calc", "t", env)
print(g(), env.y, y)                    -- y went into env, not into _G
```

Output:

```text
5
nil	[string "return +"]:1: unexpected symbol near '+'
10	10	nil
```

`loadfile(path, mode, env)` does the same for a file, and `dofile(path)` loads and runs a file at once. These are the basis of configuration files and mods.

## 12.7 Binary data: string.pack and string.unpack

`string.pack(fmt, ...)` packs values into a binary string according to a format, and `string.unpack` reverses it. They read and write binary file formats and network protocols:

```lua
local data = string.pack("<i4 i2 z", 1000, -2, "hi")   -- little-endian int32, int16, zero-terminated string
print(#data)
local a, b, s, next_pos = string.unpack("<i4 i2 z", data)
print(a, b, s, next_pos)
print(string.packsize("<i4 i2 d"))
```

Output:

```text
9
1000	-2	hi	10
14
```

Common format codes: `b`/`B` signed and unsigned byte, `h`/`H` short, `i4`/`I4` 4-byte integer, `j` a Lua integer, `f` float, `d` double, `s4` a string preceded by a 4-byte length, `z` a zero-terminated string, `<` little-endian, `>` big-endian.

## 12.8 Project: saving and loading Skirmish

Skirmish needs save files. The simplest robust format is Lua itself: a serializer writes a table as a Lua table constructor with `%q`, and the loader reads it back with `load` in an empty environment, so a save file cannot call any functions.

```lua
local function serialize(v, indent)
  indent = indent or ""
  local t = type(v)
  if t == "number" or t == "boolean" or t == "nil" then
    return tostring(v)
  elseif t == "string" then
    return ("%q"):format(v)
  elseif t == "table" then
    local keys = {}
    for k in pairs(v) do keys[#keys + 1] = k end
    table.sort(keys, function(a, b)
      if type(a) == type(b) then return a < b end
      return type(a) == "number"                -- numbers before strings
    end)
    local inner, lines = indent .. "  ", {}
    for _, k in ipairs(keys) do
      local key = type(k) == "string" and k:match("^[%a_][%w_]*$") and k
        or "[" .. serialize(k) .. "]"
      lines[#lines + 1] = inner .. key .. " = " .. serialize(v[k], inner) .. ","
    end
    return "{\n" .. table.concat(lines, "\n") .. "\n" .. indent .. "}"
  else
    error("cannot serialize a " .. t)
  end
end

local function save_string(state) return "return " .. serialize(state) end

local function load_string(src)
  local chunk, err = load(src, "savefile", "t", {})   -- text only, empty environment
  if not chunk then return nil, err end
  local ok, result = pcall(chunk)
  if not ok then return nil, result end
  return result
end

local state = {
  round = 3,
  fighters = {
    { name = "Pip", hp = 16, pos = { x = 2, y = 2 } },
    { name = "Grub \"the Grim\"", hp = 4, pos = { x = 3, y = 2 } },
  },
}
local text = save_string(state)
print(text)
local back = assert(load_string(text))
print(back.round, back.fighters[2].name, back.fighters[1].pos.x)
print(load_string("return os.exit()"))     -- a malicious save: os is not available
```

Output:

```text
return {
  fighters = {
    [1] = {
      hp = 16,
      name = "Pip",
      pos = {
        x = 2,
        y = 2,
      },
    },
    [2] = {
      hp = 4,
      name = "Grub \"the Grim\"",
      pos = {
        x = 3,
        y = 2,
      },
    },
  },
  round = 3,
}
3	Grub "the Grim"	2
nil	[string "savefile"]:1: attempt to index a nil value (global 'os')
```

Sorting the keys makes saves deterministic, so they diff cleanly in version control. The serializer does not handle cycles or shared references; for those, keep a table of already-written tables and emit references, or switch to a format such as JSON with a library.

## 12.9 Math recipes for games

The `math` library is small on purpose. Games need a handful of extra helpers again and again; here they are in one place, each written to behave the same on integers and floats:

```lua
local M = {}
function M.clamp(x, lo, hi) return math.max(lo, math.min(hi, x)) end
function M.lerp(a, b, t) return a + (b - a) * t end
function M.inverse_lerp(a, b, x) return (x - a) / (b - a) end
function M.sign(x) return x > 0 and 1 or x < 0 and -1 or 0 end
function M.round(x) return math.floor(x + 0.5) end
function M.dist(x1, y1, x2, y2) local dx, dy = x2 - x1, y2 - y1; return math.sqrt(dx * dx + dy * dy) end
function M.angle(x1, y1, x2, y2) return math.atan(y2 - y1, x2 - x1) end
function M.approach(x, target, step)          -- move toward target without overshooting
  if x < target then return math.min(x + step, target) else return math.max(x - step, target) end
end
function M.wrap(x, lo, hi) return lo + (x - lo) % (hi - lo) end

print(M.clamp(15, 0, 10), M.lerp(0, 100, 0.25), M.inverse_lerp(0, 200, 50))
print(M.sign(-3), M.round(2.5), M.round(-2.5), M.dist(0, 0, 3, 4))
print(("%.4f"):format(M.angle(0, 0, 0, 1)), ("%.4f"):format(math.pi / 2))
print(M.approach(9, 10, 3), M.approach(5, 0, 2), M.wrap(370, 0, 360), M.wrap(-10, 0, 360))
```

Output:

```text
10	25.0	0.25
-1	3	-2	5.0
1.5708	1.5708
10	3	10	350
```

Notes on the recipes:

- `math.atan(y, x)` with two arguments is the two-argument arctangent that other languages call `atan2`; it gives the correct angle in all four quadrants. Lua 5.3 removed the separate `math.atan2`.
- `M.round` rounds halves up, toward positive infinity, so `-2.5` becomes `-2`. If you need halves rounded away from zero, use `x >= 0 and math.floor(x + 0.5) or math.ceil(x - 0.5)`.
- `%` in Lua always takes the sign of the divisor, which is exactly what `wrap` needs: `-10 % 360` is `350`, not `-10` as in C.
- `math.floor` and `math.ceil` return integers when the result fits, which keeps tile coordinates as integers.

**Random numbers.** `math.random()` gives a float in [0, 1), `math.random(n)` an integer from 1 to n, and `math.random(m, n)` an integer from m to n. Lua 5.4 and later seed the generator randomly at startup; call `math.randomseed(x)` with a fixed number for a repeatable sequence while testing. The exact sequence for a given seed is not promised to be the same across Lua versions or builds, so a game that must replay identically everywhere, such as one with network lockstep or seed-based level generation, should carry its own generator (Exercise 12.3).

```lua
math.randomseed(1234)
local a = { math.random(6), math.random(6), math.random(6) }
math.randomseed(1234)
local b = { math.random(6), math.random(6), math.random(6) }
print(table.concat(a, ",") == table.concat(b, ","), math.random(5, 5))
```

Output:

```text
true	5
```

## 12.10 Dates and times

Three functions cover nearly every need:

| Function | Returns | Use for |
| --- | --- | --- |
| `os.time()` | seconds since the epoch, an integer | timestamps in save files, simple elapsed times in seconds |
| `os.time{year=..., month=..., day=..., hour=...}` | the timestamp for that local date and time | computing dates, comparing days |
| `os.date(fmt, t)` | a formatted string, or a table with `"*t"` | showing dates; `"!"` at the start of `fmt` gives UTC |
| `os.clock()` | processor time used by the program, in seconds | measuring code, not wall-clock time |

```lua
local t = os.time{ year = 2026, month = 12, day = 31, hour = 12 }
local next_day = t + 24 * 60 * 60
print(os.date("%Y-%m-%d", t), os.date("%Y-%m-%d", next_day))
local d = os.date("*t", next_day)
print(d.year, d.month, d.day, d.yday)
print(os.difftime(next_day, t) == 86400)
```

Output:

```text
2026-12-31	2027-01-01
2027	1	1	1
true
```

For a frame timer inside a game, use the engine's clock (for example `love.timer.getTime()`) rather than `os.time`, which only has one-second resolution, or `os.clock`, which measures processor time and stops while the program waits.

## 12.11 Standard library pitfalls

| Pitfall | What goes wrong | Fix |
| --- | --- | --- |
| `io.open` without checking the result | `attempt to index a nil value` on the next line | `local f, err = io.open(path)`; handle `nil, err` |
| Forgetting to close files | data not written, handle leaks | `local f <close> = assert(io.open(path, "w"))` |
| Text mode on Windows | `\r\n` line endings change binary data | open binary files with `"rb"` and `"wb"` |
| `os.exit()` inside an embedded host | the whole application quits | embedded code should return or raise an error instead |
| `os.execute`, `io.popen` in mods | security holes | remove them from any sandbox (Chapter 16) |
| `tostring` for saving floats | 5.4 writes 14 significant digits and can lose precision | save with `string.format("%.17g", x)`; 5.5's `tostring` already reads back exactly |
| `table.unpack` on huge arrays | `too many results to unpack` | process in chunks, or loop |

The float row deserves a demonstration, because it silently corrupts saved games on Lua 5.4:

```lua
local x = 0.1 + 0.2
print(tonumber(string.format("%.17g", x)) == x)
print(tonumber(string.format("%.14g", x)) == x)
```

Output:

```text
true
false
```

`%.14g` is what Lua 5.4's `tostring` uses, so a value written with `tostring` and read back with `tonumber` can come back slightly different. Seventeen significant digits are always enough to round-trip a double.

## 12.12 Summary

- The standard library is small; hosts may remove `io`, `os` and `debug`.
- `table`, `math`, `io` and `os` cover arrays, numbers, files and time.
- Seed `math.random` for repeatable runs, but do not rely on identical sequences across versions.
- `load` with mode `"t"` and a custom environment safely evaluates text such as configs and saves.
- `string.pack` and `string.unpack` handle binary formats.

## Exercises

1. Write `read_file(path)` and `write_file(path, s)` using `<close>` handles and the `nil, message` convention.
2. Write a function that counts lines, words and bytes in a file, like the Unix `wc` command.
3. Implement a small deterministic random number generator (for example xorshift32) in pure Lua and show that it gives the same sequence on 5.4 and 5.5.
4. Extend the Skirmish serializer to support shared references and cycles.
5. Write a binary save format for Skirmish fighters with `string.pack`, and compare its size with the text format.
6. Write `smooth_damp(current, target, speed, dt)` that moves a value toward a target exponentially, using `target + (current - target) * math.exp(-speed * dt)`, and show that two steps of `dt = 0.5` give the same result as one step of `dt = 1.0`.
7. Write `days_between(y1, m1, d1, y2, m2, d2)` using `os.time` at noon on each day, and use it to count the days from 1 January to 1 March in 2027 and in 2028.
