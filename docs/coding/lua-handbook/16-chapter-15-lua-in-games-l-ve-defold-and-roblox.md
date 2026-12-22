# Chapter 15: Lua in Games: LÖVE, Defold and Roblox


Lua's largest audience is game developers. This chapter looks at three environments you are likely to meet: **LÖVE**, a free 2D framework where your whole game is Lua; **Defold**, a free engine with an editor that scripts game objects in Lua; and **Roblox**, whose language Luau grew out of Lua 5.1. For each, it covers the programming model, the dialect differences from the Lua 5.5 taught in this book, and a working example. It ends by putting Skirmish on screen with LÖVE.

The examples in this chapter need their engines, so they are marked "not run" for the book's Lua checker. The Skirmish LÖVE front end in Section 15.6 was smoke-tested under LuaJIT 2.1 and Lua 5.4 with a stub of the LÖVE API that calls `love.load`, `love.update` and `love.draw`; it was not run inside LÖVE itself.

## 15.1 Which Lua is inside?

| Environment | Language | Notes |
| --- | --- | --- |
| LÖVE 11.5 | LuaJIT 2.1 (Lua 5.1 plus extensions) | Has `goto`, the `bit` library and the FFI; no integers, `//`, `<const>` or `<close>`. |
| Defold | LuaJIT on most platforms, Lua 5.1 semantics | Write code that runs on plain 5.1, because some platforms use the standard interpreter. |
| Roblox | Luau (derived from Lua 5.1) | Adds gradual types, `continue`, `+=`, string interpolation; no `goto`; sandboxed. |
| Neovim, many tools | LuaJIT | See Chapter 16. |
| Custom engines | Usually Lua 5.4 or 5.5, or LuaJIT | Whatever the developers embedded. |

The practical consequence: the core of this book (tables, functions, closures, metatables, coroutines, modules) works everywhere. The newer features work only on 5.4 and 5.5: integer division, bitwise operators, `<const>`, `<close>`, `global` declarations and named varargs. Keep game logic to the common subset when it must run in several places.

Lua 5.1 and LuaJIT also differ in one structural way. They have no `_ENV`; instead each function has an *environment* set with `setfenv(f, env)` and read with `getfenv(f)`. Sandboxing code that uses `load(src, name, "t", env)` in 5.4 uses `setfenv(loadstring(src), env)` in 5.1.

## 15.2 LÖVE: the callback model

A LÖVE game is a folder with a `main.lua` file. LÖVE calls functions you define in the global `love` table:

| Callback | When it runs |
| --- | --- |
| `love.load()` | once, at start-up |
| `love.update(dt)` | every frame, with the seconds since the last frame |
| `love.draw()` | every frame, after `update`; all drawing happens here |
| `love.keypressed(key)`, `love.mousepressed(x, y, button)` | on input events |
| `love.conf(t)` | in `conf.lua`, before the window opens, to set window size and modules |

A minimal game that moves a square with the arrow keys:

```lua
-- not run: needs LÖVE
local player = { x = 100, y = 100, speed = 200 }

function love.update(dt)
  if love.keyboard.isDown("right") then player.x = player.x + player.speed * dt end
  if love.keyboard.isDown("left")  then player.x = player.x - player.speed * dt end
  if love.keyboard.isDown("down")  then player.y = player.y + player.speed * dt end
  if love.keyboard.isDown("up")    then player.y = player.y - player.speed * dt end
end

function love.draw()
  love.graphics.rectangle("fill", player.x, player.y, 32, 32)
end
```

Run it with `love .` in the folder. Multiplying movement by `dt` makes speed independent of frame rate. LÖVE's modules cover graphics, audio, input, physics (Box2D through `love.physics`), file system access sandboxed to the game folder and a save directory, threads with message channels, and more.

## 15.3 LÖVE patterns worth knowing

- **Separate logic from drawing.** Keep game state and rules in plain Lua modules with no `love.*` calls, as Skirmish does. They can then be tested with standalone Lua (Chapter 10).
- **Fixed time step for simulations.** Accumulate `dt` and advance the simulation in fixed steps, so physics and turn timing do not depend on frame rate. Section 15.6 does this.
- **Game states.** Represent menus, play and pause as tables with their own `update`, `draw` and `keypressed`, and forward the callbacks to the current state.
- **Coroutines for sequences.** Cutscenes, tutorials and timed events read naturally as coroutines resumed from `love.update` (Chapter 11).
- **Libraries.** Common pure-Lua libraries include *bump.lua* (collision), *anim8* (sprite animation), *hump* and *knife* (utilities), and *STI* (Tiled maps). Copy them into your project.
- **Distribution.** A `.love` file is just a zip of the game folder. LÖVE's wiki documents how to fuse it with the engine into a standalone executable for each platform.

