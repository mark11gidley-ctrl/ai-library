# Chapter 9: Data at scale: session locking, schemas and trades that never duplicate


Players forgive bugs. They do not forgive lost items, and an economy does not survive duplicated ones. Chapter 15 of the first book built a profile service with `UpdateAsync`, versioned schemas and an outline of session locking. This chapter builds the full machinery Rift Raiders relies on: a session-locked profile store that survives errors, crashes and frozen servers, a migration system that can upgrade any old save, items with unique identities, and a trade protocol that leaves both players with exactly the right items no matter which step a server crashes at. Every piece is tested against a fake data store with real `UpdateAsync` semantics, including crash tests at every step of a trade.

## 9.1 What can go wrong with saved data

The failures you must design for, roughly in order of how often they happen:

1. **A request fails.** Data store calls fail with throttling (codes 301 to 306 when a request queue is full), internal errors (501, 503, 504) and rejections (502). Retry with backoff.
2. **A request fails after it succeeded.** A timed-out write may have been committed anyway. Roblox's documentation says it plainly: a failed write does not guarantee the write did not happen. Design every write to be safe to repeat.
3. **Two servers write the same key.** A player leaves server A and joins server B before A has finished saving. B loads old data, A saves, B saves over A. The player loses everything they earned in their last minutes on A, or, in the worse variant, keeps items they sold on A.
4. **A server freezes or crashes.** It stops mid-way through something, and nothing it held in memory is ever saved.
5. **Old code meets new data.** During a rolling update, a server running last week's code loads a profile that this week's code already upgraded, and saves it back in the old shape.
6. **Multi-step operations stop half-way.** A trade has written one player's profile and not the other's.

Each one has a known fix. Together they make the rest of this chapter.

## 9.2 Limits that shape the design

From Roblox's documentation on data store limits, as of December 2026:

| Limit | Value |
| --- | --- |
| Reads, writes, removes per server per minute | 60 + 40 per player |
| Lists per server per minute | 5 + 2 per player |
| Key name, data store name | 50 characters |
| Value size per key | 4,194,304 characters (about 4 MB) |
| Writes to one key, across all servers | 4 MB per minute |
| Reads of one key, across all servers | 25 MB per minute |
| Request queue per server | 30 requests; beyond that, errors 301 to 306 |
| Total storage per experience | 500 MB + 1 MB per lifetime user |
| `GetAsync` cache | 4 seconds, unless `UseCache` is false |

Three design rules follow. First, **one key per player**, written about once a minute plus on leave: a 30-player server then uses about 30 writes a minute of a budget of 1,260. Second, **never read a lock through the cache**: a four-second-old read of a lock is a lie. Third, **keep profiles small**: Rift Raiders profiles average 6 KB; a profile that grows without limit (for example an unbounded purchase history) eventually hits the per-key limits.

## 9.3 Retrying correctly

Every call goes through a retry with exponential backoff: try, and on failure wait 1 second, then 2, then 4, then give up and report. Two rules make retries safe:

- **The operation must be safe to repeat.** `UpdateAsync` with a callback that computes the new value from the old one is safe if the callback is idempotent: running it twice gives the same result as once. "Set coins to 300" is idempotent; "add 50 coins" is not, unless the callback also records that this particular grant was applied.
- **Retries have a deadline.** A player waiting to join should not wait a minute; after three attempts, tell them their data could not be loaded and let them rejoin, rather than letting them play with a blank profile that will overwrite their real one.

## 9.4 A fake data store for tests

Data store bugs are almost impossible to reproduce in Studio: you cannot make a write fail on demand or run two servers against the same key. So Rift Raiders tests its data code against a fake with the same behaviour:

