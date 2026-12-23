# Chapter 11: Performance and the MicroProfiler


A game that runs at 60 frames per second on a developer's PC can run at 20 on the phone most players own. Chapter 18 of the first book set out the basics: measure first, set budgets, use streaming, fix leaks. This chapter goes further: reading the MicroProfiler to find exactly which code costs what, profiling the server as well as the client, knowing what Luau operations really cost (with measurements, including two popular myths they disprove), spreading big jobs across frames, and keeping memory flat over a three-hour session.

## 11.1 Budgets, per frame and per device

At 60 frames per second a frame lasts 16.7 milliseconds. Roblox's engine needs most of it for rendering, physics, animation and networking, so your scripts get a share, not the whole frame. Rift Raiders sets explicit script budgets, measured on its lowest supported device (a four-year-old mid-range phone):

| Work | Budget per frame (client) | Budget per frame (server) |
| --- | --- | --- |
| All game scripts together | 4 ms | 8 ms |
| ECS systems (Chapter 5) | 1.5 ms | 3 ms |
| UI updates | 1 ms | n/a |
| Networking encode and decode | 0.5 ms | 2 ms |
| Background jobs (time-sliced, Section 11.6) | 1 ms | 2 ms |

The server runs at a fixed 60 steps per second regardless of player devices, and every player on it suffers if it falls behind, so its budget is about total work for all players, not one.

## 11.2 Reading the MicroProfiler

The MicroProfiler records what every thread of the engine did in every frame, including your scripts. To use it while testing:

1. Press **Ctrl+Alt+F6** (**Cmd+Option+F6** on a Mac) to open it. A bar graph of recent frames appears; tall bars are slow frames.
2. Press **Ctrl+P** (**Cmd+P**) to pause. This opens the **detailed mode**: a timeline of the frame, with a row for each thread and nested bars for each labelled piece of work.
3. Click a tall frame and look for the widest bars. Script work appears under labels such as the script's name, `RunService.Heartbeat` or `Stepped`, with engine work like `Raycast` nested inside when your script calls it.
4. **Ctrl+Shift+F5** shows the Performance Summary overlay with the frame rate first, if you just want a number.

Engine labels say *where* time goes ("this LocalScript, in a Raycast"). To see *which part of your code*, add your own labels with `debug.profilebegin` and `debug.profileend`:

```luau
--!strict
-- Inside the ECS runner (Studio)
local function runSystems(world, components, dt, systems: { { name: string, fn: (any, any, number) -> () } })
	for _, system in systems do
		debug.profilebegin(system.name)
		system.fn(world, components, dt)
		debug.profileend()
	end
end
```

Every system now has its own bar. Labels are cheap but not free, so label systems and jobs, not inner loops. Remove or disable labels around code that runs thousands of times per frame.

### Walkthrough: finding a spike

Rift Raiders' players reported a stutter every few seconds in busy rifts.

1. Open the MicroProfiler during a busy moment. Every 3 seconds or so one frame takes 40 ms instead of 14.
2. Pause on a tall frame. Under `Heartbeat`, one bar labelled `LootSystem` is 25 ms wide.
3. Inside it, many thin `Raycast` bars. The loot system raycasts from every dropped item to the ground every time a new drone dies, to settle items onto terrain.
4. The fix: raycast only for the newly dropped items, once, and time-slice the work (Section 11.6). The frame drops back to 14 ms.

The lesson is general: **spikes matter more than averages.** A steady 12 ms frame feels smooth; 10 ms frames with an occasional 40 ms one feel broken.

## 11.3 Profiling the server

Server performance problems are invisible in a client's MicroProfiler. Two ways in:

- **The Developer Console** (F9 in a live server, as a developer of the experience) has server tabs, including server memory and script activity, and can capture a server MicroProfiler recording for you to download and open.
- **Studio's Script Profiler** samples which functions are running and builds a report of where time goes, for the client or a test server. It is less precise about frames than the MicroProfiler, but good at answering "which function is hot overall".

On the server, watch the **heartbeat rate**. A server that cannot finish its frame in time runs fewer than 60 heartbeats per second, and physics, replication and every script slow down for all players. Rift Raiders logs its heartbeat rate every minute along with player and drone counts, so the team can see exactly which content breaks the budget.

