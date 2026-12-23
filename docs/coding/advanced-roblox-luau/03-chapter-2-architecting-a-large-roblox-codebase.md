# Chapter 2: Architecting a large Roblox codebase


A large game is not a small game with more files. Past roughly a hundred modules, the shape of the code starts to matter more than any single file in it: which modules may call which, in what order things start, where state lives and who cleans it up. This chapter gives Rift Raiders a shape that five programmers can work in at once without stepping on each other. It builds on the service and controller pattern from Chapter 6 of the first book and replaces its "require everything and hope" start-up with a loader that knows the dependency graph.

## 2.1 How Roblox codebases go wrong

Almost every large Roblox project that gets into trouble does so in the same few ways:

- **The god service.** `GameService` starts as round logic and ends up owning data, shops, matchmaking and chat, at 4,000 lines. Every change touches it, so every change conflicts.
- **Hidden start-up order.** Service A reads something Service B sets up in its `init`, and it works only because `require` happened to run B first. Rename a folder and the order changes.
- **Cycles.** The shop needs the inventory to grant items, the inventory needs the shop to price them, and both `require` each other at the top. Luau's `require` returns a half-built table in a cycle, which fails in confusing ways.
- **Engine calls everywhere.** `DataStoreService` is called from thirty places, so nothing can be tested without Studio, and nobody knows the total request budget.
- **Leaks by forgetting.** Each feature connects to `Players.PlayerRemoving` on its own and forgets to disconnect something. Server memory grows until the server is restarted.

Each problem has a structural fix. The rest of this chapter builds them.

## 2.2 Layers and the direction of dependencies

Divide the code into layers, and allow dependencies to point in one direction only:

| Layer | Contains | May depend on | Example in Rift Raiders |
| --- | --- | --- | --- |
| Shared core | Pure rules, data definitions, types, validators | Nothing outside the core | Damage formulas, item catalogue, `Check`, `Result` |
| Domain services | Game logic that holds state | Shared core, other services (declared) | `InventoryService`, `TradeService`, `RiftService` |
| Adapters | Thin wrappers around Roblox APIs | The engine | `DataStoreAdapter`, `MemoryStoreAdapter`, `Clock` |
| Entry points | Scripts that boot the server and client | Everything above | `ServerMain`, `ClientMain` |

The single most useful rule is that **the shared core never calls the engine**. Damage maths, loot rolling, trade validation and the economy model are plain Luau functions of plain data. That makes them testable outside Studio (Chapter 4), reusable on client and server, and safe to run in parallel (Chapter 12).

This is sometimes called "functional core, imperative shell": a pure centre that decides what should happen, surrounded by a thin layer that makes it happen in the world. In Roblox terms, `RiftRules.shouldCollapse(state, now)` decides, and `RiftService` calls it every second and destroys the map when it says yes.

## 2.3 The Rift Raiders layout

On disk (with Rojo, Chapter 3) and in Studio, Rift Raiders is laid out like this:

```text
src/
  shared/                     -> ReplicatedStorage/Shared
    Types/                    types-only modules (Chapter 1)
    Rules/                    pure game rules: Damage, Loot, Economy, RiftRules
    Data/                     item catalogue, drone definitions, zone themes
    Util/                     Check, Result, Scope, Signal, Spec
    Net/                      remote definitions and packet encoders (Chapter 6)
  server/                     -> ServerScriptService/Server
    Services/                 one folder per domain service
      Profile/
      Inventory/
      Trade/
      Matchmaking/
      Rift/
    Adapters/                 DataStoreAdapter, MemoryStoreAdapter, Clock
    ServerMain.server.luau    the only server Script
  client/                     -> StarterPlayer/StarterPlayerScripts/Client
    Controllers/              Input, Camera, Hud, Inventory UI
    ClientMain.client.luau    the only client Script
tests/                        -> ServerStorage/Tests (never shipped to clients)
```

Two details are deliberate. First, there is **one entry Script per side**. Every other piece of code is a ModuleScript that the entry point loads, so start-up order is decided in one place. Second, **tests live in `ServerStorage`**, which clients cannot see, so test code and fixtures never leak.

## 2.4 Services with declared dependencies

A service in Rift Raiders is a table with a name, a list of the services it depends on, and two optional lifecycle functions:

- `init(self, deps)` runs once, in dependency order. It receives its dependencies as a table, sets up state and connects events. **It must not yield.**
- `start(self)` runs after every `init` has finished. It may yield, for example to load data or wait for players.