At the time of writing, 11.5 (December 2023) is the current stable LÖVE release, and version 12.0 is in development. Check the LÖVE wiki for API changes before upgrading a project.

## 15.4 Defold: scripts on game objects

Defold is a free, source-available 3D-capable engine popular for 2D and mobile games. You build scenes from *game objects* in its editor, and attach `.script` files written in Lua. A script defines lifecycle functions that receive `self`, a table holding that instance's state:

```lua
-- not run: needs Defold (player.script)
go.property("speed", 200)                  -- editable in the editor

function init(self)
  msg.post(".", "acquire_input_focus")     -- ask for input events
  self.dir = vmath.vector3()
end

function update(self, dt)
  local pos = go.get_position()
  go.set_position(pos + self.dir * self.speed * dt)
  self.dir = vmath.vector3()
end

function on_input(self, action_id, action)
  if action_id == hash("right") then self.dir.x = 1
  elseif action_id == hash("left") then self.dir.x = -1 end
end

function on_message(self, message_id, message, sender)
  if message_id == hash("hit") then
    print("hit for " .. message.damage)
  end
end
```

Points that differ from plain Lua:

- Game objects communicate by **message passing** (`msg.post(receiver, message_id, table)`), which arrives in `on_message`. There are no direct references between scripts' internals.
- Identifiers are **hashes** (`hash("right")`) for speed, compared by value.
- Vector maths uses the built-in `vmath` library (`vector3`, `quat`, `matrix4`).
- Shared code lives in ordinary `.lua` modules loaded with `require`, which is where you put engine-independent logic.

## 15.5 Roblox and Luau

Roblox experiences are scripted in **Luau**, a language derived from Lua 5.1 that Roblox has extended with gradual typing and other features, and open-sourced. Most of this book applies directly. The main differences:

| Feature | Luau |
| --- | --- |
| Types | Optional annotations, `local hp: number = 10`, checked by the type checker in `--!strict` mode |
| Compound assignment | `x += 1`, `s ..= "!"` |
| `continue` | A real `continue` statement in loops |
| String interpolation | `` `\{name\} has \{hp\} hp` `` with backticks |
| If-expressions | `local label = if hp > 0 then "alive" else "down"` |
| Generalised iteration | `for k, v in t do` without `pairs` |
| Floor division | `//` is supported |
| Missing from Lua 5.4/5.5 | `goto`, integer subtype, `<const>`, `<close>`, `_ENV`, `global` |
| Libraries | `io`, `os` (mostly), `debug` and `load` of bytecode are unavailable or restricted; Roblox adds `task`, `buffer`, `vector` and the engine API |

A server script that damages players who touch a part:

```lua
-- not run: Luau, needs Roblox Studio (a Script inside a Part)
--!strict
local part = script.Parent :: BasePart
local DAMAGE = 10
local cooldown: { [Player]: boolean } = {}

part.Touched:Connect(function(hit: BasePart)
  local character = hit.Parent
  local humanoid = character and character:FindFirstChildOfClass("Humanoid")
  local player = character and game.Players:GetPlayerFromCharacter(character)
  if not humanoid or not player or cooldown[player] then return end
  cooldown[player] = true
  humanoid:TakeDamage(DAMAGE)
  print(`{player.Name} took {DAMAGE} damage`)
  task.wait(1)                          -- yield this handler for one second
  cooldown[player] = nil
end)
```

The Roblox programming model is event-driven: you connect functions to *signals* such as `Touched`, `PlayerAdded` or `Heartbeat`. Code runs either on the server (`Script`) or on each player's device (`LocalScript`), and the two talk through `RemoteEvent` and `RemoteFunction` objects. Never trust the client: validate everything that arrives from a `RemoteEvent` on the server, because exploiters can send anything.

## 15.6 Project: Skirmish on screen with LÖVE

Because the Skirmish modules from Chapter 9 contain no engine calls and use only Lua 5.1-compatible features, they run unchanged under LÖVE's LuaJIT. Put the `skirmish` folder next to this `main.lua` and `conf.lua`:

