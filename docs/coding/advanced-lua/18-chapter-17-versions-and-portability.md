# Chapter 17: Versions and Portability


There is no single Lua. Lua 5.1 and LuaJIT 2.1 still run a large share of deployed code (game engines, network servers, editor plugins); Lua 5.4 is what most embedders ship today; Lua 5.5 is the current release; and dialects such as Roblox's Luau descend from 5.1 with their own extensions. Code written for one often fails on another in small ways. This chapter is a tested field guide to the differences that matter, with a compatibility module that hides most of them and the portable collector wrapper promised in Chapter 5.

## 17.1 What each implementation has

Rather than trusting version strings, test for features. This script compiles small snippets and checks for library functions; a shell script runs it on all four implementations installed on the test machine (`lua5.5` is the Lua 5.5 interpreter there) and lines up the answers:

```lua
-- features.lua: detect language features at run time, so code (and people)
-- can tell which Lua they are on. Syntax is tested by compiling snippets.
local loadstring = loadstring or load
local function compiles(src) return loadstring(src) ~= nil end
local function yes(b) return b and "yes" or "no" end

local rows = {
  { "version",               _VERSION:match("%d+%.%d+") .. (jit and " (JIT)" or "") },
  { "integer subtype",       yes(math.type ~= nil) },
  { "operators // & | ~",    yes(compiles("return 7 // 2, 5 & 3, 5 | 3, 5 ~ 3")) },
  { "goto",                  yes(compiles("goto done ::done::")) },
  { "_ENV",                  yes(compiles("local _ENV = {} return x") and setfenv == nil) },
  { "setfenv",               yes(setfenv ~= nil) },
  { "table.unpack",          yes(table.unpack ~= nil) },
  { "table.pack",            yes(table.pack ~= nil) },
  { "utf8 library",          yes(utf8 ~= nil) },
  { "string.pack",           yes(string.pack ~= nil) },
  { "bit library (LuaJIT)",  yes(bit ~= nil) },
  { "__gc on tables",        (function()
      local ran = false
      setmetatable({}, { __gc = function() ran = true end })
      collectgarbage(); collectgarbage()
      return yes(ran) end)() },
  { "<const> and <close>",   yes(compiles("local x <const> = 1")) },
  { "coroutine.close",       yes(coroutine.close ~= nil) },
  { "warn",                  yes(warn ~= nil) },
  { "assign to loop var",    yes(compiles("for i = 1, 2 do i = 0 end")) },
  { "'global' as a name",    yes(compiles("local global = 1")) },
  { "global declarations",   yes(compiles("global x")) },
  { "table.create",          yes(table.create ~= nil) },
}
for _, r in ipairs(rows) do print(r[2]) end
```

```text
$ sh compare.sh
                       5.1        LuaJIT     5.4        5.5       
version                5.1        5.1 (JIT)  5.4        5.5       
integer subtype        no         no         yes        yes       
operators // & | ~     no         no         yes        yes       
goto                   no         yes        yes        yes       
_ENV                   no         no         yes        yes       
setfenv                yes        yes        no         no        
table.unpack           no         no         yes        yes       
table.pack             no         no         yes        yes       
utf8 library           no         no         yes        yes       
string.pack            no         no         yes        yes       
bit library (LuaJIT)   no         yes        no         no        
__gc on tables         no         no         yes        yes       
<const> and <close>    no         no         yes        yes       
coroutine.close        no         no         yes        yes       
warn                   no         no         yes        yes       
assign to loop var     yes        yes        yes        no        
'global' as a name     yes        yes        yes        yes       
global declarations    no         no         no         yes       
table.create           no         no         no         yes       
```

The main boundaries:

