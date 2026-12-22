# Chapter 6: Scripts, LocalScripts and ModuleScripts


Roblox has three kinds of script object, and where you put each one decides whether it runs, and on which machine. This chapter explains the rules, then sets up the structure Shard Rush uses for the rest of the book: one entry script on each side, and everything else in modules.

## 6.1 Three script types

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

## 6.2 Where to put what

Roblox's guidance, which this book follows:

- **One server `Script`** in `ServerScriptService`. It requires the server modules and starts them.
- **One client `Script`** with `RunContext = Client` in `ReplicatedStorage`. It requires the client modules and starts them.
- **Everything else in `ModuleScript`s**: shared ones in `ReplicatedStorage/Shared`, server-only ones in `ServerScriptService` or `ServerStorage`, client ones in `ReplicatedStorage/Controllers`.
- **No scripts inside world objects.** Tag instances and handle them from a module with `CollectionService` (Chapter 5).

Why not LocalScripts in `StarterPlayerScripts`? They work, and many tutorials use them. But they are cloned into each player at runtime, so the script you debug is a copy that did not exist when the game started, and character scripts are re-created at every respawn. A client `Script` in `ReplicatedStorage` exists once, at a fixed path. `StarterCharacterScripts` remains useful for code that truly belongs to one life of one character.

One trap: a `Script` with `RunContext = Client` placed inside a Starter folder runs twice, once as itself and once as the copy in the player. Keep client Scripts out of Starter folders.

## 6.3 ModuleScripts and require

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

## 6.4 The service and controller pattern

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

## 6.5 Events inside one side: a Signal module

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

## 6.6 Shard Rush: the first services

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

## 6.7 Designing good modules

A module is a promise to the rest of the code: "call these functions and I will do this". Good modules keep that promise small and clear:

- **One job.** `ShopService` sells upgrades; it does not save data or spawn shards. If you cannot describe a module in one sentence without "and", split it.
- **A small public surface.** Only what other modules need goes in the returned table. Helpers stay `local`. Fewer public functions means fewer things that can break when you change the inside.
- **No surprises at require time.** Requiring a module should define things, not do things. Connections, loops and network calls belong in `init` or `start`.
- **Typed exports.** `export type` the shapes other modules pass in and get back (`Profile`, `UpgradeId`), so mistakes show up at the call site.
- **Pure where possible.** Logic that needs no engine API goes in modules with no engine API (`Upgrades`, `DataSchema`), so it can be tested (Chapter 19) and shared by both sides.
- **Dependencies at the top.** Every `require` near the top of the file, so the dependency graph is visible. If the list grows long, the module probably does too much.

A useful test: could a new teammate read the module's returned table and know how to use it without reading the rest? If not, rename, split or document.

## 6.8 Server and client share some modules, not all

Modules in `ReplicatedStorage` are readable by clients, including cheaters. That is fine for shared rules (`Upgrades`), configuration that is not secret (`Config`), and pure helpers. It is not fine for:

- Server logic whose details help cheaters (anti-cheat thresholds, the movement guard's tolerances).
- Anything with secrets.
- Code that only makes sense on the server and would be dead weight on phones.

Server-only modules live in `ServerScriptService` or `ServerStorage`. A module that must behave differently on each side can check `RunService:IsServer()`, as the `Remotes` module does, but prefer two small modules to one module full of branches.

## 6.9 Common mistakes

- **Yielding at module top level.** A `WaitForChild` that never resolves, or a data store call, blocks every script that requires the module.
- **Expecting module state to be shared between server and client.** Each side runs its own copy.
- **Circular requires.** Restructure, or defer one side to `init`.
- **Putting a client `Script` in a Starter folder.** It runs twice.
- **Requiring by path string from a `LocalScript` before the object replicates.** On the client, `WaitForChild` the module's container first.
- **Returning nothing.** A module must return exactly one value; forgetting `return Module` gives an error at require time.

## Exercises

1. A teammate puts a `LocalScript` in `ReplicatedStorage/Controllers` and it never runs. Explain why, and give two ways to fix it.
2. Write a `ModuleScript` called `Clock` with a function `Clock.now()` that returns `workspace:GetServerTimeNow()`. Explain why a module is a better home for this than copying the call everywhere.
3. Module A requires module B at its top, and module B requires module A at its top. What happens when a script requires A? Restructure the code using `init` so that both can use each other.
4. Change `Signal.fire` so that each handler runs in its own thread with `task.spawn`, so one handler's error cannot stop the others. What new behaviour does this introduce that callers must know about?
5. The server entry script starts each module in its own thread. Give one advantage and one disadvantage of that compared to calling each `start` in sequence.
6. Take `ShardService` from Chapter 8 and list its public surface (the functions and fields other modules use). Is anything public that could be local? Is anything missing that other services need?
7. A module in `ReplicatedStorage/Shared` contains `local THRESHOLD = 1.5 -- movement guard tolerance` and is required by both sides. Why is that a problem, and where should the value live?