The two phases solve the hidden-order problem. During `init`, a service may rely on every dependency's `init` having finished, because the loader sorts them. During `start`, every service in the game is initialised, so any service may call any other.

The loader sorts services so that each comes after its dependencies, detects cycles and missing dependencies with a clear message, and isolates failures so that one broken service does not stop the whole server:

```luau
--!strict
-- Loader: starts services in dependency order with two phases.
-- Phase 1 (init) runs in order and must not yield. Phase 2 (start) runs
-- each service in its own thread, so one slow start does not block others.
-- Runs in any Luau.

export type Service = {
	name: string,
	dependencies: { string }?,
	init: ((self: any, deps: { [string]: any }) -> ())?,
	start: ((self: any) -> ())?,
}

export type LoadReport = {
	order: { string },
	failed: { [string]: string },
}

local Loader = {}

-- Returns the services in an order where each comes after its dependencies.
-- Errors with the cycle path if there is a cycle, or names a missing dependency.
function Loader.sort(services: { Service }): { Service }
	local byName: { [string]: Service } = {}
	for _, s in services do
		assert(byName[s.name] == nil, "duplicate service " .. s.name)
		byName[s.name] = s
	end

	local order: { Service } = {}
	local state: { [string]: "visiting" | "done" } = {}
	local stack: { string } = {}

	local function visit(name: string)
		if state[name] == "done" then
			return
		end
		if state[name] == "visiting" then
			local start = table.find(stack, name) :: number
			local cycle = table.move(stack, start, #stack, 1, {})
			table.insert(cycle, name)
			error("dependency cycle: " .. table.concat(cycle, " -> "), 0)
		end
		local service = byName[name]
		if not service then
			error("missing dependency: " .. name .. " (needed by " .. (stack[#stack] or "?") .. ")", 0)
		end
		state[name] = "visiting"
		table.insert(stack, name)
		local deps = table.clone(service.dependencies or {})
		table.sort(deps)
		for _, dep in deps do
			visit(dep)
		end
		table.remove(stack)
		state[name] = "done"
		table.insert(order, service)
	end

	-- Visit in name order so the result does not depend on table iteration order.
	local names = {}
	for name in byName do
		table.insert(names, name)
	end
	table.sort(names)
	for _, name in names do
		visit(name)
	end
	return order
end

-- Runs init in dependency order, then start for each service whose init
-- and dependencies succeeded. A failed service is reported, not fatal, and
-- services that depend on it are skipped.
-- spawn defaults to task.spawn in Roblox; tests pass a synchronous version.
function Loader.boot(services: { Service }, spawn: ((() -> ()) -> ())?): LoadReport
	local ordered = Loader.sort(services)
	local report: LoadReport = { order = {}, failed = {} }
	local instances: { [string]: Service } = {}
	local run = spawn or (task :: any).spawn

	for _, service in ordered do
		local deps: { [string]: any } = {}
		local blockedBy: string? = nil
		for _, depName in service.dependencies or {} do
			if report.failed[depName] then
				blockedBy = depName
				break
			end
			deps[depName] = instances[depName]
		end
		if blockedBy then
			report.failed[service.name] = "skipped: dependency " .. blockedBy .. " failed"
			continue
		end
		if service.init then
			local ok, err = pcall(service.init, service, deps)
			if not ok then
				report.failed[service.name] = "init failed: " .. tostring(err)
				continue
			end
		end
		instances[service.name] = service
		table.insert(report.order, service.name)
	end

	for _, name in report.order do
		local service = instances[name]
		if service.start then
			run(function()
				local ok, err = pcall(service.start :: any, service)
				if not ok then
					report.failed[name] = "start failed: " .. tostring(err)
				end
			end)
		end
	end
	return report
end

return Loader
```

Step by step, `Loader.sort` is a depth-first topological sort:

1. It indexes services by name and refuses duplicates.
2. It visits each service in name order. Visiting a service first visits its dependencies, then appends the service to the output.
3. A service marked `"visiting"` that is reached again means a cycle. The loader cuts the cycle out of the current path and reports it, for example `dependency cycle: Shop -> Inventory -> Shop`.
4. Sorting names before visiting makes the order deterministic. Two servers, or two developers' machines, always boot in the same order, so an order bug cannot hide on one machine.

`Loader.boot` then runs `init` for each service in that order inside `pcall`. A failing service is recorded, and anything that depends on it is skipped with a message naming the cause. Services that do not depend on it still start. In a live game this is the difference between "the shop is broken on one server" and "the server is broken".