```luau
--!strict
-- FakeDataStore: an in-memory data store with UpdateAsync semantics, for tests.
-- Values are deep-copied on the way in and out, like real serialisation, so
-- code cannot accidentally share tables with "the cloud". Calls can be made
-- to fail on demand.
-- Runs in any Luau.

local FakeDataStore = {}
FakeDataStore.__index = FakeDataStore

type Fields = {
	values: { [string]: any },
	versions: { [string]: number },
	failures: { string },
	writes: number,
	reads: number,
	failAfterWrite: boolean, -- if set, the next update commits and THEN errors
}
export type FakeDataStore = setmetatable<Fields, typeof(FakeDataStore)>

local function copy(v: any, depth: number?): any
	local d = depth or 0
	if d > 100 then
		error("value nested too deeply", 0)
	end
	local t = type(v)
	if t == "table" then
		local out = {}
		for k, x in v do
			local kt = type(k)
			if kt ~= "string" and kt ~= "number" then
				error("cannot store key of type " .. kt, 0)
			end
			out[k] = copy(x, d + 1)
		end
		return out
	elseif t == "function" or t == "userdata" or t == "thread" then
		error("cannot store a " .. t, 0)
	end
	return v
end

function FakeDataStore.new(): FakeDataStore
	return setmetatable({ values = {}, versions = {}, failures = {}, writes = 0, reads = 0, failAfterWrite = false }, FakeDataStore)
end

-- The next n calls (of any kind) raise this message.
function FakeDataStore.failNext(self: FakeDataStore, n: number, message: string?)
	for _ = 1, n do
		table.insert(self.failures, message or "502: API Services rejected request")
	end
end

local function maybeFail(self: FakeDataStore)
	local msg = table.remove(self.failures, 1)
	if msg then
		error(msg, 0)
	end
end

function FakeDataStore.getAsync(self: FakeDataStore, key: string): any
	maybeFail(self)
	self.reads += 1
	return copy(self.values[key])
end

-- Calls fn(currentValue, keyInfo). If fn returns nil, nothing is written.
-- Returns the stored value after the call.
function FakeDataStore.updateAsync(self: FakeDataStore, key: string, fn: (any, any) -> any): any
	maybeFail(self)
	local current = copy(self.values[key])
	local keyInfo = { Version = tostring(self.versions[key] or 0) }
	local new = fn(current, keyInfo)
	if new == nil then
		return nil
	end
	self.values[key] = copy(new)
	self.versions[key] = (self.versions[key] or 0) + 1
	self.writes += 1
	if self.failAfterWrite then
		self.failAfterWrite = false
		error("504: timed out (the write may have succeeded)", 0)
	end
	return copy(self.values[key])
end

function FakeDataStore.removeAsync(self: FakeDataStore, key: string): any
	maybeFail(self)
	local old = self.values[key]
	self.values[key] = nil
	return copy(old)
end

-- Test helper: read without counting or failing.
function FakeDataStore.peek(self: FakeDataStore, key: string): any
	return copy(self.values[key])
end

return FakeDataStore
```

It reproduces what matters: values are deep-copied in and out, as real serialisation does, so code cannot keep a reference to "stored" data; a callback returning `nil` cancels the write; the next calls can be made to fail with a given message; and `failAfterWrite` commits a write and then reports an error, the "failed but succeeded" case.

## 9.5 Session locking

A **session lock** says "server X is responsible for this profile now". The saved record holds the player's data, the schema version, and a lock with the holding server's id and the time it last saved:

```text
{ data = { ... }, schema = 3, lock = { server = "8f2c...", at = 1797900000 } }
```

The rules, all enforced inside `UpdateAsync` callbacks so they are atomic:

1. **Loading takes the lock** if it is free, already ours, or **stale** (not refreshed for 30 minutes, meaning its server must have died). Otherwise loading is refused: the player is told to wait a moment and rejoin, or the server retries for a few seconds while the other server finishes saving.
2. **Saving refreshes the lock** and writes data, but only if this server still holds it. If another server has taken over, the save is cancelled and the profile is marked as having **lost its lock**; the player is kicked, because this server's copy is now out of date.
3. **Releasing** saves one last time and clears the lock.

```luau
--!strict
-- ProfileStore: session-locked player profiles on top of any store with
-- getAsync/updateAsync (a real DataStore adapter or FakeDataStore).
--
-- The saved record is { data, schema, lock = { server, at } | nil }.
-- Only the server holding the lock may write data. A lock is refreshed on
-- every save; one not refreshed for `staleAfter` seconds belongs to a server
-- that crashed, and may be taken over.
-- Runs in any Luau.
local Migrations = require("./Migrations")

export type Store = {
	updateAsync: (self: any, key: string, fn: (any, any) -> any) -> any,
	getAsync: (self: any, key: string) -> any,
}
export type Clock = { now: () -> number }
export type Options = {
	template: () -> any, -- a fresh profile's data
	migrations: { Migrations.Step },
	staleAfter: number?, -- seconds; default 1800
	retries: number?, -- per operation; default 3
	sleep: ((number) -> ())?, -- default task.wait; tests pass a no-op
}

export type Profile = {
	key: string,
	data: any,
	active: boolean, -- false once released or the lock was lost
	lostLock: boolean,
}

export type LoadResult = { ok: true, profile: Profile } | { ok: false, reason: string }

local ProfileStore = {}
ProfileStore.__index = ProfileStore

type Fields = { store: Store, clock: Clock, serverId: string, options: Options }
export type ProfileStore = setmetatable<Fields, typeof(ProfileStore)>

function ProfileStore.new(store: Store, clock: Clock, serverId: string, options: Options): ProfileStore
	return setmetatable({ store = store, clock = clock, serverId = serverId, options = options }, ProfileStore)
end

-- Retries fn with exponential backoff. Returns ok and result or error.
function ProfileStore._retry(self: ProfileStore, fn: () -> any): (boolean, any)
	local attempts = self.options.retries or 3
	local sleep = self.options.sleep or (task :: any).wait
	local lastErr = nil
	for attempt = 1, attempts do
		local ok, result = pcall(fn)
		if ok then
			return true, result
		end
		lastErr = result
		if attempt < attempts then
			sleep(2 ^ (attempt - 1)) -- 1, 2, 4 seconds
		end
	end
	return false, lastErr
end

function ProfileStore.load(self: ProfileStore, key: string): LoadResult
	local now = self.clock.now()
	local stale = self.options.staleAfter or 1800
	local refusal: string? = nil
	local loaded: any = nil

	local ok, err = self:_retry(function()
		refusal = nil
		return self.store:updateAsync(key, function(record)
			record = record or { data = self.options.template(), schema = #self.options.migrations + 1 }
			local lock = record.lock
			if lock and lock.server ~= self.serverId and now - lock.at < stale then
				refusal = "locked by " .. lock.server
				return nil -- cancel: do not write
			end
			local okMigrate, data, schema = pcall(Migrations.run, record.data, record.schema or 1, self.options.migrations)
			if not okMigrate then
				refusal = tostring(data)
				return nil
			end
			record.data, record.schema = data, schema
			record.lock = { server = self.serverId, at = now }
			loaded = record
			return record
		end)
	end)
	if not ok then
		return { ok = false, reason = "store error: " .. tostring(err) }
	end
	if refusal then
		return { ok = false, reason = refusal :: string }
	end
	return { ok = true, profile = { key = key, data = loaded.data, active = true, lostLock = false } }
end

-- Writes the profile's data if this server still holds the lock.
-- release = true also clears the lock. Returns true if the write happened.
function ProfileStore.save(self: ProfileStore, profile: Profile, release: boolean?): boolean
	if not profile.active then
		return false
	end
	local now = self.clock.now()
	local lost = false
	local ok = self:_retry(function()
		lost = false
		return self.store:updateAsync(profile.key, function(record)
			if release and record ~= nil and record.lock == nil then
				-- An earlier attempt released it and then reported an error.
				return nil
			end
			if record == nil or record.lock == nil or record.lock.server ~= self.serverId then
				lost = true
				return nil
			end
			record.data = profile.data
			record.lock = if release then nil else { server = self.serverId, at = now }
			return record
		end)
	end)
	if lost then
		profile.active = false
		profile.lostLock = true
		return false
	end
	if ok and release then
		profile.active = false
	end
	return ok
end

function ProfileStore.release(self: ProfileStore, profile: Profile): boolean
	return self:save(profile, true)
end

return ProfileStore
```

