# Chapter 12: Advanced Metaprogramming


The first book used metatables to build classes and to overload a few operators. This chapter treats metaprogramming as an engineering tool with costs: what each kind of indirection costs per access, how to build class systems and proxies that stay fast and correct, how to generate code at run time safely, and what the debug library lets a wrapper learn about the function it wraps.

## 12.1 What indirection costs

Section 2.10 explained the metamethod cache. Here are the numbers. Each case reads a field `v` in a loop; the times include the loop itself, so compare the ratios:

```lua
-- mtcost.lua: what a field read costs when it goes through metatables.
package.path = "../ch06/?.lua;" .. package.path
local bench = require("bench")

local own      = { v = 1 }                                   -- field in the object
local Base     = { v = 1 }; Base.__index = Base
local one      = setmetatable({}, Base)                      -- found one level up
local A        = { v = 1 }; A.__index = A
local B        = setmetatable({}, A); B.__index = B
local C        = setmetatable({}, B); C.__index = C
local three    = setmetatable({}, C)                         -- found three levels up
local fn       = setmetatable({}, { __index = function(t, k) return 1 end })
local proxy_target = { v = 1 }
local proxy    = setmetatable({}, { __index = proxy_target,  -- read-only proxy
                                    __newindex = function() error("read-only") end })

local function reader(o)
  return function(n) local s = 0; for i = 1, n do s = s + o.v end; return s end
end

bench.compare({
  { "own field",              reader(own) },
  { "__index table, 1 level", reader(one) },
  { "__index table, 3 levels", reader(three) },
  { "__index function",       reader(fn) },
  { "proxy (__index table)",  reader(proxy) },
}, { rounds = 5 })

-- Writes: an ordinary existing field against a __newindex function that
-- records the change and stores it in a separate table.
local plain = { v = 0 }
local store, changed = { v = 0 }, {}
local observed = setmetatable({}, {
  __index = store,
  __newindex = function(_, k, v) changed[k] = true; store[k] = v end })
local function writer(o)
  return function(n) for i = 1, n do o.v = i end end
end
print()
bench.compare({
  { "plain write",            writer(plain) },
  { "__newindex function",    writer(observed) },
}, { rounds = 5 })
```

Output:

```text
own field                    median      7.7 ns  best      7.7 ns  x1.00
__index table, 1 level       median     16.7 ns  best     16.4 ns  x2.16
__index table, 3 levels      median     28.1 ns  best     28.1 ns  x3.64
__index function             median     24.0 ns  best     23.7 ns  x3.10
proxy (__index table)        median     15.6 ns  best     14.4 ns  x2.02

plain write                  median      5.6 ns  best      5.5 ns  x1.00
__newindex function          median     36.5 ns  best     36.3 ns  x6.54
```

The same benchmark on Lua 5.5 gives ratios within a few per cent of these. Four lessons:

1. **One level of `__index` table roughly doubles the cost of a read**, because the read misses in the object, finds the metatable, checks its cache bit, and repeats the lookup in the class.
2. **Each further level adds about the same again.** A three-level class hierarchy makes every inherited method call pay three misses. Section 12.2 removes that cost.
3. **An `__index` function costs a function call** per read, about as much as three table levels here, and more if the function does real work.
4. **A `__newindex` function makes writes several times slower** (six to seven times in these runs), because every write is a call. That is fine for configuration and observers and wrong for hot numeric data.

None of this matters for code that runs a few thousand times a frame. It matters a great deal for an entity system touching every entity's fields every frame.

## 12.2 Class systems that stay fast

A class library has two jobs: find methods quickly and keep behaviour (including metamethods) consistent down the hierarchy. **Copying down** does both. When a class is created, copy every member of its parent (and any mixins) into it. Every method is then one `__index` level away, whatever the depth, and metamethods such as `__tostring` and `__eq` are present in each class's own table, where Lua looks for them:

```lua
-- class.lua: a small class library that copies inherited members down.
-- Copying makes every method lookup one level deep, whatever the depth of
-- the hierarchy, and makes metamethods such as __tostring inherited too.
local function class(parent, ...)
  local c = {}
  if parent then
    for k, v in pairs(parent) do c[k] = v end        -- copy down from the parent
  end
  for _, mixin in ipairs({ ... }) do                  -- then mix in extra behaviour
    for k, v in pairs(mixin) do c[k] = v end
  end
  c.__index = c
  c.super = parent
  function c.new(...)
    local o = setmetatable({}, c)
    if o.init then o:init(...) end
    return o
  end
  return c
end
return class
```

