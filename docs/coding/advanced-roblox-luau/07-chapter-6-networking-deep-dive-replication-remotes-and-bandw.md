# Chapter 6: Networking deep dive: replication, remotes and bandwidth


Every byte a server sends costs something: the player's data plan, the server's outgoing bandwidth, and above all time, because a full network link queues messages behind each other and the game feels laggy long before anything is "broken". Chapter 8 of the first book covered remotes and what replicates on its own. This chapter is about doing it at scale: what the engine sends for you and what it costs, how to measure traffic, how to pack data into compact binary messages with buffers, how to send only what changed with delta snapshots, and how to send each player only what is near them.

The goal for Rift Raiders is concrete: 300 drones moving in a rift, replicated to every player in the zone, inside a budget that leaves room for everything else.

## 6.1 What the engine already replicates

Roblox replicates the data model from server to clients automatically: when the server creates an instance in `Workspace` or `ReplicatedStorage`, or changes a property or attribute on one, clients receive the change. That is the right tool for most things, but it has costs worth knowing:

- **Every property change is a message.** A server script that sets a drone model's `CFrame` 60 times a second sends 60 updates a second to every client that has that model, for every drone.
- **Physics is replicated separately.** Unanchored parts simulated by the server send their physics state on their own schedule; parts owned by a client send theirs from that client (Chapter 7 explains why server authority changes this).
- **Instance creation is expensive.** Creating a model sends its whole tree. Destroying and recreating models for pooled effects is much more expensive than moving them.
- **Streaming limits what each client has.** With `StreamingEnabled` (required for server authority and recommended for any large map), clients only receive instances within their streaming radius. A client cannot see, or be sent, a drone model it has not streamed in.

So the engine's replication is good for things that change rarely (map pieces, doors, scoreboards, attributes), and wasteful for many small things that change every frame. For those, Rift Raiders replicates **data**, not instances: the server sends compact snapshots of drone state, and each client creates and moves its own drone models locally.

## 6.2 Measuring network traffic

You cannot manage what you do not measure. Three tools:

1. **The Developer Console's network view** (press F9 in a running game, or open it from the settings menu) shows data sent and received per second, on the client and, for developers, on the server. Watch it during a busy moment, not an idle one.
2. **Studio's network statistics** while testing with **Clients and Servers** show the same numbers per test client.
3. **Your own counters.** Wrap every remote send in one module (Section 6.8) and count bytes per remote per second. The engine cannot tell you which feature is expensive; your counters can.

Rift Raiders sets itself a budget per client for steady gameplay and treats it as a test: the networking budget is a number on a dashboard, like frame time. A budget makes trade-offs explicit. If drones take 60 percent of it, a new feature has to justify the rest.

## 6.3 What remote arguments cost

`RemoteEvent:FireClient(player, ...)` serialises its arguments. The exact format is internal to Roblox and can change, but its broad behaviour is documented and observable:

- **Each value carries a type tag** before its data. Many small arguments cost more than one packed argument.
- **Tables are sent key by key.** A dictionary of 300 entries, each a table with five named fields, sends every field name for every entry, 1,500 strings.
- **Mixed tables lose data.** A table with both array entries and string keys, or with non-string, non-integer keys, is not sent as you expect. Keep remote tables either pure arrays or pure string-keyed dictionaries.
- **Metatables are stripped**, and functions cannot be sent.
- **Instances are sent as references.** The receiver gets the same instance only if it already exists on the receiver's side; otherwise the argument arrives as `nil`. With streaming, a model far from the player may not exist on that client.
- **Buffers are sent as bytes**, and the engine compresses some argument types, including buffers. A buffer is the most compact way to send structured data.

`UnreliableRemoteEvent` has one more rule: an event whose payload is larger than 1,000 bytes is dropped. Because of compression you cannot always know the final size before sending, so keep unreliable messages comfortably under the limit.

## 6.4 Binary messages with buffers

A `buffer` is a fixed-size block of bytes with functions to read and write numbers and strings at given offsets. Writing a message by hand with offsets is error-prone, so Rift Raiders uses a small writer and reader pair, `Codec`, that tracks the position and grows the buffer as needed:

