# Chapter 15: Saving data with DataStores


Players forgive a lot, but never lost progress. This chapter covers Roblox's persistent storage, the data store service, and the techniques that keep saved data correct when servers crash, players hop between servers, and requests fail: retries, `UpdateAsync`, session locking, schema versions and budgets. Then it builds Shard Rush's `PlayerDataService`.

## 15.1 Data stores in brief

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

## 15.2 SetAsync versus UpdateAsync

`SetAsync` writes blindly. If two servers write the same key, the last one wins, and the other's change is lost. `UpdateAsync` reads the latest value, passes it to your function and writes what your function returns; if the key changed in the meantime, Roblox runs your function again with the newer value. That makes `UpdateAsync` the right call for player data: it lets you inspect what is stored before you overwrite it.

The callback rules:

- It receives `(currentValue, keyInfo)` and returns `(newValue, userIds?, metadata?)`.
- Returning `nil` cancels the write. This is how you refuse to overwrite data you should not.
- It must not yield (no `task.wait`, no other `Async` calls).
- It may run more than once, so it must not have side effects other than computing the new value and recording results in local variables.
- Pass `userIds` (and metadata, if you use it) on every write, or the stored ones are cleared.

The `userIds` list associates a key with players, which matters for privacy law: when Roblox forwards a player's request to erase their data, you can find their keys. Section 12.8 covers it.

## 15.3 The life of a player profile

The standard pattern holds each player's data in memory while they play:

1. **Load** the profile when the player joins. Until it has loaded, refuse anything that changes it (the shop's "Your data is still loading" reply in Chapter 9).
2. **Change** the in-memory table during play. No data store calls when a shard is collected; that would burn the budget in seconds.
3. **Autosave** every minute or two, so a crash loses little.
4. **Save** when the player leaves (`PlayerRemoving`).
5. **Save everyone** when the server shuts down. `game:BindToClose(callback)` runs before shutdown and gives you up to 30 seconds.

If loading fails, do not let the player play on default data. When they leave, your code would save the defaults over their real progress. Retry a few times, then kick them with a message asking them to rejoin. Losing one session is better than losing their save.

## 15.4 Session locking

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

## 15.5 Versioned schemas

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

## 15.6 Shard Rush: PlayerDataService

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

## 15.7 Leaderboards with ordered data stores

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

## 15.8 Other storage tools

- **Versioning and recovery.** Standard data stores keep previous versions of each key for a period. `store:ListVersionsAsync(key)` and `store:GetVersionAsync(key, version)` let you restore a player's profile after a bug or a cheat. Write yourself a small admin tool to do this before you need it.
- **Right to erasure.** Roblox forwards data-deletion requests under laws such as the GDPR. When you receive one for a user id, remove their keys (`RemoveAsync`) from every store. Passing `userIds` on writes makes their keys findable.
- **Cache.** `GetAsync` results are cached on the server for a few seconds. Use `UpdateAsync` when you need the latest value; it is never served from cache.
- **MemoryStoreService** holds short-lived data shared by all servers: sorted maps (live cross-server leaderboards), queues (matchmaking) and hash maps. Entries expire after at most 45 days, it is much faster than data stores, and it is the right tool for "what is happening across my game right now". It is not for permanent progress.
- **Limits and errors.** The data store error code page on create.roblox.com lists every code; codes in the 300s mean you exceeded the request queue. If you see them, you are saving too often.

## 15.9 Shard Rush: daily rewards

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

## 15.10 Practising failure

Data code is only trustworthy if you have seen it fail safely. Before launch, rehearse:

- **Data stores down.** Make `tryLoad` fail on purpose (a temporary `error("test")` at its top). Does the player get kicked with a friendly message after the retries, rather than playing on default data?
- **Server crash mid-session.** In a live test server, use the Creator Hub to shut down servers while you play. Rejoin: how much progress was lost? It should be at most one autosave interval.
- **Fast server hop.** Leave and immediately join another server (or teleport between places). Does the new server wait for the lock and load your latest data?
- **Corrupt value.** In Studio, set your shards to `0/0` with the command bar and leave. Did `isSaveable` refuse to save, and does the old good save load next time?
- **Future version.** Save a profile with `version = 99` (in a test store). Does the server refuse to load it, instead of overwriting it?

Write down what happened each time. These drills find the bugs that otherwise surface as angry messages from players who lost a week of progress.

## 15.11 Common mistakes

- **`SetAsync` for player data.** Use `UpdateAsync` so you can check what is stored before you overwrite it.
- **Saving on every change.** Batch changes in memory; save on a timer, on leave and at shutdown.
- **Playing on default data after a failed load.** The player's next save destroys their real progress.
- **No session lock.** Fast server hops lose or duplicate progress.
- **Storing Roblox types.** `Vector3`, `Color3` and instances are not JSON; convert to plain tables.
- **Keys from names.** Usernames change; key by `UserId`.
- **Studio writing to live data.** Use a separate test place, or ProfileStore's mock (Chapter 20).
- **Forgetting `BindToClose`.** Every update shuts servers down; without it, the last minute of play on each server is lost.

## Exercises

1. Add a `TotalCollected` attribute to `PlayerDataService.publish` so `LeaderboardService` can read it, and explain why reading it from the attribute in `PlayerRemoving` is safe.
2. `profile.receipts` grows forever as a player buys developer products. Change the schema (version 4) so receipts store `{ [purchaseId]: timestamp }`, and prune entries older than 30 days when the profile loads. Write the migration and a test for it.
3. Write an admin command handler (server only, for your own `UserId`) that restores a player's profile to the version saved before a given time, using `ListVersionsAsync` and `GetVersionAsync`. Why must the player be offline when you do this?
4. In `onPlayerRemoving`, what would happen if the code did not wait for `session.saving`? Construct the sequence of events that loses data.
5. Explain why the shop must not call a data store when a player buys an upgrade, and what the player loses if the server crashes one minute after the purchase. How would you shorten that window without blowing the budget?
6. Add the `daily` field to `DataSchema` as version 4 (or the next free version): update `default`, write the migration, and add a test showing an old save gains `daily = { lastClaimDay = nil, streak = 0 }`.
7. Build the daily reward window on the client: a button that is visible and glowing when `DailyReady` is true, which calls `ClaimDaily` and shows the result with the toast from Chapter 13. When not ready, show "Next reward in H:MM:SS". How does the client know how long to wait without trusting its own clock?
8. Run the "corrupt value" drill from section 15.10 in your head against the code in section 15.6: trace exactly which function stops the corrupt save, and what the player has after rejoining.
