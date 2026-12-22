# Chapter 18: Data-Driven Design, State Machines and Little Languages


The fastest way to make a game better is to let designers change it without a programmer. That means moving content out of code and into data: unit stats, item lists, AI rules, dialogue. Lua is unusually good at this, because a Lua table constructor *is* a readable data format, and because Lua's syntax can be bent into small special-purpose languages. This chapter shows the main techniques and finishes by making Skirmish's units and AI data-driven.

Every listing in this chapter is self-contained and was run on Lua 5.5 and Lua 5.4.

## 18.1 Why data-driven?

| Hard-coded | Data-driven |
| --- | --- |
| a goblin's stats live inside `Goblin.new` | a goblin is a row in `units.lua` |
| changing a value means editing and testing code | changing a value means editing a table |
| only programmers can tune the game | designers and modders can |
| adding a unit means a new class | adding a unit means a new entry |
| errors appear as crashes | data can be validated with clear messages (Section 16.7) |

The cost is a little machinery to load, check and interpret the data, which this chapter builds.

## 18.2 Unit databases with templates

Most units share most of their values. Writing each in full invites inconsistency, so give entries a `base` that they inherit from, and resolve the inheritance once at load time:

```lua
local defs = {
  creature = { hp = 10, atk = 2, speed = 1, tags = { "living" } },
  goblin   = { base = "creature", hp = 8, atk = 3 },
  archer   = { base = "goblin", range = 3, atk = 2 },
  ogre     = { base = "creature", hp = 30, atk = 6, speed = 0.5 },
  golem    = { base = "statue", hp = 50 },              -- a mistake: no "statue"
}

local function resolve(defs)
  local done, visiting, problems = {}, {}, {}
  local function build(name)
    if done[name] then return done[name] end
    local def = defs[name]
    if not def then return nil, "unknown base '" .. name .. "'" end
    if visiting[name] then return nil, "inheritance cycle at '" .. name .. "'" end
    visiting[name] = true
    local out = {}
    if def.base then
      local parent, err = build(def.base)
      if not parent then visiting[name] = nil; return nil, err end
      for k, v in pairs(parent) do out[k] = v end
    end
    for k, v in pairs(def) do if k ~= "base" then out[k] = v end end
    out.id = name
    visiting[name] = nil
    done[name] = out
    return out
  end
  local names = {}
  for name in pairs(defs) do names[#names + 1] = name end
  table.sort(names)
  for _, name in ipairs(names) do
    local _, err = build(name)
    if err then problems[#problems + 1] = name .. ": " .. err end
  end
  return done, problems
end

local units, problems = resolve(defs)
for _, p in ipairs(problems) do print("problem:", p) end
local a = units.archer
print(a.id, a.hp, a.atk, a.range, a.speed, a.tags[1])
print(units.ogre.hp, units.goblin.range)
```

Output:

```text
problem:	golem: unknown base 'statue'
archer	8	2	3	1	living
30	nil
```

The archer inherits `hp = 8` from goblin and `speed` and `tags` from creature, and overrides `atk`. Two things deserve care. Resolution copies values, so nested tables such as `tags` are *shared* between units: if a game changes a unit's tags at run time, deep-copy them (Exercise 5.6) or treat definitions as read-only (Section 7.10). And `visiting` catches cycles such as a unit that is its own grandparent, which would otherwise recurse forever.

## 18.3 Table-driven state machines

Game AI is often a *finite state machine*: a guard is idle, becomes alert when it hears something, chases when it sees the player, attacks in range, and gives up after losing sight for a while. Written as nested `if` statements, this quickly becomes tangled. Written as data, each state lists its transitions as condition and target pairs, and one small function runs any machine:

