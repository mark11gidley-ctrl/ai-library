# Chapter 15: Live operations


Launch is the start of a game's life, not the end. Rift Raiders ships an update every two weeks, runs an event most weekends, tests new features on a slice of players before everyone gets them, and keeps a set of switches that can turn off a broken system in seconds without a new release. Chapter 21 of the first book covered publishing and the basics of running a live game. This chapter is the machinery behind a game that changes every week without breaking: experience configs and feature flags, an event calendar, rolling updates that move players off old servers safely, kill switches, and what to do when something goes wrong at 2 a.m.

## 15.1 What changes, and how

| Change | Mechanism | Speed | Example |
| --- | --- | --- | --- |
| Code and content | A release (Chapter 3) | Days: build, test, publish | A new zone |
| Tuning values | Experience configs | About a minute | Drone health, shop prices |
| Feature exposure | Feature flags in configs | About a minute | New HUD for 10 percent of players |
| Scheduled events | An event calendar in configs | Prepared ahead, switches on by itself | Double loot weekend |
| Emergency off | Kill-switch flags | Seconds to a minute | Disable trading after a duplication report |

The rule from Chapter 2 still holds: live config is for what must change without a release. Everything else stays in code, where it is reviewed and tested.

## 15.2 Experience configs and ConfigService

Roblox's **experience configs** are server-side key-value settings, edited on the Creator Dashboard (or in Studio through **File > Open Configs**), that running servers can read without a restart. Values can be strings, numbers, booleans or JSON objects, and configs can have **conditions** so different players get different values. The facts from the documentation that shape how Rift Raiders uses them:

- `ConfigService:GetConfigAsync()` returns a **snapshot** of the global values. `ConfigService:GetConfigForPlayerAsync(player)` returns a snapshot evaluated for one player, for conditional values and experiments.
- `snapshot:GetValue(key)` reads a value, or `nil` if the key does not exist.
- Snapshots **do not update by themselves**. The `UpdateAvailable` event fires when new values are ready, and `snapshot:Refresh()` loads them. `snapshot:GetValueChangedSignal(key)` fires when a particular key changes after a refresh.
- `ConfigService` works only in server scripts.
- New or edited configs start **staged**, visible only to your team in Studio play sessions, until published. Publishing can be immediate (about 15 seconds to a minute) or gradual over 15 minutes. Every publish has a message and appears in the config history, from which an old value can be restored and republished.
- Limits include up to 1,000 active configs, 100 conditions per game and 20 per key, and string and JSON values up to 100,000 characters.

Rift Raiders wraps `ConfigService` in a small service that decides **when** new values take effect. A value that changes mid-rift (drone health halfway through a fight) is confusing and can be unfair, so gameplay values are refreshed between rifts, while kill switches take effect at once:

```luau
--!strict
-- ServerScriptService/Server/Services/LiveConfig/LiveConfigService (Studio)
local ConfigService = game:GetService("ConfigService")

local LiveConfigService = { name = "LiveConfigService", dependencies = {} }

local snapshot: ConfigSnapshot
local pendingUpdate = false

-- Keys whose changes apply immediately, even mid-rift.
local IMMEDIATE = { killSwitches = true }

function LiveConfigService:init()
	local ok, result = pcall(function()
		return ConfigService:GetConfigAsync()
	end)
	if not ok then
		-- GetConfigAsync errors only if configs failed to load and never loaded
		-- before. Fall back to defaults compiled into the game.
		warn("configs unavailable, using defaults: " .. tostring(result))
		return
	end
	snapshot = result
	snapshot.UpdateAvailable:Connect(function()
		pendingUpdate = true
		-- Apply immediate keys now; the rest waits for applyBetweenRifts.
		snapshot:Refresh()
	end)
end

function LiveConfigService:get(key: string, default: any): any
	if snapshot == nil then
		return default
	end
	local value = snapshot:GetValue(key)
	if value == nil then
		return default
	end
	return value
end

return LiveConfigService
```

The listing above refreshes as soon as an update is available, for simplicity. Rift Raiders' real service keeps two snapshots' worth of values: it refreshes at once, copies only the `IMMEDIATE` keys into the live table, and copies everything else when `RiftService` calls `applyBetweenRifts()`. Every value read from configs is validated with `Check` (Chapter 1), because a typo on the dashboard ("2O" instead of "20") must fall back to the default, not crash a server or make drones invincible.

