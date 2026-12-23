# Chapter 12: Parallel Luau and Actors


Every phone sold today has several processor cores, and a Roblox server has several too, but by default all your scripts share one of them. Parallel Luau lets you use the others. It is not free speed: it has rules about what may run in parallel, costs for moving data between threads, and new classes of bugs. Used for the right jobs (procedural generation, AI perception, pathfinding requests, heavy maths) it can turn a 200-millisecond hitch into work that finishes in the background. Chapter 18 of the first book mentioned it in a paragraph. This chapter covers the model, the rules and the patterns, and makes Rift Raiders' rift generation parallel.

## 12.1 The model: Actors, serial and parallel phases

The facts, from Roblox's documentation:

- Code only runs in parallel if it is inside an **Actor**, an instance that groups scripts into a unit of isolation. Scripts inside the same Actor run one after another; different Actors can run at the same time on different threads. A script belongs to its closest ancestor Actor.
- Each frame has **serial** phases, where code runs one script at a time as usual, and **parallel** phases, where Actors' parallel work runs simultaneously.
- `task.desynchronize()` moves the running thread into the next parallel phase. `task.synchronize()` moves it back to serial. `RBXScriptSignal:ConnectParallel(fn)` connects a function that starts in parallel whenever the signal fires.
- **Writing to the data model is generally not allowed in parallel.** Computation happens in parallel; changes to instances happen after `task.synchronize()`.
- **`require` cannot be called in a parallel phase.** Require your modules at the top of the script, in serial.

Every engine API has a **thread safety** level:

| Level | In parallel |
| --- | --- |
| Unsafe | Cannot be used at all (the default for members with no stated level) |
| Read Parallel | Properties can be read but not written |
| Local Safe | Usable within the same Actor; other Actors can only read |
| Safe | Readable, writable and callable |

The engine detects unsafe access and blocks it with an error, so mistakes are loud rather than silent.

## 12.2 What is worth parallelising

Parallel Luau pays off when work is **heavy, independent and mostly computation**:

| Good candidates | Poor candidates |
| --- | --- |
| Procedural generation (noise, layouts, voxel data) | Code that mostly writes instances |
| AI perception: raycasts and overlap queries for many NPCs | Small jobs (the phase switches cost more than they save) |
| Pathfinding post-processing, steering for crowds | Code that needs results from other Actors immediately |
| Validating many client actions (hit checks) | Anything order-dependent across Actors |

Two costs decide it. **Switching phases** is not free, so tiny jobs should stay serial. And **moving data** between Actors copies it (messages) or synchronises access to it (shared tables), so a job whose input is huge and whose computation is small gains nothing.

## 12.3 Splitting work evenly

With a fixed set of workers, how you split the work matters. If chunks cost the same, split into contiguous ranges that differ in size by at most one. If they differ (a chunk full of ruins costs ten times an empty plain), assign the most expensive jobs first, each to the least-loaded worker. This greedy rule, called "longest processing time first", is guaranteed to finish within 4/3 of the best possible total time:

```luau
--!strict
-- Partition: splits work between a fixed number of workers (Actors).
-- Runs in any Luau.

local Partition = {}

-- Contiguous ranges of 1..n, as even as possible: sizes differ by at most 1.
function Partition.ranges(n: number, workers: number): { { first: number, last: number } }
	local out = {}
	local base, extra = n // workers, n % workers
	local first = 1
	for w = 1, workers do
		local size = base + (if w <= extra then 1 else 0)
		if size > 0 then
			table.insert(out, { first = first, last = first + size - 1 })
		end
		first += size
	end
	return out
end

-- Jobs with different costs: greedy "longest processing time first".
-- Each job goes to the worker with the least work so far. Returns, per
-- worker, the list of job indexes, and the largest total (the makespan).
function Partition.balance(costs: { number }, workers: number): ({ { number } }, number)
	local order = table.create(#costs)
	for i = 1, #costs do
		order[i] = i
	end
	table.sort(order, function(a, b)
		if costs[a] ~= costs[b] then
			return costs[a] > costs[b]
		end
		return a < b
	end)
	local loads = table.create(workers, 0)
	local assigned = {}
	for w = 1, workers do
		assigned[w] = {}
	end
	for _, job in order do
		local best = 1
		for w = 2, workers do
			if loads[w] < loads[best] then
				best = w
			end
		end
		loads[best] += costs[job]
		table.insert(assigned[best], job)
	end
	local makespan = 0
	for _, l in loads do
		makespan = math.max(makespan, l)
	end
	return assigned, makespan
end

return Partition
```

