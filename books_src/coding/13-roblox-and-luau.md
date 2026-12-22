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
- *Game AI* goes deep on pathfinding and decision making. This book uses Roblox's built-in `PathfindingService` only in passing.

### What you will build

The running project is **Shard Rush**, a round-based arena game. Glowing crystal shards appear around an arena. Players run to collect them, spend shards on upgrades (faster boots, a bigger pickup magnet), climb a leaderboard and keep their progress between sessions. A game pass doubles shard pickups and a developer product sells a bundle of shards. It is small enough to finish and has every hard part a real Roblox game has: client-server code, cheating attempts to defend against, saved data that must never be lost or duplicated, purchases that must be granted exactly once, and performance on cheap phones.

Each chapter adds a piece. Chapter 16 publishes it.

### How the code in this book was checked

Roblox code is hard to test outside Roblox, because most of it talks to the engine. The book is honest about which code was run where:

- **Pure modules were run and tested.** The modules that hold the game's rules (`Upgrades`, `RateLimiter`, `DataSchema`, `Signal`, `WeightedPick`, `Validate` and `Receipts`) use no Roblox APIs on purpose. They were run, with the 21 tests in Chapter 15, on the open-source Luau virtual machine (Luau 0.663, embedded through the `mlua` library). All 21 tests pass.
- **Every Luau code block was compiled.** Every code block in the book was passed through the same Luau compiler, which catches syntax errors. Engine code then stops at its first Roblox call, because `game`, `workspace` and `Instance` do not exist outside Roblox.
- **Engine code was not run in Studio.** The scripts that use Roblox services were written against the current documentation on create.roblox.com, checked API by API, but were not run inside Roblox Studio while this book was written. Each such listing is marked "Studio" in its heading comment. Type-checking with Roblox's analyzer was also not run; the type annotations were checked by reading. If a listing misbehaves in your copy of Studio, the documentation link in Appendix C for that API is the place to start.

### Which version of Roblox

Roblox updates Studio and the engine every week, so there are no version numbers to pin. This book was written against the documentation as it stood in December 2026. Some recent changes it relies on:

| Change | When | Where it matters |
| --- | --- | --- |
| Luau's new type solver became the default for non-strict scripts | November 2025 | Chapter 3 |
| `Script.RunContext` lets one script type run on client or server | 2022, now the recommended structure | Chapter 5 |
| `UnreliableRemoteEvent` for frequent, droppable messages | 2023 | Chapter 6 |
| The Input Action System (`InputContext`, `InputAction`, `InputBinding`) | 2025, used by the default player scripts | Chapter 9 |
| `MarketplaceService:BindReceiptHandler`, alongside the older `ProcessReceipt` | Recent; in the reference as of December 2026 | Chapter 13 |
| The server authority model (`Workspace.AuthorityMode`) | 2026 | Chapters 6 and 7 |

### How to read it

Read Chapters 1 to 7 in order: they are the foundation, and Chapter 7 (security) changes how you write everything after it. Chapters 8 to 14 can be read in any order once Shard Rush's skeleton exists. Chapters 15 and 16 are about running a real project.

Each chapter ends with exercises. Appendix A has a full solution to every one. Appendix B is a glossary of Roblox and Luau terms, and Appendix C lists the documentation pages and other sources used.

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

Hold on to one sentence from this chapter: **the server decides, the client asks.** Chapter 6 explains the machinery and Chapter 7 the reasons in depth.

### 1.3 Installing Studio and making a place

Download Roblox Studio from create.roblox.com and sign in with a Roblox account. Studio runs on Windows and macOS. Studio is free, and so is publishing.

From Studio's start page, create a new experience from the **Baseplate** template. You get a *place*: a world with a grey floor, a spawn location, lighting and a camera. One experience can hold several places (a lobby and several arenas, say) that players teleport between; Shard Rush uses one.

A tour of the windows you will use daily (all under the **View** menu if one is closed):

- **Explorer** shows the *data model*, the tree of every object in the place. Workspace, Players, Lighting and the services under them are all here. Chapter 4 covers it properly.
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

`script` is a global that refers to the script object itself, so `script.Parent` is the part. `Heartbeat` fires once per frame after physics, passing the seconds since the last frame. Turning by 90 degrees times `deltaTime` gives a steady quarter turn per second whatever the frame rate. `CFrame` is Roblox's position-plus-rotation type; Chapter 8 explains it.

Scripts inside parts work, but they do not scale: a hundred spinning parts means a hundred scripts. Chapter 5 shows the structure real games use instead.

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

Studio is where you build; the **Creator Hub** at create.roblox.com is where you manage. There you set an experience's name, icon and thumbnails, create game passes and developer products, read analytics, manage collaborators and answer the Maturity & Compliance questionnaire. You will visit it in Chapters 13 and 16.

Your place file is saved to Roblox's cloud when you publish (**File ⟩ Publish to Roblox**) and can also be saved locally as an `.rbxl` file. Teams usually work in Team Create, where several people edit one cloud place at once, or keep scripts in Git as files and sync them into Studio with a tool such as Rojo (Chapter 15).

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

Studio does not let you set a script's `RunContext` before you insert it; insert a Script into ReplicatedStorage, then set **RunContext** to **Client** in its Properties. Chapter 5 explains why one client Script in ReplicatedStorage beats many LocalScripts scattered through Starter folders.

### Exercises

1. Change the `Hello` script so that it also prints a goodbye message when a player leaves. (Hint: Players has a `PlayerRemoving` event.)
2. Make the spinning part bob up and down as it spins, by one stud either side of its starting height, once every two seconds.
3. Start a test with two players. In one client window, select a part in the Explorer and change its colour. Does the other client see the change? Does the server? Explain what you saw using section 1.2.
4. List three things a Roblox game cannot do that a downloadable PC game can, and for each say which part of the platform makes up for it, if any.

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

`table.freeze` is shallow: a frozen table's nested tables are still writable unless you freeze them too, as the `Upgrades` module in Chapter 13 does.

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
- `Instance.new(className)` creates engine objects (Chapter 4).
- `Enum` holds every enumeration: `Enum.Material.Neon`, `Enum.KeyCode.E`.
- `typeof(x)` is Roblox-aware: it returns `"Vector3"` or `"Instance"` where `type` would say `"userdata"`. Use `typeof` on Roblox.
- `task`, the scheduling library (section 2.9).
- `tick()` and `wait()` still exist but are deprecated. Use `os.clock()` or `time()` and `task.wait()`.

### 2.7 Strings, numbers and their traps

Strings are immutable byte arrays. `#s` counts bytes, not characters, so `#"héllo"` is 6; use `utf8.len` to count characters. Build long strings with `table.concat` on an array of pieces rather than `..` in a loop, which copies the string each time.

Numbers are doubles. `0.1 + 0.2 ~= 0.3`, so compare floats with a tolerance. Integers up to 2^53 (about 9 × 10^15) are exact, which is plenty for currencies, but a counter that adds `0.1` repeatedly will drift; store whole units (cents, not dollars).

Division by zero gives `inf` or `nan`, not an error. `nan ~= nan` is true, which makes `x == x` a NaN test. A client can send you `nan` through a remote; Chapter 7 shows why that matters.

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

Two Roblox-specific rules about tables are worth learning now. First, when a table crosses the network through a remote (Chapter 6), it is copied, its metatable is dropped, and mixed array-and-dictionary tables lose data. Second, data stores (Chapter 12) save tables as JSON, so only strings, numbers, booleans and tables of them survive; a `Vector3` or an `Instance` inside a saved table is lost or refused.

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
| `task.desynchronize()`, `task.synchronize()` | Move between parallel and serial execution (Chapter 14) |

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
- **Use `--!native` or `@native` for heavy maths.** A comment `--!native` on a script's first line asks Roblox to compile the whole script to machine code; `@native` does it for one function. It helps number-crunching code (procedural generation, custom physics), not code that mostly calls engine APIs. Measure before and after (Chapter 14).
- **Prefer engine functions.** `workspace:GetPartBoundsInRadius` written in C++ beats a Luau loop over every part.

### Exercises

1. Rewrite this Lua 5.1 code in idiomatic Luau using compound assignment, an if-expression and interpolation: `local msg; if count == 1 then msg = "1 item" else msg = count .. " items" end; total = total + count`.
2. Write a function `wordCount(s: string): {[string]: number}` that uses `string.split` and generalized iteration to count how often each space-separated word appears.
3. `table.freeze` is shallow. Write `deepFreeze(t)` that freezes a table and every table nested inside it, and show that writing to a nested field then fails.
4. Explain why `local half = shardTotal / 2` might produce a value you cannot store as "whole shards", and give two ways to fix it.
5. A teammate writes `while true do checkRound() end` in a server script. What happens, and how should it be written?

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

`T...` is a generic *type pack*: any number of values of any types. The `Signal` module (Chapter 5) uses it so that a `Signal<Player, number>` passes exactly a player and a number to its handlers.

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

Studio's checker covers scripts inside a place. Projects kept as files (Chapter 15) use `luau-lsp`, an editor extension that brings the same checking, with Roblox's API definitions, to Visual Studio Code. The standalone `luau-analyze` program from the Luau release checks plain `.luau` files from the command line and suits continuous integration for pure modules.

### Exercises

