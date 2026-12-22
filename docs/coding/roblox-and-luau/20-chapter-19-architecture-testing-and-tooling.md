# Chapter 19: Architecture, testing and tooling


Shard Rush is now a dozen modules that depend on each other. This chapter steps back to look at how such a codebase is organised, how to test the parts that can be tested, and the community tools professional Roblox teams use: files on disk with Rojo, packages with Wally, linting, formatting and type checking outside Studio, and continuous integration.

## 19.1 The shape of Shard Rush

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

## 19.2 Why test, and what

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

## 19.3 Testing inside Roblox

Code that needs the engine can be tested inside it. Roblox maintains **Jest Lua**, a port of the JavaScript Jest framework, and older projects use **TestEZ**. Both run test files inside a place, typically from a test runner script you trigger in Studio or from the command line. Good targets for in-engine tests: the `Remotes` module creates the right objects, the spawner places shards on the floor, `Validate` combined with real `Vector3`s.

Some behaviour is only testable by playing: replication, latency, streaming, purchases. For those, keep a written test plan and walk through it before each release (Chapter 21 has one).

## 19.4 Files on disk with Rojo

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

## 19.5 The rest of the toolchain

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

## 19.6 Continuous integration

With scripts on disk, a CI service such as GitHub Actions can check every change automatically:

1. Install the pinned toolchain.
2. Run StyLua in check mode and Selene.
3. Run the type checker over the source.
4. Run the pure test suite with Lune.
5. Build the place with Rojo to prove it assembles.

Roblox's **Open Cloud** APIs extend this: with an API key you can publish a place version, and run Luau tasks against a place in Roblox's cloud, which some teams use to run in-engine tests from CI. Keep API keys in the CI service's secret store, never in the repository.

## 19.7 Collaboration in Studio

For teams working in Studio directly, **Team Create** lets several people edit one place. Scripts use *collaborative editing*: each person edits their own draft of a script and commits it when ready, so nobody's half-typed code breaks the game for everyone. Use the place version history (in the Creator Hub, or File ⟩ Version History) to roll back, and give each collaborator only the permissions they need.

## 19.8 Analytics

You cannot improve what you cannot see. `AnalyticsService` sends events to the Creator Hub's analytics dashboards: `LogEconomyEvent` for currency sources and sinks, `LogFunnelStepEvent` for onboarding steps, `LogProgressionEvent` for levels and `LogCustomEvent` for anything else. Log, for example, every shard bundle purchase (an economy source) and every upgrade bought (a sink), and whether new players reach their first upgrade. Chapter 21 uses those numbers.

## 19.9 Rojo, step by step

Moving Shard Rush's scripts onto disk:

1. **Install the tools.** Install a toolchain manager (Rokit or Aftman), then add Rojo, StyLua and Selene to the project's tool list so everyone on the team gets the same versions. Install the Rojo plugin in Studio from the Creator Store (or with `rojo plugin install`).
2. **Create the project.** In an empty folder, `rojo init` creates `default.project.json`, a `src` folder and a starter layout. Replace the project file with the mapping from section 19.4.
3. **Move the code.** Copy each script's source into a file: `src/shared/Upgrades.luau`, `src/server/services/ShopService.luau`, `src/server/init.server.luau` for the entry script, `src/client/init.client.luau` for the client entry. Folders become `Folder` instances; a folder with an `init.luau` becomes a `ModuleScript` with children.
4. **Serve.** Run `rojo serve` in the project folder. In Studio, open the place, open the Rojo plugin and click **Connect**. Rojo replaces the mapped containers with the files' contents.
5. **Work.** Edit files in Visual Studio Code with luau-lsp; every save appears in Studio immediately. Leave non-code content (the arena, templates, interface built in Studio) in the place file, outside the mapped paths.
6. **Commit.** `git init`, add a `.gitignore` (section 19.10), commit the `src` folder and the project file.

When you open the project tomorrow: `rojo serve`, connect, carry on. The files are the source of truth for code; never edit a Rojo-managed script inside Studio, because the next sync overwrites it.

## 19.10 Git for Roblox teams

A workflow that suits small teams:

- **What goes in the repository:** `src/`, `default.project.json`, `wally.toml` and its lock file, tool configuration (`selene.toml`, `stylua.toml`, the toolchain file), tests, and documentation.
- **What stays out (`.gitignore`):** `Packages/` and `ServerPackages/` (rebuilt by `wally install`), built place files (`*.rbxl`, `*.rbxlx`) unless you deliberately version one, and editor settings.
- **Branches.** `main` always works. Each feature or fix gets a branch and a pull request; another teammate reviews it before merging. Small pull requests get better reviews.
- **CI on every pull request** (section 19.6): formatting, linting, type checking, tests, and a Rojo build.
- **Releases.** Tag the commit you publish (`v1.4.0`), and note in the tag what changed. When a bug appears in a live server, you know exactly which code it ran.
- **Places with non-code content.** Keep the canonical place in Team Create (or as an `.rbxl` in the repository if only one person edits the world), and sync code into it with Rojo.

## 19.11 Team roles and permissions

In the Creator Hub, an experience owned by a *group* can give members roles with specific permissions: who can edit places in Team Create, who can publish, who can view analytics, who can manage products. Practical rules:

- Own serious games through a group, not a personal account, so the project survives one person leaving.
- Give the fewest permissions that let each person do their job. Not everyone needs to publish or change prices.
- Use separate test experiences (or test places) for experiments, so nobody's work-in-progress reaches players.
- Keep a short written release checklist (Chapter 21) and have someone other than the author run through it.

## Exercises

1. Add three tests for `Upgrades.costOf` that would catch a change to rounding (for example, if someone replaced `math.floor` with `math.round`).
2. Write a test for `DataSchema.load` that proves migrating a version 1 save keeps any unknown extra fields the save had. Should it keep them? Argue both sides.
3. The `RateLimiter` tests control time through a `clock` parameter. Rewrite `WeightedPick` tests so they check that, over 100,000 rolls of a seeded pseudo-random generator you write yourself, each rarity's share is within 1% of its weight.
4. Write a Rojo `default.project.json` for Shard Rush that also maps `src/shared` into `ReplicatedStorage/Shared` and puts `DataSchema` in `ServerScriptService/Services`.
5. Which parts of Shard Rush would you still test by hand before every release, and why can they not be unit tested?
6. Write the `.gitignore` for a Shard Rush repository using Rojo and Wally, and explain each line.
7. Your teammate edited `ShopService` directly in Studio while Rojo was connected, and their change disappeared. Explain what happened and how to recover the change, if at all. What rule prevents it?