```luau
--!strict
-- Codec: write and read compact binary messages with Luau buffers.
-- Writer grows its buffer as needed; Reader reads in the same order.
-- Runs in any Luau.

local Codec = {}

export type Writer = { buf: buffer, at: number }
export type Reader = { buf: buffer, at: number }

function Codec.writer(capacity: number?): Writer
	return { buf = buffer.create(capacity or 64), at = 0 }
end

local function ensure(w: Writer, bytes: number)
	local needed = w.at + bytes
	local size = buffer.len(w.buf)
	if needed <= size then
		return
	end
	local newSize = size * 2
	while newSize < needed do
		newSize *= 2
	end
	local bigger = buffer.create(newSize)
	buffer.copy(bigger, 0, w.buf, 0, w.at)
	w.buf = bigger
end

function Codec.u8(w: Writer, v: number)
	ensure(w, 1)
	buffer.writeu8(w.buf, w.at, v)
	w.at += 1
end

function Codec.u16(w: Writer, v: number)
	ensure(w, 2)
	buffer.writeu16(w.buf, w.at, v)
	w.at += 2
end

function Codec.i16(w: Writer, v: number)
	ensure(w, 2)
	buffer.writei16(w.buf, w.at, v)
	w.at += 2
end

function Codec.u32(w: Writer, v: number)
	ensure(w, 4)
	buffer.writeu32(w.buf, w.at, v)
	w.at += 4
end

function Codec.f32(w: Writer, v: number)
	ensure(w, 4)
	buffer.writef32(w.buf, w.at, v)
	w.at += 4
end

-- Unsigned integer in 7-bit groups (LEB128): 0-127 in 1 byte, up to 16383 in 2.
function Codec.varint(w: Writer, v: number)
	assert(v >= 0 and v % 1 == 0, "varint needs a non-negative integer")
	repeat
		local byte = v % 128
		v = v // 128
		Codec.u8(w, if v > 0 then byte + 128 else byte)
	until v == 0
end

function Codec.str(w: Writer, s: string)
	Codec.varint(w, #s)
	ensure(w, #s)
	buffer.writestring(w.buf, w.at, s)
	w.at += #s
end

-- A float in [-range, range) stored in 16 bits. Precision is range / 32768.
function Codec.quantized16(w: Writer, v: number, range: number)
	local q = math.floor(v / range * 32768 + 0.5)
	Codec.i16(w, math.clamp(q, -32768, 32767))
end

-- Returns an exact-size copy of what was written.
function Codec.finish(w: Writer): buffer
	local out = buffer.create(w.at)
	buffer.copy(out, 0, w.buf, 0, w.at)
	return out
end

function Codec.reader(buf: buffer): Reader
	return { buf = buf, at = 0 }
end

local function need(r: Reader, bytes: number)
	if r.at + bytes > buffer.len(r.buf) then
		error("message too short", 0)
	end
end

function Codec.readU8(r: Reader): number
	need(r, 1)
	local v = buffer.readu8(r.buf, r.at)
	r.at += 1
	return v
end

function Codec.readU16(r: Reader): number
	need(r, 2)
	local v = buffer.readu16(r.buf, r.at)
	r.at += 2
	return v
end

function Codec.readI16(r: Reader): number
	need(r, 2)
	local v = buffer.readi16(r.buf, r.at)
	r.at += 2
	return v
end

function Codec.readU32(r: Reader): number
	need(r, 4)
	local v = buffer.readu32(r.buf, r.at)
	r.at += 4
	return v
end

function Codec.readF32(r: Reader): number
	need(r, 4)
	local v = buffer.readf32(r.buf, r.at)
	r.at += 4
	return v
end

function Codec.readVarint(r: Reader): number
	local result, scale = 0, 1
	for _ = 1, 8 do
		local byte = Codec.readU8(r)
		result += (byte % 128) * scale
		if byte < 128 then
			return result
		end
		scale *= 128
	end
	error("varint too long", 0)
end

function Codec.readStr(r: Reader, maxLength: number): string
	local n = Codec.readVarint(r)
	if n > maxLength then
		error("string too long", 0)
	end
	need(r, n)
	local s = buffer.readstring(r.buf, r.at, n)
	r.at += n
	return s
end

function Codec.readQuantized16(r: Reader, range: number): number
	return Codec.readI16(r) / 32768 * range
end

return Codec
```

The choices that make messages small:

- **Fixed-width integers sized to the data.** A health from 0 to 255 is one byte (`u8`), not an 8-byte number.
- **Varints for counts and ids.** Most counts and ids are small. A varint (variable-length integer) stores 7 bits per byte and uses the top bit to say "more bytes follow", so 0 to 127 take one byte and up to 16,383 take two.
- **Quantised positions.** A drone's position inside a zone needs about a sixteenth of a stud of precision, not a 64-bit float's fifteen digits. `quantized16` maps a range of plus or minus 2,048 studs onto a 16-bit integer, giving a precision of 2,048 / 32,768 = 1/16 stud. Three of them store a position in 6 bytes instead of 24.
- **The reader validates as it goes.** Every read checks there are enough bytes left, `readStr` refuses strings longer than the caller allows, and `readVarint` refuses absurdly long encodings. A client can send any bytes it likes, so the server's reader must fail cleanly on garbage (Chapter 7).

## 6.5 Snapshots and delta compression

A **snapshot** is the replicated state of every entity a client should know about, at one moment, numbered with a sequence number. Sending a full snapshot every frame would be simple and wasteful: most drones do not change health most of the time, and a drone that is hovering in place has not moved. **Delta compression** sends only the differences from a **baseline**, a snapshot the client has confirmed it received:

1. The server sends snapshot 8 as a delta against snapshot 7.
2. The client applies it to its stored copy of 7, producing 8, and tells the server (in its next input message) "latest snapshot I have: 8".
3. The server's next delta, snapshot 9, uses 8 as its baseline.
4. If a message is lost, the client never acknowledges it, so the server keeps using the last acknowledged baseline. Nothing breaks; deltas just get a little bigger until an acknowledgement arrives.

That is why deltas can travel over `UnreliableRemoteEvent`: a lost delta costs nothing but a little extra size in the next one. The server keeps the last 32 snapshots it sent each client, so it can build a delta against whichever one the client acknowledges.

The snapshot module encodes each entity with a network id (a small number the server assigns when the entity first becomes visible, not the ECS entity id), a flags byte saying which fields follow, and only the changed fields:

```luau
--!strict
-- Snapshot: encodes the replicated state of many entities, either in full or
-- as a delta against a baseline the client has confirmed it received.
-- Runs in any Luau.
local Codec = require("./Codec")

export type EntityState = { kind: number, x: number, y: number, z: number, health: number }
export type State = { [number]: EntityState } -- netId -> state

local Snapshot = {}

Snapshot.RANGE = 2048 -- positions are relative to the zone origin, within +/- 2048 studs
Snapshot.NO_BASELINE = 0xFFFF

local FLAG_NEW, FLAG_POS, FLAG_HEALTH = 1, 2, 4

-- Rounds a state the same way the encoder will, so server and client agree
-- exactly on what was sent (important for later deltas).
function Snapshot.quantize(s: EntityState): EntityState
	local r = Snapshot.RANGE
	local function q(v: number): number
		return math.clamp(math.floor(v / r * 32768 + 0.5), -32768, 32767) / 32768 * r
	end
	return { kind = s.kind, x = q(s.x), y = q(s.y), z = q(s.z), health = math.clamp(math.floor(s.health + 0.5), 0, 255) }
end

local function sortedKeys(t: { [number]: any }): { number }
	local keys = {}
	for k in t do
		table.insert(keys, k)
	end
	table.sort(keys)
	return keys
end

-- Encodes `current` against `baseline` (nil means send everything).
-- Both must already be quantized. Returns the bytes.
function Snapshot.encode(sequence: number, current: State, baseline: State?, baselineSeq: number?): buffer
	local w = Codec.writer(256)
	Codec.u16(w, sequence)
	Codec.u16(w, if baseline then assert(baselineSeq, "baselineSeq required") else Snapshot.NO_BASELINE)
	local base: State = baseline or {}

	local changed = {}
	for _, id in sortedKeys(current) do
		local now, before = current[id], base[id]
		local flags = 0
		if before == nil or before.kind ~= now.kind then
			flags = FLAG_NEW + FLAG_POS + FLAG_HEALTH
		else
			if before.x ~= now.x or before.y ~= now.y or before.z ~= now.z then
				flags += FLAG_POS
			end
			if before.health ~= now.health then
				flags += FLAG_HEALTH
			end
		end
		if flags ~= 0 then
			table.insert(changed, { id = id, flags = flags })
		end
	end

	Codec.varint(w, #changed)
	for _, entry in changed do
		local s = current[entry.id]
		Codec.varint(w, entry.id)
		Codec.u8(w, entry.flags)
		if bit32.btest(entry.flags, FLAG_NEW) then
			Codec.u8(w, s.kind)
		end
		if bit32.btest(entry.flags, FLAG_POS) then
			Codec.quantized16(w, s.x, Snapshot.RANGE)
			Codec.quantized16(w, s.y, Snapshot.RANGE)
			Codec.quantized16(w, s.z, Snapshot.RANGE)
		end
		if bit32.btest(entry.flags, FLAG_HEALTH) then
			Codec.u8(w, s.health)
		end
	end

	local removed = {}
	for _, id in sortedKeys(base) do
		if current[id] == nil then
			table.insert(removed, id)
		end
	end
	Codec.varint(w, #removed)
	for _, id in removed do
		Codec.varint(w, id)
	end
	return Codec.finish(w)
end

-- Reads the header only, so the client can find the right baseline first.
function Snapshot.header(buf: buffer): (number, number)
	local r = Codec.reader(buf)
	return Codec.readU16(r), Codec.readU16(r)
end

-- Decodes against the baseline the header names. Returns the full new state.
function Snapshot.decode(buf: buffer, baseline: State?): State
	local r = Codec.reader(buf)
	Codec.readU16(r)
	local baseSeq = Codec.readU16(r)
	if baseSeq ~= Snapshot.NO_BASELINE and baseline == nil then
		error("missing baseline " .. baseSeq, 0)
	end
	local out: State = {}
	for id, s in baseline or {} do
		out[id] = s -- states are immutable, so sharing is safe
	end
	local count = Codec.readVarint(r)
	if count > 4096 then
		error("too many entities", 0)
	end
	for _ = 1, count do
		local id = Codec.readVarint(r)
		local flags = Codec.readU8(r)
		local prev = out[id]
		local kind, x, y, z, health
		if bit32.btest(flags, FLAG_NEW) then
			kind = Codec.readU8(r)
		elseif prev then
			kind = prev.kind
		else
			error("update for unknown entity " .. id, 0)
		end
		if bit32.btest(flags, FLAG_POS) then
			x = Codec.readQuantized16(r, Snapshot.RANGE)
			y = Codec.readQuantized16(r, Snapshot.RANGE)
			z = Codec.readQuantized16(r, Snapshot.RANGE)
		else
			x, y, z = (prev :: EntityState).x, (prev :: EntityState).y, (prev :: EntityState).z
		end
		health = if bit32.btest(flags, FLAG_HEALTH) then Codec.readU8(r) else (prev :: EntityState).health
		out[id] = { kind = kind, x = x, y = y, z = z, health = health }
	end
	local removedCount = Codec.readVarint(r)
	for _ = 1, removedCount do
		out[Codec.readVarint(r)] = nil
	end
	return out
end

return Snapshot
```

