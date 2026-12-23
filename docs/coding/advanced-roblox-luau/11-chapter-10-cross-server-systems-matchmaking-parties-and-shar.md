# Chapter 10: Cross-server systems: matchmaking, parties and shared state


A Roblox game is not one server; it is thousands of independent servers that know nothing about each other unless you connect them. Squads that queue together from different lobby servers, a matchmaker that fills rifts with players of similar skill, a party invitation sent to a friend on another server, a global event counter: all of these need state shared between servers. Chapter 16 of the first book introduced `MessagingService` and `MemoryStoreService` for a live leaderboard. This chapter uses them for real distributed systems, with the failure modes that come with them: lost messages, duplicate deliveries, servers that vanish mid-task, and shared budgets.

## 10.1 The tools and their guarantees

| Tool | Good for | Guarantees | Limits (December 2026) |
| --- | --- | --- | --- |
| `MessagingService` | Notifications between servers: invites, announcements, "squad assigned" | Best effort only: messages can be lost; usually arrive in 1 to 2 seconds | 1 KB per message; 600 + 240 per player sent per server per minute; 20 + 8 per player subscriptions per server |
| `MemoryStoreService` | Fast shared state that may expire: queues, tickets, leases, counters | Consistent per key; data expires (at most 45 days) | Request units: 1,000 + 120 per concurrent user per minute per experience; memory: 64 KB + 1.2 KB per user; 32 KB per value |
| `DataStoreService` | Durable state: profiles, trade records | Durable, consistent per key | Chapter 9 |
| `TeleportService` | Moving players between servers and places | Can fail; must be retried | Teleports per player are rate limited |

The design principle: **use messages to wake things up, and memory stores to hold the truth.** If a message is lost, the receiver must still find out eventually by reading the memory store. A system that only works when every message arrives does not work.

## 10.2 Memory store structures

`MemoryStoreService` offers three structures:

- **Sorted maps** (`GetSortedMap`) keep items ordered by key, or by an optional sort key, and support range reads with `GetRangeAsync`. Rift Raiders keeps the matchmaking queue in one, sorted by queue time.
- **Queues** (`GetQueue`) hand items out first in, first out. `ReadAsync` returns items and an id; the reader must `RemoveAsync` them with that id once processed, or they become visible again after a timeout. That makes queues safe against a reader crashing mid-task.
- **Hash maps** (`GetHashMap`) store values by key, spread across partitions, and can be scanned with `ListItemsAsync`. Keys are up to 128 characters and values up to 32 KB. Rift Raiders uses one for squads, assignments and leases.

All three cost **request units**. Reads that return several items cost one unit per item, a hash map `UpdateAsync` costs at least two, and scanning a hash map costs one per partition scanned plus one per item. A single sorted map or queue lives on one partition, which handles roughly 30,000 units a minute; a hash map key handles about 5,000 writes and 15,000 reads a minute. Hot data must be **sharded**: split across several structures or keys, for example one matchmaking queue per region and skill band rather than one global queue.

Every call can fail and should be retried with backoff, exactly like data stores.

## 10.3 Matchmaking design

Rift Raiders' matchmaking, end to end:

1. **Queue.** When a squad presses Play in a lobby, the lobby server writes a **ticket** to the region's sorted map: squad id, size, average skill, region and queue time, with a two-minute expiration. While waiting, the lobby rewrites the ticket every 30 seconds to keep it alive. If the lobby server crashes, its tickets expire on their own and no rift waits for players who will never come.
2. **Match.** One server per region acts as the **matchmaker**. Every two seconds it reads the oldest few hundred tickets, groups them into rifts, and for each rift reserves a server.
3. **Assign.** It writes an **assignment** for each squad into a hash map (`assign:<squadId>` holding the reserved server's access code) and removes the tickets.
4. **Notify.** It publishes a "squads assigned" message. Lobby servers that hear it read their squads' assignments at once; lobby servers also poll their squads' assignment keys every five seconds, in case the message was lost.
5. **Teleport.** The lobby server teleports the squad's players to the reserved server, together, with the access code.

The grouping itself is pure logic, tested without any servers:

```luau
--!strict
-- Matchmaker: groups waiting squads into rifts.
-- A rift takes up to `maxPlayers` players (Rift Raiders: 16, as four squads
-- of up to four). Squads are matched by skill; the allowed skill gap widens
-- the longer a squad waits, so nobody waits forever.
-- Pure: the caller reads the queue from a memory store and passes it in.
-- Runs in any Luau.

export type Ticket = {
	id: string, -- the squad id
	size: number, -- 1 to 4 players
	skill: number, -- the squad's average rating
	queuedAt: number,
	region: string,
}

export type Rules = {
	maxPlayers: number,
	minPlayers: number, -- start a rift with at least this many once tickets are old enough
	baseSpread: number, -- allowed skill difference at first
	spreadPerSecond: number, -- added per second of the OLDEST ticket's wait
	startPartialAfter: number, -- seconds before a not-full rift may start
}

export type Match = { tickets: { Ticket }, players: number, region: string }

local Matchmaker = {}

local function spreadFor(oldest: Ticket, now: number, rules: Rules): number
	return rules.baseSpread + (now - oldest.queuedAt) * rules.spreadPerSecond
end

-- Returns matches and the tickets left waiting. Oldest tickets are served
-- first, so a long wait always ends.
function Matchmaker.form(tickets: { Ticket }, now: number, rules: Rules): ({ Match }, { Ticket })
	local byRegion: { [string]: { Ticket } } = {}
	for _, t in tickets do
		byRegion[t.region] = byRegion[t.region] or {}
		table.insert(byRegion[t.region], t)
	end
	local matches: { Match } = {}
	local left: { Ticket } = {}
	local regions = {}
	for region in byRegion do
		table.insert(regions, region)
	end
	table.sort(regions)
	for _, region in regions do
		local pool = byRegion[region]
		table.sort(pool, function(a, b)
			if a.queuedAt ~= b.queuedAt then
				return a.queuedAt < b.queuedAt
			end
			return a.id < b.id
		end)
		local used: { [string]: boolean } = {}
		for _, anchor in pool do
			if used[anchor.id] then
				continue
			end
			local spread = spreadFor(anchor, now, rules)
			-- Candidates within the spread, closest skill first.
			local candidates = {}
			for _, t in pool do
				if not used[t.id] and t ~= anchor and math.abs(t.skill - anchor.skill) <= spread then
					table.insert(candidates, t)
				end
			end
			table.sort(candidates, function(a, b)
				local da, db = math.abs(a.skill - anchor.skill), math.abs(b.skill - anchor.skill)
				if da ~= db then
					return da < db
				end
				return a.queuedAt < b.queuedAt
			end)
			local chosen = { anchor }
			local players = anchor.size
			for _, t in candidates do
				if players + t.size <= rules.maxPlayers then
					table.insert(chosen, t)
					players += t.size
				end
				if players == rules.maxPlayers then
					break
				end
			end
			local waited = now - anchor.queuedAt
			if players == rules.maxPlayers or (players >= rules.minPlayers and waited >= rules.startPartialAfter) then
				for _, t in chosen do
					used[t.id] = true
				end
				table.insert(matches, { tickets = chosen, players = players, region = region })
			end
		end
		for _, t in pool do
			if not used[t.id] then
				table.insert(left, t)
			end
		end
	end
	return matches, left
end

return Matchmaker
```

How it decides:

- **Oldest first.** Each waiting squad, oldest first, becomes an **anchor**. Squads within the allowed skill spread of the anchor are added, closest skill first, as long as they fit.
- **The spread widens with time.** It starts at 100 rating points and grows by 10 per second of the anchor's wait. A strong squad at 2,400 rating with nobody near them waits a while and then plays against the closest available squads, rather than waiting forever.
- **Full or patient.** A rift starts when it is full (16 players), or when it has at least 8 players and the anchor has waited a minute. Partial rifts are better than empty queues at quiet hours.
- **Regions never mix**, because latency matters more than skill.

The tests include a property check over 200 random queues: no squad is ever placed in two rifts, no rift exceeds 16 players, every rift is single-region, and every ticket ends up either matched or still waiting.

## 10.4 One matchmaker at a time: leases

If two servers both ran the matchmaker for Europe, they could put the same squad into two rifts. If none ran it, nobody would play. The matchmaker role needs exactly one holder, with automatic failover when that holder's server shuts down.

A **lease** solves this. A key in a memory store holds the id of the server that owns the role, with a short expiration (15 seconds). The holder renews it every 5 seconds. Other servers try to take it only if it is empty; when the holder dies, its key expires within 15 seconds and another server takes over.

```luau
--!strict
-- Lease: one server at a time holds a named role (for example "matchmaker
-- for region eu"), through a memory store key that expires if not renewed.
-- If the holder crashes, the key expires and another server takes over.
-- Runs in any Luau.

export type Map = {
	UpdateAsync: (self: any, key: string, fn: (any) -> any, expiration: number) -> any,
}

local Lease = {}

-- Tries to acquire or renew. Returns true if this server holds the lease
-- for the next `seconds`. Renewal must happen well before expiry.
function Lease.tryHold(map: Map, name: string, serverId: string, seconds: number): boolean
	local held = false
	map:UpdateAsync("lease:" .. name, function(current)
		if current == nil or current == serverId then
			held = true
			return serverId
		end
		return nil -- someone else holds it and it has not expired
	end, seconds)
	return held
end

return Lease
```

The tests run leases against a fake hash map with expirations:

```luau
--!strict
-- FakeMemoryStore: an in-memory MemoryStore hash map with expirations, for
-- tests. Mirrors UpdateAsync's "return nil to cancel" rule.
-- Runs in any Luau.

local FakeMemoryStore = {}
FakeMemoryStore.__index = FakeMemoryStore

type Entry = { value: any, expiresAt: number }
type Fields = { entries: { [string]: Entry }, now: () -> number }
export type HashMap = setmetatable<Fields, typeof(FakeMemoryStore)>

FakeMemoryStore.MAX_EXPIRATION = 3888000 -- 45 days, the documented maximum

function FakeMemoryStore.new(now: () -> number): HashMap
	return setmetatable({ entries = {}, now = now }, FakeMemoryStore)
end

local function live(self: HashMap, key: string): any
	local e = self.entries[key]
	if e and e.expiresAt > self.now() then
		return e.value
	end
	self.entries[key] = nil
	return nil
end

function FakeMemoryStore.GetAsync(self: HashMap, key: string): any
	return live(self, key)
end

function FakeMemoryStore.SetAsync(self: HashMap, key: string, value: any, expiration: number): boolean
	assert(#key <= 128, "key longer than 128 characters")
	assert(expiration > 0 and expiration <= FakeMemoryStore.MAX_EXPIRATION, "bad expiration")
	self.entries[key] = { value = value, expiresAt = self.now() + expiration }
	return true
end

function FakeMemoryStore.UpdateAsync(self: HashMap, key: string, fn: (any) -> any, expiration: number): any
	local new = fn(live(self, key))
	if new == nil then
		return nil
	end
	self.entries[key] = { value = new, expiresAt = self.now() + expiration }
	return new
end

function FakeMemoryStore.RemoveAsync(self: HashMap, key: string)
	self.entries[key] = nil
end

return FakeMemoryStore
```

A lease is not a perfect lock: a holder that freezes for 20 seconds still believes it holds the role when it wakes, while another server has taken over. Two rules contain the damage. The holder **checks its lease before each batch of writes** and stops if renewal failed. And the writes themselves are safe to race: an assignment is written with `UpdateAsync` only if the squad has no assignment yet, so the worst case is one wasted reserved server, never a squad sent to two rifts.

## 10.5 Reliable notifications over an unreliable channel

`MessagingService` messages can be lost, and a publisher that retries after an error can deliver one message twice. Receivers must therefore be **idempotent** and must not depend on every message arriving. Rift Raiders wraps every cross-server message in an envelope with an id and a send time; receivers drop duplicates and stale messages:

```luau
--!strict
-- Envelope: wraps cross-server messages with an id, a sender and a time, and
-- drops duplicates and stale messages on receipt. MessagingService delivery
-- is best effort: messages can be lost, and publishers retry, which can
-- deliver the same message twice.
-- Runs in any Luau.

export type Envelope = { id: string, from: string, sentAt: number, kind: string, body: any }

local Envelope = {}

function Envelope.wrap(id: string, from: string, now: number, kind: string, body: any): Envelope
	return { id = id, from = from, sentAt = now, kind = kind, body = body }
end

-- A receiver that remembers recent ids for `memory` seconds.
function Envelope.receiver(memory: number, maxAge: number)
	local seen: { [string]: number } = {}
	local r = {}
	-- Returns true if the message should be handled.
	function r.accept(e: any, now: number): boolean
		if type(e) ~= "table" or type(e.id) ~= "string" or type(e.sentAt) ~= "number" then
			return false
		end
		if now - e.sentAt > maxAge then
			return false
		end
		if seen[e.id] then
			return false
		end
		seen[e.id] = now
		return true
	end
	function r.prune(now: number)
		for id, at in seen do
			if now - at > memory then
				seen[id] = nil
			end
		end
	end
	return r
end

return Envelope
```

```luau
local Spec = require("./Spec")
local Matchmaker = require("./Matchmaker")
local FakeMemoryStore = require("./FakeMemoryStore")
local Lease = require("./Lease")
local Envelope = require("./Envelope")
local Rng = require("./Rng")
local describe, it, expect = Spec.describe, Spec.it, Spec.expect

local rules = { maxPlayers = 16, minPlayers = 8, baseSpread = 100, spreadPerSecond = 10, startPartialAfter = 60 }
local function ticket(id, size, skill, at, region)
	return { id = id, size = size, skill = skill, queuedAt = at, region = region or "eu" }
end

describe("Matchmaker", function()
	it("fills a rift with four close squads of four", function()
		local matches, left = Matchmaker.form({
			ticket("a", 4, 1500, 0), ticket("b", 4, 1520, 1), ticket("c", 4, 1480, 2),
			ticket("d", 4, 1550, 3), ticket("e", 4, 2400, 4),
		}, 10, rules)
		expect(#matches).toBe(1)
		expect(matches[1].players).toBe(16)
		expect(#left).toBe(1)
		expect(left[1].id).toBe("e")
	end)
	it("keeps different regions apart", function()
		local matches = Matchmaker.form({
			ticket("a", 4, 1500, 0, "eu"), ticket("b", 4, 1500, 0, "eu"),
			ticket("c", 4, 1500, 0, "us"), ticket("d", 4, 1500, 0, "us"),
		}, 10, rules)
		expect(#matches).toBe(0) -- 8 per region: not full, and not waited long enough
	end)
	it("widens the skill gap as the oldest squad waits", function()
		local tickets = { ticket("new", 4, 1500, 0), ticket("far1", 4, 2000, 0), ticket("far2", 4, 2050, 0), ticket("far3", 4, 1950, 0) }
		expect(#(Matchmaker.form(tickets, 10, rules))).toBe(0) -- spread 200: not enough
		expect(#(Matchmaker.form(tickets, 50, rules))).toBe(1) -- spread 600
	end)
	it("starts a partial rift after a minute with at least 8 players", function()
		local tickets = { ticket("a", 3, 1500, 0), ticket("b", 3, 1510, 0), ticket("c", 2, 1490, 0) }
		expect(#(Matchmaker.form(tickets, 59, rules))).toBe(0)
		local matches = Matchmaker.form(tickets, 60, rules)
		expect(#matches).toBe(1)
		expect(matches[1].players).toBe(8)
	end)
	it("never puts a squad in two rifts or over capacity (random queues)", function()
		local rng = Rng.new(17)
		for _ = 1, 200 do
			local tickets = {}
			for i = 1, rng:int(0, 60) do
				tickets[i] = ticket("t" .. i, rng:int(1, 4), rng:int(800, 2600), rng:int(0, 300), rng:pick({ "eu", "us", "as" }))
			end
			local matches, left = Matchmaker.form(tickets, 300, rules)
			local seen, count = {}, 0
			for _, m in matches do
				local players = 0
				for _, t in m.tickets do
					expect(seen[t.id]).toBeNil()
					expect(t.region).toBe(m.region)
					seen[t.id] = true
					players += t.size
				end
				expect(players <= 16 and players == m.players).toBe(true)
				count += #m.tickets
			end
			expect(count + #left).toBe(#tickets)
		end
	end)
end)

describe("Lease", function()
	it("gives the role to one server and hands it over when the holder stops renewing", function()
		local t = 0
		local map = FakeMemoryStore.new(function() return t end)
		expect(Lease.tryHold(map, "mm-eu", "A", 15)).toBe(true)
		expect(Lease.tryHold(map, "mm-eu", "B", 15)).toBe(false)
		t = 10
		expect(Lease.tryHold(map, "mm-eu", "A", 15)).toBe(true) -- renewed until 25
		t = 20
		expect(Lease.tryHold(map, "mm-eu", "B", 15)).toBe(false)
		t = 26 -- A crashed after its renewal at 10
		expect(Lease.tryHold(map, "mm-eu", "B", 15)).toBe(true)
	end)
end)

describe("Envelope", function()
	it("drops duplicates, stale messages and junk", function()
		local r = Envelope.receiver(120, 30)
		local e = Envelope.wrap("m1", "server-a", 100, "invite", { from = 1, to = 2 })
		expect(r.accept(e, 101)).toBe(true)
		expect(r.accept(e, 102)).toBe(false)
		expect(r.accept(Envelope.wrap("m2", "a", 50, "invite", {}), 101)).toBe(false)
		expect(r.accept("not a table", 101)).toBe(false)
		r.prune(300)
		expect(r.accept(Envelope.wrap("m1", "a", 290, "invite", {}), 300)).toBe(true)
	end)
end)
Spec.run()
```

All eight tests pass.

Payloads stay small (the limit is 1 KB) and carry ids, not data: "squad 7f2 has an assignment" rather than the assignment itself, which the receiver reads from the memory store. That keeps the memory store as the single source of truth.

## 10.6 Walkthrough: the matchmaker service

```luau
--!strict
-- ServerScriptService/Server/Services/Matchmaking/MatchmakerService (Studio)
local HttpService = game:GetService("HttpService")
local MemoryStoreService = game:GetService("MemoryStoreService")
local MessagingService = game:GetService("MessagingService")
local TeleportService = game:GetService("TeleportService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Matchmaker = require(ReplicatedStorage.Shared.Rules.Matchmaker)
local Lease = require(ReplicatedStorage.Shared.Util.Lease)

local REGION = "eu" -- in practice, one loop per region this server can serve
local RIFT_PLACE_ID = 0 -- set per environment (Chapter 3)
local SERVER_ID = game.JobId
local RULES = { maxPlayers = 16, minPlayers = 8, baseSpread = 100, spreadPerSecond = 10, startPartialAfter = 60 }

local queue = MemoryStoreService:GetSortedMap("queue_" .. REGION)
local shared = MemoryStoreService:GetHashMap("matchmaking")

local function readTickets()
	local items = queue:GetRangeAsync(Enum.SortDirection.Ascending, 200)
	local tickets = {}
	for _, item in items do
		table.insert(tickets, item.value)
	end
	return tickets
end

local function reserveRift(): string
	-- Returns an access code for a new reserved server of the rift place.
	local code = TeleportService:ReserveServer(RIFT_PLACE_ID)
	return code
end

local function step()
	if not Lease.tryHold(shared, "mm-" .. REGION, SERVER_ID, 15) then
		return -- another server is the matchmaker
	end
	local tickets = readTickets()
	local matches = Matchmaker.form(tickets, os.time(), RULES)
	for _, match in matches do
		local ok, code = pcall(reserveRift)
		if not ok then
			continue -- tickets stay queued; try again next step
		end
		for _, t in match.tickets do
			shared:UpdateAsync("assign:" .. t.id, function(existing)
				if existing ~= nil then
					return nil -- already assigned by someone: never assign twice
				end
				return { code = code, placeId = RIFT_PLACE_ID }
			end, 300)
			queue:RemoveAsync(t.id)
		end
		local ids = {}
		for _, t in match.tickets do
			table.insert(ids, t.id)
		end
		pcall(function()
			MessagingService:PublishAsync("assigned_" .. REGION, {
				id = HttpService:GenerateGUID(false),
				from = SERVER_ID,
				sentAt = os.time(),
				kind = "assigned",
				body = ids,
			})
		end)
	end
end

task.spawn(function()
	while true do
		local ok, err = pcall(step)
		if not ok then
			warn("matchmaker step failed: " .. tostring(err))
		end
		task.wait(2)
	end
end)
```

`TeleportService:ReserveServer(placeId)` returns an access code for a new reserved server, which only players teleported with that code can join. The lobby side then teleports a squad with a `TeleportOptions` whose `ReservedServerAccessCode` is set to the assignment's code, passing all the squad's players in one `TeleportAsync` call so they arrive together. Wrap teleports in retries: they fail more often than people expect, and a failure must put the squad back in the queue rather than leaving it stranded.

The sorted map's items are written with the ticket id as the key and the queue time as the sort key, so `GetRangeAsync` returns oldest first. Check the current signatures of `SetAsync` and `GetRangeAsync` for sort keys in the `MemoryStoreSortedMap` reference.

## 10.7 Parties across servers

A squad forms in the lobby. If Alice is on lobby server 1 and invites her friend Bob on lobby server 7:

1. Alice's server writes the squad to the hash map: `squad:<id>` with members and leader, expiring after 10 minutes, refreshed while the squad exists.
2. It publishes an invite envelope on a topic Bob's server listens to. Rift Raiders uses one topic per lobby **shard** (`invites_<n>`, with `n = userId % 16`), because subscriptions per server are limited and one topic for every invite in the game would exceed the per-topic receive limit.
3. Bob's server receives it, checks Bob is still there, and shows the invite.
4. If Bob accepts, his server adds him to `squad:<id>` with `UpdateAsync` (refusing if the squad is full) and teleports him to Alice's lobby server, which holds the squad together.

Every step tolerates loss: if the invite message is lost, Alice can resend it; if Bob's acceptance races with someone else's, `UpdateAsync` decides who got the last slot.

## 10.8 Shared counters and global events

A community event ("destroy 10 million drones this weekend") needs a global counter. Writing to one key from every server would exceed that key's write limit. **Shard the counter**: each server adds its local count to one of 32 keys (`kills:0` to `kills:31`, chosen at random) once every 30 seconds, and the total is the sum of the 32. A reader sums them every minute and publishes the total. The counter is approximate while the weekend runs and exact once every server has flushed, which is all a progress bar needs. At the end, the final total is written to a data store, because memory store data expires.

## 10.9 Budgets and failure

Cross-server systems fail in ways single servers do not. Rift Raiders plans for each:

- **Request-unit budget exceeded**: calls fail with a throttling error. Back off, and reduce polling frequency under load. The matchmaker reads 200 tickets every 2 seconds at most: 6,000 units a minute, comfortably inside the budget at any player count where matchmaking is busy.
- **Memory quota exceeded**: writes fail. Keep values small, use short expirations, remove processed items explicitly instead of waiting for expiry.
- **The matchmaker server shuts down**: its lease expires in 15 seconds and another server takes over. Tickets are untouched, so nobody loses their place.
- **A reserved server never fills**: players whose teleport failed are put back in the queue by their lobby; the reserved rift server closes itself if nobody arrives within two minutes.
- **A region goes quiet**: the widening spread and partial rifts keep waits bounded.

## 10.10 Common mistakes

| Mistake | What goes wrong | Fix |
| --- | --- | --- |
| Treating `MessagingService` as reliable | Lost invites and assignments strand players | Messages wake things up; memory stores hold the truth; poll as a fallback |
| No dedupe on receivers | Duplicate deliveries double-apply actions | Envelopes with ids; idempotent handlers |
| One hot key or one global queue | Per-partition or per-key limits throttle the whole game | Shard by region, band or hash |
| Several servers running the matchmaker | Squads assigned twice | A lease, plus "assign only if unassigned" writes |
| Tickets without expiration | A crashed lobby leaves ghost squads in the queue | Short expiration, refreshed while waiting |
| Unbounded skill matching | Top players wait forever | Widen the spread with waiting time |
| Large message payloads | Over 1 KB is refused | Send ids; read data from the memory store |

## Exercises

1. **Skill bands.** Rift Raiders' queue becomes hot in Europe at peak. Shard each region's queue into five skill bands and write `bandFor(skill)`. Explain how the matchmaker should handle a squad near a band boundary, and how widening the spread interacts with bands.
2. **Fairness test.** Write a test that runs `Matchmaker.form` every 2 simulated seconds for 10 minutes while squads arrive at random (about one every 3 seconds, skill 800 to 2,600), and report the longest wait. Find the smallest `spreadPerSecond` that keeps every wait under 90 seconds.
3. **Queue reader safety.** A `MemoryStoreQueue` item read with `ReadAsync` becomes visible again if not removed before its invisibility timeout. Describe what happens if the matchmaker crashes after reserving a server but before removing the tickets, and which write in Section 10.6 stops a squad being assigned twice.
4. **Sharded counter.** Write a pure `ShardedCounter` with `add(n)` (local), `flush(map, rng)` (adds the local total to a random shard key in a `FakeMemoryStore`) and `read(map)` (sums the shards). Test that 50 simulated servers adding random amounts produce the exact total after all flush.
5. **Invite expiry.** Invites should expire after 60 seconds, even if the receiving server never hears that the squad filled up. Design the data (what is stored where, with which expiration) and the check Bob's server does when he clicks Accept.
