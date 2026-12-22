# Chapter 9: Modules, Packages and LuaRocks


A program of any size needs to be split into files. Lua's module system is deliberately simple: a module is a file that returns a value, usually a table of functions, and `require` loads it once and caches the result. This chapter covers how `require` finds files, how to write good modules, and how to use LuaRocks, Lua's package manager.

## 9.1 A module is a file that returns a table

```lua
-- file: mathx.lua
local M = {}

local function clamp(x, lo, hi)          -- private: not in M
  if x < lo then return lo elseif x > hi then return hi end
  return x
end

function M.lerp(a, b, t) return a + (b - a) * clamp(t, 0, 1) end
function M.round(x) return math.floor(x + 0.5) end
M.clamp = clamp                          -- export it after all

return M
```

```lua
local mathx = require("mathx")
print(mathx.lerp(0, 10, 0.25), mathx.lerp(0, 10, 2), mathx.round(2.5))
print(require("mathx") == mathx)         -- require caches: same table
```

Output:

```text
2.5	10	3
true
```

The pattern is always the same: create a local table, put the public functions in it, keep helpers `local`, and `return` the table at the end. Do not create globals in a module. The caller chooses the local name: `local mx = require("mathx")`.

## 9.2 How require works

`require(name)` does four things:

1. If `package.loaded[name]` is set, return it. This cache is why a module runs only once.
2. Otherwise, try each searcher in `package.searchers`. The standard ones look for a preloaded function in `package.preload[name]`, then a Lua file along `package.path`, then a C library along `package.cpath`.
3. Run the loader it found, passing the module name.
4. Store the result in `package.loaded[name]` (or `true` if the module returned nothing) and return it. Since 5.4, `require` also returns a second value, the loader data, usually the file path.

`package.path` is a string of templates separated by semicolons, where `?` is replaced by the module name with dots turned into directory separators:

```lua
print(package.config:sub(1, 1))     -- the directory separator on this system
print(package.searchpath("mathx", "./?.lua;./?/init.lua"))
```

Output:

```text
/
./mathx.lua
```

So `require("game.ui.button")` looks for `game/ui/button.lua` and `game/ui/button/init.lua` along the path. A directory with an `init.lua` file acts as a package.

You can add your own search locations at startup, before the first `require`:

```lua
-- not run: shows path setup for a project with a src folder
package.path = "./src/?.lua;./src/?/init.lua;" .. package.path
```

## 9.3 package.preload and custom searchers

`package.preload` lets you register a module from code. Engines use it to expose built-in libraries, and it is handy in tests:

```lua
package.preload["greeting"] = function(name)
  return { hello = function(who) return "hello from " .. name .. ", " .. who end }
end
local g = require("greeting")
print(g.hello("reader"))
```

Output:

```text
hello from greeting, reader
```

You can also insert a function into `package.searchers` to load modules from a zip archive, a game's asset pack or a network source. A searcher receives the module name and returns a loader function or an explanatory string.

## 9.4 Reloading during development

Because `require` caches, editing a file does not affect a running program. For hot reloading during development, clear the cache entry and require again:

```lua
local function reload(name)
  package.loaded[name] = nil
  return require(name)
end
local m1 = require("mathx")
local m2 = reload("mathx")
print(m1 == m2, m2.round(1.4))
```

Output:

```text
false	1
```

Reloading replaces the module table, but objects created earlier still point at the old functions. Robust hot reload keeps the old table and copies the new functions into it, so existing references see the changes.

## 9.5 Module design guidelines

- **Return a table, never set globals.** Callers decide names.
- **Keep state explicit.** A module's top-level locals are shared by everyone who requires it. That is right for configuration and caches, and wrong for per-object state, which belongs in objects.
- **Fail early and clearly.** Validate arguments at the public boundary with `assert` or `error` (Chapter 10).
- **Avoid circular requires.** If `a` requires `b` and `b` requires `a`, one of them sees a half-built module. Move the shared part into a third module, or require lazily inside a function.
- **Document the interface.** LuaLS annotations (`---@param`, `---@return`, `---@class`) give editors and readers the types.

## 9.6 LuaRocks