## 11.4 What Luau operations cost

General performance advice is full of myths. Here is what was measured for this book on the open-source Luau VM (interpreted, no native code, with Luau's safe environment on as in Roblox, so built-in functions such as `vector.magnitude` and `ipairs` take their fast paths), best of five rounds:

```luau
--!strict
-- Bench: a careful micro-benchmark helper. Runs a function in batches,
-- takes the best of several rounds (the least disturbed by other work),
-- and reports nanoseconds per operation.
-- Runs in any Luau.

local Bench = {}

export type Result = { name: string, nsPerOp: number }

function Bench.measure(name: string, ops: number, fn: (n: number) -> (), rounds: number?): Result
	fn(math.max(1, ops // 10)) -- warm up
	local best = math.huge
	for _ = 1, rounds or 5 do
		local t0 = os.clock()
		fn(ops)
		best = math.min(best, os.clock() - t0)
	end
	return { name = name, nsPerOp = best / ops * 1e9 }
end

function Bench.report(results: { Result })
	local base = results[1].nsPerOp
	for _, r in results do
		print(string.format("  %-44s %9.1f ns/op  (%.2fx)", r.name, r.nsPerOp, r.nsPerOp / base))
	end
end

return Bench
```

```luau
-- Micro-benchmarks behind Chapter 11's table of Luau costs.
local Bench = require("./Bench")
local N = 200000

print("Building a 1,000-piece string")
Bench.report({
	Bench.measure("table.concat of parts", 200, function(n)
		for _ = 1, n do
			local parts = table.create(1000)
			for i = 1, 1000 do parts[i] = "ab" end
			local _ = table.concat(parts)
		end
	end),
	Bench.measure("s = s .. part in a loop", 200, function(n)
		for _ = 1, n do
			local s = ""
			for _ = 1, 1000 do s ..= "ab" end
		end
	end),
	Bench.measure("buffer.writestring then tostring", 200, function(n)
		for _ = 1, n do
			local b = buffer.create(2000)
			for i = 0, 999 do buffer.writestring(b, i * 2, "ab") end
			local _ = buffer.tostring(b)
		end
	end),
})

print("Filling a 1,000-element array")
Bench.report({
	Bench.measure("table.create(1000) then fill", 2000, function(n)
		for _ = 1, n do local t = table.create(1000) for i = 1, 1000 do t[i] = i end end
	end),
	Bench.measure("{} then fill (grows as it goes)", 2000, function(n)
		for _ = 1, n do local t = {} for i = 1, 1000 do t[i] = i end end
	end),
})

print("Distance checks")
local a, b = vector.create(1, 2, 3), vector.create(40, 5, 9)
local ta, tb = { x = 1, y = 2, z = 3 }, { x = 40, y = 5, z = 9 }
local sink = 0
Bench.report({
	Bench.measure("vector: magnitude(a - b) < r", N, function(n)
		for _ = 1, n do if vector.magnitude(a - b) < 50 then sink += 1 end end
	end),
	Bench.measure("vector: dot(d, d) < r * r", N, function(n)
		for _ = 1, n do local d = a - b if vector.dot(d, d) < 2500 then sink += 1 end end
	end),
	Bench.measure("tables {x,y,z}: math.sqrt(...) < r", N, function(n)
		for _ = 1, n do
			local dx, dy, dz = ta.x - tb.x, ta.y - tb.y, ta.z - tb.z
			if math.sqrt(dx * dx + dy * dy + dz * dz) < 50 then sink += 1 end
		end
	end),
})

print("Allocation in a hot loop")
local reused = { 0, 0, 0 }
Bench.report({
	Bench.measure("reuse one table", N, function(n)
		for i = 1, n do reused[1] = i reused[2] = i reused[3] = i end
	end),
	Bench.measure("new table per iteration", N, function(n)
		for i = 1, n do local t = { i, i, i } sink += #t end
	end),
	Bench.measure("new closure per iteration", N, function(n)
		for i = 1, n do local f = function() return i end sink += 1 end
	end),
})
```

| Task | Approach | Time | Relative |
| --- | --- | --- | --- |
| Build a string from 1,000 pieces | `table.concat` of parts | 10.9 us | 1.0x |
| | `buffer.writestring`, then `buffer.tostring` | 19.4 us | 1.8x |
| | `s = s .. piece` in a loop | 322 us | 29x |
| Fill a 1,000-element array | `table.create(1000)`, then fill | 6.4 us | 1.0x |
| | `{}`, then fill | 7.6 us | 1.2x |
| Distance check between two points | `vector.magnitude(a - b) < r` | 15.4 ns | 1.0x |
| | `vector.dot(d, d) < r * r` | 15.7 ns | 1.0x |
| | Tables `{x, y, z}` and `math.sqrt` | 40.7 ns | 2.6x |
| Per iteration of a hot loop | Reuse one table | 10.5 ns | 1.0x |
| | Create a closure | 19 ns | 1.8x |
| | Create a 3-element table | 35 ns | 3.3x |

What they show:

- **Repeated string concatenation is the one big trap.** Each `..` copies the whole string so far, so building a long string piece by piece is quadratic. With 1,000 pieces it is 29 times slower than collecting parts and joining once. Use `table.concat`, or a buffer when building binary data.
- **Myth: "compare squared distances to avoid the square root".** With Luau's built-in `vector` type, `vector.magnitude` is a fast built-in, and the squared version took the same time. The trick mattered for older Lua code using tables; it does not matter with `vector`.
- **The `vector` type itself is a real win**: distance checks on vectors were about 2.6 times as fast as the same maths on `{x, y, z}` tables, and vectors create no garbage. In Roblox, `Vector3` is the `vector` type, so `vector.magnitude` and friends work on it directly.
- **Allocation is the hidden cost.** Creating a small table per iteration costs over three times as much as reusing one, and every table created becomes garbage the collector must later find. In a hot loop that runs every frame, the collection cost shows up later as unexplained spikes.
- **Pre-sizing helps a little.** `table.create(n)` avoids the array growing in steps; worth it in hot code, not worth uglifying cold code for.

These are interpreter numbers. Luau's native code generation (`--!native` or `@native`, Chapter 1) changes them, especially for numeric loops and buffer access, so for anything that matters, measure on Roblox, on the target device.

## 11.5 Garbage and memory

Luau frees memory with an incremental garbage collector that works a little at a time between your code. Two kinds of problem:

- **Garbage churn**: code that creates many short-lived tables (per frame, per projectile, per message) makes the collector work hard, which costs frame time spread through the frame and sometimes concentrated in spikes. Fix with pooling and reuse.
- **Leaks**: memory that is never freed because something still references it: a connection never disconnected, a table keyed by players who left, a cache with no size limit. Fix with scopes (Chapter 2) and bounded caches.

A pool keeps objects for reuse:

```luau
--!strict
-- Pool: reuses objects instead of creating and discarding them, so hot
-- code (projectiles, hit effects, damage numbers) makes no garbage.
-- Runs in any Luau.

local Pool = {}
Pool.__index = Pool

type Fields<T> = { free: { T }, create: () -> T, reset: (T) -> (), created: number, maxFree: number }
export type Pool<T> = setmetatable<Fields<T>, typeof(Pool)>

function Pool.new<T>(create: () -> T, reset: (T) -> (), maxFree: number?): Pool<T>
	return setmetatable({ free = {}, create = create, reset = reset, created = 0, maxFree = maxFree or 256 }, Pool)
end

function Pool.get<T>(self: Pool<T>): T
	local item = table.remove(self.free)
	if item ~= nil then
		return item
	end
	self.created += 1
	return self.create()
end

-- Returns an item for reuse. Items beyond maxFree are dropped, so a burst
-- does not keep a huge pool alive forever.
function Pool.release<T>(self: Pool<T>, item: T)
	self.reset(item)
	if #self.free < self.maxFree then
		table.insert(self.free, item)
	end
end

return Pool
```

`maxFree` matters: without it, one huge burst (a boss fight with 2,000 projectiles) fills the pool, and that memory is held for the rest of the session.

To find leaks, watch memory over time, not at one moment. The Developer Console's memory view breaks client and server memory into categories; script memory (the Luau heap) is the one your code controls. `gcinfo()` returns the Luau heap size in kilobytes and can be logged from code. Rift Raiders' soak test (Chapter 4) plays the same rift loop for an hour and checks that the Luau heap at the start of each loop is flat; a heap that grows by a few hundred kilobytes every loop is a leak, and comparing what the loop creates with what it cleans up finds it.

## 11.6 Spreading work across frames

Some jobs are big but not urgent: settling 500 loot drops onto terrain, rebuilding the minimap, recomputing interest sets for 40 players. Doing them in one frame makes a spike; doing them across many frames, a little at a time, keeps frames smooth. A **time slicer** runs queued work until a per-frame time budget is spent:

```luau
--!strict
-- TimeSlicer: spreads a big job over many frames. Each frame it runs work
-- items until its time budget is spent, then stops and resumes next frame.
-- Runs in any Luau.

export type Clock = () -> number

local TimeSlicer = {}
TimeSlicer.__index = TimeSlicer

type Fields = { queue: { () -> () }, head: number, budget: number, clock: Clock }
export type TimeSlicer = setmetatable<Fields, typeof(TimeSlicer)>

-- budget: seconds of work per frame (for example 0.002 for 2 ms).
function TimeSlicer.new(budget: number, clock: Clock?): TimeSlicer
	return setmetatable({ queue = {}, head = 1, budget = budget, clock = clock or os.clock }, TimeSlicer)
end

function TimeSlicer.push(self: TimeSlicer, work: () -> ())
	table.insert(self.queue, work)
end

function TimeSlicer.pending(self: TimeSlicer): number
	return #self.queue - self.head + 1
end

-- Call once per frame. Always runs at least one item, so progress is
-- guaranteed even if a single item is longer than the budget.
-- Returns how many items ran.
function TimeSlicer.step(self: TimeSlicer): number
	local start = self.clock()
	local ran = 0
	while self.head <= #self.queue do
		local work = self.queue[self.head]
		self.queue[self.head] = nil :: any
		self.head += 1
		work()
		ran += 1
		if self.clock() - start >= self.budget then
			break
		end
	end
	if self.head > #self.queue then
		-- Reset so the queue table does not grow forever.
		self.queue = {}
		self.head = 1
	end
	return ran
end

return TimeSlicer
```

```luau
local Spec = require("./Spec")
local TimeSlicer = require("./TimeSlicer")
local Pool = require("./Pool")
local describe, it, expect = Spec.describe, Spec.it, Spec.expect

describe("TimeSlicer", function()
	it("runs work until the budget is spent, then resumes next frame", function()
		local t = 0
		local slicer = TimeSlicer.new(0.002, function() return t end)
		local done = 0
		for _ = 1, 10 do
			slicer:push(function() t += 0.0007 done += 1 end) -- each item takes 0.7 ms
		end
		expect(slicer:step()).toBe(3) -- 2.1 ms >= 2 ms after the third
		expect(slicer:step()).toBe(3)
		expect(slicer:pending()).toBe(4)
		slicer:step() slicer:step()
		expect(done).toBe(10)
		expect(slicer:pending()).toBe(0)
	end)
	it("always makes progress with an item longer than the budget", function()
		local t = 0
		local slicer = TimeSlicer.new(0.001, function() return t end)
		slicer:push(function() t += 0.01 end)
		slicer:push(function() t += 0.01 end)
		expect(slicer:step()).toBe(1)
		expect(slicer:step()).toBe(1)
	end)
end)

describe("Pool", function()
	it("reuses released objects and resets them", function()
		local pool = Pool.new(function() return { hits = 0 } end, function(o) o.hits = 0 end, 2)
		local a = pool:get()
		a.hits = 5
		pool:release(a)
		local b = pool:get()
		expect(b == a).toBe(true)
		expect(b.hits).toBe(0)
		expect(pool.created).toBe(1)
	end)
	it("drops items beyond maxFree", function()
		local pool = Pool.new(function() return {} end, function() end, 2)
		local items = { pool:get(), pool:get(), pool:get() }
		for _, o in items do pool:release(o) end
		expect(#pool.free).toBe(2)
	end)
end)
Spec.run()
```

All four tests pass. The slicer always runs at least one item per frame, so a single item longer than the budget cannot stall the queue forever. Use it from a `Heartbeat` connection:

```luau
--!strict
-- Background jobs, server side (Studio)
local RunService = game:GetService("RunService")
local TimeSlicer = require(game:GetService("ReplicatedStorage").Shared.Util.TimeSlicer)

local background = TimeSlicer.new(0.002) -- 2 ms per frame

RunService.Heartbeat:Connect(function()
	debug.profilebegin("Background")
	background:step()
	debug.profileend()
end)

return background
```

The alternative, `task.wait()` between chunks of a loop, also spreads work but gives no control over how much runs per frame, and every yielded thread costs memory. A slicer makes the budget explicit and visible in the MicroProfiler.

## 11.7 Streaming and instance counts

With `StreamingEnabled`, clients hold only the parts of the world near them, which limits memory and the cost of every engine system that walks instances. Rift Raiders' rules:

- **Set models' `ModelStreamingMode` deliberately.** `Atomic` streams a model in and out as one piece, which suits drones and props that make no sense half-loaded. `Persistent` keeps a model on every client always, which suits small, important things like extraction beacons; use it sparingly, because persistent models never free their memory.
- **Never assume an instance exists on the client.** Use `WaitForChild` with a timeout, or react to `ChildAdded`, for anything inside the streamed world.
- **Count instances.** Each instance costs memory and time in rendering, physics and replication. A crate built from 200 parts costs far more than the same crate as one mesh. Rift Raiders' art budget per rift is 30,000 instances, checked by a test that counts the generated map (Chapter 14).

## 11.8 Rendering costs you control

Rendering is mostly the engine's work, but content decides its cost:

| Cost | What drives it | Rift Raiders' rule |
| --- | --- | --- |
| Draw calls | Distinct meshes and materials on screen | Reuse meshes; use a small set of materials and texture atlases |
| Triangles | Mesh detail | Levels of detail on large meshes; simple collision geometry |
| Transparency and overdraw | Layers of transparent surfaces and particles | Cap particle rates; avoid stacked transparent parts |
| Shadows and lights | Shadow-casting lights and parts | Few shadow-casting lights; `CastShadow` off on small props |
| UI | Many visible frames, frequent text changes | Hide off-screen UI; update text only when it changes |

Test on the lowest device you support. Studio's device emulator shows screen sizes, not phone performance.

## 11.9 Common mistakes

| Mistake | What goes wrong | Fix |
| --- | --- | --- |
| Optimising without measuring | Effort goes into code that was never slow | MicroProfiler first, with custom labels |
| Looking at average frame time | Spikes ruin the feel while averages look fine | Watch the worst frames |
| Building strings with `..` in loops | Quadratic time | `table.concat` |
| Tables created per frame in hot code | Garbage collection spikes | Reuse, pools, `vector` instead of tables |
| Pools without a cap | One burst holds memory for the session | `maxFree` |
| Big jobs in one frame | Stutter | Time-slice with a budget |
| Profiling only the client | Server slowdowns go unnoticed and hurt everyone | Log heartbeat rate; capture server profiles |
| Testing performance only on a PC | Phones are several times slower | Budget for the lowest supported device |

## Exercises

1. **Label the systems.** Take the system list from Chapter 5 and write a runner that wraps each in `debug.profilebegin` and `debug.profileend` only when a `PROFILE` flag is set, so the labels cost nothing when off. Explain why checking the flag once outside the loop beats checking it per system.
2. **A bounded cache.** Write an `LruCache.new(capacity)` with `get` and `set`, evicting the least recently used entry when full, with every operation in constant time. Test eviction order.
3. **Measure a myth yourself.** Write a benchmark comparing `for i, v in ipairs(t)`, `for i = 1, #t` with `t[i]`, and generalised iteration `for i, v in t` over a 10,000-element array. Report the numbers and what you conclude.
4. **Slicer with priorities.** Extend `TimeSlicer` with two queues, high and low priority. Each frame, high-priority work runs first; low-priority work gets only what is left of the budget but at least one item every 10 frames, so it is never starved. Test both rules with a fake clock.
5. **Heap watcher.** Write a pure function `isLeaking(samples, threshold)` that takes heap sizes sampled at the start of each identical gameplay loop and decides whether memory is growing, using a least-squares slope rather than first-versus-last. Test it with a flat noisy series and a slowly growing one.