The tests check both functions on random inputs, including that the greedy balance never exceeds 4/3 of the theoretical lower bound (the larger of the average load and the biggest single job).

## 12.4 Determinism across Actors

When several workers generate a world, the order in which chunks finish depends on how the operating system schedules threads, which differs every run. If chunks drew numbers from one shared random generator, the world would differ every run too, and the same seed would no longer mean the same map. The fix is to give **each chunk its own random generator**, seeded from the world seed and the chunk's coordinates through a hash, so any worker can generate any chunk in any order and get the same result:

```luau
--!strict
-- ChunkSeed: derives an independent random seed for each chunk of a world
-- from the world seed and the chunk's coordinates. Any worker can generate
-- any chunk, in any order, and get the same result.
-- Runs in any Luau.
local Rng = require("./Rng")
local imul = Rng.imul

local ChunkSeed = {}

-- A small integer hash (from the "lowbias32" family): mixes bits so nearby
-- inputs give unrelated outputs.
function ChunkSeed.mix(x: number): number
	x = bit32.band(x, 0xFFFFFFFF)
	x = bit32.bxor(x, bit32.rshift(x, 16))
	x = imul(x, 0x7FEB352D)
	x = bit32.bxor(x, bit32.rshift(x, 15))
	x = imul(x, 0x846CA68B)
	x = bit32.bxor(x, bit32.rshift(x, 16))
	return x
end

function ChunkSeed.of(worldSeed: number, cx: number, cz: number): number
	local h = ChunkSeed.mix(worldSeed)
	h = ChunkSeed.mix(bit32.bxor(h, bit32.band(cx, 0xFFFFFFFF)))
	h = ChunkSeed.mix(bit32.bxor(h, imul(bit32.band(cz, 0xFFFFFFFF), 0x9E3779B1)))
	return h
end

-- Example chunk generator: a 16x16 height grid from the chunk's own Rng.
function ChunkSeed.generate(worldSeed: number, cx: number, cz: number): { number }
	local rng = Rng.new(ChunkSeed.of(worldSeed, cx, cz))
	local heights = table.create(256)
	for i = 1, 256 do
		heights[i] = rng:int(0, 40)
	end
	return heights
end

return ChunkSeed
```

```luau
local Spec = require("./Spec")
local Partition = require("./Partition")
local ChunkSeed = require("./ChunkSeed")
local Rng = require("./Rng")
local describe, it, expect = Spec.describe, Spec.it, Spec.expect

describe("Partition.ranges", function()
	it("covers 1..n exactly with sizes differing by at most 1", function()
		for n = 0, 50 do
			for workers = 1, 8 do
				local covered, sizes = 0, {}
				local expectedFirst = 1
				for _, r in Partition.ranges(n, workers) do
					expect(r.first).toBe(expectedFirst)
					expectedFirst = r.last + 1
					covered += r.last - r.first + 1
					table.insert(sizes, r.last - r.first + 1)
				end
				expect(covered).toBe(n)
				if #sizes > 0 then
					expect(math.max(table.unpack(sizes)) - math.min(table.unpack(sizes)) <= 1).toBe(true)
				end
			end
		end
	end)
end)

describe("Partition.balance", function()
	it("stays within 4/3 of the ideal makespan on random job costs", function()
		local rng = Rng.new(8)
		for _ = 1, 200 do
			local costs, total, biggest = {}, 0, 0
			for i = 1, rng:int(1, 60) do
				costs[i] = rng:int(1, 100)
				total += costs[i]
				biggest = math.max(biggest, costs[i])
			end
			local workers = rng:int(1, 8)
			local assigned, makespan = Partition.balance(costs, workers)
			local lowerBound = math.max(total / workers, biggest)
			expect(makespan <= lowerBound * 4 / 3 + 1e-9).toBe(true)
			local count = 0
			for _, jobs in assigned do count += #jobs end
			expect(count).toBe(#costs)
		end
	end)
end)

describe("ChunkSeed", function()
	it("gives the same chunk whatever order chunks are generated in", function()
		local forward, backward = {}, {}
		for cx = -3, 3 do for cz = -3, 3 do forward[cx .. "," .. cz] = ChunkSeed.generate(42, cx, cz) end end
		for cx = 3, -3, -1 do for cz = 3, -3, -1 do backward[cx .. "," .. cz] = ChunkSeed.generate(42, cx, cz) end end
		expect(forward).toEqual(backward)
	end)
	it("gives neighbouring chunks and seeds unrelated values", function()
		local seen = {}
		for cx = -50, 50 do
			for cz = -50, 50 do
				local s = ChunkSeed.of(42, cx, cz)
				expect(seen[s]).toBeNil()
				seen[s] = true
			end
		end
		expect(ChunkSeed.of(42, 0, 0) ~= ChunkSeed.of(43, 0, 0)).toBe(true)
	end)
end)
Spec.run()
```

