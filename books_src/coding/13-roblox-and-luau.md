# Building Roblox Games with Luau

Dec 22, 2026 · @Mark Gidley

## Preface

This book teaches you to make games on Roblox with Luau, the programming language Roblox scripts are written in, and Roblox Studio, the free editor you build them in. By the end you will have built, saved, monetized and published a small multiplayer game, and you will know why each piece is written the way it is, so you can carry on alone when the book runs out.

Roblox is unlike the other engines in this library. You do not ship an executable. You publish an *experience* to Roblox's servers, Roblox hosts every match, handles accounts, chat, voice, payments and moderation, and players join from a phone, a console, a PC or a VR headset through one app. That removes a mountain of work and adds a few hard rules. The biggest is that every game is multiplayer and every client is untrusted. Much of this book is about living well with that rule.

### Who this book is for

This book is for people who can already program a little and want to make Roblox games properly, not just paste scripts from videos. You should know what a variable, a function, a loop and a table are. If you have read the Lua book in this section, you are ready. If you know another language well, Chapter 2 gives you enough Lua to follow along.

You do not need to know Roblox. Chapter 1 starts from installing Studio.

### Where this book sits in the library

- *The Lua book* in this section teaches the Lua language itself: values, tables, metatables, closures and coroutines. This book reviews those ideas only briefly and spends its pages on what is different about Luau and Roblox.
- *Game Programming Fundamentals* explains the ideas every engine is built on: the game loop, vectors, collision and state machines. Roblox hides most of the loop from you; that book shows what is underneath.
- *Unity and C#* and *Godot 4 and GDScript* cover general-purpose engines where you own the whole program. Reading one of them alongside this book makes Roblox's design choices easier to see.
- *Game AI* goes deep on pathfinding and decision making. Chapter 12 of this book uses Roblox's built-in `PathfindingService` for simple rival NPCs; that book goes much further.

### What you will build

The running project is **Shard Rush**, a round-based arena game. Glowing crystal shards appear around an arena. Players run to collect them, race rival Scavenger drones for them, spend shards on upgrades (faster boots, a bigger pickup magnet, a dash), climb live and all-time leaderboards, claim daily rewards, earn badges and keep their progress between sessions and between places (a lobby and an arena). A game pass doubles shard pickups and developer products sell shard bundles. It is small enough to finish and has every hard part a real Roblox game has: client-server code, cheating attempts to defend against, saved data that must never be lost or duplicated, purchases that must be granted exactly once, NPCs, cross-server features, and performance on cheap phones.

Each chapter adds a piece. Chapter 21 publishes it.

### How the code in this book was checked

Roblox code is hard to test outside Roblox, because most of it talks to the engine. The book is honest about which code was run where:

- **Pure modules were run and tested.** The thirteen modules that hold the game's rules (`Upgrades`, `RateLimiter`, `DataSchema`, `Signal`, `WeightedPick`, `Validate`, `Receipts`, `Cooldown`, `StateMachine`, `Retry`, `DailyReward`, `Format` and `Nearest`) use no Roblox APIs on purpose. They were run, with the 32 tests in Chapter 19, on the open-source Luau virtual machine (Luau 0.663, embedded through the `mlua` library). All 32 tests pass, as do the extra tests in the exercise solutions. Code listings and solutions marked "Runs in any Luau" were run in full.
- **Every Luau code block was compiled.** Every code block in the book was passed through the same Luau compiler, which catches syntax errors. Engine code then stops at its first Roblox call, because `game`, `workspace` and `Instance` do not exist outside Roblox.
- **Engine code was not run in Studio.** The scripts that use Roblox services were written against the current documentation on create.roblox.com, checked API by API, but were not run inside Roblox Studio while this book was written. Each such listing is marked "Studio" in its heading comment. Type-checking with Roblox's analyzer was also not run; the type annotations were checked by reading. If a listing misbehaves in your copy of Studio, the documentation link in Appendix C for that API is the place to start.

### Which version of Roblox

Roblox updates Studio and the engine every week, so there are no version numbers to pin. This book was written against the documentation as it stood in December 2026. Some recent changes it relies on:

| Change | When | Where it matters |
| --- | --- | --- |
| Luau's new type solver became the default for non-strict scripts | November 2025 | Chapter 3 |
| `Script.RunContext` lets one script type run on client or server | 2022, now the recommended structure | Chapter 6 |
| `UnreliableRemoteEvent` for frequent, droppable messages | 2023 | Chapter 8 |
| The Input Action System (`InputContext`, `InputAction`, `InputBinding`) | 2025, used by the default player scripts | Chapter 11 |
| `MarketplaceService:BindReceiptHandler`, alongside the older `ProcessReceipt` | Recent; in the reference as of December 2026 | Chapter 17 |
| The server authority model (`Workspace.AuthorityMode`) | 2026 | Chapters 8 and 9 |

### How the book is organised

| Part | Chapters | What it covers |
| --- | --- | --- |
| Foundations | 1 to 7 | Studio, Luau, types, objects, the data model, script structure, debugging |
| Multiplayer and safety | 8 and 9 | Client-server code, remotes, replication and security |
| Building the game | 10 to 14 | Physics, players and input, NPCs, interface, animation and audio |
| Data and money | 15 to 17 | Saving data, multiple places and cross-server features, monetization |
| Running a real project | 18 to 21 | Performance, architecture and testing, community libraries, publishing and live operations |

### How to read it

Read Chapters 1 to 9 in order: they are the foundation, and Chapter 9 (security) changes how you write everything after it. Chapters 10 to 18 can be read in any order once Shard Rush's skeleton exists, though Chapter 15 (saving data) is worth reading before 16 and 17. Chapters 19 to 21 are about running a real project with a team.

Most chapters end with a "Common mistakes" section: read it even if you skim the rest, because those lists come from the bugs real Roblox games ship with. Each chapter ends with exercises. Appendix A has a full solution to every one. Appendix B is a glossary of Roblox and Luau terms, and Appendix C lists the documentation pages and other sources used.

Code listings follow Roblox's own style: tabs for indentation, `PascalCase` for services and modules, `camelCase` for local variables and functions. Paths like `ServerScriptService/Services/ShopService` show where an object sits in Studio's Explorer.

## Chapter 1: The Roblox platform and Roblox Studio

Roblox is a platform, not just an engine: you build in Studio, publish to Roblox's cloud, and Roblox runs every server your game needs. This chapter explains what that means for you as a programmer, installs Studio, and gets a first script running.

### 1.1 What Roblox gives you, and what it asks in return

When you publish a game (Roblox calls it an *experience*), Roblox takes over jobs that would take a small team months elsewhere:

- **Hosting.** Roblox starts a fresh server for each group of players and shuts it down when they leave. You never rent a machine.
- **Accounts and social features.** Every player already has an account, a friends list, an avatar, chat and, where allowed, voice.
- **Distribution.** One publish reaches phones, tablets, PCs, Macs, Xbox, PlayStation and VR headsets.
- **Payments.** Players buy with Robux, Roblox's virtual currency, through prompts Roblox shows. You never touch a card number.
- **Moderation and safety.** Uploaded images, audio and text go through Roblox's moderation; chat is filtered for you.

In return you accept Roblox's rules. You write scripts in Luau, inside Roblox's sandbox. You cannot open arbitrary network sockets or read files on the player's device. Your game must follow the Roblox Community Standards and Terms of Use, fill in the Maturity & Compliance questionnaire, and filter any text one player can show another. And your game always runs as a client-server program, even with one player.

### 1.2 The client-server shape of every game

Every Roblox game runs in at least two places:

- **The server** is a Roblox machine in a data centre. It holds the authoritative copy of the game world and runs your server scripts. Players cannot see or change its code.
- **Each client** is a player's device. It shows the world, reads input and runs your client scripts. The player controls it completely: a cheater can read every client script, change values in memory and send any message your remotes accept.

Roblox keeps the two in step by *replication*: changes the server makes to the world are copied to clients automatically. Changes a client makes stay on that client, with a few exceptions such as the player's own character, which the client simulates so movement feels instant.

Hold on to one sentence from this chapter: **the server decides, the client asks.** Chapter 8 explains the machinery and Chapter 9 the reasons in depth.

### 1.3 Installing Studio and making a place

Download Roblox Studio from create.roblox.com and sign in with a Roblox account. Studio runs on Windows and macOS. Studio is free, and so is publishing.

From Studio's start page, create a new experience from the **Baseplate** template. You get a *place*: a world with a grey floor, a spawn location, lighting and a camera. One experience can hold several places (a lobby and several arenas, say) that players teleport between; Shard Rush uses one.

A tour of the windows you will use daily (all under the **View** menu if one is closed):

- **Explorer** shows the *data model*, the tree of every object in the place. Workspace, Players, Lighting and the services under them are all here. Chapter 5 covers it properly.
- **Properties** shows the selected object's properties, such as a part's `Size`, `Color` and `Anchored`.
- **Output** shows `print` output, warnings and errors, each with the script and line it came from. Keep it open always.
- **Toolbox** holds free models, images and sounds made by others. Treat anything in it as untrusted code (section 1.6).
- **Script editor** opens when you double-click a script. It has autocomplete for Roblox APIs and shows type errors as you type.

### 1.4 Your first script

In the Explorer, hover over **ServerScriptService**, click the plus button and insert a **Script**. Rename it `Hello`. Replace its contents with:

```lua
-- Studio · ServerScriptService/Hello
local Players = game:GetService("Players")

print("The server has started")

Players.PlayerAdded:Connect(function(player)
	print(`Welcome, {player.DisplayName}!`)
end)
```

Press **Play** (F5). Studio starts a local server and a client in one window and drops you into the baseplate as your avatar. The Output shows both lines.

Three things in those six lines are pure Roblox:

1. `game` is the root of the data model. `game:GetService("Players")` fetches the Players service, which tracks who is connected. Always fetch services with `GetService`, never by name with `game.Players`: `GetService` works even if a service has been renamed and creates services that are not loaded yet.
2. `Players.PlayerAdded` is an *event* (Roblox's type for it is `RBXScriptSignal`). `:Connect(handler)` runs the handler every time the event fires.
3. The backtick string with `{player.DisplayName}` inside is Luau's string interpolation. Lua 5.x has nothing like it. Chapter 2 lists Luau's other additions.

Now stop the test, insert a **Part** into Workspace from the **Home** tab, and add a Script inside the part itself:

```lua
-- Studio · Workspace/Part/Spin
local RunService = game:GetService("RunService")

local part = script.Parent
part.Anchored = true

RunService.Heartbeat:Connect(function(deltaTime)
	part.CFrame = part.CFrame * CFrame.Angles(0, math.rad(90) * deltaTime, 0)
end)
```

`script` is a global that refers to the script object itself, so `script.Parent` is the part. `Heartbeat` fires once per frame after physics, passing the seconds since the last frame. Turning by 90 degrees times `deltaTime` gives a steady quarter turn per second whatever the frame rate. `CFrame` is Roblox's position-plus-rotation type; Chapter 10 explains it.

Scripts inside parts work, but they do not scale: a hundred spinning parts means a hundred scripts. Chapter 6 shows the structure real games use instead.

### 1.5 Testing modes

The **Test** tab has several ways to run your place:

- **Play** runs a server and one client together, with you as the player.
- **Run** runs only the server simulation, with no player. Useful for physics or AI.
- **Start** with a player count opens a server window and several client windows. Use it often: bugs that only appear with two players, such as one player's shop state leaking into another's, are common.

While a test runs, the Explorer shows the server's view or the client's view; the **Current: Client / Server** button switches between them. When something exists on the server but not the client (or the reverse), this button is how you see it. Many beginner bugs are in fact replication misunderstandings found this way.

Studio's debugger lets you set breakpoints by clicking in the editor's margin, step through code and watch variables. Learn it early; it beats sprinkling `print` calls.

### 1.6 Free models and safety

The Toolbox makes it tempting to drop in a finished sword or vehicle. Some free models contain hidden scripts that give their author admin powers in your game, insert their own purchase prompts, or call `require` on a remote module ID that can be changed later. Before you use a model:

- Search inside it for every `Script`, `LocalScript` and `ModuleScript` and read them.
- Be suspicious of `require(` followed by a number, of `getfenv`, and of long strings of gibberish.
- Prefer models from Roblox itself or creators you know.

Studio warns about scripts in inserted models; read the warning rather than clicking through it.

### 1.7 Creator Hub and the shape of a project

Studio is where you build; the **Creator Hub** at create.roblox.com is where you manage. There you set an experience's name, icon and thumbnails, create game passes and developer products, read analytics, manage collaborators and answer the Maturity & Compliance questionnaire. You will visit it in Chapters 17 and 21.

Your place file is saved to Roblox's cloud when you publish (**File ⟩ Publish to Roblox**) and can also be saved locally as an `.rbxl` file. Teams usually work in Team Create, where several people edit one cloud place at once, or keep scripts in Git as files and sync them into Studio with a tool such as Rojo (Chapter 19).

### 1.8 Setting up Shard Rush

Create a new Baseplate experience called *Shard Rush*. Build a simple arena: a large anchored floor part, four walls and a `SpawnLocation` in the middle. Make the walls transparent if you like; they only stop players running off.

Then create this skeleton of folders and scripts. You will fill them in over the coming chapters:

```text
ReplicatedStorage
  Shared            (Folder)   modules both sides use
  Remotes           (Folder)   RemoteEvents and RemoteFunctions
  Client            (Script, RunContext = Client)  client entry point
  Controllers       (Folder)   client modules
ServerScriptService
  Server            (Script)   server entry point
  Services          (Folder)   server modules
ServerStorage
  ShardTemplates    (Folder)   shard models the server clones
Workspace
  Arena             (Model)    floor, walls, spawn
  Shards            (Folder)   live shards go here
```

Studio does not let you set a script's `RunContext` before you insert it; insert a Script into ReplicatedStorage, then set **RunContext** to **Client** in its Properties. Chapter 6 explains why one client Script in ReplicatedStorage beats many LocalScripts scattered through Starter folders.

### 1.9 Studio settings worth changing on day one

A few minutes in **File ⟩ Studio Settings** (or the gear icon) saves hours later:

- **Script Editor ⟩ Format on paste and Format on type** keep indentation consistent.
- **Script Editor ⟩ Show whitespace** reveals mixed tabs and spaces, which confuse diffs.
- **Studio ⟩ Auto-save** protects local files; published places also keep a version history you can restore in the Creator Hub.
- **Beta Features** (File menu) lists features Roblox is testing. Try them in a throwaway place first; do not build a game on a beta that may change.
- **Script Analysis** (View menu) lists every type error and warning in the place at once, not just in the open script. Keep it empty: a warning you ignore today hides the one that matters tomorrow.

### 1.10 A first debugging habit

When something does not work, check three things before anything else:

1. **Is there an error in the Output?** Scroll up: the first error is usually the real one.
2. **Did the script run at all?** Put a `print` on its first line. A script in the wrong container (Chapter 6) silently never starts.
3. **Which side am I looking at?** Use the **Current: Client / Server** toggle. Something visible on the client but missing on the server (or the reverse) is a replication question, not a bug in the object.

Chapter 7 covers the debugger, error messages and logging properly.

### 1.11 Common mistakes

- **Editing a live game's place file during a test.** Changes made while a test is running are lost when you stop. Stop the test, then edit.
- **Using `game.Players` or `game.Workspace` instead of `GetService`.** It mostly works, until a service is not loaded yet or has been renamed.
- **Scripts inside every part.** It works for one spinning part and becomes unmanageable for a hundred. Learn tags early (Chapter 5).
- **Trusting free models.** Read every script inside before publishing.
- **Testing only alone.** Many bugs need two players; use **Start** with two or more.

### Exercises

1. Change the `Hello` script so that it also prints a goodbye message when a player leaves. (Hint: Players has a `PlayerRemoving` event.)
2. Make the spinning part bob up and down as it spins, by one stud either side of its starting height, once every two seconds.
3. Start a test with two players. In one client window, select a part in the Explorer and change its colour. Does the other client see the change? Does the server? Explain what you saw using section 1.2.
4. List three things a Roblox game cannot do that a downloadable PC game can, and for each say which part of the platform makes up for it, if any.
5. Turn on **Script Analysis** in a place that contains the two scripts from this chapter. Introduce a typo in a service name (`game:GetService("Playres")`). What does Script Analysis report, and what does the Output report when you run it?
6. Write the list of folders and scripts you would create for a simple obstacle course ("obby") with checkpoints and a timer, following the skeleton in section 1.8. Which parts are server-side and which client-side?

## Chapter 2: Luau for Lua programmers

Luau is Lua 5.1 with a gradual type system, a faster virtual machine and a set of small, sensible additions. If you know Lua, you can read Luau today; this chapter shows what is new, what is missing and the habits that differ on Roblox. Every listing in this chapter runs in plain Luau, outside Roblox, and was run while writing it.

### 2.1 Where Luau came from

Roblox used stock Lua 5.1 until 2019, then replaced it with its own implementation, Luau. Roblox open-sourced Luau in 2021 under the MIT licence, and it is now used outside Roblox too (in some other game studios' tools, in the Lune runtime, and in editors through `luau-lsp`). Luau keeps Lua 5.1's semantics so old code keeps working, borrows a few features from later Lua versions, and adds its own. Its sandbox removes everything a game script should not touch.

### 2.2 A two-minute Lua refresher

If the Lua book is fresh, skip this. Otherwise, the essentials:

```lua
-- Runs in any Luau
local name = "Ada"            -- locals are scoped to their block; always use local
local count = 3               -- one number type: 64-bit floating point
local ready = true            -- booleans; only nil and false are falsy (0 and "" are truthy)

local scores = { 10, 20, 30 } -- arrays are tables with keys 1, 2, 3...
local player = { name = "Ada", level = 4 } -- records are tables with string keys
print(#scores, player.name, player["level"])

local function greet(who: string, times: number?)
	for i = 1, times or 1 do
		print("Hello, " .. who .. " #" .. i) -- .. joins strings
	end
end
greet(name, count)

for key, value in pairs(player) do  -- pairs: every key; ipairs: 1..n in order
	print(key, value)
end

local ok, err = pcall(function()    -- pcall catches errors instead of crashing
	error("something broke")
end)
print(ok, err)
```

Methods are functions stored in tables and called with a colon, which passes the table as `self`. Metatables let tables override operators and lookups; `__index` is how classes are usually built. Closures capture local variables. Coroutines are cooperative threads; on Roblox you rarely create them yourself, because the `task` library (section 2.9) does it for you.

### 2.3 What Luau adds

**Compound assignment.** `+=`, `-=`, `*=`, `/=`, `//=`, `%=`, `^=` and `..=`. They are statements, not expressions, so `a = (b += 1)` is an error.

```lua
-- Runs in any Luau
local shards = 10
shards += 5
shards //= 2      -- floor division: 7
local log = "picked"
log ..= " up"
print(shards, log) --> 7  picked up
```

**`continue`.** Skips to the next loop iteration. It must be the last statement in its block.

```lua
-- Runs in any Luau
for i = 1, 6 do
	if i % 2 == 0 then
		continue
	end
	print(i) --> 1, 3, 5
end
```

**If-then-else expressions.** Lua's `a and b or c` idiom breaks when `b` is `false` or `nil`. Luau has a real conditional expression; `else` is required and there is no `end`:

```lua
-- Runs in any Luau
local level = 7
local rank = if level >= 10 then "gold" elseif level >= 5 then "silver" else "bronze"
local muted = false
local label = if muted then false else "on"  -- the and/or idiom would get this wrong
print(rank, label) --> silver  on
```

**String interpolation.** Backtick strings evaluate expressions inside braces and call `tostring` on the result. Use `\{` for a literal brace.

```lua
-- Runs in any Luau
local who, n = "Ada", 3
print(`{who} has {n} shard{if n == 1 then "" else "s"}`) --> Ada has 3 shards
print(`total: {n * 25}`)                                  --> total: 75
```

When passing an interpolated string straight to a function, use parentheses: `print(`hi`)` works, but `f `x`` (Lua's call-without-parentheses style) does not.

**Generalized iteration.** You can loop over a table directly. It visits `1..#t` in order first, then the other keys in an unspecified order, so it replaces both `ipairs` and `pairs` in most code. A table can define `__iter` to control iteration.

```lua
-- Runs in any Luau
local inventory = { "sword", "shield", gold = 50 }
for key, value in inventory do
	print(key, value) -- 1 sword, 2 shield, then gold 50
end
```

**Floor division `//`.** `7 // 2` is `3`, the same as `math.floor(7 / 2)`. It also works on vectors, flooring each component.

**Number literals.** Binary (`0b1010`) and underscores as separators (`1_000_000`). There is still one number type, a 64-bit double, so integers are exact only up to 2^53.

**String escapes.** `\u{1F48E}` inserts a UTF-8 character, `\x41` a byte, and `\z` skips the line break and indentation that follow it.

**Type annotations.** `local hp: number = 100`, `function f(x: string): boolean`. Chapter 3 is about types.

**Attributes.** `@native` before a function asks the engine to compile it to machine code (section 2.10); `@deprecated` marks a function for the type checker to warn about.

**`const`.** The newest Luau releases add `const` as an alternative to `local` for bindings that can never be reassigned. It is not in every Luau toolchain yet (the Luau 0.663 used to check this book rejects it), so this book uses `local` throughout and `table.freeze` (below) where immutability matters.

### 2.4 Library additions

Luau extends the standard library with functions you would otherwise write yourself:

| Function | What it does |
| --- | --- |
| `table.find(t, v)` | Index of the first `v` in array `t`, or `nil` |
| `table.clear(t)` | Removes every key but keeps the table (and its memory) |
| `table.clone(t)` | Shallow copy, keeping the metatable |
| `table.create(n, v)` | Array of `n` copies of `v`, preallocated |
| `table.freeze(t)`, `table.isfrozen(t)` | Make a table read-only (shallowly) |
| `table.move` | Copy a range between arrays (from Lua 5.3) |
| `string.split(s, sep)` | Split into an array of substrings |
| `math.clamp(x, lo, hi)`, `math.sign(x)`, `math.round(x)` | Common maths helpers |
| `math.noise(x, y, z)` | Perlin noise, handy for terrain and wobble |
| `buffer` library | Fixed-size byte buffers for compact data |
| `utf8` library | UTF-8 helpers (from Lua 5.3) |
| `bit32` library | Bitwise operations |

```lua
-- Runs in any Luau
local names = string.split("Ada,Grace,Linus", ",")
print(#names, table.find(names, "Grace")) --> 3  2

local config = table.freeze({ maxPlayers = 12 })
local ok = pcall(function()
	(config :: any).maxPlayers = 99
end)
print(ok) --> false: frozen tables refuse writes

print(math.clamp(150, 0, 100), math.round(2.5), math.sign(-4)) --> 100  3  -1
```

`table.freeze` is shallow: a frozen table's nested tables are still writable unless you freeze them too, as the `Upgrades` module in Chapter 17 does.

### 2.5 What Luau removes

The sandbox takes away anything that would let a game script escape or misbehave:

- No `io` library and only part of `os`: `os.time`, `os.clock`, `os.date` and `os.difftime` remain. No files, no shell.
- No `loadstring` by default, and no `load` with source text. On Roblox, `ServerScriptService.LoadStringEnabled` can turn `loadstring` on for servers, but leave it off: running strings as code is how many exploits start.
- No `goto` (Lua 5.2+), no integer subtype (Lua 5.3+) and no `<const>`/`<close>` attributes (Lua 5.4). Integer division works on doubles.
- `getfenv` and `setfenv` exist for compatibility, but using them switches off optimisations for the whole script. Never use them.
- `string.dump` and the `debug` library's dangerous parts are gone; `debug.traceback` and `debug.info` remain.

If you learnt Lua 5.4 first, the main adjustments are: no `goto`, no integer subtype, and `//` is always floor division on doubles.

### 2.6 Roblox's extra globals

Inside Roblox, scripts see more globals than plain Luau:

- `game`, `workspace` and `script`: the data model root, the Workspace service and the running script object.
- **Data types** written in C++ and exposed to Luau: `Vector3`, `Vector2`, `CFrame`, `Color3`, `UDim2`, `BrickColor`, `Ray`, `Random`, `TweenInfo`, `DateTime`, `NumberRange` and others. They are *userdata* with methods and operators: `Vector3.new(1, 2, 3) + Vector3.yAxis` works, and so does `v.Magnitude`.
- `Instance.new(className)` creates engine objects (Chapter 5).
- `Enum` holds every enumeration: `Enum.Material.Neon`, `Enum.KeyCode.E`.
- `typeof(x)` is Roblox-aware: it returns `"Vector3"` or `"Instance"` where `type` would say `"userdata"`. Use `typeof` on Roblox.
- `task`, the scheduling library (section 2.9).
- `tick()` and `wait()` still exist but are deprecated. Use `os.clock()` or `time()` and `task.wait()`.

### 2.7 Strings, numbers and their traps

Strings are immutable byte arrays. `#s` counts bytes, not characters, so `#"héllo"` is 6; use `utf8.len` to count characters. Build long strings with `table.concat` on an array of pieces rather than `..` in a loop, which copies the string each time.

Numbers are doubles. `0.1 + 0.2 ~= 0.3`, so compare floats with a tolerance. Integers up to 2^53 (about 9 × 10^15) are exact, which is plenty for currencies, but a counter that adds `0.1` repeatedly will drift; store whole units (cents, not dollars).

Division by zero gives `inf` or `nan`, not an error. `nan ~= nan` is true, which makes `x == x` a NaN test. A client can send you `nan` through a remote; Chapter 9 shows why that matters.

### 2.8 Tables, identity and copying

Tables are passed by reference. `local b = a` does not copy; both names point to one table. `table.clone` makes a shallow copy. A deep copy needs a small recursive function:

```lua
-- Runs in any Luau
local function deepCopy<T>(original: T): T
	if type(original) ~= "table" then
		return original
	end
	local copy = {}
	for key, value in original :: any do
		copy[deepCopy(key)] = deepCopy(value)
	end
	return copy :: any
end

local a = { stats = { hp = 10 } }
local b = deepCopy(a)
b.stats.hp = 99
print(a.stats.hp, b.stats.hp) --> 10  99
```

Two Roblox-specific rules about tables are worth learning now. First, when a table crosses the network through a remote (Chapter 8), it is copied, its metatable is dropped, and mixed array-and-dictionary tables lose data. Second, data stores (Chapter 15) save tables as JSON, so only strings, numbers, booleans and tables of them survive; a `Vector3` or an `Instance` inside a saved table is lost or refused.

### 2.9 The task library and yielding

Roblox runs all scripts on one main thread, switching between them when one *yields*, that is, pauses to wait for something. Functions whose names end in `Async`, such as `DataStore:GetAsync`, yield until they finish. So does `task.wait`.

The `task` library schedules work:

| Function | Effect |
| --- | --- |
| `task.wait(seconds?)` | Yields for at least that long (default: one frame); returns the time actually waited |
| `task.spawn(f, ...)` | Runs `f` now, in a new thread; the caller continues when `f` first yields |
| `task.defer(f, ...)` | Runs `f` a little later, at the next resumption point |
| `task.delay(seconds, f, ...)` | Runs `f` after a delay |
| `task.cancel(thread)` | Stops a thread made by the functions above |
| `task.desynchronize()`, `task.synchronize()` | Move between parallel and serial execution (Chapter 18) |

```lua
-- Studio · ServerScriptService/CountdownExample
local function countdown(from: number)
	for n = from, 1, -1 do
		print(n)
		task.wait(1)
	end
	print("Go!")
end

task.spawn(countdown, 3) -- runs alongside the code below
print("This prints straight away, after 3")
```

Two habits follow. Never write a loop that runs forever without yielding: it freezes the whole server, and Roblox stops scripts that run too long without a yield. And remember that any function which yields lets other code run in between, so the world may have changed by the time it returns. A player may have left during your `GetAsync` call; check before you use them.

### 2.10 Performance habits that carry over

Luau is fast, but some habits help:

- **Keep locals local.** Accessing a local is faster than a global or a table field. Cache services and frequently used functions in locals at the top of a script.
- **Avoid creating tables in hot loops.** Every table is garbage to collect later. Reuse tables, or use `table.clear`.
- **Use `--!native` or `@native` for heavy maths.** A comment `--!native` on a script's first line asks Roblox to compile the whole script to machine code; `@native` does it for one function. It helps number-crunching code (procedural generation, custom physics), not code that mostly calls engine APIs. Measure before and after (Chapter 18).
- **Prefer engine functions.** `workspace:GetPartBoundsInRadius` written in C++ beats a Luau loop over every part.

### 2.11 Metatables in depth

Metatables power classes (Chapter 4), but they do more. A metatable is an ordinary table whose special keys, called *metamethods*, change how the table behaves:

| Metamethod | Runs when |
| --- | --- |
| `__index` | Reading a key the table does not have (a table to look in, or a function) |
| `__newindex` | Writing a key the table does not have |
| `__call` | Calling the table like a function |
| `__tostring` | `tostring(t)` or `print(t)` |
| `__eq`, `__lt`, `__le` | `==`, `<`, `<=` between two tables |
| `__add`, `__sub`, `__mul`, `__div`, `__idiv`, `__mod`, `__pow`, `__unm` | Arithmetic |
| `__concat`, `__len` | `..` and `#` |
| `__iter` | Generalized iteration (`for k, v in t`) |

A read-only proxy shows `__index` and `__newindex` working together:

```lua
--!strict
-- Runs in any Luau
local function readOnly<T>(target: T): T
	return setmetatable({}, {
		__index = target,
		__newindex = function(_, key)
			error(`cannot set {tostring(key)}: table is read-only`, 2)
		end,
	}) :: any
end

local settings = readOnly({ maxPlayers = 12 })
print(settings.maxPlayers) --> 12
print(pcall(function() (settings :: any).maxPlayers = 99 end)) --> false  ...read-only
```

(`table.freeze` does the same job more cheaply for plain tables; proxies are useful when you also want to log or validate access.)

Operator metamethods make small value types read naturally:

```lua
--!strict
-- Runs in any Luau
local Money = {}
Money.__index = Money

local function money(cents: number)
	return setmetatable({ cents = cents }, Money)
end

Money.__add = function(a, b) return money(a.cents + b.cents) end
Money.__eq = function(a, b) return a.cents == b.cents end
Money.__lt = function(a, b) return a.cents < b.cents end
Money.__tostring = function(m) return string.format("$%d.%02d", m.cents // 100, m.cents % 100) end

local total = money(1250) + money(399)
print(tostring(total), total == money(1649), money(5) < money(10)) --> $16.49  true  true
```

Use operator overloading sparingly: `a + b` hiding an expensive or surprising operation makes code harder to read. Roblox's own `Vector3` and `CFrame` are the model to follow: small immutable values where the operator means exactly what you expect.

### 2.12 String patterns and formatting

Luau has Lua's *patterns*, a lightweight cousin of regular expressions, used by `string.find`, `string.match`, `string.gmatch` and `string.gsub`:

| Pattern | Matches |
| --- | --- |
| `%d`, `%a`, `%s`, `%w` | A digit, letter, whitespace, alphanumeric |
| `.` | Any character |
| `+`, `*`, `-`, `?` | One or more, zero or more (greedy), zero or more (lazy), optional |
| `^`, `$` | Start and end of the string |
| `[abc]`, `[^abc]` | A set, or anything not in it |
| `( )` | A capture, returned as a result |
| `%` | Escapes a magic character (`%.` is a literal dot) |

```lua
--!strict
-- Runs in any Luau
local command = "/give Ada 250"
local verb, target, amount = string.match(command, "^/(%a+)%s+(%w+)%s+(%d+)$")
print(verb, target, tonumber(amount)) --> give  Ada  250

for word in string.gmatch("shards, gems,  coins", "[^,%s]+") do
	print(word) --> shards, gems, coins
end

local cleaned = string.gsub("  too   many   spaces  ", "%s+", " ")
print(`[{cleaned}]`) --> [ too many spaces ]
```

`string.format` builds strings with precise number formatting: `%d` (integer), `%.2f` (two decimals), `%5d` (padded), `%02d` (zero-padded), `%s` (string), `%q` (quoted). Interpolation (backticks) is clearer for most messages; `string.format` wins when you need padding or a fixed number of decimals, as in a clock (`string.format("%d:%02d", m, s)`).

Patterns work on bytes, not characters, so `.` matches one byte of a multi-byte character. For user text in other languages, use the `utf8` library (`utf8.len`, `utf8.codes`), and never cut user text with `string.sub` at arbitrary byte positions: you can split a character in half and produce invalid text.

### 2.13 Common mistakes

- **Forgetting `local`.** A variable without `local` is global to the script, survives where you did not expect, and is slower. Strict mode flags unknown globals.
- **Using `#` on dictionaries.** `#t` is only meaningful for arrays without holes. Count dictionary entries with a loop.
- **Holes in arrays.** `t[3] = nil` in the middle of an array makes `#t` unreliable and `ipairs` stop early. Use `table.remove`.
- **Comparing floats exactly.** `if speed == 16.1 then` may never be true after arithmetic. Compare with a tolerance.
- **Modifying a table while iterating it.** Assigning to *other* keys during a `for k, v in t` loop is undefined. Collect changes, then apply them.
- **`and`/`or` as a conditional.** `x and false or y` always gives `y`. Use an if-expression.

### Exercises

1. Rewrite this Lua 5.1 code in idiomatic Luau using compound assignment, an if-expression and interpolation: `local msg; if count == 1 then msg = "1 item" else msg = count .. " items" end; total = total + count`.
2. Write a function `wordCount(s: string): {[string]: number}` that uses `string.split` and generalized iteration to count how often each space-separated word appears.
3. `table.freeze` is shallow. Write `deepFreeze(t)` that freezes a table and every table nested inside it, and show that writing to a nested field then fails.
4. Explain why `local half = shardTotal / 2` might produce a value you cannot store as "whole shards", and give two ways to fix it.
5. A teammate writes `while true do checkRound() end` in a server script. What happens, and how should it be written?
6. Write a `Vector2D` value type with `__add`, `__sub`, `__mul` (by a number), `__eq` and `__tostring`, plus a `length()` method. Show `tostring(v(3, 4) * 2)` and `v(3, 4):length()`.
7. Write `parseCommand(text: string): (string?, {string})` that splits a chat command like `/kick Ada griefing` into the verb (without the slash) and an array of arguments, returning `nil` if the text does not start with `/`.
8. Find and explain the bug: `for i = 1, #list do if list[i] == "remove me" then table.remove(list, i) end end`. Fix it two different ways.

## Chapter 3: Luau's type system

Luau's types are optional, checked by Studio as you type, and erased before the code runs. They cost nothing at runtime and catch a whole class of bugs (a misspelt property, a forgotten `nil` check, a string where a number belongs) before you press Play. This chapter teaches enough of the type system to write the rest of the book in strict mode, which is what this book recommends for every module you write.

### 3.1 Gradual typing and the three modes

A comment on the first line of a script sets how hard Studio checks it:

| Mode | First line | What it checks |
| --- | --- | --- |
| No checking | `--!nocheck` | Nothing. |
| Non-strict | `--!nonstrict` | Errors your code would certainly hit at runtime, and lint-style warnings such as unknown globals. Unannotated values are treated loosely. |
| Strict | `--!strict` | Everything. Every value gets a type, inferred or written, and mismatches are errors. |

With no comment, a script uses the place's default, set by `Workspace.LuauTypeCheckMode`; Roblox's templates set it to non-strict.

Since November 2025, Luau's **new type solver** is the default for non-strict and no-check scripts. Strict scripts stay on the older solver unless you opt in by setting `Workspace.UseNewLuauTypeSolver` to `Enabled`. The new solver infers more precisely, supports read-only properties and type functions, and needs fewer casts. Roblox has said the old solver stays available through 2026. For a new project, turn the new solver on and write modules in strict mode: the examples in this book assume both.

Types never change what code does. A script with type errors still runs exactly as it would without annotations. The errors are advice, shown as red underlines in the editor and in the **Script Analysis** window.

### 3.2 Annotations and inference

You annotate with a colon. Return types follow the parameter list:

```lua
--!strict
-- Runs in any Luau
local maxHealth: number = 100
local playerName: string = "Ada"

local function heal(current: number, amount: number): number
	return math.min(current + amount, maxHealth)
end

print(heal(90, 25)) --> 100
```

In practice you annotate function parameters and returns, and let Luau infer locals. `local count = 0` is already a `number`; writing `: number` adds nothing.

The basic types are `nil`, `boolean`, `number`, `string`, `thread`, `buffer`, `vector`, and the Roblox data types such as `Vector3` and `CFrame`. `any` switches checking off for a value. `unknown` accepts anything but makes you check what it is before use, which is exactly right for data from outside (a remote argument, a data store value). `never` is the type of something that cannot exist, such as the result of a function that always errors.

### 3.3 Optional types, unions and refinement

`T?` means "a `T` or `nil`". A union `A | B` means "an `A` or a `B`". Luau refuses to let you use an optional value as if it were definitely there:

```lua
--!strict
-- Runs in any Luau
local function describe(name: string?): string
	-- return "Player " .. name   -- type error: name may be nil
	if name == nil then
		return "Unknown player"
	end
	return "Player " .. name     -- fine: Luau knows name is a string here
end

print(describe(nil), describe("Ada"))
```

That narrowing is called *refinement*. Luau refines on `if x then`, `x ~= nil`, `type(x) == "number"`, `typeof(x) == "Vector3"`, and on Roblox, `instance:IsA("BasePart")`:

```lua
--!strict
-- Studio · refinement with IsA
local function makeGlow(thing: Instance)
	if thing:IsA("BasePart") then
		thing.Material = Enum.Material.Neon -- thing is a BasePart here
	end
end
```

`unknown` values must be refined before use, which forces you to validate:

```lua
--!strict
-- Runs in any Luau
local function readAmount(raw: unknown): number
	if type(raw) == "number" and raw == raw then -- raw == raw rules out NaN
		return raw
	end
	return 0
end
print(readAmount(5), readAmount("5"), readAmount(0 / 0)) --> 5  0  0
```

### 3.4 Table types

Table types describe shapes. Arrays are `{T}`; dictionaries are `{[K]: V}`; records list their fields:

```lua
--!strict
-- Runs in any Luau
type Item = {
	id: string,
	name: string,
	price: number,
	tags: { string },          -- an array of strings
	stock: { [string]: number }, -- a dictionary from shop name to count
}

local sword: Item = {
	id = "sword",
	name = "Iron Sword",
	price = 120,
	tags = { "weapon", "melee" },
	stock = { north = 3, south = 0 },
}
print(sword.tags[1], sword.stock.north)
```

With the new solver you can mark fields `read` (readable but not writable through this type) or `write`. Read-only fields are useful for configuration you hand to other code:

```lua
--!strict
type ShardConfig = {
	read value: number,
	read color: string,
}
```

A table literal you build up field by field is *unsealed* while you build it in one scope: Luau lets you add fields until it leaves that scope, then seals it. A sealed table rejects unknown fields, which is how strict mode catches `player.levle = 5`.

### 3.5 Singleton types and tagged unions

A string or boolean literal can be a type of its own. `"Speed" | "Magnet"` accepts exactly those two strings. That makes *tagged unions* possible: a union of tables told apart by one field. The `Upgrades` module from the running project uses one for its result:

```lua
--!strict
-- Runs in any Luau
type BuyResult = { ok: true, cost: number } | { ok: false, reason: string }

local function explain(result: BuyResult): string
	if result.ok then
		return `bought for {result.cost}` -- Luau knows result has cost here
	else
		return `refused: {result.reason}`  -- and reason here
	end
end

print(explain({ ok = true, cost = 25 }))
print(explain({ ok = false, reason = "needs 40 shards" }))
```

This pattern is better than returning `nil, errorMessage`, because callers cannot forget to check, and the type of each branch is exact.

### 3.6 Function types and generics

Function types use `->`: `(number, number) -> number`. Several returns go in parentheses: `(string) -> (boolean, string?)`. A function that takes a callback says so in its signature:

```lua
--!strict
-- Runs in any Luau
local function retry(attempts: number, action: () -> boolean): boolean
	for _ = 1, attempts do
		if action() then
			return true
		end
	end
	return false
end

local tries = 0
print(retry(3, function()
	tries += 1
	return tries == 2
end), tries) --> true  2
```

*Generics* let one function work for many types while keeping the link between input and output. `<T>` declares a type parameter:

```lua
--!strict
-- Runs in any Luau
local function firstWhere<T>(list: { T }, predicate: (T) -> boolean): T?
	for _, item in list do
		if predicate(item) then
			return item
		end
	end
	return nil
end

local big = firstWhere({ 3, 8, 12 }, function(n) return n > 5 end) -- number?
local ada = firstWhere({ "Linus", "Ada" }, function(s) return s:sub(1, 1) == "A" end) -- string?
print(big, ada) --> 8  Ada
```

`T...` is a generic *type pack*: any number of values of any types. The `Signal` module (Chapter 6) uses it so that a `Signal<Player, number>` passes exactly a player and a number to its handlers.

### 3.7 Type aliases, export and typeof

`type Name = ...` makes an alias, visible in the file that declares it. `export type` makes it visible to any script that requires the module:

```lua
--!strict
-- Runs in any Luau (a ModuleScript)
export type UpgradeId = "Speed" | "Magnet"

local Upgrades = {}
function Upgrades.describe(id: UpgradeId): string
	return if id == "Speed" then "Swift Boots" else "Shard Magnet"
end
return Upgrades
```

Another script then writes:

```lua
--!strict
-- Studio · using an exported type
local Upgrades = require(game:GetService("ReplicatedStorage").Shared.Upgrades)
local choice: Upgrades.UpgradeId = "Speed"
print(Upgrades.describe(choice))
```

`typeof(expression)` in a type position gives the type of a value, which saves writing big types by hand: `type Defaults = typeof(DEFAULTS)`. In a runtime position, `typeof` is the Roblox function that returns a type name string. Context decides which you get.

Luau also has built-in *type functions* such as `keyof<T>` (a union of a table type's keys as singleton strings) and `index<T, K>`. With the new solver you can write your own with `type function`, which runs ordinary Luau code on types at check time:

```lua
--!strict
type Prices = { Speed: number, Magnet: number }
type PriceKey = keyof<Prices> -- "Speed" | "Magnet"

-- A user-defined type function: the same as keyof, written by hand.
type function stringKeys(t)
	local keys = {}
	for key in t:properties() do
		table.insert(keys, key)
	end
	return types.unionof(table.unpack(keys))
end
type AlsoPriceKey = stringKeys<Prices>
```

You will rarely need your own type functions in game code; they shine in libraries. Know that they exist.

### 3.8 Casts and escape hatches

`expression :: Type` tells the checker to treat a value as a type. Use it when you know more than Luau can, most often with the data model:

```lua
--!strict
-- Studio · casting a found child
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local remotes = ReplicatedStorage:WaitForChild("Remotes")
local collect = remotes:WaitForChild("CollectShard") :: RemoteEvent
collect:FireServer() -- a type error without the cast: WaitForChild returns Instance
```

A cast is a promise, not a check. If the object is not really a `RemoteEvent`, the code fails at runtime with no warning beforehand. Prefer refinement (`if x:IsA("RemoteEvent") then`) when the object might legitimately be something else, and casts when anything else would be a bug in your place.

Casting through `any` (`(x :: any) :: Foo`) silences every check. The new solver needs it far less often than the old one; when you reach for it, leave a comment saying why.

### 3.9 Typing classes

Luau has no `class` keyword. Classes are tables with metatables, and the type of an object is easiest to get from the constructor itself:

```lua
--!strict
-- Runs in any Luau
local Counter = {}
Counter.__index = Counter

type CounterData = { count: number, step: number }
export type Counter = setmetatable<CounterData, typeof(Counter)>

function Counter.new(step: number): Counter
	local self = { count = 0, step = step }
	return setmetatable(self, Counter)
end

function Counter.increment(self: Counter): number
	self.count += self.step
	return self.count
end

local c = Counter.new(5)
c:increment()
print(c:increment()) --> 10
```

`setmetatable<A, B>` is a built-in type function in the new solver that describes "table `A` with metatable `B`". Under the old solver, write `type Counter = typeof(setmetatable({} :: CounterData, Counter))` instead. Both describe the same thing: an object whose fields come from `CounterData` and whose methods come from `Counter`.

An alternative that avoids metatables altogether is to return a table of closures, which is what this book's `RateLimiter` and `Signal` modules do. Closures make private state truly private and the types simple; metatables use less memory when you create thousands of objects. Either is fine.

### 3.10 Roblox types

Every Roblox class is a type: `Part`, `Model`, `Player`, `Humanoid`, `RemoteEvent`. Class inheritance carries over, so a `Part` is a `BasePart` is a `PVInstance` is an `Instance`. Properties are typed (`part.Size: Vector3`), events are `RBXScriptSignal`, and methods have full signatures, so autocomplete knows what `player.Character` is (`Model?`, because a player may have no character yet).

The usual friction points, and their fixes:

- `FindFirstChild` returns `Instance?`. Check for `nil` and refine with `IsA`, or cast if absence is impossible.
- `WaitForChild` returns `Instance`. Cast to the class you expect.
- `player.Character` is optional. Read it once into a local and check it.
- Children you made in Studio are not known to the type checker by name (`workspace.Arena.Floor` is typed loosely). The cast-on-lookup pattern from section 3.8, done once at the top of a script, keeps the rest of the script precise.

### 3.11 Checking types outside Studio

Studio's checker covers scripts inside a place. Projects kept as files (Chapter 19) use `luau-lsp`, an editor extension that brings the same checking, with Roblox's API definitions, to Visual Studio Code. The standalone `luau-analyze` program from the Luau release checks plain `.luau` files from the command line and suits continuous integration for pure modules.

### 3.12 Reading type errors

Type errors can look intimidating. Most say one of a few things:

| Error text (shortened) | Meaning | Usual fix |
| --- | --- | --- |
| `Type 'nil' could not be converted into 'number'` | A value that may be `nil` is used where a definite value is required | Check for `nil` first, or give a default with `or` |
| `Key 'levle' not found in table 'Profile'` | A misspelt or missing field on a sealed table | Fix the spelling, or add the field to the type |
| `Type 'string' could not be converted into 'number'` | Wrong kind of value | Convert (`tonumber`), or fix the source |
| `Cannot call a value of type 'Instance?'` / `Unknown global` | You used something that may not exist, or a name that is not defined | Refine or cast; check the spelling and the `local` |
| `Not all codepaths in this function return 'number'` | Some branch falls off the end without returning | Add the missing `return` |
| `TypeError: Type pack '...' could not be converted` | Wrong number of arguments or return values | Count them against the signature |

When an error points at a line far from the real mistake, the cause is often an *inferred* type: Luau inferred a narrower type from an earlier assignment than you intended. Add an annotation where the variable is declared, and the error moves to the line that is really wrong.

### 3.13 Typing the data model

Instances you build in Studio are not known to the checker by name, so `workspace.Arena.Floor` is typed loosely. Three techniques keep scripts precise:

**Look up once, cast once.** Gather the instances a script needs at the top, each with a cast, and use typed locals after that:

```lua
--!strict
-- Studio · typed references at the top of a script
local arena = workspace:WaitForChild("Arena") :: Model
local floor = arena:WaitForChild("Floor") :: BasePart
local shopPrompt = arena:WaitForChild("ShopStand"):WaitForChild("ShopPrompt") :: ProximityPrompt
```

**A checked lookup helper.** When the wrong class would be a real possibility, check instead of casting. With a generic and the class name, the helper both checks at runtime and returns a typed value:

```lua
--!strict
-- Studio · ReplicatedStorage/Shared/Find
local Find = {}

-- Waits for a child and checks its class; errors with a clear message if it is wrong.
function Find.child<T>(parent: Instance, name: string, className: string): T
	local child = parent:WaitForChild(name, 10)
	if child == nil then
		error(`{parent:GetFullName()}.{name} did not appear`, 2)
	end
	if not child:IsA(className) then
		error(`{child:GetFullName()} is a {child.ClassName}, expected {className}`, 2)
	end
	return child :: any
end

return Find
```

Used as `local floor: BasePart = Find.child(arena, "Floor", "BasePart")`, a renamed or replaced part fails loudly at startup with a message naming the problem, instead of failing obscurely later.

**Types for attribute bags.** Attributes return `any`. Read them through small typed accessors (`local function shardValue(shard: Model): number`) that validate once, as Shard Rush does for `Value`.

### 3.14 How much to type

Strict typing everywhere is the goal for modules, but be pragmatic:

- **Type the boundaries first**: module APIs (exported functions and types), remote handlers (as `unknown`), data loaded from stores. That is where wrong values enter.
- **Let inference do the inside.** Locals inside functions rarely need annotations.
- **Use `any` deliberately and visibly**, with a comment, when the type system cannot express something (some metatable tricks, highly dynamic data). An honest `any` beats a misleading type.
- **Do not fight the checker with casts.** If you need many casts in one function, the design is usually fighting the types: restructure the data instead.

### Exercises

1. Add types to this function and make it pass strict mode: `local function average(list) local total = 0 for _, n in list do total += n end return total / #list end`. What should it return for an empty list, and how will you express that in its type?
2. Define a tagged union `RoundState` with three states: `{ phase: "waiting", playersNeeded: number }`, `{ phase: "playing", endsAt: number }` and `{ phase: "ended", winner: string? }`. Write `describe(state: RoundState): string` that handles each.
3. Write a generic function `map<A, B>(list: {A}, f: (A) -> B): {B}` and use it to turn `{1, 2, 3}` into `{"1", "2", "3"}`.
4. Explain the difference between `x :: Part` and `if x:IsA("Part") then`. Give one situation where each is the right choice.
5. A teammate declares `local data: any = DataStore:GetAsync(key)`. Explain what checking they have lost, and rewrite the declaration with a better type.
6. This function has a type error under strict mode. Find it, explain it, and fix it: `local function shardValue(shard: Model): number local v = shard:GetAttribute("Value") return v end`.
7. Write a `Result<T>` tagged union type (`{ ok: true, value: T } | { ok: false, error: string }`) and a generic function `tryParseNumber(s: string): Result<number>`. Show a caller that handles both cases without casts.

## Chapter 4: Object-oriented patterns in Luau

Luau has no `class` keyword, yet most Roblox games are full of objects: weapons, enemies, pets, shops, rounds. This chapter shows the three ways Roblox programmers build objects (metatable classes, closure objects and plain data with functions), how to do inheritance and why composition usually beats it, and the *component* pattern that ties objects to tagged instances in the world. Shard Rush gains two tested objects: a `Cooldown` class and a `StateMachine` for its round loop.

### 4.1 Why objects at all

An object bundles some state with the functions that work on it. In a game that is natural: an enemy has health and a target, and functions to take damage and choose a new target. Objects help when:

- **There are many of the same thing.** Thirty shards, twelve players' sessions, ten turrets.
- **State and behaviour belong together.** A cooldown's "ready at" time is meaningless without the function that checks it.
- **The thing has a life cycle.** It is created, lives, and must be cleaned up.

When none of these apply (a list of upgrade definitions, a function that formats numbers), plain modules of functions are simpler, and this book uses them. Do not make everything a class.

### 4.2 Metatable classes

The classic Luau class is a table of methods used as the metatable of each object. When code reads a field the object does not have, `__index` sends the lookup to the class table, where the methods live:

```lua
--!strict
-- Runs in any Luau
local Turret = {}
Turret.__index = Turret

type TurretData = {
	name: string,
	ammo: number,
	range: number,
}
export type Turret = setmetatable<TurretData, typeof(Turret)>

function Turret.new(name: string, range: number): Turret
	local self = { name = name, ammo = 10, range = range }
	return setmetatable(self, Turret)
end

function Turret.fire(self: Turret): boolean
	if self.ammo <= 0 then
		return false
	end
	self.ammo -= 1
	return true
end

function Turret.reload(self: Turret)
	self.ammo = 10
end

local north = Turret.new("North", 40)
north:fire()
north:fire()
print(north.name, north.ammo) --> North  8
```

Three details to get right:

- **`Turret.__index = Turret`.** Without it, method lookups on objects fail with "attempt to call a nil value".
- **The colon.** `north:fire()` is `north.fire(north)`. Defining methods with `function Turret.fire(self: Turret)` (dot plus an explicit typed `self`) works better with the type checker than `function Turret:fire()`, whose implicit `self` the old solver types loosely.
- **The type.** Under the new solver, `setmetatable<TurretData, typeof(Turret)>` describes "a `TurretData` table whose metatable is `Turret`". With the old solver, use `typeof(setmetatable({} :: TurretData, Turret))`; the `Cooldown` module below does that, because it works with both solvers.

Methods are shared: a thousand turrets have one copy of `fire`, which is why metatable classes are the memory-efficient choice when you create many objects.

### 4.3 Closure objects

The alternative builds each object from local variables and functions that capture them. This book's `RateLimiter` and `Signal` (Chapters 9 and 6) are closure objects:

```lua
--!strict
-- Runs in any Luau
export type Counter = {
	increment: (self: Counter) -> number,
	value: (self: Counter) -> number,
}

local function newCounter(step: number): Counter
	local count = 0 -- private: nothing outside can reach it
	local counter = {}
	function counter.increment(_self: Counter): number
		count += step
		return count
	end
	function counter.value(_self: Counter): number
		return count
	end
	return counter :: Counter
end

local c = newCounter(5)
c:increment()
print(c:value()) --> 5
```

| | Metatable class | Closure object |
| --- | --- | --- |
| Memory per object | Small: data only | Larger: a closure per method per object |
| Private state | By convention (a leading `_` on field names) | Truly private |
| Types | Need `setmetatable` type or `typeof` trick | Plain table type |
| Speed of method calls | Fast (Luau caches `__index` lookups) | Fast |
| Good for | Hundreds or thousands of objects | A few long-lived objects, services |

Either is idiomatic. Pick one style per project for similar kinds of thing, so readers know what to expect.

### 4.4 Inheritance

Metatables can chain: a subclass's methods table has the base class as its own `__index`, so lookups fall through from object to subclass to base:

```lua
--!strict
-- Runs in any Luau
local Enemy = {}
Enemy.__index = Enemy

function Enemy.new(name: string, health: number)
	return setmetatable({ name = name, health = health }, Enemy)
end

function Enemy.describe(self): string
	return `{self.name} ({self.health} hp)`
end

function Enemy.takeDamage(self, amount: number)
	self.health = math.max(0, self.health - amount)
end

local Boss = setmetatable({}, { __index = Enemy })
Boss.__index = Boss

function Boss.new(name: string, health: number, armour: number)
	local self = Enemy.new(name, health)
	self.armour = armour
	return setmetatable(self, Boss)
end

function Boss.takeDamage(self, amount: number) -- override
	Enemy.takeDamage(self, math.max(0, amount - self.armour)) -- call the base version
end

local boss = Boss.new("Crystal Golem", 500, 20)
boss:takeDamage(50)
print(boss:describe()) --> Crystal Golem (470 hp)
```

This listing leaves types off, because typed inheritance in Luau is awkward: each level needs its own data type, and the checker cannot easily express "a `Boss` is also an `Enemy`". That awkwardness is a hint. Deep hierarchies (`Entity` → `Character` → `Enemy` → `FlyingEnemy` → `Dragon`) become rigid: a flying friendly NPC does not fit anywhere. Keep inheritance to one level, if you use it at all.

### 4.5 Composition

*Composition* builds objects from smaller parts instead of a family tree. An enemy *has* a health component, a movement component and an attack component; a turret has health and an attack but no movement. Each part is small, testable and reusable:

```lua
--!strict
-- Runs in any Luau
type Health = { current: number, max: number }
type Attack = { damage: number, cooldown: number }

type Thing = { name: string, health: Health?, attack: Attack? }

local function damage(target: Thing, amount: number)
	local health = target.health
	if health then
		health.current = math.max(0, health.current - amount)
	end
end

local wall: Thing = { name = "Wall", health = { current = 300, max = 300 } }
local turret: Thing = { name = "Turret", health = { current = 100, max = 100 }, attack = { damage = 12, cooldown = 1 } }

damage(wall, 50)
damage(turret, 50)
print(wall.health and wall.health.current, turret.attack and turret.attack.damage) --> 250  12
```

Functions that work on "anything with health" handle walls, turrets and players alike. Large games push this all the way to an *entity component system*, where entities are just ids, components are plain data stored in tables by type, and *systems* are functions that run each frame over every entity with a given set of components. Community libraries such as `jecs` and `matter` do this for Roblox. For a game the size of Shard Rush, ordinary composition is plenty.

### 4.6 Components bound to tagged instances

Roblox adds a twist: many objects correspond to instances in the world. A turret object belongs to a turret model. The *component* pattern links them through `CollectionService` tags: when an instance with tag `Turret` appears, create a `Turret` object for it; when it disappears, clean the object up.

A small generic binder does the bookkeeping once:

```lua
--!strict
-- Studio · ReplicatedStorage/Shared/TagBinder
local CollectionService = game:GetService("CollectionService")

export type Lifecycle = { destroy: (self: any) -> () }

-- Calls `create(instance)` for every instance with `tag`, now and later,
-- and `object:destroy()` when the instance loses the tag or leaves the game.
local function bind<T>(tag: string, create: (Instance) -> (T & Lifecycle)?): () -> ()
	local objects: { [Instance]: T & Lifecycle } = {}

	local function added(instance: Instance)
		if objects[instance] then
			return
		end
		local ok, object = pcall(create, instance)
		if ok and object then
			objects[instance] = object
		elseif not ok then
			warn(`{tag} component failed on {instance:GetFullName()}: {object}`)
		end
	end

	local function removed(instance: Instance)
		local object = objects[instance]
		if object then
			objects[instance] = nil
			object:destroy()
		end
	end

	local addedConn = CollectionService:GetInstanceAddedSignal(tag):Connect(added)
	local removedConn = CollectionService:GetInstanceRemovedSignal(tag):Connect(removed)
	for _, instance in CollectionService:GetTagged(tag) do
		task.spawn(added, instance)
	end

	-- Returned function unbinds everything.
	return function()
		addedConn:Disconnect()
		removedConn:Disconnect()
		for instance in objects do
			removed(instance)
		end
	end
end

return { bind = bind }
```

A component is then a class with a constructor that receives its instance and a `destroy` method:

```lua
--!strict
-- Studio · ServerScriptService/Services/JumpPadComponent
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TagBinder = require(ReplicatedStorage.Shared.TagBinder)

local JumpPad = {}
JumpPad.__index = JumpPad

function JumpPad.new(instance: Instance)
	if not instance:IsA("BasePart") then
		return nil
	end
	local self = setmetatable({ part = instance, uses = 0 }, JumpPad)
	self.connection = instance.Touched:Connect(function()
		self.uses += 1
	end)
	return self
end

function JumpPad.destroy(self)
	self.connection:Disconnect()
end

local JumpPadComponent = {}
function JumpPadComponent.start()
	TagBinder.bind("JumpPad", JumpPad.new)
end
return JumpPadComponent
```

Designers tag parts in Studio; programmers write one class. The pattern survives streaming (Chapter 18) because tag signals fire as instances stream in and out, so components on the client come and go with the parts they control.

### 4.7 Shard Rush: a Cooldown class

Several features need "this player may do X again in N seconds": the dash, the drinking fountain, title changes. The `Cooldown` class captures it once. It is a metatable class, typed so that it works under both type solvers, and tested in Chapter 19's suite:

```lua
--!strict
-- Cooldown: a small class (metatable style) that tracks when each key may act again.
-- The clock is injected so tests control time; on Roblox pass os.clock.

local Cooldown = {}
Cooldown.__index = Cooldown

type CooldownData = {
	duration: number,
	clock: () -> number,
	readyAt: { [any]: number },
}

export type Cooldown = typeof(setmetatable({} :: CooldownData, Cooldown))

function Cooldown.new(duration: number, clock: () -> number): Cooldown
	assert(duration >= 0, "duration must not be negative")
	local self: CooldownData = { duration = duration, clock = clock, readyAt = {} }
	return setmetatable(self, Cooldown)
end

-- True if `key` may act now. Does not start the cooldown.
function Cooldown.isReady(self: Cooldown, key: any): boolean
	return self.clock() >= (self.readyAt[key] or -math.huge)
end

-- Seconds until `key` may act again (0 if ready).
function Cooldown.remaining(self: Cooldown, key: any): number
	return math.max(0, (self.readyAt[key] or -math.huge) - self.clock())
end

-- If ready, start the cooldown and return true; otherwise return false.
function Cooldown.try(self: Cooldown, key: any): boolean
	if not self:isReady(key) then
		return false
	end
	self.readyAt[key] = self.clock() + self.duration
	return true
end

function Cooldown.forget(self: Cooldown, key: any)
	self.readyAt[key] = nil
end

return Cooldown
```

The dash service from Chapter 11 becomes:

```lua
--!strict
-- Studio · DashService with Cooldown
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Cooldown = require(ReplicatedStorage.Shared.Cooldown)

local dashCooldown = Cooldown.new(2, os.clock)

local function onDashRequest(player: Player): boolean
	return dashCooldown:try(player)
end
```

`try` checks and starts the cooldown in one step, with no yield in between, so two requests arriving together cannot both pass. Call `dashCooldown:forget(player)` in `PlayerRemoving`.

### 4.8 Shard Rush: a round state machine

Chapter 21's round loop moves through phases: waiting for players, intermission, playing, ended. Written as a loop with flags, it is easy to end up in an impossible state (two rounds at once after an error, "ended" without "playing"). A *finite state machine* lists the states and the allowed moves between them, and refuses anything else:

```lua
--!strict
-- StateMachine: a finite state machine with explicit allowed transitions.
-- Shard Rush's round loop uses one, so an illegal jump (say, ended -> playing)
-- is an error caught in testing instead of a confusing bug in a live server.

export type StateMachine = {
	current: (self: StateMachine) -> string,
	can: (self: StateMachine, to: string) -> boolean,
	go: (self: StateMachine, to: string) -> (),
	onEnter: (self: StateMachine, state: string, handler: (from: string) -> ()) -> (),
}

local StateMachine = {}

-- `transitions` maps each state to the list of states it may move to.
function StateMachine.new(initial: string, transitions: { [string]: { string } }): StateMachine
	assert(transitions[initial] ~= nil, `unknown initial state {initial}`)
	local state = initial
	local enterHandlers: { [string]: { (string) -> () } } = {}
	local machine = {}

	function machine.current(_self: StateMachine): string
		return state
	end

	function machine.can(_self: StateMachine, to: string): boolean
		local allowed = transitions[state]
		return allowed ~= nil and table.find(allowed, to) ~= nil
	end

	function machine.go(self: StateMachine, to: string)
		if not self:can(to) then
			error(`illegal transition {state} -> {to}`, 2)
		end
		local from = state
		state = to
		for _, handler in enterHandlers[to] or {} do
			handler(from)
		end
	end

	function machine.onEnter(_self: StateMachine, target: string, handler: (string) -> ())
		assert(transitions[target] ~= nil, `unknown state {target}`)
		local list = enterHandlers[target] or {}
		enterHandlers[target] = list
		table.insert(list, handler)
	end

	return machine :: StateMachine
end

return StateMachine
```

The round's states and transitions:

```lua
--!strict
-- Runs in any Luau
local StateMachine = require("StateMachine")

local round = StateMachine.new("waiting", {
	waiting = { "intermission" },
	intermission = { "playing", "waiting" }, -- back to waiting if players leave
	playing = { "ended" },
	ended = { "intermission", "waiting" },
})

round:onEnter("playing", function(from)
	print(`round started (was {from})`)
end)

round:go("intermission")
round:go("playing")
print(round:current()) --> playing
print(round:can("waiting")) --> false: a running round must end first
```

The machine is pure, so its rules are tested without a server: an illegal jump is an error in the test suite, not a mystery in a live game. Chapter 21 drives it from `RoundService`.

### 4.9 Common mistakes

- **Forgetting `__index`.** Objects created with `setmetatable(self, Class)` where `Class.__index` is unset cannot find their methods.
- **Calling a method with a dot.** `turret.fire()` passes no `self`; the method then errors on `self.ammo`. Use the colon.
- **Sharing a table between objects by accident.** Defaults defined as `Class.inventory = {}` are shared by every object that never sets its own. Create per-object tables in the constructor.
- **Forgetting cleanup.** An object that connects to events must disconnect them in a `destroy` method, and someone must call it. Components make that automatic.
- **Inheritance for code reuse.** If you inherit just to borrow a few functions, use a module of functions or composition instead.

### Exercises

1. Write a metatable class `Wallet` with `new(balance)`, `deposit(amount)`, `spend(amount): boolean` (refusing to go below zero) and `balance()`. Type it so that strict mode accepts it.
2. Rewrite `Wallet` as a closure object, and explain one thing each version can do that the other cannot.
3. Using composition, model a "Shield" component that absorbs damage before health does. Write `damage(target, amount)` so that it works for things with a shield, health, both or neither.
4. Write a `Spinner` component bound to the tag `Spinner` with `TagBinder`, which rotates its part with one shared `Heartbeat` connection for all spinners. Make sure `destroy` removes the spinner from the shared set.
5. Extend the round state machine with a `paused` state reachable only from `playing`, which can only return to `playing` or go to `ended`. Write two tests: one legal path and one illegal move.

## Chapter 5: The data model, instances and services

Everything in a Roblox game is an *instance*: an object of some engine class, living in one big tree called the data model. Parts, scripts, players, sounds, lights and user interface are all instances. Learning to find, create, change and listen to instances is most of day-to-day Roblox programming.

### 5.1 The tree

The root is `game`, an instance of class `DataModel`. Its children are *services*: singleton instances that each own a part of the engine. Below them are the instances you make. The Explorer window shows this tree.

Every instance has a few properties in common:

- `Name`: a string you choose. Names need not be unique; `Part` is a common name.
- `ClassName`: the engine class, such as `"Part"`. Read-only.
- `Parent`: the instance above it in the tree, or `nil` if it is not in the tree. Setting `Parent` moves the instance.

An instance outside the tree (with `Parent = nil`) exists in memory but does nothing visible: a part is not drawn or simulated, a script does not run. Putting an instance under `workspace` makes it part of the 3D world.

### 5.2 The services you will use

| Service | What it owns |
| --- | --- |
| `Workspace` | The 3D world: parts, models, terrain, the camera. Also available as the `workspace` global. |
| `Players` | One `Player` instance per connected player, and events for joining and leaving. |
| `ReplicatedStorage` | Objects both server and clients can see but which are not in the world: shared modules, remotes, templates. |
| `ServerStorage` | Server-only objects. Clients never receive them. Templates and secrets go here. |
| `ServerScriptService` | Server scripts. Clients never receive them. |
| `StarterPlayer` | Templates copied into each player: `StarterPlayerScripts`, `StarterCharacterScripts`. |
| `StarterGui` | User interface copied into each player's `PlayerGui` when they spawn. |
| `Lighting` | Time of day, sky, atmosphere and post-processing effects. |
| `SoundService` | Global audio settings and sound groups. |
| `RunService` | Frame events (`Heartbeat`, `PreSimulation`, `PreRender`) and whether code is on the server or client. |
| `TweenService` | Smooth animation of properties (Chapter 14). |
| `UserInputService` | Raw keyboard, mouse, touch and gamepad input (Chapter 11). |
| `CollectionService` | Tags on instances (section 5.7). |
| `DataStoreService`, `MemoryStoreService` | Saved and shared data (Chapter 15). |
| `MarketplaceService` | Purchases (Chapter 17). |
| `TextService`, `TextChatService` | Text filtering and chat. |

Get each with `game:GetService("Name")` once, at the top of a script, and keep it in a local named after the service.

### 5.3 Finding instances

You can reach a child by dot notation, `workspace.Arena.Floor`, but it errors if the child does not exist and breaks silently if a property has the same name as a child. Prefer the methods:

| Method | Returns | Use when |
| --- | --- | --- |
| `FindFirstChild(name)` | `Instance?` | The child may be absent and you will handle that. |
| `WaitForChild(name, timeout?)` | `Instance` | The child will exist soon, typically on the client while replication arrives. |
| `FindFirstChildOfClass(className)` | `Instance?` | You want the first `Humanoid`, whatever its name. |
| `FindFirstChildWhichIsA(className)` | `Instance?` | As above, but subclasses count (`BasePart` matches `Part`, `MeshPart`...). |
| `FindFirstAncestorOfClass(className)` | `Instance?` | You have a part and want the `Model` that contains it. |
| `GetChildren()` | `{Instance}` | Every direct child. |
| `GetDescendants()` | `{Instance}` | Every instance below, at any depth. |

On the server, objects you placed in Studio exist before any script runs, so `FindFirstChild` is enough. On the client, the world streams in over the network, so client code should `WaitForChild` anything it needs at startup. `WaitForChild` without a timeout waits forever and prints a warning after five seconds, which is how you notice a typo in a name.

### 5.4 Creating, cloning and destroying

`Instance.new(className)` creates an instance. Set its properties first and its `Parent` last, so the engine does not process every intermediate change:

```lua
-- Studio · ServerScriptService/MakeShard (example)
local function makeShard(position: Vector3): Part
	local shard = Instance.new("Part")
	shard.Name = "Shard"
	shard.Shape = Enum.PartType.Ball
	shard.Size = Vector3.new(1.5, 1.5, 1.5)
	shard.Material = Enum.Material.Neon
	shard.Color = Color3.fromRGB(90, 200, 255)
	shard.Anchored = true
	shard.CanCollide = false
	shard.Position = position
	shard.Parent = workspace -- last
	return shard
end

makeShard(Vector3.new(0, 3, 0))
```

Building complicated objects in code is tedious. The usual approach is to build a *template* in Studio, keep it in `ServerStorage` (server-only) or `ReplicatedStorage` (if clients need it too), and `Clone()` it:

```lua
-- Studio · cloning a template
local ServerStorage = game:GetService("ServerStorage")
local template = ServerStorage.ShardTemplates:WaitForChild("Common") :: Model

local copy = template:Clone()
copy:PivotTo(CFrame.new(10, 3, 0)) -- moves a whole model by its pivot
copy.Parent = workspace.Shards
```

`Destroy()` removes an instance for good: it sets `Parent` to `nil`, locks it so it cannot be reparented, disconnects every connection on it and its descendants, and destroys all its descendants too. Always destroy instances you are finished with rather than just setting `Parent = nil`, or their connections keep memory alive. To destroy something later, use `task.delay(seconds, instance.Destroy, instance)`, or the older `Debris` service.

### 5.5 Properties and events

Properties are read and written like table fields. Every property has a type, shown in the Properties window and in autocomplete. Setting a property to the wrong type errors at runtime (and the type checker warns first).

Instances expose events. Some you will meet often:

| Event | Fires when |
| --- | --- |
| `instance.ChildAdded` / `ChildRemoved` | A child is added or removed. |
| `instance.DescendantAdded` | Anything is added at any depth below. |
| `instance.AncestryChanged` | The instance moves in the tree. |
| `instance.Destroying` | `Destroy()` is called on it. |
| `instance:GetPropertyChangedSignal("Name")` | That property changes. |
| `instance.Changed` | Any property changes (noisy; avoid). |
| `part.Touched` / `TouchEnded` | A physics contact starts or ends (Chapter 10). |

`Connect` returns an `RBXScriptConnection`. Call `:Disconnect()` on it when you no longer need it. `:Once(handler)` connects for one firing only. `:Wait()` yields until the next firing and returns its arguments.

```lua
-- Studio · listening to a property
local Lighting = game:GetService("Lighting")

local connection = Lighting:GetPropertyChangedSignal("ClockTime"):Connect(function()
	print(`It is now {Lighting.ClockTime} o'clock`)
end)

task.delay(30, function()
	connection:Disconnect() -- stop listening after 30 seconds
end)
```

Event handlers may run *deferred*: in places with `Workspace.SignalBehavior` set to `Deferred` (the template default and the recommended setting), handlers do not run the instant the event fires but at the next resumption point in the same frame. Do not write code that fires an event and then immediately reads a variable the handler sets. The deferred behaviour is faster and avoids subtle re-entrancy bugs; just do not rely on handlers being instant.

### 5.6 Attributes

*Attributes* are custom properties you attach to any instance: numbers, strings, booleans, `Vector3`s, `Color3`s and a few other data types. They show in the Properties window, can be edited in Studio, replicate from server to client like real properties, and fire change events.

```lua
-- Studio · attributes on a shard
local shard = workspace.Shards:FindFirstChild("Shard")
if shard then
	shard:SetAttribute("Value", 5)
	shard:SetAttribute("Rarity", "rare")

	print(shard:GetAttribute("Value")) --> 5
	shard:GetAttributeChangedSignal("Value"):Connect(function()
		print("value is now", shard:GetAttribute("Value"))
	end)
end
```

Attributes are the right home for small, per-instance configuration that designers tune in Studio: a shard's value, a door's required key, a pad's cooldown. They replace the old habit of putting `IntValue` and `StringValue` objects inside parts.

### 5.7 Tags and CollectionService

A *tag* is a string label on an instance. Any instance can carry any number of tags, set in Studio's Properties window or with `instance:AddTag("Shard")`. `CollectionService` finds tagged instances and tells you when tags appear and disappear:

```lua
-- Studio · one handler for every tagged instance
local CollectionService = game:GetService("CollectionService")

local function setUpLavaPart(part: Instance)
	if not part:IsA("BasePart") then
		return
	end
	part.Touched:Connect(function(hit)
		local humanoid = hit.Parent and hit.Parent:FindFirstChildOfClass("Humanoid")
		if humanoid then
			humanoid.Health = 0
		end
	end)
end

for _, part in CollectionService:GetTagged("Lava") do
	setUpLavaPart(part)
end
CollectionService:GetInstanceAddedSignal("Lava"):Connect(setUpLavaPart)
```

Tag every lava part in your map with `Lava` and one script handles them all, including lava created later. This is the pattern Roblox's own guidance recommends instead of copying a script into each part: one module, many tagged instances.

### 5.8 Replication rules for the tree

What a client sees of the tree follows simple rules:

- Changes the **server** makes to `Workspace`, `ReplicatedStorage`, `ReplicatedFirst`, `Lighting`, `Players` and the player-specific folders replicate to clients.
- `ServerStorage` and `ServerScriptService` never replicate.
- Changes a **client** makes stay on that client. A client that deletes a wall deletes it only for itself. (Physics of parts the client owns, such as its own character, is the exception; Chapter 10.)
- With **StreamingEnabled** on (the default for new places), clients receive only the parts of `Workspace` near them, and parts stream in and out as the player moves. Client code must never assume a distant part exists (Chapter 18).

These rules are why templates players must not see belong in `ServerStorage`, and why the server must create anything all players should see.

### 5.9 Shard Rush: spawning shards

Build three shard templates in Studio and put them in `ServerStorage/ShardTemplates`: `Common`, `Rare` and `Epic`. Each is a `Model` with a neon part as its `PrimaryPart`. Give each model a `Value` attribute (1, 5 and 25) and the tag `Shard`.

The spawner picks a template by weight, using the tested `WeightedPick` module from Chapter 19's suite (put it in `ReplicatedStorage/Shared`), and places the copy at a random point on the arena floor:

```lua
--!strict
-- Studio · ServerScriptService/Services/ShardSpawner (first version)
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")

local WeightedPick = require(ReplicatedStorage.Shared.WeightedPick)

local templates = ServerStorage:WaitForChild("ShardTemplates")
local floor = workspace:WaitForChild("Arena"):WaitForChild("Floor") :: BasePart
local shardFolder = workspace:WaitForChild("Shards")

local MAX_SHARDS = 30
local rng = Random.new()

local weights = {
	{ value = "Common", weight = 80 },
	{ value = "Rare", weight = 18 },
	{ value = "Epic", weight = 2 },
}

local function randomFloorPoint(): Vector3
	local half = floor.Size / 2 - Vector3.new(4, 0, 4) -- keep away from the walls
	local offset = Vector3.new(rng:NextNumber(-half.X, half.X), half.Y + 2, rng:NextNumber(-half.Z, half.Z))
	return floor.Position + offset
end

local function spawnOne()
	local name = WeightedPick.pick(weights, function()
		return rng:NextNumber()
	end)
	local shard = (templates:FindFirstChild(name) :: Model):Clone()
	shard:PivotTo(CFrame.new(randomFloorPoint()))
	shard.Parent = shardFolder
end

local ShardSpawner = {}

function ShardSpawner.start()
	task.spawn(function()
		while true do
			if #shardFolder:GetChildren() < MAX_SHARDS then
				spawnOne()
			end
			task.wait(0.5)
		end
	end)
end

return ShardSpawner
```

The floor's rotation is ignored here (the arena floor is flat and unrotated); Chapter 10 shows how to use `CFrame` to handle rotated surfaces. Chapter 6 adds the server entry script that calls `ShardSpawner.start()`.

### 5.10 Studio walkthrough: building the shard templates

Step by step, in Studio:

1. **Create the folder.** In the Explorer, right-click **ServerStorage**, choose **Insert Object ⟩ Folder**, and name it `ShardTemplates`.
2. **Make the gem.** On the **Home** tab, insert a **Part** into Workspace. In Properties set `Shape` to `Ball`, `Size` to `1.5, 1.5, 1.5`, `Material` to `Neon`, `Color` to a light blue, `Anchored` on, `CanCollide` off, `CanTouch` off and `CastShadow` off. Leave `CanQuery` on: Chapter 8's pickup query needs it.
3. **Add a glow.** Insert a `PointLight` into the part with `Range` 8 and the same colour. Optionally add a `ParticleEmitter` with a low `Rate` for sparkle.
4. **Make it a model.** Select the part and press Ctrl+G (Cmd+G on Mac) to group it into a `Model`. In the model's Properties, set `PrimaryPart` to the part (click the property, then click the part in the Explorer).
5. **Configure.** In the model's Properties, under **Attributes**, click **Add Attribute**: name `Value`, type `number`, value `1`. Under **Tags**, add `Shard`.
6. **Set streaming behaviour.** Set the model's `ModelStreamingMode` to `Atomic`, so it always arrives on clients whole (Chapter 18).
7. **Name and store it.** Rename the model `Common` and drag it into `ServerStorage/ShardTemplates`.
8. **Make the others.** Duplicate it (Ctrl+D) twice, rename to `Rare` and `Epic`, change their colours (purple, gold), sizes (2 and 2.5) and `Value` attributes (5 and 25).

Templates now carry their own configuration. A designer can retune values without touching code.

### 5.11 Useful instance members you have not met yet

| Member | Use |
| --- | --- |
| `instance:GetFullName()` | A path like `Workspace.Arena.Floor`, ideal in log messages |
| `instance:IsDescendantOf(ancestor)` | Is it inside that container? (Security checks: is this part really in `workspace.Shops`?) |
| `instance:FindFirstChild(name, true)` | The second argument searches all descendants, not just children |
| `instance:GetAttributes()` | Every attribute as a dictionary |
| `instance.Archivable` | If false, `Clone()` skips it; useful for runtime-only objects |
| `instance:ClearAllChildren()` | Destroys every child |
| `Instance.fromExisting(other)` | A new instance copying another's properties, without its children |
| `model:GetBoundingBox()` | A model's bounding `CFrame` and size, for placing and fitting |
| `model:ScaleTo(factor)` | Scales a whole model uniformly |

### 5.12 Common mistakes

- **Setting `Parent` first.** Setting properties after parenting makes the engine process (and replicate) each change separately. Parent last.
- **Using dot access for children that may not exist.** `workspace.Arena` errors if Arena is missing, and quietly finds a *property* if one has that name. Prefer `FindFirstChild`/`WaitForChild`.
- **Forgetting that names are not unique.** `FindFirstChild("Part")` returns whichever `Part` comes first. Give important objects distinct names, or use tags.
- **Holding references to destroyed instances.** A destroyed instance still exists in your table; using it errors or silently does nothing. Remove it from your tables when it is destroyed (`Destroying` or tag removal signals).
- **Polling `GetChildren` in a loop.** Use `ChildAdded`/`ChildRemoved` or tags instead.
- **Using `Changed` for everything.** It fires for every property. Use `GetPropertyChangedSignal("Specific")`.

### Exercises

1. Write a function `countParts(root: Instance): number` that counts every `BasePart` under `root` at any depth.
2. A script does `workspace.Arena.Floor.Color = Color3.new(1, 0, 0)` on the client and the line errors with "Arena is not a valid member of Workspace". Give two possible reasons and the fix for each.
3. Make every part tagged `Spinner` rotate slowly, using one server script, `CollectionService` and `RunService.Heartbeat`. Make sure a spinner that is destroyed stops being updated.
4. Why should shard templates live in `ServerStorage` rather than `ReplicatedStorage` in Shard Rush? When would `ReplicatedStorage` be the better choice?
5. Replace the infinite `while true` loop in `ShardSpawner.start` with a design that spawns a new shard only when one is collected (destroyed). Which events would you use?
6. Write `cloneFromTemplate(name: string, cframe: CFrame): Model?` for Shard Rush that finds the template in `ServerStorage/ShardTemplates`, clones it, pivots it and parents it to `workspace.Shards`, returning `nil` (and warning) if the template does not exist.
7. A teammate's spawner sets `shard.Parent = workspace.Shards` and then sets its `Position`, `Color` and `Value` attribute. Explain what is wasteful, and how a client might briefly see something wrong.

## Chapter 6: Scripts, LocalScripts and ModuleScripts

Roblox has three kinds of script object, and where you put each one decides whether it runs, and on which machine. This chapter explains the rules, then sets up the structure Shard Rush uses for the rest of the book: one entry script on each side, and everything else in modules.

### 6.1 Three script types

| Type | Runs on | Runs when |
| --- | --- | --- |
| `Script` | Server or client, set by its `RunContext` property | Automatically, when it is in a place where its run context allows it |
| `LocalScript` | Client only | Automatically, but only inside certain player-related containers |
| `ModuleScript` | Wherever it is required | Never by itself; only when another script calls `require` on it |

A `Script`'s `RunContext` has four values:

- **Legacy** (the default) runs on the server, in server containers such as `ServerScriptService` and `Workspace`. This is the classic server script.
- **Server** runs on the server from any container, including `ReplicatedStorage`. Avoid putting server code there, because `ReplicatedStorage` is sent to every client and the code would be readable by players.
- **Client** runs on every client from containers that replicate to clients, such as `ReplicatedStorage`. It is the modern replacement for most LocalScripts.
- **Plugin** is for Studio plugins.

`LocalScript`s run only in `StarterPlayerScripts`, `StarterCharacterScripts`, `StarterGui`, `StarterPack`, `ReplicatedFirst` and the copies those make inside each player. They do not run in `ReplicatedStorage` or `Workspace` (except inside the player's own character).

### 6.2 Where to put what

Roblox's guidance, which this book follows:

- **One server `Script`** in `ServerScriptService`. It requires the server modules and starts them.
- **One client `Script`** with `RunContext = Client` in `ReplicatedStorage`. It requires the client modules and starts them.
- **Everything else in `ModuleScript`s**: shared ones in `ReplicatedStorage/Shared`, server-only ones in `ServerScriptService` or `ServerStorage`, client ones in `ReplicatedStorage/Controllers`.
- **No scripts inside world objects.** Tag instances and handle them from a module with `CollectionService` (Chapter 5).

Why not LocalScripts in `StarterPlayerScripts`? They work, and many tutorials use them. But they are cloned into each player at runtime, so the script you debug is a copy that did not exist when the game started, and character scripts are re-created at every respawn. A client `Script` in `ReplicatedStorage` exists once, at a fixed path. `StarterCharacterScripts` remains useful for code that truly belongs to one life of one character.

One trap: a `Script` with `RunContext = Client` placed inside a Starter folder runs twice, once as itself and once as the copy in the player. Keep client Scripts out of Starter folders.

### 6.3 ModuleScripts and require

A `ModuleScript` returns one value, almost always a table of functions:

```lua
--!strict
-- Studio · ReplicatedStorage/Shared/Greeting
local Greeting = {}

function Greeting.forPlayer(name: string): string
	return `Welcome to Shard Rush, {name}!`
end

return Greeting
```

`require(moduleInstance)` runs the module the first time and caches the result. Every later `require` of the same module, from any script on the same side, gets the same table. That makes modules natural singletons: a `PlayerDataService` module that keeps a table of loaded profiles is shared by every script that requires it.

The cache is per machine and per environment. The server and each client each run a shared module separately and have their own copy of its state. Changing a table in a shared module on the server does not change it on clients.

Rules that save debugging time:

- **Never yield at the top level of a module.** If a module calls `task.wait` or a `...Async` function while loading, every script that requires it waits too, and two modules that require each other can deadlock. Put slow work in a `start` or `init` function.
- **Avoid circular requires.** If A requires B and B requires A, one of them gets an error. Break the cycle by moving shared code into a third module, or by passing one module to the other in `start`.
- **Require by instance, at the top.** `local Upgrades = require(ReplicatedStorage.Shared.Upgrades)` near the top of the script, so dependencies are visible at a glance.

### 6.4 The service and controller pattern

Shard Rush organises code as *services* on the server and *controllers* on the client. Each is a module with the same small interface:

```lua
--!strict
-- A service or controller module's shape
export type Module = {
	init: (() -> ())?,  -- optional: set up state, connect to other modules; must not yield
	start: (() -> ())?, -- optional: begin work; may yield
}
```

The entry script loads every module, calls every `init`, and only then every `start`. That ordering means that when any module's `start` runs, every other module is already initialised and safe to call. It is the same idea frameworks such as Knit popularised, in about thirty lines and without a dependency.

```lua
--!strict
-- Studio · ServerScriptService/Server
local ServerScriptService = game:GetService("ServerScriptService")

local servicesFolder = ServerScriptService:WaitForChild("Services")

type Module = { init: (() -> ())?, start: (() -> ())? }

local modules: { [string]: Module } = {}

-- 1. Require every ModuleScript in the Services folder.
for _, child in servicesFolder:GetChildren() do
	if child:IsA("ModuleScript") then
		modules[child.Name] = require(child) :: any
	end
end

-- 2. Initialise each one. init must not yield.
for name, module in modules do
	if module.init then
		local ok, err = pcall(module.init)
		if not ok then
			warn(`{name}.init failed: {err}`)
		end
	end
end

-- 3. Start each one in its own thread, so one slow start cannot block the others.
for name, module in modules do
	if module.start then
		task.spawn(function()
			local ok, err = pcall(module.start)
			if not ok then
				warn(`{name}.start failed: {err}`)
			end
		end)
	end
end

print(`Server started {#servicesFolder:GetChildren()} services`)
```

The client entry script is the same, reading from `ReplicatedStorage/Controllers`. It waits for the local player's `PlayerGui` and its own folders because the client starts before everything has arrived:

```lua
--!strict
-- Studio · ReplicatedStorage/Client (Script, RunContext = Client)
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local controllersFolder = ReplicatedStorage:WaitForChild("Controllers")

type Module = { init: (() -> ())?, start: (() -> ())? }
local modules: { [string]: Module } = {}

for _, child in controllersFolder:GetChildren() do
	if child:IsA("ModuleScript") then
		modules[child.Name] = require(child) :: any
	end
end
for name, module in modules do
	if module.init then
		local ok, err = pcall(module.init)
		if not ok then warn(`{name}.init failed: {err}`) end
	end
end
for name, module in modules do
	if module.start then
		task.spawn(function()
			local ok, err = pcall(module.start)
			if not ok then warn(`{name}.start failed: {err}`) end
		end)
	end
end
```

Modules that need each other require each other directly at the top, as long as there is no cycle. Where a cycle seems necessary, it usually means two services are one service, or a third module should own the shared piece.

### 6.5 Events inside one side: a Signal module

Remotes carry messages between server and clients (Chapter 8). Inside one side, modules often need to tell each other things: the data service says "profile loaded", the shop listens. Roblox's `BindableEvent` instance can do this, but a plain Luau signal is lighter, typed and testable. Here is the tested `Signal` module from the suite in Chapter 19:

```lua
--!strict
-- Tested · ReplicatedStorage/Shared/Signal
export type Connection = {
	connected: boolean,
	disconnect: (self: Connection) -> (),
}

export type Signal<T...> = {
	connect: (self: Signal<T...>, handler: (T...) -> ()) -> Connection,
	fire: (self: Signal<T...>, T...) -> (),
	destroy: (self: Signal<T...>) -> (),
}

local Signal = {}

function Signal.new<T...>(): Signal<T...>
	local handlers: { [Connection]: (T...) -> () } = {}
	local signal = {}

	function signal.connect(_self: Signal<T...>, handler: (T...) -> ()): Connection
		local connection = { connected = true }
		function connection.disconnect(self: Connection)
			self.connected = false
			handlers[self] = nil
		end
		handlers[connection :: Connection] = handler
		return connection :: Connection
	end

	function signal.fire(_self: Signal<T...>, ...: T...)
		-- Copy first, so a handler that disconnects does not upset the loop.
		local snapshot = table.clone(handlers)
		for _, handler in snapshot do
			handler(...)
		end
	end

	function signal.destroy(_self: Signal<T...>)
		table.clear(handlers)
	end

	return signal :: Signal<T...>
end

return Signal
```

Handlers run in an unspecified order (they live in a dictionary). If one handler errors, the error stops the rest; production signal libraries run each handler in its own thread with `task.spawn` to isolate them. Exercise 4 asks you to add that.

### 6.6 Shard Rush: the first services

Put `Signal`, `WeightedPick` and `Upgrades` in `ReplicatedStorage/Shared`. Move the `ShardSpawner` module from Chapter 5 into `ServerScriptService/Services` and add a second service that handles collection. For now, collection is detected on the server with `Touched`; Chapter 8 replaces this with a better design and explains why.

```lua
--!strict
-- Studio · ServerScriptService/Services/ShardService (first version)
local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")

local ShardService = {}

local function onShardAdded(shard: Instance)
	if not shard:IsA("Model") or not shard.PrimaryPart then
		return
	end
	local part = shard.PrimaryPart
	local taken = false
	part.Touched:Connect(function(hit)
		if taken then
			return
		end
		local character = hit:FindFirstAncestorOfClass("Model")
		local player = character and Players:GetPlayerFromCharacter(character)
		if player then
			taken = true
			local value = shard:GetAttribute("Value") or 1
			print(`{player.Name} collected {value}`)
			shard:Destroy()
		end
	end)
end

function ShardService.start()
	for _, shard in CollectionService:GetTagged("Shard") do
		onShardAdded(shard)
	end
	CollectionService:GetInstanceAddedSignal("Shard"):Connect(onShardAdded)
end

return ShardService
```

The `taken` flag matters: `Touched` fires for every part of the character that brushes the shard, often several times in one frame, and without the flag one shard would be counted repeatedly.

Press Play. Shards appear, and running into one prints a line in the Output and removes it. The game has a loop now; it just does not remember anything yet.

### 6.7 Designing good modules

A module is a promise to the rest of the code: "call these functions and I will do this". Good modules keep that promise small and clear:

- **One job.** `ShopService` sells upgrades; it does not save data or spawn shards. If you cannot describe a module in one sentence without "and", split it.
- **A small public surface.** Only what other modules need goes in the returned table. Helpers stay `local`. Fewer public functions means fewer things that can break when you change the inside.
- **No surprises at require time.** Requiring a module should define things, not do things. Connections, loops and network calls belong in `init` or `start`.
- **Typed exports.** `export type` the shapes other modules pass in and get back (`Profile`, `UpgradeId`), so mistakes show up at the call site.
- **Pure where possible.** Logic that needs no engine API goes in modules with no engine API (`Upgrades`, `DataSchema`), so it can be tested (Chapter 19) and shared by both sides.
- **Dependencies at the top.** Every `require` near the top of the file, so the dependency graph is visible. If the list grows long, the module probably does too much.

A useful test: could a new teammate read the module's returned table and know how to use it without reading the rest? If not, rename, split or document.

### 6.8 Server and client share some modules, not all

Modules in `ReplicatedStorage` are readable by clients, including cheaters. That is fine for shared rules (`Upgrades`), configuration that is not secret (`Config`), and pure helpers. It is not fine for:

- Server logic whose details help cheaters (anti-cheat thresholds, the movement guard's tolerances).
- Anything with secrets.
- Code that only makes sense on the server and would be dead weight on phones.

Server-only modules live in `ServerScriptService` or `ServerStorage`. A module that must behave differently on each side can check `RunService:IsServer()`, as the `Remotes` module does, but prefer two small modules to one module full of branches.

### 6.9 Common mistakes

- **Yielding at module top level.** A `WaitForChild` that never resolves, or a data store call, blocks every script that requires the module.
- **Expecting module state to be shared between server and client.** Each side runs its own copy.
- **Circular requires.** Restructure, or defer one side to `init`.
- **Putting a client `Script` in a Starter folder.** It runs twice.
- **Requiring by path string from a `LocalScript` before the object replicates.** On the client, `WaitForChild` the module's container first.
- **Returning nothing.** A module must return exactly one value; forgetting `return Module` gives an error at require time.

### Exercises

1. A teammate puts a `LocalScript` in `ReplicatedStorage/Controllers` and it never runs. Explain why, and give two ways to fix it.
2. Write a `ModuleScript` called `Clock` with a function `Clock.now()` that returns `workspace:GetServerTimeNow()`. Explain why a module is a better home for this than copying the call everywhere.
3. Module A requires module B at its top, and module B requires module A at its top. What happens when a script requires A? Restructure the code using `init` so that both can use each other.
4. Change `Signal.fire` so that each handler runs in its own thread with `task.spawn`, so one handler's error cannot stop the others. What new behaviour does this introduce that callers must know about?
5. The server entry script starts each module in its own thread. Give one advantage and one disadvantage of that compared to calling each `start` in sequence.
6. Take `ShardService` from Chapter 8 and list its public surface (the functions and fields other modules use). Is anything public that could be local? Is anything missing that other services need?
7. A module in `ReplicatedStorage/Shared` contains `local THRESHOLD = 1.5 -- movement guard tolerance` and is required by both sides. Why is that a problem, and where should the value live?

## Chapter 7: Debugging, errors and logging

Every game has bugs; good developers find them quickly. This chapter covers reading Roblox error messages, Studio's debugger, how to test multiplayer behaviour, a strategy for handling errors (which to catch, which to let crash), retrying failed network calls, and logging that still helps when the bug happens in a live server you cannot attach a debugger to.

### 7.1 Reading an error

When a script errors, the Output shows the message in red, followed by a stack trace: the script and line where it happened, and the chain of calls that led there. Click a line to jump to it. Read the *first* line of your own code in the trace; lines inside Roblox's code rarely help.

Most Roblox errors are one of a dozen kinds. Learn to recognise them:

| Message | Usual cause | Usual fix |
| --- | --- | --- |
| `attempt to index nil with 'Humanoid'` | Something before `.Humanoid` was `nil`: often `player.Character` between lives | Check for `nil`, or wait for it |
| `X is not a valid member of Y` | A child that is not there (yet), or a typo in its name | `WaitForChild`, or check the name |
| `attempt to call a nil value (method 'Fire')` | A method name typo, or a dot instead of a colon, or a missing `__index` | Check the name and the colon |
| `attempt to perform arithmetic (add) on nil and number` | A variable you expected to hold a number is `nil` | Find where it should have been set |
| `Infinite yield possible on 'ReplicatedStorage:WaitForChild("Remotes")'` | A warning: the child has not appeared after 5 seconds | A typo, a server script that never created it, or streaming |
| `Unable to assign property X. Y expected, got Z` | Wrong type for a property, such as a number for a `Vector3` | Convert, or fix the value |
| `Script timeout: exhausted allowed execution time` | A loop that never yields | Add `task.wait()` or fix the loop condition |
| `Maximum event re-entrancy depth exceeded` | Events firing each other in a cycle | Break the cycle (Chapter 5's deferred events) |
| `DataStore request was added to queue` | Too many data store calls | Save less often (Chapter 15) |
| `Requested module experienced an error while loading` | The required module errored at its top level | Look further up the Output for the real error |

The last row deserves emphasis: when a module fails to load, the error you see first is about the `require`, and the cause is an earlier line in the Output. Scroll up.

### 7.2 The Studio debugger

`print` debugging works, but the debugger is faster for anything non-trivial:

1. **Set a breakpoint** by clicking in the margin left of a line number. A red dot appears.
2. **Run** the game with Play. When execution reaches the line, the game pauses and the line is highlighted.
3. **Inspect.** The **Watch** window evaluates expressions you add; the **Call Stack** shows how you got here and lets you inspect variables in each caller; hovering over a variable shows its value.
4. **Step.** *Step Into* (F11) enters the function called on this line, *Step Over* (F10) runs it and stops on the next line, *Step Out* (Shift+F11) runs to the end of the current function. *Resume* (F5) continues to the next breakpoint.

Right-click a breakpoint to make it **conditional** (pause only when an expression is true, such as `player.Name == "Builderman"` or `amount > 1000`) or turn it into a **logpoint**, which prints a message without pausing and without editing your code. Logpoints are ideal for code that runs every frame, where a pause would be useless.

Breakpoints work on both server and client scripts. In a Start test with several players, each client window has its own debugger state; set breakpoints in the window you are watching.

### 7.3 Debugging multiplayer and the network

Many Roblox bugs only appear with more than one player or with real latency:

- **Test with several players** using **Start** with a player count of two or more. Bugs where one player's state leaks to another (a shared table not keyed by player) show up immediately.
- **Add artificial lag.** Studio's settings include network options (search the settings for "replication lag") that delay replication in tests, so you see what a player on a slow phone network sees: shards that vanish late, a shop that answers slowly, double-clicks that send two requests.
- **Switch the Explorer between client and server** (Chapter 1) to see whether an object exists on each side.
- **Watch the remotes.** A temporary logpoint in each `OnServerEvent` handler shows exactly what clients send, in what order.

### 7.4 Errors are values: error, pcall and xpcall

`error(message, level)` raises an error. The `level` says whose fault it is: level 1 (the default) blames the line that called `error`; level 2 blames the caller of the current function, which is right for argument checks:

```lua
--!strict
-- Runs in any Luau
local function setVolume(v: number)
	if v < 0 or v > 1 then
		error(`volume must be between 0 and 1, got {v}`, 2) -- blame the caller
	end
end

local ok, err = pcall(setVolume, 5)
print(ok, err) --> false  ...: volume must be between 0 and 1, got 5
```

`pcall(f, ...)` calls `f` and catches any error, returning `false` and the error instead of crashing. `xpcall(f, handler, ...)` also calls `handler` with the error *while the stack still exists*, so the handler can capture a traceback, which `pcall` loses:

```lua
--!strict
-- Runs in any Luau
local function risky()
	local t: any = nil
	return t.field -- errors
end

local ok, trace = xpcall(risky, function(err)
	return debug.traceback(tostring(err), 2)
end)
print(ok)
print(trace) -- the message plus the stack at the moment of the error
```

Errors need not be strings. `error({ code = "NOT_FOUND", item = "sword" })` raises a table, which a `pcall` caller can inspect. Use this sparingly; most game code is clearer with return values (the tagged unions of Chapter 3) for expected failures.

### 7.5 What to catch, and what to let crash

The most important decision is *which* errors to handle:

- **Expected failures: handle them.** Network calls (data stores, `UserOwnsGamePassAsync`, `TeleportAsync`, `HttpService`, `FilterStringAsync`) fail in normal operation. Wrap them in `pcall`, decide what the game should do when they fail, and retry where it makes sense.
- **Bad input from clients: handle it**, by validation that returns early (Chapter 9), not by catching errors.
- **Bugs in your own code: do not hide them.** A `pcall` around a whole system turns a crash you would notice into silent wrong behaviour. Let programmer errors surface in the Output, where you will see and fix them.
- **Isolate independent systems.** One exception: at the *boundaries* between independent systems (each service's `start`, each round, each component), a `pcall` with a loud `warn` keeps one bug from taking down everything else. Chapter 6's entry scripts and Chapter 21's round loop do this. The error is still logged; it just does not spread.

A rule of thumb: every `pcall` should be followed by code that either handles the failure meaningfully or logs it loudly. A `pcall` whose result is ignored is a bug hider.

### 7.6 Retrying with backoff

When a network call fails, trying again immediately often fails too, and hammering a busy service makes things worse. *Exponential backoff* waits longer after each failure: 1 second, then 2, 4, 8, up to a cap. The tested `Retry` module implements it with an injected `wait`, so tests run instantly:

```lua
--!strict
-- Retry: call a function that may fail, retrying with exponential backoff.
-- `wait` is injected: on Roblox pass task.wait; in tests pass a fake.

export type Options = {
	attempts: number,      -- total tries, at least 1
	baseDelay: number,     -- seconds before the second try
	maxDelay: number,      -- cap on any single delay
	wait: (number) -> (),
	onRetry: ((attempt: number, err: any) -> ())?,
}

local Retry = {}

-- Returns true and the function's result, or false and the last error.
function Retry.call<T>(fn: () -> T, options: Options): (boolean, T | any)
	local lastErr: any = nil
	for attempt = 1, options.attempts do
		local ok, result = pcall(fn)
		if ok then
			return true, result
		end
		lastErr = result
		if attempt < options.attempts then
			if options.onRetry then
				options.onRetry(attempt, result)
			end
			local delay = math.min(options.baseDelay * 2 ^ (attempt - 1), options.maxDelay)
			options.wait(delay)
		end
	end
	return false, lastErr
end

return Retry
```

On Roblox, pass `task.wait`:

```lua
--!strict
-- Studio · retrying a pass ownership check
local MarketplaceService = game:GetService("MarketplaceService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Retry = require(ReplicatedStorage.Shared.Retry)

local function ownsPass(userId: number, passId: number): boolean
	local ok, owns = Retry.call(function()
		return MarketplaceService:UserOwnsGamePassAsync(userId, passId)
	end, {
		attempts = 3,
		baseDelay = 1,
		maxDelay = 4,
		wait = task.wait,
		onRetry = function(attempt, err)
			warn(`pass check attempt {attempt} failed: {err}`)
		end,
	})
	return ok and owns == true -- deny on failure (Chapter 17)
end
```

Do not retry everything. Retrying a refused purchase, a validation failure or a bug just repeats the failure. Retry only operations that fail for temporary reasons, and cap the total time so a player is not left waiting forever.

### 7.7 Logging

`print` writes to the Output; `warn` writes in orange and is easier to spot. In a live server, both go to the Developer Console's server log, which you (the owner) can open in any live server you join. That log is short and disappears with the server, so think about what to log:

- **Log decisions and failures, not every frame.** "Load attempt 3 for 12345 failed: 502" helps; "frame 18234" does not.
- **Include identifiers.** The `UserId`, the product id, the round number. A log line without context is a puzzle.
- **Use levels** so you can turn detail down in production.

A small logger keeps the habit consistent:

```lua
--!strict
-- Studio · ReplicatedStorage/Shared/Log
local RunService = game:GetService("RunService")

export type Level = "debug" | "info" | "warn" | "error"
local ORDER: { [Level]: number } = { debug = 1, info = 2, warn = 3, error = 4 }

local Log = {}
Log.minimum = if RunService:IsStudio() then "debug" else "info" :: Level

local function emit(level: Level, tag: string, message: string)
	if ORDER[level] < ORDER[Log.minimum] then
		return
	end
	local side = if RunService:IsServer() then "S" else "C"
	local line = `[{side}][{level}][{tag}] {message}`
	if level == "warn" or level == "error" then
		warn(line)
	else
		print(line)
	end
end

function Log.for_(tag: string)
	return {
		debug = function(message: string) emit("debug", tag, message) end,
		info = function(message: string) emit("info", tag, message) end,
		warn = function(message: string) emit("warn", tag, message) end,
		error = function(message: string) emit("error", tag, message) end,
	}
end

return Log
```

Each module creates its own tagged logger: `local log = Log.for_("PlayerData")`, then `log.warn(`load failed for {player.UserId}`)`. (`for` is a keyword, hence `for_`.)

To collect errors from every script in one place, connect `ScriptContext.Error`, which fires with the message, stack trace and script whenever any script errors on that side:

```lua
--!strict
-- Studio · ServerScriptService/ErrorCounter
local ScriptContext = game:GetService("ScriptContext")

local counts: { [string]: number } = {}

ScriptContext.Error:Connect(function(message: string, trace: string, script: Instance?)
	local key = `{if script then script:GetFullName() else "?"}: {message}`
	counts[key] = (counts[key] or 0) + 1
	if counts[key] == 1 or counts[key] % 100 == 0 then -- first time, then every 100th
		warn(`[ErrorCounter] x{counts[key]} {key}`)
	end
end)
```

The Creator Hub's analytics also collect errors from live servers and clients, grouped by message, so you can see which errors players are hitting most after an update. Check it after every release.

Never log secrets, and be careful with personal data: a log of chat text or a player's purchase history does not belong in a third-party logging service.

### 7.8 A debugging method

When a bug resists, slow down and work systematically:

1. **Reproduce it.** Find the exact steps. A bug you can trigger on demand is half fixed. If it only happens in live servers, add logging around the suspected code and wait for it.
2. **Isolate it.** Cut the problem in half: is the bad value already wrong when it arrives from the client, or does the server make it wrong? Logpoints at each step narrow it fast.
3. **Explain it.** State the cause in a sentence before you change code. "The shop sells two levels because the handler yields between the check and the deduction" is a cause; "the shop is broken" is not.
4. **Fix it, then prove it.** If the cause lives in a pure module, add a test that fails before the fix and passes after. That test stops the bug returning.

### 7.9 Shard Rush: retries and logs

Apply the chapter to the game:

- `PlayerDataService.onPlayerAdded` (Chapter 15) already backs off between load attempts; it could use `Retry.call` with `attempts = 6`, `baseDelay = 2` and `maxDelay = 15`, which is exactly its current schedule.
- `MonetizationService.refreshPass` gains a retry for transient failures, as in section 7.6.
- Every service creates a tagged logger, and logs loads, saves, purchases and refused requests with the player's `UserId`.
- An `ErrorCounter` script runs on the server, and a client version reports a count of client errors to the server at most once a minute (Exercise 4), so you notice client bugs players never report.

### Exercises

1. A script errors with `attempt to index nil with 'leaderstats'` on the line `player.leaderstats.Shards.Value += 1`, but only sometimes. Give two possible causes and fix the code.
2. Write `safeCall(f, ...)` that behaves like `pcall` but, on failure, returns `false` and a string containing the error *and* a traceback. Use `xpcall`.
3. Using the `Retry` module and a fake `wait`, write a test showing that a function which always fails is called exactly `attempts` times and that the total of the waits is `1 + 2 + 4` for `attempts = 4`, `baseDelay = 1`, `maxDelay = 10`.
4. Write a client controller that counts client script errors with `ScriptContext.Error` and sends the count to the server at most once every 60 seconds through a rate-limited `RemoteEvent`. What must the server check?
5. You find `pcall(function() ShopService.handleBuy(player, id) end)` with its result ignored. Explain what this hides and rewrite it.

## Chapter 8: Client, server and replication

A Roblox game is a distributed program: one server and many clients, connected over the internet, each running its own scripts. Replication keeps the world in step automatically; *remotes* carry your own messages between the two sides. This chapter covers both, then reworks Shard Rush so the server decides every pickup.

### 8.1 What replicates on its own

Section 4.8 gave the rules for the tree. The practical consequences:

- **The server builds the shared world.** Anything all players should see (shards, doors, scores) must be created or changed by the server.
- **Clients own their presentation.** User interface, camera, sounds, particle effects and local-only decorations are client work. They do not need to replicate, and making them on the client keeps the server and network free.
- **A player's character is simulated by its client.** For responsive movement, the client has *network ownership* of its own character's parts and sends their positions to the server. This is why speed and fly cheats exist, and why Chapter 9 validates positions.
- **Unanchored parts near a player may be owned by that player's client** too, by default. Chapter 10 covers network ownership.
- **Attributes and properties of `Player` objects replicate to every client.** Use player attributes for state everyone may see, such as a shard count shown above heads.

Replication is not instant. A change on the server reaches a client after the network round trip, typically 50 to 200 milliseconds, more on mobile networks. Code that assumes both sides see the same thing at the same moment will have bugs.

### 8.2 Remotes

Three classes carry messages you send yourself:

| Class | Direction | Delivery | Use for |
| --- | --- | --- | --- |
| `RemoteEvent` | Either way, one-way message | Reliable and ordered | Requests ("buy this"), notifications ("you collected 5") |
| `RemoteFunction` | Client asks, server answers (or the reverse) | Reliable; the caller yields for the reply | Requests that need an answer ("can I buy this?") |
| `UnreliableRemoteEvent` | Either way, one-way message | May be dropped or reordered; 1,000-byte limit | Frequent, cosmetic updates where only the latest matters |

Put remotes in a folder in `ReplicatedStorage`, so both sides can see them.

**`RemoteEvent`**:

- Client to server: the client calls `remote:FireServer(...)`; the server connects `remote.OnServerEvent:Connect(function(player, ...) end)`. Roblox adds the sending `Player` as the first argument. The client cannot fake it.
- Server to one client: `remote:FireClient(player, ...)`; the client connects `remote.OnClientEvent`.
- Server to every client: `remote:FireAllClients(...)`.
- Client to client: impossible directly. The client fires the server, which decides whether to pass it on.

**`RemoteFunction`**:

- Client to server: `local result = remote:InvokeServer(...)` yields until the server's callback returns. The server sets `remote.OnServerInvoke = function(player, ...) return result end`. Only one callback can be set; setting it again replaces it.
- Server to client (`InvokeClient`): avoid it. If the client errors, the server errors; if the client leaves mid-call, the server errors; if the client never returns, a malicious one can simply not answer, and the server thread waits forever. Use a `RemoteEvent` to tell clients things.

**`UnreliableRemoteEvent`** has the same methods and events as `RemoteEvent`. Messages over 1,000 bytes are dropped, as are messages beyond the throttle and messages with no connected handler. Because they can arrive out of order, include a sequence number or timestamp and ignore anything older than the last one you used. Client-to-server sends are limited to roughly 500 per second per client, shared across all unreliable events.

### 8.3 What can be sent

Arguments are serialised and copied:

- Numbers, strings, booleans, `nil`, Roblox data types (`Vector3`, `CFrame`, `Color3`...), `Enum` items, buffers and tables of these can be sent.
- Instances are sent as references. The receiver gets the same instance if it can see it, and `nil` if it cannot (a server-only object sent to a client, or a part a client created sent to the server).
- Functions arrive as `nil`. Metatables are stripped, so an object built with a metatable arrives as a plain table without its methods.
- Tables are copied, so the receiver's table is a different object.
- Do not mix array and dictionary keys in one table, and avoid `nil` holes in arrays: parts of such tables can be lost. Non-string dictionary keys are converted to strings.

Send the smallest description that does the job. Send an upgrade's id (`"Speed"`), not its whole definition; the receiver can look up the rest.

### 8.4 A Remotes module

Scattering `ReplicatedStorage.Remotes:WaitForChild("BuyUpgrade")` through every script spreads remote names everywhere and loses types. A small shared module keeps them in one place. On the server it creates any missing remote; on the client it waits for it:

```lua
--!strict
-- Studio · ReplicatedStorage/Shared/Remotes
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local folder = ReplicatedStorage:WaitForChild("Remotes")
local isServer = RunService:IsServer()

local function get(name: string, className: string): Instance
	if isServer then
		local existing = folder:FindFirstChild(name)
		if existing then
			return existing
		end
		local remote = Instance.new(className)
		remote.Name = name
		remote.Parent = folder
		return remote
	end
	return folder:WaitForChild(name)
end

local Remotes = {
	-- server -> client: a shard was collected (who, how much, where)
	ShardCollected = get("ShardCollected", "RemoteEvent") :: RemoteEvent,
	-- client -> server: please buy the next level of an upgrade
	BuyUpgrade = get("BuyUpgrade", "RemoteFunction") :: RemoteFunction,
	-- client -> server: cosmetic aim direction, sent often
	LookDirection = get("LookDirection", "UnreliableRemoteEvent") :: UnreliableRemoteEvent,
	-- server -> client: round state changed
	RoundState = get("RoundState", "RemoteEvent") :: RemoteEvent,
}

return Remotes
```

Require this module once on the server early (the entry script's first services do), so the remotes exist before clients look for them. Clients that load first simply wait.

### 8.5 Designing who decides

For every feature, ask: *if a cheater controlled this client completely, what could they do with this remote?* Then design so that the answer is "nothing harmful". Three patterns cover most features:

1. **Server-only.** The server detects the event itself and the client never asks. Shard pickup can work like this: the server knows where characters and shards are.
2. **Client requests, server decides.** The client sends an *intent* ("buy Speed"), never a *result* ("I now have Speed level 3"). The server checks the request against its own state and either applies it or refuses.
3. **Client reports, server sanity-checks.** For things only the client can know, such as where it aimed, the server accepts the report only within limits (Chapter 9).

A remote named `GiveShards(amount)` is the classic mistake. Any client can fire it with any amount. The server must never trust a client about anything valuable.

### 8.6 Shard Rush: pickups decided by the server

The `Touched` version from Chapter 6 works but has two problems. `Touched` is computed by whoever owns the physics, and a player's character is owned by their client, so a cheater can generate touches. And the magnet upgrade needs pickups at a distance, which touching cannot express.

The new design is server-only. Several times a second, the server asks the engine which shard parts lie within each player's magnet radius of their character, and collects them:

```lua
--!strict
-- Studio · ServerScriptService/Services/ShardService
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Remotes = require(ReplicatedStorage.Shared.Remotes)
local Upgrades = require(ReplicatedStorage.Shared.Upgrades)
local Signal = require(ReplicatedStorage.Shared.Signal)

local shardFolder = workspace:WaitForChild("Shards")

local ShardService = {}

-- Fired on the server whenever a player collects a shard: (player, value)
ShardService.collected = Signal.new() :: Signal.Signal<Player, number>

local overlap = OverlapParams.new()
overlap.FilterType = Enum.RaycastFilterType.Include
overlap.FilterDescendantsInstances = { shardFolder }

local CHECK_INTERVAL = 0.1 -- seconds between pickup checks
local accumulated = 0

local function collectFor(player: Player, root: BasePart)
	-- MagnetLevel is an attribute the server itself sets from the saved profile (Chapter 15),
	-- so reading it here is safe: clients cannot change the server's copy.
	local level = player:GetAttribute("MagnetLevel")
	local radius = Upgrades.magnetRadiusFor(if type(level) == "number" then level else 0)
	local parts = workspace:GetPartBoundsInRadius(root.Position, radius, overlap)
	for _, part in parts do
		local shard = part:FindFirstAncestorOfClass("Model")
		if shard and shard.Parent == shardFolder then
			local value = shard:GetAttribute("Value")
			local amount = if type(value) == "number" then value else 1
			local position = part.Position
			shard:Destroy() -- removed at once, so no one else can collect it
			ShardService.collected:fire(player, amount)
			Remotes.ShardCollected:FireAllClients(player, amount, position)
		end
	end
end

local function step(deltaTime: number)
	accumulated += deltaTime
	if accumulated < CHECK_INTERVAL then
		return
	end
	accumulated = 0
	for _, player in Players:GetPlayers() do
		local character = player.Character
		local root = character and character:FindFirstChild("HumanoidRootPart")
		local humanoid = character and character:FindFirstChildOfClass("Humanoid")
		if root and root:IsA("BasePart") and humanoid and humanoid.Health > 0 then
			collectFor(player, root)
		end
	end
end

function ShardService.start()
	RunService.Heartbeat:Connect(step)
end

return ShardService
```

Several details are deliberate:

- `GetPartBoundsInRadius` runs in the engine and only considers parts inside `shardFolder`, so the check costs little even with many players.
- The shard is destroyed *before* anything is announced, so two players in range in the same check cannot both collect it: the second loop iteration finds it gone (`shard.Parent == shardFolder` fails).
- The server still trusts the character's position, which the client controls. Chapter 9 adds a check that the character has not teleported or moved impossibly fast.
- `ShardService.collected` is a server-side `Signal`. Other services (player data, the leaderboard) connect to it without `ShardService` knowing they exist.

### 8.7 The client side: feedback

Clients learn about pickups through `ShardCollected` and show feedback: a sound and a burst at the spot, plus a "+5" for the collecting player. The client does not decide anything here; it only presents what the server did.

```lua
--!strict
-- Studio · ReplicatedStorage/Controllers/EffectsController
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Remotes = require(ReplicatedStorage.Shared.Remotes)

local localPlayer = Players.LocalPlayer

local EffectsController = {}

local function burstAt(position: Vector3)
	local attachment = Instance.new("Attachment")
	attachment.WorldPosition = position
	attachment.Parent = workspace.Terrain
	local particles = Instance.new("ParticleEmitter")
	particles.Rate = 0
	particles.Speed = NumberRange.new(6, 10)
	particles.Lifetime = NumberRange.new(0.3, 0.6)
	particles.Parent = attachment
	particles:Emit(20)
	task.delay(1, attachment.Destroy, attachment)
end

function EffectsController.start()
	Remotes.ShardCollected.OnClientEvent:Connect(function(who: Player, amount: number, position: Vector3)
		burstAt(position)
		if who == localPlayer then
			print(`+{amount}`) -- Chapter 13 replaces this with a floating label
		end
	end)
end

return EffectsController
```

Parenting an `Attachment` to `workspace.Terrain` is a common way to place a free-standing effect in the world without creating a part.

### 8.8 Shared time

Countdowns are a frequent source of client-server disagreement. Each device's clock differs. `workspace:GetServerTimeNow()` returns the server's clock as seen from either side, kept in sync by the engine, so the server can send "the round ends at time T" and every client counts down to the same moment:

```lua
-- Studio · server announces a round end time
local Remotes = require(game:GetService("ReplicatedStorage").Shared.Remotes)
local ROUND_LENGTH = 120
local endsAt = workspace:GetServerTimeNow() + ROUND_LENGTH
Remotes.RoundState:FireAllClients("playing", endsAt)
```

```lua
-- Studio · client shows the countdown
local Remotes = require(game:GetService("ReplicatedStorage").Shared.Remotes)
local RunService = game:GetService("RunService")

local endsAt = 0
Remotes.RoundState.OnClientEvent:Connect(function(phase: string, time: number)
	if phase == "playing" then
		endsAt = time
	end
end)

RunService.PreRender:Connect(function()
	local remaining = math.max(0, endsAt - workspace:GetServerTimeNow())
	-- update a label with math.ceil(remaining) here (Chapter 13)
end)
```

Send *end times*, not "seconds remaining": a remaining count is stale by the time it arrives, while an end time is correct whenever it arrives.

A player who joins mid-round missed the `FireAllClients`. Either fire `RoundState` to each player in `PlayerAdded`, or store the state as attributes on a replicated object (say `ReplicatedStorage:SetAttribute("RoundEndsAt", endsAt)`), which late joiners receive automatically. Attributes are often the simpler choice for state; remotes suit events.

### 8.9 The server authority model

Roblox's newer *server authority* mode, switched on with `Workspace.AuthorityMode = Server`, changes the bargain in section 8.1. The server simulates everything, including characters, and clients only send inputs; each client predicts a few frames ahead so movement still feels instant, and corrects itself when the server disagrees. It is aimed at competitive games where movement cheats matter. It requires `StreamingEnabled`, deferred signals, the Input Action System and a fixed simulation rate, and simulation code must be written in functions bound with `RunService:BindToSimulation()`. This book uses the classic model, which most games still use, and Chapter 9's checks are written for it. If you build a shooter or a racing game, read the server authority documentation before you start.

### 8.10 Hiding latency

With the server deciding everything, every action costs a round trip: 50 to 300 milliseconds before the player sees the result. Three techniques make that invisible without trusting the client:

- **Immediate feedback, authoritative result.** Show *something* the instant the player acts (a button press animation, a "buying..." state, a sound), then show the real result when the server answers. The feedback promises nothing; the server's reply decides.
- **Optimistic updates with correction.** For likely outcomes, show the result straight away and correct it if the server disagrees. The shop could subtract the cost locally and refresh from the replicated attributes when they arrive; if the server refused, the attribute never changed and the display snaps back. Use this for low-stakes displays, never for anything the player could exploit.
- **Interpolation for others, prediction for yourself.** Roblox already does this for characters: your own character responds instantly (your client simulates it), and other players are smoothed between updates. For custom moving objects you replicate yourself, keep a short buffer of received positions and draw others slightly in the past, interpolating between known points, rather than snapping to each update.

### 8.11 Choosing between attributes, values and remotes

Three ways to get data from the server to clients:

| Mechanism | Late joiners get it? | Change events on the client? | Visible to | Best for |
| --- | --- | --- | --- | --- |
| Attribute on a replicated instance | Yes | `GetAttributeChangedSignal` | Every client that can see the instance | State: round phase, a player's shard count |
| `ValueBase` objects (`IntValue`...) | Yes | `.Changed` | Same | Legacy code and `leaderstats` |
| `RemoteEvent:FireClient` / `FireAllClients` | No | `OnClientEvent` | Only the recipients | Events: "you collected 5", "round ended" |

Rule of thumb: *state* in attributes, *events* through remotes. Private state (one player's inventory others must not see) goes through `FireClient` to that player, or in an instance only that player can see, such as a folder inside their `PlayerGui` created by the server.

### 8.12 Debugging remotes

When a remote "does nothing":

1. **Is the remote the same object on both sides?** A client that waits for `BuyUpgrade` while the server created `Buyupgrade` waits forever. The `Remotes` module removes this class of bug.
2. **Is a handler connected?** Remote events fired before the receiving side connects can be dropped once the queue fills; connect handlers early.
3. **Is the handler erroring?** An error inside `OnServerEvent` appears in the server's Output, not the client's. Switch the Output view.
4. **Is validation rejecting it?** A temporary logpoint on each early `return` shows which check fails.
5. **Is a `RemoteFunction` waiting forever?** If the server's `OnServerInvoke` yields indefinitely, the client's `InvokeServer` never returns. Keep server invoke handlers fast and free of long yields.

### 8.13 Common mistakes

- **Trusting a client's message about what happened.** Clients send intents; servers decide results.
- **Using `InvokeClient`.** A client can hang the server thread. Use events.
- **Sending big tables often.** Send ids and changes, not whole objects.
- **Forgetting late joiners.** State announced only with `FireAllClients` is missed by players who join later; use attributes for state.
- **Assuming order between remotes and replication.** A remote can arrive before or after the property change it describes. If the client needs both, send what it needs in the remote, or wait for the property.
- **Connecting handlers after firing.** In client startup code, connect `OnClientEvent` before anything else so early messages are not lost.

### Exercises

1. A game has a remote `SetWalkSpeed(speed)` that clients fire when they buy speed boots. Explain how a cheater abuses it and redesign the feature using pattern 2 from section 8.5.
2. Write a `RemoteFunction` handler `GetLeaderboard` that returns the top five players' names and shard counts as an array of `{ name: string, shards: number }`. Why is it safe to answer this request from any client?
3. Make `RoundState` survive late joins using the attribute approach from section 8.8. Show both the server and client code.
4. Use `LookDirection` (an `UnreliableRemoteEvent`) so each client sends its camera's look vector ten times a second, and the server passes it on to other clients to turn each character's head. Include a sequence number and ignore stale messages.
5. In `ShardService`, what would go wrong if the order of `shard:Destroy()` and `Remotes.ShardCollected:FireAllClients(...)` were swapped and a yielding call sat between them?
6. Make the shop optimistic: when the player clicks Buy, immediately show the new level and balance on the button, then reconcile with the server's reply. What must happen when the server refuses?
7. Write a client module `Interpolated` that receives `(time, position)` updates for an object at about ten per second and, every frame, places a local copy at the position interpolated for `now - 0.1` seconds. Use `workspace:GetServerTimeNow()` for time.
8. List every remote in Shard Rush so far, with its direction, its arguments and the checks the receiving side performs. Which one would you test first for abuse, and why?

## Chapter 9: Security and never trusting the client

Some players will cheat. On Roblox they do it with *exploits*: programs that inject code into the Roblox client and run it with the client's full powers. You cannot stop exploits from running. You can make them pointless, by writing a server that only accepts requests a legitimate player could make. This chapter shows how, and adds the defences to Shard Rush.

### 9.1 What an exploiter can and cannot do

Assume an exploiter has complete control of their own client. They **can**:

- Read every client script and every module in `ReplicatedStorage`, `ReplicatedFirst` and the Starter folders. Your client code is public.
- Fire any remote, as often as the network allows, with any arguments of any type: negative numbers, `NaN`, infinity, huge strings, deeply nested tables, instances from anywhere they can see.
- Not answer a `RemoteFunction` invoked on them, or answer with anything.
- Move their character anywhere: teleport, fly, pass through walls, change their walk speed, because their client owns their character's physics.
- Move unanchored parts their client has network ownership of.
- Change or delete anything on their own screen: user interface, local parts, the camera.

They **cannot**:

- Run code on the server or see `ServerScriptService`, `ServerStorage` or server memory.
- Fake the `player` argument Roblox passes to `OnServerEvent` and `OnServerInvoke`.
- Change what other players see, except through what the server replicates, which is why the server must not replicate whatever a client asks for.
- Read your data stores, your secrets or your purchase records.

Roblox ships anti-tamper protection in its Windows client, which makes exploiting harder, and bans accounts it catches. That raises the cost of cheating; it does not make an unvalidated remote safe. Design as if every client is hostile.

### 9.2 The four questions for every remote

For every `OnServerEvent` and `OnServerInvoke` handler, answer four questions in code, in this order:

1. **Type.** Is every argument the type I expect? A number that is a real, finite number; a string of sane length; an enum value from my list?
2. **Range.** Is it within allowed bounds? A slot index between 1 and 8, not 9 or -1 or 1.5.
3. **Possibility.** Could this player legitimately do this now? Do they own the item, stand near the shop, have enough shards, is the round running, is the target alive and in range?
4. **Rate.** Are they asking more often than a human could?

If any answer is no, ignore the request (or return a refusal). Do not kick on a single failure: lag and bugs make honest players fail checks too. Log it, and act only on repeated, clear evidence.

### 9.3 Validating types

The tested `Validate` module gathers the type and range checks Shard Rush needs. Because it uses no Roblox APIs, the same checks run in the test suite:

```lua
--!strict
-- Tested · ReplicatedStorage/Shared/Validate
local Validate = {}

-- A real number: not NaN, not infinite.
function Validate.finiteNumber(value: unknown): boolean
	return type(value) == "number" and value == value and value ~= math.huge and value ~= -math.huge
end

function Validate.integerInRange(value: unknown, low: number, high: number): boolean
	return Validate.finiteNumber(value) and value :: number % 1 == 0
		and value :: number >= low and value :: number <= high
end

-- A string of at most maxLength bytes that is valid UTF-8.
function Validate.shortString(value: unknown, maxLength: number): boolean
	return type(value) == "string" and #value <= maxLength and utf8.len(value) ~= nil
end

-- One of a fixed set of string choices, such as an upgrade id.
function Validate.oneOf(value: unknown, choices: { string }): boolean
	return type(value) == "string" and table.find(choices, value) ~= nil
end

-- Distance check written on plain numbers so it runs outside Roblox;
-- on Roblox you would compare (a - b).Magnitude instead.
function Validate.withinDistance(ax: number, ay: number, az: number, bx: number, by: number, bz: number, limit: number): boolean
	local dx, dy, dz = ax - bx, ay - by, az - bz
	return dx * dx + dy * dy + dz * dz <= limit * limit
end

return Validate
```

Why each check matters:

- **`NaN`** passes naive checks: `NaN < 0`, `NaN > 100` and `NaN == 5` are all false, so `if amount < 0 or amount > 100 then return end` lets it through. Then `shards -= NaN` makes the player's shards `NaN` forever, and the saved value may fail to save. `value == value` is false only for `NaN`.
- **Infinity** passes `> 0` checks and breaks every sum it touches.
- **Fractions** pass range checks: `1.5` is between 1 and 8 but is not a slot.
- **Huge strings** can exhaust memory or data store limits; invalid UTF-8 can break text rendering and filtering.
- **Typed parameters do not check anything at runtime.** A handler declared `function(player: Player, id: string)` still receives whatever the client sent. Declare remote arguments as `unknown`, and let the checks refine them.

For Roblox types use `typeof`: `typeof(v) == "Vector3"`, then check each component with `finiteNumber`, because a `Vector3` can hold `NaN` too. For instances, check `typeof(v) == "Instance"`, then `v:IsA(...)`, then that it is the instance it should be (for example, a descendant of `workspace.Shops`).

### 9.4 Rate limiting

A client can fire a remote hundreds of times a second. Even a fully validated handler can then waste server time, flood other players with replicated changes or exhaust your data store budget. The tested `RateLimiter` module gives each key (here, each player) a *token bucket*: a burst of `capacity` requests, refilling at `refillPerSecond`:

```lua
--!strict
-- Tested · ReplicatedStorage/Shared/RateLimiter
export type RateLimiter = {
	allow: (self: RateLimiter, key: any) -> boolean,
	forget: (self: RateLimiter, key: any) -> (),
}

type Bucket = { tokens: number, last: number }

local RateLimiter = {}

function RateLimiter.new(capacity: number, refillPerSecond: number, clock: () -> number): RateLimiter
	local buckets: { [any]: Bucket } = {}
	local limiter = {}

	function limiter.allow(_self: RateLimiter, key: any): boolean
		local now = clock()
		local bucket = buckets[key]
		if bucket == nil then
			bucket = { tokens = capacity, last = now }
			buckets[key] = bucket
		end
		local elapsed = now - bucket.last
		bucket.tokens = math.min(capacity, bucket.tokens + elapsed * refillPerSecond)
		bucket.last = now
		if bucket.tokens >= 1 then
			bucket.tokens -= 1
			return true
		end
		return false
	end

	function limiter.forget(_self: RateLimiter, key: any)
		buckets[key] = nil
	end

	return limiter :: RateLimiter
end

return RateLimiter
```

The clock is a parameter so tests can control time; on Roblox you pass `os.clock`. Call `limiter:forget(player)` in `PlayerRemoving`, or the table of buckets grows for the life of the server.

### 9.5 Shard Rush: a safe shop

The shop has one remote, `BuyUpgrade`, a `RemoteFunction` that takes an upgrade id and returns the result. Every decision uses server state; the client sends only the id. `PlayerDataService` is built in Chapter 15; here it is enough to know that `get(player)` returns the player's loaded profile or `nil`, and `markDirty(player)` records that it changed.

```lua
--!strict
-- Studio · ServerScriptService/Services/ShopService
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")

local Remotes = require(ReplicatedStorage.Shared.Remotes)
local Upgrades = require(ReplicatedStorage.Shared.Upgrades)
local RateLimiter = require(ReplicatedStorage.Shared.RateLimiter)
local Validate = require(ReplicatedStorage.Shared.Validate)
local PlayerDataService = require(ServerScriptService.Services.PlayerDataService)

local UPGRADE_IDS = { "Speed", "Magnet" }
local limiter = RateLimiter.new(4, 2, os.clock) -- burst of 4, then 2 per second

local ShopService = {}

type Reply = { ok: boolean, message: string, level: number? }

local function handleBuy(player: Player, rawId: unknown): Reply
	-- 4. Rate: cheap to check, so check it first.
	if not limiter:allow(player) then
		return { ok = false, message = "Slow down" }
	end
	-- 1 and 2. Type and range.
	if not Validate.oneOf(rawId, UPGRADE_IDS) then
		return { ok = false, message = "Unknown upgrade" }
	end
	local id = rawId :: Upgrades.UpgradeId
	-- 3. Possibility, using only server state.
	local profile = PlayerDataService.get(player)
	if profile == nil then
		return { ok = false, message = "Your data is still loading" }
	end
	local level = profile.upgrades[id]
	local result = Upgrades.check(id, level, profile.shards)
	if not result.ok then
		return { ok = false, message = result.reason }
	end
	-- Apply. No yield between the check and the change, so nothing can interleave.
	profile.shards -= result.cost
	profile.upgrades[id] = level + 1
	PlayerDataService.markDirty(player)
	return { ok = true, message = `Bought {Upgrades.Definitions[id].displayName}`, level = level + 1 }
end

function ShopService.start()
	Remotes.BuyUpgrade.OnServerInvoke = handleBuy
	Players.PlayerRemoving:Connect(function(player)
		limiter:forget(player)
	end)
end

return ShopService
```

Note the comment about yielding. Between checking that the player has enough shards and subtracting them, the handler must not yield. If it did (say, to save the profile), a second request could run in the gap, pass the same check against the same balance, and the player would buy two levels for the price of one. Keep check-then-act sequences free of yields, or guard them with a per-player lock.

The client can show the same `Upgrades.check` result before the player clicks, to grey out a button they cannot afford. That is presentation, not security: the server checks again whatever the client thinks.

### 9.6 Movement sanity checks

The client controls its character's position. A cheater can teleport onto shards or run at ten times the speed they paid for. The server cannot prevent the movement, but it can notice it and undo it. A simple guard records each character's position several times a second and compares the distance moved with the most the player could have moved:

```lua
--!strict
-- Studio · ServerScriptService/Services/MovementGuard
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local MovementGuard = {}

local CHECK_INTERVAL = 0.25
local TOLERANCE = 1.5      -- allow 50% over the expected maximum, for lag and slopes
local FALL_ALLOWANCE = 60  -- studs per second of downward speed allowed while falling

type Track = { position: Vector3, time: number, strikes: number }
local tracks: { [Player]: Track } = {}
local accumulated = 0

local function check(player: Player, root: BasePart, humanoid: Humanoid, now: number)
	local track = tracks[player]
	if track == nil then
		tracks[player] = { position = root.Position, time = now, strikes = 0 }
		return
	end
	local elapsed = now - track.time
	local delta = root.Position - track.position
	local horizontal = Vector3.new(delta.X, 0, delta.Z).Magnitude
	local maxHorizontal = humanoid.WalkSpeed * elapsed * TOLERANCE + 2
	local maxRise = humanoid.JumpPower * elapsed * TOLERANCE + 4
	local tooFar = horizontal > maxHorizontal or delta.Y > maxRise or -delta.Y > FALL_ALLOWANCE * elapsed + 50

	if tooFar then
		track.strikes += 1
		-- Put them back where they last were legitimately, rather than punishing.
		root.AssemblyLinearVelocity = Vector3.zero
		root.CFrame = CFrame.new(track.position)
		if track.strikes >= 10 then
			warn(`{player.Name} failed movement checks repeatedly`)
		end
	else
		track.position = root.Position
		track.strikes = math.max(0, track.strikes - 0.1) -- forgive slowly
	end
	track.time = now
end

function MovementGuard.start()
	RunService.Heartbeat:Connect(function(deltaTime)
		accumulated += deltaTime
		if accumulated < CHECK_INTERVAL then
			return
		end
		accumulated = 0
		local now = os.clock()
		for _, player in Players:GetPlayers() do
			local character = player.Character
			local root = character and character:FindFirstChild("HumanoidRootPart")
			local humanoid = character and character:FindFirstChildOfClass("Humanoid")
			if root and root:IsA("BasePart") and humanoid then
				check(player, root, humanoid, now)
			end
		end
	end)
	Players.PlayerRemoving:Connect(function(player)
		tracks[player] = nil
	end)
	Players.PlayerAdded:Connect(function(player)
		player.CharacterAdded:Connect(function()
			tracks[player] = nil -- a fresh spawn is a legitimate teleport
		end)
	end)
end

-- Call this whenever the server itself teleports a player, so the guard does not flag it.
function MovementGuard.forgive(player: Player)
	tracks[player] = nil
end

return MovementGuard
```

Real guards grow more cases: vehicles, launch pads, the server's own teleports (hence `forgive`), knockback, and `JumpHeight` instead of `JumpPower` if your place uses it. The principles stay: compare against what is physically possible with generous tolerance, correct rather than punish, and count repeated failures before taking stronger action.

`WalkSpeed` and `JumpPower` are read from the server's copy of the humanoid, which the server set from the player's upgrades. If the client changes its own `WalkSpeed`, the server's value does not change, so the check uses the speed the player actually earned.

### 9.7 Hits, damage and reported aims

Combat is the hardest case, because aim is something only the client knows. The standard approach:

1. The client fires a weapon, shows the effect at once, and sends the server what it aimed at: the origin and direction, or the target it believes it hit.
2. The server checks that the weapon is equipped and off cooldown, that the origin is near the character's head, that the target is alive and within the weapon's range, and that nothing solid lies between them (its own raycast, Chapter 10).
3. Only then does the server apply damage.

The client's effect may occasionally show a hit the server refuses. That small mismatch is the price of not letting clients decide damage.

### 9.8 Secrets and other leaks

- **Never put secrets in replicated places.** API keys, webhook URLs, admin user lists and moderation thresholds belong on the server. For keys used with `HttpService`, use the experience's secrets store (`HttpService:GetSecret`), configured in the Creator Hub, rather than a string in a script.
- **Never trust client-side checks.** A client script that hides the admin panel from non-admins does not protect the panel's remotes. Check permissions in the server handler.
- **Watch for backdoors.** Free models can contain scripts that `require` a module by asset ID, giving someone else control of your servers. Keep `LoadStringEnabled` off, search your place for `require(` with a number, and audit plugins.
- **Filter user text.** Any text one player writes that others will see (pet names, signs, custom messages) must go through `TextService:FilterStringAsync` on the server before display. Roblox's chat filters its own messages; your text features are your job. Chapter 21 shows the code.

### 9.9 Shard Rush: wiring the defences

Add `MovementGuard` and `ShopService` to `ServerScriptService/Services`, and put `Validate` and `RateLimiter` in `ReplicatedStorage/Shared` (they are harmless for clients to read, and the client can use `Validate` for friendly input checks). The pickup loop from Chapter 8 already uses server positions; with the movement guard correcting teleports, a cheater who teleports onto a shard is snapped back before the next pickup check most of the time. Tighten this further by having `ShardService` skip players whose `MovementGuard` track has recent strikes. That is Exercise 3.

### 9.10 A catalogue of common exploits

Knowing what attackers actually do helps you check the right things. The usual suspects in Roblox games, and the defence for each:

| Exploit | How it works | Defence |
| --- | --- | --- |
| **Remote spam** | Firing a remote thousands of times a second | Rate limits per player per remote (section 9.4) |
| **Argument injection** | Sending `NaN`, negative numbers, huge strings, wrong types, other players' instances | Type, range and ownership checks (section 9.3) |
| **Reward remotes** | Calling `GiveCoins(1e9)` or `CompleteQuest()` directly | Never have remotes that grant results; the server detects achievements itself |
| **Teleport and speed** | Moving the character impossibly fast or far | Movement guard (section 9.6); validate distance for every interaction |
| **Noclip** | Moving through walls | Raycast between last good position and the new one for important barriers; server-side checks at doors and zones |
| **Fly** | Staying airborne | Track time in the air versus jump allowance; check ground below periodically |
| **Auto-farm** | Scripts that trigger prompts or collect continuously | Distance checks on prompts, cooldowns, server-side pacing; accept that automation of legitimate actions is hard to stop and design rewards so it is not hugely profitable |
| **Duplication** | Exploiting a yield between check and change, or a save race | No yields between check and act; session locking; idempotent purchases |
| **Unlocked interface** | Opening admin or paid menus on the client | Every server handler checks permission and ownership |
| **Reading secrets** | Decompiling client code and `ReplicatedStorage` | Keep secrets and anti-cheat details on the server |
| **Local destruction** | Deleting their own copy of walls or killbricks | Server-side checks for zones and damage; what the client deletes only matters to the client |

### 9.11 Detecting, logging and acting

Validation silently refuses bad requests. Sometimes you also want to know who is trying:

- **Count, do not kick, on first failure.** Keep a per-player tally of failed checks by kind. Lag and bugs cause occasional failures for honest players.
- **Log patterns.** "Player 123 failed `BuyUpgrade` type checks 400 times in a minute" is evidence; a single failure is noise.
- **Escalate gradually.** Ignore, then kick with a neutral message, then (for clear, repeated cheating) ban with `Players:BanAsync` (Chapter 21). Keep the evidence with the ban's private reason.
- **Do not reveal your checks.** Error messages to suspected cheaters should be generic. Telling them "speed check failed at 1.6x" tells them to try 1.4x.

A small strike counter keeps this consistent across services:

```lua
--!strict
-- Studio · ServerScriptService/Services/Strikes
local Players = game:GetService("Players")

local Strikes = {}
local counts: { [Player]: { [string]: number } } = {}

local THRESHOLD = 50 -- strikes of one kind before we act

function Strikes.add(player: Player, kind: string)
	local byKind = counts[player] or {}
	counts[player] = byKind
	byKind[kind] = (byKind[kind] or 0) + 1
	if byKind[kind] == THRESHOLD then
		warn(`[Strikes] {player.UserId} reached {THRESHOLD} strikes for {kind}`)
		-- Decide your policy here: log only, kick, or flag for review.
	end
end

function Strikes.start()
	Players.PlayerRemoving:Connect(function(player)
		counts[player] = nil
	end)
end

return Strikes
```

Handlers call `Strikes.add(player, "BuyUpgrade:type")` on each failed check. The threshold is per kind, so a laggy player failing an occasional distance check is not lumped in with someone spamming bad arguments.

### 9.12 A security review checklist

Before each release, walk through every remote and every server entry point:

- [ ] Every argument is declared `unknown` and checked for type, range and possibility.
- [ ] Every remote has a rate limit appropriate to how often a human could trigger it.
- [ ] No remote accepts a result (an amount, a level, a position to set) instead of an intent.
- [ ] No yield sits between a check and the change it guards.
- [ ] Every purchase is granted through receipts, once.
- [ ] Every player-written text is filtered before others see it.
- [ ] No secrets or anti-cheat thresholds sit in replicated containers.
- [ ] Admin commands check the caller's `UserId` or group rank on the server.
- [ ] Every table keyed by player is cleared on `PlayerRemoving`.

### Exercises

1. Write a server handler for a remote `EquipSkin(skinName)` where players may equip only skins they own (`profile.ownedSkins` is a set of names). Apply all four questions from section 9.2.
2. A handler checks `if typeof(position) ~= "Vector3" then return end` and then uses `position` as a spawn point for a player's pet. What is still missing?
3. Add a function `MovementGuard.isSuspicious(player): boolean` that returns true if the player has two or more strikes, and use it in `ShardService` to skip collection for suspicious players.
4. Find the bug: a `TradeService` checks that both players own the traded items, then calls `DataStore:UpdateAsync` to save, then removes the items from one inventory and adds them to the other. Explain the exploit and fix it.
5. List what an exploiter could do with a `RemoteFunction` the server uses to ask clients "what is your graphics quality?" with `InvokeClient`, and redesign it.
6. Add `Strikes.add` calls to `ShopService.handleBuy` for each kind of failed check. Which failures should *not* count as strikes, because honest players hit them?
7. Write a noclip check for one important barrier, the wall around a VIP room: every check interval, raycast from the player's last good position to their current one, and if the ray hits the wall, move them back. What false positives can happen?
8. A teammate proposes hiding the shop remote's name by generating it randomly at server start. Explain why this adds no security.

## Chapter 10: Parts, physics, constraints and raycasting

Roblox's world is made of parts simulated by a built-in physics engine. This chapter covers the maths of positions and rotations (`Vector3` and `CFrame`), how the engine groups parts into assemblies and who simulates them, constraints that join and drive parts, collision groups, and the spatial queries (raycasts and overlap tests) that game logic uses constantly.

### 10.1 Parts

`BasePart` is the parent class of everything physical: `Part` (blocks, balls, cylinders, wedges), `MeshPart` (imported 3D models), `UnionOperation` (solid-modelled shapes), `TrussPart` and others. Their most-used properties:

| Property | Meaning |
| --- | --- |
| `Size` | Dimensions in studs (`Vector3`). One stud is about 28 cm, by Roblox's convention for avatars. |
| `Position`, `Orientation` | Where the centre is, and its rotation in degrees. Convenient to read; set `CFrame` instead when you set both. |
| `CFrame` | Position and rotation together (section 10.2). |
| `Anchored` | If true, physics never moves the part. Floors, walls and most decoration are anchored. |
| `CanCollide` | Whether other parts bump into it. |
| `CanTouch` | Whether `Touched` events fire for it. |
| `CanQuery` | Whether raycasts and spatial queries see it. |
| `Massless`, `CustomPhysicalProperties` | Mass and material physics (density, friction, elasticity). |
| `Transparency`, `Color`, `Material`, `Reflectance` | Appearance. |
| `AssemblyLinearVelocity`, `AssemblyAngularVelocity` | Velocity of the part's whole assembly. |

Turning off `CanCollide`, `CanTouch` and `CanQuery` on parts that need none of them (decoration, invisible markers) saves the engine work.

### 10.2 Vector3 and CFrame

`Vector3` is an immutable 3D vector with the usual operators (`+`, `-`, `*` by a number or another vector, `/`) and properties `X`, `Y`, `Z`, `Magnitude` and `Unit` (the vector scaled to length 1). `Vector3.zero`, `Vector3.one`, `Vector3.xAxis`, `yAxis`, `zAxis` are constants. Methods include `Dot`, `Cross`, `Lerp`, `Max`, `Min`, `Abs` and `FuzzyEq`.

`CFrame` ("coordinate frame") holds a position and a rotation. It is how you place and orient things:

```lua
-- Studio · CFrame basics
local part = workspace:WaitForChild("Arena"):WaitForChild("Floor") :: BasePart

local a = CFrame.new(0, 10, 0)                         -- position only
local b = CFrame.new(0, 10, 0) * CFrame.Angles(0, math.rad(45), 0) -- then turned 45 degrees
local c = CFrame.lookAt(Vector3.new(0, 5, 0), Vector3.new(10, 5, 10)) -- at a point, facing another

print(b.Position, b.LookVector, b.RightVector, b.UpVector)

-- Multiplying CFrames composes them: "start at a, then move by b in a's own frame".
local inFront = part.CFrame * CFrame.new(0, 0, -5)    -- 5 studs in front of the part (-Z is forward)

-- Converting between world space and a part's local space.
local localOffset = part.CFrame:PointToObjectSpace(Vector3.new(3, 4, 5))
local backToWorld = part.CFrame:PointToWorldSpace(localOffset)
```

The rule to remember: `A * B` means "apply `B` relative to `A`". Order matters: `CFrame.new(0, 0, -5) * CFrame.Angles(0, math.rad(90), 0)` moves then turns; reversed, it turns then moves along the turned axis. In Roblox, a part's *forward* is its negative Z axis (`LookVector`).

For a model, use `model:GetPivot()` and `model:PivotTo(cframe)` rather than moving its parts one by one.

### 10.3 Assemblies, welds and the simulation

Parts joined by rigid joints form an *assembly* that moves as one body. A `WeldConstraint` between two parts joins them rigidly where they currently are:

```lua
-- Studio · welding a handle to a blade
local function weld(a: BasePart, b: BasePart)
	local constraint = Instance.new("WeldConstraint")
	constraint.Part0 = a
	constraint.Part1 = b
	constraint.Parent = a
end
```

An assembly with any anchored part does not move. Characters are assemblies of body parts joined by `Motor6D` joints, which animations drive (Chapter 14).

The engine simulates at a fixed internal rate and interpolates for rendering. Script code that moves parts by setting `CFrame` every frame works for anchored parts but fights the physics engine for unanchored ones. To move an unanchored body, apply forces and velocities through constraints (section 10.5) or set its velocity, and let physics do the rest.

### 10.4 Network ownership

To keep physics responsive, Roblox splits the simulation between server and clients. Each unanchored assembly has a *network owner* that simulates it and sends its state to everyone else:

- A player's character is owned by that player's client.
- Other unanchored assemblies are, by default, owned automatically: usually by the client of the nearest player, so things that player pushes react without delay, otherwise by the server.

The owner can move the assembly however it likes, which is a cheating route (Chapter 9). For anything gameplay-critical, such as a ball in a sports game, a vehicle in a race or a door that blocks a path, decide the owner yourself on the server:

```lua
-- Studio · server keeps ownership of a critical part
local ball = workspace:WaitForChild("Ball") :: BasePart
ball:SetNetworkOwner(nil)        -- nil means the server
-- ball:SetNetworkOwnershipAuto() would hand control back to the engine
```

A player-driven vehicle is usually given to its driver with `seat:SetNetworkOwner(player)` (on its root part) while they drive, then back to the server. The trade-off is always latency versus authority.

### 10.5 Constraints

Constraints connect parts through `Attachment`s and let the physics engine do the work. Some useful ones:

| Constraint | Effect |
| --- | --- |
| `WeldConstraint` | Rigid joint (no attachments needed). |
| `HingeConstraint` | Rotation about one axis: doors, wheels. Can act as a motor or servo. |
| `PrismaticConstraint` | Sliding along one axis: lifts, sliding doors. |
| `RopeConstraint`, `SpringConstraint`, `RodConstraint` | Flexible links. |
| `AlignPosition`, `AlignOrientation` | Pull a part towards a target position or rotation: floating platforms, carried objects. |
| `LinearVelocity`, `AngularVelocity` | Drive a part at a set velocity. |
| `VectorForce`, `Torque` | Apply a constant force or torque. |

A launch pad that flings players upward needs no constraint at all: set the assembly's velocity once, on the owner of the character. Because characters are owned by their clients, setting a character's velocity on the server may be overwritten by the client a moment later; the reliable pattern is to apply it on the client, from a client controller that listens for the pad touch. Exercise 3 builds it.

### 10.6 Collision groups

Collision groups decide which sets of parts collide with which. Register groups on the server, set which pairs collide, and assign parts by name:

```lua
-- Studio · ServerScriptService/Services/CollisionSetup
local PhysicsService = game:GetService("PhysicsService")

local CollisionSetup = {}

function CollisionSetup.init()
	PhysicsService:RegisterCollisionGroup("Shards")
	PhysicsService:RegisterCollisionGroup("Players")
	PhysicsService:CollisionGroupSetCollidable("Shards", "Players", false)
	PhysicsService:CollisionGroupSetCollidable("Shards", "Shards", false)
end

function CollisionSetup.putInGroup(model: Instance, group: string)
	for _, descendant in model:GetDescendants() do
		if descendant:IsA("BasePart") then
			descendant.CollisionGroup = group
		end
	end
end

return CollisionSetup
```

Studio's **Collision Groups** editor (Model tab) sets the same thing visually. Groups are the clean way to let players walk through each other, keep projectiles from hitting their shooter, or stop pets from jostling their owners.

### 10.7 Raycasting

A *raycast* traces a line from an origin in a direction and reports the first part it hits. It is the workhorse of gameplay code: line of sight, weapon hits, ground detection, placing objects on surfaces.

```lua
--!strict
-- Studio · ground detection with a raycast
local function groundBelow(position: Vector3, ignore: { Instance }): (Vector3?, Vector3?)
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = ignore
	params.IgnoreWater = true

	local result = workspace:Raycast(position, Vector3.new(0, -100, 0), params)
	if result then
		return result.Position, result.Normal
	end
	return nil, nil
end
```

The direction's length is the ray's length: `Vector3.new(0, -100, 0)` looks 100 studs down. A `RaycastResult` has `Instance` (the part hit), `Position`, `Normal` (the surface direction at the hit), `Material` and `Distance`. If nothing is hit, `Raycast` returns `nil`.

`RaycastParams` controls what counts: `FilterType` is `Exclude` (ignore the listed instances and their descendants) or `Include` (consider only them); `CollisionGroup` limits hits to parts that collide with that group; `RespectCanCollide` skips non-colliding parts. Create the params once and reuse them rather than building new ones for every ray.

Thicker queries test a shape along a path: `workspace:Blockcast(cframe, size, direction, params)`, `workspace:Spherecast(position, radius, direction, params)` and `workspace:Shapecast(part, direction, params)`. They suit melee swings and projectiles with size.

### 10.8 Overlap queries and Touched

To ask "what is in this region right now", use overlap queries with `OverlapParams`:

- `workspace:GetPartBoundsInRadius(position, radius, params)`: parts whose bounding boxes touch a sphere. Fast and approximate; Shard Rush's pickups use it.
- `workspace:GetPartBoundsInBox(cframe, size, params)`: the same for a box.
- `workspace:GetPartsInPart(part, params)`: parts that truly overlap a part's geometry. Exact and slower.

`Touched` is event-based: it fires when physics detects contact. It is convenient for simple things, but it fires many times per contact, only for physically simulated contact (two anchored parts never touch), and is computed by whichever machine owns the moving part, so a client can produce touches for its own character. Prefer overlap queries on the server for anything worth cheating at.

### 10.9 Shard Rush: placing and animating shards

Two improvements. First, shards should sit on whatever is below them, so the arena can have ramps and platforms. The spawner raycasts down from above a random point and places the shard just above the hit:

```lua
--!strict
-- Studio · ShardSpawner: placing on the ground (replaces randomFloorPoint's use)
local floor = workspace:WaitForChild("Arena"):WaitForChild("Floor") :: BasePart
local shardFolder = workspace:WaitForChild("Shards")
local rng = Random.new()

local groundParams = RaycastParams.new()
groundParams.FilterType = Enum.RaycastFilterType.Exclude
groundParams.FilterDescendantsInstances = { shardFolder }

local function randomSpawnCFrame(): CFrame?
	local half = floor.Size / 2 - Vector3.new(4, 0, 4)
	local local2D = Vector3.new(rng:NextNumber(-half.X, half.X), 0, rng:NextNumber(-half.Z, half.Z))
	-- PointToWorldSpace handles a rotated floor correctly.
	local above = floor.CFrame:PointToWorldSpace(local2D) + Vector3.new(0, 50, 0)
	local result = workspace:Raycast(above, Vector3.new(0, -100, 0), groundParams)
	if result == nil or result.Normal.Y < 0.7 then
		return nil -- nothing below, or too steep to stand a shard on
	end
	return CFrame.new(result.Position + Vector3.new(0, 2, 0))
end
```

`result.Normal.Y < 0.7` rejects surfaces steeper than about 45 degrees (the normal of flat ground points straight up, `Y = 1`). The spawner calls this and simply tries again next time if it returns `nil`.

Second, shards should bob and spin. Doing it on the server would replicate a position change for every shard every frame to every client: wasted bandwidth for a purely visual effect. Instead, each client animates its own copy. The server places shards; a client controller moves their visuals locally:

```lua
--!strict
-- Studio · ReplicatedStorage/Controllers/ShardVisuals
local CollectionService = game:GetService("CollectionService")
local RunService = game:GetService("RunService")

local ShardVisuals = {}

type Entry = { model: Model, base: CFrame, phase: number }
local entries: { [Model]: Entry } = {}

local function add(instance: Instance)
	if instance:IsA("Model") and instance.PrimaryPart then
		entries[instance] = { model = instance, base = instance:GetPivot(), phase = math.random() * math.pi * 2 }
	end
end

local function remove(instance: Instance)
	if instance:IsA("Model") then
		entries[instance] = nil
	end
end

function ShardVisuals.start()
	for _, shard in CollectionService:GetTagged("Shard") do
		add(shard)
	end
	CollectionService:GetInstanceAddedSignal("Shard"):Connect(add)
	CollectionService:GetInstanceRemovedSignal("Shard"):Connect(remove)

	RunService.PreRender:Connect(function()
		local t = os.clock()
		for model, entry in entries do
			local bob = math.sin(t * 2 + entry.phase) * 0.5
			local spin = CFrame.Angles(0, t * 1.5 + entry.phase, 0)
			model:PivotTo(entry.base * CFrame.new(0, bob, 0) * spin)
		end
	end)
end

return ShardVisuals
```

The client's changes stay local, so the server's copy keeps its original position and the server's pickup checks use it. Because the bob is only half a stud, the difference does not matter. `GetInstanceRemovedSignal` fires when a tagged instance leaves the data model, including when the server destroys a collected shard and that removal replicates, and when streaming removes a distant shard (Chapter 18).

### 10.10 Projectiles

Fast projectiles (bullets, arrows, thrown shards) are rarely physical parts: a part moving hundreds of studs per second can pass through thin walls between physics steps, and replicating its position is expensive. The standard technique is a *raycast projectile*: each frame, advance the projectile along its path by `velocity × deltaTime` (plus gravity), and raycast the segment it covered this frame. A hit anywhere on the segment is a hit. The visual is a separate, purely cosmetic part or beam drawn on each client.

```lua
--!strict
-- Studio · a raycast projectile step (runs on the server for authority)
local RunService = game:GetService("RunService")

local GRAVITY = Vector3.new(0, -workspace.Gravity, 0)

local function fire(origin: Vector3, velocity: Vector3, ignore: { Instance }, onHit: (RaycastResult) -> ())
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = ignore

	local position, v = origin, velocity
	local travelled, maxDistance = 0, 500
	local connection
	connection = RunService.Heartbeat:Connect(function(dt)
		local step = v * dt + GRAVITY * (0.5 * dt * dt)
		local result = workspace:Raycast(position, step, params)
		if result then
			connection:Disconnect()
			onHit(result)
			return
		end
		position += step
		v += GRAVITY * dt
		travelled += step.Magnitude
		if travelled > maxDistance then
			connection:Disconnect()
		end
	end)
end
```

For many projectiles, keep them in one list updated by a single `Heartbeat` connection rather than one connection each (Chapter 18). Community modules such as FastCast package this technique with extras (piercing, visual caching); the idea underneath is exactly this.

The usual multiplayer split: the client fires and simulates its own projectile at once for responsiveness and draws it; it tells the server the origin and direction; the server checks the origin is near the shooter and the fire rate is legal, simulates its own authoritative projectile, and applies any damage (Chapter 9's section on hits). Other clients receive "a projectile was fired from A in direction B" and draw their own cosmetic copy.

### 10.11 Explosions, forces and knockback

- **`Explosion`** instances push parts and break joints within `BlastRadius`. Set `DestroyJointRadiusPercent = 0` and handle damage yourself with the `Hit` event if you do not want characters to fall apart.
- **Knockback** on a character means changing its velocity on the machine that owns it, which is the victim's own client: the server fires that client with the impulse to apply. The server cannot take ownership of a player's character, so the client-applied impulse is the standard answer, and the server's movement guard must allow for it.
- **`ApplyImpulse`** on a part (`part:ApplyImpulse(vector)`) adds momentum to its assembly, on the machine that owns it. Use it for one-off kicks to loose objects.

### 10.12 Common mistakes

- **Moving unanchored parts by setting `CFrame` every frame.** It fights the physics engine and jitters. Use constraints or velocities, or anchor the part.
- **Setting a character's velocity on the server.** The owning client overwrites it. Apply character impulses on the client.
- **Creating new `RaycastParams` for every ray.** Create once, update the filter when needed.
- **Raycasting with a unit direction.** `workspace:Raycast(origin, direction.Unit)` looks only one stud ahead. Multiply by the length you want.
- **Forgetting `CanQuery`.** Parts with `CanQuery = false` are invisible to raycasts and spatial queries, which is easy to set by accident when optimising.
- **Leaving gameplay-critical objects under automatic network ownership.** Decide the owner yourself.

### Exercises

1. Write `placeInFrontOf(model: Model, character: Model, distance: number)` that pivots `model` to stand `distance` studs in front of the character's `HumanoidRootPart`, facing the same way.
2. Write a line-of-sight check `canSee(from: Vector3, to: Vector3, ignore: {Instance}): boolean` with one raycast. What should happen if the ray hits the target itself?
3. Build a launch pad: a part tagged `LaunchPad` with a `Power` attribute. When the local player's character touches it, a client controller sets the character's `HumanoidRootPart.AssemblyLinearVelocity` upward by `Power`. Explain why this runs on the client, and what the server's movement guard from Chapter 9 must allow for.
4. Make players unable to collide with each other using collision groups. Characters respawn with new parts, so hook `CharacterAdded` and handle parts added later.
5. Explain why `GetPartBoundsInRadius` can report a part that is not truly within the radius, and when that would matter.
6. Using the projectile step above, make a "shard sling": the server fires a small projectile from a turret at the nearest player every five seconds, and when it hits a character, knocks 2 shards off that player's unsaved round score. Which parts run on the server and which on the client?
7. Write `predictLanding(origin: Vector3, velocity: Vector3): Vector3?` that steps a projectile under gravity in 0.05-second steps with raycasts and returns where it would land, or `nil` after 5 seconds. Use it on the client to draw a dotted aiming arc.

## Chapter 11: Players, characters and input

Players are the heart of every Roblox game, and each one arrives with an avatar, a device and a preferred way to play. This chapter covers the `Player` object and its life cycle, characters and humanoids, and input across keyboard, touch and gamepad, including Roblox's newer Input Action System and the ready-made `ProximityPrompt`.

### 11.1 The Player object

Each connected person has a `Player` instance under the `Players` service. Its useful members:

| Member | Meaning |
| --- | --- |
| `UserId` | A permanent number identifying the account. Use it as the key for saved data. |
| `Name` | The account's username. Can change (users can rename), so never key data on it. |
| `DisplayName` | The name the player chose to show. Use it in your interface. |
| `Character` | Their current avatar model, or `nil` between lives. |
| `Team` | Their `Team`, if your game uses teams. |
| `PlayerGui`, `Backpack` | Per-player containers for interface and tools. |
| `:Kick(message)` | Disconnects them with a message. |

The join and leave events live on the service: `Players.PlayerAdded` and `Players.PlayerRemoving`. One subtlety catches everyone: a script that connects `PlayerAdded` might start *after* the first player joined (common in Studio, where you join instantly), and that player never triggers the handler. Always handle players already present:

```lua
--!strict
-- Studio · the safe PlayerAdded pattern
local Players = game:GetService("Players")

local function onPlayerAdded(player: Player)
	print(`{player.DisplayName} ({player.UserId}) joined`)
end

Players.PlayerAdded:Connect(onPlayerAdded)
for _, player in Players:GetPlayers() do
	task.spawn(onPlayerAdded, player)
end
```

`task.spawn` keeps one slow handler (say, a data load) from delaying the others.

### 11.2 Characters and humanoids

When a player spawns, Roblox builds their *character*: a `Model` named after them, in `Workspace`, containing body parts, accessories and a `Humanoid`. The `HumanoidRootPart` is the invisible box at the character's centre that physics moves; treat it as the character's position. `player.CharacterAdded` fires on every spawn, `CharacterRemoving` before each removal.

The `Humanoid` object controls movement and health:

| Member | Meaning |
| --- | --- |
| `Health`, `MaxHealth` | Hit points; reaching 0 kills the character. |
| `WalkSpeed` | Studs per second when walking (default 16). |
| `JumpPower` or `JumpHeight` | Jump strength; `UseJumpPower` chooses which one is used. |
| `MoveDirection` | The direction the player is trying to move. |
| `:TakeDamage(amount)` | Reduces health, respecting force fields. |
| `:MoveTo(position)` | Walks towards a point; used for NPCs. |
| `Died` | Fires when health reaches 0. |
| `:GetState()`, `StateChanged` | Running, jumping, freefall, swimming, seated... |

Roblox respawns dead characters automatically after `Players.RespawnTime` seconds. Set `Players.CharacterAutoLoads = false` and call `player:LoadCharacter()` yourself if spawning is part of your game's flow, such as a lobby that waits for the next round.

Character code must expect characters to come and go. Everything you attach to a character (connections, effects, stat changes) is lost at the next spawn, so apply it in `CharacterAdded` each time:

```lua
--!strict
-- Studio · applying stats on every spawn
local Players = game:GetService("Players")

local function onCharacterAdded(character: Model)
	local humanoid = character:WaitForChild("Humanoid") :: Humanoid
	humanoid.WalkSpeed = 20
	humanoid.Died:Once(function()
		print(`{character.Name} was knocked out`)
	end)
end

Players.PlayerAdded:Connect(function(player)
	player.CharacterAdded:Connect(onCharacterAdded)
	if player.Character then
		onCharacterAdded(player.Character)
	end
end)
```

A `WalkSpeed` set on the server replicates to the client that simulates the character, so the server stays in charge of what speed the player has earned (and Chapter 9's movement guard reads the same value).

### 11.3 Leaderstats and teams

Roblox has a built-in leaderboard in the top-right corner. Create a folder named exactly `leaderstats` inside a `Player`, and every `IntValue`, `NumberValue` or `StringValue` inside it becomes a column:

```lua
-- Studio · a leaderstats column
local function addLeaderstats(player: Player): IntValue
	local folder = Instance.new("Folder")
	folder.Name = "leaderstats"
	local shards = Instance.new("IntValue")
	shards.Name = "Shards"
	shards.Value = 0
	shards.Parent = folder
	folder.Parent = player
	return shards
end
```

Values must be set by the server. A client that changes its own leaderstats changes only its own view.

Teams are `Team` instances under the `Teams` service, each with a `TeamColor`. Set `player.Team` to move a player; `SpawnLocation`s with matching `TeamColor` spawn that team. Shard Rush has no teams, but round-based team modes are a common extension.

### 11.4 Reading input: UserInputService

Input is read on the client. `UserInputService` reports raw input from every device:

```lua
--!strict
-- Studio · ReplicatedStorage/Controllers (example) raw key input
local UserInputService = game:GetService("UserInputService")

UserInputService.InputBegan:Connect(function(input: InputObject, gameProcessedEvent: boolean)
	if gameProcessedEvent then
		return -- the player was typing in chat or clicking a button: not for us
	end
	if input.KeyCode == Enum.KeyCode.Q then
		print("Q pressed")
	elseif input.UserInputType == Enum.UserInputType.MouseButton1 then
		print("clicked at", input.Position)
	end
end)
```

Always check `gameProcessedEvent`: without it, pressing Q while typing a chat message triggers your ability. Other useful members: `InputEnded`, `InputChanged` (mouse movement, thumbsticks), `TouchEnabled`, `KeyboardEnabled`, `GamepadEnabled`, `GetLastInputType()` and `LastInputTypeChanged`, which let your interface show the right button hints.

`UserInputService` gives you everything, but you must map keys to actions yourself, handle each device and draw touch buttons for mobile players, who are often the majority of a Roblox game's audience.

### 11.5 The Input Action System

The Input Action System maps *actions* to inputs declaratively, for every device at once. You build it from instances, usually in Studio, in a folder such as `ReplicatedStorage/Inputs`:

- An **`InputContext`** groups actions that are active together, such as `Gameplay` or `Menu`. Its `Enabled` property switches the whole group; `Priority` and `Sink` decide which context wins when two bind the same key.
- An **`InputAction`** is one thing the player can do, such as `Dash`. Its `Type` is `Bool` (pressed or not), `Direction1D`, `Direction2D`, `Direction3D` or `ViewportPosition`.
- An **`InputBinding`** under an action names an input that triggers it: a `KeyCode` such as `Enum.KeyCode.LeftShift` or `Enum.KeyCode.ButtonX`, or a `UIButton` (a `GuiButton` on screen, for touch).

Scripts then listen to the action rather than to keys:

```lua
--!strict
-- Studio · listening to an InputAction
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local dash = ReplicatedStorage:WaitForChild("Inputs"):WaitForChild("Gameplay"):WaitForChild("Dash") :: InputAction

dash.Pressed:Connect(function()
	print("dash!")
end)
```

`Pressed` and `Released` fire for `Bool` actions; `StateChanged` fires for every type with the new value, and for continuous inputs like thumbsticks you call `action:GetState()` each frame. The binding layout lives in data, not code, so adding a gamepad button is a new `InputBinding`, not a code change. Roblox's own default player and camera scripts use the system (controlled by `Workspace.PlayerScriptsUseInputActionSystem`), and the server authority model requires it for simulation inputs.

You can still create the instances from code, which is handy in a module:

```lua
--!strict
-- Studio · building a context, action and bindings in code
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local function makeDashAction(touchButton: GuiButton?): InputAction
	local context = Instance.new("InputContext")
	context.Name = "Gameplay"

	local action = Instance.new("InputAction")
	action.Name = "Dash"
	action.Type = Enum.InputActionType.Bool
	action.Parent = context

	local keyboard = Instance.new("InputBinding")
	keyboard.KeyCode = Enum.KeyCode.LeftShift
	keyboard.Parent = action

	local gamepad = Instance.new("InputBinding")
	gamepad.KeyCode = Enum.KeyCode.ButtonX
	gamepad.Parent = action

	if touchButton then
		local touch = Instance.new("InputBinding")
		touch.UIButton = touchButton
		touch.Parent = action
	end

	context.Parent = ReplicatedStorage:WaitForChild("Inputs")
	return action
end
```

`ContextActionService`, the older action API, still works and you will see it in existing code: `ContextActionService:BindAction(name, handler, createTouchButton, ...inputs)` binds a function to several inputs and can create an on-screen touch button. For new work, prefer the Input Action System.

### 11.6 ProximityPrompt: interaction for free

For "walk up to it and press a key", use a `ProximityPrompt`. Put one inside a part or attachment, set its `ActionText` ("Open shop"), `KeyboardKeyCode`, `GamepadKeyCode`, `HoldDuration` and `MaxActivationDistance`, and Roblox draws the prompt, handles every device including touch, and fires `Triggered(player)` on the server and the client:

```lua
--!strict
-- Studio · a prompt that opens the shop on the client
local Players = game:GetService("Players")

local prompt = workspace:WaitForChild("Arena"):WaitForChild("ShopStand"):WaitForChild("ShopPrompt") :: ProximityPrompt

prompt.Triggered:Connect(function(player: Player)
	if player == Players.LocalPlayer then
		print("open the shop window") -- Chapter 13
	end
end)
```

On the server, `Triggered` is a good place for actions with consequences (opening a door for everyone), because the server checks the player's distance from the prompt before firing it. Still validate anything valuable, as Chapter 9 says.

### 11.7 The camera

Each client has its own camera: `workspace.CurrentCamera`. By default Roblox's player scripts control it, following the character. To take over, set `camera.CameraType = Enum.CameraType.Scriptable` and set `camera.CFrame` yourself, typically in a `RunService:BindToRenderStep` callback or `PreRender`. Set `CameraType` back to `Custom` to return control. Cut-scenes, top-down views and shop close-ups are all done this way. `camera:ViewportPointToRay(x, y)` turns a screen point into a world ray, which is how mouse picking works.

### 11.8 Shard Rush: speed from upgrades, and a dash

Apply the Speed upgrade on the server at every spawn. `PlayerDataService` (Chapter 15) owns profiles; this hook lives there or in a small `CharacterService`:

```lua
--!strict
-- Studio · ServerScriptService/Services/CharacterService
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")

local Upgrades = require(ReplicatedStorage.Shared.Upgrades)
local PlayerDataService = require(ServerScriptService.Services.PlayerDataService)

local CharacterService = {}

function CharacterService.applyStats(player: Player)
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	local profile = PlayerDataService.get(player)
	if humanoid and profile then
		humanoid.WalkSpeed = Upgrades.walkSpeedFor(profile.upgrades.Speed)
	end
end

function CharacterService.start()
	local function hook(player: Player)
		player.CharacterAdded:Connect(function(character)
			character:WaitForChild("Humanoid")
			CharacterService.applyStats(player)
		end)
		if player.Character then
			CharacterService.applyStats(player)
		end
	end
	Players.PlayerAdded:Connect(hook)
	for _, player in Players:GetPlayers() do
		hook(player)
	end
end

return CharacterService
```

`ShopService` should call `CharacterService.applyStats(player)` after a successful Speed purchase so the new speed takes effect at once (Exercise 2).

The dash is a short burst forward. Movement is the client's job (it owns the character), but the cooldown is a rule, so the server enforces it. The client asks; the server checks the cooldown, tells the movement guard to expect a burst, and replies; the client then applies the impulse:

```lua
--!strict
-- Studio · ReplicatedStorage/Controllers/DashController
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Remotes = require(ReplicatedStorage.Shared.Remotes)

local DashController = {}
local DASH_SPEED = 60

function DashController.start()
	local action = ReplicatedStorage:WaitForChild("Inputs"):WaitForChild("Gameplay"):WaitForChild("Dash") :: InputAction
	local requestDash = (Remotes :: any).RequestDash :: RemoteFunction

	action.Pressed:Connect(function()
		local character = Players.LocalPlayer.Character
		local root = character and character:FindFirstChild("HumanoidRootPart")
		local humanoid = character and character:FindFirstChildOfClass("Humanoid")
		if not (root and root:IsA("BasePart") and humanoid) then
			return
		end
		local allowed = requestDash:InvokeServer()
		if allowed == true then
			local direction = if humanoid.MoveDirection.Magnitude > 0.1
				then humanoid.MoveDirection
				else root.CFrame.LookVector
			root.AssemblyLinearVelocity = direction.Unit * DASH_SPEED + Vector3.new(0, 5, 0)
		end
	end)
end

return DashController
```

The server side checks a per-player cooldown and grants the movement guard a short allowance (Exercise 4 has you add `MovementGuard.allowBurst`). Add `RequestDash = get("RequestDash", "RemoteFunction") :: RemoteFunction` to the `Remotes` module so the cast through `any` above becomes unnecessary.

The round trip adds latency before the dash starts. Many games instead dash immediately on the client and let the server check afterwards, correcting cheaters through the movement guard. Responsiveness against strictness is a design choice you will make again and again.

### 11.9 Designing for every device

On many Roblox games, most players are on phones. Design for touch first, then make sure keyboard and gamepad feel natural:

- **Touch.** Roblox's default touch controls (a thumbstick and jump button) handle movement. Put your own buttons where thumbs rest (lower corners), at least about 44 points across, and never over the thumbstick. The Input Action System's `UIButton` bindings (section 11.5) connect an on-screen button to the same action a key triggers.
- **Gamepad.** Every action needs a button; every menu must be navigable with the D-pad (Chapter 13). Show button hints with `UserInputService:GetStringForKeyCode` or `GetImageForKeyCode`, so players see the right glyph for their controller.
- **Keyboard and mouse.** Offer keys for actions mobile players tap, and do not require precise mouse aiming for basic play.
- **Vibration.** `HapticService` can vibrate supported gamepads and some phones (`HapticService:SetMotor(Enum.UserInputType.Gamepad1, Enum.VibrationMotor.Large, 0.5)`); use it sparingly for big moments, and stop the motor afterwards.
- **Screen size.** Test the Device emulator presets for small phones in landscape. Anything that only fits on a monitor is broken for most of your players.

### 11.10 Characters in depth: R15, R6 and HumanoidDescription

Experiences choose an avatar type in **Game Settings ⟩ Avatar**: R15 (15 body parts, smoother animation, layered clothing) or R6 (6 parts, classic look). Most new games use R15. Character code that names body parts (`LeftLowerLeg`) breaks on R6; prefer `HumanoidRootPart`, `Head` and the `Humanoid`, which both have.

`HumanoidDescription` describes an avatar's body, clothing and accessories. The server can read a player's description with `Players:GetHumanoidDescriptionFromUserIdAsync(userId)`, change it, and apply it with `humanoid:ApplyDescription(description)`: team uniforms, size changes, costumes. Applying descriptions is server-side for player characters and yields while assets load.

### 11.11 Common mistakes

- **Handling only `PlayerAdded`.** Players already in the server when your script starts are missed. Loop over `GetPlayers()` too.
- **Keeping references to an old character.** After respawn, `player.Character` is a new model; cached `humanoid` variables point at the dead one. Re-fetch in `CharacterAdded`.
- **Ignoring `gameProcessedEvent`.** Typing in chat triggers your keybinds.
- **Setting stats on the client.** `WalkSpeed` set by a client script works for that player and teaches you nothing about security; the server must set earned stats.
- **Assuming a keyboard.** Every action needs a touch and a gamepad route.
- **Using deprecated input APIs** such as `Mouse.KeyDown`. Use `UserInputService` or the Input Action System.

### Exercises

1. Write a server script that gives each player a `ForceField` for five seconds every time they spawn.
2. Change `ShopService` (Chapter 9) so that a successful Speed purchase immediately updates the player's walk speed through `CharacterService.applyStats`.
3. Using `UserInputService.LastInputTypeChanged`, write a client function that returns `"keyboard"`, `"gamepad"` or `"touch"` for the player's current device, so the interface can show the right hint.
4. Write the server half of the dash: a `RequestDash` handler that allows one dash per 2 seconds per player and calls `MovementGuard.allowBurst(player, 0.6)`, then add `allowBurst` to the guard so that for that many seconds it permits horizontal speeds up to the dash speed.
5. Build a `ProximityPrompt` on a "drink" fountain that heals a player to full health, on the server, at most once every 30 seconds per player.
6. Add a touch button for the dash: create an `ImageButton` in the HUD on touch devices only (`UserInputService.TouchEnabled`), and bind it to the `Dash` action with an `InputBinding` whose `UIButton` is that button.
7. Write a server function `applyTeamUniform(player: Player, shirtId: number, pantsId: number)` that loads the player's `HumanoidDescription`, sets `Shirt` and `Pants`, and applies it on every spawn. Why must it run on the server?

## Chapter 12: NPCs and pathfinding

Non-player characters fill worlds: shopkeepers, enemies, wandering animals, rival collectors. This chapter covers building an NPC, keeping it under the server's control, moving it with `PathfindingService` around obstacles, and giving it simple decision making. Shard Rush gains **Scavengers**: drones that compete with players for shards, so even a server with one player feels like a race. For deeper AI techniques (behaviour trees, utility AI, steering), see the *Game AI* book in this library.

### 12.1 Building an NPC

The quickest NPC is a character rig. In Studio, the **Avatar** tab's **Rig Builder** inserts a dummy (R15 or R6, blocky or a user's avatar) into Workspace: a `Model` with body parts, `Motor6D` joints, a `HumanoidRootPart` and a `Humanoid`. Move it to `ServerStorage/NPCTemplates` and clone it when needed, as with any template.

Two choices shape the rest:

- **`Humanoid` or `AnimationController`.** A `Humanoid` gives you walking, jumping, health, `MoveTo` and default physics for legs. It is the easy path for anything human-shaped. An `AnimationController` (with an `Animator` inside) plays animations on any rig without humanoid behaviour, and is lighter for creatures, vehicles and drones that you move yourself.
- **Who owns its physics.** An unanchored NPC near a player is, by default, simulated by that player's client (Chapter 10). A cheater could then teleport your NPCs. Give the server ownership:

```lua
-- Studio · server keeps NPC physics
local function claimForServer(npc: Model)
	local root = npc:FindFirstChild("HumanoidRootPart")
	if root and root:IsA("BasePart") then
		root:SetNetworkOwner(nil)
	end
end
```

`SetNetworkOwner` sets ownership for the whole assembly, so calling it on the root part covers the rig. The cost is that NPC movement is simulated on the server and replicated, which is right for anything that matters to gameplay.

NPCs do not animate by themselves. A player's character gets the `Animate` script automatically; an NPC needs a copy. The usual trick is to start a test, copy the `Animate` script from your own character, stop, and paste it into the NPC template. It plays walk and idle animations from the humanoid's movement.

### 12.2 Moving with MoveTo

`Humanoid:MoveTo(position)` walks towards a point in a straight line. `Humanoid.MoveToFinished` fires with `true` when it arrives or `false` if it gave up (a single `MoveTo` stops trying after about eight seconds):

```lua
--!strict
-- Studio · walk to a point and wait
local function walkTo(humanoid: Humanoid, target: Vector3): boolean
	humanoid:MoveTo(target)
	return humanoid.MoveToFinished:Wait()
end
```

Straight lines walk into walls. For anything but open ground, compute a path.

### 12.3 PathfindingService

`PathfindingService` finds a route around obstacles for an agent of a given size:

```lua
--!strict
-- Studio · computing a path
local PathfindingService = game:GetService("PathfindingService")

local path = PathfindingService:CreatePath({
	AgentRadius = 2,       -- how wide the agent is (default 2)
	AgentHeight = 5,       -- how tall (default 5)
	AgentCanJump = true,   -- may the path use jumps (default true)
	AgentCanClimb = false, -- may it climb TrussParts (default false)
	WaypointSpacing = 4,   -- distance between waypoints (default 4)
	Costs = {
		Water = 20,          -- avoid water: 20 times as costly as normal ground
		DangerZone = math.huge, -- never enter regions labelled DangerZone
	},
})

local function computeRoute(from: Vector3, to: Vector3): { PathWaypoint }?
	local ok, err = pcall(function()
		path:ComputeAsync(from, to)
	end)
	if not ok then
		warn("path compute failed:", err)
		return nil
	end
	if path.Status ~= Enum.PathStatus.Success then
		return nil -- no route exists (target unreachable)
	end
	return path:GetWaypoints()
end
```

Each `PathWaypoint` has a `Position`, an `Action` (`Enum.PathWaypointAction.Walk` or `Jump`, among others) and a `Label`, which names special segments such as climbing or custom links.

You can shape paths in the world:

- **`Costs`** keys can be material names (`Water`, `Mud`) or labels you set on **`PathfindingModifier`** instances placed inside parts: a modifier labelled `DangerZone` in a lava region, with cost `math.huge`, makes agents walk around it. A modifier with `PassThrough = true` lets paths go through an obstacle, such as a door the NPC can open.
- **`PathfindingLink`** connects two attachments (across a gap, onto a boat, through a teleporter) with a label your movement code can react to.

Computing a path yields and costs server time. Compute when the target changes, not every frame.

### 12.4 Following a path

The follower walks waypoint to waypoint, jumps where told, and recomputes if something blocks the path ahead. `path.Blocked` fires with the index of the blocked waypoint; recompute only if that is still ahead of the agent:

```lua
--!strict
-- Studio · following waypoints
local function followRoute(humanoid: Humanoid, path: Path, waypoints: { PathWaypoint }, isStillWanted: () -> boolean): boolean
	local blocked = false
	local index = 2 -- waypoint 1 is the starting point
	local connection = path.Blocked:Connect(function(blockedIndex: number)
		if blockedIndex >= index then
			blocked = true
		end
	end)

	local arrived = true
	while index <= #waypoints do
		if blocked or not isStillWanted() then
			arrived = false
			break
		end
		local waypoint = waypoints[index]
		if waypoint.Action == Enum.PathWaypointAction.Jump then
			humanoid.Jump = true
		end
		humanoid:MoveTo(waypoint.Position)
		local reached = humanoid.MoveToFinished:Wait()
		if not reached then
			arrived = false
			break
		end
		index += 1
	end

	connection:Disconnect()
	return arrived
end
```

`isStillWanted` lets the caller abandon the trip (the target shard was collected by someone else). Roblox's documentation also shows a variant that calls `Humanoid:Move` towards each waypoint and checks arrival in a `Heartbeat` handler, which avoids `MoveTo`'s timeout and gives smoother turns; use it when you need fine control.

### 12.5 Deciding what to do

An NPC needs a decision loop: look at the world, choose a goal, act, repeat. For simple characters, a state machine (Chapter 4) is clear and debuggable:

```text
idle ──(shard available)──> seeking ──(arrived)──> collecting ──> idle
  ^                            │
  └────(target gone/stuck)─────┘
```

Two problems appear as soon as there are several NPCs:

- **Everyone chases the same target.** Keep a *claims* table: when an NPC picks a shard, it claims it, and others skip claimed shards.
- **Everyone thinks at once.** Twenty NPCs computing paths in the same frame cause a spike. Give each NPC a random offset for its think timer, so work spreads across frames.

Choosing "the nearest unclaimed shard within range" is pure logic, so it lives in the tested `Nearest` module, written on plain `{x, y, z}` tables so it runs outside Roblox:

```lua
--!strict
-- Nearest: pick the closest candidate to a point, optionally within a radius,
-- skipping candidates already claimed. Used by Scavenger NPCs to choose a shard.
-- Positions are plain {x, y, z} tables so the module runs outside Roblox.

export type Point = { x: number, y: number, z: number }
export type Candidate<T> = { item: T, position: Point }

local Nearest = {}

function Nearest.find<T>(origin: Point, candidates: { Candidate<T> }, maxDistance: number?, isClaimed: ((T) -> boolean)?): T?
	local best: T? = nil
	local bestSq = if maxDistance then maxDistance * maxDistance else math.huge
	for _, candidate in candidates do
		if isClaimed and isClaimed(candidate.item) then
			continue
		end
		local dx = candidate.position.x - origin.x
		local dy = candidate.position.y - origin.y
		local dz = candidate.position.z - origin.z
		local sq = dx * dx + dy * dy + dz * dz
		if sq < bestSq or (best == nil and sq <= bestSq) then -- the first of equal candidates wins
			best, bestSq = candidate.item, sq
		end
	end
	return best
end

return Nearest
```

### 12.6 Shard Rush: Scavengers

Scavengers are small hovering drones built on a rig with an `AnimationController` and a `Humanoid` for movement (a humanoid with a simple body works fine; give it `HipHeight` so it floats). The server spawns a few per arena, more when fewer players are present, and they collect shards exactly as players do, through the same rule: a shard is destroyed the moment it is claimed by whoever reaches it.

```lua
--!strict
-- Studio · ServerScriptService/Services/ScavengerService
local PathfindingService = game:GetService("PathfindingService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")

local Nearest = require(ReplicatedStorage.Shared.Nearest)

local shardFolder = workspace:WaitForChild("Shards")
local template = ServerStorage:WaitForChild("NPCTemplates"):WaitForChild("Scavenger") :: Model
local spawnPoint = workspace:WaitForChild("Arena"):WaitForChild("ScavengerSpawn") :: BasePart

local MAX_SCAVENGERS = 4
local SEARCH_RADIUS = 80
local PICKUP_DISTANCE = 4

local ScavengerService = {}

local claims: { [Model]: Model } = {} -- shard -> scavenger that claimed it
local scavengers: { Model } = {}

local function toPoint(v: Vector3): Nearest.Point
	return { x = v.X, y = v.Y, z = v.Z }
end

local function chooseShard(from: Vector3): Model?
	local candidates = {}
	for _, shard in shardFolder:GetChildren() do
		if shard:IsA("Model") and shard.PrimaryPart then
			table.insert(candidates, { item = shard, position = toPoint(shard.PrimaryPart.Position) })
		end
	end
	return Nearest.find(toPoint(from), candidates, SEARCH_RADIUS, function(shard)
		return claims[shard] ~= nil
	end)
end

local function release(npc: Model)
	for shard, owner in claims do
		if owner == npc then
			claims[shard] = nil
		end
	end
end

local function think(npc: Model, humanoid: Humanoid, root: BasePart)
	local shard = chooseShard(root.Position)
	if shard == nil or shard.PrimaryPart == nil then
		task.wait(1)
		return
	end
	claims[shard] = npc
	local path = PathfindingService:CreatePath({ AgentRadius = 1.5, AgentHeight = 4, AgentCanJump = false })
	local ok = pcall(function()
		path:ComputeAsync(root.Position, (shard.PrimaryPart :: BasePart).Position)
	end)
	if ok and path.Status == Enum.PathStatus.Success then
		local waypoints = path:GetWaypoints()
		for i = 2, #waypoints do
			if shard.Parent ~= shardFolder then
				break -- someone else took it
			end
			humanoid:MoveTo(waypoints[i].Position)
			if not humanoid.MoveToFinished:Wait() then
				break
			end
		end
		-- Collect only if it is still there and we are really close.
		local primary = shard.PrimaryPart
		if shard.Parent == shardFolder and primary and (primary.Position - root.Position).Magnitude <= PICKUP_DISTANCE then
			shard:Destroy()
		end
	end
	claims[shard] = nil
end

local function spawnScavenger()
	local npc = template:Clone()
	npc:PivotTo(spawnPoint.CFrame + Vector3.new(math.random(-6, 6), 3, math.random(-6, 6)))
	npc.Parent = workspace
	local humanoid = npc:FindFirstChildOfClass("Humanoid") :: Humanoid
	local root = npc:FindFirstChild("HumanoidRootPart") :: BasePart
	root:SetNetworkOwner(nil)
	table.insert(scavengers, npc)

	task.spawn(function()
		task.wait(math.random() * 2) -- stagger thinking across scavengers
		while npc.Parent ~= nil and humanoid.Health > 0 do
			think(npc, humanoid, root)
			task.wait(0.2)
		end
		release(npc)
	end)
end

local function desiredCount(): number
	-- More scavengers when the server is quiet, none when it is full.
	return math.clamp(MAX_SCAVENGERS - #Players:GetPlayers() + 1, 0, MAX_SCAVENGERS)
end

function ScavengerService.start()
	while true do
		for i = #scavengers, 1, -1 do
			if scavengers[i].Parent == nil then
				table.remove(scavengers, i)
			end
		end
		while #scavengers < desiredCount() do
			spawnScavenger()
		end
		while #scavengers > desiredCount() do
			local npc = table.remove(scavengers) :: Model
			release(npc)
			npc:Destroy()
		end
		task.wait(5)
	end
end

return ScavengerService
```

Notes on the design:

- Scavengers and players share one rule (a shard is gone once destroyed), so there are no races to resolve: whoever's code destroys it first wins, and everyone else sees `shard.Parent ~= shardFolder`.
- Claims stop two scavengers chasing the same shard, but deliberately do not stop players: a player can steal a scavenger's target, which feels fair and fun.
- A new path object per trip is simple. With many NPCs, reuse one `Path` per NPC, and compute paths in parallel actors (Chapter 18) if profiling shows the cost matters.
- The shard spawner and the round service do not know scavengers exist. Shards collected by scavengers fire no `ShardService.collected` signal, because no player earned them.

### 12.7 Making NPCs feel alive

Small touches matter more than clever AI:

- **Face where you are going.** A humanoid turns automatically when walking; a hovering drone with `AutoRotate` off can be turned with `AlignOrientation` towards its target.
- **Pause and look around.** A short random wait between goals reads as thinking.
- **React to players.** A scavenger that zips away when a player comes close, or chases briefly when a player steals its shard, gives the arena personality.
- **Sound and effects on the client.** Drones' hum and pickup sparkles should play on clients, driven by replicated state, not on the server.

### 12.8 Common mistakes

- **Leaving NPC ownership automatic.** Clients then simulate your NPCs, and they jitter or can be manipulated.
- **Computing paths every frame.** Pathfinding is expensive. Recompute on events: a new target, a `Blocked` path, or every few seconds at most.
- **Ignoring `path.Status`.** An unreachable target returns no useful waypoints; check for `Enum.PathStatus.Success`.
- **Waiting forever.** `MoveToFinished:Wait()` returns after `MoveTo`'s timeout, but your loop must still handle a target that vanished or an NPC that died mid-trip.
- **One script per NPC.** As with tagged parts, one service managing all NPCs is easier to debug and cheaper than a script in each.

### Exercises

1. Make a wandering NPC that walks to a random point within 30 studs of its home every few seconds, using pathfinding, and returns home if it wanders more than 60 studs away.
2. Add a `PathfindingModifier` labelled `Lava` to a hazard region and set its cost so Scavengers never path through it. Where do you put the cost?
3. Give each Scavenger a `Carried` attribute that counts collected shards, and show it above the drone with a `BillboardGui` on the client.
4. Change `chooseShard` to prefer higher-value shards: score each shard as `value / (distance + 10)` and pick the best. Write the scoring as a pure function and test it.
5. Measure: with eight Scavengers, wrap `think` in `debug.profilebegin`/`debug.profileend` and find it in the MicroProfiler. Where does most of the time go?

## Chapter 13: User interface

Roblox interface is built from `GuiObject` instances (frames, labels, buttons, images) arranged in screen space or attached to the world. It must work on a 6-inch phone held sideways and a 4K monitor, with touch, mouse and gamepad. This chapter covers the building blocks, layout that scales, and how interface code stays in sync with server state, then builds Shard Rush's HUD and shop.

### 13.1 Where interface lives

| Container | Shows | Typical use |
| --- | --- | --- |
| `ScreenGui` in `PlayerGui` | Flat on the screen | HUD, menus, shop |
| `SurfaceGui` on a part's face | On a surface in the world | Signs, screens, scoreboards |
| `BillboardGui` attached to a part | Always facing the camera, above an object | Name tags, health bars, "+5" pop-ups |

At each spawn, Roblox copies everything in `StarterGui` into the player's `PlayerGui`, unless a `ScreenGui`'s `ResetOnSpawn` is false. For a HUD that should persist across deaths, set `ResetOnSpawn = false`; otherwise your code loses its references every respawn. Many teams build all interface from code in client controllers instead, or clone templates from `ReplicatedStorage`, which keeps the interface's life cycle in their own hands.

Interface is client-side. The server can create a `ScreenGui` inside a player's `PlayerGui`, but changing interface from the server costs replication and lags. Let the server send state; let the client draw it.

### 13.2 The building blocks

| Class | Purpose |
| --- | --- |
| `Frame` | A rectangle; a container for other elements. |
| `TextLabel`, `TextButton`, `TextBox` | Text to read, click or type into. |
| `ImageLabel`, `ImageButton` | Images. |
| `ScrollingFrame` | A container that scrolls. |
| `CanvasGroup` | Groups children so their transparency fades as one. |
| `ViewportFrame` | Renders 3D objects inside the interface: item previews. |

Modifiers change how their parent looks or lays out: `UICorner` (rounded corners), `UIStroke` (outline), `UIGradient`, `UIPadding`, `UIAspectRatioConstraint`, `UISizeConstraint`, `UITextSizeConstraint`, and layouts: `UIListLayout`, `UIGridLayout`, `UITableLayout` and `UIFlexItem` for flexible sizing inside a list layout.

### 13.3 Sizing and positioning with UDim2

Sizes and positions are `UDim2` values with a *scale* part (a fraction of the parent) and an *offset* part (pixels) for each axis: `UDim2.new(xScale, xOffset, yScale, yOffset)`.

- `UDim2.fromScale(0.5, 0.1)`: half the parent's width, a tenth of its height. Scales with the screen.
- `UDim2.fromOffset(200, 50)`: exactly 200 by 50 pixels. Same size everywhere, which means huge on a phone and tiny on a big monitor.
- `AnchorPoint` (a `Vector2`) sets which point of the element its `Position` refers to: `(0.5, 0.5)` is the centre, so `Position = UDim2.fromScale(0.5, 0.5)` centres an element.

Rules that make interfaces work on every screen:

- Size containers with scale, and give them a `UIAspectRatioConstraint` so they keep their shape.
- Keep text readable with `TextScaled` plus a `UITextSizeConstraint` that sets a maximum, or fixed text sizes chosen for phones.
- Respect the *safe area*: phones have notches and rounded corners, and Roblox draws its own buttons at the top. `ScreenGui.ScreenInsets` (`CoreUISafeInsets` by default) keeps your elements clear of them.
- Make touch targets at least about 44 by 44 points: fingers are bigger than cursors.
- Test with Studio's **Device** emulator (Test tab), which previews phone, tablet and console screens.

### 13.4 Buttons and focus

`GuiButton.Activated` fires for a click, a tap or a gamepad press on a selected button, so use it rather than `MouseButton1Click`. Gamepad players move between buttons with the D-pad; set `Selectable = true` (the default for buttons) and use `GuiService.SelectedObject` to choose where focus starts when a menu opens. `NextSelectionUp/Down/Left/Right` override the automatic navigation when it picks badly.

### 13.5 Keeping interface in sync with state

The interface shows server state: shards, upgrade levels, round time. The cleanest flow is one-way:

1. The server owns the state and replicates it, through player attributes, a `leaderstats` value or a remote event.
2. A client controller listens for changes.
3. The controller updates the interface.

Never let the interface be the source of truth. A label that you increment locally when a shard is collected will drift from the server's real count; a label that always shows the replicated value cannot.

Player attributes are a simple replication channel for per-player numbers. The server sets them; every client receives them; the local client listens to its own:

```lua
-- Studio · server side: publish state as attributes
local function publish(player: Player, shards: number, speedLevel: number, magnetLevel: number)
	player:SetAttribute("Shards", shards)
	player:SetAttribute("SpeedLevel", speedLevel)
	player:SetAttribute("MagnetLevel", magnetLevel)
end
```

Attributes on a `Player` are visible to every client, which is fine for a shard count. Information only one player should see (a private inventory, a quest reward that is a surprise) should go through `FireClient` to that player instead.

### 13.6 Shard Rush: the HUD

The HUD shows the shard count with a short "pop" when it changes, and the round timer. It is built in code so the whole thing lives in one module:

```lua
--!strict
-- Studio · ReplicatedStorage/Controllers/HudController
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local localPlayer = Players.LocalPlayer

local HudController = {}

local shardLabel: TextLabel
local timerLabel: TextLabel

local function makeLabel(name: string, position: UDim2, parent: Instance): TextLabel
	local label = Instance.new("TextLabel")
	label.Name = name
	label.AnchorPoint = Vector2.new(0.5, 0)
	label.Position = position
	label.Size = UDim2.fromScale(0.22, 0.08)
	label.BackgroundColor3 = Color3.fromRGB(20, 24, 40)
	label.BackgroundTransparency = 0.25
	label.TextColor3 = Color3.new(1, 1, 1)
	label.Font = Enum.Font.GothamBold
	label.TextScaled = true
	local corner = Instance.new("UICorner")
	corner.CornerRadius = UDim.new(0.25, 0)
	corner.Parent = label
	local limit = Instance.new("UITextSizeConstraint")
	limit.MaxTextSize = 36
	limit.Parent = label
	local ratio = Instance.new("UIAspectRatioConstraint")
	ratio.AspectRatio = 4
	ratio.Parent = label
	label.Parent = parent
	return label
end

local function pop(label: TextLabel)
	local scale = label:FindFirstChildOfClass("UIScale") or Instance.new("UIScale")
	scale.Parent = label
	scale.Scale = 1.2
	TweenService:Create(scale, TweenInfo.new(0.25, Enum.EasingStyle.Back), { Scale = 1 }):Play()
end

local function refreshShards()
	local shards = localPlayer:GetAttribute("Shards")
	shardLabel.Text = `💎 {if type(shards) == "number" then shards else 0}`
	pop(shardLabel)
end

function HudController.start()
	local gui = Instance.new("ScreenGui")
	gui.Name = "Hud"
	gui.ResetOnSpawn = false
	gui.IgnoreGuiInset = false
	gui.Parent = localPlayer:WaitForChild("PlayerGui")

	shardLabel = makeLabel("Shards", UDim2.new(0.5, 0, 0, 8), gui)
	timerLabel = makeLabel("Timer", UDim2.new(0.85, 0, 0, 8), gui)

	refreshShards()
	localPlayer:GetAttributeChangedSignal("Shards"):Connect(refreshShards)

	RunService.PreRender:Connect(function()
		local endsAt = workspace:GetAttribute("RoundEndsAt")
		if type(endsAt) == "number" then
			local remaining = math.max(0, math.ceil(endsAt - workspace:GetServerTimeNow()))
			timerLabel.Text = string.format("%d:%02d", remaining // 60, remaining % 60)
		else
			timerLabel.Text = "Waiting..."
		end
	end)
end

return HudController
```

The round service (Chapter 21) sets `RoundEndsAt` as an attribute on `Workspace`, which late joiners receive automatically (the approach from section 8.8). A `UIScale` modifier makes the pop easy: it scales an element and all its children without changing their `Size`.

Emoji in a `TextLabel` render with Roblox's emoji font on every platform. Keep them to decoration; screen readers and some fonts handle them unevenly.

### 13.7 Shard Rush: the shop window

The shop opens from the `ProximityPrompt` on the shop stand (Chapter 11). Each upgrade gets a row with its name, level, next cost and a Buy button. The window reads costs from the shared `Upgrades` module, so the prices shown are the prices the server charges: one source of truth for both sides.

```lua
--!strict
-- Studio · ReplicatedStorage/Controllers/ShopController
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Remotes = require(ReplicatedStorage.Shared.Remotes)
local Upgrades = require(ReplicatedStorage.Shared.Upgrades)

local localPlayer = Players.LocalPlayer
local ShopController = {}

local window: Frame
local rows: { [string]: { level: TextLabel, button: TextButton } } = {}
local busy = false

local function levelOf(id: string): number
	local value = localPlayer:GetAttribute(id .. "Level")
	return if type(value) == "number" then value else 0
end

local function refresh()
	local shards = localPlayer:GetAttribute("Shards")
	local balance = if type(shards) == "number" then shards else 0
	for id, row in rows do
		local level = levelOf(id)
		local def = Upgrades.Definitions[id :: Upgrades.UpgradeId]
		row.level.Text = `Level {level} / {def.maxLevel}`
		local check = Upgrades.check(id, level, balance)
		if level >= def.maxLevel then
			row.button.Text = "Max"
		else
			row.button.Text = `Buy · {Upgrades.costOf(id :: Upgrades.UpgradeId, level)} 💎`
		end
		-- Greying out is a convenience only; the server checks again.
		row.button.AutoButtonColor = check.ok
		row.button.BackgroundColor3 = if check.ok then Color3.fromRGB(60, 170, 90) else Color3.fromRGB(90, 90, 100)
	end
end

local function makeRow(id: string, order: number)
	local def = Upgrades.Definitions[id :: Upgrades.UpgradeId]
	local row = Instance.new("Frame")
	row.Size = UDim2.new(1, 0, 0.3, 0)
	row.BackgroundTransparency = 1
	row.LayoutOrder = order

	local name = Instance.new("TextLabel")
	name.Size = UDim2.fromScale(0.4, 1)
	name.BackgroundTransparency = 1
	name.TextScaled = true
	name.TextColor3 = Color3.new(1, 1, 1)
	name.Text = def.displayName
	name.Parent = row

	local level = name:Clone()
	level.Position = UDim2.fromScale(0.4, 0)
	level.Size = UDim2.fromScale(0.25, 1)
	level.Parent = row

	local button = Instance.new("TextButton")
	button.Position = UDim2.fromScale(0.67, 0.1)
	button.Size = UDim2.fromScale(0.33, 0.8)
	button.TextScaled = true
	button.TextColor3 = Color3.new(1, 1, 1)
	Instance.new("UICorner").Parent = button
	button.Parent = row

	button.Activated:Connect(function()
		if busy then
			return
		end
		busy = true
		local reply = Remotes.BuyUpgrade:InvokeServer(id)
		busy = false
		if type(reply) == "table" and type(reply.message) == "string" then
			print(reply.message) -- Exercise 3 turns this into an on-screen toast
		end
		refresh()
	end)

	row.Parent = window
	rows[id] = { level = level, button = button }
end

function ShopController.setOpen(open: boolean)
	window.Visible = open
	if open then
		refresh()
	end
end

function ShopController.start()
	local gui = Instance.new("ScreenGui")
	gui.Name = "Shop"
	gui.ResetOnSpawn = false
	gui.Parent = localPlayer:WaitForChild("PlayerGui")

	window = Instance.new("Frame")
	window.AnchorPoint = Vector2.new(0.5, 0.5)
	window.Position = UDim2.fromScale(0.5, 0.5)
	window.Size = UDim2.fromScale(0.5, 0.4)
	window.BackgroundColor3 = Color3.fromRGB(25, 28, 45)
	window.Visible = false
	Instance.new("UICorner").Parent = window
	local ratio = Instance.new("UIAspectRatioConstraint")
	ratio.AspectRatio = 2
	ratio.Parent = window
	local padding = Instance.new("UIPadding")
	padding.PaddingTop, padding.PaddingBottom = UDim.new(0.05, 0), UDim.new(0.05, 0)
	padding.PaddingLeft, padding.PaddingRight = UDim.new(0.04, 0), UDim.new(0.04, 0)
	padding.Parent = window
	local list = Instance.new("UIListLayout")
	list.SortOrder = Enum.SortOrder.LayoutOrder
	list.Padding = UDim.new(0.05, 0)
	list.Parent = window
	window.Parent = gui

	makeRow("Speed", 1)
	makeRow("Magnet", 2)

	for _, attribute in { "Shards", "SpeedLevel", "MagnetLevel" } do
		localPlayer:GetAttributeChangedSignal(attribute):Connect(function()
			if window.Visible then
				refresh()
			end
		end)
	end

	local prompt = workspace:WaitForChild("Arena"):WaitForChild("ShopStand"):WaitForChild("ShopPrompt") :: ProximityPrompt
	prompt.Triggered:Connect(function(player)
		if player == localPlayer then
			ShopController.setOpen(not window.Visible)
		end
	end)
end

return ShopController
```

The `busy` flag stops a player hammering the button from sending a burst of requests; the server's rate limiter would refuse them anyway, but there is no reason to send them. `InvokeServer` yields, so the window stays responsive only because Roblox runs the `Activated` handler in its own thread.

### 13.8 World interface: floating "+5"

When the local player collects a shard, a `BillboardGui` above the spot shows the amount, rises and fades. It replaces the `print` in Chapter 8's `EffectsController`:

```lua
--!strict
-- Studio · EffectsController: a floating label
local TweenService = game:GetService("TweenService")

local function floatingText(position: Vector3, text: string)
	local anchor = Instance.new("Attachment")
	anchor.WorldPosition = position
	anchor.Parent = workspace.Terrain

	local billboard = Instance.new("BillboardGui")
	billboard.Size = UDim2.fromOffset(120, 50)
	billboard.StudsOffset = Vector3.new(0, 1, 0)
	billboard.AlwaysOnTop = true
	billboard.Adornee = anchor
	billboard.Parent = anchor

	local label = Instance.new("TextLabel")
	label.Size = UDim2.fromScale(1, 1)
	label.BackgroundTransparency = 1
	label.Text = text
	label.TextScaled = true
	label.Font = Enum.Font.GothamBlack
	label.TextColor3 = Color3.fromRGB(120, 220, 255)
	label.Parent = billboard

	local info = TweenInfo.new(0.8, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
	TweenService:Create(billboard, info, { StudsOffset = Vector3.new(0, 4, 0) }):Play()
	TweenService:Create(label, info, { TextTransparency = 1 }):Play()
	task.delay(0.9, anchor.Destroy, anchor)
end
```

### 13.9 Accessibility

A few habits make your game usable by more players:

- Never carry meaning by colour alone; pair green and red with text or icons.
- Keep text at least about 14 points on phones and offer a larger-text option if your game is text-heavy.
- Make every action reachable by gamepad and by touch, not only by key.
- Avoid flashing effects; offer a setting to reduce motion and camera shake.
- Localise your text: Roblox's automatic translation can translate interface strings it can see, and `LocalizationService` lets you supply your own translations.

### 13.10 Studio walkthrough: designing interface visually

Building interface in code (as the HUD does) keeps it in one module; building it in Studio is faster to iterate on visually. A common workflow combines them: design in Studio, store the result as a template, and let a controller clone and wire it.

1. **Create a ScreenGui.** In the Explorer, insert a `ScreenGui` into `StarterGui` and name it `ShopTemplate`. Set `ResetOnSpawn` to false and `Enabled` to false while you work on others.
2. **Add a window.** Insert a `Frame`. Set `AnchorPoint` to `0.5, 0.5`, `Position` to `{0.5, 0}, {0.5, 0}` and `Size` to `{0.5, 0}, {0.4, 0}`. Add a `UICorner`, a `UIStroke` and a `UIAspectRatioConstraint` with `AspectRatio` 2.
3. **Lay out rows.** Add a `UIListLayout` (`Padding` 0.04 scale, `SortOrder` LayoutOrder) and a `UIPadding` inside the window. Each row is a `Frame` with a `TextLabel` for the name and a `TextButton` for Buy.
4. **Preview devices.** On the **Test** tab, open the Device emulator and switch between a small phone, a tablet and a 1080p monitor. Fix anything that overlaps, gets cut off or becomes unreadable.
5. **Turn it into a template.** Move the finished `ScreenGui` into `ReplicatedStorage/UI`. The controller then does `local gui = ReplicatedStorage.UI.ShopTemplate:Clone()`, finds buttons by name, connects them and parents the clone to `PlayerGui`.

Studio's **UI editor** tools (the alignment guides and the **UI** tab, where available) help with positioning. Keep names meaningful (`BuyButton`, not `TextButton3`), because code finds elements by name.

### 13.11 Formatting numbers and times

Players read numbers at a glance. "1.2M" beats "1234567", and "1:05" beats "65". The tested `Format` module handles shard counts, prices and timers. It rounds *down*, so a player never sees more shards than they have:

```lua
--!strict
-- Format: number and time formatting for the interface.

local Format = {}

local SUFFIXES = { "", "K", "M", "B", "T" }

-- 999 -> "999", 1250 -> "1.2K", 1_000_000 -> "1M", 15_600 -> "15.6K".
-- Rounds down, so a player never sees more than they have.
function Format.abbreviate(n: number): string
	if n ~= n then
		return "0"
	end
	local sign = if n < 0 then "-" else ""
	n = math.abs(n)
	local tier = 1
	while n >= 1000 and tier < #SUFFIXES do
		n /= 1000
		tier += 1
	end
	if tier == 1 then
		return sign .. tostring(math.floor(n))
	end
	local tenths = math.floor(n * 10 + 1e-9) / 10
	local text = if tenths % 1 == 0 then string.format("%d", tenths) else string.format("%.1f", tenths)
	return sign .. text .. SUFFIXES[tier]
end

-- 75 -> "1:15", 3725 -> "1:02:05".
function Format.clock(seconds: number): string
	local s = math.max(0, math.floor(seconds))
	local h, m, sec = s // 3600, (s % 3600) // 60, s % 60
	if h > 0 then
		return string.format("%d:%02d:%02d", h, m, sec)
	end
	return string.format("%d:%02d", m, sec)
end

-- 1234567 -> "1,234,567"
function Format.commas(n: number): string
	local text = tostring(math.floor(math.abs(n)))
	local out = text:reverse():gsub("(%d%d%d)", "%1,"):reverse()
	if out:sub(1, 1) == "," then
		out = out:sub(2)
	end
	return (if n < 0 then "-" else "") .. out
end

return Format
```

The HUD's shard label becomes `` `💎 {Format.abbreviate(shards)}` `` and the timer `Format.clock(remaining)`. Use `Format.commas` where exact values matter, such as a purchase confirmation.

### 13.12 Interface state and screens

As interfaces grow, track which screen is open in one place, so opening the shop closes the settings, gamepad focus moves correctly, and the camera or controls react:

```lua
--!strict
-- Studio · ReplicatedStorage/Controllers/ScreenController (client)
local GuiService = game:GetService("GuiService")

export type Screen = { name: string, frame: GuiObject, firstButton: GuiObject? }

local ScreenController = {}
local screens: { [string]: Screen } = {}
local current: string? = nil

function ScreenController.register(screen: Screen)
	screens[screen.name] = screen
	screen.frame.Visible = false
end

function ScreenController.open(name: string)
	if current then
		screens[current].frame.Visible = false
	end
	local screen = screens[name]
	screen.frame.Visible = true
	current = name
	GuiService.SelectedObject = screen.firstButton -- gamepad focus
end

function ScreenController.close()
	if current then
		screens[current].frame.Visible = false
		current = nil
		GuiService.SelectedObject = nil
	end
end

function ScreenController.isOpen(name: string): boolean
	return current == name
end

return ScreenController
```

The shop, the daily reward window (Chapter 15) and settings register themselves; buttons and prompts call `open` and `close`. A modal screen can also disable the gameplay `InputContext` (Chapter 11) so the dash key does not fire while the player is reading.

### 13.13 Common mistakes

- **Offset sizes everywhere.** Pixel sizes look right on your monitor and wrong on phones. Use scale plus constraints.
- **`ResetOnSpawn` left on** for interface your code holds references to; the references go stale every respawn.
- **Updating interface every frame** when nothing changed. Update on change events; reserve `PreRender` for timers and animation.
- **Interface as the source of truth.** Labels that count locally drift from the server. Display replicated state.
- **Unfiltered text.** Player-written text shown to others must be filtered (Chapter 21).
- **Ignoring the safe area and Roblox's own buttons.** Elements under the top bar or a phone's notch are unreachable.

### Exercises

1. Add a third label to the HUD showing the player's current walk speed, updated whenever `SpeedLevel` changes.
2. Change `ShopController` so the window also closes when the player walks more than 15 studs from the shop stand.
3. Build a small "toast" system: `Toast.show(text)` slides a message in at the bottom of the screen, holds it for two seconds and slides it out, queuing messages that arrive while one is showing. Use it for the shop's replies.
4. Make the shop window fully usable by gamepad: when it opens, select the first Buy button with `GuiService.SelectedObject`, and close it with the B button.
5. Explain why the shop greys out buttons using the shared `Upgrades.check`, and what would go wrong if the client kept its own copy of the costs.
6. Use `Format.abbreviate` in the HUD and the shop. Then write two extra tests for `Format.abbreviate`: one at exactly 1,000,000,000 and one for 999,999 (which must not display as "1000K").
7. Register the shop window with `ScreenController` and make the dash action unavailable while any screen is open, by disabling the `Gameplay` input context.

## Chapter 14: Animation, tweening and audio

Motion and sound are what make a game feel alive. Roblox gives you three tools: `TweenService` for smoothly changing any property, the `Animator` for playing character animations made in the Animation Editor, and sound objects for music and effects. This chapter covers each, and where each should run.

### 14.1 Tweens

A *tween* changes one or more properties from their current values to target values over time, with an easing curve. Any numeric-like property can be tweened: numbers, `Vector3`, `CFrame`, `Color3`, `UDim2`, and more.

```lua
--!strict
-- Studio · opening a door with a tween
local TweenService = game:GetService("TweenService")

local door = workspace:WaitForChild("Arena"):WaitForChild("Door") :: BasePart
local closed = door.CFrame
local open = closed * CFrame.new(0, door.Size.Y, 0) -- slide up by its own height

local info = TweenInfo.new(
	0.8,                         -- duration in seconds
	Enum.EasingStyle.Quad,       -- curve shape
	Enum.EasingDirection.Out,    -- ease out: fast start, gentle stop
	0,                           -- repeat count (-1 repeats forever)
	false,                       -- reverses after each play
	0                            -- delay before starting
)

local openTween = TweenService:Create(door, info, { CFrame = open })
local closeTween = TweenService:Create(door, info, { CFrame = closed })

openTween:Play()
openTween.Completed:Wait()
task.wait(3)
closeTween:Play()
```

`Tween:Play()`, `Pause()` and `Cancel()` control it; `Completed` fires with the final `PlaybackState`. Starting a new tween on the same property overrides the old one, so you rarely need to cancel by hand.

Easing styles worth knowing: `Linear` (constant speed, mechanical), `Quad` and `Cubic` (natural), `Back` (overshoots slightly, playful), `Elastic` and `Bounce` (cartoonish), `Sine` (gentle, good for loops). `Exponential` and `Circular` are snappier.

**Where to tween.** A tween run on the server changes a replicated property, so the server sends updates many times a second for its whole length. For gameplay objects all players must agree on (a door that blocks a path), that is fine. For anything decorative, run the tween on each client: smoother (no network jitter) and free for the server. A common pattern is for the server to set the *final* state (the door is open) and clients to animate towards it.

Tweens cannot follow a moving target or chain complicated motion. For those, update properties yourself in a `PreRender` or `Heartbeat` handler with `Lerp`: `part.CFrame = part.CFrame:Lerp(target, 1 - math.exp(-10 * deltaTime))` moves smoothly towards a moving target at the same rate regardless of frame rate.

### 14.2 Character animation

Character animation uses three objects:

- An **`Animation`** instance holds an `AnimationId` such as `"rbxassetid://1234567890"`, pointing at an animation asset.
- The **`Animator`** inside a character's `Humanoid` (or inside an `AnimationController` for non-humanoid rigs) loads animations.
- **`Animator:LoadAnimation(animation)`** returns an **`AnimationTrack`**, which you play and stop.

```lua
--!strict
-- Studio · playing a one-shot animation on the local character
local Players = game:GetService("Players")

local celebrate = Instance.new("Animation")
celebrate.AnimationId = "rbxassetid://0000000000" -- replace with your uploaded animation's id

local function playCelebrate()
	local character = Players.LocalPlayer.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	local animator = humanoid and humanoid:FindFirstChildOfClass("Animator")
	if animator then
		local track = animator:LoadAnimation(celebrate)
		track.Priority = Enum.AnimationPriority.Action
		track.Looped = false
		track:Play(0.2) -- fade in over 0.2 seconds
		track.Ended:Once(function()
			track:Destroy()
		end)
	end
end
```

Key facts:

- **Animations you play on a player's own character from their client replicate to everyone**, because the client owns the character. You do not need a remote to show other players your emote. Animations on objects the client does not own play only on that client.
- **Priority** decides which animation wins when several play at once: `Core` (lowest, the default walk and idle), `Idle`, `Movement`, `Action`, then `Action2` to `Action4`. An attack should be `Action` so it overrides walking.
- `track:Play(fadeTime, weight, speed)` and `track:AdjustSpeed(speed)` shape playback. `track.TimePosition` reads or sets where it is.
- **Animation events.** Put named markers on keyframes in the Animation Editor, then `track:GetMarkerReachedSignal("Hit"):Connect(...)` runs code at exactly that frame: the moment a sword connects, a footstep.
- Load a track once and reuse it rather than calling `LoadAnimation` every time you play.

Animations are made in Studio's **Animation Editor** (Avatar tab) on a rig, then published as assets. An animation plays only in experiences owned by the same user or group that owns the animation asset, so publish animations under the account or group that owns the game.

The default walk, run, jump and idle animations come from the `Animate` script Roblox puts in each character. To change them, replace the IDs in that script's `StringValue`s, or set them through the character's `HumanoidDescription`.

### 14.3 Sound

A `Sound` instance plays an audio asset:

| Property or method | Meaning |
| --- | --- |
| `SoundId` | `"rbxassetid://..."` of an uploaded or licensed audio asset |
| `Volume` | 0 to 10; 0.5 is the default |
| `Looped`, `PlaybackSpeed`, `TimePosition` | Looping, pitch-and-speed, position |
| `RollOffMinDistance`, `RollOffMaxDistance`, `RollOffMode` | How 3D sound fades with distance |
| `SoundGroup` | Which `SoundGroup` mixes it (for volume sliders) |
| `:Play()`, `:Stop()`, `:Pause()`, `:Resume()` | Control |
| `Ended`, `Loaded` | Events |

Where a sound lives decides how it sounds:

- **Inside a part or attachment**: 3D positional sound, louder when you are near.
- **In `SoundService` or in the interface**: 2D, the same everywhere. Music and interface clicks.

Sounds played from a server script are heard by everyone. Sounds played from a client script are heard only by that client. For a pickup sound only the collector should hear, play it on their client. For an explosion everyone should hear, play it on each client in response to the server's event, which is smoother than a server-played sound and keeps the server out of it.

Roblox also has a newer, modular audio system built from `AudioPlayer`, `AudioEmitter`, `AudioListener`, `AudioDeviceOutput` and effect instances joined by `Wire`s, which allows effects chains and voice processing. `Sound` remains simpler for most games, and this book uses it.

Audio assets must be uploaded to your account (or chosen from Roblox's licensed audio library in the Toolbox) and allowed for use in your experience. An asset another creator has not shared with you will not play.

### 14.4 Sound groups and settings

Put sounds into `SoundGroup`s (in `SoundService`) such as `Music` and `Effects`, and expose each group's `Volume` as a setting. Players expect to be able to turn music off; many play with their own music.

### 14.5 Shard Rush: sounds and music

Clients play a pickup chime and a rarer sparkle for epic shards, and loop background music that respects the player's saved setting. The setting lives in the profile (`settings.music`, Chapter 15) and replicates to the client as a player attribute, `MusicOn`:

```lua
--!strict
-- Studio · ReplicatedStorage/Controllers/AudioController
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local SoundService = game:GetService("SoundService")

local Remotes = require(ReplicatedStorage.Shared.Remotes)

local localPlayer = Players.LocalPlayer
local AudioController = {}

local function makeGroup(name: string, volume: number): SoundGroup
	local group = Instance.new("SoundGroup")
	group.Name = name
	group.Volume = volume
	group.Parent = SoundService
	return group
end

local function makeSound(id: string, group: SoundGroup, parent: Instance): Sound
	local sound = Instance.new("Sound")
	sound.SoundId = id
	sound.SoundGroup = group
	sound.Parent = parent
	return sound
end

function AudioController.start()
	local effects = makeGroup("Effects", 0.8)
	local musicGroup = makeGroup("Music", 0.4)

	-- Replace these ids with audio you own or from the licensed library.
	local chime = makeSound("rbxassetid://0000000001", effects, SoundService)
	local sparkle = makeSound("rbxassetid://0000000002", effects, SoundService)
	local music = makeSound("rbxassetid://0000000003", musicGroup, SoundService)
	music.Looped = true

	Remotes.ShardCollected.OnClientEvent:Connect(function(who: Player, amount: number)
		if who ~= localPlayer then
			return
		end
		local sound = if amount >= 25 then sparkle else chime
		sound.PlaybackSpeed = 0.95 + math.random() * 0.1 -- slight variety
		SoundService:PlayLocalSound(sound)
	end)

	local function applyMusicSetting()
		local on = localPlayer:GetAttribute("MusicOn")
		if on == false then
			music:Stop()
		elseif not music.IsPlaying then
			music:Play()
		end
	end
	applyMusicSetting()
	localPlayer:GetAttributeChangedSignal("MusicOn"):Connect(applyMusicSetting)
end

return AudioController
```

`SoundService:PlayLocalSound` plays a sound for this client only without moving it, and lets the same sound overlap itself when several shards are collected in quick succession. The small random change in playback speed stops a repeated sound sounding mechanical.

The music toggle in the settings menu sends a request to the server, which updates `profile.settings.music` and the `MusicOn` attribute; the client reacts to the attribute. Changing only the client would work for this session but forget the choice next time.

### 14.6 Shard Rush: celebrating the winner

At the end of a round (Chapter 21), the server tells every client who won. Each client plays a celebration on its own character if it is the winner, and the animation replicates to everyone:

```lua
--!strict
-- Studio · RoundController: the winner celebrates
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Remotes = require(ReplicatedStorage.Shared.Remotes)

local celebrate = Instance.new("Animation")
celebrate.AnimationId = "rbxassetid://0000000000" -- your published celebration

Remotes.RoundState.OnClientEvent:Connect(function(phase: string, winner: Player?)
	if phase ~= "ended" or winner ~= Players.LocalPlayer then
		return
	end
	local humanoid = winner.Character and winner.Character:FindFirstChildOfClass("Humanoid")
	local animator = humanoid and humanoid:FindFirstChildOfClass("Animator")
	if animator then
		local track = animator:LoadAnimation(celebrate)
		track.Priority = Enum.AnimationPriority.Action
		track:Play()
	end
end)
```

### 14.7 Procedural animation

Not every motion needs a keyframed animation. *Procedural* animation computes poses in code every frame:

- **Sine-wave motion** for bobbing, breathing, swaying (Shard Rush's shards, Chapter 10).
- **Springs** for motion that overshoots and settles: a camera that lags slightly behind, a menu that bounces into place. A critically damped spring follows a target smoothly without the fixed duration of a tween.
- **Inverse kinematics.** Roblox's `IKControl` instance bends a chain of joints so an end part reaches a target: a hand onto a door handle, feet planted on uneven ground, a head looking at a point. Set its `Type` (`Transform`, `Position`, `Rotation`, `LookAt`), `ChainRoot`, `EndEffector` and `Target`, and it blends with playing animations through its `Weight`.

A small spring, useful for anything that should chase a target gently:

```lua
--!strict
-- Runs in any Luau
-- A damped spring on one number. Call step(dt) every frame; read .position.
local function newSpring(initial: number, stiffness: number, damping: number)
	local spring = { position = initial, velocity = 0, target = initial }
	function spring.step(dt: number)
		local force = (spring.target - spring.position) * stiffness - spring.velocity * damping
		spring.velocity += force * dt
		spring.position += spring.velocity * dt
	end
	return spring
end

local s = newSpring(0, 120, 2 * math.sqrt(120)) -- critically damped: no overshoot
s.target = 10
for _ = 1, 60 do s.step(1 / 60) end
print(string.format("%.2f", s.position)) -- close to 10 after one simulated second
```

For stability at low frame rates, step springs in small fixed increments (several substeps per frame) rather than one large step.

### 14.8 Camera effects

Camera shake, field-of-view kicks and smooth zooms sell impact. They are client-only:

```lua
--!strict
-- Studio · ReplicatedStorage/Controllers/CameraShake (client)
local RunService = game:GetService("RunService")

local CameraShake = {}
local intensity = 0

function CameraShake.shake(amount: number)
	intensity = math.max(intensity, amount)
end

function CameraShake.start()
	RunService:BindToRenderStep("CameraShake", Enum.RenderPriority.Camera.Value + 1, function(dt)
		if intensity <= 0.001 then
			intensity = 0
			return
		end
		local camera = workspace.CurrentCamera
		local t = os.clock() * 25
		local offset = CFrame.Angles(
			math.noise(t, 0) * intensity * 0.05,
			math.noise(0, t) * intensity * 0.05,
			0
		)
		camera.CFrame *= offset
		intensity *= math.exp(-6 * dt) -- fade out
	end)
end

return CameraShake
```

Binding at `Enum.RenderPriority.Camera.Value + 1` runs the shake right after Roblox's camera scripts position the camera each frame, so the shake is added on top instead of being overwritten. `math.noise` gives smooth randomness instead of jitter. Offer a setting to turn shake off: some players get motion sick.

### 14.9 Common mistakes

- **Tweening decorations on the server.** It costs replication for every client. Tween on clients.
- **Loading animations every time you play them.** Load once per character, keep the track, and call `Play` again.
- **Forgetting priorities.** An attack animation left at `Core` priority is hidden by walking.
- **Animations owned by the wrong account.** An animation published by you will not play in a game owned by your group. Publish under the game's owner.
- **Playing sounds on the server for one player's feedback.** Play client feedback on the client.
- **Not stopping looped sounds and animations** when their object is removed; use a cleanup object (Chapter 18).

### Exercises

1. Write a client function `pulse(part: BasePart)` that tweens a part's `Size` up by 20% and back again, forever, with `Sine` easing. Why should this run on the client?
2. Make the shop window from Chapter 13 slide in from the bottom of the screen when it opens and slide out when it closes, using one tween each way.
3. Add an animation marker named `"Stomp"` to a celebration animation and, when it is reached, play a thud sound at the character's feet that everyone nearby hears. Which machine plays the sound?
4. Add a volume slider (a draggable bar) for the `Effects` sound group. Save the value in the profile, using a remote the server validates as a number between 0 and 1.
5. A teammate plays footstep sounds from a server script inside each character. List the problems this causes and describe a better design.
6. Use the spring from section 14.7 to make the shard counter's number "roll" smoothly up to the new value instead of jumping, while the pop animation from Chapter 13 still plays.
7. Shake the camera lightly for the local player whenever they collect an epic shard, and add a `CameraShake` setting (on by default) saved in the profile.

## Chapter 15: Saving data with DataStores

Players forgive a lot, but never lost progress. This chapter covers Roblox's persistent storage, the data store service, and the techniques that keep saved data correct when servers crash, players hop between servers, and requests fail: retries, `UpdateAsync`, session locking, schema versions and budgets. Then it builds Shard Rush's `PlayerDataService`.

### 15.1 Data stores in brief

`DataStoreService` gives every experience a cloud key-value database:

```lua
-- Studio · the basic calls
local DataStoreService = game:GetService("DataStoreService")
local store = DataStoreService:GetDataStore("PlayerData")

local ok, err = pcall(function()
	store:SetAsync("Player_123", { shards = 10 }, { 123 })   -- write (third argument: user ids)
	local value, keyInfo = store:GetAsync("Player_123")       -- read: value and DataStoreKeyInfo
	store:UpdateAsync("Player_123", function(current, info)   -- read-modify-write
		current = current or { shards = 0 }
		current.shards += 1
		return current, { 123 }
	end)
	store:IncrementAsync("TotalVisits", 1)                    -- add to a number
	store:RemoveAsync("Player_456")                           -- delete
end)
if not ok then
	warn("data store error:", err)
end
```

Facts that shape everything else:

- **Server only.** Data stores can be used only from server scripts.
- **Every call can fail.** They are network calls with limits; wrap each in `pcall`, and retry with care.
- **Every call yields.** Expect tens to hundreds of milliseconds.
- **Values are JSON.** Strings, numbers, booleans and tables of them. No `Vector3`, `CFrame`, `Instance` or functions: store `{x, y, z}` instead. Mixed tables lose data, as with remotes. A value may be up to 4,194,304 characters once serialised; keys and store names up to 50 characters.
- **Budgets.** Each server may make a limited number of requests per minute (for example, `60 + 40 × players` reads), and the experience as a whole has its own limits. Exceed them and requests queue, then fail.
- **Studio access is off by default.** Turn on **Enable Studio Access to API Services** (File ⟩ Experience Settings ⟩ Security) to test saving in Studio. Studio then uses the same stores as your live game, so test in a separate copy of the place, never the published one.

### 15.2 SetAsync versus UpdateAsync

`SetAsync` writes blindly. If two servers write the same key, the last one wins, and the other's change is lost. `UpdateAsync` reads the latest value, passes it to your function and writes what your function returns; if the key changed in the meantime, Roblox runs your function again with the newer value. That makes `UpdateAsync` the right call for player data: it lets you inspect what is stored before you overwrite it.

The callback rules:

- It receives `(currentValue, keyInfo)` and returns `(newValue, userIds?, metadata?)`.
- Returning `nil` cancels the write. This is how you refuse to overwrite data you should not.
- It must not yield (no `task.wait`, no other `Async` calls).
- It may run more than once, so it must not have side effects other than computing the new value and recording results in local variables.
- Pass `userIds` (and metadata, if you use it) on every write, or the stored ones are cleared.

The `userIds` list associates a key with players, which matters for privacy law: when Roblox forwards a player's request to erase their data, you can find their keys. Section 12.8 covers it.

### 15.3 The life of a player profile

The standard pattern holds each player's data in memory while they play:

1. **Load** the profile when the player joins. Until it has loaded, refuse anything that changes it (the shop's "Your data is still loading" reply in Chapter 9).
2. **Change** the in-memory table during play. No data store calls when a shard is collected; that would burn the budget in seconds.
3. **Autosave** every minute or two, so a crash loses little.
4. **Save** when the player leaves (`PlayerRemoving`).
5. **Save everyone** when the server shuts down. `game:BindToClose(callback)` runs before shutdown and gives you up to 30 seconds.

If loading fails, do not let the player play on default data. When they leave, your code would save the defaults over their real progress. Retry a few times, then kick them with a message asking them to rejoin. Losing one session is better than losing their save.

### 15.4 Session locking

Players hop servers: they leave one and join another seconds later, or teleport between places. The old server may still be saving when the new one loads. If the new server loads the *old* data before the old server's final save lands, the player loses everything they did in the last session; if the old server's save lands *after* the new server has saved newer data, the new progress is overwritten.

A *session lock* stops this. The stored value records which server owns the profile:

```text
{
	data = { ...the profile... },
	lock = { jobId = "a1b2-...", at = 1767000000 }   -- or nil when no server holds it
}
```

- **Loading** takes the lock inside `UpdateAsync`. If another server holds a fresh lock, cancel the write, wait and try again.
- **Saving** checks inside `UpdateAsync` that this server still holds the lock, and refuses to write if it does not.
- **Leaving** releases the lock in the final save.
- **Crashed servers** never release their locks, so a lock that has not been refreshed for several minutes counts as stale and may be taken. Autosaves refresh it.

`game.JobId` is a unique id for each running server (an empty string in Studio). It identifies the lock owner.

This is the core of what community libraries such as **ProfileStore** (by loleris, the successor to the widely used ProfileService) do, with more edge cases handled. For a large game, consider using one; the code below teaches the idea and is enough for Shard Rush.

### 15.5 Versioned schemas

Your save format will change: new fields, renamed fields, restructured inventories. Every saved profile carries a `version` number, and loading runs *migrations*, each turning version `n` into version `n + 1`, until the save is current. Then missing fields are filled from the defaults. The tested `DataSchema` module does this; its tests cover saves with no version, a version 1 save, a current save and a save from the future:

```lua
--!strict
-- Tested · ServerScriptService/Services/DataSchema
export type Profile = {
	version: number,
	shards: number,
	totalCollected: number,
	upgrades: { Speed: number, Magnet: number },
	receipts: { [string]: boolean }, -- PurchaseIds already granted
	settings: { music: boolean },
}

local DataSchema = {}

DataSchema.VERSION = 3

function DataSchema.default(): Profile
	return {
		version = DataSchema.VERSION,
		shards = 0,
		totalCollected = 0,
		upgrades = { Speed = 0, Magnet = 0 },
		receipts = {},
		settings = { music = true },
	}
end

-- Each function takes a save at version n and returns it at version n + 1.
local migrations: { [number]: (any) -> any } = {
	-- v1 stored a single "coins" number; v2 renamed it to shards.
	[1] = function(data)
		data.shards = data.coins or 0
		data.coins = nil
		data.version = 2
		return data
	end,
	-- v2 had no upgrades table or receipts; v3 adds them.
	[2] = function(data)
		data.upgrades = data.upgrades or { Speed = 0, Magnet = 0 }
		data.receipts = data.receipts or {}
		data.version = 3
		return data
	end,
}

-- Fill in any missing fields from the defaults, recursively.
local function reconcile(target: { [any]: any }, template: { [any]: any })
	for key, value in template do
		if target[key] == nil then
			target[key] = if type(value) == "table" then table.clone(value) else value
		elseif type(value) == "table" and type(target[key]) == "table" then
			reconcile(target[key], value)
		end
	end
end

-- Turn whatever came out of the data store into a valid current Profile.
function DataSchema.load(raw: any): Profile
	if type(raw) ~= "table" then
		return DataSchema.default()
	end
	local data = raw
	local version = if type(data.version) == "number" then data.version else 1
	data.version = version
	while data.version < DataSchema.VERSION do
		local step = migrations[data.version]
		if step == nil then
			error(`no migration from version {data.version}`)
		end
		data = step(data)
	end
	if data.version > DataSchema.VERSION then
		error(`save is from a newer version ({data.version}) than this server ({DataSchema.VERSION})`)
	end
	reconcile(data, DataSchema.default() :: any)
	return data :: Profile
end

return DataSchema
```

The "newer version" error matters during updates. When you publish a new version, old servers keep running for a while. A player who visited a new server then joins an old one would have their newer save loaded by older code that does not understand it, and saved back in the old format. Refusing to load (and asking the player to rejoin, which usually lands them on a new server) prevents that.

### 15.6 Shard Rush: PlayerDataService

The full service: session-locked loading with retries, in-memory profiles, attributes for the client, autosave, save on leave and on shutdown.

```lua
--!strict
-- Studio · ServerScriptService/Services/PlayerDataService
local DataStoreService = game:GetService("DataStoreService")
local Players = game:GetService("Players")
local ServerScriptService = game:GetService("ServerScriptService")

local DataSchema = require(ServerScriptService.Services.DataSchema)

local store = DataStoreService:GetDataStore("ShardRushPlayers_v1")

local AUTOSAVE_INTERVAL = 90   -- seconds
local LOCK_STALE_AFTER = 600   -- seconds without refresh before a lock is considered abandoned
local LOAD_ATTEMPTS = 6

type Session = { profile: DataSchema.Profile, dirty: boolean, saving: boolean }

local sessions: { [Player]: Session } = {}

local PlayerDataService = {}

local function keyFor(userId: number): string
	return `Player_{userId}`
end

local function isFinite(n: any): boolean
	return type(n) == "number" and n == n and n ~= math.huge and n ~= -math.huge
end

-- Refuse to save obviously corrupt data rather than overwrite a good save with it.
local function isSaveable(profile: DataSchema.Profile): boolean
	return isFinite(profile.shards) and profile.shards >= 0
		and isFinite(profile.totalCollected)
		and isFinite(profile.upgrades.Speed) and isFinite(profile.upgrades.Magnet)
end

local function publish(player: Player, profile: DataSchema.Profile)
	player:SetAttribute("Shards", profile.shards)
	player:SetAttribute("SpeedLevel", profile.upgrades.Speed)
	player:SetAttribute("MagnetLevel", profile.upgrades.Magnet)
	player:SetAttribute("MusicOn", profile.settings.music)
end

-- One attempt to load and lock. Returns the profile, or nil and a reason.
local function tryLoad(player: Player): (DataSchema.Profile?, string)
	local loaded: DataSchema.Profile? = nil
	local reason = "unknown"
	local ok, err = pcall(function()
		store:UpdateAsync(keyFor(player.UserId), function(stored: any)
			stored = if type(stored) == "table" then stored else {}
			local now = os.time()
			local lock = stored.lock
			if type(lock) == "table" and lock.jobId ~= game.JobId and now - (lock.at or 0) < LOCK_STALE_AFTER then
				loaded = nil
				reason = "locked by another server"
				return nil -- cancel: someone else holds the profile
			end
			local profile = DataSchema.load(stored.data)
			stored.data = profile
			stored.lock = { jobId = game.JobId, at = now }
			loaded = profile
			return stored, { player.UserId }
		end)
	end)
	if not ok then
		return nil, tostring(err)
	end
	return loaded, reason
end

local function save(player: Player, release: boolean): boolean
	local session = sessions[player]
	if session == nil then
		return true
	end
	if not isSaveable(session.profile) then
		warn(`Refusing to save corrupt profile for {player.UserId}`)
		return false
	end
	session.saving = true
	local wrote = false
	local ok, err = pcall(function()
		store:UpdateAsync(keyFor(player.UserId), function(stored: any)
			stored = if type(stored) == "table" then stored else {}
			local lock = stored.lock
			if type(lock) == "table" and lock.jobId ~= game.JobId then
				wrote = false
				return nil -- another server took the profile: do not overwrite its data
			end
			stored.data = session.profile
			stored.lock = if release then nil else { jobId = game.JobId, at = os.time() }
			wrote = true
			return stored, { player.UserId }
		end)
	end)
	session.saving = false
	if not ok then
		warn(`Save failed for {player.UserId}: {err}`)
		return false
	end
	if wrote then
		session.dirty = false
	else
		warn(`Lost the session lock for {player.UserId}; not saving`)
	end
	return wrote
end

local function onPlayerAdded(player: Player)
	for attempt = 1, LOAD_ATTEMPTS do
		local profile, reason = tryLoad(player)
		if player.Parent == nil then
			return -- they left while we were loading
		end
		if profile then
			sessions[player] = { profile = profile, dirty = false, saving = false }
			publish(player, profile)
			return
		end
		warn(`Load attempt {attempt} for {player.UserId} failed: {reason}`)
		task.wait(math.min(2 ^ attempt, 15)) -- back off: 2, 4, 8, 15, 15 seconds
	end
	player:Kick("We couldn't load your Shard Rush progress. Please rejoin in a minute.")
end

local function onPlayerRemoving(player: Player)
	-- Wait for any save already in flight, then make the final save and release the lock.
	local session = sessions[player]
	while session and session.saving do
		task.wait()
	end
	save(player, true)
	sessions[player] = nil
end

-- Public API used by other services ------------------------------------------

function PlayerDataService.get(player: Player): DataSchema.Profile?
	local session = sessions[player]
	return if session then session.profile else nil
end

function PlayerDataService.markDirty(player: Player)
	local session = sessions[player]
	if session then
		session.dirty = true
		publish(player, session.profile)
	end
end

-- Save right away, keeping the lock. Used after purchases (Chapter 17).
function PlayerDataService.saveNow(player: Player): boolean
	local session = sessions[player]
	while session and session.saving do
		task.wait()
	end
	return save(player, false)
end

function PlayerDataService.addShards(player: Player, amount: number)
	local session = sessions[player]
	if session and amount > 0 then
		session.profile.shards += amount
		session.profile.totalCollected += amount
		PlayerDataService.markDirty(player)
	end
end

function PlayerDataService.start()
	Players.PlayerAdded:Connect(onPlayerAdded)
	for _, player in Players:GetPlayers() do
		task.spawn(onPlayerAdded, player)
	end
	Players.PlayerRemoving:Connect(onPlayerRemoving)

	-- Autosave: spread players across the interval so saves do not all land at once.
	task.spawn(function()
		while true do
			task.wait(AUTOSAVE_INTERVAL)
			for player, session in sessions do
				if session.dirty and not session.saving then
					task.spawn(save, player, false)
					task.wait(1)
				end
			end
		end
	end)

	game:BindToClose(function()
		local pending = 0
		for player in sessions do
			pending += 1
			task.spawn(function()
				save(player, true)
				pending -= 1
			end)
		end
		local started = os.clock()
		while pending > 0 and os.clock() - started < 25 do
			task.wait()
		end
	end)
end

return PlayerDataService
```

A few explanations:

- **The store name has a suffix** (`_v1`). If you ever need a clean break, you can start a new store while keeping the old one to migrate from.
- **`tryLoad` records results in locals** set inside the callback, because the callback may run more than once and only the last run counts.
- **Loading checks `player.Parent`** after each attempt: a player who leaves mid-load must not get a session, or nothing would release it properly.
- **Autosave also refreshes the lock** (`at = os.time()`), so a living server's lock never looks stale.
- **The final save releases the lock** by storing `lock = nil`, so the next server can load immediately instead of waiting.
- **`BindToClose` waits** for every save to finish, up to 25 seconds, inside Roblox's 30-second limit.

Connect it to the rest of the game: `ShardService.collected` calls `PlayerDataService.addShards(player, amount)` (Chapter 17 adds the game pass multiplier), `ShopService` already calls `get` and `markDirty`, and `CharacterService` reads upgrade levels.

### 15.7 Leaderboards with ordered data stores

An *ordered* data store holds integer values per key and returns keys sorted by value, which suits all-time leaderboards:

```lua
--!strict
-- Studio · ServerScriptService/Services/LeaderboardService
local DataStoreService = game:GetService("DataStoreService")
local Players = game:GetService("Players")

local board = DataStoreService:GetOrderedDataStore("AllTimeShards_v1")

local LeaderboardService = {}

export type Entry = { userId: number, total: number }
LeaderboardService.top = {} :: { Entry }

function LeaderboardService.submit(userId: number, total: number)
	pcall(function()
		board:SetAsync(tostring(userId), math.floor(total))
	end)
end

local function refresh()
	local ok, pages = pcall(function()
		return board:GetSortedAsync(false, 10) -- descending, 10 per page
	end)
	if not ok then
		return
	end
	local entries = {}
	for _, item in (pages :: DataStorePages):GetCurrentPage() do
		table.insert(entries, { userId = tonumber(item.key) or 0, total = item.value })
	end
	LeaderboardService.top = entries
end

function LeaderboardService.start()
	task.spawn(function()
		while true do
			refresh()
			task.wait(120)
		end
	end)
	Players.PlayerRemoving:Connect(function(player)
		local total = player:GetAttribute("TotalCollected")
		if type(total) == "number" then
			LeaderboardService.submit(player.UserId, total)
		end
	end)
end

return LeaderboardService
```

Submit when players leave (and perhaps every few minutes), never on every pickup. Show names with `Players:GetNameFromUserIdAsync(userId)`, cached, because players on the board are usually not in the server. Add `TotalCollected` to `PlayerDataService.publish` for the `PlayerRemoving` hook above to read; Exercise 2 does this.

### 15.8 Other storage tools

- **Versioning and recovery.** Standard data stores keep previous versions of each key for a period. `store:ListVersionsAsync(key)` and `store:GetVersionAsync(key, version)` let you restore a player's profile after a bug or a cheat. Write yourself a small admin tool to do this before you need it.
- **Right to erasure.** Roblox forwards data-deletion requests under laws such as the GDPR. When you receive one for a user id, remove their keys (`RemoveAsync`) from every store. Passing `userIds` on writes makes their keys findable.
- **Cache.** `GetAsync` results are cached on the server for a few seconds. Use `UpdateAsync` when you need the latest value; it is never served from cache.
- **MemoryStoreService** holds short-lived data shared by all servers: sorted maps (live cross-server leaderboards), queues (matchmaking) and hash maps. Entries expire after at most 45 days, it is much faster than data stores, and it is the right tool for "what is happening across my game right now". It is not for permanent progress.
- **Limits and errors.** The data store error code page on create.roblox.com lists every code; codes in the 300s mean you exceeded the request queue. If you see them, you are saving too often.

### 15.9 Shard Rush: daily rewards

A daily login reward brings players back: claim once per day, and claiming on consecutive days grows a streak with bigger rewards. The rules are pure logic, so they live in the tested `DailyReward` module. It counts days in UTC from `os.time()`, which is the same on every server; never use the client's clock for rewards, since players can change it:

```lua
--!strict
-- DailyReward: login streak rules, in UTC days, with no Roblox APIs.
-- A player may claim once per UTC day; claiming on consecutive days grows the streak,
-- missing a day resets it to 1. Rewards cycle through a 7-day table.

local DailyReward = {}

local SECONDS_PER_DAY = 86_400

DailyReward.REWARDS = table.freeze({ 10, 15, 20, 30, 40, 60, 100 })

export type State = { lastClaimDay: number?, streak: number }

function DailyReward.dayOf(unixSeconds: number): number
	return unixSeconds // SECONDS_PER_DAY
end

export type Check = { canClaim: true, streak: number, reward: number }
	| { canClaim: false, secondsUntilNext: number }

function DailyReward.check(state: State, now: number): Check
	local today = DailyReward.dayOf(now)
	if state.lastClaimDay == today then
		local nextDayStart = (today + 1) * SECONDS_PER_DAY
		return { canClaim = false, secondsUntilNext = nextDayStart - now }
	end
	local streak = if state.lastClaimDay == today - 1 then state.streak + 1 else 1
	local index = (streak - 1) % #DailyReward.REWARDS + 1
	return { canClaim = true, streak = streak, reward = DailyReward.REWARDS[index] }
end

-- Apply a claim to the state; returns the reward, or nil if nothing could be claimed.
function DailyReward.claim(state: State, now: number): number?
	local result = DailyReward.check(state, now)
	if not result.canClaim then
		return nil
	end
	state.lastClaimDay = DailyReward.dayOf(now)
	state.streak = result.streak
	return result.reward
end

return DailyReward
```

The profile gains a `daily` field (`{ lastClaimDay = nil, streak = 0 }` in the defaults; a schema migration adds it for existing saves). The service exposes one remote, `ClaimDaily`:

```lua
--!strict
-- Studio · ServerScriptService/Services/DailyRewardService
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")

local DailyReward = require(ReplicatedStorage.Shared.DailyReward)
local Cooldown = require(ReplicatedStorage.Shared.Cooldown)
local PlayerDataService = require(ServerScriptService.Services.PlayerDataService)

local DailyRewardService = {}
local spam = Cooldown.new(1, os.clock) -- at most one request per second per player

local function publish(player: Player)
	local profile = PlayerDataService.get(player) :: any
	if profile == nil then
		return
	end
	local check = DailyReward.check(profile.daily, os.time())
	player:SetAttribute("DailyReady", check.canClaim)
	player:SetAttribute("DailyStreak", profile.daily.streak)
end

function DailyRewardService.start()
	local claim = (require(ReplicatedStorage.Shared.Remotes) :: any).ClaimDaily :: RemoteFunction
	claim.OnServerInvoke = function(player: Player)
		if not spam:try(player) then
			return { ok = false, message = "Slow down" }
		end
		local profile = PlayerDataService.get(player) :: any
		if profile == nil then
			return { ok = false, message = "Your data is still loading" }
		end
		local reward = DailyReward.claim(profile.daily, os.time())
		if reward == nil then
			return { ok = false, message = "Come back tomorrow" }
		end
		PlayerDataService.addShards(player, reward)
		publish(player)
		return { ok = true, message = `Day {profile.daily.streak} reward: {reward} shards`, reward = reward }
	end

	-- Refresh the "ready" flag for everyone every minute, so it turns on at midnight UTC.
	task.spawn(function()
		while true do
			for _, player in Players:GetPlayers() do
				publish(player)
			end
			task.wait(60)
		end
	end)
	Players.PlayerRemoving:Connect(function(player)
		spam:forget(player)
	end)
end

return DailyRewardService
```

The client shows a glowing gift button when `DailyReady` is true and the streak from `DailyStreak`. Two subtleties: `claim` checks and updates the profile with no yield in between, so two requests cannot both claim; and the day boundary is midnight UTC for everyone, which you should tell players in the interface ("Next reward in 3:12:05", using `Format.clock` with `secondsUntilNext`).

### 15.10 Practising failure

Data code is only trustworthy if you have seen it fail safely. Before launch, rehearse:

- **Data stores down.** Make `tryLoad` fail on purpose (a temporary `error("test")` at its top). Does the player get kicked with a friendly message after the retries, rather than playing on default data?
- **Server crash mid-session.** In a live test server, use the Creator Hub to shut down servers while you play. Rejoin: how much progress was lost? It should be at most one autosave interval.
- **Fast server hop.** Leave and immediately join another server (or teleport between places). Does the new server wait for the lock and load your latest data?
- **Corrupt value.** In Studio, set your shards to `0/0` with the command bar and leave. Did `isSaveable` refuse to save, and does the old good save load next time?
- **Future version.** Save a profile with `version = 99` (in a test store). Does the server refuse to load it, instead of overwriting it?

Write down what happened each time. These drills find the bugs that otherwise surface as angry messages from players who lost a week of progress.

### 15.11 Common mistakes

- **`SetAsync` for player data.** Use `UpdateAsync` so you can check what is stored before you overwrite it.
- **Saving on every change.** Batch changes in memory; save on a timer, on leave and at shutdown.
- **Playing on default data after a failed load.** The player's next save destroys their real progress.
- **No session lock.** Fast server hops lose or duplicate progress.
- **Storing Roblox types.** `Vector3`, `Color3` and instances are not JSON; convert to plain tables.
- **Keys from names.** Usernames change; key by `UserId`.
- **Studio writing to live data.** Use a separate test place, or ProfileStore's mock (Chapter 20).
- **Forgetting `BindToClose`.** Every update shuts servers down; without it, the last minute of play on each server is lost.

### Exercises

1. Add a `TotalCollected` attribute to `PlayerDataService.publish` so `LeaderboardService` can read it, and explain why reading it from the attribute in `PlayerRemoving` is safe.
2. `profile.receipts` grows forever as a player buys developer products. Change the schema (version 4) so receipts store `{ [purchaseId]: timestamp }`, and prune entries older than 30 days when the profile loads. Write the migration and a test for it.
3. Write an admin command handler (server only, for your own `UserId`) that restores a player's profile to the version saved before a given time, using `ListVersionsAsync` and `GetVersionAsync`. Why must the player be offline when you do this?
4. In `onPlayerRemoving`, what would happen if the code did not wait for `session.saving`? Construct the sequence of events that loses data.
5. Explain why the shop must not call a data store when a player buys an upgrade, and what the player loses if the server crashes one minute after the purchase. How would you shorten that window without blowing the budget?
6. Add the `daily` field to `DataSchema` as version 4 (or the next free version): update `default`, write the migration, and add a test showing an old save gains `daily = { lastClaimDay = nil, streak = 0 }`.
7. Build the daily reward window on the client: a button that is visible and glowing when `DailyReady` is true, which calls `ClaimDaily` and shows the result with the toast from Chapter 13. When not ready, show "Next reward in H:MM:SS". How does the client know how long to wait without trusting its own clock?
8. Run the "corrupt value" drill from section 15.10 in your head against the code in section 15.6: trace exactly which function stops the corrupt save, and what the player has after rejoining.

## Chapter 16: Places, teleports and cross-server features

One server holds at most a few dozen players, but an experience can run thousands of servers at once and contain several places. This chapter covers teleporting players between places and servers, passing data along, talking between servers with `MessagingService`, sharing fast-changing data with `MemoryStoreService`, and awarding badges. Shard Rush gains a lobby, a live global leaderboard, a cross-server announcement when someone finds an epic shard, and badges.

### 16.1 Experiences, places and servers

An experience has one *start place*, where players arrive when they click Play, and may have more places: a lobby and several arenas, a hub and dungeons. Add places in Studio's **Asset Manager** (or the Creator Hub), and publish each one. All places in an experience share its data stores, memory stores, badges, products and passes.

Each place runs as many servers as it needs. Roblox chooses which server a joining player lands in; teleports let *you* choose: a specific place, a specific server, or a *reserved server* that only your teleports can reach (private matches, dungeon runs).

### 16.2 Teleporting

Teleports happen on the server with `TeleportService:TeleportAsync(placeId, players, teleportOptions?)`. It yields, can fail, and should be retried:

```lua
--!strict
-- Studio · ServerScriptService/Services/TeleportHelper
local TeleportService = game:GetService("TeleportService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Retry = require(ReplicatedStorage.Shared.Retry)

local TeleportHelper = {}

function TeleportHelper.send(placeId: number, players: { Player }, options: TeleportOptions?): boolean
	local ok, err = Retry.call(function()
		return TeleportService:TeleportAsync(placeId, players, options)
	end, { attempts = 5, baseDelay = 1, maxDelay = 4, wait = task.wait })
	if not ok then
		warn(`Teleport to {placeId} failed: {err}`)
	end
	return ok
end

-- Some teleports fail after starting, without an error from TeleportAsync.
TeleportService.TeleportInitFailed:Connect(function(player: Player, result: Enum.TeleportResult, message: string)
	warn(`Teleport failed for {player.UserId}: {result.Name} {message}`)
	-- Flooded: retry after a longer wait. Failure: retry soon. Other results: report, do not retry.
end)

return TeleportHelper
```

`TeleportOptions` chooses the destination server and carries data:

- `ServerInstanceId` targets a specific public server (to join a friend, for example).
- `ReservedServerId` targets a reserved server. Generate an id with `HttpService:GenerateGUID(false)` and reuse it for every teleport that should reach the same server, such as all members of one match.
- `SetTeleportData(data)` attaches a table that arrives with the player.

On arrival, read the data on the server in `PlayerAdded` with `player:GetJoinData().TeleportData`, or on the client with `TeleportService:GetLocalPlayerTeleportData()`.

**Teleport data is not secure.** It passes through the client, unencrypted, and a cheater can change it. Use it for harmless hints (which arena was chosen, a party id to group players), never for currency, inventory or permissions. Valuable state travels through data stores: the old server saves when the player leaves, and the new server loads. Chapter 15's session lock makes that hand-over safe: the new server waits until the old server's final save has released the lock.

Teleports work in Studio's Test and Team Test modes (the destination opens as another test server), but only between places in the same experience, and some features, such as private server teleports, do not.

### 16.3 MessagingService: talking between servers

`MessagingService` lets servers of the same experience publish messages on named topics and subscribe to them:

```lua
--!strict
-- Studio · cross-server publish and subscribe
local MessagingService = game:GetService("MessagingService")

local ok, connection = pcall(function()
	return MessagingService:SubscribeAsync("Announcements", function(message)
		-- message.Data is what was published; message.Sent is the Unix time it was sent
		print("announcement:", message.Data, "sent at", message.Sent)
	end)
end)

local function announce(text: string)
	pcall(function()
		MessagingService:PublishAsync("Announcements", text)
	end)
end
```

Its limits shape what it is for:

- **Best effort.** Delivery is not guaranteed and usually takes a second or two. Never rely on it for anything that must happen, such as granting items.
- **Small.** Messages are at most 1 kB; topic names 1 to 80 characters.
- **Rate-limited.** A server may send `600 + 240 × players` messages per minute; each topic can receive `40 + 80 × servers` per minute across the experience.

Good uses: global announcements, "a friend joined server X", invalidating caches, admin commands to every server ("shut down for update in 5 minutes"). Bad uses: anything transactional, anything high-frequency.

### 16.4 MemoryStoreService: shared, fast, temporary

Memory stores (introduced in Chapter 15) hold data shared by all servers, with low latency and automatic expiry (at most 45 days). Three structures:

- **Sorted maps**: key-value pairs kept in order, by key or by an optional *sort key*. Live leaderboards, server lists.
- **Queues**: first-in, first-out lists with invisibility timeouts. Matchmaking queues, job queues.
- **Hash maps**: unordered key-value storage at higher volume. Shared caches, counters.

A sorted map's main calls:

| Call | Effect |
| --- | --- |
| `MemoryStoreService:GetSortedMap(name)` | Get a map |
| `map:SetAsync(key, value, expiration, sortKey?)` | Set a value, alive for `expiration` seconds, ordered by `sortKey` if given |
| `map:GetAsync(key)` | Returns the value and sort key |
| `map:UpdateAsync(key, transform, expiration)` | Read-modify-write, retried on conflict; return `nil` to cancel |
| `map:GetRangeAsync(direction, count, lower?, upper?)` | Up to 200 items in order |
| `map:RemoveAsync(key)` | Delete |

Memory stores have their own request and memory quotas, which grow with the number of players in the experience. Treat failures like data store failures: `pcall`, and degrade gracefully (show the last good leaderboard).

### 16.5 Badges

Badges are achievements shown on a player's profile. Create them in the Creator Hub, in your experience's badges section (they need an icon, name and description; check the Creator Hub for current limits and any cost), then award them from the server:

```lua
--!strict
-- Studio · awarding a badge once
local BadgeService = game:GetService("BadgeService")

local function awardOnce(player: Player, badgeId: number)
	task.spawn(function()
		local okHas, has = pcall(BadgeService.UserHasBadgeAsync, BadgeService, player.UserId, badgeId)
		if okHas and not has then
			local okAward, err = pcall(BadgeService.AwardBadgeAsync, BadgeService, player.UserId, badgeId)
			if not okAward then
				warn(`Badge {badgeId} award failed for {player.UserId}: {err}`)
			end
		end
	end)
end
```

Rules from the reference: `AwardBadgeAsync` runs only on the server, only for a player currently in the experience, only for an enabled badge belonging to this experience, and is rate-limited (`50 + 35 × users` per minute). It returns `true` when awarded. Checking `UserHasBadgeAsync` first avoids wasted calls; Roblox does not award a badge twice either way. The older `AwardBadge` and `UserHasBadge` names are deprecated.

Award badges for genuine achievements ("Collected an epic shard", "Won a round", "Reached 10,000 shards"), not just for joining; players value badges that mean something.

### 16.6 Shard Rush: a lobby and arenas

Shard Rush becomes two places: a **Lobby** (the start place), where players gather, see the leaderboards and buy upgrades, and an **Arena** place where rounds run. A portal pad in the lobby groups waiting players and sends them together to a reserved arena server:

```lua
--!strict
-- Studio · Lobby place: ServerScriptService/Services/PortalService
local HttpService = game:GetService("HttpService")
local Players = game:GetService("Players")
local ServerScriptService = game:GetService("ServerScriptService")

local TeleportHelper = require(ServerScriptService.Services.TeleportHelper)

local ARENA_PLACE_ID = 0 -- your Arena place id
local GROUP_SIZE = 6
local WAIT_TIME = 20

local PortalService = {}
local waiting: { Player } = {}

local function launch()
	local group = table.clone(waiting)
	table.clear(waiting)
	if #group == 0 then
		return
	end
	local options = Instance.new("TeleportOptions")
	options.ReservedServerId = HttpService:GenerateGUID(false)
	options:SetTeleportData({ arena = "Crystal Caves" }) -- harmless hint only
	TeleportHelper.send(ARENA_PLACE_ID, group, options)
end

function PortalService.join(player: Player)
	if table.find(waiting, player) then
		return
	end
	table.insert(waiting, player)
	if #waiting >= GROUP_SIZE then
		launch()
	end
end

function PortalService.start()
	Players.PlayerRemoving:Connect(function(player)
		local i = table.find(waiting, player)
		if i then
			table.remove(waiting, i)
		end
	end)
	task.spawn(function()
		while true do
			task.wait(WAIT_TIME)
			launch() -- send whoever is waiting, even if the group is not full
		end
	end)
end

return PortalService
```

The arena place reads the teleport data for display, and loads each player's profile through the same `PlayerDataService`: progress follows players between places because both places use the same data store. When a round ends, the arena can send players back to the lobby with `TeleportAsync(LOBBY_PLACE_ID, players)`. Share code between the two places with packages or Rojo (Chapter 19), so they never run different versions of `DataSchema`.

### 16.7 Shard Rush: a live global leaderboard

Chapter 15's all-time leaderboard updates every couple of minutes from an ordered data store. A *live* board of the best collectors in the last hour, across all servers, uses a memory store sorted map with the player's score as the sort key:

```lua
--!strict
-- Studio · ServerScriptService/Services/LiveBoardService
local MemoryStoreService = game:GetService("MemoryStoreService")
local ServerScriptService = game:GetService("ServerScriptService")

local ShardService = require(ServerScriptService.Services.ShardService)

local board = MemoryStoreService:GetSortedMap("LiveTopCollectors")
local EXPIRY = 60 * 60 -- entries vanish an hour after their last update

local LiveBoardService = {}
LiveBoardService.top = {} :: { { name: string, score: number } }

local pending: { [Player]: number } = {} -- shards collected since the last flush

local function flush()
	for player, amount in pending do
		pending[player] = nil
		local key = tostring(player.UserId)
		pcall(function()
			board:UpdateAsync(key, function(old: any, oldSortKey: any)
				local score = (if type(oldSortKey) == "number" then oldSortKey else 0) + amount
				return { name = player.DisplayName }, score -- value, then new sort key
			end, EXPIRY)
		end)
	end
end

local function refresh()
	local ok, items = pcall(function()
		return board:GetRangeAsync(Enum.SortDirection.Descending, 10)
	end)
	if ok then
		local top = {}
		for _, item in items do
			table.insert(top, { name = item.value.name, score = item.sortKey })
		end
		LiveBoardService.top = top
	end
end

function LiveBoardService.start()
	ShardService.collected:connect(function(player, amount)
		pending[player] = (pending[player] or 0) + amount
	end)
	while true do
		task.wait(15)
		flush()   -- batch: one update per active player every 15 seconds
		refresh()
	end
end

return LiveBoardService
```

Batching matters: writing on every pickup would burn the memory store quota with a busy server. Fifteen seconds of delay is invisible on a leaderboard.

### 16.8 Shard Rush: announcements and badges

When anyone, anywhere, collects an epic shard, every server shows a ticker message, and the collector earns a badge the first time:

```lua
--!strict
-- Studio · ServerScriptService/Services/AnnouncementService
local MessagingService = game:GetService("MessagingService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")
local BadgeService = game:GetService("BadgeService")

local Remotes = require(ReplicatedStorage.Shared.Remotes)
local ShardService = require(ServerScriptService.Services.ShardService)

local TOPIC = "EpicShards"
local EPIC_BADGE_ID = 0 -- your badge id
local EPIC_VALUE = 25

local AnnouncementService = {}

function AnnouncementService.start()
	local announce = (Remotes :: any).Announcement :: RemoteEvent

	pcall(function()
		MessagingService:SubscribeAsync(TOPIC, function(message)
			if type(message.Data) == "string" and #message.Data <= 100 then
				announce:FireAllClients(message.Data)
			end
		end)
	end)

	ShardService.collected:connect(function(player: Player, amount: number)
		if amount < EPIC_VALUE then
			return
		end
		task.spawn(function()
			pcall(MessagingService.PublishAsync, MessagingService, TOPIC,
				`{player.DisplayName} found an epic shard!`)
			local okHas, has = pcall(BadgeService.UserHasBadgeAsync, BadgeService, player.UserId, EPIC_BADGE_ID)
			if okHas and not has then
				pcall(BadgeService.AwardBadgeAsync, BadgeService, player.UserId, EPIC_BADGE_ID)
			end
		end)
	end)
end

return AnnouncementService
```

Display names are already moderated by Roblox, so the announcement text needs no further filtering; any text players type themselves would (Chapter 21). The subscriber checks the message type and length anyway: other servers run your code, but defensive checks cost nothing. Epic shards are rare (2%), so the publish rate stays far below the limits; if a future event made them common, rate-limit announcements per server.

### 16.9 Common mistakes

- **Trusting teleport data.** It passes through the client. Never put anything valuable in it.
- **Saving after the teleport starts.** A player leaving by teleport triggers `PlayerRemoving` like any other exit, and your normal final save runs. Do not add a second save in the teleport code that could race with it.
- **Using MessagingService as a database.** Messages can be lost. Use it for notifications; keep state in data or memory stores.
- **Writing memory stores on every event.** Batch and flush on a timer.
- **Awarding badges from the client.** It fails; badges are awarded on the server.

### Exercises

1. Add a "Return to lobby" `ProximityPrompt` in the arena that teleports the player who triggers it back to the lobby place, with retries.
2. Make party play work: a lobby `PartyService` lets one player invite others, and the portal teleports a whole party into the same reserved server. Which `TeleportOptions` property keeps them together?
3. Write `ServerListService` for the lobby that every 30 seconds writes this server's player count to a memory store sorted map (key: `game.JobId`, expiring after 60 seconds), and shows the five busiest servers. Why does the expiry matter?
4. Award a "Shard Tycoon" badge when a player's `totalCollected` passes 10,000. Where in the code should the check live so it runs at the right moment and not on every frame?
5. An admin wants to send a message to every server: "Servers restarting for an update in 2 minutes". Write the server code, and restrict who can trigger it.

## Chapter 17: Monetization basics

Roblox games earn Robux, which creators can exchange for real money through the Developer Exchange program once they meet its requirements. This chapter covers the two products you will build first, game passes and developer products, the code that grants them safely, and the rules that keep monetization fair to players, many of whom are young.

### 17.1 How money flows

Players buy Robux from Roblox. When they spend Robux in your game, Roblox keeps a share and credits the rest to the experience's owner (you or your group). Other income routes exist (Premium Payouts based on time Roblox Premium members spend in your game, subscriptions, rewarded and immersive ads, selling avatar items), and Roblox changes their terms over time, so read the current Monetization pages in the Creator Hub documentation before planning around any of them. This chapter sticks to the two building blocks every game uses.

| Product | Bought | Good for |
| --- | --- | --- |
| **Game pass** | Once, owned permanently (unless it was a free trial) | Ongoing perks: double rewards, a VIP area, an extra slot |
| **Developer product** | Any number of times | Consumables: currency bundles, revives, boosts |

Both are created in the Creator Hub under your experience's **Monetization** section, after the experience is published. Each gets an id you use in code, an icon (up to 512 by 512 pixels, important details inside the circle), a name, a description and a price in Robux.

### 17.2 Game passes

Ownership is checked with `MarketplaceService:UserOwnsGamePassAsync(userId, passId)`, which yields and can fail, so wrap it in `pcall`. A purchase is started on the client with `MarketplaceService:PromptGamePassPurchase(player, passId)`; Roblox shows its own confirmation, and the server learns of the result through the `PromptGamePassPurchaseFinished(player, passId, wasPurchased)` event.

Three rules from Roblox's guidance:

- **Do not save "owns the pass" in your data store.** Passes can be offered as free trials: during a trial `UserOwnsGamePassAsync` returns true, and no event fires when the trial ends. A saved flag would keep the perk forever.
- **Check when it matters** (on join, at spawn, when the perk is used). Roblox caches the answer, so repeated checks are cheap.
- **If the check fails, deny the perk for now** and check again later.

So pass benefits are applied at runtime, from a fresh ownership check, never stored. Anything that should be permanent after purchase (a permanent item or a currency grant) belongs to a developer product, whose receipts you do store.

### 17.3 Developer products and receipts

A developer product purchase is started on the client with `MarketplaceService:PromptProductPurchase(player, productId)`. Roblox charges the player and then delivers a *receipt* to one of your servers. You must grant the product and tell Roblox you did. Until you do, Roblox keeps the receipt unresolved and delivers it again later, for example the next time the player joins.

There are two ways to receive receipts:

- **`MarketplaceService:BindReceiptHandler(Enum.ReceiptType.DeveloperProduct, handler, productIds?)`** is the newer API. You can bind a separate handler per product (the optional array of product ids) plus one catch-all, and it returns a connection. The handler receives a receipt dictionary (`PurchaseId`, `PlayerId`, `ProductId`, `CurrencySpent`, `CurrencyType`, `PlaceIdWherePurchased`...) and returns `Enum.ReceiptDecision.Processed` when the item has been granted, or `Enum.ReceiptDecision.NotProcessedYet` to have the receipt delivered again later.
- **`MarketplaceService.ProcessReceipt`** is the original callback, set once by one server script. It receives the same kind of receipt and returns `Enum.ProductPurchaseDecision.PurchaseGranted` or `NotProcessedYet`. It still works; receipts that no bound handler claims fall through to it, so you can adopt the newer API gradually.

Never grant products from `PromptProductPurchaseFinished`. It fires when the prompt closes and does not prove a purchase succeeded.

### 17.4 Granting exactly once

Receipts can arrive more than once: Roblox retries until it hears `Processed`, a handler can fail half-way, a server can crash after granting but before replying. Your grant must therefore be *idempotent*: delivering the same receipt twice must grant once. The key is `PurchaseId`, unique per purchase. Record which ids you have granted, in the player's saved profile, and skip ids you have seen. The tested `Receipts` module does exactly this:

```lua
--!strict
-- Tested · ReplicatedStorage/Shared/Receipts (server use only)
export type Grant = (productId: number) -> boolean

export type ReceiptLike = { PurchaseId: string, ProductId: number }

local Receipts = {}

-- `granted` is the profile's set of PurchaseIds already handled.
-- Returns true when the purchase is now (or was already) granted.
function Receipts.apply(granted: { [string]: boolean }, receipt: ReceiptLike, grant: Grant): boolean
	if granted[receipt.PurchaseId] then
		return true -- already granted on an earlier delivery: do not grant twice
	end
	local ok = grant(receipt.ProductId)
	if ok then
		granted[receipt.PurchaseId] = true
	end
	return ok
end

return Receipts
```

The order of the final steps matters too. Grant and record in memory, **save the profile**, and only then return `Processed`. If you returned `Processed` first and the server crashed before the next autosave, the player would have paid and lost the item, and Roblox would never redeliver. If the save fails, return `NotProcessedYet`: the receipt comes back later, the recorded `PurchaseId` (if this server is still running) prevents a double grant, and if the server crashed, both the grant and the record were lost together, so granting again is correct.

### 17.5 Shard Rush: MonetizationService

Shard Rush sells a **Double Shards** game pass and a **250 Shards** developer product. Create both in the Creator Hub and put their ids in the constants:

```lua
--!strict
-- Studio · ServerScriptService/Services/MonetizationService
local MarketplaceService = game:GetService("MarketplaceService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")

local Receipts = require(ReplicatedStorage.Shared.Receipts)
local PlayerDataService = require(ServerScriptService.Services.PlayerDataService)

local PASS_DOUBLE_SHARDS = 0       -- replace with your game pass id
local PRODUCT_250_SHARDS = 0       -- replace with your developer product id
local PASS_RECHECK_INTERVAL = 300  -- seconds; catches free trials that ended

local MonetizationService = {}

local ownsDouble: { [Player]: boolean } = {}

local function refreshPass(player: Player)
	local ok, owns = pcall(function()
		return MarketplaceService:UserOwnsGamePassAsync(player.UserId, PASS_DOUBLE_SHARDS)
	end)
	ownsDouble[player] = ok and owns == true -- on failure, deny for now
	player:SetAttribute("DoubleShards", ownsDouble[player])
end

function MonetizationService.multiplierFor(player: Player): number
	return if ownsDouble[player] then 2 else 1
end

-- What each developer product grants. Return true only if the grant happened.
local grants: { [number]: (Player) -> boolean } = {
	[PRODUCT_250_SHARDS] = function(player)
		PlayerDataService.addShards(player, 250)
		return true
	end,
}

local function handleReceipt(receipt: { [string]: any }): Enum.ReceiptDecision
	local player = Players:GetPlayerByUserId(receipt.PlayerId)
	if player == nil then
		return Enum.ReceiptDecision.NotProcessedYet -- they left; deliver again next time
	end
	local profile = PlayerDataService.get(player)
	if profile == nil then
		return Enum.ReceiptDecision.NotProcessedYet -- data not loaded yet
	end
	local grant = grants[receipt.ProductId]
	if grant == nil then
		warn(`No grant defined for product {receipt.ProductId}`)
		return Enum.ReceiptDecision.NotProcessedYet
	end

	local granted = Receipts.apply(profile.receipts, {
		PurchaseId = tostring(receipt.PurchaseId),
		ProductId = receipt.ProductId,
	}, function()
		local ok, result = pcall(grant, player)
		return ok and result == true
	end)
	if not granted then
		return Enum.ReceiptDecision.NotProcessedYet
	end

	-- Persist before telling Roblox it is done.
	if PlayerDataService.saveNow(player) then
		return Enum.ReceiptDecision.Processed
	end
	return Enum.ReceiptDecision.NotProcessedYet
end

function MonetizationService.start()
	MarketplaceService:BindReceiptHandler(Enum.ReceiptType.DeveloperProduct, handleReceipt)

	local function onPlayerAdded(player: Player)
		refreshPass(player)
	end
	Players.PlayerAdded:Connect(onPlayerAdded)
	for _, player in Players:GetPlayers() do
		task.spawn(onPlayerAdded, player)
	end
	Players.PlayerRemoving:Connect(function(player)
		ownsDouble[player] = nil
	end)

	MarketplaceService.PromptGamePassPurchaseFinished:Connect(function(player, passId, wasPurchased)
		if wasPurchased and passId == PASS_DOUBLE_SHARDS then
			refreshPass(player)
		end
	end)

	task.spawn(function()
		while true do
			task.wait(PASS_RECHECK_INTERVAL)
			for _, player in Players:GetPlayers() do
				task.spawn(refreshPass, player)
			end
		end
	end)
end

return MonetizationService
```

Wire the multiplier into collection where `ShardService.collected` is connected:

```lua
-- Studio · connecting pickups to data and the pass (for example in PlayerDataService.start)
local ShardService = require(ServerScriptService.Services.ShardService)
local MonetizationService = require(ServerScriptService.Services.MonetizationService)

ShardService.collected:connect(function(player: Player, amount: number)
	PlayerDataService.addShards(player, amount * MonetizationService.multiplierFor(player))
end)
```

Make that connection in an `init` or `start` function, not at the top of `PlayerDataService`, because `MonetizationService` requires `PlayerDataService` and a top-level require back would be circular (Chapter 6). A neat home is a small `GameplayLinks` service whose only job is connecting other services' signals.

The `PurchaseId` is converted with `tostring` because profile keys are saved as JSON object keys, which must be strings.

### 17.6 The client side: offering products

Prompts come from the client, usually from a button in the shop window. The client may check pass ownership to show "Owned" instead of a price, but that check is presentation only; the server decides the perk.

```lua
--!strict
-- Studio · ShopController additions: buying the pass and the bundle
local MarketplaceService = game:GetService("MarketplaceService")
local Players = game:GetService("Players")

local PASS_DOUBLE_SHARDS = 0  -- same ids as the server; keep them in a shared Config module
local PRODUCT_250_SHARDS = 0

local localPlayer = Players.LocalPlayer

local function buyDoubleShards()
	if localPlayer:GetAttribute("DoubleShards") == true then
		return -- already owned; the button should say so
	end
	MarketplaceService:PromptGamePassPurchase(localPlayer, PASS_DOUBLE_SHARDS)
end

local function buyShardBundle()
	MarketplaceService:PromptProductPurchase(localPlayer, PRODUCT_250_SHARDS)
end
```

Product and pass ids are not secret. Put them in a shared `Config` module in `ReplicatedStorage/Shared` so the client and server cannot disagree.

Prices and names can be read at runtime with `MarketplaceService:GetProductInfoAsync(id, Enum.InfoType.Product)` (or `Enum.InfoType.GamePass`), so your shop shows the current price even if you change it in the Creator Hub. Roblox may show players localised prices through its own price optimisation features; reading prices at runtime keeps your interface honest.

### 17.7 Testing purchases

In Studio, purchase prompts run in a test mode: you can complete a "purchase" without spending Robux, and receipts are delivered to your handler, so the whole flow, including idempotency, can be tested. Things worth testing deliberately:

- Buy the bundle, then stop the test before the save completes. Restart: is the receipt redelivered and granted once?
- Make the handler return `NotProcessedYet` once on purpose. Is the second delivery granted, and only once?
- Buy the pass mid-session. Does the multiplier change without rejoining?

### 17.8 Rules and fairness

Roblox has firm policies, and your audience includes children. Follow them, and go further where your conscience says to:

- **Paid random items** (loot boxes, egg hatching, spin wheels, chests, luck boosts bought directly or with currency bought with Robux) must show every outcome and its odds as percentages before purchase. In some regions they are not allowed at all: check `PolicyService:GetPolicyInfoForPlayerAsync(player)` and its `ArePaidRandomItemsRestricted` field, and offer a non-random alternative or hide the feature. Shard Rush's random shard rarities are fine because no money is involved in them.
- **Every purchase must give real benefit.** No selling things the player cannot use.
- **No misleading prompts.** Do not disguise purchase buttons, fake countdowns or pressure players with false scarcity. Roblox's Advertising Standards and Community Standards apply inside your game.
- **Do not make the game unplayable without paying.** Players who feel squeezed leave, and they tell their friends. Sell convenience, cosmetics and speed, not the ability to play.

### 17.9 Designing a small economy

Monetization works best on top of a healthy in-game economy. Think in *sources* (where currency comes from) and *sinks* (where it goes):

- **Sources** in Shard Rush: collecting shards (1, 5 or 25 each, doubled by the pass), daily rewards (Chapter 15), round wins (Chapter 21), and the 250-shard bundle.
- **Sinks**: upgrades, with costs growing geometrically (`baseCost × growth^level`), and later cosmetics.

Some principles:

- **Measure the earn rate.** With ~30 shards on the field and fast collection, an active player might earn a few hundred shards in a round. Log `AnalyticsService:LogEconomyEvent` for every source and sink (Chapter 19) and look at real numbers, not guesses.
- **Price paid items against play time.** If the 250-shard bundle equals ten minutes of play, it sells convenience. If it equals ten hours, players feel the free path is a trap.
- **Make sinks grow.** Geometric upgrade costs keep shards meaningful as players earn more. Linear costs let currency pile up and lose value.
- **Never sell what players can lose to others.** Paid items that can be stolen, or currency that vanishes on death, generate anger and refund requests.
- **Keep paid power modest in competitive modes.** Double Shards speeds up progress; it does not let a payer win a round against better players, because round winners are decided by shards collected *in the round*, before multipliers if you choose (Exercise 6).

The tested `Upgrades` module is the single place costs live, so rebalancing is a one-line change that the shop interface and the server both pick up.

### 17.10 Showing live prices

Prices can change in the Creator Hub, and Roblox may show regional prices. Read them at runtime rather than hard-coding them in the interface:

```lua
--!strict
-- Studio · ReplicatedStorage/Controllers/PriceCache (client)
local MarketplaceService = game:GetService("MarketplaceService")

local PriceCache = {}
local cache: { [string]: { price: number?, name: string, at: number } } = {}
local MAX_AGE = 300

function PriceCache.get(id: number, infoType: Enum.InfoType): (number?, string?)
	local key = `{infoType.Name}:{id}`
	local entry = cache[key]
	if entry and os.clock() - entry.at < MAX_AGE then
		return entry.price, entry.name
	end
	local ok, info = pcall(function()
		return MarketplaceService:GetProductInfoAsync(id, infoType)
	end)
	if not ok or type(info) ~= "table" then
		return nil, nil
	end
	cache[key] = { price = info.PriceInRobux, name = info.Name, at = os.clock() }
	return info.PriceInRobux, info.Name
end

return PriceCache
```

The shop shows `PriceCache.get(Config.PRODUCT_250_SHARDS, Enum.InfoType.Product)` next to the bundle, and `Enum.InfoType.GamePass` for the pass. If the call fails, show the button without a price rather than a wrong one. The purchase prompt itself always shows the real price before the player confirms.

### 17.11 Common mistakes

- **Granting products from `PromptProductPurchaseFinished`.** It fires when the prompt closes, not when Roblox charges. Use receipts.
- **Returning `Processed` before saving.** A crash then loses a paid item forever.
- **No idempotency.** Duplicate receipts grant twice. Record `PurchaseId`s.
- **Saving pass ownership.** Free trials end silently; check at runtime.
- **Hard-coded ids scattered through scripts.** Keep them in one shared `Config` module.
- **Testing purchases only in Studio.** Test once more in a private live server after publishing, with the real product ids.
- **Paid random items without odds**, or in regions where they are restricted.

### Exercises

1. Add a "Revive" developer product that, when bought, restores the buyer's character at the spot where they died. What must the handler do if the player has already respawned by the time the receipt arrives?
2. Write the same receipt handling with the legacy `ProcessReceipt` callback instead of `BindReceiptHandler`, returning `Enum.ProductPurchaseDecision` values.
3. Move the pass and product ids into a shared `Config` module, frozen with `table.freeze`, and update both the server and the client to use it.
4. A player claims they bought 250 shards and did not get them. List the places in your code and data you would look to find out what happened, in order.
5. Design a "Lucky Crate" that costs 50 in-game shards (earned only by playing, never bought with Robux). Does the paid random items policy apply? What changes if you later add a developer product that sells shards?
6. Decide whether the Double Shards pass should count towards a player's round score (Chapter 21) or only their saved shards. Argue both sides, then implement your choice by passing the right amount to each signal handler.
7. Add a second bundle (1,000 shards) to `grants` and `Config`, and show both bundles in the shop with live prices from `PriceCache`. What happens in your shop if `GetProductInfoAsync` fails?

## Chapter 18: Performance

Most Roblox players are on phones, many of them several years old, on mobile networks. A game that runs smoothly on your PC can stutter, overheat or run out of memory on theirs. This chapter shows how to measure where time and memory go, then the fixes that matter most on Roblox: less per-frame work, streaming, lighter rendering, less network traffic, no leaks, and parallel and native code where they help.

### 18.1 Measure first

Never optimise on a guess. Roblox gives you good tools:

- **Developer Console** (F9 in a running game, or `/console` in chat). Its tabs show client and server logs, memory by category, network traffic, and script activity. The server-side views are available to you in your own live servers.
- **MicroProfiler** (Ctrl+Alt+F6 on Windows, Cmd+Option+F6 on Mac). A frame-by-frame timeline of what the engine did: physics, rendering, scripts, each labelled. Spikes show as tall bars; pause and click into one to see what took the time. Wrap your own code in `debug.profilebegin("Label")` and `debug.profileend()` to make it show up by name.
- **Script Profiler** (in the Developer Console) samples which functions use CPU over a period.
- **Studio's Device emulator** previews screen sizes but not phone performance. Test on a real low-end phone before you ship. It is the single most useful performance test you can run.

Measure in a realistic situation: a full server, a long session, the busiest part of your map.

### 18.2 Frame budgets

At 60 frames per second each frame has about 16.7 milliseconds for everything: input, scripts, physics, rendering. On the server, script time shows as lag for everyone (late physics, delayed responses, rubber-banding). The common script mistakes:

- **One `Heartbeat` connection per object.** A thousand connections cost far more than one connection that loops over a thousand objects, because each connection has overhead. Group per-frame work in one handler per system, as `ShardVisuals` does.
- **Polling instead of events.** `while true do if door.Open then ... end task.wait() end` checks sixty times a second for something that changes once a minute. Listen for the change.
- **Doing every-frame what could be done every few frames.** Shard pickups check ten times a second, not sixty, and nobody notices. Spread expensive work (such as AI path updates) across frames: update a fifth of the enemies each frame.
- **Scanning the world in Luau.** `for _, part in workspace:GetDescendants()` every frame is slow. Use spatial queries (`GetPartBoundsInRadius`), tags (`CollectionService`) or your own lists.
- **Creating and destroying many instances quickly.** Instance creation is not free. For bullets, effects and similar short-lived objects, keep a pool and reuse them.

### 18.3 Streaming

With `Workspace.StreamingEnabled` on (the default for new places), each client receives only the parts of the world near it, and the engine streams regions in and out as players move. Big maps load faster, use less memory on phones, and render less. The cost is that **client code cannot assume a part in Workspace exists**.

The settings that matter:

| Setting | Meaning |
| --- | --- |
| `StreamingTargetRadius` | How far around the player the engine tries to keep streamed in. |
| `StreamingMinRadius` | The area streamed in with highest priority. |
| `StreamOutBehavior` | Whether to stream out only under memory pressure or opportunistically. |
| `Model.ModelStreamingMode` | Per model: `Default`, `Atomic` (all parts stream together), `Persistent` (always present), `PersistentPerPlayer`. |

Rules for streaming-safe client code:

- Use `WaitForChild` for things that will stream in, and handle them disappearing again.
- React to instances arriving and leaving with `CollectionService` signals (`GetInstanceAddedSignal`, `GetInstanceRemovedSignal`) or `ChildAdded`. Tags survive streaming, which makes them the natural fit.
- Make models that must arrive whole `Atomic`, and the few things every client always needs (the shop stand the shop prompt lives on) `Persistent`.
- When the server teleports a player, call `player:RequestStreamAroundAsync(position)` first so the destination is loaded when they arrive.

Shard Rush's `ShardVisuals` controller already follows these rules: it handles shards through tag signals, and a shard streaming out simply leaves its table. Mark the shard templates `Atomic` so the model and its part arrive together, and the `Arena` model's shop stand `Persistent` so `ShopController`'s `WaitForChild` always succeeds.

### 18.4 Rendering

What the client draws is often the biggest cost on phones:

- **Part and instance count.** Fewer, larger parts beat many small ones. Combine decoration into meshes.
- **Mesh detail.** `MeshPart.RenderFidelity` set to `Automatic` lets the engine use lower detail at a distance. Keep triangle counts modest.
- **Textures.** Large textures eat memory. Reuse textures across meshes, and do not use a 1024-pixel texture for something the size of a coin.
- **Shadows.** Turn off `CastShadow` on small or numerous parts (such as shards and particles); shadow casting has a real per-part cost.
- **Transparency.** Many overlapping transparent parts are expensive to draw. Avoid large stacks of semi-transparent glass, fog parts and beams.
- **Effects.** `ParticleEmitter` rates add up. A thousand particles from twenty emitters is heavy on a phone; keep rates low and lifetimes short.
- **Lighting.** Roblox scales lighting quality to the device automatically, but `Future` lighting with many shadow-casting lights still costs more than `ShadowMap` with a few.

### 18.5 Network

Every replicated change costs bandwidth for every client that receives it. A server that changes many properties every frame floods the network, and players on mobile connections feel it as lag.

- **Animate on clients.** Spinning, bobbing, tweening decorations: do these locally (Chapter 10's `ShardVisuals`, Chapter 14's tweens).
- **Send less, less often.** Send ids, not tables of data; send state changes, not continuous streams; and when you must stream, use `UnreliableRemoteEvent` and a modest rate.
- **Batch.** Ten events in one frame can be one event with a list.
- **Watch the Network tab** of the Developer Console. It shows data sent and received per second; investigate anything climbing steadily.

Physics replication of unanchored parts is also network traffic. A pile of a hundred loose crates that players kick around costs bandwidth for every crate in motion. Anchor what does not need to move.

### 18.6 Memory leaks

A *leak* is memory that should have been freed but is still referenced. Leaks make long-running servers slow down and eventually crash, and they make phones close your game. The usual sources on Roblox:

- **Connections never disconnected.** A connection to an event on an instance that outlives the handler's purpose keeps the handler, and everything it captures, alive. `Destroy()` disconnects connections on the destroyed instance, but not connections on *other* instances (such as `RunService.Heartbeat` or a player) that your handler made.
- **Tables keyed by players or instances.** `local data = {}` with `data[player] = ...` keeps every player who ever joined unless you remove them in `PlayerRemoving`. Every service in this book that keys a table by player clears it there; check yours do too.
- **Instances removed but not destroyed.** `instance.Parent = nil` keeps it in memory with its connections if anything still references it. Use `Destroy()`.
- **Caches without limits.** A cache of player names fetched for the leaderboard should have a size limit or an expiry.

A *cleanup object* (the community calls them Maids, Janitors or Troves) makes cleanup systematic: everything you create for a purpose goes into one object, and one call cleans it all up.

```lua
--!strict
-- Studio · ReplicatedStorage/Shared/Cleanup
export type Cleanup = {
	add: <T>(self: Cleanup, item: T) -> T,
	clean: (self: Cleanup) -> (),
}

local Cleanup = {}

function Cleanup.new(): Cleanup
	local items: { any } = {}
	local cleanup = {}

	function cleanup.add<T>(_self: Cleanup, item: T): T
		table.insert(items, item)
		return item
	end

	function cleanup.clean(_self: Cleanup)
		-- Clean in reverse order of creation, like unwinding a stack.
		for i = #items, 1, -1 do
			local item: any = items[i]
			local kind = typeof(item)
			if kind == "RBXScriptConnection" then
				item:Disconnect()
			elseif kind == "Instance" then
				item:Destroy()
			elseif kind == "function" then
				item()
			elseif kind == "thread" then
				pcall(task.cancel, item)
			elseif type(item) == "table" and type(item.clean) == "function" then
				item:clean()
			end
			items[i] = nil
		end
	end

	return cleanup :: Cleanup
end

return Cleanup
```

Use one per character life, per round or per open menu:

```lua
--!strict
-- Studio · a per-character cleanup
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local Cleanup = require(game:GetService("ReplicatedStorage").Shared.Cleanup)

Players.PlayerAdded:Connect(function(player)
	local life = Cleanup.new()
	player.CharacterAdded:Connect(function(character)
		life:clean()                -- end everything from the previous life
		life:add(RunService.Heartbeat:Connect(function()
			-- per-frame work for this character
		end))
		life:add(function()
			print(`{player.Name}'s life ended`)
		end)
	end)
	player.AncestryChanged:Connect(function()
		if player.Parent == nil then
			life:clean()            -- the player left
		end
	end)
end)
```

### 18.7 Parallel Luau

Roblox can run Luau on several CPU cores at once with *Parallel Luau*. Scripts placed under an `Actor` instance can switch into a parallel phase with `task.desynchronize()` (or connect with `signal:ConnectParallel(handler)`), do heavy computation there, then return to the serial phase with `task.synchronize()` to change the world.

Rules to respect:

- In the parallel phase you may read most properties but not write them, and you may not call most methods that change the world. Each API is labelled with its thread safety (Unsafe, Read Parallel, Local Safe, Safe) in the reference. Anything unlabelled is Unsafe.
- `require` cannot be called in a parallel phase; require modules at the top, in the serial phase.
- Scripts in the same actor run one after another, not at once. Real parallelism needs several actors, split by unit of work (one actor per AI agent group, per terrain chunk).
- Actors communicate with `Actor:SendMessage(topic, ...)` and `Actor:BindToMessage`/`BindToMessageParallel`, or through a `SharedTable`, which several actors can read and update without copying.

Good fits: pathfinding and AI decisions for many agents, procedural generation, many raycasts for validation. Poor fits: code that mostly changes instances, which must happen serially anyway.

### 18.8 Native code

A `--!native` comment at the top of a script (or `@native` before a function) asks the engine to compile that code to machine code instead of interpreting bytecode. It speeds up computation-heavy Luau (maths, buffer processing, tight loops) often by a large factor, and does little for code that mostly calls engine APIs. Native compilation uses more memory, and Roblox limits how much code can be compiled, so apply it to the hot modules you have measured, not everywhere. Type annotations help the native compiler generate better code for `number` and `vector` maths.

### 18.9 Shard Rush: a performance pass

Apply the chapter to the game:

1. **Cap and pool shards.** `MAX_SHARDS` is 30. Instead of `Clone()` and `Destroy()` for each, keep collected shards in `ServerStorage` and reuse them (Exercise 2).
2. **Shards cast no shadows and have no collisions.** In the templates, set `CastShadow`, `CanCollide` and `CanTouch` off; leave `CanQuery` on, because the pickup query needs it.
3. **One visual loop.** `ShardVisuals` already moves every shard in one `PreRender` handler.
4. **Streaming.** Templates `Atomic`, the shop stand `Persistent`.
5. **Network.** Shard pickups send one small event (`player, amount, position`) per pickup. If a magnet player collects ten shards at once, batch them into one event (Exercise 3).
6. **Leaks.** Every per-player table is cleared in `PlayerRemoving`. Check with a long test: Developer Console memory should level off, not climb.

### 18.10 Setting a performance budget

Decide limits before content grows, and check them as you build:

| Budget | Example target for Shard Rush | How to check |
| --- | --- | --- |
| Server script time per frame | A small fraction of the frame on a full server | MicroProfiler (server), `debug.profilebegin` labels |
| Client frame rate on a low-end phone | Steady 30+ fps, 60 on mid-range | A real device, Developer Console |
| Client memory | Well within what older phones allow; no steady growth | Developer Console memory tab over a 20-minute session |
| Network | Low, steady receive rate per client | Developer Console network tab |
| Instance count in the arena | A few thousand parts at most | `#workspace:GetDescendants()` in the command bar |

The numbers depend on your game; the habit of checking them after each feature is what matters. A feature that blows the budget gets optimised (or cut) before the next feature lands, while it is fresh in your mind.

### 18.11 Memory on phones

Phones are the first to run out of memory, and Roblox closes the game when it does, which looks like a crash to the player. The biggest consumers, in rough order:

1. **Textures and images.** Every unique image is held in memory. Reuse textures, keep sizes appropriate, and avoid dozens of large decals.
2. **Meshes.** Unique meshes and high triangle counts. Reuse meshes (a forest of the same three trees, rotated and scaled, costs little).
3. **Sounds.** Long uncompressed music tracks; load music on demand, not all at once.
4. **Instances.** Tens of thousands of parts, especially unstreamed ones.
5. **Script memory.** Leaked tables and connections (section 18.6).

Streaming (section 18.3) is the largest single lever for big maps, because it keeps distant content out of memory entirely.

### 18.12 Common mistakes

- **Optimising without measuring.** You will optimise the wrong thing.
- **One connection per object** to `Heartbeat` or `PreRender`.
- **Server-side cosmetic animation** that floods replication.
- **Unbounded tables** keyed by players, instances or requests.
- **`while true do ... task.wait() end` polling** for things that have events.
- **Thousands of tiny parts** where a few meshes would do.
- **Testing only on a fast PC.**

### Exercises

1. Wrap `ShardService`'s pickup step in `debug.profilebegin("ShardPickups")` and `debug.profileend()`, run a test with several players, and find the label in the MicroProfiler. Roughly how long does it take per check?
2. Write a `ShardPool` with `take(): Model` and `give(shard: Model)`. Given shards are parented to `ServerStorage` and reused by `take`. What must you reset on a reused shard?
3. Change `ShardService` to collect all shards for a player in one check into a list and fire one `ShardCollected` event with the list. Update the client to handle a list.
4. Find the leak: a client controller connects `localPlayer.CharacterAdded` and, inside it, connects `RunService.PreRender` to update a health bar. What grows every respawn, and how does `Cleanup` fix it?
5. Shard Rush's arena is small. Describe what you would change in `ShardVisuals` and the shop if the map grew ten times larger with streaming on.
6. Write a server command (for your own `UserId` only) that prints, for the current server: the number of players, the number of instances in Workspace, the number of shards, the number of active Scavengers (Chapter 12) and the server's memory usage from `Stats:GetTotalMemoryUsageMb()`. Run it every few minutes during a long test and look for growth.
7. The arena gets a decorative forest of 400 trees, each made of 30 parts. Estimate the instance count, then describe two ways to cut it by at least 90% without changing how the forest looks from a distance.

## Chapter 19: Architecture, testing and tooling

Shard Rush is now a dozen modules that depend on each other. This chapter steps back to look at how such a codebase is organised, how to test the parts that can be tested, and the community tools professional Roblox teams use: files on disk with Rojo, packages with Wally, linting, formatting and type checking outside Studio, and continuous integration.

### 19.1 The shape of Shard Rush

Here is the whole project as it stands, by machine:

```text
ReplicatedStorage
  Shared/
    Remotes          creates or finds every remote, typed
    Upgrades         shop rules (tested)
    WeightedPick     weighted random choice (tested)
    Signal           in-process events (tested)
    RateLimiter      token buckets (tested)
    Validate         argument checks (tested)
    Receipts         idempotent purchase grants (tested)
    Cooldown         per-key cooldowns, a metatable class (tested)
    StateMachine     the round's phases (tested)
    Retry            retries with exponential backoff (tested)
    DailyReward      login streak rules (tested)
    Format           number and time formatting (tested)
    Nearest          target choice for Scavengers (tested)
    TagBinder        components bound to tags
    Cleanup          cleanup object
    Log              tagged, levelled logging
    Config           product ids, event windows and tunable numbers
  Controllers/       client modules: Hud, Shop, Screen, Effects, ShardVisuals, Audio, Dash,
                     CameraShake, Round, DailyReward
  Client             client entry Script (RunContext = Client)
  Inputs/            InputContexts for the Input Action System
ServerScriptService
  Server             server entry Script
  Services/          PlayerData, DataSchema (tested), Shard, ShardSpawner, Shop, Character,
                     Monetization, Leaderboard, LiveBoard, MovementGuard, Strikes, CollisionSetup,
                     Round, DailyReward, Scavenger, Announcement, Teleport helper, GameplayLinks
ServerStorage
  ShardTemplates/    Common, Rare, Epic
  NPCTemplates/      Scavenger
Places               Lobby (start place) and Arena
```

Three principles hold it together:

1. **Rules live in pure modules.** Costs, curves, validation, migrations and receipt logic touch no Roblox API. They are shared by client and server where safe, and they are the code that is tested.
2. **Services own state; signals connect them.** `PlayerDataService` owns profiles; `ShardService` owns shards; they communicate through `Signal`s and a few direct calls, never by reaching into each other's tables.
3. **The client presents; the server decides.** Every controller reads replicated state (attributes, remote events) and sends intents. None of them changes anything that matters.

When a feature does not fit, the usual answer is a new service with one job, not a bigger old one.

### 19.2 Why test, and what

Most Roblox code is glue between engine objects, and is best checked by playing. The code that hurts most when wrong is different: the shop charging the wrong price, a migration corrupting saves, a receipt granted twice. That code can be written as pure functions and tested in seconds, outside Studio, every time it changes.

Shard Rush's test suite covers the thirteen pure modules with 32 tests. The tests use a tiny framework, `TestKit`, so they run on any Luau runtime:

```lua
--!strict
-- TestKit: a tiny test runner for pure Luau modules.
local TestKit = {}

local results = { passed = 0, failed = 0 }

function TestKit.test(name: string, fn: () -> ())
	local ok, err = pcall(fn)
	if ok then
		results.passed += 1
		print(`  ok    {name}`)
	else
		results.failed += 1
		print(`  FAIL  {name}: {err}`)
	end
end

function TestKit.equal(actual: any, expected: any, label: string?)
	if actual ~= expected then
		error(`{label or "value"}: expected {tostring(expected)}, got {tostring(actual)}`, 2)
	end
end

function TestKit.truthy(value: any, label: string?)
	if not value then
		error(`{label or "value"}: expected a truthy value, got {tostring(value)}`, 2)
	end
end

function TestKit.summary(): boolean
	print(`{results.passed} passed, {results.failed} failed`)
	return results.failed == 0
end

return TestKit
```

The suite needs a way to load modules by name. In Roblox you would write `require(script.Parent.Upgrades)`; in a standalone runtime you require by path. The listing uses `require("Upgrades")`, which this book's test runner resolved to `Upgrades.luau` beside the test file; with Lune, the standalone Luau runtime most Roblox developers use for scripts, the same tests use relative paths such as `require("./Upgrades")`.

Here are the two tested modules not shown in full elsewhere, then the whole suite:

```lua
--!strict
-- Upgrades: the shop's rules for Shard Rush, with no Roblox APIs,
-- so the same module runs on the server, on the client and in tests.

export type UpgradeId = "Speed" | "Magnet"

export type UpgradeDef = {
	displayName: string,
	baseCost: number,
	growth: number, -- each level costs this many times the last
	maxLevel: number,
}

local Upgrades = {}

Upgrades.Definitions = table.freeze({
	Speed = table.freeze({ displayName = "Swift Boots", baseCost = 25, growth = 1.6, maxLevel = 10 }),
	Magnet = table.freeze({ displayName = "Shard Magnet", baseCost = 40, growth = 1.8, maxLevel = 8 }),
}) :: { [UpgradeId]: UpgradeDef }

-- Cost to go from `level` to `level + 1`, rounded down to a whole shard.
function Upgrades.costOf(id: UpgradeId, level: number): number
	local def = Upgrades.Definitions[id]
	return math.floor(def.baseCost * def.growth ^ level)
end

export type BuyResult = { ok: true, cost: number } | { ok: false, reason: string }

-- Decide whether a player with `shards` and `level` may buy the next level.
function Upgrades.check(id: string, level: number, shards: number): BuyResult
	local def = (Upgrades.Definitions :: any)[id] :: UpgradeDef?
	if def == nil then
		return { ok = false, reason = "unknown upgrade" }
	end
	if level >= def.maxLevel then
		return { ok = false, reason = "already at max level" }
	end
	local cost = Upgrades.costOf(id :: UpgradeId, level)
	if shards < cost then
		return { ok = false, reason = `needs {cost} shards` }
	end
	return { ok = true, cost = cost }
end

-- Walk speed for a given Speed level (Roblox's default WalkSpeed is 16).
function Upgrades.walkSpeedFor(level: number): number
	return 16 + 2 * level
end

-- Pickup radius in studs for a given Magnet level.
function Upgrades.magnetRadiusFor(level: number): number
	return 4 + 1.5 * level
end

return Upgrades
```

```lua
--!strict
-- WeightedPick: choose an entry with probability proportional to its weight.
-- `roll` returns a number in [0, 1); on Roblox pass function() return rng:NextNumber() end.

export type Entry<T> = { value: T, weight: number }

local WeightedPick = {}

function WeightedPick.pick<T>(entries: { Entry<T> }, roll: () -> number): T
	local total = 0
	for _, entry in entries do
		assert(entry.weight > 0, "weights must be positive")
		total += entry.weight
	end
	assert(total > 0, "no entries to pick from")
	local target = roll() * total
	for _, entry in entries do
		target -= entry.weight
		if target < 0 then
			return entry.value
		end
	end
	return entries[#entries].value -- guards against rounding at the very top
end

return WeightedPick
```

```lua
--!strict
local T = require("TestKit")
local Upgrades = require("Upgrades")
local RateLimiter = require("RateLimiter")
local DataSchema = require("DataSchema")
local Signal = require("Signal")
local WeightedPick = require("WeightedPick")
local Validate = require("Validate")
local Receipts = require("Receipts")
local Cooldown = require("Cooldown")
local StateMachine = require("StateMachine")
local Retry = require("Retry")
local DailyReward = require("DailyReward")
local Format = require("Format")
local Nearest = require("Nearest")

print("Upgrades")
T.test("first Speed level costs the base cost", function()
	T.equal(Upgrades.costOf("Speed", 0), 25)
end)
T.test("costs grow geometrically and round down", function()
	T.equal(Upgrades.costOf("Speed", 1), 40)
	T.equal(Upgrades.costOf("Speed", 2), 64)
	T.equal(Upgrades.costOf("Magnet", 3), math.floor(40 * 1.8 ^ 3))
end)
T.test("check refuses unknown ids, max level and short funds", function()
	local r1 = Upgrades.check("Fly", 0, 999)
	T.equal(r1.ok, false)
	local r2 = Upgrades.check("Speed", 10, 1e9)
	T.equal(r2.ok, false)
	local r3 = Upgrades.check("Speed", 0, 24)
	T.equal(r3.ok, false)
	local r4 = Upgrades.check("Speed", 0, 25)
	T.equal(r4.ok, true)
	if r4.ok then T.equal(r4.cost, 25) end
end)
T.test("stat curves", function()
	T.equal(Upgrades.walkSpeedFor(0), 16)
	T.equal(Upgrades.walkSpeedFor(5), 26)
	T.equal(Upgrades.magnetRadiusFor(2), 7)
end)

print("RateLimiter")
T.test("allows a burst up to capacity, then refuses", function()
	local now = 0
	local limiter = RateLimiter.new(3, 1, function() return now end)
	T.equal(limiter:allow("a"), true)
	T.equal(limiter:allow("a"), true)
	T.equal(limiter:allow("a"), true)
	T.equal(limiter:allow("a"), false)
	T.equal(limiter:allow("b"), true, "other keys have their own bucket")
end)
T.test("refills over time but never above capacity", function()
	local now = 0
	local limiter = RateLimiter.new(2, 2, function() return now end)
	limiter:allow("p"); limiter:allow("p")
	T.equal(limiter:allow("p"), false)
	now = 0.5 -- half a second at 2 per second = 1 token
	T.equal(limiter:allow("p"), true)
	T.equal(limiter:allow("p"), false)
	now = 100
	T.equal(limiter:allow("p"), true)
	T.equal(limiter:allow("p"), true)
	T.equal(limiter:allow("p"), false, "capacity caps the refill")
end)

print("DataSchema")
T.test("nil or junk loads as a fresh profile", function()
	T.equal(DataSchema.load(nil).shards, 0)
	T.equal(DataSchema.load("oops").version, DataSchema.VERSION)
end)
T.test("a version 1 save migrates coins into shards", function()
	local p = DataSchema.load({ version = 1, coins = 120 })
	T.equal(p.version, 3)
	T.equal(p.shards, 120)
	T.equal((p :: any).coins, nil)
	T.equal(p.upgrades.Speed, 0)
	T.equal(p.settings.music, true, "reconcile fills settings")
end)
T.test("a save with no version counts as version 1", function()
	T.equal(DataSchema.load({ coins = 7 }).shards, 7)
end)
T.test("a current save keeps its values", function()
	local p = DataSchema.load({ version = 3, shards = 5, totalCollected = 9,
		upgrades = { Speed = 2, Magnet = 1 }, receipts = { abc = true }, settings = { music = false } })
	T.equal(p.upgrades.Speed, 2)
	T.equal(p.settings.music, false)
	T.equal(p.receipts.abc, true)
end)
T.test("a save from the future is refused", function()
	local ok = pcall(DataSchema.load, { version = 99 })
	T.equal(ok, false)
end)
T.test("defaults are fresh tables each time", function()
	local a, b = DataSchema.default(), DataSchema.default()
	a.upgrades.Speed = 4
	T.equal(b.upgrades.Speed, 0)
end)

print("Signal")
T.test("connect, fire, disconnect", function()
	local s = Signal.new() :: Signal.Signal<string, number>
	local seen = {}
	local c = s:connect(function(name, n) table.insert(seen, `{name}{n}`) end)
	s:fire("a", 1)
	c:disconnect()
	s:fire("b", 2)
	T.equal(#seen, 1)
	T.equal(seen[1], "a1")
	T.equal(c.connected, false)
end)
T.test("a handler may disconnect itself while firing", function()
	local s = Signal.new() :: Signal.Signal<>
	local count = 0
	local c
	c = s:connect(function() count += 1; c:disconnect() end)
	s:connect(function() count += 10 end)
	s:fire(); s:fire()
	T.equal(count, 21)
end)

print("WeightedPick")
T.test("roll maps onto cumulative weights", function()
	local entries = {
		{ value = "common", weight = 80 },
		{ value = "rare", weight = 18 },
		{ value = "epic", weight = 2 },
	}
	T.equal(WeightedPick.pick(entries, function() return 0 end), "common")
	T.equal(WeightedPick.pick(entries, function() return 0.799 end), "common")
	T.equal(WeightedPick.pick(entries, function() return 0.80 end), "rare")
	T.equal(WeightedPick.pick(entries, function() return 0.985 end), "epic")
	T.equal(WeightedPick.pick(entries, function() return 0.9999999 end), "epic")
end)

print("Validate")
T.test("finiteNumber rejects NaN, infinities and non-numbers", function()
	T.equal(Validate.finiteNumber(3.5), true)
	T.equal(Validate.finiteNumber(0 / 0), false)
	T.equal(Validate.finiteNumber(math.huge), false)
	T.equal(Validate.finiteNumber("3"), false)
end)
T.test("integerInRange", function()
	T.equal(Validate.integerInRange(3, 1, 5), true)
	T.equal(Validate.integerInRange(3.5, 1, 5), false)
	T.equal(Validate.integerInRange(9, 1, 5), false)
end)
T.test("shortString and oneOf", function()
	T.equal(Validate.shortString("hello", 10), true)
	T.equal(Validate.shortString(string.rep("x", 11), 10), false)
	T.equal(Validate.shortString("\255\254", 10), false, "invalid UTF-8")
	T.equal(Validate.oneOf("Speed", { "Speed", "Magnet" }), true)
	T.equal(Validate.oneOf("speed", { "Speed", "Magnet" }), false)
end)
T.test("withinDistance", function()
	T.equal(Validate.withinDistance(0, 0, 0, 3, 4, 0, 5), true)
	T.equal(Validate.withinDistance(0, 0, 0, 3, 4, 0.1, 5), false)
end)

print("Receipts")
T.test("a receipt is granted once even if delivered twice", function()
	local granted = {}
	local grants = 0
	local function grant(_productId: number): boolean grants += 1; return true end
	local receipt = { PurchaseId = "p-1", ProductId = 111 }
	T.equal(Receipts.apply(granted, receipt, grant), true)
	T.equal(Receipts.apply(granted, receipt, grant), true)
	T.equal(grants, 1)
end)
T.test("a failed grant is not recorded, so a retry can succeed", function()
	local granted = {}
	local okNow = false
	local function grant(_productId: number): boolean return okNow end
	local receipt = { PurchaseId = "p-2", ProductId = 111 }
	T.equal(Receipts.apply(granted, receipt, grant), false)
	T.equal(granted["p-2"], nil)
	okNow = true
	T.equal(Receipts.apply(granted, receipt, grant), true)
end)

print("Cooldown")
T.test("try starts the cooldown; isReady and remaining follow the clock", function()
	local now = 10
	local cd = Cooldown.new(2, function() return now end)
	T.equal(cd:try("p"), true)
	T.equal(cd:try("p"), false)
	T.equal(cd:remaining("p"), 2)
	now = 11.5
	T.equal(cd:isReady("p"), false)
	now = 12
	T.equal(cd:isReady("p"), true)
	T.equal(cd:try("p"), true)
	T.equal(cd:try("other"), true, "keys are independent")
end)
T.test("forget clears a key", function()
	local cd = Cooldown.new(100, function() return 0 end)
	cd:try("p")
	cd:forget("p")
	T.equal(cd:isReady("p"), true)
end)

print("StateMachine")
local function roundMachine()
	return StateMachine.new("waiting", {
		waiting = { "intermission" },
		intermission = { "playing", "waiting" },
		playing = { "ended" },
		ended = { "intermission", "waiting" },
	})
end
T.test("legal transitions run enter handlers with the previous state", function()
	local m = roundMachine()
	local seen = {}
	m:onEnter("playing", function(from) table.insert(seen, from) end)
	m:go("intermission")
	m:go("playing")
	T.equal(m:current(), "playing")
	T.equal(seen[1], "intermission")
end)
T.test("illegal transitions error and leave the state alone", function()
	local m = roundMachine()
	T.equal(m:can("playing"), false)
	local ok = pcall(function() m:go("playing") end)
	T.equal(ok, false)
	T.equal(m:current(), "waiting")
end)

print("Retry")
T.test("succeeds after failures, waiting with exponential backoff", function()
	local waits = {}
	local calls = 0
	local ok, value = Retry.call(function()
		calls += 1
		if calls < 3 then error("busy") end
		return "loaded"
	end, { attempts = 5, baseDelay = 1, maxDelay = 10, wait = function(s) table.insert(waits, s) end })
	T.equal(ok, true)
	T.equal(value, "loaded")
	T.equal(#waits, 2)
	T.equal(waits[1], 1)
	T.equal(waits[2], 2)
end)
T.test("gives up after the last attempt, capping delays", function()
	local waits = {}
	local ok = Retry.call(function() error("down") end,
		{ attempts = 5, baseDelay = 2, maxDelay = 5, wait = function(s) table.insert(waits, s) end })
	T.equal(ok, false)
	T.equal(#waits, 4, "no wait after the final attempt")
	T.equal(waits[4], 5, "2, 4, 5, 5")
end)

print("DailyReward")
T.test("first claim gives day 1; a second claim the same day is refused", function()
	local state = { lastClaimDay = nil, streak = 0 }
	local day0 = 20_000 * 86_400 + 3_600
	T.equal(DailyReward.claim(state, day0), 10)
	T.equal(DailyReward.claim(state, day0 + 60), nil)
	local check = DailyReward.check(state, day0 + 60)
	T.equal(check.canClaim, false)
	if not check.canClaim then T.equal(check.secondsUntilNext, 86_400 - 3_600 - 60) end
end)
T.test("consecutive days grow the streak; a gap resets it; rewards cycle", function()
	local state = { lastClaimDay = nil, streak = 0 }
	local base = 20_000 * 86_400
	for day = 0, 6 do DailyReward.claim(state, base + day * 86_400) end
	T.equal(state.streak, 7)
	T.equal(DailyReward.claim(state, base + 7 * 86_400), 10, "day 8 cycles to the first reward")
	T.equal(DailyReward.claim(state, base + 9 * 86_400), 10, "a missed day resets")
	T.equal(state.streak, 1)
end)

print("Format")
T.test("abbreviate", function()
	T.equal(Format.abbreviate(999), "999")
	T.equal(Format.abbreviate(1250), "1.2K")
	T.equal(Format.abbreviate(1999), "1.9K", "rounds down")
	T.equal(Format.abbreviate(1_000_000), "1M")
	T.equal(Format.abbreviate(15_600), "15.6K")
	T.equal(Format.abbreviate(-2500), "-2.5K")
	T.equal(Format.abbreviate(0 / 0), "0")
end)
T.test("clock and commas", function()
	T.equal(Format.clock(75), "1:15")
	T.equal(Format.clock(3725), "1:02:05")
	T.equal(Format.clock(-5), "0:00")
	T.equal(Format.commas(1234567), "1,234,567")
	T.equal(Format.commas(999), "999")
	T.equal(Format.commas(-1000), "-1,000")
end)

print("Nearest")
T.test("finds the closest unclaimed candidate within range", function()
	local o = { x = 0, y = 0, z = 0 }
	local c = {
		{ item = "a", position = { x = 10, y = 0, z = 0 } },
		{ item = "b", position = { x = 3, y = 4, z = 0 } },
		{ item = "c", position = { x = 1, y = 0, z = 0 } },
	}
	T.equal(Nearest.find(o, c), "c")
	T.equal(Nearest.find(o, c, nil, function(item) return item == "c" end), "b")
	T.equal(Nearest.find(o, c, 0.5), nil)
	T.equal(Nearest.find(o, c, 5, function(item) return item == "c" end), "b", "exactly at the limit counts")
end)

local allPassed = T.summary()
if not allPassed then error("tests failed") end
```

Running it prints:

```text
Upgrades
  ok    first Speed level costs the base cost
  ok    costs grow geometrically and round down
  ok    check refuses unknown ids, max level and short funds
  ok    stat curves
RateLimiter
  ok    allows a burst up to capacity, then refuses
  ok    refills over time but never above capacity
DataSchema
  ok    nil or junk loads as a fresh profile
  ok    a version 1 save migrates coins into shards
  ok    a save with no version counts as version 1
  ok    a current save keeps its values
  ok    a save from the future is refused
  ok    defaults are fresh tables each time
Signal
  ok    connect, fire, disconnect
  ok    a handler may disconnect itself while firing
WeightedPick
  ok    roll maps onto cumulative weights
Validate
  ok    finiteNumber rejects NaN, infinities and non-numbers
  ok    integerInRange
  ok    shortString and oneOf
  ok    withinDistance
Receipts
  ok    a receipt is granted once even if delivered twice
  ok    a failed grant is not recorded, so a retry can succeed
Cooldown
  ok    try starts the cooldown; isReady and remaining follow the clock
  ok    forget clears a key
StateMachine
  ok    legal transitions run enter handlers with the previous state
  ok    illegal transitions error and leave the state alone
Retry
  ok    succeeds after failures, waiting with exponential backoff
  ok    gives up after the last attempt, capping delays
DailyReward
  ok    first claim gives day 1; a second claim the same day is refused
  ok    consecutive days grow the streak; a gap resets it; rewards cycle
Format
  ok    abbreviate
  ok    clock and commas
Nearest
  ok    finds the closest unclaimed candidate within range
32 passed, 0 failed
```

Notice what makes these modules testable:

- **No globals from Roblox.** Where a module needs time or randomness, it takes a function (`clock`, `roll`) as a parameter. Tests pass a fake; the game passes `os.clock` or a `Random`.
- **No yielding.** Pure modules compute and return.
- **Small, explicit inputs.** `Upgrades.check(id, level, shards)` takes three values, not a `Player`.

### 19.3 Testing inside Roblox

Code that needs the engine can be tested inside it. Roblox maintains **Jest Lua**, a port of the JavaScript Jest framework, and older projects use **TestEZ**. Both run test files inside a place, typically from a test runner script you trigger in Studio or from the command line. Good targets for in-engine tests: the `Remotes` module creates the right objects, the spawner places shards on the floor, `Validate` combined with real `Vector3`s.

Some behaviour is only testable by playing: replication, latency, streaming, purchases. For those, keep a written test plan and walk through it before each release (Chapter 21 has one).

### 19.4 Files on disk with Rojo

Studio stores scripts inside the place file. That makes Git, code review and outside editors awkward. **Rojo** is a community tool, used by most professional Roblox teams, that maps a folder of `.luau` files to instances and keeps Studio in sync while you edit in an external editor:

```json
{
	"name": "shard-rush",
	"tree": {
		"$className": "DataModel",
		"ReplicatedStorage": {
			"Shared": { "$path": "src/shared" },
			"Controllers": { "$path": "src/client/controllers" },
			"Client": { "$path": "src/client/init.client.luau" }
		},
		"ServerScriptService": {
			"Server": { "$path": "src/server/init.server.luau" },
			"Services": { "$path": "src/server/services" }
		}
	}
}
```

File names carry the script type: `name.server.luau` becomes a server `Script`, `name.client.luau` a client script, plain `name.luau` a `ModuleScript`, and a folder with `init.luau` becomes a module whose children are the folder's other files. You run `rojo serve`, connect the Rojo plugin in Studio, and every save in your editor appears in Studio at once. Builds (`rojo build`) produce a place file for publishing or CI.

Instances that are not code (the arena, templates, interface built in Studio) can stay in the place, or be stored as model files in the repository. Most teams keep scripts in Rojo and the world in Studio.

### 19.5 The rest of the toolchain

| Tool | Does | Notes |
| --- | --- | --- |
| **luau-lsp** | Type checking, autocomplete and errors in Visual Studio Code, with Roblox API types | The outside-Studio equivalent of Studio's checker |
| **luau-analyze** | Command-line type checker from the Luau release | Good for CI on pure modules |
| **Selene** | Linter: unused variables, shadowing, suspicious patterns | Configure the `roblox` standard library |
| **StyLua** | Formatter | Ends style arguments in code review |
| **Wally** | Package manager for Roblox libraries | Installs packages such as ProfileStore into a `Packages` folder that Rojo syncs |
| **Lune** | Standalone Luau runtime with file, network and process libraries | Runs tests and build scripts outside Roblox |
| **Rokit** or **Aftman** | Toolchain managers | Pin exact versions of the tools above for everyone on the team |

You do not need all of them on day one. A good order: Git and Rojo first, then luau-lsp, StyLua and Selene, then tests in CI.

### 19.6 Continuous integration

With scripts on disk, a CI service such as GitHub Actions can check every change automatically:

1. Install the pinned toolchain.
2. Run StyLua in check mode and Selene.
3. Run the type checker over the source.
4. Run the pure test suite with Lune.
5. Build the place with Rojo to prove it assembles.

Roblox's **Open Cloud** APIs extend this: with an API key you can publish a place version, and run Luau tasks against a place in Roblox's cloud, which some teams use to run in-engine tests from CI. Keep API keys in the CI service's secret store, never in the repository.

### 19.7 Collaboration in Studio

For teams working in Studio directly, **Team Create** lets several people edit one place. Scripts use *collaborative editing*: each person edits their own draft of a script and commits it when ready, so nobody's half-typed code breaks the game for everyone. Use the place version history (in the Creator Hub, or File ⟩ Version History) to roll back, and give each collaborator only the permissions they need.

### 19.8 Analytics

You cannot improve what you cannot see. `AnalyticsService` sends events to the Creator Hub's analytics dashboards: `LogEconomyEvent` for currency sources and sinks, `LogFunnelStepEvent` for onboarding steps, `LogProgressionEvent` for levels and `LogCustomEvent` for anything else. Log, for example, every shard bundle purchase (an economy source) and every upgrade bought (a sink), and whether new players reach their first upgrade. Chapter 21 uses those numbers.

### 19.9 Rojo, step by step

Moving Shard Rush's scripts onto disk:

1. **Install the tools.** Install a toolchain manager (Rokit or Aftman), then add Rojo, StyLua and Selene to the project's tool list so everyone on the team gets the same versions. Install the Rojo plugin in Studio from the Creator Store (or with `rojo plugin install`).
2. **Create the project.** In an empty folder, `rojo init` creates `default.project.json`, a `src` folder and a starter layout. Replace the project file with the mapping from section 19.4.
3. **Move the code.** Copy each script's source into a file: `src/shared/Upgrades.luau`, `src/server/services/ShopService.luau`, `src/server/init.server.luau` for the entry script, `src/client/init.client.luau` for the client entry. Folders become `Folder` instances; a folder with an `init.luau` becomes a `ModuleScript` with children.
4. **Serve.** Run `rojo serve` in the project folder. In Studio, open the place, open the Rojo plugin and click **Connect**. Rojo replaces the mapped containers with the files' contents.
5. **Work.** Edit files in Visual Studio Code with luau-lsp; every save appears in Studio immediately. Leave non-code content (the arena, templates, interface built in Studio) in the place file, outside the mapped paths.
6. **Commit.** `git init`, add a `.gitignore` (section 19.10), commit the `src` folder and the project file.

When you open the project tomorrow: `rojo serve`, connect, carry on. The files are the source of truth for code; never edit a Rojo-managed script inside Studio, because the next sync overwrites it.

### 19.10 Git for Roblox teams

A workflow that suits small teams:

- **What goes in the repository:** `src/`, `default.project.json`, `wally.toml` and its lock file, tool configuration (`selene.toml`, `stylua.toml`, the toolchain file), tests, and documentation.
- **What stays out (`.gitignore`):** `Packages/` and `ServerPackages/` (rebuilt by `wally install`), built place files (`*.rbxl`, `*.rbxlx`) unless you deliberately version one, and editor settings.
- **Branches.** `main` always works. Each feature or fix gets a branch and a pull request; another teammate reviews it before merging. Small pull requests get better reviews.
- **CI on every pull request** (section 19.6): formatting, linting, type checking, tests, and a Rojo build.
- **Releases.** Tag the commit you publish (`v1.4.0`), and note in the tag what changed. When a bug appears in a live server, you know exactly which code it ran.
- **Places with non-code content.** Keep the canonical place in Team Create (or as an `.rbxl` in the repository if only one person edits the world), and sync code into it with Rojo.

### 19.11 Team roles and permissions

In the Creator Hub, an experience owned by a *group* can give members roles with specific permissions: who can edit places in Team Create, who can publish, who can view analytics, who can manage products. Practical rules:

- Own serious games through a group, not a personal account, so the project survives one person leaving.
- Give the fewest permissions that let each person do their job. Not everyone needs to publish or change prices.
- Use separate test experiences (or test places) for experiments, so nobody's work-in-progress reaches players.
- Keep a short written release checklist (Chapter 21) and have someone other than the author run through it.

### Exercises

1. Add three tests for `Upgrades.costOf` that would catch a change to rounding (for example, if someone replaced `math.floor` with `math.round`).
2. Write a test for `DataSchema.load` that proves migrating a version 1 save keeps any unknown extra fields the save had. Should it keep them? Argue both sides.
3. The `RateLimiter` tests control time through a `clock` parameter. Rewrite `WeightedPick` tests so they check that, over 100,000 rolls of a seeded pseudo-random generator you write yourself, each rarity's share is within 1% of its weight.
4. Write a Rojo `default.project.json` for Shard Rush that also maps `src/shared` into `ReplicatedStorage/Shared` and puts `DataSchema` in `ServerScriptService/Services`.
5. Which parts of Shard Rush would you still test by hand before every release, and why can they not be unit tested?
6. Write the `.gitignore` for a Shard Rush repository using Rojo and Wally, and explain each line.
7. Your teammate edited `ShopService` directly in Studio while Rojo was connected, and their change disappeared. Explain what happened and how to recover the change, if at all. What rule prevents it?

## Chapter 20: Frameworks and community libraries

The Roblox community has built libraries for almost every hard problem in this book: saving data, async code, cleanup, networking, reactive interface. Knowing them saves weeks; using them blindly costs you understanding and control. This chapter surveys the most widely used ones, shows how to evaluate and install a library, and rewrites Shard Rush's data service on top of ProfileStore so you can compare it with the hand-written version from Chapter 15.

Library APIs change faster than Roblox's own. The examples here follow each library's documentation as it stood when this book was written; check the current docs before you depend on any detail. Only the ProfileStore example was checked against its published API page for this book, and none of the library code was run.

### 20.1 Should you use a library?

Every dependency is code you did not write running in your game with full access. Before adding one, ask:

- **Does it solve a problem I have?** Not one I might have one day.
- **Do I understand what it does?** You will debug it at 2 a.m. after an update. This book teaches the ideas behind each library first for that reason.
- **Is it maintained?** Recent releases, open issues answered, compatible with current Roblox.
- **Is it trustworthy?** Read the source of anything that touches data, purchases or remotes. Libraries from the Toolbox that you cannot read are a common route for backdoors (Chapter 1).
- **What is the licence?** Most Roblox libraries are MIT-licensed, which allows commercial use; check.

Small, focused libraries (a signal, a cleanup helper, a promise) are low risk. Large frameworks that shape your whole architecture are a bigger commitment; adopt them early or not at all.

### 20.2 Installing libraries

There are three common ways:

- **Wally**, the community package manager. List dependencies in a `wally.toml` file, run `wally install`, and packages land in a `Packages` folder that Rojo maps into `ReplicatedStorage` (Chapter 19). Versions are pinned in a lock file, so every teammate gets the same code.
- **Creator Store models and packages.** Some libraries are published as models you insert from the Toolbox. Prefer the author's official asset, check the source, and convert it to a Roblox *package* if several places use it, so updates reach every copy.
- **Copying the source.** For a single small module, copying the file into `ReplicatedStorage/Packages` with its licence header is fine and removes a tool from your setup.

A `wally.toml` looks like this. The package names and versions are examples: copy the exact dependency line from each library's README, because names and versions change:

```toml
[package]
name = "yourname/shard-rush"
version = "0.1.0"
registry = "https://github.com/UpliftGames/wally-index"
realm = "shared"

[dependencies]
Promise = "evaera/promise@4.0.0"
Trove = "sleitnick/trove@1.0.0"

[server-dependencies]
ProfileStore = "lm-loleris/profilestore@1.0.0"
```

Server-only packages go under `[server-dependencies]` and land in a separate folder that Rojo maps into `ServerScriptService`, so clients never receive them.

### 20.3 Saving data: ProfileStore

**ProfileStore**, by loleris (the successor to his widely used ProfileService), wraps data stores with everything Chapter 15 built by hand: session locking, a data template, reconciling missing fields, autosaving, saving on shutdown, and handling the case where the same profile is opened on another server. Its basic use, following its documentation:

```lua
-- Studio · ServerScriptService/Services/PlayerDataService (ProfileStore version)
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local ServerScriptService = game:GetService("ServerScriptService")

local ProfileStore = require(ServerScriptService.ServerPackages.ProfileStore)
local DataSchema = require(ServerScriptService.Services.DataSchema)

local store = ProfileStore.New("ShardRushPlayers_v2", DataSchema.default())
if RunService:IsStudio() then
	store = store.Mock -- in Studio, never touch live data
end

local profiles = {}

local PlayerDataService = {}

local function onPlayerAdded(player: Player)
	local profile = store:StartSessionAsync(tostring(player.UserId), {
		Cancel = function()
			return player.Parent ~= Players -- stop retrying if they leave
		end,
	})
	if profile == nil then
		player:Kick("We couldn't load your Shard Rush progress. Please rejoin.")
		return
	end
	profile:AddUserId(player.UserId) -- for data-erasure requests
	profile:Reconcile()              -- fill missing fields from the template
	profile.OnSessionEnd:Connect(function()
		profiles[player] = nil
		player:Kick("Your progress was opened on another server.")
	end)
	if player.Parent == Players then
		profiles[player] = profile
	else
		profile:EndSession()
	end
end

function PlayerDataService.get(player: Player)
	local profile = profiles[player]
	return if profile and profile:IsActive() then profile.Data else nil
end

function PlayerDataService.saveNow(player: Player): boolean
	local profile = profiles[player]
	if profile and profile:IsActive() then
		profile:Save()
		return true
	end
	return false
end

function PlayerDataService.start()
	Players.PlayerAdded:Connect(onPlayerAdded)
	for _, player in Players:GetPlayers() do
		task.spawn(onPlayerAdded, player)
	end
	Players.PlayerRemoving:Connect(function(player)
		local profile = profiles[player]
		if profile then
			profile:EndSession() -- final save and lock release
			profiles[player] = nil
		end
	end)
end

return PlayerDataService
```

Compare it with Chapter 15's version:

| | Hand-written (Chapter 15) | ProfileStore |
| --- | --- | --- |
| Session locking | Yours: lock field, stale timeout | Built in, with a message to the other server |
| Autosave and shutdown save | Yours | Built in |
| Migrations | `DataSchema.load` runs them | Not built in: run your migrations on `profile.Data` after loading |
| Studio safety | A separate test place | `store.Mock` |
| Understanding | You wrote every line | Read its source once |

Note `profile:Save()` in `saveNow`: ProfileStore's documentation suggests saving at critical moments such as purchases, but check how it reports save completion before relying on it for the "save before returning `Processed`" rule of Chapter 17. Moving an existing game from one save format to another needs a migration path: read the old store once for players who have no profile in the new one.

### 20.4 Async code: Promises

Roblox code yields: `task.wait`, every `Async` call. Most of the time plain yielding code with `pcall` is the clearest style, and this book uses it. Some teams prefer *promises*, objects representing a result that will arrive later, which compose: run several things at once, time out, cancel, chain steps. The community standard is evaera's **Promise** library. In outline:

```lua
-- Studio · Promise style (illustrative)
local Promise = require(game:GetService("ReplicatedStorage").Packages.Promise)
local MarketplaceService = game:GetService("MarketplaceService")

local function ownsPass(userId: number, passId: number)
	return Promise.new(function(resolve, reject)
		local ok, result = pcall(MarketplaceService.UserOwnsGamePassAsync, MarketplaceService, userId, passId)
		if ok then resolve(result) else reject(result) end
	end)
end

ownsPass(12345, 0)
	:timeout(5)
	:andThen(function(owns)
		print("owns pass:", owns)
	end)
	:catch(function(err)
		warn("check failed:", err)
	end)
```

Promises shine when you combine many asynchronous steps (load three things in parallel, give up after five seconds, cancel if the player leaves). They add a learning curve and a different error model; mixing styles at random makes code harder to read. Choose one style per project.

### 20.5 Cleanup: Trove, Janitor and Maid

Chapter 18's `Cleanup` object is a small version of a family of libraries: **Maid** (the original), **Janitor** and **Trove** (by sleitnick). They track connections, instances, functions and threads and clean them all with one call. Trove's typical use looks like:

```lua
-- Studio · Trove style (illustrative)
local Trove = require(game:GetService("ReplicatedStorage").Packages.Trove)

local trove = Trove.new()
trove:Connect(workspace.ChildAdded, function(child) print(child.Name) end)
local part = trove:Add(Instance.new("Part"))
trove:Add(function() print("cleaned up") end)
-- later:
trove:Clean() -- disconnects, destroys the part, runs the function
```

Any of them is fine; the important part is the habit of attaching every resource to the lifetime that owns it.

### 20.6 Signals

Roblox's `BindableEvent` and this book's `Signal` both work for in-process events. Community signal libraries (`GoodSignal` and variants) are fast, typed implementations with the same `Connect`/`Fire`/`Once`/`Wait` shape as Roblox's own signals, so code reads the same whether it listens to an engine event or a library one. If you adopt one, use it everywhere instead of mixing three signal styles.

### 20.7 Networking libraries

Remotes send Luau values, and Roblox serialises them for you. For high-frequency traffic, community tools go further:

- **Typed remote wrappers** declare every remote and its argument types in one place and generate checked send and receive functions, so a typo in a remote name or a wrong argument type is caught by the type checker.
- **Buffer-based serialisers** such as **Zap** and **Blink** compile a schema file into Luau code that packs messages into `buffer`s, cutting bandwidth substantially for things like many unit positions. They also validate incoming types for you.
- **Batching libraries** combine all messages for a frame into one remote call.

You do not need them for Shard Rush; one small event per pickup is nothing. Reach for them when the Developer Console's network tab shows remotes using real bandwidth (Chapter 18). They do not replace the *possibility* checks of Chapter 9: a correctly typed request can still be a cheat.

### 20.8 Reactive interface: Fusion and React

Chapter 13 built interface imperatively: create instances, then update their properties when state changes. Reactive libraries invert that: you declare what the interface looks like *as a function of state*, and the library updates instances when state changes.

- **Fusion** (by Elttob; version 0.3 at the time of writing) is designed for Roblox. You create state objects (`Value`), derived state (`Computed`), and instances (`New`) whose properties can be state. Version 0.3 manages lifetimes with *scopes*.
- **React Lua** is Roblox's port of Facebook's React, maintained by Roblox and the community (it powers much of Roblox's own app interface). It suits teams who know React and large interfaces built from many components.

A Fusion 0.3 sketch of Shard Rush's shard counter, illustrative only:

```lua
-- Studio · Fusion 0.3 style (illustrative, not run)
local Players = game:GetService("Players")
local Fusion = require(game:GetService("ReplicatedStorage").Packages.Fusion)

local scope = Fusion.scoped(Fusion)
local player = Players.LocalPlayer
local shards = scope:Value(player:GetAttribute("Shards") or 0)

player:GetAttributeChangedSignal("Shards"):Connect(function()
	shards:set(player:GetAttribute("Shards") or 0)
end)

scope:New "ScreenGui" {
	Name = "FusionHud",
	ResetOnSpawn = false,
	Parent = player:WaitForChild("PlayerGui"),
	[Fusion.Children] = scope:New "TextLabel" {
		Size = UDim2.fromScale(0.2, 0.08),
		Position = UDim2.fromScale(0.4, 0.02),
		Text = scope:Computed(function(use)
			return `💎 {use(shards)}`
		end),
	},
}
-- scope:doCleanup() destroys everything this scope created
```

The label's text follows `shards` automatically. For a HUD and a shop, the imperative style of Chapter 13 is perfectly adequate; reactive libraries pay off as interfaces grow to dozens of screens with shared state.

### 20.9 Frameworks and other approaches

- **Service/controller frameworks.** Knit popularised the pattern Chapter 6 builds in thirty lines: services on the server, controllers on the client, `init` then `start`, plus built-in remotes per service. Check any framework's repository for its current maintenance status before adopting it; many teams now prefer a small hand-written loader like this book's.
- **Entity component systems.** `jecs` and `matter` store game state as components on entities and run systems over them every frame. They suit games with thousands of similar objects (units, projectiles) and teams comfortable with data-oriented design.
- **roblox-ts** compiles TypeScript to Luau, with types for the whole Roblox API. Teams coming from web development sometimes prefer it; the resulting game is still Luau running in Roblox, and everything in this book still applies.
- **Testing**: Jest Lua and TestEZ (Chapter 19).

### 20.10 Choosing for Shard Rush

| Need | Hand-written in this book | Library worth considering |
| --- | --- | --- |
| Player data | `PlayerDataService` + `DataSchema` | ProfileStore (keep `DataSchema` for migrations) |
| Cleanup | `Cleanup` | Trove, Janitor |
| Signals | `Signal` | A GoodSignal variant |
| Async | `Retry` + `pcall` | Promise |
| Networking | `Remotes` module | Zap or Blink, if bandwidth matters |
| Interface | Imperative controllers | Fusion or React Lua, for big interfaces |
| Structure | Entry scripts + services/controllers | Keep the hand-written loader |

The book's own modules stay small enough to read in a few minutes, which is their main virtue. Replace one with a library when the library does something you need and would otherwise have to build: ProfileStore is the strongest candidate, because data loss is the most expensive bug a game can have.

### Exercises

1. Write a short review checklist (five to eight questions) you would apply to any library before adding it to Shard Rush, and apply it to one library from this chapter by reading its repository.
2. The ProfileStore version of `PlayerDataService` has no migrations. Add them: after `Reconcile`, run Chapter 15's migration steps on `profile.Data` based on its `version` field. Where must this happen relative to `Reconcile`, and why?
3. Rewrite `MonetizationService.refreshPass` (Chapter 17) in Promise style with a five-second timeout, then argue whether the change is an improvement for this particular function.
4. Sketch the shop window of Chapter 13 in Fusion: a `Value` for shards and for each upgrade level, `Computed` text for each Buy button, and an `OnEvent` handler for `Activated`. Which parts of Chapter 13's controller disappear?
5. A teammate wants to add a networking library to Shard Rush "for performance". What would you measure first, and what result would justify it?

## Chapter 21: Publishing and running a live game

A game is not finished when it works in Studio. This chapter completes Shard Rush with a round system and filtered player text, walks through publishing, and covers what happens after: updates, analytics, moderation and keeping players.

### 21.1 Shard Rush: rounds

Rounds give the game a rhythm: a short intermission, two minutes of collecting, a winner, repeat. The round service tracks shards collected *this round* (separate from saved shards), publishes the phase and end time as `Workspace` attributes so late joiners see them, and announces the winner through the `RoundState` remote:

```lua
--!strict
-- Studio · ServerScriptService/Services/RoundService
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")

local Remotes = require(ReplicatedStorage.Shared.Remotes)
local ShardService = require(ServerScriptService.Services.ShardService)

local INTERMISSION = 15
local ROUND_LENGTH = 120
local MIN_PLAYERS = 1

local RoundService = {}

local roundScores: { [Player]: number } = {}
local playing = false

local function setPhase(phase: string, endsAt: number?)
	workspace:SetAttribute("RoundPhase", phase)
	workspace:SetAttribute("RoundEndsAt", endsAt)
end

local function waitUntil(endsAt: number)
	while workspace:GetServerTimeNow() < endsAt do
		task.wait(0.25)
	end
end

local function pickWinner(): Player?
	local best: Player? = nil
	local bestScore = 0
	for player, score in roundScores do
		if player.Parent ~= nil and score > bestScore then
			best, bestScore = player, score
		end
	end
	return best
end

local function runRound()
	-- Intermission
	while #Players:GetPlayers() < MIN_PLAYERS do
		setPhase("waiting", nil)
		task.wait(1)
	end
	local intermissionEnds = workspace:GetServerTimeNow() + INTERMISSION
	setPhase("intermission", intermissionEnds)
	waitUntil(intermissionEnds)

	-- Play
	table.clear(roundScores)
	playing = true
	local roundEnds = workspace:GetServerTimeNow() + ROUND_LENGTH
	setPhase("playing", roundEnds)
	Remotes.RoundState:FireAllClients("playing", roundEnds)
	waitUntil(roundEnds)
	playing = false

	-- Results
	local winner = pickWinner()
	setPhase("ended", nil)
	Remotes.RoundState:FireAllClients("ended", winner)
	task.wait(5)
end

function RoundService.start()
	ShardService.collected:connect(function(player: Player, amount: number)
		if playing then
			roundScores[player] = (roundScores[player] or 0) + amount
		end
	end)
	Players.PlayerRemoving:Connect(function(player)
		roundScores[player] = nil
	end)
	while true do
		local ok, err = pcall(runRound)
		if not ok then
			warn("Round failed:", err)
			task.wait(5)
		end
	end
end

return RoundService
```

Shards still spawn and can be collected between rounds (they count towards saved shards, not the round), which keeps players busy during intermission. Wrapping each round in `pcall` means one bug cannot stop rounds for the rest of the server's life.

The HUD from Chapter 13 already reads `RoundEndsAt`; extend it to show `RoundPhase` ("Next round in 0:12", "Collect!", "Round over") as Exercise 1.

### 21.2 Filtering player text

Shard Rush lets players set a short *title* shown above their head ("Shard Hunter"). Any text a player writes that other players will see must be filtered by Roblox before display; if Roblox finds a game showing unfiltered user text, the game can be taken down until it is fixed. Filtering happens on the server with `TextService:FilterStringAsync`, which returns a `TextFilterResult`:

```lua
--!strict
-- Studio · ServerScriptService/Services/TitleService
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TextService = game:GetService("TextService")

local Remotes = require(ReplicatedStorage.Shared.Remotes)
local Validate = require(ReplicatedStorage.Shared.Validate)
local RateLimiter = require(ReplicatedStorage.Shared.RateLimiter)

local MAX_TITLE_LENGTH = 24
local limiter = RateLimiter.new(2, 1 / 10, os.clock) -- two changes, then one per ten seconds

local TitleService = {}

local function filterForEveryone(text: string, fromUserId: number): string?
	local ok, result = pcall(function()
		local filterResult = TextService:FilterStringAsync(text, fromUserId)
		return filterResult:GetNonChatStringForBroadcastAsync()
	end)
	if ok and type(result) == "string" then
		return result
	end
	warn("Filtering failed:", result)
	return nil -- if filtering fails, show nothing rather than unfiltered text
end

function TitleService.start()
	local setTitle = (Remotes :: any).SetTitle :: RemoteEvent
	setTitle.OnServerEvent:Connect(function(player: Player, rawText: unknown)
		if not limiter:allow(player) then
			return
		end
		if not Validate.shortString(rawText, MAX_TITLE_LENGTH) then
			return
		end
		local filtered = filterForEveryone(rawText :: string, player.UserId)
		if filtered and player.Parent ~= nil then
			player:SetAttribute("Title", filtered)
		end
	end)
	Players.PlayerRemoving:Connect(function(player)
		limiter:forget(player)
	end)
end

return TitleService
```

Add `SetTitle = get("SetTitle", "RemoteEvent") :: RemoteEvent` to the `Remotes` module. Clients show each player's `Title` attribute in a `BillboardGui` above their head. The filtered string has hashes (`####`) where text was removed.

Two rules: filter when the text is *submitted*, not as each letter is typed; and filter again whenever the audience changes. A title saved in the data store and shown next session must be filtered again when it is loaded, because filtering rules and the viewers change. Use `GetNonChatStringForUserAsync(toUserId)` instead when text is shown to one specific player, which lets Roblox apply that viewer's settings.

### 21.3 Before you publish: a release checklist

Walk through this with at least two players (Studio's **Start** with two or more players, then a private live server):

- [ ] A new player can join, understand the goal in under a minute, collect shards and buy an upgrade.
- [ ] Progress saves: buy an upgrade, leave, rejoin a different server; it is there.
- [ ] Leaving and rejoining quickly does not lose or duplicate progress (session lock).
- [ ] The Double Shards pass and the 250 Shards product work in test mode; the bundle is granted once even if you stop the server mid-purchase.
- [ ] Two players racing for one shard: only one gets it.
- [ ] A player who joins mid-round sees the correct timer.
- [ ] The game is playable with touch, gamepad and keyboard; buttons are reachable on a phone screen.
- [ ] Every text a player can write is filtered.
- [ ] Developer Console shows no errors and memory levels off after 20 minutes.
- [ ] Studio's data store access is turned off in the published place, or the test place is separate.

### 21.4 Publishing

**File ⟩ Publish to Roblox** uploads the place. Then, in Studio's **Game Settings** or the Creator Hub:

- **Basic info.** Name, description, genre. Write the description for players: what you do, in a sentence.
- **Icon and thumbnails.** The icon (512 by 512) and up to several thumbnails or videos are your shop window. They decide whether anyone clicks.
- **Devices.** Choose which devices the experience supports. Shard Rush works on phone, tablet, computer and console.
- **Places and servers.** Maximum players per server, and how Roblox fills servers. Small arenas suit 8 to 12 players.
- **Maturity & Compliance questionnaire.** Required before an experience can be public. You answer questions about the content (violence, blood, crude humour, social features, and so on), and Roblox assigns a content maturity label that decides which players can see the game. Answer honestly; inaccurate answers can lead to moderation.
- **Privacy.** Start **Private** and test in a live server yourself. Then make it public, or share with friends first.
- **Monetization.** Create passes and products (Chapter 17) once the place is published, and put their real ids into `Config`.

Publishing a new version does not update running servers. Players in old servers keep the old code until those servers empty. To move everyone onto the new version, use the experience's **Restart servers for updates** option in the Creator Hub (Roblox migrates players to new servers), which is why the session lock and `BindToClose` saving from Chapter 15 matter: every update is a mass server shutdown.

### 21.5 After launch: analytics

The Creator Hub's analytics show how players behave:

- **Retention**: what share of new players come back after one day, seven days, thirty days. Day-1 retention is the clearest signal of whether your first minutes work.
- **Engagement**: session length, sessions per player, concurrent players over time.
- **Monetization**: revenue, paying users, average revenue per player, and the economy events you logged with `AnalyticsService` (Chapter 19).
- **Performance**: client crash rates, frame rates and memory by device, server performance. Phone crash rates point straight at memory problems.
- **Funnels**: where new players drop out. If many never buy their first upgrade, make the first one cheaper or the shop easier to find.

Change one thing at a time and watch the numbers. Roblox also offers experiments for comparing versions with real players; read the current Creator Hub documentation for how to set one up.

### 21.6 Moderation and community

Roblox moderates the platform: players report abuse, chat is filtered, uploaded assets are reviewed. Inside your game you are responsible for your own rules:

- **Bans.** `Players:BanAsync(config)` bans users from your experience (optionally across alt accounts and for a set duration) and `Players:UnbanAsync` lifts bans; both are server-only and recorded by Roblox, so you do not need your own ban data store. Ban sparingly and keep a record of why.
- **Admin tools.** Restrict admin commands by `UserId` (or by group rank) in server code; never trust a client claim to be an admin.
- **Communication.** A Roblox group for your game, update notes, and a place to report bugs keep players informed and coming back.

### 21.7 Where to go from here

Shard Rush now has rounds, saving, upgrades, purchases, rival NPCs, a lobby, live cross-server leaderboards, daily rewards and badges. Natural next steps, each building on a chapter:

- **Matchmaking** with a `MemoryStoreService` queue, so lobbies across many servers fill arenas evenly (Chapter 16).
- **Smarter NPCs** with behaviour trees or utility scoring, using the *Game AI* book, and Parallel Luau when there are many of them (Chapters 12 and 18).
- **Cosmetics** sold as passes or earned through play, shown on characters with `HumanoidDescription` (Chapters 11, 14 and 17).
- **Seasons**: periodic leaderboard resets with rewards, using a season id in data store keys (Chapter 15).
- **Localisation** into the languages your analytics show players speak (Chapter 13).

The habits matter more than the features: the server decides, rules live in tested modules, every remote is validated, saves are locked and versioned, purchases are granted once, and you measure before you optimise. Games built that way grow without falling over.

### 21.8 Shard Rush: rounds on a state machine

Section 21.1's loop works, but its phases are implicit. Driving it with the tested `StateMachine` from Chapter 4 makes every transition explicit and refuses impossible ones:

```lua
--!strict
-- Studio · RoundService, state machine version (replaces runRound's phase handling)
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local StateMachine = require(ReplicatedStorage.Shared.StateMachine)

local round = StateMachine.new("waiting", {
	waiting = { "intermission" },
	intermission = { "playing", "waiting" },
	playing = { "ended" },
	ended = { "intermission", "waiting" },
})

round:onEnter("intermission", function()
	setPhase("intermission", workspace:GetServerTimeNow() + INTERMISSION)
end)
round:onEnter("playing", function()
	table.clear(roundScores)
	playing = true
	local endsAt = workspace:GetServerTimeNow() + ROUND_LENGTH
	setPhase("playing", endsAt)
	Remotes.RoundState:FireAllClients("playing", endsAt)
end)
round:onEnter("ended", function()
	playing = false
	local winner = pickWinner()
	setPhase("ended", nil)
	Remotes.RoundState:FireAllClients("ended", winner)
end)
round:onEnter("waiting", function()
	setPhase("waiting", nil)
end)

local function runRound()
	if #Players:GetPlayers() < MIN_PLAYERS then
		if round:current() ~= "waiting" and round:can("waiting") then
			round:go("waiting")
		end
		task.wait(1)
		return
	end
	if round:current() == "waiting" or round:current() == "ended" then
		round:go("intermission")
		waitUntil(workspace:GetAttribute("RoundEndsAt") :: number)
		if #Players:GetPlayers() < MIN_PLAYERS then
			round:go("waiting") -- everyone left during intermission
			return
		end
		round:go("playing")
		waitUntil(workspace:GetAttribute("RoundEndsAt") :: number)
		round:go("ended")
		task.wait(5)
	end
end
```

The `onEnter` handlers hold everything that happens on entering a phase, so adding a phase effect (music change, map reset, bonus payout) means adding a line to one handler, not threading a flag through a loop. A bug that tries to go from `waiting` straight to `ended` now errors loudly (and `RoundService.start`'s `pcall` keeps the server alive) instead of silently corrupting the round.

### 21.9 Live operations

Launch is the start. Games that last keep changing:

- **A steady update rhythm.** Small regular updates (a new shard type, a cosmetic, a balance change) keep players returning more than rare giant ones. Each update goes through the release checklist.
- **Timed events.** A "Double Shards Weekend" needs no code change if you plan for it: put event windows in `Config` as Unix times, and have `MonetizationService.multiplierFor` (or a separate `EventService`) check `os.time()` against them. Announce the event in the game and on your group.
- **Update notes in the game.** A small "What's new" panel shown once per version (store the last seen version in the profile) tells players what changed.
- **Restarting servers for updates.** Use the Creator Hub's restart option so players migrate to the new version; your `BindToClose` saves make it safe (Chapter 15).
- **Listening.** Read your group wall, the bug reports, and the numbers: retention, session length, purchase rates, error reports. Players' behaviour tells you more than their requests.

```lua
--!strict
-- Runs in any Luau
-- Event windows as data: start and finish in Unix seconds (UTC).
local EVENTS = {
	{ name = "Double Shards Weekend", starts = 1_798_848_000, ends = 1_799_020_800, multiplier = 2 },
}

local function eventMultiplier(now: number): (number, string?)
	for _, event in EVENTS do
		if now >= event.starts and now < event.ends then
			return event.multiplier, event.name
		end
	end
	return 1, nil
end

print(eventMultiplier(1_798_900_000)) --> 2  Double Shards Weekend
print(eventMultiplier(1_700_000_000)) --> 1  nil
```

Decide how event multipliers combine with the pass (multiply, or take the larger) and write it down; players notice.

### 21.10 Common mistakes at launch

- **Publishing without the Maturity & Compliance questionnaire** completed, so the game cannot be public.
- **Studio API access left on** in the live place, or test data mixed with real data.
- **Product ids still set to the placeholder `0`.**
- **No `BindToClose` save**, so the first update loses everyone's last minutes.
- **Thumbnails and description written last, in a hurry.** They decide whether anyone clicks.
- **Changing several things at once after launch**, so you cannot tell which change moved the numbers.

### Exercises

1. Extend the HUD so it shows the round phase: "Waiting for players", "Next round in 0:12", "Collect!" with the timer, and "Round over" with the winner's display name.
2. Give the round winner a bonus of 50 saved shards. Where should the code live, and what must happen if the winner leaves between the end of the round and the bonus being applied?
3. Save players' titles in their profile (schema version 4), and filter them again on load before showing them. Write the migration.
4. Write a server-only admin command, available to your own `UserId`, that bans a player from the experience for one day using `Players:BanAsync`, with a reason. Which fields of the ban configuration do you need?
5. Your day-1 retention is low and the funnel shows half of new players never collect a shard. Suggest three changes to the first minute of Shard Rush and how you would measure each.
6. Add a `MapReset` effect to the state machine version of `RoundService`: when entering `intermission`, clear all shards from the arena so each round starts fresh. Where should the clearing happen, and what must `ShardSpawner` do afterwards?
7. Implement a "What's new" panel: store `lastSeenVersion` in the profile, compare it with a `Config.VERSION` string on join, and show the panel (once) when they differ. Which side decides whether to show it?

## Appendix A: Exercise solutions

Solutions marked "runs in any Luau" were run with the test setup described in the preface. Solutions that use Roblox APIs were compiled but not run in Studio.

### Chapter 1

**1.** Connect `PlayerRemoving` alongside `PlayerAdded`:

```lua
-- Studio · ServerScriptService/Hello
local Players = game:GetService("Players")

Players.PlayerAdded:Connect(function(player)
	print(`Welcome, {player.DisplayName}!`)
end)

Players.PlayerRemoving:Connect(function(player)
	print(`Goodbye, {player.DisplayName}!`)
end)
```

**2.** Keep the starting height and add a sine wave. One full cycle every two seconds means an angular speed of π radians per second:

```lua
-- Studio · Workspace/Part/Spin
local RunService = game:GetService("RunService")

local part = script.Parent
part.Anchored = true
local start = part.CFrame
local elapsed = 0

RunService.Heartbeat:Connect(function(deltaTime)
	elapsed += deltaTime
	local height = math.sin(elapsed * math.pi) -- -1..1 studs, period 2 seconds
	local angle = math.rad(90) * elapsed
	part.CFrame = start * CFrame.new(0, height, 0) * CFrame.Angles(0, angle, 0)
end)
```

Computing from the start position each frame, rather than adding to the current `CFrame`, avoids drift.

**3.** Only the client that made the change sees it. The server and the other client keep the old colour. Changes made on a client stay on that client (section 1.2): replication runs from server to clients, not the other way.

**4.** For example: (a) it cannot read or write files on the player's device; data stores (Chapter 15) replace local save files. (b) It cannot open arbitrary network connections; `HttpService` lets *servers* call web APIs, and remotes connect your own client and server. (c) It cannot run native code or install drivers; Roblox's engine supplies rendering, physics and input on every device, and `--!native` (Chapter 2) compiles hot Luau to machine code within the sandbox. You might also name custom payment systems (replaced by Robux purchases) or custom accounts (replaced by Roblox accounts).

**5.** Script Analysis may not flag the misspelt service name, because `GetService` takes any string; it is checked only when the code runs. At runtime the Output shows an error that `Playres` is not a valid service name, with the script and line. The lesson: the type checker catches misspelt *properties and methods*, but string names (services, children, attributes) are only checked at runtime, which is why this book gathers them in one place (the `Remotes` module, constants at the top of scripts).

**6.** A reasonable layout: `ReplicatedStorage/Shared/Checkpoints` (shared order and rules), `ReplicatedStorage/Remotes` (a `CheckpointReached` event from server to client), `ReplicatedStorage/Client` and `Controllers/TimerController` (client: shows the timer and best time), `ServerScriptService/Server` and `Services/CheckpointService` (server: detects checkpoints, stores each player's current checkpoint, respawns them there), `Services/PlayerDataService` (server: saves best times), `Workspace/Course` with checkpoint parts tagged `Checkpoint` and an `Order` attribute. The server decides which checkpoint a player has reached and the official finish time; the client only displays.

### Chapter 2

**1.** Runs in any Luau:

```lua
-- Runs in any Luau
local count, total = 3, 10
local msg = if count == 1 then "1 item" else `{count} items`
total += count
print(msg, total) --> 3 items  13
```

**2.** Runs in any Luau:

```lua
--!strict
-- Runs in any Luau
local function wordCount(s: string): { [string]: number }
	local counts: { [string]: number } = {}
	for _, word in string.split(s, " ") do
		if word ~= "" then -- consecutive spaces produce empty pieces
			counts[word] = (counts[word] or 0) + 1
		end
	end
	return counts
end

local counts = wordCount("the cat  and the hat")
print(counts.the, counts.cat, counts[""]) --> 2  1  nil
```

**3.** Freeze the children first, then the table itself. Runs in any Luau:

```lua
--!strict
-- Runs in any Luau
local function deepFreeze<T>(t: T): T
	if type(t) == "table" and not table.isfrozen(t) then
		for _, value in t :: any do
			deepFreeze(value)
		end
		table.freeze(t :: any)
	end
	return t
end

local config = deepFreeze({ shop = { price = 25 } })
local ok = pcall(function()
	(config :: any).shop.price = 1
end)
print(ok) --> false: the nested table is frozen too
```

**4.** If `shardTotal` is odd, `shardTotal / 2` ends in `.5`, which is not a whole number of shards (and fractions compound across further maths). Fixes: use floor division `shardTotal // 2` and decide what happens to the remainder (`shardTotal % 2`), or round explicitly with `math.floor`, `math.ceil` or `math.round` according to the rule you want. Store currencies as whole numbers.

**5.** The loop never yields, so no other script, physics step or network message on that server ever runs again; the server freezes until Roblox's script timeout stops the script with an error. Write it so it yields, at a sensible rate:

```lua
-- Studio
local function checkRound() end -- your check
while true do
	checkRound()
	task.wait(1)
end
```

Better still, replace the polling with events or `task.delay` timers for the moments that matter.

**6.** Runs in any Luau:

```lua
--!strict
-- Runs in any Luau
local Vector2D = {}
Vector2D.__index = Vector2D

local function v(x: number, y: number)
	return setmetatable({ x = x, y = y }, Vector2D)
end

Vector2D.__add = function(a, b) return v(a.x + b.x, a.y + b.y) end
Vector2D.__sub = function(a, b) return v(a.x - b.x, a.y - b.y) end
Vector2D.__mul = function(a, k: number) return v(a.x * k, a.y * k) end
Vector2D.__eq = function(a, b) return a.x == b.x and a.y == b.y end
Vector2D.__tostring = function(a) return `({a.x}, {a.y})` end

function Vector2D.length(self): number
	return math.sqrt(self.x * self.x + self.y * self.y)
end

print(tostring(v(3, 4) * 2), v(3, 4):length(), v(1, 2) + v(1, 1) == v(2, 3)) --> (6, 8)  5  true
```

**7.** Runs in any Luau:

```lua
--!strict
-- Runs in any Luau
local function parseCommand(text: string): (string?, { string })
	if string.sub(text, 1, 1) ~= "/" then
		return nil, {}
	end
	local words = {}
	for word in string.gmatch(string.sub(text, 2), "%S+") do
		table.insert(words, word)
	end
	local verb = table.remove(words, 1)
	return verb, words
end

local verb, args = parseCommand("/kick Ada griefing")
print(verb, #args, args[1], args[2]) --> kick  2  Ada  griefing
print(parseCommand("hello")) --> nil  table
```

**8.** Removing element `i` shifts every later element down by one, so the element that moves into position `i` is skipped, and the loop's upper bound (computed once) runs past the new end, reading `nil`. Two adjacent `"remove me"` entries leave one behind. Fixes: iterate backwards, so removals only shift elements already visited; or build a new array of the elements to keep. Runs in any Luau:

```lua
--!strict
-- Runs in any Luau
local function removeAllBackwards(list: { string }, unwanted: string)
	for i = #list, 1, -1 do
		if list[i] == unwanted then
			table.remove(list, i)
		end
	end
end

local function withoutValue(list: { string }, unwanted: string): { string }
	local kept = {}
	for _, item in list do
		if item ~= unwanted then
			table.insert(kept, item)
		end
	end
	return kept
end

local a = { "x", "remove me", "remove me", "y" }
removeAllBackwards(a, "remove me")
print(table.concat(a, ",")) --> x,y
print(table.concat(withoutValue({ "remove me", "z", "remove me" }, "remove me"), ",")) --> z
```

### Chapter 3

**1.** An empty list has no average. Returning `nil` and declaring the return type `number?` makes callers handle it. Runs in any Luau:

```lua
--!strict
-- Runs in any Luau
local function average(list: { number }): number?
	if #list == 0 then
		return nil -- no average exists; the optional return type says so
	end
	local total = 0
	for _, n in list do
		total += n
	end
	return total / #list
end
print(average({ 2, 4, 9 }), average({})) --> 5  nil
```

(Without the check, `0 / 0` would return `NaN`, which then silently poisons any maths it touches.)

**2.** Runs in any Luau:

```lua
--!strict
-- Runs in any Luau
type RoundState =
	{ phase: "waiting", playersNeeded: number }
	| { phase: "playing", endsAt: number }
	| { phase: "ended", winner: string? }

local function describe(state: RoundState): string
	if state.phase == "waiting" then
		return `Waiting for {state.playersNeeded} more player(s)`
	elseif state.phase == "playing" then
		return `Round ends at {state.endsAt}`
	else
		return if state.winner then `{state.winner} won!` else "Nobody won"
	end
end

print(describe({ phase = "waiting", playersNeeded = 2 }))
print(describe({ phase = "playing", endsAt = 120 }))
print(describe({ phase = "ended", winner = nil }))
```

**3.** Runs in any Luau:

```lua
--!strict
-- Runs in any Luau
local function map<A, B>(list: { A }, f: (A) -> B): { B }
	local out = table.create(#list)
	for i, item in list do
		out[i] = f(item)
	end
	return out
end

local strings = map({ 1, 2, 3 }, function(n: number): string
	return tostring(n)
end)
print(table.concat(strings, ",")) --> 1,2,3
```

**4.** `x :: Part` is a promise to the type checker with no runtime effect: if `x` is not a `Part`, later code fails. `if x:IsA("Part") then` checks at runtime and refines the type inside the branch. Use the cast when anything else would be a bug in your own place (a `RemoteEvent` you created by name in `Remotes`); use `IsA` when the value genuinely might be something else (the part a raycast hit, a child added by another script).

**5.** `any` turns off all checking: misspelt fields, wrong types and missing `nil` checks all pass. Data from a data store is unknown until validated, so declare it `unknown`, which forces refinement before use, then convert it into a typed value, as `DataSchema.load` does:

```lua
-- Studio
local raw: unknown = store:GetAsync(key)
local profile = DataSchema.load(raw) -- returns a typed Profile
```

**6.** `GetAttribute` returns `any` in the old solver (and `unknown`-like values in practice), so returning it as `number` either hides a possible non-number or is an error under the new solver. Validate it:

```lua
--!strict
-- Studio
local function shardValue(shard: Model): number
	local v = shard:GetAttribute("Value")
	if type(v) == "number" and v == v and v > 0 then
		return v
	end
	return 1 -- a safe default for a missing or bad attribute
end
```

**7.** Runs in any Luau:

```lua
--!strict
-- Runs in any Luau
type Result<T> = { ok: true, value: T } | { ok: false, error: string }

local function tryParseNumber(s: string): Result<number>
	local n = tonumber(s)
	if n == nil or n ~= n then
		return { ok = false, error = `"{s}" is not a number` }
	end
	return { ok = true, value = n }
end

for _, input in { "42", "4x2" } do
	local result = tryParseNumber(input)
	if result.ok then
		print("parsed", result.value * 2)
	else
		print("error:", result.error)
	end
end
--> parsed 84
--> error: "4x2" is not a number
```

### Chapter 4

**1.** Runs in any Luau. The leading underscore marks `_balance` as private by convention; nothing enforces it:

```lua
--!strict
-- Runs in any Luau
local Wallet = {}
Wallet.__index = Wallet

type WalletData = { _balance: number }
export type Wallet = typeof(setmetatable({} :: WalletData, Wallet))

function Wallet.new(balance: number): Wallet
	assert(balance >= 0, "balance must not be negative")
	return setmetatable({ _balance = balance }, Wallet)
end

function Wallet.deposit(self: Wallet, amount: number)
	assert(amount > 0, "deposit must be positive")
	self._balance += amount
end

function Wallet.spend(self: Wallet, amount: number): boolean
	if amount <= 0 or amount > self._balance then
		return false
	end
	self._balance -= amount
	return true
end

function Wallet.balance(self: Wallet): number
	return self._balance
end

local w = Wallet.new(50)
w:deposit(25)
print(w:spend(100), w:spend(30), w:balance()) --> false  true  45
```

**2.** Runs in any Luau:

```lua
--!strict
-- Runs in any Luau
export type Wallet = {
	deposit: (self: Wallet, amount: number) -> (),
	spend: (self: Wallet, amount: number) -> boolean,
	balance: (self: Wallet) -> number,
}

local function newWallet(initial: number): Wallet
	local balance = initial -- truly private
	local wallet = {}
	function wallet.deposit(_self: Wallet, amount: number)
		assert(amount > 0, "deposit must be positive")
		balance += amount
	end
	function wallet.spend(_self: Wallet, amount: number): boolean
		if amount <= 0 or amount > balance then
			return false
		end
		balance -= amount
		return true
	end
	function wallet.balance(_self: Wallet): number
		return balance
	end
	return wallet :: Wallet
end

local w = newWallet(10)
w:deposit(5)
print(w:spend(12), w:balance()) --> true  3
```

The closure version's balance is truly private: no code outside can read or change it except through the methods. The metatable version uses less memory per wallet (one shared set of methods), and its data can be inspected or serialised directly, which helps when saving.

**3.** Runs in any Luau:

```lua
--!strict
-- Runs in any Luau
type Health = { current: number, max: number }
type Shield = { current: number }
type Thing = { name: string, health: Health?, shield: Shield? }

-- Returns the damage that got through to health.
local function damage(target: Thing, amount: number): number
	local remaining = amount
	local shield = target.shield
	if shield then
		local absorbed = math.min(shield.current, remaining)
		shield.current -= absorbed
		remaining -= absorbed
	end
	local health = target.health
	if health and remaining > 0 then
		local dealt = math.min(health.current, remaining)
		health.current -= dealt
		return dealt
	end
	return 0
end

local knight: Thing = { name = "Knight", health = { current = 100, max = 100 }, shield = { current = 30 } }
local wall: Thing = { name = "Wall", health = { current = 50, max = 50 } }
local banner: Thing = { name = "Banner" }

print(damage(knight, 50), knight.shield and knight.shield.current, knight.health and knight.health.current) --> 20  0  80
print(damage(wall, 60), wall.health and wall.health.current) --> 50  0
print(damage(banner, 10)) --> 0
```

**4.**

```lua
--!strict
-- Studio · ServerScriptService/Services/SpinnerComponent
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TagBinder = require(ReplicatedStorage.Shared.TagBinder)

local active: { [BasePart]: boolean } = {}

local Spinner = {}
Spinner.__index = Spinner

function Spinner.new(instance: Instance)
	if not instance:IsA("BasePart") then
		return nil
	end
	instance.Anchored = true
	active[instance] = true
	return setmetatable({ part = instance }, Spinner)
end

function Spinner.destroy(self)
	active[self.part] = nil
end

local SpinnerComponent = {}
function SpinnerComponent.start()
	TagBinder.bind("Spinner", Spinner.new)
	RunService.Heartbeat:Connect(function(dt)
		local turn = CFrame.Angles(0, math.rad(60) * dt, 0)
		for part in active do
			part.CFrame *= turn
		end
	end)
end
return SpinnerComponent
```

One shared connection serves every spinner; `destroy` removes the part from the shared set, so destroyed or untagged parts stop being updated.

**5.** Runs in any Luau:

```lua
--!strict
-- Runs in any Luau
local T = require("TestKit")
local StateMachine = require("StateMachine")

local function machine()
	return StateMachine.new("waiting", {
		waiting = { "intermission" },
		intermission = { "playing", "waiting" },
		playing = { "ended", "paused" },
		paused = { "playing", "ended" },
		ended = { "intermission", "waiting" },
	})
end

T.test("playing -> paused -> playing -> ended is legal", function()
	local m = machine()
	m:go("intermission"); m:go("playing"); m:go("paused"); m:go("playing"); m:go("ended")
	T.equal(m:current(), "ended")
end)
T.test("paused cannot jump to intermission", function()
	local m = machine()
	m:go("intermission"); m:go("playing"); m:go("paused")
	T.equal(pcall(function() m:go("intermission") end), false)
	T.equal(m:current(), "paused")
end)
T.summary()
```

### Chapter 5

**1.** Runs anywhere `Instance` exists:

```lua
--!strict
-- Studio
local function countParts(root: Instance): number
	local count = 0
	for _, descendant in root:GetDescendants() do
		if descendant:IsA("BasePart") then
			count += 1
		end
	end
	return count
end
```

**2.** (a) The client code ran before `Arena` replicated: use `workspace:WaitForChild("Arena"):WaitForChild("Floor")`. (b) With streaming on, `Arena` (or `Floor`) was not streamed in near the player: wait for it, make the model `Persistent` if every client always needs it, or handle its absence. (A third possibility is simply a misspelt name; `WaitForChild`'s five-second warning reveals it.)

**3.** Keep a set of spinners, add and remove them through tag signals, and update them in one `Heartbeat` handler:

```lua
--!strict
-- Studio · ServerScriptService/Spinners
local CollectionService = game:GetService("CollectionService")
local RunService = game:GetService("RunService")

local spinners: { [BasePart]: boolean } = {}

local function add(instance: Instance)
	if instance:IsA("BasePart") then
		instance.Anchored = true
		spinners[instance] = true
	end
end

local function remove(instance: Instance)
	if instance:IsA("BasePart") then
		spinners[instance] = nil
	end
end

for _, instance in CollectionService:GetTagged("Spinner") do
	add(instance)
end
CollectionService:GetInstanceAddedSignal("Spinner"):Connect(add)
CollectionService:GetInstanceRemovedSignal("Spinner"):Connect(remove)

RunService.Heartbeat:Connect(function(deltaTime)
	local turn = CFrame.Angles(0, math.rad(45) * deltaTime, 0)
	for part in spinners do
		part.CFrame *= turn
	end
end)
```

`GetInstanceRemovedSignal` fires when a tagged instance is destroyed or leaves the data model, so destroyed spinners leave the set.

**4.** Clients never need the templates; only the server clones them. In `ServerStorage` they cost clients no download or memory and cannot be inspected or copied by exploiters. `ReplicatedStorage` would be right if clients need them too, for example to show a preview of each rarity in the interface or to predict effects locally.

**5.** Count live shards and spawn when one is removed. `shardFolder.ChildRemoved` fires when a collected shard is destroyed; spawn the initial set at start:

```lua
-- Studio · ShardSpawner.start, event-driven
function ShardSpawner.start()
	for _ = 1, MAX_SHARDS do
		spawnOne()
	end
	shardFolder.ChildRemoved:Connect(function()
		task.delay(0.5, spawnOne) -- a short pause before the replacement appears
	end)
end
```

**6.**

```lua
--!strict
-- Studio
local ServerStorage = game:GetService("ServerStorage")

local function cloneFromTemplate(name: string, cframe: CFrame): Model?
	local template = ServerStorage:WaitForChild("ShardTemplates"):FindFirstChild(name)
	if template == nil or not template:IsA("Model") then
		warn(`No shard template named {name}`)
		return nil
	end
	local copy = template:Clone()
	copy:PivotTo(cframe)
	copy.Parent = workspace:WaitForChild("Shards") -- parent last
	return copy
end
```

**7.** Each property change after parenting is processed and replicated separately: the shard is sent to clients at its template position and colour, then moved and recoloured in further updates. A client may render one frame of the shard in the wrong place or colour, and the server sends more data than necessary. Set everything first and parent last, so clients receive the finished shard in one go.

### Chapter 6

**1.** `LocalScript`s only run in player-related containers (`StarterPlayerScripts`, `StarterCharacterScripts`, `StarterGui`, `StarterPack`, `ReplicatedFirst` and the player's copies), not in `ReplicatedStorage`. Fixes: replace it with a `Script` whose `RunContext` is `Client`, or turn it into a `ModuleScript` required by the client entry script (the book's pattern), or move it to `StarterPlayerScripts`.

**2.**

```lua
--!strict
-- Studio · ReplicatedStorage/Shared/Clock
local Clock = {}

function Clock.now(): number
	return workspace:GetServerTimeNow()
end

return Clock
```

One definition means one place to change if you later need something else (a test clock, a different time source), and it gives the concept a name that reads well at every call site.

**3.** The require of A starts running A, which requires B, which requires A while A is still loading: Roblox detects the cycle and errors. Break it by deferring one side's dependency until after both have loaded:

```lua
--!strict
-- Studio · module A
local A = {}
local B -- filled in by init

function A.init()
	B = require(script.Parent.B)
end

function A.hello(): string
	return "A, and B says " .. B.name()
end

return A
```

B can require A at its top, because A no longer requires B at load time; the entry script calls `A.init()` after every module has loaded.

**4.**

```lua
-- Studio · Signal.fire with isolated handlers
function signal.fire(_self, ...)
	local snapshot = table.clone(handlers)
	for _, handler in snapshot do
		task.spawn(handler, ...)
	end
end
```

New behaviour: an error in one handler no longer stops the others (it is reported in the Output by its own thread). But handlers that yield no longer delay `fire`, so `fire` returns before slow handlers finish, and code after `fire` cannot assume handlers have completed.

**5.** Advantage: one module's slow or yielding `start` (a data store call, a wait for an object) cannot delay the others, and an error in one does not prevent the rest from starting. Disadvantage: start order is no longer guaranteed, so a module cannot rely on another's `start` having finished; anything others depend on must be done in `init`.

**6.** Public: `ShardService.collected` (the signal other services connect to) and `ShardService.start` (called by the loader). Everything else (`collectFor`, `step`, the overlap parameters, the interval accumulator) is correctly local. Possibly missing: a way to pause pickups between rounds, such as `ShardService.setEnabled(on: boolean)`, which `RoundService` could call; adding it keeps `RoundService` from reaching into `ShardService`'s internals.

**7.** Every client receives and can read the module, so cheaters learn exactly how far they can push movement before the guard reacts. The value is only used by the server's `MovementGuard`, so it belongs in that server-only module (or a server-only config module in `ServerScriptService`). Shared modules should contain only what clients are allowed to know.

### Chapter 7

**1.** Causes: (a) the player's `leaderstats` folder has not been created yet (the code runs before the creating script, or the creating script errored); (b) the `player` variable is not a `Player` at all, for example the `hit.Parent` of a touch that was not a character, or `nil` from `GetPlayerFromCharacter`. Fix by checking each step:

```lua
--!strict
-- Studio
local function addShard(player: Player?)
	if player == nil then
		return
	end
	local stats = player:FindFirstChild("leaderstats")
	local shards = stats and stats:FindFirstChild("Shards")
	if shards and shards:IsA("IntValue") then
		shards.Value += 1
	end
end
```

Better still, keep the count in the profile (Chapter 15) and let `leaderstats` only display it.

**2.** Runs in any Luau:

```lua
--!strict
-- Runs in any Luau
local function safeCall<A...>(f: (A...) -> ...any, ...: A...): (boolean, any)
	return xpcall(f, function(err)
		return debug.traceback(tostring(err), 2)
	end, ...)
end

local ok, result = safeCall(function(x: number)
	if x > 1 then
		error("too big")
	end
	return x
end, 5)
print(ok, string.find(result, "too big") ~= nil) --> false  true
print(safeCall(function(x: number) return x * 2 end, 4)) --> true  8
```

**3.** Runs in any Luau:

```lua
--!strict
-- Runs in any Luau
local T = require("TestKit")
local Retry = require("Retry")

T.test("an always-failing call is tried `attempts` times, waiting 1 + 2 + 4", function()
	local calls, waited = 0, 0
	local ok = Retry.call(function()
		calls += 1
		error("still down")
	end, { attempts = 4, baseDelay = 1, maxDelay = 10, wait = function(s) waited += s end })
	T.equal(ok, false)
	T.equal(calls, 4)
	T.equal(waited, 7)
end)
T.summary()
```

**4.**

```lua
--!strict
-- Studio · ReplicatedStorage/Controllers/ClientErrorReporter
local ScriptContext = game:GetService("ScriptContext")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local ClientErrorReporter = {}
local count = 0

function ClientErrorReporter.start()
	local report = (require(ReplicatedStorage.Shared.Remotes) :: any).ClientErrors :: RemoteEvent
	ScriptContext.Error:Connect(function()
		count += 1
	end)
	task.spawn(function()
		while true do
			task.wait(60)
			if count > 0 then
				report:FireServer(count)
				count = 0
			end
		end
	end)
end

return ClientErrorReporter
```

The server must check the argument is a finite, non-negative integer within a sane maximum (a client could send `1e300`), rate-limit the remote (one per player per minute, using `Cooldown`), and treat the numbers as rough indicators, since a cheater can send anything. Log totals per server, not per player.

**5.** The `pcall` swallows every error inside `handleBuy`, including real bugs (a typo, a `nil` profile field), and the ignored result means nobody ever learns the purchase failed: players lose clicks and you lose the error message. Let the handler run normally, so bugs reach the Output and error reports; if this call sits at a boundary where one failure must not stop others, log it:

```lua
-- Studio
local ok, err = pcall(ShopService.handleBuy, player, id)
if not ok then
	warn(`handleBuy failed for {player.UserId} ({id}): {err}`)
end
```

### Chapter 8

**1.** A cheater fires `SetWalkSpeed(500)` and runs at 500 studs per second without buying anything. Redesign: the client sends `BuyUpgrade("Speed")`; the server checks the price against the saved profile, applies the purchase, and sets `humanoid.WalkSpeed` itself from the saved level (`CharacterService.applyStats`). No remote ever accepts a speed value.

**2.**

```lua
--!strict
-- Studio · server
local Players = game:GetService("Players")
local getLeaderboard = Instance.new("RemoteFunction")
getLeaderboard.Name = "GetLeaderboard"
getLeaderboard.Parent = game:GetService("ReplicatedStorage"):WaitForChild("Remotes")

getLeaderboard.OnServerInvoke = function(_player: Player)
	local rows = {}
	for _, p in Players:GetPlayers() do
		local shards = p:GetAttribute("Shards")
		table.insert(rows, { name = p.DisplayName, shards = if type(shards) == "number" then shards else 0 })
	end
	table.sort(rows, function(a, b) return a.shards > b.shards end)
	local top = {}
	for i = 1, math.min(5, #rows) do
		top[i] = rows[i]
	end
	return top
end
```

It is safe because it takes no input that changes anything, reveals only public information and does little work. Rate-limit it anyway if it ever becomes expensive.

**3.**

```lua
-- Studio · server side
local endsAt = workspace:GetServerTimeNow() + 120
workspace:SetAttribute("RoundPhase", "playing")
workspace:SetAttribute("RoundEndsAt", endsAt)
```

```lua
-- Studio · client side
local RunService = game:GetService("RunService")
RunService.PreRender:Connect(function()
	local endsAt = workspace:GetAttribute("RoundEndsAt")
	if type(endsAt) == "number" then
		local remaining = math.max(0, endsAt - workspace:GetServerTimeNow())
		-- show math.ceil(remaining)
	end
end)
```

Attributes on `Workspace` replicate to every client, including clients that join later, so no special handling for late joiners is needed.

**4.** The client sends its camera's look vector with a sequence number; the server validates it, normalises it and passes it on; receivers ignore stale messages. (The `LookDirection` remote is an `UnreliableRemoteEvent`.)

```lua
--!strict
-- Studio · client sender
local RunService = game:GetService("RunService")
local Remotes = require(game:GetService("ReplicatedStorage").Shared.Remotes)

local sequence = 0
local accumulated = 0
RunService.PreRender:Connect(function(deltaTime)
	accumulated += deltaTime
	if accumulated < 0.1 then
		return
	end
	accumulated = 0
	sequence += 1
	Remotes.LookDirection:FireServer(sequence, workspace.CurrentCamera.CFrame.LookVector)
end)
```

```lua
--!strict
-- Studio · server relay
local Players = game:GetService("Players")
local Remotes = require(game:GetService("ReplicatedStorage").Shared.Remotes)

local lastSequence: { [Player]: number } = {}

Remotes.LookDirection.OnServerEvent:Connect(function(player: Player, seq: unknown, look: unknown)
	if type(seq) ~= "number" or seq ~= seq or typeof(look) ~= "Vector3" then
		return
	end
	local v = look :: Vector3
	if v.X ~= v.X or v.Y ~= v.Y or v.Z ~= v.Z or v.Magnitude < 0.01 then
		return -- NaN or zero vector
	end
	if seq <= (lastSequence[player] or 0) then
		return -- stale or replayed
	end
	lastSequence[player] = seq
	for _, other in Players:GetPlayers() do
		if other ~= player then
			Remotes.LookDirection:FireClient(other, player, seq, v.Unit)
		end
	end
end)
Players.PlayerRemoving:Connect(function(player) lastSequence[player] = nil end)
```

Receivers keep the last sequence per sender and turn that character's neck `Motor6D` towards the newest direction. Sending `v.Unit`, not the raw vector, stops a client from sending enormous values to other clients.

**5.** If the event were fired before `Destroy` and something yielded in between, the shard would still be in `shardFolder` during the yield. Another pickup check (or another player's iteration) could find it and collect it again, so two players would be credited for one shard, and clients would be told twice. Destroying first makes the removal the "claim" and leaves nothing to race for.

**6.** On click, compute the expected result with the shared `Upgrades.check` and show it at once (the new level, the reduced balance, a pending style on the button). Then call `InvokeServer`. On success, keep the display (the replicated attributes will confirm it moments later). On refusal, restore the display from the replicated attributes (`SpeedLevel`, `Shards`), which the server never changed, and show the server's message. Never let the optimistic display feed back into a request: the next click must still send only the upgrade id.

**7.**

```lua
--!strict
-- Studio · ReplicatedStorage/Shared/Interpolated (client)
local Interpolated = {}

type Sample = { time: number, position: Vector3 }
export type Track = { samples: { Sample } }

function Interpolated.new(): Track
	return { samples = {} }
end

function Interpolated.push(track: Track, time: number, position: Vector3)
	table.insert(track.samples, { time = time, position = position })
	while #track.samples > 20 do
		table.remove(track.samples, 1)
	end
end

-- Position at `renderTime`, interpolated between the two samples around it.
function Interpolated.sample(track: Track, renderTime: number): Vector3?
	local samples = track.samples
	if #samples == 0 then
		return nil
	end
	for i = #samples, 2, -1 do
		local a, b = samples[i - 1], samples[i]
		if a.time <= renderTime and renderTime <= b.time then
			local alpha = (renderTime - a.time) / math.max(b.time - a.time, 1e-6)
			return a.position:Lerp(b.position, alpha)
		end
	end
	return samples[#samples].position -- outside the buffer: hold the latest
end

return Interpolated
```

Each frame: `local pos = Interpolated.sample(track, workspace:GetServerTimeNow() - 0.1)`, then pivot the local copy to it. Drawing 0.1 seconds in the past means there are usually samples on both sides to interpolate between.

**8.** `ShardCollected` (server to all clients: player, amount, position; clients only display), `BuyUpgrade` (client to server function: upgrade id; rate limit, `oneOf`, profile loaded, `Upgrades.check`), `LookDirection` (unreliable, client to server: sequence, vector; type, NaN, staleness, normalised before relay), `RoundState` (server to all: phase, data), `RequestDash` (client to server function: no arguments; cooldown), `SetTitle` (client to server: text; rate limit, length, UTF-8, filtered), `Announcement` (server to all). Test `BuyUpgrade` first: it changes saved, valuable state, so any gap there is an economy exploit.

### Chapter 9

**1.**

```lua
--!strict
-- Studio · ServerScriptService/Services/SkinService
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")

local RateLimiter = require(ReplicatedStorage.Shared.RateLimiter)
local Validate = require(ReplicatedStorage.Shared.Validate)
local PlayerDataService = require(ServerScriptService.Services.PlayerDataService)

local limiter = RateLimiter.new(3, 1, os.clock)
local equipSkin = Instance.new("RemoteEvent")
equipSkin.Name = "EquipSkin"
equipSkin.Parent = ReplicatedStorage:WaitForChild("Remotes")

equipSkin.OnServerEvent:Connect(function(player: Player, rawName: unknown)
	if not limiter:allow(player) then return end                 -- rate
	if not Validate.shortString(rawName, 32) then return end     -- type and range
	local profile = PlayerDataService.get(player) :: any
	if profile == nil or profile.ownedSkins == nil then return end
	local name = rawName :: string
	if profile.ownedSkins[name] ~= true then return end          -- possibility: owns it
	profile.equippedSkin = name
	PlayerDataService.markDirty(player)
end)
Players.PlayerRemoving:Connect(function(player) limiter:forget(player) end)
```

**2.** The vector's components may be `NaN` or infinite, and the position may be anywhere in the world: inside a wall, far out of bounds, or next to another player's base. Check each component is finite, then check the position is within a sensible distance of the player's character (and inside the map or the area pets may go), and rate-limit the remote.

**3.**

```lua
-- Studio · in MovementGuard
function MovementGuard.isSuspicious(player: Player): boolean
	local track = tracks[player]
	return track ~= nil and track.strikes >= 2
end
```

```lua
-- Studio · in ShardService.step
for _, player in Players:GetPlayers() do
	if MovementGuard.isSuspicious(player) then
		continue -- skip players the guard has recently corrected
	end
	-- ...the existing character checks and collectFor(player, root)...
end
```

`ShardService` requires `MovementGuard` at its top; there is no cycle because `MovementGuard` requires nothing of ours.

**4.** `UpdateAsync` yields. During the yield, the first player can start a second trade (or drop or sell the item) using the same items, because the ownership check already passed. Both trades then complete: items are duplicated. Fix: do the whole check-and-swap in memory with no yield between check and change (or hold a per-player lock across the operation), then save afterwards. For high-value trades, write both profiles' changes atomically, for example in one `UpdateAsync` on a trade record, and design the swap so that a crash mid-way cannot leave the item in both inventories.

**5.** A client can return anything ("ultra", `NaN`, a huge table), error the server's call, or never answer and leave the server thread waiting forever; and if it leaves mid-call, the server errors. Redesign: the client sends its graphics quality to the server with a `RemoteEvent` when it starts and when it changes (validated with `Validate.oneOf` and rate-limited), or better, the client simply adapts its own effects to its own setting without telling the server at all.

**6.** Count strikes for clearly abnormal input: rate limit exceeded (`"BuyUpgrade:rate"`) and invalid ids (`"BuyUpgrade:type"`), which the real shop interface never sends. Do not count "not enough shards", "already at max level" or "data still loading": an honest player double-clicking or racing a save hits those, and the interface may be slightly out of date because of latency.

**7.**

```lua
--!strict
-- Studio · inside MovementGuard.check, after the distance checks pass
local vipWall = workspace:WaitForChild("VipRoom"):WaitForChild("Wall") :: BasePart
local wallParams = RaycastParams.new()
wallParams.FilterType = Enum.RaycastFilterType.Include
wallParams.FilterDescendantsInstances = { vipWall }

local function crossedWall(from: Vector3, to: Vector3): boolean
	local delta = to - from
	if delta.Magnitude < 0.01 then
		return false
	end
	return workspace:Raycast(from, delta, wallParams) ~= nil
end
-- if crossedWall(track.position, root.Position) then root.CFrame = CFrame.new(track.position) end
```

False positives: the server teleporting a player through the wall (forgive it, as in section 9.6), a player legitimately entering through a door that is part of the wall model (exclude the doorway, or open the door server-side only for VIP owners), and a player respawning on the other side (reset the track on spawn).

**8.** The client still needs to find the remote to use it, so the name (or the object itself) must reach every client, where an exploiter can read it as easily as your client script does. Obscurity changes nothing an attacker cannot see; only server-side validation protects the remote.

### Chapter 10

**1.**

```lua
--!strict
-- Studio
local function placeInFrontOf(model: Model, character: Model, distance: number)
	local root = character:FindFirstChild("HumanoidRootPart")
	if root and root:IsA("BasePart") then
		model:PivotTo(root.CFrame * CFrame.new(0, 0, -distance))
	end
end
```

Multiplying by `CFrame.new(0, 0, -distance)` moves along the character's own forward axis and keeps its rotation, so the model faces the same way.

**2.**

```lua
--!strict
-- Studio
local function canSee(from: Vector3, to: Vector3, ignore: { Instance }): boolean
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = ignore
	local result = workspace:Raycast(from, to - from, params)
	return result == nil
end
```

Put the target (and the looker) in `ignore`, so a hit means something else is in the way; then `nil` means a clear line. Alternatively include the target and treat a hit on any of its parts as success.

**3.** The character is owned by the player's client, so velocity set on the server can be overwritten by the client's own simulation a moment later; setting it on the client changes it at the source and replicates.

```lua
--!strict
-- Studio · ReplicatedStorage/Controllers/LaunchPadController
local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")

local LaunchPadController = {}
local lastLaunch = 0

local function setUp(pad: Instance)
	if not pad:IsA("BasePart") then return end
	pad.Touched:Connect(function(hit)
		local character = Players.LocalPlayer.Character
		if character == nil or not hit:IsDescendantOf(character) then return end
		if os.clock() - lastLaunch < 1 then return end
		lastLaunch = os.clock()
		local root = character:FindFirstChild("HumanoidRootPart")
		local power = pad:GetAttribute("Power")
		if root and root:IsA("BasePart") and type(power) == "number" then
			root.AssemblyLinearVelocity = Vector3.new(root.AssemblyLinearVelocity.X, power, root.AssemblyLinearVelocity.Z)
		end
	end)
end

function LaunchPadController.start()
	for _, pad in CollectionService:GetTagged("LaunchPad") do setUp(pad) end
	CollectionService:GetInstanceAddedSignal("LaunchPad"):Connect(setUp)
end

return LaunchPadController
```

The movement guard must not flag the launch: either raise its vertical allowance near launch pads (the server knows where they are and their `Power`), or have the server notice the character standing on a pad and call `MovementGuard.forgive` or an `allowBurst` for a moment.

**4.**

```lua
--!strict
-- Studio · server
local PhysicsService = game:GetService("PhysicsService")
local Players = game:GetService("Players")

PhysicsService:RegisterCollisionGroup("Characters")
PhysicsService:CollisionGroupSetCollidable("Characters", "Characters", false)

local function setGroup(part: Instance)
	if part:IsA("BasePart") then
		part.CollisionGroup = "Characters"
	end
end

Players.PlayerAdded:Connect(function(player)
	player.CharacterAdded:Connect(function(character)
		for _, descendant in character:GetDescendants() do
			setGroup(descendant)
		end
		character.DescendantAdded:Connect(setGroup) -- accessories and tools added later
	end)
end)
```

**5.** It tests each part's axis-aligned *bounding box* against the sphere, not its true shape. A large, thin or rotated part can have a bounding box that reaches into the sphere while the part itself does not. For small round shards this hardly matters; for precise hit detection with big or oddly shaped parts, use `GetPartsInPart` or a check against the part's real geometry.

**6.** The server owns the rules: it picks the target, simulates the authoritative projectile with `fire`, and on hit checks the hit part belongs to a character (`hit.Instance:FindFirstAncestorOfClass("Model")` and `Players:GetPlayerFromCharacter`), then subtracts from `RoundService`'s score for that player. It fires a `RemoteEvent` to all clients with the origin and velocity when it shoots, and another with the hit position, so each client draws a cosmetic projectile and an impact effect locally. Clients never report hits.

**7.**

```lua
--!strict
-- Studio · client aiming helper
local function predictLanding(origin: Vector3, velocity: Vector3, ignore: { Instance }): Vector3?
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = ignore
	local gravity = Vector3.new(0, -workspace.Gravity, 0)
	local position, v = origin, velocity
	local dt = 0.05
	for _ = 1, math.floor(5 / dt) do
		local step = v * dt + gravity * (0.5 * dt * dt)
		local result = workspace:Raycast(position, step, params)
		if result then
			return result.Position
		end
		position += step
		v += gravity * dt
	end
	return nil
end
```

To draw the arc, record each intermediate `position` in a list and place small neon parts (or a `Beam` between attachments) at every second point, on the client only.

### Chapter 11

**1.**

```lua
--!strict
-- Studio · ServerScriptService/SpawnShield
local Players = game:GetService("Players")

local function onCharacterAdded(character: Model)
	local shield = Instance.new("ForceField")
	shield.Visible = true
	shield.Parent = character
	task.delay(5, function()
		if shield.Parent then
			shield:Destroy()
		end
	end)
end

Players.PlayerAdded:Connect(function(player)
	player.CharacterAdded:Connect(onCharacterAdded)
end)
```

(Roblox also gives a spawn force field automatically through `SpawnLocation.Duration`; this shows how to control it yourself.)

**2.** In `ShopService.handleBuy`, after a successful purchase:

```lua
-- Studio · ShopService
local CharacterService = require(ServerScriptService.Services.CharacterService)
-- ...after profile.upgrades[id] = level + 1 and markDirty:
if id == "Speed" then
	CharacterService.applyStats(player)
end
```

`CharacterService` requires `PlayerDataService`, and `ShopService` requires both; there is no cycle as long as neither requires `ShopService`.

**3.**

```lua
--!strict
-- Studio · ReplicatedStorage/Shared/InputKind (client)
local UserInputService = game:GetService("UserInputService")

local function kindOf(inputType: Enum.UserInputType): "keyboard" | "gamepad" | "touch"
	if inputType == Enum.UserInputType.Touch then
		return "touch"
	elseif inputType.Name:sub(1, 7) == "Gamepad" then
		return "gamepad"
	end
	return "keyboard" -- keyboard and mouse
end

local InputKind = {}
InputKind.current = kindOf(UserInputService:GetLastInputType())

UserInputService.LastInputTypeChanged:Connect(function(inputType)
	InputKind.current = kindOf(inputType)
end)

return InputKind
```

**4.**

```lua
--!strict
-- Studio · ServerScriptService/Services/DashService
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")

local Remotes = require(ReplicatedStorage.Shared.Remotes)
local MovementGuard = require(ServerScriptService.Services.MovementGuard)

local COOLDOWN = 2
local lastDash: { [Player]: number } = {}

local DashService = {}

function DashService.start()
	local requestDash = (Remotes :: any).RequestDash :: RemoteFunction
	requestDash.OnServerInvoke = function(player: Player): boolean
		local now = os.clock()
		if now - (lastDash[player] or -math.huge) < COOLDOWN then
			return false
		end
		lastDash[player] = now
		MovementGuard.allowBurst(player, 0.6)
		return true
	end
	Players.PlayerRemoving:Connect(function(player) lastDash[player] = nil end)
end

return DashService
```

In `MovementGuard`, record a burst deadline per player and raise the horizontal limit while it lasts:

```lua
-- Studio · MovementGuard additions
local DASH_SPEED = 60
local burstUntil: { [Player]: number } = {}

function MovementGuard.allowBurst(player: Player, seconds: number)
	burstUntil[player] = os.clock() + seconds
end

-- inside check(), replacing the maxHorizontal line:
local speedLimit = if (burstUntil[player] or 0) > now then math.max(humanoid.WalkSpeed, DASH_SPEED) else humanoid.WalkSpeed
local maxHorizontal = speedLimit * elapsed * TOLERANCE + 2
```

Clear `burstUntil[player]` in `PlayerRemoving` along with the track.

**5.**

```lua
--!strict
-- Studio · ServerScriptService/Fountain
local Players = game:GetService("Players")

local prompt = workspace:WaitForChild("Fountain"):WaitForChild("DrinkPrompt") :: ProximityPrompt
local COOLDOWN = 30
local lastDrink: { [Player]: number } = {}

prompt.Triggered:Connect(function(player: Player)
	local now = os.clock()
	if now - (lastDrink[player] or -math.huge) < COOLDOWN then
		return
	end
	local humanoid = player.Character and player.Character:FindFirstChildOfClass("Humanoid")
	if humanoid and humanoid.Health > 0 then
		lastDrink[player] = now
		humanoid.Health = humanoid.MaxHealth
	end
end)
Players.PlayerRemoving:Connect(function(player) lastDrink[player] = nil end)
```

**6.**

```lua
--!strict
-- Studio · HudController addition (client)
local UserInputService = game:GetService("UserInputService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local function addDashButton(gui: ScreenGui)
	if not UserInputService.TouchEnabled then
		return
	end
	local button = Instance.new("ImageButton")
	button.Name = "DashButton"
	button.AnchorPoint = Vector2.new(1, 1)
	button.Position = UDim2.new(1, -30, 1, -150) -- above the default jump button
	button.Size = UDim2.fromOffset(80, 80)
	button.BackgroundTransparency = 0.3
	Instance.new("UICorner").Parent = button
	button.Parent = gui

	local action = ReplicatedStorage:WaitForChild("Inputs"):WaitForChild("Gameplay"):WaitForChild("Dash") :: InputAction
	local binding = Instance.new("InputBinding")
	binding.UIButton = button
	binding.Parent = action
end
```

The `DashController` needs no change: it listens to the action, which now fires for the key, the gamepad button and the touch button alike.

**7.**

```lua
--!strict
-- Studio · server
local Players = game:GetService("Players")

local function applyTeamUniform(player: Player, shirtId: number, pantsId: number)
	local function apply(character: Model)
		local humanoid = character:WaitForChild("Humanoid") :: Humanoid
		local ok, description = pcall(function()
			return Players:GetHumanoidDescriptionFromUserIdAsync(player.UserId)
		end)
		if ok and description then
			description.Shirt = shirtId
			description.Pants = pantsId
			pcall(function()
				humanoid:ApplyDescription(description)
			end)
		end
	end
	player.CharacterAdded:Connect(apply)
	if player.Character then
		task.spawn(apply, player.Character)
	end
end
```

It must run on the server because a character's appearance changed on a client is seen only by that client; `ApplyDescription` on player characters is a server operation so that everyone sees the same uniform.

### Chapter 12

**1.**

```lua
--!strict
-- Studio · a wandering NPC (server)
local PathfindingService = game:GetService("PathfindingService")

local function wander(npc: Model, home: Vector3)
	local humanoid = npc:FindFirstChildOfClass("Humanoid") :: Humanoid
	local root = npc:FindFirstChild("HumanoidRootPart") :: BasePart
	root:SetNetworkOwner(nil)
	local path = PathfindingService:CreatePath({ AgentRadius = 2, AgentHeight = 5 })
	while npc.Parent and humanoid.Health > 0 do
		local target = if (root.Position - home).Magnitude > 60
			then home
			else home + Vector3.new(math.random(-30, 30), 0, math.random(-30, 30))
		local ok = pcall(path.ComputeAsync, path, root.Position, target)
		if ok and path.Status == Enum.PathStatus.Success then
			for i, waypoint in path:GetWaypoints() do
				if i > 1 then
					if waypoint.Action == Enum.PathWaypointAction.Jump then
						humanoid.Jump = true
					end
					humanoid:MoveTo(waypoint.Position)
					if not humanoid.MoveToFinished:Wait() then
						break
					end
				end
			end
		end
		task.wait(math.random(2, 5))
	end
end
```

**2.** Put a `PathfindingModifier` inside each lava part (or a large invisible part covering the region) with `Label = "Lava"`. The cost goes in the agent parameters passed to `CreatePath`: `Costs = { Lava = math.huge }`, in `ScavengerService.think`. An infinite cost makes the region impassable to path computation.

**3.** Server: after a scavenger destroys a shard in `think`, `npc:SetAttribute("Carried", (npc:GetAttribute("Carried") or 0) + 1)`. Client: a controller binds to scavenger models (tag them `Scavenger` when spawning), creates a `BillboardGui` with a `TextLabel` above each, and updates the text from `GetAttributeChangedSignal("Carried")`. Attributes replicate, so the client needs no remote.

**4.** Runs in any Luau:

```lua
--!strict
-- Runs in any Luau
local T = require("TestKit")

export type Option = { id: string, value: number, distance: number }

-- Higher value and shorter distance both raise the score; +10 stops very close shards dominating.
local function score(value: number, distance: number): number
	return value / (distance + 10)
end

local function best(options: { Option }): string?
	local bestId: string? = nil
	local bestScore = -math.huge
	for _, o in options do
		local s = score(o.value, o.distance)
		if s > bestScore then
			bestId, bestScore = o.id, s
		end
	end
	return bestId
end

T.test("a far epic beats a near common", function()
	T.equal(best({ { id = "common", value = 1, distance = 5 }, { id = "epic", value = 25, distance = 60 } }), "epic")
end)
T.test("between equal values, the nearer wins", function()
	T.equal(best({ { id = "far", value = 5, distance = 40 }, { id = "near", value = 5, distance = 8 } }), "near")
end)
T.test("no options gives nil", function()
	T.equal(best({}), nil)
end)
T.summary()
```

In `ScavengerService.chooseShard`, compute each candidate's value (from its `Value` attribute) and distance, skip claimed shards, and pass the list to `best`.

**5.** Expect most of the time in `ComputeAsync`, which is why paths are computed per trip, not per frame; the loop's other work (gathering candidates, `Nearest.find`) is small for 30 shards. If path computation dominates, reduce `think` frequency, reuse `Path` objects, shorten searches with `SEARCH_RADIUS`, or move computation into parallel actors (Chapter 18).

### Chapter 13

**1.** In `HudController.start`, add a third label and refresh it on `SpeedLevel` changes, using the shared curve so the number matches the server's:

```lua
-- Studio · HudController additions
local Upgrades = require(game:GetService("ReplicatedStorage").Shared.Upgrades)
local speedLabel = makeLabel("Speed", UDim2.new(0.15, 0, 0, 8), gui)
local function refreshSpeed()
	local level = localPlayer:GetAttribute("SpeedLevel")
	speedLabel.Text = `👟 {Upgrades.walkSpeedFor(if type(level) == "number" then level else 0)}`
end
refreshSpeed()
localPlayer:GetAttributeChangedSignal("SpeedLevel"):Connect(refreshSpeed)
```

**2.** Check the distance every few frames while the window is open:

```lua
-- Studio · ShopController additions
local RunService = game:GetService("RunService")
local stand = workspace:WaitForChild("Arena"):WaitForChild("ShopStand") :: BasePart

RunService.Heartbeat:Connect(function()
	if not window.Visible then return end
	local character = localPlayer.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	if root and root:IsA("BasePart") and (root.Position - stand.Position).Magnitude > 15 then
		ShopController.setOpen(false)
	end
end)
```

**3.**

```lua
--!strict
-- Studio · ReplicatedStorage/Controllers/Toast
local Players = game:GetService("Players")
local TweenService = game:GetService("TweenService")

local Toast = {}
local queue: { string } = {}
local showing = false
local label: TextLabel

local HIDDEN = UDim2.new(0.5, 0, 1, 60)
local SHOWN = UDim2.new(0.5, 0, 0.92, 0)

local function showNext()
	if showing or #queue == 0 then return end
	showing = true
	label.Text = table.remove(queue, 1) :: string
	local info = TweenInfo.new(0.3, Enum.EasingStyle.Quad)
	local slideIn = TweenService:Create(label, info, { Position = SHOWN })
	slideIn:Play()
	slideIn.Completed:Wait()
	task.wait(2)
	local slideOut = TweenService:Create(label, info, { Position = HIDDEN })
	slideOut:Play()
	slideOut.Completed:Wait()
	showing = false
	showNext()
end

function Toast.show(text: string)
	table.insert(queue, text)
	task.spawn(showNext)
end

function Toast.start()
	local gui = Instance.new("ScreenGui")
	gui.Name = "Toasts"
	gui.ResetOnSpawn = false
	gui.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
	label = Instance.new("TextLabel")
	label.AnchorPoint = Vector2.new(0.5, 1)
	label.Position = HIDDEN
	label.Size = UDim2.fromScale(0.4, 0.07)
	label.TextScaled = true
	label.BackgroundColor3 = Color3.fromRGB(20, 24, 40)
	label.TextColor3 = Color3.new(1, 1, 1)
	Instance.new("UICorner").Parent = label
	label.Parent = gui
end

return Toast
```

In `ShopController`, replace `print(reply.message)` with `Toast.show(reply.message)`.

**4.**

```lua
-- Studio · ShopController additions
local GuiService = game:GetService("GuiService")
local UserInputService = game:GetService("UserInputService")

-- in setOpen(true):
GuiService.SelectedObject = rows.Speed.button
-- in setOpen(false):
GuiService.SelectedObject = nil

UserInputService.InputBegan:Connect(function(input, processed)
	if input.KeyCode == Enum.KeyCode.ButtonB and window.Visible then
		ShopController.setOpen(false)
	end
end)
```

(Note that `processed` may be true here because the gamepad is navigating the interface; the B button still means "close", so this handler deliberately ignores it.)

**5.** Using the same module the server uses guarantees the client shows exactly the prices and limits the server enforces. A client-side copy of the costs would drift the first time someone changes a price in one place and not the other: the shop would show one price and charge another, or grey out buttons the player can afford. Greying out is never security either way; the server checks again.

**6.** In the HUD: ``shardLabel.Text = `💎 {Format.abbreviate(shards)}` ``; in the shop buttons: `` `Buy · {Format.abbreviate(cost)} 💎` ``. Runs in any Luau:

```lua
--!strict
-- Runs in any Luau
local T = require("TestKit")
local Format = require("Format")

T.test("one billion abbreviates to 1B", function()
	T.equal(Format.abbreviate(1_000_000_000), "1B")
end)
T.test("999,999 rounds down to 999.9K, never 1000K", function()
	T.equal(Format.abbreviate(999_999), "999.9K")
end)
T.summary()
```

The second test passes because `Format.abbreviate` divides by 1000 until the value is below 1000, so 999,999 becomes 999.999 K and is then rounded *down* to 999.9K rather than up to "1000K".

**7.**

```lua
--!strict
-- Studio · ShopController and ScreenController together (client)
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ScreenController = require(ReplicatedStorage.Controllers.ScreenController)

local gameplay = ReplicatedStorage:WaitForChild("Inputs"):WaitForChild("Gameplay") :: InputContext

local function openScreen(name: string)
	ScreenController.open(name)
	gameplay.Enabled = false
end

local function closeScreen()
	ScreenController.close()
	gameplay.Enabled = true
end

-- In ShopController.start, after building `window` and its rows:
-- ScreenController.register({ name = "Shop", frame = window, firstButton = rows.Speed.button })
-- prompt.Triggered: if ScreenController.isOpen("Shop") then closeScreen() else openScreen("Shop") end
```

Disabling the context switches off every action in it at once, so future gameplay actions are covered automatically.

### Chapter 14

**1.**

```lua
--!strict
-- Studio · client
local TweenService = game:GetService("TweenService")

local function pulse(part: BasePart): Tween
	local info = TweenInfo.new(0.8, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true)
	local tween = TweenService:Create(part, info, { Size = part.Size * 1.2 })
	tween:Play()
	return tween
end
```

`-1` repeats forever and `true` reverses each time, so the part grows and shrinks continuously. It is decoration: on the server it would replicate a size change many times a second to every client for no gameplay benefit.

**2.** Tween the window's `Position` between an off-screen point and its open position:

```lua
-- Studio · ShopController.setOpen with sliding
local TweenService = game:GetService("TweenService")
local OPEN = UDim2.fromScale(0.5, 0.5)
local CLOSED = UDim2.fromScale(0.5, 1.5)
local slideInfo = TweenInfo.new(0.35, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)

function ShopController.setOpen(open: boolean)
	if open then
		window.Position = CLOSED
		window.Visible = true
		refresh()
		TweenService:Create(window, slideInfo, { Position = OPEN }):Play()
	else
		local tween = TweenService:Create(window, slideInfo, { Position = CLOSED })
		tween:Play()
		tween.Completed:Once(function(state)
			if state == Enum.PlaybackState.Completed then
				window.Visible = false
			end
		end)
	end
end
```

The `Completed` state check stops a close from hiding a window that was reopened mid-slide.

**3.** Every client sees the replicated animation, but marker signals fire only on the client that loaded and played the track: the winner's. A sound that client plays would be heard only by that client. So the winner's client tells the server when the marker is reached, and the server (after a rate check) tells every client to play the thud locally at the character's feet:

```lua
-- Studio · on the winner's client
track:GetMarkerReachedSignal("Stomp"):Connect(function()
	stompRemote:FireServer()
end)
```

```lua
-- Studio · server relay
stompRemote.OnServerEvent:Connect(function(player: Player)
	if not limiter:allow(player) then return end
	local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart")
	if root and root:IsA("BasePart") then
		stompRemote:FireAllClients(root.Position - Vector3.new(0, 3, 0))
	end
end)
```

Each client then plays a 3D sound from an attachment at that position, so players nearby hear it and distant ones do not. The server uses its own copy of the character's position rather than trusting a position from the client.

**4.** The client sends a number; the server validates and stores it:

```lua
-- Studio · server handler
setEffectsVolume.OnServerEvent:Connect(function(player: Player, raw: unknown)
	if not limiter:allow(player) then return end
	if not Validate.finiteNumber(raw) then return end
	local volume = math.clamp(raw :: number, 0, 1)
	local profile = PlayerDataService.get(player) :: any
	if profile then
		profile.settings.effectsVolume = volume
		player:SetAttribute("EffectsVolume", volume)
		PlayerDataService.markDirty(player)
	end
end)
```

Add `effectsVolume = 0.8` to `DataSchema.default().settings` so `reconcile` gives existing players the field. The client sets `SoundService.Effects.Volume` from the `EffectsVolume` attribute, and the slider sends a value only when dragging ends, not every frame.

**5.** Problems: the server does work for every footstep of every player; sounds lag behind movement by the network delay; the owning player hears their own steps late; and the server's view of the character's movement is smoothed, so timing is off. Better: each client plays footstep sounds for every character it can see, locally, driven by that character's animation markers or its `Humanoid` state and speed. No network traffic, no server cost, perfect timing.

**6.** Keep a spring whose target is the latest shard count, step it each frame, and display its rounded position:

```lua
--!strict
-- Studio · HudController addition (client)
local RunService = game:GetService("RunService")

local display = { position = 0, velocity = 0, target = 0 }
local STIFFNESS = 60
local DAMPING = 2 * math.sqrt(STIFFNESS)

local function onShardsChanged(newValue: number)
	display.target = newValue
	pop(shardLabel) -- the existing pop animation
end

RunService.PreRender:Connect(function(dt)
	for _ = 1, 4 do -- substeps for stability
		local h = dt / 4
		local force = (display.target - display.position) * STIFFNESS - display.velocity * DAMPING
		display.velocity += force * h
		display.position += display.velocity * h
	end
	shardLabel.Text = `💎 {math.floor(display.position + 0.5)}`
end)
```

Critical damping means the number never overshoots the real value, which would briefly show the player more shards than they have.

**7.** In `AudioController` (or a small `ImpactController`), on `ShardCollected` for the local player with `amount >= 25`, call `CameraShake.shake(1)` if the `CameraShakeOn` attribute is not `false`. Add `cameraShake = true` to `DataSchema.default().settings`, publish it as the `CameraShakeOn` attribute in `PlayerDataService.publish`, and let a settings toggle send a validated boolean to the server, as the music toggle does (section 14.5).

### Chapter 15

**1.** In `publish`, add `player:SetAttribute("TotalCollected", profile.totalCollected)`. It is safe because the attribute is set by the server from the profile, so a client cannot change the server's copy. During `PlayerRemoving`, the `Player` instance and its attributes still exist (it is removed after the event's handlers start), so `LeaderboardService` reads the final value. It must not *yield* before reading, which it does not.

**2.** Runs in any Luau. The migration and pruning, with tests:

```lua
--!strict
-- Runs in any Luau: the version 4 migration and pruning, with its tests
local T = require("TestKit")

local THIRTY_DAYS = 30 * 24 * 60 * 60

-- Migration step: v3 receipts were { [purchaseId]: true }; v4 stores the time granted.
-- Old receipts get `now`, so they are kept for 30 days and then pruned like any other.
local function migrate3to4(data: any, now: number): any
	local receipts = {}
	for purchaseId, value in data.receipts or {} do
		receipts[purchaseId] = if type(value) == "number" then value else now
	end
	data.receipts = receipts
	data.version = 4
	return data
end

-- Run on every load, after migrations.
local function pruneReceipts(receipts: { [string]: number }, now: number)
	for purchaseId, grantedAt in receipts do
		if now - grantedAt > THIRTY_DAYS then
			receipts[purchaseId] = nil -- removing the current key while iterating is allowed
		end
	end
end

local now = 1_800_000_000
T.test("v3 receipts become timestamps", function()
	local data = migrate3to4({ version = 3, receipts = { a = true, b = true } }, now)
	T.equal(data.version, 4)
	T.equal(data.receipts.a, now)
end)
T.test("old receipts are pruned, recent ones kept", function()
	local receipts = { old = now - THIRTY_DAYS - 1, recent = now - 60 }
	pruneReceipts(receipts, now)
	T.equal(receipts.old, nil)
	T.equal(receipts.recent, now - 60)
end)
T.summary()
```

In `DataSchema`, add `[3] = function(data) return migrate3to4(data, os.time()) end` to the migrations, set `VERSION = 4`, change the `Profile` type's `receipts` to `{ [string]: number }`, call `pruneReceipts` at the end of `load`, and have `MonetizationService` record `os.time()` instead of `true` (update `Receipts.apply` to take the value to store).

**3.**

```lua
--!strict
-- Studio · ServerScriptService/AdminRestore (run from the command bar or a guarded admin command)
local DataStoreService = game:GetService("DataStoreService")
local store = DataStoreService:GetDataStore("ShardRushPlayers_v1")

local function restoreBefore(userId: number, beforeUnixMillis: number)
	local key = `Player_{userId}`
	-- Newest version created before the given time:
	local pages = store:ListVersionsAsync(key, Enum.SortDirection.Descending, nil, beforeUnixMillis)
	local versions = pages:GetCurrentPage()
	local chosen = versions[1]
	if chosen == nil then
		error("no version before that time")
	end
	local old = store:GetVersionAsync(key, chosen.Version)
	if type(old) == "table" then
		old.lock = nil -- the snapshot may hold a lock from the server that saved it
	end
	store:UpdateAsync(key, function(current: any)
		if type(current) == "table" and current.lock ~= nil then
			return nil -- someone is playing: refuse
		end
		return old, { userId }
	end)
end
```

Restrict any in-game version to your own `UserId` in server code. The player must be offline: a live server holds their session lock and its in-memory profile, and its next save would overwrite the restored data (the lock check above refuses while it is held).

**4.** Sequence: the autosave starts `save(player, false)` and yields inside `UpdateAsync`. The player leaves; without waiting, `onPlayerRemoving` calls `save(player, true)`, which writes the final data and releases the lock. Then the autosave's request completes *after* it, writing the lock back (`lock = { jobId = ..., at = now }`) with data that may be older than the final save. Now the profile is locked to a server that no longer has the player, so their next join waits for the lock to go stale, and if the autosave's data was older, recent progress is lost.

**5.** A data store write per purchase would spend budget per click and slow the shop. The in-memory profile is saved by the autosave within 90 seconds and when the player leaves. If the server crashes a minute after a purchase, the player loses up to one autosave interval of progress, including that purchase (their shards are also restored, since both changes were unsaved). To shorten the window: save soon after significant changes, debounced (for example, at most one extra save per player per 15 seconds when something valuable changed), or shorten the autosave interval while staying well inside the write budget.

**6.** Runs in any Luau. The migration step and its test, shown standalone:

```lua
--!strict
-- Runs in any Luau
local T = require("TestKit")

local function migrate3to4(data: any): any
	data.daily = data.daily or { lastClaimDay = nil, streak = 0 }
	data.version = 4
	return data
end

T.test("a version 3 save gains an empty daily streak", function()
	local data = migrate3to4({ version = 3, shards = 10 })
	T.equal(data.version, 4)
	T.equal(data.daily.streak, 0)
	T.equal(data.daily.lastClaimDay, nil)
	T.equal(data.shards, 10, "other fields untouched")
end)
T.test("an existing daily table is kept", function()
	local data = migrate3to4({ version = 3, daily = { lastClaimDay = 20000, streak = 4 } })
	T.equal(data.daily.streak, 4)
end)
T.summary()
```

In `DataSchema`, add `daily = { lastClaimDay = nil :: number?, streak = 0 }` to `default()` (note that `reconcile` treats a missing `lastClaimDay` as absent, which is what we want), add the step to `migrations`, bump `VERSION`, and extend the `Profile` type with `daily: { lastClaimDay: number?, streak: number }`.

**7.** The server can publish the seconds until the next reward as a *time*, not a duration: set an attribute `DailyNextAt = (today + 1) * 86400` (Unix seconds, from the server's `os.time()`), and the client computes `DailyNextAt - workspace:GetServerTimeNow()` each frame, formatted with `Format.clock`. `GetServerTimeNow` is the server's clock as seen from the client, so a player who changes their device clock changes nothing. When it reaches zero the button can switch to "Claim", but the server's own check in `ClaimDaily` still decides.

**8.** The profile's `shards` becomes `NaN`. At the next autosave or on leave, `save` calls `isSaveable`, where `isFinite(profile.shards)` is false (`NaN ~= NaN`), so `save` warns "Refusing to save corrupt profile" and returns `false` without writing. The data store still holds the last good save. When the player leaves, the final save is also refused, so the lock is *not* released; on rejoin, the new server sees a lock held by the old server's `JobId` and waits until it is stale (`LOCK_STALE_AFTER`), then loads the last good save. The player keeps their earlier progress, losing only changes since the last good save. (An improvement: on a refused final save, still release the lock with an `UpdateAsync` that clears `lock` without touching `data`.)

### Chapter 16

**1.**

```lua
--!strict
-- Studio · Arena place: return-to-lobby prompt (server)
local ServerScriptService = game:GetService("ServerScriptService")
local TeleportHelper = require(ServerScriptService.Services.TeleportHelper)

local LOBBY_PLACE_ID = 0 -- your Lobby place id
local prompt = workspace:WaitForChild("Arena"):WaitForChild("ExitPad"):WaitForChild("ReturnPrompt") :: ProximityPrompt
local sending: { [Player]: boolean } = {}

prompt.Triggered:Connect(function(player: Player)
	if sending[player] then
		return -- already on the way
	end
	sending[player] = true
	if not TeleportHelper.send(LOBBY_PLACE_ID, { player }) then
		sending[player] = nil -- allow another try
	end
end)
```

**2.** `PartyService` keeps `{ [leader]: { members } }` with invitations accepted through a validated remote. When the portal launches, it teleports each party as a unit by putting all members in the same `TeleportAsync` call with one `TeleportOptions` whose `ReservedServerId` is shared. Calling `TeleportAsync` with the whole list and the same reserved server id is what keeps them together; separate calls with different ids would split them.

**3.**

```lua
--!strict
-- Studio · Lobby: ServerListService
local MemoryStoreService = game:GetService("MemoryStoreService")
local Players = game:GetService("Players")

local servers = MemoryStoreService:GetSortedMap("LobbyServers")
local ServerListService = {}
ServerListService.busiest = {} :: { { id: string, players: number } }

function ServerListService.start()
	while true do
		local count = #Players:GetPlayers()
		pcall(function()
			servers:SetAsync(game.JobId, { players = count }, 60, count)
		end)
		local ok, items = pcall(function()
			return servers:GetRangeAsync(Enum.SortDirection.Descending, 5)
		end)
		if ok then
			local list = {}
			for _, item in items do
				table.insert(list, { id = item.key, players = item.sortKey })
			end
			ServerListService.busiest = list
		end
		task.wait(30)
	end
end

return ServerListService
```

The 60-second expiry is the cleanup: a server that crashes or shuts down stops refreshing its entry, and the entry disappears within a minute, so the list never shows dead servers.

**4.** In `PlayerDataService.addShards`, right after `totalCollected` increases: if the old total was below 10,000 and the new total is at or above it, call the badge helper (in a spawned thread, since badge calls yield). Checking the crossing (old below, new at or above) means it runs once at the right moment, not on every pickup; `UserHasBadgeAsync` inside the helper guards against repeats across sessions.

**5.**

```lua
--!strict
-- Studio · server: admin broadcast
local MessagingService = game:GetService("MessagingService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local ADMINS = { [0] = true } -- your UserId(s)
local announce = (require(ReplicatedStorage.Shared.Remotes) :: any).Announcement :: RemoteEvent

pcall(function()
	MessagingService:SubscribeAsync("AdminBroadcast", function(message)
		if type(message.Data) == "string" and #message.Data <= 120 then
			announce:FireAllClients(message.Data)
		end
	end)
end)

Players.PlayerAdded:Connect(function(player)
	if not ADMINS[player.UserId] then
		return
	end
	player.Chatted:Connect(function(text)
		local body = string.match(text, "^/broadcast%s+(.+)$")
		if body then
			pcall(MessagingService.PublishAsync, MessagingService, "AdminBroadcast", body)
		end
	end)
end)
```

The `UserId` check on the server is the restriction; clients cannot publish to `MessagingService` at all. For a planned restart, prefer the Creator Hub's server restart, which migrates players; the broadcast is the warning, not the mechanism.

### Chapter 17

**1.** Record where the character died, and when the receipt arrives, respawn them there:

```lua
-- Studio · MonetizationService additions
local lastDeath: { [Player]: CFrame } = {}
-- in PlayerAdded: on each CharacterAdded, connect humanoid.Died to record
-- lastDeath[player] = root.CFrame

grants[PRODUCT_REVIVE] = function(player)
	local deathCFrame = lastDeath[player]
	if deathCFrame == nil then
		return false -- nothing to revive at: do not grant (the receipt will come back)
	end
	player:LoadCharacter()
	local character = player.Character
	if character then
		character:PivotTo(deathCFrame + Vector3.new(0, 3, 0))
	end
	lastDeath[player] = nil
	return true
end
```

If they have already respawned, decide a fair rule and grant it anyway, because the player paid: for example, move the living character to the death position and give a short force field. Never take the Robux and give nothing; if you truly cannot deliver, design the prompt so it can only be bought while dead. (Note that `LoadCharacter` yields and the grant runs inside the receipt handler; that is allowed there.)

**2.**

```lua
-- Studio · legacy callback version
MarketplaceService.ProcessReceipt = function(receipt)
	local decision = handleReceipt(receipt)
	if decision == Enum.ReceiptDecision.Processed then
		return Enum.ProductPurchaseDecision.PurchaseGranted
	end
	return Enum.ProductPurchaseDecision.NotProcessedYet
end
```

Only one script may set `ProcessReceipt`, so the whole game's product handling must go through this one callback.

**3.**

```lua
--!strict
-- Studio · ReplicatedStorage/Shared/Config
local Config = table.freeze({
	PASS_DOUBLE_SHARDS = 0, -- your ids
	PRODUCT_250_SHARDS = 0,
	MAX_SHARDS = 30,
	ROUND_LENGTH = 120,
})
return Config
```

Both sides then use `Config.PASS_DOUBLE_SHARDS` instead of their own constants. Freezing stops any script changing a value at runtime and confusing every other script.

**4.** In order: the Creator Hub's sales data for the product (did the purchase happen, and when); your server logs or analytics for warnings from `handleReceipt` (data not loaded, save failed); the player's profile in the data store (`receipts` for that `PurchaseId`, and their shard count over time using `ListVersionsAsync`); then whether the receipt is still unresolved, which means Roblox will redeliver it when they next join a server, so asking them to rejoin may fix it.

**5.** If shards can only be earned by play, nothing is bought with Robux, so the policy does not apply. Once a developer product sells shards, shards become currency bought with Robux, and the Lucky Crate becomes a paid random item: you must show every outcome and its odds before opening, and in regions where `ArePaidRandomItemsRestricted` is true, offer an alternative (sell outcomes directly, a fixed order, or a free path) or block it.

**6.** Counting the multiplier in round scores makes the pass a competitive advantage in each round: payers win more often, which feels unfair to others and, in a game played by children, invites pressure to buy. Excluding it keeps rounds a contest of play, while the pass still speeds up long-term progress (upgrades). Most designers would exclude it. Implementation: `ShardService.collected` fires with the base amount; `RoundService` adds the base amount to round scores, while the `GameplayLinks` connection multiplies only the amount given to `PlayerDataService.addShards`.

**7.** Add `PRODUCT_1000_SHARDS` to `Config`, and `grants[Config.PRODUCT_1000_SHARDS] = function(player) PlayerDataService.addShards(player, 1000) return true end` in `MonetizationService`. In the shop, each bundle row reads its price with `PriceCache.get(id, Enum.InfoType.Product)` and shows `` `{Format.commas(price)} Robux` ``. If the call fails, `PriceCache.get` returns `nil`: the row shows the bundle without a price ("Buy"), and the purchase prompt Roblox shows on click displays the authoritative price, so the player is never misled.

### Chapter 18

**1.** Wrap the body of `step` after the interval check:

```lua
-- Studio · ShardService.step
debug.profilebegin("ShardPickups")
for _, player in Players:GetPlayers() do
	-- ...
end
debug.profileend()
```

In the MicroProfiler, find the `ShardPickups` label on the server frames (use the Developer Console's server MicroProfiler in a live server). With a handful of players it should be a small fraction of a millisecond; the measured number is what matters, and it tells you whether the 0.1-second interval could be shorter.

**2.**

```lua
--!strict
-- Studio · ServerScriptService/Services/ShardPool
local ServerStorage = game:GetService("ServerStorage")

local poolFolder = Instance.new("Folder")
poolFolder.Name = "ShardPool"
poolFolder.Parent = ServerStorage

local ShardPool = {}
local free: { [string]: { Model } } = {}

function ShardPool.take(template: Model): Model
	local list = free[template.Name]
	local shard = list and table.remove(list)
	if shard == nil then
		shard = template:Clone()
	end
	shard:SetAttribute("Value", template:GetAttribute("Value")) -- reset anything a round may have changed
	return shard :: Model
end

function ShardPool.give(shard: Model)
	shard.Parent = poolFolder -- out of the world, but not destroyed
	local list = free[shard.Name] or {}
	free[shard.Name] = list
	table.insert(list, shard)
end

return ShardPool
```

Reset everything that can change on a live shard: attributes, transparency or effects you altered, and any connections made on it (disconnect them when giving it back, or they accumulate). `ShardService` then calls `ShardPool.give(shard)` instead of `shard:Destroy()`; since the shard leaves `shardFolder` immediately, the double-collection protection still holds. Tags stay on pooled shards, so client visuals see them return to the world as new instances arriving.

**3.** Collect into a list per player per check, then fire once:

```lua
-- Studio · ShardService.collectFor, batched
local collected = {}
for _, part in parts do
	-- ...same checks...
	shard:Destroy()
	ShardService.collected:fire(player, amount)
	table.insert(collected, { amount = amount, position = position })
end
if #collected > 0 then
	Remotes.ShardCollected:FireAllClients(player, collected)
end
```

On the client, loop over the list: one burst per entry, and one "+N" label with the sum.

**4.** Every respawn adds another `PreRender` connection, and the old ones keep running, updating health bars of characters that no longer exist; memory and per-frame work grow with each life. With `Cleanup`, create one per life, add the connection to it, and call `life:clean()` at the start of the next `CharacterAdded` (and when the player leaves), as in section 18.6.

**5.** Shards far from a player would not exist on their client, which `ShardVisuals` already handles through tag signals. But the shop stand might stream out: make it `Persistent` or have `ShopController` wait for it each time instead of once at start. Pickup effects for distant shards arrive with positions in unloaded areas; skip effects beyond a distance. A minimap or leaderboard that lists shards would need server-sent data rather than reading `Workspace`. And the spawner should spread shards near players rather than evenly over a huge map.

**6.**

```lua
--!strict
-- Studio · server admin report
local Players = game:GetService("Players")
local Stats = game:GetService("Stats")
local ADMIN_ID = 0 -- your UserId

local function report(): string
	local scavengers = 0
	for _, child in workspace:GetChildren() do
		if child.Name == "Scavenger" then
			scavengers += 1
		end
	end
	return string.format(
		"players=%d instances=%d shards=%d scavengers=%d memoryMb=%.0f",
		#Players:GetPlayers(),
		#workspace:GetDescendants(),
		#workspace:WaitForChild("Shards"):GetChildren(),
		scavengers,
		Stats:GetTotalMemoryUsageMb()
	)
end

Players.PlayerAdded:Connect(function(player)
	if player.UserId ~= ADMIN_ID then
		return
	end
	player.Chatted:Connect(function(message)
		if message == "/perf" then
			print(report())
		end
	end)
end)
```

(If `Player.Chatted` does not fire in your experience's chat setup, register a `TextChatCommand` with the alias `/perf` in `TextChatService` instead and check the sender's `UserId` in its `Triggered` handler. Either way, the `UserId` check on the server is what keeps the command private.) Steady growth in instances or memory over a long session with stable player counts points to a leak.

**7.** 400 × 30 = 12,000 parts plus their internal objects. Options: (a) build one tree as a single `MeshPart` (export the 30-part tree to a 3D tool, or model it there) and place 400 copies: 400 instances, a 97% cut, and the copies share one mesh in memory; (b) beyond a certain distance, replace groups of trees with a few large "billboard" or low-detail meshes, and use `Model.LevelOfDetail` / streaming so distant trees render as simplified imposters; (c) combine many trees into a few large meshes for the far background. Set `CastShadow` off on distant trees and `CanCollide`/`CanTouch`/`CanQuery` off on leaves players cannot reach.

### Chapter 19

**1, 2 and 3.** Runs in any Luau. The rounding tests use values where `math.floor` and `math.round` differ (102.4 and 129.6); the distribution test uses a seeded Park-Miller generator, so it is repeatable:

```lua
--!strict
-- Runs in any Luau: solutions to Chapter 15, exercises 1 to 3
local T = require("TestKit")
local Upgrades = require("Upgrades")
local DataSchema = require("DataSchema")
local WeightedPick = require("WeightedPick")

-- Exercise 1: values where floor and round differ catch a rounding change.
T.test("Speed level 3 rounds down (25 * 1.6^3 = 102.4)", function()
	T.equal(Upgrades.costOf("Speed", 3), 102)
end)
T.test("Magnet level 1 rounds down (40 * 1.8 = 72)", function()
	T.equal(Upgrades.costOf("Magnet", 1), 72)
end)
T.test("Magnet level 2 rounds down (40 * 3.24 = 129.6, round would give 130)", function()
	T.equal(Upgrades.costOf("Magnet", 2), 129)
end)

-- Exercise 2: the current loader keeps unknown fields.
T.test("migration keeps unknown extra fields", function()
	local p = DataSchema.load({ version = 1, coins = 3, petName = "Rex" })
	T.equal((p :: any).petName, "Rex")
end)

-- Exercise 3: a small seeded generator (the Park-Miller "minimal standard" generator) and a distribution check.
-- 16807 * 2^31 stays below 2^53, so every step is exact in a double.
local function makeRng(seed: number): () -> number
	local state = seed
	return function()
		state = (state * 16807) % 2147483647
		return (state - 1) / 2147483646 -- in [0, 1)
	end
end

T.test("over 100,000 rolls each rarity is within 1% of its weight", function()
	local entries = {
		{ value = "common", weight = 80 },
		{ value = "rare", weight = 18 },
		{ value = "epic", weight = 2 },
	}
	local roll = makeRng(42)
	local counts = { common = 0, rare = 0, epic = 0 }
	local N = 100_000
	for _ = 1, N do
		local v = WeightedPick.pick(entries, roll)
		counts[v] += 1
	end
	T.truthy(math.abs(counts.common / N - 0.80) < 0.01, "common share")
	T.truthy(math.abs(counts.rare / N - 0.18) < 0.01, "rare share")
	T.truthy(math.abs(counts.epic / N - 0.02) < 0.01, "epic share")
end)
T.summary()
```

On exercise 2, both views are defensible. Keeping unknown fields protects data written by a newer version (or by a teammate's experimental feature) from being destroyed by older code. Dropping them keeps saves small and stops junk accumulating forever. A common compromise is to keep them but log a warning, and remove fields deliberately in a migration when you retire them.

**4.**

```json
{
	"name": "shard-rush",
	"tree": {
		"$className": "DataModel",
		"ReplicatedStorage": {
			"Shared": { "$path": "src/shared" },
			"Controllers": { "$path": "src/client/controllers" },
			"Client": { "$path": "src/client/init.client.luau" }
		},
		"ServerScriptService": {
			"Server": { "$path": "src/server/init.server.luau" },
			"Services": {
				"$path": "src/server/services",
				"DataSchema": { "$path": "src/server/DataSchema.luau" }
			}
		}
	}
}
```

**5.** Replication and latency (two clients seeing a shard vanish at once), streaming in and out, the feel of movement and the dash, purchase prompts and receipt timing, session locking across real server hops, and how the interface looks on real phones. They depend on the engine, the network and real devices, which unit tests replace with fakes; only playing (preferably with several real players and a low-end phone) exercises them.

**6.**

```text
# Packages installed by Wally; recreated with `wally install`
Packages/
ServerPackages/
# Built place files; the source of truth for code is src/
*.rbxl
*.rbxlx
*.rbxm.lock
# Rojo sourcemap, regenerated by tools that need it
sourcemap.json
# Editor and OS clutter
.vscode/settings.json
.DS_Store
```

Each line keeps out something that is either generated (packages, builds, sourcemaps) or personal (editor settings), so the repository holds only what humans write and the configuration that reproduces the rest.

**7.** Rojo treats the files on disk as the source of truth. When the file for `ShopService` was next saved (or the sync refreshed), Rojo overwrote the script in Studio with the file's contents, discarding the edit made in Studio. Recovery: if the place was not saved after the overwrite, Studio's undo (Ctrl+Z) may bring it back; otherwise, check the place's version history in the Creator Hub for a version saved before the sync, and copy the change into the file by hand. The rule: never edit Rojo-managed scripts in Studio; edit the files.

### Chapter 20

**1.** A sample checklist: (1) What problem does it solve that we have now? (2) When was the last release, and are issues answered? (3) What is the licence, and does it allow commercial use? (4) Have we read the code that touches data, purchases, remotes or `require` by id? (5) How big is it, and does it pull in other dependencies? (6) Can we remove it later without rewriting the game? (7) Does it work with our type-checking mode and the new type solver? (8) Is there a test suite? Applying it to a library means reading its repository's README, releases, open issues and source for those answers.

**2.** Migrations must run *before* `Reconcile`. `Reconcile` fills missing fields from the template, so if it ran first, an old save's `coins` field would sit beside a freshly added `shards = 0`, and the version-1 migration (which moves `coins` into `shards`) would then overwrite a zero it should have created, or worse, see `shards` already present and skip. Run `DataSchema`'s migration steps on `profile.Data` based on its `version`, then `Reconcile`, then any final checks.

**3.** In Promise style: wrap `UserOwnsGamePassAsync` in `Promise.new`, chain `:timeout(5)`, `:andThen(function(owns) ownsDouble[player] = owns == true end)`, `:catch(function() ownsDouble[player] = false end)`. For this function it is not clearly better: it is a single call with a simple fallback, and the plain `pcall` version reads just as well. A timeout is the one real gain; promises earn their keep when several async steps combine.

**4.** A Fusion shop has a `Value` for `shards` and one per upgrade level (each updated from player attributes), and for each row a `Computed` producing the button text and colour from those values with `Upgrades.check`, plus an `[OnEvent "Activated"]` handler that calls `BuyUpgrade`. The `refresh` function, the `rows` table of instance references and the attribute-change wiring that calls `refresh` disappear: the interface updates itself when the values change.

**5.** Measure first: the Developer Console's network tab on a full server (data received per second per client), and the MicroProfiler for time spent in remote handling. A library is justified if remotes are a significant share of bandwidth or frame time and the traffic is something the library compresses well (many small, frequent, structured messages). For Shard Rush's handful of small events, the measurement will show nothing worth fixing.

### Chapter 21

**1.**

```lua
-- Studio · HudController, replacing the timer update
RunService.PreRender:Connect(function()
	local phase = workspace:GetAttribute("RoundPhase")
	local endsAt = workspace:GetAttribute("RoundEndsAt")
	local remaining = if type(endsAt) == "number" then math.max(0, math.ceil(endsAt - workspace:GetServerTimeNow())) else 0
	local clock = string.format("%d:%02d", remaining // 60, remaining % 60)
	if phase == "waiting" then
		timerLabel.Text = "Waiting for players"
	elseif phase == "intermission" then
		timerLabel.Text = `Next round in {clock}`
	elseif phase == "playing" then
		timerLabel.Text = `Collect! {clock}`
	elseif phase == "ended" then
		timerLabel.Text = if lastWinner then `{lastWinner.DisplayName} wins!` else "Round over"
	end
end)
Remotes.RoundState.OnClientEvent:Connect(function(phase: string, winner: Player?)
	if phase == "ended" then
		lastWinner = winner
	end
end)
```

(Declare `local lastWinner: Player? = nil` above.)

**2.** In `RoundService.runRound`, right after `pickWinner`, call `PlayerDataService.addShards(winner, 50)`; it lives there because the round service knows who won. `addShards` does nothing if the player has no session, so if the winner left between the end of the round and the call, the bonus is silently lost. For a bonus worth protecting, record it in a data store queue keyed by `UserId` (for example a small `PendingRewards` store written with `UpdateAsync`) and grant it when they next join.

**3.** Add `title = ""` to the defaults and a migration (version 4, or 5 if you did Chapter 15's exercise 2) that sets `data.title = data.title or ""`. On load, after `PlayerDataService` creates the session, filter the stored title before publishing it:

```lua
-- Studio · after loading a profile
if profile.title ~= "" then
	local filtered = filterForEveryone(profile.title, player.UserId)
	player:SetAttribute("Title", filtered or "")
end
```

`TitleService` saves the player's *raw* text in the profile (so it can be re-filtered under current rules) and only ever shows filtered text.

**4.**

```lua
--!strict
-- Studio · server-side admin command
local Players = game:GetService("Players")
local ADMIN_ID = 0 -- your UserId

local function banForADay(admin: Player, target: Player, reason: string)
	if admin.UserId ~= ADMIN_ID then
		return
	end
	local ok, err = pcall(function()
		Players:BanAsync({
			UserIds = { target.UserId },
			Duration = 24 * 60 * 60,    -- seconds; -1 would be permanent
			DisplayReason = reason,      -- shown to the banned player
			PrivateReason = `banned by {admin.UserId}: {reason}`, -- for your records
			ExcludeAltAccounts = false,  -- also ban detected alt accounts
			ApplyToUniverse = true,      -- every place in the experience
		})
	end)
	if not ok then
		warn("Ban failed:", err)
	end
end
```

**5.** Three possibilities: (a) spawn the first few shards right next to the spawn point, so the first one is collected within seconds; measure with a funnel step "first shard collected" and its timing. (b) Show a one-line goal and an arrow to the nearest shard for new players only; measure the share of new players reaching "first upgrade bought". (c) Make the first upgrade cost 10 shards instead of 25; measure day-1 retention for players who joined after the change against those before. Change one at a time, so you know which helped.

**6.** Add to the `intermission` enter handler: `for _, shard in shardFolder:GetChildren() do shard:Destroy() end` (or return them to the pool from Chapter 18's exercise). It belongs in the handler because it is part of entering that phase. `ShardSpawner`'s loop refills the folder up to `MAX_SHARDS` automatically on its next ticks, so intermission ends with a fresh field; if you used the event-driven spawner from Chapter 5's exercise 5, the `ChildRemoved` events trigger refills too, so make the spawner ignore removals during a reset or simply respawn all `MAX_SHARDS` after clearing.

**7.** The server decides, because the profile lives there: after loading, if `profile.lastSeenVersion ~= Config.VERSION`, it fires a `ShowWhatsNew` remote to that player (or sets a `WhatsNew` attribute) and updates `profile.lastSeenVersion = Config.VERSION` with `markDirty`. The client shows the panel when told. Doing it on the server means the "seen" flag is saved with the profile and works across devices; a client-side flag would reappear on every new device.

## Appendix B: Glossary

| Term | Meaning |
| --- | --- |
| **Actor** | An instance whose descendant scripts can run in parallel with other actors (Parallel Luau). |
| **Anchored** | A part property; anchored parts are never moved by physics. |
| **Assembly** | A group of parts joined rigidly that physics moves as one body. |
| **Attribute** | A custom property you attach to any instance; replicates like a real property. |
| **Backoff** | Waiting longer after each failed retry (1, 2, 4 seconds...), so a busy service is not hammered. |
| **Badge** | An achievement on a player's profile, awarded by the server with `BadgeService:AwardBadgeAsync`. |
| **BindToClose** | `game:BindToClose(f)`: runs `f` before a server shuts down, with up to 30 seconds to finish. |
| **CFrame** | Coordinate frame: a position plus a rotation. |
| **Character** | A player's avatar model in `Workspace`, rebuilt at every spawn. |
| **Client** | A player's device, running client scripts; fully controlled by the player. |
| **CollectionService** | The service that manages tags on instances. |
| **Component** | An object attached to a tagged instance, created and destroyed as the tag comes and goes. |
| **Composition** | Building objects from small parts (health, attack, movement) instead of inheritance trees. |
| **Controller** | In this book, a client-side module with `init` and `start` functions. |
| **Creator Hub** | create.roblox.com: where you manage experiences, products, analytics and documentation. |
| **Data model** | The tree of all instances in a running game, rooted at `game`. |
| **Data store** | Roblox's persistent cloud key-value storage, used through `DataStoreService`. |
| **Deferred events** | The signal mode in which event handlers run at the next resumption point rather than instantly. |
| **Developer product** | A product that can be bought any number of times; granted through receipts. |
| **Experience** | Roblox's word for a game: one or more places published together. |
| **Exploit** | A program that injects code into the Roblox client to cheat. |
| **Game pass** | A product bought once that grants a lasting perk; checked with `UserOwnsGamePassAsync`. |
| **Generalized iteration** | Luau's `for k, v in t do`, which loops over a table without `pairs` or `ipairs`. |
| **Humanoid** | The object inside a character that handles movement, health and animation. |
| **HumanoidRootPart** | The invisible central part of a character; its position is the character's position. |
| **Idempotent** | Safe to apply more than once with the same result; required of receipt handling. |
| **IKControl** | An instance that bends a joint chain so a body part reaches a target (inverse kinematics). |
| **Input Action System** | Declarative input: `InputContext`, `InputAction` and `InputBinding` instances. |
| **Instance** | Any object in the data model; the base class of all engine objects. |
| **JobId** | `game.JobId`: a unique id for the running server; used as a session lock owner. |
| **Luau** | Roblox's programming language: Lua 5.1 with types, a faster VM and extensions. |
| **MemoryStoreService** | Fast, short-lived storage shared by all servers of an experience. |
| **MessagingService** | Best-effort messages between the servers of one experience, by topic. |
| **Metamethod** | A special key in a metatable (`__index`, `__add`, `__eq`...) that changes how a table behaves. |
| **ModuleScript** | A script that returns a value to whoever requires it; runs once per environment. |
| **Native code generation** | Compiling Luau to machine code with `--!native` or `@native`. |
| **Network ownership** | Which machine (server or a client) simulates an unanchored assembly. |
| **NPC** | Non-player character: a character controlled by your scripts. |
| **Ordered data store** | A data store that keeps integer values sorted, used for leaderboards. |
| **PathfindingService** | Computes routes around obstacles for an agent of a given size. |
| **Place** | One world within an experience, saved as a place file. |
| **ProximityPrompt** | A built-in interaction prompt that works on every device. |
| **Receipt** | Roblox's notice that a developer product was bought; must be acknowledged once granted. |
| **Refinement** | The type checker narrowing a value's type after a check such as `if x then`. |
| **RemoteEvent / RemoteFunction** | Instances that carry messages between server and clients. |
| **Replication** | The engine copying the server's changes to clients. |
| **Reserved server** | A server only your teleports can reach, used for private matches. |
| **Robux** | Roblox's virtual currency. |
| **Rojo** | A community tool that syncs files on disk into Studio. |
| **RunContext** | A `Script` property deciding whether it runs on the server or the client. |
| **ScriptContext.Error** | An event that fires whenever any script on that side errors; used for error logging. |
| **Service** | A singleton instance under `game` that owns part of the engine; in this book also a server module. |
| **Session lock** | A marker in saved data recording which server currently owns a player's profile. |
| **Signal** | An event object; Roblox's are `RBXScriptSignal`, and this book has a pure-Luau `Signal` module. |
| **State machine** | A model with a fixed set of states and allowed transitions between them. |
| **StreamingEnabled** | The setting that sends clients only the parts of the world near them. |
| **Strict mode** | `--!strict`: full type checking for a script. |
| **Stud** | Roblox's unit of length. |
| **Studio** | Roblox's editor for building and testing experiences. |
| **Tag** | A string label on an instance, used with `CollectionService`. |
| **Teleport data** | A table sent with a teleport; visible to the client, so never trusted. |
| **Template** | A model kept in storage and cloned when needed. |
| **Token bucket** | A rate-limiting scheme allowing a burst, then a steady refill rate. |
| **Tween** | A smooth change of properties over time, made with `TweenService`. |
| **UDim2** | The scale-plus-offset type used to size and position interface. |
| **UnreliableRemoteEvent** | A remote whose messages may be dropped or reordered; for frequent cosmetic data. |
| **Yield** | To pause a thread until something happens, letting other code run. |

## Appendix C: References

### Pages checked for this book

These pages were opened while writing this book, in December 2026, to confirm the APIs and limits it uses. Roblox updates its documentation often; check the live page when something differs.

- [Data stores](https://create.roblox.com/docs/cloud-services/data-stores) (Roblox Creator Documentation): `GetDataStore`, `UpdateAsync` rules, metadata, Studio access.
- [Data store error codes and limits](https://create.roblox.com/docs/cloud-services/data-stores/error-codes-and-limits): key and value sizes, request budgets, throughput and storage limits.
- [Remote events and callbacks](https://create.roblox.com/docs/scripting/events/remote): `RemoteEvent`, `RemoteFunction`, `UnreliableRemoteEvent`, argument limitations.
- [UnreliableRemoteEvent reference](https://create.roblox.com/docs/reference/engine/classes/UnreliableRemoteEvent): the 1,000-byte payload limit and send throttling.
- [Script types and locations](https://create.roblox.com/docs/scripting/locations): `RunContext`, containers and the recommended project structure.
- [ModuleScripts](https://create.roblox.com/docs/scripting/scripts/modulescripts).
- [Deferred engine events](https://create.roblox.com/docs/scripting/events/deferred): `SignalBehavior` and its pitfalls.
- [Parallel Luau](https://create.roblox.com/docs/scripting/multithreading): actors, thread safety levels, `SharedTable`, messaging.
- [Input Action System](https://create.roblox.com/docs/input/input-action-system): contexts, actions, bindings and their events.
- [Server authority model](https://create.roblox.com/docs/projects/server-authority): `AuthorityMode`, prediction and its requirements.
- [Developer products](https://create.roblox.com/docs/production/monetization/developer-products): `ProcessReceipt`, creating products.
- [MarketplaceService reference](https://create.roblox.com/docs/reference/engine/classes/MarketplaceService): `BindReceiptHandler`, receipt fields, purchase methods and events.
- [Game passes](https://create.roblox.com/docs/production/monetization/passes): ownership checks, prompts, free trial caveats.
- [Paid random items](https://create.roblox.com/docs/production/monetization/paid-random-items): odds disclosure and `ArePaidRandomItemsRestricted`.
- [Text filtering](https://create.roblox.com/docs/ui/text-filtering): `TextService:FilterStringAsync` and when filtering is required.
- [Luau syntax](https://luau.org/syntax/) (luau.org): every syntax extension over Lua 5.1 used in Chapter 2.
- [General release: Luau's new type solver](https://devforum.roblox.com/t/general-release-luau%E2%80%99s-new-type-solver/4084991) (Roblox Developer Forum, November 2025): defaults, `UseNewLuauTypeSolver`, `LuauTypeCheckMode`.

- [Character pathfinding](https://create.roblox.com/docs/characters/pathfinding): `CreatePath` agent parameters, waypoints, `Blocked`, modifiers and links.
- [Teleport between places](https://create.roblox.com/docs/projects/teleport): `TeleportAsync`, `TeleportOptions`, teleport data, retries and Studio limits.
- [MessagingService reference](https://create.roblox.com/docs/reference/engine/classes/MessagingService): signatures, message size and rate limits.
- [MemoryStoreSortedMap reference](https://create.roblox.com/docs/reference/engine/classes/MemoryStoreSortedMap): `SetAsync` with sort keys, `UpdateAsync`, `GetRangeAsync`, 45-day expiry.
- [BadgeService reference](https://create.roblox.com/docs/reference/engine/classes/BadgeService): `AwardBadgeAsync`, `UserHasBadgeAsync`, requirements and rate limit.
- [ProfileStore API](https://madstudioroblox.github.io/ProfileStore/api) (MAD STUDIO): `ProfileStore.New`, `StartSessionAsync`, `Reconcile`, `EndSession`, `Mock`.
- [Fusion releases](https://github.com/Elttob/Fusion/releases) (GitHub): the 0.3 release and its scoped API.

### Further reading

These were not opened for this book but are the standard places to go next (libraries named in Chapter 20, such as Promise, Trove, Zap, Blink, React Lua, jecs and matter, are found through their repositories and the Roblox Developer Forum):

- The **Roblox Creator Documentation** at create.roblox.com/docs, especially the Engine API reference for every class used in this book.
- The **Roblox Developer Forum** (devforum.roblox.com) for announcements of engine changes.
- The **Luau** website (luau.org) for the type system, type functions and the standard library.
- **Rojo** (rojo.space) for file-based development.
- **Lune** for running Luau scripts and tests outside Roblox.
- **luau-lsp**, **Selene** and **StyLua** for editor support, linting and formatting.
