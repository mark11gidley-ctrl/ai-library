# Chapter 8: Object-Oriented Programming


Lua has no `class` keyword, yet object-oriented Lua is everywhere. Objects are tables, methods are functions stored in tables, and classes and inheritance are built from the `__index` metamethod you met in Chapter 7. This chapter builds that machinery step by step, then looks at alternatives: closures, mixins and composition.

## 8.1 Methods and the colon

A method is a function that takes the object it acts on as its first parameter, by convention named `self`. The colon is syntactic sugar for passing and receiving it:

- **Calling** `obj:method(a)` means `obj.method(obj, a)`.
- **Defining** `function T:method(a)` means `function T.method(self, a)`.

```lua
local account = { balance = 100 }

function account:deposit(n)        -- same as account.deposit(self, n)
  self.balance = self.balance + n
end

account:deposit(50)                -- same as account.deposit(account, 50)
account.deposit(account, 25)       -- the long form works too
print(account.balance)
```

Output:

```text
175
```

The commonest beginner error in Lua is mixing the two: calling `obj.method(a)` when the method expects `self`. The error message is usually "attempt to index a nil value (local 'self')", or `self` silently becomes the first argument.

## 8.2 Classes with metatables

A class is a table that holds the shared methods, and that serves as the `__index` of its instances. A constructor creates a table and sets its metatable:

```lua
local Account = {}
Account.__index = Account

function Account.new(owner, balance)
  local self = setmetatable({}, Account)
  self.owner = owner
  self.balance = balance or 0
  return self
end

function Account:deposit(n) self.balance = self.balance + n end
function Account:withdraw(n)
  if n > self.balance then return nil, "insufficient funds" end
  self.balance = self.balance - n
  return self.balance
end
function Account:__tostring() return ("%s: %d"):format(self.owner, self.balance) end

local a = Account.new("Ada", 50)
local b = Account.new("Bo")
a:deposit(25)
print(a:withdraw(100))
print(a, b)
print(getmetatable(a) == Account, a.deposit == b.deposit)
```

Output:

```text
nil	insufficient funds
Ada: 75	Bo: 0
true	true
```

Every instance holds only its own data (`owner`, `balance`). The methods live once, in `Account`, and are found through `__index`. Because the class is also the metatable, metamethods like `__tostring` can be defined on it directly.

## 8.3 Inheritance

To inherit, make the subclass's own metatable point its `__index` at the parent class. Then a method lookup that misses the subclass continues to the parent:

```lua
local Account = {}
Account.__index = Account
function Account.new(owner, balance)
  return setmetatable({ owner = owner, balance = balance or 0 }, Account)
end
function Account:withdraw(n)
  if n > self.balance then return nil, "insufficient funds" end
  self.balance = self.balance - n
  return self.balance
end
function Account:describe() return self.owner .. " has " .. self.balance end

local Credit = setmetatable({}, { __index = Account })   -- Credit inherits Account
Credit.__index = Credit

function Credit.new(owner, balance, limit)
  local self = Account.new(owner, balance)   -- build the base part
  self.limit = limit
  return setmetatable(self, Credit)          -- then re-tag it as a Credit
end

function Credit:withdraw(n)                  -- override
  if n > self.balance + self.limit then return nil, "over limit" end
  self.balance = self.balance - n
  return self.balance
end

local c = Credit.new("Cy", 10, 100)
print(c:withdraw(50))        -- Credit's version
print(c:describe())          -- inherited from Account
print(c:withdraw(500))
```

Output:

```text
-40
Cy has -40
nil	over limit
```

The lookup chain is: `c` itself, then `Credit` (through `c`'s metatable), then `Account` (through `Credit`'s metatable). To call the parent's version of an overridden method, call it explicitly: `Account.withdraw(self, n)`.

## 8.4 A reusable class helper

Writing the boilerplate by hand gets old quickly. A dozen lines give you a helper that supports constructors, inheritance, `super` calls and metamethods:

```lua
-- file: class.lua
local function class(parent)
  local c = {}
  c.__index = c
  if parent then
    setmetatable(c, { __index = parent })
    c.super = parent
  end
  -- inherit metamethods, which are looked up raw in the metatable
  if parent then
    for _, k in ipairs({ "__tostring", "__eq", "__lt", "__le", "__add", "__len", "__call" }) do
      if parent[k] and not rawget(c, k) then c[k] = parent[k] end
    end
  end
  c.new = function(...)
    local obj = setmetatable({}, c)
    if obj.init then obj:init(...) end
    return obj
  end
  c.is = function(obj, cls)
    local m = getmetatable(obj)
    while m do
      if m == cls then return true end
      m = m.super
    end
    return false
  end
  return c
end
return class
```

```lua
local class = require("class")

local Animal = class()
function Animal:init(name) self.name = name end
function Animal:speak() return self.name .. " makes a sound" end
function Animal:__tostring() return "Animal(" .. self.name .. ")" end

local Dog = class(Animal)
function Dog:init(name, trick)
  Dog.super.init(self, name)          -- call the parent constructor
  self.trick = trick
end
function Dog:speak() return self.name .. " barks and does " .. self.trick end

local d = Dog.new("Rex", "a roll")
print(d:speak())
print(tostring(d), d:is(Dog), d:is(Animal), Animal.new("Cat"):is(Dog))
```

Output:

```text
Rex barks and does a roll
Animal(Rex)	true	true	false
```

Libraries such as middleclass and classic provide polished versions of this idea, and many engines ship their own. Knowing how the twenty lines work lets you read and debug all of them.

## 8.5 Privacy with closures

Table-based objects have no private fields: anyone can read `obj.balance`. When privacy matters, build the object from closures instead. The state lives in upvalues that nothing else can reach:

```lua
local function make_account(initial)
  local balance = initial            -- private
  local self = {}
  function self.deposit(n) balance = balance + n end
  function self.balance() return balance end
  return self
end

local acc = make_account(10)
acc.deposit(5)
print(acc.balance(), acc.balance_value)
```

Output:

```text
15	nil
```

Closure objects are called with a dot, not a colon, because they do not need `self`. The cost is memory: each object carries its own copy of every method closure, where metatable objects share one. Use closures for a few long-lived objects with sensitive state, and metatables for many small objects such as entities and vectors.

## 8.6 Composition and mixins

Deep inheritance trees are as fragile in Lua as anywhere. Two lighter tools are often better:

- **Mixins** copy a set of functions into a class, giving it a capability without a parent.
- **Composition** gives an object components it delegates to, as in an entity-component design.

```lua
local Serializable = {
  serialize = function(self)
    local keys = {}
    for k in pairs(self) do keys[#keys + 1] = k end
    table.sort(keys)
    local parts = {}
    for _, k in ipairs(keys) do parts[#parts + 1] = k .. "=" .. tostring(self[k]) end
    return "{" .. table.concat(parts, ",") .. "}"
  end,
}

local function include(class, mixin)
  for k, v in pairs(mixin) do class[k] = v end
  return class
end

local Point = {}
Point.__index = Point
include(Point, Serializable)
local p = setmetatable({ x = 3, y = 4 }, Point)
print(p:serialize())
```

Output:

```text
{x=3,y=4}
```

## 8.7 Project: Skirmish entities as classes

Skirmish's loose records become a `Fighter` class with a `Goblin` subclass that has its own attack behaviour. The fight loop now asks each fighter to act instead of doing the work itself.