```lua
local guard_fsm = {
  initial = "idle",
  states = {
    idle   = { { "heard_noise", "alert" }, { "sees_player", "chase" } },
    alert  = { { "sees_player", "chase" }, { "calm_for_3", "idle" } },
    chase  = { { "in_range", "attack" }, { "lost_player", "alert" } },
    attack = { { "out_of_range", "chase" } },
  },
}

local function step(fsm, state, facts)
  for _, t in ipairs(fsm.states[state]) do
    if facts[t[1]] then return t[2], t[1] end
  end
  return state
end

local timeline = {
  {},
  { heard_noise = true },
  { sees_player = true },
  { in_range = true },
  { out_of_range = true },
  { lost_player = true },
  { calm_for_3 = true },
}
local state = guard_fsm.initial
for tick, facts in ipairs(timeline) do
  local new, why = step(guard_fsm, state, facts)
  print(tick, state .. " -> " .. new, why or "")
  state = new
end
```

Output:

```text
1	idle -> idle	
2	idle -> alert	heard_noise
3	alert -> chase	sees_player
4	chase -> attack	in_range
5	attack -> chase	out_of_range
6	chase -> alert	lost_player
7	alert -> idle	calm_for_3
```

The machine is now data that can be drawn as a diagram, checked for unreachable states, and edited without touching `step`. Real games add `enter` and `exit` functions per state, for example to play an alert sound once on entering `alert`.

## 18.4 Behaviour trees

State machines get unwieldy when an agent has many behaviours with priorities. A *behaviour tree* composes small nodes instead. Each node is ticked and returns `"success"`, `"failure"` or `"running"`. Two composite nodes do most of the work:

| Node | Runs its children | Returns |
| --- | --- | --- |
| *sequence* | in order, until one does not succeed | success if all succeed; otherwise the first failure or running |
| *selector* | in order, until one does not fail | failure if all fail; otherwise the first success or running |
| *condition* | no children; tests something | success or failure |
| *action* | no children; does something | success, failure or running |

In Lua, each node is just a function that takes the agent and returns a status, and composites are closures over their children:

```lua
-- file: bt.lua
local bt = {}
function bt.sequence(...)
  local children = { ... }
  return function(agent)
    for _, child in ipairs(children) do
      local s = child(agent)
      if s ~= "success" then return s end
    end
    return "success"
  end
end
function bt.selector(...)
  local children = { ... }
  return function(agent)
    for _, child in ipairs(children) do
      local s = child(agent)
      if s ~= "failure" then return s end
    end
    return "failure"
  end
end
function bt.condition(test) return function(agent) return test(agent) and "success" or "failure" end end
function bt.action(fn) return fn end
return bt
```

```lua
local bt = require("bt")
local log = {}
local function say(agent, what) log[#log + 1] = agent.name .. ": " .. what end

local brain = bt.selector(
  bt.sequence(                                          -- flee when badly hurt
    bt.condition(function(a) return a.hp < 3 end),
    bt.action(function(a) say(a, "flees"); return "success" end)),
  bt.sequence(                                          -- attack an adjacent enemy
    bt.condition(function(a) return a.enemy_dist == 1 end),
    bt.action(function(a) say(a, "attacks"); return "success" end)),
  bt.action(function(a)                                 -- otherwise approach, which takes time
    a.enemy_dist = a.enemy_dist - 1
    say(a, "approaches")
    return a.enemy_dist > 1 and "running" or "success"
  end))

local grub = { name = "Grub", hp = 8, enemy_dist = 3 }
for tick = 1, 4 do
  if tick == 4 then grub.hp = 2 end
  local status = brain(grub)
  print(tick, status, log[#log])
end
```

Output:

```text
1	running	Grub: approaches
2	success	Grub: approaches
3	success	Grub: attacks
4	success	Grub: flees
```

Priorities come from order: fleeing is checked first, so it overrides attacking as soon as hp drops. Adding a behaviour, such as drinking a potion, means inserting one more sequence at the right place, without changing the others. Because the nodes are plain functions, a tree can also be built from data, for example `{ "selector", { "sequence", "is_hurt", "flee" }, ... }`, with a small function that maps names to node constructors.

## 18.5 Tweens and easing

Much of a game's feel comes from motion that eases in and out: a menu sliding, a health bar draining, damage numbers rising and fading. A *tween* moves a field from one value to another over a duration, shaped by an *easing function* that maps time from 0 to 1 onto progress from 0 to 1:

```lua
local ease = {
  linear   = function(t) return t end,
  in_quad  = function(t) return t * t end,
  out_quad = function(t) return t * (2 - t) end,
  in_out_cubic = function(t)
    if t < 0.5 then return 4 * t * t * t end
    local u = -2 * t + 2
    return 1 - u * u * u / 2
  end,
}

local tweens = {}
local function tween(obj, field, to, duration, easing)
  tweens[#tweens + 1] = { obj = obj, field = field, from = obj[field], to = to,
                          time = 0, duration = duration, ease = ease[easing or "linear"] }
end
local function update(dt)
  for i = #tweens, 1, -1 do
    local tw = tweens[i]
    tw.time = math.min(tw.time + dt, tw.duration)
    local p = tw.ease(tw.time / tw.duration)
    tw.obj[tw.field] = tw.from + (tw.to - tw.from) * p
    if tw.time >= tw.duration then table.remove(tweens, i) end
  end
end

local bar = { width = 100 }
local panel = { x = -200 }
tween(bar, "width", 40, 1.0, "out_quad")
tween(panel, "x", 0, 1.0, "in_out_cubic")
for step = 1, 4 do
  update(0.25)
  print(("t=%.2f width=%.1f panel=%.1f active=%d"):format(step * 0.25, bar.width, panel.x, #tweens))
end
```

Output:

```text
t=0.25 width=73.8 panel=-187.5 active=2
t=0.50 width=55.0 panel=-100.0 active=2
t=0.75 width=43.8 panel=-12.5 active=2
t=1.00 width=40.0 panel=0.0 active=0
```

`out_quad` starts fast and slows down, which suits a health bar draining after a hit; `in_out_cubic` starts and ends gently, which suits a panel sliding in. Because tweens are data (a table per tween), a designer can specify them in a file, and the same update function runs them all.

## 18.6 A little language for dialogue

Lua's syntax allows a call with a single string or table argument to drop its parentheses: `say "hello"` is `say("hello")`, and `choice { ... }` is `choice({ ... })`. With a custom environment for `load` (Section 2.9), a dialogue file can look like a script for writers rather than code, while still being ordinary Lua:

```lua
local script = [[
say "Welcome, traveller."
local answer = choice { "Buy a potion", "Ask about the cave", "Leave" }
if answer == 1 then
  say "That will be five gold."
  give "potion"
elseif answer == 2 then
  say "Nobody comes back from the cave."
  say "Well, almost nobody."
end
say "Safe travels."
]]

local function run_dialogue(source, choices)
  local inventory, lines = {}, {}
  local env = {
    say = function(text) coroutine.yield("line", text) end,
    choice = function(options) return coroutine.yield("choice", options) end,
    give = function(item) inventory[#inventory + 1] = item end,
  }
  local chunk = assert(load(source, "=dialogue", "t", env))
  local co = coroutine.create(chunk)
  local reply, next_choice = nil, 1
  while true do
    local ok, kind, value = coroutine.resume(co, reply)
    assert(ok, kind)
    if coroutine.status(co) == "dead" then break end
    reply = nil
    if kind == "line" then
      lines[#lines + 1] = value
    else                                   -- a choice: answer from the scripted list
      reply = choices[next_choice]; next_choice = next_choice + 1
      lines[#lines + 1] = ("> %s"):format(value[reply])
    end
  end
  return lines, inventory
end

local lines, items = run_dialogue(script, { 1 })
print(table.concat(lines, "\n"))
print("items:", table.concat(items, ","))
local _, none = run_dialogue(script, { 3 })
print("leaving gives", #none, "items")
```

Output:

```text
Welcome, traveller.
> Buy a potion
That will be five gold.
Safe travels.
items:	potion
leaving gives	0	items
```

This combines several of the book's ideas: the call syntax makes the script readable, the environment gives it exactly three functions and nothing else (so it cannot open files or touch the game's state), and the coroutine turns each `say` and `choice` into a pause that the game can show on screen and resume when the player clicks. Writers get a language that reads like a play; programmers get ordinary Lua they can test.

## 18.7 Project: data-driven Skirmish