Notice where the lock is checked: inside the `UpdateAsync` callback, against the value actually stored at that moment. Checking with a `GetAsync` first and writing afterwards would leave a gap in which another server could take the lock. The callback has no such gap: if another server writes in between, `UpdateAsync` runs the callback again with the newer value.

The stale timeout is a trade-off. Too short, and a server that freezes for a while (a long garbage collection, a slow DataStore queue) has its lock taken while it still thinks it owns the profile; the save check then stops it from overwriting anything, but the player on the frozen server loses their last moments. Too long, and a player whose server crashed cannot rejoin until the timeout passes. Rift Raiders refreshes the lock every 60 seconds with the autosave and uses a 30-minute timeout, and if a load is refused because of a lock, it retries every few seconds for up to 30 seconds before telling the player.

The tests cover each rule, including the case that motivates the whole design: a server that froze, lost its lock to another server, and wakes up with stale data. Its save is refused and the newer data survives.

## 9.6 Schemas and migrations

Rift Raiders' save format changes every few weeks. Each record stores its **schema version**, and a list of **migration steps** upgrades old saves one version at a time:

```luau
--!strict
-- Migrations: upgrades saved data one schema version at a time.
-- Each step is a pure function from version n's shape to version n + 1's.
-- Runs in any Luau.

export type Step = (data: any) -> any

local Migrations = {}

-- steps[n] upgrades from version n to n + 1. Returns the upgraded data and
-- its version. Refuses data from a NEWER schema than this code knows: that
-- happens when an old server loads data a new server already upgraded.
function Migrations.run(data: any, version: number, steps: { Step }): (any, number)
	local latest = #steps + 1
	if version > latest then
		error(string.format("data is schema %d but this server only knows up to %d", version, latest), 0)
	end
	local current = data
	for v = version, latest - 1 do
		current = steps[v](current)
	end
	return current, latest
end

return Migrations
```

The step for version `n` turns a version-`n` record into version `n + 1`, and nothing else. Steps are never edited after they ship, because some player's save, untouched since last spring, will one day run through every step in order. New changes are new steps.

The other direction matters just as much: `Migrations.run` **refuses data from a newer schema** than the server knows. During an update, old and new servers run side by side for a while. If an old server loaded a new-format profile and saved it, it would silently drop every field it does not know. Refusing the load keeps the player's data safe; the player is sent to a new server instead (Chapter 15 covers rolling updates).

A migration checklist:

1. Write the step as a pure function, with a test that feeds it a real example of the old shape.
2. Add default values for new fields; never assume a field exists in old data.
3. Never remove data in the same release that stops using it. Stop using it first, remove it a release later, so a rollback to the previous code still finds it.
4. Bump the version that `ProfileStore` writes, so the template for new players matches the latest schema.

## 9.7 Items with identities

