# Chapter 17: Capstone: shipping Rift Raiders


Sixteen chapters built Rift Raiders one system at a time. This chapter puts them together: a map of what was built and where, the boot graph of every service, an end-to-end test that plays a whole rift without Studio, the release process from a merged pull request to every server running the new build, and the checklist the team goes through before a launch. It finishes with where to go next.

## 17.1 What was built

| System | Chapter | Core modules (tested in open-source Luau) | Roblox-side pieces (Studio) |
| --- | --- | --- | --- |
| Types and validation | 1 | `Check`, `Result` | Remote handlers that validate every argument |
| Architecture | 2 | `Loader`, `Scope` | `ServerMain`, services with `init`/`start` |
| Toolchain | 3 | | Rokit, Rojo, Wally, StyLua, Selene, luau-lsp, CI, Open Cloud publishing |
| Testing | 4 | `Spec`, `Property`, `Rng` | Jest-Lua in Studio, Open Cloud Luau execution in CI |
| Entities | 5 | `World`, `DroneSystems` | `BulkMoveTo` from the ECS to parts |
| Networking | 6 | `Codec`, `Snapshot`, `SpatialHash` | `UnreliableRemoteEvent`, buffers |
| Security | 7 | `MovementValidator`, `HitValidator`, `KeyedMutex` | Server authority settings, `BanAsync` |
| Prediction | 8 | `Movement`, `Prediction`, `Interpolator`, `ClockSync` | Client controller, `GetServerTimeNow` |
| Data | 9 | `ProfileStore`, `Migrations`, `TradeLedger` | DataStore adapter, `BindToClose` |
| Cross-server | 10 | `Matchmaker`, `Lease`, `Envelope` | MemoryStore, MessagingService, reserved servers |
| Performance | 11 | `Bench`, `TimeSlicer`, `Pool` | MicroProfiler, streaming |
| Parallel Luau | 12 | `Partition`, `ChunkSeed` | Actors, `ConnectParallel`, `SharedTable` |
| UI | 13 | `Store`, `Reactive`, `Virtualize` | React-lua or Fusion components |
| Procedural generation | 14 | `RiftLayout`, `Loot`, `Poisson` | Building rooms and terrain from the layout |
| Live operations | 15 | `Flags`, `EventCalendar` | `ConfigService`, soft shutdown, kill switches |
| Analytics and economy | 16 | `Telemetry`, `ABTest`, `EconomySim` | `AnalyticsService`, subscriptions |
| Capstone | 17 | `Manifest`, `RiftSim` | Release pipeline |

The left-hand columns are the part of the game that can be proved correct on any machine in seconds. The right-hand columns are thin: they move data between those modules and the engine. That split, functional core and imperative shell from Chapter 2, is the single most useful idea in this book. Everything that could be pure was made pure, and so it could be tested.

## 17.2 The boot graph

Every server service and its dependencies, as one data module:

```luau
--!strict
-- Manifest: every server service in Rift Raiders and what it depends on.
-- The boot script feeds the real modules to Loader in this shape; the
-- capstone test checks the graph has no cycles and boots in a sane order.
-- Runs in any Luau.
local Manifest = {
	{ name = "LiveConfigService", dependencies = {} }, -- Chapter 15
	{ name = "TelemetryService", dependencies = {} }, -- Chapter 16
	{ name = "ProfileService", dependencies = { "TelemetryService" } }, -- Chapter 9
	{ name = "SubscriptionService", dependencies = {} }, -- Chapter 16
	{ name = "InventoryService", dependencies = { "ProfileService", "TelemetryService" } }, -- Chapter 2
	{ name = "TradeService", dependencies = { "InventoryService", "ProfileService", "LiveConfigService" } }, -- Chapter 9
	{ name = "MovementService", dependencies = {} }, -- Chapter 7
	{ name = "HitService", dependencies = { "MovementService" } }, -- Chapter 7
	{ name = "SnapshotService", dependencies = {} }, -- Chapter 6
	{ name = "RiftService", dependencies = { "InventoryService", "SnapshotService", "HitService", "LiveConfigService", "TelemetryService" } }, -- Chapters 5, 14
	{ name = "QuestService", dependencies = { "RiftService" } }, -- Chapter 2
	{ name = "PartyService", dependencies = { "ProfileService" } }, -- Chapter 10
	{ name = "MatchmakerService", dependencies = { "PartyService", "LiveConfigService" } }, -- Chapter 10
	{ name = "ShopService", dependencies = { "InventoryService", "SubscriptionService", "LiveConfigService", "TelemetryService" } }, -- Chapter 16
}

return Manifest
```