The last step combines the chapter: unit definitions with templates come from data, and each unit's AI is a behaviour tree chosen by name in that data. The whole battle is now defined by tables a designer can edit:

```lua
local bt = require("bt")

local unit_defs = {
  soldier = { hp = 10, atk = 3, brain = "brave" },
  coward  = { base = "soldier", hp = 6, atk = 2, brain = "cautious" },
}
local army = {
  { name = "Ada",  def = "soldier", team = "red" },
  { name = "Grub", def = "coward",  team = "green" },
  { name = "Snag", def = "soldier", team = "green" },
}

local function make(def_name)
  local def, out = unit_defs[def_name], {}
  if def.base then for k, v in pairs(unit_defs[def.base]) do out[k] = v end end
  for k, v in pairs(def) do if k ~= "base" then out[k] = v end end
  return out
end

local units = {}
for _, entry in ipairs(army) do
  local u = make(entry.def)
  u.name, u.team, u.max_hp = entry.name, entry.team, u.hp
  units[#units + 1] = u
end

local function enemy_of(u)
  for _, o in ipairs(units) do if o.team ~= u.team and o.hp > 0 then return o end end
end
local attack = bt.action(function(u)
  local e = enemy_of(u)
  if not e then return "failure" end
  e.hp = e.hp - u.atk
  print(("%s hits %s for %d (%d left)"):format(u.name, e.name, u.atk, math.max(e.hp, 0)))
  return "success"
end)
local brains = {
  brave = attack,
  cautious = bt.selector(
    bt.sequence(bt.condition(function(u) return u.hp <= u.max_hp // 2 end),
                bt.action(function(u) print(u.name .. " hides"); return "success" end)),
    attack),
}

for round = 1, 4 do
  for _, u in ipairs(units) do
    if u.hp > 0 then brains[u.brain](u) end
  end
end
local alive = {}
for _, u in ipairs(units) do if u.hp > 0 then alive[#alive + 1] = u.name end end
print("standing:", table.concat(alive, ", "))
```

Output:

```text
Ada hits Grub for 3 (3 left)
Grub hides
Snag hits Ada for 3 (7 left)
Ada hits Grub for 3 (0 left)
Snag hits Ada for 3 (4 left)
Ada hits Snag for 3 (7 left)
Snag hits Ada for 3 (1 left)
Ada hits Snag for 3 (4 left)
Snag hits Ada for 3 (0 left)
standing:	Snag
```

Grub, the cautious unit, drops to half health after the first hit and its tree chooses to hide instead of attacking. In this short listing hiding is only a message, so Ada finishes Grub off; in the full game the hide action would move Grub out of reach, and another condition node could bring it back once healed. The point is where the decisions live: changing Snag to a coward, or giving every soldier 12 hp, is an edit to `unit_defs` or `army`, not to any function.

## 18.8 Summary

- Move content into data: tables are a readable format, and templates with `base` remove repetition.
- Resolve and validate data once at load time, reporting every problem clearly.
- State machines written as transition tables are easy to read, draw and change.
- Behaviour trees build priorities from small reusable nodes; in Lua each node is just a function.
- Tweens and easing functions are data plus one update loop.
- Lua's call syntax, custom environments and coroutines together make little languages, such as dialogue scripts, safe and pleasant to write.

## Exercises

1. Make `resolve` report a unit whose final definition lacks a required field from a list such as `{ "hp", "atk" }`.
2. Add `enter` and `exit` functions to the guard state machine and print a message whenever the guard enters `alert`.
3. Add a `bt.inverter(child)` node that turns success into failure and the reverse, and a `bt.repeat_n(n, child)` node that succeeds after its child has succeeded `n` times in total.
4. Add `ease.out_back`, which overshoots slightly before settling, using `1 + c3 * (t - 1)^3 + c1 * (t - 1)^2` with `c1 = 1.70158` and `c3 = c1 + 1`, and show that its value at `t = 0.8` is above 1.
5. Extend the dialogue language with `set(flag)` and `has(flag)` so that a second visit to the shopkeeper says something different, and run the script twice with the same flags table.
