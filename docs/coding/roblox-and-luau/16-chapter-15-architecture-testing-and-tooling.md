# Chapter 15: Architecture, testing and tooling


Shard Rush is now a dozen modules that depend on each other. This chapter steps back to look at how such a codebase is organised, how to test the parts that can be tested, and the community tools professional Roblox teams use: files on disk with Rojo, packages with Wally, linting, formatting and type checking outside Studio, and continuous integration.

## 15.1 The shape of Shard Rush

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

## 15.2 Why test, and what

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

## 15.3 Testing inside Roblox

Code that needs the engine can be tested inside it. Roblox maintains **Jest Lua**, a port of the JavaScript Jest framework, and older projects use **TestEZ**. Both run test files inside a place, typically from a test runner script you trigger in Studio or from the command line. Good targets for in-engine tests: the `Remotes` module creates the right objects, the spawner places shards on the floor, `Validate` combined with real `Vector3`s.

Some behaviour is only testable by playing: replication, latency, streaming, purchases. For those, keep a written test plan and walk through it before each release (Chapter 16 has one).

## 15.4 Files on disk with Rojo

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

## 15.5 The rest of the toolchain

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

## 15.6 Continuous integration

With scripts on disk, a CI service such as GitHub Actions can check every change automatically:

1. Install the pinned toolchain.
2. Run StyLua in check mode and Selene.
3. Run the type checker over the source.
4. Run the pure test suite with Lune.
5. Build the place with Rojo to prove it assembles.

Roblox's **Open Cloud** APIs extend this: with an API key you can publish a place version, and run Luau tasks against a place in Roblox's cloud, which some teams use to run in-engine tests from CI. Keep API keys in the CI service's secret store, never in the repository.

## 15.7 Collaboration in Studio

For teams working in Studio directly, **Team Create** lets several people edit one place. Scripts use *collaborative editing*: each person edits their own draft of a script and commits it when ready, so nobody's half-typed code breaks the game for everyone. Use the place version history (in the Creator Hub, or File ⟩ Version History) to roll back, and give each collaborator only the permissions they need.

## 15.8 Analytics

You cannot improve what you cannot see. `AnalyticsService` sends events to the Creator Hub's analytics dashboards: `LogEconomyEvent` for currency sources and sinks, `LogFunnelStepEvent` for onboarding steps, `LogProgressionEvent` for levels and `LogCustomEvent` for anything else. Log, for example, every shard bundle purchase (an economy source) and every upgrade bought (a sink), and whether new players reach their first upgrade. Chapter 16 uses those numbers.

## Exercises

1. Add three tests for `Upgrades.costOf` that would catch a change to rounding (for example, if someone replaced `math.floor` with `math.round`).
2. Write a test for `DataSchema.load` that proves migrating a version 1 save keeps any unknown extra fields the save had. Should it keep them? Argue both sides.
3. The `RateLimiter` tests control time through a `clock` parameter. Rewrite `WeightedPick` tests so they check that, over 100,000 rolls of a seeded pseudo-random generator you write yourself, each rarity's share is within 1% of its weight.
4. Write a Rojo `default.project.json` for Shard Rush that also maps `src/shared` into `ReplicatedStorage/Shared` and puts `DataSchema` in `ServerScriptService/Services`.
5. Which parts of Shard Rush would you still test by hand before every release, and why can they not be unit tested?