`ServerMain` from Chapter 2 boots whatever service modules it finds. The manifest adds a check that the graph is what the team thinks it is: the capstone test sorts it with `Loader.sort` and checks that every service comes after its dependencies. A pull request that adds a dependency from `ProfileService` back to `ShopService` fails CI with the cycle printed, instead of failing on a live server. In the real project a second test compares the manifest with the `dependencies` declared in each service module (read from the Rojo source tree by a Lune script), so the two can never drift apart.

Reading the graph also shows the design. `TelemetryService`, `LiveConfigService` and `SubscriptionService` depend on nothing, so they can never be the reason something else fails to start. `RiftService` depends on five services, which marks it as the place where a bug does the most damage; it also has the most tests.

## 17.3 A whole rift in one test

Unit tests prove each part. An **end-to-end test** proves the parts fit. `RiftSim` plays a rift with no Studio and no engine: it generates the layout with `RiftLayout`, spawns drones in every room into a `World`, lets a squad fight through them while the real `DroneSystems` run at 30 ticks a second, rolls `Loot` for each kill, and encodes the 20 Hz `Snapshot`s the clients would receive:

```luau
--!strict
-- RiftSim: one whole rift, headless. Generates the layout, spawns drones in
-- each room, lets the squad fight through them with the real drone systems,
-- rolls loot for each kill, encodes the network snapshots the clients would
-- receive, and returns a report. Used by the end-to-end test (Chapter 17).
-- Runs in any Luau.
local Rng = require("./Rng")
local World = require("./World")
local Systems = require("./DroneSystems")
local RiftLayout = require("./RiftLayout")
local Loot = require("./Loot")
local Snapshot = require("./Snapshot")

export type Options = {
	layout: RiftLayout.Options,
	squad: number, -- players in the rift
	dronesPerRoom: number,
	playerDps: number, -- damage per second against the nearest drone in range
	range: number, -- studs
	playerSpeed: number, -- studs per second between rooms
	timeLimit: number, -- seconds
	coinsPerKill: number,
	loot: Loot.Tables,
	-- Used by the exercises:
	followGraph: boolean?, -- walk room by room along corridors instead of straight lines
	wander: boolean?, -- sleeping drones drift around their room
	interest: number?, -- send each client only drones within this many studs
}

export type Report = {
	rooms: number,
	drones: number,
	kills: number,
	seconds: number,
	cleared: boolean,
	coinsEach: number,
	drops: { [string]: number },
	fullBytes: number, -- first snapshot (largest over clients)
	deltaBytes: number, -- average of the rest per client, sent at 20 Hz
}

local RiftSim = {}

local TICK = 1 / 30

function RiftSim.run(seed: number, o: Options): Report
	local rng = Rng.new(seed)
	local layout = RiftLayout.generate(seed, o.layout)
	local w = World.new()
	local c = {
		Position = w:component("Position"), Velocity = w:component("Velocity"),
		Target = w:component("Target"), Speed = w:component("Speed"),
		Health = w:component("Health"), Lifetime = w:component("Lifetime"),
		Dead = w:component("Dead"),
	}
	local Drone = w:component("Drone")
	local RoomId = w:component("RoomId")

	local function center(room: RiftLayout.Room): vector
		return vector.create(room.x + room.w / 2, 0, room.z + room.d / 2)
	end
	local start = center(layout.rooms[layout.spawn])
	local players = {}
	local route: { [number]: { room: number, path: { number } } } = {}
	for i = 1, o.squad do
		local p = w:entity()
		w:set(p, c.Position, start + vector.create(i * 2, 0, 0))
		table.insert(players, p)
		route[p] = { room = layout.spawn, path = {} }
	end
	local adjacency: { [number]: { number } } = {}
	for _, e in layout.edges do
		adjacency[e[1]] = adjacency[e[1]] or {}
		adjacency[e[2]] = adjacency[e[2]] or {}
		table.insert(adjacency[e[1]], e[2])
		table.insert(adjacency[e[2]], e[1])
	end
	local alivePerRoom: { [number]: number } = {}
	-- Rooms to walk through, from `from` to the nearest room with drones left.
	local function pathToNearestDrones(from: number): { number }
		local previous: { [number]: number } = { [from] = from }
		local queue, head = { from }, 1
		while head <= #queue do
			local r = queue[head]
			head += 1
			if (alivePerRoom[r] or 0) > 0 then
				local path = {}
				while r ~= from do
					table.insert(path, 1, r)
					r = previous[r]
				end
				return path
			end
			local neighbours = table.clone(adjacency[r] or {})
			table.sort(neighbours)
			for _, n in neighbours do
				if previous[n] == nil then
					previous[n] = r
					table.insert(queue, n)
				end
			end
		end
		return {}
	end
	local wanderDir: { [number]: vector } = {}
	local drones = 0
	for _, room in layout.rooms do
		if room.id ~= layout.spawn then
			for _ = 1, o.dronesPerRoom do
				local d = w:entity()
				local pos = vector.create(room.x + rng:next() * room.w, 0, room.z + rng:next() * room.d)
				w:set(d, c.Position, pos)
				w:set(d, c.Velocity, vector.zero)
				w:set(d, c.Speed, 0) -- idle until a player comes near
				w:set(d, c.Target, players[rng:int(1, #players)])
				w:set(d, c.Health, 60)
				w:set(d, Drone, true)
				w:set(d, RoomId, room.id)
				alivePerRoom[room.id] = (alivePerRoom[room.id] or 0) + 1
				drones += 1
			end
		end
	end

	local kills, coins, drops = 0, 0, {}
	local time = 0
	local fullBytes, deltaTotal, deltaCount = 0, 0, 0
	local baselines: { [number]: Snapshot.State } = {}
	local sequence = 0
	local sendTimer = 0

	while time < o.timeLimit and w:size(Drone) > 0 do
		-- Players: shoot the nearest drone in range, else walk to the nearest drone.
		for _, p in players do
			local pos = w:get(p, c.Position)
			local nearest, nearestDistance = nil, math.huge
			for e, _ in w:query(Drone):without(c.Dead):iter() do
				if w:get(e, c.Health) <= 0 then
					continue -- already destroyed this tick by a squadmate
				end
				local distance = vector.magnitude(w:get(e, c.Position) - pos)
				if distance < nearestDistance then
					nearest, nearestDistance = e, distance
				end
			end
			if nearest then
				if nearestDistance <= o.range then
					w:set(nearest, c.Speed, 8) -- woken drones chase
					local health = w:get(nearest, c.Health) - o.playerDps * TICK
					w:set(nearest, c.Health, health)
					if health <= 0 then
						local room = w:get(nearest, RoomId)
						alivePerRoom[room] -= 1
						kills += 1
						coins += o.coinsPerKill
						local drop = Loot.roll(o.loot, "drone", rng)
						drops[drop.item] = (drops[drop.item] or 0) + drop.count
					end
				elseif o.followGraph then
					local r = route[p]
					if #r.path == 0 then
						r.path = pathToNearestDrones(r.room)
					end
					local nextRoom = r.path[1]
					if nextRoom then
						local goal = center(layout.rooms[nextRoom])
						local offset = goal - pos
						local distance = vector.magnitude(offset)
						if distance <= o.playerSpeed * TICK then
							w:set(p, c.Position, goal)
							r.room = nextRoom
							table.remove(r.path, 1)
						else
							w:set(p, c.Position, pos + offset / distance * o.playerSpeed * TICK)
						end
					end
				else
					local step = math.min(o.playerSpeed * TICK, nearestDistance - o.range * 0.9)
					local dir = (w:get(nearest, c.Position) - pos) / nearestDistance
					w:set(p, c.Position, pos + dir * step)
				end
			end
		end
		if o.wander then
			for e, speed in w:query(c.Speed):iter() do
				if speed == 0 then
					local dir = wanderDir[e]
					if dir == nil or rng:next() < TICK / 2 then
						local angle = rng:next() * 2 * math.pi
						dir = vector.create(math.cos(angle), 0, math.sin(angle)) * 2
						wanderDir[e] = dir
					end
					local room = layout.rooms[w:get(e, RoomId)]
					local pos = w:get(e, c.Position) + dir * TICK
					w:set(e, c.Position, vector.create(
						math.clamp(pos.x, room.x, room.x + room.w), 0, math.clamp(pos.z, room.z, room.z + room.d)))
				end
			end
		end
		for _, system in Systems.order do
			system(w, c, TICK)
		end
		-- Network: 20 Hz snapshots of the drones, deltas against the last one.
		sendTimer += TICK
		if sendTimer >= 0.05 then
			sendTimer -= 0.05
			sequence += 1
			-- Without interest management every client gets the same stream,
			-- so one encode stands for all of them.
			local clients = if o.interest then players else { players[1] }
			for _, client in clients do
				local eye = w:get(client, c.Position)
				local state: Snapshot.State = {}
				for e in w:query(Drone):iter() do
					local pos = w:get(e, c.Position)
					if o.interest == nil or vector.magnitude(pos - eye) <= o.interest then
						state[e] = Snapshot.quantize({ kind = 1, x = pos.x, y = pos.y, z = pos.z, health = w:get(e, c.Health) })
					end
				end
				local baseline = baselines[client]
				local buf = Snapshot.encode(sequence, state, baseline, if baseline then sequence - 1 else nil)
				if baseline == nil then
					fullBytes = math.max(fullBytes, buffer.len(buf))
				else
					deltaTotal += buffer.len(buf)
					deltaCount += 1
				end
				baselines[client] = state
			end
		end
		time += TICK
	end

	return {
		rooms = #layout.rooms,
		drones = drones,
		kills = kills,
		seconds = math.floor(time * 10 + 0.5) / 10,
		cleared = w:size(Drone) == 0,
		coinsEach = coins // o.squad,
		drops = drops,
		fullBytes = fullBytes,
		deltaBytes = if deltaCount > 0 then math.floor(deltaTotal / deltaCount + 0.5) else 0,
	}
end

-- Grants a finished rift's rewards to a profile exactly once. The rift id is
-- remembered (the last 50), so a retried grant after a crash does nothing.
function RiftSim.claim(data: any, riftId: string, coins: number, drops: { [string]: number }): boolean
	data.rifts = data.rifts or {}
	if table.find(data.rifts, riftId) then
		return false
	end
	data.coins += coins
	for item, count in drops do
		data.items[item] = (data.items[item] or 0) + count
	end
	table.insert(data.rifts, riftId)
	if #data.rifts > 50 then
		table.remove(data.rifts, 1)
	end
	return true
end

return RiftSim
```