1. Add types to this function and make it pass strict mode: `local function average(list) local total = 0 for _, n in list do total += n end return total / #list end`. What should it return for an empty list, and how will you express that in its type?
2. Define a tagged union `RoundState` with three states: `{ phase: "waiting", playersNeeded: number }`, `{ phase: "playing", endsAt: number }` and `{ phase: "ended", winner: string? }`. Write `describe(state: RoundState): string` that handles each.
3. Write a generic function `map<A, B>(list: {A}, f: (A) -> B): {B}` and use it to turn `{1, 2, 3}` into `{"1", "2", "3"}`.
4. Explain the difference between `x :: Part` and `if x:IsA("Part") then`. Give one situation where each is the right choice.
5. A teammate declares `local data: any = DataStore:GetAsync(key)`. Explain what checking they have lost, and rewrite the declaration with a better type.

## Chapter 4: The data model, instances and services

Everything in a Roblox game is an *instance*: an object of some engine class, living in one big tree called the data model. Parts, scripts, players, sounds, lights and user interface are all instances. Learning to find, create, change and listen to instances is most of day-to-day Roblox programming.

### 4.1 The tree

The root is `game`, an instance of class `DataModel`. Its children are *services*: singleton instances that each own a part of the engine. Below them are the instances you make. The Explorer window shows this tree.

Every instance has a few properties in common:

- `Name`: a string you choose. Names need not be unique; `Part` is a common name.
- `ClassName`: the engine class, such as `"Part"`. Read-only.
- `Parent`: the instance above it in the tree, or `nil` if it is not in the tree. Setting `Parent` moves the instance.

An instance outside the tree (with `Parent = nil`) exists in memory but does nothing visible: a part is not drawn or simulated, a script does not run. Putting an instance under `workspace` makes it part of the 3D world.

### 4.2 The services you will use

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
| `TweenService` | Smooth animation of properties (Chapter 11). |
| `UserInputService` | Raw keyboard, mouse, touch and gamepad input (Chapter 9). |
| `CollectionService` | Tags on instances (section 4.7). |
| `DataStoreService`, `MemoryStoreService` | Saved and shared data (Chapter 12). |
| `MarketplaceService` | Purchases (Chapter 13). |
| `TextService`, `TextChatService` | Text filtering and chat. |

Get each with `game:GetService("Name")` once, at the top of a script, and keep it in a local named after the service.

### 4.3 Finding instances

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

### 4.4 Creating, cloning and destroying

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

### 4.5 Properties and events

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
| `part.Touched` / `TouchEnded` | A physics contact starts or ends (Chapter 8). |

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

### 4.6 Attributes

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

### 4.7 Tags and CollectionService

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

### 4.8 Replication rules for the tree

What a client sees of the tree follows simple rules:

- Changes the **server** makes to `Workspace`, `ReplicatedStorage`, `ReplicatedFirst`, `Lighting`, `Players` and the player-specific folders replicate to clients.
- `ServerStorage` and `ServerScriptService` never replicate.
- Changes a **client** makes stay on that client. A client that deletes a wall deletes it only for itself. (Physics of parts the client owns, such as its own character, is the exception; Chapter 8.)
- With **StreamingEnabled** on (the default for new places), clients receive only the parts of `Workspace` near them, and parts stream in and out as the player moves. Client code must never assume a distant part exists (Chapter 14).

These rules are why templates players must not see belong in `ServerStorage`, and why the server must create anything all players should see.

### 4.9 Shard Rush: spawning shards

Build three shard templates in Studio and put them in `ServerStorage/ShardTemplates`: `Common`, `Rare` and `Epic`. Each is a `Model` with a neon part as its `PrimaryPart`. Give each model a `Value` attribute (1, 5 and 25) and the tag `Shard`.

The spawner picks a template by weight, using the tested `WeightedPick` module from Chapter 15's suite (put it in `ReplicatedStorage/Shared`), and places the copy at a random point on the arena floor:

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

The floor's rotation is ignored here (the arena floor is flat and unrotated); Chapter 8 shows how to use `CFrame` to handle rotated surfaces. Chapter 5 adds the server entry script that calls `ShardSpawner.start()`.

### Exercises

1. Write a function `countParts(root: Instance): number` that counts every `BasePart` under `root` at any depth.
2. A script does `workspace.Arena.Floor.Color = Color3.new(1, 0, 0)` on the client and the line errors with "Arena is not a valid member of Workspace". Give two possible reasons and the fix for each.
3. Make every part tagged `Spinner` rotate slowly, using one server script, `CollectionService` and `RunService.Heartbeat`. Make sure a spinner that is destroyed stops being updated.
4. Why should shard templates live in `ServerStorage` rather than `ReplicatedStorage` in Shard Rush? When would `ReplicatedStorage` be the better choice?
5. Replace the infinite `while true` loop in `ShardSpawner.start` with a design that spawns a new shard only when one is collected (destroyed). Which events would you use?

## Chapter 5: Scripts, LocalScripts and ModuleScripts

Roblox has three kinds of script object, and where you put each one decides whether it runs, and on which machine. This chapter explains the rules, then sets up the structure Shard Rush uses for the rest of the book: one entry script on each side, and everything else in modules.

### 5.1 Three script types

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

### 5.2 Where to put what

Roblox's guidance, which this book follows:

- **One server `Script`** in `ServerScriptService`. It requires the server modules and starts them.
- **One client `Script`** with `RunContext = Client` in `ReplicatedStorage`. It requires the client modules and starts them.
- **Everything else in `ModuleScript`s**: shared ones in `ReplicatedStorage/Shared`, server-only ones in `ServerScriptService` or `ServerStorage`, client ones in `ReplicatedStorage/Controllers`.
- **No scripts inside world objects.** Tag instances and handle them from a module with `CollectionService` (Chapter 4).

Why not LocalScripts in `StarterPlayerScripts`? They work, and many tutorials use them. But they are cloned into each player at runtime, so the script you debug is a copy that did not exist when the game started, and character scripts are re-created at every respawn. A client `Script` in `ReplicatedStorage` exists once, at a fixed path. `StarterCharacterScripts` remains useful for code that truly belongs to one life of one character.

One trap: a `Script` with `RunContext = Client` placed inside a Starter folder runs twice, once as itself and once as the copy in the player. Keep client Scripts out of Starter folders.

### 5.3 ModuleScripts and require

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

### 5.4 The service and controller pattern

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

### 5.5 Events inside one side: a Signal module

Remotes carry messages between server and clients (Chapter 6). Inside one side, modules often need to tell each other things: the data service says "profile loaded", the shop listens. Roblox's `BindableEvent` instance can do this, but a plain Luau signal is lighter, typed and testable. Here is the tested `Signal` module from the suite in Chapter 15:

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

### 5.6 Shard Rush: the first services

Put `Signal`, `WeightedPick` and `Upgrades` in `ReplicatedStorage/Shared`. Move the `ShardSpawner` module from Chapter 4 into `ServerScriptService/Services` and add a second service that handles collection. For now, collection is detected on the server with `Touched`; Chapter 6 replaces this with a better design and explains why.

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

### Exercises

1. A teammate puts a `LocalScript` in `ReplicatedStorage/Controllers` and it never runs. Explain why, and give two ways to fix it.
2. Write a `ModuleScript` called `Clock` with a function `Clock.now()` that returns `workspace:GetServerTimeNow()`. Explain why a module is a better home for this than copying the call everywhere.
3. Module A requires module B at its top, and module B requires module A at its top. What happens when a script requires A? Restructure the code using `init` so that both can use each other.
4. Change `Signal.fire` so that each handler runs in its own thread with `task.spawn`, so one handler's error cannot stop the others. What new behaviour does this introduce that callers must know about?
5. The server entry script starts each module in its own thread. Give one advantage and one disadvantage of that compared to calling each `start` in sequence.

## Chapter 6: Client, server and replication

A Roblox game is a distributed program: one server and many clients, connected over the internet, each running its own scripts. Replication keeps the world in step automatically; *remotes* carry your own messages between the two sides. This chapter covers both, then reworks Shard Rush so the server decides every pickup.

### 6.1 What replicates on its own

Section 4.8 gave the rules for the tree. The practical consequences:

- **The server builds the shared world.** Anything all players should see (shards, doors, scores) must be created or changed by the server.
- **Clients own their presentation.** User interface, camera, sounds, particle effects and local-only decorations are client work. They do not need to replicate, and making them on the client keeps the server and network free.
- **A player's character is simulated by its client.** For responsive movement, the client has *network ownership* of its own character's parts and sends their positions to the server. This is why speed and fly cheats exist, and why Chapter 7 validates positions.
- **Unanchored parts near a player may be owned by that player's client** too, by default. Chapter 8 covers network ownership.
- **Attributes and properties of `Player` objects replicate to every client.** Use player attributes for state everyone may see, such as a shard count shown above heads.

Replication is not instant. A change on the server reaches a client after the network round trip, typically 50 to 200 milliseconds, more on mobile networks. Code that assumes both sides see the same thing at the same moment will have bugs.

### 6.2 Remotes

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

### 6.3 What can be sent

Arguments are serialised and copied:

- Numbers, strings, booleans, `nil`, Roblox data types (`Vector3`, `CFrame`, `Color3`...), `Enum` items, buffers and tables of these can be sent.
- Instances are sent as references. The receiver gets the same instance if it can see it, and `nil` if it cannot (a server-only object sent to a client, or a part a client created sent to the server).
- Functions arrive as `nil`. Metatables are stripped, so an object built with a metatable arrives as a plain table without its methods.
- Tables are copied, so the receiver's table is a different object.
- Do not mix array and dictionary keys in one table, and avoid `nil` holes in arrays: parts of such tables can be lost. Non-string dictionary keys are converted to strings.

