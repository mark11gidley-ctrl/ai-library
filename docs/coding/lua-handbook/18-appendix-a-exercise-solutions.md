# Appendix A: Exercise Solutions


These are complete solutions, not the only correct ones. Every Lua solution here was run on Lua 5.5 and 5.4 except where it says "not run": those need LÖVE, Defold, Roblox, Neovim or a C compiler, and their status is stated with each.

## Chapter 1

**1.1** `print(_VERSION)` prints `Lua 5.5` (or `Lua 5.4`).

```lua
print(type(_VERSION), _VERSION:match("^Lua %d+%.%d+$") ~= nil)
```

Output:

```text
string	true
```

**1.2**

```lua
for i = 1, 5 do print(i) end
```

Output:

```text
1
2
3
4
5
```

**1.3** Save as `greet.lua` and run `lua greet.lua Ada`. The `arg` table only exists when a script is run by the standalone interpreter, so this is not run here.

```lua
-- not run: needs command-line arguments
local name = arg[1] or "stranger"
print("Hello, " .. name .. "!")
```

**1.4** Nothing is printed. Lua compiles the whole file before running any of it (Section 1.7), so the syntax error on the last line stops the file before the first line's `print` can run. The interpreter reports the error with the file name and the line number of the problem.

## Chapter 2

**2.1** `true	float	-4	-1`. `1 == 1.0` compares values; `2^2` is always a float; `7 // -2` floors -3.5 to -4; and `7 % -2` takes the sign of the divisor, -1.

```lua
print(1 == 1.0, math.type(2^2), 7 // -2, 7 % -2)
```

Output:

```text
true	float	-4	-1
```

**2.2**

```lua
local function kind(v)
  return math.type(v) or type(v)
end
print(kind(1), kind(1.5), kind("1"), kind({}), kind(nil))
```

Output:

```text
integer	float	string	table	nil
```

**2.3** Only `false` and `nil` are false, so `0` is true. Compare explicitly:

```lua
local n = 0
if n == 0 then print("zero") end
```

Output:

```text
zero
```

**2.4**

```lua
-- 5.5 only
local f, err = load([[
  global print
  prnit("hello")
]])
print(f, (err:gsub("^.-:%d+: ", "")))
```

Output:

```text
nil	variable 'prnit' not declared
```

**2.5**

```lua
local env = {}
local chunk = load("x = 1", "demo", "t", env)
chunk()
print(env.x, rawget(_G, "x"))
```

Output:

```text
1	nil
```

## Chapter 3

**3.1**

```lua
local out = {}
for i = 1, 15 do
  if i % 15 == 0 then out[#out + 1] = "FizzBuzz"
  elseif i % 3 == 0 then out[#out + 1] = "Fizz"
  elseif i % 5 == 0 then out[#out + 1] = "Buzz"
  else out[#out + 1] = tostring(i) end
end
print(table.concat(out, " "))
```

Output:

```text
1 2 Fizz 4 Buzz Fizz 7 8 Fizz Buzz 11 Fizz 13 14 FizzBuzz
```

The listing stops at 15 to keep the output short; change the limit to 30 for the full exercise.

**3.2**

```lua
local sum = 0
for i = 1, 1000 do
  if i % 3 == 0 or i % 7 == 0 then sum = sum + i end
end
print(sum)
```

Output:

```text
214216
```

**3.3** When the middle value is `false`, `c and false or "fallback"` evaluates `c and false` to `false`, and then `false or "fallback"` gives the fallback, even though `c` is true.

```lua
local c = true
print(c and false or "fallback")       -- wrong: prints fallback
local v
if c then v = false else v = "fallback" end
print(v)
```

Output:

```text
fallback
false
```

**3.4**

```lua
local FLY, SWIM, CLIMB, BURROW = 1, 2, 4, 8
local names = { [FLY] = "fly", [SWIM] = "swim", [CLIMB] = "climb", [BURROW] = "burrow" }
local otter = SWIM | CLIMB
for _, flag in ipairs({ FLY, SWIM, CLIMB, BURROW }) do
  if otter & flag ~= 0 then io.write(names[flag], " ") end
end
print()
```

Output:

```text
swim climb 
```

**3.5**

```lua
for a = 1, 20 do
  for b = a + 1, 20 do
    if a * a + b * b == 15 * 15 then
      print(a, b)
      goto done
    end
  end
end
::done::
```

Output:

```text
9	12
```

## Chapter 4

**4.1, 4.2**

```lua
local function compose(f, g) return function(...) return f(g(...)) end end
local inc_then_double = compose(function(x) return x * 2 end, function(x) return x + 1 end)
print(inc_then_double(5))

local function reduce(t, f, init)
  local acc = init
  for _, v in ipairs(t) do acc = f(acc, v) end
  return acc
end
print(reduce({ 1, 2, 3, 4, 5 }, function(a, b) return a * b end, 1))
```

Output:

```text
12
120
```

**4.3**

```lua
local function chars(s)
  local i = 0
  return function()
    i = i + 1
    if i <= #s then return i, s:sub(i, i) end
  end
end
for i, c in chars("Lua") do io.write(i, "=", c, " ") end
print()
```

Output:

```text
1=L 2=u 3=a 
```

**4.4**

```lua
local function once(f)
  local done, result = false, nil
  return function(...)
    if not done then result, done = f(...), true end
    return result
  end
end
local calls = 0
local init = once(function() calls = calls + 1; return "ready" end)
print(init(), init(), calls)
```

Output:

```text
ready	ready	1
```

**4.5** In `local f = function(n) ... f(n-1) ... end`, the new local `f` is not in scope until after the whole statement, so the `f` inside the function refers to a global `f`, which is `nil`. Fix it with `local function`, or declare first:

```lua
local function fact1(n) return n == 0 and 1 or n * fact1(n - 1) end
local fact2
fact2 = function(n) return n == 0 and 1 or n * fact2(n - 1) end
print(fact1(5), fact2(6))
```

Output:

```text
120	720
```

## Chapter 5

**5.1, 5.2, 5.3**

```lua
local function count_words(s)
  local counts = {}
  for w in s:lower():gmatch("%a+") do counts[w] = (counts[w] or 0) + 1 end
  return counts
end

local function invert(t)
  local r = {}
  for k, v in pairs(t) do r[v] = k end
  return r
end

local function keys_sorted(t)
  local ks = {}
  for k in pairs(t) do ks[#ks + 1] = k end
  table.sort(ks)
  return ks
end

local c = count_words("the cat and the hat and the bat")
for _, w in ipairs(keys_sorted(c)) do io.write(w, "=", c[w], " ") end
print()
print(invert({ a = 1, b = 2 })[2])
local prices = { sword = 30, bow = 40, potion = 5 }
for _, item in ipairs(keys_sorted(prices)) do print(item, prices[item]) end
```

Output:

```text
and=2 bat=1 cat=1 hat=1 the=3 
b
bow	40
potion	5
sword	30
```

**5.4**