The squad's behaviour is deliberately simple (walk to the nearest drone, shoot it when in range), because the test is about the systems, not about bot intelligence. The three options at the end of `Options` (`followGraph`, `wander` and `interest`) are off by default and are used by Exercises 17.2 and 17.3. `RiftSim.claim` grants the rewards to a profile's data exactly once, remembering the last 50 rift ids, the same idempotency pattern as purchase receipts.

The tests:

```luau
local Spec = require("./Spec")
local RiftSim = require("./RiftSim")
local Manifest = require("./Manifest")
local Loader = require("./Loader")
local ProfileStore = require("./ProfileStore")
local FakeDataStore = require("./FakeDataStore")
local Telemetry = require("./Telemetry")
local describe, it, expect = Spec.describe, Spec.it, Spec.expect

local OPTIONS = {
	layout = { size = 400, rooms = 18, minRoom = 20, maxRoom = 50, gap = 8, loopChance = 0.25 },
	squad = 4, dronesPerRoom = 3, playerDps = 40, range = 30, playerSpeed = 16, timeLimit = 600, coinsPerKill = 10,
	loot = {
		drone = {
			{ weight = 80, item = "Scrap", min = 1, max = 3 },
			{ weight = 18, item = "Crystal" },
			{ weight = 2, item = "RiftCore" },
		},
	},
}

local function fakeClock(t)
	local clock = {}
	function clock.now() return t end
	function clock.advance(s) t += s end
	return clock
end

local function storeOptions()
	return {
		template = function() return { coins = 0, items = {}, pending = {}, locked = {}, applied = {} } end,
		migrations = {
			function(d) return { coins = d.coins, items = {} } end,
			function(d) return { coins = d.coins, items = d.items, pending = {}, locked = {}, applied = {} } end,
		},
		staleAfter = 1800, retries = 3, sleep = function() end,
	}
end

describe("Boot order", function()
	it("the whole manifest sorts with no cycles and dependencies first", function()
		local order = Loader.sort(Manifest)
		local position = {}
		for i, s in order do position[s.name] = i end
		for _, s in Manifest do
			for _, dep in s.dependencies do
				expect(position[dep] < position[s.name]).toBe(true)
			end
		end
		local names = {}
		for _, s in order do table.insert(names, s.name) end
		print("    " .. table.concat(names, ", "))
		expect(#order).toBe(#Manifest)
	end)
end)

describe("A whole rift", function()
	it("is deterministic for a seed", function()
		expect(RiftSim.run(2026, OPTIONS)).toEqual(RiftSim.run(2026, OPTIONS))
	end)
	it("every one of 20 seeds is cleared in time with one kill per drone", function()
		local times = {}
		local full, delta = 0, 0
		for seed = 1, 20 do
			local r = RiftSim.run(seed * 7919, OPTIONS)
			expect(r.cleared).toBe(true)
			expect(r.kills).toBe(r.drones)
			table.insert(times, r.seconds)
			full += r.fullBytes
			delta += r.deltaBytes
		end
		table.sort(times)
		print(string.format("    clear time: fastest %.1f s, median %.1f s, slowest %.1f s; snapshots: first %d B, deltas %d B on average",
			times[1], times[10], times[20], full // 20, delta // 20))
	end)
	it("rewards are saved exactly once, even through errors and a crash", function()
		local report = RiftSim.run(2026, OPTIONS)
		local store, clock = FakeDataStore.new(), fakeClock(1000)
		local a = ProfileStore.new(store, clock, "server-a", storeOptions())
		local profile = a:load("user_1").profile
		expect(RiftSim.claim(profile.data, "rift-2026", report.coinsEach, report.drops)).toBe(true)
		store:failNext(2) -- two store errors on the save; the retries get through
		expect(a:save(profile)).toBe(true)
		expect(RiftSim.claim(profile.data, "rift-2026", report.coinsEach, report.drops)).toBe(false)
		-- server-a crashes without releasing; server-b takes over after the lock goes stale
		clock.advance(1801)
		local b = ProfileStore.new(store, clock, "server-b", storeOptions())
		local again = b:load("user_1").profile
		expect(again.data.coins).toBe(report.coinsEach)
		-- the rift service on server-b retries the grant it never saw acknowledged
		expect(RiftSim.claim(again.data, "rift-2026", report.coinsEach, report.drops)).toBe(false)
		expect(again.data.coins).toBe(report.coinsEach)
		expect(again.data.items.Scrap).toBe(report.drops.Scrap)
	end)
	it("its economy events stay inside the dashboard's limits", function()
		local guard = Telemetry.new()
		for seed = 1, 20 do
			local r = RiftSim.run(seed, OPTIONS)
			expect((guard:economy("Coins", "Gameplay", "RiftReward", { "Tier 1", "Squad " .. OPTIONS.squad }))).toBe(true)
			for item in r.drops do
				expect((guard:economy("Coins", "Gameplay", "Drop:" .. item))).toBe(true)
			end
		end
		expect(guard.counts.skus <= 4).toBe(true)
	end)
end)

Spec.run()
```

