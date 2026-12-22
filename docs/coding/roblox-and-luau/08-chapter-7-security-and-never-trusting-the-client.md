# Chapter 7: Security and never trusting the client


Some players will cheat. On Roblox they do it with *exploits*: programs that inject code into the Roblox client and run it with the client's full powers. You cannot stop exploits from running. You can make them pointless, by writing a server that only accepts requests a legitimate player could make. This chapter shows how, and adds the defences to Shard Rush.

## 7.1 What an exploiter can and cannot do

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

## 7.2 The four questions for every remote

For every `OnServerEvent` and `OnServerInvoke` handler, answer four questions in code, in this order:

1. **Type.** Is every argument the type I expect? A number that is a real, finite number; a string of sane length; an enum value from my list?
2. **Range.** Is it within allowed bounds? A slot index between 1 and 8, not 9 or -1 or 1.5.
3. **Possibility.** Could this player legitimately do this now? Do they own the item, stand near the shop, have enough shards, is the round running, is the target alive and in range?
4. **Rate.** Are they asking more often than a human could?

If any answer is no, ignore the request (or return a refusal). Do not kick on a single failure: lag and bugs make honest players fail checks too. Log it, and act only on repeated, clear evidence.

## 7.3 Validating types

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

## 7.4 Rate limiting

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

## 7.5 Shard Rush: a safe shop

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

## 7.6 Movement sanity checks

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

## 7.7 Hits, damage and reported aims

Combat is the hardest case, because aim is something only the client knows. The standard approach:

1. The client fires a weapon, shows the effect at once, and sends the server what it aimed at: the origin and direction, or the target it believes it hit.
2. The server checks that the weapon is equipped and off cooldown, that the origin is near the character's head, that the target is alive and within the weapon's range, and that nothing solid lies between them (its own raycast, Chapter 8).
3. Only then does the server apply damage.

The client's effect may occasionally show a hit the server refuses. That small mismatch is the price of not letting clients decide damage.

## 7.8 Secrets and other leaks

- **Never put secrets in replicated places.** API keys, webhook URLs, admin user lists and moderation thresholds belong on the server. For keys used with `HttpService`, use the experience's secrets store (`HttpService:GetSecret`), configured in the Creator Hub, rather than a string in a script.
- **Never trust client-side checks.** A client script that hides the admin panel from non-admins does not protect the panel's remotes. Check permissions in the server handler.
- **Watch for backdoors.** Free models can contain scripts that `require` a module by asset ID, giving someone else control of your servers. Keep `LoadStringEnabled` off, search your place for `require(` with a number, and audit plugins.
- **Filter user text.** Any text one player writes that others will see (pet names, signs, custom messages) must go through `TextService:FilterStringAsync` on the server before display. Roblox's chat filters its own messages; your text features are your job. Chapter 16 shows the code.

## 7.9 Shard Rush: wiring the defences

Add `MovementGuard` and `ShopService` to `ServerScriptService/Services`, and put `Validate` and `RateLimiter` in `ReplicatedStorage/Shared` (they are harmless for clients to read, and the client can use `Validate` for friendly input checks). The pickup loop from Chapter 6 already uses server positions; with the movement guard correcting teleports, a cheater who teleports onto a shard is snapped back before the next pickup check most of the time. Tighten this further by having `ShardService` skip players whose `MovementGuard` track has recent strikes. That is Exercise 3.

## Exercises

1. Write a server handler for a remote `EquipSkin(skinName)` where players may equip only skins they own (`profile.ownedSkins` is a set of names). Apply all four questions from section 7.2.
2. A handler checks `if typeof(position) ~= "Vector3" then return end` and then uses `position` as a spawn point for a player's pet. What is still missing?
3. Add a function `MovementGuard.isSuspicious(player): boolean` that returns true if the player has two or more strikes, and use it in `ShardService` to skip collection for suspicious players.
4. Find the bug: a `TradeService` checks that both players own the traded items, then calls `DataStore:UpdateAsync` to save, then removes the items from one inventory and adds them to the other. Explain the exploit and fix it.
5. List what an exploiter could do with a `RemoteFunction` the server uses to ask clients "what is your graphics quality?" with `InvokeClient`, and redesign it.