```lua
-- not run: needs LÖVE (smoke-tested with a stub, see the chapter introduction)
-- main.lua: a LÖVE front end for Skirmish (LÖVE 11.x, LuaJIT)
local sk = require("skirmish")
local V = sk.Vec2

local TILE = 48
local arena, winner, timer
local STEP = 0.6                     -- seconds between rounds

local function new_game()
  arena = sk.Arena.new()
  arena:add(sk.Fighter.new{ name = "Pip", team = "hero", pos = V(1, 1), hp = 20, atk = 5 })
  arena:add(sk.Fighter.new{ name = "Wren", team = "hero", pos = V(1, 3), hp = 12, atk = 3, range = 3 })
  arena:add(sk.Fighter.new{ name = "Grub", team = "goblin", pos = V(6, 2), hp = 12, atk = 4 })
  arena:add(sk.Fighter.new{ name = "Snag", team = "goblin", pos = V(6, 4), hp = 10, atk = 3 })
  winner, timer = nil, 0
end

function love.load()
  love.window.setTitle("Skirmish")
  love.graphics.setFont(love.graphics.newFont(14))
  new_game()
end

function love.update(dt)
  if winner then return end
  timer = timer + dt
  if timer >= STEP then                 -- advance the simulation in fixed steps
    timer = timer - STEP
    for _, f in ipairs(arena.fighters) do
      if f:alive() then f:act(arena) end
    end
    winner = arena:winner()
  end
end

function love.draw()
  for _, f in ipairs(arena.fighters) do
    local x, y = f.pos.x * TILE, f.pos.y * TILE
    if f:alive() then
      if f.team == "hero" then love.graphics.setColor(0.3, 0.6, 1) else love.graphics.setColor(0.4, 0.8, 0.3) end
    else
      love.graphics.setColor(0.4, 0.4, 0.4)
    end
    love.graphics.rectangle("fill", x, y, TILE - 4, TILE - 4, 6, 6)
    love.graphics.setColor(1, 1, 1)
    love.graphics.print(("%s %d"):format(f.name, f.hp), x, y + TILE - 2)
  end
  local first = math.max(1, #arena.lines - 5)          -- last six log lines
  for i = first, #arena.lines do
    love.graphics.print(arena.lines[i], 10, 300 + (i - first) * 18)
  end
  if winner then love.graphics.print(winner .. " win! Press R to restart", 10, 270) end
end

function love.keypressed(key)
  if key == "r" then new_game() end
  if key == "escape" then love.event.quit() end
end
```

```lua
-- not run: needs LÖVE
function love.conf(t)
  t.window.width, t.window.height = 480, 420
  t.version = "11.5"
end
```

The simulation advances one round every 0.6 seconds using an accumulator, so the speed of the fight does not depend on the frame rate, while drawing happens every frame. Heroes are blue, goblins green, and fallen fighters grey. The stub used to smoke-test it replaces every `love.graphics` function with a function that does nothing, runs 200 frames and a restart, and checks that no error is raised.

Note one LÖVE-specific detail: LÖVE's `require` also searches `?/init.lua`, so `require("skirmish")` finds `skirmish/init.lua`. Plain LuaJIT's default `package.path` does not include that pattern, which is why the stub adds it.

## 15.7 The game loop: fixed timesteps and interpolation

LÖVE calls `love.update(dt)` once per frame with the time since the last frame. Using that `dt` directly for movement is fine for simple games, but it makes physics and combat depend on the frame rate: a slow frame produces one big step, which can let a fast bullet pass through a wall. Most action games therefore run their simulation at a *fixed* rate, say 60 steps per second, and let rendering run as fast as it can. An *accumulator* converts variable frame times into whole fixed steps:

```lua
local STEP = 1 / 60
local accumulator, steps_run = 0, 0
local state = { x = 0, prev_x = 0, vx = 120 }           -- pixels per second

local function simulate(dt)
  state.prev_x = state.x
  state.x = state.x + state.vx * dt
  steps_run = steps_run + 1
end

local function frame(dt)                                -- what love.update would do
  dt = math.min(dt, 0.25)                               -- avoid a "spiral of death"
  accumulator = accumulator + dt
  while accumulator >= STEP do
    simulate(STEP)
    accumulator = accumulator - STEP
  end
  local alpha = accumulator / STEP                      -- how far into the next step
  return state.prev_x + (state.x - state.prev_x) * alpha   -- position to draw
end

local frame_times = { 1/30, 1/144, 1/144, 1/60, 0.1, 1/60 }   -- an uneven frame rate
local total = 0
for _, dt in ipairs(frame_times) do frame(dt); total = total + dt end
print(("simulated %.4f s in %d fixed steps, %.4f s left over"):format(
  steps_run * STEP, steps_run, accumulator))
print(("x = %.1f, which is vx * simulated time: %s"):format(
  state.x, tostring(math.abs(state.x - 120 * steps_run * STEP) < 1e-9)))
```

Output:

```text
simulated 0.1667 s in 10 fixed steps, 0.0139 s left over
x = 20.0, which is vx * simulated time: true
```

The six frames add up to about 0.181 seconds, which is ten whole steps of 1/60 second with the remainder carried into the next frame. Three parts make this work. The `while` loop runs as many fixed steps as the elapsed time allows, so the simulation advances at exactly 60 steps per second of game time however uneven the frames are. Clamping `dt` stops a long pause (a window drag, a breakpoint) from forcing hundreds of catch-up steps. And `alpha` lets the renderer draw each object between its previous and current positions, so motion looks smooth even when a frame falls between two steps.