Shard Rush stored inventory as counts: `{ shards = 120 }`. Rift Raiders has items that differ (a rifle with rolled stats, a cape with a serial number), and items that can be traded. Each such item gets a **unique id** when it is created, on the server, with `HttpService:GenerateGUID(false)`:

```text
items = {
  ["3f1c9a4e-..."] = "pulse_rifle",
  ["8b20d7c1-..."] = "founders_cape",
}
```

Identity is what makes duplication detectable. If two inventories ever contain the same id, something duplicated it, and an audit job (Section 9.11) can find it, know which item is the copy, and see from the trade ledger how it happened. Stackable materials (scrap metal) stay as counts, because they are interchangeable and never traded one by one.

## 9.8 Trades that cannot duplicate

A trade changes two profiles. Data stores have no transactions across keys: there is no way to write Alice's and Bob's profiles in one atomic step. If the server crashes after saving Alice and before saving Bob, the naive implementation either duplicates the items (both have them) or destroys them (neither has them).

The fix is a protocol with a single **commit point**: one write that decides whether the trade happened, recorded somewhere both sides can check later. Rift Raiders' trade ledger:

1. **Prepare.** In both profiles, lock the traded items (so they cannot be sold or traded twice meanwhile) and record the trade id as pending. Save both. Nothing has changed hands yet.
2. **Commit.** Create the trade record in a separate `Trades` data store, keyed by trade id, containing exactly what moves which way. Create it **only if the key does not exist**. This single write is the commit point: if it exists, the trade happened.
3. **Apply to Alice and save.** Remove her items, add Bob's, record the trade id as applied.
4. **Apply to Bob and save.**
5. **Mark the record done.** Bookkeeping only.

Recovery runs whenever a profile loads. For each trade still pending in it, look up the trade record:

- If the record exists and was committed, apply the trade to this profile (unless it is already applied: the `applied` set makes applying idempotent).
- If the record does not exist, the trade was never committed. **Create it as aborted**, then unlock the items. Creating the aborted record is the important part: it means a server that froze before step 2 and wakes up later cannot commit the trade, because its "create only if missing" write now fails.

```luau
--!strict
-- TradeLedger: swaps items between two session-locked profiles so that a
-- crash at ANY point leaves either the whole trade done or none of it.
--
-- Protocol (both profiles are held by this server):
--   0. Prepare: mark the trade pending in both profiles and save them.
--   1. Commit:  create the trade record, only if it does not exist yet.
--               This single write is the moment the trade becomes real.
--   2. Apply to A and save.   3. Apply to B and save.
--   4. Mark the record done.
-- Recovery, run whenever a profile loads: for each pending trade, read the
-- record (creating it as "aborted" if it was never committed, so a slow
-- server can never commit it later), then apply it or drop it.
-- Applying is idempotent: profile.data.applied remembers trade ids.
-- Runs in any Luau.
local ProfileStore = require("./ProfileStore")

export type Ctx = {
	profiles: ProfileStore.ProfileStore,
	trades: ProfileStore.Store, -- a separate data store for trade records
	now: () -> number,
}

export type Trade = {
	id: string,
	a: ProfileStore.Profile,
	b: ProfileStore.Profile,
	giveA: { string }, -- item ids A gives to B
	giveB: { string },
}

local TradeLedger = {}

local function owns(profile: ProfileStore.Profile, ids: { string }): boolean
	for _, id in ids do
		if profile.data.items[id] == nil or profile.data.locked[id] then
			return false
		end
	end
	return true
end

-- Applies a committed trade record to one side. Safe to call twice.
local function applySide(data: any, record: any, side: "a" | "b")
	local tradeId = record.id
	if data.applied[tradeId] then
		data.pending[tradeId] = nil
		return
	end
	local give = if side == "a" then record.giveA else record.giveB
	local get = if side == "a" then record.giveB else record.giveA
	for id in give do
		data.items[id] = nil
		data.locked[id] = nil
	end
	for id, defId in get do
		data.items[id] = defId
	end
	data.applied[tradeId] = record.at
	data.pending[tradeId] = nil
end

local function lockItems(data: any, ids: { string }, tradeId: string)
	data.pending[tradeId] = true
	for _, id in ids do
		data.locked[id] = tradeId
	end
end

local function unlock(data: any, tradeId: string)
	data.pending[tradeId] = nil
	for id, t in data.locked do
		if t == tradeId then
			data.locked[id] = nil
		end
	end
end

-- crashAfter (tests only): stop after this step number, as if the server died.
function TradeLedger.execute(ctx: Ctx, t: Trade, crashAfter: number?): (boolean, string)
	local crash = crashAfter or math.huge
	if not (t.a.active and t.b.active) then
		return false, "profile not active"
	end
	if not owns(t.a, t.giveA) or not owns(t.b, t.giveB) then
		return false, "items not available"
	end
	local function itemMap(profile: ProfileStore.Profile, ids: { string })
		local m = {}
		for _, id in ids do
			m[id] = profile.data.items[id]
		end
		return m
	end
	local record = {
		id = t.id,
		status = "committed",
		a = t.a.key,
		b = t.b.key,
		giveA = itemMap(t.a, t.giveA),
		giveB = itemMap(t.b, t.giveB),
		at = ctx.now(),
	}

	-- 0. Prepare.
	lockItems(t.a.data, t.giveA, t.id)
	lockItems(t.b.data, t.giveB, t.id)
	if not (ctx.profiles:save(t.a) and ctx.profiles:save(t.b)) then
		unlock(t.a.data, t.id)
		unlock(t.b.data, t.id)
		pcall(ctx.profiles.save, ctx.profiles, t.a)
		pcall(ctx.profiles.save, ctx.profiles, t.b)
		return false, "prepare failed"
	end
	if crash <= 0 then
		return false, "crashed after 0"
	end

	-- 1. Commit: the record is created only if nobody aborted it first.
	local created = false
	local ok = pcall(function()
		ctx.trades:updateAsync(t.id, function(existing)
			if existing ~= nil then
				return nil
			end
			created = true
			return record
		end)
	end)
	if not ok or not created then
		-- Not committed (or unknown): leave pending; recovery decides safely.
		return false, "commit failed"
	end
	if crash <= 1 then
		return false, "crashed after 1"
	end

	-- 2 and 3. Apply to each side and save. If a save fails here, the trade is
	-- still committed: recovery on that profile's next load finishes it.
	applySide(t.a.data, record, "a")
	ctx.profiles:save(t.a)
	if crash <= 2 then
		return false, "crashed after 2"
	end
	applySide(t.b.data, record, "b")
	ctx.profiles:save(t.b)
	if crash <= 3 then
		return false, "crashed after 3"
	end

	-- 4. Done (bookkeeping only; nothing depends on it).
	pcall(function()
		ctx.trades:updateAsync(t.id, function(existing)
			if existing then
				existing.status = "done"
			end
			return existing
		end)
	end)
	return true, "done"
end

-- Finishes or drops every pending trade of a freshly loaded profile.
-- Returns how many were completed and how many dropped.
function TradeLedger.recover(ctx: Ctx, profile: ProfileStore.Profile): (number, number)
	local completed, dropped = 0, 0
	for tradeId in table.clone(profile.data.pending) do
		local record = nil
		local ok = pcall(function()
			-- Abort it if it was never committed, so nobody can commit it later.
			ctx.trades:updateAsync(tradeId, function(existing)
				if existing == nil then
					return { id = tradeId, status = "aborted" }
				end
				return nil
			end)
			record = ctx.trades:getAsync(tradeId)
		end)
		if ok and record then
			if record.status == "aborted" then
				unlock(profile.data, tradeId)
				dropped += 1
			else
				local side: "a" | "b" = if record.a == profile.key then "a" else "b"
				applySide(profile.data, record, side)
				completed += 1
			end
		end
		-- If the store failed, leave it pending and try again next load.
	end
	if completed + dropped > 0 then
		ctx.profiles:save(profile)
	end
	return completed, dropped
end

return TradeLedger
```

