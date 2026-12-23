# Chapter 16: Large Codebases


Lua's small core is a gift for embedding and a challenge for large projects: no compiler checks types, globals are one typo away, and the language itself has no package manager or test framework. Teams that run hundreds of thousands of lines of Lua (games, network infrastructure, editors) make it work with a handful of conventions and tools. This chapter covers them in the order a project needs them: modules and packages, protection against stray globals (including Lua 5.5's new global declarations), static analysis with luacheck, tests with busted, and packaging with LuaRocks. Lantern's library code becomes a real package along the way.

The tools used here are those packaged with the operating system of the test machine: luacheck 1.1.2, busted 2.2.0 and LuaRocks 3.8.0. Newer releases exist for some of them; the features shown are long-standing.

## 16.1 Modules and packages

A module is a file that returns a table and creates no globals. A package is a directory of modules with an `init.lua`, which `require("lantern")` finds through the `?/init.lua` pattern in `package.path`. Lantern's entry point loads its submodules lazily:

```lua
-- lantern/init.lua: the package's entry point. require("lantern") loads this
-- file; submodules load lazily on first use, so requiring the package is cheap.
local M = { _VERSION = "0.3.0" }
local prefix = ... .. "."                    -- "lantern.", whatever the package is called

return setmetatable(M, { __index = function(t, k)
  -- Check that the file exists, then require it unprotected, so that a real
  -- error inside the module is reported as itself, not as "no module".
  if not package.searchpath(prefix .. k, package.path) then
    error(("lantern has no module %q"):format(k), 2)
  end
  local mod = require(prefix .. k)
  rawset(t, k, mod)                          -- cache: later accesses are plain fields
  return mod
end })
```

```lua
-- modules.lua: how require finds, caches and names modules.
package.path = "./proj/?.lua;./proj/?/init.lua;" .. package.path
local lantern = require("lantern")
print("version", lantern._VERSION)
print("sched loaded yet?", package.loaded["lantern.sched"] ~= nil)
local sched = lantern.sched                    -- loaded on first access
print("sched loaded now?", package.loaded["lantern.sched"] ~= nil, sched == require("lantern.sched"))
print(pcall(function() return lantern.missing end))
print("searchpath:", package.searchpath("lantern.class", package.path))
```

Output:

```text
version	0.3.0
sched loaded yet?	false
sched loaded now?	true	true
false	modules.lua:8: lantern has no module "missing"
searchpath:	./proj/lantern/class.lua
```

What `require` does, in order: it looks in `package.loaded`; if the module is not there, it asks each function in `package.searchers` (the preload table, then `package.path` for Lua files, then `package.cpath` for C libraries); it runs the loader found, passing it the module name and the file path as `...`; and it stores the result in `package.loaded`. Three consequences:

- **A module runs once.** Later `require` calls return the cached table; to reload one (in tests, or for hot reloading), set `package.loaded[name] = nil` first.
- **Modules should not hard-code their own names.** `init.lua` uses `...` to learn its name, so the package still works if it is installed as `vendor.lantern`.
- **Lazy loading should not hide errors.** The first version of this `init.lua` wrapped `require` in `pcall` and reported every failure as "no module", which turned a syntax error inside `sched.lua` into a misleading message. Checking `package.searchpath` first and then calling `require` unprotected reports real errors as themselves.

**Cyclic requires** need care. If `a` requires `b` and `b` requires `a`, the result depends on the version:

```lua
local b = require("b")          -- a needs b...
return { name = "a", partner = b }
```

```lua
local a = require("a")          -- ...and b needs a
return { name = "b", partner = a }
```

```lua
-- cycle.lua: what happens when two modules require each other.
package.path = "./cyc/?.lua;" .. package.path
local ok, err = pcall(require, "a")
print(ok, (tostring(err):gsub("%s*\n%s*", " ")))
```

Output (Lua 5.4):

```text
false	error loading module 'b' from file './cyc/b.lua': C stack overflow
```

Output (Lua 5.1):

```text
false	./cyc/b.lua:1: loop or previous error loading module 'a'
```

Lua 5.1 and LuaJIT detect the loop. Lua 5.4 and 5.5 do not: `b` starts loading `a` again, which loads `b` again, until the C stack overflows. Break cycles by moving the shared part into a third module, or by requiring lazily inside the function that needs the other module.

## 16.2 Stray globals

Every assignment to an undeclared name creates a global, and every misspelt read silently returns `nil`. In a large program that is the most common class of bug. There are three defences, and serious projects use at least two.

**At run time, on any version**, a metatable on `_G` can reject undeclared globals. This version allows globals to be declared only in the main chunk:

```lua
-- strict.lua: catch undeclared globals at run time, on any Lua version.
-- Globals must be declared (assigned) in the main chunk; anywhere else,
-- reading or writing an undeclared global is an error.
local declared = {}
setmetatable(_G, {
  __newindex = function(t, k, v)
    if not declared[k] then
      local w = debug.getinfo(2, "S").what
      if w ~= "main" and w ~= "C" then
        error(("assignment to undeclared global '%s'"):format(k), 2)
      end
      declared[k] = true
    end
    rawset(t, k, v)
  end,
  __index = function(_, k)
    if not declared[k] then error(("undeclared global '%s'"):format(k), 2) end
  end,
})

config = { volume = 0.8 }                -- main chunk: declares the global
local function damage(target, amount)
  local armour = target.armour or 0
  return amount - armor                  -- typo: reads an undeclared global
end
local function heal() total_healed = 1 end  -- writes an undeclared global

print(pcall(damage, { armour = 2 }, 10))
print(pcall(heal))
print(config.volume)
```

Output:

```text
false	strict.lua:24: undeclared global 'armor'
false	strict.lua:26: assignment to undeclared global 'total_healed'
0.8
```

It finds the misspelt `armor` and the accidental `total_healed` at the moment they are used, with their lines. Its weakness is that it only finds what the tests execute.

**At compile time, on Lua 5.5**, global declarations do the job without any run-time cost. A chunk that starts with `global<const> *` can read any global but assign none it has not declared; a chunk that declares a list of names (`global print, string`) can use only those:

```lua
-- globals55.lua: Lua 5.5 global declarations catch stray globals at
-- compile time. Each snippet is compiled with load, without running it.
local snippets = {
  { "read-only by default", "global<const> *\nlocal M = {}\ntotal = 0\nreturn M" },
  { "declare what you use", "global none\nlocal x = print\nreturn x" },
  { "explicit list",        "global print, string\nprint(string.rep('-', 3))" },
  { "typo in a name",       "global print\nlocal armour = 2\nprint(armor)" },
}
for _, s in ipairs(snippets) do
  local f, err = load(s[2], "=" .. s[1])
  print(("%-22s %s"):format(s[1], f and "compiles" or err))
end
```

Output:

```text
read-only by default   read-only by default:3: attempt to assign to const variable 'total'
declare what you use   declare what you use:2: variable 'print' not declared
explicit list          compiles
typo in a name         typo in a name:3: variable 'armor' not declared
```

On Lua 5.4 every one of these snippets is a syntax error. The 5.5 manual lists `global` as a reserved word, but the standard build keeps old code that uses `global` as an ordinary name working (Chapter 17 explains how). For new 5.5 code, starting each module with `global<const> *` or an explicit list is the cheapest protection available.

**Statically, on every version**, luacheck reads source code without running it.

## 16.3 Static analysis with luacheck

Here is a module with typical mistakes:

```lua
-- buggy.lua: a module with the mistakes luacheck exists to find.
local M = {}

local function damage(target, amount)
  local armor = target.armour or 0       -- note the spelling below
  local dealt = amount - armour          -- 'armour' is an undefined global
  target.hp = target.hp - dealt
end

function M.heal(target, amount)
  local amount = amount or 10            -- shadows the argument
  total_healed = (total_healed or 0) + amount   -- accidental global
  target.hp = target.hp + amount
end

function M.update(entities, dt)
  for i, e in ipairs(entities) do        -- i is never used
    M.heal(e)
  end
end

return M
```

```text
$ luacheck --no-color --std lua54 buggy.lua || echo "exit status $?"
Checking buggy.lua                                8 warnings

    buggy.lua:4:16: unused function 'damage'
    buggy.lua:5:9: unused variable 'armor'
    buggy.lua:6:26: accessing undefined variable 'armour'
    buggy.lua:11:9: variable 'amount' was previously defined as an argument on line 10
    buggy.lua:12:3: setting non-standard global variable 'total_healed'
    buggy.lua:12:19: accessing undefined variable 'total_healed'
    buggy.lua:16:29: unused argument 'dt'
    buggy.lua:17:7: unused loop variable 'i'

Total: 8 warnings / 0 errors in 1 file
exit status 1
```

Every warning is a real or likely bug: the misspelt `armour` (an undefined global) and the unused `armor` beside it, the shadowed argument, the accidental global, unused variables and arguments that hint at unfinished code. luacheck also checks line length, unreachable code and unused values. A project keeps its settings in `.luacheckrc`:

```lua
-- .luacheckrc: project settings for luacheck.
std = "lua54"
files["spec/"] = { std = "+busted" }    -- describe, it, assert... in tests
exclude_files = { "rocks/", "demo/" }
max_line_length = 110
self = false                            -- methods need not use their implicit self
```