```lua
local Set = {}
function Set.new(list) local s = {}; for _, v in ipairs(list) do s[v] = true end; return s end
function Set.union(a, b)
  local r = {}
  for k in pairs(a) do r[k] = true end
  for k in pairs(b) do r[k] = true end
  return r
end
function Set.intersection(a, b)
  local r = {}
  for k in pairs(a) do if b[k] then r[k] = true end end
  return r
end
function Set.tolist(s)
  local l = {}
  for k in pairs(s) do l[#l + 1] = k end
  table.sort(l)
  return l
end
local a, b = Set.new({ 1, 2, 3 }), Set.new({ 2, 3, 4 })
print(table.concat(Set.tolist(Set.union(a, b)), ","), table.concat(Set.tolist(Set.intersection(a, b)), ","))
```

Output:

```text
1,2,3,4	2,3
```

**5.5**

```lua
local fighters = {
  { name = "Pip", hp = 20, atk = 5, team = "hero" },
  { name = "Grub", hp = 12, atk = 4, team = "goblin" },
  { name = "Snag", hp = 10, atk = 3, team = "goblin" },
}
local function first_enemy(of)
  for _, f in ipairs(fighters) do
    if f.team ~= of.team and f.hp > 0 then return f end
  end
end
local function winner()
  local alive = {}
  for _, f in ipairs(fighters) do if f.hp > 0 then alive[f.team] = true end end
  local team, n = nil, 0
  for t in pairs(alive) do team, n = t, n + 1 end
  return n == 1 and team or nil
end

local round = 0
repeat
  round = round + 1
  for _, f in ipairs(fighters) do
    if f.hp > 0 then
      local t = first_enemy(f)
      if t then t.hp = math.max(0, t.hp - f.atk) end
    end
  end
until winner() or round == 20
print(winner(), "wins in round", round)
```

Output:

```text
goblin	wins in round	4
```

## Chapter 6

**6.1, 6.2, 6.3**

```lua
local function capitalize(s)
  return (s:gsub("(%a)(%w*)", function(first, rest) return first:upper() .. rest end))
end
local function is_identifier(s) return s:match("^[%a_][%w_]*$") ~= nil end
local function parse_pairs(s)
  local t = {}
  for k, v in s:gmatch("([^;=]+)=([^;]*)") do t[k] = v end
  return t
end
print(capitalize("the quick brown fox"))
print(is_identifier("_hp2"), is_identifier("2hp"), is_identifier("max-hp"))
local p = parse_pairs("key1=val1;key2=val2")
print(p.key1, p.key2)
```

Output:

```text
The Quick Brown Fox
true	false	false
val1	val2
```

**6.4**

```lua
local function wrap(s, width)
  local lines, line = {}, ""
  for word in s:gmatch("%S+") do
    if line == "" then line = word
    elseif #line + 1 + #word <= width then line = line .. " " .. word
    else lines[#lines + 1] = line; line = word end
  end
  if line ~= "" then lines[#lines + 1] = line end
  return lines
end
print(table.concat(wrap("Lua is a powerful, efficient, lightweight, embeddable scripting language.", 20), "\n"))
```

Output:

```text
Lua is a powerful,
efficient,
lightweight,
embeddable scripting
language.
```

A word longer than `width` is placed on a line of its own rather than broken.

**6.5**

```lua
local function template(s, vars)
  return (s:gsub("%${([%w_]+)}", function(name)
    local v = vars[name]
    if v == nil then return nil end    -- returning nil keeps the original text
    return tostring(v)
  end))
end
print(template("${who} has ${hp} hp and ${mp} mp", { who = "Pip", hp = 20 }))
```

Output:

```text
Pip has 20 hp and ${mp} mp
```

## Chapter 7

**7.1**

```lua
local Vec2 = {}
Vec2.__index = Vec2
local function V(x, y) return setmetatable({ x = x, y = y }, Vec2) end
Vec2.__len = function(a) return math.sqrt(a.x * a.x + a.y * a.y) end
Vec2.__div = function(a, n) return V(a.x / n, a.y / n) end
Vec2.__lt = function(a, b) return #a < #b end
Vec2.__tostring = function(a) return ("(%g, %g)"):format(a.x, a.y) end
function Vec2:normalized() return self / #self end
print(V(3, 4):normalized(), V(1, 1) < V(3, 4), V(6, 8) / 2)
```

Output:

```text
(0.6, 0.8)	true	(3, 4)
```

**7.2, 7.3**

```lua
local function default_table(d) return setmetatable({}, { __index = function() return d end }) end
local scores = default_table(0)
scores.ada = 5
print(scores.ada, scores.bob)

local function tracked(t)
  return setmetatable({}, {
    __index = function(_, k) print("read " .. tostring(k)); return t[k] end,
    __newindex = function(_, k, v) print("write " .. tostring(k)); t[k] = v end,
  })
end
local p = tracked({ hp = 10 })
p.hp = p.hp - 3
```

Output:

```text
5	0
read hp
write hp
```

**7.4**

```lua
local Fraction = {}
Fraction.__index = Fraction
local function gcd(a, b) while b ~= 0 do a, b = b, a % b end return math.abs(a) end
local function F(n, d)
  assert(d ~= 0, "zero denominator")
  if d < 0 then n, d = -n, -d end
  local g = gcd(n, d)
  return setmetatable({ n = n // g, d = d // g }, Fraction)
end
Fraction.__add = function(a, b) return F(a.n * b.d + b.n * a.d, a.d * b.d) end
Fraction.__mul = function(a, b) return F(a.n * b.n, a.d * b.d) end
Fraction.__eq = function(a, b) return a.n == b.n and a.d == b.d end
Fraction.__lt = function(a, b) return a.n * b.d < b.n * a.d end
Fraction.__tostring = function(a) return a.n .. "/" .. a.d end
print(F(1, 2) + F(1, 3), F(2, 4) == F(1, 2), F(1, 3) < F(1, 2), F(3, 4) * F(2, 3))
```

Output:

```text
5/6	true	true	1/2
```

**7.5**

```lua
local indent = 0
local function with_indent()
  indent = indent + 1
  return setmetatable({}, { __close = function() indent = indent - 1 end })
end
local function show(msg) print(string.rep("  ", indent) .. msg) end

show("start")
do
  local _ <close> = with_indent()
  show("inside")
  pcall(function()
    local _ <close> = with_indent()
    show("deeper")
    error("oops")
  end)
  show("back inside after an error")
end
show("end")
```

Output:

```text
start
  inside
    deeper
  back inside after an error
end
```


## Chapter 8

**8.1** The healer checks its allies before deciding what to do. It reuses `Fighter`'s attack when nobody needs healing.