```lua
-- classes.lua: inheritance, super calls, mixins and two classic traps.
local class = require("class")

local Animal = class()
function Animal:init(name) self.name = name end
function Animal:speak() return self.name .. " makes a sound" end
Animal.__tostring = function(self) return "<" .. self.name .. ">" end

local Describable = {}                       -- a mixin: plain table of methods
function Describable:describe() return tostring(self) .. ": " .. self:speak() end

local Dog = class(Animal, Describable)
function Dog:speak() return Animal.speak(self) .. ", then barks" end  -- explicit super

local d = Dog.new("Rex")
print(d:describe())

-- Trap 1: self.super is the class of the *object*, not of the method.
local Bad = class(Animal)
function Bad:speak() return self.super.speak(self) .. "!" end
local Worse = class(Bad)
function Worse:speak() return self.super.speak(self) .. "?" end
print(pcall(Worse.speak, Worse.new("Ace")))

-- Trap 2: with __index chains instead of copying, metamethods are not
-- inherited, because Lua looks them up with a raw access on the metatable.
local Base = { __tostring = function() return "a Base" end }
Base.__index = Base
local Derived = setmetatable({}, Base); Derived.__index = Derived
print(tostring(setmetatable({}, Base)), (tostring(setmetatable({}, Derived)):gsub("0x%x+", "ADDRESS")))

-- The price of copying: members added to the parent later are not seen.
function Animal:sleep() return "zzz" end
print("Dog has sleep?", Dog.sleep ~= nil)
```

Output:

```text
<Rex>: Rex makes a sound, then barks
false	classes.lua:20: stack overflow
a Base	table: ADDRESS
Dog has sleep?	false
```

What the run shows:

- **Mixins** are just tables of functions copied in after the parent. `describe` comes from one, `speak` from the class, `__tostring` from the parent.
- **Call the parent explicitly**: `Animal.speak(self)`. The tempting `self.super.speak(self)` looks up `super` on the *object*, so in a three-level hierarchy it always finds the object's own class's parent: `Worse.speak` calls `Bad.speak`, which asks `self.super` (still `Bad`, because `self` is a `Worse`) and calls itself until the stack overflows.
- **Metamethods are not inherited through `__index`.** Lua finds metamethods with a raw access to the metatable, so `Derived` instances print as plain tables even though `Base` defines `__tostring`. Copying down puts `__tostring` in every class.
- **The price of copying**: a method added to `Animal` after `Dog` was created is not in `Dog`. Define classes completely before subclassing them, or give the library a `finalize` step (an exercise).

Closure-based objects (all state in upvalues, methods created per object) avoid metatables altogether and give true privacy, at the cost of one closure per method per object (Section 3.1). For a few long-lived objects that is a good trade; for thousands of entities it is not.

## 12.3 Proxies

A proxy is an empty table whose metatable forwards to a hidden target. Because the proxy itself never holds the fields, every read hits `__index` and every write hits `__newindex`, which makes proxies the tool for read-only views, validation, lazy loading and change tracking. Here is a change-tracking proxy of the kind Lantern uses to save only what changed:

```lua
-- observe.lua: a proxy that records which fields changed (for saving only
-- what changed, or redrawing only what changed), and what it can and cannot see.
local function observe(target)
  local dirty = {}
  local proxy = setmetatable({}, {
    __index = target,
    __newindex = function(_, k, v)
      if target[k] ~= v then dirty[k] = true; target[k] = v end
    end,
    __len = function() return #target end,
    __pairs = function() return next, target, nil end,
  })
  local function take_dirty()                      -- return and clear the change set
    local d = dirty; dirty = {}; return d
  end
  return proxy, take_dirty
end

local function keys(set)
  local ks = {}
  for k in pairs(set) do ks[#ks + 1] = tostring(k) end
  table.sort(ks)
  return table.concat(ks, ",")
end

local player, take_dirty = observe({ name = "Ada", hp = 10, items = {} })
player.hp = 7
player.hp = 7                                       -- same value: not a change
player.level = 2
print("dirty:", keys(take_dirty()))

local list, take = observe({})
table.insert(list, "a")                             -- 5.3+: honours __newindex and __len
list[#list + 1] = "b"
print("list length", #list, "dirty:", keys(take()))

local n = 0
for k, v in pairs(player) do n = n + 1 end          -- __pairs walks the target
print("pairs sees", n, "fields; next(player) is", next(player))

player.items[1] = "sword"                           -- a nested change: invisible
print("after nested change, dirty:", "[" .. keys(take_dirty()) .. "]")
```

Output:

```text
dirty:	hp,level
list length	2	dirty:	1,2
pairs sees	4	fields; next(player) is	nil
after nested change, dirty:	[]
```