All five pass. What they show:

- **The boot graph** sorts with every dependency first. The order printed is `MovementService, HitService, TelemetryService, ProfileService, InventoryService, LiveConfigService, PartyService, MatchmakerService, SnapshotService, RiftService, QuestService, SubscriptionService, ShopService, TradeService`.
- **Determinism.** The same seed gives exactly the same report, kill for kill and byte for byte. That is what makes a bug report with a rift seed reproducible on a developer's machine.
- **Twenty seeds,** each an 18-room rift with 51 drones and a squad of four: every rift is cleared within the 10-minute limit, with exactly one kill per drone. The fastest took 61.2 seconds of game time, the median 101.1 and the slowest 123.7. The first snapshot of 51 drones is 516 bytes; later deltas average 8 bytes, because most drones are asleep in rooms nobody has reached, and unchanged entities cost nothing in a delta (Chapter 6).
- **Rewards through failures.** The save survives two data store errors through retries; a second grant of the same rift is refused; and after the server crashes without releasing the profile, a second server takes over the stale lock, sees the coins already granted, and refuses the retried grant. The player gets the reward exactly once.
- **Analytics limits.** Twenty rifts' economy events use four SKUs and one currency, far inside the dashboard limits from Chapter 16.

The whole file runs in about ten seconds. The first version of this test found a real bug: two squadmates could both land the killing shot on the same drone in the same tick, before `DroneSystems.expire` marked it dead, so one drone dropped loot twice (183 kills from 51 drones). The fix is the `health <= 0` check in the targeting loop, and the "one kill per drone" assertion now guards it. A unit test of the loot module could never have found that bug; it lived in the space between two systems.