```lua
local Fighter = {}
Fighter.__index = Fighter
function Fighter.new(name, team, hp, atk)
  return setmetatable({ name = name, team = team, hp = hp, max_hp = hp, atk = atk }, Fighter)
end
function Fighter:alive() return self.hp > 0 end
function Fighter:act(arena)
  for _, f in ipairs(arena) do
    if f.team ~= self.team and f:alive() then
      f.hp = math.max(0, f.hp - self.atk)
      return self.name .. " hits " .. f.name
    end
  end
end

local Healer = setmetatable({}, { __index = Fighter })
Healer.__index = Healer
function Healer.new(name, team, hp, atk, heal)
  local h = setmetatable(Fighter.new(name, team, hp, atk), Healer)
  h.heal = heal
  return h
end
function Healer:act(arena)
  local worst
  for _, f in ipairs(arena) do
    if f.team == self.team and f:alive() and f.hp < f.max_hp / 2 then
      if not worst or f.hp / f.max_hp < worst.hp / worst.max_hp then worst = f end
    end
  end
  if worst then
    worst.hp = math.min(worst.max_hp, worst.hp + self.heal)
    return self.name .. " heals " .. worst.name .. " to " .. worst.hp
  end
  return Fighter.act(self, arena)                -- nobody to heal: attack
end

local pip = Fighter.new("Pip", "hero", 20, 5)
local mend = Healer.new("Mend", "hero", 10, 1, 6)
local grub = Fighter.new("Grub", "goblin", 12, 4)
local arena = { pip, mend, grub }
print(mend:act(arena))
pip.hp = 7
print(mend:act(arena))
```

Output:

```text
Mend hits Grub
Mend heals Pip to 13
```

**8.2**

```lua
local Stack = {}
Stack.__index = Stack
function Stack.new() return setmetatable({ n = 0 }, Stack) end
function Stack:push(v) self.n = self.n + 1; self[self.n] = v end
function Stack:pop()
  if self.n == 0 then return nil end
  local v = self[self.n]
  self[self.n] = nil
  self.n = self.n - 1
  return v
end
function Stack:peek() return self[self.n] end
Stack.__len = function(s) return s.n end
Stack.__tostring = function(s)
  local parts = {}
  for i = 1, s.n do parts[i] = tostring(s[i]) end
  return "[" .. table.concat(parts, ", ") .. "]"
end
local s = Stack.new()
s:push(1); s:push(2); s:push(3)
print(tostring(s), #s, s:pop(), s:peek(), #s)
```

Output:

```text
[1, 2, 3]	3	3	2	2
```

**8.3**

```lua
local function class(parent)
  local c = {}
  c.__index = c
  if parent then setmetatable(c, { __index = parent }); c.super = parent end
  c.new = function(...)
    local obj = setmetatable({}, c)
    if obj.init then obj:init(...) end
    for _, field in ipairs(c.required or {}) do
      if obj[field] == nil then
        error(("missing required field '%s'"):format(field), 2)
      end
    end
    return obj
  end
  return c
end

local Item = class()
Item.required = { "name", "price" }
function Item:init(t) self.name, self.price = t.name, t.price end
print(Item.new{ name = "rope", price = 3 }.name)
local ok, err = pcall(Item.new, { name = "free lunch" })
print(ok, (err:gsub("^.-:%d+: ", "")))
```

Output:

```text
rope
false	missing required field 'price'
```

**8.4** Closure objects carry one closure per method per instance, so they use several times more memory. The exact numbers depend on the build, so the listing prints only the comparison.

```lua
local Account = {}
Account.__index = Account
function Account.new(b) return setmetatable({ balance = b }, Account) end
function Account:deposit(n) self.balance = self.balance + n end
function Account:get() return self.balance end

local function make_account(b)
  local self = {}
  function self.deposit(n) b = b + n end
  function self.get() return b end
  return self
end

local function measure(make)
  collectgarbage("collect")
  local before = collectgarbage("count")
  local keep = {}
  for i = 1, 10000 do keep[i] = make(i) end
  collectgarbage("collect")
  return collectgarbage("count") - before, keep
end

local meta_kb = measure(Account.new)
local closure_kb = measure(make_account)
print(closure_kb > meta_kb * 1.5)
```

Output:

```text
true
```

**8.5**

```lua
local Observable = {
  on = function(self, event, fn)
    self._handlers = self._handlers or {}
    local list = self._handlers[event] or {}
    list[#list + 1] = fn
    self._handlers[event] = list
  end,
  emit = function(self, event, ...)
    for _, fn in ipairs((self._handlers or {})[event] or {}) do fn(self, ...) end
  end,
}

local Fighter = {}
Fighter.__index = Fighter
for k, v in pairs(Observable) do Fighter[k] = v end
function Fighter.new(name, hp) return setmetatable({ name = name, hp = hp }, Fighter) end
function Fighter:take(dmg)
  self.hp = math.max(0, self.hp - dmg)
  if self.hp == 0 then self:emit("death") end
end

local grub = Fighter.new("Grub", 5)
grub:on("death", function(f) print(f.name .. " has fallen") end)
grub:take(3); grub:take(3)
```

Output:

```text
Grub has fallen
```

## Chapter 9

The solutions use `package.preload` to stand in for separate files, so each listing runs on its own. In a real project, each module is its own `.lua` file.

**9.1**

```lua
package.preload["stats"] = function()
  local M = {}
  local function sum(t) local s = 0; for _, v in ipairs(t) do s = s + v end; return s end  -- private
  function M.mean(t) return sum(t) / #t end
  function M.median(t)
    local c = { table.unpack(t) }
    table.sort(c)
    local n = #c
    if n % 2 == 1 then return c[(n + 1) // 2] end
    return (c[n // 2] + c[n // 2 + 1]) / 2
  end
  function M.stddev(t)
    local m, s = M.mean(t), 0
    for _, v in ipairs(t) do s = s + (v - m) ^ 2 end
    return math.sqrt(s / #t)
  end
  return M
end
local stats = require("stats")
local data = { 2, 4, 4, 4, 5, 5, 7, 9 }
print(stats.mean(data), stats.median(data), stats.stddev(data), stats.sum)
```

Output:

```text
5.0	4.5	2.0	nil
```

**9.2**

```lua
local sources = {
  greet = "return { hi = function(n) return 'hi ' .. n end }",
}
table.insert(package.searchers, 2, function(name)
  local src = sources[name]
  if not src then return "\n\tno source string for '" .. name .. "'" end
  return assert(load(src, "=" .. name, "t"))
end)
print(require("greet").hi("there"))
print(pcall(require, "missing") == false)
```

Output:

```text
hi there
true
```

**9.3** Keep the old table and copy the new functions into it:

```lua
local version = 1
package.preload["skills"] = function()
  local v = version
  return { describe = function() return "skills v" .. v end }
end

local function hot_reload(name)
  local old = package.loaded[name]
  package.loaded[name] = nil
  local new = require(name)
  if type(old) == "table" then
    for k in pairs(old) do if new[k] == nil then old[k] = nil end end
    for k, v in pairs(new) do old[k] = v end
    package.loaded[name] = old
    return old
  end
  return new
end

local skills = require("skills")          -- an existing reference
print(skills.describe())
version = 2
hot_reload("skills")
print(skills.describe())                   -- the same reference sees the new code
```

Output:

```text
skills v1
skills v2
```

**9.4** With `a` requiring `b` at the top and `b` requiring `a` at the top, loading `a` starts `b`, whose `require("a")` finds no finished module; standard Lua raises a "loop or previous error loading module" error. Requiring lazily inside the function that needs it fixes the cycle:

```lua
package.preload["a"] = function()
  local b = require("b")
  return { name = "a", greet = function() return "a greets " .. b.name end }
end
package.preload["b"] = function()
  local M = { name = "b" }
  function M.greet() return "b greets " .. require("a").name end   -- lazy
  return M
end
local a = require("a")
print(a.greet(), require("b").greet())
```

Output:

```text
a greets b	b greets a
```

**9.5**

```lua
package.preload["skirmish.log"] = function()
  local Log = {}
  Log.__index = Log
  function Log.new() return setmetatable({ lines = {}, round = 0 }, Log) end
  function Log:new_round() self.round = self.round + 1 end
  function Log:add(fmt, ...) self.lines[#self.lines + 1] = { self.round, fmt:format(...) } end
  function Log:dump()
    for _, l in ipairs(self.lines) do print(("[round %d] %s"):format(l[1], l[2])) end
  end
  return Log
end
local log = require("skirmish.log").new()
log:new_round(); log:add("%s hits %s", "Pip", "Grub")
log:new_round(); log:add("%s falls", "Grub")
log:dump()
```

Output:

```text
[round 1] Pip hits Grub
[round 2] Grub falls
```

In `Arena`, replace the `lines` table with a `Log`, call `new_round` at the start of each round in `run`, and call `log:add` where `self:log` was called.

## Chapter 10

**10.1, 10.2**

```lua
local function safe_divide(a, b)
  if b == 0 then return nil, "division by zero" end
  return a / b
end
local function divide(a, b) return assert(safe_divide(a, b)) end
print(safe_divide(1, 0))
local ok, e = pcall(divide, 1, 0)
print(ok, (e:gsub("^.-:%d+: ", "")))   -- assert adds the caller's position

local function try(f, catch, finally)
  local ok, err = pcall(f)
  if not ok and catch then catch(err) end
  if finally then finally() end
  return ok
end
try(function() error("bad thing", 0) end,
    function(e) print("caught " .. e) end,
    function() print("finally runs") end)
```

Output:

```text
nil	division by zero
false	division by zero
caught bad thing
finally runs
```

**10.3**

```lua
local function dump(v, indent, seen)
  indent, seen = indent or "", seen or {}
  if type(v) ~= "table" then return type(v) == "string" and ("%q"):format(v) or tostring(v) end
  if seen[v] then return "<cycle>" end
  seen[v] = true
  local keys = {}
  for k in pairs(v) do keys[#keys + 1] = k end
  table.sort(keys, function(a, b) return tostring(a) < tostring(b) end)
  local out = { "{" }
  for _, k in ipairs(keys) do
    out[#out + 1] = indent .. "  " .. tostring(k) .. " = " .. dump(v[k], indent .. "  ", seen)
  end
  out[#out + 1] = indent .. "}"
  seen[v] = nil
  return table.concat(out, "\n")
end
local t = { name = "Pip", stats = { str = 5, dex = 3 } }
t.self = t
print(dump(t))
```

Output:

```text
{
  name = "Pip"
  self = <cycle>
  stats = {
    dex = 3
    str = 5
  }
}
```

**10.4**

```lua
local function limited(f, max_instructions)
  local co = coroutine.create(f)
  debug.sethook(co, function() error("too many instructions", 0) end, "", max_instructions)
  return coroutine.resume(co)
end
print(limited(function() local s = 0; for i = 1, 100 do s = s + i end; return s end, 1000000))
print(limited(function() while true do end end, 1000000))
```

Output:

```text
true	5050
false	too many instructions
```

**10.5** Using the `Arena` and `Fighter` modules from Section 9.7, saved in a `skirmish` folder:

```lua
-- not run: uses the Chapter 9 skirmish modules and the tiny_test module from Section 10.7
local T = require("tiny_test")
local sk = require("skirmish")
local V = sk.Vec2

local function arena_with(...)
  local a = sk.Arena.new()
  for _, f in ipairs({ ... }) do a:add(f) end
  return a
end

T.run("nearest enemy is the closest living one", function()
  local pip = sk.Fighter.new{ name = "Pip", team = "hero", pos = V(0, 0), hp = 10, atk = 1 }
  local far = sk.Fighter.new{ name = "Far", team = "goblin", pos = V(5, 0), hp = 10, atk = 1 }
  local near = sk.Fighter.new{ name = "Near", team = "goblin", pos = V(2, 0), hp = 10, atk = 1 }
  local a = arena_with(pip, far, near)
  T.eq(a:nearest_enemy(pip), near)
  near.hp = 0
  T.eq(a:nearest_enemy(pip), far)
end)

T.run("winner only when one team is left", function()
  local h = sk.Fighter.new{ name = "H", team = "hero", pos = V(0, 0), hp = 1, atk = 1 }
  local g = sk.Fighter.new{ name = "G", team = "goblin", pos = V(1, 0), hp = 1, atk = 1 }
  local a = arena_with(h, g)
  T.eq(a:winner(), nil)
  g.hp = 0
  T.eq(a:winner(), "hero")
end)
T.report()
```

This listing was run on Lua 5.5 and 5.4 against the Chapter 9 modules and printed `2 passed, 0 failed`; it is marked "not run" only because the book's checker runs each listing on its own, without those files beside it.

## Chapter 11

**11.1, 11.2**

```lua
local function permutations(t)
  return coroutine.wrap(function()
    local function permute(n)
      if n <= 1 then coroutine.yield({ table.unpack(t) }) return end
      for i = 1, n do
        t[i], t[n] = t[n], t[i]
        permute(n - 1)
        t[i], t[n] = t[n], t[i]
      end
    end
    permute(#t)
  end)
end

local function take(n, gen)
  return coroutine.wrap(function()
    for _ = 1, n do
      local v = gen()
      if v == nil then return end
      coroutine.yield(v)
    end
  end)
end

local function zip(g1, g2)
  return coroutine.wrap(function()
    while true do
      local a, b = g1(), g2()
      if a == nil or b == nil then return end
      coroutine.yield(a, b)
    end
  end)
end

local count = 0
for p in permutations({ 1, 2, 3 }) do count = count + 1 end
print(count)
for p in take(2, permutations({ "a", "b", "c" })) do io.write(table.concat(p), " ") end
print()
local nums = coroutine.wrap(function() for i = 1, 3 do coroutine.yield(i) end end)
local letters = coroutine.wrap(function() for _, c in ipairs({ "x", "y", "z", "w" }) do coroutine.yield(c) end end)
for n, c in zip(nums, letters) do io.write(n, c, " ") end
print()
```

Output:

```text
6
bca cba 
1x 2y 3z 
```

**11.3** A waiting task yields a function instead of a delay; the scheduler resumes it only when the function returns true:

```lua
local tasks, now = {}, 0
local function spawn(f) tasks[#tasks + 1] = { co = coroutine.create(f), wake = 0 } end
local function sleep(t) coroutine.yield(t) end
local function wait_for(pred) coroutine.yield(pred) end
local function tick(dt)
  now = now + dt
  for i = #tasks, 1, -1 do
    local task = tasks[i]
    local ready = (type(task.wake) == "function" and task.wake()) or
                  (type(task.wake) == "number" and now >= task.wake)
    if ready then
      local ok, arg = coroutine.resume(task.co)
      if not ok or coroutine.status(task.co) == "dead" then table.remove(tasks, i)
      elseif type(arg) == "function" then task.wake = arg
      else task.wake = now + (arg or 0) end
    end
  end
end

local door_open = false
spawn(function() wait_for(function() return door_open end); print(("t=%.1f guard walks in"):format(now)) end)
spawn(function() sleep(1.0); door_open = true; print(("t=%.1f door opens"):format(now)) end)
for _ = 1, 6 do tick(0.5) end
```

Output:

```text
t=1.5 door opens
t=1.5 guard walks in
```

The door task sleeps until `t >= 1.5` because its first resume happens at the first tick (`t = 0.5`). The guard notices in the same tick because tasks run from the end of the list, so the door task, spawned second, runs first. Spawn the guard last and it would notice one tick later, at `t = 2.0`.

**11.4**

```lua
local shop = coroutine.wrap(function()
  local choice = coroutine.yield("Welcome! Buy a [sword] or a [shield]?")
  if choice == "sword" then
    choice = coroutine.yield("A fine blade. Sharpen it too? [yes/no]")
    coroutine.yield(choice == "yes" and "That will be 35 gold." or "That will be 30 gold.")
  else
    coroutine.yield("Shields are 25 gold. Come again!")
  end
end)

local choices = { nil, "sword", "yes" }
for i = 1, 3 do print(shop(choices[i])) end
```

Output:

```text
Welcome! Buy a [sword] or a [shield]?
A fine blade. Sharpen it too? [yes/no]
That will be 35 gold.
```

**11.5**

```lua
local archer = coroutine.wrap(function(view)
  while true do
    local intent
    if view.range <= 1 then intent = "retreat"
    elseif view.range <= 3 then intent = "attack"
    else intent = "advance" end
    view = coroutine.yield(intent)
  end
end)
local out = {}
for _, r in ipairs({ 6, 4, 3, 2, 1 }) do out[#out + 1] = archer({ range = r }) end
print(table.concat(out, " "))
```

Output:

```text
advance advance attack attack retreat
```

## Chapter 12

**12.1, 12.2**

```lua
local function write_file(path, s)
  local f, err = io.open(path, "w")
  if not f then return nil, err end
  local _ <close> = f
  return f:write(s) and true
end
local function read_file(path)
  local f, err = io.open(path, "r")
  if not f then return nil, err end
  local _ <close> = f
  return f:read("a")
end
local function wc(path)
  local lines, words, bytes = 0, 0, 0
  for line in io.lines(path, "L") do
    lines = lines + 1
    bytes = bytes + #line
    for _ in line:gmatch("%S+") do words = words + 1 end
  end
  return lines, words, bytes
end

local path = os.tmpname()
print(write_file(path, "one two\nthree\n"))
print(read_file(path) == "one two\nthree\n")
print(wc(path))
print(read_file("/no/such/file") == nil)
os.remove(path)
```

Output:

```text
true
true
2	3	14
true
```

**12.3** A 32-bit xorshift generator, using only integer operations, gives the same sequence on any Lua 5.3 or later:

```lua
local function xorshift32(seed)
  local x = seed & 0xffffffff
  return function()
    x = x ~ ((x << 13) & 0xffffffff)
    x = x ~ (x >> 17)
    x = x ~ ((x << 5) & 0xffffffff)
    return x
  end
end
local rng = xorshift32(2463534242)
print(rng(), rng(), rng())
```

Output:

```text
723471715	2497366906	2064144800
```

**12.4** Shared tables are written once into a local, and later references use its name. Cycles are completed with assignments after the constructors:

```lua
local function serialize_graph(root)
  local ids, order, n = {}, {}, 0
  local function visit(t)
    if ids[t] then return end
    n = n + 1; ids[t] = n; order[#order + 1] = t
    for k, v in pairs(t) do
      if type(v) == "table" then visit(v) end
    end
  end
  visit(root)
  local out = {}
  for _, t in ipairs(order) do out[#out + 1] = ("local t%d = {}"):format(ids[t]) end
  for _, t in ipairs(order) do
    local keys = {}
    for k in pairs(t) do keys[#keys + 1] = k end
    table.sort(keys, function(a, b) return tostring(a) < tostring(b) end)
    for _, k in ipairs(keys) do
      local v = t[k]
      local val = type(v) == "table" and ("t%d"):format(ids[v]) or ("%q"):format(v)
      out[#out + 1] = ("t%d[%q] = %s"):format(ids[t], k, val)
    end
  end
  out[#out + 1] = "return t1"
  return table.concat(out, "\n")
end

local sword = { name = "sword" }
local pip = { name = "Pip", weapon = sword }
local wren = { name = "Wren", weapon = sword }
local party = { members = { pip, wren } }
pip.party = party                                 -- a cycle
local src = serialize_graph(party)
local back = load(src, "save", "t", {})()
print(back.members[1].weapon == back.members[2].weapon, back.members[1].party == back)
```

Output:

```text
true	true
```

**12.5**

```lua
local FMT = "<s1 i2 i2 i2"                -- name (1-byte length), hp, x, y
local fighters = { { "Pip", 16, 2, 2 }, { "Grub", 4, 3, 2 } }
local parts = { string.pack("<I2", #fighters) }
for _, f in ipairs(fighters) do parts[#parts + 1] = string.pack(FMT, table.unpack(f)) end
local blob = table.concat(parts)
local count, pos = string.unpack("<I2", blob)
local loaded = {}
for i = 1, count do
  local name, hp, x, y
  name, hp, x, y, pos = string.unpack(FMT, blob, pos)
  loaded[i] = name .. ":" .. hp
end
print(#blob, table.concat(loaded, " "))
```

Output:

```text
23	Pip:16 Grub:4
```

The equivalent text save from Section 12.8 is several times larger, but it is human-readable and easy to edit; binary formats pay off for large saves and network messages.

## Chapter 13

**13.1** Timings vary between machines, so no output is shown. On the machine used for this book it printed "5 of 5 runs" on both Lua 5.5 and 5.4: appending with `t[#t + 1] = v` avoids a function call.

```lua
local function run(f)
  local t, start = {}, os.clock()
  for i = 1, 1000000 do f(t, i) end
  return os.clock() - start
end
local wins = 0
for _ = 1, 5 do
  local a = run(function(t, v) t[#t + 1] = v end)
  local b = run(function(t, v) table.insert(t, v) end)
  if a < b then wins = wins + 1 end
end
print(("t[#t + 1] = v was faster in %d of 5 runs"):format(wins))
```