### Walkthrough: why every crash point is safe

| Crash after | Trade record | Alice's saved profile | Bob's saved profile | Recovery does |
| --- | --- | --- | --- | --- |
| Step 0 (prepare) | Missing | Items locked, trade pending | Items locked, trade pending | Creates the record as aborted; both unlock. No trade. |
| Step 1 (commit) | Committed | Pending | Pending | Applies to both. Trade completes. |
| Step 2 (Alice applied) | Committed | Applied | Pending | Skips Alice (already applied); applies to Bob. |
| Step 3 (Bob applied) | Committed | Applied | Applied | Nothing to do except clear pending. |

The tests do exactly this: for each crash point, the first server stops, time passes until its locks are stale, a second server loads both players and runs recovery, and the test checks that every item exists in exactly one inventory, that either all items swapped or none did, and that nothing is left locked or pending. A final test shows the frozen-server case: recovery aborts an uncommitted trade, and the original server's late attempt to commit it is refused.

```luau
local Spec = require("./Spec")
local FakeDataStore = require("./FakeDataStore")
local ProfileStore = require("./ProfileStore")
local Migrations = require("./Migrations")
local TradeLedger = require("./TradeLedger")
local describe, it, expect = Spec.describe, Spec.it, Spec.expect

local function fakeClock(t)
	local clock = {}
	function clock.now() return t end
	function clock.advance(s) t += s end
	return clock
end

-- Schema history: v1 had coins only; v2 added items; v3 added trade bookkeeping.
local steps = {
	function(d) return { coins = d.coins, items = {} } end,
	function(d) return { coins = d.coins, items = d.items, pending = {}, locked = {}, applied = {} } end,
}
local function template()
	return { coins = 0, items = {}, pending = {}, locked = {}, applied = {} }
end
local function options()
	return { template = template, migrations = steps, staleAfter = 1800, retries = 3, sleep = function() end }
end

describe("Migrations", function()
	it("upgrades step by step from any old version", function()
		local data, v = Migrations.run({ coins = 5 }, 1, steps)
		expect(v).toBe(3)
		expect(data).toEqual({ coins = 5, items = {}, pending = {}, locked = {}, applied = {} })
	end)
	it("refuses data from a newer schema", function()
		expect(function() Migrations.run({}, 4, steps) end).toThrow("data is schema 4 but this server only knows up to 3")
	end)
end)

describe("ProfileStore session locking", function()
	it("creates, migrates and locks a profile", function()
		local store = FakeDataStore.new()
		store.values.user_1 = { data = { coins = 50 }, schema = 1 }
		local ps = ProfileStore.new(store, fakeClock(1000), "server-a", options())
		local r = ps:load("user_1")
		expect(r.ok).toBe(true)
		expect(r.profile.data.coins).toBe(50)
		expect(store:peek("user_1").lock).toEqual({ server = "server-a", at = 1000 })
		expect(store:peek("user_1").schema).toBe(3)
	end)
	it("refuses a second server while the lock is fresh, allows it once stale", function()
		local store, clock = FakeDataStore.new(), fakeClock(1000)
		local a = ProfileStore.new(store, clock, "server-a", options())
		local b = ProfileStore.new(store, clock, "server-b", options())
		expect(a:load("user_1").ok).toBe(true)
		local refused = b:load("user_1")
		expect(refused.ok).toBe(false)
		expect(refused.reason).toBe("locked by server-a")
		clock.advance(1801)
		expect(b:load("user_1").ok).toBe(true)
	end)
	it("stops a server that lost its lock from overwriting newer data", function()
		local store, clock = FakeDataStore.new(), fakeClock(1000)
		local a = ProfileStore.new(store, clock, "server-a", options())
		local b = ProfileStore.new(store, clock, "server-b", options())
		local pa = a:load("user_1").profile
		clock.advance(2000) -- server-a froze; its lock went stale
		local pb = b:load("user_1").profile
		pb.data.coins = 999
		expect(b:save(pb)).toBe(true)
		pa.data.coins = 1 -- server-a wakes up with old data
		expect(a:save(pa)).toBe(false)
		expect(pa.lostLock).toBe(true)
		expect(store:peek("user_1").data.coins).toBe(999)
	end)
	it("retries through two store errors", function()
		local store = FakeDataStore.new()
		store:failNext(2)
		local ps = ProfileStore.new(store, fakeClock(0), "s", options())
		expect(ps:load("user_9").ok).toBe(true)
	end)
	it("treats a release that errored after committing as released", function()
		local store, clock = FakeDataStore.new(), fakeClock(0)
		local ps = ProfileStore.new(store, clock, "s", options())
		local p = ps:load("user_2").profile
		p.data.coins = 7
		store.failAfterWrite = true
		expect(ps:release(p)).toBe(true)
		expect(p.lostLock).toBe(false)
		expect(store:peek("user_2").lock).toBeNil()
		expect(store:peek("user_2").data.coins).toBe(7)
	end)
end)

-- A world with two players on server-a, each owning two items.
local function tradeWorld()
	local profilesStore, tradesStore, clock = FakeDataStore.new(), FakeDataStore.new(), fakeClock(5000)
	local a = ProfileStore.new(profilesStore, clock, "server-a", options())
	local ctx = { profiles = a, trades = tradesStore, now = clock.now }
	local pa = a:load("alice").profile
	local pb = a:load("bob").profile
	pa.data.items = { ["i-sword"] = "pulse_rifle", ["i-cape"] = "founders_cape" }
	pb.data.items = { ["i-gem"] = "void_gem", ["i-scrap"] = "scrap_metal" }
	a:save(pa) a:save(pb)
	return { store = profilesStore, trades = tradesStore, clock = clock, ctx = ctx, pa = pa, pb = pb }
end

local function itemsOf(store, key) return store:peek(key).data.items end

describe("TradeLedger", function()
	it("swaps items when nothing goes wrong", function()
		local w = tradeWorld()
		local ok = TradeLedger.execute(w.ctx, { id = "t1", a = w.pa, b = w.pb, giveA = { "i-sword" }, giveB = { "i-gem" } })
		expect(ok).toBe(true)
		expect(itemsOf(w.store, "alice")).toEqual({ ["i-cape"] = "founders_cape", ["i-gem"] = "void_gem" })
		expect(itemsOf(w.store, "bob")).toEqual({ ["i-scrap"] = "scrap_metal", ["i-sword"] = "pulse_rifle" })
	end)
	it("refuses items that are locked in another pending trade", function()
		local w = tradeWorld()
		TradeLedger.execute(w.ctx, { id = "t1", a = w.pa, b = w.pb, giveA = { "i-sword" }, giveB = { "i-gem" } }, 0)
		local ok, why = TradeLedger.execute(w.ctx, { id = "t2", a = w.pa, b = w.pb, giveA = { "i-sword" }, giveB = {} })
		expect(ok).toBe(false)
		expect(why).toBe("items not available")
	end)

	-- The key property: crash after any step, recover on another server, and
	-- every item exists exactly once, all swapped or none.
	for crashAfter = 0, 3 do
		it("conserves items after a crash at step " .. crashAfter, function()
			local w = tradeWorld()
			TradeLedger.execute(w.ctx, { id = "t1", a = w.pa, b = w.pb, giveA = { "i-sword" }, giveB = { "i-gem" } }, crashAfter)
			-- server-a dies. Half an hour later, both players join server-b.
			w.clock.advance(1801)
			local b = ProfileStore.new(w.store, w.clock, "server-b", options())
			local ctxB = { profiles = b, trades = w.trades, now = w.clock.now }
			local pa, pb = b:load("alice").profile, b:load("bob").profile
			TradeLedger.recover(ctxB, pa)
			TradeLedger.recover(ctxB, pb)
			local all = {}
			for _, key in { "alice", "bob" } do
				for id, def in itemsOf(w.store, key) do
					expect(all[id]).toBeNil() -- never in both
					all[id] = key
				end
			end
			expect(all["i-sword"] ~= nil and all["i-gem"] ~= nil and all["i-cape"] ~= nil and all["i-scrap"] ~= nil).toBe(true)
			local swapped = all["i-sword"] == "bob"
			expect(all["i-gem"] == (if swapped then "alice" else "bob")).toBe(true)
			expect(swapped).toBe(crashAfter >= 1) -- committed at step 1
			expect(w.store:peek("alice").data.pending).toEqual({})
			expect(w.store:peek("bob").data.locked).toEqual({})
		end)
	end

	it("a slow server cannot commit a trade that recovery aborted", function()
		local w = tradeWorld()
		-- server-a prepares, then stalls before committing...
		TradeLedger.execute(w.ctx, { id = "t1", a = w.pa, b = w.pb, giveA = { "i-sword" }, giveB = { "i-gem" } }, 0)
		w.clock.advance(1801)
		local b = ProfileStore.new(w.store, w.clock, "server-b", options())
		local ctxB = { profiles = b, trades = w.trades, now = w.clock.now }
		local pa = b:load("alice").profile
		local _, dropped = TradeLedger.recover(ctxB, pa)
		expect(dropped).toBe(1)
		-- ...and wakes up trying to commit the same trade: refused.
		local created = false
		w.trades:updateAsync("t1", function(existing)
			if existing ~= nil then return nil end
			created = true
			return { id = "t1", status = "committed" }
		end)
		expect(created).toBe(false)
		expect(w.trades:peek("t1").status).toBe("aborted")
	end)
end)
Spec.run()
```

