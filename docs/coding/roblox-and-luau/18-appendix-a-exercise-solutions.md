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

**4.** For example: (a) it cannot read or write files on the player's device; data stores (Chapter 12) replace local save files. (b) It cannot open arbitrary network connections; `HttpService` lets *servers* call web APIs, and remotes connect your own client and server. (c) It cannot run native code or install drivers; Roblox's engine supplies rendering, physics and input on every device, and `--!native` (Chapter 2) compiles hot Luau to machine code within the sandbox. You might also name custom payment systems (replaced by Robux purchases) or custom accounts (replaced by Roblox accounts).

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

## Chapter 4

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

## Chapter 5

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

## Chapter 6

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

## Chapter 7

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

## Chapter 8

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

## Chapter 9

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

## Chapter 10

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

## Chapter 11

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

## Chapter 12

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

## Chapter 13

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

## Chapter 14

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

## Chapter 15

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

## Chapter 16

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