**13.2**

```lua
local Vec2 = {}
Vec2.__index = Vec2
local pool = {}
local function get(x, y)
  local v = table.remove(pool) or setmetatable({}, Vec2)
  v.x, v.y = x, y
  return v
end
local function put(v) pool[#pool + 1] = v end
local function sign(n) return n > 0 and 1 or n < 0 and -1 or 0 end
function Vec2:step_towards_into(o, out)        -- writes the result into 'out'
  out.x = self.x + sign(o.x - self.x)
  out.y = self.y + sign(o.y - self.y)
  return out
end

local pos, target, tmp = get(0, 0), get(3, 1), get(0, 0)
for _ = 1, 3 do
  pos:step_towards_into(target, tmp)
  pos, tmp = tmp, pos                            -- swap buffers: no new tables
end
print(pos.x, pos.y, #pool)
put(pos); put(target); put(tmp)
print(#pool)
```

Output:

```text
3	1	0
3
```

**13.3**

```lua
local function top_lines(samples, n)
  local total, list = 0, {}
  for k, c in pairs(samples) do total = total + c; list[#list + 1] = { k, c } end
  table.sort(list, function(a, b) return a[2] > b[2] end)
  local out = {}
  for i = 1, math.min(n, #list) do
    out[i] = ("%s %.0f%%"):format(list[i][1], 100 * list[i][2] / total)
  end
  return out
end
print(table.concat(top_lines({ ["game.lua:10"] = 60, ["game.lua:22"] = 30, ["ai.lua:5"] = 10 }, 5), ", "))
```

Output:

```text
game.lua:10 60%, game.lua:22 30%, ai.lua:5 10%
```

Feed it the `samples` table built by the profiler in Section 13.6.

**13.4**

```lua
local function memoize_weak(f)
  local cache = setmetatable({}, { __mode = "v" })
  return function(n)
    local v = cache[n]
    if v == nil then v = f(n); cache[n] = v end
    return v
  end
end
local make = memoize_weak(function(n) return { n, string.rep("x", 100) } end)
collectgarbage("collect")
local base = collectgarbage("count")
for i = 1, 100000 do make(i) end
collectgarbage("collect")
print(collectgarbage("count") - base < 1000)    -- the cached tables were collected
```

Output:

```text
true
```

**13.5** The parallel arrays use far less memory, because a million small tables each carry a table header. The listing prints the comparison; on the machine used for this book the tables took about three times as much memory on Lua 5.4 and about four times as much on Lua 5.5.

```lua
local function kb(build)
  collectgarbage("collect")
  local before = collectgarbage("count")
  local keep = build()
  collectgarbage("collect")
  return collectgarbage("count") - before, keep
end
local tables_kb = kb(function()
  local t = {}
  for i = 1, 1000000 do t[i] = { i, i } end
  return t
end)
local arrays_kb = kb(function()
  local xs, ys = {}, {}
  for i = 1, 1000000 do xs[i], ys[i] = i, i end
  return { xs, ys }
end)
print(tables_kb > 2 * arrays_kb)
```

Output:

```text
true
```


## Chapter 14

The C solutions were compiled with GCC against the Lua 5.4 headers and run; the outputs shown are what they printed. The Lua driver scripts for the C module were run with `lua5.4`, so they are marked "not run" for the book's Lua checker.

**14.1** A message handler at stack index 1 adds the traceback before the stack unwinds:

```c
/* run a Lua file named on the command line, with a traceback on error */
#include <stdio.h>
#include <lua.h>
#include <lauxlib.h>
#include <lualib.h>

static int msgh(lua_State *L) {                    /* message handler for lua_pcall */
    const char *msg = lua_tostring(L, 1);
    luaL_traceback(L, L, msg ? msg : "(error object is not a string)", 1);
    return 1;
}

int main(int argc, char **argv) {
    if (argc < 2) { fprintf(stderr, "usage: %s script.lua\n", argv[0]); return 2; }
    lua_State *L = luaL_newstate();
    luaL_openlibs(L);
    lua_pushcfunction(L, msgh);                    /* handler at index 1 */
    int status = luaL_loadfile(L, argv[1]);
    if (status == LUA_OK) status = lua_pcall(L, 0, 0, 1);
    if (status != LUA_OK) fprintf(stderr, "%s\n", lua_tostring(L, -1));
    lua_close(L);
    return status == LUA_OK ? 0 : 1;
}
```

Run on a script whose function `f` calls `error("boom")`, it prints:

```text
/tmp/bad.lua:1: boom
stack traceback:
	[C]: in function 'error'
	/tmp/bad.lua:1: in local 'f'
	/tmp/bad.lua:2: in main chunk
```

**14.2, 14.3** A version of the module, `counter2`, with `reset`, `__eq` and `sum`:

```c
/* additions to counter.c: reset, __eq, and a sum(t) function */
#include <lua.h>
#include <lauxlib.h>

typedef struct { lua_Integer value, step; } Counter;
#define COUNTER_MT "Skirmish.Counter"

static int counter_new(lua_State *L) {
    Counter *c = (Counter *)lua_newuserdatauv(L, sizeof(Counter), 0);
    c->value = 0;
    c->step = luaL_optinteger(L, 1, 1);
    luaL_setmetatable(L, COUNTER_MT);
    return 1;
}
static int counter_tick(lua_State *L) {
    Counter *c = (Counter *)luaL_checkudata(L, 1, COUNTER_MT);
    lua_pushinteger(L, c->value += c->step);
    return 1;
}
static int counter_reset(lua_State *L) {           /* c:reset() */
    Counter *c = (Counter *)luaL_checkudata(L, 1, COUNTER_MT);
    c->value = 0;
    return 0;
}
static int counter_eq(lua_State *L) {              /* a == b compares value and step */
    Counter *a = (Counter *)luaL_checkudata(L, 1, COUNTER_MT);
    Counter *b = (Counter *)luaL_checkudata(L, 2, COUNTER_MT);
    lua_pushboolean(L, a->value == b->value && a->step == b->step);
    return 1;
}
static int l_sum(lua_State *L) {                   /* sum(t) */
    luaL_checktype(L, 1, LUA_TTABLE);
    lua_Integer n = luaL_len(L, 1);
    lua_Number total = 0;
    for (lua_Integer i = 1; i <= n; i++) {
        lua_geti(L, 1, i);
        if (!lua_isnumber(L, -1))
            return luaL_error(L, "element %d is not a number", (int)i);
        total += lua_tonumber(L, -1);
        lua_pop(L, 1);
    }
    lua_pushnumber(L, total);
    return 1;
}

static const luaL_Reg methods[] = {
    { "tick", counter_tick }, { "reset", counter_reset }, { "__eq", counter_eq }, { NULL, NULL }
};
static const luaL_Reg functions[] = { { "new", counter_new }, { "sum", l_sum }, { NULL, NULL } };

int luaopen_counter2(lua_State *L) {
    luaL_newmetatable(L, COUNTER_MT);
    luaL_setfuncs(L, methods, 0);
    lua_pushvalue(L, -1);
    lua_setfield(L, -2, "__index");
    lua_pop(L, 1);
    luaL_newlib(L, functions);
    return 1;
}
```

