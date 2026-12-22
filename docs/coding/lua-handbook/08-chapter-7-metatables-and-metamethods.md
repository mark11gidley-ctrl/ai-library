# Chapter 7: Metatables and Metamethods


A metatable is an ordinary table that changes how another value behaves. Through it you can give tables arithmetic, comparison, custom printing, default values, read-only protection, and calling syntax. Metatables are the mechanism behind objects, inheritance, proxies and much of what makes Lua flexible.

## 7.1 setmetatable and getmetatable

Every table can have a metatable. `setmetatable(t, mt)` sets it and returns `t`; `getmetatable(t)` reads it. The fields of the metatable whose names start with two underscores are *metamethods*: functions (or tables) that Lua consults when an operation on `t` would otherwise fail or needs a decision.

```lua
local t = setmetatable({}, {
  __tostring = function(self) return "<a custom table>" end,
})
print(tostring(t))
print(getmetatable(t).__tostring ~= nil)
print(getmetatable("a string").__index == string)   -- strings share one metatable
```

Output:

```text
<a custom table>
true
true
```

From Lua code you can only set the metatables of tables. Other types (strings, userdata) get theirs from C code or the debug library.

## 7.2 Arithmetic and comparison metamethods

| Metamethod | Triggered by |
| --- | --- |
| `__add __sub __mul __div __mod __pow __unm __idiv` | `+ - * / % ^`, unary `-`, `//` |
| `__band __bor __bxor __shl __shr __bnot` | bitwise operators |
| `__concat` | `..` |
| `__len` | `#` |
| `__eq __lt __le` | `==`, `<`, `<=` (and `>`, `>=` by swapping operands) |
| `__call` | calling the table like a function |
| `__tostring`, `__name` | `tostring` and error messages |
| `__index`, `__newindex` | reading or writing absent keys |
| `__close` | a to-be-closed variable leaving scope |
| `__gc`, `__mode` | garbage collection (Chapter 13) |

For a binary operator, Lua checks the first operand for the metamethod, then the second. `__eq` is only called when both operands are tables (or both userdata) and are not already the same object.

Here is a small vector type for 2D positions, the kind every game needs:

```lua
local Vec2 = {}
Vec2.__index = Vec2

local function new(x, y) return setmetatable({ x = x, y = y }, Vec2) end

Vec2.__add = function(a, b) return new(a.x + b.x, a.y + b.y) end
Vec2.__sub = function(a, b) return new(a.x - b.x, a.y - b.y) end
Vec2.__mul = function(a, b)            -- vector * number or number * vector
  if type(a) == "number" then a, b = b, a end
  return new(a.x * b, a.y * b)
end
Vec2.__unm = function(a) return new(-a.x, -a.y) end
Vec2.__eq = function(a, b) return a.x == b.x and a.y == b.y end
Vec2.__tostring = function(a) return ("(%g, %g)"):format(a.x, a.y) end
Vec2.__len = function(a) return math.sqrt(a.x * a.x + a.y * a.y) end

local p = new(1, 2) + new(3, 4)
print(p, 2 * p, -p, p == new(4, 6), #new(3, 4))
```

Output:

```text
(4, 6)	(8, 12)	(-4, -6)	true	5.0
```

## 7.3 `__index`: inheritance of fields

When you read a key that is **absent** from a table, Lua checks the metatable's `__index`:

- If `__index` is a table, Lua looks the key up there (and, if that table also has a metatable, further up the chain).
- If `__index` is a function, Lua calls it with the table and the key, and uses its result.

```lua
local defaults = { colour = "grey", speed = 1 }
local unit = setmetatable({ speed = 4 }, { __index = defaults })
print(unit.speed, unit.colour, rawget(unit, "colour"))

local squares = setmetatable({}, {
  __index = function(t, n)
    local v = n * n
    rawset(t, n, v)        -- cache it, so __index runs only once per key
    return v
  end,
})
print(squares[12], rawget(squares, 12))
```

Output:

```text
4	grey	nil
144	144
```