- **5.1 to 5.2: environments.** `setfenv` and `getfenv` were replaced by `_ENV` (Section 3.4), `loadstring` by `load` with an environment argument, and `unpack` moved to `table.unpack`. `goto`, `__gc` on tables and `__pairs` arrived. LuaJIT adopted `goto` and the extended `load`, but kept 5.1's environments.
- **5.2 to 5.3: integers.** Numbers gained an integer subtype, bitwise operators, `//`, `utf8` and `string.pack`. LuaJIT has none of these, but offers the `bit` library and 64-bit integer cdata through the FFI (Section 8.7).
- **5.3 to 5.4: resources.** `<const>`, `<close>`, `coroutine.close`, `warn`, generational collection and the new `__gc`-to-warning behaviour.
- **5.4 to 5.5: declarations.** Global declarations (Section 16.2), read-only `for` loop variables, `table.create` (Section 2.5), named varargs (Section 3.6), the collector's `param` interface (Section 5.3), and changes in the C API (Section 9.8).

## 17.2 Numbers

The integer subtype is the change most likely to alter results silently when code moves between 5.1-family and 5.3+ implementations:

```lua
-- integers.lua: number differences that bite when code moves between
-- Lua 5.1/LuaJIT (every number is a double) and 5.3+ (integers and floats).
local idiv = (loadstring or load)("return 7 // 2")   -- // is a syntax error before 5.3
print("4 / 2, 7 // 2   ", 4 / 2, idiv and idiv() or "(no // operator)")
print("9007199254740993", 9007199254740993)           -- 2^53 + 1 as a literal
print("0.1 + 0.2       ", 0.1 + 0.2)
print("100 / 3         ", 100 / 3)
print("%d with 3.0     ", pcall(string.format, "%d", 3.0))
print("%d with 3.5     ", (select(2, pcall(string.format, "%d", 3.5)):gsub("^.-%((.-)%)$", "%1")))
print("t[1] vs t[1.0]  ", (function() local t = { [1] = "a" }; return t[1.0] end)())
if math.type then
  print("math.type       ", math.type(1), math.type(1.0), math.type("1"))
  print("maxinteger + 1  ", math.maxinteger + 1 == math.mininteger and "wraps to mininteger")
end
```

Output (Lua 5.4):

```text
4 / 2, 7 // 2   	2.0	3
9007199254740993	9007199254740993
0.1 + 0.2       	0.3
100 / 3         	33.333333333333
%d with 3.0     	true	3
%d with 3.5     	number has no integer representation
t[1] vs t[1.0]  	a
math.type       	integer	float	nil
maxinteger + 1  	wraps to mininteger
```

Output (LuaJIT 2.1):

```text
4 / 2, 7 // 2   	2	(no // operator)
9007199254740993	9.007199254741e+15
0.1 + 0.2       	0.3
100 / 3         	33.333333333333
%d with 3.0     	true	3
%d with 3.5     	3
t[1] vs t[1.0]  	a
```

Output (Lua 5.5):

```text
4 / 2, 7 // 2   	2.0	3
9007199254740993	9007199254740993
0.1 + 0.2       	0.30000000000000004
100 / 3         	33.333333333333336
%d with 3.0     	true	3
%d with 3.5     	number has no integer representation
t[1] vs t[1.0]  	a
math.type       	integer	float	nil
maxinteger + 1  	wraps to mininteger
```

Read the three outputs side by side:

- **Division always produces a float** in 5.3+: `4 / 2` is `2.0`. Code that prints or concatenates the result shows a different string, and code that uses it as a table key still works (`t[2.0]` and `t[2]` are the same key, because floats with integral values are normalised; the `t[1.0]` line shows it).
- **Integer literals beyond 2^53 are exact** in 5.3+ and rounded on LuaJIT, where every number is a double.
- **`string.format("%d", x)` requires an integral value** in 5.3+; LuaJIT truncates `3.5` silently.
- **Integers wrap around** at `math.maxinteger` in 5.3+, as in C; doubles lose precision instead.
- **Lua 5.5 prints floats so that they read back exactly.** It formats with 15 significant digits and, if that does not round-trip, with 17: `0.1 + 0.2` prints as `0.30000000000000004` where 5.4 printed `0.3`. Code that compares `tostring` output with expected strings (tests, save files, logs parsed by tools) can break on upgrade, and gains correctness: a 5.5 float written with `tostring` and read back with `tonumber` is the same number.