The things to know about proxies:

- **Writes of an unchanged value are filtered** by comparing with the target, so `dirty` records real changes only.
- **Table functions respect metamethods** since Lua 5.3: `table.insert` uses `__len` and `__newindex`, and `ipairs` respects `__index`. In Lua 5.1 and LuaJIT they use raw access and bypass the proxy.
- **`pairs` needs `__pairs`** (supported in 5.4 and 5.5; LuaJIT only with its 5.2 compatibility option). Without it, `pairs(proxy)` iterates the empty proxy.
- **`next` never consults metamethods**, so `next(proxy) == nil` is true for a non-empty proxy. Code that tests emptiness with `next` must be told about proxies.
- **Nested tables are not tracked.** `player.items[1] = "sword"` reads `items` through the proxy and writes into the plain inner table. Deep tracking needs a proxy per nested table, created lazily in `__index`.
- **`rawset(proxy, k, v)`** stores into the proxy itself and bypasses everything afterwards; use proxies for discipline, not for security (Chapter 11 does security).

## 12.4 Generating code at run time

Some metaprogramming is better done once than on every call. When a function's behaviour depends on data that is known before the hot path runs (a schema, a list of fields, a set of rules), generate a specialised function with `load` and call that instead of interpreting the data every time:

```lua
-- codegen.lua: generate a specialised function from a schema with load,
-- and compare it with a generic function that interprets the schema.
package.path = "../ch06/?.lua;" .. package.path
local bench = require("bench")

local schema = {                                  -- field order matters for output
  { "id", "number" }, { "name", "string" }, { "x", "number" }, { "y", "number" },
}

-- Generic: walks the schema on every call.
local function encode_generic(rec)
  local out = {}
  for i = 1, #schema do
    local f, ty = schema[i][1], schema[i][2]
    local v = rec[f]
    if type(v) ~= ty then error(("field %s: expected %s, got %s"):format(f, ty, type(v)), 2) end
    out[i] = f .. "=" .. (ty == "string" and ("%q"):format(v) or tostring(v))
  end
  return table.concat(out, ",")
end

-- Generated: the schema is turned into straight-line code once.
local function compile(schema)
  local src = { "local type, error, format, tostring = ...\nreturn function(rec)\n" }
  local parts = {}
  for i, field in ipairs(schema) do
    local f, ty = field[1], field[2]
    -- %q quotes names and types safely; the generated code never splices raw text.
    src[#src + 1] = ("  local v%d = rec[%q]\n"):format(i, f)
    src[#src + 1] = ("  if type(v%d) ~= %q then error(format('field %%s: expected %%s, got %%s', %q, %q, type(v%d)), 2) end\n")
      :format(i, ty, f, ty, i)
    parts[#parts + 1] = ("%q .. %s"):format(f .. "=",
      ty == "string" and ("format('%%q', v%d)"):format(i) or ("tostring(v%d)"):format(i))
  end
  src[#src + 1] = "  return " .. table.concat(parts, " .. ',' .. ") .. "\nend\n"
  local code = table.concat(src)
  local chunk = assert(load(code, "=encoder", "t", {}))
  return chunk(type, error, string.format, tostring), code
end

local encode_fast, code = compile(schema)
print(code)
local rec = { id = 7, name = 'Ada "the" Great', x = 1.5, y = -2 }
print(encode_generic(rec))
print(encode_fast(rec))
print(pcall(encode_fast, { id = "seven" }))

bench.compare({
  { "generic (interprets schema)", function(n) for i = 1, n do encode_generic(rec) end end },
  { "generated with load",         function(n) for i = 1, n do encode_fast(rec) end end },
}, { rounds = 5 })
```

Output:

```text
local type, error, format, tostring = ...
return function(rec)
  local v1 = rec["id"]
  if type(v1) ~= "number" then error(format('field %s: expected %s, got %s', "id", "number", type(v1)), 2) end
  local v2 = rec["name"]
  if type(v2) ~= "string" then error(format('field %s: expected %s, got %s', "name", "string", type(v2)), 2) end
  local v3 = rec["x"]
  if type(v3) ~= "number" then error(format('field %s: expected %s, got %s', "x", "number", type(v3)), 2) end
  local v4 = rec["y"]
  if type(v4) ~= "number" then error(format('field %s: expected %s, got %s', "y", "number", type(v4)), 2) end
  return "id=" .. tostring(v1) .. ',' .. "name=" .. format('%q', v2) .. ',' .. "x=" .. tostring(v3) .. ',' .. "y=" .. tostring(v4)
end

id=7,name="Ada \"the\" Great",x=1.5,y=-2
id=7,name="Ada \"the\" Great",x=1.5,y=-2
false	field id: expected number, got string
generic (interprets schema)  median    1.631 us  best    1.612 us  x1.00
generated with load          median    890.2 ns  best    883.3 ns  x0.55
```