All 14 tests in this file pass.

The `applied` set would grow forever, so entries older than 30 days are pruned on load. A trade older than 30 days that is still pending in some profile is a bug worth an alert, not something to apply silently.

## 9.9 Wiring it into the game

The profile service around `ProfileStore` handles the player lifecycle:

```luau
--!strict
-- ServerScriptService/Server/Services/Profile/ProfileService (Studio)
local Players = game:GetService("Players")
local HttpService = game:GetService("HttpService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")

local ProfileStore = require(ReplicatedStorage.Shared.Util.ProfileStore)
local TradeLedger = require(ServerScriptService.Server.Services.Trade.TradeLedger)
local DataStoreAdapter = require(ServerScriptService.Server.Adapters.DataStoreAdapter)
local Schema = require(ServerScriptService.Server.Services.Profile.Schema)

local SERVER_ID = HttpService:GenerateGUID(false)
local clock = { now = os.time }
local store = ProfileStore.new(DataStoreAdapter.new("Profiles_v1"), clock, SERVER_ID, {
	template = Schema.template,
	migrations = Schema.migrations,
	staleAfter = 1800,
})
local tradeCtx = { profiles = store, trades = DataStoreAdapter.new("Trades_v1"), now = os.time }

local profiles: { [Player]: ProfileStore.Profile } = {}

local function onPlayerAdded(player: Player)
	local key = "user_" .. player.UserId
	local result
	for attempt = 1, 6 do
		result = store:load(key)
		if result.ok or not string.find(result.reason, "locked by", 1, true) then
			break
		end
		task.wait(5) -- the previous server is probably still saving
	end
	if not result.ok then
		player:Kick("Your data could not be loaded. Please rejoin in a minute.")
		return
	end
	if player.Parent ~= Players then
		store:release(result.profile) -- left while loading
		return
	end
	TradeLedger.recover(tradeCtx, result.profile)
	profiles[player] = result.profile
	player:SetAttribute("ProfileLoaded", true)
end

local function onPlayerRemoving(player: Player)
	local profile = profiles[player]
	if profile then
		profiles[player] = nil
		store:release(profile)
	end
end

Players.PlayerAdded:Connect(onPlayerAdded)
Players.PlayerRemoving:Connect(onPlayerRemoving)

-- Autosave every 60 seconds, spread out so saves do not all land at once.
task.spawn(function()
	while true do
		task.wait(60)
		for player, profile in profiles do
			if not store:save(profile) and profile.lostLock then
				profiles[player] = nil
				player:Kick("Your data is open on another server. Please rejoin.")
			end
			task.wait(0.5)
		end
	end
end)

-- On shutdown, release every profile in parallel. The engine allows about
-- 30 seconds for BindToClose callbacks before closing the server.
game:BindToClose(function()
	local remaining = 0
	for player, profile in profiles do
		remaining += 1
		task.spawn(function()
			store:release(profile)
			remaining -= 1
		end)
	end
	local started = os.clock()
	while remaining > 0 and os.clock() - started < 25 do
		task.wait(0.1)
	end
end)
```