All five tests pass: generating 49 chunks forwards and backwards gives identical data, and the 10,201 chunk seeds in a 101 by 101 area are all different. Chapter 14 builds the real generators on this.

## 12.5 Pattern: a worker pool with messages

Roblox's documentation shows the standard pattern for procedural terrain: one script clones itself into a number of Actors, sends each piece of work as a message, and each worker binds a parallel handler. Rift Raiders' version:

```luau
--!strict
-- ServerScriptService/Server/Services/Rift/GenWorkers/GenWorker (Studio)
-- One copy of this script runs inside each worker Actor.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

-- Require in serial, at the top: require cannot run in parallel.
local ChunkGen = require(ReplicatedStorage.Shared.Rules.ChunkGen)

local actor = script:GetActor()
if actor == nil then
	return -- the template copy outside any Actor does nothing
end

actor:BindToMessageParallel("GenerateChunk", function(worldSeed: number, cx: number, cz: number, results: SharedTable)
	-- Parallel phase: pure computation only.
	local chunk = ChunkGen.generate(worldSeed, cx, cz)
	results[cx .. "," .. cz] = SharedTable.new(chunk)
end)
```

```luau
--!strict
-- ServerScriptService/Server/Services/Rift/GenPool (Studio)
local ServerScriptService = game:GetService("ServerScriptService")

local WORKERS = 8
local template = ServerScriptService.Server.Services.Rift.GenWorkers.GenWorker
local actors: { Actor } = {}

for i = 1, WORKERS do
	local actor = Instance.new("Actor")
	actor.Name = "GenWorker" .. i
	template:Clone().Parent = actor
	actor.Parent = ServerScriptService
	table.insert(actors, actor)
end

local GenPool = {}

-- Generates every chunk in the list in parallel, waits for all of them,
-- and returns the shared results table.
function GenPool.generate(worldSeed: number, chunks: { { number } }): SharedTable
	local results = SharedTable.new()
	for i, c in chunks do
		local actor = actors[(i - 1) % WORKERS + 1]
		actor:SendMessage("GenerateChunk", worldSeed, c[1], c[2], results)
	end
	-- Wait until every chunk has reported in.
	while SharedTable.size(results) < #chunks do
		task.wait()
	end
	return results
end

return GenPool
```

Then, in serial, the rift service turns the results into instances or terrain. Terrain writes such as `WriteVoxels` must happen in a serial phase, after `task.synchronize()` if you are coming from parallel code.

Notes on the pattern:

- **Messages copy their arguments**, except shared tables, which are passed by reference. Pass seeds and coordinates (small) and let workers compute; never send big tables through messages every frame.
- **`SharedTable`** is the documented way for Actors to share data without copying. Updates are atomic and visible to all Actors immediately, but every access is synchronised, so reading a shared table in a tight loop is slower than reading a plain table. Workers build their result in a plain table, then publish it once.
- **More Actors than cores is fine**, and helps balance uneven work, but split by logical units (per chunk batch, per NPC), not into thousands of tiny Actors.
- **Long jobs still block.** A parallel job that runs for 300 milliseconds without yielding still delays the frame that waits for it. Keep each message's work to a few milliseconds, and send many messages.

## 12.6 Pattern: one Actor per NPC

The other common pattern gives each NPC (or each player character) its own Actor, with a script that does its perception in parallel, as Roblox's raycast-validation example does. For Rift Raiders' elite drones, which do expensive line-of-sight checks against every player:

```luau
--!strict
-- Inside each elite drone's Actor (Studio)
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local drone = script.Parent :: Model -- the Actor is the drone model's parent; see note below
local root = drone:WaitForChild("Root") :: BasePart
local params = RaycastParams.new()
params.FilterType = Enum.RaycastFilterType.Exclude
params.FilterDescendantsInstances = { drone }

local visibleTarget: Player? = nil

RunService.Heartbeat:ConnectParallel(function()
	-- Parallel: read positions and raycast. Both are allowed to read.
	local best: Player? = nil
	local bestDistance = 120
	for _, player in Players:GetPlayers() do
		local character = player.Character
		local head = character and character:FindFirstChild("Head") :: BasePart?
		if head then
			local offset = head.Position - root.Position
			local distance = offset.Magnitude
			if distance < bestDistance then
				local hit = workspace:Raycast(root.Position, offset, params)
				if hit and hit.Instance:IsDescendantOf(character :: Model) then
					best, bestDistance = player, distance
				end
			end
		end
	end
	if best ~= visibleTarget then
		task.synchronize()
		-- Serial: now it is safe to write to the data model.
		visibleTarget = best
		drone:SetAttribute("TargetUserId", if best then best.UserId else 0)
	end
end)
```

The script reads positions and raycasts in parallel, which Roblox's own example does, and switches to serial only when the target changes, which is rare. Writing the attribute every frame would force a serial switch every frame and waste most of the gain.

A structural note: an Actor is an instance in the tree, and the scripts that run in parallel must be its descendants. The common layout is to make the drone model itself an Actor (an Actor is a kind of `Model`), so its parts and its script live inside it. Check the current guidance on Actor placement with streaming, since streamed-out models and their scripts behave differently on clients.

## 12.7 Measuring the gain

Parallel code must be measured, because the overheads are real. In the MicroProfiler, parallel work appears on worker thread rows in the parallel phase, not on the main thread. Compare:

1. Frame time with the work serial (the same functions, called directly).
2. Frame time with the work in Actors.
3. The total CPU time across threads.

If (2) is not clearly better than (1), the job was too small, too data-heavy, or blocked on serial switches. If total CPU time rose sharply, overheads dominate. On a client, also remember that low-end phones may have few cores available to Roblox; parallel code must never be *required* for the game to run at all.

## 12.8 Bugs specific to parallel code

| Bug | Cause | Fix |
| --- | --- | --- |
| "Function cannot be called in parallel" errors | Calling an Unsafe API, or `require`, in a parallel phase | Require at the top; check thread safety in the reference; synchronise first |
| Different worlds from the same seed | Shared random state consumed in a scheduling-dependent order | One generator per chunk, seeded by coordinates |
| Two Actors destroying the same part | Both decided in parallel, then both acted in serial | Check the instance still exists (and is still parented) before acting, as Roblox's example does |
| Stutter despite parallelism | One huge message per worker; frame waits for the slowest | Many small messages; balance with `Partition` |
| Slower than serial | Data copied in messages, or a serial switch every frame | Small messages, shared tables for big results, switch only on change |

## 12.9 Common mistakes

| Mistake | What goes wrong | Fix |
| --- | --- | --- |
| Parallelising everything | Overhead exceeds the gain | Only heavy, independent computation |
| Writing instances in parallel | Errors | Compute in parallel, write after `task.synchronize()` |
| Big tables sent in messages | Copying costs more than the work | Send ids and seeds; share results via `SharedTable` |
| Reading a `SharedTable` in a hot loop | Synchronised access is slow | Copy what you need into a local table once |
| One Actor per tiny job | Thousands of Actors, hard to manage | Actors per logical unit, work balanced across them |
| Relying on parallelism for correctness on clients | Phones with few cores stutter or fail | Same results serially; parallel only for speed |

## Exercises

1. **Serial fallback.** Write a `GenPool.generate` equivalent that runs the same chunk generator serially when a `useParallel` flag is false, returning a plain table with the same keys. Explain why having both versions makes the parallel one easier to test.
2. **Balancing with estimates.** Rift chunks with ruins cost about 10 units, forests 3 and plains 1. For a rift of 64 chunks with 6 ruins, 20 forests and 38 plains and 8 workers, compute the makespan of naive round-robin assignment (chunk `i` to worker `i % 8`, in map order with ruins first) and of `Partition.balance`. Use code to check your answer.
3. **Seed quality.** Write a test that generates the first value of each chunk's `Rng` for a 64 by 64 area and checks the values look uniform: split [0, 1) into 10 buckets and check no bucket holds fewer than 300 or more than 520 of the 4,096 values.
4. **Synchronise less.** The NPC script writes an attribute only when the target changes. Rewrite the idea as a pure function `shouldWrite(previous, current)` plus a counter, and simulate 600 frames where the target changes 5 times: how many serial switches happen with and without the check?
5. **Race on destruction.** Two Actors' parallel raycasts both hit the same crate and both decide to destroy it. Write the serial part of the handler so the crate is destroyed once and only one Actor's player gets the loot, and explain why the check must happen after `task.synchronize()`.