## 15.3 Feature flags

A **feature flag** decides whether a feature is on for a given player. Rift Raiders keeps its flags in one JSON config value, `flags`, and evaluates them with a pure module:

```luau
--!strict
-- Flags: evaluates feature flags for a player from a config table.
-- A flag can be off, on, on for a percentage of players (stable per player),
-- on for listed user ids, and gated by a minimum server version.
-- The config comes from ConfigService (Chapter 15); this module only decides.
-- Runs in any Luau.
local ChunkSeed = require("./ChunkSeed")

export type Flag = {
	enabled: boolean, -- master switch; false turns the flag off for everyone
	rollout: number?, -- 0 to 100: percentage of players, by stable bucket
	allow: { number }?, -- user ids always on (testers)
	deny: { number }?, -- user ids always off
	minVersion: number?, -- server build number required
	salt: string?, -- change it to reshuffle who is in the rollout
}

local Flags = {}

-- A player's bucket, 0 to 99, for a flag. Stable for the same user and salt;
-- different flags use different salts, so the same 10% of players are not
-- the guinea pigs for every experiment.
function Flags.bucket(userId: number, salt: string): number
	local h = 0
	for i = 1, #salt do
		h = ChunkSeed.mix(bit32.bxor(h, string.byte(salt, i)))
	end
	h = ChunkSeed.mix(bit32.bxor(h, userId % 4294967296))
	h = ChunkSeed.mix(bit32.bxor(h, userId // 4294967296))
	return h % 100
end

function Flags.isOn(flag: Flag?, name: string, userId: number, serverVersion: number): boolean
	if flag == nil or not flag.enabled then
		return false
	end
	if flag.minVersion and serverVersion < flag.minVersion then
		return false
	end
	if flag.deny and table.find(flag.deny, userId) then
		return false
	end
	if flag.allow and table.find(flag.allow, userId) then
		return true
	end
	local rollout = flag.rollout or 100
	return Flags.bucket(userId, flag.salt or name) < rollout
end

return Flags
```

A flag can be:

- **Off for everyone** with `enabled = false`, the master switch.
- **On for a percentage** with `rollout`. Each player falls into a bucket from 0 to 99, computed by hashing their user id with the flag's salt. The bucket never changes, so a player who saw the new HUD yesterday sees it today.
- **On for testers** listed in `allow`, and off for anyone in `deny`.
- **Gated by server version** with `minVersion`, so a flag for a feature that only exists in build 120 cannot switch on in older servers still running build 119.

The bucketing has two properties the tests prove. Growing a rollout from 5 to 25 percent **adds** players without removing anyone, because a player in the first 5 buckets is also in the first 25. And different flags use **different salts**, so their groups are independent: with two flags at 10 percent, about 1 percent of players get both, not 10 percent. Without separate salts, the same unlucky 10 percent would get every experimental feature at once, and any problem would be impossible to attribute.