On Lua 5.5 the ratio is the same, 0.55. The generated encoder does no loop, no schema lookups and no type dispatch; each field is straight-line code with constants.

Rules for generating code safely:

- **Never splice raw strings into source.** Every name and literal goes through `%q`, which produces a valid, correctly escaped Lua string literal. A field named `x"]..os.exit()..["` then stays a field name.
- **Pass in what the code needs** as arguments to the chunk (`type`, `error`, `format`, `tostring` above) and load it with an empty environment. The generated code can then reach nothing else, and those functions become fast local upvalues inside it.
- **Give the chunk a name** (`"=encoder"`) so error messages and tracebacks say where generated code came from, and keep the source available for debugging (printing it, as above, is the best debugging aid there is).
- **Load as text** (mode `"t"`), even for code you generated yourself.
- **Generate from trusted inputs only.** If a schema comes from users, validate it first: names should match `^[%a_][%w_]*$`, types should come from a fixed list.

## 12.5 Wrapping functions, and what the debug library tells a wrapper

Higher-order functions that take a function and return an improved one (memoization, tracing, timing, argument checking) are the simplest metaprogramming of all. The debug library lets them use the wrapped function's metadata:

```lua
-- decorate.lua: functions that wrap functions, and what the debug library
-- can tell a wrapper about the function it wraps.

-- memoize: cache results of a one-argument pure function.
local function memoize(f)
  local cache = setmetatable({}, { __mode = "k" })   -- table/function keys may be collected
  return function(x)
    local r = cache[x]
    if r == nil then r = f(x); cache[x] = r end
    return r
  end
end

-- trace: report calls with the wrapped function's definition site.
local function trace(f, name)
  local info = debug.getinfo(f, "S")
  local where = info.short_src .. ":" .. info.linedefined
  return function(...)
    print(("-> %s (%s) args: %s"):format(name, where, table.concat({ ... }, ", ")))
    return f(...)
  end
end

-- named: call a Lua function with arguments given by parameter name.
local function named(f)
  local info = debug.getinfo(f, "u")
  local params = {}
  for i = 1, info.nparams do params[i] = debug.getlocal(f, i) end  -- parameter names
  return function(args)
    local list = {}
    for i, p in ipairs(params) do list[i] = args[p] end
    return f(table.unpack(list, 1, #params))
  end
end

local calls = 0
local slow_square = function(x) calls = calls + 1; return x * x end
local square = memoize(slow_square)
print(square(12), square(12), square(12), "computed " .. calls .. " time(s)")

local function area(width, height) return width * height end
local traced = trace(area, "area")
print(traced(3, 4))

local spawn = named(function(kind, x, y, hp) return ("%s at (%d,%d) hp %d"):format(kind, x, y, hp) end)
print(spawn { hp = 30, y = 5, kind = "orc", x = 2 })
```

Output:

```text
144	144	144	computed 1 time(s)
-> area (decorate.lua:41) args: 3, 4
12
orc at (2,5) hp 30
```

- `memoize` keeps a cache in a table with weak keys, so that cached results for table or function arguments do not keep those arguments alive (Section 5.5).
- `trace` uses `debug.getinfo(f, "S")` to find where the wrapped function was defined; `"S"` also gives `what` (Lua, C or main) and the source.
- `named` uses `debug.getinfo(f, "u").nparams` and `debug.getlocal(f, i)`, which, given a function rather than a stack level, returns the names of its parameters. It turns a positional function into one that takes a table of named arguments. Parameter names exist only if the function was compiled with debug information; stripped bytecode has none.

Wrappers have two costs: an extra call per invocation, and lost identity, since `trace(area)` is a different function from `area`. Wrap at registration time, in one place, and keep a table from wrapper to original if code needs to find the original.

## 12.6 Operator overloading

