# Chapter 13: Domain-Specific Languages


A domain-specific language (DSL) lets the people who know a domain (level designers, writers, analysts) express what they know without writing general-purpose code. Lua was designed for this: it began as a data-description language, and its syntax still bends easily into notations that read like configuration or prose. This chapter builds four DSLs for Lantern, from the simplest, which is nothing but Lua with a chosen environment, to a small language with its own parser, and shows how to give each one the thing users judge it by: clear error messages.

## 13.1 Lua's raw materials

Four features do most of the work:

- **Calls without parentheses.** A function called with a single string literal or table constructor needs no parentheses: `f "x"` and `f { ... }`. Chaining them, `f "x" { ... }`, calls `f("x")` and then calls the result with the table. That is called currying, and it gives the `entity "bat" { ... }` form below.
- **Table constructors** for structured data, with both list and record parts.
- **Environments.** Loading a file with a custom environment (Section 3.4) defines the vocabulary: the DSL's words are the only names the file can see.
- **Metamethods**, so that operators can build data structures instead of computing values (Section 13.4).

When those are not enough, Lua's string patterns make small parsers easy to write (Section 13.5).

## 13.2 A data DSL: level files

Here is a level file. It is ordinary Lua, but a designer reads it as a description, not as code:

```lua
-- level.lua: a level file written in Lantern's level DSL. It is plain Lua:
-- calls without parentheses, table constructors, nothing else.
level "Cave of Echoes" {
  size = { 40, 25 },
  music = "drips.ogg",
}

entity "bat" {
  hp = 4, speed = 6,
  ai = "erratic",
}

entity "troll" {
  hp = "lots",                 -- a mistake the loader should report clearly
  speed = 1,
}

place "bat" { at = { 3, 4 } }
place "bat" { at = { 9, 2 }, count = 3 }
place "ghost" { at = { 1, 1 } }   -- not defined
```

The loader gives the file an environment containing only `level`, `entity` and `place`. Each is a function returning a function, so `entity "bat" { ... }` first captures the name, then receives the table. The loader validates as it goes and reports problems with the line of the level file where they occur:

```lua
-- level_dsl.lua: load a level file into plain data, with error messages
-- that point at the line of the level file, not at the loader.
local schema = {                                -- the fields an entity may have
  hp = "number", speed = "number", ai = "string",
}

local function load_level(path)
  local data = { entities = {}, placements = {} }
  local problems = {}
  local function problem(msg)                   -- record, with the level file's line
    local info = debug.getinfo(3, "Sl")         -- 1 = problem, 2 = DSL function, 3 = level file
    problems[#problems + 1] = ("%s:%d: %s"):format(info.short_src, info.currentline, msg)
  end

  local env = {}
  function env.level(name)                      -- level "name" { ... }
    return function(props) data.name, data.props = name, props end
  end
  function env.entity(name)                     -- entity "name" { ... }
    return function(props)
      for k, v in pairs(props) do
        local want = schema[k]
        if not want then problem(("entity %q: unknown field %q"):format(name, k))
        elseif type(v) ~= want then
          problem(("entity %q: %s must be a %s, not %s"):format(name, k, want, type(v)))
        end
      end
      data.entities[name] = props
    end
  end
  function env.place(name)                      -- place "name" { at = {x, y}, count = n }
    return function(props)
      if not data.entities[name] then problem(("place: no entity called %q"):format(name)) end
      data.placements[#data.placements + 1] =
        { name = name, x = props.at[1], y = props.at[2], count = props.count or 1 }
    end
  end

  local chunk, err = loadfile(path, "t", env)   -- nothing but the DSL is visible
  if not chunk then return nil, { err } end
  local ok, runerr = pcall(chunk)
  if not ok then return nil, { runerr } end
  if #problems > 0 then return nil, problems end
  return data
end

local data, problems = load_level("level.lua")
if not data then
  print(#problems .. " problem(s) in the level:")
  for _, p in ipairs(problems) do print("  " .. p) end
end
```

Output:

```text
2 problem(s) in the level:
  level.lua:13: entity "troll": hp must be a number, not string
  level.lua:20: place: no entity called "ghost"
```