```luau
local Spec = require("./Spec")
local Flags = require("./Flags")
local EventCalendar = require("./EventCalendar")
local describe, it, expect = Spec.describe, Spec.it, Spec.expect

describe("Flags", function()
	it("rolls out to about the requested share, stably", function()
		local flag = { enabled = true, rollout = 10 }
		local on = 0
		for userId = 1, 100000 do
			if Flags.isOn(flag, "newHud", userId, 100) then on += 1 end
		end
		expect(on / 1000).toBeNear(10, 0.6)
		expect(Flags.isOn(flag, "newHud", 4242, 100)).toBe(Flags.isOn(flag, "newHud", 4242, 100))
	end)
	it("grows the rollout without removing anyone", function()
		local small, big = { enabled = true, rollout = 5 }, { enabled = true, rollout = 25 }
		for userId = 1, 20000 do
			if Flags.isOn(small, "x", userId, 1) then expect(Flags.isOn(big, "x", userId, 1)).toBe(true) end
		end
	end)
	it("picks a different group of players for each flag", function()
		local a, b = { enabled = true, rollout = 10 }, { enabled = true, rollout = 10 }
		local both = 0
		for userId = 1, 100000 do
			if Flags.isOn(a, "flagA", userId, 1) and Flags.isOn(b, "flagB", userId, 1) then both += 1 end
		end
		expect(both / 1000).toBeNear(1, 0.25) -- independent: 10% of 10%
	end)
	it("respects the master switch, version gate and lists", function()
		local flag = { enabled = true, rollout = 0, allow = { 7 }, deny = { 8 }, minVersion = 120 }
		expect(Flags.isOn(flag, "f", 7, 120)).toBe(true)
		expect(Flags.isOn(flag, "f", 7, 119)).toBe(false)
		expect(Flags.isOn({ enabled = true, rollout = 100, deny = { 8 } }, "f", 8, 1)).toBe(false)
		expect(Flags.isOn({ enabled = false, rollout = 100 }, "f", 1, 1)).toBe(false)
		expect(Flags.isOn(nil, "missing", 1, 1)).toBe(false)
	end)
end)

local DAY = 86400
local events = {
	{ id = "weekendLoot", startsAt = 5 * DAY, endsAt = 7 * DAY, priority = 1, modifiers = { lootMultiplier = 2 } },
	{ id = "crystalStorm", startsAt = 6 * DAY, endsAt = 6 * DAY + 3600, priority = 5, modifiers = { lootMultiplier = 3, droneDensity = 1.5 } },
}

describe("EventCalendar", function()
	it("combines overlapping events by priority", function()
		local defaults = { lootMultiplier = 1, droneDensity = 1 }
		expect(EventCalendar.modifiers(events, 4 * DAY, defaults)).toEqual(defaults)
		expect(EventCalendar.modifiers(events, 5 * DAY, defaults)).toEqual({ lootMultiplier = 2, droneDensity = 1 })
		expect(EventCalendar.modifiers(events, 6 * DAY + 60, defaults)).toEqual({ lootMultiplier = 3, droneDensity = 1.5 })
		expect(EventCalendar.modifiers(events, 7 * DAY, defaults)).toEqual(defaults)
	end)
	it("finds the next change", function()
		expect(EventCalendar.nextChange(events, 0)).toBe(5 * DAY)
		expect(EventCalendar.nextChange(events, 6 * DAY)).toBe(6 * DAY + 3600)
		expect(EventCalendar.nextChange(events, 8 * DAY)).toBeNil()
	end)
	it("catches calendar mistakes", function()
		local bad = {
			{ id = "a", startsAt = 10, endsAt = 5, priority = 1, modifiers = {} },
			{ id = "a", startsAt = 1, endsAt = 2, priority = 1, modifiers = { lootMultiplier = 100 } },
		}
		expect(EventCalendar.validate(bad)).toEqual({ "a: ends before it starts", "a: duplicate id", "a: lootMultiplier out of range" })
	end)
end)
Spec.run()
```

All seven tests pass.

Feature flags are also how Rift Raiders ships unfinished work safely: code for a new feature merges to `main` behind a flag that is off, so it never needs a long-lived branch. Flags are removed once a feature is fully launched, because every flag doubles the number of ways the game can behave; the team reviews old flags each month.

Experience configs also support conditional values evaluated per player, which can express percentage rollouts on Roblox's side. Rift Raiders keeps its own bucketing for flags because the same function is used in tests, in analytics to label which group a player was in (Chapter 16), and on the client to explain to support staff why one player sees something another does not.

## 15.4 An event calendar

Events are scheduled data: start time, end time, priority and the settings they change. They are published in configs days ahead and switch on by themselves:

```luau
--!strict
-- EventCalendar: which live events are active at a given time, and what is
-- coming next. Times are Unix seconds (UTC). When events overlap and both
-- change the same setting, the higher priority wins.
-- Runs in any Luau.

export type Event = {
	id: string,
	startsAt: number,
	endsAt: number,
	priority: number,
	modifiers: { [string]: number }, -- e.g. { lootMultiplier = 2 }
}

local EventCalendar = {}

function EventCalendar.active(events: { Event }, now: number): { Event }
	local out = {}
	for _, e in events do
		if e.startsAt <= now and now < e.endsAt then
			table.insert(out, e)
		end
	end
	table.sort(out, function(a, b)
		if a.priority ~= b.priority then
			return a.priority > b.priority
		end
		return a.id < b.id
	end)
	return out
end

-- Combined modifiers at `now`: each setting from the highest-priority
-- active event that sets it; defaults otherwise.
function EventCalendar.modifiers(events: { Event }, now: number, defaults: { [string]: number }): { [string]: number }
	local out = table.clone(defaults)
	local decided: { [string]: boolean } = {}
	for _, e in EventCalendar.active(events, now) do
		for key, value in e.modifiers do
			if not decided[key] then
				out[key] = value
				decided[key] = true
			end
		end
	end
	return out
end

-- The next moment the active set changes, after `now` (nil if never).
function EventCalendar.nextChange(events: { Event }, now: number): number?
	local best: number? = nil
	for _, e in events do
		for _, t in { e.startsAt, e.endsAt } do
			if t > now and (best == nil or t < best) then
				best = t
			end
		end
	end
	return best
end

-- Checks a calendar for mistakes before it is published.
function EventCalendar.validate(events: { Event }): { string }
	local problems = {}
	local ids = {}
	for _, e in events do
		if e.endsAt <= e.startsAt then
			table.insert(problems, e.id .. ": ends before it starts")
		end
		if ids[e.id] then
			table.insert(problems, e.id .. ": duplicate id")
		end
		ids[e.id] = true
		for key, value in e.modifiers do
			if value ~= value or value < 0 or value > 10 then
				table.insert(problems, e.id .. ": " .. key .. " out of range")
			end
		end
	end
	return problems
end

return EventCalendar
```

When events overlap, the higher priority wins **per setting**: the weekend's double loot gives way to a one-hour crystal storm's triple loot, and returns afterwards. `nextChange` tells the server when to recheck, so it does not poll every frame. `validate` runs in a CI check against the calendar before it is published, catching an event that ends before it starts, a duplicated id or a multiplier of 100 typed instead of 1.00.

All times are UTC Unix seconds. Events that should start "at 6 p.m. in every time zone" are a trap: they start 24 times, and players in some regions get more event time than others. Rift Raiders starts events at one global time and shows each player the local time in their own time zone.

## 15.5 Rolling updates and soft shutdowns

When a new version is published, existing servers keep running the old code until they close; new servers start with the new code. For a while both run side by side. That matters in three ways:

1. **Data compatibility.** New code must read data written by old code, and old code must refuse data written in a newer schema (Chapter 9). Never ship a release that writes data the previous release cannot safely read without the refusal rule in place.
2. **Remote compatibility.** Within one server, client and server code always match, because clients join a server and receive its version. Across servers, messages (`MessagingService`, memory store values) can travel between old and new versions; version every cross-server message format, and accept the previous version for at least one release.
3. **Moving players over.** Old servers can be left to empty naturally, which may take hours, or closed with a **soft shutdown**: tell players a short update is happening, teleport them to a temporary reserved server, and then bring them back into new servers, keeping squads together.