`rawget` and `rawset` bypass metamethods. They are how a metamethod reaches the real table without triggering itself.

`__index` pointing at a table is the entire basis of method lookup in Lua objects: an object's methods live in its class table, which is the object's `__index` (Chapter 8). It is also why `Vec2.__index = Vec2` appeared above: it lets vectors find methods defined on `Vec2`.

## 7.4 `__newindex`: controlling writes

`__newindex` is called when you assign to an **absent** key. Like `__index`, it can be a function or a table (writes then go to that table instead):

```lua
local function readonly(t)
  return setmetatable({}, {
    __index = t,
    __newindex = function(_, k) error("attempt to modify read-only field " .. tostring(k), 2) end,
    __len = function() return #t end,
  })
end

local DIRS = readonly({ "north", "east", "south", "west" })
print(DIRS[2], #DIRS)
local ok, err = pcall(function() DIRS[5] = "up" end)
print(ok, (err:gsub("^.-:%d+: ", "")))   -- strip the "file:line: " prefix
```

Output:

```text
east	4
false	attempt to modify read-only field 5
```

The level argument `2` to `error` makes the message point at the line that did the assignment, not at the metamethod. The listing strips the "file:line:" prefix from the message because it depends on how the code was loaded.

A *proxy* table like this one stays empty, so every access goes through the metamethods. Proxies let you track or validate every read and write, which is how many game engines expose engine objects to Lua.

## 7.5 `__call`

A table with `__call` can be called like a function. The table is passed as the first argument:

```lua
local Dice = setmetatable({ sides = 6 }, {
  __call = function(self, n)
    return ("rolling %dd%d"):format(n or 1, self.sides)
  end,
})
print(Dice(3), Dice())
```

Output:

```text
rolling 3d6	rolling 1d6
```

Callable tables make good "functors": functions that carry configuration, and constructors such as `Vec2(1, 2)`.

## 7.6 `__close`: deterministic cleanup

A to-be-closed variable calls its value's `__close` metamethod when it goes out of scope, receiving the value and, if the scope ended by an error, the error object:

```lua
local function timer(label)
  return setmetatable({}, {
    __close = function(_, err)
      print(label .. (err and " failed: " .. tostring(err) or " finished"))
    end,
  })
end

local function work(fail)
  local t <close> = timer("job")
  if fail then error("boom", 0) end
  return "result"
end

print(work(false))
print(pcall(work, true))
```

Output:

```text
job finished
result
job failed: boom
false	boom
```

Use `<close>` for anything that must be released: files, locks, database handles, profiling scopes, and in games, temporary state such as a pushed graphics transform.

## 7.7 Pitfalls

- **Metamethods are looked up in the metatable, not the table.** Putting `__add` directly in the object does nothing.
- **`__index` and `__newindex` fire only for absent keys.** Once a key exists in the table, reads and writes go straight to it.
- **`__eq` needs both operands to be tables.** `vec == 5` is simply false.
- **`__lt` results are converted to booleans,** and `__le` is not derived from `__lt` in 5.4 and 5.5: define both if you need both.
- **`#` uses `__len` for tables only if defined;** otherwise it is the border rule from Chapter 5.

## 7.8 Project: Skirmish gets a vector module

Skirmish fighters now have positions on a grid. Moving towards a target and measuring range use `Vec2` with a few methods added:

```lua
local Vec2 = {}
Vec2.__index = Vec2
setmetatable(Vec2, { __call = function(_, x, y) return setmetatable({ x = x, y = y }, Vec2) end })

function Vec2.__add(a, b) return Vec2(a.x + b.x, a.y + b.y) end
function Vec2.__sub(a, b) return Vec2(a.x - b.x, a.y - b.y) end
function Vec2.__eq(a, b) return a.x == b.x and a.y == b.y end
function Vec2.__tostring(a) return ("(%d,%d)"):format(a.x, a.y) end

-- grid distance where diagonal steps cost 1 (Chebyshev distance)
function Vec2:dist(o) return math.max(math.abs(self.x - o.x), math.abs(self.y - o.y)) end

local function sign(n) return n > 0 and 1 or n < 0 and -1 or 0 end
function Vec2:step_towards(o)
  local d = o - self
  return self + Vec2(sign(d.x), sign(d.y))
end

local pip, grub = Vec2(1, 1), Vec2(5, 3)
while pip:dist(grub) > 1 do
  pip = pip:step_towards(grub)
  print("Pip moves to " .. tostring(pip) .. ", range " .. pip:dist(grub))
end
```