Send the smallest description that does the job. Send an upgrade's id (`"Speed"`), not its whole definition; the receiver can look up the rest.

### 6.4 A Remotes module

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

### 6.5 Designing who decides

For every feature, ask: *if a cheater controlled this client completely, what could they do with this remote?* Then design so that the answer is "nothing harmful". Three patterns cover most features:

1. **Server-only.** The server detects the event itself and the client never asks. Shard pickup can work like this: the server knows where characters and shards are.
2. **Client requests, server decides.** The client sends an *intent* ("buy Speed"), never a *result* ("I now have Speed level 3"). The server checks the request against its own state and either applies it or refuses.
3. **Client reports, server sanity-checks.** For things only the client can know, such as where it aimed, the server accepts the report only within limits (Chapter 7).

A remote named `GiveShards(amount)` is the classic mistake. Any client can fire it with any amount. The server must never trust a client about anything valuable.

### 6.6 Shard Rush: pickups decided by the server

The `Touched` version from Chapter 5 works but has two problems. `Touched` is computed by whoever owns the physics, and a player's character is owned by their client, so a cheater can generate touches. And the magnet upgrade needs pickups at a distance, which touching cannot express.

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
	-- MagnetLevel is an attribute the server itself sets from the saved profile (Chapter 12),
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
- The server still trusts the character's position, which the client controls. Chapter 7 adds a check that the character has not teleported or moved impossibly fast.
- `ShardService.collected` is a server-side `Signal`. Other services (player data, the leaderboard) connect to it without `ShardService` knowing they exist.

### 6.7 The client side: feedback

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
			print(`+{amount}`) -- Chapter 10 replaces this with a floating label
		end
	end)
end

return EffectsController
```

Parenting an `Attachment` to `workspace.Terrain` is a common way to place a free-standing effect in the world without creating a part.

### 6.8 Shared time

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
	-- update a label with math.ceil(remaining) here (Chapter 10)
end)
```

Send *end times*, not "seconds remaining": a remaining count is stale by the time it arrives, while an end time is correct whenever it arrives.

A player who joins mid-round missed the `FireAllClients`. Either fire `RoundState` to each player in `PlayerAdded`, or store the state as attributes on a replicated object (say `ReplicatedStorage:SetAttribute("RoundEndsAt", endsAt)`), which late joiners receive automatically. Attributes are often the simpler choice for state; remotes suit events.

### 6.9 The server authority model

Roblox's newer *server authority* mode, switched on with `Workspace.AuthorityMode = Server`, changes the bargain in section 6.1. The server simulates everything, including characters, and clients only send inputs; each client predicts a few frames ahead so movement still feels instant, and corrects itself when the server disagrees. It is aimed at competitive games where movement cheats matter. It requires `StreamingEnabled`, deferred signals, the Input Action System and a fixed simulation rate, and simulation code must be written in functions bound with `RunService:BindToSimulation()`. This book uses the classic model, which most games still use, and Chapter 7's checks are written for it. If you build a shooter or a racing game, read the server authority documentation before you start.

### Exercises

1. A game has a remote `SetWalkSpeed(speed)` that clients fire when they buy speed boots. Explain how a cheater abuses it and redesign the feature using pattern 2 from section 6.5.
2. Write a `RemoteFunction` handler `GetLeaderboard` that returns the top five players' names and shard counts as an array of `{ name: string, shards: number }`. Why is it safe to answer this request from any client?
3. Make `RoundState` survive late joins using the attribute approach from section 6.8. Show both the server and client code.
4. Use `LookDirection` (an `UnreliableRemoteEvent`) so each client sends its camera's look vector ten times a second, and the server passes it on to other clients to turn each character's head. Include a sequence number and ignore stale messages.
5. In `ShardService`, what would go wrong if the order of `shard:Destroy()` and `Remotes.ShardCollected:FireAllClients(...)` were swapped and a yielding call sat between them?

## Chapter 7: Security and never trusting the client

Some players will cheat. On Roblox they do it with *exploits*: programs that inject code into the Roblox client and run it with the client's full powers. You cannot stop exploits from running. You can make them pointless, by writing a server that only accepts requests a legitimate player could make. This chapter shows how, and adds the defences to Shard Rush.

### 7.1 What an exploiter can and cannot do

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

### 7.2 The four questions for every remote

For every `OnServerEvent` and `OnServerInvoke` handler, answer four questions in code, in this order:

1. **Type.** Is every argument the type I expect? A number that is a real, finite number; a string of sane length; an enum value from my list?
2. **Range.** Is it within allowed bounds? A slot index between 1 and 8, not 9 or -1 or 1.5.
3. **Possibility.** Could this player legitimately do this now? Do they own the item, stand near the shop, have enough shards, is the round running, is the target alive and in range?
4. **Rate.** Are they asking more often than a human could?

If any answer is no, ignore the request (or return a refusal). Do not kick on a single failure: lag and bugs make honest players fail checks too. Log it, and act only on repeated, clear evidence.

### 7.3 Validating types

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

### 7.4 Rate limiting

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

### 7.5 Shard Rush: a safe shop

The shop has one remote, `BuyUpgrade`, a `RemoteFunction` that takes an upgrade id and returns the result. Every decision uses server state; the client sends only the id. `PlayerDataService` is built in Chapter 12; here it is enough to know that `get(player)` returns the player's loaded profile or `nil`, and `markDirty(player)` records that it changed.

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

### 7.6 Movement sanity checks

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

### 7.7 Hits, damage and reported aims

Combat is the hardest case, because aim is something only the client knows. The standard approach:

1. The client fires a weapon, shows the effect at once, and sends the server what it aimed at: the origin and direction, or the target it believes it hit.
2. The server checks that the weapon is equipped and off cooldown, that the origin is near the character's head, that the target is alive and within the weapon's range, and that nothing solid lies between them (its own raycast, Chapter 8).
3. Only then does the server apply damage.

The client's effect may occasionally show a hit the server refuses. That small mismatch is the price of not letting clients decide damage.

### 7.8 Secrets and other leaks

- **Never put secrets in replicated places.** API keys, webhook URLs, admin user lists and moderation thresholds belong on the server. For keys used with `HttpService`, use the experience's secrets store (`HttpService:GetSecret`), configured in the Creator Hub, rather than a string in a script.
- **Never trust client-side checks.** A client script that hides the admin panel from non-admins does not protect the panel's remotes. Check permissions in the server handler.
- **Watch for backdoors.** Free models can contain scripts that `require` a module by asset ID, giving someone else control of your servers. Keep `LoadStringEnabled` off, search your place for `require(` with a number, and audit plugins.
- **Filter user text.** Any text one player writes that others will see (pet names, signs, custom messages) must go through `TextService:FilterStringAsync` on the server before display. Roblox's chat filters its own messages; your text features are your job. Chapter 16 shows the code.

### 7.9 Shard Rush: wiring the defences

Add `MovementGuard` and `ShopService` to `ServerScriptService/Services`, and put `Validate` and `RateLimiter` in `ReplicatedStorage/Shared` (they are harmless for clients to read, and the client can use `Validate` for friendly input checks). The pickup loop from Chapter 6 already uses server positions; with the movement guard correcting teleports, a cheater who teleports onto a shard is snapped back before the next pickup check most of the time. Tighten this further by having `ShardService` skip players whose `MovementGuard` track has recent strikes. That is Exercise 3.

### Exercises

1. Write a server handler for a remote `EquipSkin(skinName)` where players may equip only skins they own (`profile.ownedSkins` is a set of names). Apply all four questions from section 7.2.
2. A handler checks `if typeof(position) ~= "Vector3" then return end` and then uses `position` as a spawn point for a player's pet. What is still missing?
3. Add a function `MovementGuard.isSuspicious(player): boolean` that returns true if the player has two or more strikes, and use it in `ShardService` to skip collection for suspicious players.
4. Find the bug: a `TradeService` checks that both players own the traded items, then calls `DataStore:UpdateAsync` to save, then removes the items from one inventory and adds them to the other. Explain the exploit and fix it.
5. List what an exploiter could do with a `RemoteFunction` the server uses to ask clients "what is your graphics quality?" with `InvokeClient`, and redesign it.

## Chapter 8: Parts, physics, constraints and raycasting

Roblox's world is made of parts simulated by a built-in physics engine. This chapter covers the maths of positions and rotations (`Vector3` and `CFrame`), how the engine groups parts into assemblies and who simulates them, constraints that join and drive parts, collision groups, and the spatial queries (raycasts and overlap tests) that game logic uses constantly.

### 8.1 Parts

`BasePart` is the parent class of everything physical: `Part` (blocks, balls, cylinders, wedges), `MeshPart` (imported 3D models), `UnionOperation` (solid-modelled shapes), `TrussPart` and others. Their most-used properties:

| Property | Meaning |
| --- | --- |
| `Size` | Dimensions in studs (`Vector3`). One stud is about 28 cm, by Roblox's convention for avatars. |
| `Position`, `Orientation` | Where the centre is, and its rotation in degrees. Convenient to read; set `CFrame` instead when you set both. |
| `CFrame` | Position and rotation together (section 8.2). |
| `Anchored` | If true, physics never moves the part. Floors, walls and most decoration are anchored. |
| `CanCollide` | Whether other parts bump into it. |
| `CanTouch` | Whether `Touched` events fire for it. |
| `CanQuery` | Whether raycasts and spatial queries see it. |
| `Massless`, `CustomPhysicalProperties` | Mass and material physics (density, friction, elasticity). |
| `Transparency`, `Color`, `Material`, `Reflectance` | Appearance. |
| `AssemblyLinearVelocity`, `AssemblyAngularVelocity` | Velocity of the part's whole assembly. |