Two details make it correct, not just small:

- **Quantise before comparing.** The server compares and stores the quantised state, exactly what the client will decode. If it compared raw positions, a drone that moved a thousandth of a stud would be marked changed but decode to the same value, and worse, the server's idea of the baseline would drift from the client's.
- **Deterministic order.** Entities are written in sorted id order. The format would work in any order, but sorted output makes golden tests (Section 4.6) possible and bugs reproducible.

The tests show the gain:

```luau
local Spec = require("./Spec")
local Codec = require("./Codec")
local Snapshot = require("./Snapshot")
local SpatialHash = require("./SpatialHash")
local Property = require("./Property")
local Rng = require("./Rng")
local describe, it, expect = Spec.describe, Spec.it, Spec.expect
local Gen = Property.Gen

describe("Codec", function()
	it("round-trips every field type", function()
		local w = Codec.writer(2) -- tiny, to force growth
		Codec.u8(w, 255) Codec.u16(w, 65535) Codec.i16(w, -300) Codec.u32(w, 4000000000)
		Codec.f32(w, 1.5) Codec.varint(w, 300) Codec.str(w, "rift") Codec.quantized16(w, 123.4, 2048)
		local r = Codec.reader(Codec.finish(w))
		expect(Codec.readU8(r)).toBe(255)
		expect(Codec.readU16(r)).toBe(65535)
		expect(Codec.readI16(r)).toBe(-300)
		expect(Codec.readU32(r)).toBe(4000000000)
		expect(Codec.readF32(r)).toBe(1.5)
		expect(Codec.readVarint(r)).toBe(300)
		expect(Codec.readStr(r, 10)).toBe("rift")
		expect(Codec.readQuantized16(r, 2048)).toBeNear(123.4, 2048 / 32768)
		expect(r.at).toBe(buffer.len(r.buf))
	end)
	it("uses 1 byte for small varints and 2 for 128 to 16383", function()
		for _, case in { { 0, 1 }, { 127, 1 }, { 128, 2 }, { 16383, 2 }, { 16384, 3 } } do
			local w = Codec.writer()
			Codec.varint(w, case[1])
			expect(w.at).toBe(case[2])
		end
	end)
	it("varints round-trip (property)", function()
		local report = Property.check(Gen.int(0, 2 ^ 40), function(n)
			local w = Codec.writer()
			Codec.varint(w, n)
			return Codec.readVarint(Codec.reader(Codec.finish(w))) == n
		end, 500, 2)
		expect(report.ok).toBe(true)
	end)
	it("rejects truncated messages and oversized strings", function()
		local w = Codec.writer()
		Codec.str(w, "hello world")
		local full = Codec.finish(w)
		expect(function() Codec.readStr(Codec.reader(full), 5) end).toThrow("string too long")
		local short = buffer.create(3)
		buffer.copy(short, 0, full, 0, 3)
		expect(function() Codec.readStr(Codec.reader(short), 50) end).toThrow("message too short")
	end)
end)

local function makeScene(rng, n)
	local state = {}
	for id = 1, n do
		state[id] = Snapshot.quantize({ kind = rng:int(1, 6), x = rng:int(-500, 500) + rng:next(),
			y = rng:int(0, 60) + rng:next(), z = rng:int(-500, 500) + rng:next(), health = rng:int(1, 100) })
	end
	return state
end

describe("Snapshot", function()
	it("full snapshot round-trips exactly after quantization", function()
		local rng = Rng.new(1)
		local scene = makeScene(rng, 300)
		local decoded = Snapshot.decode(Snapshot.encode(1, scene, nil), nil)
		expect(decoded).toEqual(scene)
	end)
	it("delta carries only changes, adds and removals", function()
		local rng = Rng.new(2)
		local base = makeScene(rng, 300)
		local nextState = table.clone(base)
		for id = 1, 30 do -- 30 drones move
			local s = base[id]
			nextState[id] = Snapshot.quantize({ kind = s.kind, x = s.x + 1.3, y = s.y, z = s.z - 0.7, health = s.health })
		end
		nextState[301] = Snapshot.quantize({ kind = 2, x = 0, y = 5, z = 0, health = 100 }) -- one spawns
		nextState[5] = nil -- one dies
		local delta = Snapshot.encode(8, nextState, base, 7)
		local decoded = Snapshot.decode(delta, base)
		expect(decoded).toEqual(nextState)
		local full = Snapshot.encode(8, nextState, nil)
		print(string.format("    300 entities: full %d bytes, delta %d bytes", buffer.len(full), buffer.len(delta)))
		expect(buffer.len(delta)).toBeLessThan(buffer.len(full) / 5)
	end)
	it("survives random scenes and random changes (property)", function()
		local report = Property.check(Gen.int(1, 1000000), function(seed)
			local rng = Rng.new(seed)
			local base = makeScene(rng, rng:int(0, 40))
			local nextState = {}
			for id, s in base do
				local roll = rng:int(1, 4)
				if roll == 1 then
					nextState[id] = Snapshot.quantize({ kind = s.kind, x = s.x + rng:next(), y = s.y, z = s.z, health = s.health })
				elseif roll == 2 then
					nextState[id] = Snapshot.quantize({ kind = s.kind, x = s.x, y = s.y, z = s.z, health = rng:int(0, 255) })
				elseif roll == 3 then
					nextState[id] = s
				end -- roll 4: removed
			end
			for id = 100, 100 + rng:int(0, 5) do
				nextState[id] = Snapshot.quantize({ kind = 1, x = rng:next() * 100, y = 0, z = 0, health = 50 })
			end
			return Spec.deepEqual(Snapshot.decode(Snapshot.encode(2, nextState, base, 1), base), nextState)
		end, 300, 4)
		expect(report.ok).toBe(true)
	end)
	it("refuses a delta without its baseline", function()
		local delta = Snapshot.encode(3, {}, {}, 2)
		expect(function() Snapshot.decode(delta, nil) end).toThrow("missing baseline 2")
	end)
end)

describe("SpatialHash", function()
	it("finds exactly the points within a radius after a distance check", function()
		local rng = Rng.new(5)
		local grid = SpatialHash.new(32)
		local points = {}
		for id = 1, 2000 do
			points[id] = { rng:int(-1000, 1000), rng:int(-1000, 1000) }
			grid:update(id, points[id][1], points[id][2])
		end
		local cx, cz, r = 100, -50, 120
		local fromGrid, brute = {}, {}
		grid:near(cx, cz, r, function(id)
			local p = points[id]
			if (p[1] - cx) ^ 2 + (p[2] - cz) ^ 2 <= r * r then fromGrid[id] = true end
		end)
		for id, p in points do
			if (p[1] - cx) ^ 2 + (p[2] - cz) ^ 2 <= r * r then brute[id] = true end
		end
		expect(fromGrid).toEqual(brute)
	end)
	it("moves and removes points between cells", function()
		local grid = SpatialHash.new(10)
		grid:update(1, 5, 5)
		grid:update(1, 95, 95)
		local found = {}
		grid:near(5, 5, 3, function(id) table.insert(found, id) end)
		expect(found).toEqual({})
		grid:remove(1)
		grid:near(95, 95, 3, function(id) table.insert(found, id) end)
		expect(found).toEqual({})
	end)
end)
Spec.run()
```

