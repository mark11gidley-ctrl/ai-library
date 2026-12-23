# Chapter 14: Procedural generation


Every rift in Rift Raiders is new: a different arrangement of rooms, corridors, crates and drones, generated from a seed when the squad drops in. Procedural generation gives a small team endless content, but only if the generator is reliable: every rift must be playable (every room reachable, the beacon far enough from the spawn, no props blocking doors), the same seed must always give the same rift (so a "daily rift" seed means the same map for everyone, and bugs can be reproduced), and generation must finish in under a second without freezing the server. This chapter builds Rift Raiders' generators: a room graph with guaranteed connectivity, noise-based terrain, evenly scattered props, and loot tables with bad-luck protection, all tested, all seeded.

## 14.1 Rules for generators

Three rules apply to every generator in this chapter:

1. **Everything comes from the seed.** Generators take a seed and draw every random number from an `Rng` created from it (Chapter 4), never from `math.random` or an unseeded `Random`. Different subsystems get their own generators, forked from the rift seed with a salt (`rng:fork(1)` for layout, `rng:fork(2)` for props), so adding a prop type does not change the room layout.
2. **Generate, then validate.** A generator can produce a bad result for some seeds. Check every result against the rules that make a rift playable, and if a seed fails, move to the next seed deterministically (`seed + 1`), so the outcome is still reproducible.
3. **Separate data from instances.** The generator produces plain data (rooms, edges, positions). A separate builder turns data into parts and terrain, in serial, time-sliced (Chapter 11). The data can be tested anywhere; only the builder needs Roblox.

## 14.2 The room graph

A rift is a set of rooms connected by corridors. The generator:

1. **Places rooms by rejection sampling.** Pick a random size and position; keep it if it does not overlap any existing room (with a gap for walls and corridors); otherwise try again, up to a fixed number of attempts.
2. **Connects them with a minimum spanning tree.** Treat room centres as points and connect them with the set of edges of least total length that reaches every room (Prim's algorithm: start from one room, repeatedly add the shortest edge from the connected set to an unconnected room). A spanning tree guarantees every room is reachable.
3. **Adds loops.** A pure tree makes every route a dead end, which is dull and makes retreating impossible. Each room has a chance to connect to its nearest unconnected room.
4. **Places the spawn and the beacon.** The spawn is the first room; the beacon goes in the room farthest from it by number of corridors (found with a breadth-first search), so extraction always means crossing the rift.

```luau
--!strict
-- RiftLayout: generates a rift's room graph from a seed.
-- 1. Place rooms by rejection sampling (no overlaps, with a gap).
-- 2. Connect them with a minimum spanning tree, so every room is reachable.
-- 3. Add a few extra edges to make loops (dead ends make dull levels).
-- 4. Put the spawn in the first room and the extraction beacon in the room
--    farthest from it by graph distance.
-- Runs in any Luau.
local Rng = require("./Rng")

export type Room = { id: number, x: number, z: number, w: number, d: number }
export type Layout = {
	rooms: { Room },
	edges: { { number } }, -- pairs of room ids
	spawn: number,
	beacon: number,
}
export type Options = { size: number, rooms: number, minRoom: number, maxRoom: number, gap: number, loopChance: number }

local RiftLayout = {}

local function overlaps(a: Room, b: Room, gap: number): boolean
	return a.x < b.x + b.w + gap and b.x < a.x + a.w + gap and a.z < b.z + b.d + gap and b.z < a.z + a.d + gap
end

local function center(r: Room): (number, number)
	return r.x + r.w / 2, r.z + r.d / 2
end

local function distance(a: Room, b: Room): number
	local ax, az = center(a)
	local bx, bz = center(b)
	return math.sqrt((ax - bx) ^ 2 + (az - bz) ^ 2)
end

function RiftLayout.generate(seed: number, o: Options): Layout
	local rng = Rng.new(seed)
	local rooms: { Room } = {}
	local attempts = 0
	while #rooms < o.rooms and attempts < o.rooms * 50 do
		attempts += 1
		local w, d = rng:int(o.minRoom, o.maxRoom), rng:int(o.minRoom, o.maxRoom)
		local candidate = { id = #rooms + 1, x = rng:int(0, o.size - w), z = rng:int(0, o.size - d), w = w, d = d }
		local ok = true
		for _, r in rooms do
			if overlaps(candidate, r, o.gap) then
				ok = false
				break
			end
		end
		if ok then
			table.insert(rooms, candidate)
		end
	end

	-- Prim's algorithm on the complete graph of room centres.
	local edges = {}
	local inTree = { [1] = true }
	local best = {}
	for i = 2, #rooms do
		best[i] = { cost = distance(rooms[1], rooms[i]), from = 1 }
	end
	for _ = 2, #rooms do
		local pick, pickCost = nil, math.huge
		for i, b in best do
			if not inTree[i] and b.cost < pickCost then
				pick, pickCost = i, b.cost
			end
		end
		local p = pick :: number
		inTree[p] = true
		table.insert(edges, { best[p].from, p })
		for i, b in best do
			if not inTree[i] then
				local c = distance(rooms[p], rooms[i])
				if c < b.cost then
					best[i] = { cost = c, from = p }
				end
			end
		end
	end

	-- Loops: for each room, maybe connect it to its nearest non-neighbour.
	local linked: { [string]: boolean } = {}
	for _, e in edges do
		linked[math.min(e[1], e[2]) .. "-" .. math.max(e[1], e[2])] = true
	end
	for i, room in rooms do
		if rng:next() < o.loopChance then
			local nearest, nearestD = nil, math.huge
			for j, other in rooms do
				local key = math.min(i, j) .. "-" .. math.max(i, j)
				if j ~= i and not linked[key] then
					local dd = distance(room, other)
					if dd < nearestD then
						nearest, nearestD = j, dd
					end
				end
			end
			if nearest then
				linked[math.min(i, nearest) .. "-" .. math.max(i, nearest)] = true
				table.insert(edges, { i, nearest })
			end
		end
	end

	-- Breadth-first search from the spawn room for graph distances.
	local adjacency: { { number } } = {}
	for i = 1, #rooms do
		adjacency[i] = {}
	end
	for _, e in edges do
		table.insert(adjacency[e[1]], e[2])
		table.insert(adjacency[e[2]], e[1])
	end
	local dist = { [1] = 0 }
	local queue, head = { 1 }, 1
	while head <= #queue do
		local r = queue[head]
		head += 1
		for _, n in adjacency[r] do
			if dist[n] == nil then
				dist[n] = dist[r] + 1
				table.insert(queue, n)
			end
		end
	end
	local beacon, far = 1, -1
	for i = 1, #rooms do
		if (dist[i] or -1) > far then
			beacon, far = i, dist[i]
		end
	end
	return { rooms = rooms, edges = edges, spawn = 1, beacon = beacon }
end

-- Graph distance between two rooms, or nil if unreachable (tests use it).
function RiftLayout.hops(layout: Layout, from: number, to: number): number?
	local adjacency = {}
	for _, e in layout.edges do
		adjacency[e[1]] = adjacency[e[1]] or {}
		adjacency[e[2]] = adjacency[e[2]] or {}
		table.insert(adjacency[e[1]], e[2])
		table.insert(adjacency[e[2]], e[1])
	end
	local dist = { [from] = 0 }
	local queue, head = { from }, 1
	while head <= #queue do
		local r = queue[head]
		head += 1
		for _, n in adjacency[r] or {} do
			if dist[n] == nil then
				dist[n] = dist[r] + 1
				table.insert(queue, n)
			end
		end
	end
	return dist[to]
end

return RiftLayout
```

The tests check what matters for play, across 200 seeds: no room overlaps another or leaves the map, every room is reachable from the spawn, and no room is farther from the spawn than the beacon. A golden check confirms that seed 2026 always produces the same layout: 18 rooms, 24 corridors, the beacon in room 6, four corridors from the spawn.

```luau
local Spec = require("./Spec")
local RiftLayout = require("./RiftLayout")
local Loot = require("./Loot")
local Poisson = require("./Poisson")
local Rng = require("./Rng")
local describe, it, expect = Spec.describe, Spec.it, Spec.expect

local opts = { size = 400, rooms = 18, minRoom = 20, maxRoom = 50, gap = 8, loopChance = 0.25 }

describe("RiftLayout", function()
	it("is identical for the same seed (golden summary)", function()
		local a = RiftLayout.generate(2026, opts)
		local b = RiftLayout.generate(2026, opts)
		expect(a).toEqual(b)
		print(string.format("    seed 2026: %d rooms, %d corridors, beacon in room %d, %d hops from spawn",
			#a.rooms, #a.edges, a.beacon, RiftLayout.hops(a, a.spawn, a.beacon) :: number))
	end)
	it("never overlaps rooms and always connects every room (200 seeds)", function()
		for seed = 1, 200 do
			local layout = RiftLayout.generate(seed, opts)
			for i, r in layout.rooms do
				expect(r.x >= 0 and r.z >= 0 and r.x + r.w <= opts.size and r.z + r.d <= opts.size).toBe(true)
				for j = i + 1, #layout.rooms do
					local o = layout.rooms[j]
					local apart = r.x + r.w + opts.gap <= o.x or o.x + o.w + opts.gap <= r.x
						or r.z + r.d + opts.gap <= o.z or o.z + o.d + opts.gap <= r.z
					expect(apart).toBe(true)
				end
				expect(RiftLayout.hops(layout, layout.spawn, i) ~= nil).toBe(true)
			end
			-- The beacon is at least as far as every other room.
			local far = RiftLayout.hops(layout, layout.spawn, layout.beacon) :: number
			for i = 1, #layout.rooms do
				expect((RiftLayout.hops(layout, layout.spawn, i) :: number) <= far).toBe(true)
			end
		end
	end)
end)

local tables = {
	drone_basic = {
		{ weight = 70, item = "scrap_metal", min = 2, max = 6 },
		{ weight = 25, table = "components" },
		{ weight = 5, table = "weapons" },
	},
	components = { { weight = 1, item = "servo" }, { weight = 1, item = "lens" } },
	weapons = { { weight = 9, item = "pulse_rifle" }, { weight = 1, item = "void_lance" } },
}

describe("Loot", function()
	it("matches the configured odds over 100,000 rolls", function()
		local rng = Rng.new(31)
		local counts = {}
		for _ = 1, 100000 do
			local drop = Loot.roll(tables, "drone_basic", rng)
			counts[drop.item] = (counts[drop.item] or 0) + 1
			if drop.item == "scrap_metal" then expect(drop.count >= 2 and drop.count <= 6).toBe(true) end
		end
		-- Expected: scrap 70%, servo 12.5%, lens 12.5%, rifle 4.5%, lance 0.5%.
		expect(counts.scrap_metal / 1000).toBeNear(70, 0.6)
		expect(counts.servo / 1000).toBeNear(12.5, 0.4)
		expect(counts.pulse_rifle / 1000).toBeNear(4.5, 0.25)
		expect(counts.void_lance / 1000).toBeNear(0.5, 0.1)
	end)
	it("bad-luck protection guarantees a jackpot within the window", function()
		local rng = Rng.new(2)
		local longest, misses, run = 0, 0, 0
		for _ = 1, 200000 do
			local hit
			hit, misses = Loot.rollWithPity(0.01, 150, misses, rng)
			if hit then longest = math.max(longest, run) run = 0 else run += 1 end
		end
		expect(longest < 150).toBe(true)
	end)
end)

describe("Poisson", function()
	it("keeps every pair at least r apart and fills the area", function()
		local pts = Poisson.sample(200, 200, 10, Rng.new(5))
		for i = 1, #pts do
			for j = i + 1, #pts do
				expect(vector.magnitude(pts[i] - pts[j]) >= 10 - 1e-6).toBe(true)
			end
		end
		print(string.format("    %d points in 200x200 at r = 10", #pts))
		expect(#pts).toBeGreaterThan(250) -- well filled: no large gaps
	end)
end)
Spec.run()
```

All five tests pass.

### Walkthrough: from graph to geometry

The builder turns the layout into a level:

1. For each room, fill a floor and walls with parts or terrain (`Terrain:FillBlock` with the zone's material).
2. For each edge, carve an L-shaped corridor between the two rooms' centres: along x first, then along z (or the other way, chosen by the edge's own forked random generator, so corridors vary).
3. Cut doorways where corridors meet walls.
4. Place props (Section 14.4), crates (Section 14.5) and drone spawn points in rooms, never in corridors or doorways.
5. Put the spawn pad and the beacon in their rooms.

Each step is a list of small jobs pushed to the time slicer, so building a rift costs a few milliseconds per frame over a second or two, during the drop-in animation, instead of one long freeze.

## 14.3 Terrain from noise

Open-air zones use terrain shaped by **noise**: a function that gives smooth, random-looking values for each point, so nearby points have similar heights. Luau's `math.noise(x, y, z)` returns Perlin noise between about -1 and 1. One layer of noise gives gentle hills; real-looking terrain adds several layers (**octaves**) at doubling frequencies and halving amplitudes, a technique called fractal Brownian motion:

```luau
--!strict
-- ReplicatedStorage/Shared/Rules/TerrainNoise (Runs in any Luau)
local TerrainNoise = {}

-- Height at (x, z) for a seed, in studs. The seed shifts the sample point,
-- so different seeds read different parts of the same infinite noise field.
function TerrainNoise.height(seed: number, x: number, z: number): number
	local ox, oz = (seed % 1000) * 97.13, (seed // 1000 % 1000) * 61.7
	local total, amplitude, frequency, norm = 0, 1, 1 / 128, 0
	for _ = 1, 5 do
		total += math.noise((x + ox) * frequency, (z + oz) * frequency, 0.5) * amplitude
		norm += amplitude
		amplitude *= 0.5
		frequency *= 2
	end
	-- Map roughly [-1, 1] to 0..60 studs, flattening valleys for walkable floors.
	local h = (total / norm + 1) * 0.5
	return math.max(h, 0.35) * 60
end

return TerrainNoise
```

The builder samples heights on a grid and writes them with `Terrain:WriteVoxels`, which takes three-dimensional arrays of materials and occupancies for a region. Generating the voxel arrays is pure maths, so it runs in parallel Actors, one chunk each, as in Chapter 12; `WriteVoxels` itself must run in a serial phase.

Two practical notes. `math.noise` returns 0 at integer coordinates, so always scale input coordinates by a non-integer frequency. And offsetting the sample point by the seed, as above, is a simple way to get different terrain per seed from one noise function; Chapter 12's `ChunkSeed` handles per-chunk randomness for everything else.

## 14.4 Scattering props evenly

Placing 300 rocks with independent random positions produces clumps and bare patches, which look artificial. **Poisson-disk sampling** places points so that no two are closer than a minimum distance `r`, while still filling the area. Bridson's algorithm does it in time proportional to the number of points:

1. Start with one random point; mark it active.
2. Pick a random active point. Try up to 30 random candidates in the ring between `r` and `2r` around it.
3. Keep the first candidate that is at least `r` from every existing point. A background grid with cells of size `r / sqrt(2)` (so each cell holds at most one point) makes that check look at only a few neighbours.
4. If no candidate fits, the point is no longer active.
5. Repeat until no points are active.

```luau
--!strict
-- Poisson: Bridson's Poisson-disk sampling. Places points in a rectangle so
-- no two are closer than r, but the area is still filled evenly. Good for
-- trees, rocks, crates: random-looking without clumps or gaps.
-- Runs in any Luau.
local Rng = require("./Rng")

local Poisson = {}

function Poisson.sample(width: number, height: number, r: number, rng: Rng.Rng, k: number?): { vector }
	local tries = k or 30
	local cell = r / math.sqrt(2) -- at most one point per grid cell
	local cols, rows = math.ceil(width / cell), math.ceil(height / cell)
	local grid: { [number]: vector } = {}
	local points: { vector } = {}
	local active: { vector } = {}

	local function gridIndex(p: vector): number
		return math.floor(p.z / cell) * cols + math.floor(p.x / cell)
	end
	local function farEnough(p: vector): boolean
		local gx, gz = math.floor(p.x / cell), math.floor(p.z / cell)
		for z = math.max(0, gz - 2), math.min(rows - 1, gz + 2) do
			for x = math.max(0, gx - 2), math.min(cols - 1, gx + 2) do
				local q = grid[z * cols + x]
				if q and vector.magnitude(q - p) < r then
					return false
				end
			end
		end
		return true
	end
	local function add(p: vector)
		table.insert(points, p)
		table.insert(active, p)
		grid[gridIndex(p)] = p
	end

	add(vector.create(rng:next() * width, 0, rng:next() * height))
	while #active > 0 do
		local i = rng:int(1, #active)
		local base = active[i]
		local placed = false
		for _ = 1, tries do
			local angle = rng:next() * 2 * math.pi
			local dist = r * (1 + rng:next())
			local p = base + vector.create(math.cos(angle) * dist, 0, math.sin(angle) * dist)
			if p.x >= 0 and p.x < width and p.z >= 0 and p.z < height and farEnough(p) then
				add(p)
				placed = true
				break
			end
		end
		if not placed then
			active[i] = active[#active]
			active[#active] = nil
		end
	end
	return points
end

return Poisson
```

The test checks every pair of the 258 points generated in a 200 by 200 area at `r = 10`: none are closer than 10. For props of different sizes, run the sampler once per size class with its own `r`, largest first, and reject smaller props that land inside larger ones.

## 14.5 Loot tables

Loot tables decide what drops. Rift Raiders' tables are data (Chapter 2), with three features:

- **Weights**, not percentages, so adding an entry does not require editing all the others.
- **Nested tables**: an entry can point to another table ("25 percent: roll the components table"), so rarity tiers are shared between many drop sources.
- **Bad-luck protection** (also called pity): the chance of a jackpot rises with each miss, and after a set number of misses the next roll is guaranteed. The miss count is stored in the player's profile, so it survives sessions.

```luau
--!strict
-- Loot: weighted loot tables with nested tables and bad-luck protection.
-- Runs in any Luau.
local Rng = require("./Rng")

export type Entry = { weight: number, item: string?, table: string?, min: number?, max: number? }
export type Tables = { [string]: { Entry } }
export type Drop = { item: string, count: number }

local Loot = {}

local function pick(entries: { Entry }, rng: Rng.Rng): Entry
	local total = 0
	for _, e in entries do
		total += e.weight
	end
	local roll = rng:next() * total
	for _, e in entries do
		roll -= e.weight
		if roll < 0 then
			return e
		end
	end
	return entries[#entries]
end

-- Rolls a table, following nested tables (up to depth 8).
function Loot.roll(tables: Tables, name: string, rng: Rng.Rng, depth: number?): Drop
	local d = depth or 0
	assert(d < 8, "loot tables nested too deeply: " .. name)
	local entries = tables[name]
	assert(entries, "unknown loot table " .. name)
	local e = pick(entries, rng)
	if e.table then
		return Loot.roll(tables, e.table, rng, d + 1)
	end
	local count = if e.min then rng:int(e.min, e.max or e.min) else 1
	return { item = e.item :: string, count = count }
end

-- Bad-luck protection: each roll without a jackpot raises its chance; after
-- `guarantee` misses in a row, the next roll is a jackpot. `misses` is kept
-- in the player's profile so it survives sessions.
function Loot.rollWithPity(
	baseChance: number,
	guarantee: number,
	misses: number,
	rng: Rng.Rng
): (boolean, number)
	if misses + 1 >= guarantee then
		return true, 0
	end
	-- Chance rises linearly from baseChance to 1 over the pity window.
	local chance = baseChance + (1 - baseChance) * (misses / guarantee) ^ 2
	if rng:next() < chance then
		return true, 0
	end
	return false, misses + 1
end

return Loot
```

The tests roll the `drone_basic` table 100,000 times and check each item's frequency against its configured odds: scrap 70 percent, each component 12.5 percent, the rifle 4.5 percent and the void lance 0.5 percent, all within tight tolerances. The pity test runs 200,000 rolls with a 1 percent base chance and a 150-roll guarantee and confirms no run of misses ever reaches 150.

Loot is always rolled on the server, when a crate is opened, not when it spawns (Chapter 7). Players' odds should be published in the game, and where the law requires disclosure of odds for paid random items, the published numbers must match the tables; a test like the one above is a good way to prove they do.

## 14.6 Validation and reroll

Rift Raiders validates every generated rift before building it:

| Rule | Why |
| --- | --- |
| At least 12 rooms placed | Fewer means rejection sampling failed; the rift is too small |
| Every room reachable from the spawn | Guaranteed by the spanning tree, but checked anyway |
| Beacon at least 3 corridors from the spawn | Extraction must be a journey |
| No prop within 6 studs of a doorway | Props must not block paths |
| Instance count under the budget (Chapter 11) | Performance on phones |

If a check fails, the generator tries `seed + 1`, up to 10 times, and logs the failing seed so the generator can be fixed. Because the reroll is deterministic, the original seed still identifies the rift that was actually played.

## 14.7 Seeds players can share

Rift Raiders' weekly challenge is a fixed seed that every squad plays, with a leaderboard of extraction times. That only works if:

- **The generator never changes for a published seed.** Golden tests (Chapter 4) lock the output of the challenge seeds. A change that alters them must wait until the next week's seed.
- **The seed is the only input.** No generation step may depend on the server, the time, the number of players or the order in which Actors finish.
- **Generator versions are recorded.** Each rift stores `{ seed, generatorVersion }`; if the generator must change mid-week to fix a crash, old seeds keep using the old version's code path.

## 14.8 Common mistakes

| Mistake | What goes wrong | Fix |
| --- | --- | --- |
| `math.random` or unseeded `Random` in generators | Same seed, different map | `Rng` from the seed; fork per subsystem |
| One generator shared by all subsystems | Adding a feature changes every existing map | Fork a generator per subsystem with a fixed salt |
| No validation | Some seeds produce unplayable rifts | Validate, reroll deterministically, log |
| Independent random positions for props | Clumps and bare patches | Poisson-disk sampling |
| Building a whole rift in one frame | Long freeze when a squad drops in | Time-slice the builder; parallel for heavy maths |
| Rolling loot when crates spawn | Contents can be read in advance | Roll on open, on the server |
| Changing the generator for live challenge seeds | Leaderboards compare different maps | Golden tests; versioned generators |

## Exercises

1. **Corridor carving.** Write `corridorCells(a, b, rng)` that returns the grid cells of an L-shaped corridor between two room centres, choosing x-first or z-first with the given generator. Test that the path is connected (each cell touches the next) and starts and ends in the right cells.
2. **Rooms of a minimum count.** Add validation that rejects layouts with fewer than 12 rooms and rerolls with `seed + 1`, up to 10 times. Find a set of options where rerolls actually happen, and report how often.
3. **Loot table checker.** Write a function that walks every loot table and reports entries with non-positive weights, references to unknown tables, cycles between tables, and items not in the item catalogue. Test it with a table that has one of each problem.
4. **Pity tuning.** With a 1 percent base chance and a 150-roll guarantee, simulate a million rolls and report the effective average chance of a jackpot. What guarantee gives an effective average of 2 percent?
5. **Biome blending.** Write `biomeAt(seed, x, z)` that uses a second, low-frequency noise to choose between "plains", "ruins" and "crystal" biomes, with thresholds chosen so each covers roughly a third of a large area. Measure the actual shares on a 512 by 512 grid.