## 17.3 Syntax changes in 5.5

Two changes in Lua 5.5 can stop old code from compiling:

- **`for` loop control variables are read-only.** `for i = 1, n do i = i + 1 end` is now a compile-time error ("attempt to assign to const variable 'i'"). The manual's advice is to declare a local with the same name inside the loop body. Chapter 13's dialogue parser hit exactly this when its loop variable was trimmed in place.
- **`global` is a reserved word.** The manual lists it with the other keywords, but the standard `luaconf.h` defines `LUA_COMPAT_GLOBAL`, which keeps `global` usable as an ordinary name wherever it cannot start a declaration. That is why the table above shows `local global = 1` compiling on 5.5. Do not rely on it: a build without the compatibility option rejects such code, so rename variables called `global` when you port to 5.5.

Smaller changes: an error with `nil` as its object now reports a string message (Section 15.1), and a chain of `__call` metamethods may be at most 15 objects long.

## 17.4 A compatibility module

Most differences in the standard library can be hidden behind a small module. Test features, not `_VERSION`, except where a version string is the only way to know (the collector's API):

```lua
-- compat.lua: one interface over Lua 5.1, LuaJIT 2.1, 5.4 and 5.5.
-- Test for features, not for version strings, wherever possible.
local compat = {}

compat.unpack = table.unpack or unpack
compat.pack = table.pack or function(...) return { n = select("#", ...), ... } end

-- load(source, name, env), always text-only. Lua 5.1's load takes only a
-- function, so fall back to loadstring + setfenv and reject bytecode by hand.
local native_load_ok = pcall(load, "return 1", "=probe", "t", {})
function compat.load(source, name, env)
  if native_load_ok then return load(source, name, "t", env) end
  if source:byte(1) == 27 then return nil, "attempt to load a binary chunk" end
  local f, err = loadstring(source, name)
  if f and env then setfenv(f, env) end
  return f, err
end

-- Bitwise AND/OR/XOR: native operators (5.3+), LuaJIT's bit, or bit32 (5.2).
local native = (loadstring or load)("return function(a, b) return a & b end, " ..
  "function(a, b) return a | b end, function(a, b) return a ~ b end")
if native then
  compat.band, compat.bor, compat.bxor = native()
elseif bit or bit32 then
  local b = bit or bit32
  compat.band, compat.bor, compat.bxor = b.band, b.bor, b.bxor
else                                       -- plain Lua 5.1: 32-bit arithmetic
  local function bitop(a, b, keep)         -- keep(x, y) decides each result bit
    local r, p = 0, 1
    for _ = 1, 32 do
      local x, y = a % 2, b % 2
      if keep(x, y) then r = r + p end
      a, b, p = (a - x) / 2, (b - y) / 2, p * 2
    end
    return r
  end
  compat.band = function(a, b) return bitop(a, b, function(x, y) return x + y == 2 end) end
  compat.bor  = function(a, b) return bitop(a, b, function(x, y) return x + y >= 1 end) end
  compat.bxor = function(a, b) return bitop(a, b, function(x, y) return x + y == 1 end) end
end

-- The collector's pause and step multiplier, read and set portably.
-- Returns the previous value when the version can report it, else nil.
function compat.gc_param(name, value)
  assert(name == "pause" or name == "stepmul", "only pause and stepmul are portable")
  if pcall(collectgarbage, "param", name) then           -- 5.5
    return collectgarbage("param", name, value)
  elseif _VERSION == "Lua 5.4" then                      -- 5.4: set only; 0 keeps a value
    if value then
      if name == "pause" then collectgarbage("incremental", value, 0, 0)
      else collectgarbage("incremental", 0, value, 0) end
    end
    return nil
  else                                                    -- 5.1 and LuaJIT
    if value == nil then                                  -- read by setting and restoring
      local old = collectgarbage("set" .. name, 100)
      collectgarbage("set" .. name, old)
      return old
    end
    return collectgarbage("set" .. name, value)
  end
end

return compat
```

```lua
-- use_compat.lua: the same code on every version.
package.path = "./?.lua;" .. package.path
local compat = require("compat")
local f = assert(compat.load("return a + b", "=sum", { a = 2, b = 3 }))
print("load with env:", f())
print("binary chunk: ", compat.load(string.dump(function() end), "=bin", {}))
print("unpack, pack: ", select("#", compat.unpack({ 1, 2, 3 })), compat.pack(nil, nil).n)
print("band/bor/bxor:", compat.band(12, 10), compat.bor(12, 10), compat.bxor(12, 10))
print("pause before: ", compat.gc_param("pause"))
compat.gc_param("pause", 150)
print("pause after:  ", compat.gc_param("pause"))
```

Output (Lua 5.1):

```text
load with env:	5
binary chunk: 	nil	attempt to load a binary chunk
unpack, pack: 	3	2
band/bor/bxor:	8	14	6
pause before: 	200
pause after:  	150
```

Output (LuaJIT 2.1):

```text
load with env:	5
binary chunk: 	nil	attempt to load chunk with wrong mode
unpack, pack: 	3	2
band/bor/bxor:	8	14	6
pause before: 	200
pause after:  	150
```

Output (Lua 5.4):

```text
load with env:	5
binary chunk: 	nil	attempt to load a binary chunk (mode is 't')
unpack, pack: 	3	2
band/bor/bxor:	8	14	6
pause before: 	nil
pause after:  	nil
```

Output (Lua 5.5):

```text
load with env:	5
binary chunk: 	nil	attempt to load a binary chunk (mode is 't')
unpack, pack: 	3	2
band/bor/bxor:	8	14	6
pause before: 	250
pause after:  	150
```

Notes on each part:

- **`compat.load`** is always text-only, as Chapter 11 recommends. On plain 5.1 it rejects chunks that start with the bytecode signature byte (27) by hand, since `loadstring` has no mode argument.
- **Bitwise operations** use native operators where the parser accepts them, LuaJIT's `bit` or 5.2's `bit32` library where present, and plain arithmetic on 5.1. The arithmetic version is slow; use it for configuration, not inner loops.
- **`compat.gc_param`** is the portable collector wrapper. Lua 5.5 reads and sets parameters with `collectgarbage("param", name, value)`; 5.1 and LuaJIT set them with `"setpause"` and `"setstepmul"`, which return the old value, so reading means setting and restoring; 5.4 can set them through `collectgarbage("incremental", pause, stepmul, stepsize)` (where 0 keeps a value unchanged) but cannot read them, so the wrapper returns `nil`. The *meaning* of the numbers also differs between versions (Section 5.3: step units changed, and 5.5 stores parameters in a compressed form, so a value may read back slightly different), so treat portable tuning as a starting point and measure on each version.

For larger projects, the `compat53` rock provides much of the 5.3 standard library on 5.1, 5.2 and LuaJIT, and LuaJIT itself can be built with `LUAJIT_ENABLE_LUA52COMPAT` to add several 5.2 features (`table.pack`, `__pairs` and others).

## 17.5 Porting checklists

**From 5.1 or LuaJIT to 5.4 or 5.5:**

1. Replace `setfenv`, `getfenv` and `module(...)` with `_ENV` and modules that return tables.
2. Replace `unpack` with `table.unpack` and `loadstring` with `load`; check calls to `math.pow`, `table.getn`, `string.gfind` and other functions removed long ago.
3. Audit arithmetic: `/` now returns floats, so look for division results used as strings, `%d` formats with non-integral values, and comparisons of `tostring` output.
4. Replace `bit.band(a, b)` and friends with operators (mind that operators work on 64-bit integers, while `bit` works on 32-bit values).
5. On 5.5, fix assignments to `for` loop variables and rename anything called `global`.
6. Rebuild every C module against the new headers; binaries are never compatible between Lua versions.

**From 5.4 or 5.5 to LuaJIT:**

1. Remove `<const>`, `<close>`, integer division and bitwise operators. `goto` works on LuaJIT, so loops that use it for `continue` need no change.
2. Replace integer-dependent code: LuaJIT numbers are doubles (use FFI `int64_t` cdata where exact 64-bit integers are needed).
3. Replace `__gc` on tables with FFI finalizers (`ffi.gc`) or userdata; remove `coroutine.close` and `warn`.
4. Remember that `table.insert`, `ipairs` and `#` ignore metamethods (`__len` on tables is not supported), so proxies behave differently (Section 12.3).

**Supporting several versions at once:**

1. Run the test suite on every supported implementation in CI (busted runs on all of them; Section 16.4).
2. Run luacheck with the strictest common standard (`--std lua51c` for code that must run on 5.1 and 5.3+, or a custom combination).
3. Put every version difference behind a module like `compat`, and keep the rest of the code version-free.

## 17.6 Choosing a version

| If you need | Choose |
|---|---|
| The fastest execution, and an FFI to C libraries | LuaJIT 2.1 |
| Compatibility with a 5.1 ecosystem (OpenResty, many editor plugins) | LuaJIT 2.1 |
| A conventional embedded interpreter today, with the widest current tooling | Lua 5.4 |
| The newest language features (global declarations, compact arrays, incremental major collections) | Lua 5.5 |
| Scripts for a specific platform | Whatever that platform embeds (Roblox: Luau, covered by the Roblox books in this library) |

When in doubt for a new embedding, start with the current release and keep the C boundary small, so that a move later costs little.

## 17.7 Common mistakes

- **Testing `_VERSION` strings** instead of the feature you need. LuaJIT reports 5.1 but has `goto` and the extended `load`.
- **Assuming `tostring` of floats is stable** across 5.4 and 5.5.
- **Mixing 32-bit `bit` semantics with 64-bit operators** when porting.
- **Reusing compiled C modules or bytecode** across versions.
- **Relying on `LUA_COMPAT_GLOBAL`** to keep `global` as a name on 5.5.
- **Portable GC tuning without measurement**: the same numbers mean different things.

## 17.8 Summary

The Lua family divides at four boundaries: environments (5.2), integers (5.3), resources (5.4) and declarations (5.5), with LuaJIT taking `goto` and the extended `load` from 5.2 and staying 5.1 otherwise. The integer subtype changes division results, large literals, `%d` formatting and overflow; Lua 5.5 also changes float printing so that values round-trip. Lua 5.5 makes loop variables read-only and reserves `global` (kept usable as a name by a default compatibility option). A small compatibility module hides library differences, including the collector's three different parameter interfaces, and a test suite run on every target keeps code portable.

## Exercises

1. Extend `features.lua` with rows for `math.ult`, `utf8.char`, `__close` on file handles, `string.format("%q", 1/3)` round-tripping, and `#` respecting `__len` on tables, and explain each result.
2. Add `compat.idiv(a, b)` and `compat.tointeger(x)` that behave like `//` and `math.tointeger` on every version, and test them with negative numbers and large values.
3. Port the scheduler from Chapter 14 to run on LuaJIT: replace the `<close>`-based cleanup and `coroutine.close`, and run its busted tests on both LuaJIT and Lua 5.5.
4. Write a script that scans Lua source files for the 5.5 porting hazards in Section 17.3 (assignments to loop variables, names called `global`) using `load` to find compile errors, and reports file and line.
5. Measure the effect of `compat.gc_param("pause", 150)` on peak memory for the workload from Chapter 5 on LuaJIT, 5.4 and 5.5, and explain the differences.