```lua
-- vec.lua: operator overloading, its rules, and its allocation cost.
package.path = "../ch06/?.lua;" .. package.path
local bench = require("bench")

local Vec = {}
Vec.__index = Vec
local function vec(x, y) return setmetatable({ x = x, y = y }, Vec) end
Vec.__add = function(a, b) return vec(a.x + b.x, a.y + b.y) end
Vec.__mul = function(a, b)                       -- number * vec or vec * number
  if type(a) == "number" then return vec(a * b.x, a * b.y) end
  return vec(a.x * b, a.y * b)
end
Vec.__unm = function(a) return vec(-a.x, -a.y) end
Vec.__eq = function(a, b) return a.x == b.x and a.y == b.y end
Vec.__lt = function(a, b) return a.x * a.x + a.y * a.y < b.x * b.x + b.y * b.y end
Vec.__le = function(a, b) return not (b < a) end
Vec.__tostring = function(a) return ("(%g, %g)"):format(a.x, a.y) end
Vec.__concat = function(a, b) return tostring(a) .. tostring(b) end
function Vec:add_in_place(b) self.x = self.x + b.x; self.y = self.y + b.y; return self end

local a, b = vec(1, 2), vec(3, 4)
print(a + b, 2 * a, a * 2, -a, a == vec(1, 2), a < b, a <= a)
print("concat: " .. a)                         -- string .. Vec uses __concat
print("eq with a non-table:", a == 1, "raw identity:", rawequal(a, vec(1, 2)))

-- Every a + b allocates a new table. In a hot loop that is garbage.
local function with_ops(n) local p = vec(0, 0); for i = 1, n do p = p + b end; return p end
local function in_place(n) local p = vec(0, 0); for i = 1, n do p:add_in_place(b) end; return p end
bench.compare({
  { "p = p + v (allocates)", with_ops },
  { "p:add_in_place(v)",     in_place },
}, { rounds = 5 })
```

Output:

```text
(4, 6)	(2, 4)	(2, 4)	(-1, -2)	true	true	true
concat: (1, 2)
eq with a non-table:	false	raw identity:	false
p = p + v (allocates)        median    185.5 ns  best    183.0 ns  x1.00
p:add_in_place(v)            median     64.9 ns  best     64.6 ns  x0.35
```

On Lua 5.5 the in-place version is also about three times faster. The rules that catch people:

- **Arithmetic metamethods are tried on the left operand first, then the right**, so `2 * a` and `a * 2` both reach `Vec.__mul`, which must check which argument is the number.
- **`__eq` is called only when both operands are tables (or both userdata)** and not primitively equal; `a == 1` is simply false. `rawequal` compares identity.
- **Since Lua 5.4, `__le` is not emulated with `__lt`**; define both if you need both.
- **`__concat`** is called when either operand is not a string or number, so `"concat: " .. a` works.
- **Every operator that returns a new vector allocates a table.** In the benchmark, `p = p + v` is about three times slower than an in-place method, and it generates garbage that the collector must clear. Operators are for clarity in code that is not hot; numeric inner loops should use in-place methods or plain numbers (or, on LuaJIT, FFI structs, Sections 8.2 and 8.3).

## 12.7 Common mistakes

- **Deep `__index` chains in hot code.** Copy methods down, or cache them in locals.
- **`self.super.method(self)`** in multi-level hierarchies: infinite recursion. Name the parent class.
- **Expecting metamethods to be inherited through `__index`.** They are looked up raw on the metatable.
- **Testing a proxy with `next`**, or iterating it without `__pairs`.
- **Assuming a proxy tracks nested changes.**
- **Concatenating untrusted text into generated code** instead of using `%q`.
- **Operators in numeric inner loops**, where each result is a new table.

## 12.8 Summary

Metatables cost something on every access: about double for one `__index` level, more for each further level, a function call for an `__index` function and much more for `__newindex` functions. Copy-down classes make method lookup one level deep and carry metamethods with them; call parents by name. Proxies give read-only views and change tracking but need `__len` and `__pairs`, cannot see nested changes and are invisible to `next`. Generating specialised code with `load` removed almost half the cost of a schema-driven encoder; generate from validated input with `%q` and an empty environment. Wrappers can use `debug.getinfo` and `debug.getlocal` to learn about the functions they wrap. Operator overloading reads well and allocates on every operation.

## Exercises

1. Add `__call` to the class library so that `Dog("Rex")` works as well as `Dog.new("Rex")`, and add `finalize(class)` that copies down again any members added to ancestors after the class was created.
2. Extend `observe` to track nested tables: `__index` should wrap a nested table in its own observing proxy on first access, and changes inside it should mark the outer field as dirty.
3. Write `readonly(t)`, a deep read-only view whose `__newindex` raises an error naming the field, with working `#`, `pairs` and `ipairs`. Show that `rawset` still gets through, and explain why that is acceptable outside a sandbox.
4. Extend `compile` in `codegen.lua` to generate a decoder that parses the encoder's output back into a table, and test the round trip with a name containing quotes, commas and an equals sign.
5. Measure the cost of `memoize` on a function that is cheaper than a table lookup (for example `x + 1`), and state a rule for when memoization pays.