All ten tests pass. On the test scene of 300 entities, a full snapshot is **3,181 bytes**, about 10.6 bytes per entity. A typical delta, where 30 drones moved, one spawned and one died, is **250 bytes**, under a tenth of the full size and well inside the 1,000-byte limit for an unreliable event. A property test applies random moves, health changes, removals and spawns to random scenes and checks that decoding the delta always reproduces the new state exactly.

### Walkthrough: the snapshot pipeline in Rift Raiders

1. **Collect.** Each server tick (Rift Raiders replicates drones 20 times a second, not 60), `SnapshotService` builds each client's state from the ECS: every drone within that client's interest radius (Section 6.6), quantised.
2. **Choose a baseline.** Look up the client's last acknowledged sequence in the ring of recent snapshots. If it is missing (too old, or never acknowledged), send a full snapshot instead.
3. **Encode and size-check.** Encode the delta. If it is under 900 bytes, send it with an `UnreliableRemoteEvent`. If it is larger, which happens when a client first enters a zone, send it with the reliable `RemoteEvent` instead.
4. **Remember.** Store the state under its sequence number for that client.
5. **Client side.** Decode against the named baseline, store the result, create or destroy local drone models for added or removed network ids, and hand positions to the interpolation buffer (Chapter 8) so movement is smooth between snapshots.