Run the end-to-end test in CI alongside the unit tests. Run it in Studio too, through Open Cloud Luau execution (Chapter 4), with the same seeds and the real engine underneath, so the pure simulation and the real game are checked against each other.

## 17.4 The release process

From a merged pull request to every player on the new build, using the pieces from Chapters 3, 4 and 15:

1. **Merge to `main`.** CI has already run formatting, linting, type checking and every test, including this chapter's end-to-end test. New features merged behind flags that are off.
2. **Build.** CI builds the place file with Rojo, tags the commit with the build number, and keeps the file as a build artifact, so any release can be republished exactly.
3. **Publish to the test experience.** CI publishes to a separate test experience through the Open Cloud place publishing API. That experience has its own data stores, so tests cannot touch player data.
4. **Smoke test.** CI runs a short Luau script in the test place through Open Cloud Luau execution: boot every service, load and save a profile against a test key, generate and build one rift, and check the server reports itself healthy. A failure stops the pipeline.
5. **Play test.** The team plays the test experience for 15 minutes with the new features' flags on for testers only (the `allow` list from Chapter 15).
6. **Publish to production.** A person presses the button; the pipeline publishes the tagged build. Release notes go out at the same time.
7. **Move players over.** New servers start on the new build at once. Old servers are either left to empty or soft-shut-down (Chapter 15). The data rules from Chapter 9 make it safe for both versions to run side by side.
8. **Turn features on gradually** with the staged rollout from Exercise 15.2, watching the dashboards and alerts at each stage.
9. **Watch for a day.** Error rates, data store failures, economy totals and retention against the previous week. If something is wrong: kill switch first, rollback second, fix third.