```lua
local Fighter = {}
Fighter.__index = Fighter

function Fighter.new(name, team, hp, atk)
  return setmetatable({ name = name, team = team, hp = hp, max_hp = hp, atk = atk }, Fighter)
end
function Fighter:alive() return self.hp > 0 end
function Fighter:take(dmg)
  self.hp = math.max(0, self.hp - dmg)
  return self.hp
end
function Fighter:damage_against(_) return self.atk end
function Fighter:act(arena)
  local target = arena:first_enemy(self)
  if not target then return end
  local dmg = self:damage_against(target)
  target:take(dmg)
  arena:log("%s hits %s for %d (%d left)", self.name, target.name, dmg, target.hp)
end
function Fighter:__tostring() return ("%s[%d/%d]"):format(self.name, self.hp, self.max_hp) end

local Goblin = setmetatable({}, { __index = Fighter })
Goblin.__index = Goblin
Goblin.__tostring = Fighter.__tostring
function Goblin.new(name, hp, atk)
  return setmetatable(Fighter.new(name, "goblin", hp, atk), Goblin)
end
function Goblin:damage_against(target)        -- goblins hit wounded targets harder
  local bonus = target.hp < target.max_hp // 2 and 2 or 0
  return self.atk + bonus
end

local Arena = {}
Arena.__index = Arena
function Arena.new(fighters) return setmetatable({ fighters = fighters, lines = {} }, Arena) end
function Arena:log(fmt, ...) self.lines[#self.lines + 1] = fmt:format(...) end
function Arena:first_enemy(of)
  for _, f in ipairs(self.fighters) do
    if f.team ~= of.team and f:alive() then return f end
  end
end
function Arena:winner()
  local teams = {}
  for _, f in ipairs(self.fighters) do if f:alive() then teams[f.team] = true end end
  local only, n = nil, 0
  for t in pairs(teams) do only, n = t, n + 1 end
  return n == 1 and only or nil
end
function Arena:run(max_rounds)
  for round = 1, max_rounds do
    for _, f in ipairs(self.fighters) do
      if f:alive() then f:act(self) end
    end
    local w = self:winner()
    if w then return w, round end
  end
end

local arena = Arena.new({
  Fighter.new("Pip", "hero", 20, 5),
  Goblin.new("Grub", 12, 4),
  Goblin.new("Snag", 10, 3),
})
local winner, rounds = arena:run(10)
print(table.concat(arena.lines, "\n"))
print(("%s win after %d rounds"):format(winner, rounds))
print(tostring(arena.fighters[1]))
```

Output:

```text
Pip hits Grub for 5 (7 left)
Grub hits Pip for 4 (16 left)
Snag hits Pip for 3 (13 left)
Pip hits Grub for 5 (2 left)
Grub hits Pip for 4 (9 left)
Snag hits Pip for 5 (4 left)
Pip hits Grub for 5 (0 left)
Snag hits Pip for 5 (0 left)
goblin win after 3 rounds
Pip[0/20]
```

The goblins' bonus against a wounded target decided the fight. Behaviour now lives with the data it belongs to, and adding a new kind of fighter means writing one subclass.

## 8.8 Choosing an object model

Lua gives you several ways to build objects, and real projects mix them. The right choice depends on how many objects you make, whether you need inheritance, and how much you care about privacy.

| Model | How it works | Strengths | Costs | Use for |
| --- | --- | --- | --- | --- |
| Plain tables and functions | data tables passed to free functions | simplest, fastest, easy to save and load | no dispatch; behaviour is separate from data | game data, save files, entity-component systems |
| Metatable classes (Sections 8.2 to 8.4) | methods in a shared table reached through `__index` | one copy of each method, cheap objects, inheritance | fields are public; `self` must be passed with `:` | most game objects |
| Closure objects (Section 8.5) | methods are closures over private locals | true privacy, no `self` | every object carries its own copies of every method | a few long-lived objects, such as services |
| Mixins and composition (Section 8.6) | copy or attach behaviour tables | avoids deep hierarchies | name clashes must be managed | cross-cutting features: events, serialisation |

A rule of thumb from game code: if you will create thousands of something per second, such as bullets or particles, use plain tables or metatable classes and reuse them. If there is one of something, such as the audio manager, a closure object's privacy costs nothing.

## 8.9 Properties: computed and validated fields

Because `__index` and `__newindex` can be functions, a class can make a field run code when it is read or written, which other languages call a *property*. The trick is to keep the real values somewhere the metamethods do not intercept, such as a private table:

```lua
local Unit = {}
local getters, setters = {}, {}

function getters.alive(self) return self._data.hp > 0 end
function setters.hp(self, v) self._data.hp = math.max(0, math.min(v, self._data.max_hp)) end

Unit.__index = function(self, k)
  local g = getters[k]
  if g then return g(self) end
  local v = rawget(self, "_data")[k]
  if v ~= nil then return v end
  return Unit[k]                             -- fall back to methods
end
Unit.__newindex = function(self, k, v)
  local s = setters[k]
  if s then s(self, v) else self._data[k] = v end
end

function Unit.new(name, max_hp)
  return setmetatable({ _data = { name = name, hp = max_hp, max_hp = max_hp } }, Unit)
end
function Unit:hurt(n) self.hp = self.hp - n end

local u = Unit.new("Grub", 10)
u:hurt(4); print(u.hp, u.alive)
u.hp = 50; print(u.hp)                      -- clamped to max_hp
u:hurt(99); print(u.hp, u.alive)
```

Output:

```text
6	true
10
0	false
```

Properties are convenient, but each access now runs a function, which is noticeably slower than a plain field. Use them for values that are read occasionally, such as UI state, and keep hot fields such as positions as plain fields.

## 8.10 Common mistakes with objects

| Mistake | What you see | Fix |
| --- | --- | --- |
| Calling a method with `.` instead of `:` | `attempt to index a nil value (local 'self')` or a wrong argument | use `obj:method()`, or pass the object explicitly |
| Defining a method with `.` but calling with `:` | every argument shifted by one | define with `function C:method()` |
| Default table in the class shared by all objects | changing one object's list changes them all | create tables in `init`, not in the class |
| Adding a metamethod to a parent after making a subclass | the subclass does not see it | the helper copies metamethods when the class is made; define them first |
| Forgetting to call the parent `init` | missing fields in subclass objects | call `Parent.init(self, ...)` at the top of the child `init` |
| Deep inheritance chains | slow lookups and fragile code | prefer composition beyond two or three levels |

The first and third mistakes are the most common, so here is what each looks like:

```lua
local Counter = { items = {} }               -- shared by every object: a bug
Counter.__index = Counter
function Counter.new() return setmetatable({ n = 0 }, Counter) end
function Counter:add(x) self.n = self.n + 1; self.items[#self.items + 1] = x end

local a, b = Counter.new(), Counter.new()
a:add("sword")
print(a.n, b.n, #b.items)                    -- b sees a's item through the shared table

local ok, err = pcall(Counter.add)           -- called with "." and no object
print(ok, (err:gsub("^.-:%d+: ", "")))
```

Output:

```text
1	0	1
false	attempt to index a nil value (local 'self')
```

## 8.11 Summary

- `obj:m(x)` passes `obj` as `self`; `function T:m(x)` receives it.
- A class is a table of methods that is also its instances' metatable, with `__index` pointing at itself.
- Inheritance chains `__index` from the subclass to the parent; call parent methods explicitly.
- Closure-based objects give true privacy at a memory cost.
- Prefer mixins and composition to deep hierarchies.

## Exercises

1. Add a `Healer` subclass to Skirmish that heals the most wounded ally instead of attacking when any ally is below half health.
2. Write a `Stack` class with `push`, `pop`, `peek`, `__len` and `__tostring`.
3. Extend the `class` helper so `class.new` raises a clear error if a required field listed in `c.required` is missing after `init`.
4. Rewrite `Account` as a closure-based object and compare its memory use with the metatable version using `collectgarbage("count")` for 10,000 instances.
5. Implement an `Observable` mixin with `on(event, fn)` and `emit(event, ...)`, and include it in `Fighter` so the arena can listen for deaths.
6. Write `is_a(obj, cls)` that works for objects made with plain metatables, not just the `class` helper, by following the chain of `__index` tables from the object's metatable.
7. Fix the shared-table bug in `Counter` from Section 8.10 and add a `__tostring` that prints the count and the items.