```luau
--!strict
-- ServerScriptService/Server/Services/Rift/SnapshotService (Studio)
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Snapshot = require(ReplicatedStorage.Shared.Net.Snapshot)

local remotes = ReplicatedStorage.Shared.Net.Remotes
local reliable = remotes.SnapshotReliable :: RemoteEvent
local unreliable = remotes.Snapshot :: UnreliableRemoteEvent

type ClientState = {
	sequence: number,
	sent: { [number]: Snapshot.State }, -- sequence -> state, last 32 only
	acked: number?, -- latest sequence the client confirmed
}

local clients: { [Player]: ClientState } = {}
local HISTORY = 32
local UNRELIABLE_LIMIT = 900

local function send(player: Player, state: Snapshot.State)
	local c = clients[player]
	if not c then
		return
	end
	c.sequence = (c.sequence + 1) % 0xFFFF -- 0xFFFF is reserved for "no baseline"
	local baseline = if c.acked then c.sent[c.acked] else nil
	local bytes = Snapshot.encode(c.sequence, state, baseline, if baseline then c.acked else nil)
	if buffer.len(bytes) <= UNRELIABLE_LIMIT then
		unreliable:FireClient(player, bytes)
	else
		reliable:FireClient(player, bytes)
	end
	c.sent[c.sequence] = state
	c.sent[(c.sequence - HISTORY) % 0xFFFF] = nil
end

-- Called from the input handler when a client reports its latest snapshot.
local function acknowledge(player: Player, sequence: number)
	local c = clients[player]
	if c and c.sent[sequence] then
		c.acked = sequence
	end
end

return { send = send, acknowledge = acknowledge, clients = clients }
```

The acknowledgement handler only accepts sequences the server actually sent and still remembers. A client that lies about its acknowledgements can only make its own deltas wrong, which hurts nobody but itself.

## 6.6 Interest management

A rift zone is 1,500 studs across. A player cannot see or interact with a drone 800 studs away, so sending it is waste. **Interest management** decides, per client, which entities it should receive. The simplest useful rule is distance, with a margin so that entities do not flicker in and out at the boundary:

- Entities within 250 studs are always included.
- Entities between 250 and 300 studs stay included if they already were (hysteresis).
- Squad members are always included, at any distance, so the squad map works.

Checking every drone against every player is 300 times 40 = 12,000 distance checks per tick. A **spatial hash** reduces it: the world is divided into square cells, each entity is filed under its cell, and a query only examines the cells that overlap the search area.

```luau
--!strict
-- SpatialHash: buckets points into a grid of cells so "what is near here?"
-- checks a few cells instead of every entity.
-- Runs in any Luau.

local SpatialHash = {}
SpatialHash.__index = SpatialHash

type Fields = { cellSize: number, cells: { [number]: { [number]: true } }, where: { [number]: number } }
export type SpatialHash = setmetatable<Fields, typeof(SpatialHash)>

function SpatialHash.new(cellSize: number): SpatialHash
	return setmetatable({ cellSize = cellSize, cells = {}, where = {} }, SpatialHash)
end

-- Packs a cell's (x, z) into one number key. Supports +/- 2^20 cells per axis.
local function key(cx: number, cz: number): number
	return (cx + 1048576) * 2097152 + (cz + 1048576)
end

function SpatialHash.cellKey(self: SpatialHash, x: number, z: number): number
	return key(x // self.cellSize, z // self.cellSize)
end

function SpatialHash.update(self: SpatialHash, id: number, x: number, z: number)
	local k = self:cellKey(x, z)
	local old = self.where[id]
	if old == k then
		return
	end
	if old then
		local cell = self.cells[old]
		cell[id] = nil
		if next(cell) == nil then
			self.cells[old] = nil
		end
	end
	local cell = self.cells[k]
	if not cell then
		cell = {}
		self.cells[k] = cell
	end
	cell[id] = true
	self.where[id] = k
end

function SpatialHash.remove(self: SpatialHash, id: number)
	local k = self.where[id]
	if k then
		local cell = self.cells[k]
		cell[id] = nil
		if next(cell) == nil then
			self.cells[k] = nil
		end
		self.where[id] = nil
	end
end

-- Calls fn(id) for every id in cells overlapping the square around (x, z).
-- Callers do the exact distance check; cells are only a coarse filter.
function SpatialHash.near(self: SpatialHash, x: number, z: number, radius: number, fn: (number) -> ())
	local s = self.cellSize
	for cx = (x - radius) // s, (x + radius) // s do
		for cz = (z - radius) // s, (z + radius) // s do
			local cell = self.cells[key(cx, cz)]
			if cell then
				for id in cell do
					fn(id)
				end
			end
		end
	end
end

return SpatialHash
```

The cell size should be close to the typical query radius. With 32-stud cells and a 250-stud radius, each query examines a square of about 17 by 17 cells. The test checks that the grid, followed by an exact distance check, finds exactly the same entities as checking all 2,000 points by brute force.

Interest management interacts with deltas: an entity that leaves a client's interest set appears in the delta's removed list, and one that enters appears as new with all its fields. The snapshot format handles both without special cases, because each client's baseline is that client's own previous state.

## 6.7 Reliable and unreliable, side by side

Rift Raiders' rule for choosing a channel:

| Message | Channel | Why |
| --- | --- | --- |
| Drone snapshot deltas | `UnreliableRemoteEvent` | Newer replaces older; a lost one is repaired by the next |
| First snapshot on entering a zone | `RemoteEvent` | Too big for the unreliable limit, and needed once |
| Client inputs (Chapter 8) | `UnreliableRemoteEvent`, with the last few inputs repeated in each message | Inputs must arrive quickly; redundancy covers losses |
| Shots fired, items picked up, trade offers | `RemoteEvent` | Must arrive exactly once |
| Cosmetic effects (a spark, a hit marker) | `UnreliableRemoteEvent` | Late is useless; lost is harmless |
| Chat, notifications | `RemoteEvent` | Must arrive |

Unreliable messages can arrive out of order. The snapshot header's sequence number lets the client ignore a delta older than the newest one it has applied. Sequence numbers wrap at 0xFFFF, so compare them with wrap-around arithmetic: sequence `a` is newer than `b` if `(a - b) % 65535` is between 1 and 32767.

## 6.8 One outbox per client