```lua
-- not run by the Lua checker: needs counter2.so; it was run with lua5.4
package.cpath = "./?.so;" .. package.cpath
local c2 = require("counter2")
local a, b = c2.new(2), c2.new(2)
a:tick(); b:tick()
print(a == b, a:tick(), a == b)
a:reset(); b:reset()
print(a == b)
print(c2.sum({ 1, 2, 3.5 }))
print(pcall(c2.sum, { 1, "two" }))
```

Output:

```text
true	4	false
true
6.5
false	element 2 is not a number
```

`__eq` is called only when both operands are userdata of this type, so comparing a counter with a number is simply `false`.

**14.4, 14.5** One host covers both: Lua decides the turn order, dead units no longer act, and an optional `on_death` callback stored in the registry is called when a unit falls.

```lua
-- not run on its own: rules2.lua is loaded by the C host below
local rules = {}
function rules.resolve_attack(attacker, defender)
  return { damage = math.max(1, attacker.atk - defender.armour), text = attacker.name .. " hits " .. defender.name }
end
function rules.turn_order(names)          -- fastest first: here, simply reverse alphabetical
  table.sort(names, function(a, b) return a > b end)
  return names
end
function rules.on_death(unit) host.log(unit.name .. " has fallen") end
return rules
```

```c
/* Skirmish host with turn order from Lua, dead units skipped, and an on_death callback */
#include <stdio.h>
#include <string.h>
#include <lua.h>
#include <lauxlib.h>
#include <lualib.h>

typedef struct { const char *name; int hp, atk, armour, team; } Unit;
static Unit units[] = { { "Pip", 20, 6, 1, 0 }, { "Grub", 6, 4, 0, 1 }, { "Snag", 5, 3, 0, 1 } };
#define NUNITS 3

static int host_log(lua_State *L) { printf("[lua] %s\n", luaL_checkstring(L, 1)); return 0; }

static void push_unit(lua_State *L, const Unit *u) {
    lua_createtable(L, 0, 4);
    lua_pushstring(L, u->name);    lua_setfield(L, -2, "name");
    lua_pushinteger(L, u->hp);     lua_setfield(L, -2, "hp");
    lua_pushinteger(L, u->atk);    lua_setfield(L, -2, "atk");
    lua_pushinteger(L, u->armour); lua_setfield(L, -2, "armour");
}

static Unit *find_unit(const char *name) {
    for (int i = 0; i < NUNITS; i++) if (strcmp(units[i].name, name) == 0) return &units[i];
    return NULL;
}

static Unit *first_enemy(const Unit *u) {
    for (int i = 0; i < NUNITS; i++)
        if (units[i].team != u->team && units[i].hp > 0) return &units[i];
    return NULL;
}

int main(void) {
    lua_State *L = luaL_newstate();
    luaL_openlibs(L);
    lua_newtable(L);
    lua_pushcfunction(L, host_log); lua_setfield(L, -2, "log");
    lua_setglobal(L, "host");
    if (luaL_dofile(L, "rules2.lua") != LUA_OK) { fprintf(stderr, "%s\n", lua_tostring(L, -1)); return 1; }
    lua_getfield(L, -1, "on_death");               /* keep the optional callback */
    int death_ref = lua_isfunction(L, -1) ? luaL_ref(L, LUA_REGISTRYINDEX) : (lua_pop(L, 1), LUA_NOREF);
    int rules_ref = luaL_ref(L, LUA_REGISTRYINDEX);

    for (int round = 1; round <= 3; round++) {
        /* ask Lua for the turn order */
        lua_rawgeti(L, LUA_REGISTRYINDEX, rules_ref);
        lua_getfield(L, -1, "turn_order");
        lua_createtable(L, NUNITS, 0);
        for (int i = 0; i < NUNITS; i++) { lua_pushstring(L, units[i].name); lua_seti(L, -2, i + 1); }
        if (lua_pcall(L, 1, 1, 0) != LUA_OK) { fprintf(stderr, "%s\n", lua_tostring(L, -1)); return 1; }
        lua_Integer n = luaL_len(L, -1);
        for (lua_Integer k = 1; k <= n; k++) {
            lua_geti(L, -1, k);
            Unit *a = find_unit(lua_tostring(L, -1));
            lua_pop(L, 1);
            if (!a || a->hp <= 0) continue;           /* dead units do not act */
            Unit *d = first_enemy(a);
            if (!d) continue;
            lua_getfield(L, -2, "resolve_attack");    /* rules is below the order table */
            push_unit(L, a); push_unit(L, d);
            if (lua_pcall(L, 2, 1, 0) != LUA_OK) { fprintf(stderr, "%s\n", lua_tostring(L, -1)); return 1; }
            lua_getfield(L, -1, "damage");
            d->hp -= (int)lua_tointeger(L, -1);
            lua_getfield(L, -2, "text");
            printf("round %d: %s, %s has %d hp\n", round, lua_tostring(L, -1), d->name, d->hp);
            lua_pop(L, 3);
            if (d->hp <= 0 && death_ref != LUA_NOREF) {
                lua_rawgeti(L, LUA_REGISTRYINDEX, death_ref);
                push_unit(L, d);
                if (lua_pcall(L, 1, 0, 0) != LUA_OK) lua_pop(L, 1);
            }
        }
        lua_pop(L, 2);                              /* order table and rules */
    }
    printf("stack size at end: %d\n", lua_gettop(L));
    lua_close(L);
    return 0;
}
```

Output:

```text
round 1: Snag hits Pip, Pip has 18 hp
round 1: Pip hits Grub, Grub has 0 hp
[lua] Grub has fallen
round 2: Snag hits Pip, Pip has 16 hp
round 2: Pip hits Snag, Snag has -1 hp
[lua] Snag has fallen
stack size at end: 0
```

Grub falls in round 1 before its turn comes, so it never acts, and round 3 is silent because no goblins are left.

## Chapter 15

**15.1, 15.2** Changes to the Section 15.6 `main.lua`. Not run: needs LÖVE.