Turning off `CanCollide`, `CanTouch` and `CanQuery` on parts that need none of them (decoration, invisible markers) saves the engine work.

### 8.2 Vector3 and CFrame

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

### 8.3 Assemblies, welds and the simulation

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

An assembly with any anchored part does not move. Characters are assemblies of body parts joined by `Motor6D` joints, which animations drive (Chapter 11).

The engine simulates at a fixed internal rate and interpolates for rendering. Script code that moves parts by setting `CFrame` every frame works for anchored parts but fights the physics engine for unanchored ones. To move an unanchored body, apply forces and velocities through constraints (section 8.5) or set its velocity, and let physics do the rest.

### 8.4 Network ownership

To keep physics responsive, Roblox splits the simulation between server and clients. Each unanchored assembly has a *network owner* that simulates it and sends its state to everyone else:

- A player's character is owned by that player's client.
- Other unanchored assemblies are, by default, owned automatically: usually by the client of the nearest player, so things that player pushes react without delay, otherwise by the server.

The owner can move the assembly however it likes, which is a cheating route (Chapter 7). For anything gameplay-critical, such as a ball in a sports game, a vehicle in a race or a door that blocks a path, decide the owner yourself on the server:

```lua
-- Studio · server keeps ownership of a critical part
local ball = workspace:WaitForChild("Ball") :: BasePart
ball:SetNetworkOwner(nil)        -- nil means the server
-- ball:SetNetworkOwnershipAuto() would hand control back to the engine
```

A player-driven vehicle is usually given to its driver with `seat:SetNetworkOwner(player)` (on its root part) while they drive, then back to the server. The trade-off is always latency versus authority.

### 8.5 Constraints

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

### 8.6 Collision groups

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

### 8.7 Raycasting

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

### 8.8 Overlap queries and Touched

To ask "what is in this region right now", use overlap queries with `OverlapParams`:

- `workspace:GetPartBoundsInRadius(position, radius, params)`: parts whose bounding boxes touch a sphere. Fast and approximate; Shard Rush's pickups use it.
- `workspace:GetPartBoundsInBox(cframe, size, params)`: the same for a box.
- `workspace:GetPartsInPart(part, params)`: parts that truly overlap a part's geometry. Exact and slower.

`Touched` is event-based: it fires when physics detects contact. It is convenient for simple things, but it fires many times per contact, only for physically simulated contact (two anchored parts never touch), and is computed by whichever machine owns the moving part, so a client can produce touches for its own character. Prefer overlap queries on the server for anything worth cheating at.

### 8.9 Shard Rush: placing and animating shards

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

The client's changes stay local, so the server's copy keeps its original position and the server's pickup checks use it. Because the bob is only half a stud, the difference does not matter. `GetInstanceRemovedSignal` fires when a tagged instance leaves the data model, including when the server destroys a collected shard and that removal replicates, and when streaming removes a distant shard (Chapter 14).

### Exercises

1. Write `placeInFrontOf(model: Model, character: Model, distance: number)` that pivots `model` to stand `distance` studs in front of the character's `HumanoidRootPart`, facing the same way.
2. Write a line-of-sight check `canSee(from: Vector3, to: Vector3, ignore: {Instance}): boolean` with one raycast. What should happen if the ray hits the target itself?
3. Build a launch pad: a part tagged `LaunchPad` with a `Power` attribute. When the local player's character touches it, a client controller sets the character's `HumanoidRootPart.AssemblyLinearVelocity` upward by `Power`. Explain why this runs on the client, and what the server's movement guard from Chapter 7 must allow for.
4. Make players unable to collide with each other using collision groups. Characters respawn with new parts, so hook `CharacterAdded` and handle parts added later.
5. Explain why `GetPartBoundsInRadius` can report a part that is not truly within the radius, and when that would matter.

## Chapter 9: Players, characters and input

Players are the heart of every Roblox game, and each one arrives with an avatar, a device and a preferred way to play. This chapter covers the `Player` object and its life cycle, characters and humanoids, and input across keyboard, touch and gamepad, including Roblox's newer Input Action System and the ready-made `ProximityPrompt`.

### 9.1 The Player object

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

### 9.2 Characters and humanoids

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