Two details are easy to miss. The player may leave while their profile is loading, so `onPlayerAdded` checks `player.Parent` after the load and releases at once. And on shutdown, profiles are released in parallel: thirty sequential saves of one second each would not finish before the server closes.

If you prefer a library, ProfileStore by MAD STUDIO (the successor to ProfileService) implements session locking, autosaving and shutdown handling and is widely used. The first book's Chapter 20 showed it. Building your own, as here, is worth it when you need protocols the library does not provide, such as the trade ledger, or want everything testable against fakes.

## 9.10 Personal data, versions and rollbacks

Three more tools from the data store API matter at scale:

- **User ids on writes.** `UpdateAsync` and `SetAsync` can associate the keys you write with user ids (the callback's second return value, or `DataStoreSetOptions`). Associate each profile key with its player's user id. When Roblox forwards a right-to-erasure request for a user, you then know exactly which keys hold their data and can remove them, which privacy law requires. Handle these requests promptly, and remove the user from analytics exports too.
- **Versions.** The first write to a key in each UTC hour creates a backup version, kept for 30 days after it is overwritten. `ListVersionsAsync` lists a key's versions and `GetVersionAsync` reads one. That is your undo for a single player: if a bug wiped someone's inventory, you can find the version from before the bug and restore it (through the profile store, with the lock rules, so you do not overwrite a live session).
- **Listing keys.** `ListKeysAsync` with a prefix lists keys, which audit and migration jobs use. Listing has a low budget (5 + 2 per player per minute per server), so run such jobs slowly, from a dedicated server or through Open Cloud, never from gameplay code.

Rollback after a game-wide bug (a broken migration that corrupted every profile it touched) needs a plan before it happens. Rift Raiders logs the schema version and server version on every save, so it can find every affected key, and has a tested script that restores each one from the last version before the bad release.

## 9.11 An economy audit log

Every change to a player's items or currency is recorded in a compact log: who, what, how much, why (`craft`, `trade:t-8c1...`, `purchase:receipt-...`) and when. The log goes to an external analytics store through `HttpService`, or into an `AnalyticsService` economy event (Chapter 16), not into the profile itself, which would grow without limit.

The log makes three jobs possible: answering a support ticket ("where did my rifle go?"), detecting duplication (the same item id appearing in two inventories, or currency appearing with no source), and measuring the economy (Chapter 16). When a duplication bug is found, the log is how you find every copy it made.

## 9.12 Common mistakes

| Mistake | What goes wrong | Fix |
| --- | --- | --- |
| `GetAsync` to check a lock, then `SetAsync` | Another server writes in between; both think they own the profile | Check and write inside one `UpdateAsync` callback |
| Reading locks through the 4-second cache | Decisions on stale data | `UseCache = false` for lock reads |
| Playing with a blank profile after a load failure | The blank profile is saved over the real one | Kick and ask the player to rejoin; never save an unloaded profile |
| Retrying non-idempotent updates | A grant applies twice after a timeout that had succeeded | Record applied operation ids; make callbacks idempotent |
| Editing shipped migration steps | Old saves upgrade differently from new ones | Steps are immutable; add new steps |
| Old servers saving new-schema data | New fields silently dropped during rolling updates | Refuse to load newer schemas |
| Swapping trade items with two plain saves | A crash between them duplicates or destroys items | A commit record and idempotent apply, with recovery on load |
| Sequential saves in `BindToClose` | Some players are not saved before shutdown | Release in parallel, with a deadline |

## Exercises

1. **Idempotent grants.** Write `grantOnce(profileData, grantId, coins)` that adds coins only if `grantId` has not been applied, recording it in a `grants` table. Use it with `FakeDataStore.failAfterWrite` to show that a retried grant after a "failed but succeeded" write adds the coins once.
2. **A migration with a test.** Rift Raiders' version 4 renames `coins` to `credits` and moves item rarity into each item (`items[id] = { def = defId, rarity = "rare" }`, looking rarity up from a catalogue passed to the step). Write the step and a test that runs a version-1 profile through all four steps.
3. **Lock refresh.** `ProfileStore` refreshes the lock only when saving. Explain what happens if autosave is disabled and a player stays for 45 minutes, then write a test that shows it with the fake clock.
4. **Two trades at once.** Alice offers her rifle to Bob and, at the same moment, to Carol, in two trades that both reach `execute`. Show, with a test, which one succeeds and why the other fails.
5. **Duplicate detector.** Write `findDuplicates(profiles)` that takes a list of `{ key, items }` and returns every item id that appears in more than one profile, with the keys that hold it. Make it run in time proportional to the total number of items.