The key line is `debug.getinfo(3, "Sl")` in `problem`. Level 1 is `problem` itself, level 2 is the DSL function (`entity` or `place`'s inner function), and level 3 is the level file's main chunk, at the line of the call. Reporting `level.lua:13` instead of a line in the loader is the difference between a DSL that designers can use alone and one that needs a programmer standing by.

Three more decisions in this loader are worth copying:

- **Collect problems instead of stopping at the first.** A designer would rather fix five mistakes in one pass than run the loader five times.
- **Validate against a schema**, so that a misspelt field (`sped = 3`) is reported instead of silently ignored.
- **Check references after definitions** where the order is free. Here `place` requires the entity to be defined first, which is simple and is stated in the error. A two-pass loader can lift that restriction.

## 13.3 A behaviour DSL that builds data

Behaviour is harder than description because it is tempting to make each DSL word *do* something. Resist it. In the rule language below, `say`, `sound` and `spawn` do nothing; they return small tables (commands). `when` stores rules. A separate interpreter, the only code that touches the game, runs the commands when an event fires:

```lua
-- rules.lua: an event-rule DSL whose words build data (commands), not
-- actions. A separate interpreter runs the commands, so rules can be
-- checked, printed, saved and replayed.
local rules = {}

local function command(kind)                    -- say "hi", spawn "bat", ...
  return function(arg) return { kind, arg } end
end
local times_mt = { __mul = function(cmd, n) cmd.times = n; return cmd end }
local dsl = {
  say = command("say"),
  sound = command("sound"),
  spawn = function(name) return setmetatable({ "spawn", name }, times_mt) end,
}
function dsl.when(event)                        -- when "enter" "cave" { ... }
  return function(where)
    return function(commands)
      rules[#rules + 1] = { event = event, where = where, commands = commands }
    end
  end
end

-- The rule file. With an environment, it reads almost like prose.
local source = [[
when "enter" "cave" {
  sound "drip",
  say "It is dark in here.",
  spawn "bat" * 3,
}
when "leave" "cave" { say "Fresh air at last." }
]]
assert(load(source, "=rules", "t", dsl))()

-- The interpreter: the only code that touches the game.
local function fire(event, where)
  for _, r in ipairs(rules) do
    if r.event == event and r.where == where then
      for _, c in ipairs(r.commands) do
        for i = 1, c.times or 1 do print(("  %-5s %s"):format(c[1], c[2])) end
      end
    end
  end
end

print("player enters the cave:"); fire("enter", "cave")
print("player leaves the cave:"); fire("leave", "cave")
print(("%d rules, first has %d commands"):format(#rules, #rules[1].commands))
```

Output:

```text
player enters the cave:
  sound drip
  say   It is dark in here.
  spawn bat
  spawn bat
  spawn bat
player leaves the cave:
  say   Fresh air at last.
2 rules, first has 3 commands
```

Building data instead of acting has large benefits. Rules can be **validated** before the game starts (does every spawned entity exist?), **printed** for a designer, **saved** and **replayed** in a test, sent over a network, and run by a different interpreter (a debug interpreter that only logs, for instance). It also contains damage: the rule file can only build commands; it cannot call engine functions directly. The `spawn "bat" * 3` form uses `__mul` on the command table to set a repeat count, a small example of operators adding notation.

## 13.4 Expression trees with operators

Queries ("all orcs or trolls below 10 hp that are not bosses") are the classic case for building an expression tree and compiling it. Operator overloading seems ideal, but Lua imposes two limits that shape the design:

```lua
-- query.lua: build expression trees with operators, then compile them to
-- a Lua function. Shows which operators can build trees and which cannot.
local Node = {}
Node.__index = Node
local function node(t) return setmetatable(t, Node) end

-- Comparison operators cannot build trees: Lua converts the result of
-- __lt, __le and __eq to a boolean.
Node.__lt = function(a, b) return node { op = "<", a, b } end
local probe = node { op = "field", "hp" } < 10
print("result of a < metamethod:", probe)

-- So comparisons are methods, and & | ~ (bitwise metamethods, Lua 5.3+)
-- stand in for and, or, not, which cannot be overloaded at all.
local function lit(v) return getmetatable(v) == Node and v or node { op = "lit", v } end
function Node:below(v) return node { op = "<", self, lit(v) } end
function Node:is(v) return node { op = "==", self, lit(v) } end
Node.__band = function(a, b) return node { op = "and", a, b } end
Node.__bor  = function(a, b) return node { op = "or", a, b } end
Node.__bnot = function(a) return node { op = "not", a } end

local F = setmetatable({}, { __index = function(_, k) return node { op = "field", k } end })

-- Compile a tree to Lua source, then to a function (Section 12.4's rules).
local function emit(n)
  if n.op == "field" then return ("e[%q]"):format(n[1])
  elseif n.op == "lit" then return type(n[1]) == "string" and ("%q"):format(n[1]) or tostring(n[1])
  elseif n.op == "not" then return "(not " .. emit(n[1]) .. ")"
  else return "(" .. emit(n[1]) .. " " .. n.op .. " " .. emit(n[2]) .. ")" end
end
local function compile(tree)
  local src = "return function(e) return " .. emit(tree) .. " end"
  return assert(load(src, "=query", "t", {}))(), src
end

local q = F.hp:below(10) & (F.kind:is("orc") | F.kind:is("troll")) & ~F.boss:is(true)
local match, src = compile(q)
print(src)

local mobs = {
  { kind = "orc", hp = 5, boss = false }, { kind = "orc", hp = 50, boss = false },
  { kind = "troll", hp = 8, boss = true }, { kind = "troll", hp = 3, boss = false },
  { kind = "bat", hp = 2, boss = false },
}
for i, m in ipairs(mobs) do
  if match(m) then print(("match: mob %d (%s, hp %d)"):format(i, m.kind, m.hp)) end
end
```

Output:

```text
result of a < metamethod:	true
return function(e) return (((e["hp"] < 10) and ((e["kind"] == "orc") or (e["kind"] == "troll"))) and (not (e["boss"] == true))) end
match: mob 1 (orc, hp 5)
match: mob 4 (troll, hp 3)
```

- **Comparison metamethods cannot build trees.** Lua converts the result of `__lt`, `__le` and `__eq` to a boolean, so `F.hp < 10` evaluates to `true`, not to a node. Comparisons therefore become methods: `F.hp:below(10)`.
- **`and`, `or` and `not` cannot be overloaded at all**, because they are control structures that short-circuit. The bitwise operators `&`, `|` and `~` (Lua 5.3 and later) have metamethods and stand in for them. Their precedence is like that of `and` and `or` (`&` binds tighter than `|`), but they all bind tighter than comparisons, so use parentheses generously.

The `F` table creates a field node for any name on access (`F.hp`, `F.kind`), so queries read naturally. The tree is then compiled to a Lua function with the code-generation rules from Section 12.4 (`%q` for every literal, an empty environment), and the compiled function runs at full speed, with no tree walking per entity. On Lua 5.1 and LuaJIT, which lack the bitwise metamethods, use methods (`a:And(b)`) or `*` and `+` instead.

## 13.5 Your own syntax

Sometimes Lua syntax is the wrong fit: a writer producing branching dialogue should not have to balance braces and quotes. A line-based format is easier to write and to read, and a parser for it is short:

```lua
-- dialogue.lua: when Lua syntax is not the right fit, parse your own.
-- A line-based dialogue format compiled to plain tables, with errors that
-- name the line.
local source = [[
# The guard at the gate
@gate
Guard: Halt! Who goes there?
> A friend. -> friend
> None of your business. -> fight

@friend
Guard: Then pass, friend.

@fight
Guard: Then draw your sword!
> Run away. -> gate
> Fight. -> brawl
]]

local function parse(text, name)
  local nodes, current, errors = {}, nil, {}
  local n = 0
  for raw in (text .. "\n"):gmatch("(.-)\r?\n") do
    n = n + 1
    local function fail(msg) errors[#errors + 1] = ("%s:%d: %s"):format(name, n, msg) end
    local line = raw:match("^%s*(.-)%s*$")                -- trim (5.5: loop variables are read-only)
    if line == "" or line:find("^#") then                 -- blank or comment
    elseif line:find("^@") then
      local id = line:match("^@([%a_][%w_]*)$")
      if not id then fail("bad node name: " .. line)
      elseif nodes[id] then fail("node @" .. id .. " defined twice")
      else current = { id = id, lines = {}, choices = {}, line = n }; nodes[id] = current end
    elseif not current then fail("text before the first @node")
    elseif line:find("^>") then
      local text_, target = line:match("^>%s*(.-)%s*%->%s*([%a_][%w_]*)$")
      if not text_ then fail("a choice must look like: > text -> node")
      else current.choices[#current.choices + 1] = { text = text_, target = target, line = n } end
    else
      local who, said = line:match("^([^:]+):%s*(.+)$")
      if not who then fail("a line must look like: Speaker: text")
      else current.lines[#current.lines + 1] = { who = who, text = said } end
    end
  end
  for _, node in pairs(nodes) do                          -- second pass: links
    for _, c in ipairs(node.choices) do
      if not nodes[c.target] then
        errors[#errors + 1] = ("%s:%d: choice leads to unknown node @%s"):format(name, c.line, c.target)
      end
    end
  end
  table.sort(errors, function(a, b)                     -- report in line order
    return tonumber(a:match(":(%d+):")) < tonumber(b:match(":(%d+):"))
  end)
  return nodes, errors
end

local nodes, errors = parse(source, "guard.dlg")
for _, e in ipairs(errors) do print(e) end
local gate = nodes.gate
print(gate.lines[1].who .. " says: " .. gate.lines[1].text)
for i, c in ipairs(gate.choices) do print(("  %d. %s  (-> @%s)"):format(i, c.text, c.target)) end
```

Output:

```text
guard.dlg:13: choice leads to unknown node @brawl
Guard says: Halt! Who goes there?
  1. A friend.  (-> @friend)
  2. None of your business.  (-> @fight)
```

The parser follows a pattern that scales to most small languages:

1. **Read line by line, counting lines**, and classify each line with an anchored pattern (`^@`, `^>`, `Speaker: text`). Each kind has exactly one pattern that accepts it; anything else is an error that says what the line should look like.
2. **Build plain tables**: nodes with lines and choices, no behaviour.
3. **Check references in a second pass**, once every node is known, and report errors in line order.
4. **Keep line numbers in the data** (`c.line`) so that later checks can still point at the source.

For larger grammars, LPeg (a parsing library by Lua's authors, installed with LuaRocks) builds parsers from composable patterns and is the standard tool; the structure (parse to data, check, then interpret or compile) stays the same.

## 13.6 Choosing a design

| Need | Use |
|---|---|
| Configuration, level and item data | Plain Lua with a DSL environment (13.2) |
| Event rules and scripted sequences | Words that build commands, plus an interpreter (13.3) |
| Queries and filters that run often | Expression trees compiled with `load` (13.4) |
| Text written by non-programmers | A small custom syntax and parser (13.5) |

Whatever the design, load DSL files as text with a minimal environment; if the files come from users, load them through the sandbox from Chapter 11, which supplies instruction and memory budgets as well.

## 13.7 Common mistakes

- **Error messages that point into the loader.** Use `debug.getinfo` levels or `error(msg, level)` so errors name the user's file and line.
- **Stopping at the first error** when the user could fix them all at once.
- **DSL words that act immediately**, so that nothing can be validated, printed or replayed.
- **Overloading `<` or `==` to build trees.** The result is converted to a boolean.
- **Forgetting precedence** when `&` and `|` stand in for `and` and `or`.
- **Loading DSL files with the full global environment**, so that a level file can call `os.remove`.
- **A custom syntax with no line numbers in its errors.**

## 13.8 Summary

Lua's call syntax, table constructors and environments make internal DSLs cheap: a level format is three curried functions in an environment. Report errors at the user's line with `debug.getinfo`, collect them all, and validate against a schema. Behaviour DSLs should build commands that an interpreter runs, so that rules can be checked, printed and replayed. Operators can build expression trees, except comparisons (results become booleans) and `and`, `or`, `not` (not overloadable); compile the trees with `load` for speed. When Lua syntax does not fit, a line-based parser with anchored patterns, a second pass for references and line-numbered errors is short and robust.

## Exercises

1. Make the level loader two-pass, so that `place` may come before the `entity` it names, while still reporting unknown names with the line of the `place`.
2. Add a `check()` function to the rule DSL that reports every `spawn` of an entity not defined in a level, using the data from `level_dsl.lua`.
3. Extend the query language with `F.hp:between(a, b)` and `F.name:matches(pattern)`, and make the compiler reject a pattern that is not a string with an error naming the query.
4. Add conditions to the dialogue format: a choice line may end with `[if has_key]`, and the parsed choice should carry the condition name. Report a condition that uses anything but a plain identifier.
5. Write a dialogue runner that walks the parsed nodes, prints lines and reads a choice number from standard input, and a test that drives it with a fixed list of choices.