The tests show each behaviour:

```luau
local Spec = require("./Spec")
local Loader = require("./Loader")
local Scope = require("./Scope")
local describe, it, expect = Spec.describe, Spec.it, Spec.expect
local function sync(f) f() end
local function names(list) local out = {} for i, s in list do out[i] = s.name end return out end

describe("Loader.sort", function()
	it("puts dependencies first, deterministically", function()
		local order = Loader.sort({
			{ name = "Trade", dependencies = { "Inventory", "Profile" } },
			{ name = "Inventory", dependencies = { "Profile" } },
			{ name = "Profile" },
			{ name = "Analytics" },
		})
		expect(names(order)).toEqual({ "Analytics", "Profile", "Inventory", "Trade" })
	end)
	it("reports a cycle with its path", function()
		expect(function()
			Loader.sort({
				{ name = "A", dependencies = { "B" } },
				{ name = "B", dependencies = { "C" } },
				{ name = "C", dependencies = { "A" } },
			})
		end).toThrow("dependency cycle: A -> B -> C -> A")
	end)
	it("names a missing dependency and who needs it", function()
		expect(function()
			Loader.sort({ { name = "Shop", dependencies = { "Wallet" } } })
		end).toThrow("missing dependency: Wallet (needed by Shop)")
	end)
end)

describe("Loader.boot", function()
	it("passes dependencies to init and starts in order", function()
		local log = {}
		local profile = { name = "Profile", value = 7 }
		function profile:init() table.insert(log, "init Profile") end
		function profile:start() table.insert(log, "start Profile") end
		local inv = { name = "Inventory", dependencies = { "Profile" } }
		function inv:init(deps) table.insert(log, "init Inventory sees " .. deps.Profile.value) end
		function inv:start() table.insert(log, "start Inventory") end
		local report = Loader.boot({ inv, profile }, sync)
		expect(log).toEqual({ "init Profile", "init Inventory sees 7", "start Profile", "start Inventory" })
		expect(report.failed).toEqual({})
	end)
	it("skips dependents of a failed service but runs the rest", function()
		local broken = { name = "Profile" }
		function broken:init() error("datastore offline", 0) end
		local report = Loader.boot({
			broken,
			{ name = "Inventory", dependencies = { "Profile" } },
			{ name = "Music" },
		}, sync)
		expect(report.order).toEqual({ "Music" })
		expect(report.failed.Profile).toBe("init failed: datastore offline")
		expect(report.failed.Inventory).toBe("skipped: dependency Profile failed")
	end)
	it("records a failed start without stopping other starts", function()
		local a = { name = "A" }
		function a:start() error("boom", 0) end
		local started = false
		local b = { name = "B" }
		function b:start() started = true end
		local report = Loader.boot({ a, b }, sync)
		expect(report.failed.A).toBe("start failed: boom")
		expect(started).toBe(true)
	end)
end)

describe("Scope", function()
	it("cleans newest first and only once", function()
		local log = {}
		local s = Scope.new()
		s:add(function() table.insert(log, 1) end)
		s:add({ Disconnect = function() table.insert(log, 2) end })
		s:add({ Destroy = function() table.insert(log, 3) end })
		s:close()
		s:close()
		expect(log).toEqual({ 3, 2, 1 })
	end)
	it("closes child scopes and survives a failing task", function()
		local log = {}
		local s = Scope.new()
		local child = s:child()
		child:add(function() table.insert(log, "child") end)
		s:add(function() error("oops", 0) end)
		s:add(function() table.insert(log, "last added") end)
		local errors = s:close()
		expect(log).toEqual({ "last added", "child" })
		expect(errors).toEqual({ "oops" })
		expect(child:isClosed()).toBe(true)
	end)
	it("cleans immediately when adding to a closed scope", function()
		local s = Scope.new()
		s:close()
		local ran = false
		s:add(function() ran = true end)
		expect(ran).toBe(true)
	end)
end)
Spec.run()
```

All nine tests in that file pass, including three for the `Scope` module from Section 2.7.

### Walkthrough: wiring the loader into a real server

1. In `ServerScriptService/Server`, create a ModuleScript per service, each returning a service table.
2. Create one Script, `ServerMain`, that requires every service module, passes them to `Loader.boot`, and logs the report.
3. Mark the game as unhealthy if a critical service failed, so the matchmaker stops sending players here (Chapter 10).

