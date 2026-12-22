# Appendix A: Exercise solutions


Solutions marked "runs in any Luau" were run with the test setup described in the preface. Solutions that use Roblox APIs were compiled but not run in Studio.

## Chapter 1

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

## Chapter 2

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

## Chapter 3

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

## Chapter 4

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

## Chapter 5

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

## Chapter 6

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

## Chapter 7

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

## Chapter 8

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

## Chapter 9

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

## Chapter 10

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

## Chapter 11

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

## Chapter 12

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

## Chapter 13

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

**6.** In the HUD: ``shardLabel.Text = `💎 \{Format.abbreviate(shards)\}` ``; in the shop buttons: `` `Buy · \{Format.abbreviate(cost)\} 💎` ``. Runs in any Luau:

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

## Chapter 14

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

## Chapter 15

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

## Chapter 16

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

## Chapter 17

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

**7.** Add `PRODUCT_1000_SHARDS` to `Config`, and `grants[Config.PRODUCT_1000_SHARDS] = function(player) PlayerDataService.addShards(player, 1000) return true end` in `MonetizationService`. In the shop, each bundle row reads its price with `PriceCache.get(id, Enum.InfoType.Product)` and shows `` `\{Format.commas(price)\} Robux` ``. If the call fails, `PriceCache.get` returns `nil`: the row shows the bundle without a price ("Buy"), and the purchase prompt Roblox shows on click displays the authoritative price, so the player is never misled.

## Chapter 18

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

## Chapter 19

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

## Chapter 20

**1.** A sample checklist: (1) What problem does it solve that we have now? (2) When was the last release, and are issues answered? (3) What is the licence, and does it allow commercial use? (4) Have we read the code that touches data, purchases, remotes or `require` by id? (5) How big is it, and does it pull in other dependencies? (6) Can we remove it later without rewriting the game? (7) Does it work with our type-checking mode and the new type solver? (8) Is there a test suite? Applying it to a library means reading its repository's README, releases, open issues and source for those answers.

**2.** Migrations must run *before* `Reconcile`. `Reconcile` fills missing fields from the template, so if it ran first, an old save's `coins` field would sit beside a freshly added `shards = 0`, and the version-1 migration (which moves `coins` into `shards`) would then overwrite a zero it should have created, or worse, see `shards` already present and skip. Run `DataSchema`'s migration steps on `profile.Data` based on its `version`, then `Reconcile`, then any final checks.

**3.** In Promise style: wrap `UserOwnsGamePassAsync` in `Promise.new`, chain `:timeout(5)`, `:andThen(function(owns) ownsDouble[player] = owns == true end)`, `:catch(function() ownsDouble[player] = false end)`. For this function it is not clearly better: it is a single call with a simple fallback, and the plain `pcall` version reads just as well. A timeout is the one real gain; promises earn their keep when several async steps combine.

**4.** A Fusion shop has a `Value` for `shards` and one per upgrade level (each updated from player attributes), and for each row a `Computed` producing the button text and colour from those values with `Upgrades.check`, plus an `[OnEvent "Activated"]` handler that calls `BuyUpgrade`. The `refresh` function, the `rows` table of instance references and the attribute-change wiring that calls `refresh` disappear: the interface updates itself when the values change.

**5.** Measure first: the Developer Console's network tab on a full server (data received per second per client), and the MicroProfiler for time spent in remote handling. A library is justified if remotes are a significant share of bandwidth or frame time and the traffic is something the library compresses well (many small, frequent, structured messages). For Shard Rush's handful of small events, the measurement will show nothing worth fixing.

## Chapter 21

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