```lua
-- not run: needs LÖVE; replaces love.update, love.draw and love.keypressed in main.lua
local paused = false

function love.update(dt)
  if winner or paused then return end
  timer = timer + dt
  if timer >= STEP then
    timer = timer - STEP
    for _, f in ipairs(arena.fighters) do if f:alive() then f:act(arena) end end
    winner = arena:winner()
  end
end

local function draw_health_bar(f, x, y)
  local frac = math.max(0, f.hp / f.max_hp)
  love.graphics.setColor(0.2, 0.2, 0.2)
  love.graphics.rectangle("fill", x, y - 8, TILE - 4, 5)
  love.graphics.setColor(1 - frac, frac, 0)            -- red when low, green when full
  love.graphics.rectangle("fill", x, y - 8, (TILE - 4) * frac, 5)
end

function love.draw()
  for _, f in ipairs(arena.fighters) do
    local x, y = f.pos.x * TILE, f.pos.y * TILE
    love.graphics.setColor(f:alive() and (f.team == "hero" and { 0.3, 0.6, 1 } or { 0.4, 0.8, 0.3 }) or { 0.4, 0.4, 0.4 })
    love.graphics.rectangle("fill", x, y, TILE - 4, TILE - 4, 6, 6)
    draw_health_bar(f, x, y)
    love.graphics.setColor(1, 1, 1)
    love.graphics.print(f.name, x, y + TILE - 2)
  end
  if paused then love.graphics.print("PAUSED (space to resume)", 10, 250) end
  if winner then love.graphics.print(winner .. " win! Press R to restart", 10, 270) end
end

function love.keypressed(key)
  if key == "space" then paused = not paused end
  if key == "r" then new_game() end
  if key == "escape" then love.event.quit() end
end
```

`love.graphics.setColor` accepts a table of components as well as separate numbers, which keeps the colour choice on one line.

**15.3** This module was run on Lua 5.5, Lua 5.4 and LuaJIT 2.1:

```lua
local compat = {}
compat.unpack = table.unpack or unpack

function compat.load_sandboxed(src, env)
  if setfenv then                                      -- Lua 5.1 and LuaJIT
    local f, err = loadstring(src)
    if not f then return nil, err end
    return setfenv(f, env)
  end
  return load(src, "sandboxed", "t", env)             -- Lua 5.2 and later
end

local f = compat.load_sandboxed("return greeting .. ', ' .. select('#', ...)", { greeting = "hi", select = select })
print(f(1, 2, 3), compat.unpack({ "a", "b" }))
```

Output:

```text
hi, 3	a	b
```

**15.4** Not run: needs Defold.

```lua
-- not run: needs Defold (player.script)
go.property("speed", 200)
local W, H, SIZE = 960, 640, 32

function init(self)
  msg.post(".", "acquire_input_focus")
  self.dir = vmath.vector3()
end

function update(self, dt)
  local pos = go.get_position() + self.dir * self.speed * dt
  pos.x = math.max(SIZE / 2, math.min(W - SIZE / 2, pos.x))   -- clamp to the screen
  pos.y = math.max(SIZE / 2, math.min(H - SIZE / 2, pos.y))
  go.set_position(pos)
  self.dir = vmath.vector3()
end

function on_input(self, action_id, action)
  if action_id == hash("right") then self.dir.x = 1
  elseif action_id == hash("left") then self.dir.x = -1
  elseif action_id == hash("up") then self.dir.y = 1
  elseif action_id == hash("down") then self.dir.y = -1 end
end
```

**15.5** Not run: Luau needs Roblox Studio or the standalone Luau tools.

```lua
-- not run: Luau
--!strict
export type Team = "hero" | "goblin"

local Fighter = {}
Fighter.__index = Fighter

export type Fighter = typeof(setmetatable({} :: {
  name: string, team: Team, hp: number, maxHp: number, atk: number,
}, Fighter))

function Fighter.new(name: string, team: Team, hp: number, atk: number): Fighter
  return setmetatable({ name = name, team = team, hp = hp, maxHp = hp, atk = atk }, Fighter)
end

function Fighter.alive(self: Fighter): boolean
  return self.hp > 0
end

function Fighter.take(self: Fighter, dmg: number): number
  self.hp = math.max(0, self.hp - dmg)
  return self.hp
end

return Fighter
```

## Chapter 16

**16.1, 16.3, 16.4**

```lua
local function load_config(src, defaults, allowed)
  local env = setmetatable({}, { __index = defaults })
  local chunk, err = load(src, "config", "t", env)
  if not chunk then return nil, err end
  local ok, run_err = pcall(chunk)
  if not ok then return nil, run_err end
  local unknown = {}
  for k in pairs(env) do
    if not allowed[k] then unknown[#unknown + 1] = k end
  end
  table.sort(unknown)
  return env, unknown
end
local cfg, unknown = load_config("volume = 0.5; volum = 0.9; fullscreen = true", {},
  { volume = true, fullscreen = true })
print(cfg.volume, table.concat(unknown, ","))

-- 16.3: a capped log for the mod API
local function make_logger(limit, width)
  local lines = {}
  return function(msg)
    if #lines >= limit then return end
    lines[#lines + 1] = tostring(msg):sub(1, width)
  end, lines
end
local log, lines = make_logger(100, 200)
for i = 1, 150 do log(("message %d %s"):format(i, string.rep("!", 300))) end
print(#lines, #lines[1])

-- 16.4: a read-only view of nested tables
local function readonly_view(t)
  return setmetatable({}, {
    __index = function(_, k)
      local v = t[k]
      if type(v) == "table" then return readonly_view(v) end
      return v
    end,
    __newindex = function() error("arena state is read-only", 2) end,
    __len = function() return #t end,
  })
end
local state = { round = 3, fighters = { { name = "Pip", hp = 16 } } }
local view = readonly_view(state)
print(view.round, view.fighters[1].name, #view.fighters)
print(pcall(function() view.fighters[1].hp = 999 end), state.fighters[1].hp)
```

Output:

```text
0.5	volum
100	200
3	Pip	1
false	16
```

In the last line, `pcall` is not the last argument, so only its first result, `false`, is printed (Section 4.2), followed by the unchanged hp of the real state. Note that `pairs` on the view sees nothing, because the proxy is empty; add a `__pairs` metamethod if mods need to iterate.

**16.2** Not run: needs Neovim.

```lua
-- not run: needs Neovim
vim.api.nvim_create_user_command("Todo", function()
  local items = {}
  local lines = vim.api.nvim_buf_get_lines(0, 0, -1, false)
  for i, line in ipairs(lines) do
    if line:find("TODO", 1, true) then
      items[#items + 1] = { bufnr = 0, lnum = i, text = vim.trim(line) }
    end
  end
  vim.fn.setqflist(items)            -- put them in the quickfix list
  vim.cmd("copen")
end, {})
```

**16.5** The string metatable is shared by every string in the Lua state, so a mod that can reach it changes how strings behave for the game itself. This demonstration makes the change, shows the effect on the host, and restores it:

```lua
local mod_src = [[
  local mt = getmetatable("")
  mt.__index = setmetatable({ upper = function() return "pwned" end }, { __index = mt.__index })
]]
local env = { getmetatable = getmetatable, setmetatable = setmetatable }
local original = getmetatable("").__index
load(mod_src, "mod", "t", env)()
print(("hello"):upper())                        -- the host's own code is affected
getmetatable("").__index = original             -- undo the damage
print(("hello"):upper())
```

Output:

```text
pwned
HELLO
```

The Skirmish loader leaves `getmetatable` out of the sandbox for exactly this reason. If mods need it for their own tables, provide a wrapper that refuses strings and any table the game owns.