```luau
--!strict
-- ServerScriptService/Server/ServerMain (Studio)
local ServerScriptService = game:GetService("ServerScriptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Loader = require(ReplicatedStorage.Shared.Util.Loader)

local services = {}
for _, module in ServerScriptService.Server.Services:GetDescendants() do
	if module:IsA("ModuleScript") and module.Name:match("Service$") then
		table.insert(services, require(module) :: any)
	end
end

local report = Loader.boot(services)
print("services started: " .. table.concat(report.order, ", "))

local CRITICAL = { ProfileService = true, RiftService = true }
for name, reason in report.failed do
	warn(`service {name}: {reason}`)
	if CRITICAL[name] then
		workspace:SetAttribute("ServerHealthy", false)
	end
end
```

A service module looks like this. Note that it never requires another service directly; it receives them through `deps`:

```luau
--!strict
-- ServerScriptService/Server/Services/Inventory/InventoryService (Studio)
local InventoryService = {
	name = "InventoryService",
	dependencies = { "ProfileService", "TelemetryService" },
}

local profiles: any
local analytics: any

function InventoryService:init(deps)
	profiles = deps.ProfileService
	analytics = deps.TelemetryService
end

function InventoryService:start()
	-- May yield. Every service has finished init by now.
end

function InventoryService:grant(player: Player, defId: string, count: number)
	local profile = profiles:get(player)
	-- ...add the item, then:
	analytics:logItemSource(player, defId, count)
end

return InventoryService
```

## 2.5 Dependency injection, the plain way

"Dependency injection" sounds grander than it is: a module receives the things it uses instead of fetching them itself. The loader injects services. The same idea, applied to engine APIs, is what makes services testable.

`ProfileService` needs a data store. Instead of calling `DataStoreService:GetDataStore` inside, it receives an object with the four methods it uses. In the live game that object is a thin adapter over the real API; in tests it is an in-memory fake (Chapter 9 builds one with real `UpdateAsync` semantics):

```luau
--!strict
-- ServerScriptService/Server/Adapters/DataStoreAdapter (Studio)
local DataStoreService = game:GetService("DataStoreService")

export type Store = {
	getAsync: (self: Store, key: string) -> any,
	updateAsync: (self: Store, key: string, fn: (any, any) -> (any, { number }?, any)) -> any,
	removeAsync: (self: Store, key: string) -> any,
}

local Adapter = {}

function Adapter.new(name: string): Store
	local store = DataStoreService:GetDataStore(name)
	local options = Instance.new("DataStoreGetOptions")
	options.UseCache = false
	local self = {}
	function self:getAsync(key: string)
		return store:GetAsync(key, options)
	end
	function self:updateAsync(key: string, fn)
		return store:UpdateAsync(key, fn)
	end
	function self:removeAsync(key: string)
		return store:RemoveAsync(key)
	end
	return self :: any
end

return Adapter
```

Three things are worth noticing. The adapter's interface is the small subset the game uses, not the whole API, so a fake is short. The adapter fixes one policy in one place: reads bypass the four-second `GetAsync` cache, which matters for session locks (Chapter 9). And the adapter is where request counting and budgets will go (Chapter 11), because every data store call now passes through it.

Do the same for time. Code that calls `os.time()` or `workspace:GetServerTimeNow()` directly cannot be tested at "two days later". A `Clock` with a `now()` method can be replaced by a fake clock that tests move forward by hand.

## 2.6 Events inside the server

Services talk to each other in two ways. **Direct calls** (`inventory:grant(...)`) are right when the caller needs the result, or when it matters that something happens now. **Events** are right when the caller should not know who is listening: when a run ends, the rift service announces it, and analytics, quests, achievements and the matchmaker react without the rift service knowing they exist.

The trap is using events for everything. An event bus with fifty event names and no types is a set of global variables with extra steps: nobody knows who fires what. Keep events few, typed and owned. Each event is declared by the service that fires it, as a typed `Signal` field (the `Signal` module from Chapter 6 of the first book):

```luau
--!strict
-- Inside RiftService (Studio)
local Signal = require(game:GetService("ReplicatedStorage").Shared.Util.Signal)

export type RunEnded = { runId: string, reason: "collapsed" | "allExtracted", extractedUserIds: { number } }

local RiftService = {
	name = "RiftService",
	dependencies = {},
	runEnded = Signal.new() :: Signal.Signal<RunEnded>,
}
```

A listener declares the dependency honestly, because it really does depend on the rift service existing:

```luau
-- Inside QuestService (Studio)
local QuestService = { name = "QuestService", dependencies = { "RiftService" } }

function QuestService:init(deps)
	deps.RiftService.runEnded:Connect(function(event)
		for _, userId in event.extractedUserIds do
			-- advance "extract 3 times" quests for userId
		end
	end)
end
```

## 2.7 Lifetimes and cleanup with scopes

Most leaks in Roblox games come from things that should die with a player, a round or a UI screen and do not: connections, spawned threads, cloned instances, tweens. The fix is to make lifetime an object. A `Scope` collects cleanup work as it is created and runs it all, newest first, when the lifetime ends:

```luau
--!strict
-- Scope: collects cleanup work and runs it once, newest first.
-- Accepts functions, objects with Destroy or Disconnect, and child scopes.
-- Runs in any Luau.

local Scope = {}
Scope.__index = Scope

type ScopeFields = { _tasks: { any }, _closed: boolean, _errors: { string } }
export type Scope = setmetatable<ScopeFields, typeof(Scope)>

function Scope.new(): Scope
	return setmetatable({ _tasks = {}, _closed = false, _errors = {} }, Scope)
end

-- Adds a task and returns it, so you can write: local conn = scope:add(signal:Connect(f))
function Scope.add<T>(self: Scope, item: T): T
	if self._closed then
		-- Adding to a closed scope cleans the item up at once, so nothing leaks.
		Scope._clean(self, item)
		return item
	end
	table.insert(self._tasks, item)
	return item
end

function Scope.child(self: Scope): Scope
	return self:add(Scope.new())
end

function Scope._clean(self: Scope, item: any)
	local ok, err = pcall(function()
		local kind = typeof(item)
		if kind == "function" then
			item()
		elseif kind == "table" and getmetatable(item) == Scope then
			item:close()
		elseif kind == "RBXScriptConnection" or (kind == "table" and type(item.Disconnect) == "function") then
			item:Disconnect()
		elseif kind == "Instance" or (kind == "table" and type(item.Destroy) == "function") then
			item:Destroy()
		else
			error("cannot clean up a " .. kind)
		end
	end)
	if not ok then
		table.insert(self._errors, tostring(err))
	end
end

-- Runs every task, newest first. One failing task does not stop the others.
-- Returns the list of error messages (empty if all succeeded).
function Scope.close(self: Scope): { string }
	if self._closed then
		return self._errors
	end
	self._closed = true
	for i = #self._tasks, 1, -1 do
		local item = self._tasks[i]
		self._tasks[i] = nil
		Scope._clean(self, item)
	end
	return self._errors
end

function Scope.isClosed(self: Scope): boolean
	return self._closed
end

return Scope
```

Design choices, each driven by a real bug:

- **Newest first.** Things created later often depend on things created earlier (a connection on an instance), so they are cleaned up first.
- **Failures are collected, not thrown.** If one cleanup function errors, the rest still run. A half-cleaned scope is the worst outcome.
- **Adding to a closed scope cleans immediately.** A player can leave while their data is still loading. When the load finishes and the code adds its connections to the player's scope, they are cleaned up on the spot instead of leaking.
- **Child scopes.** A run has a scope; each squad in it has a child scope; closing the run closes every squad.

Every service that holds per-player state creates a scope when the player joins and closes it when they leave:

```luau
--!strict
-- Pattern used by per-player services (Studio)
local Players = game:GetService("Players")
local Scope = require(game:GetService("ReplicatedStorage").Shared.Util.Scope)

local playerScopes: { [Player]: Scope.Scope } = {}

local function onPlayerAdded(player: Player)
	local scope = Scope.new()
	playerScopes[player] = scope
	scope:add(player:GetAttributeChangedSignal("SquadId"):Connect(function()
		-- react to squad changes
	end))
	scope:add(function()
		playerScopes[player] = nil
	end)
end

Players.PlayerAdded:Connect(onPlayerAdded)
Players.PlayerRemoving:Connect(function(player)
	local scope = playerScopes[player]
	if scope then
		scope:close()
	end
end)
```

## 2.8 Data definitions are code, and code is tested

Rift Raiders has about 400 item definitions, 30 drone types and 12 zone themes. They live in ModuleScripts under `Shared/Data` as plain tables, not in Studio instances, for three reasons: they diff cleanly in Git, they load on the client and the server identically, and they can be validated by tests.