Run it in continuous integration and before every commit, and keep the warning count at zero, so that a new warning is noticed. Silence a warning on purpose, with an inline `-- luacheck: ignore` comment, never by tolerating a growing list.

For static *types*, the Lua Language Server reads annotations in comments (`---@param target Entity`) and reports type errors in editors and on the command line; projects that want stronger guarantees also consider typed dialects that compile to Lua. Both are beyond this book; luacheck plus tests catches most bugs at much lower cost.

## 16.4 Tests with busted

busted is the most widely used Lua test framework. Tests live in `spec/` files as nested `describe` and `it` blocks, with `assert` extended by matchers such as `same` (deep equality), `near` and `is_nil`. Here are Lantern's tests for the scheduler from Chapter 14:

```lua
-- spec/sched_spec.lua: tests for lantern.sched, run with busted.
describe("lantern.sched", function()
  local sched

  before_each(function()
    package.loaded["lantern.sched"] = nil       -- the module keeps state:
    sched = require("lantern.sched")            -- give every test a fresh copy
  end)

  it("wakes a task after its wait", function()
    local woke_at
    sched.spawn("t", function() sched.wait(1); woke_at = sched.time() end)
    for _ = 1, 9 do sched.update(0.1) end
    assert.is_nil(woke_at)
    sched.update(0.1)
    assert.near(1.0, woke_at, 1e-9)
  end)

  it("wakes tasks in order of their wake time", function()
    local order = {}
    for _, d in ipairs({ 3, 1, 2, 5, 4 }) do
      sched.spawn("t" .. d, function() sched.wait(d); order[#order + 1] = d end)
    end
    for _ = 1, 6 do sched.update(1) end
    assert.same({ 1, 2, 3, 4, 5 }, order)
  end)

  it("passes signal arguments to every waiter", function()
    local got = {}
    for i = 1, 2 do
      sched.spawn("w" .. i, function() got[i] = { sched.wait_signal("go") } end)
    end
    assert.equal(2, sched.signal("go", "now", 42))
    assert.same({ { "now", 42 }, { "now", 42 } }, got)
  end)

  it("reports a failing task by name and keeps running others", function()
    local failures, ran = {}, false
    sched.set_error_handler(function(name) failures[#failures + 1] = name end)
    sched.spawn("bad", function() error("boom") end)
    sched.spawn("good", function() sched.wait(0.5); ran = true end)
    sched.update(1)
    assert.same({ "bad" }, failures)
    assert.is_true(ran)
  end)
end)
```

A `.busted` file in the project root tells busted where the code and the specs are, so that a plain `busted` works:

```lua
-- .busted: project settings, so a plain `busted` finds the code and specs.
return {
  default = {
    lpath = "./?.lua;./?/init.lua",
    ROOT = { "spec" },
  },
}
```

```text
$ cd proj && busted --lua=lua5.4 -o TAP
ok 1 - lantern.class copies methods and metamethods down
ok 2 - lantern.class calls init with the constructor's arguments
ok 3 - lantern.class does not see members added to the parent later
ok 4 - lantern.sched wakes a task after its wait
ok 5 - lantern.sched wakes tasks in order of their wake time
ok 6 - lantern.sched passes signal arguments to every waiter
ok 7 - lantern.sched reports a failing task by name and keeps running others
1..7
```

The `--lua` option chooses the interpreter (busted itself runs on any supported version), and TAP output is a plain, machine-readable format that CI systems understand. A failing test reports the file, line and message:

```text
$ cd proj && busted --lua=lua5.4 -o TAP demo || echo "exit status $?"
not ok 1 - a mistaken expectation expects inherited members to update
# demo/broken_spec.lua @ 4
# Failure message: demo/broken_spec.lua:8: attempt to call a nil value (method 'late')
1..1
exit status 1
```

What makes Lua code testable:

- **Avoid module-level state, or make it resettable.** The scheduler keeps its clock and queues at module level, so each test reloads it (`package.loaded["lantern.sched"] = nil` in `before_each`). A constructor (`sched.new()`) returning an independent scheduler would be cleaner, and is an exercise.
- **Inject dependencies** (the clock, the file system, the random number generator) instead of calling `os.time` or `io.open` directly, so tests can supply fakes. busted also has `spy` and `stub` for replacing functions temporarily.
- **Test behaviour, not implementation**: the tests above check what tasks observe (wake order, signal values), not the heap's layout, so the heap can be rewritten without touching them.
- **Test the error paths.** The last scheduler test checks that a failing task is reported and that others keep running, the property that matters most in production.

For coverage, the LuaCov module records which lines the tests executed (`busted --coverage`, then `luacov` for a report).

## 16.5 Packaging with LuaRocks

LuaRocks installs Lua modules and their dependencies, and builds C modules. A package is described by a **rockspec**:

```lua
-- lantern-0.3.0-1.rockspec: how LuaRocks builds and installs the package.
rockspec_format = "3.0"
package = "lantern"
version = "0.3.0-1"
source = {
  url = "git+https://example.com/lantern.git",   -- where a published rock comes from
  tag = "v0.3.0",
}
description = {
  summary = "A small game-scripting runtime: scheduler, classes and more.",
  license = "MIT",
}
dependencies = {
  "lua >= 5.4",
}
build = {
  type = "builtin",                              -- pure Lua: no compiler needed
  modules = {
    ["lantern"] = "lantern/init.lua",
    ["lantern.sched"] = "lantern/sched.lua",
    ["lantern.class"] = "lantern/class.lua",
  },
}
test = {
  type = "busted",
}
```

```text
$ cd proj && rm -rf rocks && luarocks --lua-version=5.4 lint lantern-0.3.0-1.rockspec && luarocks --lua-version=5.4 --tree=./rocks make lantern-0.3.0-1.rockspec 2>&1 && find rocks/share -name "*.lua" | sort

lantern 0.3.0-1 depends on lua >= 5.4 (5.4-1 provided by VM)
No existing manifest. Attempting to rebuild...
lantern 0.3.0-1 is now installed in /root/build/ch16/proj/rocks (license: MIT)

rocks/share/lua/5.4/lantern/class.lua
rocks/share/lua/5.4/lantern/init.lua
rocks/share/lua/5.4/lantern/sched.lua
```

`lint` checks the rockspec; `make` builds the package from the current directory and installs it into a **project-local tree** (`--tree=./rocks`), which keeps each project's dependencies separate from the system and from each other. The `builtin` build type copies Lua modules (and compiles C modules listed with their sources) without any external build system. `dependencies` names other rocks with version constraints; `test` lets `luarocks test` run the busted suite. Publishing to the public rocks server needs an account and `luarocks upload`; private projects often keep a rockspec only for local installs.

A typical project layout, which Lantern now has:

```text
lantern/            modules: init.lua, sched.lua, class.lua, ...
spec/               busted tests, one *_spec.lua per module
.busted             test settings
.luacheckrc         static-analysis settings
lantern-0.3.0-1.rockspec
```

## 16.6 Conventions that keep a large codebase healthy

- **One module per file, no globals**, enforced by luacheck and, on 5.5, by global declarations.
- **Explicit public interfaces.** Return a table of public functions; keep helpers `local`. Document every public function's arguments, results and errors (which protocol, Section 15.3).
- **Semantic versioning** in `_VERSION` and the rockspec, and deprecation with warnings for a release before removal (Section 15.6).
- **Data separate from code.** Configuration and content in data files or DSLs (Chapter 13), validated at load time.
- **CI that runs luacheck and the tests on every Lua version you support** (Chapter 17), so that a 5.4-only construct cannot slip into code that must also run on LuaJIT.

## 16.7 Common mistakes

- **Modules that set globals**, or depend on globals set by other modules.
- **Swallowing errors in lazy loaders** with `pcall(require, ...)`.
- **Cyclic requires**, which overflow the stack on 5.4 and 5.5.
- **Module-level state that tests cannot reset.**
- **A growing list of tolerated luacheck warnings.**
- **Installing dependencies system-wide** instead of into a project tree.
- **Testing only the happy path.**

## 16.8 Summary

Modules return tables and create no globals; packages use `init.lua`, learn their own names from `...`, and should load lazily without hiding errors. `require` caches in `package.loaded`, and cyclic requires overflow the stack on 5.4 and 5.5. Stray globals are caught at run time by a strict `_G` metatable, at compile time by Lua 5.5's global declarations, and statically by luacheck, which belongs in CI with zero warnings. busted organises tests in `describe` and `it` blocks with rich assertions; testable code avoids module-level state and injects its dependencies. LuaRocks builds and installs packages from a rockspec into project-local trees.

## Exercises

1. Turn `lantern.sched` into a constructor, `sched.new()`, that returns an independent scheduler, and simplify the tests so that they no longer reload the module.
2. Add a test that the scheduler skips a task cancelled while asleep (after Exercise 1 of Chapter 14), and a test that a task waiting for a signal is not resumed twice when the signal is raised from inside its own handler.
3. Make `strict.lua` allow globals declared in any file's main chunk, not only the program's, by checking `what == "main"` and recording the chunk name, and report the file that first declared each global.
4. Add a `lantern.config` module that loads a configuration DSL file (Chapter 13) and test it with a fake file system injected through a `read_file` argument.
5. Write a rockspec for a C module (the `geom.c` library from Chapter 8 or the entity binding from Chapter 9) using the `builtin` build type, and install it into a project tree.