Output:

```text
Pip moves to (2,2), range 3
Pip moves to (3,3), range 2
Pip moves to (4,3), range 1
```

The method syntax `pip:dist(grub)` is explained fully in the next chapter. For now, read `a:f(b)` as `a.f(a, b)`, and notice that `pip` finds `dist` through `__index`.

## 7.9 Metamethod reference

Every metamethod is an ordinary field of the metatable whose name starts with two underscores. Lua looks for it only when the normal operation fails or is not defined for the operand types.

| Field | Triggered by | Notes |
| --- | --- | --- |
| `__index` | reading an absent key | a table (looked up next) or a function `(t, k)` |
| `__newindex` | assigning to an absent key | a table (assignment goes there) or a function `(t, k, v)` |
| `__call` | `t(...)` | receives the table first, then the arguments |
| `__tostring` | `tostring(t)`, `print(t)` | must return a string |
| `__name` | error messages and `tostring` | a string naming the type |
| `__len` | `#t` | |
| `__eq` | `==`, `~=` | only called when both operands are tables or both userdata, and not raw-equal |
| `__lt`, `__le` | `<`, `>`, `<=`, `>=` | `a > b` is evaluated as `b < a` |
| `__add`, `__sub`, `__mul`, `__div`, `__mod`, `__pow`, `__unm`, `__idiv` | arithmetic | Lua tries the left operand first, then the right |
| `__band`, `__bor`, `__bxor`, `__shl`, `__shr`, `__bnot` | bitwise operators | |
| `__concat` | `..` | called when either operand is not a string or number |
| `__close` | a `<close>` variable going out of scope | receives the value and the error, if any |
| `__gc` | garbage collection of the table | must be in the metatable when `setmetatable` is called |
| `__mode` | weak references | `"k"`, `"v"` or `"kv"` |
| `__metatable` | `getmetatable`, `setmetatable` | protects the metatable from being read or replaced |
| `__pairs` | `pairs(t)` | returns an iterator triple |

The `raw` functions bypass metamethods, which is essential inside a metamethod that must touch the real table without calling itself again: `rawget(t, k)`, `rawset(t, k, v)`, `rawequal(a, b)` and `rawlen(t)`.

## 7.10 Proxies: read-only tables and change tracking

A *proxy* is an empty table whose metatable forwards every access to a hidden real table. Because the proxy itself stays empty, `__index` and `__newindex` fire on every read and write, which lets you validate, log or forbid them. A read-only view of game constants is the classic use:

```lua
local function readonly(t, name)
  return setmetatable({}, {
    __index = t,
    __newindex = function(_, k)
      error(("attempt to change read-only field '%s' of %s"):format(tostring(k), name), 2)
    end,
    __len = function() return #t end,
    __pairs = function() return next, t, nil end,
    __metatable = false,                  -- getmetatable returns false; setmetatable fails
  })
end

local RULES = readonly({ max_hp = 30, crit = 2, teams = 2 }, "RULES")
print(RULES.max_hp, rawget(RULES, "max_hp"))
local ok, err = pcall(function() RULES.max_hp = 999 end)
print(ok, (err:gsub("^.-:%d+: ", "")))
print(getmetatable(RULES), (pcall(setmetatable, RULES, {})))
local n = 0
for k, v in pairs(RULES) do n = n + 1 end
print("fields:", n)
```

Output:

```text
30	nil
false	attempt to change read-only field 'max_hp' of RULES
false	false
fields:	3
```