A soft shutdown runs in `BindToClose`, which the engine calls when the server is told to shut down (for example from the Creator Dashboard's "shut down all servers" for the old version):

```luau
--!strict
-- ServerScriptService/Server/SoftShutdown (Studio)
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local TeleportService = game:GetService("TeleportService")

game:BindToClose(function()
	if RunService:IsStudio() or #Players:GetPlayers() == 0 then
		return
	end
	-- Profiles are released by ProfileService's own BindToClose (Chapter 9).
	local options = Instance.new("TeleportOptions")
	options.ShouldReserveServer = true
	options:SetTeleportData({ reason = "update" })
	local ok, err = pcall(function()
		TeleportService:TeleportAsync(game.PlaceId, Players:GetPlayers(), options)
	end)
	if not ok then
		warn("soft shutdown teleport failed: " .. tostring(err))
	end
	task.wait(10) -- give teleports time before the server closes
end)
```

The reserved server runs the new version, sees `reason = "update"` in the joining players' teleport data, shows a "Back in a moment" screen and teleports them on to normal servers. Wait for profiles to save before teleporting where your data layer allows it, so a player never arrives on a new server while their profile is still locked by the old one; the retry loop in Chapter 9's `onPlayerAdded` covers the gap if they do.

## 15.6 Kill switches

A kill switch is a flag, read on every use, that turns off one risky system. Rift Raiders has kill switches for trading, the shop, crafting, cross-server parties, the weekly challenge and each new feature in its first month. When support sees reports of duplicated items at 2 a.m., the on-call developer flips `killSwitches.trading` on the dashboard, and within a minute every server refuses new trades with a friendly message. That stops the damage while the bug is found; the audit log (Chapter 9) then finds every affected item.

Rules for kill switches:

- **Checked at the point of action**, on the server, every time: "can this trade start?", not once at boot.
- **Fail safe**: if configs cannot be read, assume the last known value, not "off".
- **Tested**: a test flips each switch and checks the feature refuses cleanly. A kill switch nobody has tried is a guess.

## 15.7 When things go wrong

Rift Raiders' incident routine is short and written down before it is needed:

1. **Stop the damage.** Kill switch, or roll back. Rolling back means publishing the previous build from CI (a tagged build is one command), not fixing forward under pressure.
2. **Tell players.** A short message in-game and on the community channels: what is affected, that it is being fixed, and that items will be restored if they were lost.
3. **Find the cause** with logs, the audit log and the analytics dashboards (Chapter 16).
4. **Repair data** with tested scripts: restore profiles from versions (Chapter 9), remove duplicated items found by the duplicate detector.
5. **Write it up** within a week: what happened, why the tests did not catch it, and what changes (a new test, a new alert, a new kill switch). The aim is learning, not blame.

Alerts make step 1 fast. Rift Raiders' servers report error counts, heartbeat rate, data store failure rate and economy totals to an external monitoring service once a minute through `HttpService`. An alert fires when errors double compared with the same hour last week, or when currency created per hour jumps far above normal, which is the signature of a duplication or reward bug.

## 15.8 Moderation and community

A live game is also a community. Requirements and good practice:

- **Text from players** is always filtered through `TextService` before other players see it, including names of things players create (Chapter 21 of the first book).
- **Reports** from players go to a moderation queue with evidence (chat lines, positions, recent actions), not straight to automatic bans.
- **Bans** use `Players:BanAsync` with a clear display reason and a private reason recording the evidence (Chapter 7). Keep an appeal route.
- **Policy differences by region and age** are handled with `PolicyService:GetPolicyInfoForPlayerAsync`, which reports, for example, whether paid random items or certain social links are allowed for that player. Check it before showing those features.
- **Communication** in a regular, predictable rhythm: patch notes for every release, an events calendar players can see, honest messages when something breaks.

## 15.9 Common mistakes

| Mistake | What goes wrong | Fix |
| --- | --- | --- |
| Gameplay values changing mid-rift | Confusing, unfair fights | Apply tuning between rifts; only kill switches apply at once |
| Unvalidated config values | A typo crashes servers or breaks balance | Validate with `Check`; fall back to defaults |
| The same rollout group for every flag | A few players get every experiment; problems cannot be attributed | A salt per flag |
| Flags that never get removed | Exponential combinations of behaviour | Remove flags after full launch; monthly review |
| Events scheduled in local time | Different event lengths per region | One UTC start; show local times |
| New code writing data old servers cannot read | Data loss during rolling updates | Refuse newer schemas; compatible formats for one release |
| Kill switches checked only at boot | Flipping them does nothing until restart | Check at each action |
| Fixing forward during an incident | New bugs on top of old ones | Kill switch or roll back first |

## Exercises

1. **Validate config values.** Write a `Check`-based validator for a `tuning` config value `{ droneHealth: number (50 to 5000), lootMultiplier: number (0 to 5), riftMinutes: integer (5 to 30) }` that returns the validated table or the defaults, and logs which key was bad.
2. **Staged rollout plan.** Write `rolloutAt(startTime, now)` returning the rollout percentage for a plan of 1 percent for a day, 10 percent for two days, 50 percent for two days, then 100 percent. Combine it with `Flags.isOn` and test a player in bucket 7 at several times.
3. **Countdown text.** Write `describeNextChange(events, now)` returning text such as "Crystal Storm starts in 2h 05m" or "Double Loot ends in 14m", choosing the soonest change. Test it at three times.
4. **Kill switch test.** Write a pure `TradeGate.canStart(killSwitches, flags, userIds, version)` and tests showing that the kill switch overrides everything, including testers on the allow list.
5. **Message versioning.** A cross-server invite message changes from `{ squad, from }` to `{ v = 2, squadId, fromUserId, expiresAt }`. Write a `decodeInvite(message)` that accepts both formats and rejects anything else, and explain when the version 1 branch can be deleted.