The steps that matter most are the ones that make mistakes cheap: a separate test experience, reproducible builds, flags off by default, and rollback by republishing a tagged build.

## 17.5 Before launch

The checklist Rift Raiders goes through before opening to the public, with the chapter that covers each item:

**Correctness**
- Every remote validates its arguments with `Check` and rate-limits its callers (Chapters 1 and 7).
- The server simulates and decides everything that matters: movement within tolerance, hits checked with lag compensation, economy only on the server (Chapters 7 and 8).
- All tests pass in CI and in Studio, including the end-to-end rift (Chapters 4 and 17).

**Data**
- Profiles are session-locked, migrated, saved on an interval and on `BindToClose`, and never written by a server that lost its lock (Chapter 9).
- Trades go through the ledger; purchases and rift rewards are idempotent (Chapters 9, 16 and 17).
- The audit log records every currency and item change with its cause; restoring a profile from a version has been practised (Chapter 9).

**Performance**
- The server holds its tick rate with a full server of the largest squads in the most expensive rift; the client holds 60 frames per second on the cheapest supported phone, measured with the MicroProfiler (Chapter 11).
- Memory is steady over an hour of play: pools return their objects, scopes clean up connections (Chapters 2 and 11).
- Streaming is on and tested; nothing assumes a part exists on the client (Chapter 11).