## 15.8 Scenes and state stacks

A game moves between screens: title, gameplay, pause, inventory, game over. A *state stack* handles this neatly. The top state receives updates, input and drawing; pushing a pause menu on top of gameplay suspends gameplay without destroying it, and popping the menu resumes exactly where play left off.

```lua
local Stack = { states = {} }
function Stack.push(s) Stack.states[#Stack.states + 1] = s; if s.enter then s:enter() end end
function Stack.pop()
  local s = table.remove(Stack.states)
  if s and s.leave then s:leave() end
  return s
end
function Stack.top() return Stack.states[#Stack.states] end
function Stack.update(dt) local s = Stack.top(); if s and s.update then s:update(dt) end end
function Stack.keypressed(k) local s = Stack.top(); if s and s.keypressed then s:keypressed(k) end end

local Pause = { name = "pause" }
function Pause:enter() print("paused") end
function Pause:leave() print("resumed") end
function Pause:keypressed(k) if k == "escape" then Stack.pop() end end

local Play = { name = "play", time = 0 }
function Play:update(dt) self.time = self.time + dt end
function Play:keypressed(k) if k == "escape" then Stack.push(Pause) end end

Stack.push(Play)
Stack.update(1.0)
Stack.keypressed("escape")          -- opens the pause menu
Stack.update(5.0)                   -- goes to the pause state, which ignores time
Stack.keypressed("escape")          -- closes it
Stack.update(1.0)
print(Stack.top().name, Play.time)
```

Output:

```text
paused
resumed
play	2.0
```

In LÖVE, forward `love.update`, `love.draw`, `love.keypressed` and the other callbacks to the stack. To draw gameplay dimmed behind a pause menu, let `Stack.draw` draw every state from the bottom up, or give each state a flag saying whether the state beneath it should still be drawn.

## 15.9 Performance and shipping checklist for LÖVE

| Area | Advice |
| --- | --- |
| Loading | create images, fonts, sounds and shaders once in `love.load`, never inside `love.update` or `love.draw` |
| Drawing many sprites | use a `SpriteBatch` or a texture atlas; each separate `love.graphics.draw` of a different image is a separate draw call |
| Text | cache `love.graphics.newText` objects for text that rarely changes |
| Garbage | avoid creating tables per frame in `love.update` (Section 13.10); reuse vectors and particle tables |
| Physics | `love.physics` (Box2D) expects metres, not pixels; set `love.physics.setMeter` and keep bodies a sensible size |
| Timing | use `love.timer.getTime()` for measurements, not `os.clock()` |
| Debugging | `love.errorhandler` can be replaced to show your own crash screen with the traceback |
| Packaging | zip the game folder's contents (with `main.lua` at the top level of the zip) and rename it to `.love`; fuse it with the LÖVE executable to make a standalone build |
| Saving | write only through `love.filesystem`, which uses a per-game save directory and works on every platform |

## 15.10 Summary

- LÖVE and Defold use LuaJIT with Lua 5.1 semantics; Roblox uses Luau, derived from 5.1 with types and conveniences.
- Avoid 5.4/5.5-only features in code that must run in these engines, and use `setfenv` instead of `_ENV` there.
- LÖVE games are a set of callbacks; Defold scripts are lifecycle functions on game objects that communicate by messages; Roblox scripts connect to signals.
- Keep game rules in engine-independent modules: they can be tested with plain Lua and reused across engines.

## Exercises

1. Add a "pause" game state to the Skirmish LÖVE front end, toggled with the space bar.
2. Draw a health bar above each fighter, coloured from green to red by `hp / max_hp`.
3. Write a compatibility module `compat.lua` that provides `unpack` (from `table.unpack` or the 5.1 global `unpack`) and `load_sandboxed(src, env)`, which uses `load` with an environment on Lua 5.2 and later and `loadstring` plus `setfenv` on Lua 5.1 and LuaJIT.
4. Port the moving-square example to a Defold script that also clamps the position to a 960 by 640 screen.
5. Write a Luau version of the Skirmish `Fighter` class with type annotations for its fields and methods.
6. Add `Stack.draw()` to the state stack of Section 15.8. It draws the top state, and also the states beneath it for as long as each state above has `transparent = true`, drawing from the bottom up. Test it with gameplay, a transparent pause menu and an opaque inventory screen.
7. Use the fixed-timestep loop of Section 15.7 to simulate a falling ball with gravity, and show that two very different sequences of frame times that add up to the same number of fixed steps give exactly the same height.