Two limits are worth knowing. The protection is shallow: a nested table reached through the proxy can still be changed unless it is wrapped too. And `rawset` on the proxy still works, so a read-only proxy guards against mistakes, not against deliberate tampering. For untrusted code, use a sandbox (Chapter 16).

## 7.11 Weak tables and memoisation

Normally a table keeps its keys and values alive. A metatable with `__mode = "k"` makes the keys *weak*: if nothing else refers to a key object, the garbage collector may remove the entry. `"v"` makes the values weak. Weak tables let you attach data to objects you do not own, or cache results, without causing memory leaks:

```lua
local cache = setmetatable({}, { __mode = "k" })   -- entity -> computed data
local function bounding_box(entity)
  local box = cache[entity]
  if not box then
    box = { entity.x - 1, entity.y - 1, entity.x + 1, entity.y + 1 }
    cache[entity] = box
  end
  return box
end

local e = { x = 5, y = 5 }
print(table.concat(bounding_box(e), " "), bounding_box(e) == bounding_box(e))
local count = 0
for _ in pairs(cache) do count = count + 1 end
print("before:", count)
e = nil                                   -- drop the only strong reference
collectgarbage(); collectgarbage()
count = 0
for _ in pairs(cache) do count = count + 1 end
print("after:", count)
```

Output:

```text
4 4 6 6	true
before:	1
after:	0
```

Weak tables only drop *collectable* values: tables, functions, threads and full userdata. Strings and numbers are values, not objects, so a cache keyed by strings never shrinks on its own; give it a size limit instead.

## 7.12 Debugging metatables

When metatable code misbehaves, the cause is usually one of a few things:

| Symptom | Likely cause |
| --- | --- |
| `stack overflow` inside `__index` or `__newindex` | the metamethod reads or writes the same table normally; use `rawget` and `rawset` |
| `__newindex` never fires | the key already exists in the table; `__newindex` only sees absent keys |
| `__eq` never called | one operand is not a table, or both are the same table |
| `__gc` never runs | the field was added after `setmetatable`; set it first |
| `__lt` works but `<=` fails on 5.4 | Lua 5.4 no longer derives `__le` from `__lt`; define both |
| methods missing on an object | `__index` points at the wrong table, or the metatable was replaced |

A quick way to see what a value really holds is to print its raw contents and its metatable side by side:

```lua
local function inspect(v)
  local mt = getmetatable(v)
  local keys = {}
  for k in next, v do keys[#keys + 1] = tostring(k) end  -- next ignores __pairs
  table.sort(keys)
  print("raw keys: " .. table.concat(keys, ","), "metatable: " .. (mt and "yes" or "no"))
end
local Base = { greet = function() return "hi" end }
local obj = setmetatable({ name = "Ada" }, { __index = Base })
inspect(obj)
print(obj.greet(), rawget(obj, "greet"))
```

Output:

```text
raw keys: name	metatable: yes
hi	nil
```

## 7.13 Summary

- A metatable holds metamethods that define how a value behaves under operators and access.
- Arithmetic, comparison, `__tostring`, `__len` and `__call` make tables behave like built-in values.
- `__index` supplies absent keys, from a table (inheritance) or a function (computed values).
- `__newindex` intercepts writes to absent keys; proxies use both to observe all access.
- `__close` gives deterministic cleanup with `<close>` variables.

## Exercises

1. Add `__div`, `__lt` (by length) and a `normalized` method to `Vec2`.
2. Write `default_table(d)` that returns a table where every absent key reads as `d`.
3. Write `tracked(t)` that returns a proxy which prints every read and write of `t`.
4. Write a `Fraction` type with `__add`, `__mul`, `__eq`, `__lt` and `__tostring`, always kept in lowest terms.
5. Write a `<close>`-based helper `with_indent()` that increases a global indentation level for the rest of the block and restores it afterwards, even on error.
6. Make `readonly` deep: wrap nested tables in read-only proxies when they are read, and cache the wrappers in a weak table so each nested table gets one proxy.
7. Write `memoize(f)` for a one-argument function, using a table with weak values so results can be collected, and count how many times `f` really runs.