```luau
--!strict
-- ReplicatedStorage/Shared/Data/Items (Runs in any Luau)
export type ItemDef = {
	id: string,
	kind: "weapon" | "armor" | "gadget" | "material" | "cosmetic",
	rarity: "common" | "rare" | "epic" | "legendary",
	stack: number, -- 1 for unique items
	sellPrice: number,
	tradeable: boolean,
}

local Items: { [string]: ItemDef } = {
	scrap_metal = { id = "scrap_metal", kind = "material", rarity = "common", stack = 500, sellPrice = 2, tradeable = true },
	pulse_rifle = { id = "pulse_rifle", kind = "weapon", rarity = "rare", stack = 1, sellPrice = 150, tradeable = true },
	founders_cape = { id = "founders_cape", kind = "cosmetic", rarity = "epic", stack = 1, sellPrice = 0, tradeable = false },
}

return table.freeze(Items)
```

A data test (Chapter 4) checks every definition: the `id` matches its key, `stack` is a positive integer, `sellPrice` is not more than the item's crafting cost (or players can craft and sell for profit forever), and every item named in a loot table exists. Catching a typo in a loot table in CI is far cheaper than discovering that a legendary drop has been `nil` for a week.

## 2.9 Constants, configuration and live config

Values that tune the game sit on a spectrum:

| Kind | Changes | Lives in | Example |
| --- | --- | --- | --- |
| Constants | Never without a code change | A module next to the code that uses it | Maximum squad size |
| Data | With a release | `Shared/Data` modules | Item stats |
| Live config | Any time, without a release | `ConfigService` (Chapter 15) | Event drop-rate multiplier |

The mistake is putting everything in live config "for flexibility". Every live value is a value that can be changed by mistake at 3 a.m., is not covered by your tests and is not in Git history. Use live config for what genuinely needs to change without a release: events, prices under test, kill switches. Keep the rest in code.

## 2.10 Rules the team agrees on

Architecture lives in habits, not diagrams. Rift Raiders' team keeps a short list in the repository's `CONTRIBUTING.md`, and code review checks it:

1. Shared modules never reference `game`, `workspace` or any service.
2. Services name their dependencies; no service `require`s another service.
3. Engine data APIs (`DataStoreService`, `MemoryStoreService`, `MessagingService`, `HttpService`) are called only from adapters.
4. Every per-player or per-run resource is added to a scope.
5. Every remote handler validates with `Check` before doing anything else (Chapter 7).
6. New modules are `--!strict` and have tests if they are in the shared core.
7. A decision that changes one of these rules gets a short written record in `docs/decisions/` saying what was decided and why.

Rule 7 matters more than it looks. Six months from now, someone will ask why trades go through a ledger instead of a direct swap (Chapter 9). The answer should be a file, not a memory.

## 2.11 Common mistakes

| Mistake | What goes wrong | Fix |
| --- | --- | --- |
| Yielding in `init` | Every later service waits; one slow DataStore call delays the whole boot | Do slow work in `start` |
| Requiring services directly | Hidden cycles and start-up order | Declare dependencies; let the loader inject them |
| Shared modules that touch the engine | Cannot be tested outside Studio or run in parallel | Pass data in, return decisions out |
| One giant `RemoteEvent` handler module | Every feature conflicts in one file | Remotes belong to the service that owns the feature |
| Forgetting `PlayerRemoving` cleanup | Memory and connections grow forever | One scope per player, closed on leave |
| Everything in live config | Untested, unreviewed values change in production | Live config only for what must change without a release |
| Catch-all `GameService` | Merge conflicts, no clear owner | Split by domain; one owner per service |

## Exercises

1. **Optional dependencies.** Extend `Loader` so a service can list `optionalDependencies`. They are injected if present and healthy, and `nil` otherwise, and they never cause a skip. Write a test where `QuestService` optionally depends on a failing `TelemetryService` and still starts.
2. **Boot timing.** Add timing to `Loader.boot` so the report includes how long each `init` took, using an injected `clock` function. Write a test with a fake clock that advances 5 ms per call.
3. **Find the cycle.** A teammate's services are `Shop -> Wallet`, `Wallet -> Ledger`, `Ledger -> Audit`, `Audit -> Shop`, `Quest -> Shop`. Without running code, write the message `Loader.sort` reports, then explain how you would break the cycle using an event (Section 2.6).
4. **Scope timeouts.** Add `Scope:delay(seconds, fn)` that schedules `fn` with an injected scheduler and cancels it if the scope closes first. Test both orders: close before the delay fires, and fire before close.
5. **Data validation.** Write a test that loads a list of item definitions and a list of loot table entries and reports every loot entry naming an unknown item, and every item whose `id` does not match its key. Use it on a small sample with two deliberate mistakes.