A `WalkSpeed` set on the server replicates to the client that simulates the character, so the server stays in charge of what speed the player has earned (and Chapter 7's movement guard reads the same value).

### 9.3 Leaderstats and teams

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

### 9.4 Reading input: UserInputService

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

### 9.5 The Input Action System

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

### 9.6 ProximityPrompt: interaction for free

For "walk up to it and press a key", use a `ProximityPrompt`. Put one inside a part or attachment, set its `ActionText` ("Open shop"), `KeyboardKeyCode`, `GamepadKeyCode`, `HoldDuration` and `MaxActivationDistance`, and Roblox draws the prompt, handles every device including touch, and fires `Triggered(player)` on the server and the client:

```lua
--!strict
-- Studio · a prompt that opens the shop on the client
local Players = game:GetService("Players")

local prompt = workspace:WaitForChild("Arena"):WaitForChild("ShopStand"):WaitForChild("ShopPrompt") :: ProximityPrompt

prompt.Triggered:Connect(function(player: Player)
	if player == Players.LocalPlayer then
		print("open the shop window") -- Chapter 10
	end
end)
```

On the server, `Triggered` is a good place for actions with consequences (opening a door for everyone), because the server checks the player's distance from the prompt before firing it. Still validate anything valuable, as Chapter 7 says.

### 9.7 The camera

Each client has its own camera: `workspace.CurrentCamera`. By default Roblox's player scripts control it, following the character. To take over, set `camera.CameraType = Enum.CameraType.Scriptable` and set `camera.CFrame` yourself, typically in a `RunService:BindToRenderStep` callback or `PreRender`. Set `CameraType` back to `Custom` to return control. Cut-scenes, top-down views and shop close-ups are all done this way. `camera:ViewportPointToRay(x, y)` turns a screen point into a world ray, which is how mouse picking works.

### 9.8 Shard Rush: speed from upgrades, and a dash

Apply the Speed upgrade on the server at every spawn. `PlayerDataService` (Chapter 12) owns profiles; this hook lives there or in a small `CharacterService`:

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

### Exercises

1. Write a server script that gives each player a `ForceField` for five seconds every time they spawn.
2. Change `ShopService` (Chapter 7) so that a successful Speed purchase immediately updates the player's walk speed through `CharacterService.applyStats`.
3. Using `UserInputService.LastInputTypeChanged`, write a client function that returns `"keyboard"`, `"gamepad"` or `"touch"` for the player's current device, so the interface can show the right hint.
4. Write the server half of the dash: a `RequestDash` handler that allows one dash per 2 seconds per player and calls `MovementGuard.allowBurst(player, 0.6)`, then add `allowBurst` to the guard so that for that many seconds it permits horizontal speeds up to the dash speed.
5. Build a `ProximityPrompt` on a "drink" fountain that heals a player to full health, on the server, at most once every 30 seconds per player.

## Chapter 10: User interface

Roblox interface is built from `GuiObject` instances (frames, labels, buttons, images) arranged in screen space or attached to the world. It must work on a 6-inch phone held sideways and a 4K monitor, with touch, mouse and gamepad. This chapter covers the building blocks, layout that scales, and how interface code stays in sync with server state, then builds Shard Rush's HUD and shop.

### 10.1 Where interface lives

| Container | Shows | Typical use |
| --- | --- | --- |
| `ScreenGui` in `PlayerGui` | Flat on the screen | HUD, menus, shop |
| `SurfaceGui` on a part's face | On a surface in the world | Signs, screens, scoreboards |
| `BillboardGui` attached to a part | Always facing the camera, above an object | Name tags, health bars, "+5" pop-ups |

At each spawn, Roblox copies everything in `StarterGui` into the player's `PlayerGui`, unless a `ScreenGui`'s `ResetOnSpawn` is false. For a HUD that should persist across deaths, set `ResetOnSpawn = false`; otherwise your code loses its references every respawn. Many teams build all interface from code in client controllers instead, or clone templates from `ReplicatedStorage`, which keeps the interface's life cycle in their own hands.

Interface is client-side. The server can create a `ScreenGui` inside a player's `PlayerGui`, but changing interface from the server costs replication and lags. Let the server send state; let the client draw it.

### 10.2 The building blocks

| Class | Purpose |
| --- | --- |
| `Frame` | A rectangle; a container for other elements. |
| `TextLabel`, `TextButton`, `TextBox` | Text to read, click or type into. |
| `ImageLabel`, `ImageButton` | Images. |
| `ScrollingFrame` | A container that scrolls. |
| `CanvasGroup` | Groups children so their transparency fades as one. |
| `ViewportFrame` | Renders 3D objects inside the interface: item previews. |

Modifiers change how their parent looks or lays out: `UICorner` (rounded corners), `UIStroke` (outline), `UIGradient`, `UIPadding`, `UIAspectRatioConstraint`, `UISizeConstraint`, `UITextSizeConstraint`, and layouts: `UIListLayout`, `UIGridLayout`, `UITableLayout` and `UIFlexItem` for flexible sizing inside a list layout.

### 10.3 Sizing and positioning with UDim2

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

### 10.4 Buttons and focus

`GuiButton.Activated` fires for a click, a tap or a gamepad press on a selected button, so use it rather than `MouseButton1Click`. Gamepad players move between buttons with the D-pad; set `Selectable = true` (the default for buttons) and use `GuiService.SelectedObject` to choose where focus starts when a menu opens. `NextSelectionUp/Down/Left/Right` override the automatic navigation when it picks badly.

### 10.5 Keeping interface in sync with state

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

### 10.6 Shard Rush: the HUD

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

The round service (Chapter 16) sets `RoundEndsAt` as an attribute on `Workspace`, which late joiners receive automatically (the approach from section 6.8). A `UIScale` modifier makes the pop easy: it scales an element and all its children without changing their `Size`.

Emoji in a `TextLabel` render with Roblox's emoji font on every platform. Keep them to decoration; screen readers and some fonts handle them unevenly.

### 10.7 Shard Rush: the shop window

The shop opens from the `ProximityPrompt` on the shop stand (Chapter 9). Each upgrade gets a row with its name, level, next cost and a Buy button. The window reads costs from the shared `Upgrades` module, so the prices shown are the prices the server charges: one source of truth for both sides.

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

### 10.8 World interface: floating "+5"

When the local player collects a shard, a `BillboardGui` above the spot shows the amount, rises and fades. It replaces the `print` in Chapter 6's `EffectsController`:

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

### 10.9 Accessibility

A few habits make your game usable by more players:

- Never carry meaning by colour alone; pair green and red with text or icons.
- Keep text at least about 14 points on phones and offer a larger-text option if your game is text-heavy.
- Make every action reachable by gamepad and by touch, not only by key.
- Avoid flashing effects; offer a setting to reduce motion and camera shake.
- Localise your text: Roblox's automatic translation can translate interface strings it can see, and `LocalizationService` lets you supply your own translations.

### Exercises

1. Add a third label to the HUD showing the player's current walk speed, updated whenever `SpeedLevel` changes.
2. Change `ShopController` so the window also closes when the player walks more than 15 studs from the shop stand.
3. Build a small "toast" system: `Toast.show(text)` slides a message in at the bottom of the screen, holds it for two seconds and slides it out, queuing messages that arrive while one is showing. Use it for the shop's replies.
4. Make the shop window fully usable by gamepad: when it opens, select the first Buy button with `GuiService.SelectedObject`, and close it with the B button.
5. Explain why the shop greys out buttons using the shared `Upgrades.check`, and what would go wrong if the client kept its own copy of the costs.

## Chapter 11: Animation, tweening and audio

Motion and sound are what make a game feel alive. Roblox gives you three tools: `TweenService` for smoothly changing any property, the `Animator` for playing character animations made in the Animation Editor, and sound objects for music and effects. This chapter covers each, and where each should run.

### 11.1 Tweens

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

### 11.2 Character animation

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

### 11.3 Sound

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

### 11.4 Sound groups and settings

Put sounds into `SoundGroup`s (in `SoundService`) such as `Music` and `Effects`, and expose each group's `Volume` as a setting. Players expect to be able to turn music off; many play with their own music.

### 11.5 Shard Rush: sounds and music

Clients play a pickup chime and a rarer sparkle for epic shards, and loop background music that respects the player's saved setting. The setting lives in the profile (`settings.music`, Chapter 12) and replicates to the client as a player attribute, `MusicOn`:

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

### 11.6 Shard Rush: celebrating the winner

At the end of a round (Chapter 16), the server tells every client who won. Each client plays a celebration on its own character if it is the winner, and the animation replicates to everyone:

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

### Exercises

1. Write a client function `pulse(part: BasePart)` that tweens a part's `Size` up by 20% and back again, forever, with `Sine` easing. Why should this run on the client?
2. Make the shop window from Chapter 10 slide in from the bottom of the screen when it opens and slide out when it closes, using one tween each way.
3. Add an animation marker named `"Stomp"` to a celebration animation and, when it is reached, play a thud sound at the character's feet that everyone nearby hears. Which machine plays the sound?
4. Add a volume slider (a draggable bar) for the `Effects` sound group. Save the value in the profile, using a remote the server validates as a number between 0 and 1.
5. A teammate plays footstep sounds from a server script inside each character. List the problems this causes and describe a better design.

## Chapter 12: Saving data with DataStores

Players forgive a lot, but never lost progress. This chapter covers Roblox's persistent storage, the data store service, and the techniques that keep saved data correct when servers crash, players hop between servers, and requests fail: retries, `UpdateAsync`, session locking, schema versions and budgets. Then it builds Shard Rush's `PlayerDataService`.

### 12.1 Data stores in brief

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

### 12.2 SetAsync versus UpdateAsync

`SetAsync` writes blindly. If two servers write the same key, the last one wins, and the other's change is lost. `UpdateAsync` reads the latest value, passes it to your function and writes what your function returns; if the key changed in the meantime, Roblox runs your function again with the newer value. That makes `UpdateAsync` the right call for player data: it lets you inspect what is stored before you overwrite it.

The callback rules:

- It receives `(currentValue, keyInfo)` and returns `(newValue, userIds?, metadata?)`.
- Returning `nil` cancels the write. This is how you refuse to overwrite data you should not.
- It must not yield (no `task.wait`, no other `Async` calls).
- It may run more than once, so it must not have side effects other than computing the new value and recording results in local variables.
- Pass `userIds` (and metadata, if you use it) on every write, or the stored ones are cleared.

The `userIds` list associates a key with players, which matters for privacy law: when Roblox forwards a player's request to erase their data, you can find their keys. Section 12.8 covers it.

### 12.3 The life of a player profile

The standard pattern holds each player's data in memory while they play:

1. **Load** the profile when the player joins. Until it has loaded, refuse anything that changes it (the shop's "Your data is still loading" reply in Chapter 7).
2. **Change** the in-memory table during play. No data store calls when a shard is collected; that would burn the budget in seconds.
3. **Autosave** every minute or two, so a crash loses little.
4. **Save** when the player leaves (`PlayerRemoving`).
5. **Save everyone** when the server shuts down. `game:BindToClose(callback)` runs before shutdown and gives you up to 30 seconds.

If loading fails, do not let the player play on default data. When they leave, your code would save the defaults over their real progress. Retry a few times, then kick them with a message asking them to rejoin. Losing one session is better than losing their save.

### 12.4 Session locking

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

### 12.5 Versioned schemas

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

### 12.6 Shard Rush: PlayerDataService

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

-- Save right away, keeping the lock. Used after purchases (Chapter 13).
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

Connect it to the rest of the game: `ShardService.collected` calls `PlayerDataService.addShards(player, amount)` (Chapter 13 adds the game pass multiplier), `ShopService` already calls `get` and `markDirty`, and `CharacterService` reads upgrade levels.

### 12.7 Leaderboards with ordered data stores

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

### 12.8 Other storage tools

- **Versioning and recovery.** Standard data stores keep previous versions of each key for a period. `store:ListVersionsAsync(key)` and `store:GetVersionAsync(key, version)` let you restore a player's profile after a bug or a cheat. Write yourself a small admin tool to do this before you need it.
- **Right to erasure.** Roblox forwards data-deletion requests under laws such as the GDPR. When you receive one for a user id, remove their keys (`RemoveAsync`) from every store. Passing `userIds` on writes makes their keys findable.
- **Cache.** `GetAsync` results are cached on the server for a few seconds. Use `UpdateAsync` when you need the latest value; it is never served from cache.
- **MemoryStoreService** holds short-lived data shared by all servers: sorted maps (live cross-server leaderboards), queues (matchmaking) and hash maps. Entries expire after at most 45 days, it is much faster than data stores, and it is the right tool for "what is happening across my game right now". It is not for permanent progress.
- **Limits and errors.** The data store error code page on create.roblox.com lists every code; codes in the 300s mean you exceeded the request queue. If you see them, you are saving too often.

### Exercises

1. Add a `TotalCollected` attribute to `PlayerDataService.publish` so `LeaderboardService` can read it, and explain why reading it from the attribute in `PlayerRemoving` is safe.
2. `profile.receipts` grows forever as a player buys developer products. Change the schema (version 4) so receipts store `{ [purchaseId]: timestamp }`, and prune entries older than 30 days when the profile loads. Write the migration and a test for it.
3. Write an admin command handler (server only, for your own `UserId`) that restores a player's profile to the version saved before a given time, using `ListVersionsAsync` and `GetVersionAsync`. Why must the player be offline when you do this?
4. In `onPlayerRemoving`, what would happen if the code did not wait for `session.saving`? Construct the sequence of events that loses data.
5. Explain why the shop must not call a data store when a player buys an upgrade, and what the player loses if the server crashes one minute after the purchase. How would you shorten that window without blowing the budget?

## Chapter 13: Monetization basics

Roblox games earn Robux, which creators can exchange for real money through the Developer Exchange program once they meet its requirements. This chapter covers the two products you will build first, game passes and developer products, the code that grants them safely, and the rules that keep monetization fair to players, many of whom are young.

### 13.1 How money flows

Players buy Robux from Roblox. When they spend Robux in your game, Roblox keeps a share and credits the rest to the experience's owner (you or your group). Other income routes exist (Premium Payouts based on time Roblox Premium members spend in your game, subscriptions, rewarded and immersive ads, selling avatar items), and Roblox changes their terms over time, so read the current Monetization pages in the Creator Hub documentation before planning around any of them. This chapter sticks to the two building blocks every game uses.

| Product | Bought | Good for |
| --- | --- | --- |
| **Game pass** | Once, owned permanently (unless it was a free trial) | Ongoing perks: double rewards, a VIP area, an extra slot |
| **Developer product** | Any number of times | Consumables: currency bundles, revives, boosts |

Both are created in the Creator Hub under your experience's **Monetization** section, after the experience is published. Each gets an id you use in code, an icon (up to 512 by 512 pixels, important details inside the circle), a name, a description and a price in Robux.

### 13.2 Game passes

Ownership is checked with `MarketplaceService:UserOwnsGamePassAsync(userId, passId)`, which yields and can fail, so wrap it in `pcall`. A purchase is started on the client with `MarketplaceService:PromptGamePassPurchase(player, passId)`; Roblox shows its own confirmation, and the server learns of the result through the `PromptGamePassPurchaseFinished(player, passId, wasPurchased)` event.

Three rules from Roblox's guidance:

- **Do not save "owns the pass" in your data store.** Passes can be offered as free trials: during a trial `UserOwnsGamePassAsync` returns true, and no event fires when the trial ends. A saved flag would keep the perk forever.
- **Check when it matters** (on join, at spawn, when the perk is used). Roblox caches the answer, so repeated checks are cheap.
- **If the check fails, deny the perk for now** and check again later.

So pass benefits are applied at runtime, from a fresh ownership check, never stored. Anything that should be permanent after purchase (a permanent item or a currency grant) belongs to a developer product, whose receipts you do store.

### 13.3 Developer products and receipts

A developer product purchase is started on the client with `MarketplaceService:PromptProductPurchase(player, productId)`. Roblox charges the player and then delivers a *receipt* to one of your servers. You must grant the product and tell Roblox you did. Until you do, Roblox keeps the receipt unresolved and delivers it again later, for example the next time the player joins.

There are two ways to receive receipts:

- **`MarketplaceService:BindReceiptHandler(Enum.ReceiptType.DeveloperProduct, handler, productIds?)`** is the newer API. You can bind a separate handler per product (the optional array of product ids) plus one catch-all, and it returns a connection. The handler receives a receipt dictionary (`PurchaseId`, `PlayerId`, `ProductId`, `CurrencySpent`, `CurrencyType`, `PlaceIdWherePurchased`...) and returns `Enum.ReceiptDecision.Processed` when the item has been granted, or `Enum.ReceiptDecision.NotProcessedYet` to have the receipt delivered again later.
- **`MarketplaceService.ProcessReceipt`** is the original callback, set once by one server script. It receives the same kind of receipt and returns `Enum.ProductPurchaseDecision.PurchaseGranted` or `NotProcessedYet`. It still works; receipts that no bound handler claims fall through to it, so you can adopt the newer API gradually.

Never grant products from `PromptProductPurchaseFinished`. It fires when the prompt closes and does not prove a purchase succeeded.

### 13.4 Granting exactly once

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

### 13.5 Shard Rush: MonetizationService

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

Make that connection in an `init` or `start` function, not at the top of `PlayerDataService`, because `MonetizationService` requires `PlayerDataService` and a top-level require back would be circular (Chapter 5). A neat home is a small `GameplayLinks` service whose only job is connecting other services' signals.

The `PurchaseId` is converted with `tostring` because profile keys are saved as JSON object keys, which must be strings.

### 13.6 The client side: offering products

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

### 13.7 Testing purchases

In Studio, purchase prompts run in a test mode: you can complete a "purchase" without spending Robux, and receipts are delivered to your handler, so the whole flow, including idempotency, can be tested. Things worth testing deliberately:

- Buy the bundle, then stop the test before the save completes. Restart: is the receipt redelivered and granted once?
- Make the handler return `NotProcessedYet` once on purpose. Is the second delivery granted, and only once?
- Buy the pass mid-session. Does the multiplier change without rejoining?

### 13.8 Rules and fairness

Roblox has firm policies, and your audience includes children. Follow them, and go further where your conscience says to:

- **Paid random items** (loot boxes, egg hatching, spin wheels, chests, luck boosts bought directly or with currency bought with Robux) must show every outcome and its odds as percentages before purchase. In some regions they are not allowed at all: check `PolicyService:GetPolicyInfoForPlayerAsync(player)` and its `ArePaidRandomItemsRestricted` field, and offer a non-random alternative or hide the feature. Shard Rush's random shard rarities are fine because no money is involved in them.
- **Every purchase must give real benefit.** No selling things the player cannot use.
- **No misleading prompts.** Do not disguise purchase buttons, fake countdowns or pressure players with false scarcity. Roblox's Advertising Standards and Community Standards apply inside your game.
- **Do not make the game unplayable without paying.** Players who feel squeezed leave, and they tell their friends. Sell convenience, cosmetics and speed, not the ability to play.

### Exercises

1. Add a "Revive" developer product that, when bought, restores the buyer's character at the spot where they died. What must the handler do if the player has already respawned by the time the receipt arrives?
2. Write the same receipt handling with the legacy `ProcessReceipt` callback instead of `BindReceiptHandler`, returning `Enum.ProductPurchaseDecision` values.
3. Move the pass and product ids into a shared `Config` module, frozen with `table.freeze`, and update both the server and the client to use it.
4. A player claims they bought 250 shards and did not get them. List the places in your code and data you would look to find out what happened, in order.
5. Design a "Lucky Crate" that costs 50 in-game shards (earned only by playing, never bought with Robux). Does the paid random items policy apply? What changes if you later add a developer product that sells shards?

## Chapter 14: Performance

Most Roblox players are on phones, many of them several years old, on mobile networks. A game that runs smoothly on your PC can stutter, overheat or run out of memory on theirs. This chapter shows how to measure where time and memory go, then the fixes that matter most on Roblox: less per-frame work, streaming, lighter rendering, less network traffic, no leaks, and parallel and native code where they help.

### 14.1 Measure first

Never optimise on a guess. Roblox gives you good tools:

- **Developer Console** (F9 in a running game, or `/console` in chat). Its tabs show client and server logs, memory by category, network traffic, and script activity. The server-side views are available to you in your own live servers.
- **MicroProfiler** (Ctrl+Alt+F6 on Windows, Cmd+Option+F6 on Mac). A frame-by-frame timeline of what the engine did: physics, rendering, scripts, each labelled. Spikes show as tall bars; pause and click into one to see what took the time. Wrap your own code in `debug.profilebegin("Label")` and `debug.profileend()` to make it show up by name.
- **Script Profiler** (in the Developer Console) samples which functions use CPU over a period.
- **Studio's Device emulator** previews screen sizes but not phone performance. Test on a real low-end phone before you ship. It is the single most useful performance test you can run.

Measure in a realistic situation: a full server, a long session, the busiest part of your map.

### 14.2 Frame budgets

At 60 frames per second each frame has about 16.7 milliseconds for everything: input, scripts, physics, rendering. On the server, script time shows as lag for everyone (late physics, delayed responses, rubber-banding). The common script mistakes:

- **One `Heartbeat` connection per object.** A thousand connections cost far more than one connection that loops over a thousand objects, because each connection has overhead. Group per-frame work in one handler per system, as `ShardVisuals` does.
- **Polling instead of events.** `while true do if door.Open then ... end task.wait() end` checks sixty times a second for something that changes once a minute. Listen for the change.
- **Doing every-frame what could be done every few frames.** Shard pickups check ten times a second, not sixty, and nobody notices. Spread expensive work (such as AI path updates) across frames: update a fifth of the enemies each frame.
- **Scanning the world in Luau.** `for _, part in workspace:GetDescendants()` every frame is slow. Use spatial queries (`GetPartBoundsInRadius`), tags (`CollectionService`) or your own lists.
- **Creating and destroying many instances quickly.** Instance creation is not free. For bullets, effects and similar short-lived objects, keep a pool and reuse them.

### 14.3 Streaming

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

### 14.4 Rendering

What the client draws is often the biggest cost on phones:

- **Part and instance count.** Fewer, larger parts beat many small ones. Combine decoration into meshes.
- **Mesh detail.** `MeshPart.RenderFidelity` set to `Automatic` lets the engine use lower detail at a distance. Keep triangle counts modest.
- **Textures.** Large textures eat memory. Reuse textures across meshes, and do not use a 1024-pixel texture for something the size of a coin.
- **Shadows.** Turn off `CastShadow` on small or numerous parts (such as shards and particles); shadow casting has a real per-part cost.
- **Transparency.** Many overlapping transparent parts are expensive to draw. Avoid large stacks of semi-transparent glass, fog parts and beams.
- **Effects.** `ParticleEmitter` rates add up. A thousand particles from twenty emitters is heavy on a phone; keep rates low and lifetimes short.
- **Lighting.** Roblox scales lighting quality to the device automatically, but `Future` lighting with many shadow-casting lights still costs more than `ShadowMap` with a few.

### 14.5 Network

Every replicated change costs bandwidth for every client that receives it. A server that changes many properties every frame floods the network, and players on mobile connections feel it as lag.

- **Animate on clients.** Spinning, bobbing, tweening decorations: do these locally (Chapter 8's `ShardVisuals`, Chapter 11's tweens).
- **Send less, less often.** Send ids, not tables of data; send state changes, not continuous streams; and when you must stream, use `UnreliableRemoteEvent` and a modest rate.
- **Batch.** Ten events in one frame can be one event with a list.
- **Watch the Network tab** of the Developer Console. It shows data sent and received per second; investigate anything climbing steadily.

Physics replication of unanchored parts is also network traffic. A pile of a hundred loose crates that players kick around costs bandwidth for every crate in motion. Anchor what does not need to move.

### 14.6 Memory leaks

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

### 14.7 Parallel Luau

Roblox can run Luau on several CPU cores at once with *Parallel Luau*. Scripts placed under an `Actor` instance can switch into a parallel phase with `task.desynchronize()` (or connect with `signal:ConnectParallel(handler)`), do heavy computation there, then return to the serial phase with `task.synchronize()` to change the world.

Rules to respect:

- In the parallel phase you may read most properties but not write them, and you may not call most methods that change the world. Each API is labelled with its thread safety (Unsafe, Read Parallel, Local Safe, Safe) in the reference. Anything unlabelled is Unsafe.
- `require` cannot be called in a parallel phase; require modules at the top, in the serial phase.
- Scripts in the same actor run one after another, not at once. Real parallelism needs several actors, split by unit of work (one actor per AI agent group, per terrain chunk).
- Actors communicate with `Actor:SendMessage(topic, ...)` and `Actor:BindToMessage`/`BindToMessageParallel`, or through a `SharedTable`, which several actors can read and update without copying.

Good fits: pathfinding and AI decisions for many agents, procedural generation, many raycasts for validation. Poor fits: code that mostly changes instances, which must happen serially anyway.

### 14.8 Native code

A `--!native` comment at the top of a script (or `@native` before a function) asks the engine to compile that code to machine code instead of interpreting bytecode. It speeds up computation-heavy Luau (maths, buffer processing, tight loops) often by a large factor, and does little for code that mostly calls engine APIs. Native compilation uses more memory, and Roblox limits how much code can be compiled, so apply it to the hot modules you have measured, not everywhere. Type annotations help the native compiler generate better code for `number` and `vector` maths.

### 14.9 Shard Rush: a performance pass

Apply the chapter to the game:

1. **Cap and pool shards.** `MAX_SHARDS` is 30. Instead of `Clone()` and `Destroy()` for each, keep collected shards in `ServerStorage` and reuse them (Exercise 2).
2. **Shards cast no shadows and have no collisions.** In the templates, set `CastShadow`, `CanCollide` and `CanTouch` off; leave `CanQuery` on, because the pickup query needs it.
3. **One visual loop.** `ShardVisuals` already moves every shard in one `PreRender` handler.
4. **Streaming.** Templates `Atomic`, the shop stand `Persistent`.
5. **Network.** Shard pickups send one small event (`player, amount, position`) per pickup. If a magnet player collects ten shards at once, batch them into one event (Exercise 3).
6. **Leaks.** Every per-player table is cleared in `PlayerRemoving`. Check with a long test: Developer Console memory should level off, not climb.

### Exercises

1. Wrap `ShardService`'s pickup step in `debug.profilebegin("ShardPickups")` and `debug.profileend()`, run a test with several players, and find the label in the MicroProfiler. Roughly how long does it take per check?
2. Write a `ShardPool` with `take(): Model` and `give(shard: Model)`. Given shards are parented to `ServerStorage` and reused by `take`. What must you reset on a reused shard?
3. Change `ShardService` to collect all shards for a player in one check into a list and fire one `ShardCollected` event with the list. Update the client to handle a list.
4. Find the leak: a client controller connects `localPlayer.CharacterAdded` and, inside it, connects `RunService.PreRender` to update a health bar. What grows every respawn, and how does `Cleanup` fix it?
5. Shard Rush's arena is small. Describe what you would change in `ShardVisuals` and the shop if the map grew ten times larger with streaming on.

## Chapter 15: Architecture, testing and tooling

Shard Rush is now a dozen modules that depend on each other. This chapter steps back to look at how such a codebase is organised, how to test the parts that can be tested, and the community tools professional Roblox teams use: files on disk with Rojo, packages with Wally, linting, formatting and type checking outside Studio, and continuous integration.

### 15.1 The shape of Shard Rush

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
    Cleanup          cleanup object
    Config           product ids and tunable numbers
  Controllers/       client modules: Hud, Shop, Effects, ShardVisuals, Audio, Dash, Round
  Client             client entry Script (RunContext = Client)
  Inputs/            InputContexts for the Input Action System
ServerScriptService
  Server             server entry Script
  Services/          PlayerData, DataSchema (tested), Shard, ShardSpawner, Shop, Character,
                     Monetization, Leaderboard, MovementGuard, CollisionSetup, Round, GameplayLinks
ServerStorage
  ShardTemplates/    Common, Rare, Epic
```

Three principles hold it together:

1. **Rules live in pure modules.** Costs, curves, validation, migrations and receipt logic touch no Roblox API. They are shared by client and server where safe, and they are the code that is tested.
2. **Services own state; signals connect them.** `PlayerDataService` owns profiles; `ShardService` owns shards; they communicate through `Signal`s and a few direct calls, never by reaching into each other's tables.
3. **The client presents; the server decides.** Every controller reads replicated state (attributes, remote events) and sends intents. None of them changes anything that matters.

When a feature does not fit, the usual answer is a new service with one job, not a bigger old one.

### 15.2 Why test, and what

Most Roblox code is glue between engine objects, and is best checked by playing. The code that hurts most when wrong is different: the shop charging the wrong price, a migration corrupting saves, a receipt granted twice. That code can be written as pure functions and tested in seconds, outside Studio, every time it changes.

Shard Rush's test suite covers the seven pure modules with 21 tests. The tests use a tiny framework, `TestKit`, so they run on any Luau runtime:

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

Here are the two tested modules not yet shown in full, then the whole suite:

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
21 passed, 0 failed
```

Notice what makes these modules testable:

- **No globals from Roblox.** Where a module needs time or randomness, it takes a function (`clock`, `roll`) as a parameter. Tests pass a fake; the game passes `os.clock` or a `Random`.
- **No yielding.** Pure modules compute and return.
- **Small, explicit inputs.** `Upgrades.check(id, level, shards)` takes three values, not a `Player`.

### 15.3 Testing inside Roblox

Code that needs the engine can be tested inside it. Roblox maintains **Jest Lua**, a port of the JavaScript Jest framework, and older projects use **TestEZ**. Both run test files inside a place, typically from a test runner script you trigger in Studio or from the command line. Good targets for in-engine tests: the `Remotes` module creates the right objects, the spawner places shards on the floor, `Validate` combined with real `Vector3`s.

Some behaviour is only testable by playing: replication, latency, streaming, purchases. For those, keep a written test plan and walk through it before each release (Chapter 16 has one).

### 15.4 Files on disk with Rojo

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

### 15.5 The rest of the toolchain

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

### 15.6 Continuous integration

With scripts on disk, a CI service such as GitHub Actions can check every change automatically:

1. Install the pinned toolchain.
2. Run StyLua in check mode and Selene.
3. Run the type checker over the source.
4. Run the pure test suite with Lune.
5. Build the place with Rojo to prove it assembles.

Roblox's **Open Cloud** APIs extend this: with an API key you can publish a place version, and run Luau tasks against a place in Roblox's cloud, which some teams use to run in-engine tests from CI. Keep API keys in the CI service's secret store, never in the repository.

### 15.7 Collaboration in Studio

For teams working in Studio directly, **Team Create** lets several people edit one place. Scripts use *collaborative editing*: each person edits their own draft of a script and commits it when ready, so nobody's half-typed code breaks the game for everyone. Use the place version history (in the Creator Hub, or File ⟩ Version History) to roll back, and give each collaborator only the permissions they need.

### 15.8 Analytics

You cannot improve what you cannot see. `AnalyticsService` sends events to the Creator Hub's analytics dashboards: `LogEconomyEvent` for currency sources and sinks, `LogFunnelStepEvent` for onboarding steps, `LogProgressionEvent` for levels and `LogCustomEvent` for anything else. Log, for example, every shard bundle purchase (an economy source) and every upgrade bought (a sink), and whether new players reach their first upgrade. Chapter 16 uses those numbers.

### Exercises

1. Add three tests for `Upgrades.costOf` that would catch a change to rounding (for example, if someone replaced `math.floor` with `math.round`).
2. Write a test for `DataSchema.load` that proves migrating a version 1 save keeps any unknown extra fields the save had. Should it keep them? Argue both sides.
3. The `RateLimiter` tests control time through a `clock` parameter. Rewrite `WeightedPick` tests so they check that, over 100,000 rolls of a seeded pseudo-random generator you write yourself, each rarity's share is within 1% of its weight.
4. Write a Rojo `default.project.json` for Shard Rush that also maps `src/shared` into `ReplicatedStorage/Shared` and puts `DataSchema` in `ServerScriptService/Services`.
5. Which parts of Shard Rush would you still test by hand before every release, and why can they not be unit tested?

## Chapter 16: Publishing and running a live game

A game is not finished when it works in Studio. This chapter completes Shard Rush with a round system and filtered player text, walks through publishing, and covers what happens after: updates, analytics, moderation and keeping players.

### 16.1 Shard Rush: rounds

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

The HUD from Chapter 10 already reads `RoundEndsAt`; extend it to show `RoundPhase` ("Next round in 0:12", "Collect!", "Round over") as Exercise 1.

### 16.2 Filtering player text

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

### 16.3 Before you publish: a release checklist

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

### 16.4 Publishing

**File ⟩ Publish to Roblox** uploads the place. Then, in Studio's **Game Settings** or the Creator Hub:

- **Basic info.** Name, description, genre. Write the description for players: what you do, in a sentence.
- **Icon and thumbnails.** The icon (512 by 512) and up to several thumbnails or videos are your shop window. They decide whether anyone clicks.
- **Devices.** Choose which devices the experience supports. Shard Rush works on phone, tablet, computer and console.
- **Places and servers.** Maximum players per server, and how Roblox fills servers. Small arenas suit 8 to 12 players.
- **Maturity & Compliance questionnaire.** Required before an experience can be public. You answer questions about the content (violence, blood, crude humour, social features, and so on), and Roblox assigns a content maturity label that decides which players can see the game. Answer honestly; inaccurate answers can lead to moderation.
- **Privacy.** Start **Private** and test in a live server yourself. Then make it public, or share with friends first.
- **Monetization.** Create passes and products (Chapter 13) once the place is published, and put their real ids into `Config`.

Publishing a new version does not update running servers. Players in old servers keep the old code until those servers empty. To move everyone onto the new version, use the experience's **Restart servers for updates** option in the Creator Hub (Roblox migrates players to new servers), which is why the session lock and `BindToClose` saving from Chapter 12 matter: every update is a mass server shutdown.

### 16.5 After launch: analytics

The Creator Hub's analytics show how players behave:

- **Retention**: what share of new players come back after one day, seven days, thirty days. Day-1 retention is the clearest signal of whether your first minutes work.
- **Engagement**: session length, sessions per player, concurrent players over time.
- **Monetization**: revenue, paying users, average revenue per player, and the economy events you logged with `AnalyticsService` (Chapter 15).
- **Performance**: client crash rates, frame rates and memory by device, server performance. Phone crash rates point straight at memory problems.
- **Funnels**: where new players drop out. If many never buy their first upgrade, make the first one cheaper or the shop easier to find.

Change one thing at a time and watch the numbers. Roblox also offers experiments for comparing versions with real players; read the current Creator Hub documentation for how to set one up.

### 16.6 Moderation and community

Roblox moderates the platform: players report abuse, chat is filtered, uploaded assets are reviewed. Inside your game you are responsible for your own rules:

- **Bans.** `Players:BanAsync(config)` bans users from your experience (optionally across alt accounts and for a set duration) and `Players:UnbanAsync` lifts bans; both are server-only and recorded by Roblox, so you do not need your own ban data store. Ban sparingly and keep a record of why.
- **Admin tools.** Restrict admin commands by `UserId` (or by group rank) in server code; never trust a client claim to be an admin.
- **Communication.** A Roblox group for your game, update notes, and a place to report bugs keep players informed and coming back.

### 16.7 Where to go from here

Shard Rush is small on purpose. Natural next steps, each building on a chapter:

- **More places**: a lobby and several arena places, with `TeleportService` and data that travels with players (Chapters 6 and 12).
- **Cross-server features**: live global leaderboards and matchmaking with `MemoryStoreService` (Chapter 12).
- **NPC opponents** that compete for shards, using `PathfindingService` and the ideas in the *Game AI* book (Chapter 14's Parallel Luau for many of them).
- **Cosmetics** sold as passes or earned, shown on characters (Chapters 11 and 13).
- **Localisation** into the languages your analytics show players speak (Chapter 10).

The habits matter more than the features: the server decides, rules live in tested modules, every remote is validated, saves are locked and versioned, purchases are granted once, and you measure before you optimise. Games built that way grow without falling over.

### Exercises

1. Extend the HUD so it shows the round phase: "Waiting for players", "Next round in 0:12", "Collect!" with the timer, and "Round over" with the winner's display name.
2. Give the round winner a bonus of 50 saved shards. Where should the code live, and what must happen if the winner leaves between the end of the round and the bonus being applied?
3. Save players' titles in their profile (schema version 4), and filter them again on load before showing them. Write the migration.
4. Write a server-only admin command, available to your own `UserId`, that bans a player from the experience for one day using `Players:BanAsync`, with a reason. Which fields of the ban configuration do you need?
5. Your day-1 retention is low and the funnel shows half of new players never collect a shard. Suggest three changes to the first minute of Shard Rush and how you would measure each.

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

**4.** For example: (a) it cannot read or write files on the player's device; data stores (Chapter 12) replace local save files. (b) It cannot open arbitrary network connections; `HttpService` lets *servers* call web APIs, and remotes connect your own client and server. (c) It cannot run native code or install drivers; Roblox's engine supplies rendering, physics and input on every device, and `--!native` (Chapter 2) compiles hot Luau to machine code within the sandbox. You might also name custom payment systems (replaced by Robux purchases) or custom accounts (replaced by Roblox accounts).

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

### Chapter 4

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

### Chapter 5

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

### Chapter 6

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

### Chapter 7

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

### Chapter 8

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

### Chapter 9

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

### Chapter 10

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

### Chapter 11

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

### Chapter 12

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

### Chapter 13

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

### Chapter 14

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

**4.** Every respawn adds another `PreRender` connection, and the old ones keep running, updating health bars of characters that no longer exist; memory and per-frame work grow with each life. With `Cleanup`, create one per life, add the connection to it, and call `life:clean()` at the start of the next `CharacterAdded` (and when the player leaves), as in section 14.6.

**5.** Shards far from a player would not exist on their client, which `ShardVisuals` already handles through tag signals. But the shop stand might stream out: make it `Persistent` or have `ShopController` wait for it each time instead of once at start. Pickup effects for distant shards arrive with positions in unloaded areas; skip effects beyond a distance. A minimap or leaderboard that lists shards would need server-sent data rather than reading `Workspace`. And the spawner should spread shards near players rather than evenly over a huge map.

### Chapter 15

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

### Chapter 16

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

**3.** Add `title = ""` to the defaults and a migration (version 4, or 5 if you did Chapter 12's exercise 2) that sets `data.title = data.title or ""`. On load, after `PlayerDataService` creates the session, filter the stored title before publishing it:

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

## Appendix B: Glossary

| Term | Meaning |
| --- | --- |
| **Actor** | An instance whose descendant scripts can run in parallel with other actors (Parallel Luau). |
| **Anchored** | A part property; anchored parts are never moved by physics. |
| **Assembly** | A group of parts joined rigidly that physics moves as one body. |
| **Attribute** | A custom property you attach to any instance; replicates like a real property. |
| **BindToClose** | `game:BindToClose(f)`: runs `f` before a server shuts down, with up to 30 seconds to finish. |
| **CFrame** | Coordinate frame: a position plus a rotation. |
| **Character** | A player's avatar model in `Workspace`, rebuilt at every spawn. |
| **Client** | A player's device, running client scripts; fully controlled by the player. |
| **CollectionService** | The service that manages tags on instances. |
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
| **Input Action System** | Declarative input: `InputContext`, `InputAction` and `InputBinding` instances. |
| **Instance** | Any object in the data model; the base class of all engine objects. |
| **JobId** | `game.JobId`: a unique id for the running server; used as a session lock owner. |
| **Luau** | Roblox's programming language: Lua 5.1 with types, a faster VM and extensions. |
| **MemoryStoreService** | Fast, short-lived storage shared by all servers of an experience. |
| **ModuleScript** | A script that returns a value to whoever requires it; runs once per environment. |
| **Native code generation** | Compiling Luau to machine code with `--!native` or `@native`. |
| **Network ownership** | Which machine (server or a client) simulates an unanchored assembly. |
| **Ordered data store** | A data store that keeps integer values sorted, used for leaderboards. |
| **Place** | One world within an experience, saved as a place file. |
| **ProximityPrompt** | A built-in interaction prompt that works on every device. |
| **Receipt** | Roblox's notice that a developer product was bought; must be acknowledged once granted. |
| **Refinement** | The type checker narrowing a value's type after a check such as `if x then`. |
| **RemoteEvent / RemoteFunction** | Instances that carry messages between server and clients. |
| **Replication** | The engine copying the server's changes to clients. |
| **Robux** | Roblox's virtual currency. |
| **Rojo** | A community tool that syncs files on disk into Studio. |
| **RunContext** | A `Script` property deciding whether it runs on the server or the client. |
| **Service** | A singleton instance under `game` that owns part of the engine; in this book also a server module. |
| **Session lock** | A marker in saved data recording which server currently owns a player's profile. |
| **Signal** | An event object; Roblox's are `RBXScriptSignal`, and this book has a pure-Luau `Signal` module. |
| **Strict mode** | `--!strict`: full type checking for a script. |
| **StreamingEnabled** | The setting that sends clients only the parts of the world near them. |
| **Studio** | Roblox's editor for building and testing experiences. |
| **Stud** | Roblox's unit of length. |
| **Tag** | A string label on an instance, used with `CollectionService`. |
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

### Further reading

These were not opened for this book but are the standard places to go next:

- The **Roblox Creator Documentation** at create.roblox.com/docs, especially the Engine API reference for every class used in this book.
- The **Roblox Developer Forum** (devforum.roblox.com) for announcements of engine changes.
- The **Luau** website (luau.org) for the type system, type functions and the standard library.
- **Rojo** (rojo.space) for file-based development.
- **ProfileStore** by loleris, a widely used session-locked data store library.
- **Lune** for running Luau scripts and tests outside Roblox.
- **luau-lsp**, **Selene** and **StyLua** for editor support, linting and formatting.