Sending many small remote events in one frame costs more than sending one larger one, and makes traffic hard to measure. Rift Raiders routes all server-to-client game messages through an **outbox**: features append small encoded records during the frame, and one `Heartbeat` handler flushes each client's outbox as a single buffer. The outbox also counts bytes per feature, which is where the dashboard in Section 6.2 gets its numbers.

```luau
--!strict
-- ServerScriptService/Server/Net/Outbox (Studio)
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Codec = require(ReplicatedStorage.Shared.Net.Codec)

local remote = ReplicatedStorage.Shared.Net.Remotes.Batch :: RemoteEvent
local pending: { [Player]: Codec.Writer } = {}
local bytesByFeature: { [string]: number } = {}

local Outbox = {}

-- feature is a short name used only for statistics; kind is a message type byte.
function Outbox.push(player: Player, feature: string, kind: number, write: (Codec.Writer) -> ())
	local w = pending[player]
	if not w then
		w = Codec.writer(128)
		pending[player] = w
	end
	local before = w.at
	Codec.u8(w, kind)
	write(w)
	bytesByFeature[feature] = (bytesByFeature[feature] or 0) + (w.at - before)
end

function Outbox.stats(): { [string]: number }
	return table.clone(bytesByFeature)
end

RunService.Heartbeat:Connect(function()
	for player, w in pending do
		if player.Parent == Players then
			remote:FireClient(player, Codec.finish(w))
		end
	end
	table.clear(pending)
end)

return Outbox
```

The client reads the batch with a loop: read a kind byte, call that kind's decoder, repeat until the buffer is exhausted. A decoder that throws (a corrupt or malicious message) aborts the batch, and the client logs it rather than crashing.

## 6.9 Code generators: Zap and Blink

Writing encoders and decoders by hand is fine for a few message types and tedious for fifty. Two community tools, Zap and Blink, generate them: you describe each event's fields in a small schema language, and the tool writes buffer-based Luau code for both sides, with validation, so the server's decoder rejects malformed input. Both are well regarded; if Rift Raiders had a hundred event types, it would use one. The ideas in this chapter (types sized to the data, varints, quantisation, deltas) are what those generators do for you, and knowing them lets you read and debug what they produce.

## 6.10 Common mistakes

| Mistake | What goes wrong | Fix |
| --- | --- | --- |
| Setting a part's `CFrame` from the server every frame for many parts | Bandwidth grows with parts times frame rate times players | Replicate data at a lower rate; let clients move their own models |
| Sending dictionaries of tables through remotes | Every field name is sent for every entry | Arrays, or a buffer |
| Unreliable messages near 1,000 bytes | Some are dropped silently | Keep under about 900; fall back to reliable when larger |
| Comparing raw floats to detect changes | Endless "changes" that decode identically; baselines drift | Quantise first, compare quantised values |
| Trusting a client's acknowledgement blindly | A lying client makes the server build deltas against nothing | Accept only sequences the server sent and remembers |
| Deltas over unreliable remotes against an unacknowledged baseline | One lost message corrupts every later state | Delta only against acknowledged baselines |
| Instances as remote arguments with streaming on | The argument arrives as `nil` if the client has not streamed it in | Send ids or data, not instance references, for streamed content |

## Exercises

1. **Bit-packed flags.** The snapshot's flags byte uses three bits. Use the remaining five bits to send a `state` field with values 0 to 31 (idle, chasing, attacking and so on) without any extra byte, and update the tests. Use `bit32.band` and `bit32.lshift` or `buffer.writebits`.
2. **Sequence comparison.** Write `isNewer(a, b)` for 16-bit sequence numbers that wrap at 65535 (as in Section 6.7) and test it at the wrap point: 2 is newer than 65530, and 65530 is not newer than 2.
3. **Yaw in one byte.** Drones also have a heading (yaw) from 0 to 360 degrees. Encode it in one byte, decode it, and state the worst-case error in degrees. Explain why wrapping matters when interpolating between 359 degrees and 1 degree.
4. **Interest hysteresis.** Write a pure function `updateInterest(current, positions, playerPos, inner, outer)` that returns the new set of visible ids, using the 250/300-stud rule from Section 6.6. Test that an entity at 280 studs stays visible if it was visible and is not added if it was not.
5. **Budget arithmetic.** A client in a busy zone receives deltas of about 250 bytes at 20 per second, a full snapshot of 3,200 bytes every 30 seconds on average (zone changes, lost baselines), and 2 kilobytes per second of other traffic. Ignoring packet headers, what is its average receive rate in kilobytes per second? Which single change would cut it most?