[LuaRocks](https://luarocks.org) is the package manager for Lua. A package is a *rock*, described by a *rockspec* file. Common commands:

| Command | Effect |
| --- | --- |
| `luarocks install luasocket` | Install a rock system-wide. |
| `luarocks install --local busted` | Install for the current user only. |
| `luarocks --lua-version 5.4 install inspect` | Install for a specific Lua version. |
| `luarocks list` | Show installed rocks. |
| `luarocks path` | Print the `package.path` and `cpath` settings to use. |
| `luarocks init` | Set up a project-local rocks tree. |

Popular rocks include **luasocket** (networking), **luafilesystem** (directories and file attributes), **lpeg** (parsing expression grammars), **dkjson** and **lua-cjson** (JSON), **penlight** (a large utility library), **busted** (testing), **inspect** (pretty-printing tables) and **luacheck** (linting).

Game engines usually do not use LuaRocks: you copy pure-Lua libraries into the project folder instead. Check that a library is pure Lua and supports your engine's Lua version before you copy it.

## 9.7 Project: Skirmish split into modules

Skirmish grows three modules and a main script. The listings below are the files; the last block runs them. The `Fighter` class from Chapter 8 now has a position, and the arena moves fighters towards their targets before they attack.

```lua
-- file: skirmish/vec2.lua
local Vec2 = {}
Vec2.__index = Vec2
setmetatable(Vec2, { __call = function(_, x, y) return setmetatable({ x = x, y = y }, Vec2) end })
function Vec2.__add(a, b) return Vec2(a.x + b.x, a.y + b.y) end
function Vec2.__sub(a, b) return Vec2(a.x - b.x, a.y - b.y) end
function Vec2.__eq(a, b) return a.x == b.x and a.y == b.y end
function Vec2.__tostring(a) return ("(%d,%d)"):format(a.x, a.y) end
function Vec2:dist(o) return math.max(math.abs(self.x - o.x), math.abs(self.y - o.y)) end
local function sign(n) return n > 0 and 1 or n < 0 and -1 or 0 end
function Vec2:step_towards(o) local d = o - self; return self + Vec2(sign(d.x), sign(d.y)) end
return Vec2
```

```lua
-- file: skirmish/fighter.lua
local Fighter = {}
Fighter.__index = Fighter

function Fighter.new(t)
  local f = setmetatable({}, Fighter)
  f.name, f.team, f.pos = t.name, t.team, t.pos
  f.hp, f.max_hp, f.atk, f.range = t.hp, t.hp, t.atk, t.range or 1
  return f
end
function Fighter:alive() return self.hp > 0 end
function Fighter:take(dmg) self.hp = math.max(0, self.hp - dmg) end
function Fighter:act(arena)
  local target = arena:nearest_enemy(self)
  if not target then return end
  if self.pos:dist(target.pos) > self.range then
    self.pos = self.pos:step_towards(target.pos)
    arena:log("%s moves to %s", self.name, tostring(self.pos))
  else
    target:take(self.atk)
    arena:log("%s hits %s for %d (%d left)", self.name, target.name, self.atk, target.hp)
  end
end
return Fighter
```

```lua
-- file: skirmish/arena.lua
local Arena = {}
Arena.__index = Arena

function Arena.new() return setmetatable({ fighters = {}, lines = {} }, Arena) end
function Arena:add(f) self.fighters[#self.fighters + 1] = f; return f end
function Arena:log(fmt, ...) self.lines[#self.lines + 1] = fmt:format(...) end
function Arena:nearest_enemy(of)
  local best, best_d
  for _, f in ipairs(self.fighters) do
    if f.team ~= of.team and f:alive() then
      local d = of.pos:dist(f.pos)
      if not best_d or d < best_d then best, best_d = f, d end
    end
  end
  return best
end
function Arena:winner()
  local alive = {}
  for _, f in ipairs(self.fighters) do if f:alive() then alive[f.team] = true end end
  local team, n = nil, 0
  for t in pairs(alive) do team, n = t, n + 1 end
  return n == 1 and team or nil
end
function Arena:run(max_rounds)
  for round = 1, max_rounds do
    for _, f in ipairs(self.fighters) do if f:alive() then f:act(self) end end
    local w = self:winner()
    if w then return w, round end
  end
  return nil, max_rounds
end
return Arena
```

```lua
-- file: skirmish/init.lua
return {
  Vec2 = require("skirmish.vec2"),
  Fighter = require("skirmish.fighter"),
  Arena = require("skirmish.arena"),
}
```

```lua
local sk = require("skirmish")         -- loads skirmish/init.lua
local V = sk.Vec2

local arena = sk.Arena.new()
arena:add(sk.Fighter.new{ name = "Pip", team = "hero", pos = V(1, 1), hp = 20, atk = 5 })
arena:add(sk.Fighter.new{ name = "Wren", team = "hero", pos = V(1, 3), hp = 12, atk = 3, range = 3 })
arena:add(sk.Fighter.new{ name = "Grub", team = "goblin", pos = V(4, 2), hp = 12, atk = 4 })

local winner, rounds = arena:run(10)
print(table.concat(arena.lines, "\n"))
print(winner, rounds)
```

Output:

```text
Pip moves to (2,2)
Wren hits Grub for 3 (9 left)
Grub moves to (3,2)
Pip hits Grub for 5 (4 left)
Wren hits Grub for 3 (1 left)
Grub hits Pip for 4 (16 left)
Pip hits Grub for 5 (0 left)
hero	3
```

`init.lua` makes the folder a package, so `require("skirmish")` gives one table with everything, while individual modules can still be required on their own. Wren, an archer with range 3, gets a first shot while Pip closes in.

## 9.8 Organising a larger project

Once a game has more than a dozen modules, a consistent layout saves time. The layout below works for LÖVE games, for embedded scripting and for plain command-line tools:

| Path | Contents |
| --- | --- |
| `main.lua` | the entry point: sets `package.path`, requires the game, starts it |
| `game/init.lua` | the package's front door; `require("game")` loads it |
| `game/world.lua`, `game/ui.lua` | modules, required as `game.world`, `game.ui` |
| `lib/` | third-party modules you vendor (copy into the project) |
| `data/` | data files: levels, item tables, dialogue |
| `spec/` or `tests/` | test files, one per module |

Two rules make the layout work. First, the package path must contain `?/init.lua` so that `require("game")` finds `game/init.lua`; the default path of the reference interpreter already does, but embedded hosts often do not, so set it yourself. Second, modules require each other by their full dotted name, never by a relative path, so they work whatever the current directory is.

```lua
-- file: game/init.lua
local game = {}
game.world = require("game.world")
function game.start() return "starting " .. game.world.name() end
return game
```

```lua
-- file: game/world.lua
local world = {}
function world.name() return "Skirmish Valley" end
return world
```

```lua
package.path = "./?.lua;./?/init.lua;" .. package.path
local game = require("game")
print(game.start())
print(package.loaded["game.world"] == game.world)
```

Output:

```text
starting Skirmish Valley
true
```

`package.loaded` is the cache behind `require`: each module runs once, and every later `require` of the same name returns the same table. That makes a module a natural home for shared state such as settings, but also means a module that changes its own table at run time changes it for everyone.

## 9.9 Module pitfalls

| Pitfall | Symptom | Fix |
| --- | --- | --- |
| Forgetting `local` inside a module | a "private" helper becomes a global and clashes with another module | declare everything `local`; use strict mode (below) to catch slips |
| Module returns nothing | `require` returns `true`, then `attempt to index a boolean value` | end the file with `return M` |
| Two names for one file | the file runs twice, as `"util"` and `"lib.util"`, with two separate states | always require a module by one name |
| Circular `require` | one module receives a partly built table, or `true` | move the shared part into a third module, or require lazily inside a function |
| Requiring at the top of a hot function | a table lookup in `package.loaded` on every call | require once at the top of the file and keep a local |
| Changing `package.path` after the first `require` | modules already loaded stay loaded from the old path | set the path first thing in `main.lua` |

**Strict mode** catches accidental globals at run time on Lua 5.4, where 5.5's `global` declarations are not available. It installs a metatable on `_G` that rejects reads and writes of undeclared names:

```lua
local declared = {}
local function global(name, value) declared[name] = true; rawset(_G, name, value) end
setmetatable(_G, {
  __newindex = function(_, k) error("assignment to undeclared global '" .. k .. "'", 2) end,
  __index = function(_, k)
    if not declared[k] then error("read of undeclared global '" .. k .. "'", 2) end
  end,
})

global("VERSION", "1.0")
print(VERSION)
print((pcall(function() helpr = 1 end)))
local ok, err = pcall(function() return pirnt end)
print(ok, (err:gsub("^.-:%d+: ", "")))
setmetatable(_G, nil)                      -- switch strict mode off again
```

Output:

```text
1.0
false
false	read of undeclared global 'pirnt'
```

Strict mode only sees globals when the code runs, so a misspelling in a branch that never executes goes unnoticed. Lua 5.5's `global` declarations (Section 2.8) catch the same mistakes when the file is compiled, which is better; use strict mode when you must support 5.4 or LuaJIT.

## 9.10 Summary

- A module is a file that returns a table; `require` loads it once and caches it in `package.loaded`.
- `package.path` templates map dotted module names to files; `init.lua` makes a folder a package.
- `package.preload` and custom searchers let hosts and tests supply modules from anywhere.
- Never set globals from a module; avoid circular requires.
- LuaRocks installs libraries for standalone Lua; engines usually vendor pure-Lua libraries instead.

## Exercises

1. Write a module `stats` with `mean`, `median` and `stddev` for arrays of numbers, keeping a helper private.
2. Write a searcher that loads modules from a table of source strings, `sources["name"] = "return {...}"`, and install it in `package.searchers`.
3. Write a hot-reload function that keeps the old module table and copies the new functions into it, and show that an existing reference sees the new code.
4. Create two modules that require each other, observe the problem, then fix it with a lazy `require` inside a function.
5. Add a `skirmish/log.lua` module that collects log lines and can print them with round numbers, and use it from `Arena`.
6. Package the strict-mode code from Section 9.9 as a module `strict` with `strict.on()`, `strict.off()` and `strict.declare(name, value)`, and make `strict.off()` restore any metatable `_G` had before.
7. Give a module a `VERSION` field such as `"2.1"` and write `require_version(name, major)` that requires the module and raises a clear error if its major version is different.