**Live operations**
- Kill switches exist for trading, the shop, crafting, parties and each new feature, and each one has been tried (Chapter 15).
- Configs have defaults in code and validated values on the dashboard (Chapter 15).
- Alerts fire on error rate, data store failures and economy spikes; someone is on call for launch week (Chapter 15).

**Players**
- Onboarding funnel and progression events are logged and the dashboards have been checked with a test account (Chapter 16).
- Text is filtered, reports reach a moderation queue, and bans have an appeal route (Chapter 15).
- Monetization follows the platform rules and the team's own: odds shown for anything random, no pay-to-win in competitive modes, no pressure tactics (Chapter 16).
- The Maturity & Compliance questionnaire is complete and accurate (the first book's Chapter 21).

## 17.6 Where to go next

Rift Raiders is a foundation, not a finished game. Directions worth exploring from here:

- **Read the engine's own code where you can.** Luau is open source (github.com/luau-lang/luau); its RFCs explain why the language works the way it does, and reading the type solver's tests is the fastest way to understand its corners.
- **Study community libraries** used in large games: jecs for ECS, Zap and Blink for networking, React-lua and Fusion for UI, ProfileStore for data, Lune for scripting outside Roblox. Read their source as well as their documentation.
- **Follow the Creator Hub's release notes and the Developer Forum's announcements.** The platform changes every month: features in this book that were new in 2026, such as the server authority model and experience configs, will grow, and some details will change. Check the documentation before relying on a detail from any book, including this one.
- **Measure your own game.** Every number in this book was measured on one machine for one design. Your game's bottlenecks, economy and players will be different. The method carries over; the numbers do not.

## 17.7 Common mistakes

| Mistake | What goes wrong | Fix |
| --- | --- | --- |
| Only unit tests | Bugs between systems reach players | An end-to-end test of a whole session |
| End-to-end tests that depend on timing or real randomness | Flaky failures nobody trusts | Fixed seeds, fixed tick, fakes for time and storage |
| A service graph nobody can see | Hidden cycles, fragile boots | A manifest checked in CI |
| Publishing to production straight from a laptop | Unreproducible builds | Tagged builds from CI only |
| Testing in the production experience | Test data mixed with player data | A separate test experience |
| Launching every feature at once | Problems cannot be told apart | Flags and staged rollouts |
| No practised rollback | Panic during an incident | Rehearse republishing the previous build |

## Exercises

1. **Manifest drift check.** Write a function that takes the manifest and a table of the `dependencies` each service module declares, and reports services missing from either side and any dependency that differs. Test it with a manifest that has drifted in three ways.
2. **Smarter squad.** Change `RiftSim` so players follow the room graph (walking corridor by corridor towards the beacon room, clearing each room on the way) instead of walking straight to the nearest drone. Compare clear times over the same 20 seeds, and check the end-to-end assertions still hold.
3. **Moving drones and bandwidth.** Make woken drones wander inside their room when they have no target in range, and measure how the average delta size changes. Then apply interest management (Chapter 6) so each client only receives drones within 150 studs, and measure again.
4. **Crash in the middle.** Extend the reward test so the server crashes between `claim` and `save` (the claim happened in memory but was never saved). Show that the second server grants the reward, exactly once, when the rift service retries, and explain why that is the correct outcome.
5. **Release gate.** Write a pure function `gate(results)` that takes the results of the pipeline's steps (tests, smoke test, play test sign-off, flag defaults) and returns whether production publishing may proceed and, if not, every reason why. Test it with a run where the tests pass but a new flag defaults to on.
